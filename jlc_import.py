# -*- coding: utf-8 -*-
"""
交互式导入器：
- 询问立创 Part Number（逗号分隔）
- 询问/确认库根目录（默认由 bat 传入）
- 枚举 symbol 目录下的 .kicad_sym 库文件，供选择或新建
- 选择现有库时自动使用 --skip_existing
- 调用 `python -m JLC2KiCadLib` 批量生成符号/封装/3D
目录约定（符合你的要求）：
<LIBROOT>/
  symbol/           存放 .kicad_sym
  footprint/        存放 .kicad_mod
    packages3d/     存放 .step
"""
import argparse
import os
import subprocess
import sys
import re
from pathlib import Path

def pick_python():
    """返回可用的 Python 可执行文件路径（优先 sys.executable）"""
    return sys.executable or "python"

def validate_part_number(part):
    """验证立创Part Number格式，应该是C开头的数字"""
    pattern = r'^C\d+$'
    return re.match(pattern, part) is not None

def validate_path(path_str):
    """验证路径字符串，不应包含特殊符号或括号"""
    # 检查是否包含不应该出现的字符
    invalid_chars = ['(', ')', '"', '<', '>', '|']
    for char in invalid_chars:
        if char in path_str:
            return False
    return True

def ask(prompt, default=None):
    s = input(f"{prompt}{' ['+default+']' if default else ''}: ").strip()
    return s if s else (default or "")

def list_symbol_libs(symbol_dir: Path):
    libs = []
    if symbol_dir.exists():
        for p in sorted(symbol_dir.glob("*.kicad_sym")):
            libs.append(p.stem)  # 不含扩展名
    return libs

def ensure_dirs(libroot: Path):
    (libroot / "symbol").mkdir(parents=True, exist_ok=True)
    (libroot / "footprint").mkdir(parents=True, exist_ok=True)
    (libroot / "footprint" / "packages3d").mkdir(parents=True, exist_ok=True)

def run_jlc2kicadlib(parts, libroot: Path, symbol_lib: str, skip_existing: bool):
    #py = pick_python()
    # 注意：-footprint_lib 我们用 "footprint"（与目录同名）
    #       -model_dir 使用 footprint 下的 packages3d
    cmd = [
        "JLC2KiCadLib",
        *parts,
        "-dir", str(libroot),
        "-symbol_lib_dir", "symbol",
        "-symbol_lib", symbol_lib,
        "-footprint_lib", "footprint",
        "-model_dir", "packages3d",
    ]
    if skip_existing:
        cmd.append("--skip_existing")

    print("\n将执行命令：")
    print(" ".join(cmd))
    print()
    proc = subprocess.run(cmd)
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--default-libroot", default="", help="默认库根目录（由 bat 传入）")
    args = parser.parse_args()

    print("===============================================")
    print("  JLC2KiCadLib 多料号导入助手（Python）")
    print("===============================================\n")

    # 1) 输入料号
    while True:
        parts_raw = ask("请输入立创 Part Number（多个用英文逗号分隔，如 C293536,C1337258）")
        if not parts_raw:
            print("未输入任何料号，退出。")
            sys.exit(1)
        
        # 检查输入是否包含无效字符
        if not validate_path(parts_raw):
            print("❌ 输入包含无效字符！请只输入立创Part Number（如 C123456），不要包含符号库内容。")
            continue
            
        parts = [p.strip() for p in parts_raw.replace("，", ",").split(",") if p.strip()]
        if not parts:
            print("料号解析为空，退出。")
            sys.exit(1)
        
        # 验证每个Part Number格式
        invalid_parts = [p for p in parts if not validate_part_number(p)]
        if invalid_parts:
            print(f"❌ 以下Part Number格式不正确：{invalid_parts}")
            print("立创Part Number应该以C开头，后跟数字，如：C293536")
            continue
        
        break

    # 2) 库根目录
    default_root = args.default_libroot or str(Path.home() / "Documents" / "KiCad" / "JLC_Lib")
    while True:
        libroot_str = ask("请输入库根目录", default_root)
        
        # 验证路径输入
        if not validate_path(libroot_str):
            print("❌ 路径包含无效字符！请输入正确的文件夹路径。")
            continue
        
        try:
            libroot = Path(libroot_str).expanduser().resolve()
            ensure_dirs(libroot)
            break
        except Exception as e:
            print(f"❌ 路径创建失败：{e}")
            print("请输入一个有效的文件夹路径。")
            continue

    # 3) 选择 symbol 库（现有或新建）
    symbol_dir = libroot / "symbol"
    libs = list_symbol_libs(symbol_dir)

    print("\n检测到以下符号库（.kicad_sym）：")
    if libs:
        for i, name in enumerate(libs, 1):
            print(f"  {i}. {name}")
        print("  N. 新建库")
        choice = ask("请选择编号或输入 N 新建", "N")
        if choice.lower() == "n":
            libname = ask("请输入新库名称（不要带扩展名，如 JLC_Lib）").strip()
            if not libname:
                print("未输入库名，退出。")
                sys.exit(1)
            skip_existing = False
        else:
            try:
                idx = int(choice)
                libname = libs[idx - 1]
                skip_existing = True
            except Exception:
                print("选择无效，退出。")
                sys.exit(1)
    else:
        print("  （未发现现有库，将创建新库）")
        libname = ask("请输入新库名称（不要带扩展名，如 JLC_Lib）").strip()
        if not libname:
            print("未输入库名，退出。")
            sys.exit(1)
        skip_existing = False

    # 4) 执行
    run_jlc2kicadlib(parts, libroot, libname, skip_existing)

    # 5) 提示后续在 KiCad 中的添加方式
    print("\n✅ 完成生成。请在 KiCad 中添加：")
    print(f"  - 符号库： {libroot / 'symbol' / (libname + '.kicad_sym')}")
    print(f"  - 封装库： {libroot / 'footprint'}   （.kicad_mod，库昵称建议设为 footprint）")
    print(f"  - 3D模型： {libroot / 'footprint' / 'packages3d'}   （.step）")
    print("\n* 若符号的 Footprint 字段为 'footprint:XXXX'，请在“管理封装库”把该封装库的昵称设为 'footprint'。")
    print("* 若你更想用其他昵称，例如 'JLC_Footprints'，可在符号编辑器里批量替换。")

if __name__ == "__main__":
    main()
