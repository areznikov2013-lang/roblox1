-- Парк для Roblox Studio. Чтобы добавить его в Baseplate, выполните весь файл
-- в Command Bar в режиме редактирования. Детали можно сразу менять и сохранять.
local world = game:GetService("Workspace")
local mapName = "MeadowPark"
if world:FindFirstChild(mapName) then
    print("MeadowPark уже есть в Workspace.")
    return
end

local map = Instance.new("Model")
map.Name = mapName
local start = world:FindFirstChildOfClass("SpawnLocation")
local base = world:FindFirstChild("Baseplate")
local x0, z0 = 0, 0
local ground = 2
if base and base:IsA("BasePart") then
    ground = base.Position.Y + base.Size.Y / 2 + 2
end
if start then
    x0, z0 = start.Position.X, start.Position.Z
    ground = math.max(ground, start.Position.Y + start.Size.Y / 2)
end

local function group(name, parent)
    local model = Instance.new("Model")
    model.Name = name
    model.Parent = parent or map
    return model
end

local grass = Color3.fromRGB(128, 172, 103)
local bark = Color3.fromRGB(124, 86, 62)
local plank = Color3.fromRGB(180, 126, 78)
local sand = Color3.fromRGB(220, 193, 148)
local leaves = {
    Color3.fromRGB(64, 132, 99),
    Color3.fromRGB(88, 153, 99),
    Color3.fromRGB(118, 163, 91),
}
local function part(parent, name, x, y, z, width, height, depth, color, material)
    local p = Instance.new("Part")
    p.Name = name
    p.Anchored = true
    p.Size = Vector3.new(width, height, depth)
    p.Position = Vector3.new(x0 + x, ground + y, z0 + z)
    p.Color = color
    p.Material = material
    p.TopSurface = Enum.SurfaceType.Smooth
    p.BottomSurface = Enum.SurfaceType.Smooth
    p.Parent = parent
    return p
end

local land = group("Meadow")
part(land, "West bank", -17, -1.5, 0, 90, 3, 108, grass, Enum.Material.Grass)
part(land, "East bank", 66, -1.5, 0, 48, 3, 108, grass, Enum.Material.Grass)
part(land, "Stream bed", 35, -1.8, 0, 14, 1.6, 108, sand, Enum.Material.Sand)
local water = part(land, "Shallow stream", 35, -0.85, 0, 14, 0.3, 108,
    Color3.fromRGB(77, 170, 179), Enum.Material.SmoothPlastic)
water.Transparency = 0.18
water.CanCollide = false
water.CastShadow = false

local paths = group("Paths")
local function path(name, x, z, width, depth)
    return part(paths, name, x, 0.06, z, width, 0.12, depth, sand, Enum.Material.Sand)
end
path("Arrival plaza", 0, 0, 18, 18)
path("North walk", 0, -13.5, 7, 9)
path("Walk to bridge", 15.75, -14.5, 24.5, 7)
path("East walk", 55, -14.5, 26, 7)
path("Picnic clearing", 64.5, -4.5, 15, 13)

local bridge = group("Footbridge")
for i = 0, 15 do
    local tint = (i % 3 == 0) and bark or plank
    part(bridge, "Deck board", 27.5 + i, 0.13, -14.5, 0.98, 0.45, 7.6, tint, Enum.Material.WoodPlanks)
end
for _, z in ipairs({-18.2, -10.8}) do
    for _, x in ipairs({27.5, 35, 42.5}) do
        part(bridge, "Post", x, 1.12, z, 0.55, 3.9, 0.55, bark, Enum.Material.Wood)
    end
    part(bridge, "Handrail", 35, 2.85, z, 16, 0.35, 0.48, plank, Enum.Material.Wood)
end

local grove = group("Trees")
local function tree(x, z, scale, shade)
    local treeModel = group("Tree", grove)
    part(treeModel, "Trunk", x, 3 * scale, z, 2 * scale, 6 * scale, 2 * scale, bark, Enum.Material.Wood)
    local function crown(dx, y, dz, w, h, d, color)
        local p = part(treeModel, "Crown", x + dx * scale, y * scale, z + dz * scale,
            w * scale, h * scale, d * scale, color, Enum.Material.Grass)
        p.Shape = Enum.PartType.Ball
        p.CanCollide = false
    end
    crown(0, 8, 0, 9, 9, 8, leaves[shade])
    crown(2, 7, -1, 6, 6, 6, leaves[shade % 3 + 1])
end
for _, t in ipairs({
    {-48, -39, 1.25, 1}, {-30, -43, 0.95, 2}, {-13, -36, 1.2, 3},
    {16, -39, 1, 2}, {-48, -11, 1.05, 2}, {-39, 13, 1.3, 1},
    {-51, 37, 1.15, 3}, {-24, 39, 1, 2}, {12, 35, 1.1, 3},
    {54, -38, 1.15, 1}, {78, -31, 1, 3}, {80, 14, 1.2, 2},
    {59, 33, 1.25, 2}, {77, 39, 0.9, 1},
}) do
    tree(t[1], t[2], t[3], t[4])
end

local benches = group("Benches")
local function bench(x, z)
    local seat = group("Bench", benches)
    for _, offset in ipairs({-2.2, 2.2}) do
        part(seat, "Leg", x + offset, 0.6, z, 0.6, 1.2, 1.8, bark, Enum.Material.Wood)
        part(seat, "Back support", x + offset, 1.7, z + 0.75, 0.4, 2.3, 0.4, bark, Enum.Material.Wood)
    end
    part(seat, "Seat", x, 1.32, z, 6, 0.35, 2, plank, Enum.Material.WoodPlanks)
    part(seat, "Backrest", x, 2.5, z + 0.75, 6, 0.8, 0.35, plank, Enum.Material.WoodPlanks)
end
bench(65, 0)
bench(-13, 6)

-- A standard Baseplate already has a start. In a new place, create one on the plaza.
if not start then
    local spawn = Instance.new("SpawnLocation")
    spawn.Name = "Meadow spawn"
    spawn.Anchored = true
    spawn.Neutral = true
    spawn.Duration = 0
    spawn.Transparency = 1
    spawn.CanCollide = false
    spawn.Size = Vector3.new(6, 0.5, 6)
    spawn.Position = Vector3.new(x0, ground + 0.4, z0)
    spawn.Parent = map
end
map.Parent = world
