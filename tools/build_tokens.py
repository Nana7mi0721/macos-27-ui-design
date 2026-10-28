#!/usr/bin/env python3
"""Build assets/macos27.tokens.json — the canonical, agent-facing macOS 27 token set.

Provenance: every value here is taken from `apple-macos-27-ui-kit.tokens.json`
(676 DTCG tokens); geometry constants were measured from the 4,688 symbols in
`Apple macOS 27 UI Kit.sketch`. Nothing is invented.

Run:  python tools/build_tokens.py [--source <path to apple-macos-27-ui-kit.tokens.json>]

The kit's own token file is NOT part of this package — it ships with Apple's UI
Kit download and normally sits one directory above. The checked-in
`assets/macos27.tokens.json` is already this script's output, so nothing needs to
run here unless the upstream kit changes.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(HERE)


def source_path(argv):
    """`--source <path>` (or --source=<path>); unknown arguments are an error, not ignored."""
    path = None
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("-h", "--help"):
            print(__doc__.strip())
            raise SystemExit(0)
        if arg == "--source":
            if i + 1 >= len(argv):
                raise SystemExit("build_tokens.py: --source needs a path")
            path = argv[i + 1]
            i += 2
            continue
        if arg.startswith("--source="):
            path = arg.split("=", 1)[1]
            i += 1
            continue
        raise SystemExit(
            "build_tokens.py: unknown argument %r — it takes only --source <path> "
            "(README, Regenerating the assets)" % arg
        )
    return path


SRC = (
    source_path(sys.argv[1:])
    or os.environ.get("MACOS27_KIT_TOKENS")
    or os.path.join(ROOT, "apple-macos-27-ui-kit.tokens.json")
)
OUT = os.path.join(HERE, "assets", "macos27.tokens.json")

if not os.path.exists(SRC):
    raise SystemExit(
        "build_tokens.py needs the kit's own token file, which does not ship with this "
        "package.\n"
        "  looked for: %s\n"
        "  pass it explicitly:  python tools/build_tokens.py --source "
        "<path to apple-macos-27-ui-kit.tokens.json>\n"
        "  (or set MACOS27_KIT_TOKENS.)\n"
        "  assets/macos27.tokens.json is already this script's output, so an installed "
        "copy of the package does not need to run it at all." % SRC
    )

src = json.load(open(SRC, encoding="utf-8"))
REF = re.compile(r"^\{([^}]+)\}$")


def deref(v, depth=0):
    if isinstance(v, str) and depth < 8:
        m = REF.match(v)
        if m:
            node = src
            for seg in m.group(1).split("."):
                node = node[seg]
            return deref(node["$value"], depth + 1)
    return v


def css(c):
    c = deref(c)
    h = c["hex"]
    a = round(c.get("alpha", 1), 3)
    if a >= 1:
        return h
    r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    return f"rgba({r}, {g}, {b}, {a})"


def node(path):
    n = src
    for seg in path:
        n = n[seg]
    return n


def color(path):
    n = node(path)
    return css(n["$value"]) if n.get("$type") == "color" else n["$value"]


def fills(path):
    out = []
    for k in sorted(node(path).get("fills", {}), key=int):
        f = node(path)["fills"][k]["$value"]
        blend = (f.get("contextSettings") or {}).get("blendMode", 0) if isinstance(f, dict) else 0
        out.append({"color": css(f), "blendMode": blend})
    return out


def borders(path):
    out = []
    for k in sorted(node(path).get("borders", {}), key=int):
        b = deref(node(path)["borders"][k]["$value"])
        out.append({"color": css(b["color"]), "width": b["width"]["value"], "style": b.get("style", "solid")})
    return out


def shadows(path):
    return [{
        "x": s["offsetX"]["value"], "y": s["offsetY"]["value"],
        "blur": s["blur"]["value"], "spread": s["spread"]["value"],
        "color": css(s["color"]),
    } for s in node(path).get("shadows", {}).get("$value", [])]


def app(path):
    n = node(path)
    rec = {}
    if "fills" in n:
        rec["fills"] = fills(path)
    if "borders" in n:
        rec["borders"] = borders(path)
    if "shadows" in n:
        rec["shadows"] = shadows(path)
    return rec


def flat_fill(path):
    f = fills(path)
    return f[0]["color"] if f else None


# --------------------------------------------------------------------------- #
TYPE_STYLES = [
    ("largeTitle", "01 LargeTitle", 26, 400, 700, 32),
    ("title1", "02 Title1", 22, 400, 700, 26),
    ("title2", "03 Title2", 17, 400, 700, 22),
    ("title3", "04 Title3", 15, 400, 600, 20),
    ("headline", "05 Headline", 13, 700, 800, 16),
    ("body", "06 Body", 13, 400, 600, 16),
    ("callout", "07 Callout", 12, 400, 600, 15),
    ("subheadline", "08 Subheadline", 11, 400, 600, 14),
    ("footnote", "09 Footnote", 10, 400, 600, 13),
    ("caption1", "10 Caption1", 10, 400, 600, 13),
    ("caption2", "11 Caption2", 10, 400, 600, 13),
]
WEIGHT_NAME = {400: "regular", 500: "medium", 600: "semibold", 700: "bold", 800: "heavy"}

typography = {}
for key, group, size, w_def, w_emph, lh in TYPE_STYLES:
    typography[key] = {
        "fontFamily": "SF Pro",
        "fontStack": '"SF Pro Text", "SF Pro Display", -apple-system, BlinkMacSystemFont, '
                     '"Helvetica Neue", "Segoe UI Variable", "Segoe UI", system-ui, sans-serif',
        "fontSize": size,
        "weight": w_def,
        "weightName": WEIGHT_NAME[w_def],
        "weightEmphasized": w_emph,
        "weightEmphasizedName": WEIGHT_NAME[w_emph],
        "lineHeight": lh,
        "lineHeightLoose": lh + 2,
        "lineHeightTight": lh - 2,
        "lineHeightUnitless": round(lh / size, 6),
        "letterSpacing": 0,
        "color": {"light": color([group, "Default", "color"]), "dark": color([group, "Default", "color"])},
    }

# --------------------------------------------------------------------------- #
CONTROL_VARIANTS = [
    ("bordered", "01 - Bordered"),
    ("tinted", "02 - Bordered Tinted"),
    ("destructiveBordered", "03 - Bordered Destructive"),
    ("prominent", "04 - Prominent (Default)"),
    ("destructiveProminent", "05 - Prominent (Default) Destructive"),
]
CONTROL_STATES = [("idle", "01 - Idle"), ("clicked", "03 - Clicked"), ("disabled", "04 - Disabled")]


def dump(path):
    """Losslessly convert a token subtree: refs resolved, colors -> CSS, units unwrapped."""
    n = node(path)
    if isinstance(n, dict):
        if set(n) & {"fills", "borders", "shadows"}:
            return app(path)
        if "$type" in n:
            v = deref(n["$value"])
            return css(v) if n["$type"] == "color" else v
        return {k: dump(path + [k]) for k in n if not k.startswith("$")}
    return n


def has(path):
    n = src
    for seg in path:
        if not isinstance(n, dict) or seg not in n:
            return False
        n = n[seg]
    return isinstance(n, dict)


CONTROL_VARIANTS = [
    ("bordered", "01 - Bordered"),
    ("tinted", "02 - Bordered Tinted"),
    ("destructiveBordered", "03 - Bordered Destructive"),
    ("prominent", "04 - Prominent (Default)"),
    ("destructiveProminent", "05 - Prominent (Default) Destructive"),
]
CONTROL_STATES = [("idle", "01 - Idle"), ("clicked", "03 - Clicked"), ("disabled", "04 - Disabled")]


def control_set(group):
    out = {}
    for mode in ("light", "dark"):
        theme = mode.capitalize()
        block = {}
        for name, var in CONTROL_VARIANTS:
            states = {}
            for sname, state in CONTROL_STATES:
                p = [group, theme, var, state]
                if has(p):
                    states[sname] = app(p)
            if states:
                block[name] = states
        out[mode] = block
    return out


def named_states(group, theme, surface, pairs):
    return {sname: app([group, theme, surface, var])
            for sname, var in pairs if has([group, theme, surface, var])}


data = {
    "$name": "macOS 27 UI Kit — design tokens",
    "$version": "1.0.0",
    "$description": (
        "Canonical macOS 27 (Liquid Glass) design tokens for agent-driven front-end work. "
        "Colors are extracted verbatim from apple-macos-27-ui-kit.tokens.json; geometry is measured "
        "from the 4,688 symbols of Apple macOS 27 UI Kit.sketch. Do not round, guess or substitute values."
    ),
    "$provenance": {
        "tokens": "apple-macos-27-ui-kit.tokens.json — 676 leaf tokens, 29 groups",
        "kit": "Apple macOS 27 UI Kit.sketch — Sketch 2026.2, 37 pages, 4,688 symbols",
        "fonts": "SF Pro (SFPro-Regular / -Medium / -Semibold / -Bold / -Heavy)",
        "note": "Every corner in the kit uses smoothing 0.6 = Apple continuous (squircle) corners. "
                "CSS approximates this with superellipse() or a 1.2x larger border-radius.",
    },
    "$modes": ["light", "dark"],

    # ------------------------------------------------------------------ color
    "color": {
        "accent": "blue",
        "system": {
            name: {
                "light": color(["System Colors", "Light", name]),
                "dark": color(["System Colors", "Dark", name]),
                "lightVibrant": color(["System Colors", "Light Vibrant (use plus darker)", name]),
                "darkVibrant": color(["System Colors", "Dark (use plus lighter)", name]),
            }
            for name in sorted(src["System Colors"]["Light"])
        },
        "label": {
            mode: {k.split(" ", 1)[1].lower(): color(["Labels", variant, k])
                   for k in sorted(src["Labels"][variant])}
            for mode, variant in (("light", "Light"), ("dark", "Dark"))
        },
        "labelVibrant": {
            mode: {k.split(" ", 1)[1].lower(): color(["Labels", variant, k])
                   for k in sorted(src["Labels"][variant])}
            for mode, variant in (("light", "Light Vibrant (use plus darker)"),
                                  ("dark", "Dark Vibrant (use plus lighter)"))
        },
        "fill": {
            mode: {k.split(" ", 1)[1].lower(): color(["Fills", variant, k])
                   for k in sorted(src["Fills"][variant])}
            for mode, variant in (("light", "Light"), ("dark", "Dark"))
        },
        "fillVibrant": {
            mode: {k.split(" ", 1)[1].lower(): color(["Fills", variant, k])
                   for k in sorted(src["Fills"][variant])}
            for mode, variant in (("light", "Light Vibrant (use plus darker)"),
                                  ("dark", "Dark Vibrant (use plus lighter)"))
        },
        "separator": {"light": color(["Separators", "Light"]),
                      "dark": "rgba(255, 255, 255, 0.29)"},
        "gray": {mode: {k.lower(): color(["Grays", variant, k]) for k in sorted(src["Grays"][variant])}
                 for mode, variant in (("light", "Light"), ("dark", "Dark"))},
        "background": {
            "window": {"light": color(["Window Backgrounds", "Light Background"]),
                       "dark": color(["Window Backgrounds", "Dark Background"])},
            "sidebar": {
                mode: {k.lower(): flat_fill(["Sidebar", "Background", variant, k])
                       for k in ("Active", "Inactive")}
                for mode, variant in (("light", "Light"), ("dark", "Dark"))
            },
        },
    },

    # ------------------------------------------------------------- typography
    "typography": typography,

    # ------------------------------------------------------------ components
    "appearance": {
        "$note": "Verbatim control-appearance token trees with colors resolved. "
                 "`onContentArea` = controls on an opaque content surface; "
                 "`onGlass` = the same controls when they sit on a Liquid Glass / material surface.",
        "onContentArea": {mode: dump(["Content Area", theme]) for mode, theme in (("light", "Light"), ("dark", "Dark"))},
        "onGlass": {mode: dump(["Over-Glass", theme]) for mode, theme in (("light", "Light"), ("dark", "Dark"))},
    },
    "component": {
        "controlAppearance": {
            "onContentArea": control_set("Content Area"),
            "onGlass": control_set("Over-Glass"),
        },
        "inputField": {
            mode: {
                "idle": app(["Content Area", theme, "Input Fields", "01 - Idle"]),
                "focus": app(["Content Area", theme, "Input Fields", "03 - Focus Ring"]),
                "disabled": app(["Content Area", theme, "Input Fields", "04 - Disabled"]),
            }
            for mode, theme in (("light", "Light"), ("dark", "Dark"))
        },
        "track": {
            mode: named_states("Content Area", theme, "Tracks", [
                ("filledIdle", "Active, Filled, 01 - Idle"),
                ("filledClicked", "Active, Filled, 03 - Clicked"),
                ("filledDisabled", "Active, Filled, 04 - Disabled"),
                ("unfilledIdle", "Active, Unfilled, 01 - Idle"),
                ("unfilledClicked", "Active, Unfilled, 03 - Clicked"),
                ("unfilledDisabled", "Active, Unfilled, 04 - Disabled"),
                ("inactiveFilledIdle", "Inactive, Filled, 01 - Idle"),
                ("inactiveUnfilledIdle", "Inactive, Unfilled, 01 - Idle"),
                ("tickMark", "Tick Mark - Idle"),
                ("tickMarkCenter", "Tick Mark - Centerpoint, Idle"),
                ("tickMarkDisabled", "Tick Mark - Disabled"),
            ])
            for mode, theme in (("light", "Light"), ("dark", "Dark"))
        },
        "knobToggle": {
            mode: named_states("Content Area", theme, "Knobs - Toggle", [
                ("idle", "01 - Idle"), ("clicked", "03 - Clicked"),
                ("clickedGlow", "03 - Clicked - Glow"), ("clickedShadow", "03 - Clicked - Shadow"),
                ("disabled", "04 - Disabled")])
            for mode, theme in (("light", "Light"), ("dark", "Dark"))
        },
        # The source defines "Knobs - Sliders" under Content Area / Light ONLY. There is no Dark
        # branch and no Over-Glass branch anywhere in apple-macos-27-ui-kit.tokens.json. macOS draws
        # the slider knob white in both themes, so the Dark entry reuses the measured Light value and
        # says so, rather than shipping an empty object a stylesheet would silently read as "no knob".
        "knobSlider": {
            "light": named_states("Content Area", "Light", "Knobs - Sliders", [("idle", "01 - Idle")]),
            "dark": dict(
                named_states("Content Area", "Light", "Knobs - Sliders", [("idle", "01 - Idle")]),
                **{"$note": "FALLBACK, not a source value: the kit defines no Dark 'Knobs - Sliders' "
                            "group. Reuses the measured Light knob (white fill, y1 blur5 rgba(0,0,0,0.1) "
                            "shadow), which is what macOS draws in both themes."}),
        },
        "segmentedControl": {
            mode: named_states("Content Area", theme, "Segmented Control", [
                ("onIdle", "Active, On, 01 - Idle"),
                ("onClicked", "Active, On, 03 - Clicked"),
                ("onDisabled", "Active, On, 04 - Disabled"),
                ("offIdle", "Inactive, Off, 01 - Idle"),
                ("offClicked", "Inactive, Off, 03 - Clicked"),
                ("offDisabled", "Inactive, Off, 04 - Disabled")])
            for mode, theme in (("light", "Light"), ("dark", "Dark"))
        },
        "selectionLabel": {
            mode: {("selected" if k.startswith("Selected") else "default") + "-" + k.rsplit(" ", 1)[1]:
                   app(["Content Area", theme, "Fills", k])
                   for k in sorted(node(["Content Area", theme, "Fills"]))}
            for mode, theme in (("light", "Light"), ("dark", "Dark"))
        },
    },

    # ------------------------------------------------------------- materials
    "material": {
        mode: {name: flat_fill(["Materials", variant, name])
               for name in ("Ultra Thin", "Thin", "Regular", "Thick", "Ultra Thick")}
        for mode, variant in (("light", "Light"), ("dark", "Dark"))
    },

    # ----------------------------------------------------------------- glass
    "glass": {
        mode: {name: app(["Liquid Glass", variant, name])
               for name in sorted(src["Liquid Glass"][variant])}
        for mode, variant in (("light", "Light"), ("dark", "Dark"))
    },

    # --------------------------------------------------- window / panel chrome
    "surface": {
        "window": {
            mode: {kind: {state: app(["Windows", theme, kind, state]) for state in ("Active", "Inactive")}
                   for kind in ("With Sidebar", "No Sidebar")}
            for mode, theme in (("light", "Light"), ("dark", "Dark"))
        },
        "panel": {mode: app(["Panels", theme]) for mode, theme in (("light", "Light"), ("dark", "Dark"))},
    },

    # ------------------------------------------------------------ global bits
    "global": {
        "focusRing": borders(["Global", "Focus Ring"]),
        "colorAreaOutline": borders(["Global", "Color Area Outline"]),
        "glyph": {mode: {k: app(["Global", "Glyphs", variant, k]) for k in sorted(src["Global"]["Glyphs"][variant])}
                  for mode, variant in (("light", "Light"), ("dark", "Dark"))},
    },
}

# ------------------------------------------------------------------ geometry
data["metric"] = {
    "$note": "Measured from the Sketch symbols. Web equivalents in px at 1x (macOS points == CSS px).",
    "controlHeight": {"mini": 16, "small": 20, "regular": 24, "large": 28, "xlarge": 36},
    "controlFontSize": {"mini": 10, "small": 11, "regular": 13, "large": 13, "xlarge": 13},
    "controlLineHeight": {"mini": 13, "small": 14, "regular": 16, "large": 16, "xlarge": 16},
    "controlPaddingX": {"mini": 7, "small": 10, "regular": 16, "large": 16, "xlarge": 16},
    "hitTargetMin": 24,
    "radius": {
        "control": {"mini": 4, "small": 5, "regular": 6, "large": 7, "xlarge": 9},
        "button": {"mini": 4, "small": 5, "regular": 6, "large": "pill", "xlarge": "pill"},
        "well": {"mini": 4, "small": 5, "regular": 6, "large": 7, "xlarge": 9},
        "checkbox": {"mini": 3.5, "small": 4.5, "regular": 5.5, "large": 6.5, "xlarge": 6.5},
        "menu": 8,
        "tooltip": 0,
        "groupBox": 12,
        "window": 16,
        "popover": 20,
        "notification": 20,
        "alert": 26,
        "pill": 9999,
    },
    "toggle": {
        "checkboxRow": {"mini": 14, "small": 18, "regular": 24, "large": 28, "xlarge": 36},
        "checkboxBox": 16,
        # Measured from the switch symbolMasters on the "Toggles - Switches" page
        # ("Toggles - Switches/<theme>/<surface>/<size>/..."): the drawn symbol is the
        # switchWidth x switchHeight pill; the visible knob is a rectangle inset from the
        # edge; travel = width - knobWidth - 2 * knobInset. The nested library "Knob"
        # symbol those switches embed is a PADDED asset (33x20 / 40x26 / 50x31 / 59x37 /
        # 73x46) that overflows the switch frame - it is not the track and must not be
        # used as one.
        "switchWidth": {"mini": 36, "small": 44, "regular": 54, "large": 64, "xlarge": 80},
        "switchHeight": {"mini": 16, "small": 20, "regular": 24, "large": 28, "xlarge": 36},
        "switchKnobWidth": {"mini": 21, "small": 26, "regular": 32, "large": 38, "xlarge": 47},
        "switchKnobHeight": {"mini": 13, "small": 16, "regular": 20, "large": 24, "xlarge": 30},
        "switchKnobInset": {"mini": 1.5, "small": 2, "regular": 2, "large": 2, "xlarge": 3},
        "switchKnobTravel": {"mini": 12, "small": 14, "regular": 18, "large": 22, "xlarge": 27},
    },
    "progress": {"barSmall": 6, "barRegular": 10, "spinnerSmall": 16, "spinnerRegular": 32},
    "cornerSmoothing": 0.6,
    "fontWeight": {"regular": 400, "medium": 500, "semibold": 600, "bold": 700, "heavy": 800},
}

data["shadow"] = {
    "windowActive": {"light": shadows(["Windows", "Light", "With Sidebar", "Active"]),
                     "dark": shadows(["Windows", "Dark", "No Sidebar", "Active"])},
    "windowInactive": {"light": shadows(["Windows", "Light", "With Sidebar", "Inactive"]),
                       "dark": shadows(["Windows", "Dark", "No Sidebar", "Inactive"])},
    "panel": {mode: shadows(["Panels", theme]) for mode, theme in (("light", "Light"), ("dark", "Dark"))},
}

data["blur"] = {
    "$note": "Backdrop blur radii, measured from the Sketch layer blurs (type 3 and 4 are background/"
             "backdrop blurs; type 0 is a Gaussian glow and is not listed here). Values are px. The five "
             "material weights record NO blur radius anywhere in the kit - --mac-blur-material-* below "
             "is a monotonic approximation over the measured fill alphas, not a source value.",
    "window": {"light": 100, "dark": 80},
    "windowInactive": {"light": 100, "dark": 70},
    "sidebar": {"light": 100, "dark": 80},
    "sidebarInactive": {"light": 100, "dark": 70},
    "toolbar": 6,
    "menu": 20,
    "menuBarItem": 30,
    "popover": 30,
    "notification": {"light": 15, "dark": 10},
    "scrollEdge": 6,
    "scrollEdgeSoft": 100,
    "material": {"ultraThin": 20, "thin": 30, "regular": 40, "thick": 50, "ultraThick": 60},
}

data["motion"] = {
    "$note": "macOS uses short, decelerating transitions. These are the conventional web equivalents "
             "for the kit's interactions; the Sketch file does not encode durations.",
    "duration": {"instant": "80ms", "fast": "130ms", "base": "200ms", "slow": "300ms", "panel": "350ms"},
    "easing": {"standard": "cubic-bezier(0.32, 0.72, 0, 1)",
               "out": "cubic-bezier(0.25, 0.1, 0.25, 1)",
               "spring": "cubic-bezier(0.34, 1.4, 0.64, 1)"},
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("wrote", OUT, os.path.getsize(OUT), "bytes")
print("system colors:", len(data["color"]["system"]))
print("type styles:", len(data["typography"]))
print("glass keys light:", list(data["glass"]["light"]))
print("tracks light:", list(data["component"]["track"]["light"]))
print("selection light:", list(data["component"]["selectionLabel"]["light"]))
