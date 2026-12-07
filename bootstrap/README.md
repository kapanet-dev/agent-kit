<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 준비물 설치

Python 3.10+는 setup 실행에 필요합니다. OS의 Python이나 `uv python install 3.12`와 `AGENT_KIT_PYTHON`으로 준비합니다. `-PrerequisitesOnly` / `--prerequisites-only`를 빼면 기존 호환 동작으로 pre-commit, Gitleaks, actionlint도 설치합니다.

## 준비물: 설치 계획 확인 → 적용

Git이 없다면 아래 OS 안내에 따라 먼저 설치하거나, 저장소의 **Code → Download ZIP**으로 내려받아 압축을 푸세요. 아래 첫 두 줄은 Git이 있을 때만 실행합니다. ZIP을 쓴다면 터미널에서 압축을 푼 폴더를 열고 스크립트부터 실행하세요.

### Windows · PowerShell 5.1 이상

WinGet(App Installer) 또는 Scoop이 필요합니다. Scoop은 필요한 패키지가 있는 버킷을 미리 준비하세요. 스크립트가 실행 정책에 막히면 관리자 또는 조직의 정책을 따르세요.

```powershell
git clone https://github.com/kapanet-dev/agent-kit.git
cd agent-kit
powershell.exe -NoProfile -File .\bootstrap\windows.ps1 -PrerequisitesOnly
```

계획을 확인한 뒤 적용합니다.

```powershell
powershell.exe -NoProfile -File .\bootstrap\windows.ps1 -PrerequisitesOnly -Apply
```

### macOS · Bash

먼저 [Homebrew](https://brew.sh/)를 설치하고 `brew`가 PATH에 있는지 확인하세요.

```bash
git clone https://github.com/kapanet-dev/agent-kit.git
cd agent-kit
bash bootstrap/unix.sh --prerequisites-only
```

계획을 확인한 뒤 적용합니다.

```bash
bash bootstrap/unix.sh --prerequisites-only --apply
```

### Linux · Bash

Debian/Ubuntu 계열과 정상 동작하는 APT 저장소가 필요합니다. 패키지 설치에 `sudo` 권한이 필요할 수 있지만, **스크립트 전체를 sudo로 실행하지 마세요**. 다른 배포판은 필요한 도구를 해당 배포판의 패키지 관리자로 설치할 수 있습니다.

```bash
git clone https://github.com/kapanet-dev/agent-kit.git
cd agent-kit
bash bootstrap/unix.sh --prerequisites-only
```

계획을 확인한 뒤 적용합니다.

```bash
bash bootstrap/unix.sh --prerequisites-only --apply
```

## 설치 범위와 확인

- 기존 명령이 있으면 건너뜁니다. 준비물: Git, `gh`, `uv`(Python 환경·도구 관리자), Node.js LTS와 npm, `rg`, `jq`. 카탈로그 도구는 [0단계](../setup/README.md)에서 선택합니다. 프로젝트 Python이 필요하면 별도로 `uv python install 3.12` 등을 실행하세요.
- macOS는 Homebrew, Windows는 WinGet 또는 Scoop을 씁니다. 패키지 관리자에 설정된 미러·탭·버킷 및 npm 레지스트리를 신뢰할 수 있는지 먼저 확인하세요. Linux에서는 APT 외에 공식 uv 설치 스크립트(파일로 내려받아 실행)와 공식 nvm 릴리스(Node LTS)를 사용합니다. APT에 gitleaks/actionlint가 없으면 Go 1.21 이상과 자동 Go 툴체인 다운로드가 필요할 수 있습니다(고정 버전: gitleaks v8.24.3, actionlint v1.7.7). 배포판 패키지가 없거나 오래되었다면 [도구 안내](../tools/README.md)와 각 공식 문서를 확인하세요.
- CLI도 원하면 미리보기와 적용 명령에 `-Claude` / `-Codex` / `-OpenCode`(Windows), `--claude` / `--codex` / `--opencode`(macOS/Linux)를 선택해서 붙입니다. [공식 OpenCode 안내](https://opencode.ai/docs/)에 따라 OpenCode는 **v2만** 지원합니다: Unix에서는 `@opencode/cli@2`를, Windows에서는 공식 독립 실행 파일을 사용합니다. Claude Code·Codex는 공식 npm 패키지로 설치합니다. 기존 OpenCode를 교체하지 않으며 `opencode --version`으로 확인합니다. Node는 관리 중인 짝수 LTS 계열 22·24·26에서 LTS 상태인 버전과 npm을 요구합니다(Claude Code는 Node 22+, Codex는 16+, OpenCode npm 패키지는 별도 Node 엔진 범위를 선언하지 않음). 기존 Node가 지원 범위를 벗어나면 지원 버전을 직접 선택하고 다시 실행합니다. 설치 뒤 새 세션에서 Git·에이전트 명령과 버전을 확인하세요. 전역 PATH를 수정하지 않으므로 필요한 경우 터미널 세션에서만 `~/.local/bin`(Unix) 또는 `$HOME\.local\agent-cli`(Windows npm CLI)를 PATH에 추가하세요. Linux nvm 사용자는 새 셸에서 `. "${NVM_DIR:-$HOME/.nvm}/nvm.sh"`로 nvm을 로드하고 `nvm use --lts`를 실행하세요. 값을 지정했다면 설치 시와 같은 `NVM_DIR`을 사용하세요. `nvm install --lts`는 nvm의 첫 설치 시 기본 별칭을 만들 수 있지만 스크립트는 프로필을 연결하거나 기존 기본 별칭을 변경하지 않습니다. macOS Homebrew 사용자는 필요시 `$(brew --prefix node@24)/bin`을 PATH에 추가합니다.
- 검증 요약은 명령의 현재 PATH 노출 여부와 Node LTS 여부를 표시합니다. 적용 중 오류나 누락이 있으면 종료 코드가 0이 아닙니다. 원인을 해결한 뒤 같은 명령을 다시 실행할 수 있습니다.

**하지 않는 일:** 기본값은 dry-run이며 파일 생성이나 패키지 설치를 하지 않습니다. 스크립트가 자체 텔레메트리를 보내거나 로그인하고 토큰을 읽거나 쓰는 일은 없습니다. 홈·Git·npm·에이전트 전역 설정이나 셸 프로필을 직접 편집하지 않습니다. 명시적으로 적용하면 패키지 관리자는 패키지·의존성과 자체 등록 정보(예: Windows PATH)를 변경할 수 있습니다. 에이전트나 패키지 관리자 자체의 통신 정책은 별도입니다. `~/.agent-secrets/` 폴더와 값 없는 README 예시는 적용할 때만 만들며, 기존 파일을 덮어쓰지 않습니다. 실제 비밀값을 넣기 전에 폴더 접근 권한을 확인하세요.
