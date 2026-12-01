--!strict
-- WeaponVisuals — builds the cosmetic viewmodel for a weapon id from the Blender arsenal (v3).
-- The old primitive-part library was removed 2026-12-01 (owner call); every weapon now comes from
-- ReplicatedStorage.GF.Art.Arsenal.<WID> (installed by tools/art/arsenal/install_arsenal.luau).
-- Coordinate convention: -Z forward (barrel), +Z rearward (stock), -Y down (magazine).
-- The mesh pivot IS the legacy grip-root frame (Grip_Primary ~(0,-0.22,0.1)), so the standard contract
-- applies: invisible Grip root as PrimaryPart, cosmetic mass anchored with it, consumers PivotTo as before.
-- Barrel-tip fx read the Muzzle_Attachment attachment (Weapon.luau falls back to it).

local WeaponVisuals = {}

local function findTemplate(weaponId)
	local rs = game:GetService("ReplicatedStorage")
	local gf = rs:FindFirstChild("GF")
	local art = gf and gf:FindFirstChild("Art")
	local arsenal = art and art:FindFirstChild("Arsenal")
	local template = arsenal and arsenal:FindFirstChild(weaponId)
	if template and template:IsA("Model") then
		return template
	end
	return nil
end

function WeaponVisuals.build(weaponId, weldTo)
	local template = findTemplate(weaponId)
	if not template then
		return nil
	end
	local inner = template:Clone()
	inner.Name = "ArsenalMesh"
	local model = Instance.new("Model")
	model.Name = "GF_Viewmodel"
	local root = Instance.new("Part")
	root.Name = "Grip"
	root.Size = Vector3.new(0.16, 0.22, 0.5)
	root.Transparency = 1
	root.CanCollide = false
	root.CanQuery = false
	root.CanTouch = false
	root.Massless = true
	root.Anchored = true
	root.CFrame = inner:GetPivot()
	root.Parent = model
	model.PrimaryPart = root
	-- anchor-everything: the assembly is PivotTo-driven per frame, never physics.
	for _, d in inner:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.Massless = true
			d.CastShadow = false
		end
	end
	inner.Parent = model
	return model
end

function WeaponVisuals.has(weaponId)
	return findTemplate(weaponId) ~= nil
end

return WeaponVisuals
