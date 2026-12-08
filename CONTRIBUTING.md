<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Agent Kit 기여 안내

1. 변경 목적과 확인 방법을 이슈 또는 PR에 적고, 관련 이슈를 연결합니다. 비밀값·개인정보·로컬 경로는 예제나 로그에도 넣지 않습니다.
2. 스킬은 `skills/<name>/SKILL.md`에 두고 소문자 하이픈 이름을 폴더와 맞춥니다. YAML frontmatter에는 `name`과 `description`(언제 쓰는지 포함, 최대 1,024자)을 넣습니다. 본문은 호스트에 종속되지 않는 구체적 절차와 중단 조건을 설명합니다. 새 파일에 SPDX 식별자를 붙입니다.
3. [변경 기록 조각](changes/README.md)을 추가하고 `python -B -m unittest discover -s tests -v`, 스크립트 구문 검사 및 CI 변경 시 `actionlint`를 실행합니다.
4. 검토 지적을 수정하거나 근거를 답변하고, 해결된 스레드만 닫은 뒤 재검토를 요청합니다. 필수 CI 통과, 현재 head 검토 완료, 미해결 스레드 없음이 확인되면 squash 병합합니다.
