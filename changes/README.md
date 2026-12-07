<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 변경 기록 조각

PR마다 `CHANGELOG.md` 대신 `changes/<slug>.md`를 추가합니다. 파일명은 짧은 소문자·숫자·하이픈으로 정합니다. UTF-8·LF로 쓰고 SPDX 주석 뒤 각 항목을 `- `로 시작합니다. 이어지는 줄은 공백 두 칸으로 들여씁니다.

릴리스 준비 때 파일명 순서로 항목을 확인해 `CHANGELOG.md`의 `Unreleased`에 옮긴 뒤 처리한 조각을 삭제합니다. 이 작업은 현재 수동입니다.
