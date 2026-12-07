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
# Stage the copy on the same filesystem. Linking into the parent directory
# publishes the complete file atomically and fails if its basename exists.
copy_skill() {
  local source_file=$1 target_dir=$2 stage result=1
  stage=$(mktemp -d "$target_dir/.copy.XXXXXX") || return 1
  if cp -- "$source_file" "$stage/SKILL.md" && ln -- "$stage/SKILL.md" "$target_dir/"; then
    result=0
  fi
  rm -f -- "$stage/SKILL.md" && rmdir -- "$stage" || return 1
  return "$result"
}
failed=0
for file in "$source_dir"/*/SKILL.md; do
  [[ -f $file ]] || continue
  src=${file%/*}
  target="$dest/${src##*/}"
  if [[ -e $target || -L $target ]]; then
    if [[ -f "$target/SKILL.md" ]]; then
      printf 'Keep existing: %s
' "$target"
    else
      printf 'Conflict: %s lacks a readable file target for SKILL.md. Repair or move the entry, then retry.
' "$target" >&2
      failed=1
    fi
    continue
  fi
  printf '%s %s -> %s
' "$mode" "$src" "$target"
  if (( apply )); then
    mkdir -- "$target" || exit 1
    if [[ $mode == symlink ]]; then
      if ln -s -- "$file" "$target/SKILL.md" && [[ -f "$target/SKILL.md" ]]; then continue; fi
    elif copy_skill "$file" "$target"; then continue
    fi
    # Only remove the empty directory successfully created by this invocation.
    if ! rmdir -- "$target"; then printf 'Inspect incomplete directory: %s
' "$target" >&2; fi
    printf 'Install failed: %s. Retry with copy mode if links are unavailable.
' "$target" >&2
    exit 1
  fi
done
exit "$failed"
