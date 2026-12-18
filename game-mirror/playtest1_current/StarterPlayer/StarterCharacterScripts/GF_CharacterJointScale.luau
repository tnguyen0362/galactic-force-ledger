--!strict
-- GF_CharacterJointScale: spawn-time scale reconciliation, split out of the server GF_CharacterAnimator
-- when posing moved to the client (GF_CharacterAnimatorClient). It must stay on the server so the
-- scaled joints, attachments and hip height replicate to every client.
-- The engine applies the Humanoid body scale (1.204) to part SIZES but leaves Motor6D offsets,
-- attachments and HipHeight at their authored values, so the neck/shoulder joints stayed 1.204x too
-- close together while the torso/pauldron/head meshes grew: the head sank into the chest and the arms
-- sat inside/behind the body. Scale every joint/attachment translation and the hip height by the same
-- factor, once. GF_JointScaleApplied tells the client animator the joints are final.

local character = script.Parent :: Model
local humanoid = character:WaitForChild("Humanoid") :: Humanoid

local ut = character:WaitForChild("UpperTorso", 5) :: BasePart?
local k = 1
if ut then
	local t0 = os.clock()
	repeat
		local osz = ut:FindFirstChild("OriginalSize")
		if osz and osz:IsA("Vector3Value") and osz.Value.Y > 0 then
			k = ut.Size.Y / osz.Value.Y
		end
		if math.abs(k - 1) > 0.01 then break end
		task.wait()
	until os.clock() - t0 > 1.5
	if math.abs(k - 1) <= 0.01 then k = 1 end
end
if k ~= 1 and not character:GetAttribute("GF_JointScaleApplied") then
	for _, d in character:GetDescendants() do
		if d:IsA("Motor6D") then
			local c0, c1 = d.C0, d.C1
			d.C0 = (c0 - c0.Position) + c0.Position * k
			d.C1 = (c1 - c1.Position) + c1.Position * k
		elseif d:IsA("Attachment") and d.Parent and d.Parent:IsA("BasePart") and d.Parent.Parent == character then
			d.Position = d.Position * k
		end
	end
	humanoid.HipHeight = humanoid.HipHeight * k
	character:SetAttribute("GF_JointScaleApplied", k)
else
	character:SetAttribute("GF_JointScaleApplied", 1)
end
