<div align="center">

# AULA Studio for Linux

**Your keyboard. Your colors. Your OS.**

Native Linux customization for the AULA S75 Pro.

![Release](https://img.shields.io/badge/release-v0.5.0-FF2D8A?style=flat-square)
![Platform](https://img.shields.io/badge/tested-Fedora%2044%20KDE-34343E?style=flat-square)
![Connection](https://img.shields.io/badge/connection-USB-34343E?style=flat-square)
![License](https://img.shields.io/badge/license-GPL--3.0--or--later-34343E?style=flat-square)

[Installation](#installation) · [Features](#features) · [Compatibility](#compatibility) · [Keyboard guide](app/keyboard-guide.html)

</div>

---

A lightweight, unofficial Python/Qt desktop utility built for the S75 Pro. Customize your keyboard without Windows, Wine, or a virtual machine.

Shared by [CESRB Creative LLC](https://cesrbcreative.com) as a small open-source contribution to the Linux community.

## Features

| Module | Capabilities |
| --- | --- |
| Display | GIF and image uploads, animated preview, crop/fit, clock synchronization |
| Lighting | RGB effects, custom colors, brightness, speed, direction |
| Per-key RGB | Individual key colors and reusable lighting layouts |
| Underglow | Flowing, alternate flowing, solid, neon and off |
| Key mapping | Base and Fn layer customization |
| Macros | Keyboard and mouse actions, delays, assignments, JSON projects |
| Profiles | Save and restore local lighting configurations |
| Guide | Offline English keyboard reference |

## Installation

**Fedora 44 / KDE Plasma** is the tested environment.

```bash
git clone https://github.com/CESRB-Creative-LLC/aula-linux.git
cd aula-linux
sudo dnf install python3-pyside6 python3-pillow python3-hidapi
sudo install -m 644 packaging/udev/70-aula-s75pro.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
```

Reconnect the keyboard in wired USB mode, then launch:

```bash
python3 app/aula_gui.py
```

Optional desktop menu integration:

```bash
./scripts/install-launcher.sh
```

Keep the cloned directory in place after installing the launcher. Do not run the app as root.

## Compatibility

| Hardware / environment | Status |
| --- | --- |
| AULA S75 Pro (USB `0c45:800a`) | Tested |
| Fedora 44 KDE | Tested |
| Other Linux distributions and keyboard models | Unverified |
| Bluetooth / 2.4 GHz configuration | Not supported |

The preceding v0.5 build passed 43 of 47 user-reported hardware checks. The four failed device settings and other unverified settings controls were removed from the release copy. The reorganized, cleaned GitHub build subsequently passed **all 15 final acceptance checks** (4 application, 9 hardware and 2 documentation) on the same keyboard and Fedora environment. These are user-reported physical hardware tests, not a certification of other devices.

See [usage notes and limitations](docs/USAGE.md) before writing configurations to the keyboard.

## Project layout

```text
app/             Python/Qt application and offline guide
docs/            Usage and release notes
packaging/udev/  USB access rule
scripts/         Desktop launcher installer
```

## License & credits

Released under [GPL-3.0-or-later](LICENSE). Protocol and encoders adapted from [livvaa/AulaToolkit](https://github.com/livvaa/AulaToolkit), GPL-3.0-or-later.

This is an independent community utility, not affiliated with AULA. No vendor executables or firmware are distributed. Provided as-is, with no guaranteed support, updates or roadmap.

---

<div align="center">

**CESRB//BUILT**

[CESRB Creative LLC](https://cesrbcreative.com)

</div>
