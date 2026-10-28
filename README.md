# macOS 27 UI design — a skill for agents

A skill package that makes a coding agent design and build front-end interfaces in Apple's
**macOS 27 "Liquid Glass"** visual language.

It is not a theme, and not a set of screenshots to imitate. It is the *specification*: measured values,
paste-ready code, framework recipes, and a linter that tells the agent when it got it wrong.

---

## Why this exists

Ask a model to "make it look like macOS" and you get the same five mistakes every time: 40-pixel-tall
controls, a single `backdrop-filter: blur(20px)` standing in for the whole material, `#666` where an alpha
should be, `outline: 2px solid blue` focus rings, and a dark mode produced by inverting the light one.

Those are not taste errors. They are *information* errors — the model has no numbers. This package supplies
them.

## Where the numbers come from

| Source | What was extracted |
|---|---|
| `Apple macOS 27 UI Kit.sketch` — 110 MB, Sketch 2026.2, **4,688 symbols across 37 pages** | per-symbol geometry (frames, radii, corner smoothing), fills, borders, shadow stacks, backdrop-blur radii, and text attributes (font, size, line-height, colour) |
| `apple-macos-27-ui-kit.tokens.json` — 373 KB, **676 tokens in 29 groups** | the semantic token layer: system colours, label ladders, fill ramps, materials, Liquid Glass stacks, control appearance per variant × state × surface, panels, windows, sidebars |

Both were parsed programmatically, layer by layer. Every value in `references/` traces back to one of them.
Where the kit does not specify something, the package says so and labels the value `derived` rather than
quietly inventing it — inline, in a `/* derived: … */` comment that names what was missing. The three
families you meet most often are motion timings and easings (the kit encodes none), the five material blur
radii (the only blur it does not record — every other surface's radius is measured), and the dark-mode
slider knob, which the source omits outright. Smaller ones exist and are flagged the same way wherever they
occur: the disabled slider's opacity, the indeterminate progress bar's width and its 1.5 s loop, the
spinner's stroke width, a row-hover colour the kit never draws, and the app icon's corner ratio.

The generated artifact is `assets/macos27.tokens.json` — 165 KB of resolved, normalised tokens with all
`{Group.Path}` references inlined and every colour converted to CSS syntax.

## Install

The package is self-contained. Copy or clone it anywhere; nothing in it depends on being in a particular
location.

### As a DSH skill

```bash
# Windows (PowerShell)
Copy-Item -Recurse "macos-27-ui-design" "$env:USERPROFILE\.dsh\skills\macos-27-ui-design"

# macOS / Linux
cp -r macos-27-ui-design ~/.dsh/skills/
```

The agent then loads it automatically whenever a request mentions macOS styling, Liquid Glass, or Apple-like
UI.

### As a plain reference

Point your agent at `SKILL.md`. It is written to be read on its own — §2 and §5 contain enough values to
produce a credible macOS interface, and the rest of the package is depth for when you need it.

### As CSS only

If all you want is the stylesheet, `assets/macos27.css` is standalone: no build step, no dependencies, no
framework. Link it and use the `--mac-*` custom properties and `.mac-*` classes.

```html
<link rel="stylesheet" href="macos-27-ui-design/assets/macos27.css">
<button class="mac-button">Cancel</button>
<button class="mac-button mac-button--prominent">Save</button>
<p class="mac-text-callout">Changes are saved automatically.</p>
```

## What is in the box

```
macos-27-ui-design/
├── SKILL.md                       entry point — when to load, the workflow, the fast path
├── README.md                      this file
├── references/
│   ├── 01-foundations.md          the two surfaces, glass and material stacks, depth, motion
│   ├── 02-color.md                every colour: label ladder, fill ramp, 12 accents, dark deltas
│   ├── 03-typography.md           the 11 text styles, weights, leading
│   ├── 04-metrics.md              size ladders, radii, padding, hit targets, layout dimensions
│   ├── 05-components.md           per-component measured geometry + paste-ready HTML/CSS
│   ├── 06-patterns.md             window shells, navigation, toolbars, dialogs, empty states
│   ├── 07-verification.md         the MACnnn catalogue and the pre-ship checklist
│   └── 08-native-mapping.md       SwiftUI/AppKit equivalents, and the web's real limits
├── assets/
│   ├── macos27.tokens.json        generated — the machine-readable source of truth
│   ├── macos27.css                generated — all --mac-* properties, light + dark
│   ├── tailwind.preset.js         Tailwind theme preset
│   ├── recipes/                   vanilla · react-tailwind · vue · svelte
│   └── demo.html                  self-contained live reference
└── tools/
    ├── build_tokens.py            source tokens → assets/macos27.tokens.json
    ├── build_css.py               tokens → assets/macos27.css + assets/tailwind.preset.js
    ├── check_style.py             the linter
    ├── CONTRACT.md                contributor contract
    └── NAMING.md                  the authoritative --mac-* registry
```

## Using the recipes

All four web recipes (vanilla, React + Tailwind, Vue, Svelte) deliberately use **the same class names and the
same token names**. An agent that has learned one has learned all four; nothing has to be re-derived when a
project changes stack.

```jsx
// React + Tailwind
import preset from './macos-27-ui-design/assets/tailwind.preset.js'

export default {
  presets: [preset],
  content: ['./src/**/*.{js,jsx,ts,tsx}'],
}
```

```css
/* or plain CSS */
@import './macos-27-ui-design/assets/macos27.css';
```

One thing to know before you copy a snippet out of `references/`: those code examples carry their own `<style>`
blocks so they render standalone, with nothing linked. If you imported `assets/macos27.css`, the blocks are
redundant — take the markup and the class names only. A local rule that re-declares a sheet class overrides it,
which is how a page ends up with a switch that never turns on.

## Verify

The linter is the part that makes the skill self-correcting. Run it after generating UI:

```bash
python macos-27-ui-design/tools/check_style.py ./src
```

Paths are positional — files or directories, any number of them. Real output from a file that gets six
things wrong:

```
src/Toolbar.css:1: error MAC011 height: 34px is an iOS-sized control; macOS 27 desktop controls top out at 36px (xlarge)
src/Toolbar.css:1: error MAC003 border-radius 14px on a regular button control (no size hint in this rule, assumed regular); the kit measures 6px (metric.radius.button.regular)
src/Toolbar.css:1: warning MAC001 #F3F4F6 is a near-miss of token #F4F4F4 (color.background.sidebar.light.inactive); delta 2/255
src/Toolbar.css:2: error MAC010 backdrop-filter without a translucent fill on the same surface; vibrancy is a tinted alpha fill plus the blur, never the blur alone
src/Toolbar.css:3: error MAC005 single-layer box-shadow on the menu surface `.mac-menu`; the kit stacks 2-8 shadows
src/Toolbar.css:4: error MAC004 font-size 14px is outside the type scale 10/11/12/13/15/17/22/26
src/Toolbar.css:5: error MAC006 outline: 2px solid #0088FF on a focus rule
6 errors, 1 warning in 7 findings (1 file checked)
```

Exit code is 1 when errors exist, so it works in CI. `--self-test` checks the linter itself,
`--list-codes` prints the catalogue and `--fix-suggest` prints the replacement for each finding.
`references/07-verification.md` explains every code.

## Regenerating the assets

The generated files are checked in, so you never *have* to run these — but if the upstream kit changes:

```bash
python tools/build_tokens.py --source apple-macos-27-ui-kit.tokens.json
python tools/build_css.py    --tokens assets/macos27.tokens.json
```

`build_tokens.py` needs the kit's **own** token file, which is not part of this package — it ships
with the UI Kit download and normally sits one directory above. Point `--source` at it (or set
`MACOS27_KIT_TOKENS`); with no source and no argument the script says so and stops. The checked-in
`assets/macos27.tokens.json` *is* its output, so nothing needs to run here unless the upstream kit
changes. Both scripts reject an argument they do not know rather than ignoring it — a generator that
silently builds from the wrong file is worse than one that stops.

`build_css.py` writes **both** `assets/macos27.css` and `assets/tailwind.preset.js` from the same registry pass, so
the stylesheet and the Tailwind preset can never disagree about which classes exist. It reads `tools/NAMING.md`
§12.1 for the class list and refuses to write a name the stylesheet does not define.

Both generators are deterministic: running either twice produces a byte-identical file.

## Design notes

**Two surfaces, not one.** The single most important structural idea in the kit is that a control takes a
different appearance depending on what it sits *on*: the flat content area, or a translucent glass material.
The package models this as two parallel token trees, `appearance.onContentArea` and `appearance.onGlass`, and
never blends them. If you take one thing from this package, take that.

**Translucency is a blur *and* geometry.** Liquid Glass needs both halves, and the kit records both. The blur
half is a measured backdrop radius per surface — 100px behind a window or sidebar in light mode, 80 active /
70 inactive in dark, 20 for menus, 30 for popovers and the menu bar, 15/10 for notifications, 6 for the
toolbar band. The geometry half is a stack of three to ten low-alpha fills composed with blend modes, plus a
multi-shadow rim that includes light-coloured and *negative-spread* shadows to model the edge highlight.
`--mac-blur-*` and `glass.*` hold those literally, because getting either half wrong is exactly what makes
imitation macOS UI look wrong.

**Authored dark mode.** Dark values are not derived by inverting light ones — several tokens move in ways
inversion cannot produce. Every token therefore carries both.

## Scope and honesty

This is a **web** implementation of a **native** visual language. Three things genuinely cannot be reproduced
in a browser: window-server vibrancy (real desktop content bleeding through), traffic-light window controls
and their integration with the OS window manager, and per-pixel desktop blending. `references/08-native-mapping.md`
documents each limit and the closest honest approximation. An agent that knows where the wall is will design
around it instead of producing a bad fake.

Two modern-CSS dependencies are worth naming rather than discovering at runtime. `--mac-sidebar-selected-bg`
is published as `color-mix(in srgb, black 11%, transparent)` — exact rather than approximate, because the
kit's measured 11% has no token close enough to alias and the linter rejects the literal as a 3/255
near-miss; `color-mix()` needs Chrome/Edge 111+, Safari 16.2+ or Firefox 113+. The sheet scrim and the two
properties of the progress track are written with `light-dark()`, because those are measured literals that
exist in no token and whose light and dark values genuinely differ; `light-dark()` needs Chrome/Edge 123+,
Safari 17.5+ or Firefox 120+, and it reads the `color-scheme` that the three generated theme blocks set.
Everything else in the sheet is ordinary CSS with no such floor. If you must support older engines,
hard-code the resolved values — `color(srgb 0 0 0 / 0.11)` for the light sidebar fill and
`color(srgb 1 1 1 / 0.11)` for the dark one; for the progress track `rgba(0,0,0,0.06)` /
`rgba(255,255,255,0.08)` with the inset ring `rgba(0,0,0,0.07)` / `rgba(255,255,255,0.04)`.

## Licence and provenance

The source `.sketch` kit and `tokens.json` are Apple's design resources; they are not redistributed here.
What this package contains is *measurements and derived CSS* — values, geometry, and code. Treat the
underlying design language as Apple's.
