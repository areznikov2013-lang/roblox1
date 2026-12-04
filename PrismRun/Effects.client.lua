local player = game:GetService("Players").LocalPlayer
local rules = require(game:GetService("ReplicatedStorage"):WaitForChild("Course"))
local RunService = game:GetService("RunService")
local world = workspace:WaitForChild("PrismRun")
local cyan = Color3.fromRGB(102, 241, 238)

local gui = Instance.new("ScreenGui")
gui.Name = "RunHUD"
gui.ResetOnSpawn = false
gui.DisplayOrder = 2
gui.Parent = player:WaitForChild("PlayerGui")
local panel = Instance.new("Frame")
panel.AnchorPoint = Vector2.new(0.5, 0)
panel.Position = UDim2.new(0.5, 0, 0, 8)
panel.Size = UDim2.new(0.84, 0, 0, 56)
panel.BackgroundColor3 = Color3.fromRGB(18, 30, 50)
panel.BackgroundTransparency = 0.12
panel.BorderSizePixel = 0
panel.Parent = gui
local limit = Instance.new("UISizeConstraint")
limit.MaxSize = Vector2.new(360, 56)
limit.Parent = panel
local corner = Instance.new("UICorner")
corner.CornerRadius = UDim.new(0, 10)
corner.Parent = panel
local function label(y, size, color, font)
    local l = Instance.new("TextLabel")
    l.BackgroundTransparency = 1
    l.Position = UDim2.fromOffset(12, y)
    l.Size = UDim2.new(1, -24, 0, size + 5)
    l.TextXAlignment = Enum.TextXAlignment.Left
    l.Font = font
    l.TextSize = size
    l.TextColor3 = color
    l.Text = ""
    l.Parent = panel
    return l
end
local zone = label(4, 17, Color3.fromRGB(247, 252, 255), Enum.Font.GothamBold)
local message = label(27, 13, cyan, Enum.Font.Gotham)
local bar = Instance.new("Frame")
bar.BorderSizePixel = 0
bar.BackgroundColor3 = cyan
bar.AnchorPoint = Vector2.new(0, 1)
bar.Position = UDim2.fromScale(0, 1)
bar.Size = UDim2.fromOffset(0, 2)
bar.Parent = panel
local function updateMessage()
    message.Text = player:GetAttribute("RunMessage") or "Беги через портал"
end
player:GetAttributeChangedSignal("RunMessage"):Connect(updateMessage)
updateMessage()

local gem
local function updateGem()
    if gem then gem:Destroy(); gem = nil end
    local site = rules.Crystals[player:GetAttribute("CrystalAt") or 0]
    if not site then return end
    gem = Instance.new("Part")
    gem.Name = "Rare Prism"
    gem.Size = Vector3.new(2.2, 2.2, 2.2)
    gem.Anchored = true
    gem.CanCollide = false
    gem.CanTouch = false
    gem.CanQuery = false
    gem.Material = Enum.Material.Neon
    gem.Color = Color3.fromRGB(251, 139, 255)
    gem.Position = site
    gem.Parent = workspace
    local sparks = Instance.new("Sparkles")
    sparks.SparkleColor = gem.Color
    sparks.Parent = gem
end
player:GetAttributeChangedSignal("CrystalAt"):Connect(updateGem)
updateGem()

local lamps = {}
-- Each lamp streams independently if Studio streaming is enabled.
local function watch(o)
    if o:IsA("BasePart") and o.Name == "Pulse" then lamps[o] = true end
end
world.DescendantAdded:Connect(watch)
world.DescendantRemoving:Connect(function(o) lamps[o] = nil end)
for _, o in ipairs(world:GetDescendants()) do watch(o) end
local clock, uiTime = 0, 0
RunService.RenderStepped:Connect(function(dt)
    clock = clock + dt
    if gem then
        local site = rules.Crystals[player:GetAttribute("CrystalAt") or 0]
        if site then
            gem.CFrame = CFrame.new(site + Vector3.new(0, math.sin(clock * 2) * 0.55, 0))
                * CFrame.Angles(0, clock * 1.5, math.rad(45)) * CFrame.Angles(math.rad(35), 0, 0)
        end
    end
    uiTime = uiTime + dt
    if uiTime < 0.09 then return end
    uiTime = 0
    for lamp in pairs(lamps) do
        lamp.LocalTransparencyModifier = 0.15 + 0.23 * (1 + math.sin(clock * 2.5 + lamp.Position.Z * 0.085))
    end
    local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
    if not root then return end
    local s = -root.Position.Z
    local area = rules.Zones[1].name
    for _, z in ipairs(rules.Zones) do if s >= z.from then area = z.name end end
    local progress = math.clamp((s - rules.StartLine) / (rules.Finish - rules.StartLine), 0, 1)
    zone.Text = string.format("%s   ·   %d%%", area, math.floor(progress * 100))
    bar.Size = UDim2.new(progress, 0, 0, 2)
end)
