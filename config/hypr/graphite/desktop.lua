-- SPDX-License-Identifier: CC0-1.0
return function(run)
    local function bind(key, action, description, locked, repeating, non_consuming)
        hl.bind(key, hl.dsp.exec_cmd(run(action)), {
            description = description, locked = locked or false, repeating = repeating or false,
            non_consuming = non_consuming or false,
        })
    end
    for _, row in ipairs({
        {"SUPER + A", "launcher", "Application launcher"},
        {"SUPER + ALT + A", "settings", "Quick settings"},
        {"SUPER + G", "settings", "Quick settings"},
        {"SUPER + B", "bluetooth", "Bluetooth settings"},
        {"SUPER + O", "network", "Network settings"},
        {"SUPER + I", "system-settings", "System settings"},
        {"SUPER + M", "media", "Media controls"},
        {"CTRL + SUPER + V", "mixer", "Audio mixer"},
        {"SUPER + N", "notifications", "Notification controls"},
        {"SUPER + Slash", "keys", "Keyboard shortcuts"},
        {"SUPER + K", "keyboard", "On-screen keyboard"},
        {"SUPER + L", "lock", "Lock session"},
        {"SUPER + SHIFT + L", "suspend", "Suspend", true},
        {"CTRL + ALT + Delete", "session", "Session menu"},
        {"CTRL + SUPER + R", "reload", "Reload desktop widgets"},
        {"CTRL + SUPER + ALT + R", "reload-hyprland", "Reload Hyprland"},
        {"CTRL + SUPER + ALT + Slash", "edit-overrides", "Edit local bindings"},
        {"SUPER + V", "clipboard", "Clipboard history"},
        {"SUPER + Period", "emoji", "Emoji picker"},
        {"SUPER + SHIFT + C", "color", "Pick a color"},
        {"Print", "screenshot", "Copy active monitor screenshot", true},
        {"CTRL + Print", "screenshot-save", "Save and copy active monitor screenshot", true, false, true},
        {"SUPER + SHIFT + S", "region", "Frozen region screenshot"},
        {"SUPER + SHIFT + X", "ocr", "Copy text from region"},
        {"SUPER + SHIFT + T", "translate", "Translate captured text after confirmation"},
        {"SUPER + SHIFT + A", "lens", "Save region and open Google Lens"},
        {"SUPER + SHIFT + R", "record-region", "Toggle region recording"},
        {"SUPER + ALT + R", "record-region", "Toggle region recording"},
        {"CTRL + ALT + R", "record-screen", "Toggle active monitor recording"},
        {"SUPER + SHIFT + ALT + R", "record-audio", "Toggle monitor and audio recording"},
        {"CTRL + SUPER + T", "wallpaper", "Choose static wallpaper"},
        {"CTRL + SUPER + ALT + T", "random-wallpaper", "Choose random static wallpaper"},
        {"XF86MonBrightnessUp", "brightness-up", "Increase brightness", true, true},
        {"XF86MonBrightnessDown", "brightness-down", "Decrease brightness", true, true},
        {"SUPER + F10", "profile power-saver", "Power saver"},
        {"SUPER + F11", "profile balanced", "Balanced profile"},
        {"SUPER + F12", "profile performance", "Performance profile"},
        {"XF86AudioRaiseVolume", "volume-up", "Increase volume", true, true},
        {"XF86AudioLowerVolume", "volume-down", "Decrease volume", true, true},
        {"XF86AudioNext", "next", "Next track", true},
        {"SUPER + SHIFT + N", "next", "Next track", true},
        {"SUPER + SHIFT + ALT + mouse:276", "next", "Next track"},
        {"XF86AudioPrev", "previous", "Previous track", true},
        {"SUPER + SHIFT + B", "previous", "Previous track", true},
        {"SUPER + SHIFT + ALT + mouse:275", "previous", "Previous track"},
        {"XF86AudioPlay", "play", "Play or pause", true},
        {"XF86AudioPause", "play", "Play or pause", true},
        {"SUPER + SHIFT + P", "play", "Play or pause", true},
        {"XF86AudioMute", "mute", "Mute or unmute sound", true},
        {"SUPER + SHIFT + M", "mute", "Mute or unmute sound", true},
        {"XF86AudioMicMute", "mic", "Mute or unmute mic", true},
        {"ALT + XF86AudioMute", "mic", "Mute or unmute mic", true},
        {"SUPER + ALT + M", "mic", "Mute or unmute mic", true},
        {"SUPER + Return", "terminal", "Terminal"},
        {"SUPER + T", "terminal", "Terminal"},
        {"CTRL + ALT + T", "terminal", "Terminal"},
        {"SUPER + Z", "dropterm", "Dropdown terminal"},
        {"SUPER + E", "files", "File manager"},
        {"SUPER + W", "browser", "Browser"},
        {"SUPER + C", "code", "Code editor"},
        {"SUPER + X", "edit", "Text editor"},
        {"CTRL + SHIFT + Escape", "processes", "Task manager"},
        {"CTRL + SUPER + SHIFT + ALT + W", "office", "Office suite"},
        {"CTRL + SUPER + SHIFT + ALT + Delete", "poweroff", "Confirm shutdown"},
    }) do
        bind(table.unpack(row))
    end

    local pinned, peeking = false, false
    local left_super, right_super = false, false
    local last_request = 0
    local function sync_bar()
        if not (os.getenv("WAYLAND_DISPLAY") and os.getenv("HYPRLAND_INSTANCE_SIGNATURE")) then return end
        -- CPU time stays monotonic when Hyprland recreates its Lua state on reload.
        last_request = math.max(last_request + 1, math.floor(os.clock() * 1000000))
        local visibility = (pinned or peeking) and "show" or "hide"
        hl.exec_cmd(run(("bar-request %d %s"):format(last_request, visibility)))
    end
    hl.bind("SUPER + J", function()
        left_super, right_super = hl.is_key_down(133), hl.is_key_down(134)
        peeking = true
        sync_bar()
    end, {description = "Hold to peek at status bar"})
    hl.bind("SUPER + SHIFT + J", function()
        pinned, peeking = not pinned, false
        sync_bar()
    end, {description = "Pin or unpin status bar"})
    hl.on("input.keyboard.key", function(key, _, state)
        if state == 2 then return end
        if key == 133 then left_super = state == 1 end
        if key == 134 then right_super = state == 1 end
        local super_released = (key == 133 or key == 134) and not (left_super or right_super)
        -- 44 is the XKB code for J on the default US layout. Match the bound
        -- symbol as well so release still works with a local keyboard layout.
        if peeking and state == 0 and (super_released or key == 44 or not hl.is_key_down("j")) then
            peeking = false
            sync_bar()
        end
    end)
    hl.on("config.reloaded", function()
        pinned, peeking = false, false
        sync_bar()
    end)
end
