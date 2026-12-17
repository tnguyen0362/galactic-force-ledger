--!nonstrict
-- MobHitFlash: every Skarn flashes white for a beat when its Health drops, on every client, whoever
-- dealt the damage. Visual only. The engine renders at most 31 enabled Highlights per client, and
-- CharRim spends some on players, so live flashes are capped and each mob reuses one Highlight.

local TweenService = game:GetService("TweenService")

local MAX_LIVE = 10
local FLASH_IN = 0.35
local FLASH_TIME = 0.14
local BIG_HIT = 0.08 -- fraction of MaxHealth that earns a brighter flash

local live = 0
local tracked: { [Model]: boolean } = {}
local tweenInfo = TweenInfo.new(FLASH_TIME, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local function flash(model: Model, big: boolean)
	local h = model:FindFirstChild("GF_HitFlash") :: Highlight?
	if not h then
		if live >= MAX_LIVE then
			return
		end
		h = Instance.new("Highlight")
		h.Name = "GF_HitFlash"
		h.FillColor = Color3.fromRGB(255, 252, 235)
		h.OutlineTransparency = 1
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.Adornee = model:FindFirstChild("Rig") or model
		h.Enabled = false
		h.Parent = model
	end
	if not h.Enabled then
		if live >= MAX_LIVE then
			return
		end
		live += 1
		h.Enabled = true
	end
	h.FillTransparency = big and 0.15 or FLASH_IN
	local token = (h:GetAttribute("Token") or 0) + 1
	h:SetAttribute("Token", token)
	TweenService:Create(h, tweenInfo, { FillTransparency = 1 }):Play()
	task.delay(FLASH_TIME + 0.02, function()
		if h.Parent and h:GetAttribute("Token") == token and h.Enabled then
			h.Enabled = false
			live -= 1
		end
	end)
end

local function track(model: Model)
	if tracked[model] then
		return
	end
	tracked[model] = true
	local last = tonumber(model:GetAttribute("Health")) or 0
	local conn = model:GetAttributeChangedSignal("Health"):Connect(function()
		local h = tonumber(model:GetAttribute("Health")) or 0
		local max = tonumber(model:GetAttribute("MaxHealth")) or 1
		if h < last and model:GetAttribute("Dead") ~= true then
			flash(model, (last - h) >= max * BIG_HIT)
		end
		last = h
	end)
	model.AncestryChanged:Connect(function(_, parent)
		if parent == nil then
			conn:Disconnect()
			tracked[model] = nil
			local h = model:FindFirstChild("GF_HitFlash") :: Highlight?
			if h and h.Enabled then
				h.Enabled = false
				live -= 1
			end
		end
	end)
end

local function consider(inst: Instance)
	if inst:IsA("Model") and inst:GetAttribute("MobType") ~= nil then
		track(inst)
	end
end

for _, d in workspace:GetDescendants() do
	consider(d)
end
workspace.DescendantAdded:Connect(consider)
