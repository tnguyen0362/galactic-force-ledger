--!strict
-- GeographyService: runtime geographical generation — layer 1 of the hybrid procedural
-- architecture (owner directive 2026-11-25). Deterministic stream G selects:
--   * geographical foundation (real-world elevation crops, genuinely distinct landforms)
--   * orientation (rotation x mirror — legitimate coherence-preserving transforms)
--   * controlled deformation (conservative height-scale jitter, +/-5% max)
-- and reconstructs the terrain at mission init via adaptive-region WriteVoxels.
--
-- Performance notes (2026-11-27 optimization pass): the writer still emits the same
-- fractional-occupancy shell voxels as BakeTerrain, including the original 128-stud tile
-- boundary behaviour for slope/material continuity and adaptive clipping. The hot path is
-- reorganized rather than redesigned:
--   * delta+b85 decode avoids the temporary multi-megabyte concatenated string copy
--   * heightfield sampling is direct buffer arithmetic (no per-sample closure allocation)
--   * each 4-stud height sample is computed once per tile instead of up to five times
--   * empty z-columns inside WriteVoxels input arrays are shared immutable rows, so the
--     writer no longer allocates and populates hundreds of thousands of all-air tables
--   * write regions follow the surface: large rectangles in flat country, recursively
--     split rectangles in high-relief country. This cuts dense input volume roughly in
--     half without changing any non-air voxel.
-- Memory remains bounded by the decoded heightfield plus one small tile cache; there is
-- no persistent world-sized copy.

local Terrain = workspace.Terrain
local ServerScriptService = game:GetService("ServerScriptService")

local GeographyService = {}

-- foundation registry: fv1 is the approved Teton prototype (regression reference).
-- fv2-fv6 are structurally distinct real-world crops (scan_candidates, gf-geo).
local FOUNDATIONS = {
	{ id = "fv1", biome = "Forest", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
	{ id = "fv2", biome = "Forest", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
	-- fv3 RETIRED (2026-11-30): the alpine crop fails placement/connectivity validation robustly —
	-- every fv3 roll burned a validation cycle and cascaded to a different foundation anyway. Data
	-- kept for future re-screening; excluded from rolls and the fallback chain below.
	{ id = "fv3", biome = "Tundra", retired = true, chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
	{ id = "fv4", biome = "Forest", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563852 },
	{ id = "fv5", biome = "Arid", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563852 },
	{ id = "fv6", biome = "Arid", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
	-- valles caldera NM (2026-11-30 replacement): flat-floored volcanic caldera bowl + rim.
	-- Replaces the Rainier-province crop that failed validation in practice (indirect extraction).
	-- Offline validated robust=1.00 before bake (docs/terrain-rework/09-foundation-inventory.md).
	{ id = "fv7", biome = "Grassland", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
	{ id = "fv8", biome = "Arid", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
	{ id = "fv9", biome = "Tundra", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
	-- gap-fill acquisitions 2026-11-30, pre-screened against validation gates offline:
	-- fv10 nebraska sandhills: low-relief rolling grass dunes, the pool's only gentle terrain
	{ id = "fv10", biome = "Grassland", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
	-- fv11 oregon coast: ocean margin + coastal plain + headland hills, natural map edge
	{ id = "fv11", biome = "Coastal", sea = 58.73, chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
	-- fv12 death valley mesquite flat: dune microterrain, concealment-through-ripples
	{ id = "fv12", biome = "AridDune", chunks = 36, n = 1250, base = 24.0, quant = 0.25, rawlen = 1563750 },
}

export type GeoSpec = {
	foundation: number,
	rotation: number, -- 0..3 (90-degree steps)
	mirror: boolean,
	heightScale: number, -- 0.95..1.05 controlled deformation
	seed: number,
}

-- deterministic stream G: independent of composition/operation streams
-- active rotation pool: stable indices into FOUNDATIONS, retired entries excluded. Built once
-- at module load; validation fallback and seed rolls both draw from this list only.
local ACTIVE: { number } = {}
for i, f in FOUNDATIONS do
	if not f.retired then
		table.insert(ACTIVE, i)
	end
end

-- operation-family terrain weighting (2026-11-30): mission type is known before terrain generates,
-- so operations pick their geography deliberately. Weights multiply a uniform base of 1.0 per
-- active foundation; missing entries stay neutral. The pick is a pure function of (seed, template)
-- — same contract always reproduces the same world, no extra randomness source.
--   fv1 teton valley   fv2 forest hunter   fv4 forest        fv5/fv6/fv8 arid canyon-plateau
--   fv7 caldera arena  fv9 tundra hunter   fv10 open sandhills  fv11 coast  fv12 ripple dunes
local FAMILY_WEIGHTS: { [string]: { [string]: number } } = {
	-- stealth infiltration: concealment is survival — hunter terrain and ripple dunes, not open flats
	SABOTAGE = { fv2 = 2.0, fv9 = 2.0, fv12 = 2.5, fv10 = 0.3 },
	-- grab-and-exfil: concealment plus movement lanes
	RECOVERY = { fv2 = 1.5, fv8 = 1.5, fv9 = 1.5, fv12 = 2.0, fv10 = 0.5 },
	-- hold ground: defensible elevation — the caldera bowl is the natural fortress
	DEFENSE = { fv7 = 2.5, fv1 = 1.5, fv9 = 1.5, fv4 = 1.5, fv10 = 0.5 },
	-- hunt-and-kill: maneuver room for walker engagements, sightlines for commander hunts
	ELIMINATION = { fv10 = 2.0, fv5 = 1.5, fv6 = 1.5, fv7 = 1.5, fv11 = 1.5, fv12 = 0.5 },
	-- large-scale assault: the arena — caldera walls, beachhead landings, open approaches
	CONQUEST = { fv7 = 3.0, fv11 = 2.0, fv10 = 1.5, fv6 = 1.5, fv2 = 0.5 },
}

-- template prefixes in the content are inconsistent (DEFEND_BEACON but DEFENSE_POWER,
-- RECOVER_TECH but RECOVERY_ARCHIVE) — normalize both spellings to the family key.
local function familyForTemplate(template: string?): string?
	if type(template) ~= "string" then
		return nil
	end
	local prefix = template:match("^(%u+)_")
	if prefix == "DEFEND" then
		prefix = "DEFENSE"
	elseif prefix == "RECOVER" then
		prefix = "RECOVERY"
	end
	if prefix and FAMILY_WEIGHTS[prefix] then
		return prefix
	end
	return nil
end

-- territory binding (2026-12-01): foundationPool constrains the roll to a territory's pinned
-- landforms (Campaign.Territories[].foundations, fv-id strings). Inside the pool the operation
-- family weighting still applies — stealth favors broken ground within the correct planet.
-- Unknown/retired ids are filtered silently; an empty effective pool falls back to the global
-- rotation so a bad config can never produce no world at all.
local function poolIndices(foundationPool: { string }?): { number }
	if type(foundationPool) ~= "table" or #foundationPool == 0 then
		return ACTIVE
	end
	local out = {}
	for _, id in foundationPool do
		for i, f in FOUNDATIONS do
			if f.id == id and not f.retired then
				table.insert(out, i)
				break
			end
		end
	end
	if #out == 0 then
		return ACTIVE
	end
	return out
end

function GeographyService.specFromSeed(seed: number, template: string?, foundationPool: { string }?): GeoSpec
	local rng = Random.new(seed * 7919 + 13)
	local foundation: number
	local pool = poolIndices(foundationPool)
	local family = familyForTemplate(template)
	if family then
		local total = 0
		local weights = table.create(#pool)
		for i, idx in pool do
			local w = FAMILY_WEIGHTS[family][FOUNDATIONS[idx].id] or 1.0
			weights[i] = w
			total += w
		end
		local roll = rng:NextNumber() * total
		local acc = 0
		foundation = pool[#pool]
		for i, idx in pool do
			acc += weights[i]
			if roll <= acc then
				foundation = idx
				break
			end
		end
	else
		foundation = pool[rng:NextInteger(1, #pool)]
	end
	return {
		foundation = foundation,
		rotation = rng:NextInteger(0, 3),
		mirror = rng:NextInteger(0, 1) == 1,
		heightScale = 1 + (rng:NextNumber() - 0.5) * 0.10,
		seed = seed,
	}
end

-- biome assignment per foundation (2026-11-30): foundations are real places and the biome
-- honors the place — jungle is no longer the universal pin. The mapping lives ON the
-- foundation entries (single source of truth); consumers read spec.biome after specFromSeed.
function GeographyService.biomeForSpec(spec: GeoSpec): string
	local f = FOUNDATIONS[spec.foundation]
	return (f and f.biome) or "Forest"
end

-- region geography resolution: operation instance -> region -> territory binding (foundation
-- pool + optional biome override). Lives here because the terrain pipeline is the consumer;
-- the data itself stays in WarModel/Campaign where the strategic layer owns it. Nil region or
-- unknown operation returns nils — callers fall back to the global rotation (unbound world).
-- the territory pool crosses call sites as a comma-joined attribute (GF_FoundationPool) so
-- Mission.luau's biome derivation and TerrainService's generation roll parse the same string —
-- one parse helper keeps the dialect identical everywhere.
function GeographyService.foundationPoolFromAttribute(): { string }?
	local raw = workspace:GetAttribute("GF_FoundationPool")
	if type(raw) ~= "string" or raw == "" then
		return nil
	end
	local out = {}
	for id in raw:gmatch("[^,]+") do
		table.insert(out, id)
	end
	if #out == 0 then
		return nil
	end
	return out
end

function GeographyService.geoBindingForRegion(region: string?): ({ string }?, string?)
	if type(region) ~= "string" then
		return nil, nil
	end
	local ok, campaign = pcall(require, game:GetService("ReplicatedStorage").GF.Shared.Configs.Campaign)
	if not ok or not campaign then
		return nil, nil
	end
	local territory = campaign.ById[region]
	if not territory then
		return nil, nil
	end
	return territory.foundations, territory.biomeOverride
end

function GeographyService.regionForOperation(operationId: string?): string?
	if type(operationId) ~= "string" then
		return nil
	end
	local ok, warModel = pcall(require, game:GetService("ReplicatedStorage").GF.Shared.WarModel)
	if not ok or not warModel then
		return nil
	end
	local op = warModel.OPERATIONS[operationId]
	return op and op.region or nil
end

-- ===================== fast heightfield decode =====================
-- Same on-disk format as HeightfieldCodec (base85 + row delta). This local decoder is
-- byte-indexed rather than substring-indexed and consumes the 36 modules as a stream of
-- parts, avoiding both millions of tiny string allocations and the temporary concatenated
-- payload copy. The exporter pads the final base85 group to a four-byte boundary; decoding
-- the padded length also preserves the final one-to-three real payload bytes correctly.
local B85 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~"
local REV_BYTE: { [number]: number } = {}
for i = 1, #B85 do
	REV_BYTE[string.byte(B85, i)] = i - 1
end

local function b85decodeParts(parts: { string }): buffer
	local totalChars = 0
	for _, s in parts do
		totalChars += #s
	end
	local buf = buffer.create((totalChars // 5) * 4)
	local pos = 0
	-- Localized hot-path globals: one byteswapped u32 write replaces four byte extraction
	-- divisions/writes per group. bit32 arguments are modulo 2^32, exactly matching the
	-- base85 payload contract (five digits encode one unsigned 32-bit big-endian word).
	local rev = REV_BYTE
	local sbyte = string.byte
	local writeu32 = buffer.writeu32
	local byteswap = bit32.byteswap
	for _, s in parts do
		-- export_modules.py uses 55,000-character chunks; 55,000 is divisible by five,
		-- and the total payload is group-aligned, so no carry across chunk boundaries exists.
		assert(#s % 5 == 0, "heightfield chunk is not base85 group aligned")
		local i = 1
		local n = #s
		while i + 4 <= n do
			local c1, c2, c3, c4, c5 = sbyte(s, i, i + 4)
			local v = rev[c1] or 0
			v = v * 85 + (rev[c2] or 0)
			v = v * 85 + (rev[c3] or 0)
			v = v * 85 + (rev[c4] or 0)
			v = v * 85 + (rev[c5] or 0)
			-- big-endian 4 bytes, same as HeightfieldCodec
			writeu32(buf, pos, byteswap(v))
			pos += 4
			i += 5
		end
	end
	return buf
end

local function decodeHeightfield(parts: { string }, n: number, base: number, quant: number, _rawlen: number)
	local packed = b85decodeParts(parts)
	-- reconstruct quantized grid into uint16 buffer (row-major, col0 absolute uint16LE,
	-- then signed byte deltas; escape 127 = followed by absolute uint16LE)
	local grid = buffer.create(n * n * 2)
	local gp = 0
	local pp = 0
	local readu16 = buffer.readu16
	local readu8 = buffer.readu8
	local writeu16 = buffer.writeu16
	for _r = 0, n - 1 do
		local prev = 0
		for c = 0, n - 1 do
			local v
			if c == 0 then
				v = readu16(packed, pp)
				pp += 2
			else
				local b = readu8(packed, pp)
				pp += 1
				if b == 127 then
					v = readu16(packed, pp)
					pp += 2
				else
					local d = if b < 128 then b else b - 256
					v = prev + d
				end
			end
			writeu16(grid, gp, v)
			gp += 2
			prev = v
		end
	end

	local hf: any = {
		n = n,
		base = base,
		quant = quant,
		heights = grid,
	}
	function hf.raw(row: number, col: number): number
		local idx = (row * n + col) * 2
		return base + buffer.readu16(grid, idx) * quant
	end
	-- sample in grid-index space: x,z are fractional grid coordinates 0..n-1, bilinear.
	-- Unlike the generic codec sample this does not allocate a nested rv closure per call.
	function hf.sample(gx: number, gz: number): number
		local x0 = math.clamp(math.floor(gx), 0, n - 2)
		local z0 = math.clamp(math.floor(gz), 0, n - 2)
		local fx = math.clamp(gx - x0, 0, 1)
		local fz = math.clamp(gz - z0, 0, 1)
		local i00 = (z0 * n + x0) * 2
		local h00 = base + buffer.readu16(grid, i00) * quant
		local h10 = base + buffer.readu16(grid, i00 + 2) * quant
		local h01 = base + buffer.readu16(grid, i00 + n * 2) * quant
		local h11 = base + buffer.readu16(grid, i00 + n * 2 + 2) * quant
		return h00 * (1 - fx) * (1 - fz) + h10 * fx * (1 - fz) + h01 * (1 - fx) * fz + h11 * fx * fz
	end
	return hf
end

local function loadFoundation(f: any)
	local dataFolder = ServerScriptService.GF.Bake.Data
	local parts = table.create(f.chunks)
	for i = 0, f.chunks - 1 do
		local mod = dataFolder:FindFirstChild(string.format("%s_d%02d", f.id, i))
		assert(mod, "missing data chunk " .. f.id .. "_d" .. i)
		parts[i + 1] = require(mod)
	end
	local t0 = os.clock()
	local hf = decodeHeightfield(parts, f.n, f.base, f.quant, f.rawlen)
	return hf, os.clock() - t0
end

-- orientation-aware sampler: world x,z -> heightfield lookup with rotation/mirror.
-- heightfield covers 5000 studs centered on origin; spacing 4 studs/sample.
-- This is the exact arithmetic of HeightfieldCodec.sample inlined once, rather than
-- allocating the codec's nested row-read closure for every sample.
local function orientedSampler(hf: any, spec: GeoSpec)
	local n = hf.n
	local grid = hf.heights
	local base = hf.base
	local quant = hf.quant
	local half = 2500
	local scale = spec.heightScale
	local rotation = spec.rotation
	local mirror = spec.mirror
	return function(x: number, z: number): number
		local u = math.clamp((x + half) / 5000, 0, 1)
		local v = math.clamp((z + half) / 5000, 0, 1)
		if mirror then u = 1 - u end
		local fu, fv
		if rotation == 0 then
			fu, fv = u, v
		elseif rotation == 1 then
			fu, fv = v, 1 - u
		elseif rotation == 2 then
			fu, fv = 1 - u, 1 - v
		else
			fu, fv = 1 - v, u
		end
		local gx = fu * (n - 1)
		local gz = fv * (n - 1)
		local x0 = math.clamp(math.floor(gx), 0, n - 2)
		local z0 = math.clamp(math.floor(gz), 0, n - 2)
		local fx = math.clamp(gx - x0, 0, 1)
		local fz = math.clamp(gz - z0, 0, 1)
		local i00 = (z0 * n + x0) * 2
		local h00 = base + buffer.readu16(grid, i00) * quant
		local h10 = base + buffer.readu16(grid, i00 + 2) * quant
		local h01 = base + buffer.readu16(grid, i00 + n * 2) * quant
		local h11 = base + buffer.readu16(grid, i00 + n * 2 + 2) * quant
		return (h00 * (1 - fx) * (1 - fz) + h10 * fx * (1 - fz) + h01 * (1 - fx) * fz + h11 * fx * fz) * scale
	end
end

-- Specialized form of orientedSampler for the writer's exact 4-stud lattice. The
-- orientation transform is still evaluated with the same arithmetic as the continuous
-- sampler, but only once per lattice coordinate instead of once per column. For a
-- 90-degree rotation the axes are swapped at lookup time. Indices are the writer's
-- integer cell coordinates (-1..n inclusive, including its one-cell border), not studs.
local function orientedLatticeSampler(hf: any, spec: GeoSpec)
	local n = hf.n
	local grid = hf.heights
	local base = hf.base
	local quant = hf.quant
	local half = 2500
	local scale = spec.heightScale
	local rotation = spec.rotation
	local mirror = spec.mirror
	local xBytes = table.create(n + 2)
	local xFracs = table.create(n + 2)
	local zBytes = table.create(n + 2)
	local zFracs = table.create(n + 2)
	for q = -1, n do
		local w = -2498 + q * 4
		local u = math.clamp((w + half) / 5000, 0, 1)
		local v = u
		if mirror then u = 1 - u end
		local fu, fv
		if rotation == 0 then
			fu, fv = u, v
		elseif rotation == 1 then
			fu, fv = v, 1 - u
		elseif rotation == 2 then
			fu, fv = 1 - u, 1 - v
		else
			fu, fv = 1 - v, u
		end
		local gx = fu * (n - 1)
		local gz = fv * (n - 1)
		local x0 = math.clamp(math.floor(gx), 0, n - 2)
		local z0 = math.clamp(math.floor(gz), 0, n - 2)
		local qi = q + 2 -- q=-1 maps to Lua index 1
		xBytes[qi] = x0 * 2
		xFracs[qi] = math.clamp(gx - x0, 0, 1)
		zBytes[qi] = z0 * n * 2
		zFracs[qi] = math.clamp(gz - z0, 0, 1)
	end
	local swapped = rotation % 2 == 1
	local rowStrideBytes = n * 2
	return function(gix: number, giz: number): number
		local gxq = if swapped then giz else gix
		local gzq = if swapped then gix else giz
		local xi = gxq + 2
		local zi = gzq + 2
		local i00 = zBytes[zi] + xBytes[xi]
		local fx = xFracs[xi]
		local fz = zFracs[zi]
		local h00 = base + buffer.readu16(grid, i00) * quant
		local h10 = base + buffer.readu16(grid, i00 + 2) * quant
		local h01 = base + buffer.readu16(grid, i00 + rowStrideBytes) * quant
		local h11 = base + buffer.readu16(grid, i00 + rowStrideBytes + 2) * quant
		return (h00 * (1 - fx) * (1 - fz) + h10 * fx * (1 - fz) + h01 * (1 - fx) * fz + h11 * fx * fz) * scale
	end
end

-- ===================== adaptive exact-shell terrain writer =====================
-- The visible/collidable terrain contract is the BakeTerrain shell writer: fractional
-- occupancy at the surface, up to eight solid shell voxels underneath, the same material
-- noise gates, and the same original 128-stud tile-boundary slope behaviour. What changes
-- is only how those voxels are packed into WriteVoxels calls.
local CELL = 4
local SHELL = 8
local WORLD_CELLS = 1250 -- 5000 studs / 4
local WORLD_HALF = 2500
local FIRST_CENTER = -2498
local ORIG_TILE_CELLS = 32 -- original material/clipping tile: 128 studs
local SUPER_CELLS = 64 -- largest write rectangle: 256 studs
local MIN_LEAF_CELLS = 8 -- do not split a dimension below 32 studs
-- Hoisted enum items: the inner writer evaluates millions of voxels, and every
-- Enum.Material.* expression is otherwise a repeated global/userdata lookup.
local MAT_AIR = Enum.Material.Air
local MAT_GRASS = Enum.Material.Grass
local MAT_GROUND = Enum.Material.Ground
local MAT_ROCK = Enum.Material.Rock
local MAT_SNOW = Enum.Material.Snow
local MAT_WATER = Enum.Material.Water
-- Cost of one extra WriteVoxels call expressed in dense input voxels. 4096 is deliberately
-- conservative: flat areas stay in large rectangles, while high-relief areas still split.
local CALL_COST_VOXELS = 4096

-- Recursive binary interval trees used by the adaptive writer. They are immutable and
-- depend only on a dimension length (almost always 64), so cache the handful of shapes
-- instead of rebuilding them for every super-tile.
local intervalTreeCache: { [number]: any } = {}
local function intervalTree(len: number)
	local cached = intervalTreeCache[len]
	if cached then return cached end
	local tree: any = {
		starts = {},
		lens = {},
		lefts = {},
		rights = {},
		lookup = {},
		root = 0,
	}
	local function add(start: number, length: number): number
		local id = #tree.starts + 1
		tree.starts[id] = start
		tree.lens[id] = length
		tree.lookup[start * 512 + length] = id
		if length > MIN_LEAF_CELLS then
			local a = length // 2
			tree.lefts[id] = add(start, a)
			tree.rights[id] = add(start + a, length - a)
		else
			tree.lefts[id] = 0
			tree.rights[id] = 0
		end
		return id
	end
	tree.root = add(1, len)
	intervalTreeCache[len] = tree
	return tree
end

local function buildOriginalTileBounds(sample: (number, number) -> number)
	local tileStuds = 128
	local tiles = math.ceil(5000 / tileStuds)
	local bounds = table.create(tiles * tiles)
	for tx = 0, tiles - 1 do
		for tz = 0, tiles - 1 do
			local x0 = -WORLD_HALF + tx * tileStuds
			local z0 = -WORLD_HALF + tz * tileStuds
			local x1 = math.min(x0 + tileStuds, WORLD_HALF)
			local z1 = math.min(z0 + tileStuds, WORLD_HALF)
			-- probe tile height range (coarse 5x5), exactly as the original writer did
			local tmin, tmax = math.huge, -math.huge
			for px = 0, 4 do
				for pz = 0, 4 do
					local h = sample(x0 + (x1 - x0) * px / 4, z0 + (z1 - z0) * pz / 4)
					tmin = math.min(tmin, h)
					tmax = math.max(tmax, h)
				end
			end
			local yMin = math.floor((tmin - SHELL * CELL - 8) / CELL) * CELL
			local yMax = math.ceil((tmax + 8) / CELL) * CELL
			bounds[tx * tiles + tz + 1] = {
				yMin = yMin,
				yMax = yMax,
				gmin = yMin / CELL,
				gmax = yMax / CELL, -- exclusive cell bound
			}
		end
	end
	return bounds, tiles
end

local function writeFoundationTerrain(sample: (number, number) -> number, latticeSample: ((number, number) -> number)?, seaLevel: number?)
	local t0 = os.clock()
	local mathNoise = math.noise
	local bounds, tiles128 = buildOriginalTileBounds(sample)
	local columnSample = latticeSample or function(gix: number, giz: number): number
		return sample(FIRST_CENTER + gix * CELL, FIRST_CENTER + giz * CELL)
	end
	local superTiles = math.ceil(WORLD_CELLS / SUPER_CELLS)
	local writeCalls = 0
	local inputVoxels = 0
	local heightSamples = 0
	local skippedLeaves = 0

	-- Shared immutable all-air z rows. WriteVoxels only reads its input tables; sharing a
	-- row for untouched y-slices is therefore semantically identical to thousands of copies.
	local airRows: { [number]: any } = {}
	local zeroRows: { [number]: any } = {}
	local function sharedRows(depth: number)
		local a = airRows[depth]
		local z = zeroRows[depth]
		if not a then
			a = table.create(depth, MAT_AIR)
			z = table.create(depth, 0)
			airRows[depth] = a
			zeroRows[depth] = z
		end
		return a, z
	end

	for sx = 0, superTiles - 1 do
		for sz = 0, superTiles - 1 do
			local gx0 = sx * SUPER_CELLS
			local gz0 = sz * SUPER_CELLS
			local w = math.min(SUPER_CELLS, WORLD_CELLS - gx0)
			local d = math.min(SUPER_CELLS, WORLD_CELLS - gz0)

			-- Heights on the local 4-stud lattice plus a one-cell border. The old writer
			-- sampled each interior point as H and then again as as many as four neighbours;
			-- this cache preserves identical positions/values with one sample per point.
			-- Flat indexing avoids a second table indirection for every neighbour read.
			local hstride = d + 2
			local heights = table.create((w + 2) * hstride)
			for cx = 0, w + 1 do
				local gix = gx0 + cx - 1
				local hbase = cx * hstride
				for cz = 0, d + 1 do
					heights[hbase + cz + 1] = columnSample(gix, gz0 + cz - 1)
					heightSamples += 1
				end
			end

			-- Exact vertical cell interval that the original writer would emit for each
			-- horizontal column, including the original tile's adaptive clipping bounds.
			local bottoms: { any } = table.create(w * d, false)
			local tops: { any } = table.create(w * d, false)
			-- fv11 sea (2026-11-30): submerged columns extend their shell to the water surface.
			-- tops[] stays the TERRAIN surface (the solid write below is unchanged); waters[]
			-- carries the water surface cell per submerged column, or false. Aggregation reads
			-- both so regions stretch vertically to contain the sea.
			local waters: { any } = table.create(w * d, false)
			for j = 1, d do
				for i = 1, w do
					local idx = (j - 1) * w + i
					local hidx = i * hstride + j + 1
					local H = heights[hidx]
					local gix = gx0 + i - 1
					local giz = gz0 + j - 1
					local tx = gix // ORIG_TILE_CELLS
					local tz = giz // ORIG_TILE_CELLS
					local tile = bounds[tx * tiles128 + tz + 1]
					if H > tile.yMin then
						local drop = math.max(0,
							H - heights[hidx + hstride],
							H - heights[hidx - hstride],
							H - heights[hidx + 1],
							H - heights[hidx - 1])
						local shellN = math.clamp(math.ceil(drop / CELL) + 1, 2, SHELL)
						local rawTop = math.ceil(H / CELL) - 1
						local topK = math.min(rawTop, tile.gmax - 1)
						local bottomK = math.max(tile.gmin, topK - shellN)
						bottoms[idx] = bottomK
						tops[idx] = topK
						if seaLevel and H < seaLevel then
							local waterK = math.ceil(seaLevel / CELL) - 1
							if waterK > topK then
								waters[idx] = waterK
							end
						end
					end
				end
			end

			-- Hierarchical range aggregates. The old planner rescanned the same columns at
			-- every recursion level (~8.3M cell visits for a typical foundation). The split
			-- lattice is small and regular, so scan each terminal block once and combine
			-- child aggregates upward. Values are exactly the same minima/maxima/counts the
			-- scanner returned; only redundant recomputation is removed.
			local xTree = intervalTree(w)
			local zTree = intervalTree(d)
			local zNodeCount = #zTree.starts
			local aggCount = table.create(#xTree.starts * zNodeCount, -1)
			local aggMin = table.create(#xTree.starts * zNodeCount, 0)
			local aggMax = table.create(#xTree.starts * zNodeCount, 0)
			local computeAgg
			computeAgg = function(xid: number, zid: number): (number, number, number)
				local ai = (xid - 1) * zNodeCount + zid
				local cachedCount = aggCount[ai]
				if cachedCount >= 0 then
					return aggMin[ai], aggMax[ai], cachedCount
				end
				local minK, maxK, count
				if xTree.lefts[xid] == 0 and zTree.lefts[zid] == 0 then
					minK = math.huge
					maxK = -math.huge
					count = 0
					local iend = xTree.starts[xid] + xTree.lens[xid] - 1
					local jend = zTree.starts[zid] + zTree.lens[zid] - 1
					for j = zTree.starts[zid], jend do
						local row = (j - 1) * w
						for i = xTree.starts[xid], iend do
							local b = bottoms[row + i]
							if b ~= false then
								local t = tops[row + i]
								local wv = waters[row + i]
								if wv ~= false and wv > t then t = wv end
								minK = math.min(minK, b)
								maxK = math.max(maxK, t)
								count += 1
							end
						end
					end
				elseif xTree.lefts[xid] ~= 0 then
					local amin, amax, acount = computeAgg(xTree.lefts[xid], zid)
					local bmin, bmax, bcount = computeAgg(xTree.rights[xid], zid)
					minK = math.min(amin, bmin)
					maxK = math.max(amax, bmax)
					count = acount + bcount
				else
					local amin, amax, acount = computeAgg(xid, zTree.lefts[zid])
					local bmin, bmax, bcount = computeAgg(xid, zTree.rights[zid])
					minK = math.min(amin, bmin)
					maxK = math.max(amax, bmax)
					count = acount + bcount
				end
				aggMin[ai] = minK
				aggMax[ai] = maxK
				aggCount[ai] = count
				return minK, maxK, count
			end
			local function scanRange(i0: number, j0: number, lw: number, ld: number): (number, number, number)
				return computeAgg(xTree.lookup[i0 * 512 + lw], zTree.lookup[j0 * 512 + ld])
			end

			local function nodeVolume(lw: number, ld: number, minK: number, maxK: number, count: number): number
				if count == 0 then return 0 end
				return lw * ld * (maxK - minK + 1)
			end

			local function emitLeaf(i0: number, j0: number, lw: number, ld: number, minK: number, maxK: number)
				local gix0 = gx0 + i0 - 1
				local giz0 = gz0 + j0 - 1
				local xMin = -WORLD_HALF + gix0 * CELL
				local zMin = -WORLD_HALF + giz0 * CELL
				local yMin = minK * CELL
				local region = Region3.new(
					Vector3.new(xMin, yMin, zMin),
					Vector3.new(xMin + lw * CELL, (maxK + 1) * CELL, zMin + ld * CELL)
				):ExpandToGrid(CELL)
				local rw = math.floor(region.Size.X / CELL + 0.5)
				local rh = math.floor(region.Size.Y / CELL + 0.5)
				local rd = math.floor(region.Size.Z / CELL + 0.5)
				local origin = region.CFrame.Position - region.Size * 0.5
				local originYCell = math.floor(origin.Y / CELL + 0.5)
				local airRow, zeroRow = sharedRows(rd)

				local mats = table.create(rw)
				local occ = table.create(rw)
				for cx = 1, rw do
					mats[cx] = table.create(rh, airRow)
					occ[cx] = table.create(rh, zeroRow)
				end

				for j = j0, j0 + ld - 1 do
					local zIndex = j - j0 + 1
					for i = i0, i0 + lw - 1 do
						local idx = (j - 1) * w + i
						local bottomK = bottoms[idx]
						if bottomK ~= false then
							local topK = tops[idx]
							local gix = gx0 + i - 1
							local giz = gz0 + j - 1
							local tx = gix // ORIG_TILE_CELLS
							local tz = giz // ORIG_TILE_CELLS
							local tile = bounds[tx * tiles128 + tz + 1]
							local hidx = i * hstride + j + 1
							local H = heights[hidx]

							-- The original writer used prevH/prevRow and therefore reset the
							-- gradient component to zero at each 128-stud tile boundary.
							local dx = 0
							if gix % ORIG_TILE_CELLS ~= 0 then
								dx = (H - heights[hidx - hstride]) / CELL
							end
							local dz = 0
							if giz % ORIG_TILE_CELLS ~= 0 then
								dz = (H - heights[hidx - 1]) / CELL
							end
							local slope = math.sqrt(dx * dx + dz * dz)
							local wx = FIRST_CENTER + gix * CELL
							local wz = FIRST_CENTER + giz * CELL
							local tnoise = mathNoise(wx / 240 + 3.1, wz / 240 - 7.7, 542)
							local mnoise = mathNoise(wx / 61 + 9.2, wz / 61 - 4.7, 1337)
							slope = slope + tnoise * 0.10 + mnoise * 0.07
							local hEff = H + tnoise * 90 + mnoise * 22
							local rel = H - tile.yMin

							local xIndex = i - i0 + 1
							local matCol = mats[xIndex]
							local occCol = occ[xIndex]

							-- Write the top cell separately. Every cell below it is guaranteed
							-- solid by the shell interval construction, so the millions of
							-- interior voxels no longer re-evaluate the fractional-fill branch.
							-- Fill/depth still use the original tile-relative arithmetic, keeping
							-- occupancy fractions and material threshold decisions unchanged.
							local cyOrig = topK - tile.gmin + 1
							local fill = (rel - (cyOrig - 1) * CELL) / CELL
							if fill > 0 then
								local cy = topK - originYCell + 1
								local matRow = matCol[cy]
								local occRow = occCol[cy]
								if matRow == airRow then
									matRow = table.clone(airRow)
									occRow = table.clone(zeroRow)
									matCol[cy] = matRow
									occCol[cy] = occRow
								end
								local m
								if fill >= 1 then
									occRow[zIndex] = 1
									local depth = rel - cyOrig * CELL
									if depth > 14 or slope > 0.58 then
										m = MAT_ROCK
									else
										m = MAT_GROUND
									end
								else
									occRow[zIndex] = fill
									if slope > 0.72 then
										m = MAT_ROCK
									elseif hEff > 620 then
										m = if slope > 0.3 then MAT_ROCK else MAT_SNOW
									elseif slope > 0.42 then
										m = if mnoise > 0.05 then MAT_ROCK else MAT_GROUND
									else
										m = if mnoise > -0.18 then MAT_GRASS else MAT_GROUND
									end
								end
								matRow[zIndex] = m

								local solidRock = slope > 0.58
								for k = topK - 1, bottomK, -1 do
									cyOrig -= 1
									local solidCy = k - originYCell + 1
									local solidMatRow = matCol[solidCy]
									local solidOccRow = occCol[solidCy]
									if solidMatRow == airRow then
										solidMatRow = table.clone(airRow)
										solidOccRow = table.clone(zeroRow)
										matCol[solidCy] = solidMatRow
										occCol[solidCy] = solidOccRow
									end
									solidOccRow[zIndex] = 1
									local depth = rel - cyOrig * CELL
									solidMatRow[zIndex] = if depth > 14 or solidRock then MAT_ROCK else MAT_GROUND
								end
							end

							-- sea water column (2026-11-30): for submerged columns, fill cells above
							-- the terrain surface up to the water surface. Interior water is
							-- occupancy-1; the surface cell carries the sea level's fractional fill.
							-- the surface terrain cell stays whatever the solid write decided —
							-- a partially-solid shoreline voxel reads as beach, which is correct.
							local waterK = waters[idx]
							if waterK ~= false and waterK > topK then
								for k = topK + 1, waterK do
									local wcCy = k - originYCell + 1
									local wMatRow = matCol[wcCy]
									local wOccRow = occCol[wcCy]
									if wMatRow == airRow then
										wMatRow = table.clone(airRow)
										wOccRow = table.clone(zeroRow)
										matCol[wcCy] = wMatRow
										occCol[wcCy] = wOccRow
									end
									if k == waterK then
										wOccRow[zIndex] = math.clamp((seaLevel - k * CELL) / CELL, 0.05, 1)
									else
										wOccRow[zIndex] = 1
									end
									wMatRow[zIndex] = MAT_WATER
								end
							end
						end
					end
				end

				-- invariant guard (2026-11-30): WriteVoxels hard-fails the entire generation on a
				-- single malformed row. Validate and repair in place — a wrong-length row is
				-- rebuilt dense (air/zero fill with surviving entries overlaid) so one corrupt
				-- row can never take down the world. Count repairs so the corruption — if real —
				-- is measurable rather than silent.
				local repaired = 0
				for cx = 1, rw do
					local mc, oc = mats[cx], occ[cx]
					for cy = 1, rh do
						local row = mc[cy]
						if type(row) ~= "table" or #row ~= rd then
							local fixed = table.create(rd, MAT_AIR)
							if type(row) == "table" then
								for z = 1, rd do fixed[z] = row[z] or MAT_AIR end
							end
							mc[cy] = fixed
							repaired += 1
						end
						local orow = oc[cy]
						if type(orow) ~= "table" or #orow ~= rd then
							local fixed = table.create(rd, 0)
							if type(orow) == "table" then
								for z = 1, rd do fixed[z] = orow[z] or 0 end
							end
							oc[cy] = fixed
						end
					end
				end
				if repaired > 0 then
					print(string.format("WriteVoxels guard: repaired %d rows rw=%d rh=%d rd=%d minK=%d maxK=%d", repaired, rw, rh, rd, minK, maxK))
				end
				local wok, werr = pcall(Terrain.WriteVoxels, Terrain, region, CELL, mats, occ)
				if not wok then
					-- diagnostic (2026-11-30): report exact row/column dimensions on write failure
					local rowLens = {}
					for cx = 1, math.min(rw, 3) do
						for cy = 1, math.min(rh, 8) do
							local row = mats[cx][cy]
							if type(row) == "table" and #row ~= rd then
								rowLens[#rowLens + 1] = string.format("[%d][%d]len=%d", cx, cy, #row)
							elseif type(row) ~= "table" then
								rowLens[#rowLens + 1] = string.format("[%d][%d]=nontable", cx, cy)
							end
						end
					end
					print(string.format("WriteVoxels FAIL rw=%d rh=%d rd=%d minK=%d maxK=%d originYC=%d badrows: %s err: %s",
						rw, rh, rd, minK, maxK, originYCell, table.concat(rowLens, " "), tostring(werr):sub(1, 80)))
					error(werr)
				end
				writeCalls += 1
				inputVoxels += rw * rh * rd
			end

			local function emitRegion(i0: number, j0: number, lw: number, ld: number, minK: number, maxK: number, count: number)
				if count == 0 then
					skippedLeaves += 1
					return
				end
				local volume = nodeVolume(lw, ld, minK, maxK, count)
				local bestMode = 0 -- 0 none, 1 split x, 2 split z
				local bestSplit = 0
				local bestGain = 0
				local b1min, b1max, b1count = 0, 0, 0
				local b2min, b2max, b2count = 0, 0, 0

				if lw > MIN_LEAF_CELLS then
					local a = lw // 2
					local lmin, lmax, lcount = scanRange(i0, j0, a, ld)
					local rmin, rmax, rcount = scanRange(i0 + a, j0, lw - a, ld)
					local lv = nodeVolume(a, ld, lmin, lmax, lcount)
					local rv = nodeVolume(lw - a, ld, rmin, rmax, rcount)
					local nonEmpty = (if lcount > 0 then 1 else 0) + (if rcount > 0 then 1 else 0)
					local gain = volume - lv - rv - CALL_COST_VOXELS * (nonEmpty - 1)
					if gain > bestGain then
						bestGain = gain
						bestMode = 1
						bestSplit = a
						b1min, b1max, b1count = lmin, lmax, lcount
						b2min, b2max, b2count = rmin, rmax, rcount
					end
				end
				if ld > MIN_LEAF_CELLS then
					local a = ld // 2
					local lmin, lmax, lcount = scanRange(i0, j0, lw, a)
					local rmin, rmax, rcount = scanRange(i0, j0 + a, lw, ld - a)
					local lv = nodeVolume(lw, a, lmin, lmax, lcount)
					local rv = nodeVolume(lw, ld - a, rmin, rmax, rcount)
					local nonEmpty = (if lcount > 0 then 1 else 0) + (if rcount > 0 then 1 else 0)
					local gain = volume - lv - rv - CALL_COST_VOXELS * (nonEmpty - 1)
					if gain > bestGain then
						bestGain = gain
						bestMode = 2
						bestSplit = a
						b1min, b1max, b1count = lmin, lmax, lcount
						b2min, b2max, b2count = rmin, rmax, rcount
					end
				end

				if bestMode == 1 then
					local a = bestSplit
					emitRegion(i0, j0, a, ld, b1min, b1max, b1count)
					emitRegion(i0 + a, j0, lw - a, ld, b2min, b2max, b2count)
				elseif bestMode == 2 then
					local a = bestSplit
					emitRegion(i0, j0, lw, a, b1min, b1max, b1count)
					emitRegion(i0, j0 + a, lw, ld - a, b2min, b2max, b2count)
				else
					emitLeaf(i0, j0, lw, ld, minK, maxK)
				end
			end

			local minK, maxK, count = scanRange(1, 1, w, d)
			emitRegion(1, 1, w, d, minK, maxK, count)
		end
		-- Boot-time generation may use longer bursts than runtime gameplay code, but a few
		-- cooperative yields keep the scheduler responsive while terrain is reconstructing.
		if sx % 6 == 5 then task.wait() end
	end
	print(string.format(
		"GeoTerrainWriter: %d adaptive WriteVoxels, %.1fM input voxels, %d height samples, %d empty leaves, %.2fs",
		writeCalls, inputVoxels / 1000000, heightSamples, skippedLeaves, os.clock() - t0))
end

export type GenResult = {
	spec: GeoSpec,
	decodeTime: number,
	writeTime: number,
	totalTime: number,
	memoryBeforeMb: number,
	memoryAfterMb: number,
	probes: { number },
	validation: any?,
	validationFallback: boolean?,
}



-- Validate one spec against conservative gameplay-suitability floors. These thresholds are
-- intentionally lower than ideal targets: they reject broken/fragmented geography without
-- flattening away legitimate highland, volcanic, or basin character.
function GeographyService.validateSpec(spec: GeoSpec, resolution: number?): any
	local result = GeographyService.analyzeSpec(spec, resolution or 60)
	local analysis = result.analysis
	local connectivity = analysis.connectivity
	local reasons = {}
	if result.anchors == nil then
		table.insert(reasons, "no_connected_mission_anchors")
	else
		local a = result.anchors
		local function dist(p: any, q: any): number
			return math.sqrt((p.x - q.x) ^ 2 + (p.z - q.z) ^ 2)
		end
		local lzObjDist = dist(a.lz, a.objective)
		local objExtDist = dist(a.objective, a.extraction)
		local r1 = a.routes and a.routes.lzToObjective
		local r2 = a.routes and a.routes.objectiveToExtraction
		if lzObjDist < 450 or lzObjDist > 1500 then
			table.insert(reasons, "bad_objective_distance:" .. string.format("%.0f", lzObjDist))
		end
		if not r1 or r1.length > math.max(1400, lzObjDist * 1.8) then
			table.insert(reasons, "indirect_objective_route:" .. (r1 and string.format("%.0f", r1.length) or "none"))
		end
		if objExtDist < 450 or objExtDist > 1800 then
			table.insert(reasons, "bad_extraction_distance:" .. string.format("%.0f", objExtDist))
		end
		if not r2 or r2.length > math.max(2000, objExtDist * 1.65) then
			table.insert(reasons, "indirect_extraction_route:" .. (r2 and string.format("%.0f", r2.length) or "none"))
		end
	end
	if connectivity.passableFraction < 0.45 then
		table.insert(reasons, "low_traversable_area:" .. string.format("%.2f", connectivity.passableFraction))
	end
	if connectivity.largestFraction < 0.75 then
		table.insert(reasons, "fragmented_traversal:" .. string.format("%.2f", connectivity.largestFraction))
	end
	if #analysis.sites < 120 then
		table.insert(reasons, "insufficient_placement_sites:" .. tostring(#analysis.sites))
	end
	if result.anchors then
		local TerrainAnalysis = require(script.Parent.TerrainAnalysis)
		result.patrol = TerrainAnalysis.patrolLoopQuality(analysis, result.anchors.objective)
	end
	result.pass = #reasons == 0
	result.reasons = reasons
	return result
end

-- Conservative foundation validation. Rotation and mirror preserve connectivity; the steep
-- end of the permitted height-scale range is the meaningful worst case for traversal.
function GeographyService.validateFoundations(resolution: number?): any
	local results = {}
	local passed = 0
	for i = 1, #FOUNDATIONS do
		local report = GeographyService.validateSpec({
			foundation = i,
			rotation = 0,
			mirror = false,
			heightScale = 1.05,
			seed = i,
		}, resolution)
		results[i] = report
		if report.pass then
			passed += 1
		end
	end
	return { passed = passed, total = #FOUNDATIONS, results = results }
end

-- Select a gameplay-valid spec before any terrain writes. Validation decodes only the chosen
-- candidate (~0.1s in Studio) and is cheap compared with multi-second voxel reconstruction.
-- A deterministic fallback chain preserves seed variety while preventing bad geography from
-- reaching players.
function GeographyService.selectValidSpec(spec: GeoSpec): (GeoSpec, any, boolean, any)
	local initial = GeographyService.validateSpec(spec, 60)
	if initial.pass then
		return spec, initial, false, initial
	end
	for offset = 1, #FOUNDATIONS - 1 do
		local idx = ((spec.foundation - 1 + offset) % #FOUNDATIONS) + 1
		if FOUNDATIONS[idx].retired then
			continue
		end
		local candidate: GeoSpec = {
			foundation = idx,
			rotation = spec.rotation,
			mirror = spec.mirror,
			heightScale = math.min(spec.heightScale, 1.02),
			seed = spec.seed,
		}
		local report = GeographyService.validateSpec(candidate, 60)
		if report.pass then
			return candidate, report, true, initial
		end
	end
	-- fv1 is the regression reference and passes conservative worst-case validation. Use a
	-- neutral orientation/scale only when every deterministic alternative failed.
	local fallback: GeoSpec = {
		foundation = 1,
		rotation = 0,
		mirror = false,
		heightScale = 1,
		seed = spec.seed,
	}
	local report = GeographyService.validateSpec(fallback, 60)
	return fallback, report, true, initial
end

-- Analyze a geographical spec without writing terrain. This is the offline validation path:
-- decode the foundation, build the orientation-aware sampler, and run placement/connectivity
-- analysis. Generation-time terrain writes remain separate so bad geography can be measured
-- or rejected before players pay the cost.
function GeographyService.analyzeSpec(spec: GeoSpec, resolution: number?): any
	local f = FOUNDATIONS[spec.foundation]
	local hf, decodeTime = loadFoundation(f)
	local sampler = orientedSampler(hf, spec)
	local TerrainAnalysis = require(script.Parent.TerrainAnalysis)
	local t = os.clock()
	local analysis = TerrainAnalysis.analyze(sampler, 2450, resolution or 40)
	local anchors = TerrainAnalysis.missionAnchors(analysis)
	return {
		spec = spec,
		foundation = f.id,
		decodeTime = decodeTime,
		analysisTime = os.clock() - t,
		analysis = analysis,
		anchors = anchors,
	}
end

function GeographyService.generate(spec: GeoSpec, opts: any?): GenResult
	local Stats = game:GetService("Stats")
	local memBefore = Stats:GetTotalMemoryUsageMb()
	local t0 = os.clock()

	local selectedSpec, validation, validationFallback, initialValidation = GeographyService.selectValidSpec(spec)
	spec = selectedSpec
	local f = FOUNDATIONS[spec.foundation]
	local hf, decodeTime = loadFoundation(f)
	local sampler = orientedSampler(hf, spec)
	local latticeSampler = orientedLatticeSampler(hf, spec)

	-- clear any prior terrain, then reconstruct
	Terrain:Clear()
	task.wait() -- let the clear flush before writes begin
	local writeStart = os.clock()
	local seaLevel = f.sea and f.sea * spec.heightScale or nil
	if seaLevel then
		workspace:SetAttribute("GF_SeaLevel", seaLevel)
	else
		workspace:SetAttribute("GF_SeaLevel", nil)
	end
	writeFoundationTerrain(sampler, latticeSampler, seaLevel)
	local writeTime = os.clock() - writeStart
	local memAfter = Stats:GetTotalMemoryUsageMb()

	-- structural probes for validation: record heights on a fixed lattice
	local probes = {}
	for px = -2, 2 do
		for pz = -2, 2 do
			local x, z = px * 800, pz * 800
			local hit = workspace:Raycast(Vector3.new(x, 1500, z), Vector3.new(0, -2000, 0))
			table.insert(probes, hit and math.floor(hit.Position.Y + 0.5) or -1)
		end
	end

	local result: GenResult = {
		spec = spec,
		decodeTime = decodeTime,
		writeTime = writeTime,
		totalTime = os.clock() - t0,
		memoryBeforeMb = memBefore,
		memoryAfterMb = memAfter,
		probes = probes,
		validation = validation,
		validationFallback = validationFallback,
	}
	print(string.format(
		"GeographyService: %s rot%d mirror=%s scale=%.3f | decode=%.1fs write=%.1fs total=%.1fs mem=%.0f->%.0fMB",
		f.id, spec.rotation, tostring(spec.mirror), spec.heightScale,
		decodeTime, writeTime, result.totalTime, memBefore, memAfter))
	workspace:SetAttribute("GF_GeoFoundation", f.id)
	workspace:SetAttribute("GF_GeoSeed", spec.seed)
	workspace:SetAttribute("GF_GeoValidationPass", validation.pass == true)
	workspace:SetAttribute("GF_GeoValidationFallback", validationFallback)
	workspace:SetAttribute("GF_GeoDecodeMs", math.floor(decodeTime * 1000 + 0.5))
	workspace:SetAttribute("GF_GeoWriteMs", math.floor(writeTime * 1000 + 0.5))
	workspace:SetAttribute("GF_GeoGenerateMs", math.floor(result.totalTime * 1000 + 0.5))
	workspace:SetAttribute("GF_GeoValidationMs", math.floor((validation.decodeTime + validation.analysisTime) * 1000 + 0.5))
	workspace:SetAttribute("GF_GeoMemoryDeltaMb", math.floor((memAfter - memBefore) * 10 + 0.5) / 10)
	if validationFallback and initialValidation then
		workspace:SetAttribute("GF_GeoRejectedFoundation", initialValidation.foundation)
		workspace:SetAttribute("GF_GeoRejectedReasons", table.concat(initialValidation.reasons or {}, ","))
	else
		workspace:SetAttribute("GF_GeoRejectedFoundation", "")
		workspace:SetAttribute("GF_GeoRejectedReasons", "")
	end

	-- terrain analysis for operation placement (directive section 23): the operation
	-- generator consumes candidate sites, valley floor, high ground positions. At 40 studs
	-- this is only ~15k direct heightfield samples, so resolution is not a meaningful boot
	-- cost; keep the placement semantics unchanged.
	GeographyService.lastSampler = sampler
	GeographyService.lastSpec = spec
	task.spawn(function()
		local ok, err = pcall(function()
			local TerrainAnalysis = require(script.Parent.TerrainAnalysis)
			GeographyService.analysis = TerrainAnalysis.analyze(sampler, 2450, 40)
			if GeographyService.analysis then
				workspace:SetAttribute("GF_GeoAnalyzed", true)
				print(string.format("TerrainAnalysis: %d feasible sites (%d valley, %d high)",
					#GeographyService.analysis.sites, #GeographyService.analysis.valleyFloor, #GeographyService.analysis.highGround))
				-- stage-1 tactical profiles (additive measurement, docs/terrain-rework/10).
				-- incremental across frames; operations generate minutes after boot, so the
				-- spread cost is invisible and placement reads complete profiles.
				local tac = TerrainAnalysis.computeTacticals(GeographyService.analysis, sampler, 80, 6)
				if tac then
					workspace:SetAttribute("GF_GeoTacticals", tac.computed)
					workspace:SetAttribute("GF_GeoTacticalsMs", tac.ms)
					workspace:SetAttribute("GF_GeoTactExposureMean", math.floor(tac.exposureMean * 100 + 0.5) / 100)
					workspace:SetAttribute("GF_GeoTactOverwatchMean", math.floor(tac.overwatchMean * 10 + 0.5) / 10)
					workspace:SetAttribute("GF_GeoTactLanesMean", math.floor(tac.lanesMean * 10 + 0.5) / 10)
					workspace:SetAttribute("GF_GeoTactConcealedFrac", math.floor(tac.concealedFraction * 100 + 0.5) / 100)
					print(string.format("TerrainAnalysis tacticals: %d sites in %dms | exposure %.2f overwatch %.1f lanes %.1f concealed %.2f",
						tac.computed, tac.ms, tac.exposureMean, tac.overwatchMean, tac.lanesMean, tac.concealedFraction))
				end
			end
		end)
		if not ok then warn("TerrainAnalysis failed:", err) end
	end)
	return result
end

GeographyService.lastSampler = nil
GeographyService.lastSpec = nil
GeographyService.analysis = nil

return GeographyService
