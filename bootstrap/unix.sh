#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
apply=0
claude=0 codex=0 opencode=0
for arg in "$@"; do
  case "$arg" in
    --apply) apply=1 ;;
    --claude) claude=1 ;;
    --codex) codex=1 ;;
    --opencode) opencode=1 ;;
    -h|--help) echo 'Usage: bash bootstrap/unix.sh [--apply] [--claude] [--codex] [--opencode]'; exit 0 ;;
    *) printf 'Unknown argument: %s\n' "$arg" >&2; exit 2 ;;
  esac
done
export PATH="$HOME/.local/bin:$PATH"
# These settings apply to child processes only.
export HOMEBREW_NO_ANALYTICS=1 HOMEBREW_NO_AUTO_UPDATE=1 UV_NO_MODIFY_PATH=1
export NPM_CONFIG_AUDIT=false NPM_CONFIG_FUND=false NPM_CONFIG_UPDATE_NOTIFIER=false
case "$(uname -s)" in
  Darwin|Linux) ;;
  *) echo 'Unsupported OS; use the Windows script on Windows.' >&2; exit 1 ;;
esac
if (( apply && EUID == 0 )); then
  echo 'Run as a normal user; the script invokes sudo only for APT.' >&2
  exit 1
fi
failures=0
apt_updated=0
has() { command -v "$1" >/dev/null 2>&1; }
plan() { printf '  %q' "$@"; printf '\n'; }
run() { plan "$@"; if (( apply )); then "$@"; fi; }
apt_refresh() {
  if (( ! apt_updated )); then
    run sudo apt-get update || return
    apt_updated=1
  fi
}
apt_install() {
  apt_refresh && run sudo apt-get install -y "$1"
}
base() {
  if has "$1"; then return 0; fi
  case "$(uname -s)" in
    Darwin) if has brew; then run brew install "$2"; else echo 'Install Homebrew first.' >&2; return 1; fi ;;
    Linux) if has apt-get; then apt_install "$3"; else echo 'Install the missing tools using your distribution package manager.' >&2; return 1; fi ;;
    *) echo 'Unsupported OS; use the Windows script on Windows.' >&2; return 1 ;;
  esac
}
check_step() { if ! "$@"; then printf 'Step failed: %s\n' "$1" >&2; failures=$((failures+1)); fi; }
install_uv() {
  if has uv; then return 0; fi
  if [[ $(uname -s) == Darwin ]]; then base uv uv uv; return; fi
  echo 'Download and run the official uv installer (no profile edits): https://astral.sh/uv/install.sh'
  if (( apply )); then
    (
      tmp=$(mktemp -d) || exit 1
      trap 'rm -rf -- "$tmp"' EXIT
      curl -fsSL https://astral.sh/uv/install.sh -o "$tmp/install.sh" && sh "$tmp/install.sh"
    )
  fi
}
node_lts() { has node && has npm && node -e 'process.exit(process.release.lts ? 0 : 1)' >/dev/null 2>&1; }
select_node() {
  local bin
  if [[ $(uname -s) == Darwin ]] && has brew; then
    bin=$(brew --prefix node@24)/bin || return 1
    [[ ! -x "$bin/node" ]] || export PATH="$bin:$PATH"
  elif [[ $(uname -s) == Linux && -s "$HOME/.nvm/nvm.sh" ]]; then
    # nvm expects unset variables to expand to empty.
    set +u
    # shellcheck disable=SC1091
    if . "$HOME/.nvm/nvm.sh" --no-use && nvm use --lts >/dev/null 2>&1; then :; fi
    set -u
  fi
}
install_node() {
  node_lts && return 0
  if (( apply )) || [[ $(uname -s) == Darwin ]]; then
    select_node || :
    node_lts && return 0
  fi
  case "$(uname -s)" in
    Darwin)
      if ! has brew; then echo "Install Homebrew first." >&2; return 1; fi
      run brew install node@24 || return ;;
    Linux)
      if [[ ! -s "$HOME/.nvm/nvm.sh" ]]; then
        if [[ -e "$HOME/.nvm" || -L "$HOME/.nvm" ]]; then echo 'Existing incomplete nvm directory; resolve manually.' >&2; return 1; fi
        run git clone --depth 1 --branch v0.40.3 https://github.com/nvm-sh/nvm.git "$HOME/.nvm" || return
      fi
      printf '  nvm install --lts --no-progress\n'
      if (( apply )); then
        set +u
        # shellcheck disable=SC1091
        if . "$HOME/.nvm/nvm.sh" --no-use && nvm install --lts --no-progress; then set -u; else set -u; return 1; fi
      fi ;;
    *) return 1 ;;
  esac
  if (( apply )); then select_node && node_lts; fi
}
install_go_tool() {
  local exe=$1 formula=$2 module=$3
  if has "$exe"; then return 0; fi
  if [[ $(uname -s) == Darwin ]]; then base "$exe" "$formula" "$formula"; return; fi
  if ! has apt-get || ! has apt-cache; then echo "No APT support for $exe." >&2; return 1; fi
  apt_refresh || return
  if apt-cache show "$formula" >/dev/null 2>&1; then apt_install "$formula"; return; fi
  base go go golang-go && run env "GOBIN=$HOME/.local/bin" go install "$module@latest"
}
agent() {
  if has "$1"; then return 0; fi
  if (( apply )) && ! node_lts; then echo 'Node.js LTS and npm are required.' >&2; return 1; fi
  run npm install -g --prefix "$HOME/.local" "$2"
}
secrets_template() {
  local dir="$HOME/.agent-secrets"
  if [[ -L "$dir" || ( -e "$dir" && ! -d "$dir" ) ]]; then echo 'Refusing an unexpected secrets-folder entry.' >&2; return 1; fi
  printf 'Ensure private folder and README template: %s\n' "$dir"
  if (( apply )); then
    (umask 077; mkdir -p -- "$dir" &&
      if [[ ! -e "$dir/README.md" && ! -L "$dir/README.md" ]]; then
        (set -o noclobber; printf '%s\n' '# Local secrets — never commit or share' 'One value per file. Name: <service>-<account>-<purpose>.txt. No values in this README.' > "$dir/README.md")
      fi)
  fi
}
printf 'Mode: %s\n' "$(if (( apply )); then echo apply; else echo dry-run; fi)"
for spec in 'git git git' 'gh gh gh' 'rg ripgrep ripgrep' 'jq jq jq' 'curl curl curl'; do
  read -r cmd brew_pkg apt_pkg <<< "$spec"
  check_step base "$cmd" "$brew_pkg" "$apt_pkg"
done
check_step install_uv
check_step install_node
if ! has pre-commit; then check_step run uv tool install pre-commit; fi
check_step install_go_tool gitleaks gitleaks github.com/zricethezav/gitleaks/v8
check_step install_go_tool actionlint actionlint github.com/rhysd/actionlint/cmd/actionlint
requested=(git gh uv node npm rg jq pre-commit gitleaks actionlint)
if (( claude )); then check_step agent claude @anthropic-ai/claude-code; requested+=(claude); fi
if (( codex )); then check_step agent codex @openai/codex; requested+=(codex); fi
if (( opencode )); then check_step agent opencode opencode-ai; requested+=(opencode); fi
check_step secrets_template
printf '\nVerification (current PATH):\n'
for cmd in "${requested[@]}"; do
  if has "$cmd" && { [[ "$cmd" != node ]] || node_lts; }; then printf '  OK      %s\n' "$cmd"
  else printf '  MISSING %s\n' "$cmd"; if (( apply )); then failures=$((failures+1)); fi
  fi
done
(( failures == 0 ))
