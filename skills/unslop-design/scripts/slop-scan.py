#!/usr/bin/env python3
"""slop-scan.py — static scanner for the Unslop design skill.

Scans web (HTML/CSS/Tailwind/JS/TS), SwiftUI and JetBrains Compose sources
for the statically detectable rules in checklist.md ("Automatic checks",
48 rules). Everything else in the checklist is judged on the render by a
human and is deliberately NOT scanned here.

Usage:
    slop-scan.py <paths> [--scale 4,8,12,16,24,32,48,64]
                         [--type-scale 12,14,16,18,20,24,30,36,48]
                         [--allow rule-id,...] [--list-rules]
                         [--json] [--github]

    <paths>   files or directories to scan (directories are walked;
              dot-folders, node_modules, build/, dist/, .gradle and
              generated files are skipped).
    --scale   spacing scale in px (default: 4,8,12,16,24,32,48,64).
              A value of 20 is only on the scale if the project has it:
              pass --scale with 20 included to allow it.
    --type-scale
              type scale in px (default: 12,14,16,18,20,24,30,36,48).
    --allow   comma-separated rule ids to skip (e.g. tracked-caps,off-scale).
              A "#NN" fix number allows every rule with that fix number.
    --list-rules
              print every rule id with its fix number and stop.
    --json    print findings as JSON.
    --github  print findings as GitHub Actions annotations (::warning).

Output (human):  path:line: [#fix] rule-id: message
Exit code: 0 no findings, 1 findings, 2 usage error.

RULES IMPLEMENTED (48 rows from the checklist table)
    See RULES below; `slop-scan.py --list-rules` prints the same list.

RULES NOT IMPLEMENTED, AND WHY
    * `shouting` (#52) is the same check as `exclaim` (#25). It is listed
      by --list-rules but emits no separate finding; the exclaim finding
      covers it.
    * All other checklist fixes (#2 rem-vs-px, #4, #7-#12, #14-#18, #20,
      #21, #23, #24, #27, #31, #36-#39, #41-#44, #47, #49, #51, #54, #56,
      #58, #65, #70, #72 and the "Also" section) need a rendered screen or
      a human judgment call: hierarchy, grouping, whether a badge reflects
      real state, whether a number exists, whether copy is true. They are
      not statically detectable and are not scanned.
    * `card-sameness` (#40/#65), `icon-circle` (#33), `count-pill` (#50),
      `hidden-nav` (#57), `canvas-tabbar` (#59), `no-color-scheme` (#62)
      and `no-reduced-motion` (#63) are implemented as heuristics: they
      can both miss and over-flag. Each finding says so in its message.
    * A hit is fixed by changing the value, never by hiding it from the
      scanner: a calc() that lands on the same 11px is still 11px, so
      calc() values are skipped (the scanner cannot evaluate them).

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass

VERSION = "1.0.0"

# ---------------------------------------------------------------------------
# Scales (checklist #1, #2, #5). Override with --scale / --type-scale.
# ---------------------------------------------------------------------------
DEFAULT_SPACING_SCALE = [0, 4, 8, 12, 16, 24, 32, 48, 64]
DEFAULT_TYPE_SCALE = [12, 14, 16, 18, 20, 24, 30, 36, 48]
# Radii have no numeric scale in the checklist (#5 only caps the count at
# three); this default covers the usual Tailwind steps plus 16/24.
DEFAULT_RADIUS_SCALE = [0, 2, 4, 6, 8, 12, 16, 24, 9999]

# ---------------------------------------------------------------------------
# Rule registry: (rule id, fix number, reads, what it flags).
# Identical to the "Automatic checks" table in checklist.md.
# ---------------------------------------------------------------------------
RULES: list[tuple[str, int, str, str]] = [
    ("arbitrary-value", 1, "web", "Tailwind arbitrary value instead of a scale step"),
    ("native-literal", 1, "native", "Spacing / size literal in a view (should be a token)"),
    ("off-scale", 1, "web", "Spacing / type / radius value off the scale"),
    ("undefined-token", 1, "web", "Token used but defined nowhere in the scanned files"),
    ("raw-color", 3, "all", "Raw color in a component (should be a role token)"),
    ("elevation-literal", 5, "native", "Shadow / elevation literal on a component (one named elevation token)"),
    ("stock-kit", 6, "all", "Starter kit left at its defaults (set radius, grays and accent from the product)"),
    ("multiple-h1", 13, "web", "More than one h1 on the page (section titles are labels, not h1)"),
    ("ai-palette", 19, "web", "Default AI palette (purple/violet/indigo/fuchsia) — is it a decision?"),
    ("translucent-text", 22, "all", "Semi-transparent white text (on color it washes out: use a role color, measured)"),
    ("exclaim", 25, "all", "Exclamation mark in UI text (say it plainly)"),
    ("title-case", 25, "all", "Title Case in UI text (sentence case: 'Your subscriptions')"),
    ("greeting", 26, "all", "Greeting as a title (name what the screen is)"),
    ("justified-text", 28, "web", "Justified text (uneven gaps on screens; align left)"),
    ("extreme-tracking", 29, "web", "Letter-spacing tighter than -0.04em (letters collide; a bit tighter, not crushed)"),
    ("gradient", 30, "all", "Gradient fill (fine once, as the signature; not as decoration)"),
    ("glow", 32, "all", "Colored glow / neon shadow (a shadow means height)"),
    ("emoji", 33, "all", "Emoji in UI text (use the icon set, or nothing)"),
    ("icon-circle", 33, "web", "Icons in colored circles on every row (one icon style; shapes only in empty states)"),
    ("placeholder-image", 35, "all", "Placeholder image service (real images, or none)"),
    ("card-sameness", 40, "all", "Same card repeated with a number inside (a row of stat tiles?)"),
    ("tracked-caps", 45, "all", "Small tracked all-caps label (eyebrow/kicker) — does it carry information?"),
    ("blur-content", 46, "all", "Backdrop blur (chrome only, never behind content)"),
    ("lorem", 48, "all", "Lorem ipsum (real content in every mock)"),
    ("count-pill", 50, "web", "A count in a filled pill (counts are muted tabular text: 'Inbox 12')"),
    ("shouting", 52, "all", "Exclamation marks in UI copy (same check as exclaim; alias)"),
    ("bare-delta", 52, "all", "A delta with no baseline ('+12%' vs what? '+12% vs September')"),
    ("no-focus", 53, "web", "Focus outline removed — is there a :focus-visible style?"),
    ("gradient-text", 55, "web", "Gradient text"),
    ("fixed-width", 57, "web", "Fixed width of 400px or more (scrolls sideways on a phone: max-width and fluid)"),
    ("hidden-nav", 57, "web", "Nav links hidden on phones with no menu button"),
    ("canvas-tabbar", 59, "all", "Map or camera with a permanent tab bar under it (let the chrome float)"),
    ("side-stripe", 60, "web", "Colored side stripe on a rounded card (does the stripe encode a status?)"),
    ("section-numbers", 60, "web", "Sections numbered 01 / 02 / 03 (does the order carry information?)"),
    ("three-dots", 61, "all", "Three dots in UI text (use the … character)"),
    ("straight-quotes", 61, "all", "Straight quote or apostrophe in UI copy (use ’ “ ”)"),
    ("no-color-scheme", 62, "web", "A dark theme with no color-scheme (form controls and scrollbars stay light)"),
    ("transition-all", 63, "web", "transition: all (animate transform and opacity, named)"),
    ("no-reduced-motion", 63, "web", "Animations with no prefers-reduced-motion alternative"),
    ("hype-copy", 64, "all", "Hype copy (say what it does, with a number if there is one)"),
    ("empty-action", 64, "all", "A control whose action is empty (it implies a feature that doesn't exist: principle 6)"),
    ("pressure", 64, "all", "Pressure copy (countdown, scarcity, 'most popular', 'save N%'): true, computed and sourced?"),
    ("unverified-claim", 64, "all", "Social proof or metric to source ('Trusted by 10,000+ teams', '10x faster') — is it real?"),
    ("hard-shadow", 66, "web", "Hard offset shadow (no blur): a costume unless the brand is neobrutalist"),
    ("bounce-easing", 67, "web", "Bouncy or elastic easing (ease out, don't overshoot)"),
    ("ghost-card", 68, "web", "1px border and a soft shadow on the same card (pick one separator)"),
    ("mono-disguise", 69, "web", "Monospace on headings or the whole page (code faces are for code and data)"),
    ("plural-hack", 71, "all", "'item(s)' in UI text (let the platform's plural rules pick the form)"),
]
RULE_BY_ID = {rule_id: (fix, reads, text) for rule_id, fix, reads, text in RULES}

# Rules whose check is an alias of another rule (listed, never emitted twice).
ALIASES = {"shouting": "exclaim"}

WEB_EXTS = {".html", ".htm", ".css", ".scss", ".sass", ".less",
            ".js", ".jsx", ".ts", ".tsx", ".vue", ".astro", ".svelte"}
NATIVE_EXTS = {".swift", ".kt", ".kts"}
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "build", "dist",
             ".gradle", ".idea", ".vscode", "__pycache__", ".unslop",
             "Pods", ".next", ".nuxt", "coverage", "vendor"}
# Files whose raw colors are definitions, not violations (#3).
TOKEN_FILE_HINTS = ("token", "theme", "palette", "color", "variable",
                    "design-system", "foundation", "primitive")


@dataclass
class Finding:
    file: str
    line: int
    fix: int
    rule: str
    message: str

    def key(self) -> tuple[str, int, str]:
        return (self.file, self.line, self.rule)


@dataclass
class Ctx:
    spacing: list[int]
    type_scale: list[int]
    radius: list[int]
    allow: set[str]
    # Cross-file state, filled during the scan.
    defined_tokens: set[str] = None  # type: ignore[assignment]
    token_uses: list[tuple[str, int, str]] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        self.defined_tokens = set()
        self.token_uses = []

    def allowed(self, rule: str) -> bool:
        if rule in self.allow:
            return True
        fix = RULE_BY_ID[rule][0]
        return f"#{fix}" in self.allow or str(fix) in self.allow


def file_kind(path: str) -> str:
    """'web', 'native', or 'other' by extension."""
    ext = os.path.splitext(path)[1].lower()
    if ext in WEB_EXTS:
        return "web"
    if ext in NATIVE_EXTS:
        return "native"
    return "other"


def rule_applies(rule: str, kind: str) -> bool:
    reads = RULE_BY_ID[rule][1]
    return reads == "all" or reads == kind


# ---------------------------------------------------------------------------
# Small parsing helpers
# ---------------------------------------------------------------------------
_EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002B00-\U00002BFF"
    "\u2600-\u2604\u2607-\u2612\u2614-\u2615\u2618\u261D\u2622-\u2623"
    "\u2626\u262A\u262E-\u262F\u2638-\u263A\u2640\u2642\u2648-\u2653"
    "\u265F-\u2660\u2663\u2665-\u2666\u2668\u267B\u267E-\u267F\u2692-\u2697"
    "\u2699\u269B-\u269C\u26A0-\u26A1\u26AA-\u26AB\u26B0-\u26B1\u26BD-\u26BE"
    "\u26C4-\u26C5\u26C8\u26CE-\u26CF\u26D1\u26D3-\u26D4\u26E9-\u26EA"
    "\u26F0-\u26F5\u26F7-\u26FA\u26FD"
    "\U0001F100-\U0001F1FF\u3030\u303D\u3297\u3299\uFE0F]"
)
# Note: U+2605/2606 (★☆) and U+2713/2714 (✓✔) are left out on purpose:
# they are usually text glyphs (a rating star, a checkmark), not emoji.

_STRING_RE = re.compile(
    r'"(?:\\.|[^"\\])*"'
    r"|'(?:\\.|[^'\\])*'"
    r"|`(?:\\.|[^`\\])*`"
)
_TEXT_NODE_RE = re.compile(r">([^<>]+)<")
_ATTR_COPY_RE = re.compile(
    r'(?:alt|placeholder|aria-label|title)\s*=\s*"([^"]*)"'
)
_CLASS_ATTR_RE = re.compile(r'(?:class|className)\s*=\s*"([^"]*)"')

_CHROMATIC_NAMES = {
    "red", "blue", "green", "purple", "orange", "pink", "yellow", "cyan",
    "magenta", "brown", "teal", "lime", "indigo", "violet", "fuchsia",
    "crimson", "coral", "salmon", "gold", "skyblue", "steelblue",
}
_AI_PALETTE = ("purple", "violet", "indigo", "fuchsia")

_PLACEHOLDER_HOSTS = (
    "placehold.co", "via.placeholder.com", "placeholder.com",
    "picsum.photos", "loremflickr.com", "dummyimage.com",
    "placekitten.com", "placeimg.com", "lorem.space",
    "placebear.com", "source.unsplash.com",
)

_HYPE_WORDS = (
    "supercharge", "supercharged", "seamless", "seamlessly", "unleash",
    "unlock", "unlocks", "elevate", "elevates", "empower", "empowers",
    "revolutionary", "game-changing", "cutting-edge", "next-gen",
    "blazing", "effortless", "effortlessly", "groundbreaking",
    "world-class", "transformative",
)
_HYPE_RE = re.compile(
    r"\b(" + "|".join(re.escape(w) for w in _HYPE_WORDS) + r"|10x)\b",
    re.IGNORECASE,
)
_PRESSURE_RES = [
    re.compile(r"only\s+\d+\s+left", re.IGNORECASE),
    re.compile(r"save\s+\d+%", re.IGNORECASE),
    re.compile(r"most popular", re.IGNORECASE),
    re.compile(r"limited time", re.IGNORECASE),
    re.compile(r"ends?\s+(soon|today)", re.IGNORECASE),
    re.compile(r"\bhurry\b", re.IGNORECASE),
    re.compile(r"don'?t miss out", re.IGNORECASE),
    re.compile(r"\bcountdown\b", re.IGNORECASE),
    re.compile(r"selling fast", re.IGNORECASE),
    re.compile(r"almost (gone|sold out)", re.IGNORECASE),
    re.compile(r"\d+\s+people\s+(are\s+)?viewing", re.IGNORECASE),
    re.compile(r"last chance", re.IGNORECASE),
    re.compile(r"\bact (now|fast)\b", re.IGNORECASE),
]
_UNVERIFIED_RES = [
    re.compile(r"trusted by", re.IGNORECASE),
    re.compile(r"loved by", re.IGNORECASE),
    re.compile(r"chosen by", re.IGNORECASE),
    re.compile(r"\d[\d,]*\+"),
    re.compile(r"\d+x\s+(faster|better|more)", re.IGNORECASE),
    re.compile(r"best-in-class", re.IGNORECASE),
    re.compile(r"industry-leading", re.IGNORECASE),
    re.compile(r"world'?s\s+(best|fastest|#1|no\.?\s*1)", re.IGNORECASE),
    re.compile(r"\d+%\s+(faster|more efficient)", re.IGNORECASE),
]
_BASELINE_WORDS = (
    "vs", "than", "compared", "baseline", "yesterday",
    "last week", "last month", "last year",
    "january", "february", "march", "april", "may", "june", "july",
    "august", "september", "october", "november", "december",
    "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "oct",
    "nov", "dec",
)
_GREETING_RE = re.compile(
    r"^\s*(Hey|Hello|Hi|Good morning|Good afternoon|Good evening|Welcome back)\b",
    re.IGNORECASE,
)
_CAP_WORD_RE = re.compile(r"[A-Z][a-z]+")


def strip_comments(lines: list[str], kind: str, path: str = "") -> list[str]:
    """Remove comments, keeping line numbers (returns one cleaned line per
    input line). Handles /* */ (incl. multi-line), <!-- -->, and //
    outside string literals for code kinds. Best effort only.

    A // is only a comment in native code, in JS/TS files, and inside
    <script> blocks of HTML — in HTML text content (or a URL) and in
    CSS it is literal text and is left alone.
    """
    ext = os.path.splitext(path)[1].lower()
    js_file = ext in {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
    slash_comment = kind == "native" or js_file
    out: list[str] = []
    in_block = False
    in_html = False
    in_script = False
    for raw in lines:
        line = raw
        if in_html:
            end = line.find("-->")
            if end == -1:
                out.append("")
                continue
            line = line[end + 3:]
            in_html = False
        if in_block:
            end = line.find("*/")
            if end == -1:
                out.append("")
                continue
            line = line[end + 2:]
            in_block = False
        while True:
            start_html = line.find("<!--")
            start_block = line.find("/*")
            if start_html == -1 and start_block == -1:
                break
            if start_html != -1 and (start_block == -1 or start_html < start_block):
                end = line.find("-->", start_html + 4)
                if end == -1:
                    line = line[:start_html]
                    in_html = True
                    break
                line = line[:start_html] + line[end + 3:]
            else:
                end = line.find("*/", start_block + 2)
                if end == -1:
                    line = line[:start_block]
                    in_block = True
                    break
                line = line[:start_block] + line[end + 2:]
        if slash_comment or in_script or "<script" in line.lower():
            line = _strip_slash_comment(line)
        low = line.lower()
        if "<script" in low:
            in_script = True
        if "</script" in low:
            in_script = False
        out.append(line)
    return out


def _strip_slash_comment(line: str) -> str:
    """Cut a // comment that starts outside any string literal."""
    quote: str | None = None
    escaped = False
    i = 0
    while i < len(line) - 1:
        ch = line[i]
        if quote is not None:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
        else:
            if ch in "\"'`":
                quote = ch
            elif ch == "/" and line[i + 1] == "/":
                return line[:i]
        i += 1
    return line


def copy_spans(line: str, kind: str) -> list[str]:
    """UI copy on one line: string literals, HTML/JSX text nodes and
    copy attributes (alt, placeholder, aria-label, title)."""
    spans: list[str] = []
    if kind in ("web", "native"):
        for match in _STRING_RE.finditer(line):
            spans.append(match.group(0)[1:-1])
    if kind == "web":
        for match in _TEXT_NODE_RE.finditer(line):
            text = match.group(1).strip()
            if text:
                spans.append(text)
        for match in _ATTR_COPY_RE.finditer(line):
            spans.append(match.group(1))
    return spans


def class_tokens(line: str) -> list[str]:
    """Tailwind/class tokens from class="..." / className="..." on a line."""
    tokens: list[str] = []
    for match in _CLASS_ATTR_RE.finditer(line):
        tokens.extend(match.group(1).split())
    return tokens


def parse_length_px(value: str) -> float | None:
    """A CSS length to px (16px = 1rem = 1em). None when not a plain length."""
    value = value.strip().lower()
    if value in ("0", "auto", "none", "inherit", "initial", "unset"):
        return 0.0 if value == "0" else None
    match = re.fullmatch(r"(-?\d+(?:\.\d+)?)(px|rem|em)", value)
    if not match:
        return None
    number = float(match.group(1))
    return number if match.group(2) == "px" else number * 16.0


def is_chromatic_hex(hex_digits: str) -> bool:
    """True when a hex color is chromatic (not gray/white/black)."""
    if len(hex_digits) == 3:
        hex_digits = "".join(ch * 2 for ch in hex_digits)
    if len(hex_digits) == 4:  # #rgba — ignore the alpha for this test
        hex_digits = "".join(ch * 2 for ch in hex_digits[:3])
    if len(hex_digits) == 8:
        hex_digits = hex_digits[:6]
    if len(hex_digits) != 6:
        return False
    r, g, b = (int(hex_digits[i:i + 2], 16) for i in (0, 2, 4))
    return max(r, g, b) - min(r, g, b) > 20

# ---------------------------------------------------------------------------
# Per-line checks. Each returns messages; the driver attaches file/line/rule.
# ---------------------------------------------------------------------------

_SPACING_PROPS = {
    "margin", "margin-top", "margin-right", "margin-bottom", "margin-left",
    "padding", "padding-top", "padding-right", "padding-bottom", "padding-left",
    "gap", "row-gap", "column-gap", "top", "right", "bottom", "left",
    "inset", "inset-block", "inset-inline",
}
_TW_SPACING_PREFIXES = (
    "p", "px", "py", "pt", "pr", "pb", "pl",
    "m", "mx", "my", "mt", "mr", "mb", "ml",
    "gap", "gap-x", "gap-y", "space-x", "space-y",
    "inset", "inset-x", "inset-y", "top", "right", "bottom", "left",
)
_TW_NUMERIC_RE = re.compile(
    r"^(-)?(" + "|".join(_TW_SPACING_PREFIXES) + r")-(\d+(?:\.\d+)?)$"
)
_DECL_RE = re.compile(r"([\w-]+)\s*:\s*([^;{}]+)")
_HEX_RE = re.compile(r"(?<![0-9a-zA-Z\"'#])#([0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b")
_RGB_FN_RE = re.compile(r"\b(?:rgb|hsl)a?\([^)]*\)", re.IGNORECASE)
_CSS_COLOR_RE = re.compile(r"\b(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\)|hsla?\([^)]*\))\b", re.IGNORECASE)


def _is_token_file(path: str) -> bool:
    name = os.path.basename(path).lower()
    return any(hint in name for hint in TOKEN_FILE_HINTS)


def _dedup(messages: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for message in messages:
        if message not in seen:
            seen.add(message)
            out.append(message)
    return out


def check_arbitrary_value(line: str, tokens: list[str]) -> list[str]:
    out: list[str] = []
    for token in tokens:
        match = re.fullmatch(r"([a-z-]+)-\[(.+)\]", token)
        if not match:
            continue
        inside = match.group(2)
        if inside.startswith("#") or inside.startswith(("rgb", "hsl")):
            continue  # raw-color owns arbitrary colors
        if re.fullmatch(r"-?\d+(?:\.\d+)?(px|rem|em|%|vh|vw|ch)", inside):
            # w-[400px]+ belongs to fixed-width, not to this rule.
            if match.group(1) in ("w", "min-w"):
                px = parse_length_px(inside)
                if px is not None and px >= 400:
                    continue
            out.append(f"arbitrary value {token!r}; use a scale step")
    return _dedup(out)


def check_off_scale(line: str, tokens: list[str], ctx: Ctx) -> list[str]:
    out: list[str] = []
    for token in tokens:
        match = _TW_NUMERIC_RE.match(token)
        if match:
            px = float(match.group(3)) * 4.0
            if px not in ctx.spacing:
                out.append(
                    f"Tailwind class {token!r} is {px:g}px, off the spacing "
                    f"scale {ctx.spacing}"
                )
    for match in _DECL_RE.finditer(line):
        prop, value = match.group(1).lower(), match.group(2)
        if "calc(" in value or "var(" in value:
            continue  # cannot evaluate statically; see the header note
        if prop in _SPACING_PROPS:
            for piece in re.split(r"[\s,]+", value):
                px = parse_length_px(piece)
                if px is not None and px != 0 and px not in ctx.spacing:
                    out.append(
                        f"{prop}: {piece} is {px:g}px, off the spacing "
                        f"scale {ctx.spacing}"
                    )
        elif prop == "font-size":
            px = parse_length_px(value.strip())
            if px is not None and px not in ctx.type_scale:
                out.append(
                    f"font-size {value.strip()} is {px:g}px, off the type "
                    f"scale {ctx.type_scale}"
                )
        elif prop == "border-radius":
            for piece in re.split(r"[\s,]+", value):
                if piece in ("50%", "9999px", "999px"):
                    continue  # a capsule / full round is a shape, not a step
                px = parse_length_px(piece)
                if px is not None and px not in ctx.radius:
                    out.append(
                        f"border-radius {piece} is {px:g}px, off the radius "
                        f"scale {ctx.radius}"
                    )
    return _dedup(out)


def check_raw_color(line: str, path: str, kind: str) -> list[str]:
    if _is_token_file(path):
        return []
    # A custom-property definition (--brand: #2563eb) IS the token; only
    # uses of raw colors are violations.
    line = re.sub(r"--[\w-]+\s*:\s*(?:#[0-9a-fA-F]{3,8}|rgba?\([^)]*\)|hsla?\([^)]*\))",
                  "", line)
    found: list[str] = []
    for match in _HEX_RE.finditer(line):
        digits = match.group(1).lower()
        if digits in ("6750a4",):
            continue  # stock-kit owns the Material baseline purple
        found.append(f"raw color #{match.group(1)}; use a role token")
    if re.search(_RGB_FN_RE, line):
        found.append("raw rgb()/hsl() color; use a role token")
    if kind == "native":
        match = re.search(r"Color\(\s*0[xX]([0-9a-fA-F]{6,8})\s*\)", line)
        if match and match.group(1)[-6:].lower() != "6750a4":
            found.append("raw Color(0x...) literal; use a role token")
        if re.search(r"Color\(\s*red\s*:|UIColor\(\s*red\s*:", line):
            found.append("raw Color(red:...) literal; use a role token")
    for match in _DECL_RE.finditer(line):
        for piece in re.split(r"[\s,]+", match.group(2)):
            if piece.lower() in _CHROMATIC_NAMES:
                found.append(f"raw named color {piece!r}; use a role token")
    return _dedup(found)


def check_elevation_literal(line: str) -> list[str]:
    out: list[str] = []
    match = re.search(r"elevation\s*=\s*(\d+(?:\.\d+)?)\s*\.dp", line)
    if match and float(match.group(1)) != 0:
        out.append(f"elevation literal {match.group(1)}.dp; use a named elevation token")
    match = re.search(r"\.shadow\([^)]*radius\s*:\s*(\d+(?:\.\d+)?)", line)
    if match and float(match.group(1)) != 0:
        out.append(f"shadow radius literal {match.group(1)}; use a named elevation token")
    return out


def check_stock_kit(line: str, tokens: list[str]) -> list[str]:
    out: list[str] = []
    for token in tokens:
        if re.search(r"zinc-\d+", token):
            out.append(f"starter-kit default {token!r} (shadcn zinc); set grays from the product")
    if re.search(r"--radius\s*:\s*0\.(?:5|625)rem", line):
        out.append("starter-kit default --radius 0.5rem/0.625rem; set radius from the product")
    if re.search(r"#6750A4", line, re.IGNORECASE):
        out.append("starter-kit default #6750A4 (Material baseline purple); set accent from the product")
    return _dedup(out)


def check_ai_palette(line: str, tokens: list[str]) -> list[str]:
    out: list[str] = []
    for token in tokens:
        match = re.fullmatch(
            r"(?:bg|text|border|from|via|to|ring|accent|divide|decoration|fill|stroke|shadow|outline)-"
            r"(purple|violet|indigo|fuchsia)-\d+(?:/\d+)?", token)
        if match:
            out.append(f"default AI palette {token!r}; is it a decision?")
    if "linear-gradient(" in line and re.search(
            r"purple|violet|indigo|fuchsia|#a855f7|#8b5cf6|#6366f1|#d946ef",
            line, re.IGNORECASE):
        out.append("default AI palette in a gradient (purple/blue/fuchsia); is it a decision?")
    return _dedup(out)


def check_translucent_text(line: str, tokens: list[str]) -> list[str]:
    out: list[str] = []
    for token in tokens:
        match = re.fullmatch(r"text-white/(\d+)", token)
        if match and int(match.group(1)) < 100:
            out.append(f"semi-transparent white text {token!r}; use a role color, measured")
    match = re.search(r"rgba?\(\s*255\s*,\s*255\s*,\s*255\s*,\s*(0?\.\d+|0)\s*\)", line)
    if match:
        out.append("semi-transparent white rgba(); use a role color, measured")
    match = re.search(r"rgb\(\s*255\s+255\s+255\s*/\s*(\d+(?:\.\d+)?%?)\s*\)", line)
    if match:
        alpha = match.group(1)
        if alpha.endswith("%") and float(alpha[:-1]) < 100 or not alpha.endswith("%") and float(alpha) < 1:
            out.append("semi-transparent white rgb(); use a role color, measured")
    match = re.search(r"#ffffff([0-9a-fA-F]{2})\b", line, re.IGNORECASE)
    if match and int(match.group(1), 16) < 255:
        out.append("semi-transparent white #ffffffXX; use a role color, measured")
    if re.search(r"White\.copy\(\s*alpha", line):
        out.append("semi-transparent Color.White.copy(alpha); use a role color, measured")
    if re.search(r"[Cc]olor\.white\.opacity\(", line):
        out.append("semi-transparent white.opacity(); use a role color, measured")
    return _dedup(out)


def check_exclaim(spans: list[str]) -> list[str]:
    for span in spans:
        if "!" in span:
            return ["exclamation mark in UI text; say it plainly"]
    return []


_MONTHS = (
    "January|February|March|April|May|June|July|August|September|"
    "October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|"
    "Oct|Nov|Dec"
)
# A date range: two month names joined by an en/em dash, hyphen, "to" or
# "through", each optionally followed by a day and a year ("Jun 1 – Nov 30,
# 2024", "Jun – Nov", "Jun 1 to Nov 30, 2024"). A bare month sequence with
# no connector ("June $38k, July $41k") is NOT a range and still flags, and
# a single month ("November Report") is untouched: the pattern needs a
# month on both sides of the connector.
_DATE_RANGE_RE = re.compile(
    r"\b(?:" + _MONTHS + r")\b(?:\s+\d{1,2})?(?:\s*,?\s*\d{4})?"
    r"\s*(?:\u2013|\u2014|-|(?i:to|through))\s*"
    r"\b(?:" + _MONTHS + r")\b(?:\s+\d{1,2})?(?:\s*,?\s*\d{4})?"
)


def check_title_case(spans: list[str]) -> list[str]:
    for span in spans:
        if len(span) > 120 or ". " in span or "{" in span or "/" in span:
            continue  # sentences, paths and code, not labels
        if span.upper() == span:
            continue  # all-caps belongs to tracked-caps
        span = _DATE_RANGE_RE.sub("", span)  # a date range is data, not a label
        words = re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", span)
        if len(words) < 2:
            continue
        run: list[str] = []
        for word in words:
            base = word.split("'")[0]
            if re.fullmatch(r"[A-Z][a-z]+", base):
                run.append(word)
                if len(run) >= 2:
                    return [f"Title Case {' '.join(run)!r}; use sentence case"]
            else:
                run = []
    return []


def check_greeting(spans: list[str]) -> list[str]:
    for span in spans:
        match = _GREETING_RE.search(span)
        if match:
            return [f"greeting as a title ({match.group(1)!r}); name what the screen is"]
    return []


def check_justified_text(line: str, tokens: list[str]) -> list[str]:
    if "text-justify" in tokens or re.search(r"text-align\s*:\s*justify", line):
        return ["justified text; align left"]
    return []


def check_extreme_tracking(line: str, tokens: list[str]) -> list[str]:
    if "tracking-tighter" in tokens:
        return ["tracking-tighter is -0.05em, tighter than -0.04em; a bit tighter, not crushed"]
    match = re.search(r"letter-spacing\s*:\s*(-?\d+(?:\.\d+)?)(em|px)", line)
    if match:
        value = float(match.group(1))
        em = value if match.group(2) == "em" else value / 16.0
        if em < -0.04:
            return [f"letter-spacing {value}{match.group(2)} ({em:.3f}em) is tighter than -0.04em"]
    return []


def check_gradient(line: str) -> list[str]:
    if re.search(
            r"linear-gradient\(|radial-gradient\(|conic-gradient\(|"
            r"repeating-linear-gradient\(|repeating-radial-gradient\(",
            line):
        return ["gradient fill; fine once as the signature, not as decoration"]
    if "bg-gradient-to-" in line:
        return ["gradient fill (bg-gradient-to-*); fine once as the signature, not as decoration"]
    if re.search(
            r"(?:LinearGradient|RadialGradient|AngularGradient)\s*\("
            r"|Brush\.(?:linearGradient|horizontalGradient|verticalGradient|radialGradient|sweepGradient)\s*\(",
            line):
        return ["gradient fill; fine once as the signature, not as decoration"]
    return []


def check_glow(line: str, tokens: list[str]) -> list[str]:
    for token in tokens:
        if re.fullmatch(
                r"shadow-(purple|violet|indigo|fuchsia|blue|sky|cyan|teal|emerald|green|lime|yellow|amber|orange|red|rose|pink)-.+",
                token):
            return [f"colored shadow {token!r}; a shadow means height, not a glow"]
    match = re.search(r"(?:box-shadow|text-shadow)\s*:\s*([^;]+)", line)
    if match:
        value = match.group(1)
        for hex_match in re.finditer(r"#([0-9a-fA-F]{3,8})\b", value):
            if is_chromatic_hex(hex_match.group(1)):
                return [f"colored glow in {match.group(0)[:40]}; a shadow means height"]
        for rgb_match in re.finditer(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", value):
            channels = [int(rgb_match.group(i)) for i in (1, 2, 3)]
            if max(channels) - min(channels) > 20:
                return [f"colored glow in {match.group(0)[:40]}; a shadow means height"]
        for word in re.findall(r"[a-z]+", value):
            if word in _CHROMATIC_NAMES:
                return [f"colored glow in {match.group(0)[:40]}; a shadow means height"]
    if re.search(
            r"\.shadow\([^)]*(purple|violet|indigo|fuchsia|blue|pink|cyan|red|orange|yellow|green)",
            line, re.IGNORECASE):
        return ["colored glow in .shadow(color: ...); a shadow means height"]
    return []


def check_emoji(spans: list[str]) -> list[str]:
    for span in spans:
        match = _EMOJI_RE.search(span)
        if match:
            return [f"emoji {match.group(0)!r} in UI text; use the icon set, or nothing"]
    return []


def check_icon_circle(line: str) -> list[str]:
    if ("rounded-full" in line and "bg-" in line
            and ("<svg" in line or re.search(r"\bIcon\b", line) or "<i " in line)):
        return ["icon in a colored circle on a row (heuristic); one icon style, shapes only in empty states"]
    return []


def check_placeholder_image(line: str) -> list[str]:
    lowered = line.lower()
    for host in _PLACEHOLDER_HOSTS:
        if host in lowered:
            return [f"placeholder image service {host}; use a real image, or none"]
    return []


def check_tracked_caps(line: str, tokens: list[str]) -> list[str]:
    if "uppercase" in tokens:
        return ["all-caps label (uppercase); does it carry information?"]
    if re.search(r"text-transform\s*:\s*uppercase", line):
        return ["all-caps label (text-transform: uppercase); does it carry information?"]
    if ".textCase(.uppercase)" in line or "TextTransform.Uppercase" in line:
        return ["all-caps label; does it carry information?"]
    return []


def check_blur_content(line: str, tokens: list[str]) -> list[str]:
    if re.search(r"backdrop-filter\s*:\s*blur\(", line):
        return ["backdrop blur; chrome only, never behind content"]
    if any(token.startswith("backdrop-blur") for token in tokens):
        return ["backdrop blur; chrome only, never behind content"]
    if re.search(r"\.blur\(", line):
        return ["blur() on content; chrome only, never behind content"]
    return []


def check_lorem(line: str) -> list[str]:
    if "lorem ipsum" in line.lower():
        return ["lorem ipsum; use real content in every mock"]
    return []


def check_count_pill(line: str) -> list[str]:
    if ("rounded-full" in line and "bg-" in line
            and re.search(r">\s*\d{1,4}\s*<", line)):
        return ["a count in a filled pill (heuristic); counts are muted tabular text"]
    return []


def check_bare_delta(spans: list[str]) -> list[str]:
    for span in spans:
        if re.search(r"[+-]\d+(?:\.\d+)?%|[▲▼↑↓]\s*\d+(?:\.\d+)?%", span):
            lowered = span.lower()
            if not any(re.search(rf"\b{re.escape(word)}\b", lowered)
                       for word in _BASELINE_WORDS):
                return [f"delta {span.strip()!r} names no baseline; say '+12% vs September'"]
    return []


def check_no_focus(line: str, has_focus_visible: bool) -> list[str]:
    if re.search(r"outline\s*:\s*(none|0)\b", line) or "outline-none" in line:
        if has_focus_visible:
            return ["focus outline removed; check the :focus-visible style covers this"]
        return ["focus outline removed and no :focus-visible style in this file"]
    return []


def check_gradient_text(line: str, tokens: list[str]) -> list[str]:
    if "bg-clip-text" in tokens or re.search(r"background-clip\s*:\s*text", line):
        return ["gradient text; headline in the ink color instead"]
    return []


def check_fixed_width(line: str, tokens: list[str]) -> list[str]:
    for match in re.finditer(r"(?:min-)?width\s*:\s*(\d+(?:\.\d+)?)px", line):
        if float(match.group(1)) >= 400:
            return [f"fixed width {match.group(1)}px (400px+); use max-width and fluid layout"]
    for token in tokens:
        match = re.fullmatch(r"(?:min-)?w-\[(\d+(?:\.\d+)?)px\]", token)
        if match and float(match.group(1)) >= 400:
            return [f"fixed width {token!r} (400px+); use max-width and fluid layout"]
    return []


def check_side_stripe(line: str, tokens: list[str]) -> list[str]:
    has_side = any(re.fullmatch(r"border-[lt]-(?:2|4|8|\[\d+px\])", t) for t in tokens)
    has_color = any(
        re.fullmatch(r"border-(?:red|blue|green|amber|orange|yellow|purple|pink|cyan|teal|emerald|lime|rose|sky|indigo|violet|fuchsia|slate|gray|zinc|neutral|stone)-.+", t)
        or re.fullmatch(r"border-\[#.+", t)
        for t in tokens)
    if has_side and has_color:
        return ["colored side stripe on a rounded card; does the stripe encode a status?"]
    if re.search(r"shadow-\[inset_\d+px_0_0", line):
        return ["colored inset stripe (shadow-[inset_...]); does the stripe encode a status?"]
    match = re.search(
        r"border-(?:left|top)\s*:\s*\d+(?:px|rem|em)?\s+solid\s+([^;]+)", line)
    if match:
        color = match.group(1).strip()
        hex_match = re.search(r"#([0-9a-fA-F]{3,8})\b", color)
        if hex_match and is_chromatic_hex(hex_match.group(1)):
            return ["colored side stripe (border-left/top); does the stripe encode a status?"]
        if any(word in color for word in _CHROMATIC_NAMES):
            return ["colored side stripe (border-left/top); does the stripe encode a status?"]
    match = re.search(r"box-shadow\s*:\s*inset\s+\d+(?:px|rem|em)?\s+0\s+0\s+([^;]+)", line)
    if match:
        return ["colored inset stripe (box-shadow: inset ...); does the stripe encode a status?"]
    return []


def check_section_numbers(spans: list[str], line: str) -> list[str]:
    joined = " ".join(spans)
    if re.search(r"0[1-9]\s*//|//\s*0[1-9]|§\s*\d+|0[1-9]\s*/\s*0[1-9]|0[1-9]\s*[·—]", joined):
        return ["numbered sections 01 / 02 / 03; does the order carry information?"]
    if re.search(r">\s*0[1-9]\s*<", line):
        return ["numbered section label; does the order carry information?"]
    return []


def check_three_dots(spans: list[str]) -> list[str]:
    for span in spans:
        if "..." in span:
            return ["three dots in UI text; use the … character"]
    return []


def check_straight_quotes(spans: list[str]) -> list[str]:
    for span in spans:
        if re.search(r"\w'\w", span):
            return ["straight apostrophe in UI copy; use ’"]
    return []


def check_transition_all(line: str, tokens: list[str]) -> list[str]:
    if re.search(r"transition\s*:\s*all\b", line) or "transition-all" in tokens:
        return ["transition: all; animate transform and opacity, named"]
    return []


def check_hype_copy(spans: list[str]) -> list[str]:
    for span in spans:
        match = _HYPE_RE.search(span)
        if match:
            return [f"hype copy {match.group(0)!r}; say what it does, with a number if there is one"]
    return []


def check_empty_action(line: str) -> list[str]:
    if re.search(r"onClick=\{\s*\(\s*\)\s*=>\s*\{\s*\}\s*\}", line):
        return ["control with an empty onClick; it implies a feature that doesn't exist"]
    if re.search(r"onClick=\{\s*\}", line) or re.search(r"onClick\s*=\s*\{\s*\}", line):
        return ["control with an empty onClick; it implies a feature that doesn't exist"]
    if re.search(r"onClick=\{(?:undefined|null)\}", line):
        return ["control with an undefined onClick; it implies a feature that doesn't exist"]
    if re.search(r"onPress=\{\s*\(\s*\)\s*=>\s*\{\s*\}\s*\}", line):
        return ["control with an empty onPress; it implies a feature that doesn't exist"]
    if re.search(r"href=[\"']#?[\"']", line):
        return ["link with an empty href; it implies a destination that doesn't exist"]
    if re.search(r"Button\(\s*action:\s*\{\s*\}", line):
        return ["Button with an empty action; it implies a feature that doesn't exist"]
    return []


def check_pressure(spans: list[str]) -> list[str]:
    for span in spans:
        for pattern in _PRESSURE_RES:
            match = pattern.search(span)
            if match:
                return [f"pressure copy {match.group(0)!r}; true, computed and sourced?"]
    return []


def check_unverified_claim(spans: list[str]) -> list[str]:
    for span in spans:
        for pattern in _UNVERIFIED_RES:
            match = pattern.search(span)
            if match:
                return [f"unverified claim {match.group(0)!r}; is it real?"]
    return []


def check_hard_shadow(line: str, tokens: list[str]) -> list[str]:
    match = re.search(
        r"box-shadow\s*:[^;]*?(\d+(?:\.\d+)?)(px|rem|em)?\s+(\d+(?:\.\d+)?)(px|rem|em)?\s+0(?:px|rem|em)?\b",
        line)
    if match and (float(match.group(1)) != 0 or float(match.group(3)) != 0):
        return ["hard offset shadow (no blur); a costume unless the brand is neobrutalist"]
    for token in tokens:
        match = re.fullmatch(r"shadow-\[(\d+)px_(\d+)px_0(?:px)?_.*\]", token)
        if match and (int(match.group(1)) != 0 or int(match.group(2)) != 0):
            return [f"hard offset shadow {token!r}; a costume unless the brand is neobrutalist"]
    return []


def check_bounce_easing(line: str, tokens: list[str]) -> list[str]:
    for match in re.finditer(r"cubic-bezier\(\s*([^)]*)\)", line):
        try:
            parts = [float(p) for p in match.group(1).split(",")]
        except ValueError:
            continue
        if len(parts) == 4 and (parts[1] < 0 or parts[1] > 1 or parts[3] < 0 or parts[3] > 1):
            return [f"overshooting cubic-bezier({match.group(1)}); ease out, don't bounce"]
    if "animate-bounce" in tokens or "@keyframes bounce" in line:
        return ["bounce easing (animate-bounce); ease out, don't bounce"]
    if re.search(r"animation\s*:[^;]*\b(bounce|elastic)\b", line):
        return ["bounce/elastic animation; ease out, don't bounce"]
    if re.search(r"ease(?:In|Out|InOut)(?:Bounce|Elastic|Back)", line):
        return ["bounce/elastic easing; ease out, don't bounce"]
    return []


def check_plural_hack(spans: list[str]) -> list[str]:
    for span in spans:
        match = re.search(r"\b\w+\(s\)", span)
        if match:
            return [f"plural hack {match.group(0)!r}; let the platform's plural rules pick the form"]
    return []


def check_native_literal(line: str) -> list[str]:
    # A value definition (val md = 16.dp) IS the token; only literals used
    # directly in a view are violations.
    if re.match(r"\s*(val|var|const val)\s+\w+\s*[:=]", line):
        return []
    found: list[str] = []
    for match in re.finditer(r"(\d+(?:\.\d+)?)\s*\.(dp|sp)\b", line):
        value = float(match.group(1))
        if value == 0:
            continue
        before = line[:match.start()]
        if "elevation" in before:
            continue  # elevation-literal owns it
        found.append(f"{match.group(0)}")
    if not found:
        for pattern in (
            r"\.padding\((?:[^)]*?,\s*)?(\d+(?:\.\d+)?)\)",
            r"\.frame\([^)]*?(?:width|height)\s*:\s*(\d+(?:\.\d+)?)",
            r"\.offset\([^)]*?(?:x|y)\s*:\s*(\d+(?:\.\d+)?)",
            r"\.font\(\.system\(size:\s*(\d+(?:\.\d+)?)",
            r"\.cornerRadius\((\d+(?:\.\d+)?)\)",
            r"GridItem\(\.fixed\((\d+(?:\.\d+)?)\)",
        ):
            for match in re.finditer(pattern, line):
                if float(match.group(1)) != 0:
                    found.append(match.group(1))
    if found:
        return [f"spacing/size literal(s) {', '.join(sorted(set(found)))}; use a token"]
    return []


def check_mono_disguise_tag(line: str, tokens: list[str]) -> list[str]:
    if "font-mono" in tokens and re.search(r"<(?:h[123]|body)\b", line):
        return ["monospace on a heading or the whole page; code faces are for code and data"]
    return []


def check_ghost_card_tailwind(line: str, tokens: list[str]) -> list[str]:
    has_border = "border" in tokens or any(
        re.fullmatch(r"border-\[1px\]", t) for t in tokens)
    has_shadow = any(
        re.fullmatch(r"shadow(?:-sm|-md|-lg|-xl|-2xl|\[.+)?", t) and t != "shadow-none"
        for t in tokens)
    if has_border and has_shadow:
        return ["1px border and a soft shadow on one card (ghost card); pick one separator"]
    return []

# ---------------------------------------------------------------------------
# Driver: one line, one file, the whole scan.
# ---------------------------------------------------------------------------

def check_line(line: str, lineno: int, path: str, kind: str, ctx: Ctx,
               has_focus_visible: bool, in_style: bool = False) -> list[Finding]:
    findings: list[Finding] = []

    def add(rule: str, messages: list[str]) -> None:
        if rule in ALIASES or ctx.allowed(rule) or not rule_applies(rule, kind):
            return
        fix = RULE_BY_ID[rule][0]
        for message in messages:
            findings.append(Finding(path, lineno, fix, rule, message))

    spans = copy_spans(line, kind)
    tokens = class_tokens(line)
    add("arbitrary-value", check_arbitrary_value(line, tokens))
    add("off-scale", check_off_scale(line, tokens, ctx))
    add("raw-color", check_raw_color(line, path, kind))
    add("elevation-literal", check_elevation_literal(line))
    add("stock-kit", check_stock_kit(line, tokens))
    add("ai-palette", check_ai_palette(line, tokens))
    add("translucent-text", check_translucent_text(line, tokens))
    add("exclaim", check_exclaim(spans))
    # Text inside <style>...</style> is code (a font stack), not UI copy:
    # only title-case reads it as text, so only it is skipped there. Every
    # other check still sees the line (CSS checks need the style block).
    add("title-case", check_title_case(spans) if not in_style else [])
    add("greeting", check_greeting(spans))
    add("justified-text", check_justified_text(line, tokens))
    add("extreme-tracking", check_extreme_tracking(line, tokens))
    add("gradient", check_gradient(line))
    add("glow", check_glow(line, tokens))
    add("emoji", check_emoji(spans))
    add("icon-circle", check_icon_circle(line))
    add("placeholder-image", check_placeholder_image(line))
    add("tracked-caps", check_tracked_caps(line, tokens))
    add("blur-content", check_blur_content(line, tokens))
    add("lorem", check_lorem(line))
    add("count-pill", check_count_pill(line))
    add("bare-delta", check_bare_delta(spans))
    add("no-focus", check_no_focus(line, has_focus_visible))
    add("gradient-text", check_gradient_text(line, tokens))
    add("fixed-width", check_fixed_width(line, tokens))
    add("side-stripe", check_side_stripe(line, tokens))
    add("section-numbers", check_section_numbers(spans, line))
    add("three-dots", check_three_dots(spans))
    add("straight-quotes", check_straight_quotes(spans))
    add("transition-all", check_transition_all(line, tokens))
    add("hype-copy", check_hype_copy(spans))
    add("empty-action", check_empty_action(line))
    add("pressure", check_pressure(spans))
    add("unverified-claim", check_unverified_claim(spans))
    add("hard-shadow", check_hard_shadow(line, tokens))
    add("bounce-easing", check_bounce_easing(line, tokens))
    add("plural-hack", check_plural_hack(spans))
    add("native-literal", check_native_literal(line))
    add("mono-disguise", check_mono_disguise_tag(line, tokens))
    add("ghost-card", check_ghost_card_tailwind(line, tokens))
    return findings


def iter_css_blocks(lines: list[str]):
    """Yield (start_lineno, selector, body) for each {...} block.

    @-rules (e.g. @media) are yielded too but callers skip them: their
    inner rules are yielded separately.
    """
    stack: list[dict] = []
    pending = ""
    for lineno, line in enumerate(lines, 1):
        opens = line.count("{")
        closes = line.count("}")
        if opens:
            before = line.split("{", 1)[0]
            selector = (pending + " " + before).strip()
            stack.append({"start": lineno, "selector": selector, "body": []})
            pending = ""
        if stack:
            stack[-1]["body"].append(line)
        if closes:
            for _ in range(closes):
                if not stack:
                    break
                block = stack.pop()
                yield block["start"], block["selector"], "\n".join(block["body"])
            pending = ""
        elif not opens and not stack:
            pending += " " + line.strip()


def scan_file(path: str, ctx: Ctx) -> list[Finding]:
    kind = file_kind(path)
    if kind == "other":
        return []
    try:
        with open(path, encoding="utf-8") as handle:
            raw_lines = handle.read().splitlines()
    except (OSError, UnicodeDecodeError):
        return []
    lines = strip_comments(raw_lines, kind, path)
    text = "\n".join(lines)
    has_focus_visible = "focus-visible" in text
    findings: list[Finding] = []

    def add(rule: str, lineno: int, message: str) -> None:
        if rule in ALIASES or ctx.allowed(rule) or not rule_applies(rule, kind):
            return
        findings.append(Finding(path, lineno, RULE_BY_ID[rule][0], rule, message))

    # Token definitions / uses for undefined-token (cross-file, resolved later).
    if kind == "web":
        for lineno, line in enumerate(lines, 1):
            for match in re.finditer(r"--([\w-]+)\s*:", line):
                ctx.defined_tokens.add(match.group(1))
            for match in re.finditer(r"var\(\s*--([\w-]+)", line):
                ctx.token_uses.append((path, lineno, match.group(1)))

    # Track <style> blocks: only check_title_case skips their lines (see
    # check_line); every other check still reads the CSS.
    in_style = False
    for lineno, line in enumerate(lines, 1):
        low = line.lower()
        if "<style" in low:
            in_style = True
        findings.extend(check_line(line, lineno, path, kind, ctx,
                                   has_focus_visible, in_style))
        if "</style" in low:
            in_style = False

    # ---- file-level checks ---------------------------------------------
    if kind == "web":
        h1_lines = [i for i, line in enumerate(lines, 1)
                    if re.search(r"<h1[\s>]", line)]
        for lineno in h1_lines[1:]:
            add("multiple-h1", lineno,
                "more than one <h1> on the page; section titles are labels, not h1")

        if "color-scheme:" not in text:
            for lineno, line in enumerate(lines, 1):
                if ("dark:" in line or "prefers-color-scheme: dark" in line
                        or 'data-theme="dark"' in line or 'data-theme=\'dark\'' in line):
                    add("no-color-scheme", lineno,
                        "dark theme with no color-scheme; form controls and scrollbars stay light")
                    break

        if "prefers-reduced-motion" not in text:
            for lineno, line in enumerate(lines, 1):
                if ("@keyframes" in line or re.search(r"\banimation\s*:", line)
                        or re.search(r"\btransition\s*:", line)
                        or "animate-" in line):
                    add("no-reduced-motion", lineno,
                        "animation with no prefers-reduced-motion alternative in this file")
                    break

        if "aria-expanded" not in text:
            for lineno, line in enumerate(lines, 1):
                if "<nav" in line and "hidden" in line:
                    add("hidden-nav", lineno,
                        "nav links hidden on phones with no menu button (no aria-expanded in this file)")
                    break

        # Same card repeated with a number inside (#40/#65, heuristic).
        class_counts: dict[str, list[int]] = {}
        component_counts: dict[str, list[int]] = {}
        for lineno, line in enumerate(lines, 1):
            for match in _CLASS_ATTR_RE.finditer(line):
                value = match.group(1)
                if re.search(r"card|stat|tile", value, re.IGNORECASE):
                    class_counts.setdefault(value, []).append(lineno)
            for match in re.finditer(r"<([A-Z]\w*(?:Card|Tile|Stat)\w*)\b", line):
                component_counts.setdefault(match.group(1), []).append(lineno)
        for value, linenos in list(class_counts.items()) + list(component_counts.items()):
            if len(linenos) >= 3:
                add("card-sameness", linenos[0],
                    f"same card {value!r} repeated {len(linenos)} times (heuristic); "
                    "a row of stat tiles?")
                break

        # CSS blocks: ghost-card and mono-disguise.
        for start, selector, body in iter_css_blocks(lines):
            if selector.startswith("@"):
                continue
            if (re.search(r"border\s*:\s*1px\b|border-width\s*:\s*1px\b", body)
                    and "box-shadow:" in body):
                add("ghost-card", start,
                    "1px border and a soft shadow on one card (ghost card); pick one separator")
            if (re.search(r"(^|[\s,>+~])(h1|h2|h3|body)\b", selector)
                    and re.search(r"font-family\s*:[^;]*\bmono", body)):
                add("mono-disguise", start,
                    "monospace on a heading or the whole page; code faces are for code and data")

    # Map/camera under a permanent tab bar (#59, heuristic; web and native).
    if re.search(r"\b(MapView|GoogleMap|AppleMap|CameraView)\b|<Map\b|Camera\(",
                 text):
        tab_match = re.search(
            r"\b(TabBar|BottomNavigation|NavigationBar|TabView)\b|bottom-navigation",
            text)
        if tab_match:
            lineno = text[:tab_match.start()].count("\n") + 1
            add("canvas-tabbar", lineno,
                "map/camera with a permanent tab bar (heuristic); let the chrome float")

    seen: set[tuple[str, int, str]] = set()
    unique: list[Finding] = []
    for finding in findings:
        if finding.key() not in seen:
            seen.add(finding.key())
            unique.append(finding)
    return unique


def collect_files(paths: list[str]) -> list[str]:
    collected: list[str] = []
    for path in paths:
        if os.path.isfile(path):
            collected.append(path)
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS
                                 and not d.startswith("."))
                for name in sorted(files):
                    full = os.path.join(root, name)
                    if file_kind(full) in ("web", "native"):
                        collected.append(full)
        else:
            print(f"slop-scan.py: error: no such file or directory: {path}",
                  file=sys.stderr)
            raise SystemExit(2)
    return collected


def parse_scale(text: str, name: str) -> list[int]:
    try:
        values = [int(part) for part in re.split(r"[,\s]+", text.strip()) if part]
    except ValueError:
        print(f"slop-scan.py: error: --{name} must be comma-separated integers",
              file=sys.stderr)
        raise SystemExit(2)
    if not values or any(value < 0 for value in values):
        print(f"slop-scan.py: error: --{name} must be non-empty non-negative integers",
              file=sys.stderr)
        raise SystemExit(2)
    return sorted(set(values))


def print_list_rules() -> None:
    print(f"slop-scan.py {VERSION} — {len(RULES)} rules "
          "(checklist.md, Automatic checks)")
    for rule_id, fix, reads, text in RULES:
        print(f"  #{fix:<3} {rule_id:<20} {reads:<6} {text}")


def _github_escape(text: str) -> str:
    return (text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Static scanner for the Unslop design skill "
                    "(checklist.md, Automatic checks).",
        epilog="Exit code: 0 no findings, 1 findings, 2 usage error.",
    )
    parser.add_argument("paths", nargs="*", help="files or directories to scan")
    parser.add_argument("--scale", default=None,
                        help="spacing scale in px (default: 4,8,12,16,24,32,48,64)")
    parser.add_argument("--type-scale", default=None,
                        help="type scale in px (default: 12,14,16,18,20,24,30,36,48)")
    parser.add_argument("--allow", default="",
                        help="comma-separated rule ids to skip "
                             "(e.g. tracked-caps,off-scale); #NN allows a fix number")
    parser.add_argument("--list-rules", action="store_true",
                        help="print every rule id with its fix number and stop")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--json", action="store_true", help="print findings as JSON")
    group.add_argument("--github", action="store_true",
                       help="print findings as GitHub Actions annotations")
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {VERSION}")
    args = parser.parse_args(argv)

    if args.list_rules:
        print_list_rules()
        return 0
    if not args.paths:
        parser.error("at least one path is required")

    spacing = (parse_scale(args.scale, "scale") if args.scale
               else list(DEFAULT_SPACING_SCALE))
    type_scale = (parse_scale(args.type_scale, "type-scale") if args.type_scale
                  else list(DEFAULT_TYPE_SCALE))
    allow = {token.strip() for token in args.allow.split(",") if token.strip()}

    ctx = Ctx(spacing=spacing, type_scale=type_scale,
              radius=list(DEFAULT_RADIUS_SCALE), allow=allow)
    files = collect_files(args.paths)

    findings: list[Finding] = []
    for path in files:
        findings.extend(scan_file(path, ctx))

    # undefined-token is resolved cross-file, after every file was scanned.
    if not ctx.allowed("undefined-token") and rule_applies("undefined-token", "web"):
        seen_uses: set[tuple[str, int, str]] = set()
        for path, lineno, name in ctx.token_uses:
            if name in ctx.defined_tokens or (path, lineno, name) in seen_uses:
                continue
            seen_uses.add((path, lineno, name))
            findings.append(Finding(
                path, lineno, 1, "undefined-token",
                f"token --{name} used but defined nowhere in the scanned files"))

    findings.sort(key=lambda f: (f.file, f.line, f.fix, f.rule))

    if args.json:
        print(json.dumps({
            "version": 1,
            "total": len(findings),
            "findings": [
                {"file": f.file, "line": f.line, "fix": f.fix,
                 "rule": f.rule, "message": f.message}
                for f in findings
            ],
        }, indent=2))
    elif args.github:
        for f in findings:
            print(f"::warning file={_github_escape(f.file)},line={f.line},"
                  f"title=unslop #{f.fix} {f.rule}::"
                  f"{_github_escape(f.message)}")
    else:
        for f in findings:
            print(f"{f.file}:{f.line}: [#{f.fix}] {f.rule}: {f.message}")
        if findings:
            print(f"\n{len(findings)} finding(s) in {len(files)} file(s).",
                  file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
