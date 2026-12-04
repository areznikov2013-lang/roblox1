-- Session scores and race outcomes belong to the server.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local track = workspace:WaitForChild("PrismRun")
local start = track:WaitForChild("Start")
local rules = require(ReplicatedStorage:WaitForChild("Course"))
local random = Random.new()
local runners = {}

local function clearRun(player, char, message)
    runners[player] = {character = char, racing = false, finishAt = nil}
    player:SetAttribute("CrystalAt", 0)
    player:SetAttribute("RunMessage", message)
end

local function restart(player, char, message)
    clearRun(player, char, message)
    local root = char:FindFirstChild("HumanoidRootPart")
    if root then
        char:PivotTo(start.CFrame + Vector3.new(0, 3.5, 0))
        root.AssemblyLinearVelocity = Vector3.zero
        root.AssemblyAngularVelocity = Vector3.zero
    end
end

local function register(player)
    if runners[player] then return end
    local stats = Instance.new("Folder")
    stats.Name = "leaderstats"
    for _, name in ipairs({"Финиши", "Кристаллы"}) do
        local count = Instance.new("IntValue")
        count.Name = name
        count.Parent = stats
    end
    stats.Parent = player
    player.RespawnLocation = start
    local function onSpawn(char)
        clearRun(player, char, "Беги через портал")
        local human = char:WaitForChild("Humanoid", 10)
        if human and char == player.Character then human.WalkSpeed = rules.Speed end
    end
    player.CharacterAdded:Connect(onSpawn)
    if player.Character then
        task.spawn(onSpawn, player.Character)
    else
        clearRun(player, nil, "Беги через портал")
    end
end
Players.PlayerAdded:Connect(register)
Players.PlayerRemoving:Connect(function(player) runners[player] = nil end)
for _, player in ipairs(Players:GetPlayers()) do register(player) end

local function advance(player, run, now)
    local char = run.character
    if not char or player.Character ~= char then return end
    local root = char:FindFirstChild("HumanoidRootPart")
    local human = char:FindFirstChildOfClass("Humanoid")
    if not root or not human or human.Health <= 0 then return end
    if run.finishAt then
        if now >= run.finishAt then restart(player, char, "Новый забег") end
        return
    end
    local pos = root.Position
    if pos.Y < rules.FloorY - 8 then
        restart(player, char, "Ты сорвался. Попробуй ещё раз!")
        return
    end
    local s = -pos.Z
    if math.abs(pos.X) > rules.Width / 2 + 1 or pos.Y < rules.FloorY then return end
    if s >= rules.StartLine and not run.racing then
        run.racing = true
        player:SetAttribute("RunMessage", "Доберись до зелёного маяка")
        if random:NextInteger(1, rules.RareOdds) == 1 then
            local site = random:NextInteger(1, #rules.Crystals)
            player:SetAttribute("CrystalAt", site)
            player:SetAttribute("RunMessage", "На трассе появился редкий кристалл!")
        end
    end
    if not run.racing then return end
    for _, stripe in ipairs(rules.Lava) do
        if s >= stripe.s - stripe.depth / 2 and s <= stripe.s + stripe.depth / 2
            and math.abs(pos.X - stripe.x) < stripe.width / 2
            and pos.Y <= rules.FloorY + human.HipHeight + root.Size.Y / 2 + 0.6
            and human.FloorMaterial ~= Enum.Material.Air then
            restart(player, char, "Лава! Обойди полосу или перепрыгни")
            return
        end
    end
    local site = rules.Crystals[player:GetAttribute("CrystalAt")]
    if site and (pos - site).Magnitude <= 5 then
        player:SetAttribute("CrystalAt", 0)
        player.leaderstats["Кристаллы"].Value = player.leaderstats["Кристаллы"].Value + 1
        player:SetAttribute("RunMessage", "Редкий кристалл найден!")
    end
    if s >= rules.Finish and pos.Y < rules.FloorY + 13 then
        run.finishAt = now + 3
        player.leaderstats["Финиши"].Value = player.leaderstats["Финиши"].Value + 1
        player:SetAttribute("CrystalAt", 0)
        player:SetAttribute("RunMessage", "Финиш! Через 3 секунды — новый забег")
    end
end

local elapsed = 0
RunService.Heartbeat:Connect(function(dt)
    elapsed = elapsed + dt
    if elapsed < 0.08 then return end
    elapsed = 0
    local now = os.clock()
    for player, run in pairs(runners) do advance(player, run, now) end
end)
