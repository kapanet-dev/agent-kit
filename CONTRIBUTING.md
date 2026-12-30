<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Agent Kit 기여 안내

1. 변경 목적과 확인 방법을 이슈 또는 PR에 적고, 관련 이슈를 연결합니다. 비밀값·개인정보·로컬 경로는 예제나 로그에도 넣지 않습니다.
2. 스킬은 `skills/<name>/SKILL.md`에 두고 소문자 하이픈 이름을 폴더와 맞춥니다. YAML frontmatter에는 `name`과 `description`(언제 쓰는지 포함, 최대 1,024자)을 넣습니다. 본문은 호스트에 종속되지 않는 구체적 절차와 중단 조건을 설명합니다. 새 파일에 SPDX 식별자를 붙입니다.
3. [변경 기록 조각](changes/README.md)을 추가하고 `python -B -m unittest discover -s tests -v`, 스크립트 구문 검사 및 CI 변경 시 `actionlint`를 실행합니다.
4. 검토 지적을 수정하거나 근거를 답변하고, 해결된 스레드만 닫은 뒤 재검토를 요청합니다. [공통 병합 규칙](https://github.com/kapanet-dev/.github/blob/main/CONVENTIONS.md#repository-impact)에 따라 필수 CI와 CodeQL 및 `codex-review` 상태가 통과하고, 현재 head SHA에서 Codex 일반 코드 리뷰가 완료됐으며 미해결 지적과 스레드가 없을 때 squash 병합하거나 자동 병합을 예약합니다. `codex-review` 상태와 함께 [일반 코드 리뷰 완료 근거](https://github.com/kapanet-dev/.github/blob/main/docs/codex-gate.md)를 대조합니다. Dependabot PR에도 같은 조건을 적용합니다.

## Python 검사

[CI](.github/workflows/ci.yml)의 Linux Verify에서만 Ruff 0.14.10으로 매번 전체 추적 `.py`와 `.pyi`를 검사합니다. Git 인덱스로 일반 파일을 찾고 작업트리 내용을 읽습니다. 루트와 새 디렉터리도 포함하며 새 파일은 먼저 Git에 추가합니다. 두 검사 모두 `--isolated --target-version py312`를 사용합니다. 설치 도구의 Python 3.10 이상 지원은 유지합니다.

- 수기 설치 도구 `setup/agent_tools.py`와 테스트 4개가 최초 대상입니다. 제외된 Python 파일은 없습니다.
- 생성기가 관리하는 `generated/`, `_generated/`, `*_pb2.py`, `*.generated.py`와 해당 스텁, 바이트를 보존하는 `frozen/`, `snapshots/`, 외부 원문인 `vendor/`, `third_party/`, `originals/`는 모든 깊이에서 제외합니다. 심볼릭 링크와 서브모듈은 따라가지 않습니다.
- 템플릿, 스킬 원문, 설치 스크립트의 Python 외 파일은 Ruff 입력이 아닙니다. 새 생성물이나 원문을 추가하면 경로 규칙을 먼저 대조합니다.

신뢰하는 체크아웃 루트에서 Python 3.12 가상환경을 활성화한 뒤 Bash로 아래 명령을 실행합니다. CI의 파일 선택과 고정 버전 설치, 린트, 포맷 검사를 그대로 실행합니다.

```bash
set -o pipefail
export RAYON_NUM_THREADS=1
sed -n '/# BEGIN tracked-python/,/# END tracked-python/p' .github/workflows/ci.yml |
  sed 's/^          //' | bash
```

수기 파일만 포맷할 때는 대상 경로를 직접 지정합니다.

```bash
python -I -m ruff format --isolated --target-version py312 setup/agent_tools.py
python -I -m ruff check --isolated --target-version py312 setup/agent_tools.py
python -I -m ruff format --check --isolated --target-version py312 setup/agent_tools.py
```

린트 자동 수정은 `check --fix --no-unsafe-fixes`로 제한합니다. 변경 후 diff와 전체 검사, 단위 테스트를 확인합니다. 임시 저장소에서 루트 스텁의 `x:int`는 포맷 오류, 사용하지 않는 `import os`는 F401로 실패하고, 같은 입력이 동결 경로에만 있으면 검사에서 제외됩니다.
