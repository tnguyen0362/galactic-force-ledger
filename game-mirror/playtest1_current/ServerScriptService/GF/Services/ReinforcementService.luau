--!strict
-- ReinforcementService: the flare-and-gunship reinforcement event (owner design 2026-12-01).
--
-- The loop, as directed:
--   1. SIGNAL — a pressured squad's officer channels a flare for ~2s. Visible, and the whole
--      event dies with him: kill or stagger the signaler mid-channel and nothing ever comes.
--   2. WARNING — the flare climbs bright and slow enough to read across the map; North Star
--      Command calls the bearing and rough arrival ("gunship inbound, northeast — fifteen seconds").
--   3. RESPONSE — a hostile gunship comes in level and fast on a military approach vector,
--      decelerates to a hover over the flare, and fast-drops a rifle-heavy squad in the open.
--   4. RESOLUTION — usually it lifts out and is gone. Sometimes (~20%) it climbs to strafing
--      altitude and makes a firing pass over the drop zone first.
--
-- Bounding (the fodder doctrine: heavy but never infinite tide): one channel at a time,
-- a global cooldown between events, a per-mission event cap, and the drop shrinks or cancels
-- outright when the server population is already saturated.
--
-- Integration surface is deliberately thin: EnemyService freezes channeling units via the
-- GF_SignalUntil attribute (same pattern as EMPStunUntil) and calls considerSignal() for
-- squad commanders on a throttle. Everything else lives here.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local ReinforcementService = {}

-- ---------------------------------------------------------------------------
-- tuning
-- ---------------------------------------------------------------------------
local CHANNEL_TIME = 2.0 -- seconds the officer must survive/complete the signal
local WARNING_LEAD = 15.0 -- seconds between flare launch and gunship arrival (owner: "like 15")
local COOLDOWN = 210.0 -- global map cooldown between reinforcement events
local MAX_EVENTS_PER_MISSION = 3
local CONSIDER_THROTTLE = 2.5 -- seconds between per-officer signal evaluations
local MIN_SQUAD_LOSSES = 2 -- squad must have taken this many recent casualties to scream for help

local SHIP_SPAWN_DIST = 700 -- studs out the gunship materializes (beyond perception)
local SHIP_ALT = 240 -- cruise altitude offset above the flare
local SHIP_SPEED = 135 -- level approach speed, studs/s
local HOVER_ALT = 32 -- drop hover height above the flare point
local HOVER_DROP_TIME = 3.6 -- seconds on station while the squad fast-drops
local DROP_SIZE = 8 -- rifle-heavy squad body
local POPULATION_SOFT_CAP = 26 -- at/above this many live hostiles the drop is skipped entirely
local STRAFE_CHANCE = 0.2 -- rare gunship strafing pass (owner: shooting can be rare)
local STRAFE_ALT = 58
local STRAFE_DAMAGE = 14
local STRAFE_RADIUS = 9
local DEPART_DIST = 850

-- post-objective surge (HD2 case study 2026-12-01): once the primary is done the enemy commits —
-- the global cooldown between reinforcement events halves for the rest of the mission.
local function cooldownSeconds(): number
	if Workspace:GetAttribute("GF_ObjectiveComplete") == true then
		return COOLDOWN * 0.5
	end
	return COOLDOWN
end

-- ---------------------------------------------------------------------------
-- state
-- ---------------------------------------------------------------------------
local cooldownUntil = 0
local eventsFired = 0
local channeling: Model? = nil -- the single officer currently channeling, if any
local eventActive = false -- a committed event (flare launched → ship resolved)
local shipModel: Model? = nil
local lastSignalResult = "none"

-- lazy service references (circular require safety: EnemyService hooks us from its brain tick)
local enemyServiceCache: any = nil
local function enemyService(): any
	if enemyServiceCache == nil then
		local ok, mod = pcall(require, script.Parent:FindFirstChild("EnemyService"))
		enemyServiceCache = if ok then mod else false
	end
	if enemyServiceCache == false then
		return nil
	end
	return enemyServiceCache
end

-- ---------------------------------------------------------------------------
-- small helpers
-- ---------------------------------------------------------------------------
local function missionEvent(text: string, kind: string?)
	local gf = ReplicatedStorage:FindFirstChild("GF")
	local remotes = gf and gf:FindFirstChild("Remotes")
	local ev = remotes and remotes:FindFirstChild("MissionEvent")
	if ev and ev:IsA("RemoteEvent") then
		ev:FireAllClients({ text = text, kind = kind or "info" })
	end
end

local DIRS = {
	"north", "northeast", "east", "southeast",
	"south", "southwest", "west", "northwest",
}

local function compassBearing(fromPos: Vector3, toPos: Vector3): string
	-- compass direction of the target relative to the observer, matching the HUD compass:
	-- north is -Z, east is +X in world space.
	local d = toPos - fromPos
	local angle = math.atan2(d.X, -d.Z) -- 0 = north, positive clockwise
	local octant = math.floor((angle + math.pi / 8) / (math.pi / 4)) % 8 + 1
	return DIRS[octant]
end

local function playerCentroid(): Vector3?
	local sum = Vector3.zero
	local count = 0
	for _, player in ipairs(Players:GetPlayers()) do
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		if root and player:GetAttribute("GF_Aboard") ~= true then
			sum += (root :: BasePart).Position
			count += 1
		end
	end
	if count == 0 then
		return nil
	end
	return sum / count
end

local function liveHostileCount(): number
	-- actors parent to ActiveActors, not Hostiles — verified live 2026-12-01 (the wrong folder
	-- name here meant the population cap silently never engaged).
	local hostiles = Workspace:FindFirstChild("ActiveActors") or Workspace:FindFirstChild("Hostiles")
	if not hostiles then
		return 0
	end
	local count = 0
	for _, model in ipairs(hostiles:GetChildren()) do
		if model:IsA("Model") and not model:GetAttribute("Dead") then
			count += 1
		end
	end
	return count
end

local function groundAt(position: Vector3): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore: { Instance } = {}
	if shipModel then
		table.insert(ignore, shipModel)
	end
	local hostiles = Workspace:FindFirstChild("ActiveActors") or Workspace:FindFirstChild("Hostiles")
	if hostiles then
		table.insert(ignore, hostiles)
	end
	params.FilterDescendantsInstances = ignore
	local result = Workspace:Raycast(position + Vector3.new(0, 40, 0), Vector3.new(0, -400, 0), params)
	if result then
		return result.Position.Y
	end
	return position.Y - 3
end

-- ---------------------------------------------------------------------------
-- flare visuals
-- ---------------------------------------------------------------------------
local function spawnChannelOrb(officer: Model): BasePart?
	local root = officer.PrimaryPart
	if not root then
		return nil
	end
	local orb = Instance.new("Part")
	orb.Name = "SignalChannelOrb"
	orb.Shape = Enum.PartType.Ball
	orb.Size = Vector3.new(1.2, 1.2, 1.2)
	orb.Material = Enum.Material.Neon
	orb.Color = Color3.fromRGB(255, 64, 40)
	orb.Anchored = true
	orb.CanCollide = false
	orb.CanQuery = false
	orb.CanTouch = false
	orb.CFrame = root.CFrame * CFrame.new(0, 4.5, 0)
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 70, 40)
	light.Range = 18
	light.Brightness = 2.5
	light.Parent = orb
	orb.Parent = Workspace
	return orb
end

local function launchFlare(position: Vector3)
	-- the visible-from-anywhere sky flare: bright, climbing, burning for several seconds.
	local flare = Instance.new("Part")
	flare.Name = "SignalFlare"
	flare.Shape = Enum.PartType.Ball
	flare.Size = Vector3.new(2.2, 2.2, 2.2)
	flare.Material = Enum.Material.Neon
	flare.Color = Color3.fromRGB(255, 48, 28)
	flare.Anchored = true
	flare.CanCollide = false
	flare.CanQuery = false
	flare.CanTouch = false
	flare.Position = position
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 60, 35)
	light.Range = 90
	light.Brightness = 5
	light.Parent = flare
	local smoke = Instance.new("ParticleEmitter")
	smoke.Color = ColorSequence.new(Color3.fromRGB(255, 90, 60))
	smoke.Size = NumberSequence.new(2.5)
	smoke.Lifetime = NumberRange.new(1.2, 2.2)
	smoke.Rate = 60
	smoke.Speed = NumberRange.new(1, 3)
	smoke.Parent = flare
	flare.Parent = Workspace
	task.spawn(function()
		local t = 0
		local startY = position.Y
		while t < 7 and flare.Parent do
			local dt = task.wait(0.05)
			t += dt
			-- fast initial climb that eases into a slow hang, like a real flare burning out
			local rise = if t < 1.6 then 34 else 4
			flare.Position = Vector3.new(position.X, math.min(flare.Position.Y + rise * dt, startY + 110), position.Z)
			if t > 4 then
				light.Brightness = math.max(0, 5 - (t - 4) * 1.8)
				flare.Transparency = math.min(1, (t - 4) / 3)
			end
		end
		if flare.Parent then
			flare:Destroy()
		end
	end)
end

-- ---------------------------------------------------------------------------
-- the gunship
-- ---------------------------------------------------------------------------
local function hostileRecolor(ship: Model)
	-- the extraction hull is friendly; the same airframe in Ascendancy hands reads dark and mean.
	for _, descendant in ipairs(ship:GetDescendants()) do
		if descendant:IsA("BasePart") then
			local c = descendant.Color
			local lum = 0.3 * c.R + 0.55 * c.G + 0.15 * c.B
			if lum > 0.55 and descendant.Material == Enum.Material.Neon then
				-- bright/glow accents become the hostile red
				descendant.Color = Color3.fromRGB(255, 46, 30)
			else
				-- hull plates desaturate toward charcoal
				descendant.Color = Color3.fromRGB(
					math.floor(42 + lum * 40),
					math.floor(44 + lum * 38),
					math.floor(52 + lum * 36)
				)
				if descendant.Material == Enum.Material.SmoothPlastic or descendant.Material == Enum.Material.Plastic then
					descendant.Material = Enum.Material.Metal
				end
			end
		end
	end
end

local function buildGunship(): Model?
	local ssGF = game:GetService("ServerStorage"):FindFirstChild("GF")
	local ssArt = ssGF and ssGF:FindFirstChild("Art")
	local template = ssArt and ssArt:FindFirstChild("GF_Dropship")
	local model = Instance.new("Model")
	model.Name = "ReinforcementGunship"
	local hull: Instance? = nil
	if template then
		hull = template:Clone()
	end
	if not hull then
		-- fallback hull: simple angular gunship silhouette so the event never silently vanishes
		local body = Instance.new("Part")
		body.Name = "Body"
		body.Size = Vector3.new(16, 6, 26)
		body.Color = Color3.fromRGB(48, 50, 58)
		body.Material = Enum.Material.Metal
		body.Anchored = true
		body.CanCollide = false
		body.Parent = model
		hull = model
	else
		hull.Name = "Hull"
		hull.Parent = model
	end
	for _, descendant in ipairs(hull:GetDescendants()) do
		if descendant:IsA("BasePart") then
			descendant.Anchored = true
			descendant.CanCollide = false
			descendant.CanQuery = false
			descendant.CanTouch = false
		end
	end
	if hull:IsA("Model") then
		hostileRecolor(hull)
	end
	model.PrimaryPart = hull:IsA("Model") and (hull:FindFirstChildWhichIsA("BasePart")) or hull :: BasePart
	model.Parent = Workspace
	return model
end

-- fast-drop: spawn the squad at the ship's belly and walk them down to the dirt in the open.
-- Units are frozen by GF_SignalUntil during descent — exposed, inert targets until their boots
-- hit ground, exactly the counterplay window.
local function dropSquad(shipPos: Vector3, flarePos: Vector3)
	local es = enemyService()
	if not es then
		return
	end
	local roster = {}
	for i = 1, DROP_SIZE do
		table.insert(roster, "Rifleman")
	end
	table.insert(roster, "Officer") -- the mass arrives with its own leader, per the fodder doctrine
	local groundY = groundAt(flarePos)
	for index, enemyId in ipairs(roster) do
		local angle = (index / #roster) * math.pi * 2
		local dropXZ = flarePos + Vector3.new(math.cos(angle) * 7, 0, math.sin(angle) * 7)
		local spawnPos = Vector3.new(dropXZ.X, shipPos.Y - 6, dropXZ.Z)
		local model = es.spawn(enemyId, spawnPos)
		if model then
			local descentTime = 1.9 + math.random() * 0.5
			model:SetAttribute("GF_SignalUntil", os.clock() + descentTime + 0.35)
			task.spawn(function()
				local root = model.PrimaryPart
				local landed = false
				local t = 0
				while t < descentTime and model.Parent and root and not model:GetAttribute("Dead") do
					local dt = task.wait(0.05)
					t += dt
					local frac = math.min(1, t / descentTime)
					local y = shipPos.Y - 6 + (groundY + 2.5 - (shipPos.Y - 6)) * frac * frac -- accelerating drop
					root.CFrame = CFrame.new(dropXZ.X, math.max(y, groundY + 2.5), dropXZ.Z)
					if frac >= 1 then
						landed = true
					end
				end
				if model.Parent and not model:GetAttribute("Dead") then
					model:SetAttribute("GF_SignalUntil", nil)
					if not landed then
						local rootNow = model.PrimaryPart
						if rootNow then
							rootNow.CFrame = CFrame.new(dropXZ.X, groundY + 2.5, dropXZ.Z)
						end
					end
				end
			end)
		end
	end
end

local function strafePass(ship: Model, flarePos: Vector3)
	-- one noisy firing pass over the drop zone: visible tracers, dodgeable splash. Rare by design.
	local centroid = playerCentroid() or flarePos
	local direction = (centroid - flarePos)
	if direction.Magnitude < 5 then
		direction = Vector3.new(1, 0, 0)
	end
	direction = direction.Unit
	local passStart = flarePos - direction * 120 + Vector3.new(0, STRAFE_ALT, 0)
	local passEnd = flarePos + direction * 120 + Vector3.new(0, STRAFE_ALT, 0)
	task.spawn(function()
		local steps = 50
		for i = 1, steps do
			if not ship.Parent then
				return
			end
			local frac = i / steps
			local pos = passStart:Lerp(passEnd, frac)
			ship:PivotTo(CFrame.lookAt(pos, pos + direction))
			-- fire in bursts through the middle of the pass
			if i % 4 == 0 and frac > 0.2 and frac < 0.8 then
				local targetPlayer = nil
				local bestDist = 140
				for _, player in ipairs(Players:GetPlayers()) do
					local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
					if root then
						local d = ((root :: BasePart).Position - pos).Magnitude
						if d < bestDist then
							bestDist = d
							targetPlayer = player
						end
					end
				end
				if targetPlayer then
					local root = targetPlayer.Character and targetPlayer.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
					if root then
						local impact = root.Position + Vector3.new(math.random(-6, 6), 0, math.random(-6, 6))
						impact = Vector3.new(impact.X, groundAt(impact), impact.Z)
						-- tracer
						local tracer = Instance.new("Part")
						tracer.Name = "GunshipTracer"
						tracer.Anchored = true
						tracer.CanCollide = false
						tracer.CanQuery = false
						tracer.Material = Enum.Material.Neon
						tracer.Color = Color3.fromRGB(255, 60, 34)
						local len = (pos - impact).Magnitude
						tracer.Size = Vector3.new(0.5, 0.5, len)
						tracer.CFrame = CFrame.lookAt(pos, impact) * CFrame.new(0, 0, -len / 2)
						tracer.Transparency = 0.25
						tracer.Parent = Workspace
						task.delay(0.22, function()
							if tracer.Parent then
								tracer:Destroy()
							end
							-- splash on impact: forgiving, telegraphed by the tracer itself
							for _, player in ipairs(Players:GetPlayers()) do
								local proot = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
								local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
								if proot and hum and hum.Health > 0 then
									local d = ((proot :: BasePart).Position - impact).Magnitude
									if d <= STRAFE_RADIUS then
										hum:TakeDamage(STRAFE_DAMAGE * (1 - d / (STRAFE_RADIUS * 1.6)))
									end
								end
							end
							local flash = Instance.new("Part")
							flash.Shape = Enum.PartType.Ball
							flash.Size = Vector3.new(STRAFE_RADIUS, STRAFE_RADIUS, STRAFE_RADIUS)
							flash.Material = Enum.Material.Neon
							flash.Color = Color3.fromRGB(255, 120, 50)
							flash.Transparency = 0.45
							flash.Anchored = true
							flash.CanCollide = false
							flash.CanQuery = false
							flash.Position = impact
							flash.Parent = Workspace
							task.delay(0.3, function()
								if flash.Parent then
									flash:Destroy()
								end
							end)
						end)
					end
				end
			end
			task.wait(0.05)
		end
	end)
end

local function flyShip(flarePos: Vector3)
	local ship = buildGunship()
	if not ship or not ship.PrimaryPart then
		if ship then
			ship:Destroy()
		end
		eventActive = false
		Workspace:SetAttribute("GF_ReinfState", "no_ship")
		return
	end
	shipModel = ship
	Workspace:SetAttribute("GF_ReinfState", "inbound")
	-- approach vector: spawn far in a random bearing, level cruise in, decelerate to the hover.
	local bearing = math.random() * math.pi * 2
	local hoverPos = flarePos + Vector3.new(0, HOVER_ALT, 0)
	local startPos = flarePos + Vector3.new(math.cos(bearing) * SHIP_SPAWN_DIST, SHIP_ALT, math.sin(bearing) * SHIP_SPAWN_DIST)
	ship:PivotTo(CFrame.lookAt(startPos, hoverPos))
	task.spawn(function()
		-- leg 1: fast level approach with terminal deceleration
		local totalDist = (hoverPos - startPos).Magnitude
		local travelled = 0
		while travelled < totalDist and ship.Parent do
			local dt = task.wait(0.05)
			local remaining = totalDist - travelled
			-- decelerate inside the last 200 studs: military flare-out, not a teleport-stop
			local speed = math.max(26, SHIP_SPEED * math.min(1, remaining / 200))
			travelled += speed * dt
			local frac = math.min(1, travelled / totalDist)
			local pos = startPos:Lerp(hoverPos, frac)
			ship:PivotTo(CFrame.lookAt(pos, pos + (hoverPos - startPos).Unit))
		end
		if not ship.Parent then
			return
		end
		-- leg 2: hover and drop
		Workspace:SetAttribute("GF_ReinfState", "dropping")
		ship:PivotTo(CFrame.new(hoverPos))
		if liveHostileCount() < POPULATION_SOFT_CAP then
			dropSquad(hoverPos, flarePos)
		else
			Workspace:SetAttribute("GF_ReinfState", "drop_skipped_popcap")
		end
		task.wait(HOVER_DROP_TIME)
		if not ship.Parent then
			return
		end
		-- leg 3: depart — or the rare strafe first
		if math.random() < STRAFE_CHANCE then
			Workspace:SetAttribute("GF_ReinfState", "strafing")
			strafePass(ship, flarePos)
			task.wait(3.2) -- the pass duration before the climb-out
		end
		if not ship.Parent then
			return
		end
		Workspace:SetAttribute("GF_ReinfState", "departing")
		local departDir = (hoverPos - startPos).Unit
		local departStart = ship:GetPivot().Position
		local t = 0
		while t < 6 and ship.Parent do
			local dt = task.wait(0.05)
			t += dt
			local accel = 30 + t * 38
			local pos = ship:GetPivot().Position + departDir * accel * dt + Vector3.new(0, 26 * dt, 0)
			ship:PivotTo(CFrame.lookAt(pos, pos + departDir))
			if (pos - departStart).Magnitude > DEPART_DIST then
				break
			end
		end
		if ship.Parent then
			ship:Destroy()
		end
		shipModel = nil
		eventActive = false
		Workspace:SetAttribute("GF_ReinfState", "resolved")
	end)
end

-- ---------------------------------------------------------------------------
-- channel lifecycle
-- ---------------------------------------------------------------------------
local function completeChannel(officer: Model, flarePos: Vector3)
	channeling = nil
	eventActive = true
	eventsFired += 1
	cooldownUntil = os.clock() + cooldownSeconds()
	launchFlare(flarePos)
	Workspace:SetAttribute("GF_ReinfState", "flare_up")
	Workspace:SetAttribute("GF_ReinfCount", eventsFired)
	-- North Star Command calls it: bearing relative to the player centroid, arrival estimate.
	local centroid = playerCentroid()
	local bearing = centroid and compassBearing(centroid, flarePos) or "unknown bearing"
	missionEvent(
		string.format("NORTH STAR COMMAND: Ascendancy flare sighted %s — gunship inbound, %d seconds.", bearing, math.floor(WARNING_LEAD)),
		"warning"
	)
	lastSignalResult = "flare_launched"
	task.delay(WARNING_LEAD, function()
		-- abort silently if the mission folded while the ship was inbound
		if Workspace:GetAttribute("GF_InMission") == false then
			eventActive = false
			Workspace:SetAttribute("GF_ReinfState", "aborted_mission_end")
			return
		end
		missionEvent("NORTH STAR COMMAND: gunship on station — hostiles dropping.", "warning")
		flyShip(flarePos)
	end)
end

local function beginChannel(officer: Model)
	if channeling then
		return false
	end
	local root = officer.PrimaryPart
	if not root then
		return false
	end
	channeling = officer
	local channelEnd = os.clock() + CHANNEL_TIME
	officer:SetAttribute("GF_SignalUntil", channelEnd)
	local orb = spawnChannelOrb(officer)
	Workspace:SetAttribute("GF_ReinfState", "channeling")
	lastSignalResult = "channeling"
	task.spawn(function()
		while os.clock() < channelEnd do
			task.wait(0.1)
			-- interrupt conditions: the signaler died or got staggered — the whole event dies with him
			if not officer.Parent or officer:GetAttribute("Dead") then
				if orb and orb.Parent then
					orb:Destroy()
				end
				if channeling == officer then
					channeling = nil
				end
				Workspace:SetAttribute("GF_ReinfState", "interrupted_kill")
				lastSignalResult = "interrupted_kill"
				return
			end
			local es = enemyService()
			if es and es.isStunned and es.isStunned(officer) then
				if orb and orb.Parent then
					orb:Destroy()
				end
				if channeling == officer then
					channeling = nil
				end
				officer:SetAttribute("GF_SignalUntil", nil)
				Workspace:SetAttribute("GF_ReinfState", "interrupted_stagger")
				lastSignalResult = "interrupted_stagger"
				return
			end
			-- the orb tracks the channeling officer
			if orb and orb.Parent and officer.PrimaryPart then
				local pulse = 1 + math.sin(os.clock() * 14) * 0.25
				orb.CFrame = officer.PrimaryPart.CFrame * CFrame.new(0, 4.5 + pulse * 0.4, 0)
				orb.Size = Vector3.new(1.2, 1.2, 1.2) * pulse
			end
		end
		if orb and orb.Parent then
			orb:Destroy()
		end
		officer:SetAttribute("GF_SignalUntil", nil)
		if channeling == officer and officer.Parent then
			completeChannel(officer, (officer.PrimaryPart :: BasePart).Position)
		end
	end)
	return true
end

-- ---------------------------------------------------------------------------
-- the decision: self-scanning loop (redesign after live verification 2026-12-01).
-- The original integration hooked EnemyService.tickActor per-commander — and never fired in
-- practice (lastSignalResult pinned at "none" despite the hook confirmed in running code,
-- brains ticking clean, commander assignment verified). Root cause never isolated; the
-- integration itself was the fragility. The service now owns its scan end-to-end: squad
-- blackboards are the single source of truth for pressure (recentLosses) and contact
-- (reportedTargets freshness), both directly inspectable, and no per-actor hook can silently
-- starve the trigger again. EnemyService keeps only the GF_SignalUntil freeze leaf-check.
-- ---------------------------------------------------------------------------
local npcSquadsCache: any = nil
local function npcSquads(): any
	if npcSquadsCache == nil then
		local ok, mod = pcall(require, script.Parent:FindFirstChild("NPCSquads"))
		npcSquadsCache = if ok then mod else false
	end
	if npcSquadsCache == false then
		return nil
	end
	return npcSquadsCache
end

local function scanForSignals()
	local now = os.clock()
	if now < cooldownUntil then
		lastSignalResult = "cooldown"
		return
	end
	if eventsFired >= MAX_EVENTS_PER_MISSION then
		lastSignalResult = "mission_cap"
		return
	end
	if channeling or eventActive then
		lastSignalResult = "busy"
		return
	end
	if Workspace:GetAttribute("GF_InMission") == false then
		lastSignalResult = "not_in_mission"
		return
	end
	local squads = npcSquads()
	if not squads then
		lastSignalResult = "no_squads_module"
		return
	end
	if liveHostileCount() >= POPULATION_SOFT_CAP then
		lastSignalResult = "popcap"
		return
	end
	local aa = Workspace:FindFirstChild("ActiveActors") or Workspace:FindFirstChild("Hostiles")
	if not aa then
		return
	end
	local scanned = 0
	for _, model in ipairs(aa:GetChildren()) do
		if model:IsA("Model") and not model:GetAttribute("Dead") then
			local sq = squads.squadOf(model)
			if sq and sq.commander == model then
				scanned += 1
				-- pressure: the squad has bled recent casualties AND has live contact.
				-- No contact, no panic — the flare is a desperation move, never an opener.
				if (sq.recentLosses or 0) >= MIN_SQUAD_LOSSES then
					local hasContact = false
					for player, report in pairs(sq.reportedTargets) do
						if player.Character and (now - (report.observedAt or 0)) < 12 then
							hasContact = true
							break
						end
					end
					if hasContact then
						lastSignalResult = "signal_fired"
						beginChannel(model)
						return -- one channel at a time, always
					else
						lastSignalResult = "no_contact"
					end
				else
					lastSignalResult = "not_pressured"
				end
			end
		end
	end
	if scanned == 0 then
		lastSignalResult = "no_commanders"
	end
end

local scanStarted = false
function ReinforcementService.start()
	-- explicit start, matching the codebase service pattern (audit 2026-12-01: the module-scope
	-- task.spawn scan never executed a single pass when spawned during the boot require chain —
	-- lastSignalResult pinned at "none". Loops in this codebase start from .start() calls after
	-- boot, so that is where this lives now).
	if scanStarted then
		return
	end
	scanStarted = true
	task.spawn(function()
		while true do
			task.wait(CONSIDER_THROTTLE)
			local ok, err = pcall(scanForSignals)
			if not ok then
				warn("[GF] reinforcement scan error: " .. tostring(err))
			end
			if lastSignalResult ~= "none" then
				Workspace:SetAttribute("GF_ReinfScanAlive", true)
			end
		end
	end)
end

-- kept as a public entry point for dev harnesses/tests; the organic path is the scan above.
function ReinforcementService.considerSignal(model: Model, actor: any)
	local now = os.clock()
	if now < cooldownUntil or eventsFired >= MAX_EVENTS_PER_MISSION or channeling or eventActive then
		return
	end
	if model:GetAttribute("Dead") then
		return
	end
	local squad = actor and actor.squad
	if not squad then
		return
	end
	if (squad.recentLosses or 0) < MIN_SQUAD_LOSSES then
		return
	end
	local hasContact = false
	for player, report in pairs(squad.reportedTargets) do
		if player.Character and (now - (report.observedAt or 0)) < 12 then
			hasContact = true
			break
		end
	end
	if not hasContact and (not actor or actor.target == nil) then
		return
	end
	if liveHostileCount() >= POPULATION_SOFT_CAP then
		return
	end
	beginChannel(model)
end

-- observability for probes/debugging
function ReinforcementService.status(): string
	return string.format(
		"events=%d cooldown=%.0fs channeling=%s active=%s last=%s state=%s",
		eventsFired,
		math.max(0, cooldownUntil - os.clock()),
		tostring(channeling ~= nil),
		tostring(eventActive),
		lastSignalResult,
		tostring(Workspace:GetAttribute("GF_ReinfState"))
	)
end

-- test/dev hook: force a flare event at a position (skips the channel, keeps everything after)
function ReinforcementService.debugFireAt(position: Vector3)
	if eventActive then
		return false
	end
	eventsFired += 1
	eventActive = true
	cooldownUntil = os.clock() + cooldownSeconds()
	launchFlare(position)
	Workspace:SetAttribute("GF_ReinfState", "flare_up")
	missionEvent("NORTH STAR COMMAND: Ascendancy flare sighted — gunship inbound, 15 seconds.", "warning")
	task.delay(WARNING_LEAD, function()
		missionEvent("NORTH STAR COMMAND: gunship on station — hostiles dropping.", "warning")
		flyShip(position)
	end)
	return true
end

-- per-mission reset (audit 2026-12-01): eventsFired is module state and nothing reset it —
-- after 3 events the system would have died for the server's whole lifetime. The cap is
-- per-mission by design, so the budget refreshes when the mission state drops.
Workspace:GetAttributeChangedSignal("GF_InMission"):Connect(function()
	if Workspace:GetAttribute("GF_InMission") ~= true then
		eventsFired = 0
		Workspace:SetAttribute("GF_ReinfCount", 0)
	end
end)

Workspace:SetAttribute("GF_ReinfState", "idle")
Workspace:SetAttribute("GF_ReinfCount", 0)

-- self-start on load. Main.luau's boot chain dies at line 37 in every session (pre-existing:
-- StationPods module is absent from the place, the require errors, and every line after it —
-- including all service .start() calls — never executes; "boot: services online" has never
-- printed). The require line itself runs before the death line, so a module that starts itself
-- is the only bootstrap that survives.
ReinforcementService.start()

return ReinforcementService
