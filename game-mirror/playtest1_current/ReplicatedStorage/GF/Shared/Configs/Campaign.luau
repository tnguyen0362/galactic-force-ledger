--!strict
-- Galactic War strategic layer config (spec section 13): eight territories, two per biome, connected
-- map. Each territory carries liberation progress 0-100, a state and a battlefront flag; neighbors
-- open as fronts flip Human. Values here are static geography - the live numbers persist server-side.
local Campaign = {}

-- Territory geography binding (2026-12-01, owner directive "a dedicated terrain for each place"):
-- every territory pins the geographical foundation pool its missions generate from. The geo seed
-- still varies per deploy — rotation/mirror/heightScale/layout all shift — but the landform
-- character is permanent, so a planet is a place you learn. biomeOverride (WhiteRidge) re-dresses
-- a foundation's ecology: the Teton valley as alpine tundra is honest geography, since biome is
-- vegetation/palette/weather while the heightfield is only shape. Pools of several foundations
-- (RedMesa/IronMarch) group same-character landforms — canyon country is canyon country.
--   fv1 teton valley  fv2 forest hunter  fv4 forest      fv5/fv6 arid canyon-plateau  fv7 caldera
--   fv8 arid plateau  fv9 tundra hunter  fv10 sandhills  fv11 coast+sea               fv12 dunes
Campaign.Territories = {
	{ id = "VerdantReach", biome = "forest", foundations = { "fv2" }, neighbors = { "ThornBasin", "AshenDivide" } },
	{ id = "ThornBasin", biome = "forest", foundations = { "fv4" }, neighbors = { "VerdantReach", "IronMarch" } },
	{ id = "AshenDivide", biome = "ash", foundations = { "fv7" }, neighbors = { "VerdantReach", "RedMesa", "Frostline" } },
	{ id = "RedMesa", biome = "ash", foundations = { "fv5", "fv6", "fv12" }, neighbors = { "AshenDivide", "WhiteRidge" } },
	{ id = "Frostline", biome = "frost", foundations = { "fv9" }, neighbors = { "AshenDivide", "WhiteRidge", "IronMarch" } },
	{ id = "WhiteRidge", biome = "frost", foundations = { "fv1" }, biomeOverride = "Tundra", neighbors = { "RedMesa", "Frostline", "FoundryBelt" } },
	{ id = "IronMarch", biome = "iron", foundations = { "fv8", "fv10" }, neighbors = { "ThornBasin", "Frostline", "FoundryBelt" } },
	{ id = "FoundryBelt", biome = "iron", foundations = { "fv11" }, neighbors = { "WhiteRidge", "IronMarch" } },
}

Campaign.DisplayName = {
	VerdantReach = "Verdant Reach",
	ThornBasin = "Thorn Basin",
	AshenDivide = "Ashen Divide",
	RedMesa = "Red Mesa",
	Frostline = "Frostline",
	WhiteRidge = "White Ridge",
	IronMarch = "Iron March",
	FoundryBelt = "Foundry Belt",
}

Campaign.ById = {}
for _, territory in ipairs(Campaign.Territories) do
	Campaign.ById[territory.id] = territory
end

-- Campaign point formula constants: round(10 * difficultyWeight * typeWeight * (1 + .20 * (Pqualified - 1)))
Campaign.DifficultyWeight = { Easy = 0.8, Normal = 1, Hard = 1.35, Extreme = 1.7 }
Campaign.FamilyWeight = { Sabotage = 1, Recovery = 1, Defense = 1, Elimination = 1, Conquest = 1.25 }

function Campaign.pointsFor(difficulty: string?, family: string?, pqualified: number?): number
	local dw = Campaign.DifficultyWeight[tostring(difficulty or "Normal")] or 1
	local fw = Campaign.FamilyWeight[tostring(family or "Sabotage")] or 1
	local p = math.clamp(math.floor(tonumber(pqualified) or 1), 1, 4)
	return math.floor(10 * dw * fw * (1 + 0.20 * (p - 1)) + 0.5)
end

-- Cold-start phase target (spec: initial 10/day -> 200 points) until trailing 7-day observation exists.
Campaign.ColdStartTarget = 200
-- Human defense phase cadence in seconds (72h).
Campaign.DefensePhaseSeconds = 72 * 3600

return Campaign
