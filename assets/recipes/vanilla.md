# Document window — vanilla HTML

The full macOS 27 window in plain HTML: titlebar, Liquid Glass toolbar with a
search field, sidebar, content list, buttons and a dark-mode switch. No build
step, no framework. Every class comes from `macos27.css`; no colour, radius or
shadow is written in this file.

## Install

```bash
# from the package root
python tools/build_css.py            # regenerate assets/macos27.css from the tokens
```

The only file you need at runtime is `assets/macos27.css`. Copy it next to your
HTML, or serve the package as-is.

## Link the stylesheet

```html
<link rel="stylesheet" href="../macos27.css">
```

`macos27.css` opens with a reset that is scoped to macOS components, not to the
whole document: it sets `box-sizing`, font smoothing and tabular numerals, and
it deliberately leaves your page's own typography alone.

## The window

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Mailboxes</title>
  <link rel="stylesheet" href="../macos27.css">
  <style>
    /* Page furniture. The window is a fixed 880x560 so the composition is
       stable; nothing here is part of the design system. */
    body {
      margin: 0;
      padding: 48px;
      display: grid;
      place-items: start center;
      /* A wallpaper, not a token: translucency needs something behind it. */
      /* check_style: allow-next-line MAC001 -- a desktop wallpaper is content, not chrome, and deliberately not a token; see references/06-patterns.md, "What is behind the glass." */
      background: linear-gradient(150deg, #cfe0f5, #eef1f6 55%, #dfe6ef);
      font-family: var(--mac-font-sans);
    }
    .app {
      width: 880px;
      height: 560px;
    }
    .row-toolbar {
      display: flex;
      align-items: center;
      gap: var(--mac-space-8);
    }
  </style>
</head>
<body>
  <div class="mac-window app" id="window">

    <!-- Titlebar: leading slot, title, trailing slot. macOS sizes the bar from
         the control ladder, so the height is 52px and its controls are 36px. -->
    <div class="mac-titlebar">
      <div class="mac-titlebar__leading">
        <div class="mac-segmented" role="tablist" aria-label="View">
          <button class="mac-segmented__item" role="tab">List</button>
          <button class="mac-segmented__item mac-segmented__item--selected"
                  role="tab" aria-selected="true">Split</button>
          <button class="mac-segmented__item" role="tab">Board</button>
        </div>
      </div>
      <h1 class="mac-titlebar__title">Mailboxes</h1>
      <div class="mac-titlebar__trailing">
        <!-- Dark mode: attribute first, operating system second. -->
        <label class="mac-switch" title="Dark appearance">
          <input type="checkbox" id="theme-toggle">
          <span class="mac-switch__knob"></span>
        </label>
      </div>
    </div>

    <!-- Liquid Glass toolbar: .mac-glass makes every control inside it use the
         over-glass appearance set (CONTRACT.md §4). -->
    <div class="mac-toolbar mac-toolbar--glass mac-glass">
      <span class="mac-search-wrap">
        <svg class="mac-search__icon" viewBox="0 0 16 16" fill="none"
             stroke="currentColor" stroke-width="1.5" aria-hidden="true">
          <circle cx="7" cy="7" r="4.5"></circle>
          <path d="M10.5 10.5 14 14"></path>
        </svg>
        <input class="mac-search" type="search" placeholder="Search" aria-label="Search">
      </span>
      <span class="mac-toolbar__spacer"></span>
      <button class="mac-button" type="button">Filter</button>
      <button class="mac-button mac-button--prominent" type="button">New Message</button>
    </div>

    <div class="mac-window__body">

      <!-- Sidebar: a distinct surface with its own background, its own inactive
           state and its own vibrancy. Selection is the accent, exactly once. -->
      <nav class="mac-sidebar" aria-label="Mailboxes">
        <div class="mac-sidebar-item mac-sidebar-item--selected" aria-selected="true">
          <svg class="mac-sidebar-item__icon" viewBox="0 0 16 16" fill="none"
               stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <path d="M2 5.5 8 2l6 3.5V13a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1z"></path>
            <path d="M2 9h4l1 1.5h2L10 9h4"></path>
          </svg>
          <span class="mac-sidebar-item__label">Inbox</span>
          <span class="mac-sidebar-item__detail">12</span>
        </div>
        <div class="mac-sidebar-item">
          <svg class="mac-sidebar-item__icon" viewBox="0 0 16 16" fill="none"
               stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <path d="M8 2.5 9.6 6l3.9.3-3 2.5.9 3.7L8 10.6 4.6 12.5l.9-3.7-3-2.5L6.4 6z"></path>
          </svg>
          <span class="mac-sidebar-item__label">Flagged</span>
          <span class="mac-sidebar-item__detail">3</span>
        </div>
        <div class="mac-sidebar-item">
          <svg class="mac-sidebar-item__icon" viewBox="0 0 16 16" fill="none"
               stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <rect x="2.5" y="3.5" width="11" height="9" rx="1.5"></rect>
            <path d="m2.5 5 5.5 4 5.5-4"></path>
          </svg>
          <span class="mac-sidebar-item__label">Drafts</span>
        </div>
        <hr class="mac-separator">
        <div class="mac-content__section-title">On My Mac</div>
        <div class="mac-sidebar-item">
          <span class="mac-sidebar-item__label">Archive</span>
        </div>
      </nav>

      <!-- Content: an opaque surface, so its controls use the content-area
           appearance set by default. -->
      <main class="mac-content">
        <div class="row-toolbar">
          <h2 class="mac-content__section-title">Today</h2>
          <span class="mac-toolbar__spacer"></span>
          <button class="mac-button mac-button--small" type="button">Sort</button>
        </div>

        <div class="mac-list-row mac-list-row--selected" aria-selected="true">
          <svg class="mac-sidebar-item__icon" viewBox="0 0 16 16" fill="none"
               stroke="currentColor" stroke-width="1.5" aria-hidden="true">
            <rect x="2.5" y="3.5" width="11" height="9" rx="1.5"></rect>
            <path d="m2.5 5 5.5 4 5.5-4"></path>
          </svg>
          <span class="mac-list-row__title">Release checklist for 27.0</span>
          <span class="mac-list-row__detail">09:12</span>
        </div>
        <div class="mac-list-row">
          <span class="mac-list-row__title">Liquid Glass review notes</span>
          <span class="mac-list-row__detail">08:40</span>
        </div>
        <div class="mac-list-row">
          <span class="mac-list-row__title">Sidebar vibrancy measurements</span>
          <span class="mac-list-row__detail">Yesterday</span>
        </div>

        <div class="row-toolbar" style="margin-top: var(--mac-space-16)">
          <button class="mac-button mac-button--tinted" type="button">Reply</button>
          <button class="mac-button" type="button">Forward</button>
          <span class="mac-separator--vertical" style="height: 16px"></span>
          <button class="mac-button mac-button--destructive" type="button">Delete</button>
          <button class="mac-button" type="button" aria-disabled="true">Print</button>
        </div>
      </main>
    </div>
  </div>

  <script>
    // Dark mode has three states: no attribute follows the operating system,
    // "light" and "dark" pin it. macos27.css resolves all three for every
    // token, so nothing else in this page has to know about the theme.
    const root = document.documentElement;
    const toggle = document.getElementById('theme-toggle');
    const prefersDark = matchMedia('(prefers-color-scheme: dark)');

    toggle.checked = prefersDark.matches;
    toggle.addEventListener('change', () => {
      root.dataset.theme = toggle.checked ? 'dark' : 'light';
    });
    prefersDark.addEventListener('change', (event) => {
      if (!root.dataset.theme) toggle.checked = event.matches;
    });

    // Window focus state: an inactive window dims its shadow and its controls.
    // Real apps wire this to their own focus events.
    addEventListener('blur', () => document.getElementById('window').classList.add('mac-window--inactive'));
    addEventListener('focus', () => document.getElementById('window').classList.remove('mac-window--inactive'));
  </script>
</body>
</html>
```

## Search field

`.mac-search` is the measured macOS search field: 24px tall, a pill radius, a
1px 5%-black inset border, and the magnifier 8px from the leading edge. Wrap it
with `.mac-search-wrap` so the icon can be positioned:

```html
<span class="mac-search-wrap">
  <svg class="mac-search__icon" viewBox="0 0 16 16" fill="none"
       stroke="currentColor" stroke-width="1.5" aria-hidden="true">
    <circle cx="7" cy="7" r="4.5"></circle>
    <path d="M10.5 10.5 14 14"></path>
  </svg>
  <input class="mac-search" type="search" placeholder="Search" aria-label="Search">
</span>
```

Focus is handled for you: `:focus-visible` on the field draws the focus-ring
recipe — a 3.5px `rgba(0, 136, 255, 0.25)` ring outside and a 1px
`rgba(0, 136, 255, 0.15)` line inside. It is not an `outline`, and it only
appears for keyboard focus.

## Buttons

| Class | Use |
| --- | --- |
| `.mac-button` | The bordered default: secondary actions, one per row is enough |
| `.mac-button--prominent` | The window's single primary action |
| `.mac-button--tinted` | Accent-tinted secondary action, same accent, lower emphasis |
| `.mac-button--destructive` | A destructive action; add `--prominent` for a filled red |
| `.mac-button--mini` … `--xlarge` | 16 / 20 / 24 / 28 / 36px tall; the font saturates at 13px |
| `aria-disabled="true"` | Disabled. Not `disabled`: keep it focusable so the ring still explains why |

```html
<button class="mac-button mac-button--destructive mac-button--prominent" type="button">
  Delete Mailbox
</button>
```

## Dark mode

Set `data-theme` on the `<html>` element. Both selectors work and both agree
with the operating system:

```html
<html data-theme="dark">   <!-- pinned dark -->
<html data-theme="light">  <!-- pinned light, wins over the media query -->
<html>                     <!-- follows prefers-color-scheme -->
```

The generated token block emits the dark values three times — under
`@media (prefers-color-scheme: dark)` for `:root:not([data-theme="light"])`,
under `[data-theme="dark"]`, and a light re-assertion under
`[data-theme="light"]` — so an explicit choice always beats the operating
system. Dark mode is a first-class set of token values, not an inverted light
theme: the sidebar, the window fill, the label ladder and the glass fill stacks
all have their own dark entries.

## Reduced transparency and motion

Both fallbacks are inside `macos27.css`, with no opt-in markup:

- `@media (prefers-reduced-transparency: reduce)` re-points every glass and
  material property at the panel fill, so glass surfaces become solid while
  every layout and radius stays the same.
- `@media (prefers-reduced-motion: reduce)` stops the indeterminate progress
  bar and the spinner, and removes the switch transitions.

## Token to class mapping

Read this table before you reach for a raw value. The left column is the token
path in `assets/macos27.tokens.json`, the middle column is the Tier 1 property,
and the right column is what you write.

| Token path | Property | Utility | Component class |
| --- | --- | --- | --- |
| `color.background.window` | `--mac-window-bg` | `bg-window` | `.mac-window` |
| `color.background.sidebar.active` | `--mac-sidebar-bg` | `bg-sidebar` | `.mac-sidebar` |
| `color.background.sidebar.inactive` | `--mac-sidebar-bg-inactive` | `bg-sidebar-inactive` | — |
| `color.label.light/dark.*` | `--mac-label-primary` … `--mac-label-seximal` | `text-label-primary` | inherited |
| `color.labelVibrant.*` | `--mac-label-vibrant-primary` … | — | on glass surfaces |
| `color.fill.*` | `--mac-fill-primary` … `--mac-fill-quinary` | `bg-fill-tertiary` | `.mac-list-row:hover` |
| `color.system.blue.light/dark` | `--mac-accent` | `bg-accent`, `text-accent` | `.mac-button--prominent` |
| `color.system.*.lightVibrant/darkVibrant` | `--mac-red-vibrant` … | `bg-red-vibrant` | — |
| `color.system.red` | `--mac-destructive` | `bg-destructive` | `.mac-button--destructive` |
| `color.separator` | `--mac-separator` | `bg-separator` | `.mac-separator` |
| `appearance.onContentArea.*` | `--mac-on-content-<variant>-<state>-bg` | — | `.mac-button--*` |
| `appearance.onGlass.*` | `--mac-on-glass-<variant>-<state>-bg` | — | `.mac-button--*` inside `.mac-glass` |
| `appearance.*.Controls` | `--mac-control-on-idle`, `--mac-control-off-idle` | `bg-control-on` | `.mac-switch`, `.mac-segmented` |
| `component.inputField` | `--mac-input-bg-idle`, `--mac-input-border-idle`, `--mac-input-bg-disabled`, `--mac-input-border-disabled` | `bg-[var(--mac-input-bg-idle)]` | `.mac-input`, `.mac-search` |
| `metric.controlHeight` | `--mac-control-height-mini` … `--mac-control-height-xlarge` | — | `.mac-button--mini` … `--xlarge` |
| `metric.radius.button` | `--mac-radius-button-regular` | `rounded-button-regular` | `.mac-button` |
| `metric.radius.window` | `--mac-radius-window` | `rounded-window` | `.mac-window` |
| `metric.radius.popover` | `--mac-radius-popover` | `rounded-popover` | `.mac-popover` |
| `shadow.windowActive` | `--mac-shadow-window-active` | `shadow-window-active` | `.mac-window` |
| `shadow.panel` | `--mac-shadow-panel` | `shadow-panel` | `.mac-popover` |
| `glass.*` | `--mac-glass-<surface>-bg`, `--mac-glass-<surface>-shadow` | `shadow-glass-menus` | `.mac-glass` |
| `material.*` | `--mac-material-ultra-thin` … `--mac-material-ultra-thick` | — | `.mac-material--*` |
| `typography.*` | `--mac-text-body-size`, `-line`, `-weight`, `-weight-em` | `text-body font-semibold` | — |
| `motion.duration` | `--mac-duration-fast` | `duration-fast` | — |
| `motion.easing` | `--mac-ease-standard` | `ease-standard` | — |

The utility column is what the Tailwind preset's names resolve to; in plain HTML
you use the property or the class instead. Three consequences worth stating:

- **Not every token has a preset name.** The preset exposes a curated set
  (`bg-window`, `bg-sidebar`, `bg-fill-tertiary`, `bg-control-on`, the label
  ladder, the system colours); for a token outside it — `--mac-input-bg-idle`
  above is one — reach for the token with an arbitrary value,
  `bg-[var(--mac-input-bg-idle)]`. That generates
  `background-color: var(--mac-input-bg-idle)` and keeps the theme switching.
  A key the preset does not define — a plausible-looking name typed from
  memory — generates nothing, and reports nothing.
- **Alpha modifiers do not work on token colours.** `bg-accent/50` cannot blend
  a custom property that holds a finished colour. Translucency in this package is
  a stack of explicit layers, so use the token that already has the alpha you
  want (`--mac-fill-quinary`, `--mac-label-secondary`).
- **The spacing ladder is prefixed.** `p-mac-16` is 16px; Tailwind's own `p-4` is
  also 16px, and the prefix keeps the two apart.

A theme switch changes these values, not the class names, so a component never
carries a light/dark declaration of its own.

## What makes this macOS 27 and not generic

- **Continuous corners.** Every rounded surface uses the measured radius with
  `corner-shape: superellipse(1.2)` applied inside `@supports`, so the curve is
  the Apple squircle (Sketch smoothing 0.6) rather than a quarter circle. The
  radius is never inflated to fake it.
- **Small controls.** The toolbar controls are 24px tall, the titlebar's are
  36px, and text saturates at 13px. A 40px-tall button with 15px text is the
  first thing that reads as "web page in a window costume".
- **Two surfaces, two appearance sets.** The toolbar is Liquid Glass and its
  buttons resolve to `--mac-on-glass-*`; the content area is opaque and its
  buttons resolve to `--mac-on-content-*`. The stylesheet switches sets from the
  `.mac-glass` ancestor, so both are correct without a single conditional.
- **Translucency is layered.** The window blurs the wallpaper and composes its
  fill; the glass toolbar stacks multiple low-alpha fills with a multi-shadow
  rim. One `backdrop-filter: blur(20px)` is not the effect — it is the fake.
- **Multi-layer shadows.** The window carries the measured stack (a 36px-offset
  100px-blur 40% black plus a 1px 80% black contact shadow). Shadows in this
  package have 2–8 layers and negative spreads.
- **Labels are alpha, not greys.** Secondary text is 50% black on light and 55%
  white on dark, from one ink. Mixing in `#888` breaks every hierarchy at once.
- **One accent.** System blue `#0088FF` light / `#0091FF` dark appears exactly
  once per window — the primary action — plus the selection in the sidebar.
  Destructive actions use system red and nothing else does.
- **The sidebar is its own surface.** Own background, own inactive state, own
  vibrancy, 24px rows at the small size class, and a selected row that changes
  the icon and detail colour along with the label.
- **The focus ring is a recipe.** A 3.5px `rgba(0, 136, 255, 0.25)` outer ring
  with a 1px `rgba(0, 136, 255, 0.15)` inner line at a 4px radius, on
  `:focus-visible` only, never a two-pixel solid outline.
- **Dark mode is designed, not inverted.** The dark sidebar is `rgba(46, 46,
  46, 0.85)`, the dark window is `#1E1E1E`, and the glass surfaces have their
  own fill stacks and their own shadow lists.

## Related

- [components and patterns](../../references/05-components.md) — the class
  inventory, state tables and the anatomy each rule above is measured from.
