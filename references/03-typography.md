# 03 — Typography

**What this covers.** The type system of the kit in one page: one font stack, eleven text styles, one leading relationship, one weight ladder, the mapping from interface role to style, which label alpha pairs with which style, and the truncation rules. Everything here is CSS-ready.

**Read it when** you are about to set text on a macOS 27 surface: picking a size for a title or a row, deciding how much leading a multi-line block needs, choosing a weight, or wiring a label to the label ladder. Geometry that the text sits inside — control heights, paddings, icon sizes — is owned by [04-metrics.md](./04-metrics.md).

Every value below is copied from [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json) (`typography.*`, `metric.controlFontSize`, `metric.controlLineHeight`, `metric.fontWeight`) or measured in the source kit and recorded under `../temp/macos27kit/materials/` — the analysis workspace, which sits outside this package and is **not shipped with it**, so those citations are provenance rather than files you can open from here. Nothing is rounded or estimated; where the source records no value, the text says so.

## Contents

1. [The font stack](#1-the-font-stack)
2. [The eleven text styles](#2-the-eleven-text-styles)
3. [Leading: the +2 / −2 relationship](#3-leading-the-2--2-relationship)
4. [Weight mapping](#4-weight-mapping)
5. [Which style for which role](#5-which-style-for-which-role)
6. [Control labels are not text styles](#6-control-labels-are-not-text-styles)
7. [Text colour pairing](#7-text-colour-pairing)
8. [Truncation](#8-truncation)
9. [Paste-ready CSS](#9-paste-ready-css)
10. [Web behaviour notes](#10-web-behaviour-notes)
11. [Related](#related)

## 1. The font stack

All eleven text styles carry the same `fontFamily` (`SF Pro`) and the same `fontStack`, so there is exactly one stack in the package:

```css
--mac-font-sans: "SF Pro Text", "SF Pro Display", -apple-system, BlinkMacSystemFont,
  "Helvetica Neue", "Segoe UI Variable", "Segoe UI", system-ui, sans-serif;
```

The order is deliberate and should not be reshuffled: the two named SF Pro cuts first, then Apple's generic alias, then `BlinkMacSystemFont` for older WebKit, then the two Windows faces, then the platform default. `letterSpacing` is `0` on every style — the kit applies no tracking anywhere, so do not add `letter-spacing` because a face looks tight. Optical sizing between the Text and Display cuts is handled by `-apple-system` on Apple platforms; do not add `font-variation-settings` or `font-stretch`.

| Platform | Family that resolves | What it means for you |
| --- | --- | --- |
| macOS, iOS, iPadOS | `SF Pro Text` | The intended rendering. Line boxes are fixed in px, so the measured rhythm is reproduced exactly. |
| Windows | `Helvetica Neue` if installed, otherwise `Segoe UI Variable`, otherwise `Segoe UI` | Glyph advances differ from SF Pro. Type still sits on the measured px line boxes, but never size a text container from a measured label width in the kit (66px buttons, 120px fields) — those widths belong to SF Pro. |
| Linux, Android | `system-ui` (or a user-installed SF Pro) | Same caveat. Treat SF Pro as present on Apple platforms only; the rest of the stack exists so the design degrades with the same density. |

## 2. The eleven text styles

Sizes and weights, as stored in `typography.*`:

| Style | CSS custom property stem | Size | Weight | Emphasized weight |
| --- | --- | --- | --- | --- |
| Large Title | `--mac-text-large-title-*` | 26px | 400 regular | 700 bold |
| Title 1 | `--mac-text-title1-*` | 22px | 400 regular | 700 bold |
| Title 2 | `--mac-text-title2-*` | 17px | 400 regular | 700 bold |
| Title 3 | `--mac-text-title3-*` | 15px | 400 regular | 600 semibold |
| Headline | `--mac-text-headline-*` | 13px | 700 bold | 800 heavy |
| Body | `--mac-text-body-*` | 13px | 400 regular | 600 semibold |
| Callout | `--mac-text-callout-*` | 12px | 400 regular | 600 semibold |
| Subheadline | `--mac-text-subheadline-*` | 11px | 400 regular | 600 semibold |
| Footnote | `--mac-text-footnote-*` | 10px | 400 regular | 600 semibold |
| Caption 1 | `--mac-text-caption1-*` | 10px | 400 regular | 600 semibold |
| Caption 2 | `--mac-text-caption2-*` | 10px | 400 regular | 600 semibold |

Three things to notice:

- **The scale has eleven names and ten sizes.** `footnote`, `caption1` and `caption2` are all 10px on a 13px line. They differ by role and by pairing with other styles, not by number. Do not collapse them into one class.
- **Headline is the odd one out.** It is the only style whose regular weight is bold, and its emphasized weight is `800` — the heaviest value the kit records.
- **The kit also stores one twelfth, unnamed style.** `Secondary Style` in the resolved token list is `SF Pro 17px` weight `400`, line height `1.2941`, colour `#333333` at 62%. Its size and leading are Title 2's; it is not part of `typography.*`, so it gets no `--mac-text-*` properties. If you need it, compose Title 2 at regular weight with `--mac-label-secondary`.

Raw token colour is not the pairing rule. Every style's own `color` is `rgba(0, 0, 0, 0.85)` in **both** themes — that is a light-mode authoring artefact, not a dark-mode instruction. Pair styles with the label ladder in [§7](#7-text-colour-pairing).

## 3. Leading: the +2 / −2 relationship

Each style ships three line heights, and all eleven obey one relationship:

```
loose = lineHeight + 2px        tight = lineHeight − 2px
```

That holds for every style in the token file, and it is why loose and tight are not separate custom properties. The registry gives each style `--mac-text-<style>-line`; the other two leadings are `calc()` on top of it.

| Style | Size | Line | Loose (px / unitless) | Tight (px / unitless) |
| --- | --- | --- | --- | --- |
| Large Title | 26px | 32px / 1.2308 | 34px / 1.3077 | 30px / 1.1538 |
| Title 1 | 22px | 26px / 1.1818 | 28px / 1.2727 | 24px / 1.0909 |
| Title 2 | 17px | 22px / 1.2941 | 24px / 1.4118 | 20px / 1.1765 |
| Title 3 | 15px | 20px / 1.3333 | 22px / 1.4667 | 18px / 1.2000 |
| Headline | 13px | 16px / 1.2308 | 18px / 1.3846 | 14px / 1.0769 |
| Body | 13px | 16px / 1.2308 | 18px / 1.3846 | 14px / 1.0769 |
| Callout | 12px | 15px / 1.2500 | 17px / 1.4167 | 13px / 1.0833 |
| Subheadline | 11px | 14px / 1.2727 | 16px / 1.4545 | 12px / 1.0909 |
| Footnote | 10px | 13px / 1.3000 | 15px / 1.5000 | 11px / 1.1000 |
| Caption 1 | 10px | 13px / 1.3000 | 15px / 1.5000 | 11px / 1.1000 |
| Caption 2 | 10px | 13px / 1.3000 | 15px / 1.5000 | 11px / 1.1000 |

```css
line-height: var(--mac-text-body-line);                        /* 16px — the kit's default */
line-height: calc(var(--mac-text-body-line) + 2px);            /* 18px — loose */
line-height: calc(var(--mac-text-body-line) - 2px);            /* 14px — tight */
```

The kit stores the line height as `paragraphStyle.maximumLineHeight` in px, and the measured text layers confirm it: a Regular control label is authored `SFPro-Medium 13px` with `lh=16`. Always set a px (or `calc()` of one) line height; `normal` lets the fallback face choose, which changes the density on Windows. Use the unitless column only when you must reason about a ratio; the px column is what ships.

When to spend the extra 2px: loose leading is for multi-line reading blocks (help paragraphs, list rows with a secondary line, form descriptions). Tight leading is for a multi-line block that sits inside a fixed-height band and must not overflow it. A single-line label inside a control takes the plain line height, because the control height was measured against it — see the vertical-padding arithmetic in [01-foundations.md §5](./01-foundations.md#5-density).

## 4. Weight mapping

`metric.fontWeight` maps a number to a name, and `$provenance.fonts` names the faces the kit actually uses:

| Number | Name | SF Pro face | Where the kit uses it |
| --- | --- | --- | --- |
| 400 | regular | `SFPro-Regular` | All regular-weight text styles; the `Secondary Style` |
| 500 | medium | `SFPro-Medium` | **Every measured control label**, at every size; menu shortcut letters; search field text |
| 600 | semibold | `SFPro-Semibold` | Emphasized subheadline, callout, footnote, caption1/2, title3, body; pop-up chevrons; disclosure glyphs |
| 700 | bold | `SFPro-Bold` | Emphasized large title, title1, title2; headline; pulldown chevrons |
| 800 | heavy | `SFPro-Heavy` | Emphasized headline only |

```css
--mac-weight-regular: 400;  --mac-weight-medium: 500;  --mac-weight-semibold: 600;
--mac-weight-bold: 700;     --mac-weight-heavy: 800;
```

- Numbers and keywords are interchangeable: `600` and `semibold` are the same weight, and the CSS keywords `normal`/`bold` are aliases for 400/700. Use the custom properties so the ladder lives in one place.
- `500` has no CSS keyword and is not used by any of the eleven text styles. It exists for controls, which is why a control label does not look like any text style.
- `800` has no keyword either. The kit's font list contains no Black face, so an emphasized headline is `SFPro-Heavy`, not a heavier cut. One resolved token row reads `SF Pro 13px w900`; the token file's canonical value is `800` and that is what ships.
- The weight of a glyph follows its control, not the surrounding text: a pop-up chevron is semibold, a pulldown chevron is bold, a disclosure triangle is semibold, and the label beside them is medium. Glyph weights are specified per component in [05-components.md](./05-components.md).

## 5. Which style for which role

The **Source** column is the honest part of this table. *Measured* means the pixel values come from a text layer in the kit (the materials file records the face, the size and the line height of that layer). *Derived* means the kit records no text layer for that role and the style is chosen by the rule stated in the same row — the rule is fixed, the choice of style is a documented decision, not a measurement. Where a row is derived, nothing in the kit contradicts the rule; if your product does contradict it, the measured rows below still hold.

| Role | Style | Source | Rule or evidence |
| --- | --- | --- | --- |
| Window title | `headline` (13/16 bold) | Derived | Chrome text saturates at 13px, and `headline` is the only 13px style that carries a bold weight. The kit's window symbols (`Default + Title`, `Unified Toolbar + Title`, `Expanded Toolbar + Title`) contain no measured title layer. |
| Toolbar / large unified title | `title3` (15/20) | Derived | The toolbar band is 36px at XL (measured); a 15px line on a 20px box leaves the band air above and below. |
| Sidebar section header | `subheadline` emphasized (11/14 semibold) | Derived | The sidebar header symbol measures 240x18 (Small and Medium) and 240x20 (Large) — an 18–20px band. |
| Sidebar row | `body` (13/16) | Derived | Row heights are measured at 24 / 32 / 40 for Small / Medium / Large. Text in the kit saturates at 13px, so the lane from 24px upward uses 13px. |
| List row, primary line | `body` (13/16) | Derived | Same 13px rule. |
| List row, secondary line | `subheadline` (11/14) with `--mac-label-secondary` | Derived | The kit pairs a shorter line with a dimmer rung; `subheadline` is the next step down that keeps a 14px box. |
| Form label | `body` (13/16) | Derived | The Forms page measures rows and leading icons (40x40, 32x32, 24x24) but no label layer. |
| Control label | the control ladder, not a text style — [§6](#6-control-labels-are-not-text-styles) | Measured | `SFPro-Medium 13px lh=16` at Regular/Large/XLarge; `SFPro-Medium 13px` on checkbox, radio, segmented, stepper and search symbols. |
| Button label | the control ladder at the button's size class | Measured | `Buttons/…/3 Rg` label box 34x16 with `SFPro-Medium 13px lh=16`. |
| Menu item label | the control ladder (`SFPro-Medium 13px`) | Measured | The keyboard-shortcut symbol's letter layer is `SFPro-Medium 13px`; menu rows measure 24 (Regular) / 22 (Small) / 19 (Mini). |
| Menu shortcut glyphs | `SFPro-Medium 13px`, colour `#B2B2B2` | Measured | Letter box 12x24 in a 66x26 symbol; single modifier glyphs are 12x16. |
| Help text | `footnote` (10/13) | Derived | 10px is the kit's floor: `footnote`, `caption1` and `caption2` are all 10px, and the Mini control label is 10px. Nothing in the kit is smaller. |
| Badge / count | `caption1` (10/13) | Derived | Same floor. |
| Tooltip label | `footnote` (10/13) | Derived | The tooltip symbol measures 98x19 — one 19px line box; the materials record no text layer inside it. |

## 6. Control labels are not text styles

Control text is its own ladder, keyed to the control's size class rather than to a content style. `metric.controlFontSize` and `metric.controlLineHeight`:

| Size class | Control height | Font size | Line height | Label face | Padding-x |
| --- | --- | --- | --- | --- | --- |
| Mini | 16px | 10px | 13px | `SFPro-Medium` | 7px |
| Small | 20px | 11px | 14px | `SFPro-Medium` | 10px |
| Regular | 24px | 13px | 16px | `SFPro-Medium` | 16px |
| Large | 28px | 13px | 16px | `SFPro-Medium` | 16px |
| XLarge | 36px | 13px | 16px | `SFPro-Medium` | 16px |

The rule that emerges: **size and line height saturate at 13px / 16px from Regular upward.** A Larger control gets more padding, never a bigger face. Weight stays medium at every rung.

Measured evidence, every one of these at `3 Rg`: the bordered button label (`SFPro-Medium 13px lh=16`), the text field's value (`SFPro-Medium 13px`), the pop-up label (`SFPro-Medium 13px lh=16`), the checkbox and radio labels (`SFPro-Medium 13px`), the segmented control and stepper glyphs (`SFPro-Medium 13px`), and the search field's placeholder and value (`SFPro-Medium 13px`, value `#363636`, placeholder `#737373`). The 10px and 11px rungs come from the token file; the materials record no Mini or Small text layer.

Ten pixels is a floor, not a target. It is the smallest label in the kit and the smallest style in the scale, and it is below the default minimum font size that some browsers enforce — check your target before shipping a Mini control whose label must be readable.

## 7. Text colour pairing

The pairing rule is: **pick the style for size and rhythm, pick the rung of the label ladder for prominence, and never copy the style token's own colour.** The rungs are `color.label.*`, exposed as `--mac-label-*`.

| Prominence | Property | Light | Dark | What it is for |
| --- | --- | --- | --- | --- |
| Primary | `--mac-label-primary` | `rgba(0, 0, 0, 0.85)` | `#FFFFFF` | Titles, control labels, the primary line of a row |
| Secondary | `--mac-label-secondary` | `rgba(0, 0, 0, 0.50)` | `rgba(255, 255, 255, 0.55)` | The second line of a row, a subtitle, a placeholder in a dark-mode-aware field |
| Tertiary | `--mac-label-tertiary` | `rgba(0, 0, 0, 0.25)` | `rgba(255, 255, 255, 0.25)` | Disabled text |
| Quaternary | `--mac-label-quaternary` | `rgba(0, 0, 0, 0.10)` | `rgba(255, 255, 255, 0.10)` | Not text — hairlines and track fills. The lightest **measured** text colour in the kit is `#B2B2B2` (a menu shortcut letter), so nothing measured paints text with a rung below tertiary |
| Quinary | `--mac-label-quinary` | `rgba(0, 0, 0, 0.05)` | `rgba(255, 255, 255, 0.05)` | Non-text |
| Seximal | `--mac-label-seximal` | `rgba(0, 0, 0, 0.03)` | `rgba(255, 255, 255, 0.03)` | Non-text |
| On accent | `--mac-label-on-accent` | `#FFFFFF` | `#FFFFFF` | A label on an accent fill |

Which rung ships with which style:

| Style | Rung | Evidence |
| --- | --- | --- |
| `large-title`, `title1`, `title2`, `title3`, `headline`, `body` | primary | The kit authors all eleven styles at `rgba(0,0,0,0.85)`, which is the light primary. |
| `callout`, `subheadline`, `footnote`, `caption1`, `caption2` | primary by default, secondary when the text is supporting copy | Style and rung are independent; the sizes 10–12px are what change, not the alpha. |
| A disabled label | tertiary | The disabled text field value is authored `#000000@0.25`. |
| A placeholder | secondary | The search field placeholder is authored `#737373`, the vibrant secondary. |

Three measured cross-checks that matter, because they show the kit does **not** always use `color.label.*` for text:

- Control labels on the content area are authored `#363636`, which is `--mac-label-vibrant-primary` (`color.labelVibrant.light.primary`), not `--mac-label-primary` (`rgba(0,0,0,0.85)`, which composited on white is `#262626`). Both are on screen at once, so a label beside a title is faintly lighter than the title.
- Placeholders are `#737373` = `--mac-label-vibrant-secondary`; the nearest `color.label` rung would be 50% black = `#808080`. Use the registered property, not a hand-mixed grey.
- The vibrant ladder `color.labelVibrant.*` is registered as `--mac-label-vibrant-<stop>` in [`../tools/NAMING.md`](../tools/NAMING.md) §9, not in its §3 label ladder, because it is a **five-stop** family — `primary` through `quinary`, with no `seximal` — and its dark half keeps those same five names. [02-color.md](./02-color.md) repeats the registration; use it for control labels and placeholders, and use `--mac-label-<stop>` for everything else.

Two source notes worth knowing before you trust a colour you read off a symbol:

- `color.label.dark.primary` is `#FFFFFF` (opaque), and `01-foundations.md` §6 states the same. `NAMING.md` §3 writes `--mac-label-primary`'s dark value as `rgba(255, 255, 255, 0.85)` from a path that is authored opaque black in both themes. The raw token and this detail disagree. Dark labels are owned by [02-color.md](./02-color.md); whatever it fixes as the value is the value to use.
- One source symbol (`Buttons/…/Toggle/3 Rg/Active, On`) draws its label in `#0088FF` on an `#0088FF` fill. That is an authoring slip in the kit, not a rule: white-on-accent is measured in two other places (the bordered default button's `#FFFFFF` label and the segmented control's active glyph).

## 8. Truncation

The kit draws every control label in a single-line box whose height equals the line height, so nothing in a control wraps. Reproduce that in CSS: one line plus an ellipsis.

```css
.mac-truncate {
  min-width: 0;              /* let the flex child shrink instead of the parent */
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
```

- Put the class on the **label element**, not on the flex container. `text-overflow` needs a definite inline size.
- The measured available widths come from the samples: a Regular bordered button is 66x24 with the label box at x=16 and 34px wide; a pop-up is 120x24 with the label at x=12 and 84px wide plus a 24px chevron; a text field is 120x24 with the value at x=6 and 108px wide. These are the sample label widths, not a specification — reproduce them with the size class's padding and a flexible middle, never with a hard-coded 34px.
- Two-line clamping, for list secondary lines and help text:

```css
.mac-clamp-2 {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
}
```

A clamped block's height is the clamp count times the line height, which is the second reason the px line heights matter: two lines of `footnote` are 26px, two lines of `body` are 32px. Do not hyphenate and do not break inside a word — no measured text layer in the kit wraps, and `overflow-wrap: anywhere` would break the label rhythm in a narrow control.

## 9. Paste-ready CSS

The scale, exactly as registered in [`../tools/NAMING.md`](../tools/NAMING.md) §5:

```css
:root {
  --mac-font-sans: "SF Pro Text", "SF Pro Display", -apple-system, BlinkMacSystemFont,
    "Helvetica Neue", "Segoe UI Variable", "Segoe UI", system-ui, sans-serif;
  --mac-weight-regular: 400;
  --mac-weight-medium: 500;
  --mac-weight-semibold: 600;
  --mac-weight-bold: 700;
  --mac-weight-heavy: 800;

  --mac-text-large-title-size: 26px; --mac-text-large-title-line: 32px; --mac-text-large-title-weight: 400; --mac-text-large-title-weight-em: 700;
  --mac-text-title1-size: 22px;      --mac-text-title1-line: 26px;      --mac-text-title1-weight: 400;      --mac-text-title1-weight-em: 700;
  --mac-text-title2-size: 17px;      --mac-text-title2-line: 22px;      --mac-text-title2-weight: 400;      --mac-text-title2-weight-em: 700;
  --mac-text-title3-size: 15px;      --mac-text-title3-line: 20px;      --mac-text-title3-weight: 400;      --mac-text-title3-weight-em: 600;
  --mac-text-headline-size: 13px;    --mac-text-headline-line: 16px;    --mac-text-headline-weight: 700;    --mac-text-headline-weight-em: 800;
  --mac-text-body-size: 13px;        --mac-text-body-line: 16px;        --mac-text-body-weight: 400;        --mac-text-body-weight-em: 600;
  --mac-text-callout-size: 12px;     --mac-text-callout-line: 15px;     --mac-text-callout-weight: 400;     --mac-text-callout-weight-em: 600;
  --mac-text-subheadline-size: 11px; --mac-text-subheadline-line: 14px; --mac-text-subheadline-weight: 400; --mac-text-subheadline-weight-em: 600;
  --mac-text-footnote-size: 10px;    --mac-text-footnote-line: 13px;    --mac-text-footnote-weight: 400;    --mac-text-footnote-weight-em: 600;
  --mac-text-caption1-size: 10px;    --mac-text-caption1-line: 13px;    --mac-text-caption1-weight: 400;    --mac-text-caption1-weight-em: 600;
  --mac-text-caption2-size: 10px;    --mac-text-caption2-line: 13px;    --mac-text-caption2-weight: 400;    --mac-text-caption2-weight-em: 600;
}
```

One class per style, plus three shared modifiers. Each style class publishes two private aliases (`--_mac-line`, `--_mac-em`) so the modifiers stay generic — the modifiers need the base class, and a modifier used alone does nothing.

```css
[class*="mac-text-"] { font-family: var(--mac-font-sans); letter-spacing: 0; }

.mac-text-large-title { --_mac-line: var(--mac-text-large-title-line); --_mac-em: var(--mac-text-large-title-weight-em); font-size: var(--mac-text-large-title-size); line-height: var(--_mac-line); font-weight: var(--mac-text-large-title-weight); }
.mac-text-title1      { --_mac-line: var(--mac-text-title1-line);      --_mac-em: var(--mac-text-title1-weight-em);      font-size: var(--mac-text-title1-size);      line-height: var(--_mac-line); font-weight: var(--mac-text-title1-weight); }
.mac-text-title2      { --_mac-line: var(--mac-text-title2-line);      --_mac-em: var(--mac-text-title2-weight-em);      font-size: var(--mac-text-title2-size);      line-height: var(--_mac-line); font-weight: var(--mac-text-title2-weight); }
.mac-text-title3      { --_mac-line: var(--mac-text-title3-line);      --_mac-em: var(--mac-text-title3-weight-em);      font-size: var(--mac-text-title3-size);      line-height: var(--_mac-line); font-weight: var(--mac-text-title3-weight); }
.mac-text-headline    { --_mac-line: var(--mac-text-headline-line);    --_mac-em: var(--mac-text-headline-weight-em);    font-size: var(--mac-text-headline-size);    line-height: var(--_mac-line); font-weight: var(--mac-text-headline-weight); }
.mac-text-body        { --_mac-line: var(--mac-text-body-line);        --_mac-em: var(--mac-text-body-weight-em);        font-size: var(--mac-text-body-size);        line-height: var(--_mac-line); font-weight: var(--mac-text-body-weight); }
.mac-text-callout     { --_mac-line: var(--mac-text-callout-line);     --_mac-em: var(--mac-text-callout-weight-em);     font-size: var(--mac-text-callout-size);     line-height: var(--_mac-line); font-weight: var(--mac-text-callout-weight); }
.mac-text-subheadline { --_mac-line: var(--mac-text-subheadline-line); --_mac-em: var(--mac-text-subheadline-weight-em); font-size: var(--mac-text-subheadline-size); line-height: var(--_mac-line); font-weight: var(--mac-text-subheadline-weight); }
.mac-text-footnote    { --_mac-line: var(--mac-text-footnote-line);    --_mac-em: var(--mac-text-footnote-weight-em);    font-size: var(--mac-text-footnote-size);    line-height: var(--_mac-line); font-weight: var(--mac-text-footnote-weight); }
.mac-text-caption1    { --_mac-line: var(--mac-text-caption1-line);    --_mac-em: var(--mac-text-caption1-weight-em);    font-size: var(--mac-text-caption1-size);    line-height: var(--_mac-line); font-weight: var(--mac-text-caption1-weight); }
.mac-text-caption2    { --_mac-line: var(--mac-text-caption2-line);    --_mac-em: var(--mac-text-caption2-weight-em);    font-size: var(--mac-text-caption2-size);    line-height: var(--_mac-line); font-weight: var(--mac-text-caption2-weight); }

.mac-text--em    { font-weight: var(--_mac-em); }                    /* 600, or 700/800 on the title and headline styles */
.mac-text--loose { line-height: calc(var(--_mac-line) + 2px); }      /* the kit's loose leading */
.mac-text--tight { line-height: calc(var(--_mac-line) - 2px); }      /* the kit's tight leading */
```

Usage:

```html
<h1 class="mac-text-title2 mac-text--em">Mailboxes</h1>
<p class="mac-text-body mac-text--loose">Two lines of supporting copy sit on the loose leading.</p>
<span class="mac-text-subheadline" style="color: var(--mac-label-secondary)">Updated 3 minutes ago</span>
```

## 10. Web behaviour notes

- **Smoothing.** `-webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale;` on the root matches the kit's thinner rendering of SF Pro at 10–13px on macOS. It is a web-platform convention, not a token: the kit records no smoothing property.
- **Numerals.** `font-variant-numeric: tabular-nums;` (equivalently `font-feature-settings: "tnum" 1`) for counters, sizes and any column that must not shift. The kit's styles set no OpenType features, so this is an addition, not a reproduction — apply it where alignment matters and leave body copy proportional. Do not enable other features the kit does not use (`liga`, `ss01`, `kern` overrides).
- **Units.** `metric.$note` states the mapping directly: the measured numbers are px at 1x, and macOS points equal CSS px. Do not rescale for a "retina" factor.
- **No letter-spacing, no text-transform.** No style in the kit sets either. Sidebar section headers are not uppercase in the source.
- **Line height is never `normal`.** A fallback face on Windows would otherwise pick its own leading and break the density arithmetic in [01-foundations.md §5](./01-foundations.md#5-density).
- **Widths measured off the kit belong to SF Pro.** A 66px button and a 120px text field are the sample artboards' label widths; lay controls out from padding plus content and let the text fall where it falls.

## Related

- [../assets/macos27.tokens.json](../assets/macos27.tokens.json) — `typography.*` (the canonical values), `metric.fontWeight.*`, `metric.cornerSmoothing`
- [04-metrics.md](./04-metrics.md) — control heights, paddings, radii, hit targets, icon sizes and layout dimensions that these styles sit inside
- [01-foundations.md](./01-foundations.md) — the visual model, density arithmetic and continuous corners
- [02-color.md](./02-color.md) — the label ladder, the vibrant ladder and the two appearance sets named in §7
- [05-components.md](./05-components.md) — which style and which rung each component uses
- [../tools/NAMING.md](../tools/NAMING.md) — the `--mac-text-*` registry these properties come from
- `../temp/macos27kit/materials/tokens_resolved.md`, `../temp/macos27kit/materials/components_anatomy.md` — the resolved tokens and the measured text layers quoted above. That workspace sits outside the package and is **not shipped**; the citations are provenance, and every value is also in [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json)
