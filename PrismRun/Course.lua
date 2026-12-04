local Course = {RareOdds = 100, GardenRadius = 27.8, GardenCount = 5}

-- Keep coordinates in the actual Studio models so moving a courtyard also
-- moves its discovery area, UI title and rare crystal location.
function Course.readGardens(map)
    local result = {}
    local rooms = map:WaitForChild("Courtyards")
    for _, name in ipairs({"Atrium", "Orchard", "Grotto", "Forge", "Glacier", "Lotus"}) do
        local model = rooms:WaitForChild(name)
        table.insert(result, {
            name = name,
            center = model:WaitForChild("Center").Position,
            title = model:WaitForChild("Title").Value,
            accent = model:WaitForChild("Accent").Value,
            site = name ~= "Atrium" and model:WaitForChild("GemSite").Position or nil,
        })
    end
    return result
end

function Course.locate(gardens, p)
    for index, garden in ipairs(gardens) do
        local dx = p.X - garden.center.X
        local dz = p.Z - garden.center.Z
        if dx*dx + dz*dz <= Course.GardenRadius^2 then
            return index
        end
    end
    return nil -- On a bridge.
end

return Course
