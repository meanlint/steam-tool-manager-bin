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

`pacman` only manages the `stm` binary and shell completions (`bash` / `zsh` / `fish`). Per-user Steam hooks and configuration live in `$HOME`:

- **Initial setup** (run as normal user, without `sudo`):
  ```bash
  stm system install
  stm system doctor
  ```
- **After package upgrade** (built-in binary self-update is disabled via `STM_NO_SELF_UPDATE=1`):
  ```bash
  stm system update
  ```
- **Uninstall & restore stock Steam**:
  ```bash
  stm system purge
  sudo pacman -Rns steam-tool-manager-bin
  ```
  If you already removed the package before running `stm system purge`, use the upstream cleanup script [`nuke.sh`](https://gitlab.com/stmproject/stm/-/raw/master/nuke.sh).

## Packaging Notes

- Pinned to exact commits on upstream's `binaries` branch with verified `SHA256SUMS`.
- Automatically tracked, built/verified in an Arch Linux container, and synced to AUR via GitHub Actions.
