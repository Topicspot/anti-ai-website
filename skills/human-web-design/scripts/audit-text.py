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


TOOL = "audit-text"

DESCRIPTION = """Report typography decisions that were probably never made.

Checks for default font stacks (Arial, Roboto, Inter, Open Sans, Lato, Poppins,
Montserrat, bare system stacks), font imports of those families, opacity-based body
text, and pages that never declare a family at all.

A hit means "was this chosen?", not "this is wrong". A brand that specifies Inter
keeps Inter, with a suppression comment saying so.
"""

EPILOG = """examples:
  audit-text.py src/
  audit-text.py . --format json
  audit-text.py app --ext .css,.scss,.tsx

suppress a justified hit inline:
  /* human-web-design: allow type.default-font - brand guideline requires Roboto */
"""

DEFAULT_FAMILIES = (
    "arial",
    "helvetica",
    "helvetica neue",
    "roboto",
    "inter",
    "open sans",
    "lato",
    "poppins",
    "montserrat",
    "nunito",
    "source sans pro",
    "segoe ui",
    "space grotesk",
    "manrope",
    "dm sans",
    "plus jakarta sans",
    "outfit",
)
SYSTEM_TOKENS = ("system-ui", "-apple-system", "blinkmacsystemfont", "sans-serif")

FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;{}\n]+)", re.IGNORECASE)
TAILWIND_FONT_RE = re.compile(
    r"\b(?:font(?:Family)?)\s*[:=]\s*[\[\('\"]([^\]\)\n]{3,120})", re.IGNORECASE
)
CLASS_FONT_RE = re.compile(
    r"\bfont-(inter|roboto|arial|lato|poppins|montserrat|opensans|manrope|outfit|grotesk)\b",
    re.IGNORECASE,
)
SERIF_ITALIC_RE = re.compile(r"\bfont-serif\b[^\"'\n]*\bitalic\b|\bitalic\b[^\"'\n]*\bfont-serif\b")
GOOGLE_FONT_RE = re.compile(
    r"(?:fonts\.googleapis\.com/css2?\?family=|next/font/google['\"]?[^\n]*\{\s*)([A-Za-z_+ ]{3,40})",
)
NEXT_FONT_IMPORT_RE = re.compile(r"import\s*\{([^}]+)\}\s*from\s*['\"]next/font/google['\"]")
FAINT_TEXT_RE = re.compile(r"\btext-(?:gray|slate|zinc|neutral|stone)-(?:300|400)\b")
OPACITY_TEXT_RE = re.compile(r"\btext-(?:white|black)/(?:[1-5]?[0-9])\b")


def normalise(name: str) -> str:
    return name.strip().strip("'\"").replace("_", " ").replace("+", " ").strip().lower()


def check_file(path: str, lines: list[str], state: dict) -> list[Finding]:
    findings: list[Finding] = []

    def add(line_no: int, col: int, code: str, message: str, excerpt: str) -> None:
        if suppressed(lines, line_no, code):
            return
        findings.append(Finding(path, line_no, col, code, message, excerpt))

    for line_no, line in enumerate(lines, start=1):
        for match in FONT_FAMILY_RE.finditer(line):
            stack = match.group(1)
            state["declared"] = True
            families = [normalise(part) for part in stack.split(",") if part.strip()]
            if all(f.startswith("var(") for f in families if f):
                continue  # the stack is a token; the decision lives where the token is defined
            named = [
                f for f in families if f and f not in SYSTEM_TOKENS and not f.startswith("var(")
            ]
            state["families"].update(named)
            hit = next((f for f in named if f in DEFAULT_FAMILIES), None)
            if hit:
                add(
                    line_no,
                    match.start(1) + 1,
                    "type.default-font",
                    f"'{hit}' is a statistical default: choose a family for this brand or record why this one",
                    line,
                )
            elif not named and families:
                add(
                    line_no,
                    match.start(1) + 1,
                    "type.system-stack",
                    "bare system stack: fine as a performance decision, otherwise an unmade decision",
                    line,
                )

        for match in TAILWIND_FONT_RE.finditer(line):
            value = match.group(1).lower()
            for family in DEFAULT_FAMILIES:
                if family in value:
                    state["declared"] = True
                    state["families"].add(family)
                    add(
                        line_no,
                        match.start(1) + 1,
                        "type.default-font",
                        f"'{family}' configured as a theme font: confirm the brand asked for it",
                        line,
                    )
                    break

        for match in CLASS_FONT_RE.finditer(line):
            state["declared"] = True
            add(
                line_no,
                match.start() + 1,
                "type.default-font",
                f"utility class '{match.group(0)}' pins a default family",
                line,
            )

        for match in NEXT_FONT_IMPORT_RE.finditer(line):
            for name in match.group(1).split(","):
                family = normalise(name)
                if family:
                    state["declared"] = True
                    state["families"].add(family)
                if family in DEFAULT_FAMILIES:
                    add(
                        line_no,
                        match.start(1) + 1,
                        "type.font-import",
                        f"next/font import of '{family}': a default family loaded as a webfont",
                        line,
                    )

        for match in GOOGLE_FONT_RE.finditer(line):
            family = normalise(match.group(1))
            if family:
                state["declared"] = True
                state["families"].add(family)
            if family in DEFAULT_FAMILIES:
                add(
                    line_no,
                    match.start(1) + 1,
                    "type.font-import",
                    f"webfont import of '{family}': a default family loaded deliberately, or by habit?",
                    line,
                )

        for match in FAINT_TEXT_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "type.low-contrast",
                f"'{match.group(0)}' on a light surface rarely clears 4.5:1: carry hierarchy with size and weight",
                line,
            )
        for match in OPACITY_TEXT_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "type.low-contrast",
                f"'{match.group(0)}' fades body text: check contrast before shipping",
                line,
            )
        for match in SERIF_ITALIC_RE.finditer(line):
            add(
                line_no,
                match.start() + 1,
                "type.serif-italic",
                "serif italic as emphasis: a second family is a costume, not a hierarchy. "
                "carry emphasis with size, weight, or position",
                line,
            )

    return findings


def main(argv: list[str] | None = None) -> int:
    parser = build_parser(DESCRIPTION, EPILOG)
    args = parser.parse_args(argv)
    paths = args.paths or ["."]
    extensions = resolve_extensions(args.ext)
    excludes = resolve_excludes(args.exclude)

    state: dict = {"declared": False, "families": set()}
    findings: list[Finding] = []
    scanned = 0
    first_path = None
    for path in iter_files(paths, extensions, excludes):
        lines = read_lines(path)
        if lines is None:
            continue
        scanned += 1
        first_path = first_path or path
        findings.extend(check_file(path, lines, state))

    if scanned and not state["declared"] and first_path:
        findings.append(
            Finding(
                first_path,
                1,
                1,
                "type.no-decision",
                "no font-family declared anywhere in the scanned files: the browser default is deciding for you",
            )
        )
    if len(state["families"]) > 3:
        findings.append(
            Finding(
                first_path or paths[0],
                1,
                1,
                "type.too-many-families",
                f"{len(state['families'])} families in use ({', '.join(sorted(state['families'])[:6])}): "
                "two is the working maximum",
            )
        )

    findings.sort(key=lambda f: (f.path, f.line, f.col, f.code))
    return report(findings, scanned, args, TOOL)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(2)
