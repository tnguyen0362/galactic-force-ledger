--!strict
-- NPCSquads: squad coordination for Ascendancy soldiers (spec sections 24/25).
-- Enemies fight as units, not independent agents competing for the same cover and target.
-- This module owns the squad blackboard: shared reports, cover reservations, role assignment,
-- coordination limits, morale-relevant loss tracking, and Commander influence.
--
-- Design constraints from the spec:
--   squads are LOCAL (3-6 ordinary units), formed by spatial proximity — not global armies
--   communication is explicit reports with timestamps, never instant perfect broadcast
--   role assignment is bounded greedy suitability, re-evaluated on meaningful events only
--   coordination LIMITS produce coherent pressure: not everyone flanks, not everyone advances
--   Commander influence falls off with distance and dies with the Commander

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local EncounterHierarchy = require(ReplicatedStorage.GF.Shared.Configs.EncounterHierarchy)

local NPCSquads = {}

local SQUAD_JOIN_RADIUS = 55 -- spawn-time clustering: members within this distance join one squad
local SQUAD_MAX_SIZE = 6
local RESERVATION_EXPIRY = 12 -- seconds; a stale reservation releases itself
local ROLE_REEVAL_COOLDOWN = 4 -- seconds between assignment passes for one squad
local COMMANDER_RADIUS = 60 -- R_command: leadership influence scale (studs)
local MAX_FLANKERS_PER_SQUAD = 1 -- spec: squad-level limits on simultaneous alternative approaches

export type SquadBlackboard = {
	id: number,
	centre: Vector3, -- last-known squad centre: founding position, updated as members move
	members: { [Model]: boolean },
	roles: { [Model]: string },
	reportedTargets: { [Player]: { position: Vector3, observedAt: number, confidence: number, observer: Model? } },
	reservedCover: { [Model]: Vector3 }, -- member -> reserved position
	recentLosses: number, -- count of squad members lost recently
	lossTimer: number, -- when the most recent loss occurred
	objective: string, -- "defend" | "assault" | "patrol" | freeform
	createdAt: number,
	lastRolePass: number,
	commander: Model?, -- the squad's Officer if any
	flankerActive: Model?, -- the member currently executing an alternative approach
	order: { [Model]: number }, -- stable join order (formation slots + bounding teams)
	orderCount: number,
	-- realism layer: explicit mission, casualty memory, and squad-local timing. These fields are
	-- data-only here; EnemyService interprets them so the blackboard remains lightweight.
	mission: any?,
	casualty: { position: Vector3, at: number, model: Model? }?,
	casualtyAnnounced: boolean?,
	phaseOffset: number,
	boundPeriod: number,
}

local squads: { [number]: SquadBlackboard } = {}
local membership: { [Model]: number } = {}
local nextId = 0

local function newSquad(position: Vector3): SquadBlackboard
	nextId += 1
	local sq: SquadBlackboard = {
		id = nextId,
		centre = position,
		members = {},
		roles = {},
		reportedTargets = {},
		reservedCover = {},
		recentLosses = 0,
		lossTimer = 0,
		objective = "defend",
		createdAt = os.clock(),
		lastRolePass = 0,
		commander = nil,
		flankerActive = nil,
		order = {},
		orderCount = 0,
		mission = nil,
		casualty = nil,
		casualtyAnnounced = false,
		phaseOffset = math.random() * 8,
		boundPeriod = 2.7 + math.random() * 1.2,
	}
	squads[nextId] = sq
	return sq
end

-- ---------------------------------------------------------------------------
-- membership: a spawning soldier joins the nearest squad with capacity, or founds one.
-- ---------------------------------------------------------------------------
function NPCSquads.assign(model: Model, position: Vector3, archetype: string): SquadBlackboard
	local best: SquadBlackboard? = nil
	local bestDist = SQUAD_JOIN_RADIUS
	for _, sq in pairs(squads) do
		local count = 0
		local cx, cz, n = 0, 0, 0
		for member in pairs(sq.members) do
			count += 1
			if member.PrimaryPart then
				cx += member.PrimaryPart.Position.X
				cz += member.PrimaryPart.Position.Z
				n += 1
			end
		end
		if count < SQUAD_MAX_SIZE then
			-- use live member positions when available; the stored centre otherwise — spawn-time
			-- races must not fragment a cluster into single-member squads
			local centre = n > 0 and Vector3.new(cx / n, 0, cz / n) or Vector3.new(sq.centre.X, 0, sq.centre.Z)
			local d = (Vector3.new(position.X, 0, position.Z) - centre).Magnitude
			if d < bestDist then
				bestDist = d
				best = sq
			end
		end
	end
	local sq = best or newSquad(position)
	sq.members[model] = true
	sq.orderCount += 1
	sq.order[model] = sq.orderCount
	sq.centre = position -- newest member position keeps the centre honest during formation
	membership[model] = sq.id
	if archetype == "Commander" and not sq.commander then
		sq.commander = model
	end
	return sq
end

function NPCSquads.squadOf(model: Model): SquadBlackboard?
	local id = membership[model]
	return id and squads[id] or nil
end

-- Squad mission blackboard entry. EncounterDirector/operations write intent here once; members
-- consume the same objective instead of inventing unrelated local goals at their spawn point.
function NPCSquads.setMission(model: Model, mission: any)
	local sq = NPCSquads.squadOf(model)
	if sq then
		sq.mission = mission
	end
end

function NPCSquads.mission(model: Model): any?
	local sq = NPCSquads.squadOf(model)
	return sq and sq.mission or nil
end

-- Casualty cue: the blackboard remembers where a member went down. EnemyService applies the
-- discovery delay/search behavior; this module only preserves the fact and one-announcement claim.
function NPCSquads.casualtyCue(model: Model): any?
	local sq = NPCSquads.squadOf(model)
	return sq and sq.casualty or nil
end

function NPCSquads.claimCasualtyAnnouncement(model: Model): boolean
	local sq = NPCSquads.squadOf(model)
	if not sq or sq.casualtyAnnounced then
		return false
	end
	sq.casualtyAnnounced = true
	return true
end

-- ---------------------------------------------------------------------------
-- loss tracking: death releases everything the member held and records the loss.
-- Commander elimination is readable battlefield information: the squad loses coordination
-- bonuses and the blackboard remembers the disruption window.
-- ---------------------------------------------------------------------------
function NPCSquads.release(model: Model)
	local id = membership[model]
	local casualtyPosition = model.PrimaryPart and model.PrimaryPart.Position or nil
	membership[model] = nil
	if not id then
		return
	end
	local sq = squads[id]
	if not sq then
		return
	end
	sq.members[model] = nil
	sq.roles[model] = nil
	sq.reservedCover[model] = nil
	if sq.flankerActive == model then
		sq.flankerActive = nil
	end
	if sq.commander == model then
		sq.commander = nil
		-- leadership disruption (spec section 25): the loss is recorded; affected units fight on
		-- with degraded coordination rather than collapsing or instantly replacing command.
		sq.lossTimer = os.clock()
	end
	sq.recentLosses += 1
	sq.lossTimer = os.clock()
	if casualtyPosition then
		sq.casualty = { position = casualtyPosition, at = os.clock(), model = model }
		sq.casualtyAnnounced = false
	end
	-- empty squads dissolve
	local any = false
	for _ in pairs(sq.members) do
		any = true
		break
	end
	if not any then
		squads[id] = nil
	end
end

-- ---------------------------------------------------------------------------
-- role assignment (spec section 24): bounded greedy suitability. Re-evaluated at most once
-- per few seconds or on meaningful events — never several times per second.
-- roles: anchor (holds position, heavy/rifleman), engager (default pressure), flanker
-- (vanguard-class alternative approach), precision (marksman overwatch), leader (commander).
-- ---------------------------------------------------------------------------
local ROLE_SUITABILITY = {
	anchor = { Heavy = 3, Rifleman = 2, Commander = 1, Marksman = 0.5, Vanguard = 0 },
	engager = { Rifleman = 2, Vanguard = 1.5, Heavy = 1.5, Commander = 1, Marksman = 0.5 },
	flanker = { Vanguard = 3, Rifleman = 1.5, Marksman = 0, Heavy = 0, Commander = 0 },
	precision = { Marksman = 3, Rifleman = 1, Officer = 0.5, Heavy = 0, Vanguard = 0 },
	leader = { Commander = 3, Heavy = 0.5, Rifleman = 0.5, Marksman = 0, Vanguard = 0 },
}

function NPCSquads.reevaluateRoles(sq: SquadBlackboard, archetypeOf: (Model) -> string)
	local now = os.clock()
	if now - sq.lastRolePass < ROLE_REEVAL_COOLDOWN then
		return
	end
	sq.lastRolePass = now
	-- count live members; tiny squads skip formal roles (everyone is an engager)
	local live = {}
	for member in pairs(sq.members) do
		if member.Parent and not member:GetAttribute("Dead") then
			live[#live + 1] = member
		end
	end
	if #live <= 2 then
		for _, m in ipairs(live) do
			sq.roles[m] = "engager"
		end
		return
	end
	-- greedy pass: assign specialist roles first where suitability is high
	local assigned: { [Model]: boolean } = {}
	local function assignBest(role: string, minSuit: number): Model?
		local bestM: Model? = nil
		local bestS = minSuit
		for _, m in ipairs(live) do
			if not assigned[m] then
				local suit = (ROLE_SUITABILITY[role] or {})[archetypeOf(m)] or 0
				if suit > bestS then
					bestS = suit
					bestM = m
				end
			end
		end
		if bestM then
			assigned[bestM] = true
			sq.roles[bestM] = role
		end
		return bestM
	end
	if sq.commander and sq.commander.Parent then
		assigned[sq.commander] = true
		sq.roles[sq.commander] = "leader"
	end
	assignBest("precision", 2)
	-- a squad of 4+ can spare an infantry flanker (fire team on the pinning element, one swings wide)
	assignBest("flanker", #live >= 4 and 1.4 or 2)
	assignBest("anchor", 1.5)
	-- everyone else: default pressure role
	for _, m in ipairs(live) do
		if not assigned[m] then
			sq.roles[m] = "engager"
		end
	end
end

-- ---------------------------------------------------------------------------
-- fire-team maneuver (public small-unit doctrine: traveling overwatch/bounding overwatch). Live
-- members form two contiguous elements rather than odd/even individuals, and each squad owns a
-- jittered clock. The old global epoch made every squad on the map swap on the same metronome.
-- ---------------------------------------------------------------------------

local function liveSorted(sq: SquadBlackboard): { Model }
	local t: { Model } = {}
	for m in pairs(sq.members) do
		if m.Parent and not m:GetAttribute("Dead") then
			t[#t + 1] = m
		end
	end
	table.sort(t, function(a, b)
		return (sq.order[a] or 0) < (sq.order[b] or 0)
	end)
	return t
end

function NPCSquads.liveCount(model: Model): number
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return 1
	end
	return #liveSorted(sq)
end

-- cohesive element assignment: first half is the support/base element, second half the maneuver
-- element. This is still lightweight, but unlike parity assignment it keeps teams contiguous and
-- readable instead of interleaving individuals through the squad.
function NPCSquads.fireTeam(model: Model): string?
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return nil
	end
	local live = liveSorted(sq)
	local idx = table.find(live, model)
	if not idx then
		return nil
	end
	return idx <= math.ceil(#live / 2) and "A" or "B"
end

-- "move" | "hold" | nil (no bounding for this member: squad too small)
function NPCSquads.boundingPhase(model: Model): string?
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return nil
	end
	local live = liveSorted(sq)
	if #live < 3 then
		return nil
	end
	local idx = table.find(live, model)
	if not idx then
		return nil
	end
	local split = math.ceil(#live / 2)
	local teamIndex = idx <= split and 0 or 1
	local epoch = math.floor((os.clock() + (sq.phaseOffset or 0)) / math.max(2.2, sq.boundPeriod or 3.2))
	return ((epoch % 2) == teamIndex) and "move" or "hold"
end

-- patrol wedge: leader (commander, else first live member) walks the loop; the rest keep a slot in
-- the leader's frame, echeloned back-left / back-right. Returns (leader, offset) with offset in the
-- leader's local frame (x = right, z = forward, negative = behind). Leader gets offset nil.
function NPCSquads.formationSlot(model: Model): (Model?, Vector3?)
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return nil, nil
	end
	local live = liveSorted(sq)
	if #live < 2 then
		return nil, nil
	end
	local leader = live[1]
	if sq.commander and sq.commander.Parent and not sq.commander:GetAttribute("Dead") then
		leader = sq.commander
	end
	if leader == model then
		return leader, nil
	end
	local k = 0
	for _, m in ipairs(live) do
		if m ~= leader then
			k += 1
			if m == model then
				break
			end
		end
	end
	local rank = math.ceil(k / 2)
	local side = (k % 2 == 1) and -1 or 1
	return leader, Vector3.new(side * rank * 4.6, 0, -rank * 4.2)
end


-- Evidence-driven movement posture. This is deliberately squad-level: patrol movement, spacing,
-- scan posture, and bounding decisions should read as one element rather than independent bots.
-- traveling           = contact unlikely, efficient territorial movement
-- travelingOverwatch  = contact possible, wider spacing and more scanning
-- boundingOverwatch   = contact expected/recent, one element moves while another holds security
function NPCSquads.movementPosture(model: Model): string
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return "traveling"
	end
	local now = os.clock()
	local directive = sq.currentDirective or "bound"
	if directive == "advance" or directive == "withdraw" then
		return "boundingOverwatch"
	end
	if sq.casualty and now - sq.casualty.at <= 45 then
		return "boundingOverwatch"
	end
	for _, report in pairs(sq.reportedTargets or {}) do
		if now - (report.observedAt or 0) <= 25 and (report.confidence or 0) >= 0.2 then
			return "travelingOverwatch"
		end
	end
	local mission = sq.mission
	if mission and mission.state ~= "complete" then
		return "travelingOverwatch"
	end
	return "traveling"
end

-- Investigator restraint: a noise/body stimulus is checked by one or two soldiers while the
-- rest of the squad holds security. Claims expire so death, distraction, or search exhaustion
-- allows a replacement investigator instead of permanently freezing the squad.
function NPCSquads.claimInvestigator(model: Model, stimulusKey: string, holdTime: number?, maxInvestigators: number?): boolean
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return true
	end
	sq.investigators = sq.investigators or {}
	local claims = sq.investigators[stimulusKey]
	if not claims then
		claims = {}
		sq.investigators[stimulusKey] = claims
	end
	local now = os.clock()
	local expiry = now + (holdTime or 8)
	local count = 0
	for member, untilAt in pairs(claims) do
		if not member.Parent or member:GetAttribute("Dead") or untilAt < now then
			claims[member] = nil
		else
			count += 1
		end
	end
	if claims[model] then
		claims[model] = expiry
		return true
	end
	if count >= (maxInvestigators or 2) then
		return false
	end
	claims[model] = expiry
	return true
end

function NPCSquads.roleOf(model: Model): string
	local sq = NPCSquads.squadOf(model)
	return (sq and sq.roles[model]) or "engager"
end

-- ---------------------------------------------------------------------------
-- coordination limits: alternative approaches are squad-limited — one flanker at a time.
-- ---------------------------------------------------------------------------
function NPCSquads.requestFlank(model: Model): boolean
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return true -- independent soldier: no squad constraint
	end
	if sq.flankerActive == nil or sq.flankerActive == model then
		sq.flankerActive = model
		return true
	end
	-- the active flanker may be dead or done; validate before denying
	if not sq.flankerActive.Parent or sq.flankerActive:GetAttribute("Dead") then
		sq.flankerActive = model
		return true
	end
	return false
end

function NPCSquads.endFlank(model: Model)
	local sq = NPCSquads.squadOf(model)
	if sq and sq.flankerActive == model then
		sq.flankerActive = nil
	end
end

-- ---------------------------------------------------------------------------
-- cover reservations (spec section 21): position claims with expiry. prevents two soldiers
-- stacking on one rock; releases happen on death (release()), timeout, or explicit release.
-- ---------------------------------------------------------------------------
function NPCSquads.claimCover(model: Model, position: Vector3): boolean
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return true
	end
	local now = os.clock()
	-- conflict check: another member holds a spot within 4 studs of the candidate
	for member, pos in pairs(sq.reservedCover) do
		if member ~= model and (pos - position).Magnitude < 4 then
			if member.Parent and not member:GetAttribute("Dead") then
				return false
			end
			sq.reservedCover[member] = nil -- corpse's claim is void
		end
	end
	sq.reservedCover[model] = position
	return true
end

function NPCSquads.coverConflict(model: Model, position: Vector3): boolean
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return false
	end
	for member, pos in pairs(sq.reservedCover) do
		if member ~= model and (pos - position).Magnitude < 4 and member.Parent and not member:GetAttribute("Dead") then
			return true
		end
	end
	return false
end

-- ---------------------------------------------------------------------------
-- shared reports (spec section 24): the blackboard carries observed positions with original
-- timestamps. members read these through their own perception (receiveReport) — the board is
-- a distribution mechanism, not a truth override.
-- ---------------------------------------------------------------------------
function NPCSquads.postReport(sq: SquadBlackboard, player: Player, position: Vector3, observedAt: number, confidence: number, observer: Model?)
	local existing = sq.reportedTargets[player]
	if existing and existing.observedAt >= observedAt then
		return -- staleness never overwrites freshness
	end
	sq.reportedTargets[player] = {
		position = position,
		observedAt = observedAt,
		confidence = confidence,
		observer = observer,
	}
end

function NPCSquads.freshestReport(sq: SquadBlackboard, player: Player)
	return sq.reportedTargets[player]
end

-- ---------------------------------------------------------------------------
-- commander influence (spec section 25): exp falloff with distance, presence-gated.
-- q_effective = clamp(q_base * (1 + k*influence)) — applied to coordination parameters,
-- never raw damage. Returns the influence coefficient 0..1.
-- ---------------------------------------------------------------------------
function NPCSquads.commanderInfluence(sq: SquadBlackboard?, position: Vector3): number
	if not sq or not sq.commander then
		return 0
	end
	local cmdr = sq.commander
	if not cmdr.Parent or cmdr:GetAttribute("Dead") or not cmdr.PrimaryPart then
		return 0
	end
	local d = (cmdr.PrimaryPart.Position - position).Magnitude
	return math.exp(-d / COMMANDER_RADIUS)
end

-- morale input helper: squad loss pressure decays over ~45s — squads steady themselves
function NPCSquads.lossPressure(sq: SquadBlackboard?): number
	if not sq or sq.recentLosses == 0 then
		return 0
	end
	local age = os.clock() - sq.lossTimer
	local decay = math.exp(-age / 45)
	return math.min(1, sq.recentLosses * 0.3) * decay
end

-- squad directive (tactics pass): one stateless decision per squad that every member reads.
--   "withdraw": the squad has taken losses (pressure above a threshold, higher when an Officer steadies
--               them) and falls back by fire teams: movers retreat toward home while the holders cover them.
--   "advance" : a living Officer (squad of 3+) orders a short surge every cycle: bounding is suspended and
--               the whole squad closes together. Visible as the replicated attribute GFOrder on every member.
--   "bound"   : default fire-team bounding.
local ORDER_CYCLE = 16 -- seconds between Officer surges
local ORDER_SURGE = 5 -- seconds a surge lasts
local ORDER_SIGNAL_LEAD = 0.7 -- readable order first, coordinated movement a beat later

function NPCSquads.directive(model: Model): string
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return "bound"
	end
	local live = liveSorted(sq)
	local desired = "bound"
	if #live >= 1 then
		local cmdr = sq.commander
		local cmdrAlive = cmdr ~= nil and cmdr.Parent ~= nil and not cmdr:GetAttribute("Dead")
		if NPCSquads.lossPressure(sq) >= (cmdrAlive and 0.7 or 0.4) then
			desired = "withdraw"
		elseif cmdrAlive and #live >= 3 then
			local cyclePos = (os.clock() + sq.id * 3) % ORDER_CYCLE
			-- Do not begin a surge too late in its window: the order lead exists so soldiers can
			-- visibly receive the command before movement, and a tail-end order would otherwise
			-- produce a signal with no behavioral follow-through.
			if cyclePos < ORDER_SURGE and cyclePos + ORDER_SIGNAL_LEAD < ORDER_SURGE then
				desired = "advance"
			end
		end
	end
	local now = os.clock()
	if sq.currentDirective ~= desired then
		sq.previousDirective = sq.currentDirective or "bound"
		sq.currentDirective = desired
		sq.directiveChangedAt = now
		sq.directiveSerial = (sq.directiveSerial or 0) + 1
	end
	-- Advance/withdraw are orders, not instantaneous hive-mind state. Hold the previous posture
	-- briefly so the officer signal is visible before the squad changes movement.
	if (desired == "advance" or desired == "withdraw") and now - (sq.directiveChangedAt or 0) < ORDER_SIGNAL_LEAD then
		return sq.previousDirective or "bound"
	end
	return desired
end


function NPCSquads.commandedDirective(model: Model): string
	local sq = NPCSquads.squadOf(model)
	return (sq and sq.currentDirective) or "bound"
end

-- One squad member claims the visible/audible order signal. Prefer the living commander; leaderless
-- squads fall back to their senior remaining member for withdrawal traffic.
function NPCSquads.claimDirectiveSignal(model: Model, directive: string): boolean
	if directive ~= "advance" and directive ~= "withdraw" then
		return false
	end
	local sq = NPCSquads.squadOf(model)
	if not sq then
		return false
	end
	local signaller: Model? = nil
	local cmdr = sq.commander
	if cmdr and cmdr.Parent and not cmdr:GetAttribute("Dead") then
		signaller = cmdr
	else
		local live = liveSorted(sq)
		signaller = live[1]
	end
	if signaller ~= model then
		return false
	end
	if sq.directiveSignalSerial == (sq.directiveSerial or 0) then
		return false
	end
	sq.directiveSignalSerial = sq.directiveSerial or 0
	return true
end

-- grenade flush limiter (tactics pass): at most one thrown frag per squad per cooldown, so a squad lobbing at a
-- player who has gone to ground reads as one deliberate flush rather than a barrage.
local grenadeAt: { [number]: number } = {}
local GRENADE_SQUAD_COOLDOWN = 16
function NPCSquads.claimGrenade(model: Model): boolean
	local sq = NPCSquads.squadOf(model)
	local id = sq and sq.id or -1
	local now = os.clock()
	if now < (grenadeAt[id] or 0) then
		return false
	end
	grenadeAt[id] = now + GRENADE_SQUAD_COOLDOWN
	return true
end

-- ---------------------------------------------------------------------------
-- reinforcement composition (encounter-pacing layer): compose a wave as ONE squad,
-- not a bag of independent single spawns. EncounterDirector chooses when and where;
-- this module owns the infantry-core/support/command/heavy shape and formation offsets.
-- ---------------------------------------------------------------------------
export type WaveRequest = {
	phase: string?,
	escalation: number?,
	difficulty: string?,
	maxCost: number?,
	maxMembers: number?,
	playerCount: number?,
	sizeHint: number?,
	seed: number?,
}

export type WaveMember = {
	id: string,
	role: string,
	offset: Vector3,
}

local ROLE_BY_ID = {
	Rifleman = "infantry",
	Scout = "infantry",
	Marksman = "support",
	Heavy = "heavy",
	Officer = "command",
}

local function rand01(rng: Random?): number
	return rng and rng:NextNumber() or math.random()
end

local function pick(ids: { string }, rng: Random?): string
	if #ids == 0 then
		return "Rifleman"
	end
	if rng then
		return ids[rng:NextInteger(1, #ids)]
	end
	return ids[math.random(1, #ids)]
end

function NPCSquads.costOf(enemyId: string): number
	return EncounterHierarchy.enemyPressureCost(enemyId)
end

function NPCSquads.roleForEnemy(enemyId: string): string
	return ROLE_BY_ID[enemyId] or "infantry"
end

local function formationOffset(role: string, index: number): Vector3
	-- The commander anchors the center, infantry form a tight wedge, support hangs back,
	-- heavies take a forward shoulder. Spawn clustering then naturally puts them in one squad.
	if role == "command" then
		return Vector3.new(0, 0, 0)
	end
	if role == "support" then
		return Vector3.new(index % 2 == 0 and -7 or 7, 0, 11)
	end
	if role == "heavy" then
		return Vector3.new(index % 2 == 0 and -8 or 8, 0, -3)
	end
	local angle = (index / 6) * math.pi * 2
	local radius = 5 + (index % 2) * 2
	return Vector3.new(math.cos(angle) * radius, 0, math.sin(angle) * radius)
end

-- Returns (members, pressureCost). The composition is budget-shaped before any spawn happens:
-- infantry first, support second, elite slots last; if the economy cannot pay for elite flavor
-- the squad still arrives as a coherent infantry unit rather than a random singleton.
function NPCSquads.composeWave(request: WaveRequest): ({ WaveMember }, number)
	local phase = request.phase or "contact"
	local doctrine = EncounterHierarchy.waveDoctrine(phase)
	local escalation = math.clamp(math.floor(request.escalation or 0), 0, 3)
	local difficulty = request.difficulty or "Normal"
	local maxCost = math.max(0, request.maxCost or 4)
	local maxMembers = math.max(1, math.min(request.maxMembers or doctrine.maxMembers or 4, SQUAD_MAX_SIZE))
	local rng = request.seed and Random.new(request.seed) or nil
	local eliteFrequency = EncounterHierarchy.DifficultyEliteFrequency[difficulty] or 0.10
	-- Easy keeps elite flavor scarce, Normal is the doctrine baseline, Hard/Extreme receive
	-- visibly combined arms. HP never inflates here — frequency and composition carry difficulty.
	local eliteScale = 0.25 + eliteFrequency * 3 + escalation * 0.10

	local ids: { string } = {}
	local cost = 0
	local function tryAdd(enemyId: string): boolean
		local c = NPCSquads.costOf(enemyId)
		if #ids >= maxMembers or cost + c > maxCost + 0.001 then
			return false
		end
		table.insert(ids, enemyId)
		cost += c
		return true
	end

	local coreRange = doctrine.core or { 2, 3 }
	local coreMin = math.max(1, coreRange[1] or 2)
	local coreMax = math.max(coreMin, coreRange[2] or coreMin)
	local desiredCore = coreMin
	if coreMax > coreMin then
		desiredCore = coreMin + math.floor(rand01(rng) * (coreMax - coreMin + 1))
	end
	if request.sizeHint then
		desiredCore = math.clamp((request.sizeHint or desiredCore) - 1, coreMin, coreMax)
	end
	if (request.playerCount or 1) >= 3 then
		desiredCore = math.min(coreMax, desiredCore + 1)
	end
	desiredCore = math.min(desiredCore, maxMembers)
	for _ = 1, desiredCore do
		tryAdd(pick(doctrine.infantry or { "Rifleman" }, rng))
	end

	-- Support is the readability layer: Marksman overwatch or Scout pressure/flank beacon.
	local supportChance = (doctrine.supportChance or 0) * (phase == "recon" and 0.7 or 1)
	if rand01(rng) < supportChance then
		tryAdd(pick(doctrine.support or { "Marksman" }, rng))
	end

	-- Elite slots are escalation-dependent and deliberately occasional. Officer first in objective
	-- assaults (coordination), Heavy first in extraction (visible hold-or-die pressure).
	local commandChance = (doctrine.commandChance or 0) * eliteScale
	local heavyChance = (doctrine.heavyChance or 0) * eliteScale
	if phase == "extraction" and escalation >= 2 then
		heavyChance += 0.12 * eliteScale
	end
	if phase == "assault" and escalation >= 2 then
		commandChance += 0.12 * eliteScale
	end
	local wantCommand = rand01(rng) < commandChance
	local wantHeavy = rand01(rng) < heavyChance
	if phase == "extraction" then
		if wantHeavy then tryAdd("Heavy") end
		if wantCommand then tryAdd("Officer") end
	else
		if wantCommand then tryAdd("Officer") end
		if wantHeavy then tryAdd("Heavy") end
	end

	-- Spend leftover seats on the infantry core. This keeps timing/composition readable without
	-- inflating concurrent population beyond the existing cap.
	while #ids < maxMembers do
		local before = #ids
		tryAdd(pick(doctrine.infantry or { "Rifleman" }, rng))
		if #ids == before then
			break
		end
	end

	if #ids < 2 then
		return {}, 0
	end
	local members: { WaveMember } = {}
	for i, enemyId in ipairs(ids) do
		local role = NPCSquads.roleForEnemy(enemyId)
		table.insert(members, {
			id = enemyId,
			role = role,
			offset = formationOffset(role, i),
		})
	end
	return members, cost
end

function NPCSquads.debugCount(): number
	local n = 0
	for _ in pairs(squads) do
		n += 1
	end
	return n
end

return NPCSquads

