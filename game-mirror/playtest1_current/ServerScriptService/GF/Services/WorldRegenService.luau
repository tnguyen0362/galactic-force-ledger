--!strict
-- WorldRegenService: territory-keyed world (re)generation (2026-12-01, owner directive:
-- "a dedicated terrain for each place"). The geography pipeline is already re-runnable and
-- self-tearing — GeographyService.generate clears voxels after decode, VegetationService.plant
-- destroys the old GFVegetation folder before replanting, WorldDressing.build replaces its own
-- folder — so a region re-bind is a composition of existing primitives rather than new surgery:
--
--   pin fresh geo seed + foundation pool -> TerrainService.build (async chain regenerates
--   terrain, analysis, anchors, vegetation) -> biome derived synchronously from the same pure
--   spec math (published before the chain reaches planting) -> environment/weather re-applied
--   -> dressing rebuilt on the new anchors once terrain is ready.
--
-- Legacy static dressing (boot-placed cargo/beacon/conduit props, door registrations, the
-- destructible cover ring, wildlife) stays boot-only: those belong to the legacy fixed mission
-- site, not the geographical shell, and operation sites carry their own per-mission props.
local Workspace = game:GetService("Workspace")
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Services = ServerScriptService.GF.Services
local TerrainService = require(Services.TerrainService)
local GeographyService = require(Services.GeographyService)

local WorldRegenService = {}

-- biome derivation is pure math on (seed, template, pool) — the same inputs the generation
-- chain consumes — so the biome is knowable synchronously and must be published BEFORE the
-- async chain reaches vegetation planting (VegetationService reads GF_Biome at plant time).
-- The territory biomeOverride (WhiteRidge alpine) wins over the foundation's own biome.
function WorldRegenService.deriveBiome(geoSeed: number, template: string?, region: string?): string
	local pool, override = GeographyService.geoBindingForRegion(region)
	local spec = GeographyService.specFromSeed(geoSeed, template, pool)
	if type(override) == "string" then
		return override
	end
	return GeographyService.biomeForSpec(spec)
end

-- publishes the region binding as attributes. TerrainService's generation chain parses
-- GF_FoundationPool at spec time; biome/weather consumers read GF_Biome. One write site keeps
-- the dialect consistent.
function WorldRegenService.publishBinding(region: string?)
	local pool, override = GeographyService.geoBindingForRegion(region)
	if type(region) == "string" and pool then
		Workspace:SetAttribute("GF_Region", region)
		Workspace:SetAttribute("GF_FoundationPool", table.concat(pool, ","))
	else
		Workspace:SetAttribute("GF_Region", "")
		Workspace:SetAttribute("GF_FoundationPool", "")
	end
	if type(override) == "string" then
		Workspace:SetAttribute("GF_BiomeOverride", override)
	else
		Workspace:SetAttribute("GF_BiomeOverride", "")
	end
end

-- regenerates the world for a region. Blocks until terrain is ready (or the timeout lapses) —
-- callers in the deploy path must hold the player arrival behind this. Returns true when the
-- world is ready and dressed.
function WorldRegenService.regenerate(region: string?, template: string?, timeoutSeconds: number?): boolean
	local seed = (os.time() * 997 + math.floor(os.clock() * 1000) + math.random(1, 9999)) % 900000 + 1
	WorldRegenService.publishBinding(region)
	-- the pin attributes are how TerrainService.build consumes the seed; fresh roll every regen
	-- so revisiting a planet still varies the layout.
	Workspace:SetAttribute("GF_PinGeoSeed", true)
	Workspace:SetAttribute("GF_GeoSeed", seed)
	local biome = WorldRegenService.deriveBiome(seed, template, region)
	Workspace:SetAttribute("GF_Biome", biome)
	print(string.format("[GF] world regenerating for region %s: biome %s (geoSeed %d)",
		tostring(region), biome, seed))
	-- re-apply the biome-dependent look immediately so lighting/weather never lag the terrain.
	pcall(function()
		require(Services.Environment).apply("mission")
	end)
	pcall(function()
		require(Services.WeatherService).setBiome(biome)
	end)
	--TerrainService.build resets GF_TerrainReady=false and dispatches the async chain
	-- (generate -> analysis -> anchors -> vegetation). The chain self-tears prior content.
	TerrainService.build(seed)
	local tWait = os.clock()
	local budget = timeoutSeconds or 40
	while Workspace:GetAttribute("GF_TerrainReady") ~= true and os.clock() - tWait < budget do
		task.wait(0.25)
	end
	if Workspace:GetAttribute("GF_TerrainReady") ~= true then
		warn("[GF] world regen timed out after " .. tostring(budget) .. "s")
		return false
	end
	-- dressing keys off the mission anchors, which the chain re-publishes per generation.
	do
		local lzAnchor = Vector3.new(0, 0, 120)
		local objAnchor = Vector3.new(0, 0, -120)
		local aLZ = Workspace:GetAttribute("GF_AnchorLZ")
		local aObj = Workspace:GetAttribute("GF_AnchorObjective")
		if typeof(aLZ) == "Vector3" and typeof(aObj) == "Vector3" then
			lzAnchor = Vector3.new(aLZ.X, 0, aLZ.Z)
			objAnchor = Vector3.new(aObj.X, 0, aObj.Z)
		end
		pcall(function()
			require(Services.WorldDressing).build(objAnchor, lzAnchor)
		end)
	end
	WorldRegenService.buildBattlefieldProps()
	return true
end

-- battlefield props (edge-4 fix, 2026-12-01): the human-remnant scatter, destructible cover ring
-- and sky dressing used to be boot-only workspace residue — after a region regen they floated or
-- buried on the new terrain. They now build into a self-tearing folder that regenerates per world,
-- grounded by raycast on the terrain that actually exists.
function WorldRegenService.buildBattlefieldProps()
	local old = Workspace:FindFirstChild("GFBattlefieldProps")
	if old then old:Destroy() end
	local folder = Instance.new("Folder")
	folder.Name = "GFBattlefieldProps"
	local function prop(name, size, pos, color, material)
		local part = Instance.new("Part")
		part.Name = name
		part.Size = size
		part.Color = color
		part.Material = material
		part.Anchored = true
		part.CanCollide = true
		local grounded = pos
		if name ~= "DistantMoon" and name ~= "SmokeColumn" then
			local hit = Workspace:Raycast(Vector3.new(pos.X, 800, pos.Z), Vector3.new(0, -1000, 0))
			if hit then
				grounded = Vector3.new(pos.X, hit.Position.Y + size.Y * 0.5 - 0.5, pos.Z)
			end
		end
		part.CFrame = CFrame.new(grounded) * CFrame.Angles(0, math.rad((pos.X * 7 + pos.Z * 13) % 360), 0)
		part.Parent = folder
		return part
	end
	for i = 1, 6 do
		local angle = math.rad(i * 61)
		prop("HumanCargo", Vector3.new(2.4, 1.8, 2.4), Vector3.new(math.cos(angle) * (30 + i * 8), 1, -60 + math.sin(angle) * 40), Color3.fromRGB(110, 100, 80), Enum.Material.Metal)
	end
	local hull = prop("DownedShipHull", Vector3.new(18, 6, 8), Vector3.new(-70, 2, -60), Color3.fromRGB(70, 76, 86), Enum.Material.Metal)
	hull.CFrame = hull.CFrame * CFrame.Angles(math.rad(6), math.rad(40), math.rad(-9))
	local beacon = prop("EmergencyBeacon", Vector3.new(0.8, 5, 0.8), Vector3.new(-64, 2.5, -54), Color3.fromRGB(255, 80, 60), Enum.Material.Neon)
	task.spawn(function()
		while beacon.Parent do
			beacon.Transparency = 0.1
			task.wait(0.7)
			beacon.Transparency = 0.75
			task.wait(0.7)
		end
	end)
	for i = 1, 4 do
		local conduit = prop("AlienConduit", Vector3.new(1.4, 1.4, 14), Vector3.new(-20 + i * 9, 0.8, -100 + i * 3), Color3.fromRGB(60, 50, 80), Enum.Material.SmoothPlastic)
		conduit.CFrame = conduit.CFrame * CFrame.Angles(0, math.rad(70), 0)
	end
	for i, offset in ipairs({ Vector3.new(400, 260, -500), Vector3.new(-450, 300, -350) }) do
		local moon = prop("DistantMoon", Vector3.new(40 + i * 18, 40 + i * 18, 40 + i * 18), offset, Color3.fromRGB(200 - i * 30, 200 - i * 20, 220), Enum.Material.SmoothPlastic)
		moon.Shape = Enum.PartType.Ball
		moon.CanCollide = false
	end
	for i = 1, 3 do
		local smoke = prop("SmokeColumn", Vector3.new(4, 60 + i * 20, 4), Vector3.new(150 - i * 90, 30, -300 - i * 40), Color3.fromRGB(60, 58, 56), Enum.Material.SmoothPlastic)
		smoke.Transparency = 0.6
		smoke.CanCollide = false
	end
	-- destructible cover ring around the legacy mission site, registered with the pooled debris service
	local okCover, coverService = pcall(require, Services.DestructibleCoverService)
	for i = 1, 8 do
		local angle = math.rad(i * 45)
		local wall = Instance.new("Part")
		wall.Name = "DestructibleCover"
		wall.Size = Vector3.new(5, 3, 1)
		wall.Color = Color3.fromRGB(110, 100, 90)
		wall.Material = Enum.Material.Concrete
		wall.Anchored = true
		wall.CanCollide = true
		local radius = 26 + (i % 2) * 10
		local cx, cz = math.cos(angle) * radius, -120 + math.sin(angle) * radius
		local gy = 1.5
		local hit = Workspace:Raycast(Vector3.new(cx, 800, cz), Vector3.new(0, -1000, 0))
		if hit then
			gy = hit.Position.Y + 1.5
		end
		wall.CFrame = CFrame.new(Vector3.new(cx, gy, cz)) * CFrame.Angles(0, angle, 0)
		wall.Parent = folder
		if okCover and coverService then
			coverService.registerPiece(wall, 90)
		end
	end
	folder.Parent = Workspace
end

return WorldRegenService
