--!strict
-- Shared bounded sensor/memory model for boss actors. Bosses may be more capable
-- than infantry, but they still need an observable target or a stale predicted
-- memory rather than omniscient access to HumanoidRootPart positions.
local BossPerception = {}

export type Options = {
	range: number?,
	memoryDuration: number?,
	scanInterval: number?,
	predictionTime: number?,
	eyeHeight: number?,
	ignore: Instance?,
}

function BossPerception.newState()
	return {
		nextScan = 0,
		visiblePlayer = nil,
		memory = nil,
	}
end

local function visible(root: BasePart, entry: any, ignore: Instance?, eyeHeight: number): boolean
	local eye = root.Position + Vector3.new(0, eyeHeight, 0)
	local targetPos = entry.root.Position + Vector3.new(0, 1.2, 0)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { ignore, entry.root.Parent }
	params.IgnoreWater = true
	return workspace:Raycast(eye, targetPos - eye, params) == nil
end

function BossPerception.update(state: any, root: BasePart, entries: { any }, options: Options?)
	local opts = options or {}
	local range = opts.range or 170
	local memoryDuration = opts.memoryDuration or 7
	local scanInterval = opts.scanInterval or 0.25
	local predictionTime = opts.predictionTime or 1.5
	local eyeHeight = opts.eyeHeight or 6
	local now = os.clock()

	if now >= (state.nextScan or 0) then
		state.nextScan = now + scanInterval
		state.visiblePlayer = nil
		local best, bestDist = nil, math.huge
		for _, entry in ipairs(entries) do
			if entry.root and entry.root.Parent then
				local dist = (entry.root.Position - root.Position).Magnitude
				if dist <= range and dist < bestDist and visible(root, entry, opts.ignore, eyeHeight) then
					best = entry
					bestDist = dist
				end
			end
		end
		if best then
			local velocity = best.root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
			if velocity.Magnitude > 24 then
				velocity = velocity.Unit * 24
			end
			state.visiblePlayer = best.player
			state.memory = {
				player = best.player,
				position = best.root.Position,
				velocity = velocity,
				at = now,
			}
		end
	end

	if state.visiblePlayer then
		for _, entry in ipairs(entries) do
			if entry.player == state.visiblePlayer and entry.root and entry.root.Parent then
				local pos = entry.root.Position
				return {
					entry = entry,
					position = pos,
					distance = (pos - root.Position).Magnitude,
					visible = true,
					staleAge = 0,
				}
			end
		end
		state.visiblePlayer = nil
	end

	local memory = state.memory
	if not memory or now - memory.at > memoryDuration then
		state.memory = nil
		return nil
	end
	for _, entry in ipairs(entries) do
		if entry.player == memory.player and entry.root and entry.root.Parent then
			local age = now - memory.at
			local pos = memory.position + memory.velocity * math.min(age, predictionTime)
			return {
				entry = entry,
				position = pos,
				distance = (pos - root.Position).Magnitude,
				visible = false,
				staleAge = age,
			}
		end
	end
	state.memory = nil
	return nil
end

return BossPerception
