<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# 호스트에 스킬 연결하기

[빠른 시작](../README.md#빠른-시작)의 준비물과 내려받기 블록을 먼저 실행합니다. 아래 설치는 두 호스트 모두에 복사합니다. 기존 파일은 덮어쓰지 않습니다. 설치 경로가 충돌하면 기존 항목을 먼저 확인하세요.

| 호스트 | 사용자 기본 위치 | 프로젝트별 위치 예 |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/<name>/SKILL.md` (`CLAUDE_CONFIG_DIR` 지원) | `.claude/skills/<name>/SKILL.md` |
| [Codex](https://developers.openai.com/codex/skills) | `~/.agents/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` |

### 미리보기

**PowerShell**

```powershell
& "$HOME\agent-kit\install\link-skills.ps1" -Agent claude
& "$HOME\agent-kit\install\link-skills.ps1" -Agent codex
```

**Bash / Zsh**

```bash
bash "$HOME/agent-kit/install/link-skills.sh" claude
bash "$HOME/agent-kit/install/link-skills.sh" codex
```

### 적용

**PowerShell**

```powershell
& "$HOME\agent-kit\install\link-skills.ps1" -Agent claude -Apply
& "$HOME\agent-kit\install\link-skills.ps1" -Agent codex -Apply
```

**Bash / Zsh**

```bash
bash "$HOME/agent-kit/install/link-skills.sh" claude --apply
bash "$HOME/agent-kit/install/link-skills.sh" codex --apply
```

두 줄의 `Skill installed`가 표시됩니다. 새 에이전트 세션에서 스킬 목록을 확인하세요. 복사 방식은 별도 호스트 구성을 요구하지 않습니다.

### 검증

**PowerShell**

```powershell
$ClaudeDir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME '.claude' }
$SkillRoots = @((Join-Path $ClaudeDir 'skills'), (Join-Path $HOME '.agents\skills'))
foreach ($root in $SkillRoots) { if (Test-Path -LiteralPath (Join-Path $root 'pr-review-loop\SKILL.md')) { "Skill installed: $root" } }
```

**Bash / Zsh**

```bash
claude_skills="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
codex_skills="$HOME/.agents/skills"
for root in "$claude_skills" "$codex_skills"; do
  if [ -f "$root/pr-review-loop/SKILL.md" ]; then printf 'Skill installed: %s\n' "$root"; fi
done
```

두 호스트에서 Agent Kit 원본과 내용이 같은 복사본만 정리합니다. 편집한 스킬, 심볼릭 링크, 다른 파일은 보존합니다. 이전에 같은 내용의 스킬을 별도로 설치한 경우에도 일치하므로 유지하려면 이 블록을 실행하지 마세요.

### 제거

**PowerShell**

```powershell
$ClaudeDir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME '.claude' }
$SkillRoots = @((Join-Path $ClaudeDir 'skills'), (Join-Path $HOME '.agents\skills'))
foreach ($root in $SkillRoots) {
    foreach ($source in Get-ChildItem -LiteralPath "$HOME\agent-kit\skills" -Directory) {
        $target = Join-Path $root $source.Name
        $file = Join-Path $target 'SKILL.md'
        $dir = Get-Item -LiteralPath $target -Force -ErrorAction SilentlyContinue
        if ($dir -and -not ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint) -and (Test-Path -LiteralPath $file -PathType Leaf)) {
            $item = Get-Item -LiteralPath $file -Force
            if (-not ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -and (Get-FileHash -LiteralPath $file).Hash -eq (Get-FileHash -LiteralPath (Join-Path $source.FullName 'SKILL.md')).Hash) {
                Remove-Item -LiteralPath $file
                if (-not (Get-ChildItem -LiteralPath $target -Force)) { Remove-Item -LiteralPath $target }
            }
        }
    }
}
```

**Bash / Zsh**

```bash
claude_skills="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
codex_skills="$HOME/.agents/skills"
for root in "$claude_skills" "$codex_skills"; do
  for source in "$HOME/agent-kit/skills/"*/SKILL.md; do
    [ -f "$source" ] || continue
    source_dir=${source%/*}
    target="$root/${source_dir##*/}"
    file="$target/SKILL.md"
    if [ ! -L "$target" ] && [ ! -L "$file" ] && [ -f "$file" ] && cmp -s "$source" "$file"; then
      rm -- "$file"
      rmdir -- "$target" 2>/dev/null || true
    fi
  done
done
```
