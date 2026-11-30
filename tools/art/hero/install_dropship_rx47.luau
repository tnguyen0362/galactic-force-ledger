-- Run in a Studio EDIT datamodel (execute_luau) with a Studio claim held. Idempotent.
-- Builds ReplicatedStorage.GF.Art.GF_DropshipRX47 from the uploaded RX-47B GLB (asset 91641149280904).
-- ArrivalCinematic prefers this template over GF_Dropship (falls back to the old one if absent).
-- Parts are renamed to the cinematic's DS_* convention; hull-local frame: nose +Z, ramp -Z, scale x3 of Blender metres.
local ASSET_ID = 91641149280904
local K = 3
local RS = game:GetService("ReplicatedStorage")
local art = RS:FindFirstChild("GF") and RS.GF:FindFirstChild("Art")
assert(art, "ReplicatedStorage.GF.Art missing")
local old = art:FindFirstChild("GF_DropshipRX47")
if old then old:Destroy() end

local NAME = {
	Fuselage = "DS_Hull",
	Thruster_Front_L = "DS_NacelleFL", Thruster_Front_R = "DS_NacelleFR",
	Thruster_Rear_L = "DS_NacelleRL", Thruster_Rear_R = "DS_NacelleRR",
	Gear_Front_L = "DS_GearFL", Gear_Front_R = "DS_GearFR", Gear_Rear_L = "DS_GearRL", Gear_Rear_R = "DS_GearRR",
	RearRamp = "DS_RampMain", RampExtension = "DS_RampExt1", RampSlide2 = "DS_RampExt2",
	Hydraulic_L = "DS_HydCylL", Hydraulic_R = "DS_HydCylR", HydRod_L = "DS_HydRodL", HydRod_R = "DS_HydRodR",
}

local loaded = game:GetService("InsertService"):LoadAsset(ASSET_ID)
local model = Instance.new("Model")
model.Name = "GF_DropshipRX47"
for _, d in loaded:GetDescendants() do
	if d:IsA("MeshPart") then
		local n = d.Name:gsub("%.%d+$", ""):gsub("^RX47_", "")
		local p = d:Clone()
		for _, c in p:GetChildren() do
			if not c:IsA("SurfaceAppearance") then c:Destroy() end
		end
		p.Name = NAME[n] or n
		p.Size = d.Size * K
		p.CFrame = CFrame.new(d.Position * K) * (d.CFrame - d.Position)
		p.Color = Color3.new(1, 1, 1)
		p.Material = Enum.Material.SmoothPlastic
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.Massless = true
		p.CollisionFidelity = Enum.CollisionFidelity.Box
		p.Parent = model
	end
end
loaded:Destroy()
model.PrimaryPart = model:FindFirstChild("DS_Hull")
model:SetAttribute("GF_AssetId", ASSET_ID)
model.Parent = art
return "GF_DropshipRX47 parts=" .. #model:GetChildren()
