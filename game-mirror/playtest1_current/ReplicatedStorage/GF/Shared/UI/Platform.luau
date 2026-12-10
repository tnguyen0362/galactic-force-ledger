--!strict
-- Platform: one place that answers "what is the player holding?" so every UI surface can adapt the
-- same way (docs/UI_CASE_STUDIES.md). Kinds: "Desktop" | "Touch" | "Gamepad".
-- Test overrides (workspace attributes): GF_ForceMobile, GF_ForceConsole, GF_ForcePlayStation.
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")

local Platform = {}

local changed = Instance.new("BindableEvent")
Platform.Changed = changed.Event

function Platform.kind(): string
	if workspace:GetAttribute("GF_ForceConsole") == true then return "Gamepad" end
	if workspace:GetAttribute("GF_ForceMobile") == true then return "Touch" end
	if GuiService:IsTenFootInterface() then return "Gamepad" end
	local preferred = UserInputService.PreferredInput
	if preferred == Enum.PreferredInput.Touch then return "Touch" end
	if preferred == Enum.PreferredInput.Gamepad then return "Gamepad" end
	if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then return "Touch" end
	return "Desktop"
end

function Platform.isGamepad(): boolean return Platform.kind() == "Gamepad" end
function Platform.isTouch(): boolean return Platform.kind() == "Touch" end

local function isPlayStation(): boolean
	if workspace:GetAttribute("GF_ForcePlayStation") == true then return true end
	local ok, label = pcall(function()
		return UserInputService:GetStringForKeyCode(Enum.KeyCode.ButtonA)
	end)
	return ok and (label == "ButtonCross" or label == "Cross")
end

local GLYPH_XBOX = { confirm = "A", back = "B", alt = "X", extra = "Y", bumperL = "LB", bumperR = "RB" }
local GLYPH_PS = { confirm = "\u{2715}", back = "\u{25CB}", alt = "\u{25A1}", extra = "\u{25B3}", bumperL = "L1", bumperR = "R1" }
local GLYPH_KBM = { confirm = "ENTER", back = "ESC", alt = "F", extra = "G", bumperL = "Q", bumperR = "E" }
local GLYPH_TOUCH = { confirm = "TAP", back = "BACK", alt = "", extra = "", bumperL = "", bumperR = "" }

-- action: confirm | back | alt | extra | bumperL | bumperR
function Platform.glyph(action: string): string
	local k = Platform.kind()
	if k == "Gamepad" then
		return (if isPlayStation() then GLYPH_PS else GLYPH_XBOX)[action] or ""
	elseif k == "Touch" then
		return GLYPH_TOUCH[action] or ""
	end
	return GLYPH_KBM[action] or ""
end

-- scale applied to text-heavy menus so 10-foot viewing stays legible (HUD handles its own scale)
function Platform.menuScale(): number
	return if Platform.kind() == "Gamepad" then 1.15 else 1
end

local last = Platform.kind()
local function recheck()
	local now = Platform.kind()
	if now ~= last then
		last = now
		workspace:SetAttribute("GF_Platform", now)
		changed:Fire(now)
	end
end
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(recheck)
UserInputService.LastInputTypeChanged:Connect(recheck)
workspace:GetAttributeChangedSignal("GF_ForceMobile"):Connect(recheck)
workspace:GetAttributeChangedSignal("GF_ForceConsole"):Connect(recheck)
workspace:SetAttribute("GF_Platform", last)

return Platform
