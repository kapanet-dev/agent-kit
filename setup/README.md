<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 0단계: 에이전트 도구만 설정

[전체 설치 흐름](../README.md)의 두 번째 단계만 실행합니다. Python 3.10+, 선택 도구의 패키지 관리자 및 필요한 호스트 CLI가 PATH에 있어야 합니다.

```bash
bash setup/agent-tools.sh --host codex --tool tokeneconomizer --tool repomix
bash setup/agent-tools.sh --host codex --tool tokeneconomizer --tool repomix --apply
```

```powershell
.\setup\agent-tools.ps1 -Agent codex -Tool tokeneconomizer,repomix
.\setup\agent-tools.ps1 -Agent codex -Tool tokeneconomizer,repomix -Apply
```

경로는 현재 시스템의 설정 위치를 사용합니다. 미리보기는 쓰지 않습니다. 적용할 때 선택한 도구의 공식 명령과 변경 경로를 다시 출력합니다. 호스트·패키지 매니저가 관리하는 캐시, 로그와 내부 레지스트리의 세부 파일은 버전에 따라 다릅니다. 재실행 시 기존 사용 가능한 CLI 및 등록된 플러그인, 사용자 파일을 덮어쓰지 않습니다. 버전이나 경로 충돌은 수동으로 검토합니다.

- **TokenEconomizer:** 호스트의 설치 인벤토리에서 등록을 확인합니다. 설치 후 신뢰·훅 승인 및 모델 사용은 사용자가 결정합니다. OpenCode는 공식 실험적 링크 방식을 따르며, Windows는 심볼릭 링크 권한이 필요합니다. 마켓플레이스 등록에 경로를 전달할 수 없는 Windows 배치 래퍼를 사용한다면 공식 명령을 직접 실행하거나 네이티브 CLI로 바꾸세요.
- **Open Code Review:** CLI만 설치합니다. 통합 플러그인·공급자·인증 설정은 [호스트별 공식 가이드](https://github.com/alibaba/open-code-review/tree/main/plugins/open-code-review)를 따르세요. Codex의 `/plugins` 설치, OpenCode의 플러그인 파일·npm 의존성, Claude Code의 `/plugin`, Copilot CLI 플러그인 등은 선택 사항입니다.
- **pre-commit:** `--repo` / `-Repo`로 Git 루트를 지정하세요. `.pre-commit-config.yaml`의 출처와 리비전을 먼저 검토하세요. 맞춤 훅이나 `core.hooksPath`가 있으면 자동 변경하지 않습니다. 훅 실행은 설정 단계에 포함하지 않습니다.
- **Gitleaks:** Windows/Linux에서 CLI가 없으면 [공식 릴리스](https://github.com/gitleaks/gitleaks/releases)로 설치한 뒤 재실행하세요. **actionlint:** macOS 외에는 공식 Go 명령을 사용합니다. 공식 Go 설치 경로가 PATH에 있어야 검증이 완료됩니다.
- **AGENTS.md:** 지정한 폴더에 템플릿을 복사합니다. 호스트가 실제 파일을 읽는지는 세션에서 확인하세요. 설치 도구는 프로젝트 지침 우선순위 또는 호스트 설정을 바꾸지 않습니다.

제거 명령과 데이터 경계는 [도구 카탈로그](../tools/README.md)를 참조하세요.
