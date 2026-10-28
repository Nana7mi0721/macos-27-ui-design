# `--mac-*` naming registry

**Owner: Lead. Status: authoritative.** If you need a custom property that is not here, message the Lead
with the proposed name and the token path it comes from. Never introduce a second name for a value that
already has one, and never introduce a name that is not traceable to `assets/macos27.tokens.json`.

Every `color`, `typography` and `metric` value in this package has exactly one custom property.
The generated `assets/macos27.css` is the reference implementation of this registry.

---

## 1. The rule

```
--mac-<namespace>-[<family>-]<name>[-<variant>]
```

- namespaces: `color`, `text`, `space`, `radius`, `material`, `glass`, `shadow`, `motion`, `font`
- lower case, hyphen separated; a space or `/` in a token name becomes `-`
- no abbreviations invented for brevity, no size numbers in place of size words

## 2. Two tiers — and why

macOS appearance is authored per theme, so a component must **not** change its declarations between
light and dark. Therefore:

- **Tier 1 (semantic, theme-resolved).** One name, whose value is swapped inside the dark block.
  This is what 95% of the CSS uses. `--mac-label-primary` is `rgba(0,0,0,0.85)` in light and
  `rgba(255,255,255,0.85)` in dark.
- **Tier 2 (raw, theme in the name).** For the cases where you genuinely need one theme's value
  regardless of the active theme — over-glass accents, glass stacks, per-theme glows.
  `--mac-system-blue-light` / `--mac-system-blue-dark`.

Tier 1 names never end in `-light` or `-dark`. Tier 2 names always do.

---

## 3. `--mac-color-*` — Tier 1 (theme-resolved)

### Labels (the alpha ladder — never a set of greys)

| Property | Light | Dark | Token path |
|---|---|---|---|
| `--mac-label-primary` | `rgba(0,0,0,0.85)` | `#FFFFFF` | `color.label.*` |
| `--mac-label-secondary` | `rgba(0,0,0,0.50)` | `rgba(255,255,255,0.55)` | `color.label.*` |
| `--mac-label-tertiary` | `rgba(0,0,0,0.25)` | `rgba(255,255,255,0.25)` | `color.label.*` |
| `--mac-label-quaternary` | `rgba(0,0,0,0.10)` | `rgba(255,255,255,0.10)` | `color.label.*` |
| `--mac-label-quinary` | `rgba(0,0,0,0.05)` | `rgba(255,255,255,0.05)` | `color.label.*` |
| `--mac-label-seximal` | `rgba(0,0,0,0.03)` | `rgba(255,255,255,0.03)` | `color.label.*` |
| `--mac-label-on-accent` | `#FFFFFF` | `#FFFFFF` | `component.selectionLabel.*.selected-Primary` |

**Never take the ladder from `component.selectionLabel.*.default-*`.** That group's `Dark` branch repeats
the Light values verbatim (dark `default-Primary` is `rgba(0,0,0,0.85)` — black text on a dark surface).
The same defect is in Apple's source file (`Content Area.Dark.Fills['Default, 01 - Primary']` is
`#000000@0.85`, identical to Light), so it is upstream, not a build error. `color.label.*` is the
authoritative ladder and is what `assets/macos27.tokens.json` emits.

### Surface fills — the *other* thing called "Fills"

| Property | Light | Dark | Token path |
|---|---|---|---|
| `--mac-fill-primary` | `rgba(0,0,0,0.10)` | `rgba(255,255,255,0.10)` | `color.fill.*` |
| `--mac-fill-secondary` | `rgba(0,0,0,0.08)` | `rgba(255,255,255,0.08)` | `color.fill.*` |
| `--mac-fill-tertiary` | `rgba(0,0,0,0.05)` | `rgba(255,255,255,0.05)` | `color.fill.*` |
| `--mac-fill-quaternary` | `rgba(0,0,0,0.03)` | `rgba(255,255,255,0.03)` | `color.fill.*` |
| `--mac-fill-quinary` | `rgba(0,0,0,0.02)` | `rgba(255,255,255,0.02)` | `color.fill.*` |

### Surfaces and lines

| Property | Light | Dark | Token path |
|---|---|---|---|
| `--mac-window-bg` | `#FFFFFF` | `#1E1E1E` | `color.background.window` |
| `--mac-sidebar-bg` | `rgba(250,250,250,0.80)` | `rgba(12,12,12,0.85)` | `color.background.sidebar` |
| `--mac-sidebar-bg-inactive` | `#F4F4F4` | `rgba(46,46,46,0.85)` | `color.background.sidebar` |
| `--mac-sidebar-selected-bg` | `color-mix(in srgb, black 11%, transparent)` | `color-mix(in srgb, white 11%, transparent)` | Measured from `Sidebars/*/*/*/*/Background` — the kit carries **no** token for the row selection. Published composed because the literal `rgba(0,0,0,0.11)` trips `MAC001` at delta 3/255 against `color.label.light.quaternary`; `color-mix()` needs Chrome/Edge 111+, Safari 16.2+, Firefox 113+. See `references/05-components.md` §8.3. |
| `--mac-panel-bg` | `#FFFFFF` | `#1E1E1E` | `surface.panel` |
| `--mac-separator` | `rgba(60,60,67,0.29)` | `rgba(255,255,255,0.29)` | `color.separator.*` |

### Accent and accents

| Property | Light | Dark | Token path |
|---|---|---|---|
| `--mac-accent` | `#0088FF` | `#0091FF` | `color.system.blue` |
| `--mac-destructive` | `#FF383C` | `#FF4245` | `color.system.red` |
| `--mac-red` … `--mac-brown` | see tokens | see tokens | `color.system.<name>` |

The twelve accent families are named exactly: `red orange yellow green mint teal cyan blue indigo
purple pink brown`. Accent **fills** (not text) also have the vibrant variants:
`--mac-accent-vibrant`, `--mac-<family>-vibrant`.

## 4. Tier 2 — raw per-theme values

| Pattern | Example | Token path |
|---|---|---|
| `--mac-system-<family>-<theme>` | `--mac-system-blue-dark` | `color.system.<family>.<theme>` |
| `--mac-glass-<theme>-<surface>-fill-<n>` | `--mac-glass-light-regular-small-fill-1` | `glass.<theme>.*` |
| `--mac-glass-<theme>-<surface>-shadow-<n>` | `--mac-glass-dark-menus-shadow-3` | `glass.<theme>.*` |
| `--mac-material-<theme>-<weight>` | `--mac-material-light-regular` | `material.<theme>.*` |
| `--mac-shadow-<surface>-<theme>` | `--mac-shadow-window-active-light` | `shadow.*.*` |

`<theme>` is `light` or `dark`. `<surface>` is lower-cased with spaces to hyphens
(`Regular - Small` → `regular-small`). Glass fill/shadow indices are 1-based and follow token order.

## 5. `--mac-text-*`

Every one of the eleven text styles gets the same four properties:

```
--mac-text-body-size        -> typography.body.fontSize
--mac-text-body-line        -> typography.body.lineHeight
--mac-text-body-weight      -> typography.body.weight
--mac-text-body-weight-em   -> typography.body.weightEmphasized
```

Style names: `large-title title1 title2 title3 headline body callout subheadline footnote caption1 caption2`.
Leading variants are compositional, not separate properties: `calc(var(--mac-text-body-line) + 2px)` loose,
`- 2px` tight.

```
--mac-font-sans      -> typography.<any>.fontStack
--mac-weight-regular | -medium | -semibold | -bold | -heavy  -> metric.fontWeight.*
```

## 6. `--mac-*` metrics

```
--mac-control-height-{mini|small|regular|large|xlarge}
--mac-control-font-{mini|small|regular|large|xlarge}
--mac-control-line-{mini|small|regular|large|xlarge}
--mac-control-pad-x-{mini|small|regular|large|xlarge}
--mac-hit-target-min                      24

--mac-radius-control-{mini|small|regular|large|xlarge}    wells: text fields, steppers, search
--mac-radius-button-{mini|small|regular|large|xlarge}     large and xlarge are pill
--mac-radius-well-{mini|small|regular|large|xlarge}       combo box inner well
--mac-radius-checkbox-{mini|small|regular|large|xlarge}
--mac-radius-menu | -tooltip | -group-box | -window | -popover | -notification | -alert | -pill
--mac-radius-sidebar-row                  8, measured from the selected row's Background

--mac-checkbox-row-{mini|small|regular|large|xlarge}
--mac-checkbox-box                        16

--mac-switch-w-{mini|small|regular|large|xlarge}          36 44 54 64 80
--mac-switch-h-{mini|small|regular|large|xlarge}          16 20 24 28 36
--mac-switch-knob-w-{mini|small|regular|large|xlarge}     21 26 32 38 47
--mac-switch-knob-h-{mini|small|regular|large|xlarge}     13 16 20 24 30
--mac-switch-knob-inset-{mini|small|regular|large|xlarge} 1.5 2 2 2 3
--mac-switch-knob-travel-{mini|small|regular|large|xlarge} 12 14 18 22 27

--mac-progress-bar-small | -bar-regular | -spinner-small | -spinner-regular
--mac-progress-floor-small                8   (the 0% floor of a determinate bar)
--mac-progress-floor-regular             10
--mac-corner-smoothing                    0.6
```

The switch numbers were re-measured from the `Toggles - Switches` symbolMasters and are the *drawn*
geometry: the switch is `--mac-switch-w` x `--mac-switch-h`, the knob is a rectangle inset from the edge,
and `travel = w - knob-w - 2 * inset`. The kit also contains a nested library `Knob` symbol sized
33x20 / 40x26 / 50x31 / 59x37 / 73x46 that the switches embed; it is a **padded asset that overflows the
switch frame** (at regular it sits at x=-7, y=-3.5 while the drawn knob is 32x20 at x=2). It is not a track
and no property exposes it. An earlier revision of this registry and of `metric.toggle` in the token file
called those numbers `switchTrackWidth`/`switchTrackHeight`; that was wrong and has been replaced.

The two `--mac-progress-floor-*` values are additional widths the token file does not carry. A determinate
bar at 0% is not empty: the kit draws a pill the height of the bar, and at 2 Sm that is 8px where the bar
itself is 6px, so the small floor is not the small bar size. The track fill (`#000000@0.06` Light,
`#FFFFFF@0.08` Dark) and its 0.5px inner ring exist in no token leaf either, so the sheet writes them as
measured `light-dark()` literals under a `MAC001` pragma. The progress track is deliberately **not**
glass-aware, because the kit measures no over-glass progress track — do not synthesise one by analogy with
the slider's `--mac-track-glass-*` mirrors.

## 7. `--mac-motion-*`

```
--mac-duration-{instant|fast|base|slow|panel}
--mac-ease-{standard|out|spring}
```

These are marked `derived` in the token file: the kit does not specify timings, so they are a
conventional set. Anything you write that uses them must say so in a comment.

---

## 8. Composed names

Some source values cannot be consumed one property at a time. A glass rim is 7 to 13 shadow layers that
must be applied as a *single* `box-shadow` list; an over-glass button fill is a two-stop stack that must
be applied as a *single* `background`. Those get a **composed** property, whose value is the finished
CSS fragment, plus indexed properties for the individual stops.

Composed names are Tier 1 (no theme suffix) whenever the stack differs per theme, because that is exactly
the case where the value has to swap in the dark block.

### 8.1 Glass and material surfaces

| Property | Token path |
|---|---|
| `--mac-glass-<surface>-bg` | `glass.*.*.<surface>` fills, composited top-most first |
| `--mac-glass-<surface>-shadow` | `glass.*.*.<surface>` shadows, as one `box-shadow` list |
| `--mac-material-<theme>-<weight>` | `material.<theme>.<weight>` |

`<surface>` ∈ `dock`, `menus`, `notification`, `regular-small`, `regular-small-inactive`,
`regular-small-tinted`, `regular-medium`, `regular-large` (source names with spaces/case folded to
lower-case hyphens). The Tier 2 indexed forms `--mac-glass-<theme>-<surface>-fill-<n>` and
`--mac-glass-<theme>-<surface>-shadow-<n>` remain available; `<n>` is 1-based in token order and the
shadow index is 1-based in *render* order (first listed = first in the `box-shadow` list).

### 8.2 Shadows

| Property | Meaning |
|---|---|
| `--mac-shadow-<surface>-<theme>` | Tier 2, e.g. `--mac-shadow-window-active-light` |
| `--mac-shadow-<surface>` | Tier 1 composed, e.g. `--mac-shadow-window-active` |

`<surface>` ∈ `window-active`, `window-inactive`, `panel`. Components use the Tier 1 form so they carry
no theme branch of their own.

### 8.3 Control appearance

```
--mac-on-content-<variant>-<state>-bg      --mac-on-glass-<variant>-<state>-bg
--mac-on-content-<variant>-<state>-border  --mac-on-glass-<variant>-<state>-border
--mac-on-content-<variant>-<state>-shadow  --mac-on-glass-<variant>-<state>-shadow
```

- `-bg` holds the **whole** background layer list, top-most layer first, ready to assign to `background:`.
- `-bg-<n>` holds stop *n* on its own (1-based, in token order = bottom-first). `-bg-1` is the base.
- `-border` and `-shadow` exist only where the tokens define them; do not invent an empty one.

`<variant>` ∈ `bordered`, `tinted`, `destructive-bordered`, `prominent`, `destructive-prominent`.
`<state>` ∈ `idle`, `hover`, `clicked`, `disabled`, `focus`.

**`onGlass` has only three variants** — `bordered`, `prominent`, `destructive-prominent`. There is no
over-glass definition for `tinted` or `destructive-bordered` in the kit. If you need one, that is a new
design decision and must be labelled as such, not looked up.

### 8.4 The rest of the control surface

`controlAppearance` in §8.3 covers the five *button* variants. Four more token groups drive the remaining
controls and follow the same shape: a `-bg` that holds the finished layer list, indexed `-bg-<n>` stops, and
`-border` / `-shadow` only where the tokens define one.

| Property | Token path |
|---|---|
| `--mac-control-{on\|off}-{idle\|clicked\|disabled}` | `appearance.<surface>.<theme>.Controls['Active, On, NN - State']` / `['Active, Off, …']` |
| `--mac-control-{on\|off}-inactive{,\|-clicked,\|-disabled}` | the same group's `Inactive, On/Off, …` rows |
| `--mac-input-bg-{idle\|disabled}` , `--mac-input-border-{idle\|disabled}` | `component.inputField.<theme>` |
| `--mac-track-{filled\|unfilled}-{idle\|clicked\|disabled}` | `component.track.<theme>` |
| `--mac-track-inactive-{filled\|unfilled}-idle` | `component.track.<theme>.inactiveFilledIdle` / `.inactiveUnfilledIdle` |
| `--mac-track-tick-mark` , `-center` , `-disabled` | `component.track.<theme>.tickMark*` |
| `--mac-knob-bg-{idle\|disabled}` , `--mac-knob-shadow-idle` | `component.knobToggle.<theme>` |
| `--mac-knob-glow-clicked` , `--mac-knob-shadow-clicked` | `component.knobToggle.<theme>.clickedGlow` / `.clickedShadow` |
| `--mac-slider-knob-bg` , `--mac-slider-knob-shadow` | `component.knobSlider.<theme>.idle` **— Dark is a fallback, see below** |
| `--mac-segmented-on-bg-{idle\|clicked\|disabled}` | `component.segmentedControl.<theme>` |
| `--mac-segmented-track-bg` | the segmented container fill; `var(--mac-fill-secondary)` |

Over-glass mirrors take `-glass-` after the family: `--mac-control-glass-off-idle`,
`--mac-track-glass-filled-idle`, `--mac-segmented-glass-on-bg-idle`. Only the states the kit defines exist
on the glass side — do not synthesise the missing ones.

`--mac-control-*` is the *tick/selection* fill inside a checkbox, radio or switch track. It is **not**
`--mac-on-content-*`, which is a button body. Both may appear on screen in the same window; they are
different values and getting them backwards is visible.

`--mac-slider-knob-*` is the one property in this section whose **Dark value is a fallback, not a source
value**. The kit defines `Knobs - Sliders` under `Content Area / Light` only — there is no Dark branch and
no Over-Glass branch in the source at all. The Dark entry reuses the measured Light knob (white fill plus a
`y1 blur5 rgba(0,0,0,0.1)` shadow), which is what macOS draws in both themes, and carries a `$note` saying
so. Repeat that framing wherever the value is published.

Two names in this section are **written by the page, not by the sheet**: `--mac-slider-progress` (a
`<length-percentage>` for the filled part of a slider) and `--value` on `.mac-progress` (the same, for a
progress bar). Both have defaults, so a control renders before the page sets anything. The slider also
still honours the earlier `--value` spelling — the sheet reads
`var(--mac-slider-progress, var(--value, 50%))` — because `assets/demo.html` and the recipes were written
with it; new code should use `--mac-slider-progress`. This is the one knob whose wrong name fails
*silently*: a slider whose fill never moves is indistinguishable from a slider that is simply at its
default, so it photographs perfectly while being dead. Drive it and then look at it.

## 9. Additional families

| Property | Notes |
|---|---|
| `--mac-label-vibrant-<stop>`, `--mac-fill-vibrant-<stop>` | `<stop>` ∈ primary…quinary. **Five stops**: the vibrant ladders have no `seximal`. |
| `--mac-label-on-accent-<stop>` | `<stop>` ∈ primary…seximal. White alphas; `--mac-label-on-accent` is `primary`. |
| `--mac-material-<weight>` | Tier 1 composed, `ultra-thin thin regular thick ultra-thick`. Tier 2 keeps the theme in the name (§4). |
| `--mac-glyph-{neutral\|neutral-disabled\|primary\|colored}`, `--mac-glyph-colored-shadow` | `global.glyph.<theme>`. Icon tinting; `neutral` is the passive case, `primary` the selected one. |
| `--mac-focus-ring-{outer\|inner}`, `--mac-focus-ring-width-{outer\|inner}` | `global.focusRing`. Declared **once**, outside the theme blocks — focus is theme-independent. |
| `--mac-color-area-outline`, `--mac-color-area-outline-width` | `global.colorAreaOutline`. |
| `--mac-window-border-color`, `--mac-panel-border-color` | `surface.window` / `surface.panel` borders. Transparent in Light, `rgba(255,255,255,0.2)` in Dark. |
| `--mac-space-<n>` | `4 6 8 10 12 16 20 24 32 40`. Derived from the kit, not a token group — see `references/04-metrics.md`. |
| `--mac-blur-<surface>` | see the table below |
| `--mac-radius-panel` | Panel/menu-bar radius. `surface.panel.*` |
| `--mac-font-mono` | Monospace stack for code and numeric columns. Not a kit token; conventional. |
| `--mac-control-height`, `--mac-control-font`, `--mac-control-line`, `--mac-control-pad-x` | **Composed aliases** to the `regular` rung. A density class reassigns these four to another rung so components never name a size. |

### 9.1 Backdrop blur

The kit *does* record backdrop blur radii — as Sketch layer blurs of type 3 and 4 (type 0 is a Gaussian
glow on the slider and switch knobs, and is not a backdrop). These are `backdrop-filter: blur(<n>px)`.

| Property | Light | Dark | Where it was measured |
|---|---|---|---|
| `--mac-blur-window` | 100 | 80 | `Windows/*/BG` on the toolbar window variants; also the sidebar pane |
| `--mac-blur-window-inactive` | 100 | 70 | the same layer on `…/Inactive` |
| `--mac-blur-sidebar` | 100 | 80 | `Windows/*/Window BG (with Sidebar)/*/Left Pane` |
| `--mac-blur-sidebar-inactive` | 100 | 70 | the same layer on `…/Inactive` |
| `--mac-blur-toolbar` | 6 | 6 | `Windows/*/…/Navigation` — the band inside a unified toolbar |
| `--mac-blur-menu` | 20 | 20 | `Menus/*/Examples/*/Menu` and `/Submenu` |
| `--mac-blur-menu-bar-item` | 30 | 30 | `Menu Bar and Dock/Item/*/Selected/Selection` |
| `--mac-blur-popover` | 30 | 30 | `Popovers/*/*/Popover` |
| `--mac-blur-notification` | 15 | 10 | `Notifications/*/Stacked/BG` |
| `--mac-blur-scroll-edge` | 6 | 6 | `Kit/Scroll Edge Effect/* - Hard` |
| `--mac-blur-scroll-edge-soft` | 100 | 100 | `Kit/Scroll Edge Effect/Top - Soft (no text)` |
| `--mac-blur-material-<weight>` | 20 · 30 · 40 · 50 · 60 | same | **APPROXIMATION** — see below |

`--mac-blur-material-ultra-thin|thin|regular|thick|ultra-thick` is the one blur family that is **not**
sourced: the Materials group records fill alphas (0.38 → 0.88) and no radius, and no layer anywhere in the
kit carries a material blur. The values are monotonic with the measured alphas and must be labelled an
approximation in anything that repeats them, exactly like `--mac-motion-*`.

## 10. Stack order — the one interpretive rule

Token fill arrays and Sketch `style.fills` are both **bottom-first**: index 0 is the base layer, the last
entry is the top-most. CSS `background` and `box-shadow` lists are the opposite — first listed is painted
on top. **The generator therefore reverses every fill and shadow array.** This was verified against cases
where the order is not a matter of taste:

- `Content Area.Light['02 - Bordered Tinted']['01 - Idle']` = `[#0088FF, #000000@0.10]`. The measured
  symbol draws `BG` as `#0088FF + #000000@0.1` with a `#0088FF` label — the black must be the veil *over*
  the accent, or the description is impossible.
- `Content Area.Light['04 - Prominent (Default)']['03 - Clicked']` = `[blue-vibrant, #000000@0.10]`. Pressed
  promiment buttons are *darker* than idle; black on top is the only reading that darkens.
- `Liquid Glass.Light.Dock` = `[#4D4D4D@0.3, #1A1A1A@0.1, #FFFFFF@0.08]` — a grey wash, a darkener, and a
  white sheen last. Reversed, the 8% sheen would be invisible under a 30% grey.
- `Liquid Glass.Dark['Regular - Large']` = `[…, #1A1A1A@1]` and `Liquid Glass.Light['Regular - Large']` =
  `[#FFFFFF@0.7, #BFBFBF@0.1]` are non-discriminating in the *result* but consistent with the rule.

Sketch `blendMode` integers have no documented CSS mapping and are **not** translated; every layer
composites as normal/source-over. That is a deliberate, stated approximation.

## 11. Adding a name

1. It must map to a path that exists in `assets/macos27.tokens.json`, or be an explicitly derived
   non-colour value with a comment saying so.
2. It must follow the rule in §1.
3. It must be reported to the Lead so this file stays complete.

## 12. Component class names

`--mac-*` is one vocabulary; class names are the other, and until now two of them existed.
**`assets/macos27.css` is the only source of class names.** Every example in `references/`, every recipe
and `assets/demo.html` uses the spellings in the table below, and nothing else.

Shape: `.mac-<component>` for the block, `.mac-<component>__<element>` for a part, `--<modifier>` for a
variant, all lowercase kebab. A modifier never carries a size or state that the metric ladder already
names (`--regular` is the default and is never written).

### 12.1 The canonical list

| Component | Classes |
|---|---|
| Button | `.mac-button`, `--prominent`, `--tinted`, `--destructive`, `--borderless`, `--popup`, `--pulldown`, `--toggle`, `--mini`, `--small`, `--large`, `--xlarge` |
| Pop-up / pulldown | `.mac-popup`, `.mac-pulldown` (both extend `.mac-button--popup` / `--pulldown`) |
| Combo box | `.mac-combo`, `.mac-combo__field`, `.mac-combo__well` |
| Disclosure button | `.mac-disclosure` |
| Text field | `.mac-input`, `.mac-input-wrap`, `.mac-input__adornment` |
| Search field | `.mac-search-wrap`, `.mac-search`, `.mac-search__icon`, `.mac-search__clear` |
| Checkbox | `.mac-checkbox`, `.mac-checkbox__box` |
| Radio button | `.mac-radio`, `.mac-radio__box` |
| Switch | `.mac-switch-wrap`, `.mac-switch`, `--on`, `--mini`, `--small`, `--large`, `--xlarge`, `.mac-switch__knob` |
| Segmented control | `.mac-segmented`, `.mac-segmented__item`, `.mac-segmented__item--selected` |
| Slider | `.mac-slider`, `.mac-slider__input`, `.mac-slider__knob`. The filled part is the page's `--mac-slider-progress` (§8.4). |
| Stepper | `.mac-stepper`, `--bare`, `.mac-stepper__field`, `.mac-stepper__buttons`, `.mac-stepper__button`, `.mac-stepper__button--down`. The default is the composite row (`__field` + `__buttons`, 84px at regular); `--bare` is the kit's standalone 20×24 two-half column with no field — round its left side and draw its own left border |
| Progress | `.mac-progress`, `--small`, `--indeterminate`, `.mac-progress__bar`, `.mac-progress__fill` |
| Spinner | `.mac-spinner`, `--regular` |
| Menu | `.mac-menu`, `.mac-menu__header`, `.mac-menu__separator`, `.mac-menu-item`, `.mac-menu-item--destructive`, `.mac-menu-item__check`, `.mac-menu-item__label`, `.mac-menu-item__shortcut` |
| Toolbar | `.mac-toolbar`, `--glass`, `.mac-toolbar__item`, `.mac-toolbar__separator`, `.mac-toolbar__spacer` |
| Sidebar | `.mac-sidebar`, `.mac-sidebar__header`, `.mac-sidebar-item`, `--selected`, `.mac-sidebar-item__icon`, `.mac-sidebar-item__label`, `.mac-sidebar-item__detail` |
| List / table | `.mac-list`, `.mac-list-row`, `--selected`, `.mac-list-row__title`, `.mac-list-row__detail` |
| Popover | `.mac-popover`, `--panel`, `.mac-popover__arrow`, `.mac-popover__title`, `.mac-popover__row`, `.mac-popover__value`, `.mac-popover__buttons`. The default is the measured glass pair (`glass."Regular - Medium"` fill, `Regular - Large` shadow, 30px blur, no hairline); `--panel` is an opt-in opaque card (`--mac-panel-bg` + `--mac-shadow-panel` + a 1px `--mac-panel-border-color`, no blur). The panel restores the content-area appearance set for its controls, so it does not blend the two sets however deeply it is nested. |
| Tooltip | `.mac-tooltip` |
| Alert | `.mac-alert`, `.mac-alert__icon`, `.mac-alert__title`, `.mac-alert__body`, `.mac-alert__buttons`, `.mac-alert__button` |
| Sheet | `.mac-sheet-scrim` |
| Notification | `.mac-notification`, `.mac-notification__icon`, `.mac-notification__title`, `.mac-notification__time` |
| Tab bar | `.mac-tabbar`, `.mac-tabbar__tab`, `.mac-tabbar__tab--selected` |
| Colour well | `.mac-color-well`, `.mac-color-well__swatch` |
| Group box | `.mac-group-box` |
| Scrollbar | `.mac-scroll` |
| Window | `.mac-window`, `--inactive`, `--panel`, `.mac-window__body`, `.mac-window__traffic`, `.mac-window__light`, `.mac-window__light--close`, `--minimize`, `--expand` |
| Titlebar | `.mac-titlebar`, `.mac-titlebar__leading`, `.mac-titlebar__title`, `.mac-titlebar__subtitle`, `.mac-titlebar__trailing` |
| Content | `.mac-content`, `.mac-content__section-title` |
| Separator | `.mac-separator`, `--vertical` |
| Material | `.mac-material`, `--ultra-thin`, `--thin`, `--thick`, `--ultra-thick` |
| Glass | `.mac-glass`, `--small`, `--small-inactive`, `--small-tinted`, `--large`, `--dock`, `--menus`, `--notification` |
| Text | `.mac-text-large-title`, `.mac-text-title1`, `.mac-text-title2`, `.mac-text-title3`, `.mac-text-headline`, `.mac-text-body`, `.mac-text-callout`, `.mac-text-subheadline`, `.mac-text-footnote`, `.mac-text-caption1`, `.mac-text-caption2` — one block per style in the §5 ladder, each setting `font-size`, `line-height`, `font-weight` and `letter-spacing` from `--mac-text-<style>-*`. A style block **and** its parent are typed; it never inherits from a host element. Modifiers `.mac-text--em` (emphasized weight), `.mac-text--loose` (`+2px` line), `.mac-text--tight` (`-2px` line). A class name here is a class, not a custom property — `.mac-text-body` and `--mac-text-body-size` are different namespaces and both exist |
| Utilities | `.mac-focus-ring`, `.mac-icon`, `.mac-icon--sm`, `.mac-icon--xs`, `.mac-hidden`, `.mac-adornment`, `.mac-tabular` |

### 12.2 Retired spellings — never write these

These appeared in early drafts. They are aliases of nothing; a stylesheet that uses them will not match
the shipped CSS.

| Retired | Canonical |
|---|---|
| `.mac-btn`, `.mac-btn--*` | `.mac-button`, `.mac-button--*` |
| `.mac-check`, `.mac-check__box` | `.mac-checkbox`, `.mac-checkbox__box` |
| `.mac-check--radio` | `.mac-radio` |
| `.mac-field`, `.mac-field__input` | `.mac-input-wrap`, `.mac-input` |
| `.mac-search__input` | `.mac-search` |
| `.mac-stepper__half` | `.mac-stepper__button` |
| `.mac-switch__track`, `.mac-switch__pill` | `.mac-switch` (the block **is** the pill) |
| `.mac-sidebar__row`, `--selected` | `.mac-sidebar-item`, `--selected` |
| `.mac-sidebar__title` | `.mac-sidebar__header` (a sidebar's own title; `.mac-content__section-title` is a heading **inside** the content area, which is a different thing at a different size) |
| `.mac-sidebar__detail` | `.mac-sidebar-item__detail` |
| `.mac-list__row`, `--selected` | `.mac-list-row`, `--selected` |
| `.mac-list__name`, `.mac-list__meta` | `.mac-list-row__title`, `.mac-list-row__detail` |
| `.mac-menu__item`, `--destructive` | `.mac-menu-item`, `--destructive` |
| `.mac-menu__check`, `.mac-menu__shortcut` | `.mac-menu-item__check`, `.mac-menu-item__shortcut` |
| `.mac-menu__label` | `.mac-menu-item__label` (a menu **item**'s label is a part of the item, not of the menu) |
| `.mac-window__titlebar`, `.mac-window__title` | `.mac-titlebar`, `.mac-titlebar__title` |
| `.mac-window__subtitle` | `.mac-titlebar__subtitle` |
| `.mac-window__name` | `.mac-titlebar__title` |
| `.mac-alert__btn` | `.mac-alert__button` |
| `.mac-icon-sm`, `.mac-icon-xs` | `.mac-icon--sm`, `.mac-icon--xs` |
| `--mac-switch-control-*`, `--mac-switch-track-*` | §6 `--mac-switch-*` |
| `--mac-glass-<surface>-fill` (Tier 1) | `--mac-glass-<surface>-bg` |
| `--mac-button-<variant>-bg-<state>` | `--mac-on-content-<variant>-<state>-bg` |

### 12.3 Adding a class

A new **component** class is a Lead decision, not a local one: it must be added to `assets/macos27.css`,
to the table above, and to the `mac-*` component layer in `assets/tailwind.preset.js` in the same change.
`tools/check_style.py` does not police class names, so this table is the only enforcement.

**The one carve-out — composition classes.** `references/06-patterns.md` is a cookbook, and a pattern is a
whole screen: window shell, pane split, empty state, sheet host. Those names (`.mac-window__panes`,
`.mac-row`, `.mac-inspector`, `.mac-sheet`, `.mac-sheet-host`, `.mac-empty`, `.mac-onboarding*`) are
**not** component-layer API and are deliberately absent from `assets/macos27.css`.
Each pattern ships its own `<style>` block that defines every one of them, so the pattern renders as
written. The rules for a composition class:

1. It must be defined inside the same `<style>` block as the markup that uses it. A doc that uses a
   composition class it does not define is a bug.
2. It must not shadow a §12.1 name. If a composition rule needs to restyle a component, target the
   component class from the pattern's own scope rather than redefining it.
3. It still obeys `tools/check_style.py`. The linter cannot tell a composition class from a component
   class, and it should not try.
4. It is never added to `assets/tailwind.preset.js` — it is not part of the shipped vocabulary.

A name reaches `assets/macos27.css` only when it appears in the §12.1 table. When in doubt, a class
belongs in the cookbook's local `<style>` block, not in the shipped sheet.
