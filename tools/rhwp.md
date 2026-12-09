<!-- SPDX-License-Identifier: AGPL-3.0-only -->
조회일 2026-12-08, 공식 문서 기준; 설치 전 최신 문서 확인

# rhwp

HWP/HWPX 원본을 VS Code에서 열어 사람이 확인하는 뷰어입니다. 예를 들어 기출문제의 표와 수식 배치를 확인합니다. 확장 뷰어만 설치해도 에이전트가 문서 본문을 자동으로 읽는 것은 아닙니다.

## 설치와 사용

[공식 확장 안내](https://github.com/edwardkim/rhwp/tree/main/rhwp-vscode)에 따라 확장 설치 후 VS Code에서 `.hwp` 또는 `.hwpx`를 엽니다. 렌더링 결과가 원본과 완전히 일치한다고 가정하지 말고 중요한 표·수식은 원본과 대조합니다.

별도의 [rhwp CLI와 라이브러리](https://github.com/edwardkim/rhwp)는 확장과 독립적으로 설치해야 합니다. 공식 안내는 CLI의 `rhwp dump`와 MCP 서버 `rhwp mcp-serve`를 설명합니다. 에이전트는 호스트에 MCP 서버를 별도 구성한 뒤 `hwp_export_text`로 본문을 읽거나 `hwp_search`로 검색할 수 있습니다. 입력 경로와 출력 범위는 [MCP 안내](https://github.com/edwardkim/rhwp/blob/main/mydocs/manual/mcp_integration_guide.md)를 따르고, 추출 결과의 누락·순서를 원본과 비교하세요. 이 저장소는 CLI 설치나 MCP 구성을 자동화하지 않으며 여기서는 동작을 검증하지 않았습니다.

## 권한과 되돌리기

확장 공식 안내는 폰트 폴백에서 파일이 서버로 전송되지 않는다고 설명하지만, Canvas2D 경로의 외부 웹 폰트 사용도 명시합니다. 설치 시 Marketplace 다운로드가 발생하며 그 외 모든 네트워크 통신과 텔레메트리 범위는 미확인입니다. VS Code, 다른 확장, MCP 호스트나 모델에 문서를 전달하는 경우는 별도입니다. 민감한 원본을 열기 전에 정책과 연결을 확인하세요. 아래 명령은 VS Code 확장만 제거하고 별도 CLI, 출력 파일이나 호스트 설정은 제거하지 않습니다.

[Marketplace](https://marketplace.visualstudio.com/items?itemName=edwardkim.rhwp-vscode) · [공식 저장소](https://github.com/edwardkim/rhwp) · [MIT 라이선스](https://github.com/edwardkim/rhwp/blob/main/LICENSE) · [서드파티 라이선스](https://github.com/edwardkim/rhwp/blob/main/THIRD_PARTY_LICENSES.md)

## 수동 설치

VS Code와 터미널에서 실행 가능한 `code` 명령이 필요합니다. 자동 설정 대상이 아닙니다. 해당 셸의 블록을 순서대로 복사하세요.

### 적용

**PowerShell**

```powershell
code --install-extension edwardkim.rhwp-vscode
```

**Bash / Zsh**

```bash
code --install-extension edwardkim.rhwp-vscode
```

### 검증

다음 출력에 `edwardkim.rhwp-vscode`가 표시됩니다. 실제 문서가 열리는지도 VS Code에서 확인하세요.

**PowerShell**

```powershell
code --list-extensions | Select-String '^edwardkim\.rhwp-vscode$'
```

**Bash / Zsh**

```bash
code --list-extensions | grep -i '^edwardkim\.rhwp-vscode$'
```

이미 설치되어 있던 확장은 그대로 두고, 이번에 추가한 경우에만 제거하세요.

### 제거

**PowerShell**

```powershell
if (code --list-extensions | Select-String '^edwardkim\.rhwp-vscode$') { code --uninstall-extension edwardkim.rhwp-vscode }
```

**Bash / Zsh**

```bash
if code --list-extensions | grep -qi '^edwardkim\.rhwp-vscode$'; then code --uninstall-extension edwardkim.rhwp-vscode; fi
```
