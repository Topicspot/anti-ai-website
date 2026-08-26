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


TOOL = "audit-punctuation"

DESCRIPTION = """Report punctuation habits that mark machine-written web copy.

Checks em dashes, en dashes used as separators, decorative separator characters,
scare quotes, straight quotes and apostrophes in prose, exclamation pile-ups, and
terminal periods on short UI strings.

It never rewrites anything. Every hit is a candidate for a rewrite, not a verdict:
split the sentence or cut the weaker half instead of swapping the character.
"""

EPILOG = """examples:
  audit-punctuation.py src/
  audit-punctuation.py app components --format json
  audit-punctuation.py . --ext .tsx,.mdx --exclude stories

suppress a justified hit inline:
  // human-web-design: allow punct.em-dash - quoting the author's original text
"""

EN_DASH_SEPARATOR_RE = re.compile(r"\s\u2013\s|\u2013\s(?=[A-Za-z\u0400-\u04FF])")
SEPARATOR_RE = re.compile(r"\s([\u2022\u00b7\u2192|/])\s")
SCARE_QUOTE_RE = re.compile(r'"[A-Za-z\u0400-\u04FF][^"\n]{0,24}"')
STRAIGHT_APOSTROPHE_RE = re.compile(r"[A-Za-z\u0400-\u04FF]'[A-Za-z\u0400-\u04FF]")
ELLIPSIS_RE = re.compile(r"\.\.\.|\u2026")

# display surfaces: the tags and component names whose text a reader sees as a label,
# a heading, or a button rather than as a paragraph
OPEN_TAG_RE = re.compile(r"<([A-Za-z][A-Za-z0-9]*)(?:\s[^<>]*?)?>")
# text in these behaves as display copy: a period is wrong at any length
DISPLAY_TAGS = re.compile(
    r"^(?:h[1-6]|button|a|dt|th|summary|nav|"
    r"[A-Z][A-Za-z0-9]*(?:Heading|Title|Subtitle|Headline|Label|Badge|Chip|Pill|Tab|"
    r"Button|Cta|CTA|Eyebrow|Kicker|Caption|Tooltip|MenuItem|NavLink|Link|Price|Nav))$",
    re.IGNORECASE if False else 0,
)
# text in these may be a real sentence, so only short strings are labels
BODY_TAGS = frozenset(
    [
        "p",
        "span",
        "strong",
        "em",
        "li",
        "option",
        "caption",
        "figcaption",
        "td",
        "label",
        "small",
        "blockquote",
        "div",
    ]
)
# one visual line of a heading: the fragments a split headline is written as
FRAGMENT_RE = re.compile(r"[^<>{}\n]{2,120}")
UI_ATTRIBUTE_RE = re.compile(
    r"\b(aria-label|title|placeholder|label|heading|headline|subtitle|subheading|"
    r"eyebrow|kicker|caption|cta|ctaText|ctaLabel|buttonText|buttonLabel|linkText|"
    r"badge|tooltip|tag|alt)"
    r"[\"']?\s*[=:]\s*(['\"])([^'\"\n]{2,160})\2"  # the key is quoted in JSON
)
SENTENCE_END_RE = re.compile(r"[.!?]\s+[A-Z\u0400-\u042f]")
INNER_TAG_RE = re.compile(r"<[^<>]*>")
SENTENCE_WORDS = 7


def strip_tags(text: str) -> str:
    return re.sub(r"\s+", " ", INNER_TAG_RE.sub(" ", text)).strip()


def is_ui_label(text: str, display: bool = False) -> bool:
    """Short display copy that a period does not belong on.

    `display` marks text that already sits in a heading, button, label, or other
    display surface. Length stops mattering there: a headline is a headline at
    three words or at fifteen, and it still takes no terminal period. Elsewhere
    the length ceiling keeps ordinary body sentences out of the report.
    """
    stripped = re.sub(r"\s+", " ", text).strip().strip('\u201c\u201d"\u2019')
    if not re.search(r"[^\W\d_]", stripped, re.UNICODE):
        return False  # punctuation only, such as a decorative full stop in its own span
    if not stripped.endswith(".") or stripped.endswith(("..", "etc.", "e.g.", "i.e.")):
        return False
    if re.search(r"\b[A-Za-z]\.$", stripped) and len(stripped) <= 4:
        return False  # an initial or an abbreviation such as "J." keeps its period
    if SENTENCE_END_RE.search(stripped):
        return False  # more than one sentence: this is body copy, not a label
    if display:
        return True
    return len(stripped.split()) <= SENTENCE_WORDS


def check_segments(path: str, lines: list[str], segments: list[Segment]) -> list[Finding]:
    findings: list[Finding] = []

    def add(seg: Segment, offset: int, code: str, message: str) -> None:
        if suppressed(lines, seg.line, code):
            return
        findings.append(Finding(path, seg.line, seg.col + offset, code, message, seg.text))

    for seg in segments:
        text = seg.text

        for index, char in enumerate(text):
            if char == "\u2014":
                add(
                    seg,
                    index,
                    "punct.em-dash",
                    "em dash: split the sentence or cut the weaker half instead of swapping the character",
                )

        for match in EN_DASH_SEPARATOR_RE.finditer(text):
            add(
                seg,
                match.start(),
                "punct.en-dash",
                "en dash used as a separator: keep it for ranges, rewrite the sentence here",
            )

        for match in SEPARATOR_RE.finditer(text):
            if match.group(1) == "/" and seg.kind == "string":
                continue
            add(
                seg,
                match.start(1),
                "punct.separator",
                f"decorative separator {match.group(1)!r} in copy: use two elements and real spacing",
            )

        if seg.kind == "prose":
            for match in SCARE_QUOTE_RE.finditer(text):
                add(
                    seg,
                    match.start(),
                    "punct.scare-quote",
                    "quotation marks around an ordinary word read as apologetic: commit to the word or cut it",
                )
            if not path.endswith((".md", ".mdx")):
                for match in STRAIGHT_APOSTROPHE_RE.finditer(text):
                    add(
                        seg,
                        match.start() + 1,
                        "punct.straight-apostrophe",
                        "straight apostrophe in rendered copy: use the typographic apostrophe",
                    )
            for match in ELLIPSIS_RE.finditer(text):
                add(
                    seg,
                    match.start(),
                    "punct.ellipsis",
                    "ellipsis in copy usually marks an unfinished sentence: keep it for truncation only",
                )

        exclamations = text.count("!")
        if exclamations >= 2 and seg.kind == "prose":
            add(
                seg,
                text.index("!"),
                "punct.exclamation",
                f"{exclamations} exclamation marks in one line: at most one per page, in something a person says",
            )

    return findings


def check_ui_strings(path: str, lines: list[str]) -> list[Finding]:
    """Terminal periods on display copy, recursively across every visible string.

    Three passes, because real sites hide their copy in all three places: inside
    display elements, in bare text nodes (how a split headline is written), and in
    attributes and content files (JSON, locale files, page data).
    """
    findings: list[Finding] = []
    seen: set[tuple[int, int]] = set()

    def add(line_no: int, col: int, code: str, message: str, excerpt: str) -> None:
        if (line_no, col) in seen or suppressed(lines, line_no, code):
            return
        seen.add((line_no, col))
        findings.append(Finding(path, line_no, col, code, message, excerpt))

    if not path.endswith((".css", ".scss")):
        scan_lines = lines
        if path.endswith((".md", ".mdx")):
            # fenced blocks quote bad markup on purpose, so blank them out
            fenced = code_fence_mask(lines)
            scan_lines = ["" if fenced[i] else line for i, line in enumerate(lines)]
        text_blob, offsets = joined_text(scan_lines)

        # every opening tag in turn, so nesting never hides the element inside it
        for match in OPEN_TAG_RE.finditer(text_blob):
            tag = match.group(1)
            display = bool(DISPLAY_TAGS.match(tag))
            if not display and tag.lower() not in BODY_TAGS:
                continue
            close = text_blob.find(f"</{tag}>", match.end())
            if close == -1 or close - match.end() > 600:
                continue
            inner = text_blob[match.end() : close]
            inner_start = match.end()
            flat = strip_tags(inner)
            if "{" in flat or "}" in flat:
                continue  # an expression, not literal copy
            element_line = 0
            if is_ui_label(flat, display=display):
                offset = inner_start + len(inner.rstrip()) - 1
                line_no, col = offset_to_position(offsets, max(inner_start, offset))
                element_line = line_no
                add(
                    line_no,
                    col,
                    "punct.ui-period",
                    f"<{tag}> copy ends with a period: display and short UI copy take none",
                    flat,
                )

            if not display or ("\n" not in inner and "<" not in inner):
                continue
            # a headline split across lines or <br> carries no period on any line
            for fragment in FRAGMENT_RE.finditer(inner):
                piece = fragment.group(0)
                if "{" in piece or "}" in piece or not is_ui_label(piece, display=True):
                    continue
                line_no, col = offset_to_position(offsets, inner_start + fragment.start())
                if line_no == element_line:
                    continue  # already reported as the element's own copy
                add(
                    line_no,
                    col,
                    "punct.ui-period",
                    f"this line of the <{tag}> ends with a period: no line of a display "
                    "heading carries one",
                    piece.strip(),
                )

    if path.endswith((".md", ".mdx")):
        for line_no, line in enumerate(lines, start=1):
            heading = re.match(r"\s{0,3}(#{1,6})\s+(.+?)\s*$", line)
            if heading and is_ui_label(heading.group(2), display=True):
                add(
                    line_no,
                    line.index(heading.group(2)) + 1,
                    "punct.ui-period",
                    "heading ends with a period: a heading is a label, not a sentence",
                    heading.group(2),
                )

    for line_no, line in enumerate(lines, start=1):
        for match in UI_ATTRIBUTE_RE.finditer(line):
            key, text = match.group(1), match.group(3)
            if is_ui_label(text, display=True):
                add(
                    line_no,
                    match.start(3) + 1,
                    "punct.ui-period",
                    f"{key} ends with a period: short UI copy takes none",
                    text,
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
        findings.extend(check_segments(path, lines, prose_segments(path, lines)))
        findings.extend(check_ui_strings(path, lines))

    findings.sort(key=lambda f: (f.path, f.line, f.col, f.code))
    return report(findings, scanned, args, TOOL)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(2)
