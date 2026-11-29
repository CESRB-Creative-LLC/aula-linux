# Usage and limitations

- Use wired USB mode and only one configuration utility at a time. Keep the keyboard connected during transfers.
- Solid underglow mode preserves the hardware-selected color. Use **Fn + /** to cycle that color and **Fn + Z** for the upper accent bar.
- Draft profiles do not reflect hardware readback. Applying a mapping replaces the entire selected layer. Applying macros replaces the macro library and selected layer; applying a regular key map can overwrite macro bindings. Save local projects before applying.
- Unpainted keys become dark when a custom RGB layout is applied.
- USB transfer completion does not guarantee hardware confirmation.
- Wireless configuration, firmware updates, and the unverified device settings are not supported.
- The offline keyboard guide is an unofficial reference.

## Removing the desktop integration

Remove `~/.local/share/applications/aula-studio.desktop` and, if no other tool needs it, the installed `/etc/udev/rules.d/70-aula-s75pro.rules` rule. Reload udev rules and reconnect the keyboard. Removing the application does not reset stored keyboard settings.
