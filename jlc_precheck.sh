#!/usr/bin/env bash
set -euo pipefail

# Resolve script directory (works on Linux and macOS)
resolve_script_dir() {
  local src="$1"
  while [ -L "$src" ]; do
    local dir
    dir="$(cd -P "$(dirname "$src")" >/dev/null 2>&1 && pwd)"
    src="$(readlink "$src" || true)"
    [ "${src#/}" = "$src" ] && src="$dir/$src"
  done
  cd -P "$(dirname "$src")" >/dev/null 2>&1 && pwd
}

SCRIPT_DIR="$(resolve_script_dir "${BASH_SOURCE[0]:-$0}")"
cd "$SCRIPT_DIR" || exit 1

echo "==============================================="
echo "  JLC2KiCadLib Environment Precheck & Launcher"
echo "==============================================="

# Default library root; can be overridden by env var DEFAULT_LIBROOT
DEFAULT_LIBROOT="${DEFAULT_LIBROOT:-$HOME/Documents/KiCad/JLC_Lib}"

# Choose Python launcher (prefer python3)
PYCMD=""
for cmd in python3 python py python; do
  if command -v "$cmd" >/dev/null 2>&1; then
    PYCMD="$cmd"
    break
  fi
done

if [ -z "${PYCMD}" ]; then
  echo "[Error] Python not found. Please install Python 3.8+ and retry." >&2
  read -r -p "Press Enter to continue..." || true
  exit 1
fi

# Check Python availability
if ! "$PYCMD" --version >/dev/null 2>&1; then
  echo "[Error] Unable to run $PYCMD --version" >&2
  read -r -p "Press Enter to continue..." || true
  exit 1
fi

# Check pip
if ! "$PYCMD" -m pip --version >/dev/null 2>&1; then
  echo "[Error] pip not found. Please repair the Python installation and ensure pip works." >&2
  read -r -p "Press Enter to continue..." || true
  exit 1
fi

# Check JLC2KiCadLib package
if ! "$PYCMD" -m pip show JLC2KiCadLib >/dev/null 2>&1; then
  echo "JLC2KiCadLib not detected, installing..."
  if ! "$PYCMD" -m pip install -U JLC2KiCadLib; then
    echo "[Error] Failed to install JLC2KiCadLib. Check network access or permissions." >&2
    read -r -p "Press Enter to continue..." || true
    exit 1
  fi
fi

# Ensure default directory structure exists
mkdir -p "$DEFAULT_LIBROOT"/symbol
mkdir -p "$DEFAULT_LIBROOT"/footprint/packages3d

echo
echo "Precheck complete. Default library root: $DEFAULT_LIBROOT"
echo

# Run Python importer with the default library root
if ! "$PYCMD" "$SCRIPT_DIR/jlc_import.py" --default-libroot "$DEFAULT_LIBROOT"; then
  echo
  echo "[Notice] Errors occurred while running the importer. Review the output above." >&2
  read -r -p "Press Enter to continue..." || true
  exit 1
fi

echo
echo "Done. In KiCad add:"
echo " - Symbol library:  [lib_root]/symbol/[library_name].kicad_sym"
echo " - Footprint library:  [lib_root]/footprint/*.kicad_mod (nickname suggestion: footprint)"
echo
read -r -p "Press Enter to finish..." || true

exit 0
