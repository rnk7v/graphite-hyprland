# Hardware and system integration

Install graphics and firmware packages for the actual machine before starting Hyprland. The installer leaves driver selection to the system owner. Arch’s Hyprland package already depends on `mesa` and `xorg-xwayland`.

| Hardware | Typical Arch packages |
| --- | --- |
| Intel or AMD | `mesa` for OpenGL, `vulkan-intel` or `vulkan-radeon` when needed |
| NVIDIA | A kernel- and GPU-compatible NVIDIA driver with the matching userspace libraries |
| Laptop backlight | `brightnessctl` via `--with laptop` |
| Power profiles | `power-profiles-daemon` via `--with power`, with hardware support |
| Bluetooth | `--with bluetooth` supplies BlueZ and Blueman. Bluetooth requires a configured system service and working adapter. |
| Network controls | `--with network` supplies the tools if you already use NetworkManager. |

See the ArchWiki for [Hyprland](https://wiki.archlinux.org/title/Hyprland), [NVIDIA](https://wiki.archlinux.org/title/NVIDIA), [Intel graphics](https://wiki.archlinux.org/title/Intel_graphics), and [AMDGPU](https://wiki.archlinux.org/title/AMDGPU).
