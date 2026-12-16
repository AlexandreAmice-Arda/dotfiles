# Dotfiles

Cross-platform shell and desktop configuration managed by
[chezmoi](https://www.chezmoi.io/). Ubuntu renders a Sway desktop and macOS
renders an AeroSpace desktop from shared Tokyo Night theme, direction, and
workspace data. Supported generation baselines are Ubuntu 24.04+ and macOS
13+.

## Quick Start

1. Install Git, gh, and chezmoi.

   ```sh
   sudo apt install git gh
   sudo snap install chezmoi --classic
   ```

2. Log into GitHub.

   ```sh
   gh auth login
   ```

3. Get the dotfiles and follow the system prompts.

   ```sh
   chezmoi init AlexandreAmice-Arda/dotfiles
   ```

4. Navigate to the chezmoi source, install software, and apply chezmoi.

   ```sh
   cd "$(chezmoi source-path)"
   ./scripts/install
   chezmoi diff
   chezmoi apply --verbose
   ```

   Use `./scripts/install --grant-backlight` instead on a laptop with
   a real backlight; omit the flag in a VM or on a desktop.
   Failed installation steps are reported while the remaining steps continue.
   The installer lists failures at the end and exits with a nonzero status if any
   step failed; resolve them and rerun it to finish installation.
   `chezmoi apply` deploys Atuin, `desktop-doctor`, and the managed configuration;
   open a new shell afterward so the commands and Atuin shell integration load.

5. Optionally log into Atuin. This requires the Atuin encryption key.

   ```sh
   atuin login
   ```

6. Check the installation.

   ```sh
   desktop-doctor
   ./tests/validate-desktop
   ```

7. Log out completely and select **Sway** at the login screen.

Atuin credentials, encryption keys, and history are deliberately not deployed.

The Ubuntu installer updates the existing **Sway** login entry to use the
portable launcher and removes the older Intel trial and dotfiles entries.
Its launcher detects GPU drivers and connected monitors at each login. With
proprietary NVIDIA loaded, it passes `--unsupported-gpu` and orders DRM devices
so a GPU with a connected monitor comes first, while retaining the other GPUs
for additional displays. It prefers Intel/AMD only when a monitor is connected
to them. An explicit `WLR_DRM_DEVICES` setting takes precedence. Other machines
use Sway's normal GPU selection.

For an existing install, `./scripts/install --sway-session` updates only the
launcher and login entry, without reinstalling software. It needs sudo for the
system files. Startup diagnostics are saved to
`~/.local/state/sway/session.log` (or `$XDG_STATE_HOME/sway/session.log`), with
the previous attempt retained as `session.previous.log`. NVIDIA sessions default to
software cursors (`WLR_NO_HARDWARE_CURSORS=1`) to avoid invisible cursor planes.
After changing the launcher, run `./scripts/install --sway-session` to update
the root-owned login entry, then log out and back in. NVIDIA support remains
experimental; configuration validation does not verify real display startup.

### macOS

Install [Homebrew](https://brew.sh) first. If this is a new checkout, bootstrap
chezmoi and GitHub access before initializing chezmoi:

```sh
brew install git gh chezmoi
gh auth login
chezmoi init AlexandreAmice-Arda/dotfiles
```

Install the dependencies, apply, and verify:

```sh
cd "$(chezmoi source-path)"
./scripts/install
chezmoi diff
chezmoi apply --verbose
open -a AeroSpace
open -a Hammerspoon
desktop-doctor
```

Grant AeroSpace permission in System Settings → Privacy & Security →
Accessibility when macOS requests it. Quit and reopen AeroSpace after enabling
permission if its CLI cannot connect. Grant Hammerspoon Accessibility permission
there too for common Ctrl editing/app shortcuts in GUI apps and Ghostty's
Ctrl+scroll font zoom. Open a fresh Ghostty window to
load the managed shell setup.

The installer adopts identical applications already in `/Applications` and
installs missing dependencies without routine package upgrades. An existing
application with different contents needs to be reconciled manually with
Homebrew before rerunning the installer.

If adopting an existing app requests an administrator password, run the
installer in an interactive terminal. For Slack specifically, run
`brew install --cask --adopt slack`, then rerun the installer.

GitHub credentials, application histories, and caches are deliberately
machine-local.

Cloudflare One Client (WARP) is installed by `scripts/install` through
[Cloudflare's official apt repository](https://pkg.cloudflareclient.com/) on
Ubuntu and the `cloudflare-warp` Homebrew cask on macOS. After installation,
[enroll the device in your Zero Trust organization](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/deployment/manual-deployment/).
On Linux, run `warp-cli registration new <team-name>`, complete the browser
login, then run `warp-cli connect`. On macOS, open Cloudflare WARP and use
Preferences → Account → Login with Cloudflare Zero Trust. Enrollment and
credentials remain machine-local.

The software-install step installs Codex and Claude Code on Ubuntu and macOS.
Run `codex` and `claude` once to sign in. Credentials and session state remain
machine-local. Herdr is installed as a pinned external on Linux and
through Homebrew on macOS. After that first Codex launch, install Herdr's
session hook while preserving other Codex hooks:

```sh
cd "$(chezmoi source-path)"
./scripts/install --agent-integrations
```

The installer installs Rust and Cargo through rustup if a working toolchain is
missing. On Ubuntu it also installs pinned `automatic-timezoned` with Cargo for
the Sway timezone service. Cargo commands are available in a new shell after
applying the managed shell configuration.

Ghostty is the terminal on Linux and macOS. On Linux, `scripts/install-ghostty`
installs the pinned, checksum-verified AppImage under `~/.local/opt/ghostty-1.3.1`,
extracted so it does not require FUSE. `chezmoi apply` deploys its launcher,
shared Tokyo Night settings, and application-menu entry. Linux uses the shared
size 11 font; macOS retains size 15. Chezmoi removes the old managed Foot
config and generated opacity include on Ubuntu.

Wofi keeps fuzzy application search. `scripts/install-wofi` builds pinned Wofi
1.4.1 with its fuzzy ranking limit raised from 256 to 4096 bytes, so apps with
long desktop metadata (including Blender) still receive a relevance score.
The Ubuntu installer runs this step; for an existing machine, run it directly,
then run `chezmoi apply` and reload Sway to select the managed launcher.

The Ubuntu installer also installs pinned nwg-displays 0.4.4. Open Displays
from `Super+C` to arrange screens and assign workspaces. Closing the GUI saves
the connected-monitor profile locally and updates the Chezmoi source; later
workspace moves are recorded automatically by the Sway layout service.

The Ubuntu installer builds Sway 1.11 with wlroots 0.19.3 and GTKLock 4 in a
private `~/.local/lib/sway-stack/1.11` directory. Sway 1.11 adds explicit GPU
synchronization, which is important for NVIDIA window flickering; Ubuntu
24.04's Sway 1.9 does not support it. Wayland, Pixman, and libinput dependencies
are pinned alongside the compositor, with embedded library paths rather than
a global `LD_LIBRARY_PATH`. System libraries remain available to other apps.

To install this stack on an existing machine, run `./scripts/install --sway-stack`,
then `chezmoi apply`, and log out and back in. If the stack is already prepared,
`./scripts/install --sway-session` refreshes the root-owned GDM launcher. Check
the running compositor with `swaymsg -t get_version`; `sway --version` only
reports the selected executable. GTKLock uses a matching powerbar module, so
the switch-user button remains available. To return to the system stack,
remove `~/.local/lib/sway-stack/current` before the next login.

GTKLock shows a **Switch user** button that returns to GDM's login screen while
keeping the Sway session locked and its applications running. This requires
GDM (`gdm3`, the default Ubuntu display manager). The installer builds a pinned
GTKLock powerbar module matching the installed GTKLock major version. To add
it to an existing installation, run `./scripts/install --gtklock-powerbar`,
then `chezmoi apply --recursive ~/.config/gtklock`. The button appears the next
time you lock.

## Updating either platform

Both machines follow `main` in `AlexandreAmice-Arda/dotfiles`; separate OS
branches are unnecessary. Commit any local source edits before pulling. If a
machine still uses the original repository as `origin`, point it at this fork.
Do not use `chezmoi update` for this rollout: install dependencies before applying
the new configuration.

Ubuntu:

```sh
cd "$(chezmoi source-path)" &&
git remote set-url origin https://github.com/AlexandreAmice-Arda/dotfiles.git &&
git switch main &&
git pull --ff-only origin main &&
chezmoi init &&
./scripts/install &&
./tests/validate-desktop &&
chezmoi diff &&
chezmoi apply --verbose
```

Log out completely, select **Sway** at login, then run
`~/.local/bin/desktop-doctor`. The installer refreshes the system login launcher.
Signal and pCloud are no longer installed or started by these dotfiles; existing
application packages and personal data remain on the machine.

macOS:

```sh
cd "$(chezmoi source-path)" &&
git remote set-url origin https://github.com/AlexandreAmice-Arda/dotfiles.git &&
git switch main &&
git pull --ff-only origin main &&
chezmoi init &&
./scripts/install &&
./tests/validate-desktop &&
chezmoi diff &&
chezmoi apply --verbose &&
open -a AeroSpace &&
open -a Hammerspoon
```

Grant AeroSpace and Hammerspoon Accessibility permission, reload Hammerspoon
from its menu if it was already running, and open a new Ghostty window. Run
`~/.local/bin/desktop-doctor` there. Native macOS GUI behavior and physical
Ubuntu display startup still need verification on each machine; rendering and
automated tests do not exercise those sessions.

Shared configuration keeps Tokyo Night colors, wallpaper choices, workspaces,
tmux, Herdr, Starship, Atuin, and Neovim aligned. Sway and AeroSpace remain
native window-manager adapters; both platforms use Ghostty. Ghostty's size 15
on macOS versus size 11 on Linux, macOS clipboard handling, and system controls
are intentional differences.

SketchyBar spans the top edge when the native menu bar auto-hides. It shows
clickable AeroSpace workspaces, a clock, battery, network, Bluetooth, volume,
CPU, and RAM. Click CPU or RAM to open btop, or click Wi-Fi or Bluetooth to open
the corresponding System Settings pane. Hammerspoon uses its Accessibility permission
to show a message badge only when Slack's Dock icon reports unread activity.
SketchyBar shows one dot per workspace window and names the app when a
workspace contains windows from a single app. An amber RESIZE chip appears
when AeroSpace enters resize mode. Hammerspoon supervises local window snapshots
and stops saving when macOS requests logout or shutdown. After AeroSpace starts,
the helper waits 30 seconds before restoring matching windows. If all windows
reopen on one workspace, it restores their saved assignments from there. For
a mixed layout, it only moves matching windows that reopened on workspace 1.
Hammerspoon pauses snapshots while the Mac is locked or asleep. After unlock
or wake, the helper returns surviving windows displaced to workspace 1 to
their saved workspaces.
Reapply the AeroSpace config after changing the native menu bar's auto-hide
setting so tiled windows fit the bar. JankyBorders adds a purple outline to the focused
window on macOS 14 and later. After installing the Brewfile, `chezmoi apply`
starts both tools as login services on supported versions of macOS.

## Validation

Run the clean-room integration validator before committing:

```sh
cd "$(chezmoi source-path)"
./tests/validate-desktop
```

It materializes Linux and macOS homes, checks platform boundaries, parses
rendered configuration, and runs native validators and ShellCheck when available.

## Daily controls

- `Super+T` on Sway or `Command+T` on AeroSpace opens a plain terminal.
- Add `Shift` to open or resume an independent persistent tmux terminal.
- Add left Ctrl instead to open the agent-aware Herdr workspace. Herdr and
  tmux are separate terminal modes and must not be nested.
- `Super+H/J/K/L` focuses Sway windows; `Super+1` through `Super+0` selects a
  workspace.
- `Super+/` on Sway or `Command+/` on AeroSpace opens the searchable desktop command reference.
- `Super+C` opens Sway system controls; `Super+Shift+X` locks the session.
- `Ctrl+R` searches Atuin history and inserts the result for review.

Starship gives the full untruncated directory its own line, Git state and
command duration the next, and a clean `❯` input marker the final line. SSH
sessions add a separate `user@hostname` line above the directory.

## Appearance

Ubuntu and macOS use the same Tokyo Night palette and pinned wallpaper artwork.
Midnight and 95% terminal opacity are the defaults; saved selections remain
machine-local. Use `apply-appearance --mood midnight` (or `dusk`, `dawn`, `solid`)
and `apply-appearance --opacity 1.00` (or `0.95`, `0.89`). Use `--restore` after
attaching another screen. See [wallpapers.md](docs/wallpapers.md) for native
appearance permissions and reload requirements.

## Documentation

- [Local changes and upstream workflow](docs/local-changes.md)
- [Architecture](docs/architecture.md)
- [Portability](docs/profiles.md)
- [Keybinding conventions](docs/keybindings.md)
- [Mac navigation cheat sheet](docs/navigation/README.md)
- [Herdr agent workspaces](docs/herdr.md)
- [Wallpaper assets and provenance](docs/wallpapers.md)
- [Roadmap and hardware qualification](docs/roadmap.md)
