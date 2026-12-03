--!strict
-- Prototype balance values from the master directive. Tune via playtest, never in logic files.
local Weapons = {}

Weapons.List = {
	{
		id = "AR01", displayName = "Service Rifle", category = "Rifle",
		displayCategory = "Assault Rifle",
		unlockRank = 1, cost = 0,
		damage = 18, armorPenetration = 0.35, shieldMultiplier = 1.0,
		fireMode = "Auto", rpm = 600, magazine = 28, reserve = 168, reloadTime = 2.1,
		spreadBase = 2.0, spreadPerShot = 0.35, recoil = 1.0, adsSpread = 0.55,
		range = 400, falloffStart = 90, falloffEnd = 240, falloffMin = 0.55, adsZoom = 2.2, coreAugmentSlots = 1,
		noiseRange = 95, noiseLoudness = 1.0,
	},
	{
		id = "P01", displayName = "Service Pistol", category = "Pistol",
		displayCategory = "Pistol",
		unlockRank = 1, cost = 0,
		damage = 22, armorPenetration = 0.2, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 300, magazine = 12, reserve = 72, reloadTime = 1.5,
		spreadBase = 2.2, spreadPerShot = 0.5, recoil = 0.8, adsSpread = 0.7,
		range = 250, falloffStart = 55, falloffEnd = 170, falloffMin = 0.50, adsZoom = 1.6, coreAugmentSlots = 1,
		noiseRange = 65, noiseLoudness = 0.75,
	},
	{
		id = "SG04", displayName = "Breacher", category = "Shotgun",
		displayCategory = "Shotgun",
		unlockRank = 2, cost = 500,
		damage = 96, armorPenetration = 0.25, shieldMultiplier = 0.9,
		fireMode = "Semi", rpm = 72, magazine = 6, reserve = 42, reloadTime = 2.8,
		spreadBase = 4.5, spreadPerShot = 0.2, recoil = 2.0, adsSpread = 3.2,
		range = 90, falloffStart = 22, falloffEnd = 75, falloffMin = 0.25, adsZoom = 1.3, coreAugmentSlots = 1,
		pellets = 8,
		noiseRange = 115, noiseLoudness = 1.2,
	},
	{
		id = "MR07", displayName = "Ranger", category = "Marksman",
		displayCategory = "Marksman Rifle",
		unlockRank = 4, cost = 850,
		damage = 51, armorPenetration = 0.6, shieldMultiplier = 1.1,
		fireMode = "Semi", rpm = 150, magazine = 12, reserve = 72, reloadTime = 2.4,
		spreadBase = 0.6, spreadPerShot = 0.6, recoil = 1.6, adsSpread = 0.18,
		range = 600, falloffStart = 150, falloffEnd = 350, falloffMin = 0.70, adsZoom = 3.4, coreAugmentSlots = 1,
		noiseRange = 130, noiseLoudness = 1.15,
	},
	{
		id = "LMG12", displayName = "Suppressor", category = "LMG",
		displayCategory = "LMG",
		unlockRank = 1, cost = 750,
		damage = 17, armorPenetration = 0.3, shieldMultiplier = 1.0,
		fireMode = "Auto", rpm = 660, magazine = 75, reserve = 225, reloadTime = 3.7,
		spreadBase = 2.2, spreadPerShot = 0.3, recoil = 1.2, adsSpread = 0.75,
		range = 420, falloffStart = 85, falloffEnd = 230, falloffMin = 0.50, adsZoom = 1.8, coreAugmentSlots = 1,
		noiseRange = 110, noiseLoudness = 1.1,
	},
	{
		id = "SMG03", displayName = "Jackal", category = "SMG",
		displayCategory = "SMG",
		unlockRank = 1, cost = 600,
		damage = 13, armorPenetration = 0.15, shieldMultiplier = 1.0,
		fireMode = "Auto", rpm = 850, magazine = 36, reserve = 216, reloadTime = 1.7,
		spreadBase = 1.5, spreadPerShot = 0.4, recoil = 0.7, adsSpread = 0.85,
		range = 150, falloffStart = 45, falloffEnd = 150, falloffMin = 0.40, adsZoom = 1.4, coreAugmentSlots = 1,
		noiseRange = 78, noiseLoudness = 0.85,
	},
	{
		id = "GL22", displayName = "Arcus", category = "Launcher",
		displayCategory = "Grenade Launcher",
		unlockRank = 4, cost = 1200,
		damage = 110, armorPenetration = 0.4, shieldMultiplier = 1.1,
		fireMode = "Semi", rpm = 50, magazine = 4, reserve = 16, reloadTime = 3.1,
		spreadBase = 0.8, spreadPerShot = 0.3, recoil = 2.6, adsSpread = 0.8,
		range = 180, falloffStart = 180, falloffEnd = 180, adsZoom = 1.5, coreAugmentSlots = 1,
		explosive = { radius = 13 },
		noiseRange = 130, noiseLoudness = 1.2,
	},
	{
		id = "RL09", displayName = "Atlas", category = "Launcher",
		displayCategory = "Rocket Launcher",
		unlockRank = 7, cost = 1500,
		damage = 205, armorPenetration = 0.65, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 24, magazine = 1, reserve = 7, reloadTime = 3.4,
		spreadBase = 0.4, spreadPerShot = 0.6, recoil = 3.2, adsSpread = 0.4,
		range = 260, falloffStart = 260, falloffEnd = 260, adsZoom = 1.8, coreAugmentSlots = 1,
		explosive = { radius = 10 },
		noiseRange = 145, noiseLoudness = 1.3,
	},
	{
		id = "AR11", displayName = "Vanguard", category = "Rifle",
		displayCategory = "Carbine",
		unlockRank = 3, cost = 650,
		damage = 16, armorPenetration = 0.3, shieldMultiplier = 1.0,
		fireMode = "Auto", rpm = 720, magazine = 30, reserve = 180, reloadTime = 1.9,
		spreadBase = 2.2, spreadPerShot = 0.38, recoil = 0.9, adsSpread = 0.6,
		range = 320, falloffStart = 70, falloffEnd = 200, falloffMin = 0.52, adsZoom = 2.0, coreAugmentSlots = 1,
		noiseRange = 92, noiseLoudness = 1.0,
	},
	{
		id = "AR19", displayName = "Lancer", category = "Rifle",
		displayCategory = "Battle Rifle",
		unlockRank = 6, cost = 1100,
		damage = 30, armorPenetration = 0.5, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 400, magazine = 20, reserve = 100, reloadTime = 2.4,
		spreadBase = 0.9, spreadPerShot = 0.7, recoil = 1.5, adsSpread = 0.3,
		range = 520, falloffStart = 120, falloffEnd = 320, falloffMin = 0.65, adsZoom = 2.8, coreAugmentSlots = 1,
		noiseRange = 120, noiseLoudness = 1.1,
	},
	{
		id = "SMG08", displayName = "Viper", category = "SMG",
		displayCategory = "SMG",
		unlockRank = 3, cost = 700,
		damage = 11, armorPenetration = 0.12, shieldMultiplier = 1.0,
		fireMode = "Auto", rpm = 950, magazine = 32, reserve = 224, reloadTime = 1.6,
		spreadBase = 1.7, spreadPerShot = 0.42, recoil = 0.6, adsSpread = 0.9,
		range = 130, falloffStart = 40, falloffEnd = 130, falloffMin = 0.38, adsZoom = 1.4, coreAugmentSlots = 1,
		noiseRange = 74, noiseLoudness = 0.85,
	},
	{
		id = "SMG17", displayName = "Wraith", category = "SMG",
		displayCategory = "PDW",
		unlockRank = 6, cost = 1000,
		damage = 15, armorPenetration = 0.28, shieldMultiplier = 1.0,
		fireMode = "Auto", rpm = 780, magazine = 40, reserve = 200, reloadTime = 1.9,
		spreadBase = 1.4, spreadPerShot = 0.35, recoil = 0.75, adsSpread = 0.8,
		range = 190, falloffStart = 55, falloffEnd = 170, falloffMin = 0.45, adsZoom = 1.5, coreAugmentSlots = 1,
		noiseRange = 80, noiseLoudness = 0.85,
	},
	{
		id = "SG09", displayName = "Riot", category = "Shotgun",
		displayCategory = "Shotgun",
		unlockRank = 5, cost = 900,
		damage = 70, armorPenetration = 0.2, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 140, magazine = 8, reserve = 48, reloadTime = 3.0,
		spreadBase = 4.0, spreadPerShot = 0.3, recoil = 1.7, adsSpread = 2.9,
		range = 80, falloffStart = 20, falloffEnd = 65, falloffMin = 0.25, adsZoom = 1.3, coreAugmentSlots = 1,
		pellets = 7,
		noiseRange = 112, noiseLoudness = 1.2,
	},
	{
		id = "SG15", displayName = "Slugger", category = "Shotgun",
		displayCategory = "Heavy Shotgun",
		unlockRank = 8, cost = 1400,
		damage = 150, armorPenetration = 0.35, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 55, magazine = 4, reserve = 28, reloadTime = 3.2,
		spreadBase = 3.2, spreadPerShot = 0.2, recoil = 2.6, adsSpread = 2.2,
		range = 100, falloffStart = 26, falloffEnd = 85, falloffMin = 0.3, adsZoom = 1.3, coreAugmentSlots = 1,
		pellets = 12,
		noiseRange = 120, noiseLoudness = 1.25,
	},
	{
		id = "MR14", displayName = "Sentinel", category = "Marksman",
		displayCategory = "Marksman Rifle",
		unlockRank = 6, cost = 1250,
		damage = 64, armorPenetration = 0.65, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 110, magazine = 10, reserve = 60, reloadTime = 2.5,
		spreadBase = 0.5, spreadPerShot = 0.7, recoil = 1.8, adsSpread = 0.15,
		range = 700, falloffStart = 170, falloffEnd = 400, falloffMin = 0.72, adsZoom = 4.0, coreAugmentSlots = 1,
		noiseRange = 130, noiseLoudness = 1.15,
	},
	{
		id = "MR21", displayName = "Longbow", category = "Marksman",
		displayCategory = "Anti-Materiel Rifle",
		unlockRank = 9, cost = 1900,
		damage = 120, armorPenetration = 0.9, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 48, magazine = 5, reserve = 25, reloadTime = 3.4,
		spreadBase = 0.4, spreadPerShot = 1.0, recoil = 2.6, adsSpread = 0.1,
		range = 900, falloffStart = 220, falloffEnd = 520, falloffMin = 0.8, adsZoom = 5.5, coreAugmentSlots = 1,
		noiseRange = 150, noiseLoudness = 1.3,
	},
	{
		id = "LMG18", displayName = "Hammer", category = "LMG",
		displayCategory = "LMG",
		unlockRank = 5, cost = 1300,
		damage = 21, armorPenetration = 0.38, shieldMultiplier = 1.0,
		fireMode = "Auto", rpm = 560, magazine = 100, reserve = 300, reloadTime = 4.2,
		spreadBase = 2.4, spreadPerShot = 0.28, recoil = 1.4, adsSpread = 0.85,
		range = 440, falloffStart = 90, falloffEnd = 250, falloffMin = 0.52, adsZoom = 1.8, coreAugmentSlots = 1,
		noiseRange = 115, noiseLoudness = 1.15,
	},
	{
		id = "P05", displayName = "Magnum", category = "Pistol",
		displayCategory = "Heavy Pistol",
		unlockRank = 3, cost = 450,
		damage = 38, armorPenetration = 0.4, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 180, magazine = 8, reserve = 48, reloadTime = 1.7,
		spreadBase = 1.6, spreadPerShot = 0.7, recoil = 1.4, adsSpread = 0.5,
		range = 300, falloffStart = 60, falloffEnd = 200, falloffMin = 0.55, adsZoom = 1.7, coreAugmentSlots = 1,
		noiseRange = 85, noiseLoudness = 0.95,
	},
	{
		id = "P09", displayName = "Hornet", category = "Pistol",
		displayCategory = "Machine Pistol",
		unlockRank = 2, cost = 400,
		damage = 10, armorPenetration = 0.1, shieldMultiplier = 1.0,
		fireMode = "Auto", rpm = 900, magazine = 24, reserve = 144, reloadTime = 1.5,
		spreadBase = 2.6, spreadPerShot = 0.45, recoil = 0.9, adsSpread = 1.0,
		range = 110, falloffStart = 30, falloffEnd = 100, falloffMin = 0.35, adsZoom = 1.4, coreAugmentSlots = 1,
		noiseRange = 60, noiseLoudness = 0.75,
	},
	{
		id = "GL27", displayName = "Bulwark", category = "Launcher",
		displayCategory = "Grenade Launcher",
		unlockRank = 8, cost = 1600,
		damage = 130, armorPenetration = 0.45, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 60, magazine = 6, reserve = 18, reloadTime = 3.6,
		spreadBase = 0.8, spreadPerShot = 0.3, recoil = 2.4, adsSpread = 0.8,
		range = 200, falloffStart = 200, falloffEnd = 200, adsZoom = 1.5, coreAugmentSlots = 1,
		explosive = { radius = 15 },
		noiseRange = 132, noiseLoudness = 1.2,
	},
	{
		id = "RL17", displayName = "Lancet", category = "Launcher",
		displayCategory = "Rocket Launcher",
		unlockRank = 10, cost = 2200,
		damage = 260, armorPenetration = 0.75, shieldMultiplier = 1.0,
		fireMode = "Semi", rpm = 20, magazine = 1, reserve = 6, reloadTime = 3.8,
		spreadBase = 0.4, spreadPerShot = 0.6, recoil = 3.4, adsSpread = 0.4,
		range = 300, falloffStart = 300, falloffEnd = 300, adsZoom = 2.0, coreAugmentSlots = 1,
		explosive = { radius = 12 },
		noiseRange = 150, noiseLoudness = 1.35,
	},
}

-- armory grouping order (category key -> label); UI iterates this so every weapon lands in a section
Weapons.CategoryOrder = {
	{ key = "Rifle", label = "ASSAULT RIFLES" },
	{ key = "SMG", label = "SUBMACHINE GUNS" },
	{ key = "Shotgun", label = "SHOTGUNS" },
	{ key = "Marksman", label = "MARKSMAN / PRECISION" },
	{ key = "LMG", label = "SUPPORT / LMG" },
	{ key = "Launcher", label = "LAUNCHERS" },
	{ key = "Pistol", label = "SIDEARMS" },
}

Weapons.ByCategory = {}
Weapons.ById = {}
for _, w in Weapons.List do
	Weapons.ById[w.id] = w
	local list = Weapons.ByCategory[w.category]
	if not list then list = {}; Weapons.ByCategory[w.category] = list end
	table.insert(list, w)
end

function Weapons.get(id: string)
	return Weapons.ById[id]
end


function Weapons.noiseFor(id: string): (number, number)
	local w = Weapons.ById[id]
	if not w then
		return 90, 1
	end
	local suppression = math.clamp(tonumber(w.noiseSuppression) or 0, 0, 0.85)
	local range = (tonumber(w.noiseRange) or 90) * (1 - suppression * 0.55)
	local loudness = (tonumber(w.noiseLoudness) or 1) * (1 - suppression)
	return range, loudness
end

return Weapons

