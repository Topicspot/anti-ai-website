"""Render the README demo GIF from real audit runs.

Every frame comes from output the audits actually produced: the script runs the
commands, keeps stdout and the exit code, and draws them. Nothing is retyped by hand,
so when a rule message changes, rerun this and the GIF follows.

    pip install pillow
    python scripts/demo_gif.py

Pillow is the only dependency, and it is needed for the asset, not for the skill:
the audits themselves stay standard library only.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ModuleNotFoundError:  # pragma: no cover - developer tooling
    sys.exit("this script needs Pillow: pip install pillow")

FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FALLBACK_REGULAR = "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"
FALLBACK_BOLD = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
EMOJI_SIZE = 109  # the only strike NotoColorEmoji ships, so it is rendered then scaled

PAGE = (244, 241, 236)
WINDOW = (255, 253, 249)
TITLEBAR = (247, 244, 239)
BORDER = (222, 215, 204)
TEXT = (43, 39, 35)
DIM = (154, 146, 136)
ACCENT = (218, 88, 36)
GREEN = (31, 107, 58)
DOTS = ((197, 194, 189), (206, 202, 196), (197, 194, 189))

# A finding is "path:line:col  rule.code  message"; the source excerpt is indented.
FINDING = re.compile(r"^(?P<loc>[^\s:]+:\d+:\d+)\s\s(?P<code>[\w.-]+)\s\s(?P<msg>.*)$")
CLEAN = re.compile(r"^audit-[\w-]+: clean\b")


@dataclass(frozen=True)
class Cell:
    char: str
    color: tuple[int, int, int] = TEXT
    bold: bool = False


Line = list[Cell]


def as_line(text: str, color: tuple[int, int, int] = TEXT, bold: bool = False) -> Line:
    return [Cell(char, color, bold) for char in text]


def run(command: str, cwd: Path) -> tuple[str, int]:
    result = subprocess.run(
        command,
        shell=True,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout + result.stderr, result.returncode


def highlight(raw: str) -> Line:
    """Colour one output line the way the README screenshots do."""
    if raw.startswith("    "):
        return as_line(raw, DIM)
    if CLEAN.match(raw):
        return as_line(raw, GREEN, bold=True)
    match = FINDING.match(raw)
    if not match:
        return as_line(raw)
    return [
        *as_line(match["loc"], DIM),
        *as_line("  "),
        *as_line(match["code"], ACCENT, bold=True),
        *as_line("  "),
        *as_line(match["msg"]),
    ]


def wrap(line: Line, columns: int) -> list[Line]:
    """Wrap like a terminal: hard break at the edge, no hyphenation."""
    if not line:
        return [[]]
    return [line[start : start + columns] for start in range(0, len(line), columns)]


def build_frames(commands: list[str], cwd: Path, columns: int) -> list[tuple[list[Line], int]]:
    """Return (screen, duration_ms) pairs: the command typed, then output appearing."""
    frames: list[tuple[list[Line], int]] = []
    screen: list[Line] = []
    for index, command in enumerate(commands):
        output, code = run(command, cwd)
        rows = [
            row for raw in output.rstrip("\n").split("\n") for row in wrap(highlight(raw), columns)
        ]
        rows.append(as_line(f"exit {code}", DIM))
        prompt = as_line("$ ", TEXT, bold=True)
        if index:
            screen = [*screen, []]
        for typed in range(2, len(command) + 2, 2):
            frames.append(([*screen, prompt + as_line(command[:typed], TEXT, bold=True)], 60))
        screen = [*screen, prompt + as_line(command, TEXT, bold=True)]
        frames.append((list(screen), 500))
        for row in rows:
            screen = [*screen, row]
            frames.append((list(screen), 90))
        frames.append((list(screen), 1500 if index < len(commands) - 1 else 2800))
    return frames


def load_fonts(size: int) -> tuple[ImageFont.FreeTypeFont, ImageFont.FreeTypeFont]:
    try:
        return ImageFont.truetype(FONT_REGULAR, size), ImageFont.truetype(FONT_BOLD, size)
    except OSError:
        return (
            ImageFont.truetype(FALLBACK_REGULAR, size),
            ImageFont.truetype(FALLBACK_BOLD, size),
        )


def emoji_tile(char: str, box: int) -> Image.Image | None:
    """Colour emoji are a bitmap strike, so render big and scale into one cell."""
    try:
        font = ImageFont.truetype(EMOJI_FONT, EMOJI_SIZE)
    except OSError:
        return None
    tile = Image.new("RGBA", (EMOJI_SIZE + 20, EMOJI_SIZE + 20), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((0, 0), char, font=font, embedded_color=True)
    bbox = tile.getbbox()
    if bbox is None:
        return None
    return tile.crop(bbox).resize((box, box), Image.LANCZOS)


# Typographic characters live above U+2000 too, and they must be drawn as text.
TYPOGRAPHIC = "\u00b7\u2013\u2014\u2018\u2019\u201c\u201d\u2026\u2192"


def is_emoji(char: str) -> bool:
    return ord(char) > 0x2000 and char not in TYPOGRAPHIC


def tile_colors(tile: Image.Image, count: int = 8) -> set[tuple[int, int, int]]:
    """The few colours an emoji tile is actually made of."""
    reduced = tile.convert("RGB").quantize(colors=count)
    flat = reduced.getpalette() or []
    return {tuple(flat[i : i + 3]) for i in range(0, count * 3, 3)}  # type: ignore[misc]


def palette_image(extra: set[tuple[int, int, int]]) -> Image.Image:
    """One shared palette, so colours cannot shift between frames."""
    colors = {PAGE, WINDOW, TITLEBAR, BORDER, TEXT, DIM, ACCENT, GREEN, *DOTS, *extra}
    palette = Image.new("P", (1, 1))
    flat = [channel for color in sorted(colors) for channel in color]
    palette.putpalette(flat + [0] * (768 - len(flat)))
    return palette


def render(
    frames: list[tuple[list[Line], int]],
    out: Path,
    columns: int,
    font_size: int,
    title: str,
) -> None:
    regular, bold = load_fonts(font_size)
    char_w = regular.getlength("M")
    line_h = font_size + 6
    pad, bar, margin, radius = 20, 34, 24, 10
    rows = max(len(screen) for screen, _ in frames)
    inner_w = int(char_w * columns) + pad * 2
    inner_h = bar + pad + line_h * rows + pad
    size = (inner_w + margin * 2, inner_h + margin * 2)

    emoji_cache: dict[str, Image.Image | None] = {}
    for screen, _ in frames[-1:]:
        for line in screen:
            for cell in line:
                if is_emoji(cell.char) and cell.char not in emoji_cache:
                    emoji_cache[cell.char] = emoji_tile(cell.char, font_size - 3)
    extra: set[tuple[int, int, int]] = set()
    for tile in emoji_cache.values():
        if tile is not None:
            extra |= tile_colors(tile)
    base = palette_image(extra)
    images = []
    for screen, _ in frames:
        image = Image.new("RGB", size, PAGE)
        draw = ImageDraw.Draw(image)
        window = (margin, margin, margin + inner_w, margin + inner_h)
        draw.rounded_rectangle(window, radius, fill=WINDOW, outline=BORDER)
        draw.rounded_rectangle(
            (margin, margin, margin + inner_w, margin + bar), radius, fill=TITLEBAR
        )
        draw.rectangle(
            (margin, margin + bar - radius, margin + inner_w, margin + bar), fill=TITLEBAR
        )
        draw.line((margin, margin + bar, margin + inner_w, margin + bar), fill=BORDER)
        for i, color in enumerate(DOTS):
            x = margin + 14 + i * 16
            draw.ellipse((x, margin + bar // 2 - 4, x + 8, margin + bar // 2 + 4), fill=color)
        draw.text(
            (margin + 74, margin + bar // 2 - font_size // 2 - 1),
            title,
            font=regular,
            fill=DIM,
        )
        for row, line in enumerate(screen):
            y = margin + bar + pad + row * line_h
            for column, cell in enumerate(line):
                if cell.char == " ":
                    continue
                x = margin + pad + column * char_w
                if is_emoji(cell.char):
                    tile = emoji_cache.get(cell.char)
                    if tile is not None:
                        image.paste(tile, (int(x) + 1, y + 4), tile)
                        continue
                draw.text((x, y), cell.char, font=bold if cell.bold else regular, fill=cell.color)
        images.append(image.quantize(palette=base, dither=Image.Dither.NONE))

    out.parent.mkdir(parents=True, exist_ok=True)
    images[0].save(
        out,
        save_all=True,
        append_images=images[1:],
        duration=[duration for _, duration in frames],
        loop=0,
        optimize=True,
        disposal=1,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cwd", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--out", type=Path, default=Path("assets/demo.gif"))
    parser.add_argument(
        "--cmd",
        action="append",
        default=None,
        help="repeatable; defaults to the two scenes shown in the README",
    )
    parser.add_argument("--columns", type=int, default=96)
    parser.add_argument("--font-size", type=int, default=15)
    parser.add_argument("--title", default="human-web-design: deterministic audits")
    args = parser.parse_args()

    audit = "python3 skills/human-web-design/scripts/audit-ai-slop.py"
    commands = args.cmd or [
        f"{audit} examples/generated --max-findings 4",
        f"{audit} examples/human-directed",
    ]
    frames = build_frames(commands, args.cwd.resolve(), args.columns)
    render(frames, args.out, args.columns, args.font_size, args.title)
    print(f"{args.out}: {len(frames)} frames, {args.out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
