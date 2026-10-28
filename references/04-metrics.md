# 04 — Metrics

**What this covers.** Every number that decides how big a macOS 27 control is and how far apart things sit: the control height ladder, the per-family exceptions to it, the four radius ladders plus the nine fixed radii, the measured label insets that act as horizontal padding, the minimum hit target, the spacing values the kit actually uses, the measured layout dimensions of windows, sidebars, toolbars, menus, popovers, tooltips, notifications and alerts, the backdrop blur radius of each surface, and the icon sizes with their gaps. It ends with a paste-ready custom-property block.

**Read it when** you are about to size a control, choose a radius, set a padding, place an icon, or lay out a window, sidebar or menu. Text sizes and line heights are owned by [03-typography.md](./03-typography.md); colours, fills and materials by [02-color.md](./02-color.md); the corner-smoothing model by [01-foundations.md](./01-foundations.md).

Two source rules govern everything below.

- The canonical values live in [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json), under `metric.*` (and `component.toggle.*`, `component.progress.*` for the families). They were measured from the Sketch symbols; `metric.$note` records the unit mapping: px at 1x, and macOS points equal CSS px.
- The source kit also contains **sample artboards**. A sample size is a drawing, not a specification. Every table below marks whether a number is a token rule, a value consistent across all five size classes of a family, a value measured in a single sample symbol, or absent from the kit. Where a number comes from one sample, it is labelled *sample*.

## Contents

1. [The control height ladder](#1-the-control-height-ladder)
2. [Per-family geometry](#2-per-family-geometry)
3. [Radii](#3-radii)
4. [Horizontal padding and insets](#4-horizontal-padding-and-insets)
5. [Hit targets](#5-hit-targets)
6. [Spacing](#6-spacing)
7. [Layout dimensions](#7-layout-dimensions)
8. [Icons](#8-icons)
9. [Paste-ready CSS](#9-paste-ready-css)
10. [Related](#related)

## 1. The control height ladder

| Size class | Height | Padding-x | Control radius | Button radius | Well radius | Checkbox radius | Font | Line |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mini | 16px | 7px | 4px | 4px | 4px | 3.5px | 10px | 13px |
| Small | 20px | 10px | 5px | 5px | 5px | 4.5px | 11px | 14px |
| Regular | 24px | 16px | 6px | 6px | 6px | 5.5px | 13px | 16px |
| Large | 28px | 16px | 7px | pill | 7px | 6.5px | 13px | 16px |
| XLarge | 36px | 16px | 9px | pill | 9px | 6.5px | 13px | 16px |

Sources: `metric.controlHeight`, `metric.controlPaddingX`, `metric.radius.{control,button,well,checkbox}`, `metric.controlFontSize`, `metric.controlLineHeight`. The height ladder is a rule for the whole package; the arithmetic that produces it (the line box plus equal vertical padding, and why the font stops growing at 13px) is in [01-foundations.md §5](./01-foundations.md#5-density).

**One ladder, several layouts on it.** A control's height comes from its size class; its width comes from content plus padding. The measured families that sit on the ladder:

| Family | Mini | Small | Regular | Large | XLarge |
| --- | --- | --- | --- | --- | --- |
| Buttons (three variants, sample label widths) | 41 / 63 / 68 × 16 | 50 / 73 / 78 × 20 | 66 / 94 / 99 × 24 | 66 / 94 / 99 × 28 | 66 / 94 / 99 × 36 |
| Text Fields | 120 × 16 | 120 × 20 | 120 × 24 | 120 × 28 | 120 × 36 |
| Steppers (two stacked buttons) | 13 × 8 | 17 × 10 | 20 × 12 | 23 × 14 | 30 × 18 |
| Slider rows | 140 × 16 | 140 × 20 | 140 × 24 | 140 × 28 | 140 × 36 |

Row heights are the rule; the widths are sample artboard widths (a 120px text field is the kit's drawing, not a target width). The stepper is the one family whose internal arithmetic is worth internalising: **each of its two buttons is half the row height**, measured at every rung — 8/16, 10/20, 12/24, 14/28, 18/36. Sidebar rows use a different naming axis — Small / Medium / Large are the *sidebar* sizes, at 24 / 32 / 40px — and are detailed in [§7](#7-layout-dimensions).

## 2. Per-family geometry

Each entry names the measured source symbol. Numbers marked *sample* come from a single drawing; numbers marked *consistent* hold across every size class of that family.

### Checkboxes and radios

| Property | Value | Status |
| --- | --- | --- |
| Row height | 14 / 18 / 24 / 28 / 36 | Rule (`metric.toggle.checkboxRow`) |
| Box (both families) | 16 × 16 | Rule (`metric.toggle.checkboxBox` = 16 at every size) |
| Box radius | 3.5 / 4.5 / 5.5 / 6.5 / 6.5 | Rule (`metric.radius.checkbox`) |
| Checkbox row width | 94 / 104 / 120 / 122 / 124 | Sample widths (label length differs) |
| Radio row width | 109 / 119 / 137 / 141 / 143 | Sample widths |
| Box vertical offset in the row | y = 4 in a 24px row | Measured, `Toggles - Checkboxes/…/3 Rg` |
| Label gap | box 16 wide at x = 0, label at x = 21 → 5px | Measured at 3 Rg |
| Radio label gap | circle 16 wide at x = 0, label group at x = 19 → 3px | Measured at 3 Rg |

The Mini row is 14px, two pixels shorter than a Mini control (16px). From Small upward the checkbox row height equals the control height. The box fill keys on **two** axes — state *and* activation — and the `3 Rg` symbols measure: an **unchecked** box is `rgba(0, 0, 0, 0.10)` in Light and `rgba(255, 255, 255, 0.10)` in Dark whether the window is Active or Inactive; a **checked or mixed** box in an Active (frontmost) window is the accent rather than a fill rung — `#0088FF` in Light, `#0091FF` plus `rgba(255, 255, 255, 0.05)` in Dark, both with a `#FFFFFF` mark; and the `rgba(0, 0, 0, 0.14)` Light / `rgba(255, 255, 255, 0.10)` Dark pair with `rgba(0, 0, 0, 0.70)` / `rgba(255, 255, 255, 0.70)` ink belongs only to the **Inactive** symbols, where the window is in the background — and where the Dark checked fill equals that theme's own unchecked fill, so only the ink separates the two states.
A disabled box keeps the accent while checked (`#0088FF` plus `rgba(0, 0, 0, 0.05)` in Light, `#0091FF` plus `rgba(255, 255, 255, 0.05)` in Dark) and falls to `rgba(0, 0, 0, 0.05)` / `rgba(255, 255, 255, 0.05)` when unchecked. The mixed dash is 6.5 × 2 with a 5px radius, the checked mark is 9.31 × 8.93. On **Over-glass** take the checked box from the `Active, Checked` symbols — `#0078F0` plus `rgba(0, 0, 0, 0.05)` in Light, `#0091FF` plus `rgba(255, 255, 255, 0.05)` in Dark, both with a `#FFFFFF` mark — because that surface's `Inactive` pairs are stale: on Light the `Inactive, Checked` and `Inactive, Mixed` boxes carry the OFF fill `rgba(0, 0, 0, 0.15)`, and on Dark the `Inactive, Unchecked` box carries the ON accent.

### Switch

| Property | Mini | Small | Regular | Large | XLarge |
| --- | --- | --- | --- | --- | --- |
| Switch `--mac-switch-w-*` × `--mac-switch-h-*` | 36 × 16 | 44 × 20 | 54 × 24 | 64 × 28 | 80 × 36 |
| Knob `--mac-switch-knob-w-*` × `--mac-switch-knob-h-*` | 21 × 13 | 26 × 16 | 32 × 20 | 38 × 24 | 47 × 30 |
| Knob inset `--mac-switch-knob-inset-*` / travel `--mac-switch-knob-travel-*` | 1.5 / 12 | 2 / 14 | 2 / 18 | 2 / 22 | 3 / 27 |

These are re-measured from the `Toggles - Switches` symbolMasters, and they are the *drawn* geometry: the switch is a `w × h` rectangle, the knob is a rectangle inset on all four sides, and `travel = w − knob-w − 2 × inset` is the only relationship an implementation needs — `transform: translateX(var(--mac-switch-knob-travel-regular))`. The knob is vertically centred at every rung (`h − 2 × inset` is the knob height), and the switch height equals the control height, so a switch row needs no extra vertical space — but a Mini switch is 16px against the 14px Mini checkbox row, so do not clip it to that row.

**There is no track to draw.** The kit also embeds a nested library `Knob` symbol sized 33 × 20 / 40 × 26 / 50 × 31 / 59 × 37 / 73 × 46; it is a padded asset that overflows the switch frame — at Regular it sits at x = −7, y = −3.5 while the drawn knob is 32 × 20 at x = 2 — and no property exposes it. An earlier revision of the token file and of the registry called those numbers `switchTrackWidth` / `switchTrackHeight`; that reading was wrong and the keys are gone.

### Progress

| Indicator | Size | Status |
| --- | --- | --- |
| Bar, small | 6px high, 140px wide | Rule for the height (`metric.progress.barSmall`), sample for the width |
| Bar, regular | 10px high, 140px wide | Rule for the height (`metric.progress.barRegular`), sample for the width |
| Spinner, small | 16 × 16 | Rule (`metric.progress.spinnerSmall`) |
| Spinner, regular | 32 × 32 | Rule (`metric.progress.spinnerRegular`) |

The anatomy pass recorded that no symbol matched `Progress Indicator` or `Progress Indicator (bar)`, so these four numbers come from the token file and the layout table's symbols (16 × 16 and 140 × 6; 32 × 32 and 140 × 10) — there is no measured text, padding or track detail for this family.

### Colour wells

**No colour-well geometry exists in the source.** The kit has a Color Wells page (34 symbols) but neither the tokens nor any measured table under `../temp/macos27kit/materials/` records a well's size, its swatch inset or its radius. There is nothing to quote, so this document specifies nothing. If you need a colour well, compose it from the well radius ladder in [§3](#3-radii), the control height ladder in [§1](#1-the-control-height-ladder) and the fill ramp in [02-color.md](./02-color.md), and mark the result in your own code as derived.

### Sliders

- Row: 140px wide × 16 / 20 / 24 / 28 / 36 high (sample width, rule heights).
- Track: 120px wide × 4px high at Mini and Small, 6px high at Regular, Large and XLarge (consistent across the five rungs).
- Knob at Regular: 20 × 16, pill radius, white fill, shadow `rgba(0,0,0,0.12)` at y 0.5, blur 6. Its box starts at x = −9, so the knob overhangs the track symbol on both sides — a slider's row must not clip it.
- The third symbol on the Sliders page at each rung is 2px wide (2 × 16 at Regular), which is a drawing artefact of the track group rather than a size to reproduce.

### Segmented control, disclosure, combo box, search field

| Component | Measured geometry (Regular unless stated) | Notes |
| --- | --- | --- |
| Segmented Control | 30 × 24, radius 6; glyph 18 × 15 at x = 6, y = 5 | Glyph inset is 6px left, 5px top — not the 16px label padding |
| Segmented Control (toolbar) | XL 32 × 28 pill; Medium 24 × 20 with radius 12 on the *selected* segment and pill otherwise | Measured across the toolbar family |
| Button Group (toolbar) | XL 28 × 28 pill; Medium 20 × 20, radius 12 selected / pill default | Fillet changes on selection |
| Disclosure | 24 × 24, radius 6, fill `rgba(0,0,0,0.08)`, glyph semibold 13px | Square, not pill |
| Combo Box | 120 × 24; menu-button group 28 wide at x = 92; inner well 24 × 20 inset 2, radius 4.5, fill `rgba(0,0,0,0.08)` | The only measured well; 4.5 sits between the ladder's Mini (4) and Small (5) |
| Search Field | 120 × 24, **radius pill**; magnifier box 21 × 24 at x = 8; text at x = 32; clear button 16 × 15 at x = 100, y = 4.5 | A search field is a pill at Regular — an exception to the 6px control radius |
| Text Field | 120 × 24, radius 6, 1px `rgba(0,0,0,0.05)` border; value inset x = 6; caret 2 × 18, radius 2.5, at x = 6 (empty) or x = 35 (after the word `Value`) | The field's own text inset is 6px, not the ladder's 16px |

### Buttons

The Regular bordered button is 66 × 24 with a 6px radius and a 34 × 16 label box at x = 16, y = 4 — which is where `metric.controlPaddingX.regular` = 16 comes from. The accent variant is the same box with the fill swapped, and its label turns `#FFFFFF`. Three sample widths are recorded per rung because the kit draws three variants (bordered, toggle, and a third variant); the widths track the label, so lay a button out as padding plus label plus padding.

## 3. Radii

Four ladders and nine fixed values, all from `metric.radius.*`. A radius belongs to a size class **and** to a family; there is no single scale.

| Family | Mini | Small | Regular | Large | XLarge |
| --- | --- | --- | --- | --- | --- |
| Control | 4px | 5px | 6px | 7px | 9px |
| Button | 4px | 5px | 6px | pill | pill |
| Well | 4px | 5px | 6px | 7px | 9px |
| Checkbox | 3.5px | 4.5px | 5.5px | 6.5px | 6.5px |

| Fixed radius | Value | Used by |
| --- | --- | --- |
| `--mac-radius-menu` | 8px | Menus |
| `--mac-radius-tooltip` | 0px | Tooltips are square in the source |
| `--mac-radius-group-box` | 12px | Group boxes (measured 100 × 100 sample at radius 12) |
| `--mac-radius-window` | 16px | Windows (measured 16 on every 600 × 300 and 840 × 400 window sample) |
| `--mac-radius-popover` | 20px | Popovers |
| `--mac-radius-notification` | 20px | Notifications (measured 80 × 80 background at radius 20) |
| `--mac-radius-alert` | 26px | Alerts (measured 300 × 300 background at radius 26) |
| `--mac-radius-pill` | 9999px | The button ladder at Large and XLarge (through `--mac-radius-button-*`), the search field and its clear button, the checkbox and radio internals, the switch and its knob, the slider's track, thumb and knob, the progress bar, the spinner, the toolbar item, the window light and the scrollbar thumb |

Rules that follow:

- **Button and well look identical for three rungs and then diverge.** Buttons go to a pill at Large and XLarge; wells stay numeric (7px, 9px). Never resolve "button radius" and "well radius" from one ladder.
- **The segmented control is not a pill.** It reads the *button* ladder, but at the regular rung only: the shipped `.mac-segmented` and `.mac-segmented__item` take `--mac-radius-button-regular`, so a segmented control is 6px and never grows with the size class. A tab bar is separate again — `.mac-tabbar__tab` carries its own measured 9px.
- **The checkbox ladder is the odd one**: it starts at 3.5px rather than 4px, and it flattens at Large (6.5px for both remaining rungs).
- The pill value is `9999px`, not a percentage. A percentage radius on a non-square box gives an ellipse.
- Corners in this system are continuous (superellipse) corners: every corner definition in the sketch uses smoothing 0.6, exposed as `metric.cornerSmoothing`. The visual consequence and how to express it in CSS are in [01-foundations.md §4](./01-foundations.md#4-continuous-corners). The value you write in `border-radius` is always the measured one — the kit's provenance note mentions a "1.2x larger border-radius" as an approximation, and that inflation is ruled out in [01-foundations.md §4](./01-foundations.md#4-continuous-corners).

**Sample radii that are not rules.** The popover artboards (230 × 230, all twelve placements, both themes) draw radius 0, and the tooltip symbols draw radius 0; the token rule for a popover is 20px, and 0 for a tooltip. The `Windows/Light|Dark/Utility Panel` samples draw radius 15 while `metric.radius.window` is 16 — the panel sample is off the ladder by one pixel; the token wins.

## 4. Horizontal padding and insets

`metric.controlPaddingX` is 7 / 10 / 16 / 16 / 16. The materials corroborate the Regular rung from three independent label offsets, and record two families that do **not** use the ladder.

| Element | Measured inset | Matches the ladder? |
| --- | --- | --- |
| Bordered button label, Regular | x = 16 in a 66-wide button | Yes |
| Pop-up label, Regular | x = 12, label box 84 wide, chevron box 24 wide at x = 96 (flush right in a 120-wide pop-up) | No — 12px, not 16px |
| Pulldown label, Regular | Same 12 / 96 layout; chevron glyph is bold 10px | No |
| Text Field value, Regular | x = 6 | No — a text field's own text inset is 6px |
| Search Field, Regular | Magnifier at x = 8, text at x = 32, clear button at x = 100 | No |
| Checkbox / radio label | box 16 wide at x = 0, label at x = 21 / 19 | Not a padding; a 5px / 3px gap |
| Segmented glyph, Regular | x = 6, y = 5 | Not a padding |
| Menu row, Regular | Keyboard-shortcut letter box 12 wide at x = 54 in a 66-wide symbol | Not a padding |

Read this table as: the size class sets the height, the family sets the inset, and the token ladder gives the default for controls whose label starts at the leading edge. Never apply 16px to a text field's text or to a pop-up's label.

## 5. Hit targets

`metric.hitTargetMin` is **24px** — the Regular control height and the Small sidebar row height. It is a floor for clickable geometry, not for drawing.

Drawing a 16px Mini control while keeping a 24px target, without moving the visual box:

```css
.mac-control { position: relative; }

.mac-control::after {                /* invisible, centered, never smaller than 24px */
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  top: 50%;
  translate: 0 -50%;
  height: max(100%, var(--mac-hit-target-min));
}

.mac-control--mini::after {          /* or extend along the inline axis only */
  left: calc((var(--mac-control-height-mini) - var(--mac-hit-target-min)) / 2);
  right: calc((var(--mac-control-height-mini) - var(--mac-hit-target-min)) / 2);
  height: var(--mac-hit-target-min);
}
```

Constraints that come with the technique:

- Two expanded targets must not overlap. In a dense row of Mini controls, expand along the block axis only, or let the row itself (24px minimum) carry the target.
- A focused control paints a 3.5px ring outside its box on top of a 1px inner ring (`global.focusRing`, `rgba(0,136,255,0.25)` at 3.5px plus `rgba(0,136,255,0.15)` at 1px). A container with `overflow: hidden` needs roughly 4px of clearance around a focused control, or the outer ring is clipped.
- Do not scale the control up to reach 24px. The ladder is the ladder; the target is separate geometry.

## 6. Spacing

The kit has no spacing tokens. The values below are the gaps, insets and row pitches that are actually measured, so they can be reused as a composition scale; the "Measured as" column says what each number was read from. The 4 / 8 / 12 / 16 / 24 / 32 / 40 steps are the ones with more than one independent measurement.

| Value | Measured as | Status |
| --- | --- | --- |
| 3px | Radio label gap (circle 16 wide at x = 0, label group at x = 19) | Measured, one family |
| 4px | Search field right inset (clear button ends at x = 116 in a 120-wide field); checkbox vertical centring (y = 4 in a 24px row) | Measured |
| 5px | Checkbox label gap (box at x = 0, label at x = 21) | Measured, one family |
| 6px | Text field text inset; segmented glyph inset; slider track radius of the caret (2.5) sits inside it | Measured in two families |
| 8px | Search field icon inset (magnifier at x = 8); sidebar horizontal inset (240-wide rows inside a 256-wide sidebar) | Measured |
| 10px | — | Token only (`controlPaddingX.small`) |
| 12px | Pop-up and pulldown label inset | Measured |
| 16px | Button label inset (Regular); `controlPaddingX.regular|large|xlarge` | Measured and tokenised |
| 20px | Sidebar header band (240 × 20 at Large); Mini track height | Measured as a size, not a gap |
| 24px | Regular control height; Regular menu row height; Small sidebar row height; minimum hit target | Rule |
| 32px | Medium sidebar row height; notification icon; Regular spinner | Rule |
| 40px | Large sidebar row height; form and sidebar leading icons | Rule |

Half-pixel values are real in this kit and are not rounded away: the menu's four modifier glyphs sit at x = 0, 13.5, 27, 40.5 (a 13.5px pitch, inside a 66 × 26 symbol), a checkbox row is 14px at Mini, and a combo box's inner well radius is 4.5px. Compose with the table above, but when you reproduce a component, use that component's measured numbers rather than snapping them to a grid.

## 7. Layout dimensions

Every row states its status. *Rule* means a token value. *Consistent* means the same number appears across every sample of that family. *Sample* means a single drawing that is not a specification. *Absent* means the kit records nothing.

### Windows

| Dimension | Value | Status |
| --- | --- | --- |
| Window radius | 16px | Rule (`metric.radius.window`) |
| Window sample sizes | 600 × 300 (`Window BG (with Sidebar)`); 840 × 400 (every `Default`, `Unified Toolbar`, `Unified Compact Toolbar` and `Expanded Toolbar` variant, with and without title and sidebar); 280 × 400 (utility panel samples) | Sample |
| Window minimum size | — | **Absent.** The kit draws two window widths and records no minimum |
| Titlebar height | — | **Absent.** No measured band height exists; the window samples are unsegmented rects |
| Window shadow, active | `rgba(0,0,0,0.4)` at y 36, blur 100 → `rgba(0,0,0,0.8)` at y 0, blur 1 | Rule (`surface.window`) |
| Window shadow, inactive | `rgba(0,0,0,0.2)` at y 16, blur 32 → `rgba(0,0,0,0.8)` at y 0, blur 1 | Rule |

### Sidebars

| Dimension | Value | Status |
| --- | --- | --- |
| Sidebar width | 256px in all six `Examples` samples (Small / Medium / Large × Active / Inactive) | Consistent, but it is one sample per size class — the kit defines no minimum, maximum or resizable range |
| Sidebar sample heights | 648 (Small) / 816 (Medium) / 974 (Large) | Sample |
| Row content width | 240px, i.e. 8px inset on each side of a 256px sidebar | Consistent |
| Row heights | 24 (Small) / 32 (Medium) / 40 (Large) | Rule (matches the Small / Medium / Large sidebar row symbols) |
| Section header band | 240 × 18 (Small, Medium) and 240 × 20 (Large) | Measured |
| Leading icon boxes | 16 × 24 / 20 × 32 / 24 × 40 | Measured |
| Disclosure boxes | 12 × 24 / 16 × 32 / 16 × 40 | Measured |
| Trailing detail boxes | 32 × 24 / 36 × 32 / 41 × 40 | Measured |
| Header trailing submenu glyph | 20 × 14 (Small, Medium) / 20 × 16 (Large) | Measured |
| Header trailing details | 32 × 14 / 32 × 14 / 36 × 16 | Measured |
| Window controls + disclosure block | 200 × 40 (monobar) / 200 × 52 (default) | Sample |

### Titlebars and toolbars

The kit records control heights inside toolbars but no toolbar band height.

| Dimension | Value | Status |
| --- | --- | --- |
| Toolbar control row, XLarge | 36px high: search 159 × 36, pop-up 62 × 36, pulldown 50 × 36; button groups 36 / 73 / 110 / 147 / 184 / 221 wide; segmented control 75 / 110 / 145 / 180 / 215 wide for 2–6 items | Consistent (all XL) |
| Toolbar control row, Medium | 24px high: search 149 × 24, pop-up 62 × 24 | Consistent (all Medium) |
| Toolbar round buttons | XL 28 × 28, Medium 20 × 20 | Measured |
| Toolbar separator | 3 × 16 | Measured |
| Toolbar band height | — | **Absent.** Derive it from the controls you place |

### Menu bar, menus, popovers, tooltips, notifications and alerts

| Element | Value | Status |
| --- | --- | --- |
| Menu bar item height | 24px (items 53 × 24 and 54 × 24, app name 87 × 24, Apple logo 33 × 24) | Consistent |
| Menu bar sample height | 34px on a 1000-wide sample | Sample |
| Menu row height | 24 (Regular) / 22 (Small) / 19 (Mini); row width 160 | Rule for the heights, sample for the width |
| Menu header height | 24 / 21.5 / 19 | Consistent |
| Menu separator height | 11 / 11.5 / 11 | Consistent |
| Menu keyboard-shortcut symbol | 66 × 26 / 54 × 16 / 44 × 16 | Measured |
| Menu modifier glyph | 12 × 16 / 10 × 16 / 8 × 16 | Measured |
| Menu checkmark | 4 × 16 | Measured |
| Popover | 230 × 230 for all twelve placements in both themes; radius from the token is 20px | Sample size; the radius is the rule |
| Tooltip | 98 × 19 in both themes; radius 0 | Sample size; the radius is the rule |
| Notification | background 80 × 80 at radius 20; icon 32 × 32; single 344 × 78 in both themes; stacked 344 × 78 light, 344 × 84 dark | Consistent sizes; the 6px difference between the two stacked samples is in the source |
| Alert | background 300 × 300 at radius 26; buttons 228 × 28 pill (Cancel, Destructive, Preferred); `Side by Side` 260 × 170; `Stacked` 260 × 238; window modal overlay symbol 100 × 100 | Sample sizes; the button size is consistent |
| Alert button fills | Preferred `#0088FF` light / `#0091FF` dark; Cancel `rgba(0,0,0,0.07)` light / `rgba(255,255,255,0.08)` dark | Measured |
| Group box | 100 × 100 sample at radius 12 | Sample |
| Scrollbar thickness | 12px (12 × 64 vertical, 64 × 12 horizontal) | Consistent |
| Pointer / cursor art | 32 × 32 per symbol | Consistent |

### Dialogs and forms

- The `Save Dialog` symbols are 1512 × 982 full-screen artboards; they are compositions, not dialog metrics. No dialog width, height or padding is recorded anywhere.
- Forms examples are 1440 × 900 artboards. The measurable pieces are the leading icons: 40 × 40 (Memoji at radius 20, an image icon at radius 9, a round image icon as a pill, a plain 40 × 40 at radius 0, a grey 40 × 40 at radius 0), a 32 × 32 service icon at radius 7.2, a 24 × 24 service icon at radius 5.4, and a disclosure row glyph of 18 × 16.

### Backdrop blur

The kit records backdrop blur radii as Sketch layer blurs of type 3 and 4 — type 0 is the Gaussian glow on the slider and switch knobs and is not a backdrop. Each value is the `backdrop-filter: blur(<n>px)` of a surface, so it belongs with these layout numbers rather than in a control's box.

| Property | Light | Dark | Measured on |
| --- | --- | --- | --- |
| `--mac-blur-window` / `--mac-blur-window-inactive` | 100 / 100 | 80 / 70 | `Windows/*/BG` on the toolbar window variants, and its `Inactive` twin |
| `--mac-blur-sidebar` / `--mac-blur-sidebar-inactive` | 100 / 100 | 80 / 70 | `Windows/*/Window BG (with Sidebar)/*/Left Pane`, and its `Inactive` twin |
| `--mac-blur-toolbar` | 6 | 6 | the `Navigation` band of a unified toolbar |
| `--mac-blur-menu` | 20 | 20 | `Menus/*/Examples/*/Menu` and `/Submenu` |
| `--mac-blur-menu-bar-item` | 30 | 30 | `Menu Bar and Dock/Item/*/Selected/Selection` |
| `--mac-blur-popover` | 30 | 30 | `Popovers/*/*/Popover` |
| `--mac-blur-notification` | 15 | 10 | `Notifications/*/Stacked/BG` |
| `--mac-blur-scroll-edge` / `--mac-blur-scroll-edge-soft` | 6 / 100 | 6 / 100 | `Kit/Scroll Edge Effect/* - Hard` and `Top - Soft (no text)` |

Nine blur radii are measured, and the surface pairs are the one place in the kit where a blur radius is authored per theme rather than shared. The tenth family, `--mac-blur-material-<weight>` = 20 / 30 / 40 / 50 / 60 for `ultra-thin` to `ultra-thick`, is **not** measured: the Materials group records fill alphas (0.38 → 0.88) and no radius, and no layer in the kit carries a material blur, so it is a monotonic approximation in the same category as `--mac-motion-*`. Anything that repeats it has to say that it is an approximation.

## 8. Icons

Icon boxes are measured per control; nothing in the kit scales an icon with the size class, and only the Regular rung is recorded for most families.

| Context | Icon box | Gap to the thing beside it |
| --- | --- | --- |
| Checkbox | 16 × 16, every size class | 5px to the label at Regular |
| Radio | 16 × 16, every size class | 3px to the label at Regular |
| Pop-up / pulldown chevron | 24 × 24, flush to the trailing edge (x = 96 in a 120-wide sample) | 0px right inset; the label box ends where the chevron begins |
| Combo box menu button | chevron in a 24 × 20 inner well, inset 2 | 2px inside the menu-button group |
| Search field | magnifier 21 × 24 at x = 8 | 3px to the text, which starts at x = 32 |
| Segmented control | glyph 18 × 15 at x = 6, y = 5 | 6px left inset |
| Stepper | glyph `SFPro-Medium 13px` in each 20 × 12 button at Regular | — |
| Sidebar leading icon | 16 × 24 (Small) / 20 × 32 (Medium) / 24 × 40 (Large) | The icon box fills the row height |
| Sidebar disclosure | 12 × 24 / 16 × 32 / 16 × 40 | — |
| Sidebar trailing detail | 32 × 24 / 36 × 32 / 41 × 40 | — |
| Menu modifier glyph | 12 × 16 (Regular) / 10 × 16 (Small) / 8 × 16 (Mini) | 13.5px pitch between four modifiers |
| Notification icon | 32 × 32 | — |
| Form / sidebar leading icon | 40 × 40 (service icons 32 × 32 and 24 × 24) | — |
| Slider knob | 20 × 16 at Regular, pill | Overhangs the track by 9px on the leading side |
| Switch knob | 32 × 20 at Regular (`--mac-switch-knob-w` × `-h-regular`) | 2px inset on every side (3px at XLarge); travel 18px |
| Cursor art | 32 × 32 | — |

A glyph's weight is part of the icon: pop-up chevrons are semibold, pulldown chevrons bold, disclosure triangles semibold, and the stepper's chevrons medium. See [03-typography.md §4](./03-typography.md#4-weight-mapping).

## 9. Paste-ready CSS

The registry from [`../tools/NAMING.md`](../tools/NAMING.md) §6, with the token paths in comments:

```css
:root {
  /* control ladder — metric.controlHeight / controlFontSize / controlLineHeight / controlPaddingX */
  --mac-control-height-mini: 16px;    --mac-control-font-mini: 10px;    --mac-control-line-mini: 13px;    --mac-control-pad-x-mini: 7px;
  --mac-control-height-small: 20px;   --mac-control-font-small: 11px;   --mac-control-line-small: 14px;   --mac-control-pad-x-small: 10px;
  --mac-control-height-regular: 24px; --mac-control-font-regular: 13px; --mac-control-line-regular: 16px; --mac-control-pad-x-regular: 16px;
  --mac-control-height-large: 28px;   --mac-control-font-large: 13px;   --mac-control-line-large: 16px;   --mac-control-pad-x-large: 16px;
  --mac-control-height-xlarge: 36px;  --mac-control-font-xlarge: 13px;  --mac-control-line-xlarge: 16px;  --mac-control-pad-x-xlarge: 16px;
  --mac-hit-target-min: 24px;                    /* metric.hitTargetMin */

  /* radius ladders — metric.radius.* */
  --mac-radius-control-mini: 4px;   --mac-radius-button-mini: 4px;     --mac-radius-well-mini: 4px;     --mac-radius-checkbox-mini: 3.5px;
  --mac-radius-control-small: 5px;  --mac-radius-button-small: 5px;    --mac-radius-well-small: 5px;    --mac-radius-checkbox-small: 4.5px;
  --mac-radius-control-regular: 6px; --mac-radius-button-regular: 6px; --mac-radius-well-regular: 6px;  --mac-radius-checkbox-regular: 5.5px;
  --mac-radius-control-large: 7px;  --mac-radius-button-large: var(--mac-radius-pill); /* pill */ --mac-radius-well-large: 7px;    --mac-radius-checkbox-large: 6.5px;
  --mac-radius-control-xlarge: 9px; --mac-radius-button-xlarge: var(--mac-radius-pill);/* pill */--mac-radius-well-xlarge: 9px;   --mac-radius-checkbox-xlarge: 6.5px;

  /* fixed radii — metric.radius.* */
  --mac-radius-menu: 8px;         --mac-radius-tooltip: 0px;      --mac-radius-group-box: 12px;
  --mac-radius-window: 16px;      --mac-radius-popover: 20px;     --mac-radius-notification: 20px;
  --mac-radius-alert: 26px;       --mac-radius-pill: 9999px;

  /* toggles — metric.toggle.* */
  --mac-checkbox-row-mini: 14px;    --mac-checkbox-row-small: 18px;   --mac-checkbox-row-regular: 24px;
  --mac-checkbox-row-large: 28px;   --mac-checkbox-row-xlarge: 36px;  --mac-checkbox-box: 16px;
  /* switch — metric.toggle.*, re-measured from Toggles - Switches; travel = w - knob-w - 2 * inset */
  --mac-switch-w-mini: 36px;  --mac-switch-w-small: 44px;  --mac-switch-w-regular: 54px;  --mac-switch-w-large: 64px;  --mac-switch-w-xlarge: 80px;
  --mac-switch-h-mini: 16px;  --mac-switch-h-small: 20px;  --mac-switch-h-regular: 24px;  --mac-switch-h-large: 28px;  --mac-switch-h-xlarge: 36px;
  --mac-switch-knob-w-mini: 21px; --mac-switch-knob-w-small: 26px; --mac-switch-knob-w-regular: 32px; --mac-switch-knob-w-large: 38px; --mac-switch-knob-w-xlarge: 47px;
  --mac-switch-knob-h-mini: 13px; --mac-switch-knob-h-small: 16px; --mac-switch-knob-h-regular: 20px; --mac-switch-knob-h-large: 24px; --mac-switch-knob-h-xlarge: 30px;
  --mac-switch-knob-inset-mini: 1.5px; --mac-switch-knob-inset-small: 2px; --mac-switch-knob-inset-regular: 2px; --mac-switch-knob-inset-large: 2px; --mac-switch-knob-inset-xlarge: 3px;  --mac-switch-knob-travel-mini: 12px; --mac-switch-knob-travel-small: 14px; --mac-switch-knob-travel-regular: 18px; --mac-switch-knob-travel-large: 22px; --mac-switch-knob-travel-xlarge: 27px;

  /* progress — metric.progress.* */
  --mac-progress-bar-small: 6px;    --mac-progress-bar-regular: 10px;
  --mac-progress-spinner-small: 16px; --mac-progress-spinner-regular: 32px;

  /* corners — metric.cornerSmoothing (see 01-foundations.md §4) */
  --mac-corner-smoothing: 0.6;

  /* backdrop blur — blur.*; the four surface pairs and the notification swap in the dark block */
  --mac-blur-window: 100px; --mac-blur-window-inactive: 100px; --mac-blur-sidebar: 100px; --mac-blur-sidebar-inactive: 100px;
  --mac-blur-toolbar: 6px; --mac-blur-menu: 20px; --mac-blur-menu-bar-item: 30px; --mac-blur-popover: 30px; --mac-blur-notification: 15px;
  --mac-blur-scroll-edge: 6px; --mac-blur-scroll-edge-soft: 100px;  /* dark block swaps: window 80px, window-inactive 70px, sidebar 80px, sidebar-inactive 70px, notification 10px */
  --mac-blur-material-ultra-thin: 20px; --mac-blur-material-thin: 30px; --mac-blur-material-regular: 40px; --mac-blur-material-thick: 50px; --mac-blur-material-ultra-thick: 60px; /* APPROXIMATION */

  /* spacing — registered in NAMING.md §9: the measured gaps of §6, named by their own px value; no spacing token exists */
  --mac-space-4: 4px;   --mac-space-6: 6px;   --mac-space-8: 8px;   --mac-space-10: 10px;
  --mac-space-12: 12px; --mac-space-16: 16px; --mac-space-20: 20px; --mac-space-24: 24px;
  --mac-space-32: 32px; --mac-space-40: 40px;
}
```

Three notes on that block:

- **Spacing is a registered family, derived from the drawings.** [`../tools/NAMING.md`](../tools/NAMING.md) §9 lists `--mac-space-<n>`; the ten values above are the measured gaps of [§6](#6-spacing) named by their own px value. There is no spacing token in `../assets/macos27.tokens.json` to look up, so treat these as a record of the kit's habits rather than a scale it guarantees.
- **The half-pixel values are not in the block.** 3px, 5px, 13.5px and 4.5px are measured gaps inside specific components (radio label gap, checkbox label gap, menu modifier pitch, combo-box well radius). Write them where that component is built, since a scale entry would invite reuse in the wrong place.
- **Blur has names; icons and layout dimensions do not.** The backdrop blur radii are registered as `--mac-blur-<surface>` and declared above; icon boxes, sidebar widths, row heights, toolbar control sizes and menu row heights stay literals in [§7](#7-layout-dimensions) and [§8](#8-icons), because the registry defines no properties for them.

## Related

- [../assets/macos27.tokens.json](../assets/macos27.tokens.json) — `metric.*` (canonical heights, radii, paddings, hit target, corner smoothing)
- [03-typography.md](./03-typography.md) — the text styles and the control label ladder that these heights were measured against
- [01-foundations.md](./01-foundations.md) — density arithmetic, the four elevation layers and continuous corners
- [02-color.md](./02-color.md) — the fills, borders and shadows referenced above
- [05-components.md](./05-components.md) — per-component anatomy built on these numbers
- [../tools/NAMING.md](../tools/NAMING.md) — the `--mac-*` registry these properties come from
- `../temp/macos27kit/materials/components_anatomy.md`, `../temp/macos27kit/materials/layout_metrics.md` — the measured tables quoted above. That workspace sits outside the package and is **not shipped**; the citations are provenance, and every value is tokenised in [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json)
