-- SPDX-License-Identifier: CC0-1.0
local root = arg[1]
package.path = root .. "/hypr/?.lua;" .. package.path

local settings, keys, callbacks, events, environment = {}, {}, {}, {}, {}
local submap = ""
local monitor, rules, workspaces = nil, {}, {}
local function dispatchers(prefix)
    return setmetatable({}, {
        __index = function(_, key) return dispatchers(prefix .. key .. ".") end,
        __call = function(_, args) return {action = prefix:sub(1, -2), args = args} end,
    })
end
local command
hl = setmetatable({
    monitor = function(options) monitor = options end,
    window_rule = function(options) rules[options.name] = options end,
    workspace_rule = function(options) workspaces[options.workspace] = options end,
    config = function(options)
        for name, group in pairs(options) do settings[name] = group end
    end,
    env = function(name, value) environment[name] = value end,
    bind = function(key, handler, flags)
        local name = submap .. key
        assert(not keys[name], "duplicate binding: " .. name)
        keys[name] = {handler = handler, flags = flags or {}}
    end,
    define_submap = function(name, fn) submap = name fn() submap = "" end,
    on = function(event, callback) events[event] = callback end,
    is_key_down = function(key) return key == "j" or key == 133 end,
    exec_cmd = function(line) command = line end,
    dispatch = function(result) callbacks[#callbacks + 1] = result end,
    get_active_workspace = function() return {id = 29} end,
    dsp = dispatchers(""),
}, {__index = function() return function() end end})
dofile(root .. "/hypr/hyprland.lua")

assert(settings.animations.enabled == false)
assert(settings.decoration.blur.enabled == false)
assert(settings.decoration.shadow.enabled == false)
assert(settings.decoration.rounding == 0)
assert(settings.general.gaps_in == 2)
assert(settings.general.gaps_out == 0)
assert(workspaces["special:special"].gaps_out == 15)
assert(settings.general.border_size == 1)
assert(settings.general.col.active_border == "rgba(888888ff)")
assert(settings.general.col.inactive_border == "rgba(303030ff)")
assert(monitor.output == "" and monitor.mode == "preferred" and monitor.position == "auto")
assert(settings.misc.background_color == "rgba(131313ff)")
assert(settings.decoration.active_opacity == 1 and settings.decoration.inactive_opacity == 1)
assert(settings.decoration.fullscreen_opacity == 1 and settings.decoration.dim_special == 0)
assert(settings.decoration.dim_inactive == false and settings.misc.session_lock_xray == false)
assert(rules["graphite-pinned"].border_color == "rgba(aaaaaaff) rgba(777777ff)")
assert(rules["graphite-terminal-surface"].force_rgbx)
assert(rules["graphite-terminal-surface"].match.initial_class:find("graphite%-dropterm"))
assert(rules["graphite-network-dialog"].float and rules["graphite-network-dialog"].center)
for name, rule in pairs(rules) do
    assert(not rule.opacity, "unexpected compositor opacity in " .. name)
end
assert(environment.GRAPHITE_DESKTOP == root .. "/graphite/bin/desktop")
assert(environment.XCURSOR_THEME == "Bibata-Modern-Classic" and environment.XCURSOR_SIZE == "20")
assert(type(keys["SUPER + J"].handler) == "function")
assert(type(keys["SUPER + SHIFT + J"].handler) == "function")
assert(keys["SUPER + A"].handler.args:match("desktop' launcher$"))
assert(keys["Print"].flags.locked)
assert(keys["CTRL + Print"].flags.non_consuming)
assert(keys["XF86AudioRaiseVolume"].flags.repeating)
assert(keys["virtual-machineSUPER + ALT + F1"].flags.submap_universal)
keys["SUPER + 0"].handler()
keys["SUPER + ALT + 7"].handler()
assert(callbacks[1].args.workspace == 30)
assert(callbacks[2].args.workspace == 27 and callbacks[2].args.follow == false)
local total = 0
for _ in pairs(keys) do total = total + 1 end
assert(total == 175, "expected 175 bindings, found " .. total)
events["hyprland.start"]()
assert(command:match("desktop' start$"))
local keyboard = events["input.keyboard.key"]
local revision = 0
local function bar_request(visibility)
    local sequence, state = command:match("desktop' bar%-request (%d+) (%a+)$")
    assert(state == visibility and tonumber(sequence) > revision, tostring(command))
    revision = tonumber(sequence)
end
keyboard(133, 0, 1)
keyboard(134, 0, 1)
keys["SUPER + J"].handler()
bar_request("show")
keyboard(134, 0, 1)
keyboard(133, 0, 0)
assert(tonumber(command:match("(%d+) show$")) == revision)
keyboard(134, 0, 0)
bar_request("hide")
keys["SUPER + J"].handler()
bar_request("show")
keyboard(44, 0, 0)
bar_request("hide")
keys["SUPER + SHIFT + J"].handler()
bar_request("show")
keys["SUPER + J"].handler()
bar_request("show")
keyboard(44, 0, 0)
bar_request("show")
events["config.reloaded"]()
bar_request("hide")
print("Graphite appearance and " .. total .. " bindings verified.")
