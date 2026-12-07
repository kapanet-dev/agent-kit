<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 호스트에 스킬 연결하기

[Agent Kit](../README.md) 저장소 루트에서 실행합니다. 예시는 먼저 계획만 보여 줍니다. 검토 뒤 `--apply` 또는 `-Apply`를 붙이면 스킬별 `SKILL.md`를 복사합니다. `--symlink` 또는 `-Symlink`를 붙이면 대신 원본 파일에 연결합니다. Windows에서 심볼릭 링크 생성에는 개발자 모드나 관리자 권한이 필요할 수 있으므로 일반적으로 복사를 권장합니다.

```bash
bash install/link-skills.sh claude
bash install/link-skills.sh codex
bash install/link-skills.sh opencode
```

```powershell
powershell.exe -NoProfile -File .\install\link-skills.ps1 -Agent claude
powershell.exe -NoProfile -File .\install\link-skills.ps1 -Agent codex
powershell.exe -NoProfile -File .\install\link-skills.ps1 -Agent opencode
```

| 호스트 | 사용자 기본 위치 | 프로젝트별 위치 예 |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/<name>/SKILL.md` (`CLAUDE_CONFIG_DIR` 지원) | `.claude/skills/<name>/SKILL.md` |
| [Codex](https://developers.openai.com/codex/skills) | `~/.agents/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` |
| [Copilot CLI](https://docs.github.com/en/copilot/concepts/agents/about-copilot-cli) | `~/.copilot/skills/<name>/SKILL.md` | `.github/skills/<name>/SKILL.md` |
| [Pi](https://github.com/badlogic/pi-mono/tree/main/packages/coding-agent) | `~/.pi/agent/skills/<name>/SKILL.md` | `.pi/skills/<name>/SKILL.md` |
| [opencode](https://opencode.ai/docs/skills/) | `~/.config/opencode/skills/<name>/SKILL.md` (`XDG_CONFIG_HOME` 지원) | `.opencode/skills/<name>/SKILL.md` |

`kit.sh` / `kit.ps1`은 Copilot CLI와 Pi에도 설치합니다. 스킬만 설치할 때 이 두 호스트는 아래 경로 옵션을 사용하세요. `--dest PATH` / `-Destination PATH`로 실제 스킬 상위 폴더를 지정할 수 있습니다. 프로젝트 설치는 대상 프로젝트의 경로를 명시하세요. 기존 항목은 덮어쓰지 않습니다. `SKILL.md`가 없는 항목은 충돌로 보고하므로 해당 항목을 직접 복구하거나 옮긴 뒤 다시 시도하세요. 링크 권한이 없다면 복사 모드로 다시 실행하세요. 이미 설치된 복사본의 갱신은 변경을 확인한 뒤 수동으로 하고, 링크는 원본 복제본을 유지해야 합니다. 설치를 취소할 때는 이 도구가 만든 복사본 또는 링크만 제거하세요. 링크 대상 원본은 삭제하지 않습니다.

OpenCode는 Claude 및 `.agents` 스킬 경로도 탐색하므로 해당 경로에 이미 설치했다면 동일 스킬을 여러 위치에 복사하지 마세요.

스킬 자동 발견을 지원하지 않는 Codex·opencode 버전은 프로젝트 `AGENTS.md`에 필요한 파일만 복사하고 그 경로를 참조할 수 있습니다. 예: 프로젝트에 `docs/agent-kit/pr-review-loop/SKILL.md`를 복사한 뒤 `AGENTS.md`에 “PR을 검토하거나 병합할 때 `docs/agent-kit/pr-review-loop/SKILL.md`를 읽고 따른다”라고 적습니다. 이는 작업 시 파일을 읽으라는 지시이지 모든 호스트에서 동작하는 자동 include 문법은 아닙니다. 새 세션에서 스킬 목록 또는 해당 작업으로 인식을 확인하세요.
