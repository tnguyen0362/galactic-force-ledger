--!strict
-- TerrainAnalysis: placement intelligence over generated geography. After GeographyService
-- reconstructs a foundation, this scans the decoded heightfield and produces the spatial
-- metadata the operation generator consumes (directive section 23: placement feasibility):
--   * flat candidate sites tagged by footprint size (stronghold 85 studs vs outpost 34)
--   * valley-floor / slope / elevation classification
--   * route-axis positions between deployment and primary
--   * extraction candidates with landing clearance
-- Everything derives from the live heightfield — works for any seed/orientation.
-- Deterministic per foundation: same geography -> same analysis.

local TerrainAnalysis = {}

export type Site = {
	x: number,
	z: number,
	y: number,
	slope: number,       -- mean gradient magnitude in neighborhood
	flatness: number,    -- 0..1 fraction of neighborhood below slope threshold
	elevation: number,   -- y for convenience
	region: string,      -- "valley" | "lowland" | "highland" | "peak"
	score: number,
	ix: number?,
	iz: number?,
	component: number?,
	-- tactical profile (computeTacticals): macro-scale placement intelligence from
	-- analysis-resolution LOS sampling. Coarse by design — runtime cover gameplay is finer.
	exposure: number?,          -- 0..1 fraction of 400-stud ring positions with clear LOS
	overwatch: number?,         -- count of >=+15-stud elevated cells within 400 studs with LOS
	lanes: number?,             -- of 32 directions, count penetrating 600+ studs passable
	concealedApproach: boolean?, -- any direction approachably concealed (LOS-broken final 300 studs)
}

export type Analysis = {
	sites: { Site },          -- placement-feasible candidates, sorted by score desc
	valleyFloor: { Site },    -- subset in lowlands
	highGround: { Site },     -- subset on high ground
	sampleSpacing: number,
	halfExtent: number,
	minY: number,
	maxY: number,
	tacticals: {
		computed: number,
		ms: number,
		exposureMean: number,
		overwatchMean: number,
		lanesMean: number,
		concealedFraction: number,
	}?,
	connectivity: {
		passableFraction: number,
		largestFraction: number,
		componentCount: number,
		largestComponentId: number,
	},
	grid: {
		n: number,
		resolution: number,
		halfExtent: number,
		passable: { any },
		component: { any },
		heights: { any },
	}?,
}

-- analyze a heightfield sampler over the extent; resolution 40 studs (fine enough for
-- footprint decisions, cheap enough for boot-time compute)
function TerrainAnalysis.analyze(sample: (number, number) -> number, halfExtent: number, resolution: number?): Analysis
	local res = resolution or 40
	local n = math.floor((halfExtent * 2) / res)
	local minY, maxY = math.huge, -math.huge
	-- fv11 sea (2026-11-30): submerged ground is neither passable nor placeable. The sampler is
	-- the pre-water land height, so a plain height comparison is exact — underwater flats would
	-- otherwise score as ideal anchor sites (flat, low slope) and drop the LZ into the ocean.
	local seaLevel = workspace:GetAttribute("GF_SeaLevel")

	-- first pass: height+classify grid
	local H = table.create(n)
	for ix = 0, n - 1 do
		H[ix] = table.create(n)
		for iz = 0, n - 1 do
			local x = -halfExtent + (ix + 0.5) * res
			local z = -halfExtent + (iz + 0.5) * res
			local h = sample(x, z)
			H[ix][iz] = h
			minY = math.min(minY, h)
			maxY = math.max(maxY, h)
		end
	end

	local relief = maxY - minY
	local sites: { Site } = {}
	local valley: { Site } = {}
	local high: { Site } = {}
	local passableGrid = table.create(n)
	for ix = 0, n - 1 do
		passableGrid[ix] = table.create(n, false)
	end

	for ix = 1, n - 2 do
		for iz = 1, n - 2 do
			local h = H[ix][iz]
			-- slope from 3x3 neighborhood
			local gx = (H[ix + 1][iz] - H[ix - 1][iz]) / (2 * res)
			local gz = (H[ix][iz + 1] - H[ix][iz - 1]) / (2 * res)
			local slope = math.sqrt(gx * gx + gz * gz)
			-- flatness: fraction of neighborhood within +-3 studs of center height
			local flat = 0
			local cnt = 0
			for dx = -1, 1 do
				for dz = -1, 1 do
					cnt += 1
					if math.abs(H[ix + dx][iz + dz] - h) < 3 then flat += 1 end
				end
			end
			flat = flat / cnt
			local x = -halfExtent + (ix + 0.5) * res
			local z = -halfExtent + (iz + 0.5) * res
			-- region classification by elevation band
			local band = (h - minY) / math.max(relief, 1)
			local region = "valley"
			if band > 0.75 then region = "peak"
			elseif band > 0.5 then region = "highland"
			elseif band > 0.25 then region = "lowland" end
			-- placement score: flatness dominates, slope rejects
			-- infantry traversal is broader than installation placement: steep-but-climbable
			-- ground may connect a valley even when no building pad should be placed there.
			local submerged = type(seaLevel) == "number" and h < seaLevel - 0.5
			passableGrid[ix][iz] = slope < 0.75 and not submerged -- ~37deg: conservative mixed-squad infantry limit (Heavy 38deg, most infantry 42-48deg)
			if slope < 0.22 and flat > 0.66 and not submerged then
				local score = flat * 2 - slope * 3
				local site: Site = {
					x = x, z = z, y = h, slope = slope, flatness = flat,
					elevation = h, region = region, score = score,
					ix = ix, iz = iz,
				}
				table.insert(sites, site)
				if region == "valley" or region == "lowland" then
					table.insert(valley, site)
				end
				if region == "highland" then
					table.insert(high, site)
				end
			end
		end
	end

	-- Connectivity solve: flood-fill passable cells and label the large traversal components.
	-- This is the gameplay suitability layer the geogen foundation requires: a valid objective
	-- pad is not useful if infantry cannot reach it from the landing/extraction side of the map.
	local componentGrid = table.create(n)
	for ix = 0, n - 1 do
		componentGrid[ix] = table.create(n, 0)
	end
	local componentCount = 0
	local largestComponent = 0
	local largestComponentId = 0
	local passableCount = 0
	local interiorCount = 0
	for ix = 1, n - 2 do
		for iz = 1, n - 2 do
			interiorCount += 1
			if passableGrid[ix][iz] then
				passableCount += 1
			end
			if passableGrid[ix][iz] and componentGrid[ix][iz] == 0 then
				componentCount += 1
				local id = componentCount
				local size = 0
				local stack = { { ix, iz } }
				componentGrid[ix][iz] = id
				while #stack > 0 do
					local cell = table.remove(stack)
					local cx, cz = cell[1], cell[2]
					size += 1
					for _, nb in ipairs({ { cx - 1, cz }, { cx + 1, cz }, { cx, cz - 1 }, { cx, cz + 1 } }) do
						local nx, nz = nb[1], nb[2]
						if nx >= 1 and nx <= n - 2 and nz >= 1 and nz <= n - 2 and passableGrid[nx][nz] and componentGrid[nx][nz] == 0 then
							componentGrid[nx][nz] = id
							table.insert(stack, { nx, nz })
						end
					end
				end
				if size > largestComponent then
					largestComponent = size
					largestComponentId = id
				end
			end
		end
	end
	for _, site in sites do
		if site.ix and site.iz then
			site.component = componentGrid[site.ix][site.iz]
		end
	end

	table.sort(sites, function(a, b) return a.score > b.score end)
	table.sort(valley, function(a, b) return a.score > b.score end)
	table.sort(high, function(a, b) return a.score > b.score end)

	return {
		sites = sites,
		valleyFloor = valley,
		highGround = high,
		sampleSpacing = res,
		halfExtent = halfExtent,
		minY = minY,
		maxY = maxY,
		connectivity = {
			passableFraction = interiorCount > 0 and (passableCount / interiorCount) or 0,
			largestFraction = passableCount > 0 and (largestComponent / passableCount) or 0,
			componentCount = componentCount,
			largestComponentId = largestComponentId,
		},
		grid = {
			n = n,
			resolution = res,
			halfExtent = halfExtent,
			passable = passableGrid,
			component = componentGrid,
			heights = H,
		},
	}
end

-- ======== tactical profiling (stage 1: docs/terrain-rework/10-tactical-placement-design.md) ========
-- Macro-scale placement intelligence per candidate site. Coarse by design: analysis-resolution
-- LOS over the 40-stud grid answers "does this valley command this pad", not runtime cover.
-- Additive measurement only — placement behavior is unchanged until stage 2 consumes it.

local TACT_EYE = 5.5        -- infantry eye height, studs
local TACT_TOL = 1.0        -- sight-line tolerance: terrain must exceed the line by this to block

-- continuous grid coordinates for a world position (cell centers sit at integer indices)
local function gridCoords(halfExtent: number, res: number, x: number, z: number): (number, number)
	return (x + halfExtent) / res - 0.5, (z + halfExtent) / res - 0.5
end

-- line of sight between two world positions over the live heightfield sampler at 15-stud
-- stride. The analysis grid (40 studs) is too coarse to discriminate exposure — real terrain
-- folds sit below one cell — so tactical LOS reads full-resolution geography directly.
-- blocked when interior terrain rises above the endpoint-interpolated sight line by TACT_TOL.
local function losClear(sample: (number, number) -> number, x0: number, z0: number, x1: number, z1: number, halfExtent: number): boolean
	local dx, dz = x1 - x0, z1 - z0
	local dist = math.sqrt(dx * dx + dz * dz)
	if dist < 1 then return true end
	local steps = math.max(2, math.ceil(dist / 15))
	local edge = halfExtent - 10
	if math.abs(x0) > edge or math.abs(z0) > edge or math.abs(x1) > edge or math.abs(z1) > edge then
		return false -- outside the analyzed extent: conservatively not visible
	end
	local h0 = sample(x0, z0) + TACT_EYE
	local h1 = sample(x1, z1) + TACT_EYE
	for s = 1, steps - 1 do
		local t = s / steps
		if sample(x0 + dx * t, z0 + dz * t) > h0 + (h1 - h0) * t + TACT_TOL then
			return false
		end
	end
	return true
end

-- Compute per-site tactical profiles for the highest-scored sites. Expensive enough to run
-- incrementally: pass yieldEvery to spread across frames inside a task.spawn context.
-- Stores exposure/overwatch/lanes/concealedApproach on each site and a summary on
-- analysis.tacticals. Offline parity: gf-research/terrain/tactical_scan.py.
function TerrainAnalysis.computeTacticals(analysis: Analysis, sample: (number, number) -> number, maxSites: number?, yieldEvery: number?): any
	local grid = analysis.grid
	if not grid or not grid.heights then return nil end
	local t0 = os.clock()
	local res = grid.resolution
	local limit = math.min(maxSites or 80, #analysis.sites)
	local DIRS = 32
	local sinceYield = 0

	local exposureSum, overwatchSum, lanesSum, concealedCount = 0, 0, 0, 0
	for si = 1, limit do
		local site = analysis.sites[si]

		-- exposure: fraction of 16 ring positions at 400 studs with clear LOS to the site
		local vis = 0
		for k = 0, 15 do
			local a = k / 16 * math.pi * 2
			if losClear(sample, site.x, site.z, site.x + math.cos(a) * 400, site.z + math.sin(a) * 400, analysis.halfExtent) then
				vis += 1
			end
		end
		site.exposure = vis / 16

		-- overwatch: elevated cells (>=+15 studs) within 400 studs with LOS, stride 2 cells
		local ow = 0
		local cx, cz = gridCoords(grid.halfExtent, res, site.x, site.z)
		local cells = math.floor(400 / res)
		for dx = -cells, cells, 2 do
			for dz = -cells, cells, 2 do
				if dx * dx + dz * dz <= cells * cells then
					local ix, iz = math.floor(cx + dx + 0.5), math.floor(cz + dz + 0.5)
					if ix >= 1 and ix <= grid.n - 2 and iz >= 1 and iz <= grid.n - 2 then
						if sample(-grid.halfExtent + (ix + 0.5) * res, -grid.halfExtent + (iz + 0.5) * res) - site.y >= 15 then
							local wx = -grid.halfExtent + (ix + 0.5) * res
							local wz = -grid.halfExtent + (iz + 0.5) * res
							if losClear(sample, site.x, site.z, wx, wz, analysis.halfExtent) then
								ow += 1
							end
						end
					end
				end
			end
		end
		site.overwatch = ow

		-- lanes + concealed approach in one directional sweep (32 directions)
		local lanes = 0
		local concealed = false
		for k = 0, DIRS - 1 do
			local a = k / DIRS * math.pi * 2
			local ca, sa = math.cos(a), math.sin(a)
			-- penetration walk: passable-grid steps of one cell out to 600 studs
			local pen = 0
			local blockedRun = 0
			for step = 1, math.floor(600 / res) do
				local wx = site.x + ca * step * res
				local wz = site.z + sa * step * res
				local ix, iz = math.floor((wx + grid.halfExtent) / res), math.floor((wz + grid.halfExtent) / res)
				if ix < 1 or ix > grid.n - 2 or iz < 1 or iz > grid.n - 2 then
					break -- map edge: stop measuring, keep penetration so far
				end
				if grid.passable[ix][iz] then
					pen = step
					blockedRun = 0
				else
					blockedRun += 1
					if blockedRun >= 2 then break end -- sustained impassable: lane ends
				end
			end
			if pen >= math.floor(600 / res) then
				lanes += 1
			end
			-- concealment: visibility from the site at positions closing through 100-400 studs.
			-- a direction is concealed when no more than 30% of in-bounds positions are visible.
			if not concealed then
				local seen, checked = 0, 0
				for _, range in ipairs({ 100, 175, 250, 325, 400 }) do
					local wx = site.x + ca * range
					local wz = site.z + sa * range
					local ix, iz = math.floor((wx + grid.halfExtent) / res), math.floor((wz + grid.halfExtent) / res)
					if ix >= 1 and ix <= grid.n - 2 and iz >= 1 and iz <= grid.n - 2 then
						checked += 1
						if losClear(sample, site.x, site.z, wx, wz, analysis.halfExtent) then
							seen += 1
							if seen >= 2 then break end -- 2/5=0.4>0.3: this direction can never end concealed
						end
					end
				end
				if checked >= 3 and seen / checked <= 0.3 then
					concealed = true
				end
			end
		end
		site.lanes = lanes
		site.concealedApproach = concealed

		exposureSum += site.exposure
		overwatchSum += ow
		lanesSum += lanes
		if concealed then concealedCount += 1 end

		sinceYield += 1
		if yieldEvery and sinceYield >= yieldEvery then
			sinceYield = 0
			task.wait()
		end
	end

	analysis.tacticals = {
		computed = limit,
		ms = math.floor((os.clock() - t0) * 1000 + 0.5),
		exposureMean = exposureSum / limit,
		overwatchMean = overwatchSum / limit,
		lanesMean = lanesSum / limit,
		concealedFraction = concealedCount / limit,
	}
	return analysis.tacticals
end

-- pick spatially-distributed sites: greedy selection enforcing minimum separation
function TerrainAnalysis.distributed(sites: { Site }, count: number, minSeparation: number): { Site }
	local chosen: { Site } = {}
	for _, s in sites do
		if #chosen >= count then break end
		local ok = true
		for _, c in chosen do
			local dx, dz = s.x - c.x, s.z - c.z
			if math.sqrt(dx * dx + dz * dz) < minSeparation then
				ok = false
				break
			end
		end
		if ok then table.insert(chosen, s) end
	end
	return chosen
end

-- Coarse patrol-loop suitability around a tactical position. A real patrol can deviate around
-- local obstructions, so this does not require a perfect circle; it measures whether a ring has
-- enough contiguous passable terrain in the same component to support a believable loop.
function TerrainAnalysis.patrolLoopQuality(analysis: Analysis, center: Site): any?
	local grid = analysis.grid
	if not grid or not center.component then
		return nil
	end
	local function cellAt(x: number, z: number): (number?, number?)
		local ix = math.floor((x + grid.halfExtent) / grid.resolution)
		local iz = math.floor((z + grid.halfExtent) / grid.resolution)
		if ix < 1 or ix > grid.n - 2 or iz < 1 or iz > grid.n - 2 then
			return nil, nil
		end
		return ix, iz
	end
	local best = nil
	for _, radius in ipairs({ 120, 200, 280 }) do
		local pass = 0
		local contiguous = 0
		local run = 0
		local samples = {}
		for step = 0, 15 do
			local angle = step / 16 * math.pi * 2
			local x = center.x + math.cos(angle) * radius
			local z = center.z + math.sin(angle) * radius
			local ix, iz = cellAt(x, z)
			local ok = ix ~= nil and grid.passable[ix][iz] and grid.component[ix][iz] == center.component
			samples[step + 1] = ok
			if ok then pass += 1 end
		end
		-- circular longest contiguous run
		for step = 1, 32 do
			if samples[((step - 1) % 16) + 1] then
				run += 1
				contiguous = math.max(contiguous, run)
			else
				run = 0
			end
		end
		contiguous = math.min(contiguous, 16)
		local q = {
			radius = radius,
			passableFraction = pass / 16,
			contiguousFraction = contiguous / 16,
		}
		if not best or q.contiguousFraction > best.contiguousFraction or (q.contiguousFraction == best.contiguousFraction and q.passableFraction > best.passableFraction) then
			best = q
		end
	end
	return best
end

-- Uniform-cost route estimate over the connectivity grid. This is intentionally conservative:
-- it proves a navigable corridor exists and measures its coarse length, but it is not a final
-- NPC path. NPCNavigation still performs detailed pathfinding over the generated world.
function TerrainAnalysis.routeEstimate(analysis: Analysis, fromSite: Site, toSite: Site): { length: number, cells: number }?
	local grid = analysis.grid
	if not grid or not fromSite.ix or not fromSite.iz or not toSite.ix or not toSite.iz then
		return nil
	end
	local n = grid.n
	local sx, sz = fromSite.ix, fromSite.iz
	local gx, gz = toSite.ix, toSite.iz
	if not grid.passable[sx][sz] or not grid.passable[gx][gz] then
		return nil
	end
	local dist = table.create(n)
	for ix = 0, n - 1 do
		dist[ix] = table.create(n, -1)
	end
	local queue = table.create(n * n)
	local head, tail = 1, 1
	queue[tail] = { sx, sz }
	tail += 1
	dist[sx][sz] = 0
	while head < tail do
		local cell = queue[head]
		head += 1
		local cx, cz = cell[1], cell[2]
		if cx == gx and cz == gz then
			local steps = dist[cx][cz]
			return { length = steps * grid.resolution, cells = steps + 1 }
		end
		local nd = dist[cx][cz] + 1
		for _, nb in ipairs({ { cx - 1, cz }, { cx + 1, cz }, { cx, cz - 1 }, { cx, cz + 1 } }) do
			local nx, nz = nb[1], nb[2]
			if nx >= 1 and nx <= n - 2 and nz >= 1 and nz <= n - 2 and grid.passable[nx][nz] and dist[nx][nz] < 0 then
				dist[nx][nz] = nd
				queue[tail] = { nx, nz }
				tail += 1
			end
		end
	end
	return nil
end

-- Mission anchors: LZ on the best lowland site, objective 620-950 studs away (HD2-style push from
-- the drop to the objective), extraction on a third site apart from both. Falls back to wider bands
-- instead of failing. Returns nil when the analysis has too few sites.
function TerrainAnalysis.missionAnchors(analysis: Analysis): { lz: Site, objective: Site, extraction: Site }?
	-- keep the operation away from the world edge: prefer sites well inside the generated extent
	local function inner(list: { Site }): { Site }
		local out = {}
		for _, s in list do
			if math.max(math.abs(s.x), math.abs(s.z)) <= analysis.halfExtent * 0.62 then
				table.insert(out, s)
			end
		end
		return if #out >= 12 then out else list
	end
	-- Anchors should come from the dominant traversal continent whenever possible. A scenic but
	-- isolated mesa pad must not become the LZ merely because it is flat; that strands the whole op.
	local function dominant(list: { Site }): { Site }
		local id = analysis.connectivity and analysis.connectivity.largestComponentId or 0
		if id == 0 then
			return list
		end
		local out = {}
		for _, site in list do
			if site.component == id then
				table.insert(out, site)
			end
		end
		return if #out >= 3 then out else list
	end
	local sites = inner(dominant(analysis.sites))
	local valley = inner(dominant(analysis.valleyFloor))
	local pool = valley
	if #pool < 1 then pool = sites end
	if #pool < 1 or #sites < 3 then
		return nil
	end
	local lz = pool[1]
	-- Prefer objective/extraction sites in the same traversal component as the LZ. If the
	-- component cannot supply enough candidates, fall back rather than failing generation.
	local function connectedToLz(list: { Site }): { Site }
		if not lz.component then
			return list
		end
		local out = {}
		for _, site in list do
			if site.component == lz.component then
				table.insert(out, site)
			end
		end
		return if #out >= 3 then out else list
	end
	local connectedValley = connectedToLz(valley)
	local connectedSites = connectedToLz(sites)

	-- Route-aware nearest-site selection. Straight-line closeness is meaningless when a basin wall
	-- forces a multi-kilometre detour, so evaluate only the nearest handful and penalize indirect
	-- corridors. The small candidate cap keeps this cheap enough for boot-time analysis.
	local function routedNearest(list: { Site }, x: number, z: number, minDist: number?, maxDist: number?): (Site?, any?)
		local candidates = {}
		for _, site in list do
			local d = math.sqrt((site.x - x) ^ 2 + (site.z - z) ^ 2)
			if (not minDist or d >= minDist) and (not maxDist or d <= maxDist) then
				table.insert(candidates, { site = site, direct = d })
			end
		end
		table.sort(candidates, function(a, b) return a.direct < b.direct end)
		local bestSite: Site? = nil
		local bestRoute = nil
		local bestScore = math.huge
		for i = 1, math.min(12, #candidates) do
			local c = candidates[i]
			local route = TerrainAnalysis.routeEstimate(analysis, lz, c.site)
			if route then
				local score = c.direct + math.max(0, route.length - c.direct * 1.35) * 2
				if score < bestScore then
					bestScore = score
					bestSite = c.site
					bestRoute = route
				end
			end
		end
		if bestSite then
			return bestSite, bestRoute
		end
		return TerrainAnalysis.nearest(list, x, z, minDist, maxDist), nil
	end

	local objective, lzObjectiveRoute = routedNearest(connectedValley, lz.x, lz.z, 620, 950)
	if not objective then
		objective, lzObjectiveRoute = routedNearest(connectedSites, lz.x, lz.z, 620, 950)
	end
	if not objective then
		objective, lzObjectiveRoute = routedNearest(connectedSites, lz.x, lz.z, 450, 1500)
	end
	if not objective then
		objective, lzObjectiveRoute = routedNearest(connectedSites, lz.x, lz.z, 250, nil)
	end
	if not objective then
		return nil
	end
	local extraction: Site? = nil
	local bestD = math.huge
	for _, s in connectedSites do
		local dl = math.sqrt((s.x - lz.x) ^ 2 + (s.z - lz.z) ^ 2)
		local dobj = math.sqrt((s.x - objective.x) ^ 2 + (s.z - objective.z) ^ 2)
		if dl >= 350 and dobj >= 450 and dl < bestD then
			extraction = s
			bestD = dl
		end
	end
	if not extraction then
		extraction = TerrainAnalysis.nearest(analysis.sites, objective.x, objective.z, 250, nil)
	end
	if not extraction then
		return nil
	end
	return {
		lz = lz,
		objective = objective,
		extraction = extraction,
		routes = {
			lzToObjective = lzObjectiveRoute or TerrainAnalysis.routeEstimate(analysis, lz, objective),
			objectiveToExtraction = TerrainAnalysis.routeEstimate(analysis, objective, extraction),
		},
	}
end

-- find a site nearest to a target position meeting constraints
function TerrainAnalysis.nearest(sites: { Site }, x: number, z: number, minDist: number?, maxDist: number?): Site?
	local best: Site? = nil
	local bestD = math.huge
	for _, s in sites do
		local dx, dz = s.x - x, s.z - z
		local d = math.sqrt(dx * dx + dz * dz)
		if (not minDist or d >= minDist) and (not maxDist or d <= maxDist) and d < bestD then
			best = s
			bestD = d
		end
	end
	return best
end

return TerrainAnalysis
