---
name: macos-27-ui-design
description: 用 Apple macOS 27（Liquid Glass）的视觉标准设计并实现前端界面。给出可直接粘贴的 CSS/HTML 令牌、组件配方与四套技术栈实现（原生 CSS+HTML、React+Tailwind、Vue/Svelte、SwiftUI 对照），并附一个可运行的风格检查器。以下情形使用：用户要求"macOS 风格 / macOS 27 / Liquid Glass / 苹果风格 / 类原生的 mac 界面"设计网页或组件；需要把 macOS 原生控件（侧边栏/工具栏/分段控件/开关/弹窗/菜单/HUD 材质）复刻到 Web；审查现有前端是否偏离 macOS 视觉规范。所有数值均来自 Apple macOS 27 UI Kit.sketch 与官方 tokens.json 实测，不是印象。
---

# macOS 27 UI design

Design and build front-end interfaces that follow Apple's macOS 27 **Liquid Glass** visual standard.

Everything in this package is **measured**, not remembered. The values come from `Apple macOS 27 UI Kit.sketch`
(4,688 symbols across 37 pages) and `apple-macos-27-ui-kit.tokens.json` (676 tokens), both of which were parsed
layer by layer. Where a number is a conventional approximation rather than a kit value, it says so.

---

## 1. When to use this

Use it when the request is any of:

- "make it look like macOS" / "macOS 27 style" / "Liquid Glass" / "Apple-like"
- a native-feeling desktop web app: sidebar + toolbar + content area
- porting a specific macOS control to the web — segmented control, switch, pop-up button, search field, HUD material
- reviewing an existing front end for macOS conformance

Do **not** use it for iOS/iPadOS layouts (different control sizes and no sidebar/toolbar split), for
Mac Catalyst, or when the user wants a macOS *wallpaper* aesthetic rather than macOS *app chrome*.

## 2. Read this section even if you read nothing else

These ten things account for most of the difference between "looks like macOS" and "looks like a Mac theme".

| # | Rule | The value |
|---|---|---|
| 1 | **Controls are small.** Web design instincts make everything ~40px tall. macOS at regular size is 24px. | `--mac-control-height-regular: 24px` |
| 2 | **Text saturates at 13px.** Enlarging a control past regular does not enlarge its label — it grows padding. | mini 10 · small 11 · regular 13 · large 13 · xlarge 13 |
| 3 | **Corners are continuous (squircles), not circular.** Every one of the kit's 5,395 corner definitions uses smoothing 0.6. | `border-radius: 6px;` + `@supports (corner-shape: superellipse(1.2))` |
| 4 | **Two surfaces, two appearance sets.** A control on the content area and the same control over glass are *different colours*. Never blend them — and select the set with the **container**, not the control. | `appearance.onContentArea.*` vs `appearance.onGlass.*`; put the control inside `.mac-glass` / `.mac-material` / `.mac-sidebar` / `.mac-menu` / `.mac-popover` / `.mac-tooltip` / `.mac-alert` / `.mac-notification` and the sheet re-points it — `references/02-color.md` §8.3 |
| 5 | **Translucency is a blur *plus* a layer stack.** Real Liquid Glass is a backdrop blur with a measured radius *and* 3–10 stacked low-alpha fills plus a multi-shadow rim. Either half alone is the tell. | `--mac-blur-*` + `glass.*` — see `references/01-foundations.md` |
| 6 | **Shadows are multi-layer and directional**, with *negative* spreads used as rims. | 2–8 per element; `shadow.*` |
| 7 | **Labels are an alpha ladder, not a set of greys.** Light is black at 85% down to 3%; dark is opaque `#FFFFFF` down to 3%. | `--mac-label-*` — see `references/02-color.md` |
| 8 | **The accent is system blue and there is one per window.** Destructive is system red, never the accent. | `#0088FF` light · `#0091FF` dark |
| 9 | **The focus ring is a two-part halo**, outside + inside. `outline: 2px solid blue` is wrong. | 3.5px `rgba(0,136,255,0.25)` outside + 1px `rgba(0,136,255,0.15)` inside |
| 10 | **Dark mode is authored, not inverted.** Several tokens move in ways inversion cannot produce. | every token has both themes; swap values, never filter |

## 3. Workflow

Follow this in order. Do not skip step 1 — an agent that starts writing CSS before choosing a surface
produces something that is half content-area and half glass, which is the most common failure.

### Step 1 — Classify the surface

Decide which of these the controls sit on. It changes their colours:

| Surface | What it is | Token branch |
|---|---|---|
| **Content area** | the plain window body | `appearance.onContentArea` |
| **Over glass** | anything on a translucent material — toolbars, popovers, HUD panels, the menu bar | `appearance.onGlass` |

The set is chosen by the **container**, not by the control: wrap the subtree in `.mac-glass`, `.mac-material`,
`.mac-sidebar`, `.mac-menu`, `.mac-popover`, `.mac-tooltip`, `.mac-alert` or `.mac-notification` and the sheet
re-points every control inside it. A translucent `<div>` you built yourself is not on that list and selects
nothing. The list, the properties it re-points and the two consequences (a hand-made surface opts out; `onGlass`
has three variants, not five) are in `references/02-color.md` §8.3.

Only two names on that list are containers and nothing else: `.mac-glass` and `.mac-material`. The other six
**are components that already choose their own set** — they appear in the list because they are also surfaces
you can put controls inside, not because a component needs one wrapped around it. Do not stack two of them:
`.mac-material` around `.mac-alert` applies the glass a second time, and the alert already ships the set it
needs. Measure both spellings before committing to a nesting.

A window can contain both, but a given control belongs to exactly one.

### Step 2 — Choose the window skeleton

Pick one of the four shells in `references/06-patterns.md`:

1. **Sidebar + toolbar + content** — the standard document/browser app
2. **Single-window utility** — no sidebar, toolbar only
3. **Panel / inspector** — a floating `surface.panel` with its own shadow
4. **Popover / menu** — anchored glass with a cartouche arrow

### Step 3 — Pull the tokens

Either drop in `assets/macos27.css` (all `--mac-*` custom properties, light + dark, media query *and*
`[data-theme]`), or read the values out of `assets/macos27.tokens.json`.

`tools/NAMING.md` is the authoritative custom-property registry. Use those names exactly.

**There are two ways to use a code example and they are not interchangeable.** Every snippet in
`references/05-components.md` and `references/06-patterns.md` carries its own `<style>` block so that it renders
on its own with nothing linked. Those blocks are for the **no-sheet** case only. If you linked
`assets/macos27.css` — which is what the paragraph above just told you to do — **copy the markup and the class
names, and ignore the block**: the sheet already ships every one of those declarations, and a local rule that
re-declares a sheet class silently overrides it.

### Step 4 — Build components

`references/05-components.md` has measured geometry plus paste-ready HTML/CSS for every control:

button (5 sizes × 5 variants × 4 states) · text field · search field · checkbox · radio · switch ·
segmented control · stepper · slider · progress · disclosure · pop-up / pulldown · combo box · menu ·
toolbar · sidebar row · window · panel · popover · tooltip · alert · notification

Each entry gives the size ladder, the radius ladder, per-state fills/borders/shadows, the label font and
padding, and the icon geometry.

Class names are frozen in `tools/NAMING.md` §12 and implemented by `assets/macos27.css` — `.mac-button`,
`.mac-checkbox`, `.mac-switch`, `.mac-sidebar-item`, `.mac-list-row`, `.mac-menu-item`, `.mac-titlebar`,
`.mac-alert`, `.mac-tabbar`. Use those spellings and nothing else; §12.2 lists the retired ones.

### Step 5 — Choose your stack

| Stack | Recipe |
|---|---|
| Plain CSS + HTML | `assets/recipes/vanilla.md` |
| React + Tailwind | `assets/recipes/react-tailwind.md` |
| Vue | `assets/recipes/vue.md` |
| Svelte | `assets/recipes/svelte.md` |
| SwiftUI (reference only) | `references/08-native-mapping.md` |

All four web recipes use the **same class names and the same token names**, so an agent switching between
them relearns nothing.

### Step 6 — Verify

```bash
python macos-27-ui-design/tools/check_style.py ./src
```

Paths are positional — pass files or directories. It reports violations as `MACnnn` codes with file and
line. `references/07-verification.md` maps every code to the rule it enforces and how to fix it. Exit code
is 1 when errors exist, so it drops straight into CI. `--self-test` checks the linter, `--list-codes`
prints the catalogue, `--json` gives machine-readable output.

## 4. Reference map

| Open this | When you need |
|---|---|
| `references/01-foundations.md` | the design philosophy, the two surfaces, glass and material stacks, depth, motion |
| `references/02-color.md` | every colour, the label ladder, the fill ramp, the 12 accents, dark-mode deltas |
| `references/03-typography.md` | the 11 text styles, weights, leading, when to use which style |
| `references/04-metrics.md` | the size ladders, radii, padding, hit targets, icon sizes, layout dimensions |
| `references/05-components.md` | per-component measured geometry + code |
| `references/06-patterns.md` | window shells, navigation, toolbars, sidebars, empty states, dialogs |
| `references/07-verification.md` | the `MACnnn` catalogue and the pre-ship checklist |
| `references/08-native-mapping.md` | SwiftUI/AppKit equivalents, and what the web genuinely cannot do |
| `tools/NAMING.md` | the authoritative `--mac-*` property registry |
| `assets/macos27.tokens.json` | the machine-readable source of truth |

## 5. Numbers you will need immediately

```
Control height     mini 16 · small 20 · regular 24 · large 28 · xlarge 36
Control font       10 · 11 · 13 · 13 · 13   (line-height 13 · 14 · 16 · 16 · 16)
Control padding-x  7 · 10 · 16 · 16 · 16
Radius, well       mini 4 · small 5 · regular 6 · large 7 · xlarge 9      (= height / 4)
Radius, button     mini 4 · small 5 · regular 6 · large pill · xlarge pill
Radius, fixed      menu 8 · tooltip 0 · group box 12 · window 16 · popover 20
                   notification 20 · alert 26 · pill 9999
Corner smoothing   0.6
Hit target min     24

Text (size / line-height)   LargeTitle 26/32 · Title1 22/26 · Title2 17/22 · Title3 15/20
                            Headline 13/16 · Body 13/16 · Callout 12/15
                            Subheadline 11/14 · Footnote 10/13 · Caption1 10/13 · Caption2 10/13
Leading             loose = line-height + 2 · tight = line-height − 2

Accent              #0088FF light · #0091FF dark        (system blue)
Destructive         #FF383C light · #FF4245 dark        (system red)
Window background   #FFFFFF light · #1E1E1E dark
Separator           rgba(60,60,67,0.29) light · rgba(255,255,255,0.29) dark
Label ladder        light: black at 85% · 50% · 25% · 10% · 5% · 3%
                    dark:  #FFFFFF (opaque) · white at 55% · 25% · 10% · 5% · 3%
Fill ramp           10% · 8% · 5% · 3% · 2%

Switch              w 36·44·54·64·80   h 16·20·24·28·36   knob inset 1.5·2·2·2·3
                    (knob w 21·26·32·38·47, travel = w − knob-w − 2×inset)

Progress bar        h 10 regular · 6 small; the empty state is a floor, not 0 —
                    0% still draws 10px (8px under --small), so give the fill a min-width

Backdrop blur       window / sidebar  100 light · 80 dark active · 70 dark inactive
                    toolbar 6 · menu 20 · menu-bar item 30 · popover 30
                    notification 15 light · 10 dark · scroll edge 6 (soft 100)
                    materials 20·30·40·50·60 — the ONLY unsourced blur family
```

## 6. Failure modes

These are the ones that actually happen. If you catch yourself doing one, stop.

| Symptom | What went wrong |
|---|---|
| everything is 40px tall and looks like a web app wearing a Mac coat | Rule 1 — you used web defaults. regular is 24px. |
| the toolbar looks like frosted plastic | Rule 5 — one `backdrop-filter: blur(20px)` instead of the fill+shadow stack |
| borders everywhere that should not have them | macOS controls are mostly *fill*, not *stroke*. A bordered look is a variant, not the default. |
| text is `#666`/`#999` | Rule 7 — labels are `rgba(0,0,0,α)`. `#666` is opaque and will not look right over glass. |
| the radius was inflated to "look smoother" | Rule 3 — the radius is measured. Smoothing comes from the corner shape, not a bigger number. |
| the same button looks right in the sidebar and wrong in the content area | Rule 4 — you used one appearance set for both surfaces. |
| dark mode looks like a photo negative | Rule 10 — dark values are authored per token. |
| an emoji or an SF Symbols codepoint used as an icon | Web cannot render SF Symbols. Use inline SVG on the grid in `references/05-components.md`. |
| the slider renders but its fill never moves | `--mac-slider-progress` is the one custom property the **page** writes; the sheet reads it and still accepts the older `--value`. A dead custom property looks exactly like a working one — drive it, then measure the pixels (the recipe is in `references/05-components.md` §7.1). |
| a button that should be pill-shaped has square corners | the radius came from a bare `pill` keyword instead of `var(--mac-radius-pill)`. A custom property is substituted as text, so the class of mistake is silent: nothing warns, the consumer just computes to `0`. |

## 7. Related

- `README.md` — installing and using this package
- `tools/CONTRACT.md` — contributor contract, if you are extending the package
- `tools/NAMING.md` — the `--mac-*` registry
