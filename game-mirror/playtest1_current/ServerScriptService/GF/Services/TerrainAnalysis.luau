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
}

export type Analysis = {
	sites: { Site },          -- placement-feasible candidates, sorted by score desc
	valleyFloor: { Site },    -- subset in lowlands
	highGround: { Site },     -- subset on high ground
	sampleSpacing: number,
	halfExtent: number,
	minY: number,
	maxY: number,
	connectivity: {
		passableFraction: number,
		largestFraction: number,
		componentCount: number,
		largestComponentId: number,
	},
}

-- analyze a heightfield sampler over the extent; resolution 40 studs (fine enough for
-- footprint decisions, cheap enough for boot-time compute)
function TerrainAnalysis.analyze(sample: (number, number) -> number, halfExtent: number, resolution: number?): Analysis
	local res = resolution or 40
	local n = math.floor((halfExtent * 2) / res)
	local minY, maxY = math.huge, -math.huge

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
			passableGrid[ix][iz] = slope < 0.75 -- ~37deg: conservative mixed-squad infantry limit (Heavy 38deg, most infantry 42-48deg)
			if slope < 0.22 and flat > 0.66 then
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
	}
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
	local objective = TerrainAnalysis.nearest(connectedValley, lz.x, lz.z, 620, 950)
		or TerrainAnalysis.nearest(connectedSites, lz.x, lz.z, 620, 950)
		or TerrainAnalysis.nearest(connectedSites, lz.x, lz.z, 450, 1500)
		or TerrainAnalysis.nearest(connectedSites, lz.x, lz.z, 250, nil)
	if not objective then
		return nil
	end
	local extraction: Site? = nil
	local bestD = math.huge
	for _, s in sites do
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
	return { lz = lz, objective = objective, extraction = extraction }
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
