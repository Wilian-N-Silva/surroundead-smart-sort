-- SurrounDead Smart Sort
-- G01: minimal mod. Loads, registers the sort key and logs key presses.
-- It does not read or change any inventory, item or save data.

local MOD_NAME = "SmartSort"
local MOD_VERSION = "0.0.1-g01"

-- Becomes configurable via config.lua in F05; fixed here for the environment check.
local SORT_KEY_NAME = "F8"

local function log(msg)
    print(string.format("[%s] %s\n", MOD_NAME, msg))
end

log(string.format("loaded (version %s)", MOD_VERSION))

local key = Key[SORT_KEY_NAME]
if key == nil then
    log(string.format("ERROR: key '%s' does not exist in the UE4SS Key table; no keybind registered", SORT_KEY_NAME))
    return
end

if IsKeyBindRegistered(key) then
    log(string.format("WARNING: key '%s' already has a keybind registered by another mod", SORT_KEY_NAME))
end

local pressCount = 0

RegisterKeyBind(key, function()
    pressCount = pressCount + 1
    log(string.format("key %s pressed (#%d); G01 build: no action taken", SORT_KEY_NAME, pressCount))
end)

log(string.format("keybind registered: %s", SORT_KEY_NAME))
