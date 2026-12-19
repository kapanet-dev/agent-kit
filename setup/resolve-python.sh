#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# shellcheck shell=bash
find_kit_python() {
  local name=$1 dir
  case "$name" in
    /*)
      [[ -f $name && -x $name ]] && printf '%s\n' "$name"
      return
      ;;
    */* | '') return 1 ;;
  esac
  local -a dirs
  IFS=: read -r -a dirs <<<"${PATH:-}"
  for dir in "${dirs[@]}"; do
    case "$dir" in /*) ;; *) continue ;; esac
    if [[ -f $dir/$name && -x $dir/$name ]]; then
      printf '%s\n' "$dir/$name"
      return 0
    fi
  done
  return 1
}
