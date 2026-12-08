<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 0단계: 에이전트 도구만 설정

[전체 설치 흐름](../README.md)의 두 번째 단계만 실행합니다. Python 3.10+, 선택 도구의 패키지 관리자 및 필요한 호스트 CLI가 PATH에 있어야 합니다.

[빠른 시작](../README.md#빠른-시작)의 준비물과 내려받기 블록을 먼저 실행하세요. 아래 예시는 호스트 설정을 수정하지 않는 Repomix만 설치합니다. 토큰 절약 플러그인을 원하면 [TokenEconomizer 가이드](../tools/tokeneconomizer.md#0단계에서-선택하기)의 호스트별 블록을 사용하세요.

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

### 검증 및 제거

[Repomix 검증](../tools/repomix.md#검증)에서 버전 번호가 표시됩니다. 사용하지 않을 때는 [제거 블록](../tools/repomix.md#제거)을 실행하세요.

경로는 현재 시스템의 설정 위치를 사용합니다. 미리보기는 쓰지 않습니다. 적용할 때 선택한 도구의 공식 명령과 변경 경로를 다시 출력합니다. 호스트·패키지 매니저가 관리하는 캐시, 로그와 내부 레지스트리의 세부 파일은 버전에 따라 다릅니다. 재실행 시 기존 사용 가능한 CLI 및 등록된 플러그인, 사용자 파일을 덮어쓰지 않습니다. 버전이나 경로 충돌은 수동으로 검토합니다.

- **TokenEconomizer:** 호스트의 설치 인벤토리에서 등록을 확인합니다. 설치 후 신뢰·훅 승인 및 모델 사용은 사용자가 결정합니다. 마켓플레이스 등록에 경로를 전달할 수 없는 Windows 배치 래퍼를 사용한다면 미리보기에 표시된 공식 PowerShell 명령을 직접 실행하고 인벤토리를 확인한 뒤 원래 적용 명령을 다시 실행하세요. 네이티브 CLI가 있으면 이를 우선 사용합니다.
- **Open Code Review:** CLI만 설치합니다. 통합 플러그인·공급자·인증 설정은 [호스트별 공식 가이드](https://github.com/alibaba/open-code-review/tree/main/plugins/open-code-review)를 따르세요. Codex의 `/plugins` 및 Claude Code의 `/plugin` 설치는 선택 사항입니다.
- **pre-commit:** `--repo` / `-Repo`로 Git 루트를 지정하세요. `.pre-commit-config.yaml`의 출처와 리비전을 먼저 검토하세요. 맞춤 훅이나 `core.hooksPath`가 있으면 자동 변경하지 않습니다. `pre-commit install --hook-type pre-commit`만 실행하며 훅 자체는 실행하지 않습니다. 훅은 연결된 Git worktree 간 공유됩니다. 제거는 `pre-commit uninstall --hook-type pre-commit`으로 해당 훅만 처리합니다.
- **Gitleaks:** Windows/Linux에서 CLI가 없으면 [공식 릴리스](https://github.com/gitleaks/gitleaks/releases)로 설치한 뒤 재실행하세요. **actionlint:** macOS 외에는 공식 Go 명령을 사용합니다. Go가 없는 Windows에서는 적용 전에 [공식 Go 설치](https://go.dev/doc/install)를 완료하거나 [actionlint 릴리스](https://github.com/rhysd/actionlint/releases)의 Windows 아카이브를 받아 `actionlint.exe`를 PATH의 폴더에 풉니다. `go version` 또는 `actionlint -version`을 확인한 뒤 적용하세요.
- **AGENTS.md:** 지정한 폴더에 템플릿을 복사합니다. 호스트가 실제 파일을 읽는지는 세션에서 확인하세요. 설치 도구는 프로젝트 지침 우선순위 또는 호스트 설정을 바꾸지 않습니다.

제거 명령과 데이터 경계는 [도구 카탈로그](../tools/README.md)를 참조하세요.
