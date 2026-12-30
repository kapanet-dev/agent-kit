<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Agent Kit — 0단계 = 에이전트 도구 설정

> **비공식 프로젝트입니다.** 한국산업인력공단(Q-Net), 국토교통부, 한국감정평가사협회와 무관하며, 이들 기관의 승인·후원을 받지 않았습니다. 공식 정답·법령 해석·감정평가 결과를 보증하지 않으니 중요한 판단은 원문과 공식 자료로 확인하세요.
>
> *Unofficial project — not affiliated with or endorsed by HRDK (Q-Net), the Ministry of Land, Infrastructure and Transport (MOLIT), or the Korea Association of Property Appraisers.*

[![visitors](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/agent-kit/traffic/.traffic/badge-views.json)](https://github.com/kapanet-dev/agent-kit)
[![clones](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/agent-kit/traffic/.traffic/badge-clones.json)](https://github.com/kapanet-dev/agent-kit)

이 저장소는 KAPA에 한정되지 않는 **범용 에이전트 도구 준비 링크**를 담당합니다. 감정평가 기출·법령 자료를 AI 클라이언트에 연결하려면 [kapa_mcp 설치 안내](https://kapanet.dev/kapa_mcp/)(Claude Code와 Codex 각각 별도 절차)를 따르고, 역할별 시작 경로와 공지는 [kapanet-dev 허브](https://kapanet.dev/)에서 고르세요. 아파트 거래 조회 `kapa-data`는 선택 기능으로 [kapa_runtime](https://github.com/kapanet-dev/kapa_runtime#로컬-데이터-조회-mcp)에서 별도로 등록합니다. 전국을 대상으로 서울부터 수집했습니다. 부산 등 다른 지역은 `get_data_coverage`로 지역과 계약월을 먼저 확인하세요.

**1) 준비물 설치 → 2) 0단계 에이전트 도구 설정 → 3) 스킬 설치.** 새 컴퓨터에서 이 순서로 진행합니다. 도구는 실행 프로그램·플러그인이고, 스킬은 에이전트가 읽는 공통 작업 절차입니다.

## 빠른 시작

같은 터미널에서 해당 셸의 블록을 위에서 아래로 복사하세요. Windows는 PowerShell 5.1+, macOS는 Homebrew, Linux는 Debian/Ubuntu의 APT가 필요합니다. 관리자 또는 패키지 관리자 승인 창은 내용을 확인한 뒤에만 승인하세요.

### 1. 준비물 확인 및 설치

**PowerShell**

```powershell
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { winget install --id Git.Git --exact --source winget --accept-package-agreements --accept-source-agreements }
$probe = 'import sys; sys.exit(sys.version_info < (3, 10))'
$ok = $false
if (Get-Command python.exe -ErrorAction SilentlyContinue) { python.exe -I -B -c $probe; $ok = ($LASTEXITCODE -eq 0) }
if (-not $ok -and (Get-Command py.exe -ErrorAction SilentlyContinue)) { py.exe -3 -I -B -c $probe; $ok = ($LASTEXITCODE -eq 0) }
if (-not $ok) { winget install --id Python.Python.3.12 --exact --source winget --accept-package-agreements --accept-source-agreements }
```

**Bash / Zsh**

```bash
if ! command -v git >/dev/null 2>&1 || ! python3 -I -B -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
  case "$(uname -s)" in
    Darwin) brew install git python ;;
    Linux) sudo apt-get update && sudo apt-get install -y git python3 ;;
  esac
fi
```

새로 설치했다면 새 터미널을 연 뒤 다음 블록을 실행하세요. macOS에서 `brew`가 없다면 [Homebrew 공식 설치](https://brew.sh/)의 명령 및 설치기가 출력하는 PATH 설정 명령을 먼저 복사해 실행하세요. Windows에 `winget`이 없다면 [App Installer 안내](https://learn.microsoft.com/windows/package-manager/winget/)를 먼저 따르세요.

### 2. 내려받기

**PowerShell**

```powershell
$Kit = Join-Path $HOME 'agent-kit'
if (-not (Test-Path -LiteralPath $Kit)) { git clone https://github.com/kapanet-dev/agent-kit.git $Kit; if ($LASTEXITCODE) { throw 'git clone failed' } }
if (-not (Test-Path -LiteralPath (Join-Path $Kit 'kit.ps1'))) { throw 'Expected Agent Kit in the selected folder' }
Set-Location -LiteralPath $Kit
```

**Bash / Zsh**

```bash
kit_dir="$HOME/agent-kit"
if [ ! -e "$kit_dir" ]; then git clone https://github.com/kapanet-dev/agent-kit.git "$kit_dir"; fi
if [ -f "$kit_dir/kit.sh" ]; then cd "$kit_dir"; else printf '%s\n' 'Expected Agent Kit checkout at ~/agent-kit' >&2; false; fi
```

같은 경로에 이미 내려받았다면 그대로 사용합니다. 다음 예시는 기본 도구 두 가지를 설치합니다. Windows는 Claude Code, macOS/Linux는 Codex이며, 두 호스트에 대한 개별 도구 설치는 [0단계 가이드](setup/README.md)를 참조하세요.

### 3. 미리보기

**PowerShell**

```powershell
.\kit.ps1 -Agent claude -Tool ccusage,repomix
```

**Bash / Zsh**

```bash
bash kit.sh --host codex --tool ccusage --tool repomix
```

### 4. 적용

**PowerShell**

```powershell
.\kit.ps1 -Agent claude -Tool ccusage,repomix -Apply
```

**Bash / Zsh**

```bash
bash kit.sh --host codex --tool ccusage --tool repomix --apply
```

아래에서 버전 번호와 `Skill installed`가 표시됩니다. 이후 선택한 CLI를 실행하고 직접 로그인하세요. 신뢰할 프로젝트를 열고 새 세션에서 Claude Code는 `/pr-review-loop`, Codex는 `$pr-review-loop`로 스킬을 확인하세요.

### 5. 검증

**PowerShell**

```powershell
$env:Path = "$HOME\.local\agent-cli;$env:APPDATA\npm;$env:Path"
claude --version
repomix --version
$ClaudeDir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME '.claude' }
if (Test-Path -LiteralPath (Join-Path $ClaudeDir 'skills\pr-review-loop\SKILL.md')) { 'Skill installed' }
```

**Bash / Zsh**

```bash
export PATH="$HOME/.local/bin:$PATH"
codex --version
repomix --version
if [ -f "$HOME/.agents/skills/pr-review-loop/SKILL.md" ]; then printf '%s\n' 'Skill installed'; fi
```

### 6. 제거

이번에 추가한 Repomix만 아래에서 제거한 뒤 [스킬 제거 블록](install/README.md#제거)을 실행하세요. ccusage는 상설 설치가 없습니다. 공유 준비물과 이미 있던 호스트는 보존합니다.

**PowerShell**

```powershell
if (Get-Command npm -ErrorAction SilentlyContinue) { npm uninstall -g repomix }
```

**Bash / Zsh**

```bash
if command -v npm >/dev/null 2>&1; then npm uninstall -g --prefix "$HOME/.local" repomix; fi
```

| 호스트 값 | 시작하기 | 설치 후 |
| --- | --- | --- |
| `claude` | `ccusage`, `repomix` | TokenEconomizer를 선택한 경우 새 세션에서 `/tokeneconomizer:status` |
| `codex` | `ccusage`, `repomix` | TokenEconomizer를 선택한 경우 훅을 직접 검토·승인하고 재시작 후 `$tokeneconomizer:status` |

Claude Code와 Codex만 지원·검증합니다. 다른 호스트도 도구나 스킬을 수동으로 사용할 수 있지만 검증하지 않습니다.

프로젝트 도구는 [AGENTS.md](tools/agents-md.md) 또는 [pre-commit](tools/pre-commit.md)의 독립 실습 명령을 사용하세요. 이미 별도로 준비했다면 [`setup/`](setup/README.md)만, 또는 [스킬 설치](install/README.md)만 실행할 수 있습니다.

**기본은 dry-run:** 파일·설정 쓰기, 설치, 인증, 업로드를 하지 않습니다. 호스트 설치 여부는 실제 적용 때 공식 인벤토리로 검사합니다(호스트 실행 자체가 초기화 파일을 만들 수 있기 때문). `Apply`는 표시한 패키지·플러그인 설치를 허용합니다. 패키지 관리자와 호스트 CLI가 자체 캐시 및 등록 파일을 쓸 수 있습니다. 키 입력, 공급자·로그인 설정, 훅 신뢰 승인, 모델 실행, 코드 리뷰·비밀 스캔 실행은 하지 않습니다. 신뢰할 패키지 소스인지 확인하고 진행하세요. 어느 단계가 실패하면 뒤 단계는 실행하지 않으며, 이미 적용된 변경을 자동 취소하지 않습니다.

## 도구 카탈로그

`공통`은 모든 호스트에서 독립 CLI로 쓸 수 있다는 뜻입니다. `수동`은 도구별 안내를 따릅니다.

| 도구 | 용도 | 호스트 | 0단계 변경 | 외부로 전송될 수 있는 데이터 | 제거 |
| --- | --- | --- | --- | --- | --- |
| [TokenEconomizer](tools/tokeneconomizer.md) | 반복 호출·도구 비용 절감 | Claude Code, Codex | 호스트 플러그인 등록 | 설치 다운로드, 이후 모델 호출에 작업 요약 | 가지치기를 복구한 뒤 플러그인 제거 |
| [ccusage](tools/ccusage.md) | 토큰·비용 집계 | 공통 CLI; 호스트별 기록 지원은 다름 | `npx` 캐시·버전 확인 | 패키지 다운로드; 분석은 `--offline` 권장 | 상설 설치 없음 |
| [Open Code Review](tools/open-code-review.md) | 변경 리뷰 | 공통 CLI; 호스트 통합 수동 | npm CLI만 설치 | 이후 실제 리뷰 시 diff·주변 코드 | `npm uninstall -g @alibaba-group/open-code-review` |
| [Repomix](tools/repomix.md) | 컨텍스트 묶음 | 공통 CLI | npm CLI만 설치 | 기본 로컬 출력; 업로드 또는 사용자 프로세서는 별도 | `npm uninstall -g repomix` |
| [Gitleaks](tools/gitleaks.md) | 비밀값 탐지 | 공통 CLI | macOS Homebrew; Windows/Linux 공식 바이너리 수동 후 검증 | 설치 다운로드; 기본 스캔은 로컬 | Homebrew 또는 설치한 바이너리 제거 |
| [pre-commit](tools/pre-commit.md) | 커밋 검사 연결 | 공통 Git | 검토된 프로젝트 설정의 Git 훅 설치 | 훅 의존성 다운로드; 개별 훅이 데이터를 보낼 수 있음 | 대상 저장소에서 `pre-commit uninstall --hook-type pre-commit` |
| [actionlint](tools/actionlint.md) | Actions YAML 검사 | 공통 CLI | Homebrew 또는 공식 Go 설치 | 설치 다운로드; 검사는 로컬 | Homebrew 또는 Go 바이너리 제거 |
| [rhwp](tools/rhwp.md) | HWP/HWPX 원본 보기 | VS Code 확장, 수동 | 없음 | 설치 다운로드·외부 폰트; 그 외 미확인 | `code --uninstall-extension edwardkim.rhwp-vscode` |
| [AGENTS.md](tools/agents-md.md) | 프로젝트 지침 | 공통 템플릿; 자동 읽기는 호스트 설정에 따름 | 없는 경우에만 파일 복사 | 호스트가 지침을 모델 문맥으로 전송할 수 있음 | 추가한 파일·항목만 삭제 |

## 스킬 카탈로그

| 스킬 | 언제 쓰나요? |
| --- | --- |
| [secrets-files](skills/secrets-files/SKILL.md) | 자격증명 파일·CI 시크릿 준비와 회전 |
| [worktree-hygiene](skills/worktree-hygiene/SKILL.md) | 작업 폴더 정리와 로컬 브랜치 보존 |
| [pr-review-loop](skills/pr-review-loop/SKILL.md) | PR 지적 처리·재검토·병합 판정 |
| [github-ops](skills/github-ops/SKILL.md) | 이슈·로드맵·필수 검사 운영 |
| [workflow-design-first](skills/workflow-design-first/SKILL.md) | 여러 단계와 의존성이 있는 작업 설계 |
| [subagent-orchestration](skills/subagent-orchestration/SKILL.md) | 구현·독립 검토 위임과 충돌 방지 |
| [ci-efficiency](skills/ci-efficiency/SKILL.md) | 필수 검사 상태를 유지하면서 CI 최적화 |
| [long-running-jobs](skills/long-running-jobs/SKILL.md) | 긴 작업의 체크포인트와 중단 후 재개 |
| [windows-shell-pitfalls](skills/windows-shell-pitfalls/SKILL.md) | Windows 쉘·경로·인코딩 문제 대응 |

[도구 목록](tools/README.md) · [스킬 설치 위치](install/README.md) · [기여 안내](CONTRIBUTING.md) · [보안 신고](SECURITY.md) · [AGPL-3.0-only](LICENSE)

## English summary

Set up agent tools and reusable skills on a new computer. Preview first and apply only the tools you select.
