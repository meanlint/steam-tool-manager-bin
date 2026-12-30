# steam-tool-manager-bin

Arch Linux AUR package for [Steam Tool Manager (`stm`)](https://gitlab.com/stmproject/stm).

- **AUR**: https://aur.archlinux.org/packages/steam-tool-manager-bin
- **Upstream**: https://gitlab.com/stmproject/stm

## Installation

```bash
paru -S steam-tool-manager-bin
# or
yay -S steam-tool-manager-bin
```

## Usage

`pacman` only manages the `stm` binary and shell completions (`bash` / `zsh` / `fish`). Built-in binary self-update is disabled via `STM_NO_SELF_UPDATE=1` so updates stay managed by `pacman`. Per-user Steam hooks and configuration live in `$HOME` (run all `stm` commands as your normal user, without `sudo`):

- **Initial setup & updating components after package upgrades**:
  ```bash
  stm system install
  stm system doctor
  ```
  Creates a rollback snapshot, fetches and deploys the latest AceSLS `SLSsteam.so` / `CloudRedirect` from the manifest, refreshes wrappers/plugins, and preserves your existing `SLSsteam/config.yaml` game list.
- **Local environment repair (without re-downloading AceSLS `SLSsteam.so`)**:
  ```bash
  stm system update
  # or
  stm system doctor --fix
  ```
  With `STM_NO_SELF_UPDATE=1`, `stm system update` skips binary self-update and only runs local environment repair (permissions, wrappers, embedded plugins/CloudRedirect, and config schema). Use `stm system install` instead when an upstream release updates AceSLS `SLSsteam.so`.
- **Uninstall & restore stock Steam**:
  ```bash
  stm system purge
  sudo pacman -Rns steam-tool-manager-bin
  ```
  If you already removed the package before running `stm system purge`, use the upstream cleanup script [`nuke.sh`](https://gitlab.com/stmproject/stm/-/raw/master/nuke.sh).

## Packaging Notes

- Pinned to exact commits on upstream's `binaries` branch with verified `SHA256SUMS`.
- Automatically tracked, built/verified in an Arch Linux container, and synced to AUR via GitHub Actions.
