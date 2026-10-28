# Contributor contract — `macos-27-ui-design` skill package

**Read this before writing anything.** It is the shared spec for every document in this
package. Its purpose is that five independently-written files still read as one coherent,
authoritative design system — no contradictions, no invented values, no duplication.

---

## 1. What this package is

A **skill** that makes an AI coding agent produce front-end UI in the macOS 27
("Liquid Glass") visual language. The package is installed as a skill folder; the agent
loads `SKILL.md`, then pulls whichever `references/*.md` it needs.

The audience of every document is **an autonomous coding agent mid-task**. Not a human
designer browsing for inspiration. Write for an agent that:
- has no eyes (it cannot judge whether output "looks right"),
- needs numbers, not adjectives,
- will copy-paste code blocks verbatim,
- must be able to self-check its work.

---

## 2. Sources of truth — and the only allowed values

All values are already extracted. **You may not invent, round, "clean up" or approximate
any value.** If you need a value and cannot find it, write less, not a guess.

| what | where |
|---|---|
| **Canonical values** (colors, type, metrics, glass, materials, control states) | `assets/macos27.tokens.json` |
| Every source token, ref-resolved, as tables | `../temp/macos27kit/materials/tokens_resolved.md` |
| Control appearance state matrix (fills/borders/shadows per variant × state) | `../temp/macos27kit/materials/appearance_matrix.md` |
| Accent palette table | `../temp/macos27kit/materials/system_colors.md` |
| Measured per-component geometry (x/y/w/h/radius/padding per layer) | `../temp/macos27kit/materials/components_anatomy.md` |
| Window / sidebar / toolbar / menu / popover metrics | `../temp/macos27kit/materials/layout_metrics.md` |
| Raw Material, Liquid Glass, Panels, Windows, Sidebar token JSON | `../temp/macos27kit/materials/materials_glass.md` |
| Scene overview + naming conventions of the source kit | `../temp/macos27kit/materials/SCENE.md` |
| Regenerate canonical tokens | `python tools/build_tokens.py [--source <path to apple-macos-27-ui-kit.tokens.json>]` (run from the package root) |

`../temp/macos27kit/` is the **analysis workspace** — outside the package, not shipped.
Always cite it with the `../temp/...` relative form so the path stays valid from the
package root.

### Values that are easy to get wrong

- `rgba(...)` vs `#RRGGBB` in `macos27.tokens.json` is intentional, not sloppy. Copy exactly.
- **Two different things are called "Fills".** `color.fill.*` is the *surface* fill ramp
  (10% / 8% / 5% / 3% / 2% black in Light). `appearance.*.*.Fills` is the *label* fill on a
  surface (85% black primary). Use the right one; say which you mean.
- **`Content Area` vs `Over-Glass`** (called `onContentArea` / `onGlass` in the tokens) are
  two complete, separate appearance sets. A control on an opaque window body is *not* styled
  like the same control on a glass surface. Never mix a fill from one with a state from the other.
- Light and Dark are not inverses. Dark borders are white-alpha; Dark disabled states are
  *dimmer*, Light disabled states are *lighter*. Read each value.
- Corner radius is per-size-class and is **not** a single scale — buttons and wells differ at
  `large`/`xlarge` (buttons go `pill`).
- Every corner in the kit has Sketch smoothing `0.6` = Apple **continuous** corner (squircle),
  not a circular arc. Mention this once where radii are defined; do not repeat it everywhere.
- **A custom property is substituted as text, so nothing type-checks it.** `--mac-radius-button-large: pill`
  published a bare identifier where a `<border-radius>` belongs, and every consumer — `.mac-button--large`,
  the alert's button — silently computed to `0`, with no console warning and a clean lint. `tools/build_css.py`
  now refuses to publish a property whose whole value is a lone identifier (`BARE_SAFE` / `check_bare_value`).
  If a value reads as a keyword where a length or a colour belongs, it is a typo.
- **A `check_style: allow-next-line MAC001` pragma is the correct answer for page furniture, not a defect.**
  A wallpaper gradient the page owns is not a catalog colour, and `assets/recipes/vanilla.md` needs the same
  pragma for the same reason. Every pragma must cite its measurement on the same line; a pragma with no
  measurement in its text is the thing to flag.

---

## 3. File ownership — do not write outside your scope

| file | owner |
|---|---|
| `SKILL.md`, `README.md`, `assets/demo.html` | Lead |
| `assets/macos27.tokens.json`, `tools/build_tokens.py` | Lead (frozen — read-only for everyone) |
| `references/01-foundations.md`, `references/02-color.md` | foundations |
| `references/03-typography.md`, `references/04-metrics.md` | typography-metrics |
| `references/05-components.md`, `references/06-patterns.md` | components-patterns |
| `references/07-verification.md`, `references/08-native-mapping.md`, `tools/check_style.py` | verify-native |
| `assets/macos27.css`, `assets/tailwind.preset.js`, `assets/recipes/*.md`, `tools/build_css.py` | web-assets |

If you believe another file is wrong, **do not edit it** — report it to the Lead in your
final message with file + line + the exact correction.

---

## 4. References between documents

Use these exact relative links; they must resolve from inside the file that contains them.

```
SKILL.md            -> references/01-foundations.md, assets/macos27.css, ...
references/*.md     -> ../assets/macos27.tokens.json, ./04-metrics.md, ../SKILL.md
assets/recipes/*.md -> ../../references/05-components.md, ../macos27.css
```

**Never cite `assets/macos27.css` by line number.** The sheet is generated by `tools/build_css.py`,
so every rebuild shifts every line and a citation silently lands on an unrelated rule — a whole set
of them drifted at once the first time the sheet was rebuilt after they were written. Cite the
selector or the named comment block instead: `.mac-checkbox__box::after`, the sheet's
`--- Labelled switch ---` note, `.mac-slider, .mac-slider__input`. Selector citations cannot drift.
The same applies to `assets/tailwind.preset.js` and `assets/macos27.tokens.json`.

To avoid circular claims, the following ownership of *concepts* is fixed:

- **01-foundations** owns: what macOS 27 is, the Liquid Glass model, the four elevation
  layers, the window/sidebar/toolbar/content architecture, corner smoothing, density,
  light/dark, and the "never do this" list.
- **02-color** owns: every color token, the semantic ladder, accent usage rules, materials,
  vibrancy, and the light/dark derivation rules.
- **03-typography** owns: the 11 text styles, leading, the font stack, weight mapping,
  truncation, and text color pairing.
- **04-metrics** owns: control height ladder, radii, paddings, hit targets, spacing scale,
  icon sizes, and layout dimensions (sidebar widths, toolbar heights, window minimums).
- **05-components** owns: the per-component spec — exact anatomy + CSS for button, text
  field, search field, checkbox, radio, switch, segmented control, slider, stepper,
  pop-up/pulldown, combo box, disclosure, progress, menu, toolbar, sidebar row, list row,
  popover, tooltip, alert, notification, window chrome.
- **06-patterns** owns: whole-screen composition recipes (document window, settings, inspector,
  sheet, alert flow, empty state, onboarding, menu-bar app), plus the *anti-pattern* gallery.
- **07-verification** owns: the self-check the agent runs on its own output, and the
  violation catalogue the script detects.
- **08-native-mapping** owns: token → SwiftUI / AppKit mapping for native reference.

A document may **state** a value owned by another document but must not **redefine** it.
Where you need a value that another doc owns, quote it and link.

---

## 5. House style

- Write in **English**. (The skill is consumed by an agent working in any language; English
  keeps token names and CSS unambiguous.)
- Markdown, ATX headings, **no heading level skipped**, one `#` H1 per file.
- Prefer **tables and code blocks over prose**. An agent scans; it does not read essays.
- Every code block must be **complete enough to paste**. No `/* ... */` where the agent has
  to guess a value. Ellipses are acceptable only in genuinely repetitive markup.
- Code fences get a language tag (`css`, `html`, `jsx`, `swift`, `vue`, `svelte`, `json`, `text`).
- Use `px` for every length. macOS points map 1:1 to CSS px.
- Do **not** use the words "simply", "just", "obviously", "beautiful", "stunning", "modern".
  Describe measurable properties.
- Do **not** cite SF Symbols codepoints as if an agent can render them on the web; describe
  the icon and give a web equivalent (an inline SVG path or a named icon from a common set).
- File length: aim for the smallest document that fully covers the area. `05-components.md`
  is expected to be long; `01-foundations.md` should not be.
- Start each file with a one-paragraph "what this covers / when to read it" block, then a
  table of contents if longer than ~200 lines.

---

## 6. Non-negotiables (the things that make output recognisably macOS 27)

Every document must be consistent with these. Repeat them only where relevant to your area.

1. **Continuous corners.** Radius with `smoothing 0.6`. In CSS: `superellipse()` where
   available, otherwise `border-radius` with the measured value — never a larger "designer"
   radius than measured.
2. **Controls are small.** Regular control height is **24 px**, mini is **16 px**. macOS is a
   dense desktop UI. Padding is measured, and text saturates at 13 px for regular and above.
3. **Two surfaces, two appearance sets.** `onContentArea` and `onGlass`. Never blend them.
4. **Translucency is layered, not a single `backdrop-filter: blur()`.** A glass surface is a
   *stack* of low-alpha fills plus a multi-shadow rim; a material is a tinted alpha fill.
   Reproduce the stack, don't approximate it with one blur.
5. **Shadows are multi-layer and directional.** The kit uses 2–8 shadows per element with
   negative spreads. One soft box-shadow is not macOS.
6. **Accent = system blue**, `#0088FF` light / `#0091FF` dark. There is exactly one accent
   per window. Destructive actions use system red, never the accent.
7. **Labels use the alpha ladder** (primary 85% → seximal 3%), not a set of greys. This is why
   macOS text reads correctly on glass.
8. **The sidebar is a distinct surface** with its own background, its own active/inactive
   state, and a vibrancy effect — not a `<div>` with a background colour.
9. **Focus ring** is `#0088FF@0.25` 3.5px outside + `#0088FF@0.15` 1px inside. It is not
   `outline: 2px solid blue`.
10. **Dark mode is a first-class mode**, defined per token, not computed by inverting Light.

---

## 7. Definition of done for each file

- [ ] Every value traces to a source file listed in §2.
- [ ] No contradiction with §6 or with another owner's file.
- [ ] All relative links resolve from the file's own directory.
- [ ] Code blocks are paste-ready and syntax-tagged.
- [ ] Ends with a short `## Related` list of links to sibling documents.
