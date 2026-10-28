# Verification and self-check

This is the last document you read before calling a screen finished, and the first one you open when a
screen looks wrong but you cannot say why. It contains the numbered checklist for every visual decision the
package makes, the complete catalogue of the twelve violations `tools/check_style.py` detects, the checks a
script cannot perform, and the failure modes that language models produce most often when asked to write
macOS-looking UI. Read it after building a screen; read §5 again if the screen already existed and was
written in another visual language. Read §9 before reporting a defect in this package: it lists the ways a
measurement has already been read wrongly.

## Table of contents

- [1. Run the linter](#1-run-the-linter)
- [2. The checklist](#2-the-checklist)
- [3. Checks the script cannot do](#3-checks-the-script-cannot-do)
- [4. The violation catalogue](#4-the-violation-catalogue)
- [5. Common failure modes of LLM-generated UI](#5-common-failure-modes-of-llm-generated-ui)
- [6. Suppressing a finding](#6-suppressing-a-finding)
- [7. Definition of done](#7-definition-of-done)
- [8. Deliberate exemptions](#8-deliberate-exemptions)
- [9. Traps when you verify by measurement](#9-traps-when-you-verify-by-measurement)
- [Related](#related)

## 1. Run the linter

`tools/check_style.py` is dependency-free Python 3 (no third-party imports, no POSIX-only calls) and reads
`assets/macos27.tokens.json` at run time, so the allow-list is the token file and never a copy of it. It
lints `.css`, `.html`, `.js`, `.jsx`, `.ts`, `.tsx`, `.vue`, `.svelte` and markdown (`.md`, `.mdx`). Colours
written in a `<style>` block, a `style=""` attribute, a styled-components template or an SVG `fill=`
attribute are all checked. In markdown only fenced code blocks are linted, so a page that merely mentions a
colour, or quotes a shell command, is never reported.

A directory argument is walked **recursively**, because a project's UI files are almost never flat. Dot
directories (`.git`, `.next`, `.venv`, …) and the build and dependency trees `node_modules`, `dist`, `build`,
`target`, `vendor`, `venv`, `coverage` and `__pycache__` are skipped; `--exclude` narrows the walk further and
`--no-recursive` restores a top-level-only run. The summary line counts the files actually linted, so a run
that silently checked nothing is visible at a glance.

```bash
# from the package root
python tools/check_style.py .                        # lint the current project, recursively
python tools/check_style.py --dir src/               # same, named explicitly (repeatable)
python tools/check_style.py --only MAC005,MAC010 .   # one or two rules while iterating
python tools/check_style.py --fix-suggest src/       # print the token that should replace each value
python tools/check_style.py --json src/ > report.json
python tools/check_style.py --quiet src/             # errors only, for CI logs
python tools/check_style.py --no-recursive .         # top level of the project only
python tools/check_style.py . --exclude '*.md'       # source only, skip documentation
python tools/check_style.py --self-test              # prove the linter itself still works
```

Run it from another project by pointing at the script, which finds its own token file:

```bash
python /path/to/macos-27-ui-design/tools/check_style.py .
```

Paths resolve against the **process's working directory**, not against the script, so the number of `..`
segments depends on where you are standing. Both commands below run from the package root, where the
workspace root is one level up and not two:

```bash
python tools/check_style.py ../temp/acceptance3/app.html
#   0 errors, 0 warnings in 0 findings (1 file checked)            -> exit 0
python tools/check_style.py ../../temp/acceptance3/app.html
#   ../../temp/acceptance3/app.html:0: error PATH no such file or directory - a path named on the command line must be walkable, or the run has checked nothing
#   1 error, 0 warnings in 1 finding (0 files checked)             -> exit 1
```

Read the `(N files checked)` count on the summary line every time. `0 files checked` means the command found
nothing to look at, which is the most common way a lint gate goes quiet; §1.1 is the rule that decides
whether an empty run is an error or a pass.

| Flag | Effect |
|---|---|
| `--dir DIR` | walk a directory recursively (repeatable; identical to naming it as a path) |
| `--no-recursive` | lint only the files directly inside a directory |
| `--json` | machine-readable report instead of the text lines |
| `--fix-suggest` | prints `fix:` and `at:` lines under each finding; never edits a file |
| `--quiet` | prints errors only |
| `--only CODES` / `--ignore CODES` | comma-separated `MAC0NN` list |
| `--exclude GLOB` | skip a path or filename pattern (repeatable); dot-directories and the build and dependency trees above are skipped already |
| `--tokens PATH` | use a different token file |
| `--list-codes` | print the catalogue with severities and exit |
| `--max-size BYTES` | skip a file larger than this (default 4 MiB) |

### 1.1 A path that does not exist is an error

A path **named on the command line** that cannot be walked is a run failure, not a note. It is printed as an
error line on stdout, counted in the summary and it makes the run exit `1`, so a wrapper that keeps only
stdout cannot read a typo as a clean pass:

```bash
python tools/check_style.py ../nope_nope
#   ../nope_nope:0: error PATH no such file or directory - a path named on the command line must be walkable, or the run has checked nothing
#   1 error, 0 warnings in 1 finding (0 files checked)             -> exit 1
```

`PATH` is the run-level code for this and deliberately not one of the twelve `MAC0NN` style codes: it carries
line `0` because no file was read, and `--only` / `--ignore` cannot filter it away — a filter that hid it
would hide the reason the run is empty. `--json` reports it like any other finding, with `"code": "PATH"`.

| What you named | Result |
|---|---|
| a path that does not exist | error `PATH`, `0 files checked`, exit `1` |
| a path that resolves but holds nothing to lint (an empty directory, or one with no `.css`, `.html`, `.md`, … inside) | exit `0`, honest `0 files checked` |
| a subdirectory that cannot be read during a recursive walk | skipped, not reported: that is not a typo in the command |

Exit codes: `0` clean or warnings only, `1` at least one error, `2` bad invocation or an unreadable token
file. Output lines are `path:line: SEVERITY code message`, so any CI log viewer can jump to the line:

```yaml
- run: python tools/check_style.py --quiet .
```

The catalogue is in the script itself: `python tools/check_style.py --list-codes`.

## 2. The checklist

### 2.1 Colour

| # | Look for | Correct | Fix |
|---|---|---|---|
| C1 | A colour literal that is not in `assets/macos27.tokens.json` | every literal is a token value: 174 of them, from `color.system.*`, `color.label.*`, `color.fill.*`, `material.*`, `glass.*`, `surface.*` and the shadow colours | replace the literal with the matching `--mac-*` custom property from `assets/macos27.css`; `--fix-suggest` names the nearest token |
| C2 | Labels built from a set of greys | the alpha ladder: `rgba(0,0,0,0.85 / 0.50 / 0.25 / 0.10 / 0.05 / 0.03)` in light, `#FFFFFF` then white at `0.55 / 0.25 / 0.10 / 0.05 / 0.03` in dark | use `--mac-label-primary` … `--mac-label-seximal`; never a hex grey |
| C3 | `fill` and `label` confused | `color.fill.*` is a surface wash (10 / 8 / 5 / 3 / 2 % black in light, the same alphas in white in dark); `color.label.*` is text and glyph ink (85 % black) | use `--mac-fill-*` for a row or well background, `--mac-label-*` for text |
| C4 | An iOS or Material blue | accent is `#0088FF` light and `#0091FF` dark; the vibrant variant is `#0078F0` / `#0A99FF` | `--mac-accent`; `#0A84FF`, `#007AFF` and `#0A66C2` are all wrong |
| C5 | A separator darker than the kit's | `rgba(60,60,67,0.29)` in light, `rgba(255,255,255,0.29)` in dark | `--mac-separator` |
| C6 | A colour that only exists inside an SVG attribute | the presentation attributes `fill`, `stroke`, `stop-color`, `flood-color`, `bgcolor` carry token colours, usually `currentColor` | tint with `--mac-glyph-neutral` / `-primary` / `-colored` and let `currentColor` carry it |

### 2.2 Typography

| # | Look for | Correct | Fix |
|---|---|---|---|
| T1 | A font size outside the scale | `10 / 11 / 12 / 13 / 15 / 17 / 22 / 26` px only; a 16 px body is the tell of a web default | `--mac-text-<style>-size`; the closest legal sizes to 16 are 15 (`title3`) and 17 (`title2`) |
| T2 | `Inter`, `Roboto`, `Arial`, `Open Sans`, or a bare `system-ui` stack | the token stack: `"SF Pro Text", "SF Pro Display", -apple-system, BlinkMacSystemFont, "Helvetica Neue", "Segoe UI Variable", "Segoe UI", system-ui, sans-serif` | `--mac-font-sans`; the fallbacks are already in it |
| T3 | Line heights that came with the browser | `32 / 26 / 22 / 20 / 16 / 16 / 15 / 14 / 13 / 13 / 13` for `largeTitle … caption2` | `--mac-text-<style>-line` |
| T4 | A weight that is not one of the five | `400 / 500 / 600 / 700 / 800` | `--mac-weight-regular` … `--mac-weight-heavy` |
| T5 | Text smaller than 10 px | `caption2` and `footnote` are the floor at 10 px / 13 px line | move the content up a step in the scale or remove it |

### 2.3 Metrics

| # | Look for | Correct | Fix |
|---|---|---|---|
| M1 | A control whose height is 30, 32, 40 or 44 px | `16 / 20 / 24 / 28 / 36` for mini … xlarge; the checkbox family additionally uses `14 / 18` for its rows | `--mac-control-height-<size>`; a 32 px button is iOS-sized, not macOS |
| M2 | One radius for every component | buttons `4 / 5 / 6 / pill / pill`, wells `4 / 5 / 6 / 7 / 9`, checkboxes `3.5 / 4.5 / 5.5 / 6.5 / 6.5`, menu `8`, window `16`, popover and notification `20`, alert `26`, group box `12`, tooltip `0` | the matching `--mac-radius-*` property; large and xlarge buttons are pills |
| M3 | 8 px or 12 px on everything | see M2: a menu is 8, a well is 6, a window is 16 — they are different scales, not one scale | re-read the family you are styling |
| M4 | A control shorter than its hit target | `metric.hitTargetMin` is 24 px; a mini (16 px) control keeps a 24 px row | pad the row, not the control |
| M5 | Padding that is not the token value | `7 / 10 / 16 / 16 / 16` px horizontal for mini … xlarge | `--mac-control-pad-x-<size>` |
| M6 | Spacing values invented per screen | the spacing steps are `4 / 6 / 8 / 10 / 12 / 16 / 20 / 24 / 32 / 40` | `--mac-space-<n>` |

### 2.4 Components

| # | Look for | Correct | Fix |
|---|---|---|---|
| P1 | A control drawn with one background | controls come in five button variants (`bordered`, `tinted`, `destructive-bordered`, `prominent`, `destructive-prominent`) across `idle / hover / clicked / disabled / focus` | `--mac-on-content-<variant>-<state>-bg`, which holds the finished layer list |
| P2 | The same fill on glass and on the content area | `onGlass` and `onContentArea` are two complete appearance sets with different alphas; `onGlass` defines only `bordered`, `prominent` and `destructive-prominent` | swap the family name: `--mac-on-glass-*` inside a material, `--mac-on-content-*` on a window or panel |
| P3 | A shadow that is one soft layer | window, panel, popover, menu and glass shadows are stacks: the window is a 100 px blur at 40 % plus a 1 px rim at 80 % | `--mac-shadow-window-active` and the `--mac-glass-<surface>-shadow` composed properties |
| P4 | Disabled implemented as `opacity: 0.5` on the whole control | the kit defines disabled fills and borders per variant | `--mac-input-bg-disabled`, `--mac-control-off-disabled`, and the `-disabled` member of the variant family |
| P5 | A segmented control or tab bar with square corners | the segmented track takes the **button** radius, not the well radius: `.mac-segmented` and `.mac-segmented__item` both read `var(--mac-radius-button-regular)`, and the segment fills the track (`align-items: stretch`) with no inset. The two ladders agree at Mini/Small/Regular — 4 / 5 / 6 px — and split at Large/XLarge, where a button becomes a pill and a well stays 7 / 9 px, so a wrong-ladder radius looks right until the control grows (`references/05-components.md` §6.3). A tab bar is the exception: `9px` on `.mac-tabbar__tab`, its own measured radius and not the control radius | `--mac-segmented-track-bg` plus `--mac-segmented-on-bg-idle` |

### 2.5 Layout

| # | Look for | Correct | Fix |
|---|---|---|---|
| L1 | Content that cannot survive a small window | verify at 1024 × 640; the sidebar collapses, the toolbar keeps its items, nothing clips | test the size, then fix with a scroll container or a menu |
| L2 | One centred column of content | macOS windows fill their width; a settings pane is a grouped form, a list is full width | remove `max-width` centring, use `--mac-space-*` insets |
| L3 | The sidebar drawn as a plain `div` with a background colour | the sidebar is its own surface with `--mac-sidebar-bg`, an inactive state and a vibrancy effect (`--mac-blur-sidebar`) | `--mac-sidebar-bg` / `--mac-sidebar-bg-inactive` |
| L4 | A toolbar that is a separate bar with its own colour | the titlebar and toolbar are one unified band over the window's material | `--mac-blur-toolbar` (6 px), `--mac-toolbar*` classes, `--mac-titlebar*` classes |
| L5 | A grid of cards as the primary layout | macOS prefers lists, forms and split views; cards are for discrete choices | replace the card grid with list rows (`--mac-list-row*`) |

### 2.6 Glass and materials

| # | Look for | Correct | Fix |
|---|---|---|---|
| G1 | A glass surface made of one `backdrop-filter: blur()` | a glass surface is a stack of low-alpha fills plus a multi-layer shadow rim: `glass.<theme>["Regular - Large"]` alone has 2 fills and 9 shadows | `--mac-glass-<surface>-bg` and `--mac-glass-<surface>-shadow`, applied together |
| G2 | `backdrop-filter` with no translucent fill behind it | every blur has a matching fill with alpha below 1 | add the fill, or use `--mac-material-<weight>` |
| G3 | An invented blur radius | measured radii: window 100, sidebar 100, toolbar 6, menu 20, popover 30, notification 15 (light) | `--mac-blur-<surface>` |
| G4 | Material weights invented or skipped | five weights whose light alphas are 0.38 / 0.50 / 0.63 / 0.76 / 0.88 (dark: 0.40 / 0.49 / 0.61 / 0.71 / 0.82) | `--mac-material-ultra-thin` … `--mac-material-ultra-thick` |
| G5 | A glass surface with no rim | the glass stacks include 1 px rims at 0 spread, and the dark window border is `rgba(255,255,255,0.2)` | `--mac-window-border-color` / `--mac-panel-border-color`, already part of the composed shadow |

### 2.7 Light and dark

| # | Look for | Correct | Fix |
|---|---|---|---|
| D1 | Dark mode produced by inverting light | every dark value is a token: labels, fills, borders, sidebar, materials | author both blocks; `@media (prefers-color-scheme: dark)` and `[data-theme="dark"]` are both honoured by `macos27.css` |
| D2 | `filter: invert()` / `hue-rotate()` as the theme mechanism | no filter is used for theming anywhere in the kit | replace the filter with token values |
| D3 | A pure white or pure black surface | `#FFFFFF` on a dark surface is always wrong; `#000000` is legal only where the token is black (`surface.window.dark["With Sidebar"]`) | use `--mac-window-bg` (`#FFFFFF` light, `#1E1E1E` dark) or the sidebar tokens |
| D4 | Dark borders that are black-alpha | dark borders are white-alpha (`rgba(255,255,255,0.2)`); light borders are transparent or black-alpha; light and dark are not mirror images | take the border from the dark token, not from the light one |
| D5 | Text that is too dim in one theme only | the ladder is not symmetric: light secondary is 0.50 (3.95:1 on white), dark secondary is 0.55 (5.92:1 on `#1E1E1E`) | check both themes for the same string |

### 2.8 Accessibility

| # | Look for | Correct | Fix |
|---|---|---|---|
| A1 | `outline: 2px solid blue` as the focus indicator | the two-layer recipe: `rgba(0,136,255,0.25)` at 3.5 px outside, `rgba(0,136,255,0.15)` at 1 px inside | `--mac-focus-ring-outer` / `--mac-focus-ring-inner` and `--mac-focus-ring-width-*` |
| A2 | A clickable control smaller than 24 px | `metric.hitTargetMin` = 24 px | grow the row, not the drawing |
| A3 | Body text on a low rung of the ladder | light: primary 15.13:1, secondary 3.95:1, tertiary 1.84:1; dark: primary 16.67:1, secondary 5.92:1, tertiary 2.27:1 | `secondary` and below are metadata: read-only values, timestamps, hints. Body text uses `--mac-label-primary` |
| A4 | Accent-coloured text | `#0088FF` on white is 3.52:1 and the destructive `#FF383C` is 3.57:1, so neither passes 4.5:1 at body size | accent text at headline size or larger, or an accent fill with `--mac-label-on-accent` on top |
| A5 | A preference the UI ignores | `prefers-reduced-transparency` falls back to `--mac-window-bg`, `prefers-reduced-motion` to `--mac-duration-instant` | wrap the material and the transitions in the media query |
| A6 | Keyboard reachability | every control in the tab order, the focus ring visible on every one of them, `aria-label` on icon-only buttons | the script cannot see this; test with the keyboard |

### 2.9 macOS-ness

| # | Look for | Correct | Fix |
|---|---|---|---|
| N1 | A Material elevation shadow, `0 2px 4px rgba(0,0,0,0.2)` | shadows are directional and multi-layer, 2 to 8 per element, with the negative spreads the glass rims use | take the whole composed shadow property |
| N2 | Controls at 40 px with 12 px gaps | controls are small and dense: regular is 24 px, hit target 24 px, spacing from §2.3 M6 | re-derive the row from `--mac-control-height-regular` |
| N3 | Emoji as icons | glyphs are inline SVG paths or an icon font, 16 px, `currentColor`, tinted by `--mac-glyph-*` | replace 🔍 ⚙️ ✅ with a 16 px SVG path |
| N4 | A rounded card that floats over a blurred background | the window is the surface; content sits on `--mac-window-bg` or a panel, and glass is reserved for the sidebar, toolbar, menus, popovers and HUD | move the blur to the chrome, not to the content |
| N5 | Two accents in one window | exactly one accent per window; destructive actions use `--mac-destructive`, and secondary actions use `bordered` or `tinted`, not a second blue | keep one prominent control per view |

## 3. Checks the script cannot do

| # | Check | How to do it | If it fails |
|---|---|---|---|
| V1 | Dark mode is authored, not inverted | read the dark block: every colour in it is a dark token, and the light values are not reused with a filter | re-author from `assets/macos27.tokens.json` `color.*.dark`, `material.dark`, `glass.dark` |
| V2 | Exactly one accent per window | count prominent controls and accent-coloured text per screen | demote all but one to `bordered` or `tinted` |
| V3 | The sidebar is its own surface | it has `--mac-sidebar-bg`, its own inactive state, its own item selection fill and a vibrancy effect | move the sidebar off the window background |
| V4 | Glass is above content, never beside it | the material must overlay content that scrolls under it; two materials adjacent to each other with no content between them is wrong | give one of them a solid surface |
| V5 | 1024 × 640 and 50 % zoom | resize, then zoom the browser to 50 %: at 50 % the design must still read as macOS, and at 1024 × 640 nothing clips | fix the layout, then fix the type scale |
| V6 | Keyboard order and focus visibility | tab through the window once | add the missing ring or move the element |
| V7 | System accent, not a hardcoded one | the accent is `#0088FF` / `#0091FF`; if the product follows the user's system accent, that is a deliberate deviation to state in a comment | document the deviation or revert to the token |

Two further checks belong in this section but need more than one row: reading every background channel
before calling a fill missing, and attributing a measured number to the rule that produced it. Both are in
§9.

## 4. The violation catalogue

Every code below is implemented in `tools/check_style.py`. The reproduce command lints the current
directory; replace `.` with a path to narrow it. `python tools/check_style.py --self-test` runs the built-in
bad fixture and asserts that all twelve codes fire.

| Code | Severity | Catches | Reproduce |
|---|---|---|---|
| MAC001 | error (warning within delta 8 of a token) | a colour literal that is not in the token file; the message names the nearest token and the per-channel distance | `python tools/check_style.py --only MAC001 .` |
| MAC002 | error | a control height that is not one of the five sizes (the checkbox family also accepts 14 and 18) | `python tools/check_style.py --only MAC002 .` |
| MAC003 | error | a `border-radius` that is not the token radius for that family and size | `python tools/check_style.py --only MAC003 .` |
| MAC004 | error | a font size outside `10/11/12/13/15/17/22/26` | `python tools/check_style.py --only MAC004 .` |
| MAC005 | error | a single-layer `box-shadow` on a window, popover, menu, group box, alert, notification or glass surface | `python tools/check_style.py --only MAC005 .` |
| MAC006 | error on a focus rule | `outline` used instead of the two-layer focus ring | `python tools/check_style.py --only MAC006 .` |
| MAC007 | error | an emoji used as an icon | `python tools/check_style.py --only MAC007 .` |
| MAC008 | error | a generic font stack (`Inter`, `Roboto`, `Arial`, bare `system-ui`) instead of the SF Pro stack | `python tools/check_style.py --only MAC008 .` |
| MAC009 | error | a pure `#000` or `#fff` background inside a dark-mode rule | `python tools/check_style.py --only MAC009 .` |
| MAC010 | error | `backdrop-filter` with no translucent fill in the same rule | `python tools/check_style.py --only MAC010 .` |
| MAC011 | error | a control at 32 px or more (iOS sizing) | `python tools/check_style.py --only MAC011 .` |
| MAC012 | warning | one radius value applied uniformly across three or more component families | `python tools/check_style.py --only MAC012 .` |

The full catalogue with descriptions is `python tools/check_style.py --list-codes`.

## 5. Common failure modes of LLM-generated UI

| Symptom | Why it appears | Correction |
|---|---|---|
| Material elevation: `box-shadow: 0 2px 4px rgba(0,0,0,0.2)` | the training corpus is web and Android UI | MAC005; use the composed `--mac-shadow-*` property, which is a 100 px blur at 40 % plus a 1 px rim |
| 8 px radii on everything | one radius is easier than a scale | MAC003/MAC012; buttons are 4/5/6/pill, wells 4/5/6/7/9, menus 8, windows 16 |
| `Inter`, `Roboto` or `system-ui` as the font | the default in most web templates | MAC008; `--mac-font-sans` starts with `"SF Pro Text"` and `-apple-system` |
| A 16 px body with a 1.5 line height | the browser default and every blog stylesheet | MAC004; body is 13 px / 16 px, `--mac-text-body-size` |
| Emoji as icons | they are always available and always colourful | MAC007; a 16 px inline SVG path tinted with `--mac-glyph-*` |
| The same 16 px gap everywhere | spacing as a constant | §2.3 M6; the steps are 4/6/8/10/12/16/20/24/32/40 and a toolbar gap is not a form gap |
| Content centred in a 720 px column | the web reading pattern | §2.5 L2; macOS windows fill their width, settings are grouped forms |
| A dark mode that is `filter: invert(1)` | one line of CSS | §2.7 D1; dark is a full token set with its own alphas |
| Purple or indigo accents | a generic template palette | MAC001; accent is `#0088FF` / `#0091FF`, and the other eleven families come from `color.system.*` |
| Glass used as decoration on cards | blur reads as "premium" | §2.9 N4; glass belongs to the sidebar, toolbar, menus, popovers and HUD |
| Full-size 44 px touch targets | iOS sizing applied to a desktop | MAC011; regular is 24 px, xlarge is 36 px |
| Greys instead of the alpha ladder | `#666` is easier to type than `rgba(0,0,0,0.5)` | §2.1 C2; the ladder is why labels stay legible on any surface |

## 6. Suppressing a finding

A finding that is genuinely correct as written gets a pragma in the file, with a reason, instead of a weakened
rule. All three forms below are verified against the script:

```css
/* check_style: allow-next-line MAC004 -- the marketing page keeps its 19px display type */
.marketing-display { font-size: 19px; }

.badge { font-size: 19px; } /* check_style: allow MAC004 */

.spacer { background: #7A5AF8; font-size: 19px; } /* check_style: allow */
```

| Form | Where it goes | Effect |
|---|---|---|
| `check_style: allow-next-line [CODES]` | its own line, above the offending declaration | suppresses the listed codes on the line below |
| `check_style: allow [CODES]` | at the end of the offending line | suppresses the listed codes on that line |
| `check_style: allow` (no codes) | at the end of the offending line | suppresses every code on that line |
| `check_style: ignore-file` | anywhere in the file | skips the file entirely |

A pragma that names a code the linter does not know, or that sits on the wrong line, is ignored in silence, so
re-run the linter after adding one and confirm the finding is gone. Use pragmas when the deviation is
deliberate and visible in review: an unexplained pragma is the same defect as no check at all.

### 6.1 `allow-next-line` is literally one line

`allow-next-line` suppresses exactly `line_of(pragma) + 1` — no more. Whether that works depends on where the
declaration actually is:

```css
/* one-line rule: the pragma above the selector IS above the declaration */
/* check_style: allow MAC001 -- measured stoplight oval */
.mac-window__light--close { background: #FF5C60; }

/* multi-line rule: the pragma above the selector reaches nothing */
/* check_style: allow MAC001 -- WRONG, suppresses the selector line only */
.mac-window__light--minimize {
  background: #FAC800;   /* still reported */
}

/* multi-line rule, fixed: put the pragma inside the block, on the line above */
.mac-window__light--minimize {
  /* check_style: allow MAC001 -- measured stoplight oval */
  background: #FAC800;
}
```

Two consequences worth knowing before you write one:

- A pragma above a selector only works if the selector and its declaration share a line. On a formatted
  multi-line rule it suppresses the selector line, where there is usually nothing to suppress.
- A single `allow-next-line` does not cover a group of declarations. Three stoplight ovals need three
  pragmas, or one trailing `allow MAC001` on each declaration line.

The failure is silent and it is easy to ship: the pragma looks present in review while the finding is still
there. Always re-run.

### 6.2 One pragma that is not a defect

A wallpaper the page owns is page furniture, not a catalog colour, so MAC001 is right to report its
gradient and the pragma is the right answer to it. `assets/recipes/vanilla.md` paints a desktop gradient on
`body` so that the window has something translucent to blur, marks it as deliberately not a token and
carries `check_style: allow-next-line MAC001` on exactly that declaration; `tools/CONTRACT.md` §2 states the
same ruling. Using that pragma on your own page is the mechanism working as intended, not a defect to
report.

What is worth flagging is a pragma whose text carries no reason. Every pragma in the package's own sheet
reads `-- measured …` and names the layer it measures, and the four recipes name the wallpaper. A pragma
with no measurement in it cannot be told apart from a suppressed mistake.

## 7. Definition of done

Copy this block into the pull request or the task comment and fill it in. A screen is done when every line
is true.

```text
[ ] python tools/check_style.py .            -> 0 errors (warnings either fixed or explained)
[ ] python tools/check_style.py --self-test  -> SELF-TEST PASSED
[ ] every colour, size, radius and shadow traces to assets/macos27.tokens.json
[ ] every length is px; no rem, no em for spacing
[ ] controls: height in 16/20/24/28/36, hit target >= 24, padding-x from the token rung
[ ] fonts: --mac-font-sans, sizes from the scale, weights from the five
[ ] glass: composed -bg plus -shadow, blur from --mac-blur-<surface>, never alone
[ ] shadows: multi-layer where the surface is a window/panel/popover/menu/glass
[ ] focus: the two-layer ring on every focusable control
[ ] light and dark both authored; #000 only where the token is #000
[ ] accent appears once per window; destructive uses --mac-destructive
[ ] sidebar is its own surface with its own inactive state
[ ] icons are inline SVG at 16px with currentColor, no emoji
[ ] keyboard pass done; focused control visible at every step
[ ] checked at 1024x640 and at 50% browser zoom
[ ] no banned house-style wording in comments or docs (tools/CONTRACT.md section 5)
```

## 8. Deliberate exemptions

These are cases the linter does not flag, each because flagging it would be wrong about the kit. They are
listed so you do not mistake silence for approval.

| Exemption | Reason |
|---|---|
| `border-radius: 0` | square corners are a structural choice — the middle of a segmented control, a joined button group, a full-bleed row — not a radius value |
| a pill radius on a switch track or knob | a switch is a pill by construction; `metric.toggle` gives the knob its own geometry |
| `border-radius` with differing corners (`6px 0 0 6px`) | a partial corner set is a composition, not a family radius |
| `height: 1px` / `2px` on a control-like selector | the visually-hidden shim over a native input, not a control |
| `::before`, `::after`, `::marker`, a knob, a thumb, a caret, a spinner | inner parts have their own metrics (`metric.toggle.switchKnob*`, `metric.progress.*`) and never `metric.controlHeight` |
| `input[type=range]`, `input[type=color]`, `progress`, `meter` | tracks and indicators have no control-height token |
| a multi-line `textarea` | the kit measures single-line fields; a text area's height is a layout decision |
| `html { font-size: 16px }` | the rem base, not a text style; `1rem` used as a size is still checked and 16 px is still flagged |
| a single-layer `box-shadow` of `0 1px 0 rgba(...)` | a separator hairline, which the kit does use |
| `outline: none` | removing the ring is allowed; replacing it with a second ring recipe is not |
| `#000000` as a window or body background in dark mode | `surface.window.dark["With Sidebar"]` is `#000000`; the check targets surfaces, not window roots |
| `-apple-system`, `BlinkMacSystemFont`, `"Helvetica Neue"`, `"Segoe UI"`, `system-ui` in a stack | they are in the token stack itself; MAC008 fires only when a generic family stands alone or a banned family leads |
| `rgba(0,0,0,0)` and `#00000000` | fully transparent, and equal to the token black |
| a `backdrop-filter` in a rule whose sibling rule carries the fill | the fill is often on the base class and the blur on the state class |
| `color: var(--mac-*)` | a custom property resolves to a token; the linter cannot see through it and does not guess |

## 9. Traps when you verify by measurement

Two independent acceptance runs built a page from this package and then reported defects that did not
exist. Both came from the same habit: reading one property, or one number, and inferring the rest. Each
trap below costs one extra read to avoid.

### 9.1 A fill can be a gradient stack, not a colour

Every composed fill in this kit is a *stack* of layers. When such a value is applied, the stack lands in
`background-image` and `background-color` stays transparent, so a computed-style read of `backgroundColor`
alone reports "no fill" for a control that is painted:

| Measured | `backgroundColor` | What is painted instead |
|---|---|---|
| `.mac-switch:has(input:checked)` in dark | `rgba(0, 0, 0, 0)` | `background-image`: `linear-gradient(rgba(255, 255, 255, 0.05), rgba(255, 255, 255, 0.05)), linear-gradient(#0091FF, #0091FF)` |
| `.mac-checkbox input:checked + .mac-checkbox__box` in dark | `rgba(0, 0, 0, 0)` | the same `--mac-control-on-idle` stack: a white 5 % overlay over `#0091FF` |
| `.mac-alert` | `rgba(0, 0, 0, 0)` | `--mac-glass-regular-large-bg`, a three-layer dark glass stack |
| `.mac-popover__arrow` | `rgba(0, 0, 0, 0)` | `--mac-glass-regular-medium-bg`, the same stack the popover body paints |

The rule that catches all four: read `background-image` **and** `background-color` **and** `box-shadow`
before calling a fill missing. One paint is split across three channels.

```js
const s = getComputedStyle(el);
({ colour: s.backgroundColor, image: s.backgroundImage, shadow: s.boxShadow })
```

The CSS source hides the same thing, which is why review does not catch it either: the sheet writes no
`background-image:` declaration at all — it applies the shorthand,
`.mac-switch:has(input:checked), .mac-switch--on { background: var(--mac-control-on-idle) }`, and keeps the
layer list inside the custom property. The layers are documented where you can check them:
`references/04-metrics.md` §2 records the dark checked box as the accent *plus*
`rgba(255, 255, 255, 0.05)` rather than as one value, and `tools/NAMING.md` §8 defines a `-bg` property as
the whole layer list, top-most first, with `-bg-<n>` naming one stop.

### 9.2 Two failures the linter cannot report

`tools/check_style.py` checks the values that are written. A rule that is absent, and a value that is
invalid, leave it nothing to check.

| Failure | Why the lint stays clean | Measured case |
|---|---|---|
| a rule that is **missing** | the check asks whether a written value is legal, never whether a needed value is present | a progress bar shipped with no `min-width`, no track hairline and no floor for its empty state; at 0% it collapsed to nothing, and every value it did write was a token |
| an **invalid value inside a custom property** | a custom property is substituted as text, so nothing validates its consumers; the consuming declaration is dropped at computed-value time and the property falls back to its initial value | `--mac-radius-button-large: pill` published a bare identifier where a `<border-radius>` belongs, so `border-radius: var(--mac-radius-button-large)` computed to `0` and the pill-shaped `.mac-alert__button` (28 px) rendered square, with a clean lint |

The three missing progress rules are in the sheet now — `min-width: var(--mac-progress-floor-regular)`
(10 px) and `--mac-progress-floor-small` (8 px) on the bar, `width: 100%` on `.mac-progress`, and an inset
`0 0 0 0.5px` hairline on the track — which is the shape of the fix to expect: the lint cannot ask for a
rule, so the verifier has to enumerate what the component needs. For a bar that is a track, a filled width,
a floor and an indeterminate state; for a control, hover, clicked, disabled and focus.

An invalid value is refused at build time now: `BARE_SAFE` and `check_bare_value(name, value)` in
`tools/build_css.py`, called from `Declarations.add`, stop a property whose whole value is a lone
identifier. Only `transparent`, `inherit`, `initial`, `unset`, `revert`, `revert-layer` and `none` pass. The
second net below also works on a sheet you did not generate:

```bash
# every custom property whose whole value is one word: expect the BARE_SAFE members only
grep -nE '^\s*--mac-[a-z0-9-]+:\s*[a-zA-Z-]+\s*;' assets/macos27.css
```

### 9.3 Attribute the symptom to the rule that won

A measured number is evidence only once you know which declaration produced it.

| Reported | What the sheet says | What actually produced the number |
|---|---|---|
| `.mac-sidebar-item` is not 240 px wide | `.mac-sidebar-item { width: 240px; height: 32px; }` | the page, not the row: it was measured on a bare page at 1076 px, outside a sidebar |
| the sheet's rule is `h2.mac-popover__title` at specificity (0,1,1) | the sheet qualifies no `mac-*` class with an element type; the rule is the bare `.mac-popover__title` at (0,1,0) | an `<h2>` taking the user agent's `1.5em` inside a 13 px component: 13 × 1.5 = 19.5 px |

The second symptom is neutralised by the reset region
`h1, h2, h3, h4, h5, h6 { margin: 0; font-size: inherit; font-weight: inherit; line-height: inherit }`, and
the first is the general warning: a measurement taken outside the component's own context does not describe
the component.

Name the winning rule — the selector that matched, the declaration you read, the specificity you computed —
before writing the finding. Until then, a disagreement between a number and a document is a symptom, not a
defect in the document.

## Related

- [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json) — the allow-list the linter loads at run time.
- [`../assets/macos27.css`](../assets/macos27.css) — the reference implementation every check above is written against.
- [`../tools/check_style.py`](../tools/check_style.py) — the checker itself; `--list-codes` prints the catalogue.
- [`./02-color.md`](./02-color.md) — the colour tokens and the two appearance sets.
- [`./03-typography.md`](./03-typography.md) — the eleven text styles behind §2.2.
- [`./04-metrics.md`](./04-metrics.md) — the size, radius and spacing tables behind §2.3.
- [`./05-components.md`](./05-components.md) — the control variants behind §2.4.
- [`./08-native-mapping.md`](./08-native-mapping.md) — the same values expressed in SwiftUI and AppKit.
- [`../SKILL.md`](../SKILL.md) — where this document sits in the build order.
