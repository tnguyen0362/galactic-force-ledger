--!strict
local Audio = require(script.Parent:WaitForChild("GFAudio"))
-- Client-side weapon feel. The server owns ammo, rate and damage; this module owns responsiveness.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Weapons = require(ReplicatedStorage.GF.Shared.Configs.Weapons)
local Input = require(script.Parent:WaitForChild("Input"))
local HUD = require(script.Parent:WaitForChild("HUD"))
local VFX = require(script.Parent:WaitForChild("VFX"))

local Weapon = {}

local player = Players.LocalPlayer
local remotes = ReplicatedStorage.GF.Remotes

local state = {
	weaponId = "AR01",
	ammo = 28,
	magazine = 28,
	reloading = false,
	shotId = 0,
	lastSent = 0,
	firing = false,
	aiming = false,
}

-- forward declaration: muzzlePosition below reads this through the premium-muzzle branch,
-- and the assignment lives with buildViewmodel further down. before this hoisting the local
-- was declared AFTER the functions that referenced it, so they captured a nil global and the
-- barrel-tip preference never fired — fx always used the hand approximation.
local viewmodel: Model? = nil

local function characterParts(): (Model?, Humanoid?, BasePart?)
	local character = player.Character
	if not character then
		return nil, nil, nil
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local head = character:FindFirstChild("Head") :: BasePart?
	return character, humanoid, head
end

local function muzzleOrigin(head: BasePart): Vector3
	local camera = workspace.CurrentCamera
	local look = camera and camera.CFrame.LookVector or head.CFrame.LookVector
	return head.Position + look * 1.6 + Vector3.new(0, -0.15, 0)
end

-- Muzzle position: the flash used to be emitted at the ray origin, which is the camera, so it
-- appeared in the middle of the player's torso instead of at the barrel (MICRO-026). Derive the
-- barrel tip from the right hand and the character's facing; keep the hit ray on the camera.
local function muzzlePosition(): Vector3?
	local char = player.Character
	if not char then
		return nil
	end
	local hand = char:FindFirstChild("RightHand") or char:FindFirstChild("RightLowerArm")
	local root = char:FindFirstChild("HumanoidRootPart")
	if not hand or not root then
		return nil
	end
	-- prefer the viewmodel's actual muzzle part when the premium library is in use —
	-- fx originate at the real barrel tip instead of a hand+facing approximation
	if viewmodel then
		local muzzlePart = viewmodel:FindFirstChild("Muzzle", true)
		if muzzlePart and muzzlePart:IsA("BasePart") then
			return muzzlePart.Position
		end
		-- arsenal mesh path: the barrel tip is an attachment, not a part
		local muzzleAtt = viewmodel:FindFirstChild("Muzzle_Attachment", true)
		if muzzleAtt and muzzleAtt:IsA("Attachment") then
			return muzzleAtt.WorldPosition
		end
	end
	local facing = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z)
	if facing.Magnitude < 0.01 then
		facing = Vector3.new(0, 0, -1)
	end
	local pos = hand.Position + facing.Unit * 1.15 + Vector3.new(0, 0.06, 0)
	char:SetAttribute("GF_LastMuzzle", pos)
	return pos
end

-- Weapon ergonomics (Helldivers-lite): the visual/actual aim direction converges toward the
-- camera's intended direction with a per-category time constant. Small taus only — feedback,
-- never disconnection. The reticle's hollow ring renders this direction; hitscan uses it.
-- F1: instant weapon tracking per owner spec. The previous ergonomics layer converged the shot
-- direction toward the camera with a per-category time constant — at a 180deg/s turn that meant
-- 8-16 degrees of invisible lag, and the per-shot jitter below added further hidden dispersion the
-- reticle never showed. Exactly the "delayed weapon alignment" the spec forbids. The intended aim
-- is the camera look direction, always, immediately.
function Weapon.getAimDir(): Vector3
	local camera = workspace.CurrentCamera
	return (camera and camera.CFrame.LookVector) or Vector3.zAxis
end

local function tryFire()
	if player:GetAttribute("GF_MissionParticipant") ~= true then
		return
	end
	if state.reloading then
		return
	end
	local weapon = Weapons.get(state.weaponId)
	if not weapon then
		return
	end
	if state.ammo <= 0 then
		-- dry-fire tell: a dead trigger must answer. debounced — an auto trigger held through
		-- the empty magazine would otherwise machine-gun clicks every cadence frame.
		local now0 = os.clock()
		if now0 - (state.lastDryClick or 0) > 0.45 then
			state.lastDryClick = now0
			Audio.play("reload_start", nil, 0.55, 1.5) -- thin high click: striker on an empty chamber
		end
		Weapon.reload()
		return
	end
	local now = os.clock()
	if now - state.lastSent < (60 / weapon.rpm) * 0.95 then
		return
	end
	local character, humanoid, head = characterParts()
	if not character or not humanoid or not head or humanoid.Health <= 0 then
		return
	end
	local camera = workspace.CurrentCamera
	local look = Weapon.getAimDir()
	-- Hitscan follows the rendered reticle. A parallel ray from the head missed the crosshair horizontally
	-- because the camera is deliberately offset over the right shoulder; use the camera ray for truth and
	-- keep the muzzle purely as the visual emitter. Camera collision already keeps this origin out of walls.
	local origin = camera and camera.CFrame.Position or muzzleOrigin(head)

	-- Muzzle obstruction validation runs BEFORE any state mutation: a denied shot must cost
	-- nothing. The old order consumed shotId/ammo/shake first, so obstructed shots silently ate
	-- predicted ammunition the server never knew about. (Geometry itself is upgraded with the
	-- server-side muzzle-to-point model in the parallax pack.)
	local muzzlePos = muzzlePosition()
	if muzzlePos then
		local muzzleParams = RaycastParams.new()
		muzzleParams.FilterType = Enum.RaycastFilterType.Exclude
		muzzleParams.FilterDescendantsInstances = { character }
		local toCamHit = (origin + look * 1e-3) - muzzlePos
		-- cast toward where the camera ray will travel; obstruction within the first stretch blocks
		local probe = workspace:Raycast(muzzlePos, look * math.max(4, toCamHit.Magnitude), muzzleParams)
		if probe and probe.Instance and not probe.Instance:IsDescendantOf(character) then
			local preHit = workspace:Raycast(origin, look * weapon.range, muzzleParams)
			if preHit and (probe.Position - origin).Magnitude < (preHit.Position - origin).Magnitude then
				return -- muzzle is behind cover the camera sees over: deny the shot entirely
			end
		end
	end

	state.shotId += 1
	state.lastSent = now
	state.ammo = math.max(0, state.ammo - 1)

	pcall(function()
		-- coherent recoil kick, not noise: the camera climbs by a small readable impulse per shot
		-- and recovers passively (CameraController additive decay — it never fights player input,
		-- never hides dispersion inside the aim math). Owner calibration: restrained, not a fight —
		-- 0.004 rad base x recoil scalar puts the AR at ~0.23deg/shot, launchers ~0.6-0.75deg single
		-- kicks.
		-- Horizontal is burst-shaped rather than white noise: each burst picks a slight lean
		-- (mean-reverting random walk), so a mag-dump reads as climb-with-a-drift instead of
		-- in-place vibration, while any single shot still carries a small random fraction for life.
		local ctl = require(script.Parent:WaitForChild("CameraCtl"))
		local r = tonumber(weapon.recoil) or 1
		if now - (state.lastShotAt or 0) > 0.3 then
			-- burst start: reseed the lean. first-shot bias stays small so tap fire never
			-- reads as a directional shove.
			state.recoilBias = (math.random() - 0.5) * 0.5
		else
			-- mean-reverting walk: the lean evolves within the burst but cannot run away
			state.recoilBias = math.clamp((state.recoilBias or 0) * 0.82 + (math.random() - 0.5) * 0.42, -1, 1)
		end
		local vertical = 0.004 * r * (0.92 + math.random() * 0.16)
		local horizontal = vertical * ((state.recoilBias or 0) * 0.32 + (math.random() - 0.5) * 0.26)
		ctl.recoil(vertical, horizontal)
		-- micro-trauma layered under the coherent kick: automatic fire gets texture rather than
		-- a metronome. amplitude is trauma² inside the controller, so these stay whispers —
		-- and the controller's own settings gate honors reduced-motion/camera-shake toggles.
		ctl.shake(0.022 * r)
		state.lastShotAt = os.clock()
	end)

	remotes.FireWeapon:FireServer({
		weaponId = state.weaponId,
		shotId = state.shotId,
		origin = origin,
		direction = look,
	})

	-- local, immediate, never authoritative
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character }
	local hit = workspace:Raycast(origin, look * weapon.range, params)
	local endPoint = hit and hit.Position or (origin + look * weapon.range)

	local muzzle = muzzlePosition()
	-- per-class muzzle presence: heavy barrels throw a swollen flash and dust cloud,
	-- sidearms stay tight. shape-only scaling of pooled emitters — no stat coupling.
	local cat = weapon.category
	local muzzleScale = (cat == "Launcher" and 2.1)
		or (cat == "Shotgun" and 1.55)
		or (cat == "LMG" and 1.3)
		or (cat == "Marksman" and 1.25)
		or (cat == "Rifle" and 1.0)
		or (cat == "SMG" and 0.8)
		or 0.7 -- pistol
	VFX.muzzle(muzzle or origin, look, muzzleScale)

	-- brass ejection: casings toss right-up off the receiver for ballistic weapons.
	-- launchers are tube-fed (no cycling brass at this caliber of fiction) and the visual
	-- noise would fight their shell flight anyway. pooled inside VFX — zero allocation here.
	if not weapon.explosive then
		local rootPart = character:FindFirstChild("HumanoidRootPart")
		if rootPart then
			local receiverPos = if viewmodel and viewmodel.PrimaryPart
				then viewmodel.PrimaryPart.Position
				else (muzzle or origin)
			VFX.shellEject(receiverPos, rootPart.CFrame.RightVector)
		end
	end

	-- distinct voice per weapon class — the roster used to share one rifle crack, flattening
	-- identity no matter what the stats said. Variants are pitch/volume-shaped in GFAudio.
	do
		local snd = (cat == "Shotgun" and "shotgun_fire")
			or (cat == "Pistol" and "pistol_fire")
			or (cat == "Marksman" and "marksman_fire")
			or (cat == "LMG" and "lmg_fire")
			or (cat == "SMG" and "smg_fire")
			or (cat == "Launcher" and "launcher_fire")
			or "rifle_fire"
		Audio.play(snd, origin)
	end
	if weapon.explosive then
		-- launchers: no hitscan impact theatre — the shell is a real travelling projectile and
		-- feedback arrives at detonation. A short tracer toward the first stretch of flight is
		-- honest visual texture; fake impact sparks at the hitscan endpoint were not.
		VFX.tracer(muzzle or origin, (muzzle or origin) + look * 24)
		HUD.setAmmo(state.ammo, state.magazine, state.reserve)
		return
	end
	-- pellet weapons read as a fan, not a laser: three beams inside the authored cone.
	-- presentation-only — the server's pellet math is untouched; the fan sits well inside it.
	if (weapon.pellets or 1) > 1 then
		for i = 1, 3 do
			local jitter = Vector3.new((math.random() - 0.5) * 1.6, (math.random() - 0.5) * 1.6, (math.random() - 0.5) * 1.6)
			local spread = jitter * math.min(8, (endPoint - (muzzle or origin)).Magnitude * 0.045)
			VFX.tracer(muzzle or origin, endPoint + spread)
		end
	else
		VFX.tracer(muzzle or origin, endPoint)
	end
	if hit and hit.Instance.Name == "DomeShield" then
		-- Projectile rule: a dome shell stops bullets. The dome is queryable but not collidable, so it
		-- blocks projectiles while players still walk through it.
		local dome = hit.Instance
		local domeHealth = tonumber(dome:GetAttribute("DomeHealth")) or 0
		dome:SetAttribute("DomeHealth", math.max(0, domeHealth - (weapon.damage or 10)))
		VFX.impact(hit.Position, hit.Normal, "SmoothPlastic", true)
		if domeHealth - (weapon.damage or 10) <= 0 then
			VFX.shieldBreak(hit.Position, hit.Normal)
			dome:Destroy()
		end
		HUD.setAmmo(state.ammo, state.magazine, state.reserve)
		return
	end
	if hit then
		local model = hit.Instance:FindFirstAncestorOfClass("Model")
		local isEnemy = model ~= nil and model:GetAttribute("GFEnemy") == true
		local shielded = isEnemy and (tonumber(model:GetAttribute("Shield")) or 0) > 0
		if isEnemy and not shielded and model:GetAttribute("MobType") ~= nil then
			VFX.ichor(hit.Position, hit.Normal, hit.Instance:GetAttribute("WeakPoint") == true)
		else
			VFX.impact(hit.Position, hit.Normal, hit.Material.Name, shielded)
		end
		-- Terrain and props are not flesh: the old fallback played the organic hit cue for every
		-- surface in the world, which made ordinary misses sound like wet enemy hits.
		if isEnemy then
			Audio.play(shielded and "hit_shield" or "hit_flesh", hit.Position)
		else
			Audio.play("hit_surface", hit.Position)
		end
	end
	HUD.setAmmo(state.ammo, state.magazine, state.reserve)
end

function Weapon.reload()
	local weapon = Weapons.get(state.weaponId)
	if not weapon or state.reloading or state.ammo >= weapon.magazine then
		return
	end
	state.reloading = true
		if player.Character then player.Character:SetAttribute("GF_Reloading", true) end
	remotes.ReloadWeapon:FireServer({})
	Audio.play("reload_start")
	-- reload end is server-authoritative timing (augments/class scale it) — clear when the
	-- server-driven attribute replicates false rather than a fixed base-duration timer.
	-- the task.delay remains only as a generous backstop against a dropped replication.
	local backstop = weapon.reloadTime * 1.6 + 1.5
	task.delay(backstop, function()
		if state.reloading then
			state.reloading = false
			if player.Character then player.Character:SetAttribute("GF_Reloading", false) end
			state.ammo = weapon.magazine
			Audio.play("reload")
			HUD.setAmmo(state.ammo, state.magazine, state.reserve)
		end
	end)
	local char0 = player.Character
	if char0 then
		local conn
		conn = char0:GetAttributeChangedSignal("GF_Reloading"):Connect(function()
			if char0:GetAttribute("GF_Reloading") == false and state.reloading then
				state.reloading = false
				state.ammo = weapon.magazine
				Audio.play("reload")
				HUD.setAmmo(state.ammo, state.magazine, state.reserve)
				conn:Disconnect()
			end
		end)
		task.delay(backstop + 1, function()
			if conn.Connected then conn:Disconnect() end
		end)
	end
	-- timing tells inside the reload window: the magazine read is physical (it visibly travels
	-- with the support hand), and the audio now phrases with it — release click early, seat clack
	-- late, final rack on completion (the existing end cue). fractions ride the SERVER-published
	-- window so augment-scaled reloads never de-sync the tell from the motion.
	task.spawn(function()
		local magOutDone = false
		local seatDone = false
		while state.reloading do
			local char = player.Character
			local startAt = char and char:GetAttribute("GF_ReloadStartAt")
			local endAt = char and char:GetAttribute("GF_ReloadEndAt")
			if type(startAt) == "number" and type(endAt) == "number" and endAt > startAt then
				local frac = math.clamp((os.clock() - startAt) / (endAt - startAt), 0, 1)
				if not magOutDone and frac >= 0.22 then
					magOutDone = true
					Audio.play("reload_start", nil, 0.9, 0.78) -- mag release: duller separation click
				end
				if not seatDone and frac >= 0.66 then
					seatDone = true
					Audio.play("reload", nil, 0.6, 1.22) -- mag seat: bright short clack under the rack
				end
			end
			task.wait(0.05)
		end
	end)
end

-- Viewmodel: the character carried no weapon mesh at all, so the muzzle flash hung in the air and
-- nothing in the hands read as a rifle (MICRO-025). Built from parts, welded to a root that is
-- re-anchored to the right hand every frame, so it follows the arm through walk, aim and reload.
-- (the viewmodel local itself is forward-declared at the top of the module — see muzzlePosition)

local function clearViewmodel()
	if viewmodel then
		viewmodel:Destroy()
		viewmodel = nil
	end
end

local WeaponVisuals = require(game:GetService("ReplicatedStorage"):WaitForChild("GF"):WaitForChild("Shared"):WaitForChild("WeaponVisuals"))

local function buildViewmodel(weapon: any)
	clearViewmodel()
	local char = player.Character
	if not char then
		return
	end
	-- premium per-weapon library: distinct silhouettes, faction palette, muzzle parts.
	-- the returned model uses the same Grip-root/PrimaryPart convention as the legacy
	-- placeholder, so updateViewmodel positioning and all combat behavior are untouched.
	local premium = WeaponVisuals.build(weapon.id)
	if premium then
		premium.Parent = char
		viewmodel = premium
		local length = tonumber(weapon.range) and math.clamp(weapon.range / 60, 1.4, 2.4) or 1.8
		char:SetAttribute("GF_ViewmodelLength", length)
		return
	end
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
	root.Parent = model
	model.PrimaryPart = root
	local length = tonumber(weapon.range) and math.clamp(weapon.range / 60, 1.4, 2.4) or 1.8
	local function piece(name, size, offset, color, material)
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size
		p.Color = color
		p.Material = material
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.Massless = true
		p.CFrame = root.CFrame * CFrame.new(offset)
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = root
		weld.Part1 = p
		weld.Parent = p
		p.Parent = model
		return p
	end
	piece("Body", Vector3.new(0.1, 0.16, length * 0.5), Vector3.new(0, 0, -length * 0.25), Color3.fromRGB(38, 42, 52), Enum.Material.Metal)
	piece("Barrel", Vector3.new(0.07, 0.07, length * 0.55), Vector3.new(0, 0.02, -length * 0.62), Color3.fromRGB(26, 28, 34), Enum.Material.Metal)
	piece("Stock", Vector3.new(0.08, 0.12, 0.42), Vector3.new(0, -0.02, length * 0.34), Color3.fromRGB(52, 46, 40), Enum.Material.Wood)
	piece("Magazine", Vector3.new(0.08, 0.24, 0.14), Vector3.new(0, -0.18, -0.06), Color3.fromRGB(44, 48, 56), Enum.Material.Metal)
	piece("Sight", Vector3.new(0.05, 0.09, 0.12), Vector3.new(0, 0.14, -0.1), Color3.fromRGB(96, 200, 255), Enum.Material.Neon)
	piece("Muzzle", Vector3.new(0.06, 0.06, 0.1), Vector3.new(0, 0.02, -length * 0.92), Color3.fromRGB(120, 220, 255), Enum.Material.Neon)
	model.Parent = char
	viewmodel = model
	char:SetAttribute("GF_ViewmodelLength", length)
end

local viewmodelAimLerp = 0
-- presentation-only offsets: hip position rides outside the torso silhouette so the
-- weapon reads at gameplay camera angles instead of being swallowed by the body
local VIEWMODEL_HIP = Vector3.new(0.78, -0.72, -0.62)
local VIEWMODEL_ADS = Vector3.new(0.4, -0.52, -0.95)
local function updateViewmodel(dt: number?)
	local char = player.Character
	local hand = char and (char:FindFirstChild("RightHand") or char:FindFirstChild("RightLowerArm"))
	if not viewmodel or not hand or not viewmodel.PrimaryPart then
		return
	end
	-- Body-relative, not hand-relative: this rig's hand CFrame carries an inherited rotation and
	-- offsetting in hand space put the muzzle 9 studs from the hand (measured). The hand sits at
	-- (0.82, -1.11, 0.24) in root space, so the rifle is placed just inside that.
	local root = char:FindFirstChild("HumanoidRootPart")
	if not root then
		return
	end
	-- ADS pose: the weapon visibly rises inward toward the shoulder line instead of staying pinned at
	-- the hip while the camera tightens. This is presentation-only; the authoritative ray remains the reticle ray.
	-- asymmetric rate: snapping IN faster than relaxing OUT mirrors the camera's own tau pair
	-- (enter 0.06 / exit 0.075) so the weapon and the zoom never argue about who arrived first.
	local adsRate = state.aiming and 13 or 8.5
	viewmodelAimLerp += ((state.aiming and 1 or 0) - viewmodelAimLerp) * math.min(1, (dt or 1/60) * adsRate)
	if state.switchClock then
		local st = os.clock() - state.switchClock
		state.switchBlend = st < 0.55 and (st < 0.27 and (st / 0.27) or (1 - (st - 0.27) / 0.28)) or 0
	end
	-- Phase 12: placement derives from the shared WeaponPose module — the SAME transform the
	-- server animator uses for arm-IK grip targets, so hands and weapon cannot diverge.
	local WeaponPose = require(game:GetService("ReplicatedStorage"):WaitForChild("GF"):WaitForChild("Shared"):WaitForChild("WeaponPose"))
	local cam = workspace.CurrentCamera
	local aimPitch = cam and math.asin(math.clamp(cam.CFrame.LookVector.Y, -1, 1)) or 0
	local sprinting = char:GetAttribute("Sprinting") == true
	viewmodel:PivotTo(WeaponPose.weaponWorld(root.CFrame, viewmodelAimLerp > 0.5, nil, aimPitch, sprinting, nil, state.switchBlend or 0, state.lastShotAt, state.weaponId))
	-- aim-state uplink: the server animator has no camera — pitch must replicate for the
	-- torso decomposition and remote-observer correctness. throttled: only while aiming,
	-- max ~8Hz, only on meaningful change.
	do
		local cam3 = workspace.CurrentCamera
		if cam3 then
			local pitchNow = math.asin(math.clamp(cam3.CFrame.LookVector.Y, -1, 1))
			local yawNow = math.atan2(-cam3.CFrame.LookVector.X, -cam3.CFrame.LookVector.Z)
			local lastP = state.lastUplinkPitch or 99
			local lastY = state.lastUplinkYaw or 99
			local nowC = os.clock()
			local dirty = math.abs(pitchNow - lastP) > 0.03 or math.abs(yawNow - lastY) > 0.05
			if dirty and nowC - (state.lastUplinkAt or 0) > 0.12 then
				state.lastUplinkPitch = pitchNow
				state.lastUplinkYaw = yawNow
				state.lastUplinkAt = nowC
				local rem = remotes:FindFirstChild("AimStateNotify")
				if rem then rem:FireServer(pitchNow, yawNow) end
			end
		end
	end
	char:SetAttribute("GF_WeaponGrip", viewmodel.PrimaryPart.Position)
	char:SetAttribute("GF_ViewmodelAimLerp", viewmodelAimLerp)
	-- spec sec.5: the magazine physically detaches, travels with the support hand, returns.
	-- the viewmodel pivot re-applies each frame relative part offsets, so the home must be
	-- captured once and explicitly restored outside the travel window.
	local mag = viewmodel:FindFirstChild("CosmeticMagazine", true)
	local lhand = char:FindFirstChild("LeftHand")
	if mag and mag:IsA("BasePart") and viewmodel.PrimaryPart then
		if not state.magHome then
			state.magHome = viewmodel.PrimaryPart.CFrame:Inverse() * mag.CFrame
		end
		local travelling = false
		if state.reloading then
			local startAt = char:GetAttribute("GF_ReloadStartAt")
			local endAt = char:GetAttribute("GF_ReloadEndAt")
			if startAt and endAt and endAt > startAt then
				local frac = math.clamp((os.clock() - startAt) / (endAt - startAt), 0, 1)
				travelling = frac > 0.15 and frac < 0.8 and lhand ~= nil
			end
		end
		if travelling then
			mag.CFrame = lhand.CFrame * CFrame.new(0, -0.15, 0) * CFrame.Angles(0.3, 0, 0)
		elseif state.magHome then
			mag.CFrame = viewmodel.PrimaryPart.CFrame * state.magHome
		end
	end
end

function Weapon.equip(weaponId: string)
	local weapon = Weapons.get(weaponId)
	if not weapon then
		return
	end
	-- optimistic presentation only. Ammunition is authoritative server-side per-weapon now; the
	-- old local refill-to-full fabricated a fresh magazine on every swap.
	state.weaponId = weaponId
	state.switchClock = os.clock()
	state.magHome = nil
	state.reloading = false
	remotes.EquipWeapon:FireServer({ weaponId = weaponId })
	buildViewmodel(weapon)
	-- draw foley: one mechanical slip-click as the weapon comes up, then the seat as it locks
	-- into the ready line. shaped from the reload kit — no new assets, just phrasing.
	Audio.play("reload", nil, 0.65, 1.35)
	task.delay(0.34, function()
		if state.weaponId == weaponId then
			Audio.play("reload_start", nil, 0.5, 1.12)
		end
	end)
	-- publish the zoom factor for the camera's per-weapon aim FOV (adsZoom was dead config data:
	-- every weapon aimed at the same fixed 58 FOV regardless of being a marksman or an SMG)
	game:GetService("Players").LocalPlayer:SetAttribute("GF_AdsZoom", tonumber(weapon.adsZoom) or 1.2)
end

function Weapon.getState()
	return state
end

-- === REMOTE PLAYER WEAPON VISIBILITY ===
-- every client builds viewmodels for other players' characters from the replicated
-- GF_EquippedWeapon attribute. presentation-only, zero network traffic beyond the
-- attribute itself — same philosophy as the enemy animation system.
local remoteViewmodels: { [Model]: Model } = {}
local remoteWeaponIds: { [Model]: string } = {}

local function updateRemoteViewmodels()
	for _, other in game:GetService("Players"):GetPlayers() do
		if other == player then
			continue
		end
		local char = other.Character
		if not char then
			continue
		end
		local wid = char:GetAttribute("GF_EquippedWeapon")
		local existing = remoteViewmodels[char]
		if wid and (not existing or remoteWeaponIds[char] ~= wid) then
			if existing then
				existing:Destroy()
			end
			local built = WeaponVisuals.build(wid)
			if built then
				built.Parent = char
				remoteViewmodels[char] = built
				remoteWeaponIds[char] = wid
			end
		end
		local vm = remoteViewmodels[char]
		local root = char:FindFirstChild("HumanoidRootPart")
		if vm and root then
			-- shared transform with the server IK — remote players' weapons stay in their hands
			local WeaponPose = require(game:GetService("ReplicatedStorage"):WaitForChild("GF"):WaitForChild("Shared"):WaitForChild("WeaponPose"))
			vm:PivotTo(WeaponPose.weaponWorld(root.CFrame, char:GetAttribute("Aiming") == true, nil, nil, char:GetAttribute("Sprinting") == true, char:GetAttribute("GF_Reloading") == true, nil, char:GetAttribute("GF_LastShotAt"), wid))
		end
	end
	-- cleanup for characters that left
	for char, vm in remoteViewmodels do
		if not char.Parent or not char:GetAttribute("GF_EquippedWeapon") then
			vm:Destroy()
			remoteViewmodels[char] = nil
			remoteWeaponIds[char] = nil
		end
	end
end

function Weapon.init()
	VFX.init()
	RunService.RenderStepped:Connect(function(dt)
		updateViewmodel(dt)
		updateRemoteViewmodels()
	end)
	local function rebuildForCharacter(character: Model)
		task.defer(function()
			if player.Character ~= character then
				return
			end
			local weapon = Weapons.get(state.weaponId)
			if weapon then
				buildViewmodel(weapon)
			end
		end)
	end
	player.CharacterAdded:Connect(rebuildForCharacter)
	if player.Character then
		rebuildForCharacter(player.Character)
	end
	Input.onPress("Aim", function()
		state.aiming = true
		workspace:SetAttribute("GF_PlayerAiming", true)
		remotes.AimChanged:FireServer(true)
	end)
	Input.onRelease("Aim", function()
		state.aiming = false
		workspace:SetAttribute("GF_PlayerAiming", false)
		remotes.AimChanged:FireServer(false)
	end)
	Input.onPress("Fire", function()
		state.firing = true
		state.fireEdge = true
	end)
	Input.onRelease("Fire", function()
		state.firing = false
	end)
	Input.onPress("Reload", function()
		Weapon.reload()
	end)
	Input.onPress("SwapWeapon", function()
		-- resolve against the server-published loadout slots — the hardcoded AR01/P01 toggle
		-- stranded anyone carrying anything else (the toggle fired equip requests the server
		-- correctly rejected as not-in-loadout, so swap silently did nothing).
		local player = game:GetService("Players").LocalPlayer
		local primary = player:GetAttribute("GF_PrimaryWeapon") or "AR01"
		local secondary = player:GetAttribute("GF_SecondaryWeapon") or "P01"
		local target = (state.weaponId == primary) and secondary or primary
		if target ~= state.weaponId then
			Weapon.equip(target)
		end
	end)

	remotes.AmmoUpdated.OnClientEvent:Connect(function(payload)
		if type(payload) ~= "table" then
			return
		end
		if type(payload.ammo) == "number" then
			state.ammo = payload.ammo
		end
		if type(payload.magazine) == "number" then
			state.magazine = payload.magazine
		end
		if type(payload.reserve) == "number" then
			state.reserve = payload.reserve
		end
		HUD.setAmmo(state.ammo, state.magazine, state.reserve)
	end)
	remotes.WeaponEquipped.OnClientEvent:Connect(function(payload)
		if type(payload) ~= "table" then
			return
		end
		local changed = type(payload.weaponId) == "string" and payload.weaponId ~= state.weaponId
		state.weaponId = payload.weaponId or state.weaponId
		state.ammo = payload.ammo or state.ammo
		state.magazine = payload.magazine or state.magazine
		if type(payload.reserve) == "number" then
			state.reserve = payload.reserve
		end
		state.reloading = false
		if changed or not viewmodel then
			local weapon = Weapons.get(state.weaponId)
			if weapon then
				buildViewmodel(weapon)
			end
		end
		HUD.setAmmo(state.ammo, state.magazine, state.reserve)
		HUD.setWeapon(state.weaponId)
	end)
	remotes.DamageFeedback.OnClientEvent:Connect(function(payload)
		if type(payload) == "table" and payload.killed then
			HUD.showKill()
			-- death burst + enemy_death cue: VFX.death existed but nothing ever called it
			if typeof(payload.position) == "Vector3" then
				VFX.death(payload.position)
			end
		end
		if type(payload) == "table" then
			HUD.showHitMarker(payload.weakPoint == true, payload.killed == true)
			if type(payload.damage) == "number" then
				HUD.showDamageNumber(payload.damage, payload.position, payload.weakPoint == true)
			end
			-- confirm layer at the shooter, separate from the positional impact voice: the hit
			-- itself is heard AT the target, but the confirm is the weapon system's answer back
			-- to the trigger finger. same snap family as the impact cues so the mix stays coherent
			-- — pitched up and non-positional, it reads as interface rather than world.
			if payload.killed then
				-- kill confirm: the electronic ping is the one reward chime the kit owns, layered
				-- over the meatier weakpoint tick. distinct from every hit texture in the roster.
				Audio.play("hit_surface", nil, 1.3, 1.2)
				Audio.play("ui_confirm", nil, 0.75, 1.1)
			elseif payload.weakPoint then
				Audio.play("hit_surface", nil, 1.1, 1.2) -- meatier: lower and louder than a scratch hit
			else
				Audio.play("hit_surface", nil, 0.9, 1.5) -- scratch hit: a tick, not an event
			end
		end
	end)

	RunService.RenderStepped:Connect(function(dt)
		if not state.firing then
			return
		end
		-- semi-automatic weapons require discrete trigger activations: exactly one shot attempt per
		-- press. The edge is consumed whether or not the shot clears the cadence gate, so holding
		-- the trigger never queues additional shots.
		local weapon = Weapons.get(state.weaponId)
		if weapon and weapon.fireMode ~= "Auto" then
			if state.fireEdge then
				state.fireEdge = false
				tryFire()
			end
		else
			tryFire()
		end
	end)

	HUD.setWeapon(state.weaponId)
	HUD.setAmmo(state.ammo, state.magazine, state.reserve)
end

-- publish ADS state for aim assist and HUD consumers
task.spawn(function()
	local last = nil
	while true do
		task.wait(0.1)
		if state.aiming ~= last then
			last = state.aiming
			workspace:SetAttribute("GF_PlayerAiming", last == true)
		end
	end
end)

return Weapon

