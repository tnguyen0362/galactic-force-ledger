--!nonstrict
-- MobService: Skarn creature actors (rigged skinned mobs). Self-contained brain + attack timelines.
-- Spawned through EnemyService.spawn (def.mob ~= nil). Server owns position/AI/damage; clients animate the
-- skinned rig locally (MobAnimClient) from the single `MobAnim` attribute ("clip|loop|strip|serverTime|seq").
-- Combat/Loot/Encounter systems see an ordinary GFEnemy model: Health/MaxHealth/Dead attrs + hit volumes.
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local HttpService = game:GetService("HttpService")

local EncounterHierarchy = require(ReplicatedStorage.GF.Shared.Configs.EncounterHierarchy)
local Difficulties = require(ReplicatedStorage.GF.Shared.Configs.Difficulties)
local MobAnimator = require(ReplicatedStorage.GF.Shared.MobAnimator)
local State = require(ServerScriptService.GF.Services.State)

local MobService = {}
local mobs = {} -- [model] = m
local projectiles = {}
local puddles = {}
local started = false

local FPS = 30
local function T(frame: number): number
	return (frame - 1) / FPS
end
local function clipDur(n: number): number
	return (n - 1) / FPS
end

-- hit-react gate per tier: a single hit must take `frac` of max health, at most once per `cd` seconds.
-- heavier tiers need bigger hits and recover longer, so small arms never stun-lock a Behemoth.
local FLINCH = {
	Standard = { frac = 0.07, cd = 1.6 },
	Specialist = { frac = 0.12, cd = 2.6 },
	Elite = { frac = 0.16, cd = 3.5 },
	Boss = { frac = 0.08, cd = 8 },
}

-- frame counts per clip (Blender export) and hit-volume layout (fractions of mesh size; y from feet, z negative = front)
local SPEC = {
	Spitter = {
		n = { idle = 61, walk = 49, run = 37, acidlob = 70, hit = 18, death = 70, spawn = 62 },
		vols = {
			{ "Torso", 0, 0.45, 0.0, 0.7, 0.6, 0.6 },
			{ "Head", 0, 0.55, -0.38, 0.4, 0.4, 0.3, true },
			{ "Sac", 0, 0.6, 0.38, 0.45, 0.5, 0.3, true },
		},
	},
	Stalker = {
		n = { idle = 61, walk = 49, run = 37, taillash = 52, lungebite = 54, hit = 18, death = 76, spawn = 70 },
		vols = {
			{ "Torso", 0, 0.5, 0.05, 0.5, 0.6, 0.5 },
			{ "Head", 0, 0.6, -0.38, 0.3, 0.45, 0.3, true },
		},
	},
	Pouncer = {
		n = { idle = 61, walk = 49, run = 37, scytheflurry = 52, leap = 66, hit = 18, death = 72, spawn = 64 },
		vols = {
			{ "Torso", 0, 0.55, 0.0, 0.6, 0.55, 0.6 },
			{ "Head", 0, 0.82, -0.3, 0.4, 0.3, 0.4, true },
		},
	},
	Crusher = {
		n = { idle = 61, walk = 49, slam = 64, roll = 48, hit = 20, death = 84, spawn = 80 },
		vols = {
			{ "Torso", 0, 0.5, 0.0, 0.7, 0.6, 0.6 },
			{ "Head", 0, 0.75, -0.3, 0.35, 0.3, 0.3, true },
		},
	},
	Bulwark = {
		n = { idle = 61, walk = 49, shieldwalk = 49, shieldwallraise = 52, shieldbash = 46, hit = 20, death = 80, spawn = 76 },
		vols = {
			{ "Torso", 0, 0.5, 0.05, 0.7, 0.7, 0.6 },
			{ "Head", 0, 0.55, -0.38, 0.3, 0.5, 0.25, true },
		},
	},
	Behemoth = {
		scale = 2.5, -- the exported rig is ~20 studs; a boss Behemoth needs to read as a building (~50 studs)
		n = { idle = 61, walk = 49, acidbeam = 150, stomp = 70, clawsweep = 60, hit = 22, death = 90, spawn = 100 },
		vols = {
			{ "Torso", 0, 0.45, 0.05, 0.6, 0.55, 0.55 },
			{ "Head", 0, 0.72, -0.35, 0.3, 0.3, 0.3, true },
		},
	},
}

local rootBaseCache = {}
local curveCache = {}

local function rootCurve(mobType: string, clip: string)
	local key = mobType .. "/" .. clip
	local c = curveCache[key]
	if c then
		return c
	end
	local sv = ReplicatedStorage.GF.MobAnims[mobType]:FindFirstChild(clip)
	local d = HttpService:JSONDecode(sv.Value)
	c = {}
	for i, row in ipairs(d.frames) do
		c[i] = Vector3.new(row[1], row[2], row[3])
	end
	curveCache[key] = c
	return c
end

local function sampleCurve(c, t: number): Vector3
	local f = math.clamp(t * FPS, 0, #c - 1)
	local i = math.floor(f)
	local a = f - i
	local p0 = c[i + 1]
	local p1 = c[math.min(i + 2, #c)]
	return p0:Lerp(p1, a)
end

-- ---------------------------------------------------------------- world helpers
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
rayParams.IgnoreWater = true
rayParams.RespectCanCollide = true
local filterAt = 0
local function refreshFilter()
	local now = os.clock()
	if now - filterAt < 0.5 then
		return
	end
	filterAt = now
	local list = {}
	local af = workspace:FindFirstChild("ActiveActors")
	if af then
		table.insert(list, af)
	end
	local veg = workspace:FindFirstChild("GFVegetation")
	if veg then
		table.insert(list, veg)
	end
	for _, plr in ipairs(Players:GetPlayers()) do
		if plr.Character then
			table.insert(list, plr.Character)
		end
	end
	rayParams.FilterDescendantsInstances = list
end

local function groundAt(pos: Vector3, fromUp: number?): number?
	local r = workspace:Raycast(pos + Vector3.new(0, fromUp or 8, 0), Vector3.new(0, -60, 0), rayParams)
	return r and r.Position.Y or nil
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function unitFlat(v: Vector3): Vector3
	local f = flat(v)
	if f.Magnitude < 1e-4 then
		return Vector3.new(0, 0, -1)
	end
	return f.Unit
end

local function livePlayers()
	local out = {}
	for _, plr in ipairs(Players:GetPlayers()) do
		local ch = plr.Character
		local hum = ch and ch:FindFirstChildOfClass("Humanoid")
		local hrp = ch and ch:FindFirstChild("HumanoidRootPart")
		if hum and hrp and hum.Health > 0 then
			local s = State.get(plr)
			if not (s and s.downed) then
				table.insert(out, { plr = plr, hrp = hrp, hum = hum })
			end
		end
	end
	return out
end

local function hurt(m, p, amount: number, tag: string)
	local VitalsService = require(ServerScriptService.GF.Services.VitalsService)
	local origin = m.root.Position
	pcall(VitalsService.applyDamage, p.plr, amount * m.dmgMult, tag, origin, m.model)
end

local function inCone(m, origin: Vector3, dir: Vector3, radius: number, halfAngle: number, p): boolean
	local to = p.hrp.Position - origin
	local flatTo = flat(to)
	if flatTo.Magnitude > radius or math.abs(to.Y) > 10 then
		return false
	end
	if flatTo.Magnitude < 2 then
		return true
	end
	return flatTo.Unit:Dot(dir) >= math.cos(math.rad(halfAngle))
end

local function damageCone(m, origin: Vector3, dir: Vector3, radius: number, halfAngle: number, dmg: number, tag: string)
	local n = 0
	for _, p in ipairs(livePlayers()) do
		if inCone(m, origin, dir, radius, halfAngle, p) then
			hurt(m, p, dmg, tag)
			n += 1
		end
	end
	return n
end

local function damageRadius(m, centre: Vector3, radius: number, dmg: number, tag: string, jumpable: boolean?)
	for _, p in ipairs(livePlayers()) do
		local d = (flat(p.hrp.Position - centre)).Magnitude
		if d <= radius then
			local airborne = jumpable and (p.hrp.Position.Y - centre.Y) > 5.5
			if not airborne then
				hurt(m, p, dmg * (1 - 0.4 * d / radius), tag)
			end
		end
	end
end

-- visual telegraph on the ground (also serves as the readable danger zone)
local function marker(pos: Vector3, radius: number, dur: number, color: Color3)
	local p = Instance.new("Part")
	p.Name = "MobTelegraph"
	p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new(0.3, radius * 2, radius * 2)
	p.CFrame = CFrame.new(pos + Vector3.new(0, 0.25, 0)) * CFrame.Angles(0, 0, math.rad(90))
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Material = Enum.Material.Neon
	p.Color = color
	p.Transparency = 0.65
	p.Parent = workspace
	task.delay(dur, function()
		p:Destroy()
	end)
	return p
end

-- ---------------------------------------------------------------- animation publishing
local function play(m, clip: string, loop: boolean, strip: boolean?)
	if loop and m.clip == clip then
		return
	end
	m.clip = clip
	m.seq += 1
	m.model:SetAttribute(
		"MobAnim",
		string.format("%s|%d|%d|%.3f|%d", clip, loop and 1 or 0, strip and 1 or 0, workspace:GetServerTimeNow(), m.seq)
	)
end

-- ---------------------------------------------------------------- actions (timelines)
local function startAction(m, a)
	-- a = { clip, dur, strip, rm = clipName, rmScale, events = {{t, fn}}, moveDir, moveSpeed, trackUntil, interruptible, onEnd }
	a.t = 0
	a.ei = 1
	table.sort(a.events or {}, function(x, y)
		return x[1] < y[1]
	end)
	m.action = a
	m.rmScale = a.rmScale or 1
	m.rm = nil
	m.rmBase = nil
	if a.rm then
		a.curve = rootCurve(m.mobType, a.rm)
		a.rmOrigin = m.pos
		a.rmFace = m.face
	end
	play(m, a.clip, false, a.rm ~= nil)
end

local function endAction(m)
	local a = m.action
	if not a then
		return
	end
	if a.rm and m.rm then
		-- commit root motion to the world position
		local base = CFrame.lookAt(a.rmOrigin, a.rmOrigin + a.rmFace)
		local fp = (base * CFrame.new(m.rm)).Position
		local gy = groundAt(fp, 12)
		m.pos = Vector3.new(fp.X, gy or a.rmOrigin.Y, fp.Z)
	end
	m.rm = nil
	m.action = nil
	if a.cleanup then
		pcall(a.cleanup, m)
	end
	if a.onEnd then
		a.onEnd(m)
	end
end

local function updateAction(m, dt: number)
	local a = m.action
	a.t += dt
	local evs = a.events
	if evs then
		while evs[a.ei] and evs[a.ei][1] <= a.t do
			local fn = evs[a.ei][2]
			a.ei += 1
			local ok, err = pcall(fn, m, a)
			if not ok then
				warn("[Mob] action event error: " .. tostring(err))
			end
		end
	end
	if a.rm then
		local d = sampleCurve(a.curve, a.t)
		m.rm = Vector3.new(d.X * m.rmScale, d.Y, d.Z * m.rmScale)
	end
	if a.tick then
		a.tick(m, a, dt)
	end
	if a.t >= a.dur then
		endAction(m)
	end
end

-- ---------------------------------------------------------------- movement
local function setMove(m, dir: Vector3?, speed: number, faceDir: Vector3?)
	m.moveDir = dir
	m.moveSpeed = dir and speed or 0
	m.faceOverride = faceDir
end

local function turnToward(m, want: Vector3, dt: number, rate: number)
	local cur = m.face
	local cross = cur.X * want.Z - cur.Z * want.X
	local dot = cur.X * want.X + cur.Z * want.Z
	local ang = math.atan2(cross, dot) -- positive = want is clockwise seen from +Y
	local step = math.clamp(ang, -rate * dt, rate * dt)
	local c, s = math.cos(step), math.sin(step)
	m.face = Vector3.new(cur.X * c - cur.Z * s, 0, cur.X * s + cur.Z * c).Unit
end

local function blockedAhead(m, dir: Vector3, dist: number): boolean
	local o = m.pos + Vector3.new(0, m.size.Y * 0.35, 0)
	if workspace:Raycast(o, dir * dist, rayParams) then
		return true
	end
	-- no ground / cliff ahead
	local ahead = m.pos + dir * (dist * 0.8)
	local gy = groundAt(ahead, 6)
	return gy == nil or gy < m.pos.Y - 9
end

local function steer(m, want: Vector3): Vector3?
	local reach = math.max(4, m.size.Z * 0.45)
	if not blockedAhead(m, want, reach) then
		return want
	end
	for _, deg in ipairs({ 35, -35, 70, -70, 110, -110 }) do
		local r = math.rad(deg)
		local d = Vector3.new(want.X * math.cos(r) - want.Z * math.sin(r), 0, want.X * math.sin(r) + want.Z * math.cos(r))
		if not blockedAhead(m, d, reach) then
			return d
		end
	end
	return nil
end

local function applyCFrame(m)
	local base = CFrame.lookAt(m.pos, m.pos + m.face)
	local cf = base
	if m.rm and m.action and m.action.rmOrigin then
		-- root-motion actions are anchored to their origin/face, not the live position
		cf = CFrame.lookAt(m.action.rmOrigin, m.action.rmOrigin + m.action.rmFace) * CFrame.new(m.rm)
	end
	m.root.CFrame = cf * CFrame.new(0, 1, 0)
end

local function locomote(m, dt: number)
	local a = m.action
	if a and a.faceDir and m.target and m.target.hrp.Parent then
		a.faceDir = unitFlat(m.target.hrp.Position - m.pos)
	end
	if a and a.rm then
		if a.faceDir then
			turnToward(m, a.faceDir, dt, m.turnRate)
			a.rmFace = m.face
		end
		return
	end
	local dir, speed = m.moveDir, m.moveSpeed
	if a and a.moveDir then
		dir, speed = a.moveDir, a.moveSpeed
	elseif a and not a.moves then
		dir = nil
	end
	if dir and speed > 0 and not (a and a.lockMove) then
		m.pos += dir * speed * dt
		if not (a and a.moveDir) then
			m.walkT = (m.walkT or 0) + dt
		end
	end
	local want = m.faceOverride or (dir and dir) or nil
	if a and a.faceDir then
		want = a.faceDir
	end
	if want and (not a or a.turn ~= false) then
		turnToward(m, unitFlat(want), dt, m.turnRate)
	end
	m.gcount += 1
	if m.gcount % 2 == 0 or (dir and speed > 0) then
		local gy = groundAt(m.pos, 8)
		if gy then
			m.pos = Vector3.new(m.pos.X, m.pos.Y + (gy - m.pos.Y) * math.min(1, dt * 12), m.pos.Z)
		end
	end
end

-- ---------------------------------------------------------------- targeting
local function perceive(m, now: number)
	local players = livePlayers()
	local best, bestD
	for _, p in ipairs(players) do
		local d = (flat(p.hrp.Position - m.pos)).Magnitude
		local seen = false
		if d <= m.def.sightRange then
			if d <= 30 or m.alertUntil > now then
				seen = true
			else
				local eye = m.pos + Vector3.new(0, m.size.Y * 0.7, 0)
				seen = workspace:Raycast(eye, p.hrp.Position - eye, rayParams) == nil
			end
		end
		if seen and (not bestD or d < bestD) then
			best, bestD = p, d
		end
	end
	if best then
		m.target = best
		m.lastSeen = now
		if not m.engaged then
			m.engaged = true
			-- pack alert: nearby Skarn share the contact
			for other, om in pairs(mobs) do
				if other ~= m.model and not om.target and om.state == "live" and (om.pos - m.pos).Magnitude < 70 then
					om.alertUntil = now + 10
				end
			end
		end
	elseif m.target and now - m.lastSeen > 8 then
		m.target = nil
		m.engaged = false
	end
	-- keep a handle on the current target even when out of fresh sight
	if m.target and (not m.target.hrp.Parent or m.target.hum.Health <= 0) then
		m.target = nil
		m.engaged = false
	end
end

-- ---------------------------------------------------------------- shared attack plumbing
local function cooldown(m, now: number, mult: number?)
	local cadence = m.model:GetAttribute("CadenceRate") or 1
	m.nextAttack = now + m.def.attackCooldown * (mult or 1) * (0.85 + math.random() * 0.3) / math.max(0.3, cadence)
end

local function toTarget(m)
	local tp = m.target.hrp.Position
	local v = flat(tp - m.pos)
	return v.Magnitude, unitFlat(v), tp
end

local function chase(m, speedKind: string, dir: Vector3, dist: number)
	local def = m.def
	-- hold at melee standoff instead of walking through the target
	if dist < m.size.Z * 0.5 then
		setMove(m, nil, 0, dir)
		play(m, "idle", true)
		return
	end
	local want = steer(m, dir) or dir
	local spd = (speedKind == "run" and (def.runSpeed or def.speed)) or def.speed
	setMove(m, want, spd, nil)
	if m.spec.n[speedKind] then
		play(m, speedKind, true)
	else
		play(m, "walk", true)
	end
end

local function idle(m)
	setMove(m, nil, 0, nil)
	play(m, "idle", true)
end

-- ---------------------------------------------------------------- per-mob brains
local BRAINS = {}

BRAINS.Spitter = function(m, now, dist, dir, tp)
	local def = m.def
	if dist < 22 then
		-- back off: turn and run, keep the lob range
		local away = steer(m, -dir) or -dir
		setMove(m, away, def.runSpeed, nil)
		play(m, "run", true)
		if dist < 9 and now >= m.nextAttack then
			-- cornered: lob point blank anyway
		else
			return
		end
	elseif dist > 46 then
		chase(m, dist > 70 and "run" or "walk", dir, dist)
		return
	end
	if now >= m.nextAttack and dist <= def.attackRange then
		cooldown(m, now)
		setMove(m, nil, 0, dir)
		local tgt = m.target
		startAction(m, {
			clip = "acidlob",
			dur = clipDur(m.spec.n.acidlob),
			lockMove = true,
			faceDir = dir,
			events = {
				{
					T(36),
					function(mm)
						local hrp = tgt.hrp
						if not hrp.Parent then
							return
						end
						local origin = mm.pos + mm.face * 3 + Vector3.new(0, mm.size.Y * 0.7, 0)
						local vel = hrp.AssemblyLinearVelocity
						local flight = math.clamp((flat(hrp.Position - mm.pos)).Magnitude / 38, 0.8, 1.6)
						local dest = hrp.Position + Vector3.new(vel.X, 0, vel.Z) * flight * 0.8
						local gy = groundAt(dest, 20) or hrp.Position.Y - 3
						dest = Vector3.new(dest.X, gy, dest.Z)
						marker(dest, 7, flight + 0.1, Color3.fromRGB(90, 255, 60))
						local glob = Instance.new("Part")
						glob.Name = "AcidGlob"
						glob.Shape = Enum.PartType.Ball
						glob.Size = Vector3.new(2.4, 2.4, 2.4)
						glob.Material = Enum.Material.Neon
						glob.Color = Color3.fromRGB(110, 255, 50)
						glob.Anchored = true
						glob.CanCollide = false
						glob.CanQuery = false
						glob.CanTouch = false
						glob.CFrame = CFrame.new(origin)
						glob.Parent = workspace
						table.insert(projectiles, {
							part = glob, from = origin, to = dest, t = 0, flight = flight,
							arc = math.clamp(flight * 14, 6, 20), m = mm, dmg = def.damage,
						})
					end,
				},
			},
		})
	else
		-- hold range, face the target
		setMove(m, nil, 0, dir)
		play(m, "idle", true)
	end
end

local function lookDotAtMob(m): number
	-- how directly the target is looking at the mob (1 = staring at it)
	local hrp = m.target.hrp
	local look = hrp.CFrame.LookVector
	local toMob = unitFlat(m.pos - hrp.Position)
	return unitFlat(look):Dot(toMob)
end

BRAINS.Stalker = function(m, now, dist, dir, tp)
	local def = m.def
	local hunted = lookDotAtMob(m) > 0.45
	local damaged = m.alertUntil > now and m.hurtAt and now - m.hurtAt < 6
	if not m.stalkSince then
		m.stalkSince = now
	end
	if dist > 9 then
		if hunted and dist > 16 and not damaged and now - m.stalkSince < 9 then
			-- circle outside sight pressure, close in from the flank until the target looks away
			local tangent = Vector3.new(-dir.Z, 0, dir.X) * m.flankSign
			local radial = (dist - 26) / 26
			local want = (tangent + dir * math.clamp(radial, -0.6, 0.6)).Unit
			setMove(m, steer(m, want) or want, def.speed * 0.9, dir)
			play(m, "walk", true)
		else
			chase(m, "run", dir, dist)
		end
		return
	end
	if now >= m.nextAttack then
		cooldown(m, now)
		m.stalkSince = nil
		if dist > 4.8 then
			startAction(m, {
				clip = "lungebite",
				dur = clipDur(m.spec.n.lungebite),
				rm = "lungebite",
				rmScale = math.clamp((dist - 1.5) / 4.4, 0.6, 1.8),
				lockMove = true,
				faceDir = dir,
				trackUntil = T(10),
				events = {
					{ T(10), function(mm, a) a.faceDir = nil; a.turn = false end },
					{
						T(26),
						function(mm, a)
							local o = (CFrame.lookAt(a.rmOrigin, a.rmOrigin + a.rmFace) * CFrame.new(mm.rm or Vector3.zero)).Position
							damageCone(mm, o, a.rmFace, 8.5, 70, def.damage, "SkarnStalkerBite")
						end,
					},
				},
			})
		else
			startAction(m, {
				clip = "taillash",
				dur = clipDur(m.spec.n.taillash),
				lockMove = true,
				faceDir = dir,
				events = {
					{ T(20), function(mm, a) a.faceDir = nil; a.turn = false end },
					{
						T(25),
						function(mm)
							damageCone(mm, mm.pos, mm.face, 11, 75, def.damage * 0.8, "SkarnStalkerLash")
						end,
					},
				},
			})
		end
	else
		setMove(m, nil, 0, dir)
		play(m, "idle", true)
	end
end

BRAINS.Pouncer = function(m, now, dist, dir, tp)
	local def = m.def
	if now >= m.nextAttack then
		if dist >= 13 and dist <= def.attackRange then
			cooldown(m, now)
			startAction(m, {
				clip = "leap",
				dur = clipDur(m.spec.n.leap),
				rm = "leap",
				rmScale = math.clamp((dist - 3) / 12, 0.6, 2.4),
				lockMove = true,
				faceDir = dir,
				events = {
					{ T(18), function(mm, a) a.faceDir = nil; a.turn = false end },
					{
						T(46),
						function(mm, a)
							local o = (CFrame.lookAt(a.rmOrigin, a.rmOrigin + a.rmFace) * CFrame.new(mm.rm or Vector3.zero)).Position
							marker(Vector3.new(o.X, o.Y, o.Z), 6, 0.3, Color3.fromRGB(255, 80, 60))
							damageRadius(mm, o, 6.5, def.damage, "SkarnPouncerLeap", true)
						end,
					},
				},
			})
			return
		elseif dist < 7 then
			cooldown(m, now, 0.8)
			local hits = {}
			for _, f in ipairs({ 12, 16, 20, 30, 36 }) do
				table.insert(hits, {
					T(f),
					function(mm)
						damageCone(mm, mm.pos, mm.face, 9, 80, def.damage * 0.25, "SkarnPouncerScythe")
					end,
				})
			end
			startAction(m, { clip = "scytheflurry", dur = clipDur(m.spec.n.scytheflurry), lockMove = true, faceDir = dir, events = hits })
			return
		end
	end
	if dist > 7 then
		-- converge on an offset angle so a pack arrives from both sides
		local ang = math.rad(18 * m.flankSign) * math.clamp((dist - 10) / 25, 0, 1)
		local want = Vector3.new(dir.X * math.cos(ang) - dir.Z * math.sin(ang), 0, dir.X * math.sin(ang) + dir.Z * math.cos(ang))
		setMove(m, steer(m, want) or want, def.runSpeed, nil)
		play(m, "run", true)
	else
		setMove(m, nil, 0, dir)
		play(m, "idle", true)
	end
end

BRAINS.Crusher = function(m, now, dist, dir, tp)
	local def = m.def
	if now >= m.nextAttack then
		if dist < 12 then
			cooldown(m, now)
			startAction(m, {
				clip = "slam",
				dur = clipDur(m.spec.n.slam),
				lockMove = true,
				faceDir = dir,
				events = {
					{
						T(14),
						function(mm, a)
							a.faceDir = nil
							a.turn = false
							marker(mm.pos + mm.face * 8, 11, T(36) - T(14) + 0.15, Color3.fromRGB(255, 70, 40))
						end,
					},
					{
						T(36),
						function(mm)
							damageRadius(mm, mm.pos + mm.face * 8, 11, def.damage, "SkarnCrusherSlam", true)
						end,
					},
				},
			})
			return
		elseif dist > 26 and dist < 70 and not blockedAhead(m, dir, math.min(dist, 30)) then
			cooldown(m, now, 1.6)
			local hitOnce = {}
			startAction(m, {
				clip = "roll",
				dur = 2.6,
				moveDir = dir,
				moveSpeed = 24,
				moves = true,
				faceDir = dir,
				turn = true,
				tick = function(mm, a, dt)
					for _, p in ipairs(livePlayers()) do
						if not hitOnce[p.plr] and (flat(p.hrp.Position - mm.pos)).Magnitude < 8 and math.abs(p.hrp.Position.Y - mm.pos.Y) < 9 then
							hitOnce[p.plr] = true
							hurt(mm, p, def.damage * 0.7, "SkarnCrusherRoll")
						end
					end
					-- stop early when a wall is ahead
					if blockedAhead(mm, a.moveDir, 6) then
						a.dur = math.min(a.dur, a.t + 0.25)
						a.moveSpeed = 0
					end
				end,
			})
			return
		end
	end
	chase(m, "walk", dir, dist)
end

BRAINS.Bulwark = function(m, now, dist, dir, tp)
	local def = m.def
	local shielded = dist > 10 or (m.hurtAt and now - m.hurtAt < 3)
	if now >= m.nextAttack and dist < 10 then
		cooldown(m, now)
		m.shieldUp = false
		startAction(m, {
			clip = "shieldbash",
			dur = clipDur(m.spec.n.shieldbash),
			lockMove = true,
			faceDir = dir,
			events = {
				{ T(12), function(mm, a) a.faceDir = nil; a.turn = false end },
				{
					T(24),
					function(mm)
						damageCone(mm, mm.pos, mm.face, 11, 65, def.damage, "SkarnBulwarkBash")
					end,
				},
			},
		})
		return
	end
	if shielded then
		if not m.shieldUp then
			m.shieldUp = true
		end
		if dist > 8 then
			local want = steer(m, dir) or dir
			setMove(m, want, def.speed * 0.75, nil)
			play(m, "shieldwalk", true)
		else
			setMove(m, nil, 0, dir)
			play(m, "shieldwalk", true)
		end
	else
		m.shieldUp = false
		chase(m, "walk", dir, dist)
	end
end

local function beamPoint(m)
	return m.root.CFrame:PointToWorldSpace(Vector3.new(0, m.size.Y * 0.62 - 1, -m.size.Z * 0.42))
end

BRAINS.Behemoth = function(m, now, dist, dir, tp)
	local def = m.def
	if now >= m.nextAttack then
		if dist < 62 then
			cooldown(m, now, 0.7)
			startAction(m, {
				clip = "clawsweep",
				dur = clipDur(m.spec.n.clawsweep),
				lockMove = true,
				faceDir = dir,
				events = {
					{ T(18), function(mm, a) a.faceDir = nil; a.turn = false end },
					{
						T(26),
						function(mm)
							damageCone(mm, mm.pos, mm.face, 70, 95, def.damage, "SkarnBehemothClaw")
						end,
					},
				},
			})
			return
		elseif dist < 110 and math.random() < 0.55 then
			cooldown(m, now)
			startAction(m, {
				clip = "stomp",
				dur = clipDur(m.spec.n.stomp),
				lockMove = true,
				faceDir = dir,
				events = {
					{ T(20), function(mm, a) a.faceDir = nil; a.turn = false; marker(mm.pos, 75, T(40) - T(20) + 0.2, Color3.fromRGB(255, 80, 40)) end },
					{ T(40), function(mm) damageRadius(mm, mm.pos, 75, def.damage * 0.8, "SkarnBehemothStomp", true) end },
				},
			})
			return
		elseif dist >= 45 then
			cooldown(m, now, 1.2)
			local beamOn = false
			local tickAcc = 0
			local locked = false
			startAction(m, {
				clip = "acidbeam",
				dur = clipDur(m.spec.n.acidbeam),
				lockMove = true,
				faceDir = dir,
				cleanup = function()
					-- the beam itself is drawn on each client (MobAnimClient) from the real jaw bone;
					-- the server only publishes where it is aimed (BeamTo) and does the damage
					m.model:SetAttribute("BeamTo", nil)
					beamOn = false
				end,
				tick = function(mm, a, dt)
					if a.t >= T(44) and a.t <= T(100) then
						if not locked then
							locked = true
							a.faceDir = nil
							a.turn = false
						end
						beamOn = true
						-- sweep slowly toward the target so the beam can be outrun / strafed, never snapped
						if mm.target and mm.target.hrp.Parent then
							turnToward(mm, unitFlat(mm.target.hrp.Position - mm.pos), dt, 0.45)
						end
						local from = beamPoint(mm)
						local reach = mm.target and math.clamp((flat(mm.target.hrp.Position - mm.pos)).Magnitude, 55, 150) or 90
						local gp = mm.pos + mm.face * reach
						gp = Vector3.new(gp.X, groundAt(gp, 80) or mm.pos.Y, gp.Z)
						local len = (gp - from).Magnitude
						mm.model:SetAttribute("BeamTo", gp)
						tickAcc += dt
						if tickAcc >= 0.25 then
							tickAcc = 0
							local axis = (gp - from).Unit
							for _, p in ipairs(livePlayers()) do
								local v = p.hrp.Position - from
								local proj = v:Dot(axis)
								if proj > 0 and proj < len and (v - axis * proj).Magnitude < 7 then
									hurt(mm, p, def.damage * 0.28, "SkarnBehemothBeam")
								end
							end
						end
					elseif beamOn then
						beamOn = false
						mm.model:SetAttribute("BeamTo", nil)
					end
				end,
			})
			return
		end
	end
	chase(m, "walk", dir, dist)
end

-- ---------------------------------------------------------------- think / step
local function think(m, now: number)
	if m.state ~= "live" or m.action then
		return
	end
	perceive(m, now)
	if not m.target then
		idle(m)
		return
	end
	local dist, dir, tp = toTarget(m)
	BRAINS[m.mobType](m, now, dist, dir, tp)
end

local function stepMob(m, dt: number, now: number)
	if m.state == "dead" then
		return
	end
	if m.action then
		updateAction(m, dt)
	end
	if m.nextThink <= now then
		m.nextThink = now + 0.1 + math.random() * 0.04
		local ok, err = pcall(think, m, now)
		if not ok then
			m.errs += 1
			warn("[Mob] think error (" .. m.mobType .. "): " .. tostring(err))
		end
	end
	locomote(m, dt)
	applyCFrame(m)
	-- bulwark: shield only protects the front arc against the player it is facing
	if m.mobType == "Bulwark" then
		local f = 1
		if m.shieldUp and m.target then
			local d = unitFlat(m.target.hrp.Position - m.pos)
			if d:Dot(m.face) > 0.35 then
				f = 0.15
			end
		end
		m.model:SetAttribute("ArmorFactor", f == 1 and m.def.armorFactor or f)
		m.model:SetAttribute("ShieldUp", m.shieldUp == true)
	end
end

-- ---------------------------------------------------------------- death
local function onDeath(m)
	if m.state == "dead" then
		return
	end
	m.state = "dead"
	local model = m.model
	if m.action then
		local a = m.action
		m.action = nil
		if a.cleanup then
			pcall(a.cleanup, m)
		end
	end
	m.rm = nil
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "Root" then
			d.CanQuery = false
		end
	end
	setMove(m, nil, 0, nil)
	play(m, "death", false, false)
	pcall(function()
		local p = m.root.Position
		require(ServerScriptService.GF.Services.NPCOperations).noteCasualty(p, {
			archetype = m.def.id,
			cost = EncounterHierarchy.enemyPressureCost(m.def.id),
		})
	end)
	pcall(function()
		require(ServerScriptService.GF.Services.CacheService).onEnemyKilled(model, nil)
	end)
	if m.mobType == "Spitter" then
		task.delay(T(13), function()
			if model.Parent then
				marker(m.pos, 9, 0.5, Color3.fromRGB(110, 255, 50))
				damageRadius(m, m.pos, 9, 16, "SkarnSacBurst", true)
				local puddle = marker(m.pos, 6, 5, Color3.fromRGB(80, 220, 40))
				table.insert(puddles, { part = puddle, centre = m.pos, radius = 6, untilT = os.clock() + 5, m = m, nextTick = 0 })
			end
		end)
	end
	local life = clipDur(m.spec.n.death) + 12 + math.random() * 13
	task.delay(life, function()
		mobs[model] = nil
		if model.Parent then
			model:Destroy()
		end
	end)
end

-- ---------------------------------------------------------------- spawn
local function makeVolume(model, root, footCF, size, v)
	local p = Instance.new("Part")
	p.Name = v[1]
	p.Size = Vector3.new(size.X * v[5], size.Y * v[6], size.Z * v[7])
	p.CFrame = footCF * CFrame.new(v[2] * size.X, v[3] * size.Y, v[4] * size.Z)
	p.Transparency = workspace:GetAttribute("GF_MobDebug") and 0.6 or 1
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = true
	p.Massless = true
	p.Anchored = false
	p.Color = v[8] and Color3.fromRGB(255, 80, 80) or Color3.fromRGB(80, 160, 255)
	if v[8] then
		p:SetAttribute("WeakPoint", true)
	end
	local w = Instance.new("Weld")
	w.Part0 = root
	w.Part1 = p
	w.C0 = root.CFrame:Inverse() * p.CFrame
	w.Parent = p
	p.Parent = model
	return p
end

function MobService.spawn(def, footPos: Vector3, faceToward: Vector3?)
	local mobType = def.mob
	local tmpl = ServerStorage.GF.Art.Mobs:FindFirstChild("Mob_" .. mobType)
	local spec = SPEC[mobType]
	if not tmpl or not spec then
		warn("[Mob] no template/spec for " .. tostring(mobType))
		return nil
	end
	refreshFilter()
	local rig = tmpl:FindFirstChildWhichIsA("Model"):Clone()
	for _, d in ipairs(rig:GetDescendants()) do
		if d:IsA("AnimationController") then
			d:Destroy()
		end
	end
	local mesh
	for _, d in ipairs(rig:GetDescendants()) do
		if d:IsA("MeshPart") then
			mesh = d
			break
		end
	end
	if not rootBaseCache[mobType] then
		rootBaseCache[mobType] = MobAnimator.new(rig, ReplicatedStorage.GF.MobAnims[mobType]).rootBase
	end
	local rootBase = rootBaseCache[mobType]
	local scale = spec.scale or 1
	if scale ~= 1 then
		-- skinned MeshPart: the client animator multiplies bone translations by MobScale to match
		mesh.Size = mesh.Size * scale
	end
	local size = mesh.Size

	local face = Vector3.new(0, 0, -1)
	local players = livePlayers()
	local nearest, nd
	for _, p in ipairs(players) do
		local d = (flat(p.hrp.Position - footPos)).Magnitude
		if not nd or d < nd then
			nearest, nd = p, d
		end
	end
	if nearest then
		face = unitFlat(nearest.hrp.Position - footPos)
	end
	local footCF = CFrame.lookAt(footPos, footPos + face)

	local model = Instance.new("Model")
	model.Name = def.id
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(2, 2, 2)
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide = false
	root.CanTouch = false
	root.CanQuery = false
	root.CFrame = footCF * CFrame.new(0, 1, 0)
	root.Parent = model
	model.PrimaryPart = root

	mesh.CFrame = footCF * CFrame.new(-rootBase * scale)
	mesh.Anchored = false
	mesh.CanCollide = false
	mesh.CanTouch = false
	mesh.CanQuery = false
	mesh.Massless = true
	local w = Instance.new("Weld")
	w.Part0 = root
	w.Part1 = mesh
	w.C0 = root.CFrame:Inverse() * mesh.CFrame
	w.Parent = mesh
	rig.Name = "Rig"
	rig.Parent = model
	for _, v in ipairs(spec.vols) do
		makeVolume(model, root, footCF, size, v)
	end

	local mods = Difficulties.modifiersFor(workspace:GetAttribute("GF_OperationDifficulty"))
	local hp = math.max(1, math.floor((tonumber(def.health) or 1) * mods.hp + 0.5))
	model:SetAttribute("GFEnemy", true)
	model:SetAttribute("EnemyId", def.id)
	model:SetAttribute("MobType", mobType)
	model:SetAttribute("Tier", def.tier)
	model:SetAttribute("Health", hp)
	model:SetAttribute("MaxHealth", hp)
	model:SetAttribute("Shield", 0)
	model:SetAttribute("MaxShield", 0)
	model:SetAttribute("Dead", false)
	model:SetAttribute("Scale", 1)
	model:SetAttribute("MobScale", scale)
	model:SetAttribute("ArmorFactor", def.armorFactor or 1)
	model:SetAttribute("DamageMultiplier", mods.damage)
	model:SetAttribute("CadenceRate", mods.cadence)
	model:SetAttribute("Difficulty", tostring(workspace:GetAttribute("GF_OperationDifficulty") or "Normal"))
	model:SetAttribute("SpawnSeed", math.random() * 997)
	model:SetAttribute("GFState", "Spawning")

	local count = 0
	for _ in pairs(mobs) do
		count += 1
	end
	local m = {
		model = model, root = root, def = def, mobType = mobType, spec = spec, size = size, scale = scale,
		pos = footPos, face = face, state = "spawning", seq = 0, errs = 0, gcount = 0,
		nextThink = os.clock() + 0.3, nextAttack = os.clock() + 2.5, alertUntil = 0, lastSeen = 0,
		turnRate = (mobType == "Behemoth") and 1.4 or ((mobType == "Crusher" or mobType == "Bulwark") and 2.2 or 4.5),
		flankSign = (count % 2 == 0) and 1 or -1, dmgMult = mods.damage, moveSpeed = 0, hp = hp,
	}
	mobs[model] = m

	local folder = workspace:FindFirstChild("ActiveActors")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "ActiveActors"
		folder.Parent = workspace
	end
	model.Parent = folder

	-- volumes stay un-queryable until the body is out of the ground
	for _, d in ipairs(model:GetChildren()) do
		if d:IsA("BasePart") and d.Name ~= "Root" then
			d.CanQuery = false
		end
	end
	local spawnFrames = spec.n.spawn
	startAction(m, {
		clip = "spawn",
		dur = clipDur(spawnFrames),
		lockMove = true,
		events = {
			{
				T(math.floor(spawnFrames * 0.6)),
				function(mm)
					for _, d in ipairs(mm.model:GetChildren()) do
						if d:IsA("BasePart") and d.Name ~= "Root" then
							d.CanQuery = true
						end
					end
				end,
			},
		},
		onEnd = function(mm)
			mm.state = "live"
			mm.model:SetAttribute("GFState", "Idle")
			play(mm, "idle", true)
		end,
	})

	model:GetAttributeChangedSignal("Dead"):Connect(function()
		if model:GetAttribute("Dead") == true then
			onDeath(m)
		end
	end)
	model:GetAttributeChangedSignal("Health"):Connect(function()
		local h = model:GetAttribute("Health")
		if type(h) ~= "number" then
			return
		end
		local now = os.clock()
		if h < m.hp then
			local lost = m.hp - h
			m.hurtAt = now
			m.alertUntil = now + 15
			local fl = FLINCH[def.tier] or FLINCH.Specialist
			if m.state == "live" and lost >= hp * fl.frac and now - (m.hitCd or 0) > fl.cd and (not m.action) then
				m.hitCd = now
				startAction(m, { clip = "hit", dur = clipDur(spec.n.hit), lockMove = true })
			end
		end
		m.hp = h
	end)

	if not started then
		started = true
		RunService.Heartbeat:Connect(function(dt)
			dt = math.min(dt, 0.1)
			local now = os.clock()
			refreshFilter()
			for model, m in pairs(mobs) do
				if not model.Parent then
					mobs[model] = nil
				elseif m.errs < 5 then
					local ok, err = pcall(stepMob, m, dt, now)
					if not ok then
						m.errs += 1
						warn("[Mob] step error: " .. tostring(err))
					end
				end
			end
			-- projectiles
			for i = #projectiles, 1, -1 do
				local pr = projectiles[i]
				pr.t += dt
				local a = math.min(pr.t / pr.flight, 1)
				local pos = pr.from:Lerp(pr.to, a) + Vector3.new(0, math.sin(a * math.pi) * pr.arc, 0)
				pr.part.CFrame = CFrame.new(pos)
				if a >= 1 then
					table.remove(projectiles, i)
					pr.part:Destroy()
					damageRadius(pr.m, pr.to, 7, pr.dmg, "SkarnAcidLob", false)
					local pd = marker(pr.to, 6, 6, Color3.fromRGB(80, 220, 40))
					table.insert(puddles, { part = pd, centre = pr.to, radius = 6, untilT = os.clock() + 6, m = pr.m, nextTick = 0 })
				end
			end
			for i = #puddles, 1, -1 do
				local pd = puddles[i]
				if now >= pd.untilT then
					table.remove(puddles, i)
				elseif now >= pd.nextTick then
					pd.nextTick = now + 0.5
					for _, p in ipairs(livePlayers()) do
						if (flat(p.hrp.Position - pd.centre)).Magnitude < pd.radius and p.hrp.Position.Y - pd.centre.Y < 4 then
							hurt(pd.m, p, 3, "SkarnAcidPuddle")
						end
					end
				end
			end
		end)
	end
	return model
end

function MobService.count(): number
	local n = 0
	for model, m in pairs(mobs) do
		if m.state ~= "dead" then
			n += 1
		end
	end
	return n
end

function MobService.clearAll()
	for model in pairs(mobs) do
		if model.Parent then
			model:Destroy()
		end
	end
	mobs = {}
	for _, pr in ipairs(projectiles) do
		pr.part:Destroy()
	end
	projectiles = {}
	puddles = {}
end

function MobService.debugMobs()
	return mobs
end

return MobService
