--!strict
-- PatrolService: the ambient pressure layer (HD2 patrol economy, adapted to GF — design case
-- study docs/ai-rework/07-helldivers-mass-combat-case-study.md, implementation runbook 08).
--
-- What this is: squads that EXIST in the world and walk across it, independent of player noise.
-- Garrisons sit; waves react; patrols hunt. They spawn far away on a timer, enter from the
-- direction of enemy positions (the fiction: they came from somewhere), walk long legs biased
-- across player ground, fight with normal perception when they make contact, and despawn when
-- they end up irrelevantly far so the world never accumulates.
--
-- What this is not: the wave economy. No telegraphs, no bearing announcements, no token cost —
-- the tension of a patrol is spotting it yourself before it spots you. (Waves remain the
-- reactive/announced pressure; this is the ambient one.)
--
-- HD2 calibration stolen wholesale until playtesting overrides it:
--   safety bubble 85 studs, spawn band 95-140, despawn 175+, post-objective interval x0.3,
--   heat full within 50 studs falling to zero at 150 (up to +50% spawn rate), player-count
--   interval multipliers 2p x0.83 / 3p x0.75 / 4p x0.66.
-- HD2 has NO line-of-sight spawn check and neither do we: the distance band IS the anti-pop-in
-- mechanism. Spawn blocking is a legitimate player win (HD2 accepts it; so do we).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Services = script.Parent
local EnemyService = require(Services.EnemyService)
local NPCSquads = require(Services.NPCSquads)
local EncounterDirector = require(Services.EncounterDirector)
local Difficulties = require(ReplicatedStorage.GF.Shared.Configs.Difficulties)

local PatrolService = {}

-- ---------------------------------------------------------------------------
-- tuning
-- ---------------------------------------------------------------------------
local BASE_INTERVAL = 150 -- seconds, Normal solo baseline (HD2 L4 is 240 but GF missions run 15min)
local INTERVAL_JITTER = 0.25 -- ± fraction applied per roll so the rhythm never reads metronomic
local POST_OBJECTIVE_MULT = 0.3 -- interval multiplier once the primary is complete (~3.3x rate)
local SAFETY_BUBBLE = 85 -- no spawn within this of ANY player, hard rule
local BAND_MIN = 95 -- spawn target band inner edge (from the anchor player)
local BAND_MAX = 140 -- spawn target band outer edge
local DESPAWN_RANGE = 175 -- beyond this from every player a patrol is irrelevant
local DESPAWN_GRACE = 8 -- seconds of sustained irrelevance before removal
local HEAT_FULL = 50 -- inside this range a heat source radiates at full strength
local HEAT_ZERO = 150 -- heat falls linearly to zero here
local HEAT_MAX_BOOST = 0.5 -- hottest ground spawns up to +50% faster
local WAYPOINT_FUZZ = 80 -- studs of fuzz around the cross-player waypoint target
local REISSUE_SCAN = 4 -- seconds between patrol bookkeeping passes
local SPAWN_ATTEMPTS = 6 -- position re-rolls before conceding the event (player win)
local OPERATION_TARGET_SCALE = 0.5 -- operations already have their own pressure; halve patrol targets

local PLAYER_COUNT_INTERVAL = { 1, 0.83, 0.75, 0.66 } -- index = clamped player count

-- ---------------------------------------------------------------------------
-- state
-- ---------------------------------------------------------------------------
local started = false
local nextSpawnAt = 0
local patrolSerial = 0
-- patrol records keyed by id: { members = {model=true}, spawnedAt, lastLegAt, farSince }
local patrols: { [number]: any } = {}
local lastSpawnResult = "none"

-- ---------------------------------------------------------------------------
-- helpers
-- ---------------------------------------------------------------------------
local function livingPlayers(): { Player }
	local out = {}
	for _, p in ipairs(Players:GetPlayers()) do
		local c = p.Character
		local hrp = c and c:FindFirstChild("HumanoidRootPart")
		local hum = c and c:FindFirstChildOfClass("Humanoid")
		if hrp and hum and hum.Health > 0 then
			table.insert(out, p)
		end
	end
	return out
end

local function playerCountInterval(n: number): number
	return PLAYER_COUNT_INTERVAL[math.clamp(n, 1, 4)]
end

-- the objective's pressure aura dies with its defenders (HD2's subtle genius detail: clearing a
-- base removes its spawn-pressure aura). any live hostile near the anchor keeps it contested —
-- reinforcements re-occupying the ground correctly re-ignite the heat. scanned live; the folder
-- is small and this runs once per interval roll.
local function objectiveContested(anchor: Vector3): boolean
	local folder = Workspace:FindFirstChild("ActiveActors")
	if not folder then
		return false
	end
	local contested = 0
	for _, model in ipairs(folder:GetChildren()) do
		if model:IsA("Model") and model:GetAttribute("Dead") ~= true then
			local pp = model.PrimaryPart or model:FindFirstChild("HumanoidRootPart")
			if pp then
				local d = (Vector3.new(pp.Position.X, 0, pp.Position.Z) - Vector3.new(anchor.X, 0, anchor.Z)).Magnitude
				if d <= 120 then
					contested += 1
					if contested >= 2 then
						return true
					end
				end
			end
		end
	end
	return false
end

-- Heat: the strongest overlapping source applies (HD2 non-stacking rule). Objective anchor
-- radiates until the primary completes OR its defenders are cleared; the extraction anchor
-- ALWAYS radiates.
local function heatAt(position: Vector3): number
	local best = 0
	local function contribute(anchor: any)
		if typeof(anchor) ~= "Vector3" then
			return
		end
		local d = (Vector3.new(position.X, 0, position.Z) - Vector3.new(anchor.X, 0, anchor.Z)).Magnitude
		local h = math.clamp(1 - (d - HEAT_FULL) / (HEAT_ZERO - HEAT_FULL), 0, 1)
		if h > best then
			best = h
		end
	end
	if Workspace:GetAttribute("GF_ObjectiveComplete") ~= true then
		local objAnchor = Workspace:GetAttribute("GF_AnchorObjective")
		if typeof(objAnchor) == "Vector3" and objectiveContested(objAnchor) then
			contribute(objAnchor)
		end
	end
	contribute(Workspace:GetAttribute("GF_AnchorExtraction"))
	-- once extraction is called the live LZ is the hottest ground on the map: the enemy can see
	-- the beacon too. this is what makes the wait for the ship feel like a siege, not a pause.
	contribute(Workspace:GetAttribute("GF_ExtractionLZ"))
	return best
end

local function currentInterval(difficulty: string, players: number, samplePos: Vector3?): number
	local mods = Difficulties.modifiersFor(difficulty)
	-- dev tuning override: playtesting density is a dial, not a redeploy
	local base = tonumber(Workspace:GetAttribute("GF_PatrolIntervalOverride")) or BASE_INTERVAL
	local interval = base / math.max(0.05, mods.pressure or 1)
	interval *= playerCountInterval(players)
	if Workspace:GetAttribute("GF_ObjectiveComplete") == true then
		interval *= POST_OBJECTIVE_MULT
	end
	if samplePos then
		local heat = heatAt(samplePos)
		interval /= (1 + HEAT_MAX_BOOST * heat)
	end
	return interval * (1 + (math.random() * 2 - 1) * INTERVAL_JITTER)
end

local function patrolTarget(playerCount: number): number
	local target = math.max(1, math.min(4, playerCount))
	if Workspace:GetAttribute("GF_OperationMode") == true then
		target = math.max(1, math.floor(target * OPERATION_TARGET_SCALE + 0.5))
	end
	-- dev tuning override: force the concurrent-patrol ceiling directly when testing
	local override = tonumber(Workspace:GetAttribute("GF_PatrolTargetOverride"))
	if override then
		target = math.max(0, math.floor(override))
	end
	return target
end

local function livePatrolCount(): number
	local n = 0
	for id, rec in pairs(patrols) do
		local anyAlive = false
		for model in pairs(rec.members) do
			if model.Parent and model:GetAttribute("Dead") ~= true then
				anyAlive = true
				break
			end
		end
		if anyAlive then
			n += 1
		else
			patrols[id] = nil -- dissolved: everyone dead or destroyed
		end
	end
	return n
end

local function distanceToNearestPlayer(position: Vector3): number
	local best = math.huge
	for _, p in ipairs(livingPlayers()) do
		local hrp = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if hrp then
			local d = (Vector3.new(position.X, 0, position.Z) - Vector3.new(hrp.Position.X, 0, hrp.Position.Z)).Magnitude
			if d < best then
				best = d
			end
		end
	end
	return best
end

-- Spawn position: HD2 band rules. Anchor on a random living player (over time this distributes
-- pressure across separated groups the way HD2's per-group buckets do), walk out into the
-- 95-140 band oriented — when possible — along the direction of the objective stronghold, so
-- patrols read as coming FROM somewhere. Every candidate must clear the 85-stud bubble around
-- EVERY player. Six failures concedes the event: a team covering the whole arc earned the quiet.
local function findSpawnPosition(): (Vector3?, Player?)
	local candidates = livingPlayers()
	if #candidates == 0 then
		return nil, nil
	end
	local anchor = candidates[math.random(1, #candidates)]
	local anchorHrp = anchor.Character and anchor.Character:FindFirstChild("HumanoidRootPart")
	if not anchorHrp then
		return nil, nil
	end
	local anchorPos = anchorHrp.Position
	local objAnchor = Workspace:GetAttribute("GF_AnchorObjective")
	local hasObj = typeof(objAnchor) == "Vector3"

	for _ = 1, SPAWN_ATTEMPTS do
		local dir: Vector3
		if hasObj and math.random() < 0.65 then
			-- outpost-oriented: the patrol enters along the stronghold bearing ±35 degrees of jitter
			local toObj = Vector3.new(objAnchor.X - anchorPos.X, 0, objAnchor.Z - anchorPos.Z)
			if toObj.Magnitude > 1 then
				local base = math.atan2(toObj.X, toObj.Z)
				local jittered = base + (math.random() - 0.5) * math.rad(70)
				dir = Vector3.new(math.sin(jittered), 0, math.cos(jittered))
			else
				dir = Vector3.zero
			end
		else
			local ang = math.random() * math.pi * 2
			dir = Vector3.new(math.sin(ang), 0, math.cos(ang))
		end
		if dir.Magnitude > 0.1 then
			local dist = BAND_MIN + math.random() * (BAND_MAX - BAND_MIN)
			local candidate = anchorPos + dir * dist
			-- the bubble check is against EVERY player, not just the anchor
			if distanceToNearestPlayer(candidate) >= SAFETY_BUBBLE then
				-- terrain validity: there must be ground here, not void/water-column
				local params = RaycastParams.new()
				params.FilterType = Enum.RaycastFilterType.Exclude
				params.IgnoreWater = true
				local ignore: { Instance } = {}
				local actors = Workspace:FindFirstChild("ActiveActors")
				if actors then table.insert(ignore, actors) end
				local veg = Workspace:FindFirstChild("GFVegetation")
				if veg then table.insert(ignore, veg) end
				params.FilterDescendantsInstances = ignore
				local hit = Workspace:Raycast(candidate + Vector3.new(0, 120, 0), Vector3.new(0, -400, 0), params)
				if hit then
					return Vector3.new(candidate.X, hit.Position.Y, candidate.Z), anchor
				end
			end
		end
	end
	return nil, nil
end

-- Waypoint selection: patrol legs cross player ground, but honestly — the target is a player's
-- position with heavy fuzz, sampled when the leg is ISSUED. Players who keep moving invalidate
-- the patrol's information the way they invalidate HD2's. Squads with no living player reference
-- walk a long leg toward the mid-map anchors instead.
local function pickWaypoint(squadPos: Vector3): Vector3
	local candidates = livingPlayers()
	if #candidates > 0 and math.random() < 0.75 then
		local target = candidates[math.random(1, #candidates)]
		local hrp = target.Character and target.Character:FindFirstChild("HumanoidRootPart")
		if hrp then
			local fuzz = Vector3.new((math.random() - 0.5) * 2 * WAYPOINT_FUZZ, 0, (math.random() - 0.5) * 2 * WAYPOINT_FUZZ)
			return hrp.Position + fuzz
		end
	end
	-- fallback: drift toward the objective/extraction midground — patrols densify where the war is
	local objAnchor = Workspace:GetAttribute("GF_AnchorObjective")
	local extAnchor = Workspace:GetAttribute("GF_AnchorExtraction")
	local base = typeof(objAnchor) == "Vector3" and objAnchor or (typeof(extAnchor) == "Vector3" and extAnchor or squadPos)
	return base + Vector3.new((math.random() - 0.5) * 240, 0, (math.random() - 0.5) * 240)
end

local function issueLeg(rec: any, squadPos: Vector3)
	local waypoint = pickWaypoint(squadPos)
	for model in pairs(rec.members) do
		if model.Parent and model:GetAttribute("Dead") ~= true then
			NPCSquads.setMission(model, {
				kind = "patrol",
				objective = waypoint,
				origin = squadPos,
				reason = "ambient_patrol",
				phase = "patrol",
				arriveRadius = 12,
				state = "move",
				issuedAt = os.clock(),
			})
		end
	end
	rec.lastLegAt = os.clock()
	rec.waypoint = waypoint
end

-- ---------------------------------------------------------------------------
-- spawning
-- ---------------------------------------------------------------------------
local function spawnPatrol(difficulty: string)
	local position, anchor = findSpawnPosition()
	if not position then
		lastSpawnResult = "blocked_player_win"
		Workspace:SetAttribute("GF_PatrolSpawnBlock", "no_valid_position")
		return false
	end
	local pcount = math.max(1, #Players:GetPlayers())
	local members, cost = NPCSquads.composeWave({
		phase = "recon", -- fodder-heavy cheap compositions; patrols are texture, not bosses
		escalation = 0,
		difficulty = difficulty,
		maxCost = 4.5,
		maxMembers = 5,
		playerCount = pcount,
		seed = math.floor(os.clock() * 1000) + patrolSerial * 131,
	})
	if #members < 2 or cost <= 0 then
		lastSpawnResult = "composition_failed"
		return false
	end

	patrolSerial += 1
	local rec = { members = {}, spawnedAt = os.clock(), lastLegAt = 0, farSince = nil, waypoint = nil }
	local placed = 0
	for i, member in ipairs(members) do
		-- tight spawn cluster: a patrol enters as a squad, not a scatter
		local offset = Vector3.new((math.random() - 0.5) * 10, 0, (math.random() - 0.5) * 10)
		local model = EnemyService.spawn(member.id, position + offset + Vector3.new(0, 3, 0))
		if model then
			model:SetAttribute("GF_Patrol", true)
			model:SetAttribute("GF_PatrolId", patrolSerial)
			model:SetAttribute("GF_PatrolRole", member.role)
			rec.members[model] = true
			placed += 1
		end
	end
	if placed < 2 then
		-- not enough bodies materialized to be a patrol; sweep the stragglers
		for model in pairs(rec.members) do
			if model.Parent then
				model:Destroy()
			end
		end
		lastSpawnResult = "placement_failed"
		return false
	end
	patrols[patrolSerial] = rec
	issueLeg(rec, position)
	lastSpawnResult = "spawned_" .. placed
	Workspace:SetAttribute("GF_PatrolSpawnBlock", nil)
	Workspace:SetAttribute("GF_PatrolsSpawnedTotal", (tonumber(Workspace:GetAttribute("GF_PatrolsSpawnedTotal")) or 0) + 1)
	return true
end

-- ---------------------------------------------------------------------------
-- bookkeeping: waypoint re-issue + far despawn
-- ---------------------------------------------------------------------------
local function patrolCentroid(rec: any): Vector3?
	local sx, sz, n = 0, 0, 0
	local sy = 0
	for model in pairs(rec.members) do
		local pp = model.PrimaryPart or model:FindFirstChild("HumanoidRootPart")
		if model.Parent and pp and model:GetAttribute("Dead") ~= true then
			sx += pp.Position.X
			sy += pp.Position.Y
			sz += pp.Position.Z
			n += 1
		end
	end
	if n == 0 then
		return nil
	end
	return Vector3.new(sx / n, sy / n, sz / n)
end

local function patrolEngaged(rec: any): boolean
	local actors = EnemyService.debugActors and EnemyService.debugActors() or {}
	for model in pairs(rec.members) do
		local actor = actors[model]
		if actor and (actor.target or actor.lastSeenPos) then
			return true
		end
	end
	return false
end

local function bookkeepingPass(difficulty: string)
	local now = os.clock()
	for id, rec in pairs(patrols) do
		local centroid = patrolCentroid(rec)
		if not centroid then
			patrols[id] = nil
		else
			-- leg re-issue: the squad mission completed (arrived + searched) or was never set.
			-- sample a LIVING member — dead ones are released from the squad and always read nil.
			local needsLeg = false
			local sampleModel = nil
			for model in pairs(rec.members) do
				if model.Parent and model:GetAttribute("Dead") ~= true then
					sampleModel = model
					break
				end
			end
			if sampleModel then
				local mission = NPCSquads.mission(sampleModel)
				if not mission or mission.state == "complete" then
					needsLeg = true
				end
			end
			-- legs also stale out: a squad stuck on terrain for 3+ minutes gets re-tasked
			if needsLeg or now - rec.lastLegAt > 180 then
				issueLeg(rec, centroid)
			end

			-- despawn: far from everyone, unengaged, sustained. The world doesn't accumulate.
			local nearest = distanceToNearestPlayer(centroid)
			if nearest > DESPAWN_RANGE and not patrolEngaged(rec) then
				rec.farSince = rec.farSince or now
				if now - rec.farSince >= DESPAWN_GRACE then
					for model in pairs(rec.members) do
						if model.Parent then
							model:Destroy()
						end
					end
					patrols[id] = nil
					Workspace:SetAttribute("GF_PatrolsDespawned", (tonumber(Workspace:GetAttribute("GF_PatrolsDespawned")) or 0) + 1)
				end
			else
				rec.farSince = nil
			end
		end
	end
end

-- ---------------------------------------------------------------------------
-- main loop
-- ---------------------------------------------------------------------------
local function missionActive(): boolean
	-- GF_InMission is only true while a mission is live; in the lobby it is never set, so the
	-- world only ever hunts where a mission is actually happening.
	return Workspace:GetAttribute("GF_InMission") == true
end

function PatrolService.start()
	if started then
		return
	end
	started = true
	local missionSeenAt = 0 -- opening grace is measured from mission activation, not boot:
	-- terrain generation can outlast the boot-time grace, and the first minutes on the ground
	-- belong to the approach, not the hunt.
	task.spawn(function()
		while true do
			task.wait(REISSUE_SCAN)
			if not missionActive() then
				continue
			end
			local now0 = os.clock()
			if missionSeenAt == 0 then
				missionSeenAt = now0
				nextSpawnAt = math.max(nextSpawnAt, now0 + 45)
			end
			local mission = nil
			pcall(function()
				mission = require(Services.State).getMission()
			end)
			local difficulty = (mission and mission.difficulty) or tostring(Workspace:GetAttribute("GF_OperationDifficulty") or "Normal")
			local pcount = math.max(1, #livingPlayers())

			bookkeepingPass(difficulty)

			local now = os.clock()
			if now >= nextSpawnAt then
				local live = livePatrolCount()
				local target = patrolTarget(pcount)
				local cap = EncounterDirector.activeCap and EncounterDirector.activeCap(difficulty) or 16
				local population = EnemyService.count()
				-- population headroom: patrols never starve the wave economy of its seats
				if live < target and population + 5 <= cap then
					spawnPatrol(difficulty)
				elseif live < target then
					lastSpawnResult = "population_cap"
				end
				-- the next interval samples heat at the centroid of the live player group: standing
				-- near objectives/extraction is what makes the world press in on you
				local samplePos: Vector3? = nil
				local lp = livingPlayers()
				if #lp > 0 then
					local hrp = lp[1].Character and lp[1].Character:FindFirstChild("HumanoidRootPart")
					samplePos = hrp and hrp.Position or nil
				end
				nextSpawnAt = now + currentInterval(difficulty, pcount, samplePos)
			end
			-- telemetry refreshes every scan, not just on spawn checks: written only inside the
			-- spawn branch, the attributes read stale for the length of an entire interval.
			Workspace:SetAttribute("GF_PatrolLive", livePatrolCount())
			Workspace:SetAttribute("GF_PatrolTarget", patrolTarget(pcount))
			Workspace:SetAttribute("GF_PatrolLastResult", lastSpawnResult)
		end
	end)
end

-- dev/verification hook: force one spawn attempt immediately, bypassing the timer. Population
-- caps and position validation still apply — this tests the real pipeline, not a rigged one.
function PatrolService.debugSpawn(difficultyOverride: string?): string
	local difficulty = difficultyOverride or tostring(Workspace:GetAttribute("GF_OperationDifficulty") or "Normal")
	local ok = spawnPatrol(difficulty)
	return lastSpawnResult .. (ok and "" or " (no spawn)")
end

return PatrolService
