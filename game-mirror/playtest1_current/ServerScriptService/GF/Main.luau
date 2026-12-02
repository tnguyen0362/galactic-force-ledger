--!strict
-- Server boot: remotes, config validation, then services in dependency order.
local ServerScriptService = game:GetService("ServerScriptService")

-- The world container must exist before any service places an actor, otherwise
-- ArtService.place errors out and aborts the whole boot.
local worldRoot = workspace:FindFirstChild("ActiveActors")
if not worldRoot then
	worldRoot = Instance.new("Folder")
	worldRoot.Name = "ActiveActors"
	worldRoot.Parent = workspace
end

local RemoteService = require(ServerScriptService.GF.Services.RemoteService)
local created = RemoteService.ensureRemotes()
print(string.format("[GF] boot: %d remotes ensured", created))

local check = require(ServerScriptService.GF.Test.CheckRunner)
local result = check.run()
if result.ok then
	print(string.format("[GF] boot: config check PASS (%d assertions)", result.passed or 0))
else
	warn(string.format("[GF] boot: config check FAIL (%d failed)", result.failed or 0))
	for _, e in result.errors do warn("  - " .. e) end
end

-- 2026-12-01 boot-resilience rewrite: the Missions place lacks StationPods (lobby furniture),
-- so the rigid require below died at line 37 EVERY boot and the entire combat chain —
-- Vitals/Combat/Movement/EnemyService — never started there. Enemy AI was inert in missions:
-- spawn registration ran but the brain Heartbeat loops (connected in EnemyService.start) did
-- not. One missing module must never again silence the whole chain: requires are isolated,
-- starts are guarded, and every failure is logged loudly instead of killing the boot.
local bootFailures: { string } = {}
local function bootrequire(name: string): any
	local services = ServerScriptService.GF:FindFirstChild("Services")
	local mod = services and services:FindFirstChild(name)
	if not mod then
		table.insert(bootFailures, name .. " (missing)")
		warn("[GF] boot: module absent — " .. name .. " (service unavailable, boot continues)")
		return nil
	end
	local ok, result = pcall(require, mod)
	if not ok then
		table.insert(bootFailures, name .. " (require error)")
		warn("[GF] boot: require failed — " .. name .. ": " .. tostring(result))
		return nil
	end
	return result
end
local function bootstart(service: any, name: string)
	if service == nil then
		return
	end
	local ok, err = pcall(service.start)
	if not ok then
		table.insert(bootFailures, name .. " (start error)")
		warn("[GF] boot: start failed — " .. name .. ": " .. tostring(err))
	end
end

local ProfileService = bootrequire("ProfileService")
local VitalsService = bootrequire("VitalsService")
local CombatService = bootrequire("CombatService")
local MovementService = bootrequire("MovementService")
local EnemyService = bootrequire("EnemyService")
local ReinforcementService = bootrequire("ReinforcementService")
local AbilityService = bootrequire("AbilityService")
local PlayerService = bootrequire("PlayerService")
local ArmoryService = bootrequire("ArmoryService")
local StationWarTable = bootrequire("StationWarTable")
local StationPods = bootrequire("StationPods")
local TacticalMapService = bootrequire("TacticalMapService")
local DispatchService = bootrequire("DispatchService")
local TutorialService = bootrequire("TutorialService")
local SettingsService = bootrequire("SettingsService")
local GalacticWarService = bootrequire("GalacticWarService")
local MonetizationService = bootrequire("MonetizationService")

bootstart(ProfileService, "ProfileService")
bootstart(MonetizationService, "MonetizationService")
bootstart(VitalsService, "VitalsService")
bootstart(CombatService, "CombatService")
bootstart(MovementService, "MovementService")
bootstart(EnemyService, "EnemyService")
bootstart(bootrequire("GFTelemetry"), "GFTelemetry")
bootstart(bootrequire("HackingService"), "HackingService")
-- OptionalService retired 2026-12-01 (owner): informal interaction sites read as optional-objective clutter
bootstart(bootrequire("CacheService"), "CacheService")
bootstart(bootrequire("BastionTank"), "BastionTank")
bootstart(bootrequire("LeviathanWalker"), "LeviathanWalker")
bootstart(bootrequire("EliteOperations"), "EliteOperations")
bootstart(bootrequire("EncounterTestHarness"), "EncounterTestHarness")
bootstart(bootrequire("TroopVisuals"), "TroopVisuals")
bootstart(AbilityService, "AbilityService")
bootstart(PlayerService, "PlayerService")
if TacticalMapService then
	task.defer(function()
		local ok, err = pcall(TacticalMapService.start)
		if not ok then warn("[GF] tactical map failed: " .. tostring(err)) end
	end)
end
bootstart(ArmoryService, "ArmoryService")
if StationPods then
	task.defer(function()
		local ok, err = pcall(StationPods.start)
		if not ok then warn("[GF] station pods failed: " .. tostring(err)) end
	end)
end
	-- Safety net: one boot produced no Station at all because Mission errored before its build call.
	-- If the shell is still missing after boot settles, build it here rather than shipping an empty
	-- galaxy to the player.
	task.delay(6, function()
		if workspace:FindFirstChild("Station") then
			return
		end
		warn("[GF] station missing after boot; rebuilding from Main")
		-- place-split: never rebuild the station inside a MISSION server — the orbital
		-- station is lobby architecture; missions return by teleport, not by walking back
		local amMission = false
		local lobbyId = workspace:GetAttribute("GF_LobbyPlaceId")
		local missionId = workspace:GetAttribute("GF_MissionPlaceId")
		if (type(lobbyId) == "number" and lobbyId ~= game.PlaceId) or (type(missionId) == "number" and missionId == game.PlaceId) then
			amMission = true
		end
		if amMission then
			print("[GF] mission place detected — station rebuild skipped")
			return
		end
		local ok, err = pcall(function()
			require(ServerScriptService.GF.Services.StationService).build()
		end)
		if not ok then
			warn("[GF] station rebuild failed: " .. tostring(err))
		end
	end)
	local CrewService = require(ServerScriptService.GF.Services.CrewService)
	task.defer(function()
		local ok, err = pcall(CrewService.build)
		if not ok then warn("[GF] crew build failed: " .. tostring(err)) end
	end)
bootstart(DispatchService, "DispatchService")
-- hybrid matchmaking (Counteroffensive Stage 4): heartbeat keeps listings alive, the
-- quick-deploy drain forms cross-server matches on a 5s cadence
pcall(function()
	require(ServerScriptService.GF.Services.MatchmakingService).start()
end)
bootstart(GalacticWarService, "GalacticWarService")
-- Theater of War authoritative layer: coexists with the legacy scalar campaign during
-- cutover, building multidimensional regional state in parallel (mandate Stage 3)
task.defer(function()
	local ok, err = pcall(function()
		require(ServerScriptService.GF.Services.WarStateService).start()
	end)
	if not ok then warn("[GF] war state service failed: " .. tostring(err)) end
end)
bootstart(SettingsService, "SettingsService")
bootstart(TutorialService, "TutorialService")
bootstart(bootrequire("SupplyService"), "SupplyService")
bootstart(bootrequire("OperationService"), "OperationService")
task.defer(function()
	-- war table is lobby dressing — the mandate moved deployment to the four terminals, and
	-- in a mission server neither exists. skip when provably in the mission place.
	if not StationWarTable then return end
	local amMission = false
	local lobbyId = workspace:GetAttribute("GF_LobbyPlaceId")
	local missionId = workspace:GetAttribute("GF_MissionPlaceId")
	if (type(lobbyId) == "number" and lobbyId ~= game.PlaceId) or (type(missionId) == "number" and missionId == game.PlaceId) then
		amMission = true
	end
	if amMission then return end
	local ok, err = pcall(StationWarTable.start)
	if not ok then warn("[GF] war table dressing failed: " .. tostring(err)) end
end)

local persistence = ProfileService and ProfileService.getPersistenceMode() or "unavailable"
if #bootFailures > 0 then
	warn("[GF] boot: services online WITH " .. #bootFailures .. " degraded: " .. table.concat(bootFailures, ", ") .. " (persistence=" .. persistence .. ")")
else
	print("[GF] boot: services online (persistence=" .. persistence .. ")")
end

_G.GF = {
	EnemyService = EnemyService,
	PlayerService = PlayerService,
	State = require(ServerScriptService.GF.Services.State),
	Check = check,
}

