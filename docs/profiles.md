# Portability

The configuration uses the same application and workspace defaults across
machines. On Linux, Sway detects GPUs and connected displays at login.

Existing checkouts that selected `amice-workstation` can keep applying with
their current chezmoi config. If you relied on that profile’s Bash environment,
copy the solver, CUDA, and OpenMP settings you still use into
`~/.bashrc.local` before applying. The Linux `start-sway-intel` compatibility
launcher still delegates to `start-sway`. Run `./scripts/install --sway-session`
to refresh an older system login entry.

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
and tokens never belong in profile data.
