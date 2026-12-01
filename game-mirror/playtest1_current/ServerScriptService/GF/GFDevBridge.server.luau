--!strict
-- GFDevBridge — Studio-only experiment bridge into the TRUE server VM.
-- The MCP execute_luau channel runs in the Assistant plugin sandbox, which has its OWN module
-- registry: anything spawned from there never registers in the game VM's module state
-- (E-001 discovery 2026-11-27: MCP-spawned enemies never tick — actors tables are per-VM).
-- This bridge boots inside the game VM and dispatches verb commands posted to GF_DevCmd.
-- Protocol: workspace attribute GF_DevCmd = "verb|arg|arg|..." ; result string in GF_DevResult.
-- Extend the vocabulary by redeploying this script between sessions.
local RunService = game:GetService("RunService")
if not RunService:IsStudio() then
	return
end

local ServerScriptService = game:GetService("ServerScriptService")
local Players = game:GetService("Players")
local EnemyService = require(ServerScriptService.GF.Services.EnemyService)
local EncounterDirector = require(ServerScriptService.GF.Services.EncounterDirector)
local CombatService = require(ServerScriptService.GF.Services.CombatService)
local NPCSquads = require(ServerScriptService.GF.Services.NPCSquads)
local NPCPerception = require(ServerScriptService.GF.Services.NPCPerception)
local BastionWalker = require(ServerScriptService.GF.BastionWalker)
local Veyr = require(ServerScriptService.GF.Veyr)

local function parseVec(s: string): Vector3?
	local parts = string.split(s, ",")
	if #parts ~= 3 then
		return nil
	end
	local x, y, z = tonumber(parts[1]), tonumber(parts[2]), tonumber(parts[3])
	if not x or not y or not z then
		return nil
	end
	return Vector3.new(x, y, z)
end

local function playerRoot(): BasePart?
	local plr = Players:GetPlayers()[1]
	local char = plr and plr.Character
	return char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
end

-- experiment state
local healConn: RBXScriptConnection? = nil
local moveConn: RBXScriptConnection? = nil

local verbs = {}

verbs.ping = function()
	return "pong"
end

-- noise|x,y,z — inject a game-VM gunfire auditory event at a position. This exists because
-- execute_luau runs in a separate plugin module registry and cannot stimulate the real AI VM.
verbs.noise = function(posStr: string)
	local pos = parseVec(posStr)
	if not pos then
		return "bad pos"
	end
	EnemyService.hearGunfire(pos, Players:GetPlayers()[1])
	return "noise"
end

-- squadprobe — compact realism-layer readback: mission inheritance, reload states, casualties.
verbs.squadprobe = function()
	local actors = EnemyService.debugActors()
	local total, missions, reloading, casualties, orders = 0, 0, 0, 0, 0
	local states: { [string]: number } = {}
	for m, a in pairs(actors) do
		if m.Parent and not m:GetAttribute("Dead") then
			total += 1
			if a.squad and a.squad.mission then missions += 1 end
			if (a.reloadingUntil or 0) > os.clock() then reloading += 1 end
			if a.squad and a.squad.casualty then casualties += 1 end
			if m:GetAttribute("GFOrder") then orders += 1 end
			local st = tostring(m:GetAttribute("GFState"))
			states[st] = (states[st] or 0) + 1
		end
	end
	local bits = {}
	for k, v in pairs(states) do table.insert(bits, k .. "=" .. v) end
	table.sort(bits)
	return string.format("total=%d missions=%d reloading=%d casualtySquads=%d orders=%d states=%s", total, missions, reloading, casualties, orders, table.concat(bits, ","))
end

-- wave|x,y,z — request a real EncounterDirector event response. This exercises the same
-- wave planner/mission inheritance path as alarms instead of hand-spawning a squad.
verbs.wave = function(posStr: string)
	local pos = parseVec(posStr)
	if not pos then
		return "bad pos"
	end
	local ok = EncounterDirector.requestWave(pos, {
		sizeHint = 4,
		radius = 8,
		lead = 0.7,
		silent = true,
		reason = "dev_verify_qrf",
	})
	return ok and "wave requested" or "wave rejected"
end

-- killnear|x,y,z — kill the nearest live enemy through CombatService so casualty logic,
-- rewards, squad-loss bookkeeping, and corpse discovery all follow the real damage path.
verbs.killnear = function(posStr: string)
	local pos = parseVec(posStr)
	if not pos then
		return "bad pos"
	end
	local best, bd = nil, math.huge
	for model, _ in pairs(EnemyService.debugActors()) do
		if model.Parent and model.PrimaryPart and not model:GetAttribute("Dead") then
			local d = (model.PrimaryPart.Position - pos).Magnitude
			if d < bd then best, bd = model, d end
		end
	end
	if not best then return "no enemy" end
	CombatService.damageEnemy(best, 99999, nil, "Head", 1, { id = "dev_verify" })
	return "killed " .. best.Name
end

-- missiontest|x,y,z — spawn a small squad and assign it a real squad mission 95 studs north.
-- This verifies the movement/order execution layer independently of economy seats, which can be
-- legitimately occupied by the opening garrison/boss in the live mission.
verbs.missiontest = function(posStr: string)
	local pos = parseVec(posStr)
	if not pos then return "bad pos" end
	local objective = pos + Vector3.new(0, 0, -95)
	local spawned = {}
	for i = 1, 4 do
		local off = Vector3.new((i - 2.5) * 4, 0, (i % 2) * 4)
		local m = EnemyService.spawn("Rifleman", pos + off, true)
		if m then
			NPCSquads.setMission(m, {
				kind = "dev_verify_move",
				objective = objective,
				origin = pos,
				reason = "dev_verify_move",
				arriveRadius = 12,
				state = "move",
				issuedAt = os.clock(),
			})
			table.insert(spawned, m)
		end
	end
	return "mission squad=" .. tostring(#spawned)
end

-- spawn|EnemyId|x,y,z  — spawn through the REAL game-VM EnemyService
verbs.spawn = function(enemyId: string, posStr: string)
	local pos = parseVec(posStr)
	if not pos then
		return "bad pos"
	end
	local m = EnemyService.spawn(enemyId, pos, true)
	if not m then
		return "spawn nil"
	end
	-- face the player if present
	local proot = playerRoot()
	local eroot = m.PrimaryPart
	if proot and eroot then
		m:PivotTo(CFrame.lookAt(eroot.Position, Vector3.new(proot.Position.X, eroot.Position.Y, proot.Position.Z)))
	end
	return "spawned " .. m.Name
end


-- spawnring|count|radius — batch-spawn a balanced ring for AI cost probes. Spawning through the
-- game VM avoids the plugin-sandbox actor-table split and is much faster than dozens of MCP verbs.
verbs.spawnring = function(countStr: string, radiusStr: string?)
	local count = math.max(1, math.floor(tonumber(countStr) or 1))
	local radius = tonumber(radiusStr or "") or 38
	local spawned = 0
	for i = 1, count do
		local angle = math.rad(i * 360 / count)
		local m = EnemyService.spawn("Rifleman", Vector3.new(math.cos(angle) * radius, 84, math.sin(angle) * radius), true)
		if m then
			spawned += 1
			local proot = playerRoot()
			local eroot = m.PrimaryPart
			if proot and eroot then
				m:PivotTo(CFrame.lookAt(eroot.Position, Vector3.new(proot.Position.X, eroot.Position.Y, proot.Position.Z)))
			end
		end
	end
	return "ring=" .. spawned
end


-- boss|Bastion|x,y,z or boss|Veyr|x,y,z — spawn boss actors in the real server VM for
-- sensor/memory validation. Boss modules are stateful per VM, so plugin-sandbox spawning is invalid.
verbs.boss = function(kind: string, posStr: string)
	local pos = parseVec(posStr)
	if not pos then return "bad pos" end
	local model
	if kind == "Bastion" then
		model = BastionWalker.spawn(pos)
	elseif kind == "Veyr" then
		model = Veyr.spawn(pos)
	else
		return "bad boss"
	end
	return model and ("boss " .. kind) or "boss spawn nil"
end

verbs.bossdebug = function()
	return BastionWalker.debugActive()
end

-- clearenemies — destroy all live GFEnemy models within radius of the player (default huge)
verbs.clearenemies = function(radiusStr: string?)
	local radius = tonumber(radiusStr or "") or 1e9
	local proot = playerRoot()
	local center = proot and proot.Position or Vector3.zero
	local n = 0
	for _, m in ipairs(workspace:GetDescendants()) do
		if m:IsA("Model") and m:GetAttribute("GFEnemy") then
			local p = m.PrimaryPart and m.PrimaryPart.Position
			if p and (p - center).Magnitude <= radius then
				m:Destroy()
				n += 1
			end
		end
	end
	return "cleared " .. n
end

-- teleport|x,y,z
verbs.teleport = function(posStr: string)
	local pos = parseVec(posStr)
	if not pos then
		return "bad pos"
	end
	local plr = Players:GetPlayers()[1]
	if plr and plr.Character then
		plr.Character:PivotTo(CFrame.new(pos))
		return "teleported"
	end
	return "no character"
end

-- holdat|x,y,z — pin the test player at a position for a few seconds. This is stronger than
-- teleport: client prediction cannot pull the measurement rig back while a controlled LOS/accuracy
-- window is running. Always pair with holdoff. Studio-only bridge; never production gameplay.
local holdConn: RBXScriptConnection? = nil
verbs.holdat = function(posStr: string)
	local pos = parseVec(posStr)
	if not pos then
		return "bad pos"
	end
	if holdConn then
		holdConn:Disconnect()
		holdConn = nil
	end
	holdConn = RunService.Heartbeat:Connect(function()
		local proot = playerRoot()
		if proot then
			proot.CFrame = CFrame.new(pos)
			proot.AssemblyLinearVelocity = Vector3.zero
			proot.AssemblyAngularVelocity = Vector3.zero
		end
	end)
	return "holding"
end

verbs.holdoff = function()
	if holdConn then
		holdConn:Disconnect()
		holdConn = nil
	end
	return "hold off"
end

-- networkown — server takes physics ownership of the player assembly (required for server-driven movement)
verbs.networkown = function()
	local proot = playerRoot()
	if not proot then
		return "no root"
	end
	local ok, err = pcall(function()
		proot:SetNetworkOwner(nil)
	end)
	return ok and "owned" or ("err " .. tostring(err):sub(1, 60))
end

-- unanchor — release the player root after arrival/god-mode harness pinning so server-driven movement works.
verbs.unanchor = function()
	local proot = playerRoot()
	if not proot then
		return "no root"
	end
	proot.Anchored = false
	return "unanchored"
end

-- healon / healoff — invulnerability loop for measurement windows
verbs.healon = function()
	if healConn then
		return "already"
	end
	healConn = RunService.Heartbeat:Connect(function()
		local plr = Players:GetPlayers()[1]
		local hum = plr and plr.Character and plr.Character:FindFirstChildOfClass("Humanoid")
		if hum and hum.Health < hum.MaxHealth then
			hum.Health = hum.MaxHealth
		end
	end)
	return "heal on"
end

verbs.healoff = function()
	if healConn then
		healConn:Disconnect()
		healConn = nil
	end
	return "heal off"
end

-- movepattern|speed|strafeSeconds|stillSeconds|halfPeriod — server-driven oscillating strafe:
-- speed studs/s perpendicular to nearest-enemy bearing, square-wave reversal every halfPeriod,
-- alternating strafeSeconds of movement with stillSeconds of standing. movepattern|0 stops.
verbs.movepattern = function(speedStr: string, strafeStr: string, stillStr: string, halfStr: string)
	if moveConn then
		moveConn:Disconnect()
		moveConn = nil
	end
	local speed = tonumber(speedStr) or 0
	if speed <= 0 then
		return "movement off"
	end
	local strafeT = tonumber(strafeStr) or 20
	local stillT = tonumber(stillStr) or 10
	local halfP = tonumber(halfStr) or 0.6
	local t0 = os.clock()
	moveConn = RunService.Heartbeat:Connect(function()
		local proot = playerRoot()
		if not proot then
			return
		end
		local elapsed = os.clock() - t0
		local cycleT = elapsed % (strafeT + stillT)
		if cycleT >= strafeT then
			return -- stationary window: no horizontal drive
		end
		-- nearest enemy bearing
		local bestD, bestPos = math.huge, nil
		for _, m in ipairs(workspace:GetDescendants()) do
			if m:IsA("Model") and m:GetAttribute("GFEnemy") and m:GetAttribute("Dead") ~= true then
				local p = m.PrimaryPart and m.PrimaryPart.Position
				if p then
					local d = (p - proot.Position).Magnitude
					if d < bestD then
						bestD = d
						bestPos = p
					end
				end
			end
		end
		if not bestPos then
			return
		end
		local toEnemy = (bestPos - proot.Position) * Vector3.new(1, 0, 1)
		if toEnemy.Magnitude < 1 then
			return
		end
		local perp = Vector3.new(-toEnemy.Unit.Z, 0, toEnemy.Unit.X)
		local sign = (elapsed % (halfP * 2)) < halfP and 1 or -1
		local v = perp * sign * speed
		-- Kinematic harness motion: client prediction/server humanoid physics otherwise damps a pure
		-- velocity write back to near zero. CFrame-stepping is test-only and gives the AI a real
		-- moving positional track while AssemblyLinearVelocity exposes the intended motion vector.
		proot.CFrame = proot.CFrame + v * (1 / 60)
		proot.AssemblyLinearVelocity = Vector3.new(v.X, 0, v.Z)
	end)
	return string.format("movement on speed=%.1f strafe=%.0fs still=%.0fs half=%.2fs", speed, strafeT, stillT, halfP)
end

-- platform|x,y,z|size — build a flat test platform
verbs.platform = function(posStr: string, sizeStr: string?)
	local pos = parseVec(posStr)
	if not pos then
		return "bad pos"
	end
	local size = tonumber(sizeStr or "") or 300
	local old = workspace:FindFirstChild("E001Platform")
	if old then
		old:Destroy()
	end
	local p = Instance.new("Part")
	p.Name = "E001Platform"
	p.Size = Vector3.new(size, 2, size)
	p.Position = pos - Vector3.new(0, 1, 0)
	p.Anchored = true
	p.Color = Color3.fromRGB(120, 120, 120)
	p.Material = Enum.Material.Concrete
	p.Parent = workspace
	-- cover wall for intermittent-exposure validation: the cover_intermittent policy strafes
	-- behind/past this wall so LOS actually interrupts (v3 gap-uncertainty mechanics testing)
	local oldWall = workspace:FindFirstChild("E001CoverWall")
	if oldWall then
		oldWall:Destroy()
	end
	local w = Instance.new("Part")
	w.Name = "E001CoverWall"
	w.Size = Vector3.new(16, 14, 2)
	-- offset toward +z (enemy spawn direction): player strafing along x passes behind it
	w.Position = pos + Vector3.new(0, 6, 12)
	w.Anchored = true
	w.Color = Color3.fromRGB(90, 90, 110)
	w.Material = Enum.Material.Concrete
	w.Parent = workspace
	return "platform built"
end

-- probeisolation|on/off — suppress director/objective spawning so controlled AI probes are not
-- contaminated by organic reinforcement or garrison pressure. Explicit bridge spawn verbs still work.
verbs.probeisolation = function(mode: string?)
	local on = mode ~= "off"
	workspace:SetAttribute("GF_AIProbeIsolation", on)
	return "probeisolation " .. tostring(on)
end

-- difficulty|Normal — set operation difficulty attribute
verbs.difficulty = function(d: string)
	workspace:SetAttribute("GF_OperationDifficulty", d)
	return "difficulty " .. d
end

-- drain — pull telemetry events through the game-VM buffer and return compact rows
verbs.drain = function(nStr: string?)
	local drain = game:GetService("ReplicatedStorage"):FindFirstChild("GFTelemetryDrain")
	if not drain then
		return "no drain bindable"
	end
	local maxN = tonumber(nStr) or 2000
	local events = drain:Invoke(maxN)
	local rows = {}
	local enemyHits, enemyMisses = 0, 0
	for _, ev in ipairs(events) do
		if ev.eventType == "shot_fired" or ev.eventType == "hit_registered" or ev.eventType == "enemy_killed" then
			local row = ev.eventType:upper()
			for _, k in ipairs({"weaponId", "zone", "distance", "falloffApplied", "damageAfterFalloff", "weakMult", "targetArchetype", "killed", "ads", "ammoAfter", "archetype"}) do
				if ev[k] ~= nil then
					row = row .. ";" .. k .. "=" .. tostring(ev[k])
				end
			end
			table.insert(rows, row)
		elseif ev.eventType == "enemy_attack_hit" or ev.eventType == "enemy_attack_miss" then
			if ev.eventType == "enemy_attack_hit" then enemyHits += 1 else enemyMisses += 1 end
			local row = string.format("%s;d=%.1f;sig=%.2f;sf=%.2f;sa=%.2f;sm=%.2f;so=%.2f;ss=%.2f;err=%.2f;q=%.2f;vel=%.1f;tv=%.1f;roll=%s;blk=%s",
				ev.eventType == "enemy_attack_hit" and "HIT" or "MISS",
				ev.distance or -1, ev.sigmaFinal or -1, ev.sigmaFloor or -1, ev.sigmaAcquisition or -1,
				ev.sigmaMotion or -1, ev.sigmaObsUnc or -1, ev.sigmaSuppression or -1,
				ev.aimErrorMag or -1, ev.acquisitionQ or -1, ev.targetVelocityMag or -1,
				ev.targetTransverseSpeed or -1, tostring(ev.rolling), tostring(ev.blocked))
			row = row .. string.format(";t=%.2f;tm=%s;ft=%.3f;ca=%.2f;disp=%.2f;lead=%.2f", ev.serverTimestamp or -1, tostring(ev.trackingModel or "?"), ev.impactLatency or ev.flightTime or -1, ev.closestApproach or -1, ev.targetDisplacement or -1, ev.leadSkill or -1)
			table.insert(rows, row)
		end
	end
	if #rows == 0 then
		return "empty"
	end
	local summary = ""
	if enemyHits + enemyMisses > 0 then
		summary = string.format("SUMMARY;shots=%d;hits=%d;hitrate=%.2f\n", enemyHits + enemyMisses, enemyHits, enemyHits / math.max(1, enemyHits + enemyMisses))
	end
	return summary .. table.concat(rows, string.char(10))
end


-- costprobe — cumulative AI replication/action counters grouped by key/action. Consumers diff
-- successive samples; cumulative counters avoid reset races with ongoing combat.
verbs.costprobe = function()
	local telemetry = EnemyService.debugCostTelemetry()
	local function top(tbl, prefix)
		local rows = {}
		for key, count in pairs(tbl) do
			table.insert(rows, { key = key, count = count })
		end
		table.sort(rows, function(a, b) return a.count > b.count end)
		local bits = {}
		for i = 1, math.min(10, #rows) do
			table.insert(bits, rows[i].key .. "=" .. rows[i].count)
		end
		return prefix .. ":" .. table.concat(bits, ",")
	end
	return top(telemetry.attributeWrites, "attrs") .. " " .. top(telemetry.enemyActions, "actions")
end


-- hitnear|x,y,z|amount — nonlethal damage through the real combat path with the local player as
-- attacker. Used to verify that damage memory is directional/uncertain rather than exact tracking.
verbs.hitnear = function(posStr: string, amountStr: string?)
	local pos = parseVec(posStr)
	if not pos then return "bad pos" end
	local amount = tonumber(amountStr or "") or 20
	local best, bd = nil, math.huge
	for model, _ in pairs(EnemyService.debugActors()) do
		if model.Parent and model.PrimaryPart and not model:GetAttribute("Dead") then
			local d = (model.PrimaryPart.Position - pos).Magnitude
			if d < bd then best, bd = model, d end
		end
	end
	if not best then return "no enemy" end
	local attacker = Players:GetPlayers()[1]
	CombatService.damageEnemy(best, amount, attacker, "Torso", 1, { id = "dev_verify" })
	return "hit " .. best.Name
end

-- memoryprobe|x,y,z — inspect nearest live enemy target-memory quality without exposing the
-- module table outside the game VM. Reports anonymous audio separately from player-keyed memories.
verbs.memoryprobe = function(posStr: string)
	local pos = parseVec(posStr)
	if not pos then return "bad pos" end
	local best, bd = nil, math.huge
	for model, actor in pairs(EnemyService.debugActors()) do
		if model.Parent and model.PrimaryPart and not model:GetAttribute("Dead") then
			local d = (model.PrimaryPart.Position - pos).Magnitude
			if d < bd then best, bd = model, d end
		end
	end
	if not best then return "no enemy" end
	local actor = EnemyService.debugActors()[best]
	local proot = playerRoot()
	local bits = {}
	for key, mem in pairs(actor.perception and actor.perception.memory or {}) do
		local keyType = typeof(key) == "Instance" and key.ClassName or tostring(key)
		local err = proot and (mem.position - proot.Position).Magnitude or -1
		table.insert(bits, string.format("%s:%s conf=%.2f unc=%.1f err=%.1f", keyType, tostring(mem.obsType), NPCPerception.confidenceNow(mem, os.clock()), mem.uncertainty, err))
	end
	if #bits == 0 then return "no memory" end
	return table.concat(bits, " | ")
end

-- noiseex|x,y,z|range|loudness|known — controlled auditory stimulus with explicit weapon-noise
-- parameters. known=1 passes player identity; known=0 creates anonymous positional audio memory.
verbs.noiseex = function(posStr: string, rangeStr: string?, loudStr: string?, knownStr: string?)
	local pos = parseVec(posStr)
	if not pos then return "bad pos" end
	local range = tonumber(rangeStr or "") or 90
	local loudness = tonumber(loudStr or "") or 1
	local known = knownStr ~= "0"
	EnemyService.hearGunfire(pos, known and Players:GetPlayers()[1] or nil, { range = range, loudness = loudness })
	return "noiseex"
end

-- actorprobe — readback of game-VM actor state for verification
verbs.actorprobe = function()
	local actors = EnemyService.debugActors()
	local n, parentless = 0, 0
	local targetN = 0
	for m, a in pairs(actors) do
		n += 1
		if not m.Parent then
			parentless += 1
		end
		if a.target then
			targetN += 1
		end
	end
	return string.format("actors=%d parentless=%d targeting=%d ticked=%s", n, parentless, targetN, tostring(workspace:GetAttribute("GF_AITicked")))
end

-- extraction|mode — force the extraction sequence for sequence verification. mode 'emergency'
-- bypasses the objective gate (same countdown/land/board/depart/return chain downstream).
verbs.extraction = function(mode)
	local ExtractionService = require(ServerScriptService.GF.Services.ExtractionService)
	if mode == "call" then
		local plr = Players:GetPlayers()[1]
		if not plr then return "no player" end
		return "call=" .. tostring(ExtractionService.call(plr))
	end
	return "emergency=" .. tostring(ExtractionService.emergency())
end

-- exprobe — full extraction sequence readback for verification
verbs.exprobe = function()
	local ExtractionService = require(ServerScriptService.GF.Services.ExtractionService)
	local bits = {}
	table.insert(bits, "called=" .. tostring(ExtractionService.isCalled()))
	table.insert(bits, "landed=" .. tostring(ExtractionService.isLanded()))
	table.insert(bits, "emerg=" .. tostring(ExtractionService.isEmergency()))
	for _, k in ipairs({ "GF_ExtractionState", "GF_SquadDeparture", "GF_BoardedCount", "GF_ReturnDelayed", "GF_ExtractRejected", "GF_ExtractionRejected", "GF_ExtractSplit", "GF_ExtractionVote" }) do
		table.insert(bits, k .. "=" .. tostring(workspace:GetAttribute(k)))
	end
	local ship = workspace:FindFirstChild("ExtractionDropship", true)
	if ship then
		local p = ship:GetPivot().Position
		table.insert(bits, string.format("shipAt=%.0f,%.0f,%.0f", p.X, p.Y, p.Z))
	else
		table.insert(bits, "shipAt=none")
	end
	local plr = Players:GetPlayers()[1]
	local root = plr and plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
	if root then
		table.insert(bits, string.format("playerAt=%.0f,%.0f,%.0f anchored=%s aboard=%s", root.Position.X, root.Position.Y, root.Position.Z, tostring(root.Anchored), tostring(plr:GetAttribute("GF_Aboard"))))
	end
	return table.concat(bits, " | ")
end

-- patrolprobe — ambient-pressure-layer readback: live patrols, spawn results, member positions
verbs.patrolprobe = function()
	local bits = {}
	for _, k in ipairs({ "GF_InMission", "GF_PatrolLive", "GF_PatrolTarget", "GF_PatrolLastResult", "GF_PatrolsSpawnedTotal", "GF_PatrolsDespawned", "GF_PatrolSpawnBlock", "GF_PressureSurge", "GF_ObjectiveComplete", "GF_AnchorObjective", "GF_AnchorExtraction" }) do
		table.insert(bits, k .. "=" .. tostring(workspace:GetAttribute(k)))
	end
	local actors = workspace:FindFirstChild("ActiveActors")
	local patrolModels = {}
	if actors then
		for _, m in ipairs(actors:GetChildren()) do
			if m:IsA("Model") and m:GetAttribute("GF_Patrol") == true and m:GetAttribute("Dead") ~= true then
				table.insert(patrolModels, m)
			end
		end
	end
	table.insert(bits, "patrolBodies=" .. #patrolModels)
	local plr = Players:GetPlayers()[1]
	local root = plr and plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
	if root and #patrolModels > 0 then
		local closest, cd = nil, math.huge
		for _, m in ipairs(patrolModels) do
			local pp = m.PrimaryPart or m:FindFirstChild("HumanoidRootPart")
			if pp then
				local d = (pp.Position - root.Position).Magnitude
				if d < cd then cd = d closest = pp.Position end
			end
		end
		if closest then
			table.insert(bits, string.format("closestPatrol=%.0f,%.0f,%.0f dist=%.0f", closest.X, closest.Y, closest.Z, cd))
		end
	end
	return table.concat(bits, " | ")
end

-- patrolforce — force a patrol spawn attempt right now regardless of the timer (testing)
verbs.patrolforce = function()
	local svc = ServerScriptService.GF.Services:FindFirstChild("PatrolService")
	if not svc then return "no_module" end
	local PatrolService = require(svc)
	if not PatrolService.debugSpawn then return "no_debug_hook" end
	return "force=" .. tostring(PatrolService.debugSpawn())
end


task.spawn(function()
	while true do
		task.wait(0.25)
		local cmd = workspace:GetAttribute("GF_DevCmd")
		if type(cmd) == "string" and #cmd > 0 then
			workspace:SetAttribute("GF_DevCmd", "")
			local args = string.split(cmd, "|")
			local verb = table.remove(args, 1)
			-- sequence correlation: commands may carry "SEQ<n>" as first arg — echo it in the
			-- result so clients can match responses to their own command despite transport lag
			local seq = ""
			if args[1] and string.match(args[1], "^SEQ%d+$") then
				seq = table.remove(args, 1) .. "|"
			end
			local fn = verb and verbs[verb]
			if fn then
				local ok, res = pcall(fn, table.unpack(args))
				workspace:SetAttribute("GF_DevResult", seq .. (ok and ("OK|" .. tostring(res)) or ("ERR|" .. tostring(res):sub(1, 250))))
			else
				workspace:SetAttribute("GF_DevResult", "BADVERB|" .. tostring(verb))
			end
		end
	end
end)
