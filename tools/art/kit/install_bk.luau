-- Phase 15: BASEKIT trim-atlas installer. Run in a Studio EDIT datamodel (execute_luau) while holding the Studio claim.
-- Installs ServerStorage.GF.Art.Kit_BK_<piece> (Model: body MeshPart "Mesh" = PrimaryPart, optional Neon "Glow").
-- Textures: SurfaceAppearance must use STANDALONE Image assets (GLB-embedded image ids render flat in SA).
-- Idempotent per piece unless FORCE = true (then the existing Kit_BK_<piece> is replaced).
local FORCE = true -- v2 (103 pieces) replaces the v1 pieces
local IS = game:GetService("InsertService")
local SS = game:GetService("ServerStorage")
local gf = SS:FindFirstChild("GF") or Instance.new("Folder", SS)
gf.Name = "GF"
local art = gf:FindFirstChild("Art") or Instance.new("Folder", gf)
art.Name = "Art"

local TEX = { Color = 70699179471119, Normal = 77699624816558, Rough = 122940078634629, Metal = 92499342026501 }
local ACCENT = Color3.fromRGB(255, 105, 10) -- deep amber (Neon blows lighter colours out to lemon yellow); cyan = 51,217,255

local IDS = {
	AC_Unit = 89601784536509, Ammo_Stack = 127410496052693, Antenna = 134793872745435, Antenna_Short = 87328695159755,
	Barrel = 134750119028889, Barrels_Group = 94892049836184, Barricade = 107123252441770, Blast_Door = 134441083698185,
	Blast_Door_Damaged = 117274521844021, Blast_Door_Open = 99704972721021, Boom_Gate = 80857671198209, Bunker_Module = 85421966878281,
	Burnt_Crate = 113267397512540, Cable_Tray = 86394242543906, Catwalk = 130825373322295, Catwalk_Corner = 124367311298526,
	Catwalk_Support = 123271924301231, Comms_Box = 117547136906783, Container = 102048106362770, Container_Damaged = 130282991584849,
	Container_Open = 137672006420046, Corner_Column = 121459597105543, Corner_Column_Broken = 75184530493204, Corner_Column_Scorched = 89893341716816,
	Crate_Single = 114972315006856, Crates = 133545540971198, Debris_Pipes = 114779300571858, Debris_Wall = 102559612937189,
	Door_Frame = 136472215968168, Door_Frame_Broken = 130011079523262, Fence = 106131841468405, Fence_Gate = 133294288950454,
	Fence_Post = 105382154665160, Floor_Grate = 139873987667712, Floor_Hatch = 132582968921128, Floor_Panel = 119442768578414,
	Floor_Panel_Damaged = 104084422216378, Fuel_Tank = 115302689652820, Gatehouse = 92996169906737, Generator = 123290743977753,
	Howitzer = 84528219821231, Jersey_Barrier = 139902597959302, Ladder = 86240943743249, Light_Mast = 92143906545319,
	Light_Mast_Short = 123244287393827, Mortar_Pit = 73552810349211, Pipe_Elbow = 91537357510420, Pipe_Straight = 134370971905057,
	Pipe_Support = 86802947065016, Pipe_Tee = 81481162264429, Platform_Small = 113055734667713, Radar = 78362812998997,
	Railing = 116523422638914, Railing_Broken = 84920718987906, Ramp = 140382711102114, Ramp_Rail = 129841807812261,
	Roof_Gable = 132297567299229, Roof_Gable_Damaged = 119921084437166, Roof_Slab = 76077288616601, Roof_Slab_Cracked = 116083180387103,
	Roof_Slab_Hole = 127085408648508, Rubble_Large = 81525952584664, Rubble_Small = 95267898406103, Sandbag_Corner = 85397363654796,
	Sandbags_Line = 112839984009388, Searchlight = 105312914429422, Shield_Emitter = 76025308775891, Sign_Post = 105893585548192,
	Stairs = 89231791138261, Stairs_Damaged = 87255089890016, Stairs_Landing = 107171024995957, Stairs_Long = 83174959786532,
	Tank_Trap = 108782824071282, Transformer = 125715685904573, Turret = 91985347808917, Turret_Mount = 135069815754063,
	Vent_Box = 105721507891909, Wall_Buttress = 103914201637868, Wall_Corner_Inner = 77444671552344, Wall_Corner_Outer = 100823295958823,
	Wall_Door_Small = 103760355344055, Wall_End_Cap = 112468458121688, Wall_Gate_Arch = 79925371459455, Wall_Half = 87559331909278,
	Wall_Half_Breach = 123278440491883, Wall_Low = 79795751676367, Wall_Low_Breach = 124455532012635, Wall_Pilaster = 136914223541883,
	Wall_Pipes = 131845962617863, Wall_Sign = 118218499478240, Wall_Solid = 87240037983332, Wall_Solid_Breach = 117871117595567,
	Wall_Solid_Cracked = 108675939620836, Wall_Solid_Scorched = 76745132023557, Wall_Vent = 102175948373193, Wall_Vent_Big = 87766670165781,
	Wall_Vent_Breach = 88151316543864, Wall_Window = 116181720001231, Wall_Window_Broken = 94450160282293, Wall_Window_Slit = 99546319111574,
	Wall_Window_Wide = 126135718955694, Watch_Platform = 97502968409184, Water_Tank = 109914195159076,
}

local installed, failed = 0, {}
for piece, id in IDS do
	local name = "Kit_BK_" .. piece
	local old = art:FindFirstChild(name)
	if old then
		if not FORCE then continue end
		old:Destroy()
	end
	local ok, loaded = pcall(function() return IS:LoadAsset(id) end)
	if not ok then table.insert(failed, name .. ": " .. tostring(loaded)); continue end
	local body, glow
	for _, d in loaded:GetDescendants() do
		if d:IsA("MeshPart") then
			if d.Name:find("^Glow") then glow = d else body = body or d end
		end
	end
	if not body then table.insert(failed, name .. ": no body MeshPart"); loaded:Destroy(); continue end
	local model = Instance.new("Model")
	model.Name = name
	for _, p in { body, glow } do
		p.Anchored = true
		for _, c in p:GetChildren() do
			if c:IsA("SurfaceAppearance") then c:Destroy() end
		end
	end
	body.Name = "Mesh"
	local sa = Instance.new("SurfaceAppearance")
	sa.ColorMap = "rbxassetid://" .. TEX.Color
	sa.NormalMap = "rbxassetid://" .. TEX.Normal
	sa.RoughnessMap = "rbxassetid://" .. TEX.Rough
	sa.MetalnessMap = "rbxassetid://" .. TEX.Metal
	sa.Parent = body
	body.Parent = model
	if glow then
		glow.Name = "Glow"
		glow.Material = Enum.Material.Neon
		glow.Color = ACCENT
		glow.CastShadow = false
		glow.CanCollide = false
		glow.Parent = model
	end
	model.PrimaryPart = body
	-- pivot: bottom-centre of the whole model's bbox (Roblox recentres each mesh on its own bbox centre)
	-- NOTE: WorldPivot is ignored once PrimaryPart is set, so the pivot must live in body.PivotOffset.
	local cf, size = model:GetBoundingBox()
	body.PivotOffset = body.CFrame:ToObjectSpace(cf * CFrame.new(0, -size.Y / 2, 0))
	body.RenderFidelity = Enum.RenderFidelity.Automatic
	model:SetAttribute("GF_AssetId", id)
	model:SetAttribute("GF_ArtSource", "Blender bk_bake.py trim-atlas")
	model.Parent = art
	loaded:Destroy()
	installed += 1
end
print(("install_bk: installed=%d failed=%d"):format(installed, #failed))
for _, f in failed do warn(f) end
