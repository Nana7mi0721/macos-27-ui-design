# Components

Every control, container and piece of window chrome in the macOS 27 ("Liquid Glass") kit: measured anatomy, the appearance values for every state on both surfaces, the custom properties it consumes and paste-ready HTML + CSS. Read it when you know *what* to build and need the exact box, fill stack and label colour. It does not define the colour ramp ([`./02-color.md`](./02-color.md)), the type styles ([`./03-typography.md`](./03-typography.md)) or the scales ([`./04-metrics.md`](./04-metrics.md)); it consumes them and may state their values, never redefine them. Every number resolves to [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json), which wins any disagreement.

## Contents
- [1. How to read this file](#1-how-to-read-this-file) · [2. The two surfaces](#2-the-two-surfaces) · [3. Icons on a fixed grid](#3-icons-on-a-fixed-grid) · [4. The component ladder](#4-the-component-ladder)
- [5. Input and command controls](#5-input-and-command-controls) — button (all variants), toggle, pop-up, pulldown, combo box, disclosure, text field, search field
- [6. Selection controls](#6-selection-controls) — checkbox, radio button, switch, segmented control
- [7. Value controls](#7-value-controls) — slider, stepper, progress indicator
- [8. Menus, toolbar, sidebar, list](#8-menus-toolbar-sidebar-list) — menu and menu item, toolbar and toolbar item, sidebar row, list and table row
- [9. Containers and chrome](#9-containers-and-chrome) — popover, tooltip, alert, notification, window chrome, scrollbar, group box, colour well, tab bar

## 1. How to read this file
Each component has four parts: **Anatomy** (the measured box), **Appearance** (fill, border and shadow per state per surface, as token paths), **Consumes** (the `--mac-*` properties its CSS may use) and **Example** (paste-ready HTML + CSS). House rules for every example:
- Every length is `px`. macOS points and CSS px are the same unit at 1x.
- Every tokenised declaration uses the custom property, with the measured literal in a trailing comment so you can diff the CSS against the kit without opening the token file.
- No example declares a light or dark value. Theme switching happens once at the root by redefining the Tier 1 properties — see [`./01-foundations.md`](./01-foundations.md).
- `--mac-duration-*` and `--mac-ease-*` are marked `derived`: the kit encodes no timings, so a comment says so at every use.
- Each `var()` names a property from [`../tools/NAMING.md`](../tools/NAMING.md). Where a measured value has no registered property, the example carries the literal and names the token it came from.
- The examples inherit height, font, radius and the focus ring from the base sheet below, so a block you copy is complete once that sheet is on the page.
- Every example also carries its own `<style>` block so that it renders standalone. That block is the no-sheet case, not a second source of truth: if you linked [`../assets/macos27.css`](../assets/macos27.css) — which is what [`../SKILL.md`](../SKILL.md) step 3 tells you to do — the block is redundant, so copy the markup and the class names and let the sheet supply the values. The sheet is authoritative for every value and wins any disagreement.
- The sheet ships the reset that makes the `hidden` attribute work: `[hidden] { display: none !important; }` opens the sheet's reset region ([`../assets/macos27.css`](../assets/macos27.css), the first rule under the sheet's `--- Reset (macOS-scoped) ---` banner), because a class selector ties with the attribute selector on specificity and the later rule wins. With the sheet linked you need nothing extra for `.mac-popover`, `.mac-sheet-scrim` or any other class that declares `display`; `.mac-hidden` below is for a control you are hiding behind a drawn one. The same region neutralises heading metrics — `h1` … `h6 { margin: 0; font-size: inherit; font-weight: inherit; line-height: inherit }` — because the UA's `1.5em` heading size is relative to whatever font-size the enclosing component sets: an `<h2>` inside a 13px popover rendered at 19.5px and pushed the row below it out of the popover.

```css
/* Base sheet: load once. Sizes and radii come from the metric ladder, text from the type scale. */
:root { --mac-control-font-regular: 13px; --mac-control-line-regular: 16px; --mac-control-pad-x-mini: 7px; --mac-control-pad-x-small: 10px; --mac-control-pad-x-regular: 16px; --mac-font-sans: "SF Pro Text", "SF Pro Display", -apple-system, BlinkMacSystemFont, "Helvetica Neue", system-ui, sans-serif; }
.mac-button, .mac-input, .mac-search, .mac-combo__field, .mac-checkbox, .mac-switch, .mac-segmented__item, .mac-disclosure, .mac-stepper__button, .mac-toolbar__item, .mac-sidebar-item, .mac-list-row, .mac-tabbar__tab { font-family: var(--mac-font-sans); font-size: var(--mac-control-font-regular); line-height: var(--mac-control-line-regular); color: var(--mac-label-primary); box-sizing: border-box; transition: background var(--mac-duration-fast) var(--mac-ease-standard); }  /* derived timing */
.mac-button:focus-visible, .mac-input:focus, .mac-search:focus-within, .mac-checkbox input:focus-visible + .mac-checkbox__box, .mac-switch:has(input:focus-visible), .mac-segmented__item:focus-visible, .mac-disclosure:focus-visible, .mac-toolbar__item:focus-visible, .mac-sidebar-item:focus-visible, .mac-list-row:focus-visible, .mac-color-well:focus-visible, .mac-tabbar__tab:focus-visible { outline: none; box-shadow: 0 0 0 3.5px rgba(0, 136, 255, 0.25), 0 0 0 1px rgba(0, 136, 255, 0.15); }  /* global.focusRing */
.mac-icon { display: inline-block; flex: none; vertical-align: -0.22em; }  /* centres a 16px box on 13px/16px text */
.mac-icon--sm { transform: scale(0.85); }  /* small */
.mac-icon--xs { transform: scale(0.7); }   /* mini */
.mac-hidden { position: absolute; opacity: 0; pointer-events: none; }  /* a real input behind a drawn control */
.mac-adornment { position: absolute; top: 50%; width: 16px; height: 16px; margin-top: -8px; color: var(--mac-label-secondary); }
```

## 2. The two surfaces
The kit draws every control twice: `appearance.onContentArea` for a control on an opaque content surface, `appearance.onGlass` for the same control on a vibrant one (toolbar band, sidebar, popover, menu). They are two complete trees, not one tree with an alpha tweak.

| | Content Area | Over-glass |
|---|---|---|
| Token path | `appearance.onContentArea.<theme>` | `appearance.onGlass.<theme>` |
| Bordered button, light idle | `rgba(0,0,0,0.08)` | `rgba(0,0,0,0.12)` + `rgba(0,0,0,0.07)` |
| Bordered button, dark idle | `rgba(255,255,255,0.07)` | `rgba(255,255,255,0.12)` + `rgba(255,255,255,0.05)` |
| Prominent button, light idle | `#0088FF` | `#0078F0` |
| Prominent button, dark idle | `#0091FF` | `#0A99FF` |
| Text field | `component.inputField` | no Input Fields group |
The Over-glass bordered fill is two layers: a `plus-darker` base and a `plus-lighter` top layer (kit blend ids 7 and 16), which on the web is two backgrounds on one element, base first. It is why Over-glass reads flatter than a single alpha of the same weight. A control takes the values of exactly one set; mixing the fill of one tree with the border of the other is the most common way to make the output look wrong without being able to name why. Two further sets are *not* surfaces: `component.selectionLabel.*` is the label ladder inside a selected row — white on the accent fill, exposed as `--mac-label-on-accent`, then 0.55 / 0.25 / 0.1 / 0.05 / 0.025 white — and `color.labelVibrant.*` is a text ramp for vibrant surfaces resolved to literal greys. Both belong to [`./02-color.md`](./02-color.md).

## 3. Icons on a fixed grid
Every icon here is an inline `<svg>` on a 16x16 `viewBox` with a 1.5px stroke — stated once, used everywhere.

| Size class | Box | Drawing | Stroke | Class |
|---|---|---|---|---|
| xlarge, large, regular | 16px | 16x16 | 1.5px | `.mac-icon` |
| small | 16px | 13.5x13.5 (scale 0.85) | 1.5px | `.mac-icon--sm` |
| mini | 16px | 11.5x11.5 (scale 0.7) | 1.5px | `.mac-icon--xs` |
The kit's mini glyphs measure 11.5x11.5 inside a 16x16 box, which is the 0.7 scale above. Stroke does not thin with size: small and mini use the same drawing scaled down, so `transform: scale()` is allowed and a thinner stroke is not. Icons inherit `currentColor` and are never given a colour of their own — the label colour already carries the state, and a hardcoded grey is wrong in dark mode and wrong again when the control is disabled. Each icon below carries an `id`, so a page that shows many can define them once and reference them with `<use href="#mac-chevron-down">`.

```html
<!-- chevron-down: pop-up, pulldown, combo box, stepper down -->
<svg id="mac-chevron-down" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 6 8 10.5 12.5 6"/></svg>
<!-- chevron-up / chevron-right / chevron-left -->
<svg id="mac-chevron-up" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 10 8 5.5 12.5 10"/></svg>
<svg id="mac-chevron-right" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3.5 10.5 8 6 12.5"/></svg>
<svg id="mac-chevron-left" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10 3.5 5.5 8 10 12.5"/></svg>
<!-- magnifier: search field, filter field -->
<svg id="mac-magnifier" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="7" cy="7" r="4"/><path d="M10 10 13.5 13.5"/></svg>
<!-- xmark: clear a field, close a sheet -->
<svg id="mac-xmark" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4 12 12M12 4 4 12"/></svg>
<!-- plus / minus: add and remove -->
<svg id="mac-plus" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M8 2.75V13.25M2.75 8H13.25"/></svg>
<svg id="mac-minus" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.75 8H13.25"/></svg>
<!-- checkmark: checkbox checked, menu item checked -->
<svg id="mac-checkmark" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 8.5 6.5 11.5 12.5 5"/></svg>
<!-- ellipsis: a more menu -->
<svg id="mac-ellipsis" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="currentColor" stroke="none"><circle cx="3.5" cy="8" r="1.25"/><circle cx="8" cy="8" r="1.25"/><circle cx="12.5" cy="8" r="1.25"/></svg>
<!-- the four modifier glyphs: command, shift, option, control -->
<svg id="mac-command" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M6 6H10V10H6Z"/><path d="M6 6H4.25A1.75 1.75 0 1 1 6 4.25Z"/><path d="M10 6H11.75A1.75 1.75 0 1 0 10 4.25Z"/><path d="M6 10H4.25A1.75 1.75 0 1 0 6 11.75Z"/><path d="M10 10H11.75A1.75 1.75 0 1 1 10 11.75Z"/></svg>
<svg id="mac-shift" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M8 3 13 8.5H10.5V12.5H5.5V8.5H3Z"/></svg>
<svg id="mac-option" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 4H6L10 12H13.5"/><path d="M11 4H13.5"/></svg>
<svg id="mac-control" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 3 2.5 5 4.5 7"/><path d="M11.5 3 13.5 5 11.5 7"/><path d="M2.5 11H13.5"/></svg>
<!-- sidebar: toggle the sidebar -->
<svg id="mac-sidebar" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><rect x="1.75" y="2.75" width="12.5" height="10.5" rx="2"/><path d="M6 2.75V13.25"/></svg>
<!-- square-grid / list: a view switcher -->
<svg id="mac-grid" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><rect x="2.25" y="2.25" width="4.75" height="4.75" rx="1.2"/><rect x="9" y="2.25" width="4.75" height="4.75" rx="1.2"/><rect x="2.25" y="9" width="4.75" height="4.75" rx="1.2"/><rect x="9" y="9" width="4.75" height="4.75" rx="1.2"/></svg>
<svg id="mac-list" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M2 4h12M2 8h12M2 12h8"/></svg>
<!-- tray: menu-bar app popover -->
<svg id="mac-tray" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.25 9.25h3l1 1.75h3.5l1-1.75h3"/><path d="M3.5 3.25h9l1.25 6v2.5a1 1 0 0 1-1 1h-9.5a1 1 0 0 1-1-1v-2.5Z"/></svg>
<!-- exclamationmark.triangle: destructive confirmation, alert -->
<svg id="mac-warning" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M7.13 2.6 1.4 12.4h13.2L8.87 2.6a1 1 0 0 0-1.74 0Z"/><path d="M8 6.25v3.25"/><circle cx="8" cy="11.4" r="0.85" fill="currentColor" stroke="none"/></svg>
<!-- folder: sidebar row, empty state -->
<svg id="mac-folder" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><path d="M1.75 4.25A1.5 1.5 0 0 1 3.25 2.75h2.4l1.6 1.9h5.5a1.5 1.5 0 0 1 1.5 1.5v5.6a1.5 1.5 0 0 1-1.5 1.5H3.25a1.5 1.5 0 0 1-1.5-1.5Z"/></svg>
<!-- gearshape: Settings -->
<svg id="mac-gear" class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><path d="M6.6 1.75h2.8l.42 1.68 1.55.9 1.68-.42 1.4 2.42-1.2 1.25v1.8l1.2 1.25-1.4 2.42-1.68-.42-1.55.9-.42 1.68H6.6l-.42-1.68-1.55-.9-1.68.42-1.4-2.42 1.2-1.25v-1.8l-1.2-1.25 1.4-2.42 1.68.42 1.55-.9Z"/><circle cx="8" cy="8" r="2.15"/></svg>
```

## 4. The component ladder
Every measured control box by size class, from `metric.*` in [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json); the full scale is in [`./04-metrics.md`](./04-metrics.md).

| Component | Mini | Small | Regular | Large | XLarge |
|---|---|---|---|---|---|
| Control height | 16 | 20 | 24 | 28 | 36 |
| Button width / label padding x | 41–68 / 7 | 50–78 / 10 | 66–99 / 16 | 66–99 / 16 | 66–99 / 16 |
| Text, search, pop-up, pulldown field | 120x16 | 120x20 | 120x24 | 120x28 | 120x36 |
| Checkbox / radio row | 94x14 / 109x14 | 104x18 / 119x18 | 120x24 / 137x24 | 122x28 / 141x28 | 124x36 / 143x36 |
| Checkbox box (fixed) | 16x16 | 16x16 | 16x16 | 16x16 | 16x16 |
| Switch width x height | 36x16 | 44x20 | 54x24 | 64x28 | 80x36 |
| Segmented control (duo) | 46x16 | 52x20 | 60x24 | 68x28 | 76x36 |
| Stepper control / row | 13x16 / 77 | 17x20 / 81 | 20x24 / 84 | 23x28 / 87 | 30x36 / 94 |
| Slider knob / track height | 2x16 / 4 | 2x18 / 4 | 2x16 / 6 | 2x20 / 6 | 2x20 / 6 |
| Progress bar / spinner | — | 140x6 / 16x16 | 140x10 / 32x32 | — | — |
| Radius: control (wells) | 4 | 5 | 6 | 7 | 9 |
| Radius: button | 4 | 5 | 6 | pill | pill |
Slider track length is 140 at every size. Two rules fall out of the ladder. First, a control's `height` is one of `--mac-control-height-{mini,small,regular,large,xlarge}`; a 32px or 40px control is an iOS control and does not belong on a macOS surface. Second, control text saturates: mini 10px, small 11px, regular and above 13px. A large control is taller, not wordier.

**The ladder is not a modifier list.** Four families ship a rung modifier in `macos27.css`: `.mac-button--{mini,small,large,xlarge}`, `.mac-switch--{mini,small,large,xlarge}`, `.mac-glass--{small,large}` and `.mac-progress--small`. Every other component ships the regular rung as its default, so read a row above as "the value at that rung", not as "a class that exists". To move such a component to another rung, re-point the properties it already consumes — the switch re-points `--mac-switch-w-*`, `-h-*`, `-knob-w-*`, `-knob-h-*`, `-knob-inset-*` and `-knob-travel-*` — and leave the rule itself alone.

## 5. Input and command controls
### 5.1 Button
**Anatomy.** `Buttons/Light/Content Area/Bordered/3 Rg` is a 66x24 symbol, radius 6, with one child: `Label` at `x=16 y=4 w=34 h=16` (SFPro-Medium 13px, line height 16). The label box is inset by the label padding, so a real button is `label width + 2 * padding`; the kit's three regular reference widths are 66, 94 and 99. Label text and colour are identical in the Active and Inactive variants: window activation does not restyle a bordered button. Variants: `Bordered`, `Bordered Default` (prominent), `Bordered Tinted`, `Bordered Destructive`, `Bordered Default Destructive`, `Toggle`, `Borderless`.
**Appearance.** `appearance.onContentArea.<theme>.<variant>.<state>.fills`, mirrored into `component.controlAppearance.*`. A second value in a cell is a second background layer on the same element; blend ids are the kit's (16 `plus-lighter`, 7 `plus-darker`).

| Variant | Light Content Area | Light Over-glass | Dark Content Area | Dark Over-glass |
|---|---|---|---|---|
| Bordered, idle | `rgba(0,0,0,0.08)` | `rgba(0,0,0,0.12)`+`rgba(0,0,0,0.07)` | `rgba(255,255,255,0.07)` | `rgba(255,255,255,0.12)`+`rgba(255,255,255,0.05)` |
| Bordered, clicked | `rgba(0,0,0,0.16)` | `rgba(0,0,0,0.12)`+`rgba(0,0,0,0.13)` | `rgba(255,255,255,0.16)` | `rgba(255,255,255,0.12)`+`rgba(255,255,255,0.13)` |
| Bordered, disabled | `rgba(0,0,0,0.04)` | `rgba(0,0,0,0.06)`+`rgba(0,0,0,0.025)` | `rgba(255,255,255,0.04)` | `rgba(255,255,255,0.06)`+`rgba(255,255,255,0.025)` |
| Prominent, idle | `#0088FF`+`rgba(0,0,0,0.03)` | `#0078F0` | `#0091FF` | `#0A99FF` |
| Prominent, clicked | `#0078F0`+`rgba(0,0,0,0.1)` | `#0078F0`+`rgba(0,0,0,0.15)` | `#0A99FF`+`rgba(255,255,255,0.1)` | `#0078F0`+`rgba(255,255,255,0.14)` |
| Prominent, disabled | `#0078F0` | `#0078F0` | `#0A99FF` | `#0A99FF` |
| Tinted, all states | `#0088FF`+`rgba(0,0,0,0.1)` | not in the kit | `#0091FF`+`rgba(255,255,255,0.14)` | not in the kit |
| Destructive bordered, all states | `#FF383C`+`rgba(0,0,0,0.1)` | not in the kit | `#FF4245`+`rgba(255,255,255,0.14)` | not in the kit |
| Destructive prominent, idle | `#FF383C` | `#FF4747` | `#FF4245` | `#FF4245` |
| Destructive prominent, clicked | `#F52F32`+`rgba(0,0,0,0.1)` | `#F52F32`+`rgba(0,0,0,0.15)` | `#FF4747`+`rgba(255,255,255,0.1)` | `#FF4747`+`rgba(255,255,255,0.15)` |
| Borderless | no fill in any state | no fill | no fill | no fill |
The prominent light idle stack is a solid `#0088FF` with a 3% black layer over it; the kit stores both the accent swatch and the overlay, so reproduce the two-layer form. Labels: bordered and tinted use `--mac-label-primary`, prominent and destructive prominent use `--mac-label-on-accent`, disabled uses `--mac-label-tertiary`. The kit measures `#363636` for a light button label (`color.labelVibrant.light.primary`) — the same value as `rgba(0,0,0,0.85)` composited on white, so use the Tier 1 property.
**Consumes.** `--mac-fill-secondary`, `--mac-fill-primary`, `--mac-fill-quaternary`, `--mac-accent`, `--mac-accent-vibrant`, `--mac-destructive`, `--mac-label-primary`, `--mac-label-tertiary`, `--mac-label-on-accent`, `--mac-control-height-*`, `--mac-control-pad-x-*`, `--mac-control-font-*`, `--mac-radius-button-*`.

```html
<button class="mac-button">Cancel</button>
<button class="mac-button mac-button--prominent">Save</button>
<button class="mac-button mac-button--tinted">Open</button>
<button class="mac-button mac-button--destructive">Delete</button>
<button class="mac-button mac-button--borderless" aria-label="More"><svg class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="currentColor" stroke="none"><circle cx="3.5" cy="8" r="1.25"/><circle cx="8" cy="8" r="1.25"/><circle cx="12.5" cy="8" r="1.25"/></svg></button>
<!-- The same page's stylesheet. -->
<style>
  .mac-button { display: inline-flex; align-items: center; justify-content: center; gap: 6px; min-width: 66px; height: var(--mac-control-height-regular); padding: 0 var(--mac-control-pad-x-regular); border: 0; border-radius: var(--mac-radius-button-regular); background: var(--mac-fill-secondary); font-weight: var(--mac-weight-medium); }
  .mac-button:active { background: var(--mac-fill-primary); }  /* rgba(0, 0, 0, 0.16) */
  .mac-button:disabled { background: var(--mac-fill-quaternary); background-image: none; color: var(--mac-label-tertiary); }
  /* the kit stacks accent + 3% black with a plus-lighter blend; the overlay is a second background layer */
  .mac-button--prominent { background-color: var(--mac-accent); background-image: linear-gradient(rgba(0, 0, 0, 0.03), rgba(0, 0, 0, 0.03)); color: var(--mac-label-on-accent); }
  .mac-button--prominent:active { background-color: var(--mac-accent-vibrant); background-image: linear-gradient(rgba(0, 0, 0, 0.1), rgba(0, 0, 0, 0.1)); }
  .mac-button--tinted { background-color: var(--mac-accent); background-image: linear-gradient(rgba(0, 0, 0, 0.1), rgba(0, 0, 0, 0.1)); color: var(--mac-label-on-accent); }
  .mac-button--destructive { background-color: var(--mac-destructive); background-image: linear-gradient(rgba(0, 0, 0, 0.1), rgba(0, 0, 0, 0.1)); color: var(--mac-label-on-accent); }
  .mac-button--borderless { min-width: 0; padding: 0 6px; background: none; }
  .mac-button--borderless:active { background: var(--mac-fill-tertiary); }  /* rgba(0, 0, 0, 0.05) */
</style>
```
Sizes swap four metrics and a radius: mini 41x16 / pad 7 / `--mac-radius-button-mini`; small 50x20 / pad 10 / `--mac-radius-button-small`; large 66x28 / pad 16 / pill; xlarge 66x36 / pad 16 / pill. At large and xlarge the radius is a capsule, so `min-width` and the padding are the only horizontal controls. A button is never taller than 36px and the default is 24: a 44px button is an iOS button and reads as a web page with a macOS skin.

### 5.2 Toggle button, pop-up and pulldown button
**Anatomy.** `Toggle/3 Rg` is 94x24 radius 6 with a `Label` rectangle at `x=16 y=4 w=62 h=16`. A pop-up and a pulldown both measure 120x24 radius 6, with the value at `x=12 y=4 w=84 h=16` and a 24x24 indicator slot at `x=96`; the pop-up's chevron is SFPro-Semibold 13px, the pulldown's is SFPro-Bold 10px. The difference between them is behavioural: a pop-up changes the current value in place, a pulldown performs a command and leaves its label alone.
**Appearance.** Toggle off and both indicator buttons use the bounded fill for their surface; toggle on and a `Bordered Default` pop-up use the prominent stack. In the light inactive drawing an on-but-disabled toggle keeps the `#0088FF` label over the neutral fill. **Consumes.** the button set above.
**Two spellings, one control.** The sheet's base rule is `.mac-button, .mac-popup, .mac-pulldown { … }` and it registers `.mac-button--popup` / `.mac-button--pulldown` beside them, so `.mac-popup` and `.mac-button--popup` are the same 120x24 button with the same radius and padding, and a standalone `.mac-popup` needs no `.mac-button` next to it. Use the standalone name when the control is not part of a button group and the combined one when it is. Before the base rule listed them, a standalone `.mac-popup` fell through to the UA button face — 120x19, `border-radius: 0`, `rgb(240,240,240)` — which is what the spelling used to cost.

```html
<button class="mac-button mac-button--toggle" aria-pressed="true">Grid</button>
<button class="mac-button mac-button--popup" aria-haspopup="listbox" aria-expanded="false">McIntosh<svg class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 6 8 10.5 12.5 6"/></svg></button>
<button class="mac-button mac-button--pulldown" aria-haspopup="menu" aria-expanded="false">Export<svg class="mac-icon mac-icon--xs" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 6 8 10.5 12.5 6"/></svg></button>
<!-- The same page's stylesheet. -->
<style>
  .mac-button--toggle { min-width: 94px; }
  .mac-button--toggle[aria-pressed="true"] { background-color: var(--mac-accent); background-image: linear-gradient(rgba(0, 0, 0, 0.03), rgba(0, 0, 0, 0.03)); color: var(--mac-label-on-accent); }
  .mac-button--popup { justify-content: space-between; width: 120px; padding: 0 8px 0 12px; }  /* value inset 12px, indication slot 24px */
  .mac-button--pulldown { justify-content: space-between; width: 120px; padding: 0 var(--mac-control-pad-x-regular) 0 12px; gap: 0; }
</style>
```

### 5.3 Combo box
**Anatomy.** `Combo Boxes/Light/Content Area/3 Rg` is 120x24 in three parts: a `Text Field` instance at `x=0 y=0 w=120 h=24`, a `Menu Button` group at `x=92 y=0 w=28 h=24`, and inside it a `BG` rectangle at `x=2 y=2 w=24 h=20` radius 4.5 with the chevron at `x=2 y=3.75 w=24 h=16` (SFPro-Bold 10px). The field runs the full 120px and the well sits on top with a 2px inset.
**Appearance.** Field: `component.inputField` (§5.4). Well: the bounded fill for the surface, radius `--mac-radius-well-regular` (6px; the drawn 4.5 belongs to the 24x20 inner box, not the 24x24 control). **Consumes.** the text-field set below plus `--mac-fill-secondary`, `--mac-radius-well-regular`.

```html
<div class="mac-combo">
  <input class="mac-combo__field" type="text" value="McIntosh" aria-label="Font">
  <button class="mac-combo__well" aria-haspopup="listbox" aria-expanded="false"><svg class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 6 8 10.5 12.5 6"/></svg></button>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-combo { position: relative; width: 120px; }
  .mac-combo__field { display: block; width: 100%; height: var(--mac-control-height-regular); padding: 0 var(--mac-control-pad-x-mini); border: 1px solid rgba(0, 0, 0, 0.05); border-radius: var(--mac-radius-control-regular); background: var(--mac-window-bg); color: var(--mac-label-primary); }  /* token: component.inputField.light.idle */
  .mac-combo__well { position: absolute; top: 2px; right: 2px; width: 24px; height: 20px; display: grid; place-items: center; border: 0; border-radius: var(--mac-radius-well-regular); background: var(--mac-fill-secondary); color: var(--mac-label-primary); }
</style>
```

### 5.4 Text field and search field
**Anatomy.** `Text Fields/Light/3 Rg` is 120x24 in every state. Idle `Value` and `Empty` are the same box: radius 6, fill `#FFFFFF`, border `#000000@0.05` 1px **outside**. `Value` adds text at `x=6 y=0 w=108 h=24` (SFPro-Medium 13px, `#000000@0.85`); `Empty` has no children. The typing states add a `Focus Ring` rectangle 120x24 radius 6 with two borders — `#0088FF` 3.5px outside and `#0088FF` 1px inside — plus a `Stack` at `x=6 y=3 w=108 h=18` and a 2x18 `I-beam` radius 2.5 filled `#0088FF` (`Value + Typing` at `x=35`; `Empty + Typing` at `x=6`). Disabled drops the fill to `#FFFFFF@0.5`, the border to `#000000@0.04` and the text to `#000000@0.25`.
`Search Fields/Light/3 Rg` is the same 120x24 box with a **pill** radius and three insets worth memorising: magnifier at `x=8` (a 21x24 slot), text at `x=32`, clear button at `x=100 w=16 h=15` — a 4px inset from the right edge. Idle value `#363636`, placeholder `Search` `#737373`, disabled fill `#FFFFFF@0.5` with the `#000000@0.04` border.
**Appearance.** `component.inputField.<theme>`:

| State | Light | Dark |
|---|---|---|
| idle fill / border | `#FFFFFF` / `rgba(0,0,0,0.05)` 1px solid | `#1E1E1E` / `rgba(255,255,255,0.04)` 1px solid |
| focus border | `#0088FF` 3.5px solid + `#0088FF` 1px solid | `#0091FF` 3.5px + `#0091FF` 1px |
| disabled fill / border | `rgba(255,255,255,0.5)` / `rgba(0,0,0,0.04)` 1px | `rgba(30,30,30,0.5)` / `rgba(0,0,0,0.04)` 1px |
| value / disabled value | `rgba(0,0,0,0.85)` / `rgba(0,0,0,0.25)` | `rgba(255,255,255,0.85)` / `rgba(255,255,255,0.25)` |
| caret / selection | `#0088FF` 2x18 radius 2.5 | `#0091FF` |
The focus ring *replaces* the 1px outside border rather than sitting beside it, which is why the focus state reads as a deliberate ring and not a glow around a border. `global.focusRing` is one recipe for the whole package: `rgba(0,136,255,0.25)` at 3.5px outside plus `rgba(0,136,255,0.15)` at 1px inside — never `outline: 2px solid blue`.
**Consumes.** `--mac-window-bg`, `--mac-fill-tertiary`, `--mac-label-primary`, `--mac-label-secondary`, `--mac-label-tertiary`, `--mac-accent`, `--mac-control-height-*`, `--mac-control-pad-x-*`, `--mac-radius-control-*`, `--mac-radius-pill`.

```html
<label class="mac-input-wrap"><span>Font</span><input class="mac-input" type="text" value="McIntosh"></label>
<div class="mac-search-wrap">
  <svg class="mac-adornment" style="left:8px" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="7" cy="7" r="4"/><path d="M10 10 13.5 13.5"/></svg>
  <input class="mac-search" type="search" placeholder="Search" aria-label="Search">
  <button class="mac-adornment mac-search__clear" style="right:4px" aria-label="Clear"><svg class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4 12 12M12 4 4 12"/></svg></button>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-input-wrap { display: grid; gap: 4px; }
  .mac-input-wrap span { font-size: var(--mac-text-body-size); color: var(--mac-label-secondary); }
  .mac-input, .mac-search { height: var(--mac-control-height-regular); border: 1px solid rgba(0, 0, 0, 0.05); background: var(--mac-window-bg); color: var(--mac-label-primary); }  /* token: component.inputField.light.idle */
  .mac-input { width: 120px; padding: 0 var(--mac-control-pad-x-mini); border-radius: var(--mac-radius-control-regular); caret-color: var(--mac-accent); }
  .mac-input:focus { border-color: transparent; }  /* the base sheet's 3.5px + 1px ring replaces it */
  .mac-input:disabled { background: var(--mac-fill-tertiary); border-color: rgba(0, 0, 0, 0.04); color: var(--mac-label-tertiary); }
  .mac-search-wrap { position: relative; width: 120px; border-radius: var(--mac-radius-pill); }  /* the pill is the wrapper; the input inside it is transparent */
  .mac-search { width: 100%; padding: 0 20px 0 32px; border: 0; background: none; }  /* text inset 32px */
  .mac-search::placeholder { color: var(--mac-label-secondary); }  /* #737373 measured */
  .mac-search:focus { outline: none; }
  .mac-search-wrap:focus-within { border-color: transparent; }  /* the pill keeps its radius and lets the ring draw outside */
  .mac-search__clear { position: absolute; right: 4px; display: grid; place-items: center; width: 16px; height: 16px; border: 0; padding: 0; background: none; }
</style>
```

### 5.5 Disclosure button
**Anatomy.** `Disclosure Controls/Light/Content Area/3 Rg` is 24x24 radius 6 with one child, the chevron glyph text at `x=0 y=0 w=24 h=24` (SFPro-Semibold 13px, line height 16). `Up, 1 - Idle` is the only expanded shape the kit names, so collapsed is the same box rotated.
**Appearance.** The bounded fill for the surface, label `--mac-label-primary`. **Consumes.** the button set.

```html
<button class="mac-disclosure" aria-expanded="false" aria-label="Show details"><svg class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3.5 10.5 8 6 12.5"/></svg></button>
<!-- The same page's stylesheet. -->
<style>
  .mac-disclosure { display: grid; place-items: center; width: var(--mac-control-height-regular); height: var(--mac-control-height-regular); padding: 0; border: 0; border-radius: var(--mac-radius-button-regular); background: var(--mac-fill-secondary); }
  .mac-disclosure[aria-expanded="true"] { transform: rotate(90deg); transition: transform var(--mac-duration-base) var(--mac-ease-standard); }  /* derived timing */
</style>
```

## 6. Selection controls
### 6.1 Checkbox and radio button
**Anatomy.** `Toggles - Checkboxes/Light/Content Area/3 Rg` is a 120x24 symbol whose `Checkbox` group sits at `x=0 y=4 w=16 h=16`, so the box is 16x16, top-aligned with 4px inside a 24px row, and the label starts at `x=21` — a 5px gap. The row label is SFPro-Medium 13px `#363636` in a `y=4.5 h=15` frame. Box radius by size: 3.5 mini, 4.5 small, 5.5 regular, 6.5 large, 6.5 xlarge; the box size does not change across the ladder, only the row height does.
`Toggles - Radio Buttons/Light/Content Area/3 Rg` is 137x24: a 16x16 group at `x=0 y=4` with radius 100 (a circle) and a `Stack` at `x=19 y=4 w=118 h=15.5`. The label gap is 3px, not the checkbox's 5px. The kit draws the selected radio in both activations on both surfaces: `Active, Checked - 1 - Idle` is that same 16x16 circle at `radius: 100` filled from the accent, with a `Dot` oval at `x=5.6 y=5.6 w=4.8 h=4.8` — a 4.8px dot and 5.6px of ring on every side.
**The group is the wrapper.** A radio group is declared by what contains the inputs, not by the box: a `<fieldset>` with a `<legend>`, or a container carrying `role="radiogroup"` and `aria-labelledby` pointing at the group's label. The shared `name` attribute is what makes them one group for the browser and for arrow-key navigation; the wrapper is what tells assistive technology what the group is. The `<fieldset class="mac-group-box">` in §9.5 is that same element used for a container, not a second pattern.

**The activation axis comes first.** Every fill below is keyed by activation as well as by state: `appearance.<surface>.Controls` carries an `Active, …` set for the key window and an `Inactive, …` set for a window in the background, and they are not the same colour — a checked box in a background window is grey, not accent. Both controls have both sets on both surfaces. Each page draws nine `Active` symbols (checked, mixed and unchecked, each in idle / clicked / disabled) and six `Inactive` ones (the same three states, idle and disabled only).

| Key window — box fill | Light Content Area | Light Over-glass | Dark Content Area | Dark Over-glass |
|---|---|---|---|---|
| `Unchecked`, idle | `rgba(0,0,0,0.10)` | `rgba(0,0,0,0.15)` | `rgba(255,255,255,0.10)` | `rgba(255,255,255,0.14)` |
| `Unchecked`, clicked | `rgba(0,0,0,0.19)` | `rgba(0,0,0,0.19)` | `rgba(255,255,255,0.19)` | `rgba(255,255,255,0.19)` |
| `Unchecked`, disabled | `rgba(0,0,0,0.05)` | `rgba(0,0,0,0.05)` | `rgba(255,255,255,0.05)` | `rgba(255,255,255,0.05)` |
| `Checked` / `Mixed`, idle | `#0088FF` | `#0078F0` + `rgba(0,0,0,0.05)` | `#0091FF` + `rgba(255,255,255,0.05)` | `#0091FF` + `rgba(255,255,255,0.05)` |
| `Checked` / `Mixed`, clicked | `#0091FF` + `rgba(0,0,0,0.07)` | `#0078F0` + `rgba(0,0,0,0.07)` | `#0091FF` + `rgba(255,255,255,0.08)` | `#0091FF` + `rgba(255,255,255,0.08)` |
| `Checked` / `Mixed`, disabled | `#0088FF` + `rgba(0,0,0,0.05)` | `#0078F0` + `rgba(0,0,0,0.05)` | `#0091FF` + `rgba(255,255,255,0.05)` | `#0091FF` + `rgba(255,255,255,0.05)` |

A `+` is a second translucent fill stacked on the accent — black in Light, white in Dark. The ink is one value in every column: `Check` and `Dash` are `#FFFFFF`, so a checked box always carries a white glyph.

| Background window — box fill | Light Content Area | Light Over-glass | Dark Content Area | Dark Over-glass |
|---|---|---|---|---|
| `Checked` / `Mixed`, idle | `rgba(0,0,0,0.14)` | not drawn † | `rgba(255,255,255,0.10)` | `rgba(255,255,255,0.14)` ‡ |
| `Checked` / `Mixed`, disabled | `rgba(0,0,0,0.05)` | not drawn † | `rgba(255,255,255,0.03)` | `rgba(255,255,255,0.03)` ‡ |
| `Unchecked`, idle | `rgba(0,0,0,0.10)` | `rgba(0,0,0,0.15)` | `rgba(255,255,255,0.10)` | `rgba(255,255,255,0.10)` ‡ |
| `Unchecked`, disabled | `rgba(0,0,0,0.03)` | `rgba(0,0,0,0.05)` | `rgba(255,255,255,0.03)` | `rgba(255,255,255,0.03)` ‡ |
| Ink | `rgba(0,0,0,0.7)` | `rgba(0,0,0,0.7)` | `rgba(255,255,255,0.7)` | `rgba(255,255,255,0.7)` |
| Disabled ink | `rgba(0,0,0,0.22)` | `rgba(0,0,0,0.22)` | `rgba(255,255,255,0.22)` | `rgba(255,255,255,0.22)` |

**† — on Light/Over-glass neither page draws a background-window checked box.** That surface's whole `Inactive` set collapses onto the unchecked fill: `Inactive, Unchecked`, `Inactive, Checked` and `Inactive, Mixed` all draw `rgba(0,0,0,0.15)` idle and `rgba(0,0,0,0.05)` disabled, with the correct background-window ink (`rgba(0,0,0,0.7)`, `rgba(0,0,0,0.22)`). The radio page repeats it exactly — `Light/Over-glass/Inactive, Checked - 1 - Idle` is a `rgba(0,0,0,0.15)` circle under a `rgba(0,0,0,0.7)` dot — so there is nothing to copy from either page. The value to use on that surface is its own `Active, Checked` symbols, which exist at all five sizes and match `--mac-control-glass-on-idle` (`#0078F0` plus `rgba(0,0,0,0.05)`) — the value the key-window table already carries.
**‡ — on Dark/Over-glass the two pages disagree, and the radio page is the one to believe.** The checkbox page collapses onto the checked fill: `Inactive, Unchecked`, `Inactive, Checked` and `Inactive, Mixed` all draw `#0091FF` plus `rgba(255,255,255,0.05)` (blend 17), and only the mark separates them — its unchecked box is the accent with no glyph. The radio page is intact and differentiated: `Inactive, Unchecked` settles at `rgba(255,255,255,0.10)`, `Inactive, Checked` rises to `rgba(255,255,255,0.14)` under a `rgba(255,255,255,0.7)` dot, `Inactive, Mixed` draws that same `rgba(255,255,255,0.14)` with a `rgba(255,255,255,0.7)` dash, and every disabled shape drops to `rgba(255,255,255,0.03)` with `rgba(255,255,255,0.22)` ink. The pair reads the way a background window should — a dimmer box under a brighter mark — and it is the only place on that surface where a background-window checked control is drawn at all, so the four `‡` cells in the table carry its values.
**The token gap.** A background-window checked box on glass has no token at all: only `--mac-control-off-inactive`, `--mac-control-on-inactive`, `--mac-control-off-inactive-disabled` and `--mac-control-on-inactive-disabled` exist — there is no `--mac-control-glass-on-inactive` and no `--mac-control-glass-off-inactive`, and no `--mac-control-glass-on-disabled`, so a control inside glass inherits the content-area pair for all of them.
**Two more readings that look like defects but are not.** Dark/Content Area draws the same box for a background-window checked and unchecked box — `rgba(255,255,255,0.10)` both — and only the ink separates them, so a checked box there is the same faint square with a brighter mark. And the Light/Over-glass `Unchecked` cells are real values, not leftovers: they repeat that surface's `Active, Unchecked` fill (`rgba(0,0,0,0.15)` idle, `rgba(0,0,0,0.05)` disabled), which is what an unchecked box draws in either activation — that the checked and mixed rows carry the same fill is what marks those rows as copies.

The glyph geometry is exact: `Dash` is 6.5x2 radius 5 at `x=4.75 y=7`; `Check` is a 9.31x8.93 path at `x=3.35 y=3.54`; the radio's `Dot` is 4.8x4.8 at `x=5.6 y=5.6`. All three sit in the same 16x16 box, and that box is 16x16 at every size class — only the row around it grows.
**Appearance.** Box fill from `appearance.<surface>.Controls`, keyed by activation and by state, so `Active, Idle`, `Active, Clicked` and `Active, Disabled` are three different fills and the `Inactive, …` set is three more. Label from `component.selectionLabel.*`. The glyph is the `global.glyph` ramp: `#FFFFFF` on a checked or mixed box, `rgba(0,0,0,0.7)` light and `rgba(255,255,255,0.7)` dark on the background-window box, `rgba(0,0,0,0.22)` / `rgba(255,255,255,0.22)` disabled.
**Consumes.** `--mac-control-off-idle`, `--mac-control-off-clicked`, `--mac-control-off-disabled`, `--mac-control-off-inactive`, `--mac-control-off-inactive-disabled`, `--mac-control-on-idle`, `--mac-control-on-clicked`, `--mac-control-on-disabled`, `--mac-control-on-inactive`, `--mac-control-on-inactive-disabled`, `--mac-glyph-primary`, `--mac-glyph-neutral`, `--mac-glyph-neutral-disabled`, `--mac-label-primary`, `--mac-label-quaternary`, `--mac-checkbox-box`, `--mac-checkbox-row-regular`, `--mac-radius-checkbox-regular`, `--mac-radius-pill`.

```html
<label class="mac-checkbox"><input class="mac-hidden" type="checkbox" checked><span class="mac-checkbox__box" aria-hidden="true"></span><span>Show toolbar</span></label>
<label class="mac-radio"><input class="mac-hidden" type="radio" name="view" checked><span class="mac-radio__box" aria-hidden="true"></span><span>Columns</span></label>
<!-- The same page's stylesheet. -->
<style>
  .mac-checkbox { display: inline-flex; align-items: center; gap: 5px; min-height: var(--mac-checkbox-row-regular); color: var(--mac-label-primary); }
  .mac-radio { gap: 3px; }  /* the radio's label starts at x=19, the checkbox's at x=21 */
  .mac-checkbox__box, .mac-radio__box { position: relative; display: grid; place-items: center; width: var(--mac-checkbox-box); height: var(--mac-checkbox-box); background: var(--mac-control-off-idle); color: transparent; }
  /* The mark belongs to the box, not to the markup: every mark below is the sheet's
     own geometry on a pseudo-element — a rotated 4x8 border pair for the tick, a
     6.5x2 dash for the mixed state, a 4.8px dot for the radio. They all ride
     currentColor, which the checked rule below sets to the glyph ink, and all of them
     stay at opacity 0 until the input says otherwise. Do not draw the radio's dot as
     an inset box-shadow on the box as well, and never put an <svg> glyph inside the
     box: with the sheet linked you would paint two marks on top of each other. */
  .mac-checkbox__box::after { content: ""; position: absolute; left: 5.5px; top: 2.5px; width: 4px; height: 8px; border: solid currentColor; border-width: 0 1.5px 1.5px 0; transform: rotate(45deg); opacity: 0; }
  .mac-checkbox__box::before { content: ""; position: absolute; left: 4.75px; top: 7px; width: 6.5px; height: 2px; border-radius: var(--mac-radius-pill); background: currentColor; opacity: 0; }
  .mac-checkbox input:checked + .mac-checkbox__box::after { opacity: 1; }
  .mac-checkbox input:indeterminate + .mac-checkbox__box::before { opacity: 1; }
  .mac-checkbox__box { border-radius: var(--mac-radius-checkbox-regular); }
  .mac-radio__box { border-radius: var(--mac-radius-pill); }
  .mac-checkbox input:checked + .mac-checkbox__box,
  .mac-checkbox input:indeterminate + .mac-checkbox__box,
  .mac-radio input:checked + .mac-radio__box { background: var(--mac-control-on-idle); color: var(--mac-glyph-primary); }
  .mac-checkbox input:active:not(:checked):not(:indeterminate) + .mac-checkbox__box,
  .mac-radio input:active:not(:checked) + .mac-radio__box { background: var(--mac-control-off-clicked); }
  .mac-checkbox input:checked:active + .mac-checkbox__box,
  .mac-checkbox input:indeterminate:active + .mac-checkbox__box,
  .mac-radio input:checked:active + .mac-radio__box { background: var(--mac-control-on-clicked); }
  .mac-radio__box::after { content: ""; position: absolute; inset: 5.6px; border-radius: var(--mac-radius-pill); background: currentColor; opacity: 0; }  /* the sheet's own radio mark: the 4.8px dot falls out of the 5.6px inset in the 16px box, and currentColor is the ink the checked rule sets */
  .mac-radio input:checked + .mac-radio__box::after { opacity: 1; }
  .mac-checkbox input:disabled + .mac-checkbox__box,
  .mac-radio input:disabled + .mac-radio__box { background: var(--mac-control-off-disabled); color: var(--mac-glyph-neutral-disabled); }
  .mac-checkbox input:checked:disabled + .mac-checkbox__box,
  .mac-checkbox input:indeterminate:disabled + .mac-checkbox__box,
  .mac-radio input:checked:disabled + .mac-radio__box { background: var(--mac-control-on-disabled); color: var(--mac-glyph-primary); }
  /* A window in the background: the same control, the inactive set. Light glass draws no correct background-window checked box, so these rules carry the content-area pair. */
  .mac-window--inactive .mac-checkbox input:not(:checked) + .mac-checkbox__box,
  .mac-window--inactive .mac-radio input:not(:checked) + .mac-radio__box { background: var(--mac-control-off-inactive); }
  .mac-window--inactive .mac-checkbox input:checked + .mac-checkbox__box,
  .mac-window--inactive .mac-checkbox input:indeterminate + .mac-checkbox__box,
  .mac-window--inactive .mac-radio input:checked + .mac-radio__box { background: var(--mac-control-on-inactive); color: var(--mac-glyph-neutral); }
  /* The sheet defines --mac-control-off-inactive-disabled and --mac-control-on-inactive-disabled but reads neither: its own note says a background window cannot enter that state, so it draws no value rather than guess one. The next two rules are the page's, and you may drop them. */
  .mac-window--inactive .mac-checkbox input:disabled + .mac-checkbox__box,
  .mac-window--inactive .mac-radio input:disabled + .mac-radio__box { background: var(--mac-control-off-inactive-disabled); color: var(--mac-glyph-neutral-disabled); }
  .mac-window--inactive .mac-checkbox input:checked:disabled + .mac-checkbox__box,
  .mac-window--inactive .mac-radio input:checked:disabled + .mac-radio__box { background: var(--mac-control-on-inactive-disabled); color: var(--mac-glyph-neutral-disabled); }
  .mac-checkbox input:disabled ~ span, .mac-radio input:disabled ~ span { color: var(--mac-label-quaternary); }
</style>
```

### 6.2 Switch
**Anatomy.** `Toggles - Switches/Light/Content Area/3 Rg` is a 54x24 symbol: a pill-radius owner filled `rgba(0,0,0,0.10)` (Over-glass `rgba(0,0,0,0.12)` blend 7 plus `rgba(0,0,0,0.07)` blend 16) with one `Knob` rectangle at `x=2 y=2 w=32 h=20` radius 50 filled `#FFFFFF` and a single shadow `#000000@0.05` at offset 0,3, blur 36. A switch is a single pill with the knob drawn inside it: there is no thinner track behind the knob, and no separate track ladder. The kit also embeds a nested library `Knob` symbol sized 33x20 / 40x26 / 50x31 / 59x37 / 73x46 that **overflows the switch frame** — at regular it sits at `x=-7 y=-3.5` while the drawn knob is 32x20 at `x=2`. That padded asset is the pressed knob's clipping source, not the knob's box and not a track.

| Size | Switch w x h | Knob w x h | Inset | Travel |
|---|---|---|---|---|
| Mini | 36x16 | 21x13 | 1.5 | 12 |
| Small | 44x20 | 26x16 | 2 | 14 |
| Regular | 54x24 | 32x20 | 2 | 18 |
| Large | 64x28 | 38x24 | 2 | 22 |
| XLarge | 80x36 | 47x30 | 3 | 27 |

Two identities hold at all five rungs and are the check against a mis-copied value: `travel = w - knob-w - 2 x inset` and `knob-h = h - 2 x inset` (the knob is inset the same distance vertically as horizontally). At regular: `54 - 32 - 4 = 18` and `24 - 4 = 20`.

| State | Light Content Area | Light Over-glass | Dark Content Area | Dark Over-glass |
|---|---|---|---|---|
| Off idle | `rgba(0,0,0,0.1)` | `rgba(0,0,0,0.2)`+`rgba(0,0,0,0.07)` | `rgba(255,255,255,0.1)` | `rgba(255,255,255,0.04)`+`rgba(255,255,255,0.03)` |
| Off clicked | `rgba(0,0,0,0.19)` | same pair as idle | `rgba(255,255,255,0.19)` | not drawn |
| Off disabled | `rgba(0,0,0,0.1)` | `rgba(0,0,0,0.05)` | `rgba(255,255,255,0.1)` | `rgba(255,255,255,0.14)` |
| On idle | `#0088FF` | `#0088FF` | `#0091FF` | `#0091FF` |
| On clicked | `#0088FF`+`rgba(0,0,0,0.08)` | `#0078F0`+`rgba(0,0,0,0.15)` | `#0091FF`+`rgba(255,255,255,0.08)` | `#0A99FF`+`rgba(255,255,255,0.08)` |
| On disabled | `rgba(0,0,0,0.05)` | `#0078F0` | `#0088FF` | `#0A99FF` |
| Knob at rest | `#FFFFFF` + `0 3px 36px rgba(0,0,0,0.05)` | same | fills `rgba(255,255,255,0.65)` / `0.45` / `0.35`, six shadows | same as dark Content Area |
| Knob clicked | the six-shadow convex stack below | same | same | same |
`component.knobToggle.light.idle` carries one shadow — `0 3px 36px rgba(0,0,0,0.05)`. Clicked, dark and disabled knobs are drawn as a convex solid with six layers, which is what makes the switch feel physical:

```text
0 0 44px 0 rgba(0,0,0,0.1)          0 0 4px -0.5px rgba(0,0,0,0.05)
0 0 1px -0.25px rgba(0,0,0,0.05)    1.75px 2.5px 1px -1.5px #FFFFFF
-1.75px -2.5px 2px -1.5px #FFFFFF   0 0 1px 0 rgba(255,255,255,0.1)
```
A clicked knob also carries two glow borders: light `#D9D9D9` 1px plus `rgba(255,255,255,0.45)` 0.5px, dark `rgba(0,0,0,0.2)` 1px. Those are the `component.knobToggle.<theme>.clickedGlow` borders, registered as `--mac-knob-glow-clicked`; the kit's matching `.clickedShadow` border `#000000` 1px is `--mac-knob-shadow-clicked`. Both are Tier 1, so a pressed knob is identical in both themes.
**Appearance.** `component.knobToggle.<theme>.<state>` and `appearance.*.Tracks`. **Consumes.** `--mac-accent`, `--mac-fill-primary`, `--mac-switch-w-*`, `--mac-switch-h-*`, `--mac-switch-knob-w-*`, `--mac-switch-knob-h-*`, `--mac-switch-knob-inset-*`, `--mac-switch-knob-travel-*`, `--mac-knob-bg-idle`, `--mac-knob-shadow-idle`, `--mac-knob-glow-clicked`, `--mac-knob-shadow-clicked`, `--mac-radius-pill`.

```html
<label class="mac-switch-wrap"><span class="mac-switch"><input class="mac-hidden" type="checkbox" role="switch" checked><span class="mac-switch__knob"></span></span><span>Ask before closing</span></label>
<!-- The same page's stylesheet. -->
<style>
  /* The switch block IS the pill: one element, no track. The hidden input is a
     child of the pill and comes BEFORE the knob: the shipped sheet reaches both
     with input:checked ~ .mac-switch__knob and .mac-switch:has(input:checked),
     so an input placed as a sibling of the pill matches neither and the switch
     never turns on. The pill is not aria-hidden — the input inside it is the
     control the user reaches. */
  .mac-switch { position: relative; display: inline-flex; align-items: center; flex: 0 0 auto; width: var(--mac-switch-w-regular); height: var(--mac-switch-h-regular); padding: var(--mac-switch-knob-inset-regular); border-radius: var(--mac-radius-pill); background: var(--mac-control-off-idle); transition: background var(--mac-duration-base) var(--mac-ease-standard); }  /* 54 x 24, knob inset 2px on all four sides */
  .mac-switch__knob { width: var(--mac-switch-knob-w-regular); height: var(--mac-switch-knob-h-regular); border-radius: var(--mac-radius-pill); background: var(--mac-knob-bg-idle); box-shadow: var(--mac-knob-shadow-idle); transition: transform var(--mac-duration-base) var(--mac-ease-standard); }  /* token: component.knobToggle.light.idle */
  .mac-switch-wrap { display: inline-flex; align-items: center; gap: 8px; color: var(--mac-label-primary); }  /* the label sits outside the pill so the on-state fill never tints it; the sheet ships this class too (its `--- Labelled switch ---` note), so the rule is redundant once the sheet is linked */
  .mac-switch:has(input:checked) { background: var(--mac-control-on-idle); }  /* #0088FF */
  .mac-switch input:checked ~ .mac-switch__knob { transform: translateX(var(--mac-switch-knob-travel-regular)); }  /* 18px = 54 - 32 - 2 x 2 */
  .mac-switch:active .mac-switch__knob { box-shadow: var(--mac-knob-glow-clicked), var(--mac-knob-shadow-clicked), var(--mac-knob-shadow-idle); }  /* the pressed knob, identical in both themes */
  .mac-switch input:disabled ~ .mac-switch__knob { background: var(--mac-knob-bg-disabled); }
</style>
```
`--mac-switch-knob-inset-*` is the switch's padding, so the knob is inset the same distance on all four sides and `knob-h = h - 2 x inset`; the pill's `padding` reproduces both identities at every rung without re-deriving the travel.

### 6.3 Segmented control
**Anatomy.** `Segmented Controls/<theme>/<surface>/Duo/<Activation>, <size>` is a container holding N equal segments plus an N-1 px separator. At `3 Rg` it is 60x24 radius 6, made of two 30x24 segments with a 1x14 separator at `x=29.5 y=5`.

| Size | Container (duo) | Segment | Separator | Container radius |
|---|---|---|---|---|
| Mini | 46x16 | 23x16 | 1x10 at 22.5,3 | 4 |
| Small | 52x20 | 26x20 | 1x12 at 25.5,4 | 5 |
| Regular | 60x24 | 30x24 | 1x14 at 29.5,5 | 6 |
| Large | 68x28 | 34x28 | 1x18 at 33.5,5 | pill |
| XLarge | 76x36 | 38x36 | 1x20 at 37.5,8 | pill |
The container carries the bounded fill — light `rgba(0,0,0,0.08)` Content Area, `rgba(0,0,0,0.12)`+`rgba(0,0,0,0.05)` Over-glass; dark `rgba(255,255,255,0.08)` and `rgba(255,255,255,0.12)`+`rgba(255,255,255,0.05)`. The selected segment is not a lighter container but a filled well with its own stack:

| Selected segment | Light Content Area | Light Over-glass | Dark Content Area | Dark Over-glass |
|---|---|---|---|---|
| idle | `#0088FF`+`rgba(0,0,0,0.03)` | `#0078F0` | `#0091FF`+`rgba(255,255,255,0.04)` | `#0091FF`+`rgba(255,255,255,0.04)` |
| clicked | `#0088FF`+`rgba(0,0,0,0.15)` | not drawn | `#0091FF`+`rgba(255,255,255,0.14)` | not drawn |
| disabled | `#0088FF`+`rgba(0,0,0,0.03)` | not drawn | `#0091FF`+`rgba(255,255,255,0.04)` | not drawn |
| icon / label | `#FFFFFF` | `#FFFFFF` | `#FFFFFF` | `#FFFFFF` |
An `On` segment in an inactive window keeps the accent fill with the label left at `--mac-label-primary`. That is the kit's `Inactive, On, 1 - Idle` record and it is deliberate: a window that is not frontmost still shows what is selected.
**A segment is content-sized, and the shipped control draws no separator.** The segment is `flex: 1 1 auto` with `min-width: 30px` and `padding: 0 10px`, so it grows with its content: the two segments in the example render 95.59px across in the acceptance build, where the kit's duo drawing is 60px, and a page that pins the item to `width: 30px` clips the label (a word label renders as `ht`). The width is the label's own advance width plus the two 10px paddings, so it moves with the font. The kit's 1x14 separator belongs to the drawn duo instance; there is no separator rule in the sheet, so an adjacent pair is read from the two fills alone. Set the container's width yourself when you want the kit's 60px duo.
**Appearance.** Container fill as above; the selected well from `component.segmentedControl.<theme>`. **Consumes.** `--mac-segmented-track-bg`, `--mac-segmented-on-bg-{idle|clicked|disabled}`, `--mac-label-primary`, `--mac-label-on-accent`, `--mac-radius-button-*`, `--mac-control-height-*`.

```html
<div class="mac-segmented" role="tablist" aria-label="View">
  <button class="mac-segmented__item" role="tab" aria-selected="true"><svg class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><rect x="2.25" y="2.25" width="4.75" height="4.75" rx="1.2"/><rect x="9" y="2.25" width="4.75" height="4.75" rx="1.2"/><rect x="2.25" y="9" width="4.75" height="4.75" rx="1.2"/><rect x="9" y="9" width="4.75" height="4.75" rx="1.2"/></svg></button>
  <button class="mac-segmented__item" role="tab" aria-selected="false">List</button>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-segmented { display: inline-flex; align-items: stretch; height: var(--mac-control-height); border-radius: var(--mac-radius-button-regular); background: var(--mac-segmented-track-bg); font-size: var(--mac-control-font); line-height: var(--mac-control-line); }  /* 24px at 3 Rg */
  .mac-segmented__item { display: inline-flex; align-items: center; justify-content: center; flex: 1 1 auto; min-width: 30px; padding: 0 10px; border: 0; border-radius: var(--mac-radius-button-regular); background: transparent; color: var(--mac-label-primary); font-family: inherit; font-size: inherit; line-height: inherit; font-weight: var(--mac-weight-medium); cursor: default; }  /* min-width 30px = half the 60px duo container */
  .mac-segmented__item[aria-selected="true"] { background: var(--mac-segmented-on-bg-idle); color: var(--mac-label-on-accent); }
  .mac-segmented__item[aria-selected="true"]:active { background: var(--mac-segmented-on-bg-clicked); }
</style>
```
## 7. Value controls
### 7.1 Slider
**Anatomy.** `Sliders/<icon>/<theme>/Content Area/<size>/<variant>/01 - Idle` is drawn as a 2x16 knob symbol whose owner is filled `#CCE6FF` and whose `Knob` rectangle sits at `x=-9 y=0 w=20 h=16` radius pill, filled `#FFFFFF` with shadow `#000000@0.12` at 0,0.5, blur 6. The negative x is how the kit centres a 20px knob on a 2px track marker: the knob straddles the track. Full slider rows measure 140px wide with a 4px track at mini and small, 6px at regular and larger. `Knob` and `Knob - Ticked` have identical geometry.
**Appearance.** Track, from `component.track.<theme>`:

| Track part | Light | Dark |
|---|---|---|
| filled, idle / clicked / disabled | `#0088FF` / `#0088FF`+`rgba(0,0,0,0.08)` / `rgba(0,0,0,0.02)` | `#0091FF` / `#0091FF`+`rgba(255,255,255,0.08)` / `rgba(255,255,255,0.03)` |
| unfilled, idle / clicked | `rgba(0,0,0,0.1)` / `rgba(0,0,0,0.19)` | `rgba(255,255,255,0.1)` / `rgba(255,255,255,0.19)` |
| inactive window, filled / unfilled | `rgba(0,0,0,0.1)` / `rgba(0,0,0,0.1)` | `rgba(255,255,255,0.1)` / `rgba(255,255,255,0.1)` |
| tick / centre tick / disabled tick | `rgba(0,0,0,0.25)` / `rgba(0,0,0,0.85)` / `rgba(0,0,0,0.1)` | same three |
The knob is `#FFFFFF` with `0 1px 5px rgba(0,0,0,0.1)`, registered as `--mac-slider-knob-bg` and `--mac-slider-knob-shadow`. The kit defines `component.knobSlider.light` only — there is no `dark` entry — so the Dark register entry is a documented fallback that reuses the measured Light knob, which is what macOS draws in both themes.
**Consumes.** `--mac-accent`, `--mac-fill-primary`, `--mac-radius-pill`, `--mac-label-secondary`, and the page-written `--mac-slider-progress`.

```html
<label class="mac-slider"><span>Volume</span><input class="mac-slider__input" type="range" min="0" max="100" value="60" aria-label="Volume"></label>
<!-- The same page's stylesheet. -->
<style>
  .mac-slider { display: grid; gap: 4px; font-size: var(--mac-text-body-size); color: var(--mac-label-secondary); }
  .mac-slider__input { -webkit-appearance: none; appearance: none; width: 100%; height: 20px; background: none; }  /* the kit draws the track 140px long; the shipped control takes its parent's width */
  .mac-slider__input::-webkit-slider-runnable-track { height: 6px; border-radius: var(--mac-radius-pill); background: var(--mac-fill-primary); }  /* 6px at 3 Rg, 4px at mini and small */
  .mac-slider__input::-webkit-slider-thumb { -webkit-appearance: none; appearance: none; width: 20px; height: 16px; margin-top: -5px; border-radius: var(--mac-radius-pill); background: var(--mac-slider-knob-bg); box-shadow: var(--mac-slider-knob-shadow); }  /* token: component.knobSlider.light.idle */
  .mac-slider__input:focus-visible::-webkit-slider-thumb { box-shadow: var(--mac-slider-knob-shadow), 0 0 0 3.5px rgba(0, 136, 255, 0.25), 0 0 0 1px rgba(0, 136, 255, 0.15); }
</style>
```
The filled portion of the track is the one part CSS cannot reach from the thumb: a range input has a single track background. Draw it either as a second absolutely positioned element above the track or as `background-image: linear-gradient(90deg, var(--mac-accent) 0 var(--mac-slider-progress), var(--mac-fill-primary) 0)` with `--mac-slider-progress` set from script.

**One shape or two.** The sheet's slider rules name `.mac-slider` and `.mac-slider__input` in the same list (the sheet's `.mac-slider, .mac-slider__input` rule), so the class may sit on the input itself or on a wrapper around it; the sheet's own usage comment puts it straight on `<input type="range">`. Use the bare input when the control needs no label element and the wrapper above when you want the visible label or a readout beside the track.

**The fill property is `--mac-slider-progress`.** The sheet's slider rule reads `var(--mac-slider-progress, var(--value, 50%))`, so `--value` still works and is honoured as a fallback, but it is not the name to write: `--mac-slider-progress` is the contract, and it is the one `--mac-` property in the package that the page writes rather than the sheet.

**A dead property photographs perfectly.** The filled run is a pair of stops inside one `linear-gradient()`, so a property the sheet does not read changes nothing and the control still renders a plausible slider. The check that separates a working property from a dead one is three copies of one page differing only in the property, screenshotted and scanned by pixel column: with no property the blue run ends at `x=149` (the input's own 40%), with `--value: 90%` at `x=261`, and with `--mac-slider-progress: 90%` at `x=261` as well — the last two PNGs are byte-identical. If the run does not move between the first two, the property is not being read.

### 7.2 Stepper
**Anatomy.** `Steppers/Light/Content Area/3 Rg` is a 20x24 symbol made of two 20x12 halves with no gap. `Button - Up` is 20x12 filled `rgba(0,0,0,0.08)` with a chevron-up glyph at `x=0 y=0.5 w=20 h=11.5` (SFPro-Medium 13px, `#000000@0.85`); `Button - Down` is 20x12 with the chevron-down at `x=0 y=0 w=20 h=11.5`. The row is 84px wide at regular; the control box is 13x16 mini, 17x20 small, 20x24 regular, 23x28 large, 30x36 xlarge, and the row 77 / 81 / 84 / 87 / 94.
**Appearance.** The bounded fill for the surface, split vertically. Over-glass uses `rgba(0,0,0,0.12)`+`rgba(0,0,0,0.07)` with a `#363636` label; Content Area uses `rgba(0,0,0,0.08)` with `--mac-label-primary`. **Consumes.** `--mac-on-content-bordered-idle-bg`, `--mac-on-content-bordered-clicked-bg`, `--mac-label-primary`, `--mac-glyph-neutral`, `--mac-separator`, `--mac-control-height-regular`, `--mac-radius-well-regular`. The shipped `.mac-stepper` is the composite row — `__field` 64px plus `__buttons` 20px, 84px at regular — and draws its chevrons as `::before` border triangles. The standalone 20x24 two-half column above is registered as `.mac-stepper--bare`; it has no field, so the column itself takes the panel fill and the left-hand rounding.

```html
<div class="mac-stepper">
  <input class="mac-stepper__field" type="text" value="12" aria-label="Quantity">
  <div class="mac-stepper__buttons">
    <button class="mac-stepper__button" aria-label="Increase"></button>
    <button class="mac-stepper__button mac-stepper__button--down" aria-label="Decrease"></button>
  </div>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-stepper { display: inline-flex; align-items: stretch; height: var(--mac-control-height-regular); }  /* 84px row = 64px well + 20px buttons */
  .mac-stepper__field { width: 64px; border: 1px solid var(--mac-input-border-idle); border-right: 0; border-radius: var(--mac-radius-well-regular) 0 0 var(--mac-radius-well-regular); background: var(--mac-input-bg-idle); color: var(--mac-label-primary); font: inherit; font-weight: var(--mac-weight-medium); text-align: center; }
  .mac-stepper__buttons { display: flex; flex-direction: column; width: 20px; border: 1px solid var(--mac-input-border-idle); border-radius: 0 var(--mac-radius-well-regular) var(--mac-radius-well-regular) 0; background: var(--mac-on-content-bordered-idle-bg); overflow: hidden; }
  .mac-stepper__button { flex: 1 1 0; display: flex; align-items: center; justify-content: center; padding: 0; border: 0; background: transparent; color: var(--mac-glyph-neutral); }
  .mac-stepper__button + .mac-stepper__button { box-shadow: inset 0 1px 0 var(--mac-separator); }
  .mac-stepper__button:active { background: var(--mac-on-content-bordered-clicked-bg); }
  .mac-stepper__button::before { content: ""; width: 0; height: 0; border-left: 3.5px solid transparent; border-right: 3.5px solid transparent; border-bottom: 4px solid currentColor; }  /* the up chevron */
  .mac-stepper__button--down::before { border-bottom: 0; border-top: 4px solid currentColor; }  /* the down chevron */
</style>
```
The two buttons are empty on purpose: each chevron is the button's own `::before`, so a glyph inside the button paints a second chevron next to the first.

The standalone box is the same control with no field:

```html
<div class="mac-stepper--bare">
  <div class="mac-stepper__buttons">
    <button class="mac-stepper__button" aria-label="Increase"></button>
    <button class="mac-stepper__button mac-stepper__button--down" aria-label="Decrease"></button>
  </div>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-stepper--bare { display: inline-flex; width: 20px; height: var(--mac-control-height-regular); }  /* the 20x24 box: 13/17/20/23/30 mini..xlarge */
  .mac-stepper--bare .mac-stepper__buttons { width: 100%; border: 1px solid var(--mac-input-border-idle); border-radius: var(--mac-radius-control-regular); background: var(--mac-on-content-bordered-idle-bg); }  /* was 0 r r 0: there is no field to abut */
  .mac-stepper__buttons { display: flex; flex-direction: column; overflow: hidden; }
  .mac-stepper__button { flex: 1 1 0; display: flex; align-items: center; justify-content: center; padding: 0; border: 0; background: transparent; color: var(--mac-glyph-neutral); }
  .mac-stepper__button + .mac-stepper__button { box-shadow: inset 0 1px 0 var(--mac-separator); }
  .mac-stepper__button:active { background: var(--mac-on-content-bordered-clicked-bg); }
  .mac-stepper__button::before { content: ""; width: 0; height: 0; border-left: 3.5px solid transparent; border-right: 3.5px solid transparent; border-bottom: 4px solid currentColor; }
  .mac-stepper__button--down::before { border-bottom: 0; border-top: 4px solid currentColor; }
</style>
```

### 7.3 Progress indicator
The anatomy extractor matched neither progress symbol (`components_anatomy.md` — the analysis workspace, outside this package and not shipped — records `_no symbol matched_` for both families), so the geometry below is measured from `metrics.json` and the metric tokens. Both families are drawn 140px on the long axis; that is the drawn instance, not a component width — the shipped control is `width: 100%` with a width floor.
**Linear, indeterminate.** `…/Linear/Indeterminate/2 Sm` is 140x6 and `/3 Rg` is 140x10: owner radius pill, border `rgba(0,0,0,0.07)` 0.5px **inside**, fill `rgba(0,0,0,0.06)`. The runner is a pill `Mask` inside a `Color` rectangle at `x=28 w=84` — 60% of the track, starting 28px in. That is the kit's frozen frame of the animation, so animate an 84px bar across the full width.
**Linear, determinate.** Same owner; a `Color` rectangle at `x=0 y=0 w=W*N h=H` radius pill, filled `#0088FF` when active and `rgba(0,0,0,0.1)` when inactive. Measured widths on the 140px drawing: 0% → 10, 25% → 35, 50% → 70, 75% → 105, 100% → 140. The 0% figure is a floor, not a rounding: the filled shape at 0% measures `10x10` at `3 Rg` and `8x6` at `2 Sm`, so a bar with nothing to report still draws `--mac-progress-floor-regular` (10px), and under `--mac-progress--small` it draws `--mac-progress-floor-small` (8px) — which is not the 6px height of the small bar.
**Circular, indeterminate.** `3 Rg` is 32x32 and `2 Sm` is 16x16: eight pill spokes 4x10 (regular) or 2x5 (small), one per 45 degrees from 12 o'clock at `x=14 y=0`, clockwise.

| Spoke | Regular frame | Small frame | Opacity |
|---|---|---|---|
| 1 (12 o'clock) | 14,0 | 7,0 | 0.55 |
| 2 | 21.78,3.22 | 10.89,1.61 | 0.06 |
| 3 | 25,11 | 12.5,5.5 | 0.13 |
| 4 | 21.78,18.78 | 10.89,9.39 | 0.20 |
| 5 | 14,22 | 7,11 | 0.27 |
| 6 | 6.22,18.78 | 3.11,9.39 | 0.34 |
| 7 | 3,11 | 1.5,5.5 | 0.41 |
| 8 | 6.22,3.22 | 3.11,1.61 | 0.48 |
The alpha ladder is the animation: every spoke keeps its opacity and the ladder rotates, which is why a spinner built from eight spans and `steps(8)` matches the kit and a rotating `border` arc does not.
**Circular, determinate.** `3 Rg` is 32x32: a `Track` ring 5px wide (a 22x22 hole at 5,5) filled `rgba(255,255,255,0.08)` with an inner `rgba(255,255,255,0.04)` shadow, the filled arc in `#0088FF`, and a 5x5 `End Cap` oval where the arc terminates. 75% adds a 16x16 `Cut` rectangle plus the cap; 50% a 16x32 cut; 25% a 16x16 cut at 2.5,0. The cuts are boolean-operation sources, not visible geometry. In CSS the same ring is `conic-gradient(var(--mac-accent) 0 270deg, var(--mac-fill-tertiary) 0)` masked to an annulus.
**Appearance.** `component.track.light.filledIdle` is `#0088FF` over a `rgba(0,0,0,0.06)` track with a `rgba(0,0,0,0.07)` inset border. Progress uses the accent, never a tint derived from it. The track pair is a measured literal, not a `--mac-track-*` token: the fill and the 0.5px inset ring are written as two colours with the Dark pair (`rgba(255,255,255,0.08)` / `rgba(255,255,255,0.04)`) named beside them. It is deliberately not glass-aware — the kit measures no over-glass progress track, so there is no Over-glass variant to switch to.
**Consumes.** `--mac-progress-bar-small` (6px), `--mac-progress-bar-regular` (10px), `--mac-progress-floor-small` (8px), `--mac-progress-floor-regular` (10px), `--mac-progress-spinner-small` (16px), `--mac-progress-spinner-regular` (32px), `--mac-accent`, `--mac-radius-pill`.

```html
<div class="mac-progress" role="progressbar" aria-valuenow="50" aria-valuemin="0" aria-valuemax="100"><div class="mac-progress__fill"></div></div>
<div class="mac-spinner" role="progressbar" aria-label="Loading"><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div>
<!-- The same page's stylesheet. -->
<style>
  .mac-progress { width: 100%; height: var(--mac-progress-bar-regular); border-radius: var(--mac-radius-pill); background: rgba(0, 0, 0, 0.06); box-shadow: inset 0 0 0 0.5px rgba(0, 0, 0, 0.07); overflow: hidden; }  /* 10px tall at 3 Rg, 6px at 2 Sm; the kit draws it 140px wide, the shipped control takes its parent's width */
  .mac-progress--small { height: var(--mac-progress-bar-small); }
  .mac-progress__fill { width: 50%; height: 100%; min-width: var(--mac-progress-floor-regular); border-radius: inherit; background: var(--mac-accent); }  /* 0% still draws 10px; measured 50% of the 140px drawing = 70px */
  .mac-progress--small .mac-progress__fill { min-width: var(--mac-progress-floor-small); }  /* 0% at 2 Sm draws 8px, not 6 */
  .mac-spinner { position: relative; width: var(--mac-progress-spinner-regular); height: var(--mac-progress-spinner-regular); animation: mac-spin var(--mac-duration-slow) steps(8) infinite; }  /* derived timing */
  .mac-spinner span { position: absolute; top: 0; left: 14px; width: 4px; height: 10px; border-radius: var(--mac-radius-pill); background: var(--mac-label-primary); transform-origin: 2px 16px; }  /* the measured 4x10 spoke and its 12 o'clock frame */
  .mac-spinner span:nth-child(1) { opacity: 0.55; }
  .mac-spinner span:nth-child(2) { opacity: 0.06; transform: rotate(45deg); }
  .mac-spinner span:nth-child(3) { opacity: 0.13; transform: rotate(90deg); }
  .mac-spinner span:nth-child(4) { opacity: 0.20; transform: rotate(135deg); }
  .mac-spinner span:nth-child(5) { opacity: 0.27; transform: rotate(180deg); }
  .mac-spinner span:nth-child(6) { opacity: 0.34; transform: rotate(225deg); }
  .mac-spinner span:nth-child(7) { opacity: 0.41; transform: rotate(270deg); }
  .mac-spinner span:nth-child(8) { opacity: 0.48; transform: rotate(315deg); }
  @keyframes mac-spin { to { transform: rotate(360deg); } }
</style>
```

## 8. Menus, toolbar, sidebar, list
### 8.1 Menu, menu item and keyboard shortcut
**Anatomy.** `Menus/<theme>/Regular/…` items are 160px wide; item height is 24 regular, 22 small, 19 mini. Inside a 24px item: a `Symbol` column 11x16 (9x16 small, 7x16 mini), a `Checkmark/On` and `Checkmark/Off` pair 4x16 each, and a keyboard-shortcut column 66x26 regular (54x16 small, 44x16 mini). In that column the modifier glyphs are 12x16 each at `x=40.5`, 27, 13.5 and 0 (command, shift, option, control) and the key run is a 12x24 SFPro-Medium 13px `#B2B2B2`. `Separator` is 11px tall at regular (11.5 small, 19 mini); `Header` is 24px (21.5 small, 19 mini). The standalone `Keyboard Shortcuts/Command (…)` and `Shift (…)` symbols are 12x16.
The panel is `glass.Menus`: light `rgba(230,230,230,0.55)`, dark `rgba(90,90,90,0.5)`, radius `--mac-radius-menu` (8px), over seven shadow layers — a menu is one of the surfaces where a single-layer shadow is always wrong.

| Layer | Value (both themes unless noted) |
|---|---|
| 1 | `0 4px 24px 0 rgba(0,0,0,0.3)` |
| 2 | `0 0 0 0.5px rgba(0,0,0,0.2)` light / `rgba(0,0,0,0.8)` dark |
| 3 / 4 | `0 -4px 8px -4px #0D0D0D` / `0 4px 8px -4px #0D0D0D` |
| 5 / 6 | `0 -0.5px 0 0 #262626` / `0 0.5px 0 0 #262626` |
| 7 | `0 0 0 1px rgba(102,102,102,0.15)` light / `rgba(102,102,102,0.4)` dark |
A header follows the menu's own type rather than dropping to a caption: `Menus/Light/Regular/Header` is one `SFPro-Bold` 13px run at `#737373` (`--mac-label-secondary`) in a 24px row, and `Menus/Light/Mini/Header` a 10px bold one in a 19px row — the same size as that menu's items, in bold.
**Appearance.** Hover and selection use `color.fill.*`; a selected item's label uses the `component.selectionLabel` selected ladder (`#FFFFFF` primary, then 0.55 / 0.25 / 0.1 / 0.05 / 0.025 white). The shortcut column is `#B2B2B2` in both themes — deliberately lower contrast than the label, and not to be promoted to `--mac-label-primary`. A destructive item takes `--mac-destructive`.
**Consumes.** `--mac-fill-tertiary`, `--mac-label-primary`, `--mac-destructive`, `--mac-separator`, `--mac-radius-menu`, `--mac-text-body-size`.

```html
<div class="mac-menu" role="menu">
  <div class="mac-menu__header">Sort By</div>
  <button class="mac-menu-item" role="menuitemradio" aria-checked="true"><svg class="mac-icon mac-menu-item__check" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 8.5 6.5 11.5 12.5 5"/></svg><span class="mac-menu-item__label">Name</span><span class="mac-menu-item__shortcut">A</span></button>
  <div class="mac-menu__separator" role="separator"></div>
  <button class="mac-menu-item mac-menu-item--destructive" role="menuitem"><span class="mac-menu-item__check"></span><span class="mac-menu-item__label">Move to Trash</span></button>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-menu { width: 160px; padding: 4px 0; border-radius: var(--mac-radius-menu); background: var(--mac-glass-menus-bg); backdrop-filter: blur(var(--mac-blur-menu)); box-shadow: var(--mac-glass-menus-shadow); font-size: var(--mac-text-body-size); line-height: var(--mac-text-body-line); color: var(--mac-label-primary); }  /* token: glass.Menus, light (20px backdrop); dark fill rgba(90, 90, 90, 0.5) */
  .mac-menu-item { display: flex; align-items: center; gap: 8px; width: 100%; height: var(--mac-control-height-regular); padding: 0 10px 0 6px; border: 0; background: none; color: inherit; font: inherit; text-align: left; }
  .mac-menu__header { display: flex; align-items: center; height: var(--mac-control-height); padding: 0 8px; color: var(--mac-label-secondary); font-size: inherit; line-height: inherit; font-weight: var(--mac-weight-bold); }  /* Menus/Regular/Header: a 13px bold run at #737373 in a 24px row */
  .mac-menu-item:hover { background: var(--mac-fill-tertiary); }  /* rgba(0, 0, 0, 0.05) */
  .mac-menu-item__check { width: 11px; height: 16px; }  /* the measured checkmark gutter */
  .mac-menu-item__label { flex: 1 1 auto; }
  .mac-menu-item__shortcut { color: #B2B2B2; }  /* the measured shortcut column */
  .mac-menu__separator { height: 11px; background: linear-gradient(transparent 5px, var(--mac-separator) 5px, var(--mac-separator) 6px, transparent 6px); }
  .mac-menu-item--destructive { color: var(--mac-destructive); }
</style>
```

### 8.2 Toolbar and toolbar item
**Anatomy.** Toolbar-band controls live at `Titlebars and Toolbars/<theme>/XL/<family>`: every one is 36px tall with a **pill** radius, and button rows step 36 / 73 / 110 / 147 / 184 / 221 for one to six buttons — a 37px pitch. Search is 159x36, pop-up 62x36, pulldown 50x36; a toolbar segmented control is 75 wide for two items then 110 / 145 / 180 / 215 (35px per extra item). The medium band uses the same families at 24px — search 149x24, pop-up 62x24, pill radius, segmented items 24x20 — and `Separator - Active` / `- Inactive` is 3x16.
**Appearance.** This is the one place the kit's fill stack is not an alpha pair. The toolbar band is `glass."Regular - Small"`: four light fill layers (`rgba(0,0,0,0.25)`, `rgba(255,255,255,0.25)`, `rgba(68,68,68,0.6)`, `rgba(248,248,248,0.2)`) over thirteen shadow layers; dark is `#000000` plus `rgba(153,153,153,0.17)`. An inactive window's band drops to `rgba(0,0,0,0.02)` light / `rgba(255,255,255,0.05)` dark with a three-layer shadow (`0 0 0 0.5px #EBEBEB`, `-0.75px 0 0 -0.25px #F2F2F2`, `0.75px 0 0 -0.2px #F2F2F2`). Both stacks are in the token file as `glass.*`. Do not approximate them with one blur.
**Consumes.** `--mac-glass-*`, `--mac-label-primary`, `--mac-radius-pill`, `--mac-separator`.

```html
<div class="mac-toolbar" role="toolbar" aria-label="Document">
  <button class="mac-toolbar__item" aria-label="Sidebar"><svg class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><rect x="1.75" y="2.75" width="12.5" height="10.5" rx="2"/><path d="M6 2.75V13.25"/></svg></button>
  <span class="mac-toolbar__separator" role="separator"></span>
  <div class="mac-search-wrap"><input class="mac-search" type="search" placeholder="Search" aria-label="Search"></div>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-toolbar { display: flex; align-items: center; gap: 1px; height: 52px; padding: 0 8px; background: var(--mac-glass-regular-small-bg); backdrop-filter: blur(6px); box-shadow: var(--mac-glass-regular-small-shadow); }  /* glass."Regular - Small", all four fills and all thirteen shadows */
  .mac-toolbar__item { display: grid; place-items: center; width: 36px; height: 36px; padding: 0; border: 0; border-radius: var(--mac-radius-pill); background: rgba(0, 0, 0, 0.02); color: var(--mac-label-primary); }  /* measured XL button and its 37px pitch */
  .mac-toolbar__item:active { background: var(--mac-fill-primary); }
  .mac-toolbar__separator { width: 3px; height: 16px; background: var(--mac-separator); }  /* measured separator */
  .mac-search-wrap { position: relative; display: flex; align-items: center; width: 159px; height: 36px; }
</style>
```

### 8.3 Sidebar row
**Anatomy.** Sidebar examples are 256px wide and 648 / 816 / 974 tall (small, medium, large). A row is 240px wide; its height is 40 large, 32 medium, 24 small. The row's `Leading` group sits at `x=14` and the icon fills it, so the icon column is `x=14…38` at large and `x=14…34` at medium and the label frame starts at `x=42` at large and `x=38` at medium — a 4px icon-to-label gap. The frame the kit records for that label (`x=28`, `y=10 w=30 h=20`) is group-relative, not absolute: 14 + 28 = 42, and 14 + 58 = 72 = 42 + 30 closes the group. A row of the `Folders` family carries a 16px disclosure triangle in front of the icon, and everything shifts with it: its `Leading` group starts at `x=12`, the triangle spans `x=12…28`, the 24px icon `x=32…56` and the label frame `x=60`, on the same 4px gaps — measured on `Sidebars/Light/Large/Folders/Level 1 - Default`, whose label carries `#363636`, SFPro-Medium 15px and the group-relative frame `x=48 y=10 w=31 h=20`. The label is SFPro-Medium 15px at large and 13px at medium, line height 20. The trailing detail column is 41px wide ending at `x=238`. On the Medium row the kit's `Trailing` group is `[202, 0, 36, 32]`, ending 2px from the row's right edge, while the sheet's symmetric 14px right inset puts a detail's right edge at 226 row-relative. Two pixels against fourteen is not a pair of insets the kit would draw, so read that frame as a hold-all around a variable-width detail rather than a measured inset: the difference is open, not resolved. The icon box is 24x40 at large (20x32 medium, 16x24 small). A section header is 240x20 at large and 18 tall at medium and small, with SFPro-Bold 13px text at `y=2` coloured `#B2B2B2` and a disclosure-plus-detail `Stack` at `x=204`.
The selected row's background is `x=-4 w=248` — 4px wider than the row on each side, the full sidebar width minus 4px side insets — radius 8 (`--mac-radius-sidebar-row`), `rgba(0,0,0,0.11)` light and `rgba(255,255,255,0.11)` dark (`--mac-sidebar-selected-bg`). The kit draws a background shape for `Level 0 - Selected` only: idle, hover and disabled rows carry none in any size or theme, so a hover fill is a decision, not a value to copy.
**How the sheet draws that fill.** Not as a `background` on the row, but as a `::before` on it: `content: ""; position: absolute; inset: 0 -4px; z-index: -1; border-radius: var(--mac-radius-sidebar-row); background: var(--mac-sidebar-selected-bg)`. Three consequences worth knowing. The 248px rect is the row plus 4px of bleed on each side, which is why `.mac-sidebar` ships `padding: var(--mac-space-8)` — 8px — and the row still begins 4px inside the pane's edge. `z-index: -1` puts the fill above the sidebar's own background and below the row's text. And the fill attaches to the row element itself, so a row written as bare text, with no `__label` child, is filled exactly the same way.
**How to mark the selected row.** The fill's selector list accepts `.mac-sidebar-item--selected`, `[aria-selected="true"]`, `[aria-current="true"]` and `[aria-current="page"]`. Prefer `aria-current="page"` on a row that is a link inside a `<nav>`: `aria-selected` is not valid ARIA on an `<a>`, and `aria-current="true"` is legal but vaguer about which row is the page. The class is the escape hatch for a row that is not a link.

| Row state | Background | Label |
|---|---|---|
| Idle | none | `--mac-label-vibrant-primary` |
| Hover | none in the kit; `--mac-fill-quinary` if you add one | `--mac-label-vibrant-primary` |
| Selected | `--mac-sidebar-selected-bg` (`rgba(0,0,0,0.11)` light / `rgba(255,255,255,0.11)` dark), radius `--mac-radius-sidebar-row` (8px) | `--mac-label-vibrant-primary` |
| Inactive window | the surface switches to `--mac-sidebar-bg-inactive`; the selected row keeps its fill | `--mac-label-vibrant-primary` |
**Appearance.** The sidebar is a distinct surface: `rgba(250,250,250,0.8)` light active, `#F4F4F4` inactive, `rgba(12,12,12,0.85)` dark active, `rgba(46,46,46,0.85)` dark inactive. It is not a `<div>` with a grey background — it carries its own vibrancy, its own active/inactive pair and its own row geometry.
**Consumes.** `--mac-sidebar-bg`, `--mac-sidebar-bg-inactive`, `--mac-sidebar-selected-bg`, `--mac-radius-sidebar-row`, `--mac-label-vibrant-primary`, `--mac-weight-medium`, `--mac-label-tertiary`, `--mac-fill-quinary`, `--mac-space-4`.

```html
<nav class="mac-sidebar" aria-label="Library">
  <div class="mac-sidebar__header">Favorites</div>
  <a class="mac-sidebar-item mac-sidebar-item--selected" href="#" aria-current="page"><svg class="mac-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><path d="M1.75 4.25A1.5 1.5 0 0 1 3.25 2.75h2.4l1.6 1.9h5.5a1.5 1.5 0 0 1 1.5 1.5v5.6a1.5 1.5 0 0 1-1.5 1.5H3.25a1.5 1.5 0 0 1-1.5-1.5Z"/></svg><span class="mac-sidebar-item__label">Documents</span><span class="mac-sidebar-item__detail">12</span></a>
  <a class="mac-sidebar-item" href="#"><span class="mac-sidebar-item__label">Downloads</span></a>
</nav>
<!-- The same page's stylesheet. -->
<style>
  .mac-sidebar { width: 256px; padding: var(--mac-space-8); background: var(--mac-sidebar-bg); backdrop-filter: blur(var(--mac-blur-sidebar)); }  /* 8px side padding, as the sheet ships: the 240px row starts 4px inside the pane and the selected fill bleeds 4px further with inset: 0 -4px; 100px Light / 80px Dark backdrop */
  .mac-sidebar__header { height: 20px; padding: 0 12px; font-size: var(--mac-text-body-size); font-weight: var(--mac-weight-bold); line-height: var(--mac-text-body-line); color: var(--mac-label-tertiary); }  /* #B2B2B2 measured, SFPro-Bold 13px */
  .mac-sidebar-item { position: relative; display: flex; align-items: center; gap: var(--mac-space-4); height: 40px; padding: 0 14px; border-radius: var(--mac-radius-sidebar-row); color: var(--mac-label-vibrant-primary); font-weight: var(--mac-weight-medium); text-decoration: none; font-size: 15px; line-height: 20px; }  /* the kit's Large row: 14px inset + 24px icon + 4px gap puts the label at x=42, and the label is SFPro-Medium in every state. The sheet ships the same 14px inset and 4px gap on its 32px Medium row, and `position: relative` is what the fill below is positioned against */
  .mac-sidebar-item__label { flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }  /* the sheet's own label rule, `.mac-sidebar-item__label` */
  .mac-sidebar-item__detail { color: var(--mac-label-secondary); }
  .mac-sidebar-item--selected::before { content: ""; position: absolute; inset: 0 -4px; z-index: -1; border-radius: var(--mac-radius-sidebar-row); background: var(--mac-sidebar-selected-bg); }  /* the fill is a pseudo-element, not a background on the row: it bleeds 4px past each side, z-index: -1 keeps it above the sidebar's own background and under the row's text, and a row written as bare text is filled the same way. The label keeps its own colour, and a row selected in a background window keeps the fill */
</style>
```
The example is the kit's Large row: 40px tall with a 15px Medium label. The sheet ships the Medium row — 32px, `--mac-control-font` (13px), `--mac-weight-medium` — so the same markup renders one rung smaller on a page that links it.

### 8.4 List and table row
**Anatomy.** This is the one component in this file with no measurement behind it: the kit has no Lists or Table Views page, so nothing here is drawn. The shipped row is **derived** from the control ladder — a 28px minimum (`--mac-control-height-large`), an 8px inset (`padding: 0 8px`), an 8px gap (`--mac-space-8`) and the regular control radius — and all four are derivations, not values you can check against a symbol. A table header is one step quieter — `--mac-label-secondary`, the same height, with a 1px `--mac-separator` rule beneath.
**Appearance.** Default rows are transparent over the content surface and `:hover` takes `--mac-fill-quinary` (`rgba(0,0,0,0.02)` light, `rgba(255,255,255,0.02)` dark — one rung above the surface). Selected rows take `--mac-control-on-idle` — `#0088FF` light, `#0091FF` plus a 5% white overlay dark — with the selected label ladder (`--mac-label-on-accent` primary, then `--mac-label-on-accent-secondary` at 0.55, on down to 0.025 white), and the row's detail keeps that same quieter rung. It is a *control* fill and not `--mac-accent`: a page that re-points `--mac-accent` changes nothing about a selected row.
Alternating rows are the page's own, not shipped behaviour: `:nth-child(even)` is a stripe the sheet deliberately leaves out, and its list banner gives the reason — the row's own hover fill is `--mac-fill-quinary`, so a stripe in that fill makes every even row's hover invisible. A page that wants stripes picks a fill that is not the hover fill. The sheet also ships no inactive-window override for a list row, so a row selected in a background window keeps its accent fill; a page that wants the macOS background-window look writes it for itself — `.mac-window--inactive .mac-list-row--selected { background: var(--mac-control-on-inactive); }` (`rgba(0,0,0,0.14)` light, `rgba(255,255,255,0.10)` dark) — and that rule is page-authored, not shipped.
**Consumes.** `--mac-fill-quinary`, `--mac-control-on-idle`, `--mac-control-on-inactive` (a page-authored rule only), `--mac-label-primary`, `--mac-label-secondary`, `--mac-label-on-accent`, `--mac-label-on-accent-secondary`, `--mac-separator`, `--mac-control-height-large`, `--mac-radius-control-regular`, `--mac-space-8`, `--mac-text-body-*`.

```html
<div class="mac-list" role="listbox" aria-label="Files">
  <div class="mac-list-row mac-list-row--selected" role="option" aria-selected="true"><span class="mac-list-row__title">Report.pdf</span><span class="mac-list-row__detail">2.4 MB</span></div>
  <div class="mac-list-row" role="option" aria-selected="false"><span class="mac-list-row__title">Notes.txt</span><span class="mac-list-row__detail">4 KB</span></div>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-list { display: flex; flex-direction: column; background: var(--mac-window-bg); color: var(--mac-label-primary); font-size: var(--mac-text-body-size); line-height: var(--mac-text-body-line); }
  .mac-list-row { display: flex; align-items: center; gap: var(--mac-space-8); min-height: var(--mac-control-height-large); padding: 0 8px; border-radius: var(--mac-radius-control-regular); color: var(--mac-label-primary); }  /* the shipped derivation: a 28px minimum, an 8px inset and an 8px gap */
  .mac-list-row + .mac-list-row { box-shadow: inset 0 1px 0 var(--mac-separator); }  /* the separator is a sibling rule, not a border on every row */
  .mac-list-row:nth-child(even) { background: var(--mac-fill-quaternary); }  /* page-authored alternation, not shipped — and it must not use --mac-fill-quinary, which is this row's own hover fill */
  .mac-list-row:hover { background: var(--mac-fill-quinary); }  /* rgba(0, 0, 0, 0.02); after the stripe, so an even row still hovers */
  .mac-list-row__title { flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .mac-list-row__detail { flex: 0 0 auto; margin-left: auto; color: var(--mac-label-secondary); }
  .mac-list-row[aria-selected="true"], .mac-list-row--selected { background: var(--mac-control-on-idle); color: var(--mac-label-on-accent); }  /* not --mac-accent: #0088FF. Keep the attribute: (0,2,0) ties the stripe and wins by order, where the bare class is (0,1,0) and would lose on an even row */
  .mac-list-row[aria-selected="true"] .mac-list-row__detail, .mac-list-row--selected .mac-list-row__detail { color: var(--mac-label-on-accent-secondary); }  /* rgba(255, 255, 255, 0.55) */
</style>
```

## 9. Containers and chrome
### 9.1 Popover and tooltip
**Anatomy.** Popovers are authored as 230x230 canvases — twelve positions times two themes — so the arrow direction, not the panel, is what the twelve symbols vary; the radius is `--mac-radius-popover` (20px). Tooltips measure 98x19 with `--mac-radius-tooltip` = 0: the kit draws square corners, and that is the value, not an omission.
**Appearance.** A popover is `glass."Regular - Medium"`: light fills `rgba(255,255,255,0.7)` and `rgba(191,191,191,0.1)`; dark fills `rgba(26,26,26,0.5)`, `rgba(26,26,26,0.9)` and `#1A1A1A`; the shadow family is `Regular - Large` with a 46px first blur in light and 48px in dark. A tooltip is light `rgba(231,231,231,0.85)` or dark `rgba(38,38,38,0.8)`, with `0 2px 8px rgba(0,0,0,0.2)`, `0 0 2px rgba(0,0,0,0.4)`, a backdrop blur, and in dark an inner `rgba(255,255,255,0.15)` at spread 0.6. A popover built from `--mac-panel-bg` and one shadow reads as a card, not a glass surface.
**Anchoring.** Neither `.mac-popover` nor `.mac-menu` carries a `position` in the sheet, so a surface never places itself: the page wraps the trigger in a positioned element and gives the surface `position: absolute` against it (which also makes the panel the containing block for the arrow's own `position: absolute`). The arrow protrudes 6px past the panel — a 12px square rotated 45deg with 3px of itself under the edge — so the panel's top edge sits 6px below the trigger's bottom edge, while a menu takes no gap.
**Consumes.** `--mac-glass-*`, `--mac-radius-popover`, `--mac-radius-tooltip`, `--mac-label-primary`, `--mac-text-footnote-*`.

```html
<div class="mac-popover" role="dialog" aria-label="Size"><div class="mac-popover__arrow" aria-hidden="true"></div><p>280 x 192 pixels</p></div>
<div class="mac-tooltip" role="tooltip">Show the sidebar</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-popover { position: relative; width: 230px; padding: 12px; border-radius: var(--mac-radius-popover); background: var(--mac-glass-regular-medium-bg); backdrop-filter: blur(var(--mac-blur-popover)); box-shadow: var(--mac-glass-regular-medium-shadow); font-size: var(--mac-text-body-size); line-height: var(--mac-text-body-line); color: var(--mac-label-primary); }  /* glass."Regular - Medium", fill 1 of 2; the kit also blurs the popover's own fill layer at 46px */
  .mac-popover__arrow { position: absolute; top: -3px; left: 24px; width: 12px; height: 12px; transform: rotate(45deg); border-radius: 2px; background: rgba(255, 255, 255, 0.7); }  /* a 12x6 arrow is half a rotated square */
  /* check_style: allow-next-line MAC001 — rgba(231,231,231,0.85) is Tooltips.Light.fills, a measured kit literal with no token leaf */
  .mac-tooltip { display: inline-flex; align-items: center; height: 19px; padding: 0 6px; border-radius: var(--mac-radius-tooltip); background: rgba(231, 231, 231, 0.85); backdrop-filter: blur(45px); box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2), 0 0 2px rgba(0, 0, 0, 0.4); font-size: var(--mac-text-footnote-size); line-height: var(--mac-text-footnote-line); color: var(--mac-label-primary); white-space: nowrap; }  /* the measured tooltip blur is 45px; it is the one surface with no --mac-blur-* entry */
</style>
```

### 9.2 Alert
**Anatomy.** `Alerts/Light/Side by Side` is 260x170 and `Stacked` is 260x238 — the same content in a taller frame. The background symbol is 300x300 with radius 26. Inside: an `Icon` group at `16,20` holding a 72x72 icon with shadow `0 1px 2px rgba(0,0,0,0.25)`; a `Title and Description` group at `16,20 w=228 h=92` holding the title (SFPro-Bold 13px/16, `rgba(0,0,0,0.85)`, frame `6,0 w=216 h=16`) and the body (SFPro-Regular 13px/16, `#363636`, frame `6,26 w=216 h=64`); and a `Buttons` group at `16,126`. Side-by-side buttons are 110x28 with an 8px gutter at `x=0` and `x=118`; stacked buttons are 228x28 with a 6px gutter at `y=0`, `34` and `68`. Every alert button is 28px tall with a pill radius — not the regular button ladder, because an alert button is its own size.
**Appearance.** Background `glass."Regular - Large"`: light `rgba(255,255,255,0.7)` plus `rgba(191,191,191,0.1)` over eight shadow layers; dark `rgba(26,26,26,0.5)` twice plus `#1A1A1A` over nine. Buttons: light Cancel `rgba(0,0,0,0.07)`, Preferred `#0088FF`; dark Cancel `rgba(255,255,255,0.08)`, Preferred `#0091FF`; the destructive fill comes from its own symbol. The modal overlay behind an alert is `rgba(171,171,171,0.6)` light and `rgba(23,23,23,0.62)` dark.
**Consumes.** `--mac-glass-*`, `--mac-radius-alert`, `--mac-accent`, `--mac-destructive`, `--mac-fill-*`, `--mac-label-primary`, `--mac-label-secondary`, `--mac-label-on-accent`.

```html
<div class="mac-sheet-scrim">
  <div class="mac-alert" role="alertdialog" aria-labelledby="a1" aria-describedby="a2">
    <svg class="mac-alert__icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M7.13 2.6 1.4 12.4h13.2L8.87 2.6a1 1 0 0 0-1.74 0Z"/><path d="M8 6.25v3.25"/><circle cx="8" cy="11.4" r="0.85" fill="currentColor" stroke="none"/></svg>
    <h2 class="mac-alert__title" id="a1">Save this message as a draft?</h2>
    <p class="mac-alert__body" id="a2">You can find it again in Drafts.</p>
    <div class="mac-alert__buttons"><button class="mac-button mac-alert__button">Cancel</button><button class="mac-button mac-button--prominent mac-alert__button">Save</button></div>
  </div>
</div>
<!-- The same page's stylesheet. -->
<style>
  /* check_style: allow-next-line MAC001 — #ABABAB@0.6 is Alerts/Light/Window Modal Overlay, a measured kit literal with no token leaf */
  .mac-sheet-scrim { position: fixed; inset: 0; display: grid; place-items: center; background: rgba(171, 171, 171, 0.6); }  /* token: Alerts modal overlay; dark rgba(23, 23, 23, 0.62) */
  .mac-alert { width: 260px; padding: 20px 16px 16px; border-radius: var(--mac-radius-alert); background: var(--mac-glass-regular-large-bg); backdrop-filter: blur(46px); box-shadow: var(--mac-glass-regular-large-shadow); text-align: center; }  /* glass."Regular - Large", radius 26px; the kit blurs this fill layer at 46px and no --mac-blur-* entry covers the alert */
  .mac-alert__icon { width: 72px; height: 72px; color: var(--mac-label-primary); filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.25)); }  /* the measured icon box */
  .mac-alert__title { margin: 0 0 10px; font-size: var(--mac-text-body-size); line-height: var(--mac-text-body-line); font-weight: var(--mac-weight-bold); color: var(--mac-label-primary); }
  .mac-alert__body { margin: 0; font-size: var(--mac-text-body-size); line-height: var(--mac-text-body-line); color: var(--mac-label-secondary); }
  .mac-alert__buttons { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 18px; }  /* two 110px buttons in a 228px group */
  .mac-alert__button { width: 100%; height: 28px; border-radius: var(--mac-radius-button-large); }  /* pill at 28px */
</style>
```

### 9.3 Notification
**Anatomy.** `Notifications/Light/Single` is 344x78 with radius 20. App icon 32x32 at `4,11` inside a `Stack` at `10,12 w=40 h=54`; text stack at `58,12 w=232 h=32` holding the title (SFPro-Bold 13px/16, `#363636`) and the message (SFPro-Regular 13px/16, `#363636`); a `now` timestamp (SFPro-Regular 11px/14, centred, `#737373`) at `10,0 w=22 h=14`; a trailing 32x32 radius-6 image at `298,12`. `Stacked` wraps that in a 312x88 group of radius 22 with a blur.
**Appearance.** Light fills `rgba(191,191,191,0.25)` and `#1A1A1A`; dark fill `rgba(102,102,102,0.1)`. Seven shadow layers, listed with the rest of the material set in [`./02-color.md`](./02-color.md). Title and message both measure `#363636`: the message is *not* dimmed in the kit, so resist the instinct to drop it to `--mac-label-secondary`.
**Consumes.** `--mac-glass-*`, `--mac-radius-notification`, `--mac-label-primary`, `--mac-label-secondary`, `--mac-text-body-*`, `--mac-text-subheadline-*`.

```html
<div class="mac-notification" role="status">
  <div class="mac-notification__icon" aria-hidden="true"></div>
  <div><div class="mac-notification__title">Backup complete</div><div>142 files were copied to Documents.</div></div>
  <span class="mac-notification__time">now</span>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-notification { position: relative; display: grid; grid-template-columns: 40px 1fr 32px; align-items: start; gap: 14px; width: 344px; height: 78px; padding: 12px 10px; border-radius: var(--mac-radius-notification); background: var(--mac-glass-notification-bg); backdrop-filter: blur(var(--mac-blur-notification)); box-shadow: var(--mac-glass-notification-shadow); font-size: var(--mac-text-body-size); line-height: var(--mac-text-body-line); color: var(--mac-label-primary); }  /* the three measured stacks: icon, text, trailing image; 15px Light / 10px Dark backdrop */
  .mac-notification__icon { width: 32px; height: 32px; margin-top: 3px; border-radius: 7.2px; background: var(--mac-fill-primary); }  /* token: Forms service icon */
  .mac-notification__title { font-weight: var(--mac-weight-bold); }
  .mac-notification__time { position: absolute; top: 12px; right: 10px; font-size: var(--mac-text-subheadline-size); line-height: var(--mac-text-subheadline-line); color: var(--mac-label-tertiary); }  /* 11px/14, #737373 measured */
</style>
```

### 9.4 Window chrome
**Anatomy.** `Titlebars/Light/Window Controls/Standard/Active` is 68x14: three 14x14 ovals at `x=0`, `23`, `46` — Close, Minimize, Expand, in that order — each with an inner shadow at spread 0.5. Fills `#FF5C60`, `#FAC800`, `#35C759` with inner shadow `rgba(0,0,0,0.45)` when active; all three `rgba(0,0,0,0.15)` with inner shadow `rgba(0,0,0,0.06)` when inactive. The panel variant is 44x10 with three 10x10 ovals at `x=0`, `17`, `34` filled `rgba(255,255,255,0.17)`.

```text
68px = 3 * 14px ovals + 2 * 9px gaps   (0, 23, 46)
44px = 3 * 10px ovals + 2 * 7px gaps   (0, 17, 34)
```
The window title has two sizes and they are not interchangeable: `Title (no sidebar)` is 112x30 with an SFPro-Bold **13px** title; `Title (with sidebar)` is 113x30 with an SFPro-Bold **15px** title. Both carry a subtitle and a status line in SFPro-Medium 11px `#B2B2B2`, title frame `y=0 h=15`, subtitle `y=17`. Panel chrome (`…/Panel/Titlebar/Active`, 280x24) has a `rgba(60,60,67,0.12)` 1px outside border, an SFPro-Medium 11px title, and the compact 44x10 control cluster at `8,8`.
**Appearance.** The traffic-light fills are the kit's own values and are *not* `color.system.*` swatches: keep `#FF5C60` / `#FAC800` / `#35C759` for window chrome, and use the system ramp for controls. The rules behind them: light borders are black-alpha, dark borders white-alpha; dark disabled is dimmer than light disabled, never lighter.
**Consumes.** `--mac-radius-window`, `--mac-window-bg`, `--mac-panel-bg`, `--mac-separator`, `--mac-label-primary`, `--mac-label-tertiary`, `--mac-shadow-window-active`, `--mac-shadow-window-inactive`. The resize affordance is the bottom-right 16x16 corner: two diagonal rules in `--mac-label-quaternary` at 1px, inset 4px from each edge. Draw it — the browser's native `resize: both` handle is a different shape.

```html
<div class="mac-window">
  <header class="mac-titlebar">
    <div class="mac-window__traffic" aria-hidden="true"><span class="mac-window__light mac-window__light--close"></span><span class="mac-window__light mac-window__light--minimize"></span><span class="mac-window__light mac-window__light--expand"></span></div>
    <div class="mac-titlebar__leading"><span class="mac-titlebar__title">Report.rtf</span><span class="mac-titlebar__subtitle">Documents</span></div>
  </header>
  <div class="mac-window__body"></div>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-window { position: relative; width: 720px; border-radius: var(--mac-radius-window); background: var(--mac-window-bg); backdrop-filter: blur(var(--mac-blur-window)); box-shadow: var(--mac-shadow-window-active); overflow: hidden; }  /* radius 16px, two shadow layers; 100px Light / 80px Dark backdrop */
  .mac-titlebar { position: relative; display: flex; align-items: center; justify-content: center; height: 52px; border-bottom: 1px solid var(--mac-separator); }
  .mac-window__traffic { position: absolute; left: 8px; display: flex; gap: 9px; }  /* 14px ovals at 0/23/46 */
  .mac-window__light { width: 14px; height: 14px; border-radius: var(--mac-radius-pill); box-shadow: inset 0 0 0 0.5px rgba(0, 0, 0, 0.45); }
  /* check_style: allow-next-line MAC001 — the three stoplight ovals are drawn #FF5C60 / #FAC800 / #35C759 in Titlebars/*/Window Controls, distinct from color.system.1/.3/.4 */
  .mac-window__light--close { background: #FF5C60; }  /* the kit's chrome colours, not color.system.* */
  .mac-window__light--minimize { background: #FAC800; }  /* check_style: allow MAC001 — see the comment above */
  .mac-window__light--expand { background: #35C759; }  /* check_style: allow MAC001 — see the comment above */
  .mac-window--inactive .mac-window__light { background: rgba(0, 0, 0, 0.15); box-shadow: inset 0 0 0 0.5px rgba(0, 0, 0, 0.06); }
  .mac-titlebar__leading { display: grid; justify-items: center; line-height: 15px; }  /* the centred title cluster; the traffic lights sit outside the flow */
  .mac-titlebar__title { font-size: var(--mac-text-body-size); font-weight: var(--mac-weight-bold); color: var(--mac-label-primary); }  /* 13px, the no-sidebar title */
  .mac-titlebar__subtitle { font-size: var(--mac-text-subheadline-size); color: var(--mac-label-tertiary); }  /* 11px, #B2B2B2 measured */
  .mac-window__body::after { content: ""; position: absolute; right: 4px; bottom: 4px; width: 16px; height: 16px; background: repeating-linear-gradient(135deg, transparent 0 3px, var(--mac-label-quaternary) 3px 4px); }  /* the resize affordance */
</style>
```

### 9.5 Scrollbar, group box and colour well
**Anatomy.** Scrollbars are 12x64 vertical and 64x12 horizontal with no owner fill on the symbol — the track is transparent and only the thumb is drawn. Group boxes measure 100x100 with radius 12 and one fill layer, `rgba(0,0,0,0.03)` light / `rgba(255,255,255,0.03)` dark, and no border or shadow. A colour well is the bounded control box for its size class with a 1px `global.colorAreaOutline` (`rgba(0,0,0,0.1)`) so a light swatch does not vanish into a light surface, and a 0.5px black-alpha outline around the swatch area itself.
**Appearance.** Scrollbar thumb `color.fill.primary` (`rgba(0,0,0,0.1)` light, `rgba(255,255,255,0.1)` dark), radius pill, 12px across with a 2px inset. A track that paints a visible rail is wrong: macOS draws the thumb over the content and nothing else.
**Consumes.** `--mac-fill-primary`, `--mac-fill-secondary`, `--mac-fill-quaternary`, `--mac-radius-pill`, `--mac-radius-group-box`, `--mac-radius-control-*`, `--mac-control-height-*`.

```html
<div class="mac-scroll" tabindex="0"><div>Long content…</div></div>
<fieldset class="mac-group-box"><legend>General</legend><div>Automatically check for updates</div></fieldset>
<button class="mac-color-well" aria-label="Fill colour"><span class="mac-color-well__swatch" style="background: var(--mac-accent)"></span></button>
<!-- The same page's stylesheet. -->
<style>
  .mac-scroll { position: relative; overflow-y: auto; scrollbar-width: thin; scrollbar-color: rgba(0, 0, 0, 0.1) transparent; }
  .mac-scroll::-webkit-scrollbar { width: 12px; height: 12px; }  /* measured scrollbar size */
  .mac-scroll::-webkit-scrollbar-track { background: transparent; }  /* the kit draws no rail */
  .mac-scroll::-webkit-scrollbar-thumb { border: 2px solid transparent; border-radius: var(--mac-radius-pill); background-clip: content-box; background-color: var(--mac-fill-primary); }
  .mac-group-box { padding: 12px; border: 0; border-radius: var(--mac-radius-group-box); background: var(--mac-fill-quaternary); font-size: var(--mac-text-body-size); color: var(--mac-label-primary); }
  .mac-group-box legend { padding: 0 4px; font-weight: var(--mac-weight-bold); color: var(--mac-label-secondary); }
  .mac-color-well { display: grid; place-items: center; width: 48px; height: var(--mac-control-height-regular); padding: 0; border: 0; border-radius: var(--mac-radius-control-regular); background: var(--mac-fill-secondary); box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.1); }  /* token: global.colorAreaOutline */
  .mac-color-well__swatch { width: 40px; height: 16px; border-radius: 3px; box-shadow: inset 0 0 0 0.5px rgba(0, 0, 0, 0.1); }
</style>
```

### 9.6 Tab bar
**Anatomy.** `Titlebars and Toolbars/<theme>/Utility Panel/Tab Bar` is 220x30: five 44x28 buttons at `x=0`, `44`, `88`, `132`, `176` with `y=2` — a 44px pitch, 2px top inset, 28px tall tab. The utility-panel toolbar that hosts them (`…/Utility Panel/Toolbar with Tabs/Active`) is 280x56 with a title at `99.15,-0.5`, the tab bar at `30,23` (220x28) and the compact control cluster at `1,1`.
**Appearance.** An unselected tab has no fill at all. The selected tab carries the toolbar-band stack — light fills `rgba(0,0,0,0.25)`, `rgba(255,255,255,0.25)`, `rgba(68,68,68,0.6)`, `rgba(248,248,248,0.2)` over the thirteen-layer shadow set, radius 9, plus a 4/6 blur; dark fills `#000000` plus `rgba(153,153,153,0.17)` with the dark stack. The radius is 9 at a 28px height, which is the shape's own value and not the 6px control radius.
**Consumes.** `--mac-glass-*`, `--mac-label-primary`, `--mac-label-tertiary`.

```html
<div class="mac-tabbar" role="tablist" aria-label="Settings">
  <button class="mac-tabbar__tab mac-tabbar__tab--selected" role="tab" aria-selected="true">General</button>
  <button class="mac-tabbar__tab" role="tab" aria-selected="false">Advanced</button>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-tabbar { display: flex; height: 30px; padding-top: 2px; }  /* the measured tab bar box */
  .mac-tabbar__tab { width: 44px; height: 28px; padding: 0; border: 0; border-radius: 9px; background: none; color: var(--mac-label-tertiary); font-size: var(--mac-text-subheadline-size); line-height: var(--mac-text-subheadline-line); }  /* 44px pitch; the tab's own radius, not the 6px control radius */
  .mac-tabbar__tab--selected { background: var(--mac-glass-regular-small-bg); backdrop-filter: blur(6px); box-shadow: var(--mac-glass-regular-small-shadow); color: var(--mac-label-primary); }  /* glass."Regular - Small", fill 1 of 4 */
</style>
```

## Related
- [`./01-foundations.md`](./01-foundations.md) — the Liquid Glass model, the four elevation layers and the continuous-corner rule these components sit inside
- [`./02-color.md`](./02-color.md) — every colour referenced above, the semantic ladder, materials and vibrancy
- [`./03-typography.md`](./03-typography.md) — the eleven text styles quoted here as `--mac-text-*`
- [`./04-metrics.md`](./04-metrics.md) — the full size ladder, radii, paddings and hit targets
- [`./06-patterns.md`](./06-patterns.md) — whole-screen recipes assembled from these components
- [`./07-verification.md`](./07-verification.md) — the self-check that catches a control height or a radius that drifted off the ladder
- [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json) — the frozen values
- [`../tools/NAMING.md`](../tools/NAMING.md) — the `--mac-*` registry every `var()` above comes from
