--!strict
-- ClientFrameProbe: render-cost truth primitive (render-cost workstream, docs/render-cost).
-- Roblox exposes no draw-call counter to Luau — frame dt percentiles are the closest honest
-- measurement of what the scene costs this client. Samples RenderStepped continuously and
-- publishes rolling stats as workspace attributes (client-local: readable by Client-DM probes,
-- never replicated, zero server cost).
--
-- Per-view census protocol: set workspace.GFProbeView to a view name ("LZ", "OBJ", "JungleCorridor"...)
-- and the probe resets its window, then after one full window publishes GFProbe_<view>_* stats
-- plus a one-shot scene census around the camera (instances/lights/meshes within 512/1024 studs).
-- Clear the attribute to return to untagged rolling stats.
--
-- Budget regression: if GFProbeBudget attrs are set (e.g. GFProbeBudget_P95ms), exceeding them
-- prints a loud console line once per window — same fail-loud culture as the boot config check.

local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local UserInputService = game:GetService("UserInputService")

local WINDOW = 240 -- samples per window (~4s at 60fps, longer on slow devices)
local SPIKE_MS = 25 -- frame longer than this counts as a spike (below 40fps)
local HITCH_MS = 50 -- severe hitch threshold

-- Studio throttles unfocused windows to ~15fps, which would poison every reading.
-- Validated live 2026-11-29: unfocused Studio read a flat 66.66ms/15fps on a scene that
-- had no business being that slow. Focus state publishes beside every number so consumers
-- can tell a real frame cost from a backgrounded window.
local windowFocused = true
UserInputService.WindowFocused:Connect(function()
	windowFocused = true
end)
UserInputService.WindowFocusReleased:Connect(function()
	windowFocused = false
end)

local ring = table.create(WINDOW, 0)
local idx = 0
local count = 0

RunService.RenderStepped:Connect(function(dt)
	idx = idx % WINDOW + 1
	ring[idx] = dt * 1000
	if count < WINDOW then
		count += 1
	end
end)

local function summarize(): (number, number, number, number, number)
	local n = math.max(count, 1)
	local sorted = table.create(n)
	local sum = 0
	local spikes = 0
	local hitches = 0
	for i = 1, n do
		local v = ring[i]
		sorted[i] = v
		sum += v
		if v >= SPIKE_MS then
			spikes += 1
		end
		if v >= HITCH_MS then
			hitches += 1
		end
	end
	table.sort(sorted)
	local mean = sum / n
	local p95 = sorted[math.max(1, math.floor(n * 0.95))]
	return mean, p95, spikes / n, hitches / n, n
end

local function censusAroundCamera(): string
	local cam = Workspace.CurrentCamera
	if not cam then
		return "no-camera"
	end
	local pos = cam.CFrame.Position
	local in512, in1024, lights512, meshParts, unions = 0, 0, 0, 0, 0
	for _, d in ipairs(Workspace:GetDescendants()) do
		if d:IsA("BasePart") then
			local dist = (d.Position - pos).Magnitude
			if dist <= 512 then
				in512 += 1
			end
			if dist <= 1024 then
				in1024 += 1
			end
			if d:IsA("MeshPart") and dist <= 1024 then
				meshParts += 1
			end
			if d:IsA("UnionOperation") and dist <= 1024 then
				unions += 1
			end
			if dist <= 512 then
				for _, ch in ipairs(d:GetChildren()) do
					if ch:IsA("Light") then
						lights512 += 1
					end
				end
			end
		end
	end
	return string.format("in512=%d in1024=%d mesh1024=%d union1024=%d lights512=%d", in512, in1024, meshParts, unions, lights512)
end

local lastPublish = 0
local taggedView: string? = nil
local warnedBudget = false

task.spawn(function()
	while true do
		task.wait(2)
		local now = os.clock()
		if now - lastPublish < 4.5 then
			continue
		end
		lastPublish = now
		local mean, p95, spikeRate, hitchRate, n = summarize()

		-- view tagging: a set attribute starts a fresh window for that view
		local view = Workspace:GetAttribute("GFProbeView")
		if type(view) == "string" and view ~= "" then
			if taggedView ~= view then
				taggedView = view
				count = 0 -- reset window: first publish for a tag reflects only that view
				warnedBudget = false
				continue
			end
		else
			taggedView = nil
		end

		local prefix = taggedView and ("GFProbe_" .. taggedView .. "_") or "GF_Frame"
		Workspace:SetAttribute(prefix .. "MeanMs", math.floor(mean * 100) / 100)
		Workspace:SetAttribute(prefix .. "P95Ms", math.floor(p95 * 100) / 100)
		Workspace:SetAttribute(prefix .. "FPS", math.floor(1000 / math.max(mean, 0.01)))
		Workspace:SetAttribute(prefix .. "SpikePct", math.floor(spikeRate * 1000) / 10)
		Workspace:SetAttribute(prefix .. "HitchPct", math.floor(hitchRate * 1000) / 10)
		Workspace:SetAttribute(prefix .. "Samples", n)
		Workspace:SetAttribute(prefix .. "Focused", windowFocused)
		if taggedView then
			Workspace:SetAttribute(prefix .. "Census", censusAroundCamera())
		end

		-- budget regression: fail loud once per window, never silently
		local budget = Workspace:GetAttribute("GFProbeBudget_P95ms")
		if type(budget) == "number" and p95 > budget and not warnedBudget then
			warnedBudget = true
			print(string.format("[GFProbe] BUDGET EXCEEDED view=%s p95=%.1fms budget=%.1fms mean=%.1fms",
				tostring(taggedView), p95, budget, mean))
		end
	end
end)

print("[GFProbe] client frame probe running")
