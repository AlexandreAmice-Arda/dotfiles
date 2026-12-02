# Portability

The same chezmoi setup supports Ubuntu and macOS. Shared applications and
workspace conventions remain consistent across machines. Linux monitor profiles
are used only on an exact connected-monitor match. Unknown display sets retain
Sway's automatic placement until saved through the Displays GUI.

## Degradation rules

- `display-layouts.json` may contain monitor serials from any Linux host. A
  host applies only an exact connected-monitor match, and unknown sets use
  automatic placement until explicitly saved.
- Missing battery or temperature sensors leave the corresponding bar item
  empty rather than breaking Waybar.
- Portrait transforms receive portrait artwork; other outputs use landscape.
- Idle locking and display power-off apply on Ubuntu. Automatic idle suspend
  occurs only while a system battery reports `Discharging`.
- Native package-manager binaries take priority over pinned fallback binaries.

## Support and qualification

The generation baseline is Ubuntu 24.04+ and macOS 13+. Ubuntu 24.04 on the
original workstation is currently hardware-qualified. macOS is
generator-validated but remains unqualified until tested on real hardware.
The authoritative bounds and qualification lists live under
`.desktop.support` in `.chezmoidata.yaml`.

Machine- or employer-specific shell additions belong in the unmanaged
`~/.bashrc.local` hook. Credentials, license files, SSH keys, shell histories,
and tokens belong outside the chezmoi source tree.
