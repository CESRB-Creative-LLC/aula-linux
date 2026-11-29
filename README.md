# AULA Studio for Linux

Unofficial native Python/Qt utility for the AULA S75 Pro mechanical keyboard. Shared as-is by CESRB Creative LLC. Not affiliated with AULA; no guaranteed support, updates or roadmap.

## Features

- USB GIF/image upload, animated preview, crop/fit and clock sync.
- Key RGB effects, solid colors, per-key lighting and local lighting profiles.
- Underglow effects (solid mode preserves the color selected with Fn + /).
- Base/Fn key remapping, macro creation and assignment, JSON project files.
- Offline English keyboard guide.

## Install (Fedora KDE)

```sh
sudo dnf install python3-pyside6 python3-pillow python3-hidapi
mkdir -p ~/.local/share/applications
sudo install -m 644 70-aula-s75pro.rules /etc/udev/rules.d/70-aula-s75pro.rules
sudo udevadm control --reload-rules
```

Reconnect the keyboard in wired mode. From the cloned or extracted source directory, run `python3 aula_gui.py`. Do not run the app as root. To install a desktop launcher, run `./install-launcher.sh` from this directory; keep the source directory in place.

## Compatibility and limitations

Tested by one user on Fedora 44 KDE with an S75 Pro (USB VID:PID 0c45:800a). Other models and distributions are unverified. The preceding v0.5 build passed 43 of 47 user hardware checks. The four failed device settings (Windows lock, Fn mode, sleep timer, response level) and other unverified settings controls were removed from this release copy; the resulting build requires a smoke test. No wireless configuration or firmware updates. Use Fn + Z for the upper accent bar and Fn + / for underglow color. Draft profiles are not hardware readback. Applying a key mapping replaces the entire selected layer; applying macros replaces the macro library and selected layer; applying a regular key map can overwrite macro bindings. Save local projects before applying. Unpainted keys become dark when applying a custom RGB layout. Use only one configuration tool at a time. USB transfer completion is not guaranteed hardware confirmation. Keep the keyboard connected during transfers.

## License and credit

GPL-3.0-or-later; see LICENSE. Protocol and encoders adapted from [livvaa/AulaToolkit](https://github.com/livvaa/AulaToolkit), GPL-3.0-or-later. The included guide is an unofficial reference; vendor names identify compatible hardware. No vendor executables or firmware are distributed.
