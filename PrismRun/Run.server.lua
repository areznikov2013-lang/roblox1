local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local map = workspace:WaitForChild("PrismRun")
local spawnPoint = map:WaitForChild("Start")
local rules = require(ReplicatedStorage:WaitForChild("Course"))
local gardens = rules.readGardens(map)
local springs = map:WaitForChild("HotSprings"):GetChildren()
local states = {}
local random = Random.new()

local function begin(player, character, message)
    states[player] = {character = character, visited = {}, count = 0}
    player:SetAttribute("CrystalAt", 0)
    player:SetAttribute("GardenMessage", message)
end

local function register(player)
    if states[player] then return end
    local stats = Instance.new("Folder")
    stats.Name = "leaderstats"
    for _, name in ipairs({"Экспедиции", "Кристаллы"}) do
        local count = Instance.new("IntValue")
        count.Name = name
        count.Parent = stats
    end
    stats.Parent = player
    player.RespawnLocation = spawnPoint
    local function onSpawn(character)
        begin(player, character, "Выбери любой сад за аркой")
    end
    player.CharacterAdded:Connect(onSpawn)
    onSpawn(player.Character)
end
Players.PlayerAdded:Connect(register)
Players.PlayerRemoving:Connect(function(player) states[player] = nil end)
for _, player in ipairs(Players:GetPlayers()) do register(player) end

local function sendHome(player, char, root, message)
    char:PivotTo(spawnPoint.CFrame + Vector3.new(0, 3.5, 0))
    root.AssemblyLinearVelocity = Vector3.zero
    root.AssemblyAngularVelocity = Vector3.zero
    begin(player, char, message)
end

local function update(player, state)
    local char = state.character
    if not char or char ~= player.Character then return end
    local root = char:FindFirstChild("HumanoidRootPart")
    local human = char:FindFirstChildOfClass("Humanoid")
    if not root or not human or human.Health <= 0 then return end
    local pos = root.Position
    if pos.Y < -6 then
        sendHome(player, char, root, "Ты снова в центральном дворе")
        return
    end
    local index = rules.locate(gardens, pos)
    if not index then return end
    if gardens[index].name == "Forge" and human.FloorMaterial ~= Enum.Material.Air then
        for _, pool in ipairs(springs) do
            local dx, dz = pos.X - pool.Position.X, pos.Z - pool.Position.Z
            -- A cylinder's local X is its thickness; Y is its diameter.
            if dx*dx + dz*dz < (pool.Size.Y*.5)^2 then
                sendHome(player, char, root, "Горячий источник! Его можно обойти")
                return
            end
        end
    end
    if index == 1 then
        if state.count == rules.GardenCount then
            local score = player.leaderstats["Экспедиции"]
            score.Value = score.Value + 1
            begin(player, char, "Все пять садов открыты. Можно начать новую прогулку")
        end
        return
    end
    if not state.visited[index] then
        if state.count == 0 then
            player:SetAttribute("GardenMessage", "Исследуй пять садов в любом порядке")
            if random:NextInteger(1, rules.RareOdds) == 1 then
                player:SetAttribute("CrystalAt", random:NextInteger(2, #gardens))
                player:SetAttribute("GardenMessage", "В одном из садов появился редкий кристалл")
            end
        end
        state.visited[index] = true
        state.count = state.count + 1
        if state.count == rules.GardenCount then
            player:SetAttribute("GardenMessage", "Вернись в центральный двор с находками")
        end
    end
    local special = player:GetAttribute("CrystalAt")
    if special == index and (pos - gardens[index].site).Magnitude < 4.8 then
        local crystals = player.leaderstats["Кристаллы"]
        crystals.Value = crystals.Value + 1
        player:SetAttribute("CrystalAt", 0)
        player:SetAttribute("GardenMessage", state.count == rules.GardenCount
            and "Кристалл найден! Вернись в центральный двор" or "Редкий кристалл найден!")
    end
end

local elapsed = 0
RunService.Heartbeat:Connect(function(dt)
    elapsed = elapsed + dt
    if elapsed < .12 then return end
    elapsed = 0
    for player, state in pairs(states) do update(player, state) end
end)
