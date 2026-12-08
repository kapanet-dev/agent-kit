<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# Gitleaks

Git 이력의 변경에서 키와 비밀번호로 의심되는 문자열을 찾습니다.

## 설치와 사용

[공식 설치 예](https://github.com/gitleaks/gitleaks#installing)(Homebrew):

저장소 루트에서 `gitleaks git --redact .`로 기본 규칙을 사용해 이력을 검사하고 출력의 민감 값을 가립니다. 커밋되지 않은 파일까지 검사했다는 뜻은 아닙니다. 탐지되면 파일·커밋 위치를 확인하고 실제 키라면 노출된 키부터 폐기합니다. 예외는 필요한 항목만 검토 후 추가합니다.

## 권한과 되돌리기

위 CLI 검사는 로컬 이력을 읽으며 코드 업로드나 GitHub 토큰이 필요하지 않습니다. 보고서·로그에도 발견 위치 등 민감 정보가 남을 수 있습니다. 별도 Actions 통합과 구분합니다. `brew uninstall gitleaks`로 제거하고 생성한 보고서만 정리합니다. 공식 저장소는 기능 개발을 마쳤으며 향후 릴리스를 보안 패치로 한정한다고 명시합니다.

[공식 설치·사용 안내](https://github.com/gitleaks/gitleaks) · [공식 저장소·라이선스](https://github.com/gitleaks/gitleaks)

## 0단계에서 선택하기

[빠른 시작](../README.md#빠른-시작)의 준비물·내려받기 블록을 먼저 실행하세요. 이후 해당 셸의 블록을 순서대로 복사하세요.

macOS는 Homebrew를 사용합니다. Windows에서는 CLI가 없으면 WinGet으로 설치합니다. Debian/Ubuntu는 배포판에서 패키지를 제공해야 합니다.

### 미리보기

**PowerShell**

```powershell
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool gitleaks
```

**Bash / Zsh**

```bash
bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool gitleaks
```

### 적용

**PowerShell**

```powershell
if (-not (Get-Command gitleaks -ErrorAction SilentlyContinue)) { winget install --id Gitleaks.Gitleaks --exact --source winget --accept-package-agreements --accept-source-agreements }
$env:Path += ";$([Environment]::GetEnvironmentVariable('Path','User'));$([Environment]::GetEnvironmentVariable('Path','Machine'))"
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool gitleaks -Apply
```

**Bash / Zsh**

```bash
if [ "$(uname -s)" = Linux ] && ! command -v gitleaks >/dev/null 2>&1; then sudo apt-get update && sudo apt-get install -y gitleaks; fi
bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool gitleaks --apply
```

버전 번호가 표시됩니다.

### 검증

**PowerShell**

```powershell
gitleaks version
```

**Bash / Zsh**

```bash
gitleaks version
```

이미 설치되어 있던 도구는 그대로 두고, 위 절차로 추가한 항목만 제거하세요.

### 제거

**PowerShell**

```powershell
if (Get-Command gitleaks -ErrorAction SilentlyContinue) { winget uninstall --id Gitleaks.Gitleaks --exact }
```

**Bash / Zsh**

```bash
if [ "$(uname -s)" = Darwin ]; then if brew list --versions gitleaks >/dev/null 2>&1; then brew uninstall gitleaks; fi; elif command -v gitleaks >/dev/null 2>&1; then sudo apt-get remove -y gitleaks; fi
```
