#!/usr/bin/env python3
"""Build reproducible Japanese WOFF subsets from the generated site's text.

Run after scripts/build.py using Python with fontTools installed. The default
source fonts are the installed Noto Sans CJK JP TTC faces (fontNumber=0).
The existing dist/assets/fonts/LICENSE.txt is intentionally left unchanged.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont


class HTMLText(HTMLParser):
    """Collect text nodes and accessible text, excluding script/style source."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skipped = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self.skipped += 1
        for key, value in attrs:
            if key in {"alt", "title", "placeholder", "aria-label"} and value:
                self.parts.append(value)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self.skipped:
            self.skipped -= 1

    def handle_data(self, data: str) -> None:
        if not self.skipped:
            self.parts.append(data)


def required_codepoints(dist: Path) -> tuple[list[Path], set[int]]:
    html_files = sorted(dist.rglob("*.html"))
    if not html_files:
        raise RuntimeError(f"No built HTML files found under {dist}")

    # Printable Basic Latin and Latin-1 cover common Western labels and symbols.
    # Include the multiplication sign explicitly even if current copy omits it.
    characters = {chr(cp) for cp in range(0x20, 0x7F)}
    characters.update(chr(cp) for cp in range(0xA0, 0x100))
    characters.add("×")
    for path in html_files:
        parser = HTMLText()
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
        characters.update("".join(parser.parts))

    # Form validation/review messages are rendered by JavaScript after input.
    # Keep those glyphs in the local subset as well as the initial HTML text.
    contact_script = dist / "assets" / "contact-form.js"
    if contact_script.is_file():
        characters.update(contact_script.read_text(encoding="utf-8"))

    # Newlines, tabs and formatting controls do not need rendered glyphs.
    codepoints = {
        ord(character)
        for character in characters
        if not unicodedata.category(character).startswith("C")
        and (not character.isspace() or character in {" ", "\u00a0", "\u3000"})
    }
    return html_files, codepoints


def format_missing(codepoints: set[int]) -> list[str]:
    return [f"U+{cp:04X} {chr(cp)}" for cp in sorted(codepoints)]


def build_font(source: Path, output: Path, codepoints: set[int]) -> dict:
    if not source.is_file():
        raise FileNotFoundError(f"Required Noto TTC font not found: {source}")

    font = TTFont(source, fontNumber=0, recalcTimestamp=False)
    family = font["name"].getDebugName(1)
    if family != "Noto Sans CJK JP":
        raise RuntimeError(f"Expected Japanese TTC face 0, found {family!r}")
    missing = codepoints - set(font.getBestCmap())
    if missing:
        raise RuntimeError(f"Source font is missing: {format_missing(missing)}")

    options = subset.Options()
    options.recalc_timestamp = False
    options.notdef_glyph = True
    options.notdef_outline = True
    options.recommended_glyphs = True
    options.layout_features = ["*"]
    # Retain copyright, family, style, license and license URL metadata.
    options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14, 16, 17]
    options.name_legacy = True
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=sorted(codepoints))
    subsetter.subset(font)
    font.flavor = "woff"
    font.recalcTimestamp = False

    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f"{output.name}.tmp")
    try:
        font.save(temporary, reorderTables=True)
        font.close()
        with TTFont(temporary) as check:
            actual = set(check.getBestCmap())
            missing = codepoints - actual
            if missing:
                raise RuntimeError(f"Subset is missing: {format_missing(missing)}")
            glyph_count = len(check.getGlyphOrder())
        temporary.replace(output)
    finally:
        if temporary.exists():
            temporary.unlink()

    content = output.read_bytes()
    return {
        "file": str(output),
        "source": str(source),
        "ttc_face": 0,
        "family": family,
        "required_codepoints": len(codepoints),
        "glyph_count": glyph_count,
        "missing_codepoints": [],
        "multiplication_sign_present": 0x00D7 in actual,
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--font-dir", type=Path, default=Path("/usr/share/fonts/opentype/noto"))
    args = parser.parse_args()
    root = args.root.resolve()
    html_files, codepoints = required_codepoints(root / "dist")
    outputs = []
    for weight in ("Regular", "Bold"):
        outputs.append(
            build_font(
                args.font_dir / f"NotoSansCJK-{weight}.ttc",
                root / "dist" / "assets" / "fonts" / f"noto-jp-{weight.lower()}.woff",
                codepoints,
            )
        )
    print(json.dumps({"html_files": len(html_files), "fonts": outputs}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
