--!nonstrict
-- GF_CharacterAnimatorClient: client-side procedural locomotion for every player character.
-- Each client poses every character locally, so motion is smooth on the local screen instead of
-- arriving one network trip late from the server. Replaces the server Script
-- StarterCharacterScripts.GF_CharacterAnimator, which must stay disabled: two writers on the same
-- Motor6D.C0 fight every frame.
-- Timestamp attributes (GF_LastShotAt, GF_VaultAt, ...) are stamped with the SERVER's os.clock(),
-- which is meaningless on a client, so poses are timed from the local moment each attribute changed.

local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("GF"):WaitForChild("Shared")
local WeaponPose = require(Shared:WaitForChild("WeaponPose"))
local Constants = require(Shared:WaitForChild("Constants"))

-- authored dive roll (Blender AscU_DiveRoll baked to per-part deltas), where the place has it;
-- otherwise the keyframed dive-roll below is used
local DiveRoll: any = nil
do
	local drm = Shared:FindFirstChild("DiveRoll")
	if drm then
		local ok, mod = pcall(require, drm)
		if ok then DiveRoll = mod else warn("[GF] DiveRoll load failed: " .. tostring(mod)) end
	end
end

local localPlayer = Players.LocalPlayer

local CULL_DISTANCE = 260
local EDGE_ATTRS = { "GF_LastShotAt", "GF_ReloadStartAt", "GF_GrenadeThrowAt", "GF_AbilityCastAt", "GF_VaultAt" }
-- the local client stamps GF_AbilityCastAt itself and the server stamps it again a round trip later;
-- a second edge inside this window would restart the cast pose mid-swing
local EDGE_DEBOUNCE = { GF_AbilityCastAt = 0.5 }

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

local ROLL_WINDOW = (Constants.Movement and Constants.Movement.RollDuration) or 0.55
local ROLL_RISE = 0.22

-- Roll keyframes over the normalized roll window. pitch: Root X rotation (negative = forward);
-- y: Root drop; the remaining channels are joint X rotations. The last key matches the crouch pose
-- so the rise out of the roll starts where the tuck ends.
local DIVE_ROLL_KEYS = {
	-- launch: arms reach forward, body starts to tip
	{ f = 0.00, pitch = 0.0, y = 0.0, hip = 0.0, knee = -0.05, ankle = 0.0, waist = 0.0, neck = 0.0, shoulder = 0.0, elbow = -0.2 },
	{ f = 0.12, pitch = -0.55, y = 0.35, hip = -0.3, knee = -0.3, ankle = 0.4, waist = -0.1, neck = -0.25, shoulder = -2.6, elbow = -0.2 },
	-- flight: body flat, arms out ahead, legs trailing
	{ f = 0.30, pitch = -1.45, y = -1.2, hip = -0.25, knee = -0.25, ankle = 0.6, waist = -0.2, neck = -0.5, shoulder = -2.9, elbow = -0.15 },
	-- chest contact: arms absorb, knees start to draw in
	{ f = 0.42, pitch = -2.2, y = -1.45, hip = 0.9, knee = -1.4, ankle = 0.4, waist = 0.3, neck = 0.35, shoulder = -1.6, elbow = -1.0 },
	-- full tuck over the shoulder
	{ f = 0.70, pitch = -4.6, y = -1.1, hip = 1.3, knee = -2.1, ankle = 0.5, waist = 0.4, neck = 0.4, shoulder = -0.9, elbow = -1.1 },
	-- come up in a crouch
	{ f = 1.00, pitch = -2 * math.pi, y = -0.85, hip = 0.85, knee = -1.5, ankle = 0.55, waist = 0.28, neck = -0.22, shoulder = -0.5, elbow = -0.85 },
}
local BACK_ROLL_KEYS = {
	{ f = 0.00, pitch = 0.0, y = 0.0, hip = 0.0, knee = -0.05, ankle = 0.0, waist = 0.0, neck = 0.0, shoulder = 0.0, elbow = -0.2 },
	{ f = 0.18, pitch = 0.7, y = -0.9, hip = 1.3, knee = -2.0, ankle = 0.5, waist = 0.45, neck = 0.45, shoulder = -0.9, elbow = -1.2 },
	{ f = 0.65, pitch = 4.2, y = -1.25, hip = 1.35, knee = -2.15, ankle = 0.5, waist = 0.45, neck = 0.45, shoulder = -0.9, elbow = -1.2 },
	{ f = 1.00, pitch = 2 * math.pi, y = -0.85, hip = 0.85, knee = -1.5, ankle = 0.55, waist = 0.28, neck = -0.22, shoulder = -0.5, elbow = -0.85 },
}

local function sampleKeys(keys, f: number)
	for i = 2, #keys do
		local b = keys[i]
		if f <= b.f or i == #keys then
			local a = keys[i - 1]
			local t = math.clamp((f - a.f) / (b.f - a.f), 0, 1)
			t = t * t * (3 - 2 * t)
			local out = {}
			for name, va in a do
				out[name] = lerp(va, b[name], t)
			end
			return out
		end
	end
	return keys[#keys]
end

local function worldRotBetween(fromVec: Vector3, toVec: Vector3): CFrame
	local axis = fromVec:Cross(toVec)
	local mag = axis.Magnitude
	if mag < 1e-5 then
		return CFrame.new()
	end
	local angle = math.acos(math.clamp(fromVec.Unit:Dot(toVec.Unit), -1, 1))
	return CFrame.fromAxisAngle(axis / mag, math.min(angle, 0.6)) -- clamp per-step rotation for stability
end

local function alignRot(from: Vector3, to: Vector3): CFrame
	local f, t = from.Unit, to.Unit
	local d = math.clamp(f:Dot(t), -1, 1)
	local axis = f:Cross(t)
	if axis.Magnitude < 1e-5 then
		if d > 0 then return CFrame.identity end
		local p = if math.abs(f.X) < 0.9 then Vector3.xAxis else Vector3.yAxis
		return CFrame.fromAxisAngle(f:Cross(p).Unit, math.pi)
	end
	return CFrame.fromAxisAngle(axis.Unit, math.acos(d))
end

local function makeProp(character: Model, name: string, size: Vector3, color: Color3, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = name
	if shape then
		p.Shape = shape
	end
	p.Size = size
	p.Color = color
	p.Material = Enum.Material.Metal
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Anchored = true
	p.Parent = character
	return p
end

local function attach(character: Model, isLocal: boolean)
	local humanoid = character:WaitForChild("Humanoid", 10) :: Humanoid?
	local root = character:WaitForChild("HumanoidRootPart", 10) :: BasePart?
	if not humanoid or not root then
		return nil
	end
	-- the joint rest pose is only final once the server's scale reconciliation has run
	if character:WaitForChild("GF_CharacterJointScale", 1) then
		local t0 = os.clock()
		while character:GetAttribute("GF_JointScaleApplied") == nil and os.clock() - t0 < 3 and character.Parent do
			task.wait()
		end
	end

	-- the local client owns its humanoid's physics, so only it may correct the hip height
	if isLocal and humanoid.HipHeight < 0.5 then
		local feetY, rootY = math.huge, 0
		for _, d in character:GetDescendants() do
			if d:IsA("BasePart") then
				local bottom = d.Position.Y - d.Size.Y * 0.5
				if d.Name:find("Foot") then feetY = math.min(feetY, bottom) end
				if d.Name == "HumanoidRootPart" then rootY = d.Position.Y - d.Size.Y * 0.5 end
			end
		end
		if feetY == math.huge then feetY = 0 end
		humanoid.HipHeight = math.max(1.5, rootY - feetY)
	end

	type Joint = { motor: Motor6D, base: CFrame }
	local joints: { [string]: Joint } = {}
	local conns: { RBXScriptConnection } = {}

	for _, d in character:GetDescendants() do
		if d:IsA("Motor6D") then
			joints[d.Name] = { motor = d, base = d.C0 }
		end
	end
	table.insert(conns, character.DescendantAdded:Connect(function(d)
		if d:IsA("Motor6D") then
			joints[d.Name] = { motor = d, base = d.C0 }
		end
	end))

	if character:GetAttribute("GF_JointScaleApplied") == nil then
		-- scale fix landed after the wait above: it scaled every C0 position by k from these same bases
		table.insert(conns, character:GetAttributeChangedSignal("GF_JointScaleApplied"):Connect(function()
			local k = tonumber(character:GetAttribute("GF_JointScaleApplied"))
			if k and math.abs(k - 1) > 0.01 then
				for _, j in joints do
					j.base = CFrame.new(j.base.Position * k) * j.base.Rotation
				end
			end
		end))
	end

	local edges: { [string]: number } = {}
	for _, name in EDGE_ATTRS do
		table.insert(conns, character:GetAttributeChangedSignal(name):Connect(function()
			if character:GetAttribute(name) == nil then
				return
			end
			local now = os.clock()
			local window = EDGE_DEBOUNCE[name]
			if window and edges[name] and now - edges[name] < window then
				return
			end
			edges[name] = now
		end))
	end
	local function since(name: string): number
		local t = edges[name]
		return t and (os.clock() - t) or 99
	end

	local function setJoint(name: string, rot: CFrame?, offset: Vector3?)
		local joint = joints[name]
		if not joint then return end
		local c0 = joint.base
		if offset then c0 = c0 * CFrame.new(offset) end
		if rot then c0 = c0 * rot end
		joint.motor.C0 = c0
	end

	-- Rotate one Motor6D so its downstream chain turns by world rotation R about the joint pivot.
	-- forward kinematics (C1 measured identity): Part1.CFrame = Part0.CFrame * C0.
	local function applyWorldRotation(motorName: string, R: CFrame)
		local joint = joints[motorName]
		if not joint then return end
		local motor = joint.motor
		local p0 = motor.Part0
		if not p0 then return end
		local p0r = p0.CFrame.Rotation
		local Rlocal = p0r:Inverse() * R * p0r
		local cur = motor.C0
		motor.C0 = CFrame.new(joint.base.Position) * (Rlocal * cur.Rotation)
	end

	-- One CCD pass over a two-joint chain.
	local function ccdPass(inner: string, outer: string, endPart: BasePart, targetPos: Vector3, innerPart: BasePart, outerPart: BasePart)
		for _, spec in ipairs({ { outer, outerPart }, { inner, innerPart } }) do
			local jointPos = spec[2].Position
			local toEnd = endPart.Position - jointPos
			local toTarget = targetPos - jointPos
			if toEnd.Magnitude > 1e-4 and toTarget.Magnitude > 1e-4 then
				applyWorldRotation(spec[1], worldRotBetween(toEnd, toTarget))
			end
		end
	end

	-- Analytic two-bone arm IK: the shoulder takes the full 3-DOF swing (minimal rotation from rest, so
	-- no roll drift) and the forearm bends in the plane chosen by an elbow pole (down and slightly out).
	-- CCD rotated the elbow on all three axes so forearms twisted; it stays as the fallback for rigs
	-- without wrist joints. Uses the live Motor6D C1s, so it works with scaled joints.
	local function solveArmIK(side: string, targetWorld: Vector3, torso: BasePart): boolean
		local sj, ej, wj = joints[side .. "Shoulder"], joints[side .. "Elbow"], joints[side .. "Wrist"]
		if not (sj and ej and wj) then return false end
		local sm, em, wm = sj.motor, ej.motor, wj.motor
		local Cs1, Ce1, Cw1 = sm.C1, em.C1, wm.C1
		local u1 = Cs1:PointToObjectSpace(ej.base.Position)
		local u2 = Ce1:PointToObjectSpace(wj.base.Position)
		local l1, l2 = u1.Magnitude, u2.Magnitude
		if l1 < 1e-3 or l2 < 1e-3 then return false end
		local S = sj.base.Position
		local Tfull = torso.CFrame:PointToObjectSpace(targetWorld)
		local sign = if side == "Right" then 1 else -1
		local pole = Vector3.new(sign * 0.55, -1, 0.3)
		local hvecLocal = Cw1:Inverse().Position
		local handOff = Vector3.zero
		local A, Re
		for _ = 1, 2 do
			local T = Tfull - handOff
			local toT = T - S
			local dir = if toT.Magnitude > 1e-4 then toT.Unit else Vector3.new(0, 0, -1)
			local dist = math.clamp(toT.Magnitude, math.abs(l1 - l2) + 0.05, (l1 + l2) * 0.999)
			local perp = pole - dir * pole:Dot(dir)
			perp = if perp.Magnitude > 1e-3 then perp.Unit else Vector3.new(0, -1, 0)
			local a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
			local h = math.sqrt(math.max(l1 * l1 - a * a, 0))
			local E = S + dir * a + perp * h
			local Tc = S + dir * dist
			local Arest = sj.base.Rotation
			A = alignRot(Arest * u1, E - S) * Arest
			local partRot = A * Cs1.Rotation:Inverse()
			local Brest = partRot * ej.base.Rotation
			local B = alignRot(Brest * u2, Tc - E) * Brest
			Re = partRot:Inverse() * B
			-- the hand centre sits past the wrist joint: pull the wrist back so the HAND lands on the target
			local laRot = B * Ce1.Rotation:Inverse()
			handOff = laRot * wj.base.Rotation * hvecLocal
		end
		sm.C0 = CFrame.new(sj.base.Position) * A
		em.C0 = CFrame.new(ej.base.Position) * Re
		return true
	end

	local diveRig: any = nil -- nil = not built yet, false = rig unsupported or no DiveRoll module
	local function getDiveRig(): any
		if diveRig == nil then
			diveRig = (DiveRoll and DiveRoll.new(joints)) or false
		end
		return diveRig
	end

	local phase = 0
	local elapsed = 0
	local moveBlend = 0
	local strafeBlend = 0
	local lastPos = root.Position
	local airborneSince = nil
	local landedAt = nil
	local landSeverity = 0
	local wasRolling = false
	local lastDmgAt = nil
	local flinchKind = nil
	local flinchDir = 0
	local lastWeaponId = nil
	local deathClock = nil
	local perfPublishClock = nil
	local sharedPhase = 0
	local switchClock = nil
	local wasDowned = false
	local reviveClock = nil
	local flinchClock = nil
	local flinchMag = 0
	local rollEdgeClock = 0
	local rollEndClock = -99
	local rollBack = false
	local rollYaw = 0
	local rollTravelYaw = 0
	local kneelBlend = 0 -- launcher kneel: 0 standing .. 1 right knee down, tube on shoulder

	local function aimPitch(): number
		if isLocal then
			local cam = workspace.CurrentCamera
			if cam then
				return math.asin(math.clamp(cam.CFrame.LookVector.Y, -1, 1))
			end
		end
		return character:GetAttribute("GF_AimPitch") or 0
	end

	local function camYaw(): number?
		if isLocal then
			local cam = workspace.CurrentCamera
			if cam then
				return math.atan2(-cam.CFrame.LookVector.X, -cam.CFrame.LookVector.Z)
			end
		end
		return character:GetAttribute("GF_CamYaw")
	end

	-- Compute grip targets and solve both arms. Called when a weapon is equipped.
	local function solveWeaponArms(aiming: boolean, pitch: number?, sprinting: boolean?)
		local torso = character:FindFirstChild("UpperTorso")
		local rua = character:FindFirstChild("RightUpperArm")
		local rla = character:FindFirstChild("RightLowerArm")
		local rhand = character:FindFirstChild("RightHand")
		local lua = character:FindFirstChild("LeftUpperArm")
		local lla = character:FindFirstChild("LeftLowerArm")
		local lhand = character:FindFirstChild("LeftHand")
		if not (torso and rua and rla and rhand and lua and lla and lhand) then return end
		local reloading = character:GetAttribute("GF_Reloading") == true
		local wid = character:GetAttribute("GF_EquippedWeapon")
		if wid ~= lastWeaponId then
			lastWeaponId = wid
			switchClock = os.clock()
		end
		local switchT = switchClock and (os.clock() - switchClock) or 99
		-- blend dips down then back up across the 0.55s window: 0->1->0 triangle
		local switchBlend = 0
		if switchT < 0.55 then
			switchBlend = switchT < 0.27 and (switchT / 0.27) or (1 - (switchT - 0.27) / 0.28)
		end
		local weaponCf = WeaponPose.weaponWorld(root.CFrame, aiming, nil, pitch, sprinting, reloading, switchBlend, edges.GF_LastShotAt, wid, kneelBlend > 0.01 and kneelBlend or nil, (torso :: BasePart).CFrame)
		local profile = WeaponPose.gripProfile(wid or "")
		local primaryTarget = WeaponPose.gripWorld(weaponCf, profile.primaryGrip)
		local supportTarget = WeaponPose.gripWorld(weaponCf, profile.supportGrip)
		if reloading and profile.magazineGrip then
			-- phase-synchronized to the reload duration: hand reaches the magazine in the first
			-- 25%, works through the middle, releases back toward the grip at 80%
			local startAt = character:GetAttribute("GF_ReloadStartAt")
			local endAt = character:GetAttribute("GF_ReloadEndAt")
			local frac = 0.5
			if startAt and endAt and endAt > startAt then
				frac = math.clamp(since("GF_ReloadStartAt") / (endAt - startAt), 0, 1)
			end
			if frac < 0.8 then
				supportTarget = WeaponPose.gripWorld(weaponCf, profile.magazineGrip)
			end
		end
		if since("GF_GrenadeThrowAt") >= 0.55 and not solveArmIK("Right", primaryTarget, torso) then
			for _ = 1, 2 do
				ccdPass("RightShoulder", "RightElbow", rhand, primaryTarget, rua, rla)
			end
		end
		if sprinting then
			-- sprint carry: weapon rides one-handed in the right hand; left arm pumps with the stride
			local swing = math.sin(sharedPhase) * 0.55
			setJoint("LeftShoulder", CFrame.Angles(-swing, 0, math.rad(4)))
			setJoint("LeftElbow", CFrame.Angles(-0.9 - math.max(0, swing) * 0.3, 0, 0))
		elseif profile.twoHanded ~= false then
			if not solveArmIK("Left", supportTarget, torso) then
				for _ = 1, 2 do
					ccdPass("LeftShoulder", "LeftElbow", lhand, supportTarget, lua, lla)
				end
			end
		else
			setJoint("LeftShoulder", CFrame.Angles(0, 0, math.rad(3)))
			setJoint("LeftElbow", CFrame.Angles(-0.18, 0, 0))
		end
	end

	local function step(dt: number)
		local perfT0 = os.clock()
		if not root.Parent then return end
		if humanoid.Health <= 0 then
			-- death collapse: body pitches backward, limbs go slack, staged over 0.9s then held
			deathClock = deathClock or os.clock()
			local f = math.min(1, (os.clock() - deathClock) / 0.9)
			local e = 1 - (1 - f) * (1 - f)
			setJoint("Root", CFrame.Angles(-e * 1.35, 0, e * 0.12), Vector3.new(0, -e * 1.6, 0))
			setJoint("LeftHip", CFrame.Angles(e * 0.4, 0, 0))
			setJoint("RightHip", CFrame.Angles(e * 0.25, 0, 0))
			setJoint("LeftKnee", CFrame.Angles(-e * 0.6, 0, 0))
			setJoint("RightKnee", CFrame.Angles(-e * 0.5, 0, 0))
			setJoint("Waist", CFrame.Angles(-e * 0.3, 0, 0))
			setJoint("Neck", CFrame.Angles(-e * 0.45, 0, e * 0.1))
			setJoint("LeftShoulder", CFrame.Angles(e * 0.5, 0, math.rad(14) * e))
			setJoint("RightShoulder", CFrame.Angles(e * 0.55, 0, -math.rad(14) * e))
			setJoint("LeftElbow", CFrame.Angles(-e * 0.2, 0, 0))
			setJoint("RightElbow", CFrame.Angles(-e * 0.2, 0, 0))
			return
		end
		deathClock = nil
		elapsed += dt

		-- speed from position deltas: remote characters are interpolated and carry no reliable
		-- velocity on this client, and one code path keeps local and remote gaits identical
		local pos = root.Position
		local delta = pos - lastPos
		lastPos = pos
		local flat = Vector3.new(delta.X, 0, delta.Z)
		local speed = math.min(flat.Magnitude / math.max(dt, 1e-3), 40)
		local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
		-- landing absorption: on touch-down the legs flex, scaled by fall time, recovering over ~0.3s
		if not grounded then
			airborneSince = airborneSince or os.clock()
		elseif airborneSince then
			local fallT = os.clock() - airborneSince
			if fallT > 0.25 then
				landedAt = os.clock()
				landSeverity = math.clamp((fallT - 0.25) / 1.2, 0.15, 1)
			end
			airborneSince = nil
		end
		local aiming = character:GetAttribute("Aiming") == true

		moveBlend = lerp(moveBlend, math.clamp(speed / 14, 0, 1), math.min(1, dt * 9))
		local local_ = character:GetPivot():VectorToObjectSpace(flat)
		strafeBlend = lerp(strafeBlend, math.clamp(local_.X / 14, -1, 1), math.min(1, dt * 7))

		-- stride frequency derives from actual ground speed so feet do not slide
		local strideLen = lerp(3.4, 4.8, moveBlend) * (character:GetAttribute("GF_StrideScale") or 1)
		if speed > 0.5 then
			phase += dt * (2 * math.pi * speed / strideLen)
		else
			phase += dt * 0.5
		end
		sharedPhase = phase
		local swing = math.sin(phase) * moveBlend
		local bob = math.abs(math.cos(phase)) * 0.06 * moveBlend
		local breathe = math.sin(elapsed * 1.7) * 0.012

		local crouching = character:GetAttribute("Crouching") == true
		local rolling = character:GetAttribute("Rolling") == true
		local sprinting = character:GetAttribute("Sprinting") == true
		if rolling then
			-- dive-roll: forward and lateral rolls turn the body toward travel, launch flat and
			-- arms-first, land chest-first and carry the momentum into an over-the-shoulder tuck
			-- that comes up in a crouch. Backward rolls are a tight back tuck. Visual-only (Root
			-- joint pose); the physics capsule never rotates and the server owns timing.
			if not wasRolling then
				rollEdgeClock = os.clock()
				local rollDirWorld = Vector3.new(
					character:GetAttribute("GFRollDirX") or 0, 0,
					character:GetAttribute("GFRollDirZ") or 0)
				if rollDirWorld.Magnitude < 0.1 then
					rollDirWorld = root.CFrame.LookVector
				end
				local ld = character:GetPivot():VectorToObjectSpace(rollDirWorld.Unit)
				rollBack = ld.Z > 0.6
				rollTravelYaw = math.atan2(-ld.X, -ld.Z)
				rollYaw = rollBack and 0 or rollTravelYaw
			end
			wasRolling = true
			local f = math.clamp((os.clock() - rollEdgeClock) / ROLL_WINDOW, 0, 1)
			local dr = getDiveRig()
			if dr then
				-- authored dive roll: turn toward the roll direction, tumble along it, come up facing it
				for jname, t in dr:pose(f, rollTravelYaw * DiveRoll.yawWeight(f)) do
					setJoint(jname, t)
				end
				return
			end
			local k = sampleKeys(rollBack and BACK_ROLL_KEYS or DIVE_ROLL_KEYS, f)
			local yaw = rollYaw * math.clamp(f / 0.1, 0, 1)
			-- the tuck rolls over the leading shoulder rather than straight over the head
			local shoulderRoll = rollBack and 0 or math.sin(math.pi * math.clamp((f - 0.3) / 0.7, 0, 1)) * 0.35
			setJoint("Root", CFrame.Angles(0, yaw, 0) * CFrame.Angles(k.pitch, 0, shoulderRoll), Vector3.new(0, k.y, 0))
			setJoint("LeftHip", CFrame.Angles(k.hip, 0, 0))
			setJoint("RightHip", CFrame.Angles(k.hip * 0.85, 0, 0))
			setJoint("LeftKnee", CFrame.Angles(k.knee, 0, 0))
			setJoint("RightKnee", CFrame.Angles(k.knee * 0.9, 0, 0))
			setJoint("LeftAnkle", CFrame.Angles(k.ankle, 0, 0))
			setJoint("RightAnkle", CFrame.Angles(k.ankle, 0, 0))
			setJoint("Waist", CFrame.Angles(k.waist, 0, 0))
			setJoint("Neck", CFrame.Angles(k.neck, 0, 0))
			setJoint("LeftShoulder", CFrame.Angles(k.shoulder, 0, math.rad(10)))
			setJoint("RightShoulder", CFrame.Angles(k.shoulder, 0, math.rad(-10)))
			setJoint("LeftElbow", CFrame.Angles(k.elbow, 0, 0))
			setJoint("RightElbow", CFrame.Angles(k.elbow, 0, 0))
			return
		end
		if wasRolling then
			-- the authored roll ends standing; only the keyframed one ends in a crouch to rise from
			if not getDiveRig() then
				rollEndClock = os.clock()
			end
			wasRolling = false
		end
		-- rise out of the roll's closing crouch instead of popping upright
		local riseT = os.clock() - rollEndClock
		local rise = riseT < ROLL_RISE and (1 - riseT / ROLL_RISE) ^ 2 or 0
		-- downed overrides everything; grenade throw and flinch overlay the base pose
		local downed = character:GetAttribute("GFDowned") == true
		if wasDowned and not downed then
			reviveClock = os.clock()
		end
		wasDowned = downed
		if downed then
			-- collapsed kneel; when crawling, limbs drag in an alternating reach-pull cycle
			local crawling = moveBlend > 0.08
			local reach = crawling and math.sin(phase) or 0
			local reachOpp = crawling and math.sin(phase + math.pi) or 0
			setJoint("Root", nil, Vector3.new(0, -1.35, 0))
			setJoint("LeftHip", CFrame.Angles(1.9 + reachOpp * 0.25, 0, 0))
			setJoint("RightHip", CFrame.Angles(0.35 + reach * 0.25, 0, 0))
			setJoint("LeftKnee", CFrame.Angles(-2.2 - math.max(0, reachOpp) * 0.3, 0, 0))
			setJoint("RightKnee", CFrame.Angles(-1.9 - math.max(0, reach) * 0.3, 0, 0))
			setJoint("LeftAnkle", CFrame.Angles(0.6, 0, 0))
			setJoint("RightAnkle", CFrame.Angles(0.6, 0, 0))
			local slump = math.sin(elapsed * 2.2) * 0.03
			setJoint("Waist", CFrame.Angles(0.55 + slump + (crawling and math.sin(phase * 2) * 0.04 or 0), 0.12, 0))
			setJoint("Neck", CFrame.Angles(0.5 - (crawling and 0.25 or 0), 0, 0))
			setJoint("LeftShoulder", CFrame.Angles(0.25 + reach * 0.5, 0, math.rad(10)))
			setJoint("RightShoulder", CFrame.Angles(0.3 + reachOpp * 0.5, 0, math.rad(-10)))
			setJoint("LeftElbow", CFrame.Angles(-0.25 - math.max(0, reach) * 0.45, 0, 0))
			setJoint("RightElbow", CFrame.Angles(-0.25 - math.max(0, reachOpp) * 0.45, 0, 0))
			return
		end

		-- revive channel: kneeling over the downed ally (GFReviveProgress 0..1 from DownedService)
		if character:GetAttribute("GFReviveProgress") then
			local work = math.sin(elapsed * 5) * 0.12
			setJoint("Root", nil, Vector3.new(0, -1.1, 0))
			setJoint("LeftHip", CFrame.Angles(1.7, 0, 0))
			setJoint("RightHip", CFrame.Angles(0.3, 0, 0))
			setJoint("LeftKnee", CFrame.Angles(-2.1, 0, 0))
			setJoint("RightKnee", CFrame.Angles(-1.7, 0, 0))
			setJoint("Waist", CFrame.Angles(0.45, 0, 0))
			setJoint("Neck", CFrame.Angles(0.35, 0, 0))
			setJoint("LeftShoulder", CFrame.Angles(-0.7 - work, 0.2, math.rad(8)))
			setJoint("RightShoulder", CFrame.Angles(-0.75 + work, -0.2, math.rad(-8)))
			setJoint("LeftElbow", CFrame.Angles(-0.9 - work, 0, 0))
			setJoint("RightElbow", CFrame.Angles(-0.85 + work, 0, 0))
			return
		end

		-- ability cast: airstrike raises the designator arm skyward; dome projects both arms out
		local castT = since("GF_AbilityCastAt")
		local desig = character:FindFirstChild("GF_DesignatorProp")
		if castT < 0.7 then
			local f = castT / 0.7
			local pulse = math.sin(math.min(f * 1.4, 1) * math.pi)
			local abil = character:GetAttribute("GF_AbilityId") or ""
			if abil == "Airstrike" and pulse > 0.25 then
				if not desig then
					desig = makeProp(character, "GF_DesignatorProp", Vector3.new(0.25, 0.45, 0.7), Color3.fromRGB(40, 42, 48))
					local lens = makeProp(desig, "Lens", Vector3.new(0.12, 0.18, 0.18), Color3.fromRGB(255, 80, 60), Enum.PartType.Cylinder)
					lens.Material = Enum.Material.Neon
				end
				local rhand3 = character:FindFirstChild("RightHand")
				if rhand3 then
					desig.CFrame = rhand3.CFrame * CFrame.new(0, -0.15, -0.25)
					local lens2 = desig:FindFirstChild("Lens")
					if lens2 then
						lens2.CFrame = desig.CFrame * CFrame.new(0, 0, -0.42) * CFrame.Angles(0, math.rad(90), 0)
					end
				end
			elseif desig then
				desig:Destroy()
			end
			if abil == "Airstrike" then
				setJoint("RightShoulder", CFrame.Angles(-2.9 * pulse, 0, math.rad(-10) * pulse))
				setJoint("RightElbow", CFrame.Angles(-0.2 * pulse, 0, 0))
				setJoint("Waist", CFrame.Angles(-0.12 * pulse, 0.15 * pulse, 0))
				setJoint("Neck", CFrame.Angles(-0.35 * pulse, 0, 0))
			else
				setJoint("RightShoulder", CFrame.Angles(-1.5 * pulse, -0.2 * pulse, math.rad(-14) * pulse))
				setJoint("LeftShoulder", CFrame.Angles(-1.5 * pulse, 0.2 * pulse, math.rad(14) * pulse))
				setJoint("RightElbow", CFrame.Angles(-0.3 * pulse, 0, 0))
				setJoint("LeftElbow", CFrame.Angles(-0.3 * pulse, 0, 0))
				setJoint("Waist", CFrame.Angles(0.1 * pulse, 0, 0))
			end
			return
		elseif desig then
			desig:Destroy()
		end

		-- traversal: vault (low obstacle hop) and climb (ledge pull-up)
		local vaultKind = character:GetAttribute("GF_VaultKind") or "vault"
		local vaultT = since("GF_VaultAt")
		local vaultDur = vaultKind == "climb" and 0.6 or 0.42
		if vaultT < vaultDur then
			local f = vaultT / vaultDur
			if vaultKind == "climb" then
				local pull = math.sin(f * math.pi)
				setJoint("LeftShoulder", CFrame.Angles(-2.6 + f * 0.8, 0, math.rad(12)))
				setJoint("RightShoulder", CFrame.Angles(-2.6 + f * 0.8, 0, math.rad(-12)))
				setJoint("LeftElbow", CFrame.Angles(-0.4 - pull * 1.2, 0, 0))
				setJoint("RightElbow", CFrame.Angles(-0.4 - pull * 1.2, 0, 0))
				setJoint("LeftHip", CFrame.Angles(1.4 * pull, 0, 0))
				setJoint("RightHip", CFrame.Angles(1.2 * pull, 0, 0))
				setJoint("LeftKnee", CFrame.Angles(-1.8 * pull, 0, 0))
				setJoint("RightKnee", CFrame.Angles(-1.6 * pull, 0, 0))
				setJoint("Waist", CFrame.Angles(-0.15 * pull, 0, 0))
			else
				local sweep = math.sin(f * math.pi)
				setJoint("LeftHip", CFrame.Angles(1.1 * sweep, 0, 0))
				setJoint("RightHip", CFrame.Angles(1.3 * sweep, 0, 0))
				setJoint("LeftKnee", CFrame.Angles(-1.5 * sweep, 0, 0))
				setJoint("RightKnee", CFrame.Angles(-1.3 * sweep, 0, 0))
				setJoint("Waist", CFrame.Angles(0.4 * sweep, 0, 0))
				setJoint("LeftShoulder", CFrame.Angles(-0.6 * sweep, 0, math.rad(8)))
				setJoint("RightShoulder", CFrame.Angles(-0.7 * sweep, 0, math.rad(-8)))
			end
			return
		end

		-- revival rise: after downed clears, blend up from the kneel over 1.1s
		local reviveT = reviveClock and (os.clock() - reviveClock) or 99
		if reviveT < 1.1 then
			local k = 1 - reviveT / 1.1
			setJoint("Root", nil, Vector3.new(0, -1.35 * k, 0))
			setJoint("LeftHip", CFrame.Angles(1.9 * k, 0, 0))
			setJoint("RightHip", CFrame.Angles(0.35 * k, 0, 0))
			setJoint("LeftKnee", CFrame.Angles(-2.2 * k, 0, 0))
			setJoint("RightKnee", CFrame.Angles(-1.9 * k, 0, 0))
			setJoint("Waist", CFrame.Angles(0.55 * k, 0.12 * k, 0))
			setJoint("Neck", CFrame.Angles(0.5 * k, 0, 0))
			local push = math.max(0, k * 2 - 1)
			setJoint("LeftShoulder", CFrame.Angles(-0.9 * push + 0.25 * k, 0, math.rad(10)))
			setJoint("RightShoulder", CFrame.Angles(-0.9 * push + 0.3 * k, 0, math.rad(-10)))
			return
		end

		-- damage reactions: shield hits are minimal, shield break is a controlled upper-body jolt,
		-- health hits are directional, explosives are substantial. cosmetic only.
		local dmgAt = character:GetAttribute("GF_DmgAt")
		if dmgAt and dmgAt ~= lastDmgAt then
			lastDmgAt = dmgAt
			flinchClock = os.clock()
			local kind = character:GetAttribute("GF_DmgKind") or "health"
			local amt = character:GetAttribute("GF_DmgAmount") or 10
			flinchKind = kind
			flinchDir = math.rad(character:GetAttribute("GF_DmgAngle") or 0)
			local baseMag = math.min(1, amt / 30)
			flinchMag = kind == "shield" and baseMag * 0.25
				or kind == "shieldbreak" and math.max(0.5, baseMag * 0.8)
				or kind == "explosive" and math.min(1.6, baseMag * 1.5)
				or baseMag
		end
		local flinchT = os.clock() - (flinchClock or 0)
		local flinchWindow = flinchKind == "explosive" and 0.55 or 0.35
		local flinch = flinchT < flinchWindow and (1 - flinchT / flinchWindow) * (flinchMag or 0) or 0

		-- grenade throw: right arm sweeps overhead; the grenade rides the hand through the windup
		local throwT = since("GF_GrenadeThrowAt")
		local throwing = throwT < 0.55
		local prop = character:FindFirstChild("GF_GrenadeProp")
		if throwing and throwT < 0.3 then
			if not prop then
				prop = makeProp(character, "GF_GrenadeProp", Vector3.new(0.35, 0.35, 0.35), Color3.fromRGB(52, 58, 54), Enum.PartType.Ball)
			end
			local rhand2 = character:FindFirstChild("RightHand")
			if rhand2 then
				prop.CFrame = rhand2.CFrame * CFrame.new(0, -0.2, -0.1)
			end
		elseif prop and character:GetAttribute("GF_GrenadeCharging") ~= true then
			prop:Destroy()
		end

		local hasWeapon = character:GetAttribute("GF_EquippedWeapon") ~= nil
		if grounded then
			-- launcher kneel: stationary + aiming or just fired. GF_Kneel is set on this client only;
			-- WeaponPose readers on the same client (third-person weapon models) pick it up.
			local kwid = character:GetAttribute("GF_EquippedWeapon")
			local kneelWanted = false
			if kwid and WeaponPose.gripProfile(kwid).kneel and not sprinting and not crouching and moveBlend < 0.25 then
				kneelWanted = aiming or since("GF_LastShotAt") < 1.5
			end
			kneelBlend = lerp(kneelBlend, kneelWanted and 1 or 0, math.min(1, dt * 8))
			character:SetAttribute("GF_Kneel", kneelBlend > 0.01 and kneelBlend or nil)

			setJoint("LeftHip", CFrame.Angles(swing * 0.62, 0, 0))
			setJoint("RightHip", CFrame.Angles(-swing * 0.62, 0, 0))
			setJoint("LeftKnee", CFrame.Angles(math.min(0, swing) * 0.85 - 0.05, 0, 0))
			setJoint("RightKnee", CFrame.Angles(math.min(0, -swing) * 0.85 - 0.05, 0, 0))
			setJoint("LeftAnkle", CFrame.Angles(-swing * 0.22, 0, 0))
			setJoint("RightAnkle", CFrame.Angles(swing * 0.22, 0, 0))
			local landSink = 0
			if landedAt then
				local lt = os.clock() - landedAt
				if lt < 0.3 then
					local ab = (1 - lt / 0.3) ^ 1.5 * (landSeverity or 0.3)
					setJoint("LeftHip", CFrame.Angles(swing * 0.62 + ab * 0.7, 0, 0))
					setJoint("RightHip", CFrame.Angles(-swing * 0.62 + ab * 0.7, 0, 0))
					setJoint("LeftKnee", CFrame.Angles(math.min(0, swing) * 0.85 - 0.05 - ab * 1.1, 0, 0))
					setJoint("RightKnee", CFrame.Angles(math.min(0, -swing) * 0.85 - 0.05 - ab * 1.1, 0, 0))
					landSink = ab * 0.45
				end
			end
			if rise > 0 and not crouching then
				setJoint("LeftHip", CFrame.Angles(lerp(swing * 0.62, 0.85, rise), 0, 0))
				setJoint("RightHip", CFrame.Angles(lerp(-swing * 0.62, 0.72, rise), 0, 0))
				setJoint("LeftKnee", CFrame.Angles(lerp(math.min(0, swing) * 0.85 - 0.05, -1.5, rise), 0, 0))
				setJoint("RightKnee", CFrame.Angles(lerp(math.min(0, -swing) * 0.85 - 0.05, -1.3, rise), 0, 0))
				landSink += rise * 0.85
			end

			if hasWeapon then
				solveWeaponArms(aiming, aiming and aimPitch() or 0, sprinting)
			elseif aiming then
				setJoint("RightShoulder", CFrame.Angles(-1.35, 0, math.rad(-8)))
				setJoint("RightElbow", CFrame.Angles(-0.35, 0, 0))
				setJoint("LeftShoulder", CFrame.Angles(-1.15, 0, math.rad(26)))
				setJoint("LeftElbow", CFrame.Angles(-0.55, 0, 0))
			else
				setJoint("LeftShoulder", CFrame.Angles(-swing * 0.42, 0, math.rad(3) + breathe * 0.4))
				setJoint("RightShoulder", CFrame.Angles(swing * 0.42, 0, math.rad(-3) - breathe * 0.4))
				setJoint("LeftElbow", CFrame.Angles(-0.18 - math.max(0, swing) * 0.3, 0, 0))
				setJoint("RightElbow", CFrame.Angles(-0.18 - math.max(0, -swing) * 0.3, 0, 0))
			end

			local lean = sprinting and 0.13 or 0
			-- bladed stance when armed: torso yaw brings the left shoulder forward to the support grip
			local stanceYaw = hasWeapon and (aiming and math.rad(-12) or math.rad(-25)) or 0
			if aiming then
				lean = lean - aimPitch() * 0.3
			end
			-- stationary torso twist: the upper body tracks camera yaw within about 45 degrees
			local twistYaw = 0
			if moveBlend < 0.1 then
				local camYawR = camYaw()
				if camYawR then
					local rootLook = root.CFrame.LookVector
					local rootYaw = math.atan2(-rootLook.X, -rootLook.Z)
					local dy = camYawR - rootYaw
					while dy > math.pi do dy -= 2 * math.pi end
					while dy < -math.pi do dy += 2 * math.pi end
					twistYaw = math.clamp(dy, -0.78, 0.78) * 0.7
				end
			end
			-- waist composition is single-write: incremental overwrites silently drop terms
			local waistPitch = math.rad(2) * moveBlend - lean
			local waistYaw = stanceYaw - strafeBlend * 0.18 + twistYaw
			local waistRoll = strafeBlend * 0.06
			local shotT = since("GF_LastShotAt")
			if shotT < 0.12 then
				waistPitch += (1 - shotT / 0.12) ^ 2 * 0.028
			end
			local neckPitch = -math.rad(2) * moveBlend + (crouching and -0.22 or 0)
			local neckYaw = 0
			local explosiveDrop = 0
			if flinch > 0 then
				-- twist away from the hit bearing; explosives also drop the body
				local dirYaw = math.sin(flinchDir or 0) * flinch * 0.3
				explosiveDrop = flinchKind == "explosive" and flinch * 0.35 or 0
				waistPitch += flinch * 0.28
				waistYaw += flinch * 0.15 + dirYaw
				neckPitch -= flinch * 0.2
				neckYaw = dirYaw * 0.5
			end
			if crouching then
				waistPitch += 0.28
			else
				waistPitch += rise * 0.28
			end
			setJoint("Waist", CFrame.Angles(waistPitch, waistYaw, waistRoll))
			-- precision hold: the right arm stays cocked back with the grenade while aiming a throw
			if character:GetAttribute("GF_GrenadeCharging") == true and not throwing then
				setJoint("RightShoulder", CFrame.Angles(1.5, 0, math.rad(-18)))
				setJoint("RightElbow", CFrame.Angles(-1.9, 0, 0))
				local prop2 = character:FindFirstChild("GF_GrenadeProp")
				if not prop2 then
					prop2 = makeProp(character, "GF_GrenadeProp", Vector3.new(0.35, 0.35, 0.35), Color3.fromRGB(52, 58, 54), Enum.PartType.Ball)
				end
				local rhand4 = character:FindFirstChild("RightHand")
				if rhand4 then
					prop2.CFrame = rhand4.CFrame * CFrame.new(0, -0.2, -0.1)
				end
			end
			if throwing then
				local f = throwT / 0.55
				local armAngle = f < 0.4 and lerp(-0.5, 1.6, f / 0.4) or lerp(1.6, -2.2, (f - 0.4) / 0.6)
				setJoint("RightShoulder", CFrame.Angles(armAngle, 0, math.rad(-15)))
				setJoint("RightElbow", CFrame.Angles(f < 0.4 and -1.8 or -0.3, 0, 0))
			end
			if crouching then
				setJoint("LeftHip", CFrame.Angles(0.85, 0, 0))
				setJoint("RightHip", CFrame.Angles(0.72, 0, 0))
				setJoint("LeftKnee", CFrame.Angles(-1.5, 0, 0))
				setJoint("RightKnee", CFrame.Angles(-1.3, 0, 0))
				setJoint("LeftAnkle", CFrame.Angles(0.55, 0, 0))
				setJoint("RightAnkle", CFrame.Angles(0.5, 0, 0))
				if not hasWeapon then
					setJoint("LeftShoulder", CFrame.Angles(-0.5, 0, math.rad(16)))
					setJoint("RightShoulder", CFrame.Angles(-0.5, 0, math.rad(-16)))
					setJoint("LeftElbow", CFrame.Angles(-0.85, 0, 0))
					setJoint("RightElbow", CFrame.Angles(-0.85, 0, 0))
				end
			elseif explosiveDrop > 0 then
				setJoint("LeftKnee", CFrame.Angles(-0.05 - explosiveDrop * 0.8, 0, 0))
				setJoint("RightKnee", CFrame.Angles(-0.05 - explosiveDrop * 0.8, 0, 0))
			end
			if kneelBlend > 0.01 then
				-- one-knee launcher stance: left foot forward flat, right knee on the ground
				local kb = kneelBlend
				setJoint("LeftHip", CFrame.Angles(1.45 * kb, 0, 0))
				setJoint("LeftKnee", CFrame.Angles(-1.5 * kb, 0, 0))
				setJoint("LeftAnkle", CFrame.Angles(0.1 * kb, 0, 0))
				setJoint("RightHip", CFrame.Angles(-0.2 * kb, 0, 0))
				setJoint("RightKnee", CFrame.Angles(-1.75 * kb, 0, 0))
				setJoint("RightAnkle", CFrame.Angles(0.9 * kb, 0, 0))
			end
			setJoint("Neck", CFrame.Angles(neckPitch, neckYaw, 0))
			setJoint("Root", nil, Vector3.new(0, bob + breathe * 0.4 + (crouching and -0.85 or 0) - landSink - explosiveDrop - 1.1 * kneelBlend, 0))
		else
			-- airborne: tuck legs; armed characters keep the weapon gripped mid-jump
			setJoint("LeftHip", CFrame.Angles(0.52, 0, 0))
			setJoint("RightHip", CFrame.Angles(0.30, 0, 0))
			setJoint("LeftKnee", CFrame.Angles(-0.95, 0, 0))
			setJoint("RightKnee", CFrame.Angles(-0.55, 0, 0))
			if kneelBlend ~= 0 then
				kneelBlend = 0
				character:SetAttribute("GF_Kneel", nil)
			end
			if not hasWeapon then
				setJoint("LeftShoulder", CFrame.Angles(-0.45, 0, math.rad(18)))
				setJoint("RightShoulder", CFrame.Angles(-0.45, 0, math.rad(-18)))
				setJoint("LeftElbow", CFrame.Angles(-0.5, 0, 0))
				setJoint("RightElbow", CFrame.Angles(-0.5, 0, 0))
			else
				solveWeaponArms(aiming, aiming and aimPitch() or 0, sprinting)
			end
			setJoint("Waist", CFrame.Angles(-0.08, 0, 0))
			setJoint("Root", nil, Vector3.zero)
		end
		wasRolling = rolling
		if isLocal and os.clock() - (perfPublishClock or 0) > 1 then
			perfPublishClock = os.clock()
			character:SetAttribute("GF_AnimPerfMs", (os.clock() - perfT0) * 1000)
		end
	end

	local function detach()
		for _, c in conns do
			c:Disconnect()
		end
		table.clear(conns)
		-- leave the rest pose behind, so a later attach reads true bases
		for _, j in joints do
			if j.motor.Parent then
				j.motor.C0 = j.base
			end
		end
	end

	return { character = character, root = root, step = step, detach = detach }
end

local active: { [Model]: any } = {}

local function track(player: Player, character: Model)
	task.spawn(function()
		local entry = attach(character, player == localPlayer)
		if not entry then
			return
		end
		if not character.Parent then
			entry.detach()
			return
		end
		active[character] = entry
		local conn
		conn = character.AncestryChanged:Connect(function(_, parent)
			if parent == nil then
				conn:Disconnect()
				entry.detach()
				active[character] = nil
			end
		end)
	end)
end

local function onPlayer(player: Player)
	if player.Character then
		track(player, player.Character)
	end
	player.CharacterAdded:Connect(function(character)
		track(player, character)
	end)
end

for _, p in Players:GetPlayers() do
	onPlayer(p)
end
Players.PlayerAdded:Connect(onPlayer)

-- after the camera (RenderPriority.Camera) so the local torso twist reads this frame's view
RunService:BindToRenderStep("GF_CharacterAnimator", Enum.RenderPriority.Character.Value, function(dt)
	local cam = workspace.CurrentCamera
	local camPos = cam and cam.CFrame.Position
	for character, entry in active do
		local isLocal = character == localPlayer.Character
		if isLocal or not camPos or (entry.root.Position - camPos).Magnitude < CULL_DISTANCE then
			local ok, err = pcall(entry.step, dt)
			if not ok then
				warn("[GF] character animator: " .. tostring(err))
				entry.detach()
				active[character] = nil
			end
		end
	end
end)
