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
	return true
end

return WorldRegenService
