--!strict
-- Encounter hierarchy: the Ascendancy's complete military opposition ladder (spec sections 4/5/69).
-- One authoritative definition table shared by generation (operation encounter sampling), runtime
-- (pressure budgets, pacing), presentation (encounter identity) and rewards (source ids).
-- Encounter rarity here is MILITARY PRESTIGE — deliberately separate from item/Augment rarity.

local EncounterHierarchy = {}

-- encounter classifications with initial duration targets (seconds) and pressure costs.
-- Pressure cost units feed the director budget (spec section 66): ordinary infantry baseline 1.
EncounterHierarchy.Class = {
	RegularInfantry = {
		rarity = "common",
		durationTarget = { 15, 45 },
		pressureCost = 1,
		rewardSource = "RegularInfantry",
	},
	SpectreDivision = {
		rarity = "uncommon",
		durationTarget = { 45, 90 },
		pressureCost = 4,
		rewardSource = "SpectreEncounter",
	},
	Bastion = {
		rarity = "uncommon",
		durationTarget = { 60, 120 },
		pressureCost = 6,
		rewardSource = "Bastion",
	},
	RevenantDivision = {
		rarity = "rare",
		durationTarget = { 120, 180 },
		pressureCost = 8,
		rewardSource = "RevenantEncounter",
	},
	BastionSiege = {
		rarity = "rare",
		durationTarget = { 120, 180 },
		pressureCost = 10,
		rewardSource = "BastionSiege",
	},
	MajorWarMachine = {
		rarity = "boss",
		durationTarget = { 240, 420 },
		pressureCost = 18,
		rewardSource = "MajorWarMachine",
	},
}

-- spec section 56: provisional per-operation occurrence probability of AT LEAST ONE optional
-- encounter of the type, by difficulty. Operation-level selection (not per-region rolls) —
-- the per-region compounding trap is explicitly called out in spec section 57.
EncounterHierarchy.OccurrenceChance = {
	SpectreDivision = { Easy = 0.15, Normal = 0.30, Hard = 0.45, Extreme = 0.60 },
	Bastion = { Easy = 0.10, Normal = 0.25, Hard = 0.40, Extreme = 0.55 },
	RevenantDivision = { Easy = 0.02, Normal = 0.06, Hard = 0.12, Extreme = 0.18 },
	BastionSiege = { Easy = 0.02, Normal = 0.05, Hard = 0.10, Extreme = 0.15 },
}

-- Spectre squad composition (spec section 12): 3-5 operators, variable composition drawn from
-- role pool. Weights bias toward assault; support is optional.
EncounterHierarchy.SpectreRoles = {
	{ id = "SpectreAssault", weight = 3 },
	{ id = "SpectreWeapons", weight = 2 },
	{ id = "SpectrePrecision", weight = 2 },
	{ id = "SpectreLeader", weight = 1.5 },
	{ id = "SpectreSupport", weight = 1 },
}

-- Revenant reference composition (spec section 16): exactly five, one per role. The squad IS
-- the miniboss — each operator carries a distinct capability vector contribution.
EncounterHierarchy.RevenantRoles = {
	{
		id = "RevenantLeader",
		displayName = "Revenant Leader",
		capabilityVector = { coordination = 1.0, heavyPressure = 0, precisionPressure = 0, mobility = 0.2, defensiveSupport = 0 },
	},
	{
		id = "RevenantAssault",
		displayName = "Revenant Assault Specialist",
		capabilityVector = { coordination = 0, heavyPressure = 0, precisionPressure = 0, mobility = 1.0, defensiveSupport = 0 },
	},
	{
		id = "RevenantWeapons",
		displayName = "Revenant Weapons Specialist",
		capabilityVector = { coordination = 0, heavyPressure = 1.0, precisionPressure = 0, mobility = 0, defensiveSupport = 0 },
	},
	{
		id = "RevenantPrecision",
		displayName = "Revenant Precision Specialist",
		capabilityVector = { coordination = 0, heavyPressure = 0, precisionPressure = 1.0, mobility = 0.2, defensiveSupport = 0 },
	},
	{
		id = "RevenantDefense",
		displayName = "Revenant Defense Specialist",
		capabilityVector = { coordination = 0, heavyPressure = 0, precisionPressure = 0, mobility = 0, defensiveSupport = 1.0 },
	},
}

-- Bastion vehicle family (spec sections 26/28/31): shared chassis architecture, modular variation.
-- Speeds are preliminary references, calibrated against verified player movement.
EncounterHierarchy.BastionVariants = {
	Standard = {
		speed = 12.5, speedRange = { 10, 15 },
		hullHealth = 4200,
		dimensions = { length = 28, width = 17, height = 11 },
		turretOmegaMax = math.rad(50), -- turret yaw rate cap, radians/s
		hullOmegaMax = math.rad(28),
		accel = 6, brake = 10,
	},
	Vanguard = {
		speed = 17, speedRange = { 14, 20 },
		hullHealth = 3200,
		dimensions = { length = 26, width = 16, height = 10 },
		turretOmegaMax = math.rad(65),
		hullOmegaMax = math.rad(36),
		accel = 9, brake = 12,
	},
	Bulwark = {
		speed = 9, speedRange = { 7, 11 },
		hullHealth = 5600,
		dimensions = { length = 29, width = 18, height = 12 },
		turretOmegaMax = math.rad(40),
		hullOmegaMax = math.rad(22),
		accel = 5, brake = 9,
	},
	Siege = {
		speed = 9.5, speedRange = { 7, 12 },
		hullHealth = 9500,
		dimensions = { length = 42, width = 25, height = 19 },
		turretOmegaMax = math.rad(34),
		hullOmegaMax = math.rad(18),
		accel = 4, brake = 8,
	},
}

-- Bastion component layout (spec section 36): fictional game mechanics, not vehicle simulation.
-- Each component: health pool, body-damage transfer coefficient (eta), capabilities it enables,
-- components it protects (exposure chain), hitbox sizing guidance.
EncounterHierarchy.BastionComponents = {
	FrontArmor = {
		health = 900, eta = 0.05, -- armor eats damage, little transfers to hull
		protects = { "EnergyCore" },
		enables = {},
		exposedName = nil,
	},
	EnergyCore = {
		health = 700, eta = 2.0, -- the weakpoint: damage to core transfers amplified
		protects = {},
		enables = {},
		protectedBy = "FrontArmor", -- cannot be hit until the panel is destroyed
		damageMultiplier = 2.0,
	},
	MainCannon = {
		health = 800, eta = 0.4,
		protects = {},
		enables = { "HeavyCannonAttack" },
	},
	SensorAssembly = {
		health = 400, eta = 0.5,
		protects = {},
		enables = { "AimAcquisition" }, -- destruction degrades target acquisition, does not blind
	},
	LeftPropulsion = {
		health = 700, eta = 0.4,
		protects = {},
		enables = { "MobilityLeft" },
	},
	RightPropulsion = {
		health = 700, eta = 0.4,
		protects = {},
		enables = { "MobilityRight" },
	},
	SecondaryWeapon = {
		health = 500, eta = 0.3,
		protects = {},
		enables = { "SecondaryFire" },
		optional = true,
	},
}

-- major war machine identifiers (spec section 42). Leviathan is the reference boss.
EncounterHierarchy.WarMachines = {
	Leviathan = {
		displayName = "Leviathan Siege Walker",
		dimensions = { length = 55, width = 38, height = 36 },
		hullHealth = 26000,
		speed = 6.5,
		family = "HeavySiegeWalker",
	},
	Dreadnought = {
		displayName = "Dreadnought Siege Platform",
		family = "ArmoredSiegePlatform",
		reserved = true, -- design family registered, production deferred (spec: one exceptional boss first)
	},
	Citadel = {
		displayName = "Citadel Mobile Command Fortress",
		family = "MobileCommandFortress",
		reserved = true,
	},
}

-- Per-enemy pressure costs used by the encounter director's reinforcement economy. These are
-- deliberately separate from encounter-class costs above: a Spectre ENCOUNTER costs 4 as a rare
-- operation event, while each spawned operator still occupies infantry seats in the live budget.
-- Ordinary infantry remains the 1-cost baseline (spec section 11/66).
EncounterHierarchy.EnemyPressure = {
	Rifleman = 0.5, -- fodder pivot: chaff is nearly free; specialists carry the cost
	Scout = 1,
	Marksman = 1.5,
	Heavy = 2.5,
	Officer = 2,
	SpectreAssault = 1.8,
	SpectreWeapons = 2.4,
	SpectrePrecision = 1.9,
	SpectreLeader = 2.2,
	SpectreSupport = 1.8,
	RevenantLeader = 2.8,
	RevenantAssault = 2.2,
	RevenantWeapons = 2.7,
	RevenantPrecision = 2.3,
	RevenantDefense = 2.4,
	BastionWalker = 6,
	HighMarshalVeyr = 6,
}

-- Wave doctrine data. The director owns timing/target selection; NPCSquads owns conversion of
-- these sizes into a composed squad. SIMPLIFIED COMPOSITION (owner directive 2026-11-30):
-- squads are authored by size with guaranteed role coverage instead of chance-rolled slots.
-- Difficulty scales squad size and cadence, never hit points.
EncounterHierarchy.WaveDoctrine = {
	recon = {
		size = { 4, 6 }, -- still the quietest phase, but a patrol is now a squad not a pair
		maxMembers = 6,
	},
	contact = {
		size = { 8, 11 }, -- fodder pivot: contact means a rifle mass with specialists inside
		maxMembers = 11,
	},
	assault = {
		size = { 10, 13 },
		maxMembers = 13,
	},
	extraction = {
		size = { 10, 14 }, -- extraction pressure is the overwhelming moment
		maxMembers = 14,
	},
}

-- Authored squad composition: index = squad size, value = the exact roster, in spawn order.
-- Coverage is guaranteed by construction: every squad of 3+ has an Officer (leader),
-- engager mass (Rifleman), and support slots (Marksman overwatch / Heavy anchor / Scout
-- flanker) as size allows. The squad AI's role machinery (leader/flanker/engager/anchor/
-- precision) then has the raw material it needs in every squad. Officer density is THE
-- tuning knob: officers call reinforcements on causal evidence, so size-3+ squads being
-- officered makes the faction react as a coherent army — if playtest says that's too much
-- escalation, the size-3 officer slot is the first thing to downgrade.
-- Costs at current EnemyPressure: size2 = 2.0, size3 = 4.0, size4 = 5.5, size5 = 7.5, size6 = 9.0.
-- Checked against wave phase cost caps (contact 4.2 / assault 5.8 / extraction 7.2 + escalation):
-- contact affords size 3, assault size 4, extraction size 4-5 scaling with escalation. If a cap
-- cannot afford a larger squad the wave degrades to a smaller authored squad — coverage is
-- preserved at every size, never diluted into random singles.
EncounterHierarchy.SquadComposition = {
	-- Fodder doctrine: riflemen are the BODY of every squad. Specialists arrive in a fixed
	-- order as size grows — Officer first (the squad needs its visible leader), then Scout
	-- (flanker), Marksman (overwatch), Heavy last (the anchor, only in serious squads).
	-- Rifle share: size3 67% / size5 60% / size8 62% / size10 60% / size14 71%.
	[1] = { "Rifleman" },
	[2] = { "Rifleman", "Rifleman" }, -- pure chaff pair
	[3] = { "Officer", "Rifleman", "Rifleman" }, -- 3.0 — leader + mass
	[4] = { "Officer", "Rifleman", "Rifleman", "Rifleman" }, -- 3.5
	[5] = { "Officer", "Rifleman", "Rifleman", "Rifleman", "Scout" }, -- 4.5 — adds flanker
	[6] = { "Officer", "Rifleman", "Rifleman", "Rifleman", "Scout", "Marksman" }, -- 6.0 — adds overwatch
	[7] = { "Officer", "Rifleman", "Rifleman", "Rifleman", "Rifleman", "Scout", "Marksman" }, -- 6.5
	[8] = { "Officer", "Rifleman", "Rifleman", "Rifleman", "Rifleman", "Rifleman", "Scout", "Marksman" }, -- 7.0
	[9] = { "Officer", "Rifleman", "Rifleman", "Rifleman", "Rifleman", "Rifleman", "Scout", "Marksman", "Heavy" }, -- 9.5 — the anchor arrives
}
-- Sizes beyond the table extrapolate with additional Riflemen (engager mass).

-- Easy-mode substitutions: elites stay scarce on Easy (was DifficultyEliteFrequency.Easy = 0).
-- Officer slots downgrade to Rifleman, Heavy slots to Marksman — squads keep their size and
-- shape but lose coordination (no reinforcement callers) and anchor weight.
EncounterHierarchy.EasySubstitute = {
	Officer = "Rifleman",
	Heavy = "Marksman",
}

function EncounterHierarchy.classOf(encounterType: string): any
	return EncounterHierarchy.Class[encounterType]
end

function EncounterHierarchy.pressureCost(encounterType: string): number
	local c = EncounterHierarchy.Class[encounterType]
	return c and c.pressureCost or 1
end

function EncounterHierarchy.enemyPressureCost(enemyId: string): number
	return EncounterHierarchy.EnemyPressure[enemyId] or 1
end

function EncounterHierarchy.waveDoctrine(phase: string): any
	return EncounterHierarchy.WaveDoctrine[phase] or EncounterHierarchy.WaveDoctrine.contact
end

return EncounterHierarchy
