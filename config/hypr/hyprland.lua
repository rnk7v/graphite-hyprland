-- SPDX-License-Identifier: GPL-3.0-only
-- Adapted from end-4 and contributors, dots-hyprland. Modified in 2026.
local home = assert(os.getenv("HOME"))
local config = os.getenv("XDG_CONFIG_HOME") or ""
if config:sub(1, 1) ~= "/" then config = home .. "/.config" end
local data = os.getenv("XDG_DATA_HOME") or ""
if data:sub(1, 1) ~= "/" then data = home .. "/.local/share" end
local function quote(value)
    return "'" .. value:gsub("'", "'\\''") .. "'"
end
local desktop = quote(config .. "/graphite/bin/desktop")
local function run(action)
    return desktop .. " " .. action
end

hl.env("GRAPHITE_DESKTOP", config .. "/graphite/bin/desktop")
hl.env("ELECTRON_OZONE_PLATFORM_HINT", "auto")
hl.env("XCURSOR_THEME", "Bibata-Modern-Classic")
hl.env("XCURSOR_SIZE", "20")
hl.env("HYPRCURSOR_SIZE", "20")
hl.env("XCURSOR_PATH", data .. "/icons:" ..
    (os.getenv("XCURSOR_PATH") or home .. "/.icons:/usr/local/share/icons:/usr/share/icons:/usr/share/pixmaps"))

hl.monitor({ output = "", mode = "preferred", position = "auto", scale = 1 })
hl.config({
    general = {
        layout = "dwindle",
        gaps_in = 0, gaps_out = 0, gaps_workspaces = 20, border_size = 1,
        col = { active_border = "rgba(888888ff)", inactive_border = "rgba(303030ff)" },
        resize_on_border = true, no_focus_fallback = true, allow_tearing = false,
        snap = { enabled = true, window_gap = 2, monitor_gap = 2, respect_gaps = true },
    },
    animations = { enabled = false },
    decoration = {
        rounding = 0, active_opacity = 1, inactive_opacity = 1, fullscreen_opacity = 1,
        dim_inactive = false, dim_special = 0, blur = { enabled = false }, shadow = { enabled = false },
    },
    dwindle = { preserve_split = true, smart_split = false, smart_resizing = false },
    input = {
        kb_layout = "us", numlock_by_default = true, repeat_delay = 250, repeat_rate = 35,
        follow_mouse = 1, off_window_axis_events = 2,
        touchpad = {
            natural_scroll = true, disable_while_typing = true,
            clickfinger_behavior = true, scroll_factor = 0.7,
        },
    },
    gestures = {
        workspace_swipe_distance = 700, workspace_swipe_cancel_ratio = 0.2,
        workspace_swipe_min_speed_to_force = 5, workspace_swipe_direction_lock = true,
        workspace_swipe_direction_lock_threshold = 10, workspace_swipe_create_new = true,
    },
    misc = {
        background_color = "rgba(131313ff)", disable_hyprland_logo = true,
        disable_splash_rendering = true, vrr = 0, mouse_move_enables_dpms = true,
        key_press_enables_dpms = true, on_focus_under_fullscreen = 2, focus_on_activate = true,
        allow_session_lock_restore = true, session_lock_xray = false, initial_workspace_tracking = false,
    },
    binds = { scroll_event_delay = 0, hide_special_on_workspace_change = true },
    cursor = { zoom_factor = 1, zoom_disable_aa = true, hotspot_padding = 1 },
    xwayland = { force_zero_scaling = true },
})

-- Leave the compositor at full opacity before and after application IDs arrive.
-- Keep Foot surfaces opaque, including during cell color changes.
hl.window_rule({ name = "graphite-terminal-surface", match = {
    initial_class = "^(foot|graphite-dropterm|graphite-network)$",
}, force_rgbx = true })
hl.window_rule({ name = "graphite-network-dialog", match = {
    initial_class = "^graphite-network$",
}, float = true, center = true, size = {"(monitor_w*0.60)", "(monitor_h*0.60)"} })
hl.window_rule({ name = "graphite-device-dialogs", match = {
    initial_class = "^(blueman-manager|pavucontrol|org\\.pulseaudio\\.pavucontrol|com\\.saivert\\.pwvucontrol)$",
}, float = true, center = true, size = {"(monitor_w*0.48)", "(monitor_h*0.55)"} })
hl.window_rule({ name = "graphite-pinned", match = { pin = 1 },
    border_color = "rgba(aaaaaaff) rgba(777777ff)" })
hl.window_rule({ name = "graphite-dialog", match = {
    title = "^(Open File|Open Folder|Save As|Save File|Choose Files|Select a File|File Upload|Choose static wallpaper).*",
}, float = true, center = true })
hl.window_rule({ name = "graphite-pip", match = {
    title = "(?i)^picture[- ]?in[- ]?picture.*",
}, float = true, pin = true, keep_aspect_ratio = true,
    move = {"(monitor_w*0.73)", "(monitor_h*0.72)"}, size = {"(monitor_w*0.25)", "(monitor_h*0.25)"} })
hl.window_rule({ name = "graphite-dropterm", match = { class = "graphite-dropterm" },
    float = true, center = true, size = {"(monitor_w*0.75)", "(monitor_h*0.60)"} })
hl.workspace_rule({ workspace = "special:special", gaps_out = 15 })

hl.gesture({ fingers = 3, direction = "swipe", action = "move" })
hl.gesture({ fingers = 3, direction = "pinch", action = "fullscreen" })
hl.gesture({ fingers = 4, direction = "horizontal", action = "workspace" })
for _, direction in ipairs({"up", "down"}) do
    hl.gesture({ fingers = 4, direction = direction, action = function()
        hl.exec_cmd(run("settings"))
    end })
end

require("graphite.bindings")
require("graphite.desktop")(run)
hl.on("hyprland.start", function()
    hl.exec_cmd(run("start"))
end)

local overrides = config .. "/graphite/local.lua"
local file = io.open(overrides, "r")
if file then
    file:close()
    dofile(overrides)
end
