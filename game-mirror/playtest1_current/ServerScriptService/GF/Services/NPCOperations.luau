--!strict
-- NPCOperations: lightweight regional theater memory. This is deliberately not a second full AI brain:
-- it records where contact/casualties happened, derives a coarse local security posture, and exposes
-- that posture to encounter/squad logic. The goal is persistence without simulating hundreds of NPCs.
local NPCOperations = {}
local RunService = game:GetService("RunService")

local CELL = 180
local MEMORY_SECONDS = 420
local regions: { [string]: { x: number, z: number, contacts: number, casualties: number, lastAt: number, lastPos: Vector3 } } = {}
local started = false

local function keyFor(pos: Vector3): (string, number, number)
	local x = math.floor(pos.X / CELL)
	local z = math.floor(pos.Z / CELL)
	return x .. ":" .. z, x, z
end

local function regionFor(pos: Vector3)
	local key, x, z = keyFor(pos)
	local r = regions[key]
	if not r then
		r = {
			x = x,
			z = z,
			contacts = 0,
			visualContacts = 0,
			gunfireContacts = 0,
			casualties = 0,
			lossCost = 0,
			committedCost = 0,
			waveCount = 0,
			lastWaveAt = 0,
			lastAt = 0,
			lastPos = pos,
			squads = {},
		}
		regions[key] = r
	end
	return r
end

local lastRegionalPublishAt = 0
local lastRegionalContactPublishAt = 0
local lastRegionalContactPos: Vector3? = nil

local function publishAttr(key: string, value: any)
	if workspace:GetAttribute(key) ~= value then
		workspace:SetAttribute(key, value)
	end
end

local function publishRegionalState(r: any, force: boolean?)
	local now = os.clock()
	if not force and now - lastRegionalPublishAt < 1.0 then
		return -- exact memory stays server-side; replicated debug state is rate-limited
	end
	lastRegionalPublishAt = now
	publishAttr("GF_RegionalContacts", r.contacts)
	publishAttr("GF_RegionalCasualties", r.casualties)
	publishAttr("GF_RegionalLossCost", math.floor((r.lossCost or 0) * 10) / 10)
	publishAttr("GF_RegionalCommittedCost", math.floor((r.committedCost or 0) * 10) / 10)
	local squadCount = 0
	for _ in pairs(r.squads or {}) do
		squadCount += 1
	end
	publishAttr("GF_RegionalSquadsCommitted", squadCount)
end

function NPCOperations.noteContact(pos: Vector3, kind: string?)
	local r = regionFor(pos)
	r.contacts += 1
	if kind == "gunfire" then
		r.gunfireContacts += 1
	else
		r.visualContacts += 1
	end
	r.lastAt = os.clock()
	r.lastPos = pos
	local now = os.clock()
	local moved = not lastRegionalContactPos or (pos - lastRegionalContactPos).Magnitude >= 20
	if now - lastRegionalContactPublishAt >= 1.0 or moved then
		lastRegionalContactPublishAt = now
		lastRegionalContactPos = pos
		publishAttr("GF_RegionalContact", pos)
		publishAttr("GF_RegionalContactKind", kind or "contact")
	end
	publishRegionalState(r)
end

-- Casualties are order-of-battle data, not just a heat counter. If the dead soldier belonged to a
-- committed reinforcement squad, the region remembers which local formation was attrited.
function NPCOperations.noteCasualty(pos: Vector3, info: any?)
	local r = regionFor(pos)
	r.casualties += 1
	local cost = info and tonumber(info.cost) or 1
	r.lossCost += cost
	local squadId = info and tonumber(info.squadId) or nil
	if squadId then
		r.squads[squadId] = r.squads[squadId] or { committed = 0, losses = 0, cost = 0, lastAt = 0 }
		r.squads[squadId].losses += 1
		r.squads[squadId].cost += cost
		r.squads[squadId].lastAt = os.clock()
	end
	r.lastAt = os.clock()
	r.lastPos = pos
	workspace:SetAttribute("GF_RegionalCasualty", pos)
	publishRegionalState(r)
end

-- Force commitment: each spawned reinforcement actor is recorded against the squad formation that
-- actually received it. This gives the region a crude local order of battle without simulating
-- hundreds of offscreen individuals.
function NPCOperations.noteCommitment(pos: Vector3, info: any)
	local r = regionFor(pos)
	local cost = tonumber(info and info.cost) or 1
	r.committedCost += cost
	r.waveCount += (info and info.firstInWave == true) and 1 or 0
	r.lastWaveAt = os.clock()
	local squadId = tonumber(info and info.squadId) or nil
	if squadId then
		r.squads[squadId] = r.squads[squadId] or { committed = 0, losses = 0, cost = 0, lastAt = 0 }
		r.squads[squadId].committed += 1
		r.squads[squadId].cost += cost
		r.squads[squadId].lastAt = os.clock()
	end
	r.lastAt = os.clock()
	r.lastPos = pos
	publishRegionalState(r)
end

-- quiet -> cautious -> engaged -> aftermath. This is regional memory, not global mission alertness:
-- an undisturbed outpost should not become psychic because a fight happened three valleys away.
function NPCOperations.postureAt(pos: Vector3): string
	local r = regionFor(pos)
	local age = os.clock() - (r.lastAt or 0)
	if age > MEMORY_SECONDS then
		return "quiet"
	end
	if age < 45 and r.contacts > 0 then
		return "engaged"
	end
	if r.contacts + r.casualties >= 2 then
		return "aftermath"
	end
	return "cautious"
end

-- 0 quiet, 1 cautious, 2 engaged/aftermath. Used as a bias, never as perfect knowledge.
function NPCOperations.pressureAt(pos: Vector3): number
	local posture = NPCOperations.postureAt(pos)
	if posture == "engaged" or posture == "aftermath" then return 2 end
	if posture == "cautious" then return 1 end
	return 0
end

-- Compact read-only snapshot used by patrol/aftermath behavior. It is intentionally local: asking
-- about this cell does not reveal what happened elsewhere on the planet.
function NPCOperations.activityAt(pos: Vector3): any?
	local key = keyFor(pos)
	local r = regions[key]
	if not r or os.clock() - (r.lastAt or 0) > MEMORY_SECONDS then
		return nil
	end
	return {
		position = r.lastPos,
		at = r.lastAt,
		age = os.clock() - r.lastAt,
		contacts = r.contacts,
		casualties = r.casualties,
		lossCost = r.lossCost,
		committedCost = r.committedCost,
		posture = NPCOperations.postureAt(pos),
	}
end

-- Reinforcement policy derived from local order-of-battle memory. Repeated contact with few losses
-- produces a deliberate response; heavy attrition produces slower/smaller commitment because the
-- region's immediately available reaction force has already been spent. This is not omniscience:
-- only casualties and commitments in this cell shape the decision.
function NPCOperations.reinforcementPolicyAt(pos: Vector3): any
	local r = regionFor(pos)
	local posture = NPCOperations.postureAt(pos)
	local policy = {
		posture = posture,
		costBonus = 0,
		memberBonus = 0,
		leadMultiplier = 1,
		attrition = 0,
		committedCost = r.committedCost or 0,
		lossCost = r.lossCost or 0,
	}
	if posture == "engaged" or posture == "aftermath" then
		policy.costBonus += 0.8
		if r.contacts >= 3 and r.casualties <= 1 then
			-- intact local force reporting repeated contact: coordinate rather than piecemeal
			policy.costBonus += 0.6
			policy.memberBonus += 1
			policy.leadMultiplier *= 0.92
		end
		if r.casualties >= 3 or r.lossCost >= 4 then
			-- men are down: the local reaction force is no longer fresh
			policy.costBonus -= 0.7
			policy.memberBonus -= 1
			policy.leadMultiplier *= 1.22
			policy.attrition = 1
		end
		if r.committedCost >= 6 and r.lossCost / math.max(1, r.committedCost) > 0.45 then
			-- committed reserves have been badly attrited; regional command hesitates to feed a meat grinder
			policy.costBonus -= 0.5
			policy.memberBonus -= 1
			policy.leadMultiplier *= 1.18
			policy.attrition = 2
		end
	end
	return policy
end

function NPCOperations.start()
	if started then return end
	started = true
	task.spawn(function()
		while true do
			task.wait(10)
			local now = os.clock()
			local active = 0
			for key, r in regions do
				if now - r.lastAt > MEMORY_SECONDS then
					regions[key] = nil
				else
					active += 1
				end
			end
			publishAttr("GF_RegionalMemoryCells", active)
		end
	end)
end

return NPCOperations
