--!strict
-- UIPlatform: cross-platform UI plumbing (docs/UI_CASE_STUDIES.md).
--  1. safe area: every game ScreenGui lays out inside the device safe insets (notch / TV-safe)
--  2. gamepad focus: one shared amber focus ring for D-pad / stick navigation
--  3. B = back: closes the open menu on gamepad
--  4. prompt bar: bottom-edge button hints that match the active device (hidden on desktop-idle / touch)
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Platform = require(ReplicatedStorage:WaitForChild("GF"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("Platform"))
local Tokens = require(ReplicatedStorage.GF.Shared.UI.Tokens)

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

-- full-bleed surfaces keep the whole screen
local FULL_BLEED = {
	LoadingScreen = true, GF_Loading = true, VirtualCursor = true, CinematicUI = true,
	GF_Cinematic = true, GF_Arrival = true, GF_PromptBar = true, GF_ArrivalCinematic = true,
}

local function applyInsets(gui: Instance)
	if not gui:IsA("ScreenGui") or FULL_BLEED[gui.Name] then return end
	if gui.Name:find("Cine") or gui.Name:find("Loading") or gui.Name:find("Arrival") then return end
	pcall(function() gui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets end)
end
for _, g in ipairs(playerGui:GetChildren()) do applyInsets(g) end
playerGui.ChildAdded:Connect(applyInsets)

-- ---------------------------------------------------------------------------
-- shared focus ring
-- ---------------------------------------------------------------------------
local ring = Instance.new("Frame")
ring.Name = "GF_FocusRing"
ring.BackgroundTransparency = 1
ring.BorderSizePixel = 0
ring.Size = UDim2.new(1, 6, 1, 6)
ring.Position = UDim2.new(0, -3, 0, -3)
local stroke = Instance.new("UIStroke")
stroke.Color = Tokens.Color.accentSelect
stroke.Thickness = 2
stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
stroke.Parent = ring
pcall(function() playerGui.SelectionImageObject = ring end)

-- ---------------------------------------------------------------------------
-- prompt bar
-- ---------------------------------------------------------------------------
local bar = Instance.new("ScreenGui")
bar.Name = "GF_PromptBar"
bar.ResetOnSpawn = false
bar.DisplayOrder = 50
bar.IgnoreGuiInset = true
bar.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
bar.Enabled = false
bar.Parent = playerGui

local strip = Instance.new("Frame")
strip.Name = "Strip"
strip.AnchorPoint = Vector2.new(0.5, 1)
strip.Position = UDim2.new(0.5, 0, 1, -12)
strip.Size = UDim2.new(0, 0, 0, 30)
strip.AutomaticSize = Enum.AutomaticSize.X
strip.BackgroundColor3 = Tokens.Color.panelInset
strip.BackgroundTransparency = 0.2
strip.BorderSizePixel = 0
strip.Parent = bar
local sStroke = Instance.new("UIStroke")
sStroke.Color = Tokens.Color.border
sStroke.Transparency = 0.4
sStroke.Parent = strip
local layout = Instance.new("UIListLayout")
layout.FillDirection = Enum.FillDirection.Horizontal
layout.VerticalAlignment = Enum.VerticalAlignment.Center
layout.Padding = UDim.new(0, 18)
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = strip
local pad = Instance.new("UIPadding")
pad.PaddingLeft = UDim.new(0, 14)
pad.PaddingRight = UDim.new(0, 14)
pad.Parent = strip

local function addHint(action: string, label: string, order: number)
	local glyph = Platform.glyph(action)
	if glyph == "" then return end
	local f = Instance.new("Frame")
	f.BackgroundTransparency = 1
	f.Size = UDim2.new(0, 0, 1, 0)
	f.AutomaticSize = Enum.AutomaticSize.X
	f.LayoutOrder = order
	f.Parent = strip
	local l = Instance.new("UIListLayout")
	l.FillDirection = Enum.FillDirection.Horizontal
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	l.Padding = UDim.new(0, 7)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Parent = f
	local chip = Instance.new("TextLabel")
	chip.AutomaticSize = Enum.AutomaticSize.X
	chip.Size = UDim2.new(0, 0, 0, 18)
	chip.BackgroundColor3 = Tokens.Color.accentSelect
	chip.BorderSizePixel = 0
	chip.Font = Enum.Font.Code
	chip.TextSize = 13
	chip.TextColor3 = Color3.fromRGB(20, 22, 26)
	chip.Text = glyph
	chip.LayoutOrder = 1
	chip.Parent = f
	local cp = Instance.new("UIPadding")
	cp.PaddingLeft = UDim.new(0, 6)
	cp.PaddingRight = UDim.new(0, 6)
	cp.Parent = chip
	local t = Instance.new("TextLabel")
	t.AutomaticSize = Enum.AutomaticSize.X
	t.Size = UDim2.new(0, 0, 0, 18)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.GothamMedium
	t.TextSize = 12
	t.TextColor3 = Tokens.Color.textPrimary
	t.Text = string.upper(label)
	t.LayoutOrder = 2
	t.Parent = f
end

local function menuOpen(): boolean
	return workspace:GetAttribute("GF_UIOpen") == true or workspace:GetAttribute("StationUIOpen") == true
end

local function rebuildBar()
	for _, c in ipairs(strip:GetChildren()) do
		if c:IsA("Frame") then c:Destroy() end
	end
	local kind = Platform.kind()
	local show = menuOpen() and kind ~= "Touch"
	bar.Enabled = show
	if not show then return end
	addHint("confirm", "Select", 1)
	addHint("back", "Back", 2)
	if kind == "Gamepad" then
		addHint("bumperL", "Prev tab", 3)
		addHint("bumperR", "Next tab", 4)
	end
end
workspace:GetAttributeChangedSignal("GF_UIOpen"):Connect(rebuildBar)
workspace:GetAttributeChangedSignal("StationUIOpen"):Connect(rebuildBar)
Platform.Changed:Connect(rebuildBar)
rebuildBar()

-- ---------------------------------------------------------------------------
-- B = back (gamepad): press the open menu's Close/Back button
-- ---------------------------------------------------------------------------
local VirtualInputManager = game:GetService("VirtualInputManager")
local function findBack(): GuiButton?
	for _, gui in ipairs(playerGui:GetChildren()) do
		if gui:IsA("ScreenGui") and gui.Enabled and gui.Name ~= "GF_PromptBar" then
			for _, d in ipairs(gui:GetDescendants()) do
				if d:IsA("GuiButton") and d.Visible then
					local n = string.lower(d.Name)
					if n == "close" or n == "closebutton" or n == "back" or n == "btn_close" then
						return d
					end
				end
			end
		end
	end
	return nil
end

ContextActionService:BindActionAtPriority("GF_MenuBack", function(_, state)
	if state ~= Enum.UserInputState.Begin or not menuOpen() then
		return Enum.ContextActionResult.Pass
	end
	local b = findBack()
	if not b then return Enum.ContextActionResult.Pass end
	local p = b.AbsolutePosition + b.AbsoluteSize / 2
	local inset = GuiService:GetGuiInset()
	VirtualInputManager:SendMouseButtonEvent(p.X, p.Y + inset.Y, 0, true, game, 0)
	task.delay(0.05, function()
		VirtualInputManager:SendMouseButtonEvent(p.X, p.Y + inset.Y, 0, false, game, 0)
	end)
	return Enum.ContextActionResult.Sink
end, false, Enum.ContextActionPriority.Low.Value, Enum.KeyCode.ButtonB)

-- LB / RB cycle the section tabs of whichever menu exposes a SectionRail (armory)
local tabIndex = 1
local function pressButton(b: GuiButton)
	local p = b.AbsolutePosition + b.AbsoluteSize / 2
	local inset = GuiService:GetGuiInset()
	VirtualInputManager:SendMouseButtonEvent(p.X, p.Y + inset.Y, 0, true, game, 0)
	task.delay(0.05, function()
		VirtualInputManager:SendMouseButtonEvent(p.X, p.Y + inset.Y, 0, false, game, 0)
	end)
end
local function cycleTabs(step: number)
	for _, gui in ipairs(playerGui:GetChildren()) do
		if gui:IsA("ScreenGui") and gui.Enabled then
			local rail = gui:FindFirstChild("SectionRail", true)
			if rail then
				local tabs = {}
				for _, c in ipairs(rail:GetChildren()) do
					if c:IsA("GuiButton") and c.Visible then table.insert(tabs, c) end
				end
				table.sort(tabs, function(a, b)
					return a.AbsolutePosition.X + a.AbsolutePosition.Y < b.AbsolutePosition.X + b.AbsolutePosition.Y
				end)
				if #tabs > 0 then
					tabIndex = ((tabIndex - 1 + step) % #tabs) + 1
					pressButton(tabs[tabIndex])
				end
				return
			end
		end
	end
end
ContextActionService:BindActionAtPriority("GF_MenuTabs", function(_, state, input)
	if state ~= Enum.UserInputState.Begin or not menuOpen() then
		return Enum.ContextActionResult.Pass
	end
	cycleTabs(if input.KeyCode == Enum.KeyCode.ButtonR1 then 1 else -1)
	return Enum.ContextActionResult.Sink
end, false, Enum.ContextActionPriority.Low.Value, Enum.KeyCode.ButtonL1, Enum.KeyCode.ButtonR1)
