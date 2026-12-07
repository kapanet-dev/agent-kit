<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# Repomix

선택한 파일을 모델에 전달하기 전에 하나의 문서로 묶습니다.

## 설치와 사용

[공식 README](https://github.com/yamadashy/repomix)의 전역 설치 명령:

먼저 저장소의 Repomix 설정에 실행할 명령이 있는지 검토합니다. 신뢰할 수 있는 설정임을 확인한 뒤 저장소 루트에서 `repomix --include "src/**/*.ts" --compress`로 TypeScript 소스의 구조만 모읍니다. 기본 출력 `repomix-output.xml`을 열어 대상 파일과 누락된 본문을 확인합니다. 구현 세부가 필요한 리뷰에는 압축이 적합하지 않을 수 있습니다.

## 권한과 되돌리기

로컬 묶음 생성 자체에는 모델 API 토큰이나 코드 업로드가 필요하지 않습니다. 다만 [파일 프로세서](https://repomix.com/guide/configuration#file-processors)를 지정한 로컬 설정은 파일을 묶기 전에 사용자 권한으로 임의의 셸 명령을 실행할 수 있습니다. 그 명령은 파일을 읽거나 외부로 전송할 수 있습니다. 웹 서비스나 에이전트에 결과물을 제공하는 시점부터 전송 범위가 달라집니다. 묶음에 비밀이나 비공개 코드가 없는지 검토하고 커밋하지 않습니다. 생성한 출력물을 삭제하고 `npm uninstall -g repomix`로 CLI를 제거합니다.

[공식 설치·사용 안내](https://github.com/yamadashy/repomix) · [공식 저장소·라이선스](https://github.com/yamadashy/repomix)

## 0단계에서 선택하기

[빠른 시작](../README.md#빠른-시작)의 준비물·내려받기 블록을 먼저 실행하세요. 이후 해당 셸의 블록을 순서대로 복사하세요.

### 미리보기

**PowerShell**

```powershell
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool repomix
```

**Bash / Zsh**

```bash
bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool repomix
```

### 적용

**PowerShell**

```powershell
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool repomix -Apply
```

**Bash / Zsh**

```bash
bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool repomix --apply
```

버전 번호가 표시됩니다.

### 검증

**PowerShell**

```powershell
$env:Path = "$env:APPDATA\npm;$HOME\.local\agent-cli;$env:Path"
repomix --version
```

**Bash / Zsh**

```bash
export PATH="$HOME/.local/bin:$PATH"
repomix --version
```

이미 설치되어 있던 도구는 그대로 두고, 위 절차로 추가한 항목만 제거하세요.

### 제거

**PowerShell**

```powershell
if (Get-Command npm -ErrorAction SilentlyContinue) { npm uninstall -g repomix }
```

**Bash / Zsh**

```bash
if command -v npm >/dev/null 2>&1; then npm uninstall -g --prefix "$HOME/.local" repomix; fi
```
