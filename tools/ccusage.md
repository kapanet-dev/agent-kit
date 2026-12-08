<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-06, 공식 문서 기준; 설치 전 최신 문서 확인

# ccusage

로컬 세션 기록으로 호스트별 토큰 사용량과 추정 비용을 집계합니다.

## 설치와 사용

[공식 빠른 시작](https://github.com/ccusage/ccusage/blob/HEAD/apps/ccusage/README.md)은 전역 설치 없이 실행합니다.

모든 호스트를 합산하는 대신 `npx ccusage@latest codex daily --offline`으로 Codex의 일별 내역만 조회할 수 있습니다. 첫 실행부터 통신을 줄이려면 이 두 번째 예를 선택합니다. `--offline`은 ccusage의 가격 조회와 텔레메트리를 끄지만 npx의 패키지 다운로드까지 막지는 않습니다. 반복 측정 시 검토한 패키지 버전을 고정합니다.

## 권한과 되돌리기

기존 로그 읽기에 모델 API 키는 필요하지 않습니다. [공식 텔레메트리 설명](https://ccusage.com/guide/telemetry)에 따르면 배포판은 기본적으로 하루 최대 한 번 버전·플랫폼·첫 명령 이름·임의 설치 식별자 등을 전송하며 에이전트 로그는 보내지 않습니다. 보고서를 공유할 때 프로젝트 식별 정보는 제외합니다. 위 방식은 훅이나 전역 패키지를 설치하지 않으므로 호출을 중단하면 됩니다. 다운로드 캐시는 남을 수 있으며 원본 세션 로그를 지울 필요는 없습니다.

[공식 설치·사용 안내](https://github.com/ccusage/ccusage/blob/HEAD/apps/ccusage/README.md) · [공식 저장소·라이선스](https://github.com/ccusage/ccusage)

## 0단계에서 선택하기

[빠른 시작](../README.md#빠른-시작)의 준비물·내려받기 블록을 먼저 실행하세요. 이후 해당 셸의 블록을 순서대로 복사하세요.

### 미리보기

**PowerShell**

```powershell
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool ccusage
```

**Bash / Zsh**

```bash
bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool ccusage
```

### 적용

**PowerShell**

```powershell
& "$HOME\agent-kit\setup\agent-tools.ps1" -Agent claude -Tool ccusage -Apply
```

**Bash / Zsh**

```bash
bash "$HOME/agent-kit/setup/agent-tools.sh" --host codex --tool ccusage --apply
```

버전 번호가 표시됩니다.

### 검증

**PowerShell**

```powershell
$env:CCUSAGE_TELEMETRY_DISABLED = '1'
npx --yes ccusage@latest --version
```

**Bash / Zsh**

```bash
CCUSAGE_TELEMETRY_DISABLED=1 npx --yes ccusage@latest --version
```

이미 설치되어 있던 도구는 그대로 두고, 위 절차로 추가한 항목만 제거하세요.

상설 설치가 없습니다. 전체 npm 캐시는 다른 도구와 공유하므로 지우지 않습니다.

### 제거

**PowerShell**

```powershell
'No persistent installation'
```

**Bash / Zsh**

```bash
printf '%s\n' 'No persistent installation'
```
