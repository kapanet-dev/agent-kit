<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# AGENTS.md

빌드·검사·작업 경계를 에이전트가 찾을 수 있는 파일에 기록합니다.

## 설정과 사용

패키지를 설치하지 않습니다. 저장소 루트의 `AGENTS.md`에 실제로 동작하는 검사 명령과 수정하지 말아야 할 경로를 적습니다. 공식 저장소의 웹사이트 빌드 절차는 이 파일을 사용하는 데 필요하지 않습니다. 예를 들어 문서 프로젝트에서는 다음처럼 작업 완료 조건을 정할 수 있습니다.

```md
## 문서 변경
- 새 문서를 추가하면 목차에서 상대 링크가 열리는지 확인합니다.
- 인용한 명령은 원문과 대조하고 검토 중에는 실행하지 않습니다.
```

새 세션에서 적용할 규칙을 요약해 달라고 요청해 예상한 파일을 읽었는지 확인합니다. 여러 디렉터리에 파일을 둘 때는 호스트의 탐색 범위와 우선순위를 먼저 확인합니다.

## 권한과 되돌리기

파일 자체는 토큰을 쓰거나 코드를 전송하지 않습니다. 호스트가 지시문을 원격 모델 문맥에 넣을 수 있으므로 키나 내부 운영 정보는 쓰지 않습니다. 외부 기여자가 지시문을 바꾸는 PR도 코드처럼 검토합니다. 되돌릴 때는 추가한 지시만 복원하고 새 세션을 시작합니다.

[공식 설치·사용 안내](https://agents.md/) · [공식 저장소·라이선스](https://github.com/agentsmd/agents.md)

## 0단계에서 선택하기

[빠른 시작](../README.md#빠른-시작)의 준비물·내려받기 블록을 먼저 실행하세요. 이후 해당 셸의 블록을 순서대로 복사하세요.

아래 블록은 기존 저장소를 건드리지 않고 홈 폴더의 실습 저장소를 사용합니다. 같은 이름의 다른 폴더가 있으면 실행하지 마세요.

### 실습 저장소 준비

**PowerShell**

```powershell
$Demo = Join-Path $HOME 'agent-kit-example'
$Marker = Join-Path $Demo '.git\agent-kit-example'
if (-not (Test-Path -LiteralPath $Demo)) {
    git init $Demo
    if ($LASTEXITCODE) { throw 'git init failed' }
    New-Item -ItemType File -Path $Marker -ErrorAction Stop | Out-Null
}
if (-not (Test-Path -LiteralPath $Marker -PathType Leaf)) { throw 'This is not the Agent Kit practice repository' }
```

**Bash / Zsh**

```bash
demo="$HOME/agent-kit-example"
if [ ! -e "$demo" ]; then git init "$demo" && touch "$demo/.git/agent-kit-example"; fi
if [ ! -f "$demo/.git/agent-kit-example" ]; then printf '%s\n' 'This is not the Agent Kit practice repository' >&2; false; fi
```

### 미리보기

**PowerShell**

```powershell
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool agents-md -Repo "$HOME/agent-kit-example"
```

**Bash / Zsh**

```bash
bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool agents-md --repo "$HOME/agent-kit-example"
```

### 적용

**PowerShell**

```powershell
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool agents-md -Repo "$HOME/agent-kit-example" -Apply
```

**Bash / Zsh**

```bash
if [ -f "$HOME/agent-kit-example/.git/agent-kit-example" ]; then bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool agents-md --repo "$HOME/agent-kit-example" --apply; fi
```

`AGENTS.md ready`가 표시됩니다. 새 세션에서 지침을 읽었는지 확인하세요.

### 검증

**PowerShell**

```powershell
if (Test-Path -LiteralPath "$HOME/agent-kit-example/AGENTS.md") { 'AGENTS.md ready' }
```

**Bash / Zsh**

```bash
if [ -f "$HOME/agent-kit-example/AGENTS.md" ]; then printf '%s\n' 'AGENTS.md ready'; fi
```

이미 설치되어 있던 도구는 그대로 두고, 위 절차로 추가한 항목만 제거하세요.

### 제거

**PowerShell**

```powershell
$File = "$HOME/agent-kit-example/AGENTS.md"
if ((Test-Path -LiteralPath "$HOME/agent-kit-example/.git/agent-kit-example") -and (Test-Path -LiteralPath $File -PathType Leaf) -and (Get-FileHash -LiteralPath $File).Hash -eq (Get-FileHash -LiteralPath "$HOME/agent-kit/setup/AGENTS.template.md").Hash) { Remove-Item -LiteralPath $File }
```

**Bash / Zsh**

```bash
file="$HOME/agent-kit-example/AGENTS.md"
if [ -f "$HOME/agent-kit-example/.git/agent-kit-example" ] && [ -f "$file" ] && cmp -s "$file" "$HOME/agent-kit/setup/AGENTS.template.md"; then rm -- "$file"; fi
```
