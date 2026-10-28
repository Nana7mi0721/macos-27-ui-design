# 01 — Foundations: the macOS 27 visual model

**What this covers.** The conceptual model behind every value in this package: what "Liquid Glass" is mechanically, how the four elevation layers stack, how a window is assembled out of a sidebar, a toolbar and a content area, why the corners are not circular arcs, why macOS controls are so small, how Light and Dark differ by authorship rather than inversion, and eleven concrete anti-patterns with the correct value beside each.

**Read it when** you are about to write CSS for a macOS 27 surface and need to decide which layer you are building, how many fills and shadows that layer carries, or whether a value you remember is right. Read [02-color.md](./02-color.md) next for the exact colour values, then [04-metrics.md](./04-metrics.md) for geometry.

Every value below is copied from [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json) or from the measured tables under `../temp/macos27kit/materials/` (paths in this document are written relative to the package root). Nothing here is rounded or estimated; where the source records no value, the text says so.

> **Where `../temp/macos27kit/` is.** That directory is the analysis workspace the package was extracted from. It sits next to the package, **is not shipped with it**, and will not exist once you copy `macos-27-ui-design/` somewhere else. A citation of it is provenance — a record of which measurement a number came from — not a file you are expected to open. Every value it produced is either tokenised in `../assets/macos27.tokens.json` or restated in the sentence that cites it, so nothing here is unreachable.

## Contents

1. [What "Liquid Glass" actually is](#1-what-liquid-glass-actually-is)
2. [The four elevation layers](#2-the-four-elevation-layers)
3. [Window architecture](#3-window-architecture)
4. [Continuous corners](#4-continuous-corners)
5. [Density](#5-density)
6. [Light and Dark are two authored modes](#6-light-and-dark-are-two-authored-modes)
7. [Never do this](#7-never-do-this)
8. [Related](#related)

## 1. What "Liquid Glass" actually is

Depth in this system comes from three mechanical properties, and none of them is a single `backdrop-filter` on its own.

**Property one — a surface is a *stack* of low-alpha fills, not one flat colour.** A material carries an alpha between 0.38 and 0.88 over a fixed base hex; a glass surface carries one to four separate fill stops that are composited in order. The light `Regular - Small` glass panel stacks four fills (alphas 0.25, 0.25, 0.6, 0.2); the dark `Regular - Small` glass panel stacks two (`#000000`, then `rgba(153,153,153,0.17)`).

**Property two — the edge is drawn by a *multi-layer rim shadow*, not by a border.** A glass surface carries 3 to 13 shadow layers. Most of them have a 0 or 0.5–1.5px blur and a *negative spread*, which is what draws a hairline on one specific side of the shape rather than a soft halo around it. The Dock stack has 7 layers; `Regular - Medium` has 9; `Regular - Small` has 13. Two of those are always the classic pair — a wide ambient drop plus a 1px dark contact line. The rest are the rim.

| Not how it works | How it works here | Evidence in the source |
| --- | --- | --- |
| One `backdrop-filter: blur(Npx)` and one `rgba()` fill | 1–4 ordered fill stops, each composited normally, plus a blurred backdrop | `glass.light["Regular - Small"].fills` has 4 stops; `glass.light.Menus.fills` has 1 |
| A `1px solid` border to separate a panel from its backdrop | Blur-0 shadow layers with negative spread draw the edge on named sides | `glass.light.Menus.shadows[4]` = `0 -0.5px 0 0 #262626`, `shadows[5]` = `0 0.5px 0 0 #262626` |
| One drop shadow under a floating surface | 2–13 shadow layers, each with its own offset, blur and spread | `glass.light.Dock.shadows` (7), `glass.light["Regular - Small"].shadows` (13) |
| A material is a solid colour with opacity | A material is a single tinted alpha fill over a *blur*, and the two are tokenised separately | `material.light.Regular.fills[0]` = `#ECECEC` at 0.63 alpha; `blur.material` supplies the radius |

**Property three — the backdrop is blurred, and the radius is a recorded measurement.** A surface that is translucent is blurred behind, and the kit states by how much. `blur.window` is 100 Light / 80 Dark; `blur.windowInactive` is 100 / 70; `blur.sidebar` is 100 / 80; `blur.sidebarInactive` is 100 / 70; `blur.toolbar` is 6; `blur.menu` is 20; `blur.menuBarItem` is 30; `blur.popover` is 30; `blur.notification` is 15 / 10; `blur.scrollEdge` is 6; `blur.scrollEdgeSoft` is 100. Read them through `--mac-blur-*`; the full table is in [02-color.md §6](./02-color.md#6-materials).

The one gap: the five **material weights** record no radius of their own. `blur.material.ultraThin` 20 through `ultraThick` 60 is a monotonic approximation over their measured fill alphas, labelled as an approximation at every point of use.

## 2. The four elevation layers

A macOS 27 window is four layers deep. Decide which layer your element sits on before you pick a fill, because layers 3 and 4 have **two completely separate appearance sets** and mixing them is the most common failure.

```text
  +--------------------------------------------------------------+
  |  LAYER 2  chrome over the window body                        |
  |  sidebar (material + color.background.sidebar)               |
  |  toolbar controls (glass "Regular - *" / onGlass appearance)  |
  |  menus, popovers, notifications, Dock (glass.*)              |
  +--------------------------------------------------------------+
  |  LAYER 1  window body                                        |
  |  surface.window.*  ->  color.background.window                |
  |  shadow.windowActive / shadow.windowInactive                  |
  +--------------------------------------------------------------+
  |  LAYER 3  controls ON the content area                       |
  |  appearance.onContentArea.*  /  component.controlAppearance    |
  +--------------------------------------------------------------+
  |  LAYER 4  controls ON glass                                  |
  |  appearance.onGlass.*  (bordered, prominent, destructive only) |
  +--------------------------------------------------------------+
```

| # | Layer | What is here | Fill tokens | Shadow tokens | Blur token | CSS custom property |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Window body | The window rectangle itself | `color.background.window.*`, `surface.window.*` | `shadow.windowActive.*`, `shadow.windowInactive.*` | `blur.window.*`, `blur.windowInactive.*` | `--mac-window-bg`, `--mac-shadow-window-active`, `--mac-blur-window` |
| 2a | Chrome — sidebar | The navigation column | `color.background.sidebar.*` | none recorded | `blur.sidebar.*`, `blur.sidebarInactive.*` | `--mac-sidebar-bg`, `--mac-sidebar-bg-inactive`, `--mac-blur-sidebar` |
| 2b | Chrome — material | Toolbar, popover backdrop, generic vibrancy | `material.<weight>.fills[0]` | none recorded | `blur.material.<weight>` (approximate) | `--mac-material-<weight>`, `--mac-blur-material-<weight>` |
| 2c | Chrome — glass | Menus, Dock, notifications, floating toolbars | `glass.<theme>.<surface>.fills[]` | `glass.<theme>.<surface>.shadows[]` | `blur.menu`, `blur.popover`, `blur.menuBarItem` | `--mac-glass-<theme>-<surface>-fill-<n>` / `-shadow-<n>` |
| 2d | Chrome — panel | A titled panel inside the window | `surface.panel.<theme>` | `shadow.panel.<theme>` | none recorded | `--mac-panel-bg` |
| 3 | Controls on content | Buttons, fields, toggles in the content area | `appearance.onContentArea.<theme>.*.Fills` | control-level | none recorded | `--mac-on-content-*` |
| 4 | Controls on glass | Controls placed inside a toolbar or over a glass panel | `appearance.onGlass.<theme>.*.Fills` | control-level | none of their own — they sit on layer 2c | `--mac-on-glass-*` |

Two rules that follow from the table:

1. A control on the sidebar or the toolbar is a **layer 4** control, not a layer 3 control. `appearance.onGlass` defines only three variants — `bordered`, `prominent`, `destructiveProminent` — so a tinted or destructive-bordered button has no over-glass definition at all.
2. A glass surface is never an opaque background plus a blur. It is `glass.<theme>.<surface>.fills` in order, plus `glass.<theme>.<surface>.shadows` in order. The full stacks are listed in [02-color.md §7](./02-color.md#7-liquid-glass).

## 3. Window architecture

```text
+---------------------------------------------------------------+  <- radius 16px
|  o o o   [ toolbar / title row ]                              |     toolbar: 36px (XL)
|                                                               |     or 24px (Medium)
+----------------+----------------------------------------------+
|  SIDEBAR       |  CONTENT AREA                                |
|  256px wide    |  background: --mac-window-bg                 |
|  distinct      |  controls use the onContentArea set          |
|  surface       |                                              |
|  rows 24/32/40 |                                              |
+----------------+----------------------------------------------+
|        window shadow: 2 layers, directional, negative-spread rim
+---------------------------------------------------------------+
```

### 3.1 Window frame

| Property | Light | Dark | Token | CSS custom property |
| --- | --- | --- | --- | --- |
| Corner radius | 16px | 16px | `metric.radius.window` | `--mac-radius-window` |
| Body fill | `#FFFFFF` | `#1E1E1E` | `color.background.window.*` | `--mac-window-bg` |
| Backdrop blur | 100px | 80px | `blur.window.*` | `--mac-blur-window` |
| Border | none recorded | `1px` inside, `rgba(255, 255, 255, 0.2)` | `surface.window.dark."No Sidebar".Active.borders[0]`, `surface.panel.dark.borders[0]` | no custom property; write `inset 0 0 0 1px rgba(255, 255, 255, 0.2)` |
| Shadow, active | `0 36px 100px 0 rgba(0, 0, 0, 0.4)` + `0 0 1px 0 rgba(0, 0, 0, 0.8)` | `0 16px 33px 0 rgba(0, 0, 0, 0.4)` + `0 0 1px 0 rgba(0, 0, 0, 0.8)` | `shadow.windowActive.light` / `.dark` | `--mac-shadow-window-active` (Tier 1); the raw pair is `--mac-shadow-window-active-light` / `-dark` |
| Shadow, inactive | `0 16px 32px 0 rgba(0, 0, 0, 0.2)` + `0 0 1px 0 rgba(0, 0, 0, 0.8)` | `0 16px 32px 0 rgba(0, 0, 0, 0.2)` + `0 0 1px 0 rgba(0, 0, 0, 0.8)` | `shadow.windowInactive.light` / `.dark` | `--mac-shadow-window-inactive` (Tier 1); the raw pair is `--mac-shadow-window-inactive-light` / `-dark` |

Notes that matter when you paste these:

- The second shadow is always `0 0 1px 0 rgba(0,0,0,0.8)` — a 1px dark contact line. It is identical in Light and Dark and identical for active and inactive. It is the reason a window reads as a physical object at 1px distance rather than as a blurred rectangle.
- The two modes' active shadows are **not** the same shape: Light reaches `y36 / blur100`, Dark reaches `y16 / blur33`, both at `0.4` alpha. Copy the pair for your mode; do not scale one into the other.
- Source inconsistency to be aware of: the Sketch window artboards (`Windows/Light/*` and `Windows/Dark/*`, `temp/macos27kit/materials/layout_metrics.md` lines 12–59) record `y36 blur100` for **both** modes, while the canonical token file records `y16 blur33` for Dark. Use the token file.
- Source conflict on the dark body fill: `surface.window.dark.*.fills[0]` is recorded as `#000000` (the Sketch artboard stores it as a blend-mode layer, `#000000 [blend 5]`), while `color.background.window.dark` is `#1E1E1E` and `--mac-window-bg` is registered against the latter. Use `#1E1E1E`.
- The 1px white border is recorded on the dark no-sidebar window and on `surface.panel.dark`, and the measured `Windows/Dark/Window BG (with Sidebar)/Active` symbol also carries it. It is not recorded on the light window at all.
- `--mac-shadow-window-active`, `--mac-shadow-window-inactive` and `--mac-shadow-panel` are the **Tier 1 composed** names: one name whose value swaps inside the dark block. The `-light` / `-dark` pair is the raw Tier 2 breakdown, kept for the tables above. Components use the Tier 1 form so they carry no theme branch of their own.
- A window body is not opaque. `blur.window` is 100 in Light and 80 in Dark, so the window needs live content behind it for the blur to do anything; the same surface over a flat backdrop reads as a plain grey rectangle.
- When the window loses focus, swap to `--mac-blur-window-inactive` (100 Light / 70 Dark) together with the inactive shadow. The blur belongs to the window's active state; it is not a constant.

```css
/* Light. Radius and shrink-wrap geometry are shared by both modes. */
.window {
  border-radius: var(--mac-radius-window);                 /* 16px */
  background: var(--mac-window-bg);                        /* #FFFFFF */
  -webkit-backdrop-filter: blur(var(--mac-blur-window));   /* 100px */
  backdrop-filter: blur(var(--mac-blur-window));
  box-shadow: var(--mac-shadow-window-active);
}

/* Dark. `.mac-dark` stands in for whatever dark-mode hook the page wires up
   (a media query, a class or a data attribute). The dark frame adds the
   1px inside border as one more layer of the same shadow list. */
.mac-dark .window {
  background: var(--mac-window-bg);                        /* #1E1E1E */
  -webkit-backdrop-filter: blur(var(--mac-blur-window));   /* 80px */
  backdrop-filter: blur(var(--mac-blur-window));
  box-shadow:
    inset 0 0 0 1px rgba(255, 255, 255, 0.2),
    var(--mac-shadow-window-active);
}
```

### 3.2 Toolbar and titlebar

| Property | Value | Source |
| --- | --- | --- |
| Toolbar control height, XL | 36px (76 of the 88 XL symbols) or 28px (12 of them) | `Titlebars and Toolbars/*/XL/*` heights, `temp/macos27kit/materials/layout_metrics.md` |
| Toolbar control height, Medium | 24px (8 of the 20 Medium symbols) or 20px (12 of them) | `Titlebars and Toolbars/*/Medium/*` heights, same file |
| Toolbar separator | 3 x 16px | `Titlebars and Toolbars/…/Light/Separator - Active` and `- Inactive`, both 3 x 16 |
| Toolbar search / control, XL | 159 x 36px, pill radius | `Titlebars and Toolbars/…/Light/XL/Search/Active/…` |
| Toolbar item fill, XL search | `#000000@0.25`, then `#FFFFFF@0.25`, then `#444444@0.6` (plus-darker), then `#F8F8F8@0.2` (plus-lighter) | same symbols, `fills` |
| Toolbar backdrop blur | 6px | `blur.toolbar` |
| Toolbar backdrop saturation | 200% Light, 100% Dark | measured from the 154 `Titlebars and Toolbars/{Light,Dark}` symbols in `temp/macos27kit/sketch_digest.json` — the token file has no saturation group, so there is no `--mac-*` name for it |
| Toolbar item rim | inner `#D9D9D9`, `x20 y0 blur20 spread-30` | same symbols, `shadows` |

The toolbar is a glass surface: it sits on top of the window body and blurs it by 6px. `blur.toolbar` is a single value shared by both modes; the saturation multiplier is not shared, so a Light toolbar desaturates its backdrop more than a Dark one.

```css
.toolbar {
  background: transparent; /* the toolbar band has no fill of its own — the blur is the whole surface */
  -webkit-backdrop-filter: blur(var(--mac-blur-toolbar)) saturate(200%);  /* 6px, Light */
  backdrop-filter: blur(var(--mac-blur-toolbar)) saturate(200%);
}

.mac-dark .toolbar {
  background: transparent;
  -webkit-backdrop-filter: blur(var(--mac-blur-toolbar)) saturate(100%); /* 6px, Dark */
  backdrop-filter: blur(var(--mac-blur-toolbar)) saturate(100%);
}
```

This is the only place in the kit where a shadow is recorded as an inner shadow. The resolved token file drops the `isInnerShadow` flag, so when you reproduce a toolbar control's rim, emit it as a non-inset `box-shadow` — the spread is `-30`, which collapses the layer into a hairline on the left and right sides even without `inset`.

Toolbar content sits over the window body, not over the sidebar. When a control is placed on a toolbar it takes the over-glass appearance set (layer 4), which is why the toolbar search field's fills above are a four-stop stack rather than the single `rgba(0,0,0,0.08)` a content-area bordered control uses.

### 3.3 Sidebar

The sidebar is a distinct surface: its own background tokens, its own Active/Inactive state, and its own translucency (80% and 85% alpha rather than an opaque fill).

| State | Light fill | Dark fill | Light blur | Dark blur | Token |
| --- | --- | --- | --- | --- | --- |
| Active | `rgba(250, 250, 250, 0.80)` | `rgba(12, 12, 12, 0.85)` | 100px | 80px | `color.background.sidebar.*.active`, `blur.sidebar.*` |
| Inactive | `#F4F4F4` | `rgba(46, 46, 46, 0.85)` | 100px | 70px | `color.background.sidebar.*.inactive`, `blur.sidebarInactive.*` |

Note that Light Inactive is **opaque** (`#F4F4F4`) while the other three are translucent. That asymmetry is in the source; reproduce it rather than normalising it. It also means the Light inactive sidebar has nothing to blur — the backdrop blur is harmless there but has no visible effect.

```css
.sidebar {
  background: var(--mac-sidebar-bg);                        /* rgba(250, 250, 250, 0.80) */
  -webkit-backdrop-filter: blur(var(--mac-blur-sidebar));   /* 100px */
  backdrop-filter: blur(var(--mac-blur-sidebar));
}

/* An unfocused window dims and blurs its sidebar less. */
.window:not(:focus-within) .sidebar {
  background: var(--mac-sidebar-bg-inactive);               /* #F4F4F4 Light */
  -webkit-backdrop-filter: blur(var(--mac-blur-sidebar-inactive));  /* 100px Light / 70px Dark */
  backdrop-filter: blur(var(--mac-blur-sidebar-inactive));
}
```

Measured geometry (`temp/macos27kit/materials/layout_metrics.md` lines 73–96):

| Row size | Row height | Sidebar width | Disclosure | Leading image | Trailing details |
| --- | --- | --- | --- | --- | --- |
| Large | 40px | 256px | 16 x 40 | 24 x 40 | 41 x 40 |
| Medium | 32px | 256px | 16 x 32 | 20 x 32 | 36 x 32 |
| Small | 24px | 256px | 12 x 24 | 16 x 24 | 32 x 24 |

The sidebar's own container has `radius=0` in the measured symbols — the sidebar is squared off and the window's 16px radius clips it at the outer corners.

### 3.4 Content area and separators

The content area uses `--mac-window-bg` and hosts layer-3 controls. Separators use one token:

| Separator | Light | Dark | Token |
| --- | --- | --- | --- |
| `--mac-separator` | `rgba(60, 60, 67, 0.29)` | `rgba(255, 255, 255, 0.29)` | `color.separator.light`, `.dark` |

The Light value is not a neutral grey — it carries a slight blue cast (`60,60,67`). A separator is drawn as a 1px line at that alpha, not as a `#DDD` solid. In menus the separator symbol measures 160 x 11 (a 1px rule inside 11px of vertical space); in a toolbar it measures 3 x 16 (a vertical rule).

## 4. Continuous corners

Every one of the 5,395 corner definitions in the source Sketch document uses `smoothing: 0.6`, and the kit exposes that number as `metric.cornerSmoothing` = `0.6` (`--mac-corner-smoothing`). A 0.6-smoothed corner is a superellipse — Apple's "continuous" corner — not a quarter circle. At a 16px radius the visual difference from `border-radius: 16px` is a slightly fuller shoulder and a shorter flat run along each edge.

Rules for reproducing it on the web:

1. The **radius value is always the measured one**. Never enlarge a radius to compensate for the missing smoothing. A window is `16px`, full stop.
2. Use the continuous form when the platform offers it, and keep the plain radius underneath as the fallback.
3. Apply it to the shape's outer silhouette only. A control inside a rounded surface takes its own measured radius (see [04-metrics.md](./04-metrics.md)), not the parent's.

```css
/* Required: the measured radius. This is the fallback everywhere. */
.window { border-radius: var(--mac-radius-window); }   /* 16px */

/* Progressive enhancement: the continuous corner. Neither the
   corner-shape property nor a superellipse() radius function is
   available in every engine, which is why the rule above stays. */
@supports (corner-shape: squircle) {
  .window { corner-shape: squircle; }
}
```

Radii are **per size class and per component family**, never one scale. The clearest case is that buttons go to a pill at large and xlarge while wells — text fields, steppers, search fields — stay numeric: `metric.radius.button.large` is `pill` and `metric.radius.well.large` is `7`. The full ladder is owned by [04-metrics.md](./04-metrics.md).

## 5. Density

macOS controls are small. These are the measured numbers, not a target to round toward:

| Size class | Control height | Font size | Line height | Horizontal padding | Token prefix |
| --- | --- | --- | --- | --- | --- |
| Mini | 16px | 10px | 13px | 7px | `metric.controlHeight.mini` etc. |
| Small | 20px | 11px | 14px | 10px | `metric.controlHeight.small` |
| Regular | 24px | 13px | 16px | 16px | `metric.controlHeight.regular` |
| Large | 28px | 13px | 16px | 16px | `metric.controlHeight.large` |
| XLarge | 36px | 13px | 16px | 16px | `metric.controlHeight.xlarge` |

Three consequences follow directly from the arithmetic:

- **Text saturates at 13px.** Regular, Large and XLarge all use a 13px font on a 16px line box. A control larger than 28px gets more padding, never a larger font.
- **The vertical padding is the line box subtracted from the height.** Regular is `24 = 16 + 4 + 4`; Large is `28 = 16 + 6 + 6`; XLarge is `36 = 16 + 10 + 10`; Small is `20 = 14 + 3 + 3`; Mini is `16 = 13 + 1.5 + 1.5`. Center the line box and let the remainder fall as padding.
- **The minimum hit target is 24px** (`metric.hitTargetMin`), which equals the Regular control height and the Small sidebar row height. Below 24px a control must still reserve 24px of clickable geometry.

Two coincidences worth knowing because they make layouts land on whole numbers: one Mini-to-Mini step of the type scale (13px line box) plus 3px of vertical padding is a Small control, and two 16px line boxes are exactly one Medium sidebar row (32px). A 13px type scale, a 16px line box and a 24px control are the same rhythm viewed three ways.

## 6. Light and Dark are two authored modes

Dark is not Light inverted, and the token file makes that visible in four places where an inversion would have produced a different number:

| Element | Light | Dark | What an inversion would have given |
| --- | --- | --- | --- |
| Bordered control, idle | `rgba(0, 0, 0, 0.08)` | `rgba(255, 255, 255, 0.07)` | `0.08`, not `0.07` |
| Material, Regular weight | `#ECECEC` @ `0.63` | `#2C2C2C` @ `0.61` | `0.63`, not `0.61` |
| Material, Ultra Thin vs Thin | both `#ECECEC` | both `#292929` — but Regular/Thick/Ultra Thick switch to `#2C2C2C` | one base hex per theme |
| Sidebar, inactive | `#F4F4F4` (opaque) | `rgba(46, 46, 46, 0.85)` (translucent) | the same alpha in both |
| Primary label | `rgba(0, 0, 0, 0.85)` | `#FFFFFF` (opaque) | `rgba(255, 255, 255, 0.85)` |

Two further asymmetries that are structural rather than numeric:

- **Dark borders are white-alpha; Light borders are mostly absent or black-alpha.** The window's 1px inside border exists in Dark as `rgba(255,255,255,0.2)` and is not recorded in Light.
- **Dark's rim shadows are lighter, Light's rim shadows are darker.** The `Regular - Small` glass rim uses `#D9D9D9` at `x±20` in Light and `#B2B2B2` at the same offsets in Dark — the dark rim is a *brighter* grey against a dark fill.

Write both modes from the token tables. A `@media (prefers-color-scheme: dark)` block that adjusts values computed from the light ones will be wrong on every row above.

## 7. Never do this

Eleven wrong values, the measured right value, and where the right value comes from.

| # | Wrong | Right | Source of the right value |
| --- | --- | --- | --- |
| 1 | `outline: 2px solid #0088FF` | `box-shadow: 0 0 0 3.5px rgba(0, 136, 255, 0.25), inset 0 0 0 1px rgba(0, 136, 255, 0.15)` | `global.focusRing` — two rings, 3.5px outside at 0.25 and 1px inside at 0.15 |
| 2 | `box-shadow: 0 4px 12px rgba(0,0,0,.15)` on a window | Light: `0 36px 100px rgba(0,0,0,0.4), 0 0 1px rgba(0,0,0,0.8)`. Dark: `0 16px 33px rgba(0,0,0,0.4), 0 0 1px rgba(0,0,0,0.8)` | `shadow.windowActive.light` / `.dark` |
| 3 | `box-shadow: none` on an unfocused window | `0 16px 32px rgba(0,0,0,0.2), 0 0 1px rgba(0,0,0,0.8)` — the contact line survives | `shadow.windowInactive.*` |
| 4 | `border-radius: 12px` on a 24px button | `6px` | `metric.radius.button.regular` |
| 5 | The same radius for a Large button and a Large text field | Button `pill` (`9999px`), well `7px` | `metric.radius.button.large` vs `metric.radius.well.large` |
| 6 | `color: #888` for secondary text | Light `rgba(0, 0, 0, 0.50)`, Dark `rgba(255, 255, 255, 0.55)` | `color.label.*` |
| 7 | One `backdrop-filter: blur(20px)` for a menu | Blur 20px **and** fill `rgba(230, 230, 230, 0.55)` **and** all 7 rim layers, e.g. `0 4px 24px rgba(0,0,0,0.3), 0 0 0 0.5px rgba(0,0,0,0.2), 0 -4px 8px -4px #0D0D0D, 0 4px 8px -4px #0D0D0D, 0 -0.5px 0 0 #262626, 0 0.5px 0 0 #262626, 0 0 0 1px rgba(102,102,102,0.15)` | `blur.menu` + `glass.light.Menus.fills` + `.shadows` |
| 8 | `background: rgba(0,0,0,0.08)` for a control on a toolbar (copied from the content area) | `rgba(0, 0, 0, 0.12)` over `rgba(0, 0, 0, 0.07)` — two stops | `appearance.onGlass.light."01 - Bordered".Fills` |
| 9 | `padding: 12px 20px` on a Regular control | `height: 24px; padding: 0 16px` | `metric.controlHeight.regular`, `metric.controlPaddingX.regular` |
| 10 | `opacity: 0.4` to disable a bordered control | Fill drops to the disabled stop — Light `rgba(0,0,0,0.04)`, Dark `rgba(255,255,255,0.04)` — while the geometry is unchanged | `component.controlAppearance.*.*.bordered.disabled` |
| 11 | `@media (prefers-color-scheme: dark) { filter: invert(1) }` | Restate every token in the dark block (`--mac-window-bg: #1E1E1E`, bordered idle `rgba(255,255,255,0.07)`, …) | `$modes: ["light","dark"]` — two authored sets |

Two composition rules that the table cannot express, and that no value can fix after the fact:

- **Exactly one accent fill per window.** A window has one primary action; a second prominent button is a bug even if both values are correct. Destructive actions use system red (`#FF383C` light / `#FF4245` dark), never the accent.
- **A control's appearance set is a property of where it sits, not of what it looks like.** Once you pick `onContentArea` or `onGlass` for a surface, every control in it uses that set for every state. Never take a fill from one and a state from the other.

## Related

- [02-color.md](./02-color.md) — every colour token, the label and fill ladders, materials, Liquid Glass stacks, the onContentArea/onGlass matrices, accent rules.
- [03-typography.md](./03-typography.md) — the 11 text styles, leading, font stack, weight mapping.
- [04-metrics.md](./04-metrics.md) — the control height ladder, radii tables, paddings, hit targets, layout dimensions quoted above.
- [05-components.md](./05-components.md) — per-component specifications built on these layers.
- [06-patterns.md](./06-patterns.md) — whole-screen composition and the anti-pattern gallery.
- [07-verification.md](./07-verification.md) — the self-check you run against a finished page.
- [../assets/macos27.tokens.json](../assets/macos27.tokens.json) — the canonical values.
- [../assets/macos27.css](../assets/macos27.css) — every `--mac-*` custom property in one stylesheet.
- [../tools/NAMING.md](../tools/NAMING.md) — the `--mac-*` naming registry used throughout.
- [../tools/CONTRACT.md](../tools/CONTRACT.md) — sources of truth, house style, the ten non-negotiables.
