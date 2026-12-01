-- Run in Studio EDIT datamodel (execute_luau) with a Studio claim held. Idempotent (replaces Hero_Asc_Rifleman).
-- Generated: tools/art/hero/make_install.sh = this template + rifleman_data.luau + asset id.
-- Builds ServerStorage.GF.Art.Hero_Asc_Rifleman from the uploaded GLB (rigid MeshParts, bind pose from Blender).
-- Rig contract = RigBuilder.luau (AscendancyTrooper) so EnemyAnimClient v2 can drive it unchanged:
--   parts  HumanoidRootPart LowerTorso UpperTorso Head UpperArmL/R LowerArmL/R HandL/R UpperLegL/R LowerLegL/R FootL/R
--   joints RootJoint Waist Neck ShoulderL/R ElbowL/R WristL/R HipL/R KneeL/R AnkleL/R  (Motor6D, parented to Part0)
--   C0/C1 = partBind^-1 * pivot, exactly like RigBuilder, so Transform rotates about the real anatomical pivot.
-- Extra: Rifle (Motor6D RifleGrip on HandR), Glow_* neon accent parts (GlowJoint on their segment).
-- Authored facing -Z, feet at y=0, ~6.6 studs tall (R15 ~5.4): :ScaleTo() to tune. Right-handed shooter (rifle in HandR).
local ASSET_ID = __ASSET_ID__
__DATA__
__HOLD__
local ARCH = "__ARCH__"
local IS = game:GetService("InsertService")
local SS = game:GetService("ServerStorage")
local gf = SS:FindFirstChild("GF") or Instance.new("Folder", SS)
gf.Name = "GF"
local art = gf:FindFirstChild("Art") or Instance.new("Folder", gf)
art.Name = "Art"
local old = art:FindFirstChild("Hero_Asc_Rifleman")
if old then old:Destroy() end

local loaded = IS:LoadAsset(ASSET_ID)
local ENERGY = Color3.fromRGB(169, 99, 233)
local meshes = {}
local seen = {}
for _, d in loaded:GetDescendants() do
	if d:IsA("MeshPart") then
		local n = d.Name:gsub("%.%d+$", ""):match("([^|]+)$")
		meshes[n] = d
		table.insert(seen, n)
	end
end
-- glTF object names are the Blender export names: LeftUpperArm -> UpperArmL etc.
local MAP = { LeftUpperArm = "UpperArmL", LeftLowerArm = "LowerArmL", LeftHand = "HandL", RightUpperArm = "UpperArmR",
	RightLowerArm = "LowerArmR", RightHand = "HandR", LeftUpperLeg = "UpperLegL", LeftLowerLeg = "LowerLegL",
	LeftFoot = "FootL", RightUpperLeg = "UpperLegR", RightLowerLeg = "LowerLegR", RightFoot = "FootR" }
local byRig = {}
for n, m in meshes do byRig[MAP[n] or n] = m end

local rig = Instance.new("Model")
rig.Name = "Hero_Asc_Rifleman"
local parts = {}
local report = { missing = {}, sizeDev = {}, tris = 0, noSA = {} }
local PARENT_OF_GLOW = { Glow_Head = "Head", Glow_UpperTorso = "UpperTorso", Glow_Rifle = "Rifle" }

for fullName, def in DATA.parts do
	local name = fullName:match("([^|]+)$"); name = MAP[name] or name
	local src = byRig[name]
	if not src then table.insert(report.missing, name) continue end
	local p = src:Clone()
	p.Name = name
	p.Anchored = false
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	p.RenderFidelity = Enum.RenderFidelity.Automatic
	p.CollisionFidelity = Enum.CollisionFidelity.Box
	-- keep baked PBR SurfaceAppearance on body parts; glow parts are plain Neon
	local isGlow = name:find("^Glow_") ~= nil
	for _, c in p:GetChildren() do
		if not (c:IsA("SurfaceAppearance") and not isGlow) then c:Destroy() end
	end
	if not isGlow then
		if p:FindFirstChildOfClass("SurfaceAppearance") then report.sa = (report.sa or 0) + 1 else table.insert(report.noSA, name) end
	end
	-- Roblox's glTF importer rotates the mesh 180deg about Y vs the Blender export (loaded positions are (-x,y,-z) of the manifest).
	-- Keep the loaded mesh, rotate each part about its own centre so the baked geometry faces -Z again.
	p.CFrame = CFrame.new(def.center) * CFrame.Angles(0, math.pi, 0)
	report.posDev = (report.posDev or 0) + (Vector3.new(-src.Position.X, src.Position.Y, -src.Position.Z) - def.center).Magnitude
	report.sizeDev[name] = (p.Size - def.size).Magnitude
	report.tris += def.tris
	if name:find("^Glow_") then
		p.Material = Enum.Material.Neon
		p.Color = ENERGY
		p.TextureID = ""
		p.CastShadow = false
	end
	p.Parent = rig
	parts[name] = p
end

local hrp = Instance.new("Part")
hrp.Name = "HumanoidRootPart"
hrp.Size = Vector3.new(1.6, 0.9, 0.9)
hrp.CFrame = CFrame.new(0, 3.05, 0)
hrp.Transparency = 1
hrp.CanCollide = false
hrp.CanQuery = false
hrp.CanTouch = false
hrp.Massless = true
hrp.Parent = rig
parts.HumanoidRootPart = hrp

local function joint(jname, p0n, p1n, pivot)
	local p0, p1 = parts[p0n], parts[p1n]
	if not (p0 and p1) then table.insert(report.missing, jname) return end
	local m = Instance.new("Motor6D")
	m.Name = jname
	m.Part0, m.Part1 = p0, p1
	m.C0 = p0.CFrame:Inverse() * CFrame.new(pivot)
	m.C1 = p1.CFrame:Inverse() * CFrame.new(pivot)
	m.Parent = p0
end
local P = function(n) return DATA.pivots[n].head end
joint("RootJoint", "HumanoidRootPart", "LowerTorso", P("LowerTorso"))
joint("Waist", "LowerTorso", "UpperTorso", P("UpperTorso"))
joint("Neck", "UpperTorso", "Head", P("Head"))
for _, s in { "L", "R" } do
	-- Arms use the real rig names; EnemyAnimClient's hero branch (heroPose) drives them with a rifle-ready stance profile.
	joint("Shoulder" .. s, "UpperTorso", "UpperArm" .. s, P("UpperArm" .. s))
	joint("Elbow" .. s, "UpperArm" .. s, "LowerArm" .. s, P("LowerArm" .. s))
	joint("Wrist" .. s, "LowerArm" .. s, "Hand" .. s, P("Hand" .. s))
	joint("Hip" .. s, "LowerTorso", "UpperLeg" .. s, P("UpperLeg" .. s))
	joint("Knee" .. s, "UpperLeg" .. s, "LowerLeg" .. s, P("LowerLeg" .. s))
	joint("Ankle" .. s, "LowerLeg" .. s, "Foot" .. s, P("Foot" .. s))
end
-- ---- weapon hold (Blender 2-bone IK, asc2_hold.py): Motor6D attribute "Hold" is composed by EnemyAnimClient.setJoint (base * delta * hold)
local H = HOLDALL[ARCH]
local function pivotCF(n) return CFrame.new(P(n)) end
local handHeld = {}
for _, side in { "Right", "Left" } do
	local s = side:sub(1, 1)
	local sh, el = H[side .. "Shoulder"], H[side .. "Elbow"]
	local mS = parts.UpperTorso and parts.UpperTorso:FindFirstChild("Shoulder" .. s)
	local mE = parts["UpperArm" .. s] and parts["UpperArm" .. s]:FindFirstChild("Elbow" .. s)
	if mS then mS:SetAttribute("Hold", sh) end
	if mE then mE:SetAttribute("Hold", el) end
	local pS, pE = pivotCF("UpperArm" .. s), pivotCF("LowerArm" .. s)
	handHeld[s] = pS * sh * pS:Inverse() * pE * el * pE:Inverse() -- hand/forearm world transform in the held pose
end
-- cloth-free hinge parts: 3 Motor6Ds total, driven by one FK pass in EnemyAnimClient.heroPose (no physics/cloth)
joint("TabardF", "LowerTorso", "TabardF", P("TabardF"))
joint("TabardB", "LowerTorso", "TabardB", P("TabardB"))
joint("Cape", "UpperTorso", "Cape", P("Cape"))
-- fixed attachments (rigid): rifle -> HandR, glow parts -> their segment
local function fixed(jname, p0n, p1n)
	local p0, p1 = parts[p0n], parts[p1n]
	if not (p0 and p1) then table.insert(report.missing, jname) return end
	local m = Instance.new("Motor6D")
	m.Name = jname
	m.Part0, m.Part1 = p0, p1
	m.C0 = p0.CFrame:Inverse() * p1.CFrame
	m.C1 = CFrame.new()
	m.Parent = p0
end
local GRIPFIX = { -- owner-approved hold: rifle horizontal, muzzle fwd, between both hands (positions /1.7: captured post-ScaleTo)
	Rifleman = CFrame.new(-0.46632,-0.32667,0.01947,0.15125,0.27717,-0.94884,-0.85749,-0.44075,-0.26544,-0.49177,0.85377,0.17100),
	Vanguard = CFrame.new(-0.33718,-0.25618,0.01084,0.14046,0.28739,-0.94746,-0.85810,-0.44204,-0.26129,-0.49390,0.84971,0.18452),
	Marksman = CFrame.new(-0.53155,-0.43886,0.05368,0.04011,0.39114,-0.91946,-0.88332,-0.41624,-0.21560,-0.46705,0.82082,0.32881),
	Heavy = CFrame.new(-0.50918,-0.35615,0.06008,0.03339,0.45905,-0.88778,-0.90862,-0.35604,-0.21828,-0.41629,0.81395,0.40521),
	Commander = CFrame.new(-0.44345,-0.35474,0.08154,0.13514,0.37540,-0.91696,-0.90290,-0.33447,-0.27000,-0.40806,0.86441,0.29375),
	Archon = CFrame.new(-0.40055,-0.36474,0.20150,0.10873,0.54909,-0.82866,-0.94194,-0.20950,-0.26241,-0.31769,0.80908,0.49443),
}
local SIZE_SCALE = 1.7 -- owner: troopers must be much bigger than an R15 player
fixed("RifleGrip", "HandR", "Rifle")
do -- rifle goes to the authored hold placement (palm orientation need not match): C0 = (handHeld*handBind)^-1 * (RifleDelta*rifleBind)
	local m = parts.HandR and parts.HandR:FindFirstChild("RifleGrip")
	if m then m.C0 = (handHeld.R * parts.HandR.CFrame):Inverse() * (H.RifleDelta * parts.Rifle.CFrame) end
end
do
	local m = parts.HandR and parts.HandR:FindFirstChild("RifleGrip")
	local fix = GRIPFIX["__ARCH__"]
	if m and fix then m.C0 = fix; m:SetAttribute("GF_HoldFixed", true) end
end
for g, seg in PARENT_OF_GLOW do fixed("GlowJoint_" .. g, seg, g) end

local hum = Instance.new("Humanoid")
hum.RigType = Enum.HumanoidRigType.R15
hum.Parent = rig
rig.PrimaryPart = hrp
rig:SetAttribute("GF_AssetId", ASSET_ID)
rig:SetAttribute("GF_ArtSource", "__ART_SOURCE__")
rig:SetAttribute("GF_HeroBaked", true) -- TroopVisuals.restyle skips baked hero rigs; EnemyService scales them with ScaleTo
rig:ScaleTo(SIZE_SCALE)
rig.Parent = art
loaded:Destroy()

local lines = { string.format("Hero_Asc_Rifleman built: parts=%d tris=%d missing=%s posDevSum=%.3f", #rig:GetChildren(), report.tris, table.concat(report.missing, ","), report.posDev or -1) }
for n, dev in report.sizeDev do if dev > 0.08 then table.insert(lines, string.format("SIZE DEV %s %.3f", n, dev)) end end
table.insert(lines, string.format("SurfaceAppearance on %d body parts; without: %s", report.sa or 0, table.concat(report.noSA, ",")))
table.insert(lines, "meshes found in asset: " .. table.concat(seen, ","))
warn(table.concat(lines, "\n"))
