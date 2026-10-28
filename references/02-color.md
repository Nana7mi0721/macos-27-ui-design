# 02 — Colour: tokens, ladders, materials and Liquid Glass

**What this covers.** Every colour value in the macOS 27 kit: the twelve system colours and their vibrant variants, the six-stop label alpha ladder and why it is alpha rather than hex, the two different things the source calls "Fills", the separator and background tokens, the five materials with paste-ready CSS recipes, the measured backdrop blur radius for every translucent surface, the Liquid Glass fill and shadow stacks for the Dock, menus, notifications and the three Regular glass sizes, the onContentArea / onGlass control matrices, and the accent usage rules.

**Read it when** you need an exact colour, when you are deciding which ladder a value belongs to, or when you are building a translucent surface. Read [01-foundations.md](./01-foundations.md) first for the layer model that tells you which of these token families applies.

All values are copied from [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json). Paths in this document are written relative to the package root. Where the source contains a value that looks wrong, [§10](#10-source-quirks-copied-verbatim) lists it verbatim rather than correcting it.

## Contents

1. [The two-tier variable model](#1-the-two-tier-variable-model)
2. [The twelve system colours](#2-the-twelve-system-colours)
3. [The label ladder](#3-the-label-ladder)
4. [The surface fill ladder](#4-the-surface-fill-ladder)
5. [Separators and backgrounds](#5-separators-and-backgrounds)
6. [Materials](#6-materials)
7. [Liquid Glass](#7-liquid-glass)
8. [Control appearance: onContentArea vs onGlass](#8-control-appearance-oncontentarea-vs-onglass)
   - [8.3 How the set is selected: the surface container, not the control](#83-how-the-set-is-selected-the-surface-container-not-the-control)
9. [Accent rules](#9-accent-rules)
10. [Source quirks, copied verbatim](#10-source-quirks-copied-verbatim)
11. [Related](#related)

## 1. The two-tier variable model

**Tier 1** is semantic and theme-resolved: one property name, two values, the dark one written inside the dark block. `--mac-label-secondary` is `rgba(0, 0, 0, 0.50)` in Light and `rgba(255, 255, 255, 0.55)` in Dark. Tier 1 never carries `-light` or `-dark` in its name. Nearly all authored CSS uses Tier 1.

**Tier 2** carries the theme in the name and holds a raw source value: `--mac-system-blue-dark`, `--mac-material-light-regular`, `--mac-glass-dark-menus-shadow-3`, `--mac-shadow-window-active-light`. Use Tier 2 when one rule must place two different themes side by side — over-glass accent fills, glass stacks, per-theme glows.

`blur` follows the same split. `--mac-blur-window` is Tier 1 because its measured radius differs per mode (100px / 80px); `--mac-blur-menu` is Tier 1 as well, and its value happens to be 20px in both modes. Every `blur.*` value is a measurement except the five material weights, which are approximations — see [§6](#6-materials).

The examples below use `.mac-dark` on the root element as the dark-mode hook. Substitute whatever the page actually uses (a media query, a class, a data attribute); the point is that the dark block **restates values** rather than computing them.

```css
:root {
  --mac-window-bg: #FFFFFF;
  --mac-label-primary: rgba(0, 0, 0, 0.85);
}
.mac-dark {
  --mac-window-bg: #1E1E1E;
  --mac-label-primary: #FFFFFF;
}
```

The full registry of names, including the tables the other reference documents use, is [`../tools/NAMING.md`](../tools/NAMING.md).

## 2. The twelve system colours

`color.accent` is `blue`, and blue is the eighth family. Each family has four values under `color.system.<family>`: `light`, `dark`, `lightVibrant` and `darkVibrant`. The source palette table (`temp/macos27kit/materials/system_colors.md` — the analysis workspace, outside this package and not shipped; cited as provenance) labels the last two by their blend mode — Light Vibrant is the one to use "plus darker" and Dark Vibrant the one to use "plus lighter" — because that is how they are composited over a translucent backdrop.

| # | Family | `--mac-*` | Light | Dark | Light vibrant | Dark vibrant |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Red | `--mac-red`, `--mac-destructive` | `#FF383C` | `#FF4245` | `#F52F32` | `#FF4747` |
| 2 | Orange | `--mac-orange` | `#FF8D28` | `#FF9230` | `#F58625` | `#FF9E33` |
| 3 | Yellow | `--mac-yellow` | `#FFCC00` | `#FFD600` | `#F5C200` | `#FFE014` |
| 4 | Green | `--mac-green` | `#34C759` | `#30D158` | `#26BF4D` | `#3BDB63` |
| 5 | Mint | `--mac-mint` | `#00C8B3` | `#00DAC3` | `#00BDA9` | `#2DE0CD` |
| 6 | Teal | `--mac-teal` | `#00C3D0` | `#00D2E0` | `#00B3BF` | `#2DD7E0` |
| 7 | Cyan | `--mac-cyan` | `#00C0E8` | `#3CD3FE` | `#00ABCF` | `#47D8FC` |
| 8 | Blue | `--mac-blue`, `--mac-accent` | `#0088FF` | `#0091FF` | `#0078F0` | `#0A99FF` |
| 9 | Indigo | `--mac-indigo` | `#6155F5` | `#6D7CFF` | `#5C50E6` | `#7163FF` |
| 10 | Purple | `--mac-purple` | `#CB30E0` | `#DB34F2` | `#B72BC9` | `#E647FC` |
| 11 | Pink | `--mac-pink` | `#FF2D55` | `#FF375F` | `#F5234B` | `#FF4169` |
| 12 | Brown | `--mac-brown` | `#AC7F5E` | `#B78A66` | `#9E7354` | `#C29672` |

Two names resolve to the same value and are kept separate on purpose: `--mac-blue` and `--mac-accent` are both `#0088FF` / `#0091FF`, and `--mac-red` and `--mac-destructive` are both `#FF383C` / `#FF4245`. Use `--mac-accent` when you mean "the window's accent" and `--mac-blue` when you mean "the blue family" — the kit's accent is configurable, so a rule that says `--mac-accent` keeps working if the accent changes.

Tier 2 spelling for the same values: `--mac-system-<family>-<theme>` maps to `color.system.<family>.<theme>`, so `--mac-system-blue-dark` is `#0091FF`. Vibrant values are consumed through the Tier 1 names (`--mac-accent-vibrant`, `--mac-red-vibrant`, …): `--mac-accent-vibrant` is `#0078F0` in Light and `#0A99FF` in Dark.

## 3. The label ladder

Labels are expressed as an alpha on pure black or pure white, in six stops.

| Stop | `--mac-*` | Light | Dark | Token path |
| --- | --- | --- | --- | --- |
| Primary | `--mac-label-primary` | `rgba(0, 0, 0, 0.85)` | `#FFFFFF` | `color.label.light.primary` / `component.selectionLabel.*.default-Primary` |
| Secondary | `--mac-label-secondary` | `rgba(0, 0, 0, 0.50)` | `rgba(255, 255, 255, 0.55)` | `color.label.light.secondary`, `color.label.dark.secondary` |
| Tertiary | `--mac-label-tertiary` | `rgba(0, 0, 0, 0.25)` | `rgba(255, 255, 255, 0.25)` | `color.label.<theme>.tertiary` |
| Quaternary | `--mac-label-quaternary` | `rgba(0, 0, 0, 0.10)` | `rgba(255, 255, 255, 0.10)` | `color.label.<theme>.quaternary` |
| Quinary | `--mac-label-quinary` | `rgba(0, 0, 0, 0.05)` | `rgba(255, 255, 255, 0.05)` | `color.label.<theme>.quinary` |
| Seximal | `--mac-label-seximal` | `rgba(0, 0, 0, 0.03)` | `rgba(255, 255, 255, 0.03)` | `color.label.<theme>.seximal` |

**Why alpha rather than six grey hex values.** A label in this system is routinely drawn on a surface whose own colour is not known at authoring time — a glass panel composites over whatever is behind it. An alpha label composites with that backdrop, so it stays legible and stays in the same relationship to the surface. Six fixed greys would be correct on the content area and wrong on every translucent surface. It also means the same six stops work in both modes with only the base colour changing.

Two naming traps in this ladder:

- The values are stored under `color.label.<theme>.<stop>`, but `component.selectionLabel.<theme>.default-<Stop>` carries the same ladder. The Dark half of `selectionLabel` repeats the Light values verbatim, so it is not usable as a dark ladder — read [§10](#10-source-quirks-copied-verbatim).
- Primary Light is `rgba(0, 0, 0, 0.85)`, not opaque black. The ladder's own top stop is translucent, which is why a heading over a light glass panel still shows the panel through it.

### 3.1 The two meanings of "Fills"

The source uses the word *Fills* for two unrelated things. Keeping them apart is the single most important distinction in this file.

| Term | Meaning | Where it lives | How you consume it |
| --- | --- | --- | --- |
| Surface fill ramp | The fill of a *surface or control* — a translucent black or white laid over whatever is behind it | `color.fill.*` → `--mac-fill-primary` … `--mac-fill-quinary` | `background` of a control, a row, a well |
| Label fill | The fill of *text or a glyph* drawn on a surface — the label ladder | `component.selectionLabel.*` and `appearance.*.*.Fills` → `--mac-label-*`, `--mac-label-on-accent-*` | `color` of text, `fill` of an icon |

`--mac-fill-primary` at 10% black is a surface; `--mac-label-primary` at 85% black is text. They are different ramps, with different stops and different step sizes. Never use one to colour the other.

### 3.2 Labels on a selected (accent-filled) surface

`component.selectionLabel.<theme>.selected-*` is the ladder for a label sitting on an accent fill. It is white-based in both modes and is the only part of `selectionLabel` that is trustworthy in Dark.

| Stop | `--mac-*` | Light | Dark | Token path |
| --- | --- | --- | --- | --- |
| Primary | `--mac-label-on-accent` | `#FFFFFF` | `#FFFFFF` | `component.selectionLabel.<theme>.selected-Primary` |
| Secondary | `--mac-label-on-accent-secondary` | `rgba(255, 255, 255, 0.55)` | `rgba(255, 255, 255, 0.55)` | `…selected-Secondary` |
| Tertiary | `--mac-label-on-accent-tertiary` | `rgba(255, 255, 255, 0.25)` | `rgba(255, 255, 255, 0.25)` | `…selected-Tertiary` |
| Quaternary | `--mac-label-on-accent-quaternary` | `rgba(255, 255, 255, 0.10)` | `rgba(255, 255, 255, 0.10)` | `…selected-Quaternary` |
| Quinary | `--mac-label-on-accent-quinary` | `rgba(255, 255, 255, 0.05)` | `rgba(255, 255, 255, 0.05)` | `…selected-Quinary` |
| Seximal | `--mac-label-on-accent-seximal` | `rgba(255, 255, 255, 0.025)` | `rgba(255, 255, 255, 0.025)` | `…selected-Seximal` |

Note that `selected-Seximal` is `0.025`, while the ordinary ladder's seximal is `0.03`. That difference is in the source.

```css
.sidebar-row--selected {
  background: var(--mac-accent);
  color: var(--mac-label-on-accent);            /* #FFFFFF */
}
.sidebar-row--selected .row-subtitle {
  color: var(--mac-label-on-accent-secondary);  /* rgba(255,255,255,0.55) */
}
```

## 4. The surface fill ladder

| Stop | `--mac-*` | Light | Dark | Token path |
| --- | --- | --- | --- | --- |
| Primary | `--mac-fill-primary` | `rgba(0, 0, 0, 0.10)` | `rgba(255, 255, 255, 0.10)` | `color.fill.<theme>.primary` |
| Secondary | `--mac-fill-secondary` | `rgba(0, 0, 0, 0.08)` | `rgba(255, 255, 255, 0.08)` | `color.fill.<theme>.secondary` |
| Tertiary | `--mac-fill-tertiary` | `rgba(0, 0, 0, 0.05)` | `rgba(255, 255, 255, 0.05)` | `color.fill.<theme>.tertiary` |
| Quaternary | `--mac-fill-quaternary` | `rgba(0, 0, 0, 0.03)` | `rgba(255, 255, 255, 0.03)` | `color.fill.<theme>.quatenary` |
| Quinary | `--mac-fill-quinary` | `rgba(0, 0, 0, 0.02)` | `rgba(255, 255, 255, 0.02)` | `color.fill.<theme>.quinary` |

The fourth stop's key in the token file is spelled `quatenary`, while the property name is `--mac-fill-quaternary`. The misspelling is in the source and the property name is intentionally spelled correctly; when you read the token file by path, use `color.fill.<theme>.quatenary`.

The vibrant counterpart (`color.fillVibrant.*`) is a separate five-stop ramp, consumed through `--mac-fill-vibrant-<stop>`:

| `--mac-*` | Light | Dark |
| --- | --- | --- |
| `--mac-fill-vibrant-primary` | `rgba(0, 0, 0, 0.15)` | `rgba(255, 255, 255, 0.14)` |
| `--mac-fill-vibrant-secondary` | `rgba(0, 0, 0, 0.07)` | `rgba(255, 255, 255, 0.08)` |
| `--mac-fill-vibrant-tertiary` | `rgba(0, 0, 0, 0.05)` | `rgba(255, 255, 255, 0.05)` |
| `--mac-fill-vibrant-quaternary` | `rgba(0, 0, 0, 0.03)` | `rgba(255, 255, 255, 0.04)` |
| `--mac-fill-vibrant-quinary` | `rgba(0, 0, 0, 0.02)` | `rgba(255, 255, 255, 0.03)` |

`color.labelVibrant.*` is likewise a separate ladder, consumed through `--mac-label-vibrant-<stop>`. It is stored as hex in Light and as alpha in Dark, and **its Dark half has only five stops — there is no `seximal`**:

| `--mac-*` | Light | Dark |
| --- | --- | --- |
| `--mac-label-vibrant-primary` | `#363636` | `rgba(255, 255, 255, 0.96)` |
| `--mac-label-vibrant-secondary` | `#737373` | `#8A8A8A` |
| `--mac-label-vibrant-tertiary` | `#B3B3B3` | `#4D4D4D` |
| `--mac-label-vibrant-quaternary` | `#D9D9D9` | `#262626` |
| `--mac-label-vibrant-quinary` | `#E6E6E6` | `#121212` |

## 5. Separators and backgrounds

| Purpose | `--mac-*` | Light | Dark | Token path |
| --- | --- | --- | --- | --- |
| Separator | `--mac-separator` | `rgba(60, 60, 67, 0.29)` | `rgba(255, 255, 255, 0.29)` | `color.separator.light`, `.dark` |
| Window body | `--mac-window-bg` | `#FFFFFF` | `#1E1E1E` | `color.background.window.<theme>` |
| Sidebar, active | `--mac-sidebar-bg` | `rgba(250, 250, 250, 0.80)` | `rgba(12, 12, 12, 0.85)` | `color.background.sidebar.<theme>.active` |
| Sidebar, inactive | `--mac-sidebar-bg-inactive` | `#F4F4F4` | `rgba(46, 46, 46, 0.85)` | `color.background.sidebar.<theme>.inactive` |
| Panel | `--mac-panel-bg` | `#FFFFFF` | `#1E1E1E` | `surface.panel.<theme>.fills[0]` |

The separator's Light value is not a neutral grey: `60, 60, 67` carries a slight blue cast. Draw separators at 1px with this token; the geometry around them is owned by [04-metrics.md](./04-metrics.md).

Sidebar transparency is the sidebar's own vibrancy, not a material. Three of its four states are translucent and Light Inactive is opaque `#F4F4F4`. Its backdrop blur **is** recorded: `blur.sidebar` is 100px Light / 80px Dark and `blur.sidebarInactive` is 100px Light / 70px Dark, consumed as `--mac-blur-sidebar` and `--mac-blur-sidebar-inactive` — see [§6](#6-materials).

`color.gray.*` is a three-value helper that is **not** promoted to a custom property: Light `black #000000`, `grey #8E8E93`, `white #FFFFFF`; Dark `black #000000`, `grey #98989D`, `white #FFFFFF`. If you need a grey, prefer the label ladder; the grays exist mostly to describe the canvas behind a window.

## 6. Materials

A material is one tinted alpha fill over a backdrop blur. There are five weights, and each has its own base hex and alpha — the hex is not constant across the ramp.

| Weight | `--mac-*` (Tier 1) | Raw pair (Tier 2) | Light | Dark |
| --- | --- | --- | --- | --- |
| Ultra Thin | `--mac-material-ultra-thin` | `--mac-material-light-ultra-thin` / `--mac-material-dark-ultra-thin` | `#ECECEC` @ `0.38` | `#292929` @ `0.40` |
| Thin | `--mac-material-thin` | `--mac-material-light-thin` / `--mac-material-dark-thin` | `#ECECEC` @ `0.50` | `#292929` @ `0.49` |
| Regular | `--mac-material-regular` | `--mac-material-light-regular` / `--mac-material-dark-regular` | `#ECECEC` @ `0.63` | `#2C2C2C` @ `0.61` |
| Thick | `--mac-material-thick` | `--mac-material-light-thick` / `--mac-material-dark-thick` | `#ECECEC` @ `0.76` | `#2C2C2C` @ `0.71` |
| Ultra Thick | `--mac-material-ultra-thick` | `--mac-material-light-ultra-thick` / `--mac-material-dark-ultra-thick` | `#ECECEC` @ `0.88` | `#2C2C2C` @ `0.82` |

Token path: `material.<theme>.<weight>.fills[0].color`. In Light all five weights share `#ECECEC`; in Dark, Ultra Thin and Thin use `#292929` while Regular, Thick and Ultra Thick use `#2C2C2C`.

Use the Tier 1 name. It resolves to the right fill in whichever mode is active, so a component carries no theme branch of its own; the Tier 2 pair is the raw breakdown behind it.

### 6.1 Backdrop blur, measured

Every translucent surface in the kit is blurred behind. The radius is a recorded measurement for all of them except the five material weights, and it lives in the `blur` group:

| Property | Light | Dark | Measured on |
| --- | --- | --- | --- |
| `--mac-blur-window` | 100px | 80px | `Windows/*/BG` |
| `--mac-blur-window-inactive` | 100px | 70px | the same layer on `Windows/*/…/Inactive` |
| `--mac-blur-sidebar` | 100px | 80px | `Windows/*/Window BG (with Sidebar)/*/Left Pane` |
| `--mac-blur-sidebar-inactive` | 100px | 70px | the same layer on `…/Inactive` |
| `--mac-blur-toolbar` | 6px | 6px | `Windows/*/…/Navigation` and all 154 `Titlebars and Toolbars/{Light,Dark}/{Medium,XL}/**` symbols |
| `--mac-blur-menu` | 20px | 20px | `Menus/*/Examples/*/Menu` and `/Submenu` |
| `--mac-blur-menu-bar-item` | 30px | 30px | `Menu Bar and Dock/Item/*/Selected/Selection` |
| `--mac-blur-popover` | 30px | 30px | `Popovers/*/*/Popover` |
| `--mac-blur-notification` | 15px | 10px | `Notifications/*/Stacked/BG` |
| `--mac-blur-scroll-edge` | 6px | 6px | `Kit/Scroll Edge Effect/* - Hard` |
| `--mac-blur-scroll-edge-soft` | 100px | 100px | `Kit/Scroll Edge Effect/Top - Soft (no text)` |

Blur explains why a surface reads as glass at all: the window at 100px, the sidebar at 100px and the soft scroll edge at 100px are the deep end of the scale, a menu at 20px is a light frost, and a toolbar at 6px is barely separated from the content scrolling under it.

Two further surfaces record a blur that has **no token yet**, so both are quoted as raw measurements: `Alerts/*/Background` is 30px, and `Tooltips/{Light,Dark}` is 45px. Do not add a `--mac-blur-*` name of your own for them; report the gap instead.

### 6.2 The material weights are the one approximation

The Materials group records a fill alpha and nothing else, so a blur radius for the five weights cannot be copied from anywhere. `blur.material.*` is a monotonic approximation built over those measured alphas — a thicker material blurs more — and it is labelled as an approximation at every point of use, exactly as `--mac-motion-*` is:

| Weight | Tier 1 fill | Approximation |
| --- | --- | --- |
| Ultra Thin | `--mac-material-ultra-thin` | `blur(var(--mac-blur-material-ultra-thin))` = `blur(20px)` |
| Thin | `--mac-material-thin` | `blur(var(--mac-blur-material-thin))` = `blur(30px)` |
| Regular | `--mac-material-regular` | `blur(var(--mac-blur-material-regular))` = `blur(40px)` |
| Thick | `--mac-material-thick` | `blur(var(--mac-blur-material-thick))` = `blur(50px)` |
| Ultra Thick | `--mac-material-ultra-thick` | `blur(var(--mac-blur-material-ultra-thick))` = `blur(60px)` |

The saturation multiplier is a separate gap: the Sketch layers carry one, the canonical token file does not. The measured values are 200% for a Light toolbar and 100% for a Dark one, 180% for a Light tooltip and 200% for a Dark one. Until they are tokenised, treat them the same way as the material radii — write them as literals with a comment, and do not treat them as measured for the material weights, which have no saturation record at all.

```css
/* Toolbar. Every value is a measurement except the material fill's blur. */
.toolbar {
  background: var(--mac-material-regular);                    /* Light #ECECEC at 0.63 alpha */
  -webkit-backdrop-filter: blur(var(--mac-blur-toolbar)) saturate(200%);  /* 6px, Light */
  backdrop-filter: blur(var(--mac-blur-toolbar)) saturate(200%);
}

/* Dark mode: restated, not inverted. The fill and the saturation both change. */
.mac-dark .toolbar {
  background: var(--mac-material-regular);                    /* Dark #2C2C2C at 0.61 alpha */
  -webkit-backdrop-filter: blur(var(--mac-blur-toolbar)) saturate(100%);  /* 6px, Dark */
  backdrop-filter: blur(var(--mac-blur-toolbar)) saturate(100%);
}

/* A material weight on its own, away from the toolbar. The blur here is the
   approximation described above, not a measurement. */
.panel-material {
  background: var(--mac-material-thick);
  -webkit-backdrop-filter: blur(var(--mac-blur-material-thick));  /* approximation */
  backdrop-filter: blur(var(--mac-blur-material-thick));
}
```

If the backdrop must never show through, do not use a material: use `--mac-window-bg` or `--mac-panel-bg`. A material's alpha is part of its definition.

## 7. Liquid Glass

### 7.1 Which surface to use

| Surface | `--mac-*` (Tier 1, composed) | Fills | Shadows | Backdrop blur | Use for |
| --- | --- | --- | --- | --- | --- |
| Dock | `--mac-glass-dock-bg` / `--mac-glass-dock-shadow` | 3 | 7 | 1px recorded, use 30px — see §7.3 | The Dock shelf |
| Menus | `--mac-glass-menus-bg` / `--mac-glass-menus-shadow` | 1 | 7 | `--mac-blur-menu`, 20px | Menus, pop-up menus, context menus |
| Notification | `--mac-glass-notification-bg` / `--mac-glass-notification-shadow` | 2 | 7 | `--mac-blur-notification`, 15px / 10px | Notification banners |
| Regular - Small | `--mac-glass-regular-small-bg` / `--mac-glass-regular-small-shadow` | 4 | 13 | `--mac-blur-popover`, 30px | Small floating panels, toolbars, popovers |
| Regular - Small - Inactive | `--mac-glass-regular-small-inactive-bg` / `-shadow` | 1 | 3 | `--mac-blur-popover`, 30px | The same surface when its window is not focused |
| Regular - Small - Tinted | `--mac-glass-regular-small-tinted-bg` / `-shadow` | 2 | 12 | `--mac-blur-popover`, 30px | The same surface tinted with a system colour |
| Regular - Medium | `--mac-glass-regular-medium-bg` / `--mac-glass-regular-medium-shadow` | 2 | 9 | `--mac-blur-popover`, 30px | Medium panels |
| Regular - Large | `--mac-glass-regular-large-bg` / `--mac-glass-regular-large-shadow` | 2 | 9 | `--mac-blur-popover`, 30px | Large panels |

The four Regular sizes record no blur radius of their own — no symbol in the kit carries one for them. `blur.popover` at 30px is the nearest measured value for a floating panel, and it is what the recipes below use; it is a substitution, not a measurement of those four tokens. The Dock records its own value and is handled in §7.3.

The Tier 2 raw names behind these are `--mac-glass-<theme>-<surface>-fill-<n>` and `--mac-glass-<theme>-<surface>-shadow-<n>`, with `<n>` 1-based in token order and `<surface>` lower-cased with spaces as hyphens — `Liquid Glass.Dark.Menus.shadows[2]` is `--mac-glass-dark-menus-shadow-3`. The composed Tier 1 names above exist because a rim of 7 to 13 layers has to be applied as one `box-shadow` list, and because the stacks differ per mode and therefore need to swap in the dark block.

### 7.2 Fill and shadow structure

Token order for fills is **bottom-first**: `fills[0]` is the base and each later entry composites above it. CSS lists background layers **top-first**, so a CSS fill list is the reverse of the token list. Both facts matter when you transcribe.

| Surface | Mode | `fills[]` in token order (bottom → top) | Composite over the window body |
| --- | --- | --- | --- |
| Dock | Light | `rgba(77,77,77,0.3)`, `rgba(26,26,26,0.1)`, `rgba(255,255,255,0.08)` | `#BEBEBE` |
| Dock | Dark | `rgba(69,69,69,0.5)`, `rgba(26,26,26,0.1)`, `rgba(255,255,255,0.08)` | `#404040` |
| Menus | Light | `rgba(230,230,230,0.55)` | `#F1F1F1` |
| Menus | Dark | `rgba(90,90,90,0.5)` | `#3C3C3C` |
| Notification | Light | `rgba(191,191,191,0.25)`, `#1A1A1A` | `#1A1A1A` |
| Notification | Dark | `rgba(102,102,102,0.1)` | `#252525` |
| Regular - Small | Light | `rgba(0,0,0,0.25)`, `rgba(255,255,255,0.25)`, `rgba(68,68,68,0.6)`, `rgba(248,248,248,0.2)` | `#959595` |
| Regular - Small | Dark | `#000000`, `rgba(153,153,153,0.17)` | `#1A1A1A` |
| Regular - Small - Inactive | Light | `rgba(0,0,0,0.02)` | `#FAFAFA` |
| Regular - Small - Inactive | Dark | `rgba(255,255,255,0.05)` | `#292929` |
| Regular - Small - Tinted | Light | `rgba(255,255,255,0.96)`, `#FF383C` | `#FF383C` |
| Regular - Small - Tint New | Dark | `rgba(255,255,255,0.96)`, `#FF383C` | `#FF383C` |
| Regular - Medium | Light | `rgba(255,255,255,0.7)`, `rgba(191,191,191,0.1)` | `#F9F9F9` |
| Regular - Medium | Dark | `rgba(26,26,26,0.5)`, `rgba(26,26,26,0.9)`, `#1A1A1A` | `#1A1A1A` |
| Regular - Large | Light | `rgba(255,255,255,0.7)`, `rgba(191,191,191,0.1)` | `#F9F9F9` |
| Regular - Large | Dark | `rgba(26,26,26,0.5)`, `rgba(26,26,26,0.5)`, `#1A1A1A` | `#1A1A1A` |

The composite column is the stack flattened over the window body (`#FFFFFF` in Light, `#1E1E1E` in Dark). Where the composite equals an opaque stop in the stack, the stops beneath it cannot affect the result: the Light Notification, the Dark `Regular - Medium` and the Dark `Regular - Large` each contain a fully opaque `#1A1A1A`, and the Dark `Regular - Small` contains an opaque `#000000` at its base. Those panels render opaque. Do not add a `backdrop-filter` to them expecting the backdrop to show through.

### 7.3 The Dock, paste-ready

```css
:root {
  /* Liquid Glass / Light / Dock */
  --mac-glass-dock-bg:
    linear-gradient(rgba(255, 255, 255, 0.08), rgba(255, 255, 255, 0.08)),
    linear-gradient(rgba(26, 26, 26, 0.1), rgba(26, 26, 26, 0.1)),
    linear-gradient(rgba(77, 77, 77, 0.3), rgba(77, 77, 77, 0.3));
  --mac-glass-dock-shadow:
    0 0 0 0.5px rgba(0, 0, 0, 0.25),
    0 -12px 12px -12px rgba(22, 22, 22, 0.7),
    1px 16px 16px -16px #161616,
    0 -1px 0.5px -0.5px #FFFFFF,
    0 1px 0.5px -0.5px #FFFFFF,
    0 -1px 0.5px -0.5px rgba(255, 255, 255, 0.1),
    0 1px 0.5px -0.5px rgba(255, 255, 255, 0.1);
}

.mac-dark {
  /* Liquid Glass / Dark / Dock — only the base fill differs. */
  --mac-glass-dock-bg:
    linear-gradient(rgba(255, 255, 255, 0.08), rgba(255, 255, 255, 0.08)),
    linear-gradient(rgba(26, 26, 26, 0.1), rgba(26, 26, 26, 0.1)),
    linear-gradient(rgba(69, 69, 69, 0.5), rgba(69, 69, 69, 0.5));
}

.dock {
  background: var(--mac-glass-dock-bg);
  box-shadow: var(--mac-glass-dock-shadow);
  /* The Dock's own two symbols (1107 x 58, `Dock/Light Dock` and
     `Dock/Dark Dock`) record blur 1px at 100% saturation, because the kit's
     artboards seat the shelf on a wallpaper image that is already blurred.
     Over live page content 1px reads as a flat panel, so this uses the nearest
     measured value from the same page: 30px, `--mac-blur-menu-bar-item`. */
  -webkit-backdrop-filter: blur(var(--mac-blur-menu-bar-item));
  backdrop-filter: blur(var(--mac-blur-menu-bar-item));
}
```

The Dock's shadow stack is identical in both modes. Layers 4 to 7 are the rim: two 0.5px-blur white lines at `y ±1` with a `-0.5px` spread, which is what draws the bright hairline along the top and bottom of the shelf.

The Dock is the one surface in this section whose recorded blur is not usable as written, and it is worth knowing why rather than treating 1px as a typo. Two variants exist: the recorded 1px, which reproduces the kit's artboards exactly, and 30px, which is what makes the shelf read as glass over content you cannot pre-blur.

### 7.4 Regular - Small, paste-ready

This is the surface the kit uses for its own floating toolbars, and it carries the largest rim in the set — 13 layers in Light, 12 in Dark.

```css
:root {
  /* Liquid Glass / Light / Regular - Small */
  --mac-glass-regular-small-bg:
    linear-gradient(rgba(248, 248, 248, 0.2), rgba(248, 248, 248, 0.2)),
    linear-gradient(rgba(68, 68, 68, 0.6), rgba(68, 68, 68, 0.6)),
    linear-gradient(rgba(255, 255, 255, 0.25), rgba(255, 255, 255, 0.25)),
    linear-gradient(rgba(0, 0, 0, 0.25), rgba(0, 0, 0, 0.25));
  --mac-glass-regular-small-shadow:
    20px 0 20px -30px #D9D9D9,
    -20px 0 20px -30px #D9D9D9,
    0 -4px 0.5px -4px #666666,
    0 4px 0.5px -4px #666666,
    0 -1px 0 0 #171717,
    0 1px 0 0 #171717,
    0 40px 30px -40px #E6E6E6,
    0 -40px 10px -40px #282828,
    0 40px 10px -40px #282828,
    0 8px 15px 0 rgba(0, 0, 0, 0.02),
    0 0 0 0.5px #DBDBDB,
    -1.25px 0 0 -0.75px #DBDBDB,
    1.25px 0 0 -0.75px #DBDBDB;
}

.mac-dark {
  /* Liquid Glass / Dark / Regular - Small */
  --mac-glass-regular-small-bg:
    linear-gradient(rgba(153, 153, 153, 0.17), rgba(153, 153, 153, 0.17)),
    linear-gradient(#000000, #000000);
  --mac-glass-regular-small-shadow:
    20px 0 20px -30px #B2B2B2,
    -20px 0 20px -30px #B2B2B2,
    0 -4px 0.5px -4px #666666,
    0 4px 0.5px -4px #666666,
    0 -1px 0 0 #171717,
    0 1px 0 0 #171717,
    0 8px 15px 0 rgba(0, 0, 0, 0.04),
    0 0 0 0.5px #A6A6A6,
    -1.25px 0 0 -0.75px #A6A6A6,
    1.25px 0 0 -0.75px #A6A6A6,
    0 -40px 10px -40px #1A1A1A,
    0 40px 10px -40px #1A1A1A;
}

.glass-panel {
  background: var(--mac-glass-regular-small-bg);
  box-shadow: var(--mac-glass-regular-small-shadow);
  border-radius: var(--mac-radius-popover);   /* 20px; see 04-metrics.md */
  /* No blur radius is recorded for the Regular sizes. 30px is the nearest
     measured value for a floating panel, `--mac-blur-popover` - §6.1. */
  -webkit-backdrop-filter: blur(var(--mac-blur-popover));
  backdrop-filter: blur(var(--mac-blur-popover));
}
```

The Light `Regular - Small` stack composites to `#959595` over the window body, so it is translucent and the blur above does visible work. The Dark stack opens with an opaque `#000000` base, so the Dark panel renders opaque and the blur is inert there: it costs a compositing layer and changes nothing. Keeping it in the shared rule is harmless; moving it into the Light block is correct.

### 7.5 Menus, notifications and the larger glass sizes

The stacks below are written one surface per line to keep the list readable; each is a complete `box-shadow` value.

```css
:root {
  --mac-glass-menus-shadow:
    0 4px 24px 0 rgba(0,0,0,0.3), 0 0 0 0.5px rgba(0,0,0,0.2), 0 -4px 8px -4px #0D0D0D,
    0 4px 8px -4px #0D0D0D, 0 -0.5px 0 0 #262626, 0 0.5px 0 0 #262626,
    0 0 0 1px rgba(102,102,102,0.15);
  --mac-glass-menus-bg: rgba(230, 230, 230, 0.55);

  --mac-glass-notification-shadow:
    0 4px 16px 0 rgba(0,0,0,0.1), 0 0 0.3px 0.3px #ABABAB, 0 -6px 4px -6px #222222,
    0 6px 4px -6px #222222, 0 -1px 1.5px -1px #676767, 0 1px 1.5px -1px #676767,
    0 2px 0.2px -1.2px rgba(255,255,255,0.2);
  --mac-glass-notification-bg:
    linear-gradient(#1A1A1A, #1A1A1A),
    linear-gradient(rgba(191, 191, 191, 0.25), rgba(191, 191, 191, 0.25));

  --mac-glass-regular-medium-shadow:
    0 18px 46px 0 rgba(0,0,0,0.25), 0 -4px 2px -4px #272727, 0 4px 8px -4px #272727,
    0 -1px 1.5px -0.5px #272727, 0 1px 1.5px -0.5px #272727, 0 2px 0.25px -1.2px #FFFFFF,
    0 0 0.3px 0.3px #DBDBDB, -1.25px 0 0 -0.75px #DBDBDB, 1.25px 0 0 -0.75px #DBDBDB;
  --mac-glass-regular-medium-bg:
    linear-gradient(rgba(191, 191, 191, 0.1), rgba(191, 191, 191, 0.1)),
    linear-gradient(rgba(255, 255, 255, 0.7), rgba(255, 255, 255, 0.7));

  --mac-glass-regular-large-shadow:
    0 18px 46px 0 rgba(0,0,0,0.25), 0 -4px 8px -4px #272727, 0 4px 8px -4px #272727,
    0 -1px 1.5px -0.5px #272727, 0 1px 1.5px -0.5px #272727, 0 2px 0.25px -1.5px #FFFFFF,
    0 0 0.3px 0.3px rgba(219,219,219,0.5), 1.25px 0 0 -0.75px #DBDBDB, -1.25px 0 0 -0.75px #DBDBDB;
  --mac-glass-regular-large-bg:
    linear-gradient(rgba(191, 191, 191, 0.1), rgba(191, 191, 191, 0.1)),
    linear-gradient(rgba(255, 255, 255, 0.7), rgba(255, 255, 255, 0.7));
}

.mac-dark {
  --mac-glass-menus-shadow:
    0 4px 24px 0 rgba(0,0,0,0.3), 0 0 0 0.5px rgba(0,0,0,0.8), 0 -4px 8px -4px #0D0D0D,
    0 4px 8px -4px #0D0D0D, 0 -0.5px 0 0 #262626, 0 0.5px 0 0 #262626,
    0 0 0 1px rgba(102,102,102,0.4);
  --mac-glass-menus-bg: rgba(90, 90, 90, 0.5);

  --mac-glass-notification-shadow:
    0 4px 16px 0 rgba(0,0,0,0.1), 0 0 0.3px 0.3px #ABABAB, 0 -6px 4px -6px #222222,
    0 6px 4px -6px #222222, 0 -1px 1.5px -1px #676767, 0 1px 1.5px -1px #676767,
    0 2px 0.2px -1.2px rgba(255,255,255,0.2);
  --mac-glass-notification-bg: rgba(102, 102, 102, 0.1);

  --mac-glass-regular-medium-shadow:
    0 18px 48px 0 rgba(0,0,0,0.45), 0 0 0.3px 0.3px rgba(166,166,166,0.8),
    0 -4px 8px -4px #343434, 0 4px 8px -4px #343434, 0 -1px 1.5px -0.5px #676767,
    0 1px 1.5px -0.5px #676767, 0 2px 0.2px -1.2px rgba(255,255,255,0.2),
    1.25px 0 0 -0.75px #A6A6A6, -1.25px 0 0 -0.75px #A6A6A6;
  --mac-glass-regular-medium-bg:
    linear-gradient(#1A1A1A, #1A1A1A),
    linear-gradient(rgba(26, 26, 26, 0.9), rgba(26, 26, 26, 0.9)),
    linear-gradient(rgba(26, 26, 26, 0.5), rgba(26, 26, 26, 0.5));

  --mac-glass-regular-large-shadow:
    0 18px 48px 0 rgba(0,0,0,0.45), 0 0 0.3px 0.3px rgba(166,166,166,0.8),
    0 -4px 8px -4px #343434, 0 4px 8px -4px #343434, 0 -1px 1.5px -0.5px #676767,
    0 1px 1.5px -0.5px #676767, 0 2px 0.2px -1.2px rgba(255,255,255,0.2),
    1.25px 0 0 -0.75px #A6A6A6, -1.25px 0 0 -0.75px #A6A6A6;
  --mac-glass-regular-large-bg:
    linear-gradient(#1A1A1A, #1A1A1A),
    linear-gradient(rgba(26, 26, 26, 0.5), rgba(26, 26, 26, 0.5)),
    linear-gradient(rgba(26, 26, 26, 0.5), rgba(26, 26, 26, 0.5));
}
```

```css
/* Each surface carries its own blur. Only the opaque composites can skip it. */
.menu {
  background: var(--mac-glass-menus-bg);                     /* 55% Light / 50% Dark */
  box-shadow: var(--mac-glass-menus-shadow);
  -webkit-backdrop-filter: blur(var(--mac-blur-menu));       /* 20px, both modes */
  backdrop-filter: blur(var(--mac-blur-menu));
}

.notification {
  background: var(--mac-glass-notification-bg);
  box-shadow: var(--mac-glass-notification-shadow);
  /* 15px Light / 10px Dark. The Light stack opens on an opaque #1A1A1A, so the
     blur only does visible work in Dark. */
  -webkit-backdrop-filter: blur(var(--mac-blur-notification));
  backdrop-filter: blur(var(--mac-blur-notification));
}

.glass-panel-medium,
.glass-panel-large {
  /* Substitution: no blur is recorded for the Regular sizes - §7.1. */
  -webkit-backdrop-filter: blur(var(--mac-blur-popover));
  backdrop-filter: blur(var(--mac-blur-popover));
}

.glass-panel-medium {
  background: var(--mac-glass-regular-medium-bg);
  box-shadow: var(--mac-glass-regular-medium-shadow);
}

.glass-panel-large {
  background: var(--mac-glass-regular-large-bg);
  box-shadow: var(--mac-glass-regular-large-shadow);
}
```

The Light menu and the Light notification are the two surfaces where the rim carries almost all the separation: the menu's fill is a single 55% stop, and its 7 shadow layers include a `0 0 0 1px rgba(102,102,102,0.15)` outer ring. Removing the shadow stack and keeping the fill leaves a surface with no edge.

Where a stack composites to an opaque colour, its blur is inert, and only there can it be dropped: that is the Light notification, all three Dark Regular sizes (`Regular - Small`, `Regular - Medium`, `Regular - Large`), and the two Tinted stacks. The Dock and Menus stay translucent in both modes, and the Light `Regular - Small`, `Regular - Medium` and `Regular - Large` stay translucent in Light — those need the blur in the mode where the backdrop can still show through.

## 8. Control appearance: onContentArea vs onGlass

A control has one of two appearance sets depending on the surface it sits on. The sets are complete in themselves — a fill from one must never be paired with a state from the other.

| | `onContentArea` | `onGlass` |
| --- | --- | --- |
| Token path | `component.controlAppearance.onContentArea.<theme>` | `component.controlAppearance.onGlass.<theme>` |
| Property | `--mac-on-content-<variant>-<state>-bg` | `--mac-on-glass-<variant>-<state>-bg` |
| Variants (`<variant>`) | `bordered`, `tinted`, `destructive-bordered`, `prominent`, `destructive-prominent` | `bordered`, `prominent`, `destructive-prominent` |
| States (`<state>`) | `idle`, `clicked`, `disabled` | `idle`, `clicked`, `disabled` |
| Where | Content area, sidebar rows, panels | Toolbars, glass panels, anything over a `glass.*` or `material.*` surface |

`onGlass` has three variants, not five. A tinted or destructive-bordered control has no over-glass definition in the kit; if you need one, it is a new design decision, not a token lookup.

### 8.1 onContentArea

| Variant | State | Light | Dark |
| --- | --- | --- | --- |
| bordered | idle | `rgba(0, 0, 0, 0.08)` | `rgba(255, 255, 255, 0.07)` |
| bordered | clicked | `rgba(0, 0, 0, 0.16)` | `rgba(255, 255, 255, 0.16)` |
| bordered | disabled | `rgba(0, 0, 0, 0.04)` | `rgba(255, 255, 255, 0.04)` |
| tinted | idle | `#0088FF` + `rgba(0, 0, 0, 0.10)` | `#0091FF` + `rgba(255, 255, 255, 0.14)` |
| tinted | clicked | `#0091FF` + `rgba(0, 0, 0, 0.10)` | `#0091FF` + `rgba(255, 255, 255, 0.14)` |
| tinted | disabled | `#0088FF` + `rgba(0, 0, 0, 0.10)` | `#0091FF` + `rgba(255, 255, 255, 0.14)` |
| destructive-bordered | idle | `#FF383C` + `rgba(0, 0, 0, 0.10)` | `#FF4245` + `rgba(255, 255, 255, 0.14)` |
| destructive-bordered | clicked | `#FF383C` + `rgba(0, 0, 0, 0.10)` | `#FF4245` + `rgba(255, 255, 255, 0.14)` |
| destructive-bordered | disabled | `#FF383C` + `rgba(0, 0, 0, 0.10)` | `#FF4245` + `rgba(255, 255, 255, 0.14)` |
| prominent | idle | `#0088FF` + `rgba(0, 0, 0, 0.03)` | `#0091FF` |
| prominent | clicked | `#0078F0` + `rgba(0, 0, 0, 0.10)` | `#0A99FF` + `rgba(255, 255, 255, 0.10)` |
| prominent | disabled | `#0078F0` | `#0A99FF` |
| destructive-prominent | idle | `#FF383C` | `#FF4245` |
| destructive-prominent | clicked | `#F52F32` + `rgba(0, 0, 0, 0.10)` | `#FF4747` + `rgba(255, 255, 255, 0.10)` |
| destructive-prominent | disabled | `#F52F32` | `#FF4747` |

Fills are listed in **token order, bottom-first**: the first entry is the base and the second, where present, composites above it. That is why a tinted control reads as "accent with a darkening veil" rather than "accent painted over a veil".

### 8.2 onGlass

| Variant | State | Light | Dark |
| --- | --- | --- | --- |
| bordered | idle | `rgba(0, 0, 0, 0.12)` + `rgba(0, 0, 0, 0.07)` | `rgba(255, 255, 255, 0.12)` + `rgba(255, 255, 255, 0.05)` |
| bordered | clicked | `rgba(0, 0, 0, 0.12)` + `rgba(0, 0, 0, 0.13)` | `rgba(255, 255, 255, 0.12)` + `rgba(255, 255, 255, 0.13)` |
| bordered | disabled | `rgba(0, 0, 0, 0.06)` + `rgba(0, 0, 0, 0.025)` | `rgba(255, 255, 255, 0.06)` + `rgba(255, 255, 255, 0.025)` |
| prominent | idle | `#0078F0` | `#0A99FF` |
| prominent | clicked | `#0078F0` + `rgba(0, 0, 0, 0.15)` | `#0078F0` + `rgba(255, 255, 255, 0.14)` |
| prominent | disabled | `#0078F0` | `#0A99FF` |
| destructive-prominent | idle | `#FF4747` | `#F52F32` |
| destructive-prominent | clicked | `#F52F32` + `rgba(0, 0, 0, 0.15)` | `#FF4747` + `rgba(255, 255, 255, 0.15)` |
| destructive-prominent | disabled | `#F52F32` | `#FF4747` |

Two things in this table differ from `onContentArea` in a way that is easy to misremember: the over-glass bordered control is a **two-stop** fill in every state, and the over-glass prominent fill is the **vibrant** accent (`#0078F0` / `#0A99FF`) rather than the plain accent — a prominent button on a toolbar is not the same blue as a prominent button in the content area.

```css
/* A bordered toolbar button, over glass. Fills are reversed for CSS: the
   token's second stop becomes the first (top-most) background layer.
   The three states use the same two layers with different values; note
   that `clicked` is the kit's press state, so it maps to :active.
   The `.glass-toolbar` container carries the surface itself: a material
   fill plus `blur(var(--mac-blur-toolbar))` - see §6.2. */
.glass-toolbar .btn {
  background:
    linear-gradient(rgba(0, 0, 0, 0.07), rgba(0, 0, 0, 0.07)),   /* on top */
    linear-gradient(rgba(0, 0, 0, 0.12), rgba(0, 0, 0, 0.12));   /* base */
  height: var(--mac-control-height-regular);   /* 24px */
}
.glass-toolbar .btn:active {
  background:
    linear-gradient(rgba(0, 0, 0, 0.13), rgba(0, 0, 0, 0.13)),
    linear-gradient(rgba(0, 0, 0, 0.12), rgba(0, 0, 0, 0.12));
}
.glass-toolbar .btn:disabled {
  background:
    linear-gradient(rgba(0, 0, 0, 0.025), rgba(0, 0, 0, 0.025)),
    linear-gradient(rgba(0, 0, 0, 0.06), rgba(0, 0, 0, 0.06));
}
```

### 8.3 How the set is selected: the surface container, not the control

Everything above tells you *which values* belong to which set. This section tells you how a page picks one, because the answer is not "add a class to the button" — the button is identical in both cases. **The set is a property of the container the control sits in.**

`assets/macos27.css` implements this with one re-pointing block: a container that *is* a vibrant surface redeclares the Tier 1 control properties inside its own scope, mapping each to its glass counterpart. Because custom properties inherit, every control below that container switches set with no rule of its own.

| Container that selects the over-glass set | Why it qualifies |
| --- | --- |
| `.mac-glass` | the generic Liquid Glass panel |
| `.mac-material` | any of the five material weights |
| `.mac-sidebar` | a sidebar is `--mac-sidebar-bg`, a translucent surface, not a grey div |
| `.mac-menu` | `glass.Menus`, `rgba(230, 230, 230, 0.55)` in Light |
| `.mac-popover` | `glass."Regular - Medium"` over a 30px backdrop blur |
| `.mac-tooltip` | a measured translucent fill at 45px blur |
| `.mac-alert` | a sheet-level surface |
| `.mac-notification` | a banner over arbitrary content |

The re-pointed properties are the ones a control actually reads: `--mac-control-{off,on}-{idle,clicked}` (the selection fill inside a checkbox, radio, switch or segmented track), `--mac-on-content-{bordered,prominent,destructive-prominent}-{idle,clicked,disabled}-bg` (the button body), `--mac-track-{filled,unfilled}-idle` and the tick marks, and `--mac-segmented-on-bg-*`.

```html
<!-- Right: the container carries the surface, so the controls inside switch set. -->
<div class="mac-glass">
  <button class="mac-button mac-button--small">Bordered</button>
  <button class="mac-button mac-button--prominent mac-button--small">Prominent</button>
</div>

<!-- Wrong: a hand-made translucent div is not a surface the sheet knows, so
     the buttons keep their content-area fills while the panel looks glassy.
     The two halves disagree and the result matches neither set. -->
<div style="background:rgba(255,255,255,0.14); backdrop-filter:blur(30px);">
  <button class="mac-button mac-button--prominent mac-button--small">Prominent</button>
</div>
```

Three consequences worth stating plainly:

1. **A container that is not on the list does not select the set.** `.mac-panel` is opaque by definition and is deliberately absent; so is a window body. If you build a surface by hand rather than with `.mac-glass` / `.mac-material`, you have opted out and must re-point the properties yourself.
2. **`onGlass` has three variants, `onContentArea` has five.** The re-pointing block only covers `bordered`, `prominent` and `destructive-prominent`. A `.mac-button--tinted` inside `.mac-glass` therefore keeps its content-area fill — the kit defines no over-glass tinted control. Treat that as a design decision you are making, not a value you looked up.
3. **One set per surface, for every control, in every state.** Do not take the fill from one set and the hover from the other; that mixture is the failure this whole section exists to prevent.

## 9. Accent rules

1. **One accent fill per window.** `color.accent = blue`. A window has one primary action; every other button is bordered, tinted or borderless. Two prominent fills in one window is a defect even when both values are correct.
2. **Destructive uses system red, never the accent.** `--mac-destructive` is `#FF383C` in Light and `#FF4245` in Dark, which equals the red family. A destructive *prominent* button is a red fill; a destructive *bordered* button is red plus the 10% veil.
3. **Selection uses the accent.** A selected sidebar row takes `background: var(--mac-accent)` and moves its labels to the `--mac-label-on-accent-*` ladder. Selection never uses the fill ramp.
4. **Disabled is an alpha reduction, not a grey.** A disabled bordered control keeps its geometry and drops its fill to the disabled stop (`rgba(0, 0, 0, 0.04)` in Light, `rgba(255, 255, 255, 0.04)` in Dark). Do not apply `opacity` to the whole element and do not substitute a grey hex.
5. **The accent is per-theme.** Use `--mac-accent` (`#0088FF` / `#0091FF`) rather than a hard-coded hex, so a rule survives an accent change — the token file records `color.accent = "blue"` as a setting, not as a constant.
6. **Over glass, use the vibrant accent.** `--mac-accent-vibrant` is `#0078F0` in Light and `#0A99FF` in Dark; the over-glass prominent matrix above uses exactly those values.

## 10. Source quirks, copied verbatim

These are in the token file as written. Reproduce them; do not correct them in CSS. The last four rows are not quirks but gaps — places where the source records nothing, and where any value you see in this document is labelled as a substitution.

| Quirk | Detail |
| --- | --- |
| `quatenary` | The fourth stop of `color.fill.*` is spelled `quatenary` in the token file. The custom property is `--mac-fill-quaternary`. |
| `selectionLabel` Dark repeats Light | `component.selectionLabel.dark.*` carries the same black-based `default-*` ladder as Light. The usable dark label ladder is `color.label.dark.*`; `selectionLabel` is trustworthy only for its `selected-*` half. |
| `appearance.*.dark.Fills` repeats Light | The same defect: `Default 01…06` in both `appearance.onContentArea.dark.Fills` and `appearance.onGlass.dark.Fills` are `rgba(0,0,0,0.85 / 0.5 / 0.25 / 0.1 / 0.05 / 0.03)`. |
| Dark tick marks are black | `Tracks / Tick Mark - Idle` dark is `rgba(0, 0, 0, 0.25)` and `Tick Mark - Centerpoint` dark is `rgba(0, 0, 0, 0.85)`. |
| Dark disabled input border | `Input Fields / 04 - Disabled / borders` dark is `rgba(0, 0, 0, 0.04)`, while the same field's idle border is `rgba(255, 255, 255, 0.04)`. |
| Two dark tint names | Dark has both `Regular - Small - Tinted` (fill `#000000`) and `Regular - Small - Tint New` (fills `rgba(255,255,255,0.96)`, `#FF383C`). Light has only `Regular - Small - Tinted`. |
| Light Notification is opaque | `Notification` Light fills are `rgba(191,191,191,0.25)` then `#1A1A1A`; the opaque stop wins and the card composites to `#1A1A1A`. |
| Dark on-glass prominent clicked | Uses `#0078F0`, the Light vibrant blue, while the same row's idle and disabled states use `#0A99FF`. |
| Dark material base hex splits | Ultra Thin and Thin use `#292929`; Regular, Thick and Ultra Thick use `#2C2C2C`. |
| Label Vibrant Dark stops at quinary | `color.labelVibrant.dark` has five stops; there is no `seximal`. |
| Dock blur is 1px | `Dock/Light Dock` and `Dock/Dark Dock` are both 1107 x 58 and both record a type-4 blur of radius 1 at 100% saturation — the artboards seat the shelf on a wallpaper image that is already blurred. §7.3 substitutes 30px. |
| The Regular glass sizes record no blur | The Dock, Menus, Notification, the window, the sidebar, the toolbar and the two scroll edges all have a `blur.*` token. The four Regular sizes do not. §7.1 substitutes `blur.popover`, 30px. |
| The material weights record no blur | The Materials group stores a fill alpha and nothing else. `blur.material.*` is a monotonic approximation over those alphas, never a measurement. |
| Saturation is not tokenised at all | The Sketch layers carry a saturation multiplier — 200% Light / 100% Dark on the toolbar, 180% Light / 200% Dark on a tooltip, 140% Light / 120% Dark on an alert background, 100% on the Dock and on notifications — but the token file has no saturation group. These are quoted raw; no `--mac-saturate-*` name exists. |
| An alert and a tooltip blur more than a menu | `Alerts/*/Background` records 30px and `Tooltips/{Light,Dark}` records 45px (type 3). Neither has a `blur.*` token; the wider `blur` group stops at the surfaces listed in §6.1. |

## Related

- [01-foundations.md](./01-foundations.md) — the Liquid Glass model, the four elevation layers, window architecture, density, the anti-pattern list.
- [03-typography.md](./03-typography.md) — the text styles that pair with the label ladder.
- [04-metrics.md](./04-metrics.md) — radii, control heights, paddings, separators.
- [05-components.md](./05-components.md) — per-component specs built from the appearance matrices above.
- [07-verification.md](./07-verification.md) — the checker that enforces the label ladder and the one-accent rule.
- [../assets/macos27.tokens.json](../assets/macos27.tokens.json) — the canonical values.
- [../assets/macos27.css](../assets/macos27.css) — every `--mac-*` custom property in one stylesheet.
- [../tools/NAMING.md](../tools/NAMING.md) — the naming registry, including the Tier 1 / Tier 2 rules.
