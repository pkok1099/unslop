#!/usr/bin/env python3
"""contrast.py — WCAG contrast ratio for a text/background color pair.

Usage:
    contrast.py <text> <background> [--large] [--json]

Colors may be given as:
    #rgb, #rgba, #rrggbb, #rrggbbaa
    rgb(r, g, b), rgba(r, g, b, a)          (numbers or %, comma or space syntax)
    0xRRGGBB, 0xAARRGGBB                    (Compose Color(0xFF...) form)
    white, black, transparent, and other common CSS named colors

A translucent text color is composited over the background first, as the
skill requires ("translucent text composited first"). A translucent
background is composited over white first and the report says so.

The ratio is the WCAG 2.1 contrast ratio. Verdicts:
    normal text  AA 4.5:1
    large text / icons  AA 3:1   (large = 18pt+ / 24px+, or 14pt+ / 18.66px+ bold)

Exit code: 0 when the pair passes AA for normal text (or large text with
--large), 1 when it fails, 2 on a usage or parse error.

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

VERSION = "1.0.0"

# A small set of CSS named colors (name -> (r, g, b)). The full CSS list is
# 148 names; only the common ones are listed here — hex is the recommended
# input for anything else.
NAMED_COLORS = {
    "black": (0, 0, 0),
    "white": (255, 255, 255),
    "transparent": (0, 0, 0),
    "red": (255, 0, 0),
    "green": (0, 128, 0),
    "blue": (0, 0, 255),
    "yellow": (255, 255, 0),
    "cyan": (0, 255, 255),
    "magenta": (255, 0, 255),
    "orange": (255, 165, 0),
    "purple": (128, 0, 128),
    "pink": (255, 192, 203),
    "brown": (165, 42, 42),
    "gray": (128, 128, 128),
    "grey": (128, 128, 128),
    "silver": (192, 192, 192),
    "lime": (0, 255, 0),
    "navy": (0, 0, 128),
    "teal": (0, 128, 128),
    "maroon": (128, 0, 0),
    "olive": (128, 128, 0),
    "aqua": (0, 255, 255),
    "fuchsia": (255, 0, 255),
}

_HEX_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
_COMPOSE_RE = re.compile(r"^0[xX]([0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
_RGB_RE = re.compile(
    r"^(?:rgba?|rgb)\(\s*(?P<body>[^)]+)\)$",
    re.IGNORECASE,
)


def _channel(value: str) -> float:
    """One rgb() channel: 0-255 number or 0-100%."""
    value = value.strip()
    if value.endswith("%"):
        return max(0.0, min(100.0, float(value[:-1]))) * 255.0 / 100.0
    return max(0.0, min(255.0, float(value)))


def _alpha(value: str) -> float:
    """An alpha value: 0-1 number or 0-100%."""
    value = value.strip()
    if value.endswith("%"):
        return max(0.0, min(100.0, float(value[:-1]))) / 100.0
    return max(0.0, min(1.0, float(value)))


def parse_color(spec: str) -> tuple[float, float, float, float]:
    """Parse a color spec into (r, g, b, alpha); r/g/b are 0-255 floats."""
    text = spec.strip()
    lowered = text.lower()

    if lowered in NAMED_COLORS:
        r, g, b = NAMED_COLORS[lowered]
        alpha = 0.0 if lowered == "transparent" else 1.0
        return float(r), float(g), float(b), alpha

    match = _HEX_RE.match(text)
    if match:
        digits = match.group(1)
        if len(digits) in (3, 4):
            digits = "".join(ch * 2 for ch in digits)
        r = int(digits[0:2], 16)
        g = int(digits[2:4], 16)
        b = int(digits[4:6], 16)
        alpha = int(digits[6:8], 16) / 255.0 if len(digits) == 8 else 1.0
        return float(r), float(g), float(b), alpha

    match = _COMPOSE_RE.match(text)
    if match:
        digits = match.group(1)
        if len(digits) == 8:  # 0xAARRGGBB
            alpha = int(digits[0:2], 16) / 255.0
            r = int(digits[2:4], 16)
            g = int(digits[4:6], 16)
            b = int(digits[6:8], 16)
        else:  # 0xRRGGBB
            alpha = 1.0
            r = int(digits[0:2], 16)
            g = int(digits[2:4], 16)
            b = int(digits[4:6], 16)
        return float(r), float(g), float(b), alpha

    match = _RGB_RE.match(text)
    if match:
        body = match.group("body").strip()
        # Split "r, g, b[, a]" or "r g b [/ a]".
        if "/" in body:
            channels, alpha_text = body.split("/", 1)
            alpha = _alpha(alpha_text)
        else:
            channels, alpha = body, 1.0
        parts = [p for p in re.split(r"[,\s]+", channels.strip()) if p]
        if len(parts) == 4 and "/" not in body:
            # Comma syntax: rgba(r, g, b, a).
            alpha = _alpha(parts[3])
            parts = parts[:3]
        if len(parts) != 3:
            raise ValueError(f"expected 3 channels in {spec!r}")
        return _channel(parts[0]), _channel(parts[1]), _channel(parts[2]), alpha

    raise ValueError(
        f"cannot parse color {spec!r}: use #rgb/#rrggbb, rgb()/rgba(), "
        "0xRRGGBB / 0xAARRGGBB, or a named color"
    )


def composite(foreground: tuple[float, float, float, float],
              background: tuple[float, float, float, float]
              ) -> tuple[float, float, float]:
    """Composite foreground over background; result is opaque (r, g, b)."""
    fr, fg, fb, fa = foreground
    br, bg, bb, _ba = background
    return (
        fr * fa + br * (1.0 - fa),
        fg * fa + bg * (1.0 - fa),
        fb * fa + bb * (1.0 - fa),
    )


def _linearize(channel: float) -> float:
    """sRGB 0-255 channel to linear light."""
    c = channel / 255.0
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[float, float, float]) -> float:
    """WCAG 2.1 relative luminance of an opaque (r, g, b) color."""
    r, g, b = rgb
    return 0.2126 * _linearize(r) + 0.7152 * _linearize(g) + 0.0722 * _linearize(b)


def contrast_ratio(text_rgb: tuple[float, float, float],
                   background_rgb: tuple[float, float, float]) -> float:
    """WCAG contrast ratio between two opaque colors."""
    lighter = max(relative_luminance(text_rgb), relative_luminance(background_rgb))
    darker = min(relative_luminance(text_rgb), relative_luminance(background_rgb))
    return (lighter + 0.05) / (darker + 0.05)


def to_hex(rgb: tuple[float, float, float]) -> str:
    """Opaque (r, g, b) floats to #RRGGBB."""
    return "#%02X%02X%02X" % tuple(round(c) for c in rgb)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="WCAG contrast ratio for a text/background color pair.",
        epilog="Exit code: 0 pass, 1 fail, 2 error.",
    )
    parser.add_argument("text", help="text color: #hex, rgb()/rgba(), 0xRRGGBB, named")
    parser.add_argument("background", help="background color (same forms)")
    parser.add_argument("--large", action="store_true",
                        help="judge as large text / icons (AA 3:1 instead of 4.5:1)")
    parser.add_argument("--json", action="store_true",
                        help="print the result as JSON")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    args = parser.parse_args(argv)

    try:
        text = parse_color(args.text)
        background = parse_color(args.background)
    except ValueError as exc:
        print(f"contrast.py: error: {exc}", file=sys.stderr)
        return 2

    notes: list[str] = []
    if background[3] < 1.0:
        # A translucent background has nothing under it in this tool; the
        # usual reading is "over the page", i.e. over white.
        background = (*composite(background, (255.0, 255.0, 255.0, 1.0)), 1.0)
        notes.append("background was translucent; composited over white first")
    if text[3] < 1.0:
        notes.append("text was translucent; composited over the background first")
    text_rgb = composite(text, background)
    background_rgb = background[:3]

    ratio = contrast_ratio(text_rgb, background_rgb)
    threshold = 3.0 if args.large else 4.5
    passes = ratio >= threshold
    verdict = "PASS" if passes else "FAIL"

    if args.json:
        print(json.dumps({
            "text": args.text,
            "background": args.background,
            "text_composited": to_hex(text_rgb),
            "background_composited": to_hex(background_rgb),
            "ratio": round(ratio, 2),
            "threshold": threshold,
            "large": args.large,
            "passes": passes,
            "verdict": verdict,
            "notes": notes,
        }, indent=2))
        return 0 if passes else 1

    print(f"Text:       {args.text} -> {to_hex(text_rgb)}")
    print(f"Background: {args.background} -> {to_hex(background_rgb)}")
    print(f"Ratio:      {ratio:.2f}:1")
    print(f"Normal text (AA 4.5:1): {'PASS' if ratio >= 4.5 else 'FAIL'}")
    print(f"Large text / icons (AA 3:1): {'PASS' if ratio >= 3.0 else 'FAIL'}")
    for note in notes:
        print(f"Note: {note}")
    return 0 if passes else 1


if __name__ == "__main__":
    raise SystemExit(main())
