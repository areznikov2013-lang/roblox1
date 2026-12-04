local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local player = Players.LocalPlayer
local map = workspace:WaitForChild("PrismRun")
local course = require(ReplicatedStorage:WaitForChild("Course"))
local gardens = course.readGardens(map)
local template = ReplicatedStorage:WaitForChild("Rare prism")

local gui = Instance.new("ScreenGui")
gui.Name = "GardenGuide"
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")
local card = Instance.new("Frame")
card.Position = UDim2.fromOffset(12, 12)
card.Size = UDim2.new(.86, 0, 0, 55)
card.BackgroundColor3 = Color3.fromRGB(38, 52, 50)
card.BackgroundTransparency = .16
card.BorderSizePixel = 0
card.Parent = gui
local limit = Instance.new("UISizeConstraint")
limit.MaxSize = Vector2.new(368,55)
limit.Parent = card
local corners = Instance.new("UICorner")
corners.CornerRadius = UDim.new(0,9)
corners.Parent = card
local function label(y, size, font)
    local l = Instance.new("TextLabel")
    l.Position = UDim2.fromOffset(12,y)
    l.Size = UDim2.new(1,-24,0,size+5)
    l.BackgroundTransparency = 1
    l.TextXAlignment = Enum.TextXAlignment.Left
    l.TextSize = size
    l.Font = font
    l.Text = ""
    l.TextColor3 = Color3.fromRGB(244,239,222)
    l.Parent = card
    return l
end
local title = label(4,17,Enum.Font.GothamBold)
local message = label(27,13,Enum.Font.Gotham)
local function refreshText()
    message.Text = player:GetAttribute("GardenMessage") or "Выбери любой сад за аркой"
end
player:GetAttributeChangedSignal("GardenMessage"):Connect(refreshText)
refreshText()

local gem, site
local function refreshGem()
    if gem then gem:Destroy() end
    gem, site = nil, nil
    local garden = gardens[player:GetAttribute("CrystalAt") or 0]
    if garden and garden.site then
        site = garden.site
        gem = template:Clone()
        gem:PivotTo(CFrame.new(site))
        gem.Parent = workspace
    end
end
player:GetAttributeChangedSignal("CrystalAt"):Connect(refreshGem)
refreshGem()

-- Ambient particles are local; distant courtyards keep just their baked water.
local profiles = {
    Atrium = {color = Color3.fromRGB(201,192,241), speed = 2.4, rise = .5, size = .30},
    Orchard = {color = Color3.fromRGB(255,215,132), speed = 1.6, rise = 1.5, size = .23},
    Grotto = {color = Color3.fromRGB(157,236,245), speed = 3.2, rise = -2, size = .44},
    Forge = {color = Color3.fromRGB(255,182,117), speed = 2.1, rise = 2.8, size = .51},
    Glacier = {color = Color3.fromRGB(226,224,255), speed = 2.6, rise = -.8, size = .25},
    Lotus = {color = Color3.fromRGB(220,245,168), speed = 1.3, rise = 2, size = .32},
}
local fountains = {}
for _, garden in ipairs(map.Courtyards:GetChildren()) do
    for _, model in ipairs(garden:GetChildren()) do
        if model.Name == "Wall fountain" then
            local water = {}
            local mist, center
            for _, node in ipairs(model:GetDescendants()) do
                if node:IsA("Beam") and node.Name == "Water" then
                    table.insert(water, node)
                elseif node.Name == "MistStyle" then
                    local style = profiles[node.Value]
                    local surface = node.Parent
                    center = surface.WorldPosition
                    mist = Instance.new("ParticleEmitter")
                    mist.Name = "Basin spray"
                    mist.Texture = "rbxasset://textures/particles/sparkles_main.dds"
                    mist.Orientation = Enum.ParticleOrientation.FacingCamera
                    mist.EmissionDirection = Enum.NormalId.Top
                    mist.Speed = NumberRange.new(style.speed*.5, style.speed)
                    mist.Acceleration = Vector3.new(0,style.rise,0)
                    mist.SpreadAngle = Vector2.new(42,42)
                    mist.Lifetime = NumberRange.new(.58,1.3)
                    mist.Size = NumberSequence.new(style.size,0)
                    mist.Color = ColorSequence.new(style.color)
                    mist.LightEmission = .57
                    mist.Rate = 10
                    mist.Enabled = false
                    -- The surface tangent points downward; use an upright
                    -- attachment on its anchor for spray to travel up.
                    local upright = Instance.new("Attachment")
                    upright.Parent = surface.Parent
                    mist.Parent = upright
                end
            end
            if center and #water > 0 then
                local colors = water[1].Color.Keypoints
                table.insert(fountains, {center=center, mist=mist, water=water,
                    a=colors[1].Value, b=colors[2].Value, c=colors[3].Value})
            end
        end
    end
end

local elapsed = 0
RunService.Heartbeat:Connect(function(dt)
    elapsed = elapsed + dt
    if elapsed < .12 then return end
    elapsed = 0
    local time = os.clock()
    if gem then
        gem:PivotTo(CFrame.new(site + Vector3.new(0,.35*math.sin(1.7*time),0))
            * CFrame.Angles(0,time*.63,0))
    end
    local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
    if not root then return end
    local index = course.locate(gardens,root.Position)
    title.Text = index and gardens[index].title or "Садовый мост"
    title.TextColor3 = index and gardens[index].accent or Color3.fromRGB(232,216,185)
    for _, f in ipairs(fountains) do
        local near = (root.Position-f.center).Magnitude < 52
        f.mist.Enabled = near
        if near then
            local phase = time*1.35 + f.center.X*.093 + f.center.Z*.057
            local wave = .5+.5*math.sin(phase)
            local flowing = ColorSequence.new({
                ColorSequenceKeypoint.new(0, f.a:Lerp(f.b,.34*wave)),
                ColorSequenceKeypoint.new(.33+.32*wave, f.b:Lerp(f.c,.35*wave)),
                ColorSequenceKeypoint.new(1, f.c:Lerp(f.a,.27*(1-wave))),
            })
            for _, ribbon in ipairs(f.water) do ribbon.Color = flowing end
        end
    end
end)
