<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Agent Kit — 0단계 = 에이전트 도구 설정

**English:** Set up agent tools and reusable skills on a new computer. Preview first; apply only the tools you select.

[![visitors](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/agent-kit/traffic/.traffic/badge-views.json)](https://github.com/kapanet-dev/agent-kit)
[![clones](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/agent-kit/traffic/.traffic/badge-clones.json)](https://github.com/kapanet-dev/agent-kit)

**1) 준비물 설치 → 2) 0단계 에이전트 도구 설정 → 3) 스킬 설치.** 새 컴퓨터에서 이 순서로 진행합니다. 도구는 실행 프로그램·플러그인이고, 스킬은 에이전트가 읽는 공통 작업 절차입니다.

## 빠른 시작

Git으로 `git clone https://github.com/kapanet-dev/agent-kit.git`을 실행하거나 ZIP을 받아 풉니다. 그 폴더에서 터미널을 열고, Python 3.10+를 사용할 수 있는지 확인하세요. 없다면 [준비물 안내](bootstrap/README.md)부터 시작하세요. `AGENT_KIT_PYTHON`에 이미 설치한 Python 실행 파일을 지정할 수도 있습니다.

**Windows (PowerShell 5.1+) — Claude Code 예시:**

```powershell
.\kit.ps1 -Agent claude -Tool tokeneconomizer,ccusage
```

계획에 표시된 파일과 명령을 확인한 뒤 적용합니다.

```powershell
.\kit.ps1 -Agent claude -Tool tokeneconomizer,ccusage -Apply
```

**macOS / Linux (Bash) — Codex 예시:**

```bash
bash kit.sh --host codex --tool tokeneconomizer --tool repomix
```

```bash
bash kit.sh --host codex --tool tokeneconomizer --tool repomix --apply
```

| 호스트 값 | 시작하기 | 설치 후 |
| --- | --- | --- |
| `claude` | `tokeneconomizer`, `ccusage` | 새 세션에서 `/tokeneconomizer:status` |
| `codex` | `tokeneconomizer`, `ccusage` | 훅을 직접 검토·승인하고 재시작 후 `$tokeneconomizer:status` |
| `opencode` | `tokeneconomizer`, `repomix` | 실험적 플러그인입니다. Windows는 링크 권한을 먼저 확인하세요. |
| `copilot-cli` | `tokeneconomizer`, `repomix` | [공식 CLI](https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli)를 먼저 설치하세요. |
| `pi` | `tokeneconomizer`, `repomix` | [공식 Pi](https://github.com/badlogic/pi-mono/tree/main/packages/coding-agent)를 먼저 설치하세요. |

호스트 값과 선택 도구를 예시 명령에서 바꾸세요. `agents-md`와 `pre-commit`에는 대상 프로젝트의 `-Repo` / `--repo`를 지정합니다. 이미 별도로 준비했다면 [`setup/`](setup/README.md)만, 또는 [스킬 설치](install/README.md)만 실행할 수 있습니다.

**기본은 dry-run:** 파일·설정 쓰기, 설치, 인증, 업로드를 하지 않습니다. 호스트 설치 여부는 실제 적용 때 공식 인벤토리로 검사합니다(호스트 실행 자체가 초기화 파일을 만들 수 있기 때문). `Apply`는 표시한 패키지·플러그인 설치를 허용합니다. 패키지 관리자와 호스트 CLI가 자체 캐시 및 등록 파일을 쓸 수 있습니다. 키 입력, 공급자·로그인 설정, 훅 신뢰 승인, 모델 실행, 코드 리뷰·비밀 스캔 실행은 하지 않습니다. 신뢰할 패키지 소스인지 확인하고 진행하세요. 어느 단계가 실패하면 뒤 단계는 실행하지 않으며, 이미 적용된 변경을 자동 취소하지 않습니다.

## 도구 카탈로그

`공통`은 모든 호스트에서 독립 CLI로 쓸 수 있다는 뜻입니다. `수동`은 도구별 안내를 따릅니다.

| 도구 | 용도 | 호스트 | 0단계 변경 | 외부로 전송될 수 있는 데이터 | 제거 |
| --- | --- | --- | --- | --- | --- |
| [TokenEconomizer](tools/tokeneconomizer.md) | 반복 호출·도구 비용 절감 | Claude, Codex, Copilot CLI, Pi, OpenCode(실험) | 호스트 플러그인 등록 또는 링크 | 설치 다운로드, 이후 모델 호출에 작업 요약 | 가지치기를 복구한 뒤 플러그인·링크 제거 |
| [ccusage](tools/ccusage.md) | 토큰·비용 집계 | 공통 CLI; 호스트별 기록 지원은 다름 | `npx` 캐시·버전 확인 | 패키지 다운로드; 분석은 `--offline` 권장 | 상설 설치 없음 |
| [Open Code Review](tools/open-code-review.md) | 변경 리뷰 | 공통 CLI; 호스트 통합 수동 | npm CLI만 설치 | 이후 실제 리뷰 시 diff·주변 코드 | `npm uninstall -g @alibaba-group/open-code-review` |
| [Repomix](tools/repomix.md) | 컨텍스트 묶음 | 공통 CLI | npm CLI만 설치 | 기본 로컬 출력; 업로드 또는 사용자 프로세서는 별도 | `npm uninstall -g repomix` |
| [Gitleaks](tools/gitleaks.md) | 비밀값 탐지 | 공통 CLI | macOS Homebrew; Windows/Linux 공식 바이너리 수동 후 검증 | 설치 다운로드; 기본 스캔은 로컬 | Homebrew 또는 설치한 바이너리 제거 |
| [pre-commit](tools/pre-commit.md) | 커밋 검사 연결 | 공통 Git | 검토된 프로젝트 설정의 Git 훅 설치 | 훅 의존성 다운로드; 개별 훅이 데이터를 보낼 수 있음 | 대상 저장소에서 `pre-commit uninstall` |
| [actionlint](tools/actionlint.md) | Actions YAML 검사 | 공통 CLI | Homebrew 또는 공식 Go 설치 | 설치 다운로드; 검사는 로컬 | Homebrew 또는 Go 바이너리 제거 |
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
