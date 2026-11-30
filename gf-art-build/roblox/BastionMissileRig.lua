-- (v2, GLB asset 92139289344201: cross-joint pistons removed from meshes, rebuilt at runtime as cylinders)
-- BastionMissileRig: runtime FK driver for the rigid, unskinned Bastion Missile Mech (BMM)
-- (ServerStorage.GF.Art.GF_Boss_BastionMissile, built in Blender by gf-art-build/blender/bmm_rig_export.py,
-- GLB asset 130966988472755). Same contract as BastionCrimsonRig: template parts sit at their Blender rest positions
-- (Roblox axes, metres == studs before SCALE), mech faces -Z, mech R (cannon arm) on +X, L (missile pod arm) on -X.
-- Each part is rigid to one bone:   W_b = W_parent * T(head_b - head_parent) * Q_b ;  part = G * W_b * T(-head_b) * rest
-- Motion: gait from root speed, cannon arm aims at the target (2-step muzzle parallax solve), pod arm raises on mortar,
-- back racks pitch up for mortar, howitzer = cannon elevates + recoil + hull kick.
-- Known limitation: pistons that span a joint (waist x4, rack struts x2, barrel piston) are merged into one side's mesh,
-- so they shear slightly when the racks tip; they are small.
local Rig = {}

local SCALE = 3.8 -- 6 m tall mech -> ~23 studs
Rig.SCALE = SCALE
local WIDTH = 1.0
local WVEC = Vector3.new(WIDTH, 1, 1)
local GROUND_TO_ROOT = 11.5 -- BastionWalker keeps root.Y = footY + 11.5
local HIP_AMP = 0.38
local KNEE_MAX = 0.7
local STRIDE = 15 -- studs per full gait cycle
local RACK_UP = math.rad(32)

local BONE_DATA = [[
root|-|0|0|0
pelvis|root|0|2.65|0
chest|pelvis|0|3|0
head|chest|0|4.568|-0.344
antenna|chest|-0.4|5|-0.05
thigh.L|pelvis|-0.68|2.6|0
shin.L|thigh.L|-1.06|1.55|-0.16
foot.L|shin.L|-1.42|0.52|0.06
upperarm.L|chest|-1.5|3.9|0
pauldron.L|chest|-1.6|4.3|0
rack.L|chest|-0.78|4.263|1.167
thigh.R|pelvis|0.68|2.6|0
shin.R|thigh.R|1.06|1.55|-0.16
foot.R|shin.R|1.42|0.52|0.06
upperarm.R|chest|1.5|3.9|0
pauldron.R|chest|1.6|4.3|0
rack.R|chest|0.78|4.263|1.167
forearm.R|upperarm.R|1.84|3.22|-0.14
cannon_recoil.R|forearm.R|2.484|2.292|-0.784
forearm.L|upperarm.L|-1.9|3.15|-0.12
pod.L|forearm.L|-1.99|2.376|-0.57
]]

-- rest aim directions (template axes) of the two arms
local CANNON_REST = Vector3.new(0.4955, -0.7134, -0.4955).Unit
local POD_REST = Vector3.new(-0.1003, -0.8628, -0.5016).Unit
local MUZZLE_REST = Vector3.new(3.193, 1.272, -1.493) -- template point (Blender muzzle ring)

local order = {}
local bones = {}
for line in string.gmatch(BONE_DATA, "[^\n]+") do
	local name, parent, x, y, z = string.match(line, "^([^|]+)|([^|]+)|([^|]+)|([^|]+)|([^|]+)$")
	local b = {
		name = name,
		parent = (parent ~= "-") and parent or nil,
		head = Vector3.new(tonumber(x), tonumber(y), tonumber(z)),
	}
	bones[name] = b
	table.insert(order, b)
end
for _, b in ipairs(order) do
	local p = b.parent and bones[b.parent]
	b.offset = (p and (b.head - p.head) or b.head) * WVEC * SCALE
	b.scaledHead = b.head * WVEC * SCALE
	b.key = (string.gsub(b.name, "%.", "_"))
end

-- cross-joint pistons are rebuilt at runtime as stretching cylinders: {boneA, template pt A, boneB, template pt B, radius, name}
local PISTONS = {
	{ "chest", Vector3.new(-0.4333, 4.4778, 0.9), "rack.L", Vector3.new(-0.6667, 4.9722, 0.9), 0.0563, "RackPiston_L" },
	{ "chest", Vector3.new(0.4333, 4.4778, 0.9), "rack.R", Vector3.new(0.6667, 4.9722, 0.9), 0.0563, "RackPiston_R" },
	{ "chest", Vector3.new(-0.4044, 4.7008, 0.0211), "rack.L", Vector3.new(-0.8456, 4.5992, 0.6789), 0.11, "RackStrut_L" },
	{ "chest", Vector3.new(0.4520, 4.7960, 0.6789), "rack.R", Vector3.new(0.7980, 4.5040, 0.0211), 0.11, "RackStrut_R" },
	{ "forearm.R", Vector3.new(2.5139, 2.8944, -0.5305), "cannon_recoil.R", Vector3.new(2.9198, 2.0100, -1.0032), 0.0494, "BarrelPiston_R" },
}
local IDENT = CFrame.new()
local function pitch(a)
	return CFrame.Angles(a, 0, 0)
end
local function approach(current, target, maxDelta)
	local delta = target - current
	if math.abs(delta) <= maxDelta then
		return target
	end
	return current + math.sign(delta) * maxDelta
end
local function rotFromTo(a, b)
	local axis = a:Cross(b)
	if axis.Magnitude < 1e-5 then
		if a:Dot(b) < 0 then
			return CFrame.Angles(math.pi, 0, 0)
		end
		return IDENT
	end
	return CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(a:Dot(b), -1, 1)))
end
local function stepDir(cur, tgt, maxAng)
	local ang = math.acos(math.clamp(cur:Dot(tgt), -1, 1))
	if ang < 1e-4 then
		return tgt
	end
	local axis = cur:Cross(tgt)
	if axis.Magnitude < 1e-5 then
		return cur
	end
	local t = math.min(1, maxAng / ang)
	return CFrame.fromAxisAngle(axis.Unit, ang * t):VectorToWorldSpace(cur)
end
-- limits how far dir may swing away from rest
local function limitDir(rest, dir, maxAng)
	local ang = math.acos(math.clamp(rest:Dot(dir), -1, 1))
	if ang <= maxAng then
		return dir
	end
	return stepDir(rest, dir, maxAng)
end

local function fk(Q)
	local W = {}
	for _, b in ipairs(order) do
		local q = Q[b.name] or IDENT
		local parentW = b.parent and W[b.parent]
		if parentW then
			W[b.name] = parentW * CFrame.new(b.offset) * q
		else
			W[b.name] = CFrame.new(b.offset) * q
		end
	end
	return W
end

-- Scales the template's parts in place (SCALE) and records their rest transforms. Call BEFORE moving the model.
function Rig.attach(model)
	local rig = {
		bmm = true,
		parts = {},
		overlays = {},
		pistons = {},
		podTubes = {},
		vis = nil,
		lastPos = Vector3.zero,
		speed = 0,
		moveBlend = 0,
		phase = 0,
		legAmp = 1,
		stompBlend = 0,
		rackPitch = 0,
		podRaise = 0,
		headYaw = 0,
		headPitch = 0,
		cannonDir = CANNON_REST,
		podDir = POD_REST,
		recoil = 0,
		kick = 0,
		count = 0,
	}
	for _, b in ipairs(order) do
		for _, nm in ipairs({ b.key, b.key .. "_glow" }) do
			local p = model:FindFirstChild(nm)
			if p and p:IsA("BasePart") then
				p.Size = p.Size * WVEC * SCALE
				local c = p.CFrame
				local list = rig.parts[b.name]
				if not list then
					list = {}
					rig.parts[b.name] = list
				end
				table.insert(list, { part = p, rest = CFrame.new(c.Position * WVEC * SCALE) * (c - c.Position) })
				rig.count += 1
			end
		end
	end
	for _, def in ipairs(PISTONS) do
		local pc = Instance.new("Part")
		pc.Name = def[6]
		pc.Shape = Enum.PartType.Cylinder
		pc.Anchored = true
		pc.CanCollide = false
		pc.CanQuery = false
		pc.CanTouch = false
		pc.Material = Enum.Material.Metal
		pc.Color = Color3.fromRGB(150, 152, 158)
		pc.Size = Vector3.new(1, def[5] * 2 * SCALE, def[5] * 2 * SCALE)
		pc.Parent = model
		table.insert(rig.pistons, { part = pc, a = def[1], pa = (def[2] - bones[def[1]].head) * WVEC * SCALE, b = def[3], pb = (def[4] - bones[def[3]].head) * WVEC * SCALE })
	end
	return rig
end

-- Makes a hitbox/hardpoint part follow a bone. dataPoint is in template (unscaled Blender-rest) coordinates.
function Rig.track(rig, overlayPart, boneName, dataPoint)
	local b = bones[boneName]
	assert(b, "unknown bone " .. tostring(boneName))
	table.insert(rig.overlays, { part = overlayPart, bone = boneName, off = CFrame.new((dataPoint - b.head) * WVEC * SCALE) })
end

local function solve(rig, now)
	local G = rig.vis * CFrame.new(0, -GROUND_TO_ROOT, 0)
	local mb = rig.moveBlend * rig.legAmp
	local ph = rig.phase
	local sb = rig.stompBlend
	local hipR = HIP_AMP * math.sin(ph) * mb + 0.85 * sb
	local hipL = HIP_AMP * math.sin(ph + math.pi) * mb
	local kbR = KNEE_MAX * math.max(0, math.cos(ph)) * mb + 1.0 * sb
	local kbL = KNEE_MAX * math.max(0, -math.cos(ph)) * mb
	local Q = {}
	Q["thigh.R"] = pitch(hipR)
	Q["thigh.L"] = pitch(hipL)
	Q["shin.R"] = pitch(-kbR)
	Q["shin.L"] = pitch(-kbL)
	Q["foot.R"] = pitch(kbR - hipR)
	Q["foot.L"] = pitch(kbL - hipL)
	Q["upperarm.R"] = rotFromTo(CANNON_REST, rig.cannonDir)
	Q["cannon_recoil.R"] = CFrame.new(CANNON_REST * rig.recoil * SCALE)
	-- pod arm: gait swing blended into the raised firing pose
	local swingL = pitch(-hipL * 0.6)
	Q["upperarm.L"] = swingL:Lerp(rotFromTo(POD_REST, rig.podDir), rig.podRaise)
	Q["rack.L"] = pitch(rig.rackPitch)
	Q["rack.R"] = pitch(rig.rackPitch)
	Q["head"] = CFrame.Angles(rig.headPitch, rig.headYaw, 0)
	Q["chest"] = pitch(rig.kick)
	local roll = 0.03 * math.sin(rig.phase) * mb
	Q["pelvis"] = CFrame.Angles(0, 0, roll)
	-- keep the lowest foot on the ground: measure with a first pass, then lift/lower the pelvis
	local W1 = fk(Q)
	local restFootY = bones["foot.R"].scaledHead.Y
	local d = math.min(W1["foot.R"].Y, W1["foot.L"].Y) - restFootY
	local lift = math.clamp(-d, -1.5 * SCALE, 1.5 * SCALE)
	Q["pelvis"] = CFrame.new(0, lift, 0) * CFrame.Angles(0, 0, roll)
	local W = fk(Q)
	for boneName, list in pairs(rig.parts) do
		local w = G * W[boneName] * CFrame.new(-bones[boneName].scaledHead)
		for _, item in ipairs(list) do
			item.part.CFrame = w * item.rest
		end
	end
	for _, ov in ipairs(rig.overlays) do
		if ov.part.Parent then
			ov.part.CFrame = G * W[ov.bone] * ov.off
		end
	end
	for _, pi in ipairs(rig.pistons) do
		if pi.part.Parent then
			local pa = (G * W[pi.a] * CFrame.new(pi.pa)).Position
			local pb = (G * W[pi.b] * CFrame.new(pi.pb)).Position
			local len = (pb - pa).Magnitude
			if len > 1e-3 then
				pi.part.Size = Vector3.new(len, pi.part.Size.Y, pi.part.Size.Z)
				pi.part.CFrame = CFrame.lookAt((pa + pb) / 2, pb) * CFrame.Angles(0, math.rad(90), 0)
			end
		end
	end
	rig._aimR = aimR
end

-- Seats the mech at rootCF (the walker root) with no smoothing; call once after building.
function Rig.place(rig, rootCF)
	rig.vis = rootCF
	rig.lastPos = rootCF.Position
	solve(rig, os.clock())
end

function Rig.update(state, dt)
	local rig = state.rig
	local root = state.root
	if not rig or state.dead or not root or not root.Parent then
		return
	end
	local now = os.clock()
	local rcf = root.CFrame
	if not rig.vis then
		rig.vis = rcf
		rig.lastPos = rcf.Position
	end
	-- the walker moves its root at 10 Hz; smooth the visual so strides and body motion read continuously
	rig.vis = rig.vis:Lerp(rcf, 1 - math.exp(-dt * 12))
	local pos = rig.vis.Position
	local moved = Vector3.new(pos.X - rig.lastPos.X, 0, pos.Z - rig.lastPos.Z).Magnitude
	rig.lastPos = pos
	rig.speed += (moved / math.max(dt, 1e-3) - rig.speed) * (1 - math.exp(-dt * 6))
	rig.moveBlend += (math.clamp(rig.speed / 3, 0, 1) - rig.moveBlend) * (1 - math.exp(-dt * 5))
	rig.phase = (rig.phase + rig.speed * dt / STRIDE * math.pi * 2) % (math.pi * 2)

	local stomp = now < (state.stompPoseUntil or 0)
	local mortar = now < (state.mortarPoseUntil or 0)
	local howitzer = now < (state.howitzerPoseUntil or 0)
	rig.stompBlend = approach(rig.stompBlend, stomp and 1 or 0, dt * 3)
	rig.legAmp = approach(rig.legAmp, (mortar and 0.3) or (howitzer and 0.15) or 1, dt * 4)
	rig.rackPitch = approach(rig.rackPitch, mortar and RACK_UP or 0, dt * math.rad(110))

	local G = rig.vis * CFrame.new(0, -GROUND_TO_ROOT, 0)
	local cannonT, podT = CANNON_REST, POD_REST
	local hYawT, hPitchT = 0, 0
	rig.aimLocal = nil
	local target = state.target
	if target and target.root and target.root.Parent then
		local lt = G:PointToObjectSpace(state.aimPosition or target.root.Position)
		rig.aimLocal = lt
		local sh = bones["upperarm.R"].scaledHead
		local d = lt - sh
		if d.Magnitude > 1 then
			-- muzzle (not shoulder) must point at the target: 2-step parallax solve
			local m0 = MUZZLE_REST * WVEC * SCALE - sh
			local dir = d.Unit
			for _ = 1, 2 do
				local mp = sh + rotFromTo(CANNON_REST, dir):VectorToWorldSpace(m0)
				dir = (lt - mp).Unit
			end
			cannonT = limitDir(CANNON_REST, dir, math.rad(75))
		end
		local shL = bones["upperarm.L"].scaledHead
		local dl = lt - shL
		if dl.Magnitude > 1 then
			podT = limitDir(POD_REST, dl.Unit, math.rad(70))
		end
		local hd = lt - bones["head"].scaledHead
		local hflat = Vector3.new(hd.X, 0, hd.Z)
		if hflat.Magnitude > 0.5 then
			hYawT = math.clamp(-math.atan2(hd.X, -hd.Z), math.rad(-60), math.rad(60))
			hPitchT = math.clamp(math.atan2(hd.Y, hflat.Magnitude), math.rad(-15), math.rad(20))
		end
		if howitzer and d.Magnitude > 1 then
			-- howitzer: barrel lifts well past the normal aim, toward the target heading
			local flat = Vector3.new(d.X, 0, d.Z)
			if flat.Magnitude > 0.5 then
				local el = math.rad(46)
				cannonT = limitDir(CANNON_REST, (flat.Unit * math.cos(el) + Vector3.yAxis * math.sin(el)), math.rad(110))
			end
		end
	end
	local spinning = now < (state.cannonSpinUntil or 0)
	local rate = spinning and math.rad(190) or (howitzer and math.rad(55) or math.rad(90))
	rig.cannonDir = stepDir(rig.cannonDir, cannonT, dt * rate)
	rig.podDir = stepDir(rig.podDir, podT, dt * math.rad(120))
	rig.podRaise += ((mortar and 1 or 0) - rig.podRaise) * (1 - math.exp(-dt * 6))
	rig.headYaw = approach(rig.headYaw, hYawT, dt * math.rad(110))
	rig.headPitch = approach(rig.headPitch, hPitchT, dt * math.rad(80))
	local firing = spinning and now > (state.cannonSpinUntil or 0) - 1.5
	rig.recoil = firing and (0.1 * math.abs(math.sin(now * 40))) or 0
	local since = now - (state.howitzerFiredAt or -1e9)
	rig.kick = 0
	if since >= 0 and since < 2 then
		local k = (since < 0.08) and (since / 0.08) or math.exp(-(since - 0.08) * 3.2)
		rig.recoil = math.max(rig.recoil, 0.5 * k)
		rig.kick = 0.06 * k
	end
	solve(rig, now)
end

return Rig
