#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
usage() { echo 'Usage: bash install/link-skills.sh [claude|codex|opencode] [--dest PATH] [--symlink] [--apply]'; }
host=claude dest='' mode=copy apply=0
if [[ ${1:-} =~ ^(claude|codex|opencode)$ ]]; then host=$1; shift; fi
while (( $# )); do
  case "$1" in
    --dest) if (( $# < 2 )) || [[ -z $2 ]]; then usage >&2; exit 2; fi; dest=$2; shift ;;
    --symlink) mode=symlink ;;
    --apply) apply=1 ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
  shift
done
if [[ -z $dest ]]; then
  case "$host" in
    claude) dest="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills" ;;
    codex) dest="$HOME/.agents/skills" ;;
    opencode) dest="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills" ;;
  esac
fi
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../skills" && pwd -P)
if [[ -e $dest && ! -d $dest ]]; then echo 'Destination must be a directory.' >&2; exit 1; fi
if [[ -d $dest && $dest -ef $source_dir ]]; then echo 'Destination is the source directory.' >&2; exit 1; fi
printf 'Mode: %s\n' "$(if (( apply )); then echo apply; else echo dry-run; fi)"
if (( apply )); then mkdir -p -- "$dest"; fi
for file in "$source_dir"/*/SKILL.md; do
  [[ -f $file ]] || continue
  src=${file%/*}
  target="$dest/${src##*/}"
  if [[ -e $target || -L $target ]]; then
    printf 'Keep existing: %s\n' "$target"
    continue
  fi
  printf '%s %s -> %s\n' "$mode" "$src" "$target"
  if (( apply )); then
    if [[ $mode == symlink ]]; then
      # Link a file inside a newly created directory: never replace user entries.
      mkdir -- "$target"
      ln -s -- "$file" "$target/SKILL.md"
    else
      mkdir -- "$target"
      cp -- "$file" "$target/SKILL.md"
    fi
  fi
done
