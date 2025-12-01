<<<<<<< HEAD
# jlc_lib_2_kicad
KiCad library from JLC
=======
# JLC2KiCadLib — Precheck & Usage

此仓库包含用于将 JLCPCB 库导入 KiCad 的脚本与工具。仓库根目录下主要文件：

- `jlc_import.py` — 导入脚本（主程序）。
- `jlc_precheck.bat` — Windows (PowerShell / cmd) 环境的预检与启动脚本。
- `jlc_precheck.sh` — macOS / Linux 兼容的预检与启动脚本（新增）。

**快速说明**

- **用途**: 在运行导入脚本前，自动检查 Python 与 pip，可选地安装依赖包 `JLC2KiCadLib`，并确保默认的库目录结构存在，最后调用 `jlc_import.py`。
- **默认库根目录**: `~/Documents/KiCad/JLC_Lib`（可通过环境变量 `DEFAULT_LIBROOT` 覆盖）。

**运行（macOS / Linux）**

1. 给予执行权限（只需一次）：

```bash
chmod +x jlc_precheck.sh
```

2. 运行脚本：

```bash
./jlc_precheck.sh
```

或者临时指定库根目录：

```bash
DEFAULT_LIBROOT="$HOME/我的路径/KiCadLib" ./jlc_precheck.sh
```

**运行（Windows / PowerShell）**

在 PowerShell 中可直接使用内置的 `bash`（若已安装 WSL 或 Git Bash）运行，或直接双击/运行 `jlc_precheck.bat`：

```powershell
# 以 Git Bash / WSL 的 bash 运行 sh 脚本
bash .\jlc_precheck.sh

# 或直接运行 Windows 批处理
.\jlc_precheck.bat
```

**脚本行为要点**

- 脚本会优先查找 `python3`，若不存在则尝试 `python` / `py`。
- 检查 `pip` 是否可用；若缺少 `JLC2KiCadLib` 包，会尝试使用 `pip` 自动安装（需要网络与写入权限）。
- `jlc_import.py` 必须与这些脚本位于相同目录（脚本会使用脚本所在目录作为工作目录并调用它）。
- 脚本会创建以下默认目录结构（如不存在）：
  - `DEFAULT_LIBROOT`/symbol
  - `DEFAULT_LIBROOT`/footprint/packages3d

**常见问题**

- 权限不足导致无法安装 pip 包：请在命令前加 `sudo`（macOS / Linux），或改用虚拟环境 / --user 安装。
- 需要特定 Python 版本：请确保 `python3` 指向合适的 Python（建议 3.8+）。

**示例：使用虚拟环境（推荐）**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
./jlc_precheck.sh
```

如果你希望我：
- 把 `jlc_precheck.sh` 的可执行权限在仓库提交中标记（注意：在 Windows 上权限位不同），
- 或在 README 中加入更详细的故障排查步骤，
请告诉我想要的细节，我来继续更新。
>>>>>>> 1861bb2 (Initial import: add jlc_import, precheck scripts and README)
