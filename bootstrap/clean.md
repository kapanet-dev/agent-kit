<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 새 환경에서 설치 검증

[이슈 #2](https://github.com/kapanet-dev/agent-kit/issues/2)의 결과는 환경과 호스트별로 한 장씩 남긴다. Codespaces와 Windows 각각에서 codex, claude를 별도 실행한다.

## 환경 준비

- Codespaces는 새 컨테이너를 만들고 dotfiles 자동 적용을 끈다. 이미지에 이미 있는 도구와 버전을 기록한다.
- Windows는 폐기 가능한 VM의 새 표준 사용자를 쓴다. 계정만 바꾸면 시스템 패키지가 공유되므로 매번 설치 전 스냅샷으로 복원한다.
- 개인 홈 마운트, 설정 동기화, 비밀값 전달을 피한다. 대상 호스트의 기존 스킬이나 외부 설정 경로가 있으면 중단하고 새 환경을 준비한다. 기존 파일은 지우지 않는다.
- [빠른 시작](../README.md#빠른-시작)의 준비물과 복제 단계를 수행한다. 저장소 루트에서 git switch --detach TARGET_SHA로 검토한 전체 SHA를 선택한다. git rev-parse HEAD와 git status --porcelain으로 일치와 변경 없음 확인 후 진행한다.

## 실행 순서

각 줄 직후 Bash에서는 `echo $?`로 종료 코드를, PowerShell에서 .ps1을 직접 실행한 경우에는 `$?`로 성공 여부(True/False)를 기록한다. 실패하면 해당 단계에서 멈춘다. 첫 줄에서 준비물·도구·스킬별 변경 계획을 확인하고 예상 밖 경로나 권한 요청이 있으면 적용하지 않는다. 두 번째 줄은 폐기 환경에서만 실행한다. 세 번째 줄은 새 터미널에서 같은 저장소로 돌아와 실행한다.

Codespaces에서는 다음을 실행한다. Claude Code 회차에는 codex를 claude로 바꾼다.

~~~bash
bash kit.sh --host codex --tool ccusage --tool repomix
bash kit.sh --host codex --tool ccusage --tool repomix --apply
bash kit.sh --host codex --tool ccusage --tool repomix
~~~

Windows에서는 다음을 실행한다. Codex 회차에는 claude를 codex로 바꾼다.

~~~powershell
.\kit.ps1 -Agent claude -Tool ccusage,repomix
.\kit.ps1 -Agent claude -Tool ccusage,repomix -Apply
.\kit.ps1 -Agent claude -Tool ccusage,repomix
~~~

1. 첫 적용 후 [빠른 시작의 검증 예시](../README.md#5-검증)를 참고해 셸에 맞게 `PATH`를 설정한다. 부트스트랩이 호스트 CLI를 새로 설치하면 Windows에서는 `$HOME\.local\agent-cli`, Codespaces에서는 `$HOME/.local/bin`에 실행 명령이 놓인다. 기존 설치를 재사용할 수 있으므로 `Get-Command` 또는 `command -v`로 실제 CLI 위치를 확인한다. Repomix가 검색되지 않으면 `npm prefix -g`로 현재 전역 설치 경로를 확인한다. 실행 명령은 Windows에서 해당 경로에, Bash에서는 그 아래 `bin`에 놓인다. 해당 회차에서 선택한 `codex --version` 또는 `claude --version`과 `repomix --version`을 실행한다. 설치된 스킬은 [호스트별 설치 경로](../install/README.md)에서 확인한다. Codex는 `~/.agents/skills`, Claude Code는 `CLAUDE_CONFIG_DIR` 아래의 `skills` 폴더(미설정 시 `~/.claude/skills`)를 확인한다. 설치 직후의 버전과 스킬 파일 목록 및 SHA-256을 기록한다(`sha256sum` 또는 `Get-FileHash`).
2. 세 번째 줄의 계획을 검토하고 안전하면 두 번째 줄을 반복한다. 재실행 후의 버전과 스킬 파일 목록 및 SHA-256을 첫 적용 직후의 기록과 비교한다. 반복 출력과 실제 쓰기를 구분한다. 예상 밖 재설치, 충돌, 내용 변경은 실패로 기록한다.
3. 새 호스트 세션의 스킬 목록이나 자동 완성에서 Codex는 $pr-review-loop, Claude Code는 /pr-review-loop를 확인한다. 실행하거나 PR을 게시할 필요는 없다. 인증이 필요하면 미확인으로 남긴다.
4. 모든 단계 성공과 추가 변경 없음, 호스트 인식을 확인한 회차만 통과다. 차단된 회차는 원인과 재개 조건을 적고 환경을 폐기한다.

## 결과 양식

원본 로그, 사용자명, 절대 경로, 토큰을 공유하지 않는다. 경로는 홈 기준 상대 경로로 적는다.

~~~text
UTC / OS·빌드·이미지 / 셸 / 호스트 / 전체 SHA =
초기 설치 버전 / 격리 확인 =
계획 생성 성공 여부 / 준비물 ready 또는 incomplete / 누락 목록 / 준비물·도구·스킬별 계획 =
첫 apply 상태 / 실제 변경·버전 / 계획과 차이 =
재 dry-run 상태 / 남은 계획 =
재 apply 상태 / 버전·파일·해시 차이 / 추가 변경 =
호스트 이름·버전 / 스킬 인식 근거 =
통과·실패·미확인 / 실패 단계·정제한 오류 / 재개 조건 =
환경 폐기 여부 =
~~~

## 계획과 준비물 판정

dry-run 종료 성공은 계획 생성 성공으로 기록한다. Prerequisites: ready는 현재 PATH에서 필수 명령과 선택한 호스트를 찾고 Node LTS 검사를 통과했다는 뜻이다. incomplete이면 MISSING 또는 UNSUPPORTED 항목을 기록한다. ccusage와 repomix는 별도로 적용 후 실행 결과와 버전을 확인한다. 스킬 복사 계획만으로 호스트 인식을 판정하지 않는다.

## CI 범위

같은 명령에서 파일 패턴을 test_host_plan.py로 바꾸면 두 호스트의 진입 명령을 임시 홈에서 미리 본다. 준비물 요약과 개별 결과를 대조하고 스킬 9개의 원본과 대상 전체를 확인한다. 기본 대상은 Codex의 ~/.agents/skills와 Claude의 ~/.claude/skills다.

저장소 루트에서 python -B -m unittest discover -s tests -p test_bootstrap.py -v로 확인한다. Windows PowerShell과 Node가 있어야 Windows 사례가 실행된다. 명령 탐색을 대체하고 임시 홈에서 미리보기 무쓰기, 지원 종료 Node 거부, 준비물 템플릿 생성, 적용 후 dry-run과 재적용 시 원본 바이트 유지, 편집 내용 보존 및 최종 파일 목록을 확인한다. WindowsBootstrapTests가 ok인지 확인하고 skipped는 통과로 집계하지 않는다. 패키지 설치와 실제 호스트 인식은 위 실환경 기록으로만 판정한다.
