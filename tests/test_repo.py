# SPDX-License-Identifier: AGPL-3.0-only
"""Dependency-free checks for the Markdown and YAML conventions used here."""

import re
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def tracked_files():
    output = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    return [ROOT / name.decode("utf-8") for name in output.split(b"\0") if name]


# This deliberately accepts a small valid YAML subset, not arbitrary YAML:
# a lowercase slug and an indented folded scalar, with no extra keys.
# A line cannot consume LF, so giving back characters cannot help match it.
# Python 3.10 lacks possessive quantifiers.
LINE_TAIL = r"[^\n\x00-\x09\x0b-\x1f\x7f]*" + (
    "+" if sys.version_info >= (3, 11) else ""
)
FRONTMATTER = re.compile(
    r"\A---\nname: ([a-z0-9]+(?:-[a-z0-9]+)*)\n"
    rf"description: >-\n((?:  [^\s\x00-\x1f\x7f]{LINE_TAIL}\n)+)---\n"
)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,}).*?\n.*?^ {0,3}\1[ `~]*$", re.M | re.S)
# Inline Markdown links/images (including badges) and reference definitions.
INLINE = re.compile(r"\]\(\s*(?:<([^<>\n]+)>|((?:[^\s()]|\([^()]*\))+))")
REFERENCE = re.compile(r"^ {0,3}\[[^\]\n]+\]:[ \t]*(?:<([^<>\n]+)>|(\S+))", re.M)
HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", re.M)


def markdown_body(text):
    return FENCE.sub("", text)


def anchors(text):
    result = set(re.findall(r'<(?:a|span)\s+(?:id|name)=["\']([^"\']+)', text))
    counts = {}
    for heading in HEADING.findall(markdown_body(text)):
        slug = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        result.add(f"{slug}-{count}" if count else slug)
    return result


PRIVACY = {
    "absolute home path": re.compile(
        r"(?:[a-z]:[\\/]+(?:users|documents and settings)[\\/]+|(?<![\w:/])/(?:users|home|root)(?:/|(?=\s|$)))",
        re.I,
    ),
    "email": re.compile(r"(?<![\w@])[\w.%+\-]+@[\w.\-]+\.[a-z]{2,}\b", re.I),
    "token or key": re.compile(
        r"(?:gh[pousr]_[a-z0-9]{30,}|github_pat_[a-z0-9_]{40,}|"
        r"(?:sk-(?:proj-|ant-)?|hf_|xox[baprs]-)[a-z0-9_\-]{20,}|"
        r"(?:AKIA|ASIA)[A-Z0-9]{16}|AIza[a-z0-9_\-]{35}|"
        r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|"
        r"eyJ[a-zA-Z0-9_\-]{8,}\.eyJ[a-zA-Z0-9_\-]{8,}\.[a-zA-Z0-9_\-]{8,})",
        re.I,
    ),
}


class RepositoryTests(unittest.TestCase):
    def test_frontmatter_captures(self):
        for lines in ("  One line.\n", "  첫 줄: example  \n  Second line.\n"):
            with self.subTest(lines=lines):
                header = f"---\nname: demo-2\ndescription: >-\n{lines}---\n"
                match = FRONTMATTER.match(header + "# Body\n")
                self.assertIsNotNone(match)
                self.assertEqual(match.groups(), ("demo-2", lines))
                self.assertEqual(match.end(), len(header))

    def test_skill_frontmatter(self):
        files = sorted((ROOT / "skills").glob("*/SKILL.md"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=path.relative_to(ROOT)):
                match = FRONTMATTER.match(path.read_text(encoding="utf-8"))
                self.assertIsNotNone(
                    match, "Expected name and a folded description in YAML frontmatter"
                )
                name, lines = match.groups()
                self.assertEqual(name, path.parent.name)
                self.assertLessEqual(len(name), 64)
                description = " ".join(line.strip() for line in lines.splitlines())
                self.assertTrue(description)
                self.assertLessEqual(len(description), 1024)

    def test_relative_links(self):
        for path in tracked_files():
            if path.suffix.lower() != ".md":
                continue
            text = markdown_body(path.read_text(encoding="utf-8"))
            for first, second in INLINE.findall(text) + REFERENCE.findall(text):
                link = first or second
                with self.subTest(path=path.relative_to(ROOT), link=link):
                    url = urlsplit(link)
                    if url.scheme or url.netloc:
                        continue
                    target = (
                        (path.parent / unquote(url.path)).resolve()
                        if url.path
                        else path
                    )
                    self.assertTrue(
                        target.is_relative_to(ROOT), "Link escapes the repository"
                    )
                    self.assertTrue(target.exists(), "Link target does not exist")
                    if url.fragment and target.suffix.lower() == ".md":
                        self.assertIn(
                            unquote(url.fragment),
                            anchors(target.read_text(encoding="utf-8")),
                        )

    def test_privacy(self):
        files = tracked_files()
        self.assertTrue(files, "Stage files before running repository tests")
        for index, path in enumerate(files, 1):
            relative = path.relative_to(ROOT).as_posix()
            content = path.read_text(encoding="utf-8")
            for number, line in enumerate([relative, *content.splitlines()]):
                for label, pattern in PRIVACY.items():
                    # Do not print matching text (it may contain a credential).
                    if pattern.search(line):
                        self.fail(f"{label} in tracked file #{index}, line {number}")


if __name__ == "__main__":
    unittest.main()
