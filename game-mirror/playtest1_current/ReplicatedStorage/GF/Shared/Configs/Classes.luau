--!strict
-- Soft classes: SIMPLIFIED to a single neutral class per owner directive 2026-11-30
-- ("make the game more simple for now — one class and five distinct troops").
-- The Trooper has NO personal or team passives: weapon + skill gameplay only, nothing
-- hidden to balance. The four spec classes are preserved in Classes.Suspended below —
-- restoring them is a config edit, not a rewrite.
local Classes = {}

Classes.List = {
	{
		id = "Trooper", displayName = "Trooper",
		-- no personal/team keys at all: a neutral class is a structural absence of modifiers,
		-- not a zero value. Consumers must tolerate their absence (ClassService does).
		suggested = { primary = "AR01", ability = "Airstrike" },
	},
}

-- SUSPENDED (owner directive 2026-11-30, reversible): the spec's four soft classes.
-- These are not in rotation; nothing reads Classes.Suspended except archival interest.
Classes.Suspended = {
	{
		id = "Assault", displayName = "Assault",
		personal = { stat = "ReloadSpeed", value = 0.10 },
		team = { stat = "ReloadSpeed", value = 0.05 },
		suggested = { primary = "AR01", ability = "Airstrike" },
	},
	{
		id = "Heavy", displayName = "Heavy",
		personal = { stat = "MaxShield", value = 0.15 },
		team = { stat = "MaxShield", value = 0.05 },
		suggested = { primary = "LMG12", ability = "DomeShield" },
	},
	{
		id = "Recon", displayName = "Recon",
		personal = { stat = "DodgeRecharge", value = 0.15 },
		team = { stat = "MoveSpeed", value = 0.05 },
		suggested = { primary = "MR07", ability = "Airstrike" },
	},
	{
		id = "Support", displayName = "Support",
		personal = { stat = "ReviveSpeed", value = 0.20 },
		team = { stat = "HealthRegen", value = 0.10 },
		suggested = { primary = "AR01", ability = "Sentry" },
	},
}

-- Hard cap on stacked modifiers so squads cannot exploit speed/reload.
-- Spec caps: movement/reload rate modifiers cap at +25% including Augments; shield capacity cap +25%.
-- Retained while classes are simplified: Augments share these caps, and the suspended classes
-- need them intact for a clean return.
Classes.ModifierCaps = {
	ReloadSpeed = 0.25,
	MoveSpeed = 0.25,
	MaxShield = 0.25,
	HealthRegen = 0.25,
	ReviveSpeed = 0.35,
	DodgeRecharge = 0.30,
}

Classes.ById = {}
for _, c in Classes.List do Classes.ById[c.id] = c end

function Classes.get(id: string)
	return Classes.ById[id]
end

return Classes
