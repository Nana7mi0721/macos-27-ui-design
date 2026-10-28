#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_style.py - the macOS 27 ("Liquid Glass") style linter.

Checks HTML / CSS / JSX / TSX / Vue / Svelte source against the frozen token set in
``assets/macos27.tokens.json`` and reports the MAC001-MAC012 violation catalogue.

    python tools/check_style.py assets/macos27.css assets/recipes
    python tools/check_style.py --dir src/
    python tools/check_style.py --json src/ > style-report.json
    python tools/check_style.py --fix-suggest src/App.tsx
    python tools/check_style.py --only MAC005,MAC010 src/
    python tools/check_style.py --self-test

Directories are walked recursively, skipping dot-directories and the usual build and
dependency trees (``node_modules``, ``dist``, ``build``, ``target``, ``vendor``,
``venv``, ``coverage``, ``__pycache__``). In markdown, only fenced code blocks are
linted, so a page that merely talks about a colour is never reported. ``--no-recursive``
and ``--exclude`` narrow a run further.

A path named on the command line that does not exist is an ERROR, not a note: it is
reported on stdout with the code ``PATH``, counted in the summary, and the run exits
``1``, so a wrapper that keeps only stdout cannot read a typo as a clean run. A path
that resolves but holds nothing to lint (an empty directory, or one with no lintable
file in it) stays a pass with ``0 files checked`` - read that count, because a run that
checked nothing is not a pass.

Output format (one line per finding)::

    path:line: SEVERITY code message

Exit codes: ``0`` clean, ``1`` errors found, ``2`` bad invocation / tokens missing.

Dependency-free Python 3.8+, runs on Windows (no POSIX-only APIs, no ANSI escapes).
Every allowed value - colours, control heights, radii, font sizes, the type scale,
the font stack, the focus ring - is read from the token file at runtime. Nothing in
this script hardcodes a design value.

Inline escape hatches, for values the kit genuinely permits outside the token set:

    /* check_style: ignore-file */                  skip this file
    /* check_style: allow-next-line MAC001 */       suppress one code on the next line
    /* check_style: allow */                        suppress everything on this line
"""

from __future__ import annotations

import argparse
import contextlib
import fnmatch
import io
import json
import os
import re
import sys
import tempfile

VERSION = "1.1.0"

# --------------------------------------------------------------------------------------
# Violation catalogue
# --------------------------------------------------------------------------------------

CODES = {
    "MAC001": (
        "error",
        "Colour is not in assets/macos27.tokens.json. A near-miss within delta 8 is "
        "reported as a warning naming the closest token.",
    ),
    "MAC002": ("error", "Control height is not one of the five token sizes."),
    "MAC003": ("error", "border-radius does not match the radius token for the control size."),
    "MAC004": ("error", "font-size is outside the macOS 27 type scale."),
    "MAC005": ("error", "Single-layer box-shadow on a window/popover/menu/glass surface."),
    "MAC006": ("error", "outline is used instead of the two-layer focus-ring recipe."),
    "MAC007": ("error", "Emoji used as an icon."),
    "MAC008": ("error", "Generic font stack instead of the SF Pro stack."),
    "MAC009": ("error", "Pure #000 / #fff background inside a dark-mode rule."),
    "MAC010": ("error", "backdrop-filter without a matching translucent fill."),
    "MAC011": ("error", "iOS-sized control (height >= 32 px) on a desktop surface."),
    "MAC012": ("warning", "One radius value applied uniformly across different component families."),
}

NEAR_MISS_DELTA = 8.0  # max per-channel distance (0-255 scale) still called a near-miss

# --------------------------------------------------------------------------------------
# Character classes
# --------------------------------------------------------------------------------------

# Ranges whose characters are emoji-presentation by default.
EMOJI_RANGES = (
    (0x1F1E6, 0x1F1FF),  # regional indicators (flags)
    (0x1F300, 0x1F5FF),  # misc symbols and pictographs
    (0x1F600, 0x1F64F),  # emoticons
    (0x1F680, 0x1F6FF),  # transport and map
    (0x1F900, 0x1F9FF),  # supplemental symbols and pictographs
    (0x1FA70, 0x1FAFF),  # symbols and pictographs extended-A
    (0x2B00, 0x2BFF),    # star / arrow emoji (2B50, 2B55, ...)
)

# 2600-27BF symbols that render as emoji on their own (Emoji_Presentation=Yes) plus the
# bare icon glyphs an agent reaches for when it wants a settings / warning / pencil icon.
# Characters that render as text by default and that the kit genuinely uses - 2713 check
# mark, 2605 star, the arrow block, and the SF Symbols keyboard glyphs 2318 2325 21E7
# 2303 238B 232B - are deliberately absent.
EMOJI_SINGLETONS = frozenset(
    [
        0x2600, 0x2601, 0x2602, 0x2603, 0x2604, 0x260E, 0x2614, 0x2615, 0x267F, 0x2693,
        0x26A1, 0x26AA, 0x26AB, 0x26BD, 0x26BE, 0x26C4, 0x26C5, 0x26CE, 0x26D4, 0x26EA,
        0x26F2, 0x26F3, 0x26F5, 0x26FA, 0x26FD, 0x2705, 0x270A, 0x270B, 0x2728, 0x274C,
        0x274E, 0x2753, 0x2754, 0x2755, 0x2757, 0x2795, 0x2796, 0x2797, 0x27A1, 0x27B0,
        0x27BF,
        # bare icon glyphs (text-presentation by default, still an emoji-as-icon)
        0x2699, 0x26A0, 0x270F, 0x2702, 0x2708, 0x2709, 0x2714, 0x2744, 0x2764, 0x267B,
        0x2611,
    ]
)

VS16 = 0xFE0F  # variation selector-16: "render the previous character as emoji"

# The emoji scan only has to look at non-ASCII characters; on a masked copy of a file
# everything outside the region being linted is blanks.
NON_ASCII = re.compile(r"[^\x00-\x7f]")

# Fonts that are never part of the macOS 27 stack.
BANNED_FONTS = (
    "arial", "roboto", "inter", "open sans", "lato", "poppins", "montserrat", "nunito",
    "raleway", "ubuntu", "noto sans", "source sans", "ibm plex sans", "work sans",
    "dm sans", "manrope", "geist", "figtree", "space grotesk", "comic sans", "verdana",
    "tahoma", "trebuchet",
)

# Families that identify the system font. Present anywhere -> the stack is acceptable.
APPLE_FONTS = ("sf pro", "-apple-system", "blinkmacsystemfont", "sf mono", "sf compact")

GENERIC_FAMILIES = frozenset(
    [
        "sans-serif", "serif", "monospace", "cursive", "fantasy", "system-ui",
        "ui-sans-serif", "ui-serif", "ui-monospace", "ui-rounded", "inherit",
        "initial", "unset", "revert", "revert-layer", "-webkit-body",
    ]
)

# --------------------------------------------------------------------------------------
# Selector classification
# --------------------------------------------------------------------------------------

# Component families carried by metric.radius. Order matters: the first match wins.
FAMILY_PATTERNS = (
    ("checkbox", r"checkbox|check-box|checkmark|\bchecks?\b|\bswitch\b|toggle|\bradio\b"),
    ("button", r"\bbtn\b|button|push-button|pull-down|pop-up"),
    ("well", r"text-?field|\binput\b|inputfield|search-?field|\bwell\b|textarea|combo-?box|"
             r"segmented|\bselect\b|picker"),
    ("menu", r"\bmenu\b|dropdown|context-menu|popup-menu"),
    ("popover", r"popover|flyout|inspector-panel"),
    ("tooltip", r"tooltip|help-tag"),
    ("groupbox", r"group-?box|fieldset"),
    ("window", r"\bwindow\b|titlebar|title-bar|\bdialog\b|\bsheet\b"),
    ("alert", r"\balert\b|\bmodal\b"),
    ("notification", r"notification|\btoast\b|\bbanner\b"),
)

CONTROL_FAMILIES = ("button", "well", "checkbox")
SURFACE_FAMILIES = ("menu", "popover", "tooltip", "groupbox", "window", "alert", "notification")

# Selectors that describe a whole application window / desktop root. The kit's dark
# window fill is literally #000000 for a window with a sidebar, so pure black is legal
# here and nowhere else.
WINDOW_ROOT = r"^(html|body|:root|#root|#app|\.app|\.mac-window|\.window-frame|\.desktop)$"

# Keywords that hint at the control size when no height is present in the same rule.
SIZE_WORDS = (
    ("xlarge", r"(?<![a-z])xlarge(?![a-z])|(?<![a-z])extra-large(?![a-z])|(?<![a-z])xl(?![a-z])"),
    ("large", r"(?<![a-z])large(?![a-z])|(?<![a-z])lg(?![a-z])"),
    ("mini", r"(?<![a-z])mini(?![a-z])|(?<![a-z])xs(?![a-z])"),
    ("small", r"(?<![a-z])small(?![a-z])|(?<![a-z])sm(?![a-z])"),
    ("regular", r"(?<![a-z])regular(?![a-z])|(?<![a-z])medium(?![a-z])"),
)

GENERIC_DECL = re.compile(r"([-A-Za-z_][-A-Za-z0-9_]*)\s*:")
STYLE_TAG = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S | re.I)
STYLED_TMPL = re.compile(
    r"(?:styled\.[A-Za-z0-9_.]+|styled\([^)]*\)|\bcss\b|\bkeyframes\b|\bcreateGlobalStyle\b)"
    r"\s*`(.*?)`",
    re.S,
)
STYLE_ATTR = re.compile(r"\bstyle\s*=\s*([\"'])(.*?)\1", re.S | re.I)
CLASS_ATTR = re.compile(r"\b(?:class|className)\s*=\s*([\"'])(.*?)\1", re.S | re.I)
PRESENTATION_ATTR = re.compile(
    r"\b(fill|stroke|stop-color|flood-color|lighting-color|bgcolor)\s*=\s*([\"'])([^\"']*)\2",
    re.I,
)
URL_FUNC = re.compile(r"url\((?:[^()]|\([^()]*\))*\)", re.I)
BLANK_ATTRS = ("href", "xlink:href", "to", "id", "for")
PRAGMA = re.compile(
    r"check_style\s*:\s*(ignore-file|allow-next-line|allow)(?:\s+((?:MAC\d{3}[,\s]*)+))?",
    re.I,
)


def code_list(text):
    return [c.upper() for c in re.findall(r"MAC\d{3}", text or "")]


# --------------------------------------------------------------------------------------
# Colour parsing
# --------------------------------------------------------------------------------------

HEX_RE = re.compile(r"#([0-9A-Fa-f]{8}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{4}|[0-9A-Fa-f]{3})(?![0-9A-Fa-f])")
FUNC_COLOR_RE = re.compile(r"\b(rgba?|hsla?)\s*\(([^()]*)\)", re.I)
HEX_COLOR_LITERAL = re.compile(r"^#[0-9A-Fa-f]{3,8}$")


def parse_color(text):
    """Return (r, g, b, a) with r/g/b in 0-255 and a in 0-1, or None."""
    if not text:
        return None
    s = text.strip()
    m = HEX_RE.fullmatch(s)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0
        return (float(r), float(g), float(b), a)
    m = FUNC_COLOR_RE.fullmatch(s)
    if not m:
        return None
    fn = m.group(1).lower()
    body = m.group(2).replace("/", " ").replace(",", " ")
    parts = [p for p in body.split() if p]
    if fn.startswith("rgb"):
        if len(parts) not in (3, 4):
            return None
        try:
            rgb = [_num(p, 255.0) for p in parts[:3]]
            a = _alpha(parts[3]) if len(parts) == 4 else 1.0
        except ValueError:
            return None
        return (rgb[0], rgb[1], rgb[2], a)
    if len(parts) not in (3, 4):
        return None
    try:
        h = float(parts[0].rstrip("deg")) % 360.0 / 360.0
        sat = _num(parts[1], 100.0) / 100.0
        lig = _num(parts[2], 100.0) / 100.0
        a = _alpha(parts[3]) if len(parts) == 4 else 1.0
    except ValueError:
        return None
    r, g, b = _hsl_to_rgb(h, sat, lig)
    return (r * 255.0, g * 255.0, b * 255.0, a)


def _num(tok, scale):
    tok = tok.strip()
    if tok.endswith("%"):
        return float(tok[:-1]) / 100.0 * scale
    return float(tok)


def _alpha(tok):
    tok = tok.strip()
    if tok.endswith("%"):
        return max(0.0, min(1.0, float(tok[:-1]) / 100.0))
    return max(0.0, min(1.0, float(tok)))


def _hsl_to_rgb(h, s, l):
    if s == 0:
        return (l, l, l)

    def hue(p, q, t):
        if t < 0:
            t += 1
        if t > 1:
            t -= 1
        if t < 1 / 6.0:
            return p + (q - p) * 6 * t
        if t < 1 / 2.0:
            return q
        if t < 2 / 3.0:
            return p + (q - p) * (2 / 3.0 - t) * 6
        return p

    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q
    return (hue(p, q, h + 1 / 3.0), hue(p, q, h), hue(p, q, h - 1 / 3.0))


def find_colors(value):
    """Return [(literal, rgba, offset)] for every colour literal in a value."""
    out = []
    for m in FUNC_COLOR_RE.finditer(value):
        rgba = parse_color(m.group(0))
        if rgba is not None:
            out.append((m.group(0), rgba, m.start()))
    for m in HEX_RE.finditer(value):
        rgba = parse_color(m.group(0))
        if rgba is not None:
            out.append((m.group(0), rgba, m.start()))
    out.sort(key=lambda item: item[2])
    return out


# --------------------------------------------------------------------------------------
# Token loading
# --------------------------------------------------------------------------------------

class Tokens(object):
    """Runtime view of assets/macos27.tokens.json. Every rule value comes from here."""

    def __init__(self, data, source):
        self.data = data
        self.source = source
        self.colors = {}            # rgba key -> label
        self.color_entries = []     # (rgb tuple, alpha, label, literal)
        self.focus_ring = []        # [(literal, rgba, width)]
        self.font_stack = "SF Pro"
        self.font_sizes = []
        self.control_heights = {}
        self.radii = {}
        self._load()

    # -- loading -----------------------------------------------------------------
    def _load(self):
        self._walk(self.data, "")
        typ = self.data.get("typography", {})
        stacks = [
            v.get("fontStack") for v in typ.values()
            if isinstance(v, dict) and v.get("fontStack")
        ]
        if stacks:
            self.font_stack = stacks[0]
        self.font_sizes = sorted(
            {int(v["fontSize"]) for v in typ.values() if isinstance(v, dict) and "fontSize" in v}
        )
        self.control_heights = dict(self.data.get("metric", {}).get("controlHeight", {}))
        self.radii = dict(self.data.get("metric", {}).get("radius", {}))
        for layer in self.data.get("global", {}).get("focusRing", []):
            rgba = parse_color(layer.get("color", ""))
            if rgba:
                self.focus_ring.append((layer.get("color"), rgba, layer.get("width")))
        self.height_to_size = {}
        for name, px in self.control_heights.items():
            self.height_to_size.setdefault(float(px), name)
        # metric.toggle describes a checkbox row, the checkbox box itself and the switch
        # control, all at legitimate and different heights, so the checkbox family accepts
        # the union of those three.  switchKnobHeight / switchWidth / switchKnobTravel are
        # the dimensions of inner parts and of the width, which a control-height check must
        # not constrain (see NONBOX_SUBJECT_RE).
        metric = self.data.get("metric", {})
        toggle = metric.get("toggle", {}) if isinstance(metric.get("toggle"), dict) else {}
        extra = set()
        for key in ("checkboxRow", "checkboxBox", "switchHeight"):
            value = toggle.get(key)
            if isinstance(value, dict):
                extra.update(float(v) for v in value.values())
            elif isinstance(value, (int, float)):
                extra.add(float(value))
        self.toggle_heights = extra
        self.height_ladder = sorted(set(float(v) for v in self.control_heights.values()) | extra)

    def height_ladder_for(self, family):
        """The heights a control of this family may declare."""
        if family == "checkbox":
            return self.height_ladder
        return sorted(set(float(v) for v in self.control_heights.values()))

    def _walk(self, node, path):
        if isinstance(node, dict):
            for key, value in node.items():
                self._walk(value, (path + "." + str(key)) if path else str(key))
        elif isinstance(node, list):
            for i, value in enumerate(node):
                self._walk(value, "%s[%d]" % (path, i))
        elif isinstance(node, str):
            s = node.strip()
            if not (s.startswith("#") or re.match(r"(?i)^(rgb|hsl)a?\s*\(", s)):
                return
            rgba = parse_color(s)
            if rgba is None:
                return
            label = _token_label(path)
            key = _rgba_key(rgba)
            if key not in self.colors or len(label) < len(self.colors[key]):
                self.colors[key] = label
            self.color_entries.append(((rgba[0], rgba[1], rgba[2]), rgba[3], label, s))

    # -- queries -----------------------------------------------------------------
    def nearest(self, rgba):
        best = None
        for rgb, alpha, label, literal in self.color_entries:
            delta = max(
                abs(rgb[0] - rgba[0]), abs(rgb[1] - rgba[1]), abs(rgb[2] - rgba[2]),
                abs(alpha - rgba[3]) * 255.0,
            )
            if best is None or delta < best[0]:
                best = (delta, label, literal)
        return best

    def is_token_color(self, rgba):
        return _rgba_key(rgba) in self.colors

    def radius_for(self, family, size):
        """Expected radius for a component family at a control size, or None."""
        if family == "button":
            table = self.radii.get("button", {})
        elif family == "checkbox":
            table = self.radii.get("checkbox", {})
        elif family == "well":
            table = self.radii.get("well", {}) or self.radii.get("control", {})
        elif family in ("menu", "popover", "tooltip", "groupbox", "window", "alert",
                        "notification"):
            return self.radii.get(family)
        else:
            table = self.radii.get("control", {})
        if not isinstance(table, dict):
            return None
        return table.get(size)

    def pill(self):
        return float(self.radii.get("pill", 9999))

    def all_radii(self):
        values = set()

        def walk(node):
            if isinstance(node, dict):
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)
            elif isinstance(node, (int, float)) and not isinstance(node, bool):
                values.add(float(node))

        walk(self.radii)
        values.discard(self.pill())
        return values


def _rgba_key(rgba):
    return (round(rgba[0], 1), round(rgba[1], 1), round(rgba[2], 1), round(rgba[3], 3))


def _token_label(path):
    p = re.sub(r"\.(fills|shadows|borders)\[\d+\]\.color$", "", path)
    if p.endswith(".color"):
        p = p[:-6]
    return p


def load_tokens(path):
    with io.open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return Tokens(data, path)


def default_token_candidates(script_dir):
    return [
        os.path.join(script_dir, os.pardir, "assets", "macos27.tokens.json"),
        os.path.join(os.getcwd(), "assets", "macos27.tokens.json"),
        os.path.join(os.getcwd(), "macos-27-ui-design", "assets", "macos27.tokens.json"),
    ]


# --------------------------------------------------------------------------------------
# Source masking
# --------------------------------------------------------------------------------------

def file_kind(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".js", ".mjs", ".cjs", ".ts"):
        return "js"
    if ext in (".jsx", ".tsx"):
        return "jsx"
    if ext in (".vue", ".svelte"):
        return "sfc"
    if ext in (".html", ".htm"):
        return "markup"
    if ext in (".md", ".markdown", ".mdx"):
        return "md"
    return "css"


# Fenced code in markdown. Prose is never linted; only the code an agent would
# copy out of a recipe or a reference page is.
FENCE_OPEN = re.compile(r"^[ \t]*(`{3,}|~{3,})[ \t]*([A-Za-z0-9_+#.-]*)[^\n]*$", re.M)
FENCE_KINDS = {
    "css": "css", "scss": "css", "postcss": "css", "less": "css", "stylus": "css",
    "html": "markup", "htm": "markup", "xml": "markup", "svg": "markup", "markup": "markup",
    "js": "js", "javascript": "js", "mjs": "js", "cjs": "js", "node": "js",
    "ts": "js", "typescript": "js",
    "jsx": "jsx", "tsx": "jsx",
    "vue": "sfc", "svelte": "sfc",
}
# Fences whose contents are not web UI source (documentation, shell transcripts,
# native code, data files). They are skipped instead of being parsed as CSS.
FENCE_SKIP = {
    "bash", "sh", "shell", "shellsession", "console", "zsh", "powershell", "ps1", "cmd", "bat",
    "json", "json5", "jsonc", "yaml", "yml", "toml", "ini", "conf", "properties", "env",
    "text", "txt", "plaintext", "plain", "output", "log", "diff", "patch", "http",
    "csv", "tsv", "sql", "md", "markdown", "mermaid", "dot", "gv",
    "swift", "objectivec", "objc", "c", "cpp", "cs", "java", "kt", "kotlin",
    "python", "py", "ruby", "rb", "go", "rust", "rs", "php", "perl", "lua", "r",
}
HTML_HINT = re.compile(
    r"<\s*(?:!doctype|html|head|body|style|script|div|span|button|input|label|select|"
    r"textarea|template|svg|img|table|ul|ol|li|nav|aside|main|header|footer|section)\b",
    re.I,
)


def markdown_fences(text):
    """[(start, end, kind, lang)] of every fenced code block worth linting."""
    out = []
    pos = 0
    total = len(text)
    while pos < total:
        m = FENCE_OPEN.search(text, pos)
        if not m:
            break
        char = m.group(1)[0]
        width = len(m.group(1))
        body = m.end() + 1 if m.end() < total and text[m.end()] == "\n" else m.end()
        close = re.compile(
            r"^[ \t]*" + re.escape(char) + "{%d,}[ \t]*$" % width, re.M
        ).search(text, body)
        end = close.start() if close else total
        pos = close.end() if close else total
        lang = (m.group(2) or "").strip().lower()
        if lang in FENCE_SKIP:
            continue
        kind = FENCE_KINDS.get(lang)
        if kind is None:
            if lang:
                continue
            # An untagged fence: HTML if it carries markup, otherwise CSS.
            kind = "markup" if HTML_HINT.search(text, body, end) else "css"
        out.append((body, end, kind, lang))
    return out


def strip_comments(text, kind):
    """Blank comment bodies, keeping offsets and newlines so line numbers stay valid."""
    out = list(text)
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            end = text.find("*/", i + 2)
            end = n if end < 0 else end + 2
            _blank(out, text, i, end)
            i = end
        elif text.startswith("<!--", i):
            end = text.find("-->", i + 4)
            end = n if end < 0 else end + 3
            _blank(out, text, i, end)
            i = end
        elif kind in ("js", "jsx") and ch == "/" and i + 1 < n and text[i + 1] == "/":
            prev = text[i - 1] if i else ""
            head = text[text.rfind("\n", 0, i) + 1:i]
            if prev not in ":\\" and head.count('"') % 2 == 0 and head.count("'") % 2 == 0:
                end = text.find("\n", i)
                end = n if end < 0 else end
                _blank(out, text, i, end)
                i = end
            else:
                i += 1
        else:
            i += 1
    return "".join(out)


def _blank(out, text, start, end):
    for k in range(start, min(end, len(text))):
        if out[k] != "\n":
            out[k] = " "


def blank_spans(text, spans):
    if not spans:
        return text
    out = list(text)
    for start, end in spans:
        for k in range(max(0, start), min(len(text), end)):
            if out[k] != "\n":
                out[k] = " "
    return "".join(out)


def mask_urls(text):
    return blank_spans(text, [(m.start(), m.end()) for m in URL_FUNC.finditer(text)])


def mask_anchor_attributes(text):
    """Blank href="#..."-style attribute values that a colour scanner would read as hex."""
    spans = []
    for name in BLANK_ATTRS:
        pattern = re.compile(r"\b" + re.escape(name) + r"\s*=\s*([\"'])(.*?)\1", re.S | re.I)
        for m in pattern.finditer(text):
            spans.append((m.start(2), m.end(2)))
    return blank_spans(text, spans)


def css_regions(text, kind):
    """Return [(start, end)] of regions that hold CSS declarations."""
    if kind == "css":
        return [(0, len(text))]
    regions = []
    if kind in ("markup", "sfc"):
        for m in STYLE_TAG.finditer(text):
            regions.append((m.start(1), m.end(1)))
    if kind in ("js", "jsx"):
        for m in STYLED_TMPL.finditer(text):
            regions.append((m.start(1), m.end(1)))
    return regions


def line_index(text):
    starts = [0]
    for m in re.finditer("\n", text):
        starts.append(m.end())
    return starts


def line_of(starts, offset):
    lo, hi = 0, len(starts) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if starts[mid] <= offset:
            lo = mid
        else:
            hi = mid - 1
    return lo + 1


def read_value(text, start):
    """Read a declaration value from `start`, stopping at `;`, newline, brace or the next
    `identifier:` pair (so a JSX object literal does not swallow the whole literal)."""
    out = []
    depth = 0
    quote = None
    i = start
    n = len(text)
    while i < n:
        ch = text[i]
        if quote:
            out.append(ch)
            if ch == quote and text[i - 1] != "\\":
                quote = None
            i += 1
            continue
        if ch in "\"'`":
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        if depth == 0:
            if ch in ";\n{}":
                break
            if ch == "," and GENERIC_DECL.match(text[i + 1:i + 40]):
                break
        out.append(ch)
        i += 1
    return "".join(out).strip(), i


IMPORTANT_RE = re.compile(r"\s*!\s*important\s*$", re.I)


def clean_value(value):
    return IMPORTANT_RE.sub("", " ".join(value.split())).strip()


# --------------------------------------------------------------------------------------
# CSS parsing
# --------------------------------------------------------------------------------------

class Decl(object):
    __slots__ = ("prop", "value", "line", "col", "raw")

    def __init__(self, prop, value, line, col, raw):
        self.prop = prop
        self.value = value
        self.line = line
        self.col = col
        self.raw = raw


class Rule(object):
    __slots__ = ("selector", "line", "dark", "decls")

    def __init__(self, selector, line, dark):
        self.selector = selector
        self.line = line
        self.dark = dark
        self.decls = []


def is_dark_prelude(prelude):
    p = prelude.lower()
    if "prefers-color-scheme" not in p or "dark" not in p:
        return False
    return "light" not in p


def parse_css(text, starts=None):
    """Tolerant CSS / CSS-in-JS scanner -> list of Rule with 1-based line numbers."""
    if starts is None:
        starts = line_index(text)
    rules = []
    stack = []
    buf = []
    stmt_line = 1
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch == "{":
            prelude = "".join(buf).strip()
            buf = []
            dark = any(ctx.get("dark") for ctx in stack)
            if prelude.startswith("@"):
                stack.append({"type": "at", "dark": dark or is_dark_prelude(prelude)})
            else:
                rule = Rule(" ".join(prelude.split()), stmt_line, dark)
                stack.append({"type": "rule", "rule": rule})
                rules.append(rule)
        elif ch == "}":
            if stack:
                stack.pop()
            buf = []
        elif ch == ";":
            raw = "".join(buf)
            buf = []
            _add_decl(raw, stmt_line, stack)
        elif not buf and ch in " \t\r\n":
            pass  # leading whitespace of the next statement: do not start the buffer
        else:
            if not buf:
                stmt_line = line_of(starts, i)
            buf.append(ch)
        i += 1
    return rules


def _add_decl(raw, line, stack):
    target = None
    for ctx in reversed(stack):
        if ctx.get("type") == "rule":
            target = ctx["rule"]
            break
    if target is None or ":" not in raw:
        return
    prop, _, value = raw.partition(":")
    prop = prop.strip().lower()
    if not prop or any(c in prop for c in "{}"):
        return
    value = clean_value(value)
    if value:
        target.decls.append(Decl(prop, value, line, 1, "%s: %s" % (prop, value)))


# --------------------------------------------------------------------------------------
# Helpers for values
# --------------------------------------------------------------------------------------

LENGTH_RE = re.compile(r"^(\d+(?:\.\d+)?)px$", re.I)


def px_value(value):
    m = LENGTH_RE.match((value or "").strip())
    if not m:
        return None
    return float(m.group(1))


def split_layers(value):
    """Split a comma-separated value list at depth 0 (shadows, gradients, ...)."""
    out = []
    depth = 0
    cur = []
    quote = None
    for i, ch in enumerate(value):
        if quote:
            cur.append(ch)
            if ch == quote and value[i - 1] != "\\":
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            cur.append(ch)
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch == "," and depth == 0:
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    if "".join(cur).strip():
        out.append("".join(cur).strip())
    return out


def normalize_selector(selector):
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "-", selector or "")
    return s.lower()


def selector_subject(part):
    """The compound selector a rule part actually applies to (its last compound).

    Family and metric checks must look at the subject only: in `.btn .spinner` the
    rule styles the spinner, and the button height ladder does not apply to it.
    """
    part = (part or "").strip()
    depth = 0
    quote = ""
    last = 0
    i = 0
    while i < len(part):
        ch = part[i]
        if quote:
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
        elif ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        elif depth == 0 and (ch in ">+~" or ch.isspace()):
            j = i
            while j < len(part) and (part[j] in ">+~" or part[j].isspace()):
                j += 1
            if j < len(part):
                last = j
            i = j
            continue
        i += 1
    return part[last:]


PSEUDO_ELEMENT_RE = re.compile(
    r"::|:(before|after|first-line|first-letter|marker|placeholder|selection|backdrop)\b"
)
NONBOX_SUBJECT_RE = re.compile(
    r"\[type\s*=\s*[\"']?(range|color|file|hidden)[\"']?\]|::-webkit-slider|::-moz-range"
    r"|::-webkit-progress|\bprogress\b|\bmeter\b|\bscrollbar\b"
    # Inner parts of a control: sized by their own metrics (metric.toggle.switchKnob*,
    # metric.progress.*) and never by metric.controlHeight.  `.icon-button` is a real
    # control, so `icon` exempts only subjects that are not themselves a button.
    r"|\b(knob|thumb|indicator|dot|caret|spinner|glyph|ripple|chevron|checkmark)\b"
    r"|\bicon\b(?![-_]?(btn|button|control|item|toggle))",
    re.I,
)
TEXTAREA_SUBJECT_RE = re.compile(r"\btextarea\b|text-area|text-view", re.I)


def is_box_subject(part):
    """True when a rule part styles a box that a control metric can describe.

    Generated content (`::before`), track/indicator subjects (`input[type=range]`,
    `progress`) and multi-line text areas have no metric.controlHeight token, so the
    control-height and control-radius checks do not apply to them.
    """
    subject = selector_subject(part)
    if not subject:
        return False
    if PSEUDO_ELEMENT_RE.search(subject):
        return False
    if NONBOX_SUBJECT_RE.search(subject):
        return False
    if TEXTAREA_SUBJECT_RE.search(subject):
        return False
    return True


BARE_FIELD_TAG = re.compile(r"^(?:input|select|textarea)(?![-\w])", re.I)


def classify_families(selector):
    """Families of the box a (possibly comma-separated) selector styles, in order."""
    families = []
    for part in (selector or "").split(","):
        if not is_box_subject(part):
            continue
        subject = selector_subject(part)
        s = normalize_selector(subject)
        family = "other"
        for name, pattern in FAMILY_PATTERNS:
            if re.search(pattern, s):
                family = name
                break
        if family == "well" and BARE_FIELD_TAG.match(s):
            # A bare <input> with no class of its own is a field only if nothing above it
            # says otherwise: inside .check / .radio / .switch it is that control's box.
            head = normalize_selector(part[:part.rfind(subject)] if subject else part)
            for name, pattern in FAMILY_PATTERNS:
                if name in ("checkbox", "button") and re.search(pattern, head):
                    family = name
                    break
        if family != "other" and family not in families:
            families.append(family)
    return families


def first_control_family(families):
    for family in families:
        if family in CONTROL_FAMILIES:
            return family
    return None


def infer_size(selector, decls, tokens):
    """Control size from a height declaration, else from the selector text, else None.

    The height declaration wins because it is what the rule actually sets.  Size words
    are read from the rule subject first (`.field--large`), then from the whole part, so
    an ancestor modifier such as `.mac-toolbar--large .mac-field` cannot promote the
    field to the large ladder.
    """
    for d in decls:
        if d.prop in ("height", "min-height"):
            px = px_value(d.value)
            if px is not None and px in tokens.height_to_size:
                return tokens.height_to_size[px]
    parts = [p for p in (selector or "").split(",") if p.strip()]
    for part in parts:
        for candidate in (selector_subject(part), part):
            s = normalize_selector(candidate)
            for size, pattern in SIZE_WORDS:
                if re.search(pattern, s):
                    return size
    return None


def is_dark_selector(selector):
    s = normalize_selector(selector)
    if re.search(r"(^|[^a-z])(dark|night|dimmed)([^a-z]|$)", s):
        return True
    if re.search(r"data-(theme|appearance|color-scheme)\s*=\s*[\"']?dark", s):
        return True
    return "prefers-color-scheme: dark" in s


def has_visible_outline(value):
    v = " ".join((value or "").lower().split())
    if not v:
        return False
    if v in ("none", "0", "0px", "transparent", "inherit", "initial", "unset", "revert"):
        return False
    return not re.fullmatch(r"(0(px)?\s*)+(none|transparent)?", v)


def is_hairline(layer):
    """True for a separator hairline such as `0 1px 0 rgba(...)`."""
    head = re.split(r"(?i)(?:rgba?|hsla?)\s*\(|#|var\s*\(|currentcolor|color-mix\s*\(", layer)[0]
    nums = re.findall(r"-?\d*\.?\d+", head)
    vals = [float(x) for x in nums[:4]]
    while len(vals) < 4:
        vals.append(0.0)
    x, y, blur, spread = vals[0], vals[1], vals[2], vals[3]
    return abs(blur) <= 1.0 and abs(x) <= 1.0 and abs(y) <= 1.0 and abs(spread) <= 1.0


SIZE_NAMES = {26: "largeTitle", 22: "title1", 17: "title2", 15: "title3", 13: "body",
              12: "callout", 11: "subheadline", 10: "footnote"}


# --------------------------------------------------------------------------------------
# The linter
# --------------------------------------------------------------------------------------

class Linter(object):
    def __init__(self, tokens):
        self.tokens = tokens
        self.findings = []

    def add(self, path, line, severity, code, message, suggestion=None, evidence="", col=1):
        self.findings.append(
            {
                "path": path,
                "line": line,
                "col": col,
                "severity": severity,
                "code": code,
                "message": message,
                "suggestion": suggestion or "",
                "evidence": evidence,
            }
        )

    # -- colours -----------------------------------------------------------------
    def check_colors(self, path, value, line, col=1, evidence=""):
        for literal, rgba, _offset in find_colors(value):
            if rgba[3] <= 0.001:
                continue  # fully transparent: identical in every notation
            if self.tokens.is_token_color(rgba):
                continue
            near = self.tokens.nearest(rgba)
            if near is None:
                continue
            if near[0] <= NEAR_MISS_DELTA:
                self.add(
                    path, line, "warning", "MAC001",
                    "%s is a near-miss of token %s (%s); delta %.0f/255"
                    % (literal, near[2], near[1], near[0]),
                    "use %s (%s)" % (near[2], near[1]),
                    evidence or value, col,
                )
            else:
                self.add(
                    path, line, "error", "MAC001",
                    "%s is not a macOS 27 token colour (nearest %s is %s, delta %.0f/255)"
                    % (literal, near[2], near[1], near[0]),
                    "use %s (%s)" % (near[2], near[1]),
                    evidence or value, col,
                )

    # -- metrics -----------------------------------------------------------------
    def check_height(self, path, decl, family, selector=""):
        if family is None or decl.prop not in ("height", "min-height"):
            return
        if selector and not any(is_box_subject(p) for p in selector.split(",")):
            return
        px = px_value(decl.value)
        if px is None:
            return
        if px <= 2:
            # A 1-2px box is never a control: it is the visually-hidden shim over a
            # native input (`position:absolute; width:1px; height:1px; clip-path:inset(50%)`)
            # or a separator, and it is not attempting a control size.
            return
        ladder = self.tokens.height_ladder_for(family)
        if px in ladder:
            return
        nearest = min(ladder, key=lambda v: abs(v - px))
        name = self.tokens.height_to_size.get(nearest, "")
        if px >= 32:
            self.add(
                path, decl.line, "error", "MAC011",
                "%s: %gpx is an iOS-sized control; macOS 27 desktop controls top out at %gpx (%s)"
                % (decl.prop, px, max(ladder), self.tokens.height_to_size.get(max(ladder), "xlarge")),
                "use %gpx (%s)" % (nearest, name),
                decl.raw, decl.col,
            )
        else:
            self.add(
                path, decl.line, "error", "MAC002",
                "%s: %gpx is not a control height; the %s ladder is %s"
                % (decl.prop, px, family, "/".join("%g" % v for v in ladder)),
                "use %gpx (%s)" % (nearest, name),
                decl.raw, decl.col,
            )

    def check_radius(self, path, decl, family, size, assumed, selector=""):
        if decl.prop != "border-radius" or family is None or size is None:
            return
        head = decl.value.split("/")[0]
        parts = [p for p in head.split() if p]
        if not parts or len(set(parts)) != 1:
            return
        px = px_value(parts[0])
        if px is None:
            return
        if px == 0:
            return  # square corners are a deliberate structural choice (segment middles,
                    # joined button groups, full-bleed rows, resets), not a radius value
        expected = self.tokens.radius_for(family, size)
        if expected is None:
            return
        note = " (no size hint in this rule, assumed %s)" % size if assumed else ""
        switchish = bool(re.search(r"switch|track|toggle", normalize_selector(selector)))
        if px >= 100:
            if expected == "pill" or switchish:
                return  # metric.radius.pill, or a switch track: a pill by construction
        if expected == "pill":
            if px >= 100:
                return
            self.add(
                path, decl.line, "error", "MAC003",
                "border-radius %gpx on a %s %s control; this size is a pill in the kit%s"
                % (px, size, family, note),
                "use a pill radius (9999px, metric.radius.pill)",
                decl.raw, decl.col,
            )
            return
        if abs(px - float(expected)) < 0.01:
            return
        self.add(
            path, decl.line, "error", "MAC003",
            "border-radius %gpx on a %s %s control%s; the kit measures %gpx (metric.radius.%s.%s)"
            % (px, size, family, note, float(expected), family, size),
            "use %gpx" % float(expected),
            decl.raw, decl.col,
        )

    # -- typography --------------------------------------------------------------
    def check_font_size(self, path, decl, selector, line, col=1):
        if decl.prop not in ("font-size", "font"):
            return
        value = decl.value
        if decl.prop == "font":
            m = re.search(r"(?<![\w.])(\d*\.?\d+)(px|rem)\b", value)
        else:
            m = re.fullmatch(r"(\d*\.?\d+)(px|rem)", value.strip())
        if not m:
            return
        amount = float(m.group(1))
        if m.group(2) == "rem":
            amount *= 16.0
        if amount == 0:
            return
        s = normalize_selector(selector).strip()
        if s in ("html", ":root"):
            return  # the 16px rem base is a mechanical requirement, not a text style
        scale = self.tokens.font_sizes
        if not scale:
            return
        if abs(amount - round(amount)) < 0.01 and int(round(amount)) in scale:
            return
        nearest = min(scale, key=lambda v: abs(v - amount))
        self.add(
            path, line, "error", "MAC004",
            "font-size %gpx is outside the type scale %s"
            % (amount, "/".join(str(v) for v in scale)),
            "use %dpx (%s)" % (nearest, SIZE_NAMES.get(nearest, "type scale")),
            decl.raw, col,
        )

    def check_font_family(self, path, decl, line, col=1):
        if decl.prop not in ("font-family", "font"):
            return
        value = decl.value
        quoted = [a or b for a, b in re.findall(r'"([^"]+)"|\'([^\']+)\'', value)]
        stripped = re.sub(r"\"[^\"]*\"|'[^']*'", "", value)
        bare = re.findall(r"(?<![\w-])([A-Za-z][A-Za-z0-9 _-]*?)(?=\s*,|\s*$)", stripped)
        names = [n.strip().lower() for n in quoted + bare if n.strip()]
        names = [n for n in names if n not in GENERIC_FAMILIES and not n.startswith("--")]
        if not names:
            return  # var(--mac-font-*) or a lone keyword: nothing to judge
        lowered = value.lower()
        has_apple = ("-apple-system" in lowered or "blinkmacsystemfont" in lowered
                     or any(any(a in n for a in APPLE_FONTS) for n in names))
        banned = sorted({n for n in names if any(b == n or b in n for b in BANNED_FONTS)})
        if banned:
            self.add(
                path, line, "error", "MAC008",
                "font stack uses %s; macOS 27 text is set in SF Pro" % ", ".join(banned),
                "font-family: %s" % self.tokens.font_stack,
                decl.raw, col,
            )
        elif not has_apple:
            self.add(
                path, line, "error", "MAC008",
                "font stack (%s) has no SF Pro / -apple-system family" % ", ".join(names[:4]),
                "font-family: %s" % self.tokens.font_stack,
                decl.raw, col,
            )

    # -- surfaces ----------------------------------------------------------------
    def check_shadow(self, path, decl, families, selector):
        if decl.prop != "box-shadow":
            return
        if not any(f in SURFACE_FAMILIES for f in families):
            return
        value = decl.value.strip()
        if not value or value.lower() == "none":
            return
        layers = split_layers(value)
        if len(layers) != 1:
            return
        if "var(" in layers[0]:
            return  # a token may expand to a whole stack
        if is_hairline(layers[0]):
            return  # `0 1px 0 <separator>` drawn with a shadow, not an elevation
        self.add(
            path, decl.line, "error", "MAC005",
            "single-layer box-shadow on the %s surface `%s`; the kit stacks 2-8 shadows"
            % (", ".join(f for f in families if f in SURFACE_FAMILIES), selector[:48]),
            "use the stack from assets/macos27.tokens.json "
            "(shadow.windowActive, surface.window.<mode>.<state>.shadows, glass.<mode>.<surface>.shadows)",
            decl.raw, decl.col,
        )

    def check_outline(self, path, decl, selector):
        if decl.prop not in ("outline", "outline-style", "outline-width", "outline-color"):
            return
        if not has_visible_outline(decl.value):
            return
        s = normalize_selector(selector)
        in_focus = bool(re.search(r":focus|\[data-focus|\.focused|is-focused", s))
        self.add(
            path, decl.line, "error" if in_focus else "warning", "MAC006",
            "outline: %s%s" % (
                decl.value,
                " on a focus rule" if in_focus
                else " - outline used as a border; the focus ring is a box-shadow recipe",
            ),
            self.focus_ring_snippet(),
            decl.raw, decl.col,
        )

    def focus_ring_snippet(self):
        ring = self.tokens.focus_ring
        if len(ring) >= 2:
            return "box-shadow: 0 0 0 %gpx %s, 0 0 0 %gpx %s" % (
                float(ring[0][2] or 3.5), ring[0][0], float(ring[1][2] or 1), ring[1][0],
            )
        return "box-shadow: 0 0 0 3.5px rgba(0, 136, 255, 0.25), 0 0 0 1px rgba(0, 136, 255, 0.15)"

    def check_dark_background(self, path, decl, rule):
        if not rule.dark and not is_dark_selector(rule.selector):
            return
        if not decl.prop.startswith("background"):
            return
        for literal, rgba, _off in find_colors(decl.value):
            if rgba[3] <= 0.001:
                continue
            is_black = rgba[0] <= 0.5 and rgba[1] <= 0.5 and rgba[2] <= 0.5
            is_white = rgba[0] >= 254.5 and rgba[1] >= 254.5 and rgba[2] >= 254.5
            if not (is_black or is_white):
                continue
            if is_black and re.match(WINDOW_ROOT, normalize_selector(rule.selector).strip()):
                continue  # surface.window.dark "With Sidebar" is #000000 in the kit
            self.add(
                path, decl.line, "error", "MAC009",
                "%s as a background in a dark-mode rule: pure %s is never a macOS 27 surface"
                % (literal, "black" if is_black else "white"),
                "use #1E1E1E (color.background.window.dark) or the material/glass fill "
                "for this surface",
                decl.raw, decl.col,
            )

    def check_backdrop(self, path, decl, rule, file_rules):
        if decl.prop not in ("backdrop-filter", "-webkit-backdrop-filter"):
            return
        if decl.value.strip().lower() in ("none", "initial", "unset", ""):
            return
        if decl.prop == "-webkit-backdrop-filter" and any(
            d.prop == "backdrop-filter" for d in rule.decls
        ):
            # The prefixed twin of the same effect is the same defect, not a second one.
            return
        if self._has_translucent_fill(rule) or self._sibling_fill(rule, file_rules):
            return
        self.add(
            path, decl.line, "error", "MAC010",
            "backdrop-filter without a translucent fill on the same surface; vibrancy is a "
            "tinted alpha fill plus the blur, never the blur alone",
            "add background: rgba(236, 236, 236, 0.63) (material.light.Regular) or the "
            "glass fill token for this surface",
            decl.raw, decl.col,
        )

    @staticmethod
    def _has_translucent_fill(rule):
        for d in rule.decls:
            if not d.prop.startswith("background"):
                continue
            v = d.value
            if "var(" in v or "color-mix(" in v or "url(" in v or "gradient(" in v:
                return True
            if "transparent" in v.lower():
                return True
            for _lit, rgba, _off in find_colors(v):
                if rgba[3] < 0.999:
                    return True
        return False

    @staticmethod
    def _sibling_fill(rule, file_rules):
        classes = set(re.findall(r"[.#][-\w]+", normalize_selector(rule.selector)))
        if not classes:
            return False
        for other in file_rules:
            if other is rule:
                continue
            other_classes = set(re.findall(r"[.#][-\w]+", normalize_selector(other.selector)))
            if not (classes & other_classes):
                continue
            for d in other.decls:
                if not d.prop.startswith("background"):
                    continue
                if "var(" in d.value or "gradient(" in d.value or "url(" in d.value:
                    return True
                for _lit, rgba, _off in find_colors(d.value):
                    if rgba[3] < 0.999:
                        return True
        return False


# --------------------------------------------------------------------------------------
# File analysis
# --------------------------------------------------------------------------------------

def lint_text(path, text, tokens, linter):
    kind = file_kind(path)
    display = display_path(path)
    for m in PRAGMA.finditer(text):
        if m.group(1).lower() == "ignore-file":
            return

    # Blanking keeps every offset and newline, so line numbers are identical for the
    # raw text and for any masked copy of it.
    starts = line_index(text)

    allowed_lines = {}
    for m in PRAGMA.finditer(text):
        what = m.group(1).lower()
        codes = code_list(m.group(2))
        ln = line_of(starts, m.start())
        if what == "allow":
            allowed_lines.setdefault(ln, set()).update(codes or ["*"])
        elif what == "allow-next-line":
            allowed_lines.setdefault(ln + 1, set()).update(codes or ["*"])

    def is_suppressed(finding):
        got = allowed_lines.get(finding["line"])
        return bool(got) and ("*" in got or finding["code"] in got)

    before = len(linter.findings)

    if kind == "md":
        # Only fenced code is web UI source; prose is skipped, so a page that talks
        # about a colour or quotes a command is never reported.
        regions = markdown_fences(text)
        if regions:
            total = len(text)
            for start, end, fence_kind, _lang in regions:
                masked = blank_spans(text, _complement([(start, end)], total))
                _lint_region(display, masked, fence_kind, starts, tokens, linter)
    else:
        _lint_region(display, text, kind, starts, tokens, linter)

    # ---- pragma filtering -------------------------------------------------------
    kept = []
    for finding in linter.findings[before:]:
        if not is_suppressed(finding):
            kept.append(finding)
    linter.findings[before:] = kept


def _lint_region(display, text, kind, starts, tokens, linter):
    """Lint one region of web UI source (a whole file, or one markdown fence)."""
    clean = mask_anchor_attributes(strip_comments(text, kind))
    scan_text = mask_urls(clean)

    # ---- 1. emoji used as icons -------------------------------------------------
    for m in NON_ASCII.finditer(scan_text):
        idx = m.start()
        ch = m.group(0)
        cp = ord(ch)
        if cp < 0x2000:
            continue
        hit = None
        for lo, hi in EMOJI_RANGES:
            if lo <= cp <= hi:
                hit = cp
                break
        if hit is None and cp in EMOJI_SINGLETONS:
            hit = cp
        if hit is None and idx + 1 < len(scan_text) and ord(scan_text[idx + 1]) == VS16:
            hit = cp
        if hit is not None:
            ln = line_of(starts, idx)
            linter.add(
                display, ln, "error", "MAC007",
                "emoji U+%04X used as an icon" % hit,
                "use an inline SVG or a named icon from the icon set; SF Symbols do not "
                "render on the web",
                _evidence(scan_text, starts, ln), 1,
            )

    # ---- 2. CSS structure -------------------------------------------------------
    keep = css_regions(scan_text, kind)
    css_text = blank_spans(scan_text, _complement(keep, len(scan_text)))
    rules = parse_css(css_text, starts)
    by_family_value = []
    for rule in rules:
        families = classify_families(rule.selector)
        control = first_control_family(families)
        size = infer_size(rule.selector, rule.decls, tokens)
        assumed = size is None and control is not None
        if assumed:
            size = "regular"
        for decl in rule.decls:
            linter.check_colors(display, decl.value, decl.line, decl.col, decl.raw)
            linter.check_height(display, decl, control, rule.selector)
            linter.check_radius(display, decl, control, size, assumed, rule.selector)
            linter.check_font_size(display, decl, rule.selector, decl.line, decl.col)
            linter.check_font_family(display, decl, decl.line, decl.col)
            linter.check_shadow(display, decl, families, rule.selector)
            linter.check_outline(display, decl, rule.selector)
            linter.check_dark_background(display, decl, rule)
            linter.check_backdrop(display, decl, rule, rules)
            if decl.prop == "border-radius":
                head = decl.value.split("/")[0]
                parts = [p for p in head.split() if p]
                if parts and len(set(parts)) == 1:
                    for family in families:
                        if family != "other":
                            by_family_value.append((family, parts[0], decl.line, decl.raw))

    # ---- 3. inline style attributes and CSS-in-JS literals ----------------------
    if kind != "css":
        attr_spans = [(m.start(2), m.end(2)) for m in STYLE_ATTR.finditer(scan_text)]
        loose_text = blank_spans(scan_text, list(keep) + attr_spans)
        for m in STYLE_ATTR.finditer(scan_text):
            pseudo = _class_context(scan_text, m.start())
            for decl in _loose_decls(m.group(2), m.start(2), starts):
                _check_loose(display, decl, pseudo, tokens, linter)
        for decl in _loose_decls(loose_text, 0, starts):
            _check_loose(display, decl, None, tokens, linter)
        # Inline SVG / legacy presentation attributes are not declarations, so the
        # declaration scan never sees them.
        for m in PRESENTATION_ATTR.finditer(scan_text):
            line = line_of(starts, m.start(3))
            linter.check_colors(display, m.group(3), line, 1, m.group(0))

    # ---- 4. MAC012: one radius across component families ------------------------
    _check_uniform_radius(display, by_family_value, tokens, linter)


def _complement(spans, total):
    out = []
    last = 0
    for start, end in sorted(spans):
        if start > last:
            out.append((last, start))
        last = max(last, end)
    if last < total:
        out.append((last, total))
    return out


def _loose_decls(text, base, starts):
    """Declarations in a region with no CSS block structure (JSX style objects, SFC markup)."""
    out = []
    for m in GENERIC_DECL.finditer(text):
        prop = m.group(1).lower()
        value, _end = read_value(text, m.end())
        if not value:
            continue
        line = line_of(starts, base + m.start())
        out.append(Decl(prop, clean_value(value), line, 1, "%s: %s" % (prop, clean_value(value))))
    return out


def _check_loose(display, decl, pseudo, tokens, linter):
    selector = pseudo or ""
    families = classify_families(selector) if selector else []
    control = first_control_family(families)
    linter.check_colors(display, decl.value, decl.line, 1, decl.raw)
    if decl.prop in ("font-size", "font", "font-family"):
        linter.check_font_size(display, decl, selector, decl.line)
        linter.check_font_family(display, decl, decl.line)
    if control is not None:
        linter.check_height(display, decl, control, selector or "")
        size = infer_size(selector, [decl], tokens) or "regular"
        linter.check_radius(display, decl, control, size, False, selector)


def _class_context(text, pos):
    """The class of the element that carries the style attribute at `pos`.

    Only a class attribute inside the same start tag counts: an inline style belongs to
    the element it sits on, so a class on some earlier line is not that element's class.
    """
    tag_start = text.rfind(">", 0, pos)
    window = text[tag_start + 1:pos]
    found = None
    for m in CLASS_ATTR.finditer(window):
        found = m.group(2)
    if not found or not found.strip():
        return ""
    return "." + found.strip().split()[0]


def _check_uniform_radius(display, entries, tokens, linter):
    by_value = {}
    for family, value, line, raw in entries:
        by_value.setdefault(value, {})[family] = (line, raw)
    best = None
    for value, families in by_value.items():
        if len(families) < 3:
            continue
        offenders = []
        for family in sorted(families):
            expected = tokens.radius_for(family, "regular")
            if expected is None or expected == "pill":
                continue
            px = px_value(value)
            if px is None or abs(px - float(expected)) > 0.01:
                offenders.append("%s expects %s" % (family, expected))
        if not offenders:
            continue
        if best is None or len(families) > len(best[1]):
            best = (value, families, offenders)
    if best is None:
        return
    value, families, offenders = best
    first = sorted(families, key=lambda f: families[f][0])[0]
    linter.add(
        display, families[first][0], "warning", "MAC012",
        "the same radius %s is applied to %d component families (%s); a radius is per-component, "
        "not one global value. %s"
        % (value, len(families), ", ".join(sorted(families)), "; ".join(offenders)),
        "take each radius from metric.radius.<family>.<size>",
        families[first][1], 1,
    )


def _evidence(text, starts, line):
    if line - 1 >= len(starts):
        return ""
    start = starts[line - 1]
    end = text.find("\n", start)
    end = len(text) if end < 0 else end
    return " ".join(text[start:end].split())[:120]


def walk_targets(paths, excludes, recursive=True, on_missing=None):
    out = []
    seen = set()

    def add(path):
        key = os.path.normcase(os.path.abspath(path))
        if key not in seen:
            seen.add(key)
            out.append(path)

    for target in paths:
        if os.path.isdir(target):
            if recursive:
                for root, dirs, files in os.walk(target):
                    dirs[:] = sorted(
                        d for d in dirs
                        if not _skip_dir(d) and not _excluded(os.path.join(root, d), excludes)
                    )
                    for name in sorted(files):
                        full = os.path.join(root, name)
                        if _lintable(name) and not _excluded(full, excludes):
                            add(full)
            else:
                try:
                    names = sorted(os.listdir(target))
                except OSError as exc:
                    if on_missing:
                        on_missing(target, str(exc))
                    continue
                for name in names:
                    full = os.path.join(target, name)
                    if os.path.isfile(full) and _lintable(name) and not _excluded(full, excludes):
                        add(full)
        elif os.path.isfile(target):
            # An explicitly named file is linted even when its extension is not one we
            # hunt for, so single-file runs behave the way the user expects.
            if not _excluded(target, excludes):
                add(target)
        elif on_missing:
            on_missing(target, "no such file or directory")
    return out


LINT_EXTS = (
    ".html", ".htm", ".css", ".jsx", ".tsx", ".vue", ".svelte", ".js", ".ts", ".mjs",
    ".md", ".markdown", ".mdx",
)
SKIP_DIR_NAMES = {"node_modules", "dist", "build", "target", "venv", "__pycache__",
                  "coverage", "vendor"}


def _skip_dir(name):
    # Dot-directories (.git, .next, .venv, .cache, ...) are never project source.
    return name.startswith(".") or name in SKIP_DIR_NAMES


def _lintable(name):
    return name.lower().endswith(LINT_EXTS)


def _excluded(path, excludes):
    flat = path.replace("\\", "/")
    for pattern in excludes:
        if fnmatch.fnmatch(flat, pattern) or fnmatch.fnmatch(os.path.basename(flat), pattern):
            return True
        if pattern in flat:
            return True
    return False


def display_path(path):
    try:
        rel = os.path.relpath(path, os.getcwd())
    except ValueError:
        return path.replace("\\", "/")
    if rel.startswith(".."):
        return path.replace("\\", "/")
    return rel.replace("\\", "/")


# --------------------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------------------

def emit(findings, quiet, as_json, fix_suggest, files_checked, tokens, stream):
    errors = [f for f in findings if f["severity"] == "error"]
    warnings = [f for f in findings if f["severity"] == "warning"]
    if as_json:
        by_code = {}
        for f in findings:
            by_code[f["code"]] = by_code.get(f["code"], 0) + 1
        payload = {
            "tool": "check_style",
            "version": VERSION,
            "tokens": display_path(tokens.source),
            "files_checked": files_checked,
            "findings": findings,
            "summary": {
                "errors": len(errors),
                "warnings": len(warnings),
                "total": len(findings),
                "by_code": by_code,
            },
        }
        stream.write(json.dumps(payload, indent=2))
        stream.write("\n")
        return
    for f in findings:
        if quiet and f["severity"] != "error":
            continue
        stream.write(
            "%s:%d: %s %s %s\n" % (f["path"], f["line"], f["severity"], f["code"], f["message"])
        )
        if fix_suggest and f["suggestion"]:
            stream.write("    fix: %s\n" % f["suggestion"])
        if fix_suggest and f["evidence"]:
            stream.write("    at:  %s\n" % f["evidence"])
    stream.write(
        "%d error%s, %d warning%s in %d finding%s (%d file%s checked)\n"
        % (
            len(errors), "" if len(errors) == 1 else "s",
            len(warnings), "" if len(warnings) == 1 else "s",
            len(findings), "" if len(findings) == 1 else "s",
            files_checked, "" if files_checked == 1 else "s",
        )
    )


# --------------------------------------------------------------------------------------
# Self-test
# --------------------------------------------------------------------------------------

BAD_FIXTURE = u"""
<html>
<head>
<style>
/* a deliberately wrong stylesheet - every code below must fire */
.mac-window { border-radius: 8px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25); }
.btn-primary { height: 44px; border-radius: 8px; background: #007AFF; outline: 2px solid blue; }
.btn-small { height: 26px; border-radius: 12px; font-family: Inter, sans-serif; font-size: 16px; }
.search-field { height: 32px; border-radius: 8px; }
.glass-panel { backdrop-filter: blur(20px); background: #FFFFFF; }
.popover { border-radius: 8px; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3); }
@media (prefers-color-scheme: dark) {
  .card { background: #ffffff; }
  .sidebar { background: #000000; }
}
.toolbar-button, .text-field { border-radius: 8px; }
</style>
</head>
<body>
  <button class="btn-primary">Search \U0001F50D</button>
  <span class="glyph">\u2699</span>
</body>
</html>
"""

# Everything here is legal macOS 27. A finding on this fixture is a false positive.
GOOD_FIXTURE = u"""
<html>
<head>
<style>
html { font-size: 16px; }
:root { --mac-accent-light: #0088FF; }
body {
  font-family: "SF Pro Text", "SF Pro Display", -apple-system, BlinkMacSystemFont, "Helvetica Neue", "Segoe UI Variable", "Segoe UI", system-ui, sans-serif;
  font-size: 13px;
  color: rgba(0, 0, 0, 0.85);
  background: #FFFFFF;
}
.mac-window { border-radius: 16px; background: #FFFFFF;
  box-shadow: 0 36px 100px rgba(0, 0, 0, 0.4), 0 0 1px rgba(0, 0, 0, 0.8); }
.btn-regular { height: 24px; border-radius: 6px; background: #0088FF; color: #FFFFFF; }
.btn-large { height: 28px; border-radius: 9999px; }
.btn-mini { height: 16px; border-radius: 4px; }
.text-field { height: 24px; border-radius: 6px; border: 1px solid rgba(0, 0, 0, 0.1); }
.search-field { height: 20px; border-radius: 5px; background: rgba(0, 0, 0, 0.05); }
.checkbox-control { height: 24px; border-radius: 5.5px; }
.glass-panel { backdrop-filter: blur(20px); background: rgba(236, 236, 236, 0.63); }
.mac-popover { border-radius: 20px; box-shadow: 0 18px 46px rgba(0, 0, 0, 0.25), 0 -4px 8px -4px #272727, 0 4px 8px -4px #272727; }
.btn-regular:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3.5px rgba(0, 136, 255, 0.25), 0 0 0 1px rgba(0, 136, 255, 0.15);
}
.mac-menu { box-shadow: 0 1px 0 rgba(60, 60, 67, 0.29); }
.sidebar { background: rgba(250, 250, 250, 0.8); }
@media (prefers-color-scheme: dark) {
  body { background: #1E1E1E; }
  .mac-window { background: #000000; }
  .card { background: #1E1E1E; }
}
.badge { border-radius: 4px; }
.switch-track { height: 20px; border-radius: 9999px; background: rgba(0, 0, 0, 0.1); }
.switch-thumb { border-radius: 50%; }
.segmented > .segment { border-radius: 0px; }
.segment:first-child { border-radius: 6px 0 0 6px; }
.radio-dot { border-radius: 50%; }
* { box-sizing: border-box; border-radius: 0; }
.btn-regular { transition: background 130ms cubic-bezier(0.32, 0.72, 0, 1); }
.title { font-size: 0.8125rem; }
.caption { font-size: 10px; color: rgba(0, 0, 0, 0.5); }
.disabled-fill { background: rgba(0, 0, 0, 0.02); }
.mac-tooltip { border-radius: 0; box-shadow: 0 5px 20px rgba(0, 0, 0, 0.3), 0 0 1px rgba(0, 0, 0, 0.8); }
.icon-button { height: 20px; border-radius: 5px; }
</style>
</head>
<body>
  <button class="btn-regular">Search</button>
  <span aria-hidden="true">&#8984;K &#10003;</span>
  <svg width="16" height="16" viewBox="0 0 16 16"><path d="M2 2h12v12H2z" fill="rgba(0, 0, 0, 0.85)"/></svg>
</body>
</html>
"""


def self_test(tokens, stream):
    ok = True

    def report(name, passed, detail):
        stream.write("  %-20s %s  %s\n" % (name, "PASS" if passed else "FAIL", detail))
        return passed

    stream.write("check_style.py %s self-test\n" % VERSION)
    stream.write(
        "  tokens: %s\n" % tokens.source
    )
    stream.write(
        "          %d colours, type sizes %s, control heights %s, radii %s\n"
        % (len(tokens.colors), tokens.font_sizes,
           sorted(float(v) for v in tokens.control_heights.values()),
           sorted(tokens.all_radii()))
    )

    linter = Linter(tokens)
    lint_text("self-test/bad.html", BAD_FIXTURE, tokens, linter)
    fired = set(f["code"] for f in linter.findings)
    missing = sorted(set(CODES) - fired)
    ok &= report(
        "bad fixture", not missing,
        "%d/%d codes fired%s" % (len(fired & set(CODES)), len(CODES),
                                 "" if not missing else ", missing " + ",".join(missing)),
    )

    linter2 = Linter(tokens)
    lint_text("self-test/good.html", GOOD_FIXTURE, tokens, linter2)
    noise = [(f["code"], f["line"], f["message"]) for f in linter2.findings]
    ok &= report(
        "good fixture", not noise,
        "0 findings expected, got %d%s" % (
            len(noise),
            "" if not noise else " -> " + "; ".join(
                "%s line %d: %s" % (c, l, m[:60]) for c, l, m in noise[:5]),
        ),
    )

    # Idioms rebuilt from the tokens themselves must survive the linter.
    kit = _kit_idiom_fixture(tokens)
    linter3 = Linter(tokens)
    lint_text("self-test/kit.html", kit, tokens, linter3)
    noise3 = [(f["code"], f["message"][:60]) for f in linter3.findings]
    ok &= report(
        "kit idioms", not noise3,
        "0 findings expected, got %d%s" % (
            len(noise3), "" if not noise3 else " -> " + "; ".join(
                "%s %s" % n for n in noise3[:5]),
        ),
    )

    # CLI round-trip: exit 1 on errors, exit 0 when clean, --json parses, --quiet is quiet.
    tmp = tempfile.mkdtemp(prefix="check_style_selftest_")
    bad = os.path.join(tmp, "bad.html")
    good = os.path.join(tmp, "good.html")
    try:
        _write(bad, BAD_FIXTURE)
        _write(good, GOOD_FIXTURE)
        sink = io.StringIO()
        with contextlib.redirect_stdout(sink):
            code_bad = main(["--quiet", bad])
            code_good = main(["--quiet", good])
        buf = io.StringIO()
        _json_run(tokens, bad, buf)
        try:
            payload = json.loads(buf.getvalue())
            summary = payload["summary"]
            json_ok = summary["errors"] == 17 and summary["warnings"] == 2
            detail = "errors=%s warnings=%s by_code=%s" % (
                summary["errors"], summary["warnings"],
                ",".join("%s:%s" % kv for kv in sorted(summary["by_code"].items())),
            )
        except (ValueError, KeyError):
            json_ok = False
            detail = "json did not parse"
        ok &= report(
            "CLI round-trip",
            code_bad == 1 and code_good == 0 and json_ok,
            "bad exit=%d, good exit=%d, json ok=%s (%s)" % (code_bad, code_good, json_ok, detail),
        )
    finally:
        for path in (bad, good):
            try:
                os.remove(path)
            except OSError:
                pass
        try:
            os.rmdir(tmp)
        except OSError:
            pass

    # Directory mode must recurse, must lint markdown fences, and must not lint
    # prose, dependency trees or build output.
    tmp2 = tempfile.mkdtemp(prefix="check_style_tree_")
    proj = os.path.join(tmp2, "proj")
    bad_line = ".btn { height: 31px; }\n"
    tree = {
        "top.css": bad_line,
        os.path.join("src", "components", "deep.css"): bad_line,
        os.path.join("node_modules", "dep.css"): bad_line,
        os.path.join(".cache", "dep.css"): bad_line,
        os.path.join("target", "dep.css"): bad_line,
        "notes.md": "# Notes\n\nProse mentioning #cfe0f5 and #0088FF is not code.\n",
        os.path.join("docs", "recipe.md"):
            "# Recipe\n\nA colour in prose: #cfe0f5 must not be linted.\n\n"
            "```css\n" + bad_line + "```\n\n"
            "```bash\npython tools/check_style.py --dir .\n```\n",
    }
    try:
        for rel, body in tree.items():
            full = os.path.join(proj, rel)
            parent = os.path.dirname(full)
            if parent and not os.path.isdir(parent):
                os.makedirs(parent)
            _write(full, body)
        deep = io.StringIO()
        with contextlib.redirect_stdout(deep):
            main(["--json", proj])
        flat = io.StringIO()
        with contextlib.redirect_stdout(flat):
            main(["--json", "--no-recursive", proj])
        try:
            deep_payload = json.loads(deep.getvalue())
            flat_payload = json.loads(flat.getvalue())
            deep_ok = (
                deep_payload["files_checked"] == 4
                and deep_payload["summary"]["total"] == 3
                and any("deep.css" in f["path"] for f in deep_payload["findings"])
                and any("recipe.md" in f["path"] for f in deep_payload["findings"])
                and not any("node_modules" in f["path"] or "/target/" in f["path"]
                            or "/.cache/" in f["path"] for f in deep_payload["findings"])
            )
            flat_ok = (flat_payload["files_checked"] == 2
                       and flat_payload["summary"]["total"] == 1)
            detail = "recursive %d files/%d findings, --no-recursive %d files/%d findings" % (
                deep_payload["files_checked"], deep_payload["summary"]["total"],
                flat_payload["files_checked"], flat_payload["summary"]["total"],
            )
        except (ValueError, KeyError):
            deep_ok = flat_ok = False
            detail = "json did not parse"
        ok &= report("nested + markdown", deep_ok and flat_ok, detail)
    finally:
        _rmtree(tmp2)

    # A path named on the command line that does not exist must not leave a clean
    # summary behind; a directory that simply has nothing to lint must stay a pass.
    tmp3 = tempfile.mkdtemp(prefix="check_style_paths_")
    empty = os.path.join(tmp3, "empty")
    gone = os.path.join(tmp3, "nope-nope")
    try:
        os.makedirs(empty)

        missing_out = io.StringIO()
        with contextlib.redirect_stdout(missing_out):
            with contextlib.redirect_stderr(io.StringIO()):
                code_missing = main([gone])
        text_missing = missing_out.getvalue()
        missing_ok = (code_missing != 0 and " error " in text_missing
                      and "(0 files checked)" in text_missing)
        ok &= report(
            "missing path", missing_ok,
            "exit=%d, error line=%s, %s" % (
                code_missing, "yes" if " error " in text_missing else "no",
                _summary_line(text_missing)),
        )

        empty_out = io.StringIO()
        with contextlib.redirect_stdout(empty_out):
            with contextlib.redirect_stderr(io.StringIO()):
                code_empty = main([empty])
        text_empty = empty_out.getvalue()
        empty_ok = (code_empty == 0 and "0 errors, 0 warnings" in text_empty
                    and "(0 files checked)" in text_empty)
        ok &= report(
            "empty dir", empty_ok,
            "exit=%d, %s" % (code_empty, _summary_line(text_empty)),
        )
    finally:
        _rmtree(tmp3)

    stream.write("SELF-TEST %s\n" % ("PASSED" if ok else "FAILED"))
    return 0 if ok else 1


def _rmtree(path):
    for root, dirs, files in os.walk(path, topdown=False):
        for name in files:
            try:
                os.remove(os.path.join(root, name))
            except OSError:
                pass
        for name in dirs:
            try:
                os.rmdir(os.path.join(root, name))
            except OSError:
                pass
    try:
        os.rmdir(path)
    except OSError:
        pass


def _summary_line(text):
    """The last `N files checked` line of a captured run, for self-test details."""
    for line in reversed(text.strip().splitlines()):
        if line.strip().endswith("checked)"):
            return line.strip()
    return "no summary line"


def _kit_idiom_fixture(tokens):
    glass = tokens.data.get("glass", {}).get("light", {}).get("Regular - Large", {})
    fills = [f["color"] for f in glass.get("fills", [])]
    fill = ", ".join(fills) if fills and all(f.strip().startswith("rgba") for f in fills) \
        else "rgba(236, 236, 236, 0.63)"
    shadows = ", ".join(
        "%gpx %gpx %gpx %gpx %s" % (s["x"], s["y"], s["blur"], s["spread"], s["color"])
        for s in glass.get("shadows", [])
    ) or "0 18px 46px rgba(0, 0, 0, 0.25), 0 -4px 8px -4px #272727"
    ring = tokens.focus_ring
    focus = "0 0 0 %gpx %s, 0 0 0 %gpx %s" % (
        float(ring[0][2] or 3.5), ring[0][0], float(ring[1][2] or 1), ring[1][0],
    ) if len(ring) >= 2 else "0 0 0 3.5px rgba(0, 136, 255, 0.25)"
    label = tokens.data["color"]["label"]["light"]["primary"]
    body_size = tokens.data["typography"]["body"]["fontSize"]
    return u"""
    <style>
    .mac-glass-surface { background: %s; backdrop-filter: blur(20px); box-shadow: %s; border-radius: 20px; }
    .text-field:focus-visible { outline: none; box-shadow: %s; }
    .title { font-family: %s; font-size: %dpx; color: %s; }
    </style>
    """ % (fill, shadows, focus, tokens.font_stack, body_size, label)


def _write(path, text):
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def _json_run(tokens, path, stream):
    linter = Linter(tokens)
    files = walk_targets([path], [])
    for full in files:
        lint_text(full, _read(full), tokens, linter)
    emit(linter.findings, True, True, False, len(files), tokens, stream)


def _read(path):
    with io.open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


# --------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="check_style.py",
        description="Lint front-end source against the macOS 27 (Liquid Glass) token set.",
        epilog="Exit codes: 0 clean, 1 errors found, 2 bad invocation or missing token file.",
    )
    parser.add_argument("paths", nargs="*",
                        help="files or directories, walked recursively (default: current directory)")
    parser.add_argument("--dir", action="append", default=[], metavar="DIR",
                        help="a directory to walk recursively (repeatable; same as a positional path)")
    parser.add_argument("--no-recursive", action="store_true",
                        help="only lint files directly inside a directory, not its subdirectories")
    parser.add_argument("--json", action="store_true", help="emit a JSON report instead of text")
    parser.add_argument("--fix-suggest", action="store_true",
                        help="print the suggested replacement for each finding (does not edit files)")
    parser.add_argument("--quiet", action="store_true", help="print only errors and the summary")
    parser.add_argument("--only", default=None,
                        help="comma-separated codes to keep, e.g. --only MAC005,MAC010")
    parser.add_argument("--ignore", default=None, help="comma-separated codes to drop")
    parser.add_argument("--self-test", action="store_true", help="run the built-in fixtures and exit")
    parser.add_argument("--list-codes", action="store_true", help="print the violation catalogue and exit")
    parser.add_argument("--tokens", default=None, help="path to macos27.tokens.json")
    parser.add_argument("--exclude", action="append", default=[],
                        help="glob or substring to skip, e.g. --exclude '*.md' (repeatable)")
    parser.add_argument("--max-size", type=int, default=4 * 1024 * 1024,
                        help="skip files larger than this many bytes")
    parser.add_argument("--version", action="version", version="check_style.py " + VERSION)
    return parser


def resolve_tokens(explicit, script_dir):
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    for cand in default_token_candidates(script_dir):
        if os.path.isfile(cand):
            return os.path.abspath(cand)
    return None


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    stream = _stdout()

    if args.list_codes:
        for code in sorted(CODES):
            stream.write("%s\t%s\t%s\n" % (code, CODES[code][0], CODES[code][1]))
        return 0

    script_dir = os.path.dirname(os.path.abspath(__file__))
    token_path = resolve_tokens(args.tokens, script_dir)
    if not token_path:
        sys.stderr.write(
            "check_style.py: cannot find assets/macos27.tokens.json - pass --tokens PATH\n"
        )
        return 2
    try:
        tokens = load_tokens(token_path)
    except (ValueError, OSError) as exc:
        sys.stderr.write("check_style.py: cannot read %s: %s\n" % (token_path, exc))
        return 2

    if args.self_test:
        return self_test(tokens, stream)

    only = set(code_list(args.only))
    ignore = set(code_list(args.ignore))
    if only and ignore:
        sys.stderr.write("check_style.py: --only and --ignore are mutually exclusive\n")
        return 2

    targets = list(args.paths) + list(args.dir)
    missing = []

    def note_missing(target, reason):
        missing.append((target, reason))

    files = walk_targets(targets or ["."], args.exclude,
                         recursive=not args.no_recursive, on_missing=note_missing)

    linter = Linter(tokens)
    # A path named on the command line that cannot be walked is an error, not a note: a
    # wrapper that keeps only stdout must never read a typo as a clean run. Paths that
    # are merely skipped during a walk are not the user's typo, so they stay silent.
    for target, reason in missing:
        linter.add(target, 0, "error", "PATH",
                   "%s - a path named on the command line must be walkable, "
                   "or the run has checked nothing" % reason)

    checked = 0
    for full in files:
        try:
            if os.path.getsize(full) > args.max_size:
                continue
            text = _read(full)
        except OSError as exc:
            sys.stderr.write("check_style.py: cannot read %s: %s\n" % (full, exc))
            continue
        checked += 1
        lint_text(full, text, tokens, linter)

    findings = linter.findings
    if only:
        # --only and --ignore choose among the style codes. A path error is a run
        # failure and survives both, because dropping it is exactly the bug it reports.
        findings = [f for f in findings if f["code"] == "PATH" or f["code"] in only]
    if ignore:
        findings = [f for f in findings if f["code"] == "PATH" or f["code"] not in ignore]

    emit(findings, args.quiet, args.json, args.fix_suggest, checked, tokens, stream)
    return 1 if any(f["severity"] == "error" for f in findings) else 0


def _stdout():
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (ValueError, OSError):
        pass
    return sys.stdout


if __name__ == "__main__":
    sys.exit(main())
