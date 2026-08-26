#!/usr/bin/env python3
"""Part of the human-web-design Agent Skill. Standard library only, Python 3.9+.

Reports findings, never rewrites files. Exit codes: 0 clean, 1 findings, 2 usage error.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

DEFAULT_EXTENSIONS = (
    ".html",
    ".htm",
    ".jsx",
    ".tsx",
    ".js",
    ".ts",
    ".mjs",
    ".cjs",
    ".vue",
    ".svelte",
    ".astro",
    ".md",
    ".mdx",
    ".css",
    ".scss",
    ".json",
)

DEFAULT_EXCLUDES = (
    ".git",
    "node_modules",
    "dist",
    "build",
    "out",
    ".next",
    ".nuxt",
    ".svelte-kit",
    "vendor",
    "coverage",
    "__pycache__",
    ".venv",
    "venv",
    ".cache",
    "public/assets",
)

SUPPRESSION_RE = re.compile(
    r"human-web-design:\s*allow\s+(?P<code>[A-Za-z0-9_.*-]+)\s*(?:\u2014|--|-|:)\s*(?P<reason>\S.*)"
)

MAX_FILE_BYTES = 2_000_000


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    col: int
    code: str
    message: str
    excerpt: str = ""

    def as_text(self) -> str:
        base = f"{self.path}:{self.line}:{self.col}  {self.code}  {self.message}"
        return f"{base}\n    {self.excerpt.strip()}" if self.excerpt.strip() else base

    def as_dict(self) -> dict:
        return {
            "path": self.path,
            "line": self.line,
            "column": self.col,
            "code": self.code,
            "message": self.message,
            "excerpt": self.excerpt.strip(),
        }


@dataclass(frozen=True)
class Segment:
    """A stretch of human-facing text with its position in the file."""

    text: str
    line: int
    col: int
    kind: str = "prose"  # "prose" (markdown text, JSX text nodes) or "string" (literals)


def build_parser(description: str, epilog: str = "") -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=description,
        epilog=epilog,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "paths", nargs="*", default=["."], help="files or directories to scan (default: .)"
    )
    parser.add_argument(
        "--ext", help="comma separated extensions to scan, overrides the default set"
    )
    parser.add_argument(
        "--exclude", help="comma separated directory names to skip, added to the defaults"
    )
    parser.add_argument("--format", choices=("text", "json"), default="text", help="output format")
    parser.add_argument(
        "--max-findings", type=int, default=0, help="stop after N findings (0 = no limit)"
    )
    parser.add_argument("--quiet", action="store_true", help="print findings only, no summary")
    parser.add_argument(
        "--html", metavar="PATH", help="also write a self-contained HTML report to PATH"
    )
    parser.add_argument("--code", help="comma separated rule codes to keep, e.g. punct.ui-period")
    return parser


def resolve_extensions(raw: str | None) -> tuple[str, ...]:
    if not raw:
        return DEFAULT_EXTENSIONS
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    return tuple(p if p.startswith(".") else "." + p for p in parts)


def resolve_excludes(raw: str | None) -> tuple[str, ...]:
    extra = tuple(p.strip() for p in raw.split(",")) if raw else ()
    return DEFAULT_EXCLUDES + tuple(p for p in extra if p)


def iter_files(
    paths: Iterable[str], extensions: tuple[str, ...], excludes: tuple[str, ...]
) -> Iterator[str]:
    seen: set[str] = set()
    for raw in paths:
        if os.path.isfile(raw):
            if raw not in seen:
                seen.add(raw)
                yield raw
            continue
        if not os.path.isdir(raw):
            print(f"warning: no such file or directory: {raw}", file=sys.stderr)
            continue
        for root, dirs, files in os.walk(raw):
            dirs[:] = sorted(d for d in dirs if d not in excludes and not d.startswith("."))
            for name in sorted(files):
                if not name.endswith(extensions):
                    continue
                path = os.path.join(root, name)
                if path in seen:
                    continue
                try:
                    if os.path.getsize(path) > MAX_FILE_BYTES:
                        continue
                except OSError:
                    continue
                seen.add(path)
                yield path


def read_lines(path: str) -> list[str] | None:
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read().splitlines()
    except (UnicodeDecodeError, OSError):
        return None


def suppressed(lines: list[str], line_no: int, code: str) -> bool:
    """True when the finding carries an inline, justified suppression."""
    candidates = [lines[line_no - 1]]
    if line_no >= 2:
        candidates.append(lines[line_no - 2])
    for candidate in candidates:
        for match in SUPPRESSION_RE.finditer(candidate):
            allowed = match.group("code")
            if allowed in ("*", code) or (allowed.endswith(".*") and code.startswith(allowed[:-1])):
                return True
    return False


def code_fence_mask(lines: list[str]) -> list[bool]:
    """Mark lines that sit inside a fenced code block (markdown)."""
    inside = False
    mask: list[bool] = []
    for line in lines:
        if line.lstrip().startswith("```"):
            inside = not inside
            mask.append(True)
            continue
        mask.append(inside)
    return mask


JSX_TEXT_RE = re.compile(r">([^<>{}\n]{2,})<")
STRING_RE = re.compile(r"""(['"])((?:(?!\1)[^\\\n]|\\.){4,})\1""")
WORDY_RE = re.compile(r"[A-Za-z\u0400-\u04FF]{2,}")


def prose_segments(path: str, lines: list[str]) -> list[Segment]:
    """Extract human-facing text: markdown prose, JSX text nodes, and string literals."""
    segments: list[Segment] = []
    is_markdown = path.endswith((".md", ".mdx"))
    fenced = code_fence_mask(lines) if is_markdown else [False] * len(lines)

    for index, line in enumerate(lines, start=1):
        if is_markdown:
            if fenced[index - 1] or line.lstrip().startswith("    "):
                continue
            stripped = line.strip()
            if stripped and not stripped.startswith(("|", "<!--")):
                # inline code spans quote examples; blank them out, keeping offsets
                masked = re.sub(r"`[^`]*`", lambda m: " " * len(m.group(0)), line)
                segments.append(Segment(masked, index, 1, "prose"))
            continue

        stripped = line.strip()
        if (
            stripped
            and "<" not in stripped
            and ">" not in stripped
            and "{" not in stripped
            and "}" not in stripped
            and not stripped.startswith(("//", "*", "/*", "#", "import ", "export "))
            and " " in stripped
            and WORDY_RE.search(stripped)
            and stripped.count('"') % 2 == 0
            and "'" not in stripped.replace("\u2019", "")
            and not stripped.endswith((";", ",", "(", "=", ":"))
        ):
            segments.append(Segment(stripped, index, line.index(stripped[0]) + 1, "prose"))

        for match in JSX_TEXT_RE.finditer(line):
            text = match.group(1)
            if WORDY_RE.search(text):
                segments.append(Segment(text, index, match.start(1) + 1, "prose"))
        for match in STRING_RE.finditer(line):
            text = match.group(2)
            if (
                " " in text
                and WORDY_RE.search(text)
                and not text.startswith(("http", "/", "./", "@"))
            ):
                segments.append(Segment(text, index, match.start(2) + 1, "string"))
    return segments


HTML_STYLE = """
  :root { color-scheme: light; }
  * { box-sizing: border-box; }
  body { margin: 0; background: #f4f1ec; color: #2b2723;
         /* deliberate stack: IBM Plex is the repository's own type choice, with a
            monospace fallback so code excerpts stay aligned if it is unavailable */
         font-family: "IBM Plex Sans", "Segoe UI", sans-serif; }
  main { max-width: 66rem; margin: 0 auto; padding: 3rem 1.5rem 5rem; }
  h1 { font-size: 1.5rem; letter-spacing: -0.01em; margin: 0 0 0.35rem; }
  .meta { color: #6f675e; font-size: 0.9rem; margin: 0 0 2.5rem; }
  .verdict { display: inline-block; padding: 0.2rem 0.6rem; border-radius: 3px;
             font-size: 0.8rem; letter-spacing: 0.04em; text-transform: uppercase; }
  .verdict.findings { background: #fbe3d7; color: #8f3510; }
  .verdict.clean { background: #dcecdf; color: #1f6b3a; }
  h2 { font-size: 0.95rem; font-weight: 600; margin: 2.25rem 0 0.6rem;
       font-family: "IBM Plex Mono", ui-monospace, monospace; color: #171512; }
  table { width: 100%; border-collapse: collapse; background: #fffdf9;
          border: 1px solid #ded7cc; border-radius: 8px; overflow: hidden; }
  th, td { text-align: left; padding: 0.6rem 0.8rem; border-bottom: 1px solid #efe9e0;
           vertical-align: top; font-size: 0.88rem; }
  th { background: #f7f4ef; font-weight: 600; color: #6f675e; }
  tr:last-child td { border-bottom: 0; }
  td.pos, td.code { font-family: "IBM Plex Mono", ui-monospace, monospace; white-space: nowrap; }
  td.code { color: #b8420f; }
  pre { margin: 0.35rem 0 0; font-family: "IBM Plex Mono", ui-monospace, monospace;
        font-size: 0.82rem; color: #6f675e; white-space: pre-wrap; }
  footer { margin-top: 3rem; color: #6f675e; font-size: 0.85rem; }
"""


def write_html_report(path: str, findings: list[Finding], scanned: int, tool: str) -> None:
    """Write a self-contained HTML report. No assets, no scripts, no network."""
    import collections
    import datetime

    grouped: collections.OrderedDict[str, list[Finding]] = collections.OrderedDict()
    for finding in findings:
        grouped.setdefault(finding.path, []).append(finding)

    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    if findings:
        verdict = f'<span class="verdict findings">{len(findings)} finding(s)</span>'
    else:
        verdict = '<span class="verdict clean">clean</span>'

    rows = []
    for file_path, items in grouped.items():
        body = "\n".join(
            "<tr>"
            f'<td class="pos">{f.line}:{f.col}</td>'
            f'<td class="code">{html.escape(f.code)}</td>'
            f"<td>{html.escape(f.message)}"
            + (f"<pre>{html.escape(f.excerpt.strip())}</pre>" if f.excerpt.strip() else "")
            + "</td></tr>"
            for f in items
        )
        rows.append(
            f"<h2>{html.escape(file_path)}</h2>\n"
            "<table><thead><tr><th>Line</th><th>Rule</th><th>Finding</th></tr></thead>"
            f"<tbody>\n{body}\n</tbody></table>"
        )

    if not rows:
        rows.append("<p>No findings. Nothing here needs a decision.</p>")

    document = (
        "<!doctype html>\n"
        '<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{html.escape(tool)} report</title>"
        f"<style>{HTML_STYLE}</style></head><body><main>"
        f"<h1>{html.escape(tool)}</h1>"
        f'<p class="meta">{verdict} across {scanned} file(s) scanned, {stamp}</p>'
        + "\n".join(rows)
        + "<footer>A finding is a question, not a verdict. Keep the pattern and record the reason "
        "on the line when it is the right answer, or rewrite it.</footer>"
        "</main></body></html>\n"
    )

    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(document)


def report(findings: list[Finding], scanned: int, args: argparse.Namespace, tool: str) -> int:
    wanted = getattr(args, "code", None)
    if wanted:
        keep = {c.strip() for c in wanted.split(",") if c.strip()}
        findings = [f for f in findings if f.code in keep]
    if args.max_findings and len(findings) > args.max_findings:
        findings = findings[: args.max_findings]

    if getattr(args, "html", None):
        write_html_report(args.html, findings, scanned, tool)

    if args.format == "json":
        payload = {
            "tool": tool,
            "files_scanned": scanned,
            "finding_count": len(findings),
            "findings": [f.as_dict() for f in findings],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        for finding in findings:
            print(finding.as_text())
        if not args.quiet:
            if findings:
                print(f"\n{tool}: {len(findings)} finding(s) across {scanned} file(s).")
                print("Each finding is a question, not a verdict. Justify or rewrite.")
            else:
                print(f"{tool}: clean ({scanned} file(s) scanned).")
        if getattr(args, "html", None) and not args.quiet:
            print(f"HTML report: {args.html}")
    return 1 if findings else 0


def joined_text(lines: list[str]) -> tuple[str, list[int]]:
    """The file as one string, plus the offset at which each line starts."""
    text = "\n".join(lines)
    offsets: list[int] = []
    cursor = 0
    for line in lines:
        offsets.append(cursor)
        cursor += len(line) + 1
    return text, offsets


def offset_to_position(offsets: list[int], offset: int) -> tuple[int, int]:
    """Translate a string offset into a 1-based (line, column) pair."""
    import bisect

    index = bisect.bisect_right(offsets, offset) - 1
    index = max(index, 0)
    return index + 1, offset - offsets[index] + 1


TOOL = "audit-ai-slop"

DESCRIPTION = """Report the visual and verbal patterns that AI web output reaches for
by default: violet gradients, ambient glow, glassmorphism on static surfaces, badge
and card repetition, emoji used as an icon system, unverifiable metrics, and generic
marketing phrasing.

None of these is banned. The script asks one question per hit: what made this the
right choice here? Answer it in the PR, or apply the repair in
references/anti-slop-patterns.md.
"""

EPILOG = """examples:
  audit-ai-slop.py src/
  audit-ai-slop.py . --format json --max-findings 50

suppress a justified hit inline:
  {/* human-web-design: allow slop.gradient - brand gradient from the 2024 identity */}
"""

PHRASES = {
    "unlock your potential": "aspiration filler: name what the reader can do that they could not before",
    "elevate your": "aspiration filler: state the concrete improvement",
    "empower your team": "aspiration filler: describe the mechanism",
    "transform the way you": "aspiration filler: say what changes, specifically",
    "take it to the next level": "aspiration filler",
    "supercharge": "aspiration filler",
    "next generation": "category inflation: describe the behaviour instead",
    "next-generation": "category inflation: describe the behaviour instead",
    "cutting edge": "category inflation",
    "cutting-edge": "category inflation",
    "state of the art": "category inflation",
    "game changing": "category inflation",
    "game-changer": "category inflation",
    "revolutioniz": "category inflation",
    "revolutionis": "category inflation",
    "world class": "category inflation",
    "world-class": "category inflation",
    "industry leading": "category inflation",
    "industry-leading": "category inflation",
    "built for the future": "category inflation",
    "everything you need": "empty completeness: list what it actually does",
    "all-in-one": "empty completeness",
    "one platform for all": "empty completeness",
    "more than just": "hedged contrast: say what it is",
    "it's not just": "hedged contrast: say what it is",
    "powerful yet simple": "hedged contrast",
    "simple yet powerful": "hedged contrast",
    "seamlessly": "effort erasure: describe the integration",
    "effortlessly": "effort erasure",
    "automagically": "effort erasure",
    "with just one click": "effort erasure: if it is one click, show it",
    "leveraging ai": "vague mechanism: say what the model does",
    "ai-powered": "vague mechanism: say what the model does",
    "ai powered": "vague mechanism: say what the model does",
    "powered by ai": "vague mechanism: say what the model does",
    "ai-driven": "vague mechanism",
    "intelligent automation": "vague mechanism",
    "advanced algorithms": "vague mechanism",
    "smart technology": "vague mechanism",
    "boost your productivity": "generic benefit claim",
    "trusted by thousands": "unverifiable claim: name the customers or drop the line",
    "loved by developers": "unverifiable claim",
    "not just a": "hedged contrast: name the thing it is",
    "not just another": "hedged contrast: name the thing it is",
    "in today's fast-paced": "scene setting: start at the point",
    "in today's digital": "scene setting: start at the point",
    "harness the power": "aspiration filler: name the capability",
    "unlock the power": "aspiration filler: name the capability",
    "say goodbye to": "ad voice: describe the new behaviour instead",
    "welcome to the future": "ad voice",
    "the future of": "ad voice: describe what it does today",
    "meticulously crafted": "self-praise: show the detail instead",
    "carefully crafted": "self-praise: show the detail instead",
    "robust and scalable": "spec filler: give the number that matters",
    "enterprise grade": "spec filler: name the control or certification",
    "enterprise-grade": "spec filler: name the control or certification",
    "lightning fast": "speed claim without a number",
    "lightning-fast": "speed claim without a number",
    "blazing fast": "speed claim without a number",
    "at its core": "essay filler",
    "delve into": "essay filler",
}

GRADIENT_CLASS_RE = re.compile(
    r"\bfrom-(?:violet|purple|fuchsia|indigo|blue)-\d{3}\b[^\"'\n]*\bto-(?:blue|purple|violet|indigo|pink|cyan)-\d{3}\b"
)
GRADIENT_CSS_RE = re.compile(r"linear-gradient\([^)]*(#[0-9a-fA-F]{6}|rgb|hsl)[^)]*\)")
PURPLE_HEX_RE = re.compile(
    r"#(?:6|7|8|9)[0-9a-f](?:2|3|4|5)[0-9a-f](?:e|f)[0-9a-f]\b", re.IGNORECASE
)
GLOW_RE = re.compile(
    r"\b(?:blur-3xl|blur-\[\d{3,}px\]|drop-shadow-\[0_0_|shadow-\[0_0_)", re.IGNORECASE
)
GLASS_RE = re.compile(r"\bbackdrop-blur(?:-\w+)?\b")
BADGE_RE = re.compile(r"\brounded-full\b[^\"'\n]*\b(?:px-\d|py-\d)", re.IGNORECASE)
ICON_SQUARE_RE = re.compile(
    r"\b(?:h|size)-1[0-2]\b[^\"'\n]*\brounded-(?:lg|xl|2xl)\b[^\"'\n]*\bbg-"
)
CARD_CLASS_RE = re.compile(r"\brounded-(?:lg|xl|2xl|3xl)\b[^\"'\n]*\b(?:border|shadow|bg-)")
FAKE_METRIC_RE = re.compile(
    r"(\b\d[\d,.]*\s?[kKmM]?\+?\s*(?:customers|users|teams|companies|developers|downloads|businesses)\b"
    r"|\b99\.9+\s?%\s*(?:uptime|reliability)?\b"
    r"|\btrusted by\s+[\d\w,\s]{1,20}(?:teams|companies|users|developers)\b"
    r"|\b\d[\d.]*x\s+(?:faster|better|more|productive)\b)",
    re.IGNORECASE,
)
EMOJI_RE = re.compile(
    "[\U0001f300-\U0001faff\U00002600-\U000027bf\U0001f1e6-\U0001f1ff\u2b00-\u2bff\ufe0f]"
)
LOREM_RE = re.compile(r"\blorem ipsum\b", re.IGNORECASE)
GRADIENT_TEXT_RE = re.compile(
    r"\bbg-clip-text\b[^\"'\n]*\btext-transparent\b"
    r"|\btext-transparent\b[^\"'\n]*\bbg-clip-text\b"
    r"|background-clip\s*:\s*text"
)
STATUS_DOT_RE = re.compile(
    r"\banimate-pulse\b[^\"'\n]*\brounded-full\b|\brounded-full\b[^\"'\n]*\banimate-pulse\b"
)
LEFT_BORDER_RE = re.compile(r"\bborder-l-[248]\b")
PASTEL_TILE_RE = re.compile(
    r"\brounded-(?:lg|xl|2xl|3xl)\b[^\"'\n]*\bbg-(?:violet|indigo|purple|blue|sky|emerald|teal|amber|rose)-(?:50|100)\b"
)
OVER_ROUND_RE = re.compile(r"\brounded-(?:3xl|\[(?:1\.[5-9]|[2-9])\d*rem\])\b")
BIG_SHADOW_RE = re.compile(r"\bshadow-2xl\b")
KICKER_RE = re.compile(
    r"\buppercase\b[^\"'\n]*\btracking-(?:wider|widest)\b|\btracking-(?:wider|widest)\b[^\"'\n]*\buppercase\b"
)
SECTION_NUMBER_RE = re.compile(r">\s*(0[1-9])\s*<|^\s*(0[1-9])\s*$")


def check_copy(path: str, lines: list[str], segments: list[Segment]) -> list[Finding]:
    findings: list[Finding] = []

    def add(seg: Segment, offset: int, code: str, message: str) -> None:
        if suppressed(lines, seg.line, code):
            return
        findings.append(Finding(path, seg.line, seg.col + offset, code, message, seg.text))

    ordered = sorted(PHRASES.items(), key=lambda item: -len(item[0]))
    for seg in segments:
        lowered = seg.text.lower()
        claimed: list[tuple[int, int]] = []
        for phrase, why in ordered:
            index = lowered.find(phrase)
            if index < 0:
                continue
            end = index + len(phrase)
            # the longest phrase wins: a shorter one inside it says the same thing twice
            if any(start <= index and end <= stop for start, stop in claimed):
                continue
            claimed.append((index, end))
            add(seg, index, "slop.phrase", f"'{phrase}': {why}")
        for match in FAKE_METRIC_RE.finditer(seg.text):
            add(
                seg,
                match.start(),
                "slop.metric",
                f"claim '{match.group(0).strip()}': ship it only if it is measured and current",
            )
        for match in LOREM_RE.finditer(seg.text):
            add(seg, match.start(), "slop.placeholder", "placeholder copy left in the page")
        if seg.kind == "prose":
            for match in EMOJI_RE.finditer(seg.text):
                add(
                    seg,
                    match.start(),
                    "slop.emoji",
                    "emoji in UI text: use a real icon family, or nothing",
                )
    return findings


def check_visuals(path: str, lines: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    card_classes: dict[str, list[int]] = {}

    def add(line_no: int, col: int, code: str, message: str, excerpt: str) -> None:
        if suppressed(lines, line_no, code):
            return
        findings.append(Finding(path, line_no, col, code, message, excerpt))

    numbered: list[tuple[int, int]] = []

    for line_no, line in enumerate(lines, start=1):
        match = SECTION_NUMBER_RE.search(line)
        if match:
            numbered.append((line_no, match.start() + 1))
        for match in GRADIENT_CLASS_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.gradient",
                "violet/blue gradient: the default AI accent, so justify it or source colour from the brand",
                line,
            )
        for match in GRADIENT_CSS_RE.finditer(line):
            if PURPLE_HEX_RE.search(match.group(0)):
                add(
                    line_no,
                    match.start() + 1,
                    "slop.gradient",
                    "purple gradient in CSS: check the colour comes from the brand, not from habit",
                    line,
                )
        for match in GLOW_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.glow",
                "ambient glow or heavy blur: what emits this light? if nothing, the composition needs the work",
                line,
            )
        for match in GLASS_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.glass",
                "backdrop blur: keep it where a real layer floats over real content",
                line,
            )
        for match in ICON_SQUARE_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.icon-square",
                "icon in a rounded square: try the icon alone, a number, or nothing",
                line,
            )
        if BADGE_RE.search(line) and re.search(r"\b(?:New|Beta|AI|Pro|Coming soon)\b", line):
            match = BADGE_RE.search(line)
            add(
                line_no,
                match.start() + 1,
                "slop.badge",
                "decorative badge near a headline: keep one, only if it carries status the reader acts on",
                line,
            )

        for match in GRADIENT_TEXT_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.gradient-text",
                "gradient-clipped headline: a headline earns attention through words, scale, and space",
                line,
            )
        for match in STATUS_DOT_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.status-dot",
                "pulsing dot: animate it only when it reports live state the reader acts on",
                line,
            )
        for match in LEFT_BORDER_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.left-border",
                "coloured left-border callout: one aside per page at most, the rest is body text",
                line,
            )
        for match in PASTEL_TILE_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.pastel-tile",
                "pastel icon tile: the tint carries no meaning, try the icon alone on the page surface",
                line,
            )
        for match in OVER_ROUND_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.over-round",
                "very large corner radius: pick one radius scale and keep cards on it",
                line,
            )
        for match in BIG_SHADOW_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.big-shadow",
                "oversized shadow: elevation should match how far the surface actually floats",
                line,
            )
        for match in KICKER_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "slop.kicker",
                "uppercase tracked kicker above a heading: keep it when it names a real section, "
                "not as decoration on every block",
                line,
            )

        for match in CARD_CLASS_RE.finditer(line):
            key = re.sub(r"\s+", " ", match.group(0)).strip()
            # a card shell is a radius plus surface plus spacing; two tokens is an icon tile
            if len(key.split()) >= 3:
                card_classes.setdefault(key, []).append(line_no)

    if len(numbered) >= 3:
        line_no, col = numbered[0]
        if not suppressed(lines, line_no, "slop.section-number"):
            findings.append(
                Finding(
                    path,
                    line_no,
                    col,
                    "slop.section-number",
                    f"{len(numbered)} sections numbered 01/02/03 (lines "
                    f"{', '.join(str(n) for n, _ in numbered[:6])}): number steps the reader follows, "
                    "not sections they scroll past",
                    lines[line_no - 1],
                )
            )

    for key, occurrences in card_classes.items():
        if len(occurrences) >= 3:
            line_no = occurrences[0]
            if suppressed(lines, line_no, "slop.card-wall"):
                continue
            findings.append(
                Finding(
                    path,
                    line_no,
                    1,
                    "slop.card-wall",
                    f"{len(occurrences)} identical card shells in this file (lines "
                    f"{', '.join(str(n) for n in occurrences[:6])}): are the items peers, or is this a list or a table?",
                    key,
                )
            )
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = build_parser(DESCRIPTION, EPILOG)
    args = parser.parse_args(argv)
    paths = args.paths or ["."]
    extensions = resolve_extensions(args.ext)
    excludes = resolve_excludes(args.exclude)

    findings: list[Finding] = []
    scanned = 0
    for path in iter_files(paths, extensions, excludes):
        lines = read_lines(path)
        if lines is None:
            continue
        scanned += 1
        findings.extend(check_copy(path, lines, prose_segments(path, lines)))
        findings.extend(check_visuals(path, lines))

    findings.sort(key=lambda f: (f.path, f.line, f.col, f.code))
    return report(findings, scanned, args, TOOL)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(2)
