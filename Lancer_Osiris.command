#!/bin/bash
# Double-cliquer depuis Finder pour compiler puis ouvrir le projet sur Mac.
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
ENGINE_DIR="${OSIRIS_UE_ROOT:-/Users/Shared/Epic Games/UE_5.8}"
PROJECT_FILE="$PROJECT_DIR/osiris_mission_oasis.uproject"
BUILD_SCRIPT="$ENGINE_DIR/Engine/Build/BatchFiles/Mac/Build.sh"
EDITOR="$ENGINE_DIR/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"

on_error() {
    local status=$?
    printf '\nÉchec (code %s). Voir Saved/Logs/BuildLauncherMac.log.\n' "$status"
    if [[ -t 0 ]]; then
        read -r -p 'Appuyer sur Entrée pour fermer… ' || true
    fi
    exit "$status"
}
trap on_error ERR

if [[ ! -f "$BUILD_SCRIPT" || ! -x "$EDITOR" ]]; then
    printf 'Unreal Engine introuvable : %s\nDéfinir OSIRIS_UE_ROOT si nécessaire.\n' "$ENGINE_DIR" >&2
    exit 1
fi

mkdir -p "$PROJECT_DIR/Saved/Logs"
cd "$PROJECT_DIR"
/bin/bash "$BUILD_SCRIPT" osiris_mission_oasisEditor Mac Development \
    "-Project=$PROJECT_FILE" -NoEngineChanges -NoHotReloadFromIDE \
    "-Log=$PROJECT_DIR/Saved/Logs/BuildLauncherMac.log"

if [[ "${1:-}" == "--build-only" ]]; then
    exit 0
fi

exec "$EDITOR" "$PROJECT_FILE" \
    "-abslog=$PROJECT_DIR/Saved/Logs/EditorLauncherMac.log" -NoSplash
