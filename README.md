# steam-tool-manager-bin (AUR)

Arch Linux AUR packaging and automatic updater for [Steam Tool Manager (`stm`)](https://gitlab.com/stmproject/stm).

## 设计说明

- **版本与校验和固定**：追踪上游 `binaries` 分支的精确 commit SHA（而非可变分支 HEAD），确保历史版本的 `sha256sums` 永不失效。
- **禁用内置自更新**：真实二进制安装至 `/usr/lib/steam-tool-manager/stm`，`/usr/bin/stm` wrapper 默认导出 `STM_NO_SELF_UPDATE=1`，避免与 `pacman` 冲突。
- **用户态配置分离**：`pacman` 仅管理程序本体与 shell 补全，不触碰 `$HOME`。安装后执行 `stm system install`，卸载前执行 `stm system purge`（或卸载后用上游 `nuke.sh`）。
- **构建校验**：GitHub Actions 在推送 AUR 之前，会在 `archlinux:base-devel` 容器内完整运行 `makepkg`（校验 `sha256sum`、通过 `check()` 验证二进制版本号与 `pkgver` 一致、生成补全与 `.SRCINFO`）及 `namcap`。

## 首次配置步骤

### 1. 修改维护者信息
将 `PKGBUILD` 第一行的 `# Maintainer:` 改为你的真实名称和邮箱，然后重新生成 `.SRCINFO`：

```bash
makepkg --printsrcinfo > .SRCINFO
```

### 2. 在 AUR 配置 SSH 公钥
1. 生成专用 SSH 密钥对（无 passphrase，专供 GitHub Actions 推送 AUR）：
   ```bash
   ssh-keygen -t ed25519 -f ~/.ssh/aur_ci -N "" -C "aur-ci-steam-tool-manager-bin"
   ```
2. 登录 [AUR 账号设置](https://aur.archlinux.org/account/)，把 `~/.ssh/aur_ci.pub` 添加到 SSH Public Key。

### 3. 推送到 GitHub 并配置 Secrets
1. 将本目录推送到你的 GitHub 仓库。
2. 在 GitHub 仓库 `Settings -> Secrets and variables -> Actions` 中添加以下 3 个 Repository secrets：

| Secret 名称 | 说明 |
| :--- | :--- |
| `AUR_SSH_PRIVATE_KEY` | `~/.ssh/aur_ci` 私钥完整内容 |
| `AUR_USERNAME` | AUR 提交使用的用户名 |
| `AUR_EMAIL` | AUR 提交使用的邮箱 |

### 4. 通过 GitHub Actions 首次创建并推送 AUR 仓库
进入 GitHub 仓库的 `Actions -> Update AUR (steam-tool-manager-bin) -> Run workflow`，勾选 **`force_aur_push`** 并运行：
- Workflow 会先在 Arch 容器里验证打包并生成最新 `.SRCINFO`；
- 随后自动 clone `ssh://aur@aur.archlinux.org/steam-tool-manager-bin.git`（AUR 会在首次 clone 时自动初始化空仓库），以 `Initial import` 提交并推送到 `master`。

之后 Workflow 会每 6 小时自动检测上游 `binaries` 分支更新并同步到 GitHub 与 AUR。
