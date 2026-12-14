# Optional system setup

Graphite's installer manages per-user files. Keep a working TTY or a recovery medium available while making any of the system changes below. Apply each procedure independently, and save your existing settings first.

## Bibata Modern Classic

Graphite requests `Bibata-Modern-Classic` at 20 px. Download `Bibata-Modern-Classic.tar.xz` from the upstream release. Inspect the archive with `tar -tf` before extracting the theme into your user icon directory. Keep an existing theme directory intact or back it up first. Start a new session to apply it. [Bibata upstream release](https://github.com/ful1e5/Bibata_Cursor/releases/tag/v2.0.7)

```sh
icon_dir="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
mkdir -p -- "$icon_dir"
tar -xf Bibata-Modern-Classic.tar.xz -C "$icon_dir"
```

## Native startup from TTY1

First sign in on a local TTY and run `start-hyprland` manually. Hyprland uses its native watchdog, and Graphite starts the user services from the compositor's startup event. To start automatically after a successful TTY1 login, add the following to your shell's login profile, such as `~/.zprofile` for Zsh, after other environment setup. This retains a recovery shell after a failed launch. TTY2 remains available for manual recovery.

```sh
if [ -t 0 ] && [ -z "${DISPLAY-}${WAYLAND_DISPLAY-}${SSH_TTY-}" ] &&
    [ "$(tty)" = /dev/tty1 ]; then
    if /usr/bin/start-hyprland; then
        exit
    fi
    printf '%s\n' 'Hyprland startup failed. Recovery shell available.' >&2
fi
```

For a console-only boot, first confirm TTY login works and record `systemctl get-default`. Set `sudo systemctl set-default multi-user.target` only if you want to skip starting the graphical login target at boot. To undo it, restore your recorded target with `sudo systemctl set-default`. Keep the login manager enabled if you might return to it.

## Unlock the GNOME keyring on the console

Install `gnome-keyring` with `./install.sh --with keyring` or your package manager. Confirm that your login keyring password matches your account password. Keep an authenticated administrator shell open. Back up `/etc/pam.d/login` with `sudo cp -a /etc/pam.d/login /etc/pam.d/login.pre-graphite` and edit the file with `sudoedit /etc/pam.d/login`. Append each line to its corresponding stack once, after the distro's existing `auth` and `session` entries. [ArchWiki console keyring setup](https://wiki.archlinux.org/title/GNOME/Keyring#PAM_step)

```text
auth     optional  pam_gnome_keyring.so
session  optional  pam_gnome_keyring.so auto_start
```

Test a new password login on another TTY and test an application that uses Secret Service. If login fails, restore the backup from the administrator shell. Graphite starts the secrets component when the daemon is installed. The console PAM module supplies automatic unlocking.

## Minimal GRUB console menu

Use this procedure on a system already booting through GRUB. Confirm the mounted boot partition and the path of the active GRUB configuration. Back up `/etc/default/grub` and the generated configuration, then use `sudoedit /etc/default/grub` to set the following. Preserve the existing boot entries and kernel arguments. [ArchWiki GRUB configuration](https://wiki.archlinux.org/title/GRUB#Configuration)

```sh
GRUB_TIMEOUT_STYLE=menu
GRUB_TIMEOUT=3
GRUB_TERMINAL_OUTPUT=console
```

On a standard Arch GRUB layout, run `sudo grub-mkconfig -o /boot/grub/grub.cfg` and `sudo grub-script-check /boot/grub/grub.cfg` before rebooting. Use your confirmed path if it differs. Revert by restoring the defaults backup and regenerating the configuration.

### Optional quiet startup

Once normal boot and TTY recovery have been verified, GRUB users can opt into a hidden one-second menu by setting `GRUB_TIMEOUT_STYLE=hidden` and `GRUB_TIMEOUT=1` in `/etc/default/grub`. Keep recovery entries and verify that the menu can still be opened with Esc (firmware and keyboard behavior vary). To reduce ordinary boot output, preserve the existing kernel arguments and consider adding `quiet loglevel=3 systemd.show_status=auto rd.udev.log_level=3` to `GRUB_CMDLINE_LINUX_DEFAULT`; avoid duplicate or conflicting arguments. Rebuild and check the generated GRUB configuration as above. Restore the saved defaults and regenerate if needed.

Firmware messages, filesystem-check output and shutdown warnings may still appear. Do not disable filesystem checks, the hardware watchdog, or system diagnostics merely to hide messages. Investigate stale custom boot entries individually rather than removing other operating systems indiscriminately. Plymouth removal, initramfs changes and authentication customization are outside the portable installer; the correct procedure depends on the existing system. See [ArchWiki silent boot](https://wiki.archlinux.org/title/Silent_boot).

## Compressed swap in RAM

Check `swapon --show` and review existing swap, hibernation, and generator configuration. Install Arch's `zram-generator` and add the following to `/etc/systemd/zram-generator.conf` with `sudoedit` if this machine has no generator configuration yet. The expression sizes the device against the laptop's available RAM. Keep the target machine's disk swap and resume configuration if it hibernates. [zram-generator configuration manual](https://man.archlinux.org/man/zram-generator.conf.5)

```ini
[zram0]
zram-size = min(ram, 8192)
compression-algorithm = zstd
```

Reboot and verify with `zramctl` and `swapon --show`. Restore the original generator configuration, or remove the file you added, and reboot to revert. Start with the kernel's existing VM settings and measure a real workload before tuning swap policy.

See the [hardware notes](../packages/hardware.md) for graphics, brightness, and power profiles.
