--!strict
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Vitals = require(script.Parent.Services.VitalsService)
local BossPerception = require(script.Parent.Services.BossPerception)
local Bastion = {}
local active = {}
local FXFolder = nil
local function fxFolder()
	if FXFolder and FXFolder.Parent then return FXFolder end
	FXFolder = workspace:FindFirstChild("GF_FX")
	if not FXFolder then
		FXFolder = Instance.new("Folder")
		FXFolder.Name = "GF_FX"
		FXFolder.Parent = workspace
	end
	return FXFolder
end
local DARK = Color3.fromRGB(46, 50, 58)
local STEEL = Color3.fromRGB(96, 106, 120)
local RUST = Color3.fromRGB(112, 74, 56)
local AMBER = Color3.fromRGB(255, 176, 64)
local FIRE_TEXTURE = "rbxasset://textures/particles/fire_main.dds"
local SMOKE_TEXTURE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK_TEXTURE = "rbxasset://textures/particles/sparkles_main.dds"
local function part(model, name, size, cf, color, material, shape)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color or DARK
	p.Material = material or Enum.Material.Metal
	p.Anchored = true
	p.CanCollide = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then p.Shape = shape end
	p.Parent = model
	return p
end
local function weakpoint(model, name, size, cf, mult)
	local p = part(model, name, size, cf, AMBER, Enum.Material.Neon)
	p:SetAttribute("WeakPoint", mult)
	p:SetAttribute("WeakGlow", true)
	return p
end

local POD_L_PARTS = {
	"Cube.899", "Cube.900", "Cube.901", "PodBelly_L", "PodBody_L", "Cube.902", "Cube.898", "Cube.894",
	"Cube.892", "Cube.893", "Cylinder.663", "Cylinder.662",
	"RingSeg_L_0", "RingSeg_L_1", "RingSeg_L_2", "RingSeg_L_3", "Cube.895", "Cube.896", "Cube.897",
	"Cylinder.664", "Cylinder.665", "Cylinder.666", "Cylinder.667", "Cylinder.668", "Cylinder.669",
	"Cube.885", "Cube.886", "Cylinder.650", "Cylinder.653", "Cylinder.651", "Cylinder.654", "Cylinder.652", "Cylinder.655",
	"ShellA_L", "ShellB_L", "ShellC_L", "Cube.882", "Cube.883", "Cube.884",
}
local POD_R_PARTS = {
	"Cube.910", "Cube.911", "Cube.912", "PodBelly_R", "PodBody_R", "Cube.913", "Cube.909", "Cube.905",
	"Cube.903", "Cube.904", "Cylinder.671", "Cylinder.670",
	"RingSeg_R_0", "RingSeg_R_1", "RingSeg_R_2", "RingSeg_R_3", "Cube.906", "Cube.907", "Cube.908",
	"Cylinder.672", "Cylinder.673", "Cylinder.674", "Cylinder.675", "Cylinder.676", "Cylinder.677",
	"Cube.890", "Cube.891", "Cylinder.656", "Cylinder.659", "Cylinder.657", "Cylinder.660", "Cylinder.658", "Cylinder.661",
	"ShellA_R", "ShellB_R", "ShellC_R", "Cube.887", "Cube.888", "Cube.889",
}
local TURRET_STATIC_PARTS = {
	"Cube.914", "Cube.915", "Cube.916", "Cube.917", "Cube.918", "Cube.919", "Cube.920", "Cube.921",
	"Cylinder.678", "Cylinder.679", "Cylinder.680", "Cylinder.681", "Cylinder.693",
}
local GAT_SPIN_PARTS = {
	"Cylinder.682", "Cylinder.683", "Cylinder.684", "Cylinder.685", "Cylinder.686", "Cylinder.687",
	"Cylinder.688", "Cylinder.689", "Cylinder.690", "Cylinder.691", "Cylinder.692",
}
local GAT_BARREL_NAMES = { "Cylinder.682", "Cylinder.683", "Cylinder.684", "Cylinder.685", "Cylinder.686", "Cylinder.687" }
local POD_TUBE_NAMES = {
	"Cylinder.664", "Cylinder.672", "Cylinder.665", "Cylinder.673", "Cylinder.666", "Cylinder.674",
	"Cylinder.667", "Cylinder.675", "Cylinder.668", "Cylinder.676", "Cylinder.669", "Cylinder.677",
}
local function applyBastionPalette(partInstance)
	if not partInstance:IsA("MeshPart") then return end
	local name = partInstance.Name
	partInstance.Material = Enum.Material.SmoothPlastic
	if name == "ChevronLines" then
		partInstance.Color = Color3.fromRGB(255, 132, 34)
		partInstance.Material = Enum.Material.Neon
	elseif name == "ChestCore" then
		partInstance.Color = Color3.fromRGB(54, 59, 49)
	elseif string.find(name, "^Shell") or string.find(name, "^PodBody") then
		partInstance.Color = Color3.fromRGB(61, 68, 49)
	elseif string.find(name, "^PodBelly") or string.find(name, "^RingSeg") then
		partInstance.Color = Color3.fromRGB(43, 48, 39)
	elseif string.find(name, "^Cylinder") then
		partInstance.Color = Color3.fromRGB(30, 34, 39)
		partInstance.Material = Enum.Material.Metal
	elseif string.find(name, "^Cube") then
		partInstance.Color = Color3.fromRGB(53, 59, 46)
	elseif string.find(name, "^Foot") or string.find(name, "^Shin") then
		partInstance.Color = Color3.fromRGB(35, 39, 35)
	else
		partInstance.Color = Color3.fromRGB(48, 54, 43)
	end
end
local function countMeshParts(model)
	local count = 0
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("MeshPart") then
			count += 1
		end
	end
	return count
end
local function captureArtRig(model, root)
	local rig = {
		all = {},
		animated = {},
		podTubes = {},
	}
	local entries = {}
	local byName = {}
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "RootPart" and d.Name ~= "Core" then
			local entry = { part = d, offset = root.CFrame:ToObjectSpace(d.CFrame) }
			entries[d] = entry
			byName[d.Name] = d
			table.insert(rig.all, entry)
		end
	end
	local function makeGroup(names, pivotName)
		local pivotPart = byName[pivotName]
		if not pivotPart then
			return nil
		end
		local pivotOffset = root.CFrame:ToObjectSpace(pivotPart.CFrame)
		local group = { pivotPart = pivotPart, pivotOffset = pivotOffset, entries = {} }
		for _, name in ipairs(names) do
			local partInstance = byName[name]
			local entry = partInstance and entries[partInstance]
			if entry then
				table.insert(group.entries, { part = partInstance, entry = entry, rel = pivotOffset:ToObjectSpace(entry.offset) })
			end
		end
		return group
	end
	rig.podL = makeGroup(POD_L_PARTS, "Cylinder.663")
	rig.podR = makeGroup(POD_R_PARTS, "Cylinder.671")
	rig.turret = makeGroup(TURRET_STATIC_PARTS, "Cylinder.678")
	rig.gat = makeGroup(GAT_SPIN_PARTS, "Cylinder.688")
	if rig.gat and rig.turret then
		rig.gat.pivotRelToTurret = rig.turret.pivotOffset:ToObjectSpace(rig.gat.pivotOffset)
	end
	local function mark(group)
		if not group then return end
		for _, item in ipairs(group.entries) do
			rig.animated[item.part] = true
		end
	end
	mark(rig.podL)
	mark(rig.podR)
	mark(rig.turret)
	mark(rig.gat)
	for _, name in ipairs(POD_TUBE_NAMES) do
		if byName[name] then
			table.insert(rig.podTubes, byName[name])
		end
	end
	rig.muzzlePart = byName["Cylinder.692"]
	rig.gatBarrels = {}
	for _, name in ipairs(GAT_BARREL_NAMES) do
		if byName[name] then table.insert(rig.gatBarrels, byName[name]) end
	end
	local bottom = math.huge
	local bodyCenter = Vector3.zero
	local bodyCenterCount = 0
	local bodyParts = { ChestCore = true, Pelvis = true, Foot_L = true, Foot_R = true, Shin_L = true, Shin_R = true }
	for _, entry in ipairs(rig.all) do
		if entry.part:IsA("MeshPart") then
			if bodyParts[entry.part.Name] then
				bodyCenter += root.CFrame:PointToObjectSpace(entry.part.Position)
				bodyCenterCount += 1
			end
			local half = entry.part.Size * 0.5
			for sx = -1, 1, 2 do
				for sy = -1, 1, 2 do
					for sz = -1, 1, 2 do
						local world = entry.part.CFrame * Vector3.new(half.X * sx, half.Y * sy, half.Z * sz)
						bottom = math.min(bottom, world.Y)
					end
				end
			end
		end
	end
	rig.verticalShift = (root.Position.Y - 11.5) - bottom
	if bodyCenterCount > 0 then
		local center = bodyCenter / bodyCenterCount
		rig.horizontalShift = Vector3.new(-center.X, 0, -center.Z)
	else
		rig.horizontalShift = Vector3.zero
	end
	model:SetAttribute("GF_RigArtParts", #rig.all)
	model:SetAttribute("GF_RigVerticalShift", rig.verticalShift)
	model:SetAttribute("GF_RigPodLParts", rig.podL and #rig.podL.entries or 0)
	model:SetAttribute("GF_RigPodRParts", rig.podR and #rig.podR.entries or 0)
	model:SetAttribute("GF_RigTurretParts", rig.turret and #rig.turret.entries or 0)
	model:SetAttribute("GF_RigGatParts", rig.gat and #rig.gat.entries or 0)
	model:SetAttribute("GF_RigPodTubes", #rig.podTubes)
	return rig
end
local function approachAngle(current, target, maxDelta)
	local delta = target - current
	if math.abs(delta) <= maxDelta then
		return target
	end
	return current + math.sign(delta) * maxDelta
end
local function applyRigGroup(base, group, rotation)
	if not group then return end
	local joint = base * group.pivotOffset * rotation
	for _, item in ipairs(group.entries) do
		item.part.CFrame = joint * item.rel
	end
end
local function trackRigOverlay(rig, root, overlay)
	if not rig or not overlay then return end
	table.insert(rig.all, { part = overlay, offset = root.CFrame:ToObjectSpace(overlay.CFrame), overlay = true })
end
local function updateArtRig(state, dt)
	local rig = state.rig
	if not rig or state.dead or not state.root or not state.root.Parent then return end
	local base = state.root.CFrame
	local now = os.clock()
	local podTarget = 0
	if now < (state.mortarPoseUntil or 0) then
		podTarget = math.rad(24)
	end
	state.podPitch = approachAngle(state.podPitch or 0, podTarget, dt * math.rad(140))
	local yawTarget = 0
	local pitchTarget = 0
	local target = state.target
	if rig.turret and target and target.root and target.root.Parent then
		local localTarget = base:PointToObjectSpace(state.aimPosition or target.root.Position)
		local delta = localTarget - rig.turret.pivotOffset.Position
		local flat = Vector3.new(delta.X, 0, delta.Z)
		if flat.Magnitude > 0.5 then
			yawTarget = math.clamp(-math.atan2(delta.X, -delta.Z), math.rad(-95), math.rad(95))
			pitchTarget = math.clamp(math.atan2(delta.Y, flat.Magnitude), math.rad(-12), math.rad(35))
		end
	end
	local aimRate = (now < (state.cannonSpinUntil or 0)) and math.rad(190) or math.rad(90)
	state.turretYaw = approachAngle(state.turretYaw or 0, yawTarget, dt * aimRate)
	state.turretPitch = approachAngle(state.turretPitch or 0, pitchTarget, dt * aimRate)
	if now < (state.cannonSpinUntil or 0) then
		state.gatSpinSpeed = math.min(32, (state.gatSpinSpeed or 0) + dt * 38)
	else
		state.gatSpinSpeed = math.max(0, (state.gatSpinSpeed or 0) - dt * 20)
	end
	state.gatSpinAngle = ((state.gatSpinAngle or 0) + (state.gatSpinSpeed or 0) * dt * math.pi * 2) % (math.pi * 2)
	local horizontalShift = rig.horizontalShift or Vector3.zero
	local artBase = base * CFrame.new(horizontalShift.X, rig.verticalShift or 0, horizontalShift.Z)
	for _, entry in ipairs(rig.all) do
		if not rig.animated[entry.part] then
			entry.part.CFrame = (entry.overlay and base or artBase) * entry.offset
		end
	end
	applyRigGroup(artBase, rig.podL, CFrame.Angles(state.podPitch or 0, 0, 0))
	applyRigGroup(artBase, rig.podR, CFrame.Angles(state.podPitch or 0, 0, 0))
	if rig.turret then
		local turretRotation = CFrame.Angles(0, state.turretYaw or 0, 0) * CFrame.Angles(state.turretPitch or 0, 0, 0)
		applyRigGroup(artBase, rig.turret, turretRotation)
		if rig.gat and rig.gat.pivotRelToTurret then
			local turretJoint = artBase * rig.turret.pivotOffset * turretRotation
			local gatJoint = turretJoint * rig.gat.pivotRelToTurret * CFrame.Angles(0, 0, state.gatSpinAngle or 0)
			for _, item in ipairs(rig.gat.entries) do
				item.part.CFrame = gatJoint * item.rel
			end
		end
	end
end
local function buildLegacy(position)
	local model = Instance.new("Model")
	model.Name = "BastionWalker"
	local base = CFrame.new(position)
	local core = part(model, "Core", Vector3.new(11, 7.5, 13), base * CFrame.new(0, 11.5, 0), DARK)
	core:SetAttribute("Armor", 0.35)
	core:SetAttribute("ArmorFactor", 0.65)
	model.PrimaryPart = core
	part(model, "Hull", Vector3.new(12.5, 3.2, 11), base * CFrame.new(0, 15.6, -0.6), STEEL)
	part(model, "Spine", Vector3.new(9, 1.6, 15), base * CFrame.new(0, 18.2, 0), DARK)
	part(model, "Cockpit", Vector3.new(7.4, 4.6, 6.2), base * CFrame.new(0, 12.4, 7.4), STEEL)
	part(model, "Visor", Vector3.new(6.6, 1.1, 0.5), base * CFrame.new(0, 13.4, 10.4), AMBER, Enum.Material.Neon)
	part(model, "Mantlet", Vector3.new(3.4, 2.2, 2), base * CFrame.new(0, 10.6, 10.2), RUST)
	part(model, "BarrelL", Vector3.new(1.1, 1.1, 6.5), base * CFrame.new(-2.2, 11.2, 13.6), DARK)
	part(model, "BarrelR", Vector3.new(1.1, 1.1, 6.5), base * CFrame.new(2.2, 11.2, 13.6), DARK)
	local rack = part(model, "MortarRack", Vector3.new(5.4, 1.8, 4), base * CFrame.new(0, 19.5, -2), RUST)
	rack:SetAttribute("ComponentHP", 600)
	rack:SetAttribute("ComponentId", "Mortar")
	for i = -1, 1 do
		part(model, "MortarTube" .. tostring(i), Vector3.new(1.2, 1.2, 3.4), base * CFrame.new(i * 1.7, 20.4, -1), DARK)
	end
	local emitter = part(model, "Emitter", Vector3.new(2.6, 2.6, 2.6), base * CFrame.new(0, 9.2, -8.2), AMBER, Enum.Material.Neon)
	emitter:SetAttribute("ComponentHP", 450)
	emitter:SetAttribute("ComponentId", "Laser")
	part(model, "RadiatorFrame", Vector3.new(6, 4.6, 1), base * CFrame.new(0, 11.4, -7.6), RUST)
	weakpoint(model, "WeakPoint_Rear", Vector3.new(4.6, 3.4, 0.8), base * CFrame.new(0, 11.4, -8.3), 2.0)
	local legs = {}
	for _, side in ipairs({ -1, 1 }) do
		for _, front in ipairs({ 1, -1 }) do
			local x = side * 7.2
			local z = front * 4.6
			local thigh = part(model, "Thigh" .. side .. front, Vector3.new(2.2, 6.5, 2.2), base * CFrame.new(x, 10, z), STEEL)
			local shin = part(model, "Shin" .. side .. front, Vector3.new(1.7, 5.5, 1.7), base * CFrame.new(x * 1.25, 5, z * 1.15), DARK)
			local foot = part(model, "Foot" .. side .. front, Vector3.new(3.6, 1.1, 4.6), base * CFrame.new(x * 1.3, 1.6, z * 1.2), DARK)
			part(model, "ArmorPlate" .. side .. front, Vector3.new(2.8, 3.6, 0.7), base * CFrame.new(x * 1.06, 10.6, z * 1.4), RUST)
			thigh:SetAttribute("ox", x)
			thigh:SetAttribute("oz", z)
			shin:SetAttribute("ox", x * 1.25)
			shin:SetAttribute("oz", z * 1.15)
			foot:SetAttribute("ox", x * 1.3)
			foot:SetAttribute("oz", z * 1.2)
			table.insert(legs, { thigh = thigh, shin = shin, foot = foot, phase = (side + 1) * 1.5 + (front + 1) * 0.8 })
			if front == 1 then
				weakpoint(model, "WeakPoint_Joint" .. (side == -1 and "L" or "R"), Vector3.new(1.9, 1.9, 1.9), base * CFrame.new(x * 1.02, 12.6, z), 2.0)
			end
		end
	end
	model:SetAttribute("Health", 3600)
	model:SetAttribute("MaxHealth", 3600)
	model:SetAttribute("Shield", 0)
	model:SetAttribute("Dead", false)
	model:SetAttribute("Boss", true)
	model:SetAttribute("Phase", 1)
	model:SetAttribute("Stagger", 0)
	model:SetAttribute("WeakDamage", 0)
	-- E1: bosses must be ordinary damage targets. Without GFEnemy + ActiveActors parenting the
	-- hitscan resolver and every explosion/ability scanner were blind to the boss entirely.
	model:SetAttribute("GFEnemy", true)
	model:SetAttribute("EnemyId", "BastionWalker")
	model:SetAttribute("Tier", "Boss")
	do
		local folder = workspace:FindFirstChild("ActiveActors")
		if not folder then
			folder = Instance.new("Folder")
			folder.Name = "ActiveActors"
			folder.Parent = workspace
		end
		model.Parent = folder
	end
	return model, legs
end
local function groundAt(pos)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclusions = {}
	for _, state in ipairs(active) do
		if state.model and state.model.Parent then table.insert(exclusions, state.model) end
	end
	for _, pl in ipairs(Players:GetPlayers()) do
		if pl.Character then table.insert(exclusions, pl.Character) end
	end
	local vegetation = workspace:FindFirstChild("GFVegetation")
	if vegetation then table.insert(exclusions, vegetation) end
	local fx = workspace:FindFirstChild("GF_FX")
	if fx then table.insert(exclusions, fx) end
	params.FilterDescendantsInstances = exclusions
	params.IgnoreWater = true
	local hit = workspace:Raycast(pos + Vector3.new(0, 60, 0), Vector3.new(0, -200, 0), params)
	return hit and hit.Position.Y or pos.Y
end
local function alivePlayers()
	local list = {}
	for _, pl in ipairs(Players:GetPlayers()) do
		local ch = pl.Character
		local hum = ch and ch:FindFirstChildOfClass("Humanoid")
		if ch and hum and hum.Health > 0 then
			local root = ch:FindFirstChild("HumanoidRootPart")
			if root then table.insert(list, { player = pl, root = root }) end
		end
	end
	return list
end
local function blast(center, radius, damage, source)
	for _, entry in ipairs(alivePlayers()) do
		local d = (entry.root.Position - center).Magnitude
		if d <= radius then
			local falloff = 1 - (d / radius) * 0.45
			Vitals.applyDamage(entry.player, math.floor(damage * falloff), source)
		end
	end
end
local function marker(center, radius, life, color)
	local anchor = Instance.new("Part")
	anchor.Name = "BossTelegraph"
	anchor.Size = Vector3.new(0.2, 0.2, 0.2)
	anchor.CFrame = CFrame.new(center)
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.Parent = fxFolder()

	local fill = Instance.new("Part")
	fill.Name = "BossTelegraphFill"
	fill.Shape = Enum.PartType.Cylinder
	fill.Size = Vector3.new(0.055, radius * 1.72, radius * 1.72)
	fill.CFrame = CFrame.new(center + Vector3.new(0, 0.015, 0)) * CFrame.Angles(0, 0, math.rad(90))
	fill.Color = color
	fill.Material = Enum.Material.Neon
	fill.Transparency = 0.88
	fill.Anchored = true
	fill.CanCollide = false
	fill.CanQuery = false
	fill.CastShadow = false
	fill.Parent = fxFolder()

	local segments = {}
	local count = 16
	for i = 1, count do
		local segment = Instance.new("Part")
		segment.Name = "BossTelegraphSegment"
		segment.Size = Vector3.new(math.max(1.2, radius * 0.34), 0.1, 0.28)
		segment.Color = color
		segment.Material = Enum.Material.Neon
		segment.Transparency = 0.18
		segment.Anchored = true
		segment.CanCollide = false
		segment.CanQuery = false
		segment.CastShadow = false
		segment.Parent = fxFolder()
		segments[i] = segment
	end
	task.spawn(function()
		local started = os.clock()
		while os.clock() - started < life do
			local elapsed = os.clock() - started
			local spin = elapsed * 0.45
			local pulse = math.sin(elapsed * 10) * 0.08
			for i, segment in ipairs(segments) do
				if not segment.Parent then break end
				local angle = (i / count) * math.pi * 2 + spin
				local radial = Vector3.new(math.cos(angle), 0, math.sin(angle))
				local tangent = Vector3.new(-math.sin(angle), 0, math.cos(angle))
				segment.CFrame = CFrame.fromMatrix(center + radial * radius + Vector3.new(0, 0.08, 0), tangent, Vector3.yAxis)
				segment.Transparency = math.clamp(0.24 + pulse, 0.1, 0.45)
			end
			if fill.Parent then
				fill.Transparency = math.clamp(0.88 - pulse * 0.35, 0.82, 0.92)
			end
			task.wait(0.04)
		end
		for _, segment in ipairs(segments) do
			if segment.Parent then segment:Destroy() end
		end
		if fill.Parent then fill:Destroy() end
		if anchor.Parent then anchor:Destroy() end
	end)
	return anchor
end
local function beam(from, to, life, color, thickness)
	local dist = (to - from).Magnitude
	local width = thickness or 0.8
	local p = Instance.new("Part")
	p.Name = "BossBeam"
	p.Size = Vector3.new(width, width, dist)
	p.CFrame = CFrame.lookAt(from, to) * CFrame.new(0, 0, -dist / 2)
	p.Color = color
	p.Material = Enum.Material.Neon
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.Parent = fxFolder()
	task.delay(life, function()
		if p.Parent then p:Destroy() end
	end)
	return p
end
local function explosionParticles(pos, radius, color)
	local host = Instance.new("Part")
	host.Name = "BossExplosionFX"
	host.Size = Vector3.new(0.2, 0.2, 0.2)
	host.CFrame = CFrame.new(pos)
	host.Transparency = 1
	host.Anchored = true
	host.CanCollide = false
	host.CanQuery = false
	host.Parent = fxFolder()
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = radius * 2.3
	light.Brightness = 5
	light.Parent = host
	local function emitter(texture, particleColor, sizePairs, transparencyPairs, speed, life, count, lightEmission)
		local e = Instance.new("ParticleEmitter")
		e.Texture = texture
		e.Color = ColorSequence.new(particleColor)
		local sizeKeys, transKeys = {}, {}
		for _, pair in ipairs(sizePairs) do table.insert(sizeKeys, NumberSequenceKeypoint.new(pair[1], pair[2])) end
		for _, pair in ipairs(transparencyPairs) do table.insert(transKeys, NumberSequenceKeypoint.new(pair[1], pair[2])) end
		e.Size = NumberSequence.new(sizeKeys)
		e.Transparency = NumberSequence.new(transKeys)
		e.Speed = speed
		e.Lifetime = life
		e.Rate = 0
		e.Enabled = false
		e.Rotation = NumberRange.new(0, 360)
		e.RotSpeed = NumberRange.new(-180, 180)
		e.SpreadAngle = Vector2.new(180, 180)
		e.LightEmission = lightEmission
		e.Parent = host
		e:Emit(count)
	end
	emitter(FIRE_TEXTURE, color, {{0,radius*0.22},{0.35,radius*0.72},{1,radius*0.18}}, {{0,0.08},{1,1}}, NumberRange.new(radius*0.45,radius*0.9), NumberRange.new(0.24,0.48), math.clamp(math.floor(radius*2),12,30), 1)
	emitter(SMOKE_TEXTURE, Color3.fromRGB(58,54,50), {{0,radius*0.35},{1,radius*1.35}}, {{0,0.42},{1,1}}, NumberRange.new(radius*0.18,radius*0.42), NumberRange.new(0.75,1.35), math.clamp(math.floor(radius*1.5),8,22), 0.05)
	emitter(SPARK_TEXTURE, Color3.fromRGB(255,190,92), {{0,0.22},{1,0.02}}, {{0,0},{1,0.65}}, NumberRange.new(radius*1.5,radius*2.7), NumberRange.new(0.35,0.72), math.clamp(math.floor(radius*2.2),14,34), 1)
	for _, e in ipairs(host:GetChildren()) do
		if e:IsA("ParticleEmitter") and e.Texture == SPARK_TEXTURE then
			e.Acceleration = Vector3.new(0,-82,0)
		end
	end
	task.delay(2.2, function()
		if host.Parent then host:Destroy() end
	end)
end
local function explode(pos, radius, color)
	local detonated = RS.GF.Remotes and RS.GF.Remotes:FindFirstChild("ProjectileDetonated")
	if detonated then
		detonated:FireAllClients(pos, "BastionMortar")
	else
		explosionParticles(pos, radius, color)
	end
	for i = 1, 8 do
		local debris = Instance.new((i % 2 == 0) and "WedgePart" or "Part")
		debris.Name = "BossDebris"
		debris.Size = Vector3.new(
			0.22 + math.random() * 0.34,
			0.16 + math.random() * 0.28,
			0.24 + math.random() * 0.42
		)
		debris.CFrame = CFrame.new(pos + Vector3.new(0, 0.4, 0)) * CFrame.Angles(math.random() * math.pi, math.random() * math.pi, math.random() * math.pi)
		debris.Color = (i == 1) and color or ((i % 3 == 0) and Color3.fromRGB(92, 58, 38) or Color3.fromRGB(32, 30, 28))
		debris.Material = (i % 3 == 0) and Enum.Material.CorrodedMetal or Enum.Material.Slate
		debris.Anchored = true
		debris.CanCollide = false
		debris.CanQuery = false
		debris.CastShadow = false
		debris.Parent = fxFolder()
		local angle = math.random() * math.pi * 2
		local velocity = Vector3.new(math.cos(angle) * (6 + math.random() * 8), 10 + math.random() * 8, math.sin(angle) * (6 + math.random() * 8))
		local spin = Vector3.new(math.random(-10, 10), math.random(-10, 10), math.random(-10, 10))
		task.spawn(function()
			local cf = debris.CFrame
			for step = 1, 16 do
				local dt = 0.038
				velocity = velocity - Vector3.new(0, 34 * dt, 0)
				cf = (cf + velocity * dt) * CFrame.Angles(spin.X * dt, spin.Y * dt, spin.Z * dt)
				debris.CFrame = cf
				debris.Transparency = math.max(0, (step - 7) / 9)
				task.wait(dt)
			end
			if debris.Parent then debris:Destroy() end
		end)
	end

	local ringParts = {}
	local ringCount = 16
	for i = 1, ringCount do
		local segment = Instance.new("Part")
		segment.Name = "BossShockSegment"
		segment.Size = Vector3.new(1, 0.12, 0.26)
		segment.Color = color
		segment.Material = Enum.Material.Neon
		segment.Transparency = 0.14
		segment.Anchored = true
		segment.CanCollide = false
		segment.CanQuery = false
		segment.CastShadow = false
		segment.Parent = fxFolder()
		ringParts[i] = segment
	end
	task.spawn(function()
		for step = 1, 9 do
			local ringRadius = radius * (0.35 + step * 0.18)
			local alpha = 0.14 + step * 0.085
			for i, segment in ipairs(ringParts) do
				local angle = (i / ringCount) * math.pi * 2
				local radial = Vector3.new(math.cos(angle), 0, math.sin(angle))
				local tangent = Vector3.new(-math.sin(angle), 0, math.cos(angle))
				segment.Size = Vector3.new(math.max(0.8, ringRadius * 0.55), 0.12, 0.26)
				segment.CFrame = CFrame.fromMatrix(pos + radial * ringRadius + Vector3.new(0, 0.2, 0), tangent, Vector3.yAxis)
				segment.Transparency = math.min(1, alpha)
			end
			task.wait(0.032)
		end
		for _, segment in ipairs(ringParts) do
			if segment.Parent then segment:Destroy() end
		end
	end)
	local burst = Instance.new("Part")
	burst.Name = "BossBlast"
	burst.Shape = Enum.PartType.Ball
	burst.Size = Vector3.new(radius * 0.26, radius * 0.26, radius * 0.26)
	burst.CFrame = CFrame.new(pos + Vector3.new(0, radius * 0.12, 0))
	burst.Color = color
	burst.Material = Enum.Material.Neon
	burst.Transparency = 0.3
	burst.Anchored = true
	burst.CanCollide = false
	burst.CanQuery = false
	burst.CastShadow = false
	burst.Parent = fxFolder()
	-- Hard deadline independent of the expand loop: when the boss is torn down mid-animation the
	-- spawning coroutine dies with it and these parts used to survive forever as translucent orange
	-- spheres. Three of them were found enclosing the station spawn.
	burst:SetAttribute("GFVfxBorn", os.clock())
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = radius * 0.9
	light.Brightness = 0.45
	light.Parent = burst
	task.delay(0.7, function() if burst.Parent then burst:Destroy() end end)
	task.spawn(function()
		for i = 1, 7 do
			burst.Size = burst.Size + Vector3.new(radius * 0.055, radius * 0.045, radius * 0.055)
			burst.Transparency = math.min(1, 0.3 + i * 0.11)
			light.Brightness = math.max(0, 0.45 - i * 0.07)
			task.wait(0.04)
		end
		if burst.Parent then burst:Destroy() end
	end)

	local scorch = Instance.new("Part")
	scorch.Name = "BossScorch"
	scorch.Shape = Enum.PartType.Cylinder
	scorch.Size = Vector3.new(0.07, radius * 1.18, radius * 1.18)
	scorch.CFrame = CFrame.new(pos + Vector3.new(0, 0.09, 0)) * CFrame.Angles(0, 0, math.rad(90))
	scorch.Color = Color3.fromRGB(17, 15, 13)
	scorch.Material = Enum.Material.SmoothPlastic
	scorch.Transparency = 0.62
	scorch.Anchored = true
	scorch.CanCollide = false
	scorch.CanQuery = false
	scorch.CastShadow = false
	scorch.Parent = fxFolder()
	task.spawn(function()
		for step = 1, 14 do
			task.wait(0.22)
			if scorch.Parent then
				scorch.Transparency = math.min(1, 0.62 + step * 0.028)
			end
		end
		if scorch.Parent then scorch:Destroy() end
	end)
end

local function rotateVectorY(v, angle)
	local c, sn = math.cos(angle), math.sin(angle)
	return Vector3.new(v.X * c + v.Z * sn, v.Y, v.Z * c - v.X * sn)
end
local function missileOrigins(state, count)
	local origins = {}
	if state.rig and #state.rig.podTubes > 0 then
		for i = 1, count do
			local tube = state.rig.podTubes[((i - 1) % #state.rig.podTubes) + 1]
			origins[i] = tube.CFrame.Position
		end
		return origins
	end
	local fallback = { "MortarTube-1", "MortarTube0", "MortarTube1" }
	for i = 1, count do
		local tube = state.model:FindFirstChild(fallback[((i - 1) % #fallback) + 1])
		origins[i] = tube and tube.CFrame.Position or state.root.Position + Vector3.new(0, 8, 0)
	end
	return origins
end
local function bezierPoint(a, c, b, t)
	local u = 1 - t
	return u * u * a + 2 * u * t * c + t * t * b
end
local function launchMissileVisual(state, from, target, duration)
	local missile = Instance.new("Part")
	missile.Name = "BossMissile"
	missile.Size = Vector3.new(0.42, 0.42, 1.5)
	missile.Color = Color3.fromRGB(255, 142, 54)
	missile.Material = Enum.Material.Neon
	missile.Anchored = true
	missile.CanCollide = false
	missile.CanQuery = false
	missile.Parent = fxFolder()
	missile:SetAttribute("GFVfxBorn", os.clock())
	local smoke = Instance.new("ParticleEmitter")
	smoke.Name = "MissileSmoke"
	smoke.Texture = SMOKE_TEXTURE
	smoke.Color = ColorSequence.new(Color3.fromRGB(92, 88, 82))
	smoke.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.28), NumberSequenceKeypoint.new(1, 1.15) })
	smoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0.95) })
	smoke.Lifetime = NumberRange.new(0.35, 0.65)
	smoke.Rate = 42
	smoke.Speed = NumberRange.new(0.4, 1.2)
	smoke.RotSpeed = NumberRange.new(-90, 90)
	smoke.LightEmission = 0.15
	smoke.Parent = missile
	local flame = Instance.new("ParticleEmitter")
	flame.Name = "MissileFlame"
	flame.Texture = FIRE_TEXTURE
	flame.Color = ColorSequence.new(Color3.fromRGB(255, 92, 32))
	flame.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.34), NumberSequenceKeypoint.new(1, 0.05) })
	flame.Lifetime = NumberRange.new(0.12, 0.22)
	flame.Rate = 34
	flame.Speed = NumberRange.new(0.2, 0.8)
	flame.LightEmission = 1
	flame.Parent = missile
	local distance = (target - from).Magnitude
	local control = (from + target) * 0.5 + Vector3.new(0, math.clamp(distance * 0.28, 10, 28), 0)
	local started = os.clock()
	task.delay(duration + 0.5, function()
		if missile.Parent then missile:Destroy() end
	end)
	task.spawn(function()
		while os.clock() - started < duration do
			if state.dead then break end
			local t = math.clamp((os.clock() - started) / duration, 0, 1)
			local pos = bezierPoint(from, control, target, t)
			local ahead = bezierPoint(from, control, target, math.min(1, t + 0.025))
			if (ahead - pos).Magnitude > 0.01 then
				missile.CFrame = CFrame.lookAt(pos, ahead)
			else
				missile.CFrame = CFrame.new(pos)
			end
			task.wait(0.03)
		end
		if missile.Parent then missile:Destroy() end
	end)
end
local function muzzleCFrame(state)
	if state.rig and state.rig.muzzlePart and state.rig.muzzlePart.Parent then
		return state.rig.muzzlePart.CFrame
	end
	local emitter = state.model:FindFirstChild("Emitter")
	if emitter and emitter:IsA("BasePart") then
		return emitter.CFrame
	end
	return state.root.CFrame
end
local function muzzleFlash(position)
	local flash = Instance.new("Part")
	flash.Name = "BossMuzzleFlash"
	flash.Shape = Enum.PartType.Ball
	flash.Size = Vector3.new(0.7, 0.7, 0.7)
	flash.CFrame = CFrame.new(position)
	flash.Color = Color3.fromRGB(255, 82, 34)
	flash.Material = Enum.Material.Neon
	flash.Transparency = 0.15
	flash.Anchored = true
	flash.CanCollide = false
	flash.CanQuery = false
	flash.Parent = fxFolder()
	task.delay(0.035, function()
		if flash.Parent then flash:Destroy() end
	end)
end
local function cannonTracer(state, origin, direction)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { state.model }
	params.IgnoreWater = true
	local hit = workspace:Raycast(origin, direction * 80, params)
	local endpoint = hit and hit.Position or origin + direction * 80
	beam(origin, endpoint, 0.035, Color3.fromRGB(255, 82, 34), 0.12)
end
local function startCannon(state)
	local model = state.model
	state.cannonSpinUntil = os.clock() + 2.8
	state.busyUntil = os.clock() + 2.9
	task.spawn(function()
		task.wait(1.3)
		if state.dead or not model.Parent or not model.PrimaryPart then return end
		local muzzle = muzzleCFrame(state)
		local origin = muzzle.Position
		local baseForward = muzzle.LookVector
		local losParams = RaycastParams.new()
		losParams.FilterType = Enum.RaycastFilterType.Exclude
		losParams.FilterDescendantsInstances = { model }
		losParams.IgnoreWater = true
		for pulse = 1, 3 do
			if state.dead or not model.Parent or not model.PrimaryPart then break end
			local sweepOffset = (pulse - 2) * math.rad(50)
			local pulseDirection = rotateVectorY(baseForward, sweepOffset)
			local barrels = (state.rig and state.rig.gatBarrels and #state.rig.gatBarrels > 0) and state.rig.gatBarrels or nil
			for shot = 1, 6 do
				local shotOrigin = origin
				if barrels then
					local barrel = barrels[((shot + pulse - 2) % #barrels) + 1]
					if barrel and barrel.Parent then
						shotOrigin = barrel.Position + barrel.CFrame.LookVector * (barrel.Size.Z * 0.5)
					end
				end
				local spread = math.rad(math.random(-18, 18) / 10)
				local direction = rotateVectorY(pulseDirection, spread)
				direction = (direction + Vector3.new(0, (math.random() - 0.5) * 0.018, 0)).Unit
				muzzleFlash(shotOrigin)
				cannonTracer(state, shotOrigin, direction)
				task.wait(0.042)
			end
			local flatDirection = Vector3.new(pulseDirection.X, 0, pulseDirection.Z)
			if flatDirection.Magnitude > 0.1 then
				flatDirection = flatDirection.Unit
				local cosHalfArc = math.cos(math.rad(80))
				for _, plr in ipairs(Players:GetPlayers()) do
					local character = plr.Character
					local playerRoot = character and character:FindFirstChild("HumanoidRootPart")
					if playerRoot and (playerRoot.Position - origin).Magnitude < 70 then
						local flatTo = Vector3.new(playerRoot.Position.X - origin.X, 0, playerRoot.Position.Z - origin.Z)
						if flatTo.Magnitude > 1 and flatTo.Unit:Dot(flatDirection) >= cosHalfArc then
							losParams.FilterDescendantsInstances = { model, character }
							local hit = workspace:Raycast(origin, playerRoot.Position + Vector3.new(0, 1.5, 0) - origin, losParams)
							if hit == nil then
								Vitals.applyDamage(plr, 20, "BastionCannon", origin, model)
							end
						end
					end
				end
			end
			if pulse < 3 then
				task.wait(0.5)
			end
		end
	end)
end

-- Culls any boss VFX that outlived its owner (mission end, respawn, module teardown).
function Bastion.cullVfx(): number
	local culled = 0
	local now = os.clock()
	for _, d in ipairs(workspace:GetDescendants()) do
		if (d.Name == "BossBlast" or d.Name == "BossBeam" or d.Name == "BossMissile") and d:IsA("BasePart") then
			local born = tonumber(d:GetAttribute("GFVfxBorn")) or 0
			if now - born > 1.2 then
				d:Destroy()
				culled += 1
			end
		end
	end
	if culled > 0 then
		workspace:SetAttribute("GF_BossVfxCulled", (workspace:GetAttribute("GF_BossVfxCulled") or 0) + culled)
	end
	return culled
end
-- Culls any boss VFX that outlived its owner (mission end, respawn, module teardown).
local function retarget(state)
	local result = BossPerception.update(state.perception, state.root, alivePlayers(), {
		range = 175,
		memoryDuration = 7,
		scanInterval = 0.25,
		predictionTime = 1.5,
		eyeHeight = 10,
		ignore = state.model,
	})
	state.target = result and result.entry or nil
	state.dist = result and result.distance or math.huge
	state.aimPosition = result and result.position or nil
	state.targetVisible = result and result.visible == true or false
	return state.target, state.dist
end
local function startMortar(state)
	local t = state.target
	if not t then return end
	local aim = state.aimPosition or t.root.Position
	local impacts = {}
	for i = 1, 3 do
		local spread = (i == 1) and 0 or 14
		local offset = Vector3.new(math.random(-spread, spread), 0, math.random(-spread, spread))
		local pos = (i == 1) and aim or aim + offset
		local gy = groundAt(pos)
		impacts[i] = Vector3.new(pos.X, gy + 0.4, pos.Z)
		marker(impacts[i], 12, 1.98, Color3.fromRGB(255, 96, 72))
	end
	state.busyUntil = os.clock() + 2.3
	workspace:SetAttribute("GF_BastionMortarVolleys", (workspace:GetAttribute("GF_BastionMortarVolleys") or 0) + 1)
	local origins = missileOrigins(state, 3)
	local ripple = { 0, 0.13, 0.26 }
	for i = 1, 3 do
		task.spawn(function()
			task.wait(ripple[i])
			if not state.dead then
				launchMissileVisual(state, origins[i], impacts[i], 1.7)
			end
		end)
		task.delay(1.7 + ripple[i], function()
			if state.dead then return end
			local at = impacts[i]
			explode(at, 7, Color3.fromRGB(255, 112, 38))
			blast(at, 12, 46, "BastionMortar")
		end)
	end
end
local function startLaser(state)
	local t = state.target
	if not t then return end
	local origin = state.root.Position + Vector3.new(0, 10, 0)
	local aim = state.aimPosition or t.root.Position
	local dir = (aim - origin)
	local length = math.min(dir.Magnitude + 20, 150)
	local target = origin + dir.Unit * length
	marker(aim, 4, 1.2, Color3.fromRGB(255, 64, 64))
	state.busyUntil = os.clock() + 3.1
	task.delay(1.2, function()
		if state.dead then return end
		beam(origin, target, 1.6, Color3.fromRGB(255, 96, 72))
		for tick = 1, 5 do
			task.wait(0.3)
			if state.dead then return end
			local entry = state.target
			if entry and entry.root.Parent then
				local toPlayer = entry.root.Position - origin
				local projected = origin + dir.Unit * math.max(0, toPlayer:Dot(dir.Unit))
				local lateral = (entry.root.Position - projected).Magnitude
				if lateral <= 5 then
					local params = RaycastParams.new()
					params.FilterDescendantsInstances = { state.model, entry.root.Parent }
					params.FilterType = Enum.RaycastFilterType.Exclude
					local blocked = workspace:Raycast(origin, entry.root.Position - origin, params)
					if not blocked then
						Vitals.applyDamage(entry.player, 16, "BastionLaser")
					end
				end
			end
		end
	end)
end
local function startStomp(state)
	local pos = state.root.Position
	marker(pos, 13, 1.1, Color3.fromRGB(255, 176, 64))
	state.busyUntil = os.clock() + 1.9
	-- telegraph pose: the walker rears its front legs for the windup second, then slams
	state.stompPoseUntil = os.clock() + 1.0
	task.delay(1.0, function()
		if state.dead then return end
		explode(Vector3.new(pos.X, pos.Y + 1, pos.Z), 10, Color3.fromRGB(255, 176, 64))
		blast(pos, 13, 58, "BastionStomp")
	end)
end
local function die(state)
	if state.dead then return end
	state.dead = true
	state.deadAt = os.clock()
	state.model:SetAttribute("Dead", true)
	pcall(function()
		require(script.Parent.Services.CacheService).onEnemyKilled(state.model, nil)
	end)
	-- S06-058/S08-050: boss loot auto-enters the shared ledger — no pickup scramble, no ninja-looting.
	-- Rare boss drops are squad property pending salvage distribution at extraction.
	pcall(function()
		local SquadService = require(script.Parent.Services.SquadService)
		SquadService.add("militaryTechnology", 4)
		SquadService.add("energyCells", 6)
		workspace:SetAttribute("GF_BossLootShared", true)
	end)
	state.model:SetAttribute("Health", 0)
	-- the workspace attributes are the HUD's only feed: leaving the last health value published
	-- after the walker died kept the boss bar on screen through cleanup and into the next mission.
	workspace:SetAttribute("BossHealth", 0)
	workspace:SetAttribute("BastionActive", false)
	local pos = state.root.Position
	explode(pos + Vector3.new(0, 8, 0), 16, Color3.fromRGB(255, 200, 120))
	for _, p in ipairs(state.model:GetDescendants()) do
		if p:IsA("BasePart") then
			p.CanCollide = false
			p.CanQuery = false
			p.Anchored = true
		end
	end
	workspace:SetAttribute("BastionDefeated", true)
	task.delay(6, function()
		if state.model.Parent then state.model:Destroy() end
	end)
end
local function step(state, dt)
	local model = state.model
	if model:GetAttribute("Health") <= 0 then
		die(state)
		return
	end
	local health = model:GetAttribute("Health")
	local maxHealth = model:GetAttribute("MaxHealth")
	local frac = health / maxHealth
	-- S06-056: aggression cadence multiplier 1+0.45*(1-HP/HPmax) — attack cooldowns shrink as HP
	-- drops; telegraph windows themselves never shorten because they are survival-critical tells.
	state.aggressionMult = 1 + 0.45 * (1 - frac)
	local phase = 1
	if frac <= 0.33 then phase = 3 elseif frac <= 0.66 then phase = 2 end
	if phase ~= model:GetAttribute("Phase") then
		model:SetAttribute("Phase", phase)
		state.speed = 7 + phase * 1.5
		state.busyUntil = math.max(state.busyUntil, os.clock() + 1.2)
		explode(model.PrimaryPart.Position, 12, Color3.fromRGB(255, 120, 72))
		RS.GF.Remotes.EnemyTelegraph:FireAllClients(model, 1.2)
	end
	local now = os.clock()
	if workspace:GetAttribute("BossHealth") ~= health or now - (state.lastBossHealthPublish or 0) >= 1.0 then
		state.lastBossHealthPublish = now
		workspace:SetAttribute("BossHealth", health)
	end
	if workspace:GetAttribute("BossPhase") ~= phase then
		workspace:SetAttribute("BossPhase", phase)
	end
	local stagger = model:GetAttribute("Stagger")
	if stagger > now then
		return
	end
	local target, dist = retarget(state)
	if not target then return end
	local root = state.root
	local aimPos = state.aimPosition or target.root.Position
	local flat = (aimPos - root.Position) * Vector3.new(1, 0, 1)
	if flat.Magnitude > 0.5 then
		root.CFrame = CFrame.lookAt(root.Position, root.Position + flat.Unit, Vector3.yAxis)
	end
	if now < state.busyUntil then
		return
	end
	-- S06-057: attacks are weighted-selected among ready moves with no immediate repeat — the boss
	-- never chains the same attack twice while alternatives are ready, so the fight reads as varied
	-- pressure rather than a fixed rotation. Tells are unchanged and never shortened.
	local ready = {}
	if dist <= 16 and now >= state.nextStomp then
		table.insert(ready, { id = "Stomp", weight = 3, fire = function()
			state.nextStomp = now + 6.5 / (state.aggressionMult or 1)
			startStomp(state)
		end })
	end
	local function componentDown(model, id)
		for _, p in ipairs(model:GetChildren()) do
			if p:GetAttribute("ComponentId") == id and p:GetAttribute("ComponentDestroyed") == true then
				return true
			end
		end
		return false
	end
	-- S06-062 sweeping cannon: 1.3s tell then 3 pulses of 20 damage over 1s, 6s cooldown. The
	-- telegraph window never shrinks with aggression — survival-critical tells stay honest.
	if dist < 70 and now >= (state.nextCannon or 0) then
		table.insert(ready, { id = "SweepingCannon", weight = 2.8, fire = function()
			state.nextCannon = now + 6 / (state.aggressionMult or 1)
			startCannon(state)
		end })
	end

	if phase >= 2 and not componentDown(model, "Laser") and dist > 22 and dist < 110 and now >= state.nextLaser then
		table.insert(ready, { id = "Laser", weight = 2, fire = function()
			state.nextLaser = now + 9 / (state.aggressionMult or 1)
			startLaser(state)
		end })
	end
	-- Engagement gate: the walker does not shell a squad that has not reached it, and never shells a target
	-- standing in the landing zone. Distance alone was not enough: one volley still reached the drop because
	-- the splashes land where the player is, not where the walker is.
	local lz = workspace:GetAttribute("GF_LZ")
	local inLandingZone = false
	if typeof(lz) == "Vector3" and target and target.root then
		inLandingZone = (target.root.Position - lz).Magnitude < 80
	end
	if dist > 26 and dist < 120 and not inLandingZone and now >= state.nextMortar then
		table.insert(ready, { id = "Mortar", weight = 2.5, fire = function()
			state.mortarPoseUntil = os.clock() + 1.6
			state.nextMortar = now + ((phase == 3 and 5 or 7.5)) / (state.aggressionMult or 1)
			startMortar(state)
		end })
	end
	-- weighted pick with no immediate repeat when alternatives exist
	if #ready > 0 then
		local pool = ready
		if #ready > 1 and state.lastMove then
			pool = {}
			for _, mv in ipairs(ready) do
				if mv.id ~= state.lastMove then
					table.insert(pool, mv)
				end
			end
		end
		local total = 0
		for _, mv in ipairs(pool) do total += mv.weight end
		local roll = math.random() * total
		for _, mv in ipairs(pool) do
			roll -= mv.weight
			if roll <= 0 then
				state.lastMove = mv.id
				mv.fire()
				return
			end
		end
	end
	if dist > 20 then
		local stepDist = state.speed * dt
		local move = flat.Unit * math.min(stepDist, dist - 18)
		local wanted = root.Position + move
		local gy = groundAt(wanted)
		local footY = root.Position.Y - 11.5
		local climb = gy - footY
		local nextX, nextZ = wanted.X, wanted.Z
		local targetFootY = gy
		-- A siege walker can step over broken terrain, but it cannot scale a tree, barricade,
		-- or foliage mesh as though the world were a staircase. Block the horizontal step instead.
		if climb > 3.4 then
			nextX, nextZ = root.Position.X, root.Position.Z
			targetFootY = footY
		end
		-- Rate-limit vertical contact. This preserves weight on voxel terraces and recovers
		-- cleanly if a bad probe ever leaves the walker airborne.
		local dy = targetFootY - footY
		local newFootY
		if dy >= 0 then
			newFootY = footY + math.min(dy, 10 * dt)
		else
			newFootY = footY + math.max(dy, -math.clamp((-dy) * 3.5, 8, 26) * dt)
		end
		root.CFrame = CFrame.new(Vector3.new(nextX, newFootY + 11.5, nextZ)) * (root.CFrame - root.CFrame.Position)
		state.walkPhase = (state.walkPhase or 0) + dt * 5
		for _, leg in ipairs(state.legs) do
			local swing = math.sin(state.walkPhase + leg.phase) * 0.7
			local lift = math.abs(math.cos(state.walkPhase + leg.phase)) * 0.75
			-- attack telegraph poses layer over the stride cycle
			if os.clock() < (state.stompPoseUntil or 0) and leg.phase < 1.6 then
				lift = lift + 2.6  -- front legs rear high before the slam
			end
			if os.clock() < (state.mortarPoseUntil or 0) then
				lift = lift * 0.3  -- legs plant firm for the mortar launch
			end
			local ox = leg.thigh:GetAttribute("ox")
			local oz = leg.thigh:GetAttribute("oz")
			leg.thigh.CFrame = root.CFrame * CFrame.new(ox, -1.6, oz + swing)
			leg.shin.CFrame = root.CFrame * CFrame.new(ox * 1.25, -6.6 - lift, oz * 1.15 + swing * 1.5)
			leg.foot.CFrame = root.CFrame * CFrame.new(ox * 1.3, -10.1 - lift, oz * 1.2 + swing * 1.9)
		end
	end
end
function Bastion.build(position)
	-- VISUAL SWAP (owner directive): use the Blender-built GF_Boss_Bastion art template.
	-- ZERO-REGRESSION DESIGN: if the template is not installed in ServerStorage.GF.Art,
	-- falls back to the legacy procedural walker — production cannot break.
	-- TODO(verify-in-studio): step() leg animation still references legacy part names;
	-- the art-model visual rides the core until bone wiring is done.
	local ss = game:GetService("ServerStorage")
	local art = ss:FindFirstChild("GF") and ss.GF:FindFirstChild("Art")
	local template = art and art:FindFirstChild("GF_Boss_Bastion")
	if not template then
		return buildLegacy(position)
	end
	local model = template:Clone()
	model.Name = "BastionWalker"
	local packageLink = model:FindFirstChildOfClass("PackageLink")
	if packageLink then packageLink:Destroy() end
	local meshPartCount = countMeshParts(model)
	local initialPoses = model:FindFirstChild("InitialPoses")
	if initialPoses then initialPoses:Destroy() end
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Name = string.gsub(d.Name, "_mesh%.%d+$", "")
			applyBastionPalette(d)
		end
	end
	pcall(function() model:ScaleTo(3.55) end) -- posed art matches the 15-stud gameplay hull
	model:PivotTo(CFrame.new(position))
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
		end
	end
	-- invisible gameplay overlay: hitbox + armor
	local base = CFrame.new(position)
	local core = part(model, "Core", Vector3.new(9, 15, 9), base * CFrame.new(0, 11.5, 0), DARK)
	core.Transparency = 1
	core:SetAttribute("Armor", 0.35)
	core:SetAttribute("ArmorFactor", 0.65)
	model.PrimaryPart = core
	model:SetAttribute("GF_RigMeshParts", meshPartCount)
	local artRig = captureArtRig(model, core)
	-- weapon hardpoints (invisible anchors the attack code reads): pods=mortar, turret=laser
	local rack = part(model, "MortarRack", Vector3.new(4, 1.5, 3), base * CFrame.new(0, 17.5, -1), RUST)
	trackRigOverlay(artRig, core, rack)
	rack.Transparency = 1
	rack:SetAttribute("ComponentHP", 600)
	rack:SetAttribute("ComponentId", "Mortar")
	for i = -1, 1 do
		local t = part(model, "MortarTube" .. tostring(i), Vector3.new(1.2, 1.2, 3), base * CFrame.new(i * 1.7, 18.2, 2.5), DARK)
		trackRigOverlay(artRig, core, t)
		t.Transparency = 1
	end
	local emitter = part(model, "Emitter", Vector3.new(2, 2, 2), base * CFrame.new(-4.5, 19.5, 3.5), AMBER, Enum.Material.Neon)
	trackRigOverlay(artRig, core, emitter)
	emitter.Transparency = 1
	emitter:SetAttribute("ComponentHP", 450)
	emitter:SetAttribute("ComponentId", "Laser")
	-- weakpoints: the amber canopy face is the natural crit + rear joint, per design study
	local rearWeak = weakpoint(model, "WeakPoint_Rear", Vector3.new(4, 3, 1), base * CFrame.new(0, 13, -3.6), 2.0)
	local jointWeakL = weakpoint(model, "WeakPoint_JointL", Vector3.new(1.9, 1.9, 1.9), base * CFrame.new(-2.6, 8.5, 0), 2.0)
	local jointWeakR = weakpoint(model, "WeakPoint_JointR", Vector3.new(1.9, 1.9, 1.9), base * CFrame.new(2.6, 8.5, 0), 2.0)
	for _, weak in ipairs({ rearWeak, jointWeakL, jointWeakR }) do
		weak.Transparency = 1
		trackRigOverlay(artRig, core, weak)
	end
	model:SetAttribute("Health", 3600)
	model:SetAttribute("MaxHealth", 3600)
	model:SetAttribute("Shield", 0)
	model:SetAttribute("Dead", false)
	model:SetAttribute("Boss", true)
	model:SetAttribute("Phase", 1)
	model:SetAttribute("Stagger", 0)
	model:SetAttribute("WeakDamage", 0)
	model:SetAttribute("GFEnemy", true)
	model:SetAttribute("EnemyId", "BastionWalker")
	model:SetAttribute("Tier", "Boss")
	do
		local folder = workspace:FindFirstChild("ActiveActors")
		if not folder then
			folder = Instance.new("Folder")
			folder.Name = "ActiveActors"
			folder.Parent = workspace
		end
		model.Parent = folder
	end
	return model, {}, artRig
end
function Bastion.spawn(position)
	local model, legs, artRig = Bastion.build(position)
	local state = {
		model = model,
		root = model.PrimaryPart,
		legs = legs,
		rig = artRig,
		target = nil,
		perception = BossPerception.newState(),
		dist = 999,
		speed = 6.5,
		busyUntil = 0,
		nextMortar = os.clock() + 2.5,
		nextLaser = os.clock() + 6,
		nextStomp = os.clock() + 3,
		walkPhase = 0,
		dead = false,
	}
	table.insert(active, state)
	workspace:SetAttribute("BastionActive", true)
	workspace:SetAttribute("BastionDefeated", false)
	workspace:SetAttribute("BossHealth", model:GetAttribute("Health"))
	workspace:SetAttribute("BossMaxHealth", model:GetAttribute("MaxHealth"))
	workspace:SetAttribute("BossPhase", 1)
	return model
end
function Bastion.start()
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		for _, state in ipairs(active) do
			if state.rig then
				local ok, err = pcall(updateArtRig, state, dt)
				if not ok and not state.rigWarned then
					state.rigWarned = true
					warn("[GF] bastion rig error: " .. tostring(err))
				end
			end
		end
		acc = acc + dt
		if acc < 0.1 then return end
		local stepDt = acc
		acc = 0
		for i = #active, 1, -1 do
			local state = active[i]
			if not state.model or not state.model.Parent or not state.root or not state.root.Parent then
				table.remove(active, i)
			else
				local ok, err = pcall(step, state, stepDt)
				if not ok then
					state.lastError = tostring(err)
					warn("[GF] bastion tick error: " .. tostring(err))
				end
				if state.dead and os.clock() - (state.deadAt or 0) > 8 then
					table.remove(active, i)
				end
			end
		end
	end)
end
function Bastion.debugActive()
	local rows = {}
	for _, state in ipairs(active) do
		local aim = state.aimPosition and string.format("%.1f,%.1f,%.1f", state.aimPosition.X, state.aimPosition.Y, state.aimPosition.Z) or "nil"
		rows[#rows + 1] = string.format("target=%s dist=%.1f visible=%s aim=%s err=%s", state.target and tostring(state.target.player) or "nil", tonumber(state.dist) or -1, tostring(state.targetVisible), aim, tostring(state.lastError))
	end
	return table.concat(rows, ";")
end

function Bastion.count()
	local n = 0
	for _, s in ipairs(active) do
		if not s.dead then n = n + 1 end
	end
	return n
end
Bastion.start()
return Bastion

