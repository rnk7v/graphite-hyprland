-- SPDX-License-Identifier: GPL-3.0-only
-- Adapted from end-4 and contributors, dots-hyprland.
-- Modified for Graphite Hyprland in 2026. See docs/attribution.md.

local function workspace_slot(index)
    local workspace = hl.get_active_workspace()
    local id = workspace and math.max(1, workspace.id) or 1
    return math.floor((id - 1) / 10) * 10 + index
end

local function zoom(step)
    local factor = hl.get_config("cursor:zoom_factor")
    hl.config({ cursor = { zoom_factor = math.max(1.0, math.min(3.0, factor + step)) } })
end

for _, key in ipairs({"Minus", "code:82"}) do
    hl.bind("SUPER + " .. key, function() zoom(-0.3) end,
        { repeating = true, description = "Zoom out" })
end
for _, key in ipairs({"Equal", "code:86"}) do
    hl.bind("SUPER + " .. key, function() zoom(0.3) end,
        { repeating = true, description = "Zoom in" })
end

for _, pair in ipairs({{"Left", "l"}, {"Right", "r"}, {"Up", "u"}, {"Down", "d"}}) do
    local key, direction = pair[1], pair[2]
    hl.bind("SUPER + " .. key, hl.dsp.focus({ direction = direction }), { description = "Focus " .. key })
    hl.bind("SUPER + SHIFT + " .. key, hl.dsp.window.move({ direction = direction }),
        { description = "Move window " .. key })
end
hl.bind("SUPER + BracketLeft", hl.dsp.focus({ direction = "l" }), { description = "Focus left" })
hl.bind("SUPER + BracketRight", hl.dsp.focus({ direction = "r" }), { description = "Focus right" })

hl.bind("SUPER + mouse:272", hl.dsp.window.drag(), { mouse = true, description = "Drag window" })
hl.bind("SUPER + mouse:274", hl.dsp.window.drag(), { mouse = true, description = "Drag window" })
hl.bind("SUPER + mouse:273", hl.dsp.window.resize(), { mouse = true, description = "Resize window" })
hl.bind("SUPER + Q", hl.dsp.window.close(), { description = "Close window" })
hl.bind("SUPER + SHIFT + ALT + Q", hl.dsp.exec_cmd("hyprctl kill"), { description = "Enter click-to-kill mode" })
hl.bind("SUPER + Tab", hl.dsp.window.cycle_next(), { description = "Cycle windows" })
hl.bind("CTRL + SUPER + Backslash", hl.dsp.window.resize({ x = 640, y = 480, relative = false }),
    { description = "Resize window to 640 × 480" })
hl.bind("SUPER + Semicolon", hl.dsp.layout("splitratio -0.1"), { repeating = true, description = "Shrink split" })
hl.bind("SUPER + Apostrophe", hl.dsp.layout("splitratio +0.1"), { repeating = true, description = "Grow split" })
hl.bind("SUPER + ALT + Space", hl.dsp.window.float({ action = "toggle" }), { description = "Toggle float" })
hl.bind("SUPER + D", hl.dsp.window.fullscreen({ mode = "maximized", action = "toggle" }),
    { description = "Maximize window" })
hl.bind("SUPER + F", hl.dsp.window.fullscreen({ mode = "fullscreen", action = "toggle" }),
    { description = "Toggle fullscreen" })
hl.bind("SUPER + ALT + F", hl.dsp.window.fullscreen_state({ internal = 0, client = 3, action = "toggle" }),
    { description = "Toggle client fullscreen" })
hl.bind("SUPER + P", hl.dsp.window.pin(), { description = "Pin window" })

local keypad = {87, 88, 89, 83, 84, 85, 79, 80, 81, 90}
for slot, code in ipairs(keypad) do
    local number, numpad = tostring(slot % 10), "code:" .. code
    local description = { description = "Focus workspace slot " .. slot }
    local function focus()
        hl.dispatch(hl.dsp.focus({ workspace = workspace_slot(slot) }))
    end
    local function move()
        hl.dispatch(hl.dsp.window.move({ workspace = workspace_slot(slot), follow = false }))
    end

    hl.bind("SUPER + " .. number, focus, description)
    hl.bind("SUPER + code:" .. (slot + 9), focus)
    hl.bind("SUPER + " .. numpad, focus)
    hl.bind("SUPER + ALT + " .. number, move, { description = "Send window to workspace slot " .. slot })
    hl.bind("SUPER + ALT + " .. numpad, move)
end

for _, group in ipairs({
    {"r-1", "CTRL + SUPER + Left", "SUPER + Page_Up", "CTRL + SUPER + Page_Up", "CTRL + SUPER + mouse_down"},
    {"r+1", "CTRL + SUPER + Right", "SUPER + Page_Down", "CTRL + SUPER + Page_Down", "CTRL + SUPER + mouse_up"},
    {"m-1", "CTRL + SUPER + ALT + Left"},
    {"m+1", "CTRL + SUPER + ALT + Right"},
    {"-1", "CTRL + SUPER + BracketLeft", "SUPER + mouse_down"},
    {"+1", "CTRL + SUPER + BracketRight", "SUPER + mouse_up"},
    {"r-5", "CTRL + SUPER + Up"},
    {"r+5", "CTRL + SUPER + Down"},
}) do
    for i = 2, #group do
        hl.bind(group[i], hl.dsp.focus({ workspace = group[1] }),
            { description = "Focus workspace " .. group[1] })
    end
end

for _, group in ipairs({
    {"r-1", "SUPER + SHIFT + mouse_down", "SUPER + ALT + mouse_down", "SUPER + SHIFT + Page_Up",
        "SUPER + ALT + Page_up", "CTRL + SUPER + SHIFT + Left"},
    {"r+1", "SUPER + SHIFT + mouse_up", "SUPER + ALT + mouse_up", "SUPER + SHIFT + Page_Down",
        "SUPER + ALT + Page_down", "CTRL + SUPER + SHIFT + Right"},
}) do
    for i = 2, #group do
        hl.bind(group[i], hl.dsp.window.move({ workspace = group[1] }),
            { description = "Move window to workspace " .. group[1] })
    end
end

hl.bind("SUPER + ALT + S", hl.dsp.window.move({ workspace = "special:special", follow = false }),
    { description = "Send window to scratchpad" })
for _, key in ipairs({"SUPER + S", "CTRL + SUPER + S", "SUPER + mouse:275"}) do
    hl.bind(key, hl.dsp.workspace.toggle_special("special"), { description = "Toggle scratchpad" })
end

hl.define_submap("virtual-machine", function()
    hl.bind("SUPER + ALT + F1", function()
        local current = hl.get_current_submap()
        if current == "virtual-machine" then
            hl.exec_cmd("notify-send -a Graphite 'Desktop shortcuts enabled'")
            hl.dispatch(hl.dsp.submap("reset"))
        elseif current == "" then
            hl.exec_cmd("notify-send -a Graphite 'Desktop shortcuts paused' 'Press Super+Alt+F1 to return.'")
            hl.dispatch(hl.dsp.submap("virtual-machine"))
        end
    end, { submap_universal = true, description = "Toggle virtual-machine submap" })
end)
