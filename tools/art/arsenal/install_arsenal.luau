-- Arsenal v3 installer. Run in an EDIT DataModel with a Studio claim (see tools/art/STUDIO_WINDOW_RUNBOOK.md).
-- Paste arsenal_data.luau's table into DATA below (or require it if you have it as a ModuleScript).
-- Result: ServerStorage.GF.Art.Arsenal.<WID> = Model (faces -Z) with Attachments on PrimaryPart.
-- NOT yet run anywhere. Imported assets arrive rotated 180deg about Y (verified on AR01, asset 104446005321172),
-- so each model is pivoted back with Angles(0, pi, 0) and attachment offsets are in the corrected frame.
local DATA = nil -- <- paste `return {...}` body from arsenal_data.luau here, e.g. local DATA = { AR01 = {...}, ... }
assert(DATA, "paste arsenal_data.luau table into DATA")

local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")
local gf = ServerStorage:FindFirstChild("GF") or Instance.new("Folder", ServerStorage)
gf.Name = "GF"
local art = gf:FindFirstChild("Art") or Instance.new("Folder", gf)
art.Name = "Art"
local folder = art:FindFirstChild("Arsenal") or Instance.new("Folder", art)
folder.Name = "Arsenal"

local failed = {}
for wid, info in pairs(DATA) do
	local ok, res = pcall(function() return InsertService:LoadAsset(info.assetId) end)
	if not ok then table.insert(failed, wid .. ": " .. tostring(res)) continue end
	local inner = res:FindFirstChildWhichIsA("Model") -- AR01_Weapon_Root
	if not inner then table.insert(failed, wid .. ": no model") res:Destroy() continue end
	inner.Name = wid
	local old = folder:FindFirstChild(wid)
	if old then old:Destroy() end
	inner.Parent = folder
	res:Destroy()
	-- remove PackageLink noise, anchor parts, pick primary
	for _, d in ipairs(inner:GetDescendants()) do
		if d:IsA("PackageLink") then d:Destroy() end
		if d:IsA("BasePart") then d.Anchored = false d.CanCollide = false d.Massless = true end
	end
	local origin = inner:GetPivot()
	inner:PivotTo(origin * CFrame.Angles(0, math.pi, 0))
	-- primary part = largest part; weld the rest to it
	local primary, best = nil, -1
	for _, d in ipairs(inner:GetDescendants()) do
		if d:IsA("BasePart") then
			local v = d.Size.X * d.Size.Y * d.Size.Z
			if v > best then best, primary = v, d end
		end
	end
	inner.PrimaryPart = primary
	for _, d in ipairs(inner:GetDescendants()) do
		if d:IsA("BasePart") and d ~= primary then
			local w = Instance.new("WeldConstraint")
			w.Part0, w.Part1, w.Parent = primary, d, primary
		end
	end
	-- attachments at the corrected pivot
	-- offsets are in a world-aligned frame at the pivot (model sits at identity orientation, faces -Z after the fix)
	local pivotPos = inner:GetPivot().Position
	for name, off in pairs(info.att) do
		local a = Instance.new("Attachment")
		a.Name = name
		a.WorldCFrame = CFrame.new(pivotPos + off)
		a.Parent = primary
	end
	inner:SetAttribute("GF_AssetId", info.assetId)
	inner:SetAttribute("GF_ArsenalVersion", "v3")
end
print("arsenal installed", #failed == 0 and "ok" or table.concat(failed, "; "))
