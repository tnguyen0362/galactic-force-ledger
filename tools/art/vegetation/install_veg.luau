-- Vegetation suite install: run in Studio EDIT datamodel (execute_luau). Idempotent.
-- Loads each uploaded vegetation asset and installs it as ServerStorage.GF.Art.Veg_<Biome>_<Role>_<Letter>
-- (ArtService/VegetationService naming contract). Import facts verified 2026-11-26: 1 m = 1 stud,
-- TextureID palette set, MeshPart unanchored; VegetationService ScaleTo's and anchors at plant time.
-- Updated 2026-12-01: full new suites (Forest 15 + Tundra 14 + Arid 17 + Grassland 8 + Coastal 9)
-- plus legacy rocks kept where the new suites ship no counterparts.
local IS = game:GetService("InsertService")
local SS = game:GetService("ServerStorage")
local gf = SS:FindFirstChild("GF") or Instance.new("Folder", SS)
gf.Name = "GF"
local art = gf:FindFirstChild("Art") or Instance.new("Folder", gf)
art.Name = "Art"

local IDS = {
	Veg_Arid_Canopy_A = 94018167095650, Veg_Arid_Canopy_B = 127711692147757, Veg_Arid_Canopy_C = 83610038318998,
	Veg_Arid_Ground_A = 130137772659530, Veg_Arid_Ground_B = 134393206877605, Veg_Arid_Ground_C = 136794889915556,
	Veg_Arid_Log_A = 130830894875901, Veg_Arid_Mid_A = 70629466180884, Veg_Arid_Mid_B = 108798568366692,
	Veg_Arid_Rock_A = 118234903815428, Veg_Arid_Rock_B = 114031532561886, Veg_Arid_Rock_C = 123454110354756,
	Veg_Arid_Scrub_A = 99561407657122, Veg_Arid_Scrub_B = 121371216158156, Veg_Arid_Scrub_C = 133978363300411,
	Veg_Arid_Scrub_D = 81383605910951, Veg_Arid_Scrub_E = 95854766997574, Veg_Arid_Scrub_F = 122930584990968,
	Veg_Coastal_Canopy_A = 92770670814635, Veg_Coastal_Canopy_B = 109383885260256, Veg_Coastal_Canopy_C = 123519410615696,
	Veg_Coastal_Ground_A = 109095162443819, Veg_Coastal_Ground_B = 83960197644689, Veg_Coastal_Rock_A = 113153800831851,
	Veg_Coastal_Rock_B = 128717943044368, Veg_Coastal_Scrub_A = 119070507296523, Veg_Coastal_Scrub_B = 87504147648392,
	Veg_Forest_Canopy_A = 119814688542575, Veg_Forest_Canopy_B = 121726981796177, Veg_Forest_Canopy_C = 91890251307849,
	Veg_Forest_Ground_A = 102088164578916, Veg_Forest_Ground_B = 136455237269550, Veg_Forest_Ground_C = 138160449528621,
	Veg_Forest_Log_A = 89937875544832, Veg_Forest_Log_B = 127673874848811, Veg_Forest_Log_C = 84408262470350,
	Veg_Forest_Mid_A = 118076195374955, Veg_Forest_Mid_B = 76824771519332, Veg_Forest_Mid_C = 127024525968732,
	Veg_Forest_Rock_A = 110764446502472, Veg_Forest_Rock_B = 106825151960291, Veg_Forest_Scrub_A = 118915987348324,
	Veg_Forest_Scrub_B = 138572038727082, Veg_Forest_Scrub_C = 73299427575072, Veg_Grassland_Ground_A = 87646177081688,
	Veg_Grassland_Ground_B = 126211520513054, Veg_Grassland_Ground_C = 113638274991522, Veg_Grassland_Mid_A = 79638506618231,
	Veg_Grassland_Mid_B = 103407604124100, Veg_Grassland_Scrub_A = 122280885651292, Veg_Grassland_Scrub_B = 132814207629481,
	Veg_Grassland_Scrub_C = 110588294776974, Veg_Tundra_Canopy_A = 88378430841761, Veg_Tundra_Canopy_B = 72653021122841,
	Veg_Tundra_Canopy_C = 89261024007366, Veg_Tundra_Ground_A = 89000506285049, Veg_Tundra_Ground_B = 122366290135515,
	Veg_Tundra_Ground_C = 96911334359259, Veg_Tundra_Log_A = 76837134145436, Veg_Tundra_Log_B = 82708042581566,
	Veg_Tundra_Log_C = 106521686948472, Veg_Tundra_Mid_A = 117060166709613, Veg_Tundra_Mid_B = 125320314056504,
	Veg_Tundra_Rock_A = 74869997238833, Veg_Tundra_Rock_B = 81263835738320, Veg_Tundra_Rock_C = 75355749830032,
	Veg_Tundra_Scrub_A = 125071494068818, Veg_Tundra_Scrub_B = 92957533841378, Veg_Tundra_Scrub_C = 139367413805656,
}

local installed, replaced, failed = 0, 0, {}
for name, id in IDS do
	local existing = art:FindFirstChild(name)
	if existing then existing:Destroy() replaced += 1 end
	local ok, loaded = pcall(function() return IS:LoadAsset(id) end)
	if not ok then table.insert(failed, name .. ": " .. tostring(loaded)); continue end
	local model = loaded
	local inner = model
	if model:IsA("Model") and #model:GetChildren() == 1 and model:GetChildren()[1]:IsA("Model") then
		inner = model:GetChildren()[1]
		inner.Parent = art
		model:Destroy()
	else
		model.Parent = art
		inner = model
	end
	inner.Name = name
	installed += 1
end
return string.format("installed=%d replaced=%d failed=%d %s", installed, replaced, #failed, table.concat(failed, " | "))
