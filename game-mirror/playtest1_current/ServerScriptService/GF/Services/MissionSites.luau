--!strict
-- MissionSites: physical construction library for operation objective sites.
-- Representative blockout construction (final art deferred per owner directive): simple
-- block/cylinder parts, dark military materials, cyan/amber energy accents, and no terrain
-- mutation. Structures are placed from live terrain probes so perimeter pieces step with slopes
-- instead of floating as a single rigid layout.

local Workspace = game:GetService("Workspace")

local MissionSites = {}

local TAU = math.pi * 2
local EMBED = 0.42

local METAL_DARK = Color3.fromRGB(42, 44, 52)
local METAL = Color3.fromRGB(56, 60, 70)
local ARMOR = Color3.fromRGB(70, 74, 82)
local CONCRETE = Color3.fromRGB(60, 64, 72)
local SANDBAG = Color3.fromRGB(94, 88, 72)
local CRATE = Color3.fromRGB(82, 76, 60)
local CRATE_DARK = Color3.fromRGB(58, 56, 50)
local CAMO = Color3.fromRGB(54, 66, 56)
local CYAN = Color3.fromRGB(96, 214, 232)
local AMBER = Color3.fromRGB(255, 198, 146)

-- TerrainService is present in the game tree, but keeping the require behind pcall makes this
-- construction library safe to load in isolation. Its sampler is only a fallback there; the
-- raycasts below intentionally use the same real-terrain-first contract.
local TerrainService: any = nil
do
	local ok, service = pcall(function()
		return require(script.Parent.TerrainService)
	end)
	if ok then
		TerrainService = service
	end
end

local ArtService: any = nil
do
	local ok, service = pcall(function()
		return require(script.Parent.ArtService)
	end)
	if ok then
		ArtService = service
	end
end

-- Authored kit placement: pieces go through ArtService.placeKit (bottom pivot, baked palette
-- preserved, never reskinned) with height-driven uniform scaling. Returns true when a piece
-- was placed; every caller keeps its blockout part as the fallback when it returns false.
local function kit(ids: { string }, x: number, y: number, z: number, yaw: number, height: number, parent: Instance, sink: number?): boolean
	if not ArtService or type(ArtService.firstExists) ~= "function" or type(ArtService.placeKit) ~= "function" then
		return false
	end
	local id = ArtService.firstExists(ids)
	if not id then
		return false
	end
	return ArtService.placeKit(id, Vector3.new(x, y, z), {
		yaw = yaw,
		height = height,
		parent = parent,
		sink = sink,
	}) ~= nil
end

local function kitMeasure(ids: { string }): Vector3?
	if not ArtService or type(ArtService.firstExists) ~= "function" or type(ArtService.measure) ~= "function" then
		return nil
	end
	local id = ArtService.firstExists(ids)
	if not id or string.sub(id :: string, 1, 4) ~= "Kit_" then
		return nil
	end
	return ArtService.measure(id :: string)
end

local fallbackGroundY = 0

local function ground(x: number, z: number): number
	if TerrainService and type(TerrainService.groundSurface) == "function" then
		local ok, result = pcall(function()
			return TerrainService.groundSurface(x, z)
		end)
		if ok and type(result) == "number" then
			return result
		end
	end

	local terrainParams = RaycastParams.new()
	terrainParams.FilterType = Enum.RaycastFilterType.Include
	terrainParams.FilterDescendantsInstances = { Workspace.Terrain }
	terrainParams.IgnoreWater = true
	local terrainHit = Workspace:Raycast(Vector3.new(x, 1600, z), Vector3.new(0, -2400, 0), terrainParams)
	if terrainHit then
		return terrainHit.Position.Y
	end

	-- Non-terrain fallback for isolated test places/baseplates. Mission-site parts are parented
	-- only after construction, so this raycast cannot mistake the site currently being built for ground.
	local worldParams = RaycastParams.new()
	worldParams.FilterType = Enum.RaycastFilterType.Exclude
	worldParams.FilterDescendantsInstances = {}
	worldParams.IgnoreWater = true
	local worldHit = Workspace:Raycast(Vector3.new(x, 1600, z), Vector3.new(0, -2400, 0), worldParams)
	if worldHit then
		return worldHit.Position.Y
	end
	return fallbackGroundY
end

-- Rotate a local x/z offset with the same yaw transform used for part CFrames, so positions
-- and orientations stay consistent for rotated sites.
local function rotateXZ(lx: number, lz: number, yaw: number): (number, number)
	local rotated = CFrame.Angles(0, yaw, 0) * Vector3.new(lx, 0, lz)
	return rotated.X, rotated.Z
end

local function localXZ(center: Vector3, yaw: number, lx: number, lz: number): (number, number)
	local rx, rz = rotateXZ(lx, lz, yaw)
	return center.X + rx, center.Z + rz
end

-- Yaw that makes a part's local +X axis point along direction (dx, dz).
local function yawForXDirection(dx: number, dz: number): number
	return math.atan2(-dz, dx)
end

-- Yaw that makes a part's local +Z axis point along direction (dx, dz).
local function yawForZDirection(dx: number, dz: number): number
	return math.atan2(dx, dz)
end

local function tangentYaw(center: Vector3, siteYaw: number, lx: number, lz: number): number
	local rx, rz = rotateXZ(lx, lz, siteYaw)
	local mag = math.sqrt(rx * rx + rz * rz)
	if mag < 0.001 then
		return siteYaw
	end
	return yawForXDirection(-rz / mag, rx / mag)
end

local function angleDelta(a: number, b: number): number
	return math.atan2(math.sin(a - b), math.cos(a - b))
end

local function mkPart(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material, canCollide: boolean?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material
	p.Anchored = true
	if canCollide == nil then
		p.CanCollide = true
	else
		p.CanCollide = canCollide
	end
	if canCollide == false then
		p.CanQuery = false
	end
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function partAtWorld(parent: Instance, x: number, y: number, z: number, size: Vector3, orientation: number, name: string, color: Color3, material: Enum.Material, canCollide: boolean?): Part
	return mkPart(parent, name, size, CFrame.new(x, y, z) * CFrame.Angles(0, orientation, 0), color, material, canCollide)
end

local function partAtLocal(parent: Instance, center: Vector3, siteYaw: number, lx: number, lz: number, y: number, size: Vector3, orientation: number, name: string, color: Color3, material: Enum.Material, canCollide: boolean?): Part
	local wx, wz = localXZ(center, siteYaw, lx, lz)
	return partAtWorld(parent, wx, y, wz, size, orientation, name, color, material, canCollide)
end

-- Places the underside of a part EMBED studs into the terrain at its centre. Small modular
-- pieces therefore remain grounded on slopes; thin pads may receive a small positive lift.
local function partOnGround(parent: Instance, center: Vector3, siteYaw: number, lx: number, lz: number, size: Vector3, orientation: number, name: string, color: Color3, material: Enum.Material, canCollide: boolean?, lift: number?): Part
	local wx, wz = localXZ(center, siteYaw, lx, lz)
	local gy = ground(wx, wz)
	local y = gy + size.Y * 0.5 - EMBED + (lift or 0)
	return partAtWorld(parent, wx, y, wz, size, orientation, name, color, material, canCollide)
end

-- Vertical support whose bottom is embedded in the local terrain and whose top reaches a
-- requested world Y. Used under flat landing pads without flattening or otherwise editing terrain.
local function supportUnder(parent: Instance, center: Vector3, siteYaw: number, lx: number, lz: number, topY: number, sizeX: number, sizeZ: number, orientation: number, name: string, color: Color3, material: Enum.Material): Part
	local wx, wz = localXZ(center, siteYaw, lx, lz)
	local gy = ground(wx, wz)
	local bottom = gy - EMBED
	local height = math.max(0.8, topY - bottom)
	local y = bottom + height * 0.5
	return partAtWorld(parent, wx, y, wz, Vector3.new(sizeX, height, sizeZ), orientation, name, color, material, true)
end

local function addPointLight(part: BasePart, color: Color3, range: number, brightness: number)
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = range
	light.Brightness = brightness
	light.Shadows = false
	light.Parent = part
end

type Entrance = {
	angle: number,
	width: number,
}

-- ============ spawn markers (stamp stage B) ============
-- Defensive positions emit first-class markers as they are built: the construction knows
-- where its own defenses are, the garrison spawner should never have to guess. Markers are
-- invisible non-colliding parts carrying role + facing-direction data; OperationService reads
-- them to place defenders AT the fortifications instead of on a ring around the site centre.
local function addSpawnMarker(parent: Instance, x: number, y: number, z: number, faceX: number, faceZ: number, role: string)
	local mag = math.sqrt(faceX * faceX + faceZ * faceZ)
	if mag < 0.001 then
		faceX, faceZ, mag = 0, 1, 1
	end
	local marker = Instance.new("Part")
	marker.Name = "SpawnMarker_" .. role
	marker.Size = Vector3.new(1, 1, 1)
	marker.Position = Vector3.new(x, y, z)
	marker.Anchored = true
	marker.CanCollide = false
	marker.CanQuery = false
	marker.Transparency = 1
	marker:SetAttribute("GFSpawnMarker", true)
	marker:SetAttribute("Role", role)
	marker:SetAttribute("FacingX", faceX / mag)
	marker:SetAttribute("FacingZ", faceZ / mag)
	marker.Parent = parent
	return marker
end

-- outward-facing direction for a local-frame position: from site centre through (lx, lz),
-- rotated into the world frame so markers stay correct under stage-A orientation.
local function outwardFacing(center: Vector3, siteYaw: number, lx: number, lz: number): (number, number)
	local rx, rz = rotateXZ(lx, lz, siteYaw)
	local mag = math.sqrt(rx * rx + rz * rz)
	if mag < 0.001 then
		return 0, 1
	end
	return rx / mag, rz / mag
end

-- Fixed-arc perimeter wall. Entrances are true omissions in the ring; the extra half-segment
-- margin prevents adjacent wall ends from encroaching into the opening.
local function addWallRing(parent: Instance, center: Vector3, siteYaw: number, radius: number, height: number, thickness: number, segmentCount: number, entrances: { Entrance }, namePrefix: string): number
	local segmentAngle = TAU / segmentCount
	local segmentLength = TAU * radius / segmentCount + 0.45
	local written = 0
	local blocked: { boolean } = {}
	for i = 0, segmentCount - 1 do
		local angle = i * segmentAngle
		for _, entrance in ipairs(entrances) do
			local threshold = entrance.width / (2 * radius) + segmentAngle * 1.05
			if math.abs(angleDelta(angle, entrance.angle)) < threshold then
				blocked[i] = true
				break
			end
		end
	end

	-- stage B: every entrance is a gate position — one sentry holds the inside of each opening
	-- facing out along the approach direction. Emitted for kit and blockout rings alike.
	for _, entrance in ipairs(entrances) do
		local ux, uz = math.cos(entrance.angle), math.sin(entrance.angle)
		local mx, mz = localXZ(center, siteYaw, ux * (radius - 6), uz * (radius - 6))
		local fx, fz = outwardFacing(center, siteYaw, ux * radius, uz * radius)
		addSpawnMarker(parent, mx, ground(mx, mz), mz, fx, fz, "gate")
	end

	-- Authored masonry: contiguous non-entrance arcs are chained edge-to-edge with measured
	-- wall pieces, uniformly scaled so each arc closes exactly. Height stays the gameplay
	-- contract; the per-arc length fit wobbles height by only a few percent. Wraparound merges
	-- a trailing run into a leading one, same as the outpost ring.
	local wallSize = kitMeasure({ "Kit_Ascendancy_Wall" })
	if wallSize and wallSize.Y > 0.01 then
		local nativeLen = math.max(wallSize.X, wallSize.Z)
		local lenAxisX = wallSize.X >= wallSize.Z
		local lenAtHeight = nativeLen * (height / wallSize.Y)
		local runs: { { number } } = {}
		local run: { number } = {}
		for i = 0, segmentCount - 1 do
			if not blocked[i] then
				table.insert(run, i)
			elseif #run > 0 then
				table.insert(runs, run)
				run = {}
			end
		end
		if #run > 0 then
			if #runs > 0 and not blocked[0] then
				local merged = table.clone(run)
				for _, s in ipairs(runs[1]) do
					table.insert(merged, s)
				end
				runs[1] = merged
			else
				table.insert(runs, run)
			end
		end
		for _, segs in ipairs(runs) do
			local arcSpan = #segs * segmentAngle
			local arcLen = arcSpan * radius
			local nPieces = math.max(1, math.round(arcLen / lenAtHeight))
			local fitLen = arcLen / nPieces
			local fitFactor = fitLen / lenAtHeight
			local pieceH = height * fitFactor
			local startAng = segs[1] * segmentAngle - segmentAngle * 0.5
			for j = 1, nPieces do
				local theta = startAng + (j - 0.5) / nPieces * arcSpan
				local lx = math.cos(theta) * radius
				local lz = math.sin(theta) * radius
				local wx, wz = localXZ(center, siteYaw, lx, lz)
				local tangent = tangentYaw(center, siteYaw, lx, lz)
				local yaw = if lenAxisX then tangent else tangent + math.pi * 0.5
				if kit({ "Kit_Ascendancy_Wall" }, wx, ground(wx, wz), wz, yaw, pieceH, parent) then
					written += 1
				end
			end
		end
		return written
	end

	for i = 0, segmentCount - 1 do
		if not blocked[i] then
			local angle = i * segmentAngle
			local lx = math.cos(angle) * radius
			local lz = math.sin(angle) * radius
			local orientation = tangentYaw(center, siteYaw, lx, lz)
			partOnGround(parent, center, siteYaw, lx, lz, Vector3.new(segmentLength, height, thickness), orientation, namePrefix .. tostring(i), ARMOR, Enum.Material.Concrete, true)
			written += 1
		end
	end
	return written
end

-- Three-piece shallow sandbag arc. The centre bag is tangent to the site radius and the flank
-- bags turn back slightly, producing real infantry cover facing away from the installation.
local function addSandbagNest(parent: Instance, center: Vector3, siteYaw: number, angle: number, radius: number, index: number)
	local ux = math.cos(angle)
	local uz = math.sin(angle)
	local tx = -uz
	local tz = ux
	local rtx, rtz = rotateXZ(tx, tz, siteYaw)
	local baseOrientation = yawForXDirection(rtx, rtz)

	local lx = ux * radius
	local lz = uz * radius
	-- Authored barricades stand in for the bag line when installed; same tangent layout, same
	-- cover heights, so the defensive readability of the nest is unchanged.
	local centerWx, centerWz = localXZ(center, siteYaw, lx, lz)
	if not kit({ "Kit_Ascendancy_Barricade", "AscendancyBarricade" }, centerWx, ground(centerWx, centerWz), centerWz, baseOrientation, 1.8, parent) then
		partOnGround(parent, center, siteYaw, lx, lz, Vector3.new(5.6, 1.8, 1.3), baseOrientation, "Sandbag" .. index .. "C", SANDBAG, Enum.Material.Fabric, true)
	end

	for _, side in ipairs({ -1, 1 }) do
		local sideLx = ux * (radius - 1.1) + tx * side * 3.1
		local sideLz = uz * (radius - 1.1) + tz * side * 3.1
		local orientation = baseOrientation + side * math.rad(28)
		local sideWx, sideWz = localXZ(center, siteYaw, sideLx, sideLz)
		if not kit({ "Kit_Ascendancy_Barricade", "AscendancyBarricade" }, sideWx, ground(sideWx, sideWz), sideWz, orientation, 1.75, parent) then
			partOnGround(parent, center, siteYaw, sideLx, sideLz, Vector3.new(4.4, 1.75, 1.25), orientation, "Sandbag" .. index .. (side < 0 and "L" or "R"), SANDBAG, Enum.Material.Fabric, true)
		end
	end

	-- stage B: the nest is a fighting position — defender stands behind the bags facing out.
	local mx, mz = localXZ(center, siteYaw, ux * (radius - 2.6), uz * (radius - 2.6))
	local fx, fz = outwardFacing(center, siteYaw, lx, lz)
	addSpawnMarker(parent, mx, ground(mx, mz), mz, fx, fz, "nest")
end

local function addSingleSandbag(parent: Instance, center: Vector3, siteYaw: number, angle: number, radius: number, name: string)
	local lx = math.cos(angle) * radius
	local lz = math.sin(angle) * radius
	-- stage B: emit before the kit/blockout branch so the position is manned either way.
	local ux, uz = math.cos(angle), math.sin(angle)
	local mx, mz = localXZ(center, siteYaw, ux * (radius - 2.6), uz * (radius - 2.6))
	local fx, fz = outwardFacing(center, siteYaw, ux * radius, uz * radius)
	addSpawnMarker(parent, mx, ground(mx, mz), mz, fx, fz, "nest")
	local orientation = tangentYaw(center, siteYaw, lx, lz)
	local wx, wz = localXZ(center, siteYaw, lx, lz)
	if kit({ "Kit_Ascendancy_Barricade", "AscendancyBarricade" }, wx, ground(wx, wz), wz, orientation, 1.8, parent) then
		return
	end
	partOnGround(parent, center, siteYaw, lx, lz, Vector3.new(5.5, 1.8, 1.35), orientation, name, SANDBAG, Enum.Material.Fabric, true)
end

-- Alarm beacon (stamp stage G): the physical voice of the installation. A destructible
-- subobjective — shoot it out before the assault and the site cannot call reinforcements.
-- Returns the alarm core part so the operation runtime can track live/disabled state.
local function addAlarmBeacon(parent: Instance, center: Vector3, siteYaw: number, lx: number, lz: number, name: string): BasePart
	local wx, wz = localXZ(center, siteYaw, lx, lz)
	local gy = ground(wx, wz)
	-- Blockout only, deliberately: the beacon is interactive — it needs a known, aim-able
	-- damageable core, which an arbitrary authored piece cannot contract for. An authored
	-- beacon with a designated core is stage-D vocabulary work.
	partAtWorld(parent, wx, gy + 0.4, wz, Vector3.new(3.2, 1.6, 3.2), siteYaw, name .. "Base", CONCRETE, Enum.Material.Concrete, true)
	partAtWorld(parent, wx, gy + 3.6, wz, Vector3.new(0.9, 5.2, 0.9), siteYaw, name .. "Mast", METAL_DARK, Enum.Material.Metal, true)
	local core = partAtWorld(parent, wx, gy + 6.6, wz, Vector3.new(2.3, 1.7, 2.3), siteYaw, name, AMBER, Enum.Material.Neon, false)
	addPointLight(core, AMBER, 18, 1.4)
	core:SetAttribute("GFStructure", true)
	core:SetAttribute("GFIntegrityMax", 240)
	core:SetAttribute("GFIntegrity", 240)
	core:SetAttribute("GFAlarm", true)
	return core
end

-- Interaction terminal pair: the named pedestal carries the interaction contract; the thin neon
-- screen is decorative and nonblocking. lift lets a terminal stand on a prepared dais/pad.
local function addTerminal(parent: Instance, center: Vector3, siteYaw: number, lx: number, lz: number, facingYaw: number, terminalName: string, interact: string, prompt: string, lift: number?): Part
	local wx, wz = localXZ(center, siteYaw, lx, lz)
	local gy = ground(wx, wz)
	local baseLift = lift or 0
	local orientation = siteYaw + facingYaw
	local height = 2.8
	local terminalY = gy + height * 0.5 - EMBED + baseLift
	local terminal = partAtWorld(parent, wx, terminalY, wz, Vector3.new(2.45, height, 1.45), orientation, terminalName, METAL_DARK, Enum.Material.Metal, true)
	terminal:SetAttribute("GFInteract", interact)
	terminal:SetAttribute("InteractPrompt", prompt)

	local fx, fz = rotateXZ(0, 0.82, orientation)
	partAtWorld(parent, wx + fx, gy + 1.82 + baseLift, wz + fz, Vector3.new(1.85, 1.08, 0.16), orientation, terminalName .. "Screen", CYAN, Enum.Material.Neon, false)

	-- stage B: the terminal is crewed — guard stands just off it, facing outward from centre.
	local ofx, ofz = outwardFacing(center, siteYaw, lx, lz)
	local gx, gz = localXZ(center, siteYaw, lx, lz)
	addSpawnMarker(parent, gx + ofx * 2.5, gy, gz + ofz * 2.5, ofx, ofz, "terminal")
	return terminal
end

local function crateStack(parent: Instance, center: Vector3, siteYaw: number, lx: number, lz: number, levels: number, size: Vector3, crateYaw: number, name: string)
	local wx, wz = localXZ(center, siteYaw, lx, lz)
	local gy = ground(wx, wz)
	for level = 0, levels - 1 do
		-- Authored crates stack on the same layout; bottom pivots sit at each level's base.
		if kit({ "Kit_Ascendancy_Crate", "Kit_Human_Crate", "HumanCrate" }, wx, gy + level * (size.Y - 0.12), wz, siteYaw + crateYaw, size.Y, parent, 0.05) then
			continue
		end
		local y = gy + size.Y * 0.5 - EMBED + level * (size.Y - 0.12)
		local color = CRATE_DARK
		if level % 2 == 0 then
			color = CRATE
		end
		partAtWorld(parent, wx, y, wz, size, siteYaw + crateYaw, name .. tostring(level + 1), color, Enum.Material.WoodPlanks, true)
	end
end

local function newSiteModel(siteType: string, position: Vector3): Model
	local model = Instance.new("Model")
	model.Name = "MissionSite_" .. siteType
	model:SetAttribute("GFMissionSite", true)
	model:SetAttribute("SiteType", siteType)
	model:SetAttribute("SitePosition", position)
	return model
end

local function finishSite(model: Model, parent: Instance, primaryPart: BasePart?): Model
	local partCount = 0
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			partCount += 1
		end
	end
	model:SetAttribute("SitePartCount", partCount)
	model.PrimaryPart = primaryPart
	model.Parent = parent
	return model
end

local function addWatchtower(parent: Instance, center: Vector3, siteYaw: number, angle: number, radius: number, index: number)
	local lx = math.cos(angle) * radius
	local lz = math.sin(angle) * radius
	local wx, wz = localXZ(center, siteYaw, lx, lz)
	local gy = ground(wx, wz)
	-- stage B: towers are overwatch positions. Structures have no climbable interiors yet, so
	-- the marksman holds the tower foot covering the same arc — the position still reads as
	-- "that tower's sector" and gains the shaft as backstop cover. Emit before the kit branch.
	local ux, uz = math.cos(angle), math.sin(angle)
	local mx, mz = localXZ(center, siteYaw, ux * (radius - 4.5), uz * (radius - 4.5))
	local ofx, ofz = outwardFacing(center, siteYaw, lx, lz)
	addSpawnMarker(parent, mx, ground(mx, mz), mz, ofx, ofz, "tower")
	-- Authored tower replaces the five-part blockout stack when installed; the blockout roofline
	-- sits at gy+13.7 so the piece is scaled to a 14-stud silhouette.
	if kit({ "Kit_Ascendancy_Tower", "AscendancyWatchtower" }, wx, gy, wz, siteYaw, 14, parent) then
		return
	end
	partAtWorld(parent, wx, gy + 0.53, wz, Vector3.new(7, 1.9, 7), siteYaw, "WatchtowerBase" .. index, CONCRETE, Enum.Material.Concrete, true)
	partAtWorld(parent, wx, gy + 7.3, wz, Vector3.new(3.8, 12, 3.8), siteYaw, "WatchtowerShaft" .. index, METAL_DARK, Enum.Material.Metal, true)
	partAtWorld(parent, wx, gy + 9.7, wz, Vector3.new(8.2, 0.8, 8.2), siteYaw, "WatchtowerDeck" .. index, METAL, Enum.Material.DiamondPlate, true)
	partAtWorld(parent, wx, gy + 13.1, wz, Vector3.new(8.8, 0.7, 8.8), siteYaw, "WatchtowerRoof" .. index, METAL_DARK, Enum.Material.Metal, true)
	partAtWorld(parent, wx, gy + 13.95, wz, Vector3.new(1.1, 1.0, 1.1), siteYaw, "WatchtowerLamp" .. index, AMBER, Enum.Material.Neon, false)
end

local function buildStronghold(position: Vector3, siteYaw: number, parent: Instance, rng: Random?): Model
	local model = newSiteModel("stronghold", position)
	model:SetAttribute("FootprintRadius", 85)

	-- stage E parameterized generation: the stronghold is a FAMILY, not a stamp. Same seed
	-- reproduces the same fortress exactly (validation depends on it); different seeds vary
	-- the wall radius, nest count and angles, tower count, and clutter — the layout grammar
	-- holds while the silhouette and defensive texture change per operation.
	local function roll(lo: number, hi: number): number
		if rng then
			return rng:NextNumber(lo, hi)
		end
		return (lo + hi) * 0.5
	end
	local function rollInt(lo: number, hi: number): number
		if rng then
			return rng:NextInteger(lo, hi)
		end
		return math.floor((lo + hi) / 2)
	end

	-- Perimeter ring; the three gates echo command_stronghold's south/diagonal approach
	-- sockets. Ring segments are individually terrain-settled, so the wall steps with slopes.
	-- Gate angles jitter per seed: the fortress never presents the same face twice.
	local entrances: { Entrance } = {
		{ angle = math.rad(90) + math.rad(roll(-9, 9)), width = 14 },
		{ angle = math.rad(225) + math.rad(roll(-12, 12)), width = 11 },
		{ angle = math.rad(315) + math.rad(roll(-12, 12)), width = 11 },
	}
	local wallRadius = roll(62, 70)
	addWallRing(model, position, siteYaw, wallRadius, 5.4, 2.2, 48, entrances, "WallSegment")

	-- Gate posts form explicit clear widths: inner faces are exactly entrance.width studs apart,
	-- comfortably above the 8-stud player/enemy minimum even though the omitted ring arc is wider.
	for gateIndex, entrance in ipairs(entrances) do
		local ux = math.cos(entrance.angle)
		local uz = math.sin(entrance.angle)
		local tx = -uz
		local tz = ux
		local rtx, rtz = rotateXZ(tx, tz, siteYaw)
		local orientation = yawForXDirection(rtx, rtz)
		local postTop = 0
		for _, side in ipairs({ -1, 1 }) do
			local tangentOffset = side * (entrance.width * 0.5 + 1.1)
			local lx = ux * wallRadius + tx * tangentOffset
			local lz = uz * wallRadius + tz * tangentOffset
			local postWx, postWz = localXZ(position, siteYaw, lx, lz)
			postTop = math.max(postTop, ground(postWx, postWz))
			if not kit({ "Kit_Ascendancy_Pier" }, postWx, ground(postWx, postWz), postWz, orientation, 6.2, model) then
				partOnGround(model, position, siteYaw, lx, lz, Vector3.new(2.2, 6.2, 2.2), orientation, "GatePost" .. gateIndex .. (side < 0 and "L" or "R"), METAL_DARK, Enum.Material.Metal, true)
			end
		end
		-- stage D gate vocabulary: the overhead lintel is what makes a gap in the wall read as
		-- a GATE at battlefield range. Spans post-inner-face to post-inner-face along the
		-- tangent, one violet glow strip — the Ascendancy accent line marks the way in.
		local lintelLen = entrance.width + 4.4
		local lx = ux * wallRadius
		local lz = uz * wallRadius
		local lwx, lwz = localXZ(position, siteYaw, lx, lz)
		local spanX, spanZ = rotateXZ(1, 0, orientation)
		local lintelCenter = Vector3.new(lwx, postTop + 6.55, lwz)
		local lintel = partAtWorld(model, lintelCenter.X, lintelCenter.Y, lintelCenter.Z, Vector3.new(lintelLen, 1.1, 2.6), orientation, "GateLintel" .. gateIndex, METAL_DARK, Enum.Material.Metal, true)
		partAtWorld(model, lintelCenter.X, lintelCenter.Y - 0.68, lintelCenter.Z, Vector3.new(lintelLen * 0.72, 0.28, 0.24), orientation, "GateGlow" .. gateIndex, AMBER, Enum.Material.Neon, false)
	end

	-- Defensive nests inside the wall: count and placement vary per seed, jittered off the
	-- base lattice but kept inside the ring and clear of the approach lanes by construction.
	local nestBase = { 35, 65, 125, 165, 200, 260, 340, 100 }
	local nestCount = rollInt(5, 8)
	for index = 1, nestCount do
		local angle = math.rad(nestBase[index] + roll(-9, 9))
		addSandbagNest(model, position, siteYaw, angle, wallRadius - roll(14, 18), index)
	end

	-- Perimeter watchtowers: three or four, rotated off the gate centre-lines so they flank
	-- rather than plug approaches; the missing tower is the seed's silhouette signature.
	local towerBase = { 0, 135, 180, 270 }
	local towerCount = rollInt(3, 4)
	for index = 1, towerCount do
		addWatchtower(model, position, siteYaw, math.rad(towerBase[index] + roll(-8, 8)), wallRadius + 8, index)
	end

	-- Tiered central keep. The keep is offset toward the rear, leaving a readable capture court
	-- on the south/entrance side while retaining a central fortress silhouette.
	local keepLx = 0
	local keepLz = -9
	local keepX, keepZ = localXZ(position, siteYaw, keepLx, keepLz)
	local keepGround = ground(keepX, keepZ)
	partAtLocal(model, position, siteYaw, keepLx, keepLz, keepGround + 3.6, Vector3.new(26, 8, 18), siteYaw, "KeepBase", METAL, Enum.Material.Concrete, true)
	partAtLocal(model, position, siteYaw, keepLx, keepLz, keepGround + 10.4, Vector3.new(18, 6, 13), siteYaw, "KeepMid", ARMOR, Enum.Material.Metal, true)
	partAtLocal(model, position, siteYaw, keepLx, keepLz, keepGround + 15.7, Vector3.new(11, 5, 8), siteYaw, "KeepTop", METAL_DARK, Enum.Material.DiamondPlate, true)

	-- Grounded corner buttresses visually pin the large keep into uneven terrain.
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			partOnGround(model, position, siteYaw, keepLx + sx * 11, keepLz + sz * 7, Vector3.new(3.2, 3.2, 3.2), siteYaw, "KeepButtress", CONCRETE, Enum.Material.Concrete, true)
		end
	end

	-- Battlements and front-door detailing make the tiered blockout readable at battlefield range.
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			partAtLocal(model, position, siteYaw, keepLx + sx * 4.2, keepLz + sz * 2.8, keepGround + 18.9, Vector3.new(2, 1.4, 2), siteYaw, "KeepBattlement", ARMOR, Enum.Material.Metal, true)
		end
	end
	partAtLocal(model, position, siteYaw, 0, 0.28, keepGround + 2.3, Vector3.new(5.2, 4.8, 0.5), siteYaw, "KeepDoor", METAL_DARK, Enum.Material.Metal, false)
	partAtLocal(model, position, siteYaw, 0, 0.58, keepGround + 5.15, Vector3.new(4.8, 0.35, 0.18), siteYaw, "KeepDoorLight", CYAN, Enum.Material.Neon, false)

	-- Communications mast rising from the top tier.
	partAtLocal(model, position, siteYaw, keepLx, keepLz, keepGround + 19.0, Vector3.new(2.2, 1.6, 2.2), siteYaw, "CommMastBase", ARMOR, Enum.Material.Metal, true)
	partAtLocal(model, position, siteYaw, keepLx, keepLz, keepGround + 27.1, Vector3.new(1.0, 15.0, 1.0), siteYaw, "CommMast", METAL_DARK, Enum.Material.Metal, true)
	local mastTip = partAtLocal(model, position, siteYaw, keepLx, keepLz, keepGround + 34.9, Vector3.new(1.8, 1.8, 1.8), siteYaw, "CommMastTip", CYAN, Enum.Material.Neon, false)
	addPointLight(mastTip, CYAN, 28, 1.2)

	-- Capture dais and console in the open court. The console itself is the model PrimaryPart.
	partOnGround(model, position, siteYaw, 0, 8, Vector3.new(7.5, 0.7, 7.5), siteYaw, "CaptureDais", METAL, Enum.Material.DiamondPlate, true, 0.15)
	local console = addTerminal(model, position, siteYaw, 0, 8, 0, "CaptureConsole", "CaptureConsole", "Secure the stronghold", 0.85)

	-- Interior supply clutter, arranged away from firing lanes and the capture console.
	crateStack(model, position, siteYaw, -20 + roll(-3, 3), 4 + roll(-3, 3), rollInt(1, 2), Vector3.new(2.7, 2.2, 2.5), 0.2, "StrongholdCrateA")
	crateStack(model, position, siteYaw, 21 + roll(-3, 3), -2 + roll(-3, 3), rollInt(1, 2), Vector3.new(2.5, 2.0, 2.4), -0.35, "StrongholdCrateB")
	crateStack(model, position, siteYaw, -15 + roll(-3, 3), -21 + roll(-3, 3), 1, Vector3.new(3.0, 2.3, 2.6), 0.55, "StrongholdCrateC")
	crateStack(model, position, siteYaw, 16 + roll(-3, 3), -20 + roll(-3, 3), 1, Vector3.new(2.4, 2.0, 2.4), -0.2, "StrongholdCrateD")

	-- stage G: two alarm beacons — one forward covering the main-gate arc, one rear. Shooting
	-- out both silences the fortress; either one alone can still call for help.
	addAlarmBeacon(model, position, siteYaw, 0, 14, "AlarmBeaconMain")
	addAlarmBeacon(model, position, siteYaw, -26, -6, "AlarmBeaconRear")

	return finishSite(model, parent, console)
end

local function buildShieldGenerator(position: Vector3, siteYaw: number, parent: Instance): Model
	local model = newSiteModel("shield_generator", position)
	model:SetAttribute("FootprintRadius", 30)
	local gy = ground(position.X, position.Z)

	partOnGround(model, position, siteYaw, 0, 0, Vector3.new(12, 0.7, 12), siteYaw, "EmitterPad", METAL, Enum.Material.DiamondPlate, true, 0.15)
	partAtLocal(model, position, siteYaw, 0, 0, gy + 0.83, Vector3.new(8, 2.5, 8), siteYaw, "EmitterBase", METAL, Enum.Material.Concrete, true)
	-- Authored pier stands in for the emitter tower shaft; the destructible core and frame
	-- rails above it are untouched either way.
	if not kit({ "Kit_Ascendancy_Pier" }, position.X, gy + 2.0, position.Z, siteYaw, 8.5, model) then
		partAtLocal(model, position, siteYaw, 0, 0, gy + 6.15, Vector3.new(3.8, 8.5, 3.8), siteYaw, "EmitterTower", ARMOR, Enum.Material.Metal, true)
	end

	-- Visible destructible emitter core. Corner rails frame it without hiding the cyan volume.
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			partAtLocal(model, position, siteYaw, sx * 2.1, sz * 2.1, gy + 11.6, Vector3.new(0.55, 6.2, 0.55), siteYaw, "EmitterFrame", METAL_DARK, Enum.Material.Metal, true)
		end
	end
	local core = partAtLocal(model, position, siteYaw, 0, 0, gy + 11.8, Vector3.new(3.4, 3.4, 3.4), siteYaw, "EmitterCore", CYAN, Enum.Material.Neon, true)
	core:SetAttribute("GFStructure", true)
	core:SetAttribute("GFIntegrity", 400)
	core:SetAttribute("GFIntegrityMax", 400)
	addPointLight(core, CYAN, 24, 1.5)
	partAtLocal(model, position, siteYaw, 0, 0, gy + 14.9, Vector3.new(5.2, 0.8, 5.2), siteYaw, "EmitterCrown", METAL_DARK, Enum.Material.Metal, true)

	-- Three radial power conduit runs with junction boxes at their ends.
	for index, angle in ipairs({ math.rad(20), math.rad(140), math.rad(260) }) do
		local ux = math.cos(angle)
		local uz = math.sin(angle)
		local rx, rz = rotateXZ(ux, uz, siteYaw)
		local conduitYaw = yawForZDirection(rx, rz)
		partOnGround(model, position, siteYaw, ux * 7.2, uz * 7.2, Vector3.new(1.1, 0.55, 8.0), conduitYaw, "PowerConduit" .. index, METAL_DARK, Enum.Material.Metal, true, 0.25)
		partOnGround(model, position, siteYaw, ux * 12.5, uz * 12.5, Vector3.new(2.0, 1.6, 2.0), siteYaw, "ConduitJunction" .. index, ARMOR, Enum.Material.Metal, true)
	end

	-- Light defense: three sandbags plus four low perimeter barriers.
	for index, angle in ipairs({ math.rad(55), math.rad(175), math.rad(295) }) do
		addSingleSandbag(model, position, siteYaw, angle, 15, "ShieldSandbag" .. index)
	end
	for index, angle in ipairs({ math.rad(0), math.rad(90), math.rad(180), math.rad(270) }) do
		local lx = math.cos(angle) * 18
		local lz = math.sin(angle) * 18
		partOnGround(model, position, siteYaw, lx, lz, Vector3.new(5.0, 1.5, 1.1), tangentYaw(position, siteYaw, lx, lz), "ShieldBarrier" .. index, ARMOR, Enum.Material.Concrete, true)
	end
	crateStack(model, position, siteYaw, -8, 7, 2, Vector3.new(2.2, 1.8, 2.1), 0.3, "MaintenanceCrate")

	addAlarmBeacon(model, position, siteYaw, 9, -6, "AlarmBeacon")

	return finishSite(model, parent, core)
end

local function buildCommsRelay(position: Vector3, siteYaw: number, parent: Instance): Model
	local model = newSiteModel("comms_relay", position)
	model:SetAttribute("FootprintRadius", 35)
	local gy = ground(position.X, position.Z)

	partOnGround(model, position, siteYaw, 0, 0, Vector3.new(11, 0.7, 11), siteYaw, "RelayPad", METAL, Enum.Material.DiamondPlate, true, 0.15)
	partAtLocal(model, position, siteYaw, 0, 0, gy + 0.78, Vector3.new(6, 2.4, 6), siteYaw, "RelayBase", METAL, Enum.Material.Concrete, true)
	partAtLocal(model, position, siteYaw, 0, 0, gy + 7.3, Vector3.new(2.6, 11, 2.6), siteYaw, "RelayMastLower", ARMOR, Enum.Material.Metal, true)
	partAtLocal(model, position, siteYaw, 0, 0, gy + 15.4, Vector3.new(1.7, 7, 1.7), siteYaw, "RelayMastUpper", METAL_DARK, Enum.Material.Metal, true)
	partAtLocal(model, position, siteYaw, 0, 0, gy + 14.5, Vector3.new(5.0, 0.45, 0.45), siteYaw, "RelayCrossarmA", METAL_DARK, Enum.Material.Metal, true)
	partAtLocal(model, position, siteYaw, 0, 0, gy + 17.2, Vector3.new(4.0, 0.45, 0.45), siteYaw + math.pi * 0.5, "RelayCrossarmB", METAL_DARK, Enum.Material.Metal, true)

	local dish = partAtLocal(model, position, siteYaw, 1.8, -0.4, gy + 16.2, Vector3.new(0.8, 7.0, 7.0), siteYaw + math.pi * 0.5, "RelayDish", ARMOR, Enum.Material.Metal, true)
	dish.Shape = Enum.PartType.Cylinder
	dish.CFrame = dish.CFrame * CFrame.Angles(0, 0, math.rad(14))
	local beacon = partAtLocal(model, position, siteYaw, 0, 0, gy + 19.6, Vector3.new(1.3, 1.3, 1.3), siteYaw, "RelayBeacon", CYAN, Enum.Material.Neon, false)
	addPointLight(beacon, CYAN, 22, 1.0)

	local terminal = addTerminal(model, position, siteYaw, 4, 8, 0, "RelayTerminal", "CommsRelay", "Disable relay", 0)

	-- Low perimeter wall with two wide access omissions; it is a small outpost enclosure, not a fortress.
	addWallRing(model, position, siteYaw, 24, 2.3, 1.4, 16, {
		{ angle = math.rad(90), width = 9 },
		{ angle = math.rad(292.5), width = 8 },
	}, "RelayWall")
	addSandbagNest(model, position, siteYaw, math.rad(75), 17.5, 1)

	crateStack(model, position, siteYaw, -9, 3, 2, Vector3.new(2.4, 2.0, 2.3), 0.2, "RelayCrateA")
	crateStack(model, position, siteYaw, -11, -2, 1, Vector3.new(2.2, 1.9, 2.1), -0.4, "RelayCrateB")
	crateStack(model, position, siteYaw, 8, -7, 2, Vector3.new(2.3, 1.8, 2.2), 0.55, "RelayCrateC")

	addAlarmBeacon(model, position, siteYaw, 5, 6, "AlarmBeacon")

	return finishSite(model, parent, terminal)
end

local function buildSupplyCache(position: Vector3, siteYaw: number, parent: Instance): Model
	local model = newSiteModel("supply_cache", position)
	model:SetAttribute("FootprintRadius", 20)
	local gy = ground(position.X, position.Z)

	partOnGround(model, position, siteYaw, 0, 0, Vector3.new(12, 0.7, 10), siteYaw, "CachePad", METAL, Enum.Material.DiamondPlate, true, 0.15)

	-- Ten crates in varied low stacks; all are plain rectangular placeholders but arranged as a cache.
	crateStack(model, position, siteYaw, -4.0, -3.0, 2, Vector3.new(3.0, 2.2, 2.6), 0.1, "SupplyCrateA")
	crateStack(model, position, siteYaw, -0.5, -3.5, 1, Vector3.new(2.6, 2.0, 2.4), -0.25, "SupplyCrateB")
	crateStack(model, position, siteYaw, 3.0, -2.0, 2, Vector3.new(2.8, 2.0, 2.5), 0.45, "SupplyCrateC")
	crateStack(model, position, siteYaw, -4.5, 1.0, 1, Vector3.new(2.4, 1.9, 2.2), -0.5, "SupplyCrateD")
	crateStack(model, position, siteYaw, 0.5, 0.5, 3, Vector3.new(2.2, 1.75, 2.1), 0.25, "SupplyCrateE")
	crateStack(model, position, siteYaw, 4.0, 1.5, 1, Vector3.new(2.5, 2.0, 2.3), -0.15, "SupplyCrateF")

	local terminal = addTerminal(model, position, siteYaw, 6.2, 3.2, 0, "SupplyTerminal", "SupplyCache", "Secure supplies", 0)

	-- Minimal defense props: two sandbag lips covering the most natural approaches.
	addSingleSandbag(model, position, siteYaw, math.rad(80), 12, "CacheSandbagA")
	addSingleSandbag(model, position, siteYaw, math.rad(265), 12, "CacheSandbagB")

	-- Lightweight camouflage canopy: four grounded posts and a thin nonblocking fabric roof.
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			partOnGround(model, position, siteYaw, sx * 5, sz * 4, Vector3.new(0.45, 6.5, 0.45), siteYaw, "CanopyPost", METAL_DARK, Enum.Material.Metal, true)
		end
	end
	local canopy = partAtLocal(model, position, siteYaw, 0, 0, gy + 5.9, Vector3.new(12.5, 0.28, 10.5), siteYaw, "CacheCanopy", CAMO, Enum.Material.Fabric, false)
	canopy.Transparency = 0.28
	partAtLocal(model, position, siteYaw, 0, 0, gy + 6.25, Vector3.new(1.1, 0.45, 1.1), siteYaw, "CacheLamp", AMBER, Enum.Material.Neon, false)

	addAlarmBeacon(model, position, siteYaw, 9, 7, "AlarmBeacon")

	return finishSite(model, parent, terminal)
end

local function buildExtractionPad(position: Vector3, siteYaw: number, parent: Instance): Model
	local model = newSiteModel("extraction_pad", position)
	model:SetAttribute("FootprintRadius", 30)
	local gy = ground(position.X, position.Z)
	local padThickness = 1.1
	local padCenterY = gy + padThickness * 0.5 - EMBED
	local padBottom = padCenterY - padThickness * 0.5
	local padTop = padCenterY + padThickness * 0.5

	-- The pad itself is intentionally flat. Dynamic perimeter supports contact sloping terrain,
	-- preserving a clear aircraft landing surface without mutating voxels.
	local pad = partAtLocal(model, position, siteYaw, 0, 0, padCenterY, Vector3.new(padThickness, 56, 56), siteYaw, "LandingPad", ARMOR, Enum.Material.DiamondPlate, true)
	pad.Shape = Enum.PartType.Cylinder
	pad.CFrame = pad.CFrame * CFrame.Angles(0, 0, math.rad(90))

	for index = 0, 9 do
		local angle = index / 10 * TAU
		local lx = math.cos(angle) * 25.5
		local lz = math.sin(angle) * 25.5
		partAtLocal(model, position, siteYaw, lx, lz, padTop + 0.16, Vector3.new(4.2, 0.28, 0.7), tangentYaw(position, siteYaw, lx, lz), "PadLight" .. index, CYAN, Enum.Material.Neon, false)
	end

	-- Flush amber H marking; it is visual only and leaves the centre physically unobstructed.
	partAtLocal(model, position, siteYaw, -2.0, 0, padTop + 0.07, Vector3.new(0.9, 0.12, 6.0), siteYaw, "PadMarkL", AMBER, Enum.Material.Neon, false)
	partAtLocal(model, position, siteYaw, 2.0, 0, padTop + 0.07, Vector3.new(0.9, 0.12, 6.0), siteYaw, "PadMarkR", AMBER, Enum.Material.Neon, false)
	partAtLocal(model, position, siteYaw, 0, 0, padTop + 0.07, Vector3.new(4.0, 0.12, 0.9), siteYaw, "PadMarkH", AMBER, Enum.Material.Neon, false)

	for index = 0, 7 do
		local angle = index / 8 * TAU
		supportUnder(model, position, siteYaw, math.cos(angle) * 22, math.sin(angle) * 22, padBottom + 0.15, 1.5, 1.5, siteYaw, "PadSupport" .. index, METAL_DARK, Enum.Material.Metal)
	end

	return finishSite(model, parent, pad)
end

local function buildArtillery(position: Vector3, siteYaw: number, parent: Instance): Model
	local model = newSiteModel("artillery", position)
	model:SetAttribute("FootprintRadius", 30)
	local gy = ground(position.X, position.Z)

	-- Low berm ring with one rear access opening; low enough not to interfere with the gun silhouette.
	addWallRing(model, position, siteYaw, 22, 2.2, 1.5, 12, {
		{ angle = math.rad(270), width = 10 },
	}, "ArtilleryBerm")

	partOnGround(model, position, siteYaw, 0, 0, Vector3.new(14, 0.8, 14), siteYaw, "GunPitPad", METAL, Enum.Material.DiamondPlate, true, 0.15)
	if not kit({ "Kit_Ascendancy_TurretBase" }, position.X, gy + 0.6, position.Z, siteYaw, 1.8, model) then
		partAtLocal(model, position, siteYaw, 0, 0, gy + 1.43, Vector3.new(6, 1.8, 6), siteYaw, "GunBase", CONCRETE, Enum.Material.Concrete, true)
	end

	-- The breech itself is the visible destruction target and carries the structure integrity contract.
	local gun = partAtLocal(model, position, siteYaw, 0, 0, gy + 3.7, Vector3.new(4.0, 3.0, 4.0), siteYaw, "ArtilleryGun", ARMOR, Enum.Material.Metal, true)
	gun:SetAttribute("GFStructure", true)
	gun:SetAttribute("GFIntegrity", 500)
	gun:SetAttribute("GFIntegrityMax", 500)

	local barrel = partAtLocal(model, position, siteYaw, 0, 5.8, gy + 4.7, Vector3.new(1.5, 1.5, 11.0), siteYaw, "ArtilleryBarrel", METAL_DARK, Enum.Material.Metal, true)
	barrel.CFrame = barrel.CFrame * CFrame.Angles(math.rad(-8), 0, 0)
	partAtLocal(model, position, siteYaw, 0, 11.2, gy + 5.0, Vector3.new(2.2, 2.0, 1.2), siteYaw, "ArtilleryMuzzle", METAL, Enum.Material.Metal, true)
	for _, side in ipairs({ -1, 1 }) do
		partAtLocal(model, position, siteYaw, side * 1.4, 0.7, gy + 3.1, Vector3.new(0.5, 0.8, 5.0), siteYaw, "RecoilRail" .. (side < 0 and "L" or "R"), METAL_DARK, Enum.Material.Metal, true)
		partAtLocal(model, position, siteYaw, side * 2.55, 2.3, gy + 3.9, Vector3.new(0.7, 2.6, 3.5), siteYaw, "GunShield" .. (side < 0 and "L" or "R"), ARMOR, Enum.Material.Metal, true)
	end

	-- Munitions staged behind the gun, outside the recoil path.
	crateStack(model, position, siteYaw, -7, -5, 2, Vector3.new(2.2, 1.8, 2.0), 0.15, "AmmoCrateA")
	crateStack(model, position, siteYaw, 7, -5, 2, Vector3.new(2.1, 1.8, 2.0), -0.25, "AmmoCrateB")
	crateStack(model, position, siteYaw, 4, -9, 1, Vector3.new(2.5, 2.0, 2.2), 0.5, "AmmoCrateC")

	addSandbagNest(model, position, siteYaw, math.rad(90), 15, 1)
	addSingleSandbag(model, position, siteYaw, math.rad(210), 15, "ArtillerySandbagL")
	addSingleSandbag(model, position, siteYaw, math.rad(330), 15, "ArtillerySandbagR")

	addAlarmBeacon(model, position, siteYaw, -8, 5, "AlarmBeacon")

	return finishSite(model, parent, gun)
end

-- ============ objective-depth prop library ============
-- Small terrain-conforming props the objective mechanics use as physical anchors. Unlike the
-- full site builders these are exported one at a time: ObjectiveService composes them into its
-- own compounds (capture points, recovery sleds, hunt intel posts) rather than instantiating a
-- whole site. Every prop individually settles onto the terrain probe, so they read grounded on
-- the slopes a multi-point capture spread inevitably crosses.

-- Capture pylon: the visible anchor of one capture point in a multi-point seize. A squat armored
-- base, a mast, and a cyan holo-lamp on top — the zone ring does the radius work, the pylon is
-- what players orient on at battlefield range. No interaction contract: capture is presence-based.
function MissionSites.buildCapturePylon(position: Vector3, opts: any?): Model
	local parent: Instance = Workspace
	local label = "CapturePylon"
	if type(opts) == "table" then
		if typeof(opts.parent) == "Instance" then
			parent = opts.parent
		end
		if type(opts.name) == "string" then
			label = opts.name
		end
	end
	fallbackGroundY = position.Y
	local gy = ground(position.X, position.Z)
	local model = Instance.new("Model")
	model.Name = label
	local yaw = 0
	if type(opts) == "table" and type(opts.yaw) == "number" then
		yaw = opts.yaw
	end
	-- armored base skirt, three feet visible so the pylon reads as emplaced equipment, not a stick
	partAtWorld(model, position.X, gy + 0.35, position.Z, Vector3.new(3.4, 1.1, 3.4), yaw, "PylonBase", METAL_DARK, Enum.Material.Metal, true)
	partAtWorld(model, position.X, gy + 0.9, position.Z, Vector3.new(2.4, 0.5, 2.4), yaw, "PylonCollar", ARMOR, Enum.Material.DiamondPlate, true)
	for index, angle in ipairs({ math.rad(30), math.rad(150), math.rad(270) }) do
		local fx = math.cos(angle) * 1.9
		local fz = math.sin(angle) * 1.9
		partAtWorld(model, position.X + fx, gy + 0.5, position.Z + fz, Vector3.new(0.8, 1.4, 0.8), yaw + angle, "PylonFoot" .. index, CONCRETE, Enum.Material.Concrete, true)
	end
	if not kit({ "Kit_Ascendancy_Pier" }, position.X, gy + 1.0, position.Z, yaw, 5.4, model) then
		partAtWorld(model, position.X, gy + 3.7, position.Z, Vector3.new(1.0, 5.4, 1.0), yaw, "PylonMast", METAL, Enum.Material.Metal, true)
	end
	local lamp = partAtWorld(model, position.X, gy + 6.7, position.Z, Vector3.new(1.5, 1.5, 1.5), yaw, "PylonLamp", CYAN, Enum.Material.Neon, false)
	addPointLight(lamp, CYAN, 18, 1.1)
	-- short range antenna whip: gives the silhouette a vertical read against sky
	partAtWorld(model, position.X, gy + 8.2, position.Z, Vector3.new(0.22, 2.6, 0.22), yaw, "PylonWhip", METAL_DARK, Enum.Material.Metal, false)
	local base = model:FindFirstChild("PylonBase")
	return finishSite(model, parent, if base and base:IsA("BasePart") then base else nil)
end

-- Salvage sled: the recovery family's loading target — a low gravitic flatbed with side rails
-- and a beacon post. Crates carried back by the squad are stacked onto its bed. The bed surface
-- is part of the return so ObjectiveService can seat delivered crates without guessing heights.
function MissionSites.buildSalvageSled(position: Vector3, opts: any?): (Model, BasePart?)
	local parent: Instance = Workspace
	if type(opts) == "table" and typeof(opts.parent) == "Instance" then
		parent = opts.parent
	end
	fallbackGroundY = position.Y
	local gy = ground(position.X, position.Z)
	local yaw = 0
	if type(opts) == "table" and type(opts.yaw) == "number" then
		yaw = opts.yaw
	end
	local model = Instance.new("Model")
	model.Name = "SalvageSled"
	-- hover bed: low slab with a neon underglow strip so it reads as powered equipment at night
	local bed = partAtWorld(model, position.X, gy + 1.0, position.Z, Vector3.new(7.2, 0.7, 4.6), yaw, "SledBed", METAL, Enum.Material.DiamondPlate, true)
	partAtWorld(model, position.X, gy + 0.45, position.Z, Vector3.new(6.4, 0.3, 3.8), yaw, "SledGlow", CYAN, Enum.Material.Neon, false)
	-- side rails keep the silhouette industrial and give carried crates a visible destination
	for _, side in ipairs({ -1, 1 }) do
		local rx, rz = rotateXZ(0, side * 2.1, yaw)
		partAtWorld(model, position.X + rx, gy + 1.85, position.Z + rz, Vector3.new(7.2, 1.0, 0.35), yaw, "SledRail" .. (side < 0 and "L" or "R"), METAL_DARK, Enum.Material.Metal, true)
	end
	-- beacon post at the bed nose: the amber lamp is the "load here" read across the wreck site
	local bx, bz = rotateXZ(3.2, 0, yaw)
	partAtWorld(model, position.X + bx, gy + 2.4, position.Z + bz, Vector3.new(0.5, 2.6, 0.5), yaw, "SledPost", METAL_DARK, Enum.Material.Metal, true)
	local lamp = partAtWorld(model, position.X + bx, gy + 3.9, position.Z + bz, Vector3.new(1.0, 1.0, 1.0), yaw, "SledLamp", AMBER, Enum.Material.Neon, false)
	addPointLight(lamp, AMBER, 16, 1.2)
	return finishSite(model, parent, bed), bed
end

-- Intel post: the elimination family's battle-net terminal — a kneeling-height console with a
-- canted screen, tagged for the intel slice interaction when opts.interact is provided. Physically
-- small on purpose: finding it is part of the sweep, so it reads as equipment, not architecture.
function MissionSites.buildIntelPost(position: Vector3, opts: any?): (Model, BasePart?)
	local parent: Instance = Workspace
	if type(opts) == "table" and typeof(opts.parent) == "Instance" then
		parent = opts.parent
	end
	fallbackGroundY = position.Y
	local gy = ground(position.X, position.Z)
	local yaw = 0
	if type(opts) == "table" and type(opts.yaw) == "number" then
		yaw = opts.yaw
	end
	local model = Instance.new("Model")
	model.Name = "IntelPost"
	local console = partAtWorld(model, position.X, gy + 1.4, position.Z, Vector3.new(2.2, 2.6, 1.3), yaw, "IntelConsole", METAL_DARK, Enum.Material.Metal, true)
	if type(opts) == "table" and type(opts.interact) == "string" then
		console:SetAttribute("GFInteract", opts.interact)
		console:SetAttribute("InteractPrompt", type(opts.prompt) == "string" and opts.prompt or "Slice battle-net terminal")
	end
	-- canted amber screen: Ascendancy battle-net reads amber, human tech reads cyan
	local fx, fz = rotateXZ(0, 0.72, yaw)
	local screen = partAtWorld(model, position.X + fx, gy + 2.1, position.Z + fz, Vector3.new(1.7, 0.95, 0.14), yaw, "IntelScreen", AMBER, Enum.Material.Neon, false)
	screen.CFrame = screen.CFrame * CFrame.Angles(math.rad(-18), 0, 0)
	addPointLight(screen, AMBER, 12, 0.9)
	-- field-expedient power cell and cabling at the base: the console is clearly spliced in
	partAtWorld(model, position.X + 1.1, gy + 0.45, position.Z + 0.6, Vector3.new(0.9, 0.9, 0.9), yaw, "IntelCell", ARMOR, Enum.Material.Metal, true)
	partAtWorld(model, position.X + 0.5, gy + 0.2, position.Z + 0.3, Vector3.new(1.6, 0.22, 0.22), yaw + 0.5, "IntelCable", METAL_DARK, Enum.Material.Metal, false)
	return finishSite(model, parent, console), console
end

local builders: { [string]: (Vector3, number, Instance, Random?) -> Model } = {
	stronghold = buildStronghold,
	shield_generator = buildShieldGenerator,
	comms_relay = buildCommsRelay,
	supply_cache = buildSupplyCache,
	extraction_pad = buildExtractionPad,
	artillery = buildArtillery,
}

function MissionSites.build(siteType: string, position: Vector3, opts: any?): Model
	local builder = builders[siteType]
	if not builder then
		error("MissionSites: unknown site type " .. tostring(siteType), 2)
	end

	local parent: Instance = Workspace
	local siteYaw = 0
	if opts ~= nil and type(opts) == "table" then
		local requestedParent = opts.parent
		if typeof(requestedParent) == "Instance" then
			parent = requestedParent
		end
		local requestedYaw = opts.yaw
		if type(requestedYaw) == "number" then
			siteYaw = requestedYaw
		end
	end

	-- Used only if neither real terrain nor any workspace ground is hit (for example in an empty
	-- harness); normal battlefield construction always raycasts actual terrain first.
	fallbackGroundY = position.Y
	local rng: Random? = nil
	if opts ~= nil and type(opts) == "table" and type(opts.seed) == "number" then
		rng = Random.new(opts.seed)
	end
	return builder(position, siteYaw, parent, rng)
end

-- ============ validation harness (stamp stage C) ============
-- Post-construction probes, DRG-style: detect and surface before repairing. Every check is a
-- physical probe against the built world, not a geometric assumption — the question is never
-- "does the layout overlap" but "can a player actually use this". Results land on the site
-- model as attributes, failures print with enough position data to reproduce, and the debug
-- flag drops visible markers at failure points so a playtester walking past becomes a fuzzer.

local PART_BUDGET: { [string]: number } = {
	stronghold = 700,
	shield_generator = 260,
	comms_relay = 240,
	supply_cache = 220,
	extraction_pad = 180,
	artillery = 260,
}

local function probeRaycast(origin: Vector3, direction: Vector3, ignore: Instance): RaycastResult?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	-- actors are mobile geometry: a defender standing in his own gate is not a blocked
	-- corridor. permanent geometry — terrain, structures — is the probe's subject.
	local ignores = { ignore }
	local actors = Workspace:FindFirstChild("ActiveActors")
	if actors then table.insert(ignores, actors) end
	params.FilterDescendantsInstances = ignores
	-- vegetation and particles are not obstructions to a humanoid; terrain and structures are.
	return Workspace:Raycast(origin, direction, params)
end


-- carveGateCorridor: localized terrain excavation along a blocked gate axis (repair ladder,
-- DRG detect-repair-reject). FillBlock snaps to the 4-stud voxel grid; the stepped overlapping
-- boxes open a walkable corridor ~16 studs deep without touching the broader landscape.
-- Air fills where no terrain exists are no-ops, so overcarve is safe by construction.
local function carveGateCorridor(gatePos: Vector3, fx: number, fz: number)
	local terrain = Workspace.Terrain
	local look = Vector3.new(fx, 0, fz)
	-- FillBlock snaps to the 4-stud voxel grid and rotated fills lose coverage at their
	-- edges — a single minimal pass can leave a spine of solid voxels sitting exactly on
	-- the probe line. Heavy overlap in every axis (steps of 3 with 8-deep boxes, 10 wide,
	-- 9 tall) overcarves deliberately: air fills where no terrain exists are no-ops, so the
	-- extra coverage is free insurance against snap aliasing.
	for step = 0, 16, 3 do
		local cx = gatePos.X + fx * step
		local cz = gatePos.Z + fz * step
		local cy = gatePos.Y + 2.5
		local cf = CFrame.lookAt(Vector3.new(cx, cy, cz), Vector3.new(cx + look.X, cy, cz + look.Z))
		terrain:FillBlock(cf, Vector3.new(10, 9, 8), Enum.Material.Air)
	end
end

-- validateSite probes one built site. Returns a compact report; also stamps the model.
function MissionSites.validateSite(model: Model): { valid: boolean, issues: { string }, probes: number }
	local issues: { string } = {}
	local probes = 0
	local repairs = 0
	local debugOn = Workspace:GetAttribute("GF_SiteDebug") == true
	local siteType = model:GetAttribute("SiteType") or "unknown"

	local function fail(issue: string, at: Vector3?)
		table.insert(issues, issue)
		if debugOn and at then
			local marker = Instance.new("Part")
			marker.Shape = Enum.PartType.Ball
			marker.Size = Vector3.new(2.5, 2.5, 2.5)
			marker.Position = at
			marker.Anchored = true
			marker.CanCollide = false
			marker.CanQuery = false
			marker.Material = Enum.Material.Neon
			marker.Color = Color3.fromRGB(255, 60, 60)
			marker.Transparency = 0.35
			marker.Name = "SiteValidationFailure"
			marker.Parent = model
		end
	end

	-- probe 1: gate corridors — from each gate marker, the outward path through the entrance
	-- must be passable at chest height. Walls end at the opening by construction; terrain or
	-- clutter closing it is exactly the failure class this probe exists to catch.
	for _, d in model:GetDescendants() do
		if d:GetAttribute("GFSpawnMarker") and d:GetAttribute("Role") == "gate" then
			probes += 1
			local fx = d:GetAttribute("FacingX") or 0
			local fz = d:GetAttribute("FacingZ") or 1
			local origin = d.Position + Vector3.new(0, 2.2, 0)
			local hit = probeRaycast(origin, Vector3.new(fx * 13, 0, fz * 13), model)
			-- hits against the site's own parts are ignored (the filter excludes the model);
			-- a hit here is foreign geometry — terrain or another structure in the corridor.
			if hit then
				-- repair ladder: terrain is carvable, foreign parts are not. carve, re-probe,
				-- and only fail when the corridor is genuinely unrepairable.
				local repaired = false
				if hit.Instance == Workspace.Terrain then
					carveGateCorridor(d.Position, fx, fz)
					repaired = probeRaycast(origin, Vector3.new(fx * 13, 0, fz * 13), model) == nil
				end
				if repaired then
					repairs += 1
				else
					local kind = hit.Instance == Workspace.Terrain and "terrain" or "part"
					fail(string.format("gate_blocked_%s@%.0f,%.0f", kind, d.Position.X, d.Position.Z), hit.Position)
				end
			end
		end
	end

	-- probe 2: spawn marker grounding — defenders must actually stand where markers put them.
	for _, d in model:GetDescendants() do
		if d:GetAttribute("GFSpawnMarker") then
			probes += 1
			local hit = probeRaycast(d.Position + Vector3.new(0, 3, 0), Vector3.new(0, -12, 0), model)
			if not hit then
				fail(string.format("marker_ungrounded:%s@%.0f,%.0f", d:GetAttribute("Role") or "?", d.Position.X, d.Position.Z), d.Position)
			end
		end
	end

	-- probe 3: interaction access — every interactable needs at least one open approach side.
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("GFInteract") ~= nil then
			probes += 1
			local open = 0
			for k = 0, 3 do
				local a = k * math.pi * 0.5
				local dir = Vector3.new(math.cos(a), 0, math.sin(a))
				if not probeRaycast(d.Position + Vector3.new(0, 0.8, 0), dir * 3.2, model) then
					open += 1
				end
			end
			if open == 0 then
				fail(string.format("interaction_walled:%s@%.0f,%.0f", d.Name, d.Position.X, d.Position.Z), d.Position)
			end
		end
	end

	-- probe 4: part budget — the stamp contract's performance ceiling per site type.
	probes += 1
	local budget = PART_BUDGET[siteType] or 300
	local count = model:GetAttribute("SitePartCount") or 0
	if count > budget then
		fail(string.format("part_budget:%d>%.0f", count, budget))
	end

	local valid = #issues == 0
	model:SetAttribute("GF_SiteValid", valid)
	model:SetAttribute("GF_SiteRepairs", repairs)
	if repairs > 0 then
		Workspace:SetAttribute("GF_SiteRepairs", (Workspace:GetAttribute("GF_SiteRepairs") or 0) + repairs)
	end
	model:SetAttribute("GF_SiteIssues", table.concat(issues, ";"))
	if not valid then
		Workspace:SetAttribute("GF_SiteValidationFailures", (Workspace:GetAttribute("GF_SiteValidationFailures") or 0) + 1)
		Workspace:SetAttribute("GF_SiteValidationLast", string.format("%s:%s", siteType, table.concat(issues, ";")))
		-- reproduce-me line: seed + position + every issue, one print per failed site.
		local pos = model:GetAttribute("SitePosition")
		print(string.format("[GF site-validation] %s at %s FAILED: %s",
			siteType, tostring(pos), table.concat(issues, ";")))
	end
	return { valid = valid, issues = issues, probes = probes, repairs = repairs }
end

function MissionSites.destroy(site: Instance?)
	if site then
		site:Destroy()
	end
end

return MissionSites
