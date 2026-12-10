-- Installs the Blender droid armor kit (gf-art-build/droidkit) onto ServerStorage.GF.Art.Hero_Asc2_<Arch> templates.
-- Run in Edit DM. Kit GLB imports rotated Ry(180) vs manifest; fix by root * Ry(pi) * loadedCF.
local IDS = {
	-- DROIDBODY assets (full body; originals hidden via Transparency=1)
	Rifleman = 90220475494194, Vanguard = 120231296721286, Marksman = 121826893204680,
	Heavy = 126557344764233, Commander = 89349562384857, Archon = 122277623111589,
}
local MAT = {
	GUN  = {Color3.fromRGB(88,93,102), Enum.Material.Metal},
	DARK = {Color3.fromRGB(18,19,23),    Enum.Material.Metal},
	AMB  = {Color3.fromRGB(255,158,26),  Enum.Material.Neon},
}
local function install(arch)
	local t = game.ServerStorage.GF.Art:FindFirstChild("Hero_Asc2_" .. arch)
	if not t then return "missing template " .. arch end
	for _, d in ipairs(t:GetChildren()) do if d.Name:sub(1,4) == "Kit_" then d:Destroy() end end
	local kit = game:GetService("InsertService"):LoadAsset(IDS[arch])
	local root = t:FindFirstChild("HumanoidRootPart")
	local n = 0
	for _, p in ipairs(kit:GetDescendants()) do
		if p:IsA("BasePart") then
			local bone, mat = p.Name:match("^(.-)__(%u+)$")
			local bp = bone and t:FindFirstChild(bone)
			if bp and MAT[mat] then
				local c = p:Clone()
				for _, ch in ipairs(c:GetChildren()) do ch:Destroy() end
				c.Name = "Kit_" .. p.Name
				c.CFrame = root.CFrame * CFrame.Angles(0, math.pi, 0) * p.CFrame
				c.Color, c.Material = MAT[mat][1], MAT[mat][2]
				c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.Massless = false, false, false, false, true
				c.CastShadow = true
				c.Parent = t
				local w = Instance.new("WeldConstraint")
				w.Part0, w.Part1 = bp, c
				w.Parent = c
				n += 1
			end
		end
	end
	kit:Destroy()
	for _, nm in ipairs({"UpperTorso","LowerTorso","Head","UpperArmL","UpperArmR","LowerArmL","LowerArmR","HandL","HandR","UpperLegL","UpperLegR","LowerLegL","LowerLegR","FootL","FootR","TabardF","TabardB","Glow_Head","Glow_UpperTorso"}) do
		local p = t:FindFirstChild(nm); if p and p:IsA("BasePart") then p.Transparency = 1 end
	end
	t:SetAttribute("GF_DroidKit", IDS[arch])
	return arch .. " parts=" .. n
end
return install
