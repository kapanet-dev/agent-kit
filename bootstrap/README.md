<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 준비물 설치

## 준비물: 설치 계획 확인 → 적용

먼저 [빠른 시작](../README.md#빠른-시작)의 준비물·복제 블록을 실행하세요. 이후 아래 명령으로 Git, gh, uv, Node.js LTS, ripgrep, jq만 준비할 수 있습니다. 도구와 스킬은 설치하지 않습니다.

### Windows · PowerShell 5.1 이상

미리보기:

```powershell
& "$HOME\agent-kit\bootstrap\windows.ps1" -PrerequisitesOnly
```

적용:

```powershell
& "$HOME\agent-kit\bootstrap\windows.ps1" -PrerequisitesOnly -Apply
```

검증: 버전 번호와 Node 22·24·26 중 지원되는 LTS 계열이 표시됩니다. 새로 설치한 명령이 보이지 않으면 터미널을 다시 여세요.

```powershell
git --version
uv --version
node --version
npm --version
```

### macOS / Linux · Bash / Zsh

macOS는 Homebrew, Linux는 Debian/Ubuntu 계열 APT가 필요합니다. 스크립트 전체를 `sudo`로 실행하지 마세요.

미리보기:

```bash
bash "$HOME/agent-kit/bootstrap/unix.sh" --prerequisites-only
```

적용:

```bash
bash "$HOME/agent-kit/bootstrap/unix.sh" --prerequisites-only --apply
```

검증: 버전 번호와 Node 22·24·26 중 지원되는 LTS 계열이 표시됩니다.

```bash
export PATH="$HOME/.local/bin:$PATH"
if command -v brew >/dev/null 2>&1 && brew --prefix node@24 >/dev/null 2>&1; then export PATH="$(brew --prefix node@24)/bin:$PATH"; fi
if [ -s "${NVM_DIR:-$HOME/.nvm}/nvm.sh" ] && ! command -v node >/dev/null 2>&1; then export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"; . "$NVM_DIR/nvm.sh" --no-use; nvm use --lts; fi
git --version
uv --version
node --version
npm --version
```

## 설치 범위와 확인

준비물은 여러 프로젝트와 공유되므로 일괄 제거하지 않습니다. 기존 PATH·셸 설정·토큰은 직접 편집하지 않습니다. 적용하면 패키지 관리자 자체의 등록 정보 및 값 없는 `~/.agent-secrets/README.md` 예시가 생성될 수 있습니다. 실제 값을 넣기 전 폴더 권한을 확인하세요. 에이전트 도구와 스킬 제거는 [빠른 시작](../README.md#빠른-시작)을 참조하세요.

[새 환경 검증 절차와 결과 양식](clean.md)
