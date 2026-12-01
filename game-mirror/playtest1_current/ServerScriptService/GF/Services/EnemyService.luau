--!strict
-- Server-owned Ascendancy actors: kinematic (CFrame-stepped) models, one throttled AI tick each.
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local Players = game:GetService("Players")

local Constants = require(ReplicatedStorage.GF.Shared.Constants)
local Enemies = require(ReplicatedStorage.GF.Shared.Configs.Enemies)
local EncounterHierarchy = require(ReplicatedStorage.GF.Shared.Configs.EncounterHierarchy)
local Difficulties = require(ReplicatedStorage.GF.Shared.Configs.Difficulties)
local State = require(ServerScriptService.GF.Services.State)
local VitalsService = require(ServerScriptService.GF.Services.VitalsService)
local debugAttr -- forward declaration: used by closures throughout the module, defined near the bottom
local ArtService = require(ServerScriptService.GF.Services.ArtService)
local Telemetry = require(ServerScriptService.GF.Services.GFTelemetry)
local NPCLocomotion = require(ServerScriptService.GF.Services.NPCLocomotion)
local TargetTracker = require(ServerScriptService.GF.Services.TargetTracker)
local NPCOperations = require(ServerScriptService.GF.Services.NPCOperations)

-- config ids map onto the spec's five archetypes: Scout is the Vanguard implementation,
-- Officer is the Commander implementation (S06-archetype reconciliation, audit 2026-11-26).
local ARCHETYPE = {
	Rifleman = "Rifleman",
	Scout = "Vanguard",
	Marksman = "Marksman",
	Heavy = "Heavy",
	Officer = "Commander",
	BastionWalker = "Heavy",
	HighMarshalVeyr = "Commander",
}
local function locoProfile(def: any)
	return NPCLocomotion.profileFor(ARCHETYPE[def.id] or "Default")
end

-- Tactical profiles (spec sections 21/22/27): how each archetype fights. These are weights and
-- preferences, not scripts — the same decision machinery produces visibly different behavior:
--   preferredRange: fraction of attackRange the soldier tries to hold (gaussian center d0).
--   minRangeFrac: below this fraction the position is actively bad (marksmen hate close fights).
--   repositionUrgency: how readily they slide/reposition under pressure (0..1).
--   coverCommit: how long they exploit a cover node before re-evaluating (seconds, base).
--   flankArc: width of the flanking swing (0 = no flanking).
--   suppressionShrug: fraction of suppression impulses ignored (heavies are hard to suppress).
--   retreatHpFrac: below this health fraction they fall back instead of holding (0 = never).
local TACTICAL = {
	Rifleman = { preferredRange = 0.45, minRangeFrac = 0.1, repositionUrgency = 0.7, coverCommit = 3, flankArc = 0.5, suppressionShrug = 0.2, retreatHpFrac = 0.0 }, -- fodder press: close hard, keep moving, never retreat — the mass dies in place
	Vanguard = { preferredRange = 0.18, minRangeFrac = 0.0, repositionUrgency = 0.85, coverCommit = 2.5, flankArc = 1.3, suppressionShrug = 0.35, retreatHpFrac = 0.0 }, -- spec: close engagement distance; 0.45 held them at mid-range (measured 34.8 studs minimum vs a static target)
	Marksman = { preferredRange = 0.9, minRangeFrac = 0.45, repositionUrgency = 0.65, coverCommit = 6, flankArc = 0.4, suppressionShrug = 0.1, retreatHpFrac = 0.35 },
	Heavy = { preferredRange = 0.7, minRangeFrac = 0.1, repositionUrgency = 0.15, coverCommit = 8, flankArc = 0.0, suppressionShrug = 0.8, retreatHpFrac = 0.0 },
	Commander = { preferredRange = 0.7, minRangeFrac = 0.2, repositionUrgency = 0.4, coverCommit = 6, flankArc = 0.5, suppressionShrug = 0.3, retreatHpFrac = 0.3 },
	Default = { preferredRange = 0.75, minRangeFrac = 0.15, repositionUrgency = 0.5, coverCommit = 5, flankArc = 0.7, suppressionShrug = 0.2, retreatHpFrac = 0.2 },
}
local function tacticalProfile(def: any)
	return TACTICAL[ARCHETYPE[def.id] or "Default"] or TACTICAL.Default
end

-- range quality (spec section 22): gaussian preference around the archetype's preferred distance.
-- Asymmetric: marksmen penalize too-close far more strongly than too-far.
local function rangeQuality(dist: number, attackRange: number, prof: any): number
	local d0 = attackRange * prof.preferredRange
	local sigma = attackRange * 0.25
	local delta = dist - d0
	if delta < 0 and dist < attackRange * prof.minRangeFrac then
		sigma = sigma * 0.5 -- inside the minimum: penalty tightens sharply
	end
	return math.exp(-(delta * delta) / (2 * sigma * sigma))
end

-- exposure-dependent accuracy (spec section 27): accuracy is a continuous causal process, not a
-- fixed hit probability. acquisition quality q builds exponentially while the target stays visible
-- and decays when contact breaks — initial detection never grants instant precision. dispersion
-- combines floor + acquisition + relative-motion + observation-uncertainty + suppression terms;
-- consecutive shots carry temporally correlated error (OU-like) so tracers track and walk rather
-- than snapping between unrelated positions. difficulty scales acquisition speed and floor within
-- bounds — ordinary infantry never reaches zero dispersion.
local ACQUIRE_RATES = { Easy = 0.35, Normal = 0.6, Hard = 0.9, Extreme = 1.2 }
local LOSS_RATE = 0.8 -- q decay rate when visual contact is broken
-- calibrated against measured hit rates (2026-11-26): strafing targets at 45 studs were hit only
-- 11% of the time at the original floor values — no battlefield pressure. these values target
-- roughly 20-30% against strafing exposure and 45-60% against stationary exposure on Normal.
-- progressive difficulty curve (2026-11-26 calibration sweep, stationary exposed 45 studs):
-- measured hitrate vs total sigma: 0.5->83% 0.7->77% 1.0->61% 1.3->24% 1.6->23%.
-- the earlier values straddled the cliff (Easy 9% vs Normal 77% — huge low-end jump, compressed
-- top end). these floors target a progressive ladder ~= Easy25/Normal50/Hard68/Extreme82 percent.
local SIGMA_FLOOR = { Easy = 1.05, Normal = 0.72, Hard = 0.52, Extreme = 0.38 } -- studs at 50 studs baseline; tuned for exposed stationary targets to be highly reliable while movement and cover create survival counterplay
local SIGMA_INITIAL = 4.2 -- acquisition dispersion at q=0, scaled by (1-q)^1.5 and range
local HIT_RADIUS = 1.3 -- torso half-extent in studs: error inside this is a hit
-- Enemy energy projectiles are fast enough to remain lethal but slow enough that movement after
-- trigger pull matters. Speeds are studs/sec; visual flight uses the same value as server delay.
local PROJECTILE_SPEED = {
	Rifleman = 245,
	Scout = 270,
	Marksman = 340,
	Heavy = 210,
	Officer = 250,
	SpectreAssault = 260,
	SpectreWeapons = 225,
	SpectrePrecision = 350,
	SpectreLeader = 260,
	SpectreSupport = 240,
	RevenantAssault = 270,
	RevenantWeapons = 235,
	RevenantPrecision = 360,
	RevenantLeader = 270,
	RevenantDefense = 225,
}
-- Difficulty controls how well soldiers lead moving targets. It never grants perfect future knowledge:
-- lateral acceleration, dodge rolls, and direction changes after trigger pull still create real misses.
local PROJECTILE_LEAD = { Easy = 0.45, Normal = 0.62, Hard = 0.78, Extreme = 0.90 }
local DIFFICULTY_CANONICAL = { easy = "Easy", normal = "Normal", hard = "Hard", extreme = "Extreme" }
local function canonicalDifficulty(value: any): string
	return DIFFICULTY_CANONICAL[string.lower(tostring(value or "Normal"))] or "Normal"
end
local function difficultyOf(actor: any): string
	-- External callers occasionally write lowercase difficulty ids. Accuracy must not silently
	-- collapse to Normal because of casing, especially on Hard/Extreme.
	return canonicalDifficulty(actor.def and workspace:GetAttribute("GF_OperationDifficulty") or "Normal")
end
local function tickAcquisition(actor: any, visible: boolean, dt: number)
	local diff = difficultyOf(actor)
	local k = ACQUIRE_RATES[diff] or ACQUIRE_RATES.Normal
	local q = actor.acquisition or 0
	if visible then
		q = 1 - (1 - q) * math.exp(-k * dt)
	else
		q = q * math.exp(-LOSS_RATE * dt)
	end
	actor.acquisition = math.clamp(q, 0, 1)
end

-- suppression (spec section 23): impulse-decay state. incoming fire events add impulses;
-- between events the pressure bleeds off exponentially. affects decisions, never the player.
local SUPPRESS_DECAY = 0.55 -- per second exponential decay constant
local SUPPRESS_MAX = 1.0
local SUPPRESS_ACT = 0.55 -- above this the soldier's behavior visibly changes
local function tickSuppression(actor: any, dt: number)
	actor.suppression = (actor.suppression or 0) * math.exp(-SUPPRESS_DECAY * (actor.suppressionRecovery or 1) * dt)
end
local function addSuppression(actor: any, impulse: number, prof: any)
	actor.suppression = math.min(SUPPRESS_MAX, (actor.suppression or 0) + impulse * (1 - prof.suppressionShrug))
end
local NPCNavigation = require(ServerScriptService.GF.Services.NPCNavigation)
local NPCPerception = require(ServerScriptService.GF.Services.NPCPerception)
local NPCSquads = require(ServerScriptService.GF.Services.NPCSquads)

-- tactics pass: an Officer's advance order suspends bounding (everyone moves); otherwise normal fire-team phase
local function boundPhase(model: Model): string?
	if NPCSquads.directive(model) == "advance" then
		return "move"
	end
	return NPCSquads.boundingPhase(model)
end

-- tactics pass: facing gate. Hostiles used to fire on the wind-up timer whether or not the body had finished turning
-- toward the target, so for a split second they shot while still facing sideways. facingError is the shortest-arc yaw
-- error (radians) between the locomotion facing and the direction to `to`. GF_NoFacingGate=true disables the gate (A/B).
local function facingError(actor: any, from: Vector3, to: Vector3): number
	local loco = actor.locomotion
	if not loco then
		return 0
	end
	local d = Vector3.new(to.X - from.X, 0, to.Z - from.Z)
	if d.Magnitude < 0.5 then
		return 0
	end
	return math.abs((NPCLocomotion.yawOf(d) - loco.yaw + math.pi) % (2 * math.pi) - math.pi)
end
local function facingGateOn(): boolean
	return workspace:GetAttribute("GF_NoFacingGate") ~= true
end


-- nav-aware movement intent (spec section 14): short hops steer directly; longer moves request
-- tactical waypoints from the navigation cache. When the cache misses the compute is queued and
-- the soldier steers directly meanwhile — nobody waits on pathfinding latency. Priority scales
-- with urgency: engaged 3, investigate 2, everything else 1.
-- patrol routes (spec section 30): geographically plausible loops around the squad's home region —
-- perimeter walks, not random wandering. waypoints are ground-snapped at generation time so the
-- route follows the terrain; the locomotion/nav layer handles local obstacles en route.
local function generatePatrolLoop(home: Vector3): { Vector3 }
	local wps = {}
	local radius = 26 + math.random() * 14
	local count = 4 + math.random(2) -- 4-6 points
	local baseAngle = math.random() * math.pi * 2
	local patrolParams = RaycastParams.new()
	patrolParams.FilterType = Enum.RaycastFilterType.Exclude
	local actorsFolder = workspace:FindFirstChild("ActiveActors")
	patrolParams.FilterDescendantsInstances = actorsFolder and { actorsFolder } or {}
	patrolParams.IgnoreWater = true
	for i = 1, count do
		local angle = baseAngle + (i / count) * math.pi * 2
		local candidate = home + Vector3.new(math.cos(angle) * radius, 0, math.sin(angle) * radius)
		-- ground snap: probe down through vegetation-free space; waypoints sit on real terrain.
		-- deep probe: baked terrain relief spans hundreds of studs (Teton 24-1156), so a shallow
		-- probe silently drops every downhill waypoint and the loop collapses empty.
		local probe = workspace:Raycast(candidate + Vector3.new(0, 120, 0), Vector3.new(0, -500, 0), patrolParams)
		if probe then
			wps[#wps + 1] = Vector3.new(candidate.X, probe.Position.Y, candidate.Z)
		end
	end
	return wps
end

local function navMove(actor: any, model: Model, destination: Vector3, speedClass: string, stopRadius: number, priority: number?)
	local root = model.PrimaryPart
	if not root then
		return
	end
	local dist = (destination - root.Position).Magnitude
	if dist > 30 then
		local wps = NPCNavigation.waypointsFor(model, root.Position, destination, priority or 1)
		if wps and #wps > 1 then
			NPCLocomotion.followPath(actor.locomotion, wps, speedClass, stopRadius)
			return
		end
	end
	NPCLocomotion.moveTo(actor.locomotion, destination, speedClass, stopRadius)
end

local EnemyService = {}

local TICK = 0.2
-- Contact reports are meaningful events, not per-tick presentation spam. A spotter retransmits
-- only when the target/position/time changes materially, and each squad has a small number of
-- concurrent radio transmissions so eight soldiers seeing the same player do not allocate eight
-- delayed scans and remote events every think tick.
local CONTACT_REPORT_INTERVAL = 3.0
local CONTACT_REPORT_MOVEMENT = 18
local CONTACT_REPORT_MAX_PARALLEL = 2
local STATE_PUBLISH_HOLD = 0.75
local STATE_PUBLISH_IMMEDIATE = {
	Dead = true,
	Stunned = true,
	CallReinforcements = true,
}
local actors: { [Model]: any } = {}
local folder: Folder? = nil

local attributeWriteCount = 0
local enemyActionEventCount = 0
local attributeWriteCounts: { [string]: number } = {}
local enemyActionEventCounts: { [string]: number } = {}

local function publishAttr(instance: Instance, key: string, value: any)
	if instance:GetAttribute(key) ~= value then
		attributeWriteCount += 1
		attributeWriteCounts[key] = (attributeWriteCounts[key] or 0) + 1
		instance:SetAttribute(key, value)
	end
end

-- Perception model (S06-008..014): evidence accumulation with a very wide peripheral field,
-- near-proximity presence awareness, weapon-dependent hearing, and uncertainty-aware memory decay.
local PROXIMITY_RANGE = 14
local HEARING_RANGE = 90
local CONFIDENCE_TAU = 4 -- seconds; confidence = exp(-age/4)
-- Reaction delay bands per difficulty (S06-009): uniform sample applied once when a hostile first
-- transitions into Engage, so Easy hostiles telegraph their reaction and Extreme ones snap.
local REACTION_BANDS = {
	Easy = { 0.5, 0.9 },
	Normal = { 0.25, 0.6 },
	Hard = { 0.2, 0.45 },
	Extreme = { 0.15, 0.35 },
}
local CONFIDENCE_GIVE_UP = 0.2 -- below this (~6.4s stale) the actor returns home
local SEARCH_RADIUS = 18
local SEARCH_MAX_AGE = 24 -- tactics pass: a disciplined squad hunts a lost contact, it does not shrug it off in 9s

local function getFolder(): Folder
	if folder and folder.Parent then
		return folder
	end
	local f = workspace:FindFirstChild("ActiveActors")
	if not f then
		f = Instance.new("Folder"); f.Name = "ActiveActors"; f.Parent = workspace
	end
	folder = f :: Folder
	return folder :: Folder
end

local PALETTE = {
	Standard = { armor = Color3.fromRGB(38, 40, 52), plate = Color3.fromRGB(224, 219, 205), light = Color3.fromRGB(196, 138, 58) },
	Specialist = { armor = Color3.fromRGB(30, 32, 44), plate = Color3.fromRGB(228, 222, 208), light = Color3.fromRGB(170, 120, 200) },
	Elite = { armor = Color3.fromRGB(24, 26, 36), plate = Color3.fromRGB(236, 230, 214), light = Color3.fromRGB(206, 120, 60) },
	Boss = { armor = Color3.fromRGB(18, 20, 28), plate = Color3.fromRGB(240, 234, 220), light = Color3.fromRGB(214, 96, 44) },
}

local function part(name: string, size: Vector3, color: Color3, material: Enum.Material): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.Color = color
	p.Material = material
	p.Anchored = false
	p.CanCollide = false
	p.CanQuery = true
	p.CanTouch = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	return p
end

-- Baked hero squad templates (ServerStorage.GF.Art), one per Ascendancy role. Anything not listed keeps AscendancyTrooper.
local HERO_TEMPLATE = {
	SpectreLeader = "Hero_Asc2_Commander",
	SpectreAssault = "Hero_Asc2_Vanguard",
	SpectreWeapons = "Hero_Asc2_Heavy",
	SpectrePrecision = "Hero_Asc2_Marksman",
	SpectreSupport = "Hero_Asc2_Rifleman",
	RevenantLeader = "Hero_Asc2_Archon",
	RevenantAssault = "Hero_Asc2_Vanguard",
	RevenantWeapons = "Hero_Asc2_Heavy",
	RevenantPrecision = "Hero_Asc2_Marksman",
	RevenantDefense = "Hero_Asc2_Heavy",
	Rifleman = "Hero_Asc2_Rifleman",
	Scout = "Hero_Asc2_Vanguard",
	Marksman = "Hero_Asc2_Marksman",
	Heavy = "Hero_Asc2_Heavy",
	Officer = "Hero_Asc2_Commander",
}

local function buildModel(def: any, cframe: CFrame): Model
	local palette = PALETTE[def.tier] or PALETTE.Standard
	local scale = def.tier == "Boss" and 2.2 or (def.tier == "Elite" and 1.25 or 1)

	local model = Instance.new("Model")
	model.Name = def.id

	local root = part("Root", Vector3.new(2, 2, 1) * scale, palette.armor, Enum.Material.Metal)
	root.CFrame = cframe
	root.Anchored = true
	root.Transparency = 1
	root.CanQuery = false
	root.Parent = model
	model.PrimaryPart = root

	local torso = part("Torso", Vector3.new(2.1, 2.4, 1.2) * scale, palette.armor, Enum.Material.Metal)
	torso.CFrame = cframe * CFrame.new(0, 0, 0)
	torso.Parent = model

	local plate = part("ChestPlate", Vector3.new(1.7, 1.3, 0.5) * scale, palette.plate, Enum.Material.Slate)
	plate.CFrame = cframe * CFrame.new(0, 0.35 * scale, -0.6 * scale)
	plate.Parent = model

	local head = part("Head", Vector3.new(1.15, 1.35, 1.15) * scale, palette.armor, Enum.Material.Metal)
	head.CFrame = cframe * CFrame.new(0, 1.85 * scale, 0)
	head.Parent = model

	local visor = part("Visor", Vector3.new(0.85, 0.3, 0.2) * scale, palette.light, Enum.Material.Neon)
	visor.CFrame = cframe * CFrame.new(0, 1.85 * scale, -0.55 * scale)
	visor.Parent = model

	local shoulderL = part("ShoulderL", Vector3.new(0.85, 0.7, 1.0) * scale, palette.plate, Enum.Material.Slate)
	shoulderL.CFrame = cframe * CFrame.new(-1.25 * scale, 0.85 * scale, 0)
	shoulderL.Parent = model

	local shoulderR = part("ShoulderR", Vector3.new(0.85, 0.7, 1.0) * scale, palette.plate, Enum.Material.Slate)
	shoulderR.CFrame = cframe * CFrame.new(1.25 * scale, 0.85 * scale, 0)
	shoulderR.Parent = model

	local legL = part("LegL", Vector3.new(0.7, 1.9, 0.8) * scale, palette.armor, Enum.Material.Metal)
	legL.CFrame = cframe * CFrame.new(-0.5 * scale, -2.05 * scale, 0)
	legL.Parent = model

	local legR = part("LegR", Vector3.new(0.7, 1.9, 0.8) * scale, palette.armor, Enum.Material.Metal)
	legR.CFrame = cframe * CFrame.new(0.5 * scale, -2.05 * scale, 0)
	legR.Parent = model

	local weapon = part("Weapon", Vector3.new(0.28, 0.28, 1.9) * scale, palette.armor, Enum.Material.Metal)
	weapon.CFrame = cframe * CFrame.new(0.85 * scale, -0.2 * scale, -0.9 * scale)
	weapon.Parent = model

	-- S11 exposed weak point: archetypes whose config carries a bonus multiplier grow a visible
	-- power core — a glowing vulnerable node offset high on the back plate, so flanking or
	-- precision fire is rewarded per spec. The combat service reads the WeakPoint attribute on hit.
	-- Hero troops (Hero_Asc_*): head is the ONLY weak point, so no back-mounted core is built.
	if not HERO_TEMPLATE[def.id] and (tonumber(def.weakPointMultiplier) or 1) > 1 then
		local core = part("WeakCore", Vector3.new(0.68, 0.68, 0.42) * scale, palette.light, Enum.Material.Neon)
		core.CFrame = cframe * CFrame.new(0, 0.55 * scale, 0.82 * scale)
		core.Transparency = 0
		core.Anchored = false
		core:SetAttribute("WeakPoint", tonumber(def.weakPointMultiplier))
		core.Parent = model
		local coreWeld = Instance.new("WeldConstraint")
		coreWeld.Part0 = root
		coreWeld.Part1 = core
		coreWeld.Parent = core
	end
	for _, p in model:GetChildren() do
		if p:IsA("BasePart") and p ~= root and p.Name ~= "WeakCore" then
			p.Anchored = false
			-- Hit volumes only: the authored rig supplies all visible geometry.
			p.Transparency = 1
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = root
			weld.Part1 = p
			weld.Parent = p
		end
	end

	-- Authored character rig is the visible body; primitive parts are invisible hit volumes.
	-- Do not make them visible: the rig replaces the block silhouette entirely.
	local rig = nil
	local isHero = false
	local heroName = HERO_TEMPLATE[def.id]
	if heroName then
		rig = ArtService.clone(heroName)
		isHero = rig ~= nil
	end
	if not rig then
		rig = ArtService.clone("AscendancyTrooper")
	end
	if rig then
		-- Hero squad rigs are authored taller than the 6.87-stud player (7.3-8.4); tier scale is not stacked on them.
		local rigScale = isHero and 1 or scale
		-- Stock AscendancyTrooper is authored facing +Z (needs the 180 turn); Hero_Asc_* rigs face -Z already.
		rig:PivotTo(isHero and cframe or (cframe * CFrame.Angles(0, math.rad(180), 0)))
		local hum = rig:FindFirstChildOfClass("Humanoid")
		if hum then
			hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			hum.MaxHealth = math.huge
			hum.Health = math.huge
			hum.WalkSpeed = 0
			hum.JumpPower = 0
		end
		-- Seat the rig on the same ground plane the logic root uses so feet never
		-- sink into terrain regardless of tier scale.
		local bcf, bsize = rig:GetBoundingBox()
		local feetY = bcf.Position.Y - bsize.Y * 0.5
		local groundY = root.Position.Y - 3.1 * scale
		if math.abs(groundY - feetY) > 0.05 then
			rig:PivotTo(rig:GetPivot() + Vector3.new(0, groundY - feetY, 0))
		end
		local rigRoot = rig:FindFirstChild("HumanoidRootPart") :: BasePart?
		if rigRoot then
			rigRoot.Anchored = false
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = root
			weld.Part1 = rigRoot
			weld.Parent = rigRoot
		end
		for _, d in rig:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = false
				d.CanCollide = false
				d.CanQuery = false
				d.CanTouch = false
				d.Massless = true
				if rigScale ~= 1 then d.Size = d.Size * rigScale end
			end
		end
		rig.Parent = model
		rig:SetAttribute("GFEnemyRig", true)
		for _, p in model:GetChildren() do
			if p:IsA("BasePart") and p ~= root and p.Name ~= "WeakCore" then p.Transparency = 1 end
		end
		if isHero then
			-- Refit the invisible hit volumes to the authored 7.3-8.4 stud body (they were sized for the old
			-- 2.4-stud blockout). Head = the ONLY weak point (config multiplier, 1.5x floor like CombatService).
			local function fit(volName: string, partNames: { string }, pad: number)
				local vol = model:FindFirstChild(volName)
				if not (vol and vol:IsA("BasePart")) then return end
				local lo: Vector3? = nil
				local hi: Vector3? = nil
				for _, pn in partNames do
					local rp = rig:FindFirstChild(pn)
					if rp and rp:IsA("BasePart") then
						local h = rp.Size * 0.5
						for _, sx in { -1, 1 } do
							for _, sy in { -1, 1 } do
								for _, sz in { -1, 1 } do
									local lp = cframe:PointToObjectSpace((rp.CFrame * CFrame.new(h.X * sx, h.Y * sy, h.Z * sz)).Position)
									lo = lo and Vector3.new(math.min(lo.X, lp.X), math.min(lo.Y, lp.Y), math.min(lo.Z, lp.Z)) or lp
									hi = hi and Vector3.new(math.max(hi.X, lp.X), math.max(hi.Y, lp.Y), math.max(hi.Z, lp.Z)) or lp
								end
							end
						end
					end
				end
				if not (lo and hi) then return end
				for _, c in vol:GetChildren() do
					if c:IsA("WeldConstraint") then c:Destroy() end
				end
				vol.Size = (hi - lo) + Vector3.one * pad
				vol.CFrame = cframe * CFrame.new((lo + hi) * 0.5)
				local w = Instance.new("WeldConstraint")
				w.Part0 = root
				w.Part1 = vol
				w.Parent = vol
			end
			fit("Head", { "Head" }, 0.2)
			fit("Torso", { "UpperTorso", "LowerTorso" }, 0)
			fit("ShoulderL", { "UpperArmL", "LowerArmL", "HandL" }, 0)
			fit("ShoulderR", { "UpperArmR", "LowerArmR", "HandR" }, 0)
			fit("LegL", { "UpperLegL", "LowerLegL", "FootL" }, 0)
			fit("LegR", { "UpperLegR", "LowerLegR", "FootR" }, 0)
			fit("Weapon", { "Rifle" }, 0)
			-- decorative primitives must not intercept shots (Visor would shadow the head at 1x)
			for _, n in { "ChestPlate", "Visor" } do
				local v = model:FindFirstChild(n)
				if v and v:IsA("BasePart") then v.CanQuery = false end
			end
			local headVol = model:FindFirstChild("Head")
			if headVol then
				local wpm = tonumber(def.weakPointMultiplier) or 1
				headVol:SetAttribute("WeakPoint", wpm > 1 and wpm or 1.5)
			end
		end
		model:SetAttribute("HasRig", true)
	end

	model:SetAttribute("GFEnemy", true)
	model:SetAttribute("EnemyId", def.id)
	model:SetAttribute("Tier", def.tier)
	model:SetAttribute("Health", def.health)
	model:SetAttribute("MaxHealth", def.health)
	model:SetAttribute("Shield", def.shield or 0)
	model:SetAttribute("MaxShield", def.shield or 0)
	model:SetAttribute("Dead", false)
	model:SetAttribute("Scale", scale)
	-- Armour mitigation is per archetype in the spec (Heavy 0.75, Commander 0.9).
	model:SetAttribute("ArmorFactor", tonumber(def.armorFactor) or 1)
	model.Parent = getFolder()

	return model
end

-- S04-053: the EMP disable. Pure over the attribute and a clock reading so both the live tick path and the
-- unit checks use exactly one definition of "stunned".
function EnemyService.isStunned(model: Instance, now: number?): boolean
	local untilValue = model and model:GetAttribute("EMPStunUntil")
	if type(untilValue) ~= "number" then
		return false
	end
	local clock = now or os.clock()
	if clock < untilValue then
		return true
	end
	-- Expire it so a stale attribute cannot look like a permanent stun to anything that later reads it.
	model:SetAttribute("EMPStunUntil", nil)
	return false
end
function EnemyService.spawn(enemyId: string, position: Vector3, allowDuringProbe: boolean?): Model?
	if workspace:GetAttribute("GF_AIProbeIsolation") == true and allowDuringProbe ~= true then
		return nil
	end
	local def = Enemies.get(enemyId)
	if not def then
		warn("[GF] unknown enemy " .. tostring(enemyId))
		return nil
	end
	local groundParams = RaycastParams.new()
	groundParams.FilterType = Enum.RaycastFilterType.Exclude
	groundParams.IgnoreWater = true
	local spawnIgnore: { Instance } = {}
	local activeActors = workspace:FindFirstChild("ActiveActors")
	if activeActors then table.insert(spawnIgnore, activeActors) end
	local vegetation = workspace:FindFirstChild("GFVegetation")
	if vegetation then table.insert(spawnIgnore, vegetation) end
	for _, plr in ipairs(Players:GetPlayers()) do
		if plr.Character then table.insert(spawnIgnore, plr.Character) end
	end
	local ground = nil
	for _ = 1, 5 do
		groundParams.FilterDescendantsInstances = spawnIgnore
		ground = workspace:Raycast(position + Vector3.new(0, 40, 0), Vector3.new(0, -160, 0), groundParams)
		if not ground or ground.Instance == workspace.Terrain or ground.Instance.CanCollide then
			break
		end
		table.insert(spawnIgnore, ground.Instance:FindFirstAncestorOfClass("Model") or ground.Instance)
	end
	-- S06-035: the ray starts 40 studs up, so under a low roof its first hit is the roof's TOP surface and the
	-- enemy is placed on the ceiling (measured: six of six spawns landed ~31 studs above the player indoors).
	-- A "ground" above the requested point is never valid ground, so fall back to the requested height.
	local groundY = ground and ground.Position.Y or position.Y
	if groundY > position.Y + 2 then
		groundY = position.Y
	end
	local scaleHint = def.tier == "Boss" and 2.2 or (def.tier == "Elite" and 1.25 or 1)
	local model = buildModel(def, CFrame.new(Vector3.new(position.X, groundY + 3.1 * scaleHint, position.Z)))
	-- S06-032: difficulty scales enemy HP, damage and attack cadence (rate). Applied at spawn so a mid-mission
	-- difficulty change cannot retroactively alter already-spawned enemies.
	local mods = Difficulties.modifiersFor(workspace:GetAttribute("GF_OperationDifficulty"))
	local scaledHealth = math.max(1, math.floor((tonumber(def.health) or 1) * mods.hp + 0.5))
	model:SetAttribute("Health", scaledHealth)
	model:SetAttribute("MaxHealth", scaledHealth)
	model:SetAttribute("DamageMultiplier", mods.damage)
	model:SetAttribute("CadenceRate", mods.cadence)
	model:SetAttribute("Difficulty", tostring(workspace:GetAttribute("GF_OperationDifficulty") or "Normal"))
	model:SetAttribute("SpawnSeed", math.random() * 997)
	local scaleNum = def.tier == "Boss" and 2.2 or (def.tier == "Elite" and 1.25 or 1)
	-- Controlled per-soldier variance: ordinary soldiers diverge visibly, elite operators remain
	-- more consistent. These scales alter orientation tempo and recovery, never damage or health.
	local consistency = def.tier == "Elite" and 0.45 or (def.tier == "Specialist" and 0.75 or 1)
	local function vary(spread: number): number
		return 1 + (math.random() * 2 - 1) * spread * consistency
	end
	local investigateMean = def.tier == "Elite" and 0.18 or 0.34
	local investigateSpread = (def.tier == "Elite" and 0.07 or 0.18) * consistency
	actors[model] = {
		reactionScale = vary(0.22),
		suppressionRecovery = vary(0.28) * (def.tier == "Elite" and 1.18 or 1),
		investigateDelay = math.max(0, investigateMean + (math.random() * 2 - 1) * investigateSpread),
		def = def,
		home = position,
		nextTick = os.clock() + math.random() * TICK,
		schedulerJitter = math.random(),
		nextAttack = 0,
		target = nil :: Player?,
		telegraphUntil = 0,
		telegraphTarget = nil :: Player?,
		behavior = def.behavior or "Guard",
		repositionUntil = 0,
		repositionDir = nil :: Vector3?,
		shotsSinceMove = 0,
		burstsSinceReload = 0,
		reloadingUntil = 0,
		deadAt = 0,
		groundOffset = 3.1 * scaleNum,
		locomotion = NPCLocomotion.newState(model.PrimaryPart and (model.PrimaryPart :: BasePart).Position or position, 0),
		perception = NPCPerception.newState(),
		squad = NPCSquads.assign(model, position, ARCHETYPE[def.id] or "Default"),
	}
	return model
end

-- Ballistic LOS. The target itself is already excluded, so ANY hit along the segment is cover.
-- The old 3-stud endpoint tolerance treated trees/rocks immediately in front of a hidden player
-- as if they were the target; that is why enemies appeared to shoot straight through hard cover.
local function raycastObstruction(from: Vector3, to: Vector3, ignore: { Instance }): RaycastResult?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.IgnoreWater = true
	return workspace:Raycast(from, to - from, params)
end

local function lineOfSight(from: Vector3, to: Vector3, ignore: { Instance }): boolean
	return raycastObstruction(from, to, ignore) == nil
end

local function pointSegmentDistance(point: Vector3, a: Vector3, b: Vector3): number
	local ab = b - a
	local lenSq = ab:Dot(ab)
	if lenSq <= 1e-5 then
		return (point - a).Magnitude
	end
	local t = math.clamp((point - a):Dot(ab) / lenSq, 0, 1)
	return (point - (a + ab * t)).Magnitude
end

-- Server-side muzzle approximation. The visible rig is client-animated, but the invisible weapon
-- volume is welded to the authoritative body and gives a stable projectile origin.
local function projectileMuzzle(model: Model, root: BasePart): Vector3
	local weapon = model:FindFirstChild("Weapon", true) or model:FindFirstChild("Rifle", true)
	if weapon and weapon:IsA("BasePart") then
		return weapon.Position + root.CFrame.LookVector * math.max(0.55, weapon.Size.Z * 0.5)
	end
	return root.Position + Vector3.new(0, 1.25, 0) + root.CFrame.LookVector * 1.15
end

-- Diagnostic attributes are useful in dev probes but are not consumed by clients.
-- Keep them behind GF_AIDebug so normal combat does not pay replication cost for telemetry.
local function publishDebugAttr(instance: Instance, key: string, value: any)
	if workspace:GetAttribute("GF_AIDebug") == true then
		publishAttr(instance, key, value)
	elseif instance:GetAttribute(key) ~= nil then
		instance:SetAttribute(key, nil)
	end
end

-- Diegetic squad/individual cues. VFX owns sound/presentation; the server only emits intent.
local function enemyAction(model: Model, action: string, data: any?)
	local container = ReplicatedStorage:FindFirstChild("GF") and ReplicatedStorage.GF:FindFirstChild("Remotes")
	local remote = container and container:FindFirstChild("EnemyAction")
	if remote and remote:IsA("RemoteEvent") then
		enemyActionEventCount += 1
		enemyActionEventCounts[action] = (enemyActionEventCounts[action] or 0) + 1
		remote:FireAllClients(model, action, data)
	end
end

-- Readable state transitions are meaningful squad events, not per-actor noise. The first soldier
-- in a squad to enter a state speaks for the group; subsequent members stay quiet for a few seconds.
local STATE_CUES = {
	Investigate = { action = "investigate", cooldown = 7 },
	Search = { action = "search", cooldown = 7 },
	Return = { action = "give_up", cooldown = 10 },
	Flank = { action = "flank", cooldown = 6 },
	Suppressed = { action = "suppressed", cooldown = 5 },
}

local function emitSquadCue(model: Model, actor: any, key: string, action: string, cooldown: number)
	local now = os.clock()
	local holder: any = actor.squad or actor
	holder.stateCues = holder.stateCues or {}
	if now - (holder.stateCues[key] or -999) < cooldown then
		return
	end
	holder.stateCues[key] = now
	enemyAction(model, action)
end

local function emitStateCue(model: Model, actor: any, state: string)
	local cue = STATE_CUES[state]
	if cue then
		emitSquadCue(model, actor, "state:" .. state, cue.action, cue.cooldown)
	end
end

-- Soft concealment cache. Decorative foliage deliberately does not block bullets, but it should
-- still affect whether a soldier can visually separate a player from the brush. The map generation
-- writes thousands of small non-query meshes, so density is cached in coarse cells once per mission.
local foliageGrid: { [string]: number }? = nil
local FOLIAGE_CELL = 18
local function buildFoliageGrid()
	local grid: { [string]: number } = {}
	local folder = workspace:FindFirstChild("GFVegetation")
	if folder then
		for _, d in folder:GetDescendants() do
			if d:IsA("BasePart") and not d.CanQuery then
				local size = d.Size
				local weight = math.clamp(math.max(size.X, size.Z) / 9, 0.2, 1.8)
				local key = math.floor(d.Position.X / FOLIAGE_CELL) .. ":" .. math.floor(d.Position.Z / FOLIAGE_CELL)
				grid[key] = (grid[key] or 0) + weight
			end
		end
	end
	foliageGrid = grid
end

local function foliageConcealmentAt(pos: Vector3): number
	if not foliageGrid then
		buildFoliageGrid()
	end
	local grid = foliageGrid
	if not grid then
		return 0
	end
	local cx, cz = math.floor(pos.X / FOLIAGE_CELL), math.floor(pos.Z / FOLIAGE_CELL)
	local sum, cells = 0, 0
	for dx = -1, 1 do
		for dz = -1, 1 do
			sum += grid[(cx + dx) .. ":" .. (cz + dz)] or 0
			cells += 1
		end
	end
	-- dense brush meaningfully degrades recognition, but never grants invisibility by itself
	return math.clamp((sum / cells) / 5.5, 0, 0.45)
end

-- Evaluate whether a flanking lane is hidden from the target. The maneuver is still simple, but
-- side selection is no longer coin-flip geometry: a lane behind rocks/trunks is preferred.
local function flankLaneScore(model: Model, targetCharacter: Model, origin: Vector3, targetPos: Vector3, side: number): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { model, targetCharacter }
	params.IgnoreWater = true
	local flat = (targetPos - origin) * Vector3.new(1, 0, 1)
	if flat.Magnitude < 1 then
		return 0
	end
	local fwd = flat.Unit
	local perp = Vector3.new(-fwd.Z, 0, fwd.X) * side
	local eyeTarget = targetPos + Vector3.new(0, 1.5, 0)
	local concealed = 0
	for _, frac in ipairs({ 0.35, 0.65, 1.0 }) do
		local lane = origin + (fwd * 0.55 + perp * 0.9).Unit * math.min(flat.Magnitude * 0.6, 24) * frac
		local eye = lane + Vector3.new(0, 1.6, 0)
		if workspace:Raycast(eyeTarget, eye - eyeTarget, params) then
			concealed += 1
		end
	end
	return concealed + math.random() * 0.35
end

local function nearestSentry(model: Model, origin: Vector3, def: any): (Model?, number)
	local folder = workspace:FindFirstChild("GameplayEffects")
	local best, bestDist = nil, math.huge
	if not folder then
		return nil, bestDist
	end
	for _, sentry in folder:GetChildren() do
		if sentry:IsA("Model") and sentry:GetAttribute("GFSentryDestructible") == true and (tonumber(sentry:GetAttribute("Health")) or 0) > 0 then
			local base = sentry.PrimaryPart
			if base then
				local dist = (base.Position - origin).Magnitude
				if dist <= def.sightRange and dist < bestDist then
					local params = RaycastParams.new()
					params.FilterType = Enum.RaycastFilterType.Exclude
					params.FilterDescendantsInstances = { model }
					local hit = workspace:Raycast(origin, base.Position - origin, params)
					if hit == nil or hit.Instance:IsDescendantOf(sentry) then
						best, bestDist = sentry, dist
					end
				end
			end
		end
	end
	return best, bestDist
end

function EnemyService.damageSentry(sentry: Model, amount: number, sourceId: string?)
	local health = (tonumber(sentry:GetAttribute("Health")) or 0) - math.max(0, amount)
	sentry:SetAttribute("Health", math.max(0, health))
	sentry:SetAttribute("GFSentryLastHitBy", sourceId)
	if health <= 0 and sentry.Parent then
		workspace:SetAttribute("GF_LastSentryDestroyed", string.format("%s:%s", sentry.Name, tostring(sourceId)))
		sentry:Destroy()
	end
end

local SpatialGrid = require(script.Parent.SpatialGrid)
-- S06-003: player positions feed the shared spatial grid once per heartbeat; perception then reads
-- the grid's broad-phase cells instead of scanning the full player list per hostile per tick.
task.spawn(function()
	while true do
		task.wait(0.25)
		SpatialGrid.clear()
		for _, plr in ipairs(Players:GetPlayers()) do
			local root = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
			if root then
				SpatialGrid.insert(plr, (root :: BasePart).Position)
			end
		end
	end
end)

-- Exposure sampling (spec section 17): two representative points — head and upper torso.
-- V is the weighted visibility 0..1. Cheap filters run before any raycast: range, FOV periphery.
local exposureParams = RaycastParams.new()
exposureParams.FilterType = Enum.RaycastFilterType.Exclude
exposureParams.IgnoreWater = true
local function sampleExposure(model: Model, origin: Vector3, character: Model, targetRoot: BasePart): number
	local head = character:FindFirstChild("Head")
	exposureParams.FilterDescendantsInstances = { model, character }
	local visible = 0
	local samples = 0
	-- eye height offset: soldiers look from their head, not their center
	local eye = origin + Vector3.new(0, 1.6, 0)
	for _, samplePart in ipairs({ head, targetRoot }) do
		if samplePart and samplePart:IsA("BasePart") then
			samples += 1
			local aim = (samplePart :: BasePart).Position + Vector3.new(0, samplePart == head and 0.3 or 1.0, 0)
			local hit = workspace:Raycast(eye, aim - eye, exposureParams)
			-- strict obstruction: any hit before the target blocks (no more 3-stud tolerance)
			if not hit or (aim - hit.Position).Magnitude < 0.6 then
				visible += 1
			end
		end
	end
	if samples == 0 then
		return 0
	end
	local hardExposure = visible / samples
	-- foliage is soft concealment: it does not stop bullets, but it breaks up the visual silhouette.
	return hardExposure * (1 - foliageConcealmentAt(targetRoot.Position))
end

-- perceiveTargets (spec sections 17/20): evidence-accumulation detection with threat selection.
-- Returns the best currently-visible detected target and its distance. Side effects: evidence
-- accumulates per candidate, visual observations refresh memory, alertness rises on contact.
local function perceiveTargets(model: Model, origin: Vector3, def: any, actor: any, dt: number): (Player?, number?)
	local perception = actor.perception
	if not perception then
		return nil, nil
	end
	local forward = model.PrimaryPart and model.PrimaryPart.CFrame.LookVector or Vector3.zAxis
	local flatFwd = Vector3.new(forward.X, 0, forward.Z)
	local now = os.clock()
	local best: Player? = nil
	local bestDist = math.huge
	local bestScore = -math.huge
	for _, player in SpatialGrid.query(origin, def.sightRange) do
		local character = player.Character
		if player:GetAttribute("GF_Aboard") == true then
			continue
		end
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not character or not humanoid or humanoid.Health <= 0 then
			continue
		end
		local st = State.get(player)
		if st and st.downed then
			continue
		end
		local targetRoot = character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not targetRoot then
			continue
		end
		local dist = (targetRoot.Position - origin).Magnitude
		if dist > def.sightRange then
			continue
		end
		-- Active visual model: a very wide flat peripheral envelope plus close-range presence.
		-- Alertness accelerates evidence accumulation; it does not change the geometric envelope.
		local toTarget = targetRoot.Position - origin
		local flatTo = Vector3.new(toTarget.X, 0, toTarget.Z)
		local alignment = -1
		if flatTo.Magnitude > 0.1 and flatFwd.Magnitude > 0.1 then
			alignment = flatTo.Unit:Dot(flatFwd.Unit)
		end
		local inProximity = dist <= PROXIMITY_RANGE
		if inProximity then
			alignment = 1 -- proximity presence: full attention regardless of facing
		end
		-- exposure sampling only when cheap filters pass (spec: expensive checks last)
		local exposure = 0
		if alignment >= NPCPerception.PERIPHERAL_ALIGNMENT or inProximity then
			if lineOfSight(origin, targetRoot.Position, { model, character }) then
				exposure = sampleExposure(model, origin, character, targetRoot)
			end
		end
		-- evidence accumulation (spec detection-rate model)
		local targetSpeed = targetRoot.AssemblyLinearVelocity.Magnitude
		NPCPerception.accumulate(perception, player, exposure, alignment, dist, def.sightRange, targetSpeed, dt)
		if NPCPerception.isDetected(perception, player) and exposure > 0 then
			-- direct visual contact: refresh memory with the legitimate observation
			NPCPerception.observeVisual(perception, player, targetRoot.Position, targetRoot.AssemblyLinearVelocity)
			-- tracking architecture v1: feed the estimator the same legitimate visual observation
			actor.tracking = actor.tracking or {}
			local trk = actor.tracking[player]
			if not trk then
				trk = TargetTracker.newState()
				actor.tracking[player] = trk
			end
			TargetTracker.observe(trk, targetRoot.Position, os.clock())
			-- threat selection (spec section 20): damage threat + visibility + distance + confidence,
			-- persistence bonus for the current target so soldiers don't flicker between victims
			local threat = 0
			if actor.recentThreat and actor.recentThreat[player] then
				threat = math.exp(-(now - actor.recentThreat[player]) / 8)
			end
			local distanceSuitability = 1 - math.clamp(dist / math.max(1, def.sightRange), 0, 1)
			local persistence = (actor.target == player) and 0.18 or 0
			local score = 0.30 * threat + 0.25 * exposure + 0.20 * distanceSuitability + 0.25 * 1.0 + persistence
			if score > bestScore then
				best = player
				bestDist = dist
				bestScore = score
			end
		end
	end
	return best, bestDist
end

-- S04-057: corpses collapse and persist 12-25s with collisions off, capped at 12 nearby so a big
-- fight cannot pile up permanent body physics. When the cap is exceeded the oldest corpse goes early.
local corpses: { { model: Model, born: number } } = {}
local CORPSE_CAP = 12
local function die(model: Model, actor: any)
	if model.PrimaryPart then
		local enemyDef = actor.def or Enemies.get(model:GetAttribute("EnemyId") or "Rifleman")
		NPCOperations.noteCasualty(model.PrimaryPart.Position, {
			squadId = actor.squad and actor.squad.id or nil,
			archetype = enemyDef.id,
			cost = EncounterHierarchy.enemyPressureCost(enemyDef.id),
		})
	end
	NPCNavigation.cleanup(model)
	NPCSquads.release(model)
	actor.deadAt = os.clock()
	pcall(function()
		require(script.Parent.CacheService).onEnemyKilled(model, nil)
	end)
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.CanQuery = false
			p.CanCollide = false
			p.Anchored = true
		end
	end
	-- randomized 12-25s corpse lifetime per spec
	local lifetime = 12 + math.random() * 13
	actor.corpseUntil = actor.deadAt + lifetime
	table.insert(corpses, { model = model, born = actor.deadAt })
	-- cap enforcement: drop the oldest corpse early when the pile exceeds 12
	while #corpses > CORPSE_CAP do
		local oldest = table.remove(corpses, 1)
		if oldest.model and oldest.model.Parent and oldest.model ~= model then
			local a = actors[oldest.model]
			if a then
				a.corpseUntil = os.clock() + 0.5 -- sink out almost immediately
			end
		end
	end
	task.delay(lifetime + 1.5, function()
		actors[model] = nil
		if model.Parent then
			model:Destroy()
		end
	end)
end


-- S11 FSM conformance: the spec names thirteen behaviour states. The tick already performs these
-- behaviours but never labelled them, which made live hostiles read nil-state and unverifiable.
-- The resolver derives the spec vocabulary from what the actor is actually doing this tick and
-- publishes it on every live hostile every tick. Priority order matters: transient combat states
-- outrank movement states, which outrank awareness states.
local function resolveSpecState(model: Model, actor: any): string
	if model:GetAttribute("Dead") then
		return "Dead"
	end
	if EnemyService.isStunned(model) then
		return "Stunned"
	end
	if model:GetAttribute("CallingUntil") ~= nil then
		return "CallReinforcements"
	end
	if actor.retreating == true then
		return "Retreat"
	end
	local now = os.clock()
	if actor.telegraphUntil and now < actor.telegraphUntil then
		return "Attack"
	end
	if actor.suppressingUntil and now < actor.suppressingUntil then
		return "Suppress"
	end
	if actor.reloadingUntil and now < actor.reloadingUntil then
		return "Reloading"
	end
	-- fighting withdrawal: the moving fire team backs away facing the threat while the holders cover them
	if actor.withdrawUntil and now < actor.withdrawUntil then
		return "Withdraw"
	end
	-- bounding overwatch (NPCSquads.boundingPhase): the halted fire team crouches and covers the mover
	if actor.overwatchUntil and now < actor.overwatchUntil then
		return "Overwatch"
	end
	local hasLiveTarget = actor.target ~= nil
		and actor.target.Character ~= nil
		and actor.target.Character:FindFirstChild("HumanoidRootPart") ~= nil
	if hasLiveTarget then
		if (actor.suppression or 0) >= SUPPRESS_ACT then
			return "Suppressed"
		end
		if actor.coverPos ~= nil and actor.coverAt ~= nil and (now - actor.coverAt) < 6 then
			local root = model.PrimaryPart
			if root and (actor.coverPos - root.Position).Magnitude > 2 then
				return "TakeCover"
			end
		end
		if actor.flankSide ~= nil then
			local root = model.PrimaryPart
			local targetRoot = actor.target.Character:FindFirstChild("HumanoidRootPart")
			if root and targetRoot and ((targetRoot :: BasePart).Position - root.Position).Magnitude > (actor.def.attackRange or 40) * 1.2 then
				return "Flank"
			end
		end
		return "Advance"
	end
	-- no live target: casualty response is an investigation/search behavior even though the
	-- casualty site itself is not player memory.
	if actor.casualtyMode == "search" then
		return "Search"
	end
	if actor.casualtyMode == "investigate" then
		return "Investigate"
	end
	-- no live target: awareness-driven states
	local conf = actor.confidence or 0
	if actor.lastSeenPos ~= nil and conf >= CONFIDENCE_GIVE_UP then
		if actor.awarenessMode == "search" then
			return "Search"
		end
		return "Investigate"
	end
	if actor.returningUntil and now < actor.returningUntil then
		return "Return"
	end
	if conf > 0.08 then
		return "Suspicious"
	end
	if actor.behavior == "Patrol" or actor.patrolling == true then
		return "Patrol"
	end
	return "Idle"
end


-- S11 scout beacon: FlankBeacon hostiles channel a visible reinforcement transmission when they
-- hold partial knowledge but cannot engage. The channel publishes TransmissionUntil so clients can
-- render the rising icon; taking damage or having a player close within 24 studs cancels it.
local SCOUT_CHANNEL_TIME = 4.0
local function tickScoutBeacon(model: Model, actor: any, def: any)
	if def.behavior ~= "FlankBeacon" then
		return
	end
	if actor.target ~= nil or model:GetAttribute("Dead") then
		-- challenged: cancel any running channel
		if actor.beaconUntil then
			actor.beaconUntil = nil
			model:SetAttribute("TransmissionUntil", nil)
			workspace:SetAttribute("GF_BeaconCancels", (workspace:GetAttribute("GF_BeaconCancels") or 0) + 1)
		end
		return
	end
	local conf = actor.confidence or 0
	if conf < 0.35 then
		return
	end
	local now = os.clock()
	-- damaged recently cancels: health dropped since channel start
	if actor.beaconUntil then
		local hp = tonumber(model:GetAttribute("Health")) or 0
		if hp < (actor.beaconStartHP or hp) then
			actor.beaconUntil = nil
			model:SetAttribute("TransmissionUntil", nil)
			workspace:SetAttribute("GF_BeaconCancels", (workspace:GetAttribute("GF_BeaconCancels") or 0) + 1)
			return
		end
		if now >= actor.beaconUntil then
			actor.beaconUntil = nil
			model:SetAttribute("TransmissionUntil", nil)
			local root = model.PrimaryPart
			if root then
				-- causal reinforcement: the beacon requests a reaction element through the director;
				-- nobody materializes beside the scout. The element physically moves in from an off-screen origin.
				pcall(function()
					require(script.Parent.EncounterDirector).requestWave(root.Position, {
						sizeHint = 2,
						radius = 24,
						reason = "scout_beacon",
						phase = "contact",
						lead = 5,
					})
				end)
				workspace:SetAttribute("GF_Reinforcements", (workspace:GetAttribute("GF_Reinforcements") or 0) + 1)
				workspace:SetAttribute("GF_BeaconCompletions", (workspace:GetAttribute("GF_BeaconCompletions") or 0) + 1)
				-- scout transmit escalates territorial threat (spec S11 threat triggers)
				workspace:SetAttribute("GF_ScoutTransmits", (workspace:GetAttribute("GF_ScoutTransmits") or 0) + 1)
			end
		end
		return
	end
	-- start a channel if cooled down
	if now >= (actor.beaconCooldownUntil or 0) then
		actor.beaconUntil = now + SCOUT_CHANNEL_TIME
		actor.beaconStartHP = tonumber(model:GetAttribute("Health")) or 0
		actor.beaconCooldownUntil = now + SCOUT_CHANNEL_TIME + 20
		model:SetAttribute("TransmissionUntil", actor.beaconUntil)
		workspace:SetAttribute("GF_BeaconChannels", (workspace:GetAttribute("GF_BeaconChannels") or 0) + 1)
	end
end

-- forward declarations: the alarm-economy constants/helpers live near startCalls below but
-- tickActor's run-for-the-alarm behavior references them lexically.
local CALL_TIME = 2
local CALL_RANGE = 18
local scanCallPoints: () -> { Instance }
local officerCallEvidence: (Model, any, number) -> string?

local function tickActor(model: Model, actor: any, dt: number)
	local def = actor.def
	local root = model.PrimaryPart
	if not root or not root.Parent then
		actors[model] = nil
		return
	end

	if model:GetAttribute("Dead") then
		if actor.deadAt == 0 then
			die(model, actor)
		end
		-- collapse: tip over in the first half second, then lie still until the corpse lifetime ends,
		-- when it sinks below the ground and is removed. No permanent body physics (parts anchored).
		local age = os.clock() - actor.deadAt
		if age < 0.5 then
			root.CFrame = root.CFrame * CFrame.Angles(math.rad(11), 0, 0) * CFrame.new(0, -0.05, 0)
		elseif actor.corpseUntil and os.clock() > actor.corpseUntil - 1.0 then
			root.CFrame = root.CFrame * CFrame.new(0, -0.12, 0)
		end
		return
	end

	-- S04-053: EMP briefly disables a hostile. GrenadeRuntime wrote EMPStunUntil and NOTHING read it, so
	-- the disable did nothing at all. Consumed here: while stunned the actor does not move or fire.
	if EnemyService.isStunned(model) then
		return
	end
	-- ReinforcementService signal channel: a unit mid-flare (or mid-fast-drop descent) holds
	-- position and takes no combat actions. Same consumption pattern as EMPStunUntil.
	do
		local signalUntil = model:GetAttribute("GF_SignalUntil")
		if type(signalUntil) == "number" then
			if os.clock() < signalUntil then
				return
			end
			model:SetAttribute("GF_SignalUntil", nil)
		end
	end
	tickScoutBeacon(model, actor, def)
	local origin = root.Position
	tickSuppression(actor, dt)
	local prof = tacticalProfile(def)
	-- squad blackboard pull (spec section 24): members ingest the shared picture through their own
	-- perception — timestamps preserved, so a stale board entry never reads as fresh knowledge.
	-- periodic role reevaluation is bounded (internal cooldown) and event-driven.
	if actor.squad then
		NPCSquads.reevaluateRoles(actor.squad, function(m)
			local a = actors[m]
			return a and (ARCHETYPE[a.def.id] or "Default") or "Default"
		end)
		publishDebugAttr(model, "SquadRole", NPCSquads.roleOf(model)) -- debug/readability: current squad role
		for player, report in pairs(actor.squad.reportedTargets) do
			if actor.perception and player.Character then
				NPCPerception.receiveReport(actor.perception, player, {
					position = report.position,
					velocity = Vector3.zero,
					observedAt = report.observedAt,
					confidence = report.confidence,
					uncertainty = 8,
					obsType = "report",
					threat = 0,
				})
			end
		end
	end
	local nearestPlayerDist = math.huge
	for _, plr in ipairs(Players:GetPlayers()) do
		local proot = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
		if proot and plr:GetAttribute("GF_Aboard") ~= true then
			nearestPlayerDist = math.min(nearestPlayerDist, ((proot :: BasePart).Position - origin).Magnitude)
		end
	end
	actor.nearestPlayerDist = nearestPlayerDist
	local target, targetDist = perceiveTargets(model, origin, def, actor, dt)
	-- Reinforcement flare evaluation (ReinforcementService): only the squad's commander, throttled.
	if actor.squad and actor.squad.commander == model then
		local considerNow = os.clock()
		if considerNow >= (actor.nextSignalConsider or 0) then
			actor.nextSignalConsider = considerNow + 2.5
			local rsMod = script.Parent:FindFirstChild("ReinforcementService")
			if rsMod then
				local ok, rs = pcall(require, rsMod)
				if ok and type(rs) == "table" and rs.considerSignal then
					pcall(rs.considerSignal, model, actor)
				end
			end
		end
	end
	-- Movement noise: sprinting/nearby footsteps create an approximate auditory cue. This is
	-- deliberately throttled and fuzzy; hearEvent owns the spatial error and never upgrades itself
	-- into visual-quality knowledge.
	do
		local hearNow = os.clock()
		if hearNow >= (actor.nextMovementHear or 0) then
			actor.nextMovementHear = hearNow + 1.35 + math.random() * 1.15
			for _, plr in SpatialGrid.query(origin, 38) do
				local character = plr.Character
				local proot = character and character:FindFirstChild("HumanoidRootPart")
				if proot and plr:GetAttribute("GF_Aboard") ~= true then
					local vel = (proot :: BasePart).AssemblyLinearVelocity * Vector3.new(1, 0, 1)
					local speed = vel.Magnitude
					local dist = ((proot :: BasePart).Position - origin).Magnitude
					if speed > 11 and dist <= 38 then
						local loudness = math.clamp((speed / 18) * (1 - dist / 42), 0.12, 0.7)
						NPCPerception.hearEvent(actor.perception, (proot :: BasePart).Position, dist, loudness, plr)
					end
				end
			end
		end
	end
	-- memory bridge: the legacy investigate/search/return FSM consumes lastSeenPos/confidence.
	-- Derive those from the richest current memory record so the FSM runs on legitimate,
	-- uncertainty-aware information (spec section 19) rather than perfect positions.
	local nowClock = os.clock()
	NPCPerception.cooldown(actor.perception, dt)
	do
		local bestMem: any = nil
		local bestConf = 0
		for player, mem in pairs(actor.perception.memory) do
			local c = NPCPerception.confidenceNow(mem, nowClock)
			if c > bestConf then
				bestConf = c
				bestMem = mem
			end
		end
		if bestMem then
			-- the investigate target is the ESTIMATED position: bounded velocity extrapolation,
			-- never perfect hidden tracking
			actor.lastSeenPos = NPCPerception.estimatePosition(bestMem, nowClock)
			actor.lastSeenAt = bestMem.observedAt + (5 - 4) -- approximate legacy timing semantics
			actor.confidence = bestConf
			actor.lastSeenUncertainty = bestMem.uncertainty or 8
			actor.lastSeenVelocity = bestMem.velocity or Vector3.zero
			if actor.memoryStamp ~= bestMem.observedAt then
				actor.memoryStamp = bestMem.observedAt
				actor.investigateNotBefore = nowClock + (actor.investigateDelay or 0)
			end
		else
			actor.lastSeenPos = nil
			actor.confidence = 0
			actor.lastSeenUncertainty = nil
			actor.lastSeenVelocity = nil
		end
	end
	if target and target.Character then
		-- radio knowledge sharing (spec section 19/24): a fresh sighting propagates to nearby allies
		-- after a short radio delay as a REPORT — preserving the original observation timestamp and
		-- uncertainty. Receivers investigate a fuzzy area; nobody gets perfect positions by radio.
		-- The report itself is event-throttled: continuous visual contact does not mean continuous
		-- radio traffic, remote events, closures, or full-actor scans.
		local targetRoot3 = target.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if targetRoot3 and actor.perception.memory[target] then
			local mem = actor.perception.memory[target]
			local lastReport = actor.contactReport
			local movedEnough = true
			if lastReport and lastReport.position then
				movedEnough = (mem.position - lastReport.position).Magnitude >= CONTACT_REPORT_MOVEMENT
			end
			local shouldReport = lastReport == nil
				or lastReport.target ~= target
				or (nowClock - lastReport.at) >= CONTACT_REPORT_INTERVAL
				or movedEnough
			local squad = actor.squad
			local squadTransmissions = squad and (squad.radioTransmissions or 0) or 0
			local squadReport = nil
			if squad then
				squad.contactReports = squad.contactReports or {}
				squadReport = squad.contactReports[target]
			end
			local squadNeedsReport = true
			if squadReport then
				local squadMoved = not squadReport.position or (mem.position - squadReport.position).Magnitude >= CONTACT_REPORT_MOVEMENT
				squadNeedsReport = (nowClock - squadReport.at) >= CONTACT_REPORT_INTERVAL or squadMoved
			end
			if shouldReport and squadNeedsReport and squadTransmissions < CONTACT_REPORT_MAX_PARALLEL then
				actor.contactReport = {
					target = target,
					at = nowClock,
					position = mem.position,
				}
				-- squad blackboard (spec section 24): explicit local reports with original timestamps.
				-- the board is the squad's shared picture — distribution, not truth override.
				if squad then
					NPCSquads.postReport(squad, target, mem.position, mem.observedAt, mem.confidence, model)
					squad.contactReports[target] = { at = nowClock, position = mem.position }
					squad.radioTransmissions = squadTransmissions + 1
				end
				local myOrigin = origin
				enemyAction(model, "radio", "contact_report")
				local reportLatency = (0.42 + math.random() * 0.38) * (def.tier == "Elite" and 0.65 or 1)
				task.delay(reportLatency, function()
					if squad then
						squad.radioTransmissions = math.max(0, (squad.radioTransmissions or 0) - 1)
					end
					if not model.Parent or model:GetAttribute("Dead") then
						return -- spotter died before the transmission completed
					end
					local currentMem = actor.perception and actor.perception.memory[target]
					if not currentMem then
						return -- the spotter no longer has a meaningful report to send
					end
					local currentConfidence = NPCPerception.confidenceNow(currentMem, os.clock())
					if currentConfidence < 0.2 then
						return -- knowledge decayed below usefulness before the transmission completed
					end
					for other, otherActor in pairs(actors) do
						if other ~= model and other.Parent and other:GetAttribute("Dead") ~= true then
							local otherRoot = other.PrimaryPart
							if otherRoot and (otherRoot.Position - myOrigin).Magnitude <= 100 and otherActor.perception then
								NPCPerception.receiveReport(otherActor.perception, target, mem)
							end
						end
					end
				end)
			end
		end
	end
	-- Debug/readability value only. Quantize coarsely enough that ordinary confidence decay does
	-- not replicate a new attribute value every think tick.
	if nowClock >= (actor.nextConfidencePublish or 0) then
		actor.nextConfidencePublish = nowClock + 1.4 + math.random() * 0.7
		publishDebugAttr(model, "PerceptionConfidence", math.floor((actor.confidence or 0) * 4 + 0.5) / 4)
	end
	-- Sentries are destructible: a hostile engages a visible sentry when it is nearer than its player target.
	local sentry, sentryDist = nearestSentry(model, origin, def)
	if sentry then
		local playerRoot = target and target.Character and target.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local playerDist = playerRoot and (playerRoot.Position - origin).Magnitude or math.huge
		if sentryDist < playerDist then
			actor.target = nil
			local sentryPos = (sentry.PrimaryPart :: BasePart).Position
			local flatToSentry = (sentryPos - origin) * Vector3.new(1, 0, 1)
			if flatToSentry.Magnitude > 0.1 then
				actor.locomotion.aimYaw = NPCLocomotion.yawOf(flatToSentry)
			end
			if sentryDist > def.attackRange then
				navMove(actor, model, sentryPos, "combat", def.attackRange * 0.85, 3)
				return
			end
			NPCLocomotion.stop(actor.locomotion)
			local now = os.clock()
			if now >= actor.nextAttack and EnemyService.claimFireSlot(model) then
				actor.nextAttack = now + def.attackCooldown + (tonumber(def.recovery) or 0)
				local windUp = tonumber(def.telegraph) or 0.55
				ReplicatedStorage.GF.Remotes.EnemyTelegraph:FireAllClients(model, windUp)
				task.delay(windUp, function()
					EnemyService.releaseFireSlot(model)
					if model:GetAttribute("Dead") or not sentry.Parent then
						return
					end
					local burst = def.burst
					local shots = (type(burst) == "table" and tonumber(burst.count)) or 1
					local dmgMult = tonumber(model:GetAttribute("DamageMultiplier")) or 1
					ReplicatedStorage.GF.Remotes.EnemyFired:FireAllClients(model, sentryPos)
					EnemyService.damageSentry(sentry, def.damage * dmgMult * shots, def.id)
					debugAttr("GF_SentryShotsTaken", (workspace:GetAttribute("GF_SentryShotsTaken") or 0) + 1)
				end)
			end
			return
		end
	end
	-- Defence objects: when no player is visible, a hostile may turn on the objective itself. The
	-- structure is published by ObjectiveService, so this stays one attribute read per hostile per tick
	-- instead of a workspace scan. Measured need: every defend stage was a countdown nothing could end.
	if not target then
		local structureModel = workspace:GetAttribute("GF_DefenseModel")
		local folder = workspace:FindFirstChild("ActiveActors")
		local structure = nil
		if type(structureModel) == "string" and folder then
			local holder = folder:FindFirstChild(structureModel)
			local partName = workspace:GetAttribute("GF_DefensePart")
			if holder and type(partName) == "string" then
				structure = holder:FindFirstChild(partName)
			end
		end
		-- Only while the defence is actually being held: a squad that abandons the objective should find it
		-- waiting, not sacked. Measured: with no gate, eight hostiles took a 600 HP generator to zero in 22 s.
		if structure and structure:IsA("BasePart") and structure.Parent and structure:GetAttribute("GFDestroyed") ~= true and workspace:GetAttribute("GF_DefenseEngaged") == true then
			local toStructure = structure.Position - origin
			-- lineOfSight() rejects a hit that lands more than 3 studs from the aim point, which is correct
			-- for a humanoid-sized target and wrong for a 7x9x7 generator: the measured result was every
			-- hostile refusing to shoot the objective it was standing in front of. Raycast the structure
			-- itself instead and accept a hit on it or its own model.
			local sightParams = RaycastParams.new()
			sightParams.FilterType = Enum.RaycastFilterType.Exclude
			sightParams.FilterDescendantsInstances = { model }
			sightParams.IgnoreWater = true
			local sightHit = workspace:Raycast(origin, toStructure, sightParams)
			local structureVisible = sightHit ~= nil and (sightHit.Instance == structure or sightHit.Instance:IsDescendantOf(holder))
			if toStructure.Magnitude <= def.attackRange and structureVisible then
				NPCLocomotion.stop(actor.locomotion) -- structure in range: plant and fire
				if math.random() < 0.25 and os.clock() >= actor.nextAttack and EnemyService.claimFireSlot(model) then
					actor.nextAttack = os.clock() + def.attackCooldown
					-- windUp was previously undefined in this scope: any Marksman/Heavy reaching this
					-- branch errored out of tickActor and was permanently dropped from the actor table.
					local windUp = tonumber(def.chargeTime) or tonumber(def.telegraph) or 0.55
					ReplicatedStorage.GF.Remotes.EnemyTelegraph:FireAllClients(model, windUp)
					if def.chargeTime then
						model:SetAttribute("ChargingUntil", os.clock() + windUp)
						workspace:SetAttribute("GF_LastCharge", model.Name .. ":" .. tostring(windUp))
					end
					task.delay(windUp, function()
						EnemyService.releaseFireSlot(model)
						if model:GetAttribute("Dead") then
							return
						end
						if structure.Parent and structure:GetAttribute("GFDestroyed") ~= true then
							-- Structure fire is deliberately weaker than anti-personnel fire: measured at full damage, eight
							-- hostiles took a 600 HP generator from full to zero inside the defend window.
							require(script.Parent.CombatService).damageStructure(structure, def.damage * 0.25, nil)
							debugAttr("GF_StructureShots", (workspace:GetAttribute("GF_StructureShots") or 0) + 1)
						end
					end)
					return
				end
			end
		end
	end

	-- territorial leash (spec section 30): legitimate local pursuit is allowed, but a defensive
	-- squad never abandons its region indefinitely. beyond the leash the soldier breaks off —
	-- the memory of the target persists, so it re-engages if the player re-enters the territory.
	do
		local leashRadius = 130
		local fromHome = Vector3.new(origin.X - actor.home.X, 0, origin.Z - actor.home.Z).Magnitude
		if fromHome > leashRadius and not actor.retreating then
			actor.target = nil
			actor.engagementStarted = false
			actor.confidence = math.min(actor.confidence or 0, 0.15) -- low enough to trigger return
		end
	end

	local previousTarget = actor.target
	actor.target = target
	if previousTarget and not target then
		local character = previousTarget.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local downed = character and character:GetAttribute("GFDowned") == true
		if humanoid and humanoid.Health > 0 and not downed then
			emitSquadCue(model, actor, "event:lost_target", "lost_target", 6)
		end
	end
	if target then
		actor.awarenessMode = nil
		actor.returningUntil = nil
		actor.returnedMemoryStamp = nil
	end
	-- squad orders are organizational state, not a direct function of this soldier's private line
	-- of sight. Publish them even while investigating so target flicker does not erase/re-write them.
	local squadDirective = NPCSquads.directive(model)
	local commandDirective = NPCSquads.commandedDirective(model)
	if NPCSquads.claimDirectiveSignal(model, commandDirective) then
		publishAttr(model, "GFCommandSignal", commandDirective)
		publishAttr(model, "GFCommandSignalUntil", workspace:GetServerTimeNow() + 1.15)
		enemyAction(model, "order_" .. commandDirective)
	end
	publishDebugAttr(model, "GFOrder", squadDirective)
	local movePosture = NPCSquads.movementPosture(model)
	if movePosture == "traveling" and (NPCOperations.postureAt(origin) ~= "quiet" or (actor.confidence or 0) > 0.08 or (actor.alertedUntil or 0) > os.clock()) then
		movePosture = "travelingOverwatch"
	end
	publishAttr(model, "GFMovePosture", movePosture)
	actor.retreating = squadDirective == "withdraw"

	-- stage G3 run-for-the-alarm: an officer holding alarm-grade evidence breaks for the
	-- nearest live unfired call point when he is outside channel range of all of them. He
	-- runs in the open — dropping him mid-run is the counterplay. Self-preservation overrides
	-- at point blank; hopelessly distant or stalled seeks are abandoned to normal combat.
	if model.Name == "Officer" and not actor.retreating then
		local evidence = officerCallEvidence(model, actor, nowClock)
		if evidence then
			local nearestPt: BasePart? = nil
			local nearestDist = math.huge
			for _, pt in scanCallPoints() do
				if pt.Parent and pt:GetAttribute("GFDestroyed") ~= true then
					local pd = (pt.Position - origin).Magnitude
					if pd < nearestDist then
						nearestPt = pt :: BasePart
						nearestDist = pd
					end
				end
			end
			-- note: unfired-only filtering lives in startCalls; a point already fired still
			-- draws the officer because its loss is only known there. Harmless: on arrival the
			-- channel logic refuses it and the officer rejoins the fight within a tick.
			if nearestPt and nearestDist > CALL_RANGE and nearestDist < 220 then
				local pointBlank = false
				for _, plr in ipairs(Players:GetPlayers()) do
					local proot = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
					if proot and (proot.Position - origin).Magnitude < 25 then
						pointBlank = true
						break
					end
				end
				if not pointBlank then
					actor.alarmSeekSince = actor.alarmSeekSince or nowClock
					local stalled = nowClock - actor.alarmSeekSince > 12
					if not stalled then
						local toPt = Vector3.new(nearestPt.Position.X - origin.X, 0, nearestPt.Position.Z - origin.Z)
						if toPt.Magnitude > 2 then
							actor.locomotion.aimYaw = NPCLocomotion.yawOf(toPt)
						end
						navMove(actor, model, nearestPt.Position, "combat", CALL_RANGE * 0.7, 3)
						publishDebugAttr(model, "AlarmSeek", string.format("%.0f", nearestDist))
						return
					end
				end
			else
				actor.alarmSeekSince = nil
			end
		else
			actor.alarmSeekSince = nil
		end
	end

	if not target then
		tickAcquisition(actor, false, dt)
		-- A target that is gone must not stay on the actor: GF_EnemiesTracked counted stale pointers
		-- (13 while the player stood on the station), which made it useless as a "who is hunting me" signal.
		actor.target = nil
		actor.engagementStarted = false
		-- FSM (S06-004): Investigate the last known position while confidence holds, Search around it
		-- on arrival, Return home when confidence decays below the give-up threshold, Guard/idle at home.
		local conf = actor.confidence or 0
		local seenAge = nowClock - (actor.lastSeenAt or 0)

		actor.casualtyMode = nil
		-- casualty accountability (public patrol doctrine): a missing/down member is discovered
		-- after a short delay, investigated as a casualty site, then the squad searches nearby.
		-- This is deliberately not perfect knowledge of the killer; it is only knowledge of the body.
		do
			local cue = NPCSquads.casualtyCue(model)
			if cue and (nowClock - cue.at) < 75 and (nowClock - cue.at) > 5 then
				local toCue = Vector3.new(cue.position.X - origin.X, 0, cue.position.Z - origin.Z)
				local casualtyKey = "casualty:" .. tostring(math.floor(cue.position.X / 24)) .. ":" .. tostring(math.floor(cue.position.Z / 24)) .. ":" .. tostring(math.floor(cue.at / 2))
				if not NPCSquads.claimInvestigator(model, casualtyKey, 10, 2) then
					if toCue.Magnitude > 2 then
						actor.locomotion.aimYaw = NPCLocomotion.yawOf(toCue)
					end
					actor.overwatchUntil = nowClock + 0.5
					NPCLocomotion.stop(actor.locomotion)
					return
				end
				if NPCSquads.claimCasualtyAnnouncement(model) then
					enemyAction(model, "man_down", cue.position)
				end
				if toCue.Magnitude > 7 then
					actor.casualtyMode = "investigate"
					actor.locomotion.aimYaw = NPCLocomotion.yawOf(toCue)
					navMove(actor, model, cue.position, "combat", 4, 2)
					return
				end
				actor.casualtyMode = "search"
				if (actor.nextSearchStep or 0) <= nowClock then
					local angle = math.random() * math.pi * 2
					actor.searchDir = Vector3.new(math.cos(angle), 0, math.sin(angle))
					actor.nextSearchStep = nowClock + 1.1 + math.random() * 0.7
				end
				if actor.searchDir then
					local candidate = root.Position + actor.searchDir * 5
					local flatCue = Vector3.new(cue.position.X, 0, cue.position.Z)
					if (Vector3.new(candidate.X, 0, candidate.Z) - flatCue).Magnitude <= 24 then
						NPCLocomotion.moveTo(actor.locomotion, candidate, "walk", 1.2)
					else
						actor.searchDir = -actor.searchDir
					end
				end
				return
			end
		end

		-- Squad mission execution: reinforcement/counterattack elements travel toward the area
		-- they were ordered into before falling back to territorial patrol. The mission objective
		-- is a search/response area, not perfect player tracking.
		do
			local mission = NPCSquads.mission(model)
			if mission and mission.objective and mission.state ~= "complete" and not (actor.lastSeenPos and conf >= CONFIDENCE_GIVE_UP) then
				local objective = mission.objective
				local toObj = Vector3.new(objective.X - origin.X, 0, objective.Z - origin.Z)
				if toObj.Magnitude > math.max(12, mission.arriveRadius or 18) then
					actor.locomotion.aimYaw = toObj.Magnitude < 35 and NPCLocomotion.yawOf(toObj) or nil
					-- contact likely near the objective: formation/bounding posture; while distant, travelling overwatch pace.
					navMove(actor, model, objective, toObj.Magnitude > 55 and "relocate" or "combat", 4, 2)
					return
				end
				mission.searchUntil = mission.searchUntil or (nowClock + 18 + math.random() * 10)
				if nowClock < mission.searchUntil then
					local ord = (actor.squad and actor.squad.order and actor.squad.order[model]) or 1
					local ang = ord * 2.399 + math.floor((nowClock + ord) / 3) * 0.7
					local radius = 9 + (ord % 3) * 6
					local candidate = objective + Vector3.new(math.cos(ang) * radius, 0, math.sin(ang) * radius)
					navMove(actor, model, candidate, "walk", 2, 1)
					return
				end
				mission.state = "complete"
				enemyAction(model, "radio", "objective_secure")
			end
		end

		if actor.lastSeenPos and conf >= CONFIDENCE_GIVE_UP and seenAge <= SEARCH_MAX_AGE and nowClock < (actor.investigateNotBefore or 0) then
			local orient = Vector3.new(actor.lastSeenPos.X - origin.X, 0, actor.lastSeenPos.Z - origin.Z)
			if orient.Magnitude > 2 then
				actor.locomotion.aimYaw = NPCLocomotion.yawOf(orient)
			end
			NPCLocomotion.stop(actor.locomotion)
			return
		end
		if actor.lastSeenPos and conf >= CONFIDENCE_GIVE_UP and seenAge <= SEARCH_MAX_AGE and actor.searchExhaustedStamp ~= actor.memoryStamp then
			local stimX = math.floor(actor.lastSeenPos.X / 24)
			local stimZ = math.floor(actor.lastSeenPos.Z / 24)
			local stimT = math.floor((actor.memoryStamp or nowClock) / 2)
			local stimulusKey = tostring(stimX) .. ":" .. tostring(stimZ) .. ":" .. tostring(stimT)
			if not NPCSquads.claimInvestigator(model, stimulusKey, 8, 2) then
				local coverDir = Vector3.new(actor.lastSeenPos.X - origin.X, 0, actor.lastSeenPos.Z - origin.Z)
				if coverDir.Magnitude > 2 then
					actor.locomotion.aimYaw = NPCLocomotion.yawOf(coverDir)
				end
				actor.overwatchUntil = nowClock + 0.5
				NPCLocomotion.stop(actor.locomotion)
				return
			end
			local toSeen = actor.lastSeenPos - origin
			local flatSeen = Vector3.new(toSeen.X, 0, toSeen.Z)
			-- tactics pass (anti-stacking): each member investigates its OWN slot on a ring around the last-known
			-- position (golden-angle spread by squad join order, radius 7-14 studs) instead of all converging on
			-- the exact point. Measured baseline: members ended 1.4 studs from the player and 0.7 from each other.
			local invOrd = (actor.squad and actor.squad.order and actor.squad.order[model]) or 1
			local invAng = invOrd * 2.399
			local invR = 7 + (invOrd % 3) * 3.5
			local invGoal = actor.lastSeenPos + Vector3.new(math.cos(invAng) * invR, 0, math.sin(invAng) * invR)
			local flatGoal = Vector3.new(invGoal.X - origin.X, 0, invGoal.Z - origin.Z)
			if flatSeen.Magnitude > 5 and flatGoal.Magnitude > 5 then
				actor.awarenessMode = "investigate"
				-- Investigate: move to the last known position at full speed.
				-- Suppress (S11): a ranged hostile with firm knowledge fires denial lanes at the
				-- last-known position while closing. Bounded by the shared fire-slot economy, no
				-- damage to anything — the lane is a readable tracer threat, not a free hit.
				if conf >= 0.5 and flatSeen.Magnitude <= def.attackRange * 1.5 and (def.attackRange or 0) >= 60 then
					local now = os.clock()
					if now >= (actor.nextSuppress or 0) and EnemyService.claimFireSlot(model) then
						actor.nextSuppress = now + 2.8 + math.random() * 1.4
						actor.suppressingUntil = now + 0.6
						local targetPos = actor.lastSeenPos + Vector3.new((math.random() - 0.5) * 6, 1.2, (math.random() - 0.5) * 6)
						ReplicatedStorage.GF.Remotes.EnemyTelegraph:FireAllClients(model, 0.5)
						task.delay(0.5, function()
							EnemyService.releaseFireSlot(model)
							if model.Parent and not model:GetAttribute("Dead") then
								ReplicatedStorage.GF.Remotes.EnemyFired:FireAllClients(model, targetPos)
								debugAttr("GF_SuppressionShots", (workspace:GetAttribute("GF_SuppressionShots") or 0) + 1)
							end
						end)
					end
				end
				-- tactics pass: investigate is a bounding advance on the contact, weapon up and facing it. One
				-- fire team halts in overwatch while the other moves; small squads simply advance at combat pace.
				actor.locomotion.aimYaw = NPCLocomotion.yawOf(flatSeen)
				if boundPhase(model) == "hold" and flatSeen.Magnitude > 12 then
					actor.overwatchUntil = nowClock + 0.5
					NPCLocomotion.stop(actor.locomotion)
				else
					navMove(actor, model, invGoal, "combat", 2.5, 2)
				end
			else
				actor.awarenessMode = "search"
				-- Coverage-aware search: expand a coarse possibility area from the last-known position.
				-- The first probes bias toward the last observed velocity, then golden-angle ring slots
				-- eliminate distinct areas instead of endlessly wandering back over the same ground.
				if actor.searchMemoryStamp ~= actor.memoryStamp then
					actor.searchMemoryStamp = actor.memoryStamp
					actor.searchStep = 0
					actor.searchGoal = nil
					actor.searchGoalDeadline = 0
				end
				local uncertainty = actor.lastSeenUncertainty or 8
				local maxRadius = math.clamp(SEARCH_RADIUS + uncertainty * 0.35 + seenAge * 0.8, SEARCH_RADIUS, 34)
				local invOrd = (actor.squad and actor.squad.order and actor.squad.order[model]) or 1
				local toGoal = actor.searchGoal and Vector3.new(actor.searchGoal.X - origin.X, 0, actor.searchGoal.Z - origin.Z) or nil
				if actor.searchGoal == nil or (toGoal and toGoal.Magnitude < 1.6) or nowClock > (actor.searchGoalDeadline or 0) then
					actor.searchStep = (actor.searchStep or 0) + 1
					if actor.searchStep > (def.tier == "Elite" and 24 or 18) then
						-- The squad has plausibly eliminated the immediate possibility area. Let normal
						-- confidence decay end the search instead of rechecking the same cells forever.
						actor.searchExhaustedStamp = actor.memoryStamp
						actor.searchGoal = nil
						return
					end
					local ring = math.floor((actor.searchStep - 1) / 6)
					local radius = math.min(maxRadius, 7 + ring * 6 + uncertainty * 0.15)
					local velocity = actor.lastSeenVelocity and actor.lastSeenVelocity * Vector3.new(1, 0, 1) or Vector3.zero
					local angle
					if velocity.Magnitude > 3 and actor.searchStep <= 4 then
						angle = math.atan2(velocity.Z, velocity.X) + (actor.searchStep - 2.5) * 0.55
					else
						angle = invOrd * 0.71 + actor.searchStep * 2.399
					end
					actor.searchGoal = actor.lastSeenPos + Vector3.new(math.cos(angle) * radius, 0, math.sin(angle) * radius)
					actor.searchGoalDeadline = nowClock + 3.2 + radius * 0.08
				end
				if actor.searchGoal then
					actor.locomotion.aimYaw = nil
					NPCLocomotion.moveTo(actor.locomotion, actor.searchGoal, "walk", 1.2)
				end
			end
			return
		end
		-- Return: confidence expired; drift home, then resume the squad's patrol.
		-- stale memory is consumed the moment the actor gives up: reaching this branch means any
		-- lastSeenPos is below the confidence threshold (a fresh one would have taken the
		-- investigate branch above). Clearing here lets hearGunfire write new positions again.
		local memoryStamp = actor.lastSeenAt
		actor.lastSeenPos = nil
		actor.lastSeenAt = nil
		actor.awarenessMode = nil
		actor.searchGoal = nil
		actor.searchGoalDeadline = nil
		actor.searchMemoryStamp = nil
		actor.searchStep = nil
		actor.searchExhaustedStamp = nil
		if memoryStamp and actor.returnedMemoryStamp ~= memoryStamp then
			actor.returningUntil = nowClock + 3
			actor.returnedMemoryStamp = memoryStamp
		end
		local toHome = actor.home - origin
		-- manned-position garrison (stamp stage B completion): a defender spawned at a nest, gate,
		-- tower or terminal marker holds THAT position rather than walking a territorial patrol loop —
		-- the loop's 26-40 stud radius would unman every fortification within seconds of spawning.
		-- holders return to their exact post when displaced and scan around their assigned facing;
		-- combat, investigation, casualty and alarm-seek all still pull them normally because those
		-- branches return before this one, and the walk home after a fight re-seats the defense.
		if model:GetAttribute("GFHoldPosition") == true then
			if toHome.Magnitude > 4 then
				actor.locomotion.aimYaw = nil
				navMove(actor, model, actor.home, "walk", 2.5, 1)
			else
				-- scan drift ±35 degrees around the assigned facing: a sentry watching his arc
				-- rather than a statue. the marker-facing orientation is the scan center.
				local baseX = model:GetAttribute("GFHoldFaceX") or 0
				local baseZ = model:GetAttribute("GFHoldFaceZ") or 1
				local baseYaw = math.atan2(-baseX, -baseZ) -- yawOf convention: -Z forward
				local wobble = math.sin(nowClock * 0.45 + origin.X * 0.13) * 0.6
				actor.locomotion.aimYaw = baseYaw + wobble
				NPCLocomotion.stop(actor.locomotion)
			end
			return
		end
		-- patrol wedge (tactics pass): non-leaders hold a slot off the squad leader instead of each walking
		-- their own phase-offset loop. Beyond 70 studs from the leader a straggler falls back to the old loop.
		local fLeader, fSlot = NPCSquads.formationSlot(model)
		local fLeaderRoot = (fLeader ~= nil and fLeader ~= model and fSlot ~= nil) and fLeader.PrimaryPart or nil
		local following = fLeaderRoot ~= nil and (fLeaderRoot.Position - origin).Magnitude < 70
		-- territorial structure (spec section 30): the patrol region extends well beyond the exact
		-- home point. outside ~45 studs the soldier is genuinely away — walk back; inside, the
		-- patrol loop is the correct territorial presence. the old 4-stud check ping-ponged every
		-- patroller between outward waypoints and return-home every decision tick.
		if toHome.Magnitude > 45 and not following then
			actor.locomotion.aimYaw = nil
			navMove(actor, model, actor.home, "walk", 3, 1)
		else
			-- patrol (spec section 30): territorial military presence. squad members share a loop
			-- generated around their common home, each walking it with a positional phase offset —
			-- recognizable group movement without rigid formation lock. narrow passages compress
			-- naturally because each soldier navigates independently to its own phase point.
			if following then
				local lr = fLeaderRoot :: BasePart
				local lk = Vector3.new(lr.CFrame.LookVector.X, 0, lr.CFrame.LookVector.Z)
				if lk.Magnitude > 0.1 then
					lk = lk.Unit
					local rt = Vector3.new(-lk.Z, 0, lk.X)
					local slot = fSlot :: Vector3
					local spacingScale = movePosture == "traveling" and 0.85 or (movePosture == "travelingOverwatch" and 1.15 or 1.35)
					if def.tier == "Elite" then
						spacingScale *= 1.12
					end
					local slotPos = lr.Position + rt * slot.X * spacingScale + lk * slot.Z * spacingScale
					-- Soft formation deformation: validate the slot lane at low frequency. If terrain
					-- or a structure cuts across the lane, compress toward the leader instead of
					-- forcing a rigid parade slot through the obstruction; navigation resolves detail.
					if nowClock - (actor.slotObstructionCheck or 0) > 1 then
						actor.slotObstructionCheck = nowClock
						local ignore = { model, fLeader }
						local active = workspace:FindFirstChild("ActiveActors")
						if active then
							table.insert(ignore, active)
						end
						local hit = raycastObstruction(lr.Position + Vector3.new(0, 2.2, 0), slotPos + Vector3.new(0, 2.2, 0), ignore)
						actor.slotObstructed = hit ~= nil
					end
					if actor.slotObstructed then
						slotPos = lr.Position + (slotPos - lr.Position) * 0.55
					end
					local toSlot = Vector3.new(slotPos.X - origin.X, 0, slotPos.Z - origin.Z)
					if toSlot.Magnitude < 2.5 then
						local side = slot.X < 0 and -1 or 1
						local rank = math.max(1, math.floor(math.abs(slot.Z) / 4.2 + 0.5))
						local scanDir
						if rank >= 2 then
							scanDir = (-lk + rt * side * 0.55).Unit
						else
							scanDir = (lk + rt * side * 0.8).Unit
						end
						actor.locomotion.aimYaw = NPCLocomotion.yawOf(scanDir)
						NPCLocomotion.stop(actor.locomotion)
					elseif movePosture == "boundingOverwatch" and boundPhase(model) == "hold" then
						actor.overwatchUntil = nowClock + 0.5
						actor.locomotion.aimYaw = NPCLocomotion.yawOf(lk)
						NPCLocomotion.stop(actor.locomotion)
					else
						actor.locomotion.aimYaw = nil
						local slotSpeed = movePosture == "boundingOverwatch" and "combat" or (toSlot.Magnitude > 9 and "relocate" or "walk")
						NPCLocomotion.moveTo(actor.locomotion, slotPos, slotSpeed, 1.5)
					end
					return
				end
			end
			if not actor.patrolLoop then
				actor.patrolLoop = generatePatrolLoop(actor.home)
				-- phase offset by squad membership order hash: stable spread along the loop
				actor.patrolIndex = 1 + (math.abs(math.floor(origin.X + origin.Z)) % math.max(1, #actor.patrolLoop))
			end
			local loop = actor.patrolLoop
			if loop and #loop > 0 then
				-- scan pause (spec readability): soldiers halt at some waypoints and face outward —
				-- the patrol reads as soldiers watching their sector, not bots orbiting a track.
				if (actor.patrolPauseUntil or 0) > nowClock then
					local outward = Vector3.new(origin.X - actor.home.X, 0, origin.Z - actor.home.Z)
					if outward.Magnitude > 1 then
						actor.locomotion.aimYaw = NPCLocomotion.yawOf(outward)
					end
					NPCLocomotion.stop(actor.locomotion)
					return
				end
				local wp = loop[actor.patrolIndex]
				local flatToWp = Vector3.new(wp.X - origin.X, 0, wp.Z - origin.Z)
				if flatToWp.Magnitude < 3.5 then
					actor.patrolIndex = (actor.patrolIndex % #loop) + 1
					local posture = NPCOperations.postureAt(origin)
					local pauseChance = posture == "quiet" and 0.35 or (posture == "cautious" and 0.5 or 0.62)
					if movePosture == "travelingOverwatch" then
						pauseChance = math.max(pauseChance, 0.55)
					elseif movePosture == "boundingOverwatch" then
						pauseChance = math.max(pauseChance, 0.7)
					end
					if math.random() < pauseChance then
						local pauseSpan = movePosture == "traveling" and 2.2 or (movePosture == "travelingOverwatch" and 3.0 or 3.8)
						actor.patrolPauseUntil = nowClock + 2 + math.random() * pauseSpan
						return
					end
				end
				actor.locomotion.aimYaw = nil
				local activity = NPCOperations.activityAt(origin)
				if activity and activity.posture == "aftermath" and (activity.position - origin).Magnitude < 130 and math.random() < 0.14 then
					-- Aftermath security: patrols occasionally check the last incident area rather than
					-- resuming an oblivious circular route. They receive only the regional incident position,
					-- never live hidden-player tracking.
					local checkPos = activity.position + Vector3.new((math.random() - 0.5) * 16, 0, (math.random() - 0.5) * 16)
					NPCLocomotion.moveTo(actor.locomotion, checkPos, "combat", 2.0)
					return
				end
				if movePosture == "boundingOverwatch" and boundPhase(model) == "hold" then
					actor.overwatchUntil = nowClock + 0.5
					NPCLocomotion.stop(actor.locomotion)
				else
					NPCLocomotion.moveTo(actor.locomotion, loop[actor.patrolIndex], movePosture == "boundingOverwatch" and "combat" or "walk", 2.5)
				end
			else
				actor.locomotion.aimYaw = nil
				NPCLocomotion.stop(actor.locomotion)
			end
		end
		return
	end
	-- stuck detection (spec section 15): intent-aware via the locomotion controller — locoStuck
	-- only engages when desired movement is significant but actual progress is not. A stationary
	-- shooter holding a fire position is never "stuck". Recovery follows the spec sequence:
	-- local correction (drop the cover claim) first, persistent failure retreats home — walked,
	-- never teleported.
	do
		local nowC = os.clock()
		if actor.locoStuck then
			actor.stuckSince = actor.stuckSince or nowC
		else
			actor.stuckSince = nil
		end
		if actor.stuckSince then
			local stuckFor = nowC - actor.stuckSince
			if stuckFor > 6 then
				actor.coverPos = nil
				actor.target = nil
				actor.engagementStarted = false
				actor.confidence = 0
				actor.stuckSince = nil
				NPCLocomotion.stop(actor.locomotion)
				workspace:SetAttribute("GF_StuckRetreats", (workspace:GetAttribute("GF_StuckRetreats") or 0) + 1)
				return
			elseif stuckFor > 2 then
				actor.coverPos = nil
				workspace:SetAttribute("GF_StuckRecalcs", (workspace:GetAttribute("GF_StuckRecalcs") or 0) + 1)
			end
		end
	end
	if not actor.engagementStarted then
		actor.engagementStarted = true
		-- First tick of engagement: sample the difficulty reaction band once, so a hostile never
		-- instant-fires the moment it spots someone. cadence cannot shorten heavy/marksman warnings
		-- below 0.9s regardless (spec), which the telegraph path already enforces separately.
		local difficulty = "Normal"
		pcall(function()
			local mission = require(script.Parent.State).getMission()
			if mission and mission.difficulty then
				difficulty = mission.difficulty
			end
		end)
		local band = REACTION_BANDS[difficulty] or REACTION_BANDS.Normal
		local delay = band[1] + math.random() * (band[2] - band[1])
		-- commander influence (spec section 25): coordination speed scales with exp falloff —
		-- organization improves under leadership, never raw damage. soldiers near their officer
		-- react up to 25% faster; losing the officer visibly degrades this.
		local influence = NPCSquads.commanderInfluence(actor.squad, origin)
		delay = delay * math.clamp(1 - 0.25 * influence, 0.75, 1) * (actor.reactionScale or 1)
		local engNow = os.clock()
		if engNow < actor.nextAttack or actor.nextAttack == 0 then
			actor.nextAttack = engNow + delay
		end
		model:SetAttribute("ReactionDelay", math.floor(delay * 100) / 100)
		local cueNow = os.clock()
		local cueAllowed = cueNow >= (actor.contactCueAt or 0)
		if actor.squad then
			actor.squad.contactCues = actor.squad.contactCues or {}
			local lastSquadCue = actor.squad.contactCues[target] or 0
			if cueNow - lastSquadCue < 8 then
				cueAllowed = false
			end
		end
		if cueAllowed and math.random() < 0.65 then
			actor.contactCueAt = cueNow + 6
			if actor.squad then
				actor.squad.contactCues[target] = cueNow
			end
			local contactRoot = target.Character and target.Character:FindFirstChild("HumanoidRootPart")
			if contactRoot then
				NPCOperations.noteContact(contactRoot.Position, "visual_contact")
			end
			enemyAction(model, "contact", contactRoot and contactRoot.Position or nil)
		end
	end

	local targetCharacter = target.Character
	local targetRoot = targetCharacter and targetCharacter:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not targetRoot then
		return
	end
	-- S06-015 flank routes: fast movers (Vanguard-type, speed 16+) approach through a flanking arc
	-- rather than the direct line — they pick a side once per engagement and swing wide before
	-- closing, so players face crossing pressure instead of a single-file conga line.
	-- flanking (spec section 22/24): alternative approaches are squad-limited — one flanker at a
	-- time per squad so the player faces coherent pressure instead of simultaneous abandons.
	-- tactics pass: infantry flank too. A squad of 4+ designates one Rifleman-class flanker (NPCSquads role)
	-- who swings wide while the rest pin; previously only speed>=16 Vanguards could ever flank.
	local canFlank = (def.speed or 13) >= 16
	if not canFlank and NPCSquads.roleOf(model) == "flanker" and NPCSquads.liveCount(model) >= 4 then
		canFlank = true
	end
	if canFlank then
		if not actor.flankSide then
			local role = NPCSquads.roleOf(model)
			if (role == "flanker" or role == "engager") and NPCSquads.requestFlank(model) then
				local left = flankLaneScore(model, targetCharacter, origin, targetRoot.Position, -1)
				local right = flankLaneScore(model, targetCharacter, origin, targetRoot.Position, 1)
				actor.flankSide = left > right and -1 or 1
			end
		end
	else
		if actor.flankSide then
			NPCSquads.endFlank(model)
		end
		actor.flankSide = nil
	end

	local flat = (targetRoot.Position - origin) * Vector3.new(1, 0, 1)
	-- S06-015/016 cover behavior: a ranged hostile that is not yet firing claims a cover node — a
	-- position within 24 studs where world geometry breaks the target's line of sight. Nodes are
	-- claimed per-enemy so a squad spreads across distinct positions instead of stacking on one rock.
	-- While relocating it keeps facing the target; once the fire slot opens it sidesteps out to shoot.
	-- tactics pass: a flanker that is still swinging wide skips the cover search; the cover block below returns
	-- early whenever the target is beyond attackRange, which used to pre-empt the arc entirely.
	local flankSwinging = actor.flankSide ~= nil and flat.Magnitude > def.attackRange * 1.15
	-- tactics pass: squad directive. "withdraw" = fighting withdrawal by fire teams: movers fall back toward home
	-- facing the threat; holders drop into overwatch and keep firing (the firing cascade below still runs for them).
	-- squadDirective was published before target branching; reuse the same organizational decision here.
	local withdrawing = squadDirective == "withdraw" and flat.Magnitude > 0.1
	if withdrawing then
		if boundPhase(model) ~= "hold" then
			local backDir = -flat.Unit
			local homeDir = Vector3.new(actor.home.X - origin.X, 0, actor.home.Z - origin.Z)
			if homeDir.Magnitude > 8 then
				backDir = (backDir * 0.6 + homeDir.Unit * 0.4).Unit
			end
			actor.locomotion.aimYaw = NPCLocomotion.yawOf(flat)
			actor.withdrawUntil = nowClock + 0.6
			NPCLocomotion.moveTo(actor.locomotion, origin + backDir * 16, "combat", 2)
			workspace:SetAttribute("GF_WithdrawTicks", (workspace:GetAttribute("GF_WithdrawTicks") or 0) + 1)
			return
		end
		actor.overwatchUntil = nowClock + 0.5
	end
	if not flankSwinging and not withdrawing and flat.Magnitude > def.attackRange * 0.55 and (os.clock() < (actor.nextAttack or 0) - 0.4 or flat.Magnitude > def.attackRange) then
		-- cover commitment (spec sections 21/23): archetype base duration, extended while suppressed —
		-- pinned soldiers stay in cover rather than re-exposing; no rapid repetitive peeking.
		local coverHoldTime = prof.coverCommit * ((actor.suppression or 0) >= SUPPRESS_ACT and 2.2 or 1)
		if not actor.coverPos or (actor.coverPos - origin).Magnitude < 2 or (os.clock() - (actor.coverAt or 0)) > coverHoldTime then
			local bestPos, bestScore = nil, -math.huge
			local perp = Vector3.new(-flat.Unit.Z, 0, flat.Unit.X)
			local testParams = RaycastParams.new()
			testParams.FilterType = Enum.RaycastFilterType.Exclude
			testParams.FilterDescendantsInstances = { model, targetCharacter }
			testParams.IgnoreWater = true
			local chest = targetRoot.Position + Vector3.new(0, 1.5, 0)
			-- candidate generation has two layers:
			--   1. local geometric probes (cheap fallback when the area is genuinely bare)
			--   2. object-aware cover: actual nearby rocks/trunks/walls/props. The soldier is trying
			--      to use the battlefield, not merely sidestep a fixed number of studs.
			local candidates: { { pos: Vector3, travel: number, objectAware: boolean } } = {}
			for _, side in ipairs({ 1, -1 }) do
				for _, reach in ipairs({ 8, 16, 24 }) do
					local cand = origin + perp * side * reach + flat.Unit * math.min(flat.Magnitude * 0.4, 12)
					table.insert(candidates, { pos = cand, travel = reach / 24, objectAware = false })
				end
			end
			local overlap = OverlapParams.new()
			overlap.FilterType = Enum.RaycastFilterType.Exclude
			overlap.FilterDescendantsInstances = { model, targetCharacter }
			overlap.MaxParts = 48
			local actorsFolder = workspace:FindFirstChild("ActiveActors")
			for _, part in workspace:GetPartBoundsInRadius(origin, 30, overlap) do
				if part:IsA("BasePart") and part.CanQuery and part.CanCollide and part.Anchored then
					local inActors = actorsFolder and part:IsDescendantOf(actorsFolder)
					local size = part.Size
					local horizontal = math.max(size.X, size.Z)
					if not inActors and horizontal >= 1.5 and size.Y >= 1.1 then
						local away = (part.Position - targetRoot.Position) * Vector3.new(1, 0, 1)
						if away.Magnitude > 1 then
							local cand = part.Position + away.Unit * (horizontal * 0.55 + 1.35)
							local flatFromSelf = (cand - origin) * Vector3.new(1, 0, 1)
							if flatFromSelf.Magnitude <= 30 then
								table.insert(candidates, {
									pos = cand,
									travel = math.clamp(flatFromSelf.Magnitude / 24, 0.15, 1.25),
									objectAware = true,
								})
							end
						end
					end
				end
			end
			-- Raycast budget: object-aware cover is preferred, then shorter travel. Only the best
			-- cheaply shortlisted candidates receive ballistic validation. Without this cap a dense
			-- forest/rock field could turn one cover decision into hundreds of synchronous raycasts.
			table.sort(candidates, function(a, b)
				local sa = (a.objectAware and 0.55 or 0) - 1.5 * a.travel
				local sb = (b.objectAware and 0.55 or 0) - 1.5 * b.travel
				return sa > sb
			end)
			local rayCount = 0
			for candidateIndex, entry in ipairs(candidates) do
				if candidateIndex > 10 or rayCount >= 48 then
					break
				end
				local cand = entry.pos
				-- cheap filter first (spec: expensive checks only after inexpensive filtering):
				-- one ray at chest height must show SOME ballistic obstruction
				local eyeMid = cand + Vector3.new(0, 1.6, 0)
				rayCount += 1
				if workspace:Raycast(eyeMid, chest - eyeMid, testParams) then
					-- full quality evaluation (spec section 21):
					-- protection: fraction of combat-pose samples (knee/chest/head) obstructed
					local protected = 0
					for _, h in ipairs({ 0.6, 1.6, 2.6 }) do
						local eye = cand + Vector3.new(0, h, 0)
						rayCount += 1
						if workspace:Raycast(eye, chest - eye, testParams) then
							protected += 1
						end
					end
					local protection = protected / 3
					-- firing opportunity: from a half-step toward the threat (the natural peek),
					-- can the soldier actually engage? total concealment is retreat cover, not
					-- combat cover — unsuitable for sustained fighting per the spec.
					local peek = cand + flat.Unit * 1.8 + Vector3.new(0, 1.6, 0)
					rayCount += 1
					local firingOpportunity = workspace:Raycast(peek, chest - peek, testParams) == nil and 1 or 0
					-- range suitability: gaussian preference for the archetype's engagement distance
					local candDist = (cand - targetRoot.Position).Magnitude
					local rangeScore = rangeQuality(candDist, def.attackRange, prof)
					-- reservation conflict + travel cost
					local claimed = NPCSquads.coverConflict(model, cand)
					local travelCost = entry.travel
					-- utility (spec weights, role-tuned): marksmen prize range+firing, vanguards
					-- barely use cover at all, rifles want the balanced mix. Object-aware candidates get
					-- a modest realism bonus because they correspond to recognizable battlefield cover.
					local score = 4.0 * protection
						+ 3.0 * firingOpportunity
						+ 2.0 * rangeScore
						- 1.5 * travelCost
						- (claimed and 5 or 0)
						+ (entry.objectAware and 0.55 or 0)
					if score > bestScore then
						bestScore = score
						bestPos = cand
					end
				end
			end
			workspace:SetAttribute("GF_CoverQueries", (workspace:GetAttribute("GF_CoverQueries") or 0) + 1)
			workspace:SetAttribute("GF_CoverCandidates", (workspace:GetAttribute("GF_CoverCandidates") or 0) + #candidates)
			workspace:SetAttribute("GF_CoverRaycasts", (workspace:GetAttribute("GF_CoverRaycasts") or 0) + rayCount)
			if bestPos then
				NPCSquads.claimCover(model, bestPos)
				actor.coverPos = bestPos
				actor.coverAt = os.clock()
			end
		end
		if actor.coverPos then
			local toCover = (actor.coverPos - origin) * Vector3.new(1, 0, 1)
			if toCover.Magnitude > 1.5 then
				-- face the threat while relocating: upper body tracks the target, legs do the walking
				local targetCharacter2 = target and target.Character
				local targetRoot2 = targetCharacter2 and targetCharacter2:FindFirstChild("HumanoidRootPart")
				if targetRoot2 then
					local toT = (targetRoot2 :: BasePart).Position - origin
					actor.locomotion.aimYaw = NPCLocomotion.yawOf(toT)
				end
				NPCLocomotion.moveTo(actor.locomotion, actor.coverPos, "combat", 1.5)
				return
			end
		end
	end
	local distance = flat.Magnitude
	if distance < 0.1 then
		return
	end
	-- facing is owned by the locomotion controller: bounded damped turning toward the target
	-- rather than the old instantaneous lookAt snap.
	actor.locomotion.aimYaw = NPCLocomotion.yawOf(flat)

	-- acquisition tracking (spec section 27): the current target is visible (we are in the engage
	-- path), so q builds this tick. target switches reset most of the buildup — a new victim is a
	-- new tracking problem.
	if actor.acquisitionTarget ~= target then
		actor.acquisition = (actor.acquisition or 0) * 0.25
		actor.acquisitionTarget = target
	end
	tickAcquisition(actor, true, dt)

	local now = os.clock()

	if actor.telegraphUntil > now then
		-- hold the shot; player can break LOS or dodge out during the windup. The actor plants
		-- but keeps tracking with upper-body aim so the telegraph reads as a winding weapon.
		NPCLocomotion.stop(actor.locomotion)
		return
	end

	-- Behaviour layer: `def.behavior` existed in the enemy config and nothing read it, so every hostile was a
	-- stationary turret. Cover-type hostiles now slide laterally after a couple of shots and hold for a moment,
	-- which breaks the sight picture. No pathfinding: a fixed-direction strafe on the ground plane.
	if now < (actor.repositionUntil or 0) and actor.repositionDir then
		-- lateral repositioning: convert the fixed-duration slide into a single locomotion intent.
		-- the destination is projected ahead along the slide direction; arrival braking eases the
		-- stop instead of the old hard cut-off. upper body keeps the target in aim.
		local dir = actor.repositionDir :: Vector3
		if not actor.repositionGoal then
			local slideTime = math.max(0.2, (actor.repositionUntil or 0) - now)
			actor.repositionGoal = root.Position + dir * (def.speed * 0.55 * slideTime)
		end
		actor.locomotion.aimYaw = NPCLocomotion.yawOf(flat)
		NPCLocomotion.moveTo(actor.locomotion, actor.repositionGoal, "combat", 0.8)
		return
	end
	actor.repositionGoal = nil
	if distance > def.attackRange then
		-- approach through the locomotion controller with arrival braking at the engagement
		-- standoff. flanking fast movers first swing through a perpendicular arc waypoint, then
		-- close directly once the arc has them on the target's flank.
		if actor.flankSide and prof.flankArc > 0 and distance > def.attackRange * (((def.speed or 13) >= 16) and 1.6 or 1.15) then -- tactics pass: infantry flankers start the swing closer in
			local perp = Vector3.new(-flat.Unit.Z, 0, flat.Unit.X) * actor.flankSide
			local arcPoint = origin + (flat.Unit * 0.55 + perp * 0.85 * prof.flankArc).Unit * math.min(distance * 0.6, 24)
			workspace:SetAttribute("GF_FlankArcTicks", (workspace:GetAttribute("GF_FlankArcTicks") or 0) + 1)
			model:SetAttribute("GFFlankArc", os.clock())
			NPCLocomotion.moveTo(actor.locomotion, arcPoint, "combat", 2.5)
		elseif boundPhase(model) == "hold" and distance < def.attackRange * 2.6 then
			-- bounding overwatch: the other fire team moves while this one halts, crouches and watches
			actor.overwatchUntil = now + 0.5
			NPCLocomotion.stop(actor.locomotion)
		else
			local targetPos = (targetRoot :: BasePart).Position
			-- tactics pass: advance in formation. Members approach their own slot (wedge echelon in the leader's frame:
			-- lateral spread plus rear ranks stopping short) rather than queueing single-file on one line to the target.
			local _, fOff = NPCSquads.formationSlot(model)
			if fOff ~= nil and flat.Magnitude > 1 then
				local fwdU = flat.Unit
				local perpU = Vector3.new(-fwdU.Z, 0, fwdU.X)
				targetPos = targetPos + perpU * (fOff.X * 1.4) + fwdU * (fOff.Z * 0.6)
			end
			navMove(actor, model, targetPos, "combat", def.attackRange * prof.preferredRange, 3)
		end
		return
	end
	-- archetype anti-close behavior (spec section 22/27): a soldier inside its minimum comfortable
	-- range falls back while facing the threat rather than accepting a bad fight. Marksmen feel this
	-- most strongly; vanguards not at all. Bounded: a fallback slide, not a rout.
	local minComfort = def.attackRange * prof.minRangeFrac
	if distance < minComfort and not (now < (actor.repositionUntil or 0)) then
		local away = -(flat.Unit)
		actor.repositionDir = away + Vector3.new(-flat.Unit.Z, 0, flat.Unit.X) * 0.4 * ((math.random() < 0.5) and 1 or -1)
		actor.repositionDir = actor.repositionDir.Unit
		actor.repositionUntil = now + 1.2
		actor.repositionGoal = nil
		workspace:SetAttribute("GF_Fallbacks", (workspace:GetAttribute("GF_Fallbacks") or 0) + 1)
		return -- next tick picks up the reposition intent below
	end
	-- range-preference maneuvering (spec section 22, vanguard pressure): inside attackRange but
	-- still outside the archetype's preferred fighting distance, keep closing while firing —
	-- fire-and-maneuver rather than planting wherever the outer approach happened to stop. this is
	-- what makes vanguards dangerous through movement: measured pre-fix they planted at 28-35 studs
	-- against a static target (their preferred band is ~11). suppressed soldiers do not advance
	-- into fire (heavies shrug most suppression — deliberate). the advance is deliberate combat
	-- pace with the upper body tracking the target: readable and interruptible per the spec.
	local preferredDist = def.attackRange * prof.preferredRange
	if distance > preferredDist * 1.33 and (actor.suppression or 0) < SUPPRESS_ACT then
		if boundPhase(model) == "hold" then
			-- fire and maneuver: the holding team plants and fires while the other fire team closes
			actor.overwatchUntil = now + 0.5
			NPCLocomotion.stop(actor.locomotion)
		else
			local closeGoal = root.Position + flat.Unit * math.max(0, distance - preferredDist)
			NPCLocomotion.moveTo(actor.locomotion, closeGoal, "combat", 1.5)
		end
		-- no return: the firing cascade below still runs — the soldier shoots while closing
	else
		NPCLocomotion.stop(actor.locomotion)
	end

	-- tactics pass: grenade flush. A Rifleman whose target has stayed put (>3.5 s) at 14-42 studs lobs a frag at that
	-- position. The landing spot is marked by a red disc for 1.8 s (dodgeable: leave the disc), one per squad per 16 s,
	-- never while the squad is withdrawing. Kill switch: workspace attribute GF_NoEnemyGrenades = true.
	do
		local tv = targetRoot.AssemblyLinearVelocity.Magnitude
		if tv < 3 then
			actor.stillFor = (actor.stillFor or 0) + dt
		else
			actor.stillFor = 0
		end
		if def.id == "Rifleman"
			and workspace:GetAttribute("GF_NoEnemyGrenades") ~= true
			and (actor.stillFor or 0) > 3.5
			and distance >= 14
			and distance <= 42
			and now >= (actor.nextGrenade or 0)
			and NPCSquads.directive(model) ~= "withdraw"
			and NPCSquads.claimGrenade(model)
		then
			actor.nextGrenade = now + 20 + math.random() * 8
			actor.stillFor = 0
			local impact = targetRoot.Position - Vector3.new(0, 2.5, 0)
			local mark = Instance.new("Part")
			mark.Name = "GF_GrenadeMark"
			mark.Shape = Enum.PartType.Cylinder
			mark.Size = Vector3.new(0.3, 14, 14)
			mark.CFrame = CFrame.new(impact) * CFrame.Angles(0, 0, math.rad(90))
			mark.Anchored = true
			mark.CanCollide = false
			mark.CanQuery = false
			mark.CanTouch = false
			mark.CastShadow = false
			mark.Material = Enum.Material.Neon
			mark.Color = Color3.fromRGB(255, 70, 40)
			mark.Transparency = 0.55
			mark.Parent = workspace
			model:SetAttribute("GrenadeTelegraphUntil", now + 1.8)
			enemyAction(model, "grenade", impact)
			ReplicatedStorage.GF.Remotes.EnemyTelegraph:FireAllClients(model, 1.8)
			workspace:SetAttribute("GF_EnemyGrenades", (workspace:GetAttribute("GF_EnemyGrenades") or 0) + 1)
			task.delay(1.8, function()
				mark:Destroy()
				if not model.Parent then
					return
				end
				model:SetAttribute("GrenadeTelegraphUntil", nil)
				ReplicatedStorage.GF.Remotes.EnemyFired:FireAllClients(model, impact + Vector3.new(0, 1, 0))
				for _, plr in ipairs(Players:GetPlayers()) do
					local pch = plr.Character
					local proot = pch and pch:FindFirstChild("HumanoidRootPart")
					local phum = pch and pch:FindFirstChildOfClass("Humanoid")
					if proot and phum and phum.Health > 0 and ((proot :: BasePart).Position - impact).Magnitude <= 7 then
						workspace:SetAttribute("GF_EnemyGrenadeHits", (workspace:GetAttribute("GF_EnemyGrenadeHits") or 0) + 1)
						VitalsService.applyDamage(plr, 20 * (tonumber(model:GetAttribute("DamageMultiplier")) or 1), "EnemyGrenade", impact, model)
					end
				end
			end)
		end
	end
	-- S11 officer energy sweep: the signature crowd-control attack — a clearly telegraphed radial
	-- burst that punishes clustered squads. Long windup (1.6s) with a published attribute clients
	-- render as a growing ring; dodging out of the radius is the counterplay.
	if def.behavior == "Commander" or def.id == "Officer" then
		if distance <= 34 and now >= (actor.nextSweep or 0) then
			actor.nextSweep = now + 14 + math.random() * 6
			actor.sweepUntil = now + 1.6
			model:SetAttribute("SweepTelegraphUntil", workspace:GetServerTimeNow() + 1.6)
			local sweepOrigin = Vector3.new(origin.X, origin.Y, origin.Z)
			task.delay(1.6, function()
				if model:GetAttribute("Dead") or not model.Parent then
					return
				end
				model:SetAttribute("SweepTelegraphUntil", nil)
				workspace:SetAttribute("GF_OfficerSweeps", (workspace:GetAttribute("GF_OfficerSweeps") or 0) + 1)
				ReplicatedStorage.GF.Remotes.EnemyFired:FireAllClients(model, sweepOrigin + Vector3.new(0, 1, 0))
				for _, plr in ipairs(Players:GetPlayers()) do
					local char = plr.Character
					local plrRoot = char and char:FindFirstChild("HumanoidRootPart")
					if plrRoot and ((plrRoot :: BasePart).Position - sweepOrigin).Magnitude <= 30 then
						local hum = char:FindFirstChildOfClass("Humanoid")
						if hum and hum.Health > 0 then
							workspace:SetAttribute("GF_SweepHits", (workspace:GetAttribute("GF_SweepHits") or 0) + 1)
							VitalsService.applyDamage(plr, 24 * (tonumber(model:GetAttribute("DamageMultiplier")) or 1), "OfficerSweep", sweepOrigin, model)
						end
					end
				end
			end)
		end
	end
	-- Fairness rule: only a couple of hostiles may be firing at once. Measured at the objective, four of them put
	-- 22 hits into a stationary player in seven seconds, which is a firing squad rather than a fight.
	local facingOk = (not facingGateOn()) or facingError(actor, origin, targetRoot.Position) <= 0.45
	local reloading = now < (actor.reloadingUntil or 0)
	if now >= actor.nextAttack and facingOk and not reloading and EnemyService.claimFireSlot(model) then
		local auraRate = EnemyService.auraRate(model)
		model:SetAttribute("AuraRate", auraRate)
		local cadenceRate = tonumber(model:GetAttribute("CadenceRate")) or 1
		actor.nextAttack = now + ((def.attackCooldown + (tonumber(def.recovery) or 0)) * auraRate) / math.max(0.1, cadenceRate)
		local windUp = tonumber(def.chargeTime) or tonumber(def.telegraph) or 0.55
	actor.telegraphUntil = now + windUp
	if def.chargeTime then
		model:SetAttribute("ChargingUntil", now + windUp)
		workspace:SetAttribute("GF_LastCharge", model.Name .. ":" .. tostring(windUp))
	end
		actor.telegraphTarget = target
		ReplicatedStorage.GF.Remotes.EnemyTelegraph:FireAllClients(model, windUp)
		task.delay(windUp, function()
		debugAttr("GF_LastAttackAttempt", "entry")
			-- the fire slot must release on EVERY exit path: early returns previously leaked it,
			-- and since slots cap at 2 globally, two leaked slots silenced all hostile fire for 3s.
			if model:GetAttribute("Dead") then
				EnemyService.releaseFireSlot(model)
				return
			end
			local stillTarget = target.Character
			local stillRoot = stillTarget and stillTarget:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not stillRoot then
				EnemyService.releaseFireSlot(model)
				return
			end
			if not lineOfSight(root.Position, stillRoot.Position, { model, stillTarget }) then
				debugAttr("GF_LastAttackAttempt", "los-fail")
				EnemyService.releaseFireSlot(model)
				return
			end
			debugAttr("GF_LastAttackAttempt", "los-pass")
			-- facing gate: keep turning toward the target for up to 0.5 s; if the body still is not facing it, hold fire
			if facingGateOn() then
				local waited = 0
				while waited < 0.5 do
					local tr = target.Character and target.Character:FindFirstChild("HumanoidRootPart")
					if not tr or model:GetAttribute("Dead") or not model.Parent then
						break
					end
					actor.locomotion.aimYaw = NPCLocomotion.yawOf(Vector3.new(tr.Position.X - root.Position.X, 0, tr.Position.Z - root.Position.Z))
					if facingError(actor, root.Position, tr.Position) <= 0.3 then
						break
					end
					task.wait(0.05)
					waited += 0.05
				end
				local tr2 = target.Character and target.Character:FindFirstChild("HumanoidRootPart")
				if model:GetAttribute("Dead") or not tr2 or facingError(actor, root.Position, tr2.Position) > 0.5 then
					workspace:SetAttribute("GF_ShotsHeldNotFacing", (workspace:GetAttribute("GF_ShotsHeldNotFacing") or 0) + 1)
					actor.nextAttack = os.clock() + 0.25
					EnemyService.releaseFireSlot(model)
					return
				end
			end
			local d = (stillRoot.Position - root.Position).Magnitude
			if d > def.attackRange * 1.35 then
				EnemyService.releaseFireSlot(model)
				return
			end
			-- Burst fire: the authored patterns are 8x3, 6x4, 32x1, 38x1 and 12x2.
			local burst = def.burst
			local shots = (type(burst) == "table" and tonumber(burst.count)) or 1
			local interval = (type(burst) == "table" and tonumber(burst.interval)) or 0
			for shot = 1, shots do
				if model:GetAttribute("Dead") then
					break
				end
				local liveRoot = target.Character and target.Character:FindFirstChild("HumanoidRootPart")
				if not liveRoot or (liveRoot.Position - root.Position).Magnitude > def.attackRange * 1.35 then
					break
				end
				local shotFacingErr = facingError(actor, root.Position, liveRoot.Position)
				if facingGateOn() and shotFacingErr > 0.6 then
					break
				end
				workspace:SetAttribute("GF_ShotsFired", (workspace:GetAttribute("GF_ShotsFired") or 0) + 1)
				if shotFacingErr > 0.5 then
					workspace:SetAttribute("GF_ShotsOffFacing", (workspace:GetAttribute("GF_ShotsOffFacing") or 0) + 1)
				end
				if shotFacingErr > (tonumber(workspace:GetAttribute("GF_MaxShotFacingErr")) or 0) then
					workspace:SetAttribute("GF_MaxShotFacingErr", shotFacingErr)
				end
				-- dtShot must be measured BEFORE overwriting lastFiredAt: the OU correlation factor rho
				-- depends on time since the PREVIOUS shot. previously the assignment came first, making
				-- dtShot~=0, rho=1 always — the correlated error never decayed and random-walked away
				-- from the target, so accumulated error made hits impossible after the first few shots.
				-- measured: q reached 1.00 with zero hits in 24 shots before this fix.
				local dtSinceShot = os.clock() - (actor.lastFiredAt or 0)
				actor.lastFiredAt = os.clock()
				-- Hit resolution (spec section 27): physical aim dispersion, not dice. the soldier aims at
				-- the target with a correlated error whose magnitude combines distance-scaled floor,
				-- acquisition quality, relative angular motion, observation uncertainty, and own
				-- suppression. error inside the torso extent is a hit; outside is a visible miss whose
				-- tracer lands where the aim actually was — suppression reads as near-miss pressure.
				local liveCharacter = target.Character
				local rolling = liveCharacter and liveCharacter:GetAttribute("Rolling") == true
				local dist = (liveRoot.Position - root.Position).Magnitude
				local diff = difficultyOf(actor)
				local rangeScale = dist / 50 -- dispersion scales with range: distant shots spread wider
				-- relative angular velocity (spec formula): omega = ||r x v|| / ||r||^2
				local relPos = liveRoot.Position - root.Position
				local relVel = (liveRoot.AssemblyLinearVelocity - Vector3.zero) -- shooter is kinematic
				-- Assembly velocity can be absent or stale for server-adjusted characters, dodges,
				-- knockback, and test harness motion. The perception tracker already derives planar
				-- velocity from observed positions; use it as a fallback rather than treating a moving
				-- player as stationary.
				if relVel.Magnitude < 2 and actor.tracking then
					local trk = actor.tracking[target]
					if trk then
						relVel = Vector3.new(trk.vx or 0, 0, trk.vz or 0)
					end
				end
				local omega = 0
				if relPos.Magnitude > 1 then
					omega = (relPos:Cross(relVel)).Magnitude / math.max(relPos.Magnitude ^ 2, 1)
				end
				local q = actor.acquisition or 0
				local sigma
				local mem = actor.perception and actor.perception.memory[target]
				local obsUncertainty = mem and (mem.uncertainty + (os.clock() - mem.observedAt) * 1.1) or 6
				local trackMode = workspace:GetAttribute("GF_TrackingModel") or "legacy"
				local useEstimator = trackMode == "estimator" or trackMode == "estimator2"
				local trackUnc = 0
				local predX, predZ
				if useEstimator then
					-- tracking architecture v1: motion degradation enters through tracker uncertainty and
					-- systematic prediction bias; the 0.7 omega term is deleted in this mode (no double counting)
					actor.tracking = actor.tracking or {}
					local trk = actor.tracking[target]
					if trk then
						local par = TargetTracker.params(diff)
						TargetTracker.pump(trk, par, os.clock())
						trackUnc = (trackMode == "estimator2") and TargetTracker.uncertaintyAtV2(trk, os.clock())
						or TargetTracker.uncertaintyAt(trk, par, os.clock())
						predX, predZ = TargetTracker.predictTo(trk, os.clock())
					else
						trackUnc = 1.0
					end
				end
				sigma = (SIGMA_FLOOR[diff] or SIGMA_FLOOR.Normal) * rangeScale
					+ SIGMA_INITIAL * ((1 - q) ^ 1.5) * rangeScale
					+ (if useEstimator then trackUnc * 0.8 else omega * dist * 0.08)
					+ obsUncertainty * (if useEstimator then 0 else 0.18) -- estimator: tracker fully owns staleness (double-count audit)
					+ (actor.suppression or 0) * 2.2 -- suppressed shooters shake
				-- calibration hook: swept during difficulty tuning, 1.0 in production
				sigma = sigma * (tonumber(workspace:GetAttribute("GF_SigmaScale")) or 1)
				-- rolling targets are genuinely harder: evasive motion multiplies the motion term
				if rolling then
					sigma = sigma * 1.9
				end
				-- temporally correlated aim error (OU-like): consecutive shots walk around the aim
				-- point rather than snapping independently — tracers read as tracking a target.
				local rho = math.exp(-2.2 * math.min(dtSinceShot, 1))
				actor.aimErr = (actor.aimErr or Vector3.zero) * rho
					+ Vector3.new((math.random() - 0.5) * 2, (math.random() - 0.5) * 0.8, (math.random() - 0.5) * 2)
						* sigma * math.sqrt(math.max(0, 1 - rho * rho))
				local errMag = actor.aimErr.Magnitude
				local aimPoint = liveRoot.Position
				if useEstimator and predX then
					local biasX = predX - liveRoot.Position.X
					local biasZ = predZ - liveRoot.Position.Z
					errMag = Vector3.new(actor.aimErr.X + biasX, actor.aimErr.Y, actor.aimErr.Z + biasZ).Magnitude
					aimPoint = Vector3.new(predX, liveRoot.Position.Y, predZ)
				end
				-- Projectile flight: the shot is a physical straight-line energy bolt, not an instantaneous
				-- hitscan dice roll. The firing solution is computed now (including imperfect target lead),
				-- the bolt is clipped by the first hard obstruction, and damage resolves when it arrives.
				local muzzle = projectileMuzzle(model, root)
				local projectileSpeed = PROJECTILE_SPEED[def.id] or 245
				local leadSkill = PROJECTILE_LEAD[diff] or PROJECTILE_LEAD.Normal
				if rolling then
					leadSkill *= 0.55 -- rolls are nonlinear evasive motion, not trackable constant velocity
				end
				local planarVel = Vector3.new(relVel.X, 0, relVel.Z)
				local leadPoint = aimPoint
				local flightTime = math.max(0.03, (leadPoint - muzzle).Magnitude / projectileSpeed)
				for _ = 1, 2 do
					leadPoint = aimPoint + planarVel * flightTime * leadSkill
					flightTime = math.max(0.03, (leadPoint - muzzle).Magnitude / projectileSpeed)
				end
				local intendedPoint = leadPoint + (actor.aimErr or Vector3.zero)
				local obstruction = raycastObstruction(muzzle, intendedPoint, { model, liveCharacter })
				local blocked = obstruction ~= nil
				local impactPoint = obstruction and obstruction.Position or intendedPoint
				flightTime = math.max(0.03, (impactPoint - muzzle).Magnitude / projectileSpeed)

				local sigFloor = (SIGMA_FLOOR[diff] or SIGMA_FLOOR.Normal) * rangeScale
				local sigAcq = SIGMA_INITIAL * ((1 - q) ^ 1.5) * rangeScale
				local sigMotion = omega * dist * 0.08
				local sigObs = obsUncertainty * 0.18
				local sigSupp = (actor.suppression or 0) * 2.2
				local telemetryBase = {
					enemyId = model.Name,
					archetype = def.id,
					difficulty = diff,
					distance = math.floor(dist * 100 + 0.5) / 100,
					sigmaFinal = sigma,
					sigmaFloor = sigFloor,
					sigmaAcquisition = sigAcq,
					sigmaMotion = sigMotion,
					sigmaObsUnc = sigObs,
					sigmaSuppression = sigSupp,
					aimErrorMag = math.floor(errMag * 1000 + 0.5) / 1000,
					acquisitionQ = math.floor(q * 1000 + 0.5) / 1000,
					blocked = blocked,
					rolling = rolling,
					targetVelocityMag = math.floor(relVel.Magnitude * 100 + 0.5) / 100,
					targetTransverseSpeed = math.floor((omega * dist) * 100 + 0.5) / 100,
					trackingModel = useEstimator and trackMode or "legacy",
					trackUnc = math.floor(trackUnc * 1000 + 0.5) / 1000,
					projectileSpeed = projectileSpeed,
					flightTime = math.floor(flightTime * 1000 + 0.5) / 1000,
					leadSkill = leadSkill,
				}
				local firedFrom = muzzle
				local firedAtPosition = liveRoot.Position
				local firedAtClock = os.clock()
				-- Client presentation receives explicit ballistic parameters. Legacy two-argument calls
				-- from sentries/abilities still render as instant tracers; this four-argument form is a projectile.
				ReplicatedStorage.GF.Remotes.EnemyFired:FireAllClients(model, impactPoint, projectileSpeed, firedFrom)
				workspace:SetAttribute("GF_EnemyProjectiles", (workspace:GetAttribute("GF_EnemyProjectiles") or 0) + 1)
				task.delay(flightTime, function()
					local impactCharacter = target.Character
					local impactRoot = impactCharacter and impactCharacter:FindFirstChild("HumanoidRootPart") :: BasePart?
					local impactHumanoid = impactCharacter and impactCharacter:FindFirstChildOfClass("Humanoid")
					local targetAlive = impactRoot ~= nil and impactHumanoid ~= nil and impactHumanoid.Health > 0
					local closest = math.huge
					if impactRoot then
						-- Swept-sphere approximation: the bolt can intersect the torso anywhere along its path,
						-- not only at the final predicted endpoint. This is intentionally simple and cheap.
						closest = pointSegmentDistance(impactRoot.Position, firedFrom, impactPoint)
					end
					local isHit = (not blocked) and targetAlive and closest <= HIT_RADIUS
					if Telemetry.enabled() then
						local payload = table.clone(telemetryBase)
						payload.closestApproach = math.floor(math.min(closest, 999) * 1000 + 0.5) / 1000
						payload.targetDisplacement = impactRoot and math.floor((impactRoot.Position - firedAtPosition).Magnitude * 100 + 0.5) / 100 or -1
						payload.impactLatency = math.floor((os.clock() - firedAtClock) * 1000 + 0.5) / 1000
						Telemetry.emit(isHit and "enemy_attack_hit" or "enemy_attack_miss", payload)
					end
					debugAttr("GF_LastProjectileFlightTime", os.clock() - firedAtClock)
					if isHit then
						debugAttr("GF_LastShotPos", impactRoot.Position)
						local dmgMult = tonumber(model:GetAttribute("DamageMultiplier")) or 1
						VitalsService.applyDamage(target, def.damage * dmgMult, def.id, impactRoot.Position, model)
						debugAttr("GF_LastAttackAttempt", "hit")
						debugAttr("GF_EnemyHits", (workspace:GetAttribute("GF_EnemyHits") or 0) + 1)
					else
						debugAttr("GF_LastAttackAttempt", rolling and "dodged" or (blocked and "cover" or "miss"))
						debugAttr("GF_EnemyMisses", (workspace:GetAttribute("GF_EnemyMisses") or 0) + 1)
					end
				end)
				if interval > 0 and shot < shots then
					task.wait(interval)
				end
			end
			EnemyService.releaseFireSlot(model)
			actor.shotsSinceMove = (actor.shotsSinceMove or 0) + 1
			-- weapon-handling rhythm: count completed firing cycles rather than simulating every
			-- cartridge. One element naturally pauses to reload while the other maintains fire.
			actor.burstsSinceReload = (actor.burstsSinceReload or 0) + 1
			local reloadCycle = (def.id == "Marksman" or def.id == "Heavy") and 4 or 5
			if actor.burstsSinceReload >= reloadCycle then
				actor.burstsSinceReload = 0
				actor.reloadingUntil = os.clock() + 1.55 + math.random() * 1.05
				publishDebugAttr(model, "GFReloadingUntil", actor.reloadingUntil)
				enemyAction(model, "reload")
			end
			local wantsCover = string.find(string.lower(actor.behavior or ""), "cover") ~= nil
				or string.find(string.lower(actor.behavior or ""), "guard") ~= nil
			-- reposition cadence (spec section 27): how many shots before sliding again scales with
			-- archetype urgency — vanguards skate constantly, heavies plant like turrets.
			local moveThreshold = math.max(1, math.round(3 - prof.repositionUrgency * 2.5))
			if wantsCover and actor.shotsSinceMove >= moveThreshold then
				local side = (math.random() < 0.5) and 1 or -1
				local perp = Vector3.new(-(stillRoot.Position - root.Position).Unit.Z, 0, (stillRoot.Position - root.Position).Unit.X) * side
				-- retreat behavior (spec section 23 morale-lite): below the archetype's retreat
				-- threshold a wounded soldier's slides bias away from the threat — falling back
				-- while fighting, not routing. heavies/vanguards never do (threshold 0).
				local hum = model:FindFirstChildOfClass("Humanoid")
				local hpFrac = hum and hum.Health / math.max(1, hum.MaxHealth) or 1
				local retreatBias = Vector3.zero
				if hpFrac < prof.retreatHpFrac then
					retreatBias = -(stillRoot.Position - root.Position).Unit * 0.6
				end
				actor.repositionDir = (perp.Unit + retreatBias).Unit
				actor.repositionUntil = os.clock() + 1.4
				actor.shotsSinceMove = 0
				workspace:SetAttribute("GF_Repositions", (workspace:GetAttribute("GF_Repositions") or 0) + 1)
			end
		end)
	elseif now >= actor.nextAttack and facingOk then
		-- Denied a firing slot. A queued hostile that just stands there reads as broken, so it sidesteps instead -
		-- this is also the only branch that moves hostiles that never win the slot.
		actor.holdsSinceMove = (actor.holdsSinceMove or 0) + 1
		if actor.holdsSinceMove >= 2 then
			local side = (math.random() < 0.5) and 1 or -1
			local toUs = (targetRoot.Position - root.Position)
			local perp = Vector3.new(-toUs.Z, 0, toUs.X)
			if perp.Magnitude > 0.1 then
				actor.repositionDir = perp.Unit * side
				actor.repositionUntil = os.clock() + 1.1
			end
			actor.holdsSinceMove = 0
			workspace:SetAttribute("GF_Repositions", (workspace:GetAttribute("GF_Repositions") or 0) + 1)
		end
	end
end

-- Fire discipline is squad-local, not world-global. The old global cap made distant engagements
-- suppress each other: two enemies firing anywhere could silence a separate squad fighting here.
-- A line squad normally keeps roughly two weapons in the air; elite teams coordinate one more.
local MAX_FIRING = 2
local firing: { [Model]: number } = {}

local function fireCapFor(model: Model): number
	local a = actors[model]
	if a and a.def and (a.def.tier == "Elite" or a.def.tier == "Boss") then
		return 3
	end
	return MAX_FIRING
end

-- Commander aura: +10% fire rate for allies within 45 studs, no stacking (single nearest Officer is
-- enough), and it disappears the moment the Officer dies because it reads live models each call.
function EnemyService.auraRate(model: Model): number
	local selfPosition = model.PrimaryPart and model.PrimaryPart.Position
	if not selfPosition then
		return 1
	end
	for other in pairs(actors) do
		if other ~= model and other.Parent and other:GetAttribute("Dead") ~= true and other.Name == "Officer" then
			local part = other.PrimaryPart
			if part and (part.Position - selfPosition).Magnitude <= 45 then
				return 0.9
			end
		end
	end
	return 1
end

function EnemyService.claimFireSlot(model: Model): boolean
	local now = os.clock()
	for other, at in pairs(firing) do
		if not other.Parent or now - at > 3 then
			firing[other] = nil
		end
	end
	if firing[model] then
		return false
	end
	local selfActor = actors[model]
	local selfSquad = selfActor and selfActor.squad or nil
	local count = 0
	for other in pairs(firing) do
		local otherActor = actors[other]
		if otherActor and otherActor.squad == selfSquad then
			count += 1
		end
	end
	local cap = fireCapFor(model)
	if count >= cap then
		debugAttr("GF_FireSlotsHeld", count)
		return false
	end
	firing[model] = now
	debugAttr("GF_FireSlotsHeld", count + 1)
	return true
end

function EnemyService.releaseFireSlot(model: Model)
	firing[model] = nil
end

-- Hearing (S06-008): weapon-scaled gunfire noise alerts a hostile for several seconds -
-- alerted hostiles perceive in all directions and investigate the noise position if idle.
function EnemyService.hearGunfire(position: Vector3, player: Player?, noise: any?)
	NPCOperations.noteContact(position, "gunfire")
	pcall(function()
		require(script.Parent.EncounterDirector).noteGunfire(position, noise)
	end)
	local now = os.clock()
	local noiseRange = noise and tonumber(noise.range) or HEARING_RANGE
	local noiseLoudness = noise and tonumber(noise.loudness) or 1
	for model, actor in pairs(actors) do
		if model.Parent and model:GetAttribute("Dead") ~= true and model.PrimaryPart then
			local dist = (model.PrimaryPart.Position - position).Magnitude
			if dist <= noiseRange then
				actor.alertedUntil = now + 8
				actor.nextTick = math.min(actor.nextTick or math.huge, now + 0.05 + math.random() * 0.1)
				-- auditory perception (spec section 18): approximate source with distance-scaled
				-- spatial error and loudness attenuation — never exact positions by sound alone.
				if actor.perception then
					local loudness = math.clamp((1 - dist / noiseRange) * noiseLoudness, 0.12, 1)
					-- Far-edge ballistic noise is positional, not identity knowledge. Close/loud shots may
					-- be associated with a shooter because the enemy can plausibly localize the source.
					local sourcePlayer = (dist <= noiseRange * 0.58 or loudness >= 0.55) and player or nil
					NPCPerception.hearEvent(actor.perception, position, dist, loudness, sourcePlayer)
				end
				-- nearby gunfire is suppressive pressure even when it misses: rounds cracking within
				-- a few studs of the position are what pins soldiers (spec section 23).
				if dist <= 18 then
					addSuppression(actor, 0.09 * (1 - dist / 18), tacticalProfile(actor.def))
				end
				workspace:SetAttribute("GF_AlertedCount", (workspace:GetAttribute("GF_AlertedCount") or 0) + 1)
			end
		end
	end
end

-- Damage threat memory (S06-013 recentThreat): scoring prefers players who recently hurt the actor.
function EnemyService.noteThreat(model: Model, player: Player)
	local actor = actors[model]
	if actor then
		local now = os.clock()
		actor.recentThreat = actor.recentThreat or {}
		local visuallyAssociated = actor.target == player
		if actor.perception and now - (actor.perception.lastVisible[player] or -999) <= 3 then
			visuallyAssociated = true
		end
		if visuallyAssociated then
			actor.recentThreat[player] = now
		end
		actor.alertedUntil = now + 8
		actor.nextTick = math.min(actor.nextTick or math.huge, now + 0.03 + math.random() * 0.07)
		-- damage awareness (spec section 17): pain is unambiguous — the soldier knows roughly
		-- where the fire came from without needing to see the shooter.
		if actor.perception and player.Character and model.PrimaryPart then
			local shooterRoot = player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if shooterRoot then
				-- Pain gives direction and rough range, not the exact shooter coordinate. Angular and
				-- range error both grow with distance; close hits are localized much better than long fire.
				local victimPos = model.PrimaryPart.Position
				local toShooter = (shooterRoot.Position - victimPos) * Vector3.new(1, 0, 1)
				local dist = math.max(1, toShooter.Magnitude)
				local unit = toShooter.Unit
				local halfAngle = math.rad(math.clamp(10 + dist * 0.16, 12, 36))
				local angle = (math.random() - 0.5) * 2 * halfAngle
				local c, sn = math.cos(angle), math.sin(angle)
				local roughDir = Vector3.new(unit.X * c - unit.Z * sn, 0, unit.X * sn + unit.Z * c)
				local roughRange = math.max(6, dist * (0.82 + math.random() * 0.36))
				local estimatedSource = victimPos + roughDir * roughRange
				local uncertainty = math.clamp(6 + dist * 0.22, 8, 32)
				local confidence = math.clamp(0.68 - dist / 350, 0.42, 0.68)
				NPCPerception.noteDamage(actor.perception, visuallyAssociated and player or nil, estimatedSource, uncertainty, confidence)
			end
		end
		-- suppression impulse (spec section 23): actually taking a hit is the strongest pressure event
		addSuppression(actor, 0.45, tacticalProfile(actor.def))
	end
end

-- Commander relay call. Spec: a 2 s call when a relay is active; death clears the pending call.
-- Kept out of tickActor so the attack path stays untouched.
local calls = {}
local relayCallUsed = false

function EnemyService.resetCalls()
	relayCallUsed = false
	workspace:SetAttribute("GF_RelayCallUsed", false)
end
-- stage G3: channel requires physically reaching the beacon (18 studs), not radio-in-range.
-- The run across open ground IS the counterplay window — 70 meant officers channeled from
-- wherever they already stood and the alarm economy had no spatial gameplay at all.
-- (constants forward-declared above tickActor)

-- shared scan: every live alarm beacon plus the legacy relay interactable. Cached two
-- seconds; liveness re-checked at use time because destruction leaves the part in place.
local callPointsCache: { Instance } = {}
local callPointsScannedAt = 0
scanCallPoints = function(): { Instance }
	local now = os.clock()
	if now - callPointsScannedAt < 2 and #callPointsCache > 0 then
		return callPointsCache
	end
	callPointsScannedAt = now
	local pts = {}
	for _, d in ipairs(workspace:GetDescendants()) do
		if d:IsA("BasePart") then
			if d:GetAttribute("GFInteract") == "Relay" then
				table.insert(pts, d)
			elseif d:GetAttribute("GFAlarm") == true then
				table.insert(pts, d)
			end
		end
	end
	callPointsCache = pts
	return pts
end


debugAttr = function(key: string, value: any)
	if workspace:GetAttribute("GF_DebugEnemy") == true then
		workspace:SetAttribute(key, value)
	end
end

function EnemyService.callState()
	local rows = {}
	for model, state in pairs(calls) do
		rows[#rows + 1] = (model.Name or "?") .. ":" .. tostring(state.cancelled and "cancelled" or (state.done and "done" or (state.at and "pending" or "idle"))) .. (state.evidence and (":" .. state.evidence) or "")
	end
	return table.concat(rows, ",")
end


officerCallEvidence = function(model: Model, actor: any, now: number): string?
	if actor.target and actor.target.Character then
		return "contact"
	end
	if (actor.confidence or 0) >= 0.25 then
		return "memory"
	end
	if (actor.alertedUntil or 0) > now then
		return "alarm"
	end
	local squad = actor.squad
	if squad then
		if squad.casualty and now - squad.casualty.at <= 60 then
			return "casualty"
		end
		for _, report in pairs(squad.reportedTargets or {}) do
			if now - (report.observedAt or 0) <= 25 and (report.confidence or 0) >= 0.2 then
				return "squad_report"
			end
		end
	end
	return nil
end

function EnemyService.startCalls()
	task.spawn(function()
		-- stage G: call points are every live alarm beacon plus the legacy comms relay
		-- interactable. Each point fires once per mission — a stronghold's two beacons are
		-- two separate chances to raise the alarm, and shooting a point out (or killing the
		-- channeling officer) is the counterplay. Channels are globally serialized: one
		-- transmission at a time, so overlapping assaults cannot stack simultaneous waves.
		local cachedPoints: { Instance } = {}
		local usedPoints: { [Instance]: boolean } = {}
		while true do
			task.wait(0.5)
			local points = cachedPoints
			local stale = #points == 0
			if not stale then
				for _, pt in points do
					if pt.Parent == nil then
						stale = true
						break
					end
				end
			end
			if stale then
				points = scanCallPoints()
				cachedPoints = points
			end
			-- live re-check: a beacon destroyed after the scan is dead immediately, and any
			-- channel running through it dies with it (shoot the panel, kill the call).
			local channelActive = false
			for model in pairs(actors) do
				local state = calls[model]
				if state and state.at and not state.done and not state.cancelled then
					local cp = state.callpoint
					if cp and (cp.Parent == nil or cp:GetAttribute("GFDestroyed") == true) then
						state.cancelled = true
						state.at = nil
						model:SetAttribute("CallingUntil", nil)
						workspace:SetAttribute("GF_CallCancelled", (workspace:GetAttribute("GF_CallCancelled") or 0) + 1)
						workspace:SetAttribute("GF_BeaconCallKilled", (workspace:GetAttribute("GF_BeaconCallKilled") or 0) + 1)
					else
						channelActive = true
					end
				end
			end
			for model in pairs(actors) do
				if model.Name == "Officer" then
					local live = model.Parent ~= nil and model:GetAttribute("Dead") ~= true
					local state = calls[model]
					if not live then
						if state and state.at and not state.cancelled then
							state.cancelled = true
							workspace:SetAttribute("GF_CallCancelled", (workspace:GetAttribute("GF_CallCancelled") or 0) + 1)
						end
						calls[model] = state or { cancelled = true }
					elseif model.PrimaryPart and not (state and state.done) then
						-- nearest live, unfired call point in range
						local best: Instance? = nil
						local bestDist = math.huge
						for _, pt in points do
							if not usedPoints[pt] and pt.Parent and pt:GetAttribute("GFDestroyed") ~= true then
								local distance = (model.PrimaryPart.Position - (pt :: BasePart).Position).Magnitude
								if distance <= CALL_RANGE and distance < bestDist then
									best = pt
									bestDist = distance
								end
							end
						end
						if best then
							state = state or {}
							calls[model] = state
							local actor = actors[model]
							local evidence = actor and officerCallEvidence(model, actor, os.clock()) or nil
							if not state.at and not state.cancelled and evidence and not channelActive then
								state.evidence = evidence
								state.at = os.clock() + CALL_TIME
								state.callpoint = best
								model:SetAttribute("CallingUntil", state.at)
								workspace:SetAttribute("GF_LastCall", model.Name .. ":started:" .. evidence)
								channelActive = true
							elseif state.at and not state.done and os.clock() >= state.at then
								state.done = true
								state.at = nil
								if state.callpoint then
									usedPoints[state.callpoint] = true
								end
								workspace:SetAttribute("GF_RelayCallUsed", true)
								model:SetAttribute("CallingUntil", nil)
								local centre = model.PrimaryPart.Position
								pcall(function()
									require(script.Parent.EncounterDirector).requestWave(centre, {
										sizeHint = 3,
										radius = 28,
										reason = "officer_reinforcement",
										phase = "assault",
										lead = 5,
									})
								end)
								workspace:SetAttribute("GF_Reinforcements", (workspace:GetAttribute("GF_Reinforcements") or 0) + 1)
								-- stage G4: officer alarms specifically — the silence-bonus tier tracks these,
								-- not field scout transmissions.
								workspace:SetAttribute("GF_OfficerAlarmsRaised", (workspace:GetAttribute("GF_OfficerAlarmsRaised") or 0) + 1)
								workspace:SetAttribute("GF_LastCall", model.Name .. ":reinforcements")
								workspace:SetAttribute("GF_CallCompletedBy", tostring(workspace:GetAttribute("GF_CallCompletedBy") or "") .. model.Name .. "@" .. string.format("%.1f", os.clock()) .. ";")
							end
						end
					end
				end
			end
			workspace:SetAttribute("GF_CallState", EnemyService.callState())
		end
	end)
end

local function cognitionInterval(actor: any): number
	local now = os.clock()
	if actor.target
		or actor.retreating
		or (actor.telegraphUntil or 0) > now
		or (actor.reloadingUntil or 0) > now
		or (actor.beaconUntil or 0) > now
		or (actor.squad and actor.squad.mission and actor.squad.mission.state ~= "complete")
	then
		return TICK
	end
	if (actor.confidence or 0) > 0.08 then
		return 0.3
	end
	if actor.nearestPlayerDist == nil then
		return TICK -- first think after spawn: establish local player distance before applying LOD
	end
	local dist = actor.nearestPlayerDist
	if dist <= 140 then
		return 0.35
	elseif dist <= 280 then
		return 0.65
	end
	return 1.0
end

function EnemyService.debugCostTelemetry()
	return {
		attributeWrites = attributeWriteCounts,
		enemyActions = enemyActionEventCounts,
	}
end

local actorPositionsScratch: { [Model]: Vector3 } = {}
local groundIgnoreScratch: { Instance } = {}

function EnemyService.start()
	EnemyService.startCalls()
	-- Locomotion loop (spec section 8/11): movement integration is decoupled from the decision
	-- tick. Position/velocity/facing update every frame through NPCLocomotion — the 5Hz tactical
	-- layer only submits intents (moveTo/followPath/stop/aimYaw). One writer owns each root.
	local frameCount = 0
	RunService.Heartbeat:Connect(function(dt)
		if dt > 0.1 then
			dt = 0.1
		end
		frameCount += 1
		-- neighbor positions for separation, refreshed every 3rd frame to bound the O(n^2) pass
		if frameCount % 3 == 1 then
			-- Reuse the broadphase and per-actor neighbor tables. The previous version allocated
			-- a positions table plus one table per actor every third frame, which was steady GC
			-- churn even when the actual pairwise math was cheap.
			local positions = actorPositionsScratch
			table.clear(positions)
			for model, actor in pairs(actors) do
				local root = model.PrimaryPart
				if model.Parent and root and not model:GetAttribute("Dead") then
					positions[model] = root.Position
				end
			end
			for model, actor in pairs(actors) do
				local myPos = positions[model]
				if not myPos then
					continue
				end
				local near = actor.locoNeighbors
				if near then
					table.clear(near)
				else
					near = {}
					actor.locoNeighbors = near
				end
				for other, otherPos in pairs(positions) do
					if other ~= model then
						local d = (otherPos - myPos).Magnitude
						if d < 9 then
							near[#near + 1] = { position = otherPos, radius = 1.6 }
						end
					end
				end
			end
		end
		-- Ground probes must never classify combat actors as terrain. ActiveActors contains every
		-- enemy hit volume including the Bastion; characters are dynamic support no soldier may climb.
		-- The ignore list changes slowly (mission reset, vegetation creation, respawn), so refresh
		-- a reused scratch table twice per second rather than allocating it for every actor frame.
		if frameCount % 30 == 1 or #groundIgnoreScratch == 0 then
			table.clear(groundIgnoreScratch)
			table.insert(groundIgnoreScratch, getFolder())
			local vegetation = workspace:FindFirstChild("GFVegetation")
			if vegetation then
				table.insert(groundIgnoreScratch, vegetation)
			end
			local fx = workspace:FindFirstChild("GF_FX")
			if fx then
				table.insert(groundIgnoreScratch, fx)
			end
			for _, plr in ipairs(Players:GetPlayers()) do
				if plr.Character then
					table.insert(groundIgnoreScratch, plr.Character)
				end
			end
		end
		local groundIgnore = groundIgnoreScratch
		for model, actor in pairs(actors) do
			local root = model.PrimaryPart
			if not model.Parent or not root or not actor.locomotion then
				continue
			end
			if model:GetAttribute("Dead") then
				continue -- death presentation owns the root once the actor is dead
			end
			if EnemyService.isStunned(model) then
				continue -- EMP freeze: intents are stateful, so stepping here would keep moving
			end
			local stuck = NPCLocomotion.step(
				actor.locomotion,
				locoProfile(actor.def),
				root,
				dt,
				actor.locoNeighbors or {},
				groundIgnore,
				actor.groundOffset or 3.1
			)
			actor.locoStuck = stuck
		end
	end)
	local accumulator = 0
	RunService.Heartbeat:Connect(function(dt)
		accumulator += dt
		if accumulator < TICK then
			return
		end
		local step = accumulator
		accumulator = 0
		local engaged, withTarget = 0, 0
		for model, a in pairs(actors) do
		local liveTarget = a.target and a.target.Character and a.target.Character:FindFirstChild("HumanoidRootPart")
		local closeEnough = liveTarget ~= nil and model.PrimaryPart ~= nil and (liveTarget.Position - model.PrimaryPart.Position).Magnitude <= 260
		if closeEnough then withTarget += 1 end
			if a.lastFiredAt and os.clock() - a.lastFiredAt <= 3 then engaged += 1 end
		end
		publishDebugAttr(workspace, "GF_EnemiesEngaged", engaged)
		publishDebugAttr(workspace, "GF_EnemiesTracked", withTarget)
		-- scheduler: actors think on staggered simulation-tier clocks. Engaged/alerted actors stay
		-- at combat cadence; distant idle garrisons cheapen out rather than consuming the same
		-- perception/raycast budget as active combatants. Tick cost is published for measurement.
		local tickStart = os.clock()
		local ticked = 0
		for model, actor in actors do
			-- staggered cognition: actors keep individual think clocks rather than every brain
			-- firing on the same global 0.2s frame. dt is the actor's real elapsed interval.
			if tickStart < (actor.nextTick or 0) then
				continue
			end
			local interval = cognitionInterval(actor)
			actor.nextTick = tickStart + interval + math.random() * math.min(0.18, interval * 0.25)
			local actorDt = math.clamp(tickStart - (actor.lastThink or (tickStart - step)), 0.08, 1.1)
			actor.lastThink = tickStart
			ticked += 1
			local ok, err = pcall(tickActor, model, actor, actorDt)
			if not ok then
				-- error tolerance: transient failures (a target's character mid-respawn, a raycast
				-- against a half-streamed world) must not permanently kill the brain. three strikes
				-- in a row before the actor is dropped; a clean tick resets the count.
				actor.tickErrors = (actor.tickErrors or 0) + 1
				warn("[GF] enemy tick error (" .. actor.tickErrors .. "): " .. tostring(err))
				if actor.tickErrors >= 3 then
					NPCNavigation.cleanup(model)
					actors[model] = nil
				end
			else
				actor.tickErrors = 0
				if model.Parent then
					local desiredState = resolveSpecState(model, actor)
					local currentState = model:GetAttribute("GFState")
					local publishState = desiredState
					if currentState ~= nil and desiredState ~= currentState and not STATE_PUBLISH_IMMEDIATE[desiredState] then
						if actor.pendingState == desiredState and tickStart - (actor.pendingStateAt or 0) >= STATE_PUBLISH_HOLD then
							actor.pendingState = nil
							actor.pendingStateAt = nil
						else
							if actor.pendingState ~= desiredState then
								actor.pendingState = desiredState
								actor.pendingStateAt = tickStart
							end
							publishState = currentState
						end
					else
						actor.pendingState = nil
						actor.pendingStateAt = nil
					end
					if currentState ~= nil and publishState ~= currentState then
						emitStateCue(model, actor, publishState)
					end
					publishAttr(model, "GFState", publishState)
					-- spec sec.71 stamp at the UNIVERSAL resolution point — squad-coordinated states
					-- (Suppress etc.) bypass the per-branch assignment, so stamping there missed them
					local tp = nil
					local target = actor.target
					if target then
						local tchar = target.Character or (target.Parent and target.Parent:IsA("Model") and target.Parent)
						local troot = tchar and tchar:FindFirstChild("HumanoidRootPart")
						if troot then tp = troot.Position end
					end
					if tp then
						actor.lastLegitTargetPos = tp
						actor.lastLegitTargetAt = tickStart
					elseif actor.lastLegitTargetPos and (actor.confidence or 0) > 0.08 then
						-- last-known positions are legitimate aim information while memory persists; using
						-- them also prevents visible/network aim flicker when LOS interrupts briefly.
						tp = actor.lastLegitTargetPos
					end
					local oldTp = model:GetAttribute("GFLegitTarget")
					local publishTp = tp
					if tp and oldTp and typeof(tp) == "Vector3" and typeof(oldTp) == "Vector3" and (tp - oldTp).Magnitude < 1 then
						publishTp = oldTp
					end
					publishAttr(model, "GFLegitTarget", publishTp)
				end
			end
		end
		workspace:SetAttribute("GF_AITickMs", math.floor((os.clock() - tickStart) * 1000 * 100) / 100)
		publishDebugAttr(workspace, "GF_AITicked", ticked)
		-- cumulative telemetry counters: consumers sample deltas, so no reset race is needed
		workspace:SetAttribute("GF_AIAttrWrites", attributeWriteCount)
		workspace:SetAttribute("GF_EnemyActionEvents", enemyActionEventCount)
	end)
end

function EnemyService.clearAll()
	for model in actors do
		if model.Parent then
			model:Destroy()
		end
	end
	actors = {}
	for _, bossName in ipairs({ "BastionWalker", "HighMarshalVeyr" }) do
		local actors = workspace:FindFirstChild("ActiveActors")
		local boss = (actors and actors:FindFirstChild(bossName)) or workspace:FindFirstChild(bossName)
		if boss then
			boss:Destroy()
			workspace:SetAttribute("GF_BossCleared", bossName)
		end
	end
end

function EnemyService.engaged(): number
	local n = 0
	for _, actor in pairs(EnemyService.debugActors and EnemyService.debugActors() or {}) do
		if actor.target then
			n += 1
		end
	end
	return n
end

function EnemyService.debugActors()
	return actors
end

function EnemyService.count(): number
	local n = 0
	for model in actors do
		if model:GetAttribute("Dead") ~= true then
			n += 1
		end
	end
	return n
end

require(script.Parent.EnemyAnimation)

return EnemyService

