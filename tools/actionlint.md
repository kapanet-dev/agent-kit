<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# actionlint

GitHub Actions YAML과 표현식의 오류를 실행 전에 찾습니다.

## 설치와 사용

macOS에서 [공식 설치 안내](https://github.com/rhysd/actionlint/blob/main/docs/install.md#macos)의 Homebrew 명령을 사용합니다.

기본 검사에는 별도 설정 파일이 필요하지 않습니다. 워크플로가 있는 Git 저장소에서 `actionlint`를 실행해 진단 위치를 확인합니다. 예를 들어 YAML 키 오타나 신뢰할 수 없는 이벤트 값을 셸 코드에 직접 넣은 부분을 찾을 수 있습니다. 외부 ShellCheck·Pyflakes 연동 여부에 따라 검사 범위가 달라집니다.

## 권한과 되돌리기

로컬 CLI는 워크플로를 정적으로 검사합니다. GitHub에 코드를 올리거나 Actions 실행 권한을 부여할 필요가 없습니다. 온라인 플레이그라운드에 비공개 YAML을 붙여 넣지 않습니다. `brew uninstall actionlint`로 제거합니다. 별도로 CI 단계를 추가했다면 그 단계만 되돌립니다.

[공식 설치·사용 안내](https://github.com/rhysd/actionlint/blob/main/docs/install.md) · [공식 저장소·라이선스](https://github.com/rhysd/actionlint)

## 0단계에서 선택하기

[빠른 시작](../README.md#빠른-시작)의 준비물·내려받기 블록을 먼저 실행하세요. 이후 해당 셸의 블록을 순서대로 복사하세요.

macOS는 Homebrew를 사용합니다. Windows에서는 CLI가 없으면 WinGet으로 설치합니다. Linux에서 Go를 사용한 설치에는 Go가 필요합니다.

### 미리보기

**PowerShell**

```powershell
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool actionlint
```

**Bash / Zsh**

```bash
bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool actionlint
```

### 적용

**PowerShell**

```powershell
if (-not (Get-Command actionlint -ErrorAction SilentlyContinue)) { winget install --id rhysd.actionlint --exact --source winget --accept-package-agreements --accept-source-agreements }
$env:Path += ";$([Environment]::GetEnvironmentVariable('Path','User'));$([Environment]::GetEnvironmentVariable('Path','Machine'))"
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool actionlint -Apply
```

**Bash / Zsh**

```bash
if [ "$(uname -s)" = Linux ] && ! command -v go >/dev/null 2>&1 && ! command -v actionlint >/dev/null 2>&1; then sudo apt-get update && sudo apt-get install -y golang-go; fi
bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool actionlint --apply
```

버전 번호가 표시됩니다.

### 검증

**PowerShell**

```powershell
actionlint -version
```

**Bash / Zsh**

```bash
if command -v go >/dev/null 2>&1; then export PATH="$(go env GOBIN | grep . || printf '%s/bin' "$(go env GOPATH)"):$PATH"; fi
actionlint -version
```

이미 설치되어 있던 도구는 그대로 두고, 위 절차로 추가한 항목만 제거하세요.

### 제거

**PowerShell**

```powershell
if (Get-Command actionlint -ErrorAction SilentlyContinue) { winget uninstall --id rhysd.actionlint --exact }
```

**Bash / Zsh**

```bash
if [ "$(uname -s)" = Darwin ]; then
  if brew list --versions actionlint >/dev/null 2>&1; then brew uninstall actionlint; fi
elif command -v go >/dev/null 2>&1; then
  bin=$(go env GOBIN); if [ -z "$bin" ]; then bin="$(go env GOPATH | cut -d: -f1)/bin"; fi
  if [ -f "$bin/actionlint" ]; then rm -- "$bin/actionlint"; fi
fi
```
