# Document window — Svelte 5

The same window as the vanilla and React recipes, built with Svelte 5 runes:
titlebar, Liquid Glass toolbar with a search field, sidebar, content list,
buttons and a dark-mode switch, plus `MacSwitch`, `MacSegmentedControl` and
`MacPopover`. Tailwind supplies layout; `macos27.css` supplies the material.

## Install

```bash
npm create vite@latest my-app -- --template svelte-ts
npm install -D tailwindcss@^3.4
# from the package root, regenerate the stylesheet you import below
python tools/build_css.py
```

Copy `assets/macos27.css` and `assets/tailwind.preset.js` into `src/`, for
example as `src/macos27.css` and `src/macos27.preset.js`.

## Import the stylesheet

```ts
// src/main.ts
import { mount } from 'svelte';
import App from './App.svelte';
import './macos27.css';
import './app.css';

const app = mount(App, { target: document.getElementById('app')! });

export default app;
```

Tailwind v3 reads the preset:

```js
// tailwind.config.js
import { macos27Preset } from './src/macos27.preset.js';

export default {
  content: ['./index.html', './src/**/*.{svelte,ts}'],
  presets: [macos27Preset],
};
```

Tailwind v4 uses the `@theme` form instead, which the preset exports as
paste-ready text:

```css
/* src/app.css */
@import "tailwindcss";
@import "./macos27.css";

/* paste the text of macos27V4ThemeCSS here */
```

Every preset entry is a `var(--mac-*)` reference, so a utility such as
`bg-window` follows the theme with no `dark:` variant:

```svelte
<header class="flex items-center gap-mac-8 h-[52px] px-mac-12 bg-sidebar"></header>
```

Tailwind's preflight and the package reset coexist: `macos27.css` resets only
what macOS components need (`box-sizing`, font smoothing, tabular numerals).

## Theme handling

`data-theme` on `<html>` has three states: absent follows the operating system,
`"light"` and `"dark"` pin it. One runes module owns the attribute, so every
component reads the same state.

```ts
// src/lib/theme.svelte.ts
export type Theme = 'system' | 'light' | 'dark';

let theme = $state<Theme>('system');

// $effect.root creates an effect scope outside a component, which is what a
// module-level side effect needs.
$effect.root(() => {
  $effect(() => {
    const root = document.documentElement;
    if (theme === 'system') {
      delete root.dataset.theme;
    } else {
      root.dataset.theme = theme;
    }
  });
});

export function getTheme(): Theme {
  return theme;
}

export function setTheme(next: Theme): void {
  theme = next;
}

/** True while the effective appearance is dark, whichever side chose it.
 *  Call during component initialisation, like any other rune. */
export function createIsDark() {
  let isDark = $state(false);

  const media = window.matchMedia('(prefers-color-scheme: dark)');
  const read = () => {
    const root = document.documentElement;
    isDark =
      root.dataset.theme === 'dark' ||
      (root.dataset.theme !== 'light' && media.matches);
  };

  $effect(() => {
    read();
    media.addEventListener('change', read);
    const observer = new MutationObserver(read);
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme'],
    });
    return () => {
      media.removeEventListener('change', read);
      observer.disconnect();
    };
  });

  return {
    get current() {
      return isDark;
    },
  };
}
```

## Components

```svelte
<!-- src/components/MacButton.svelte -->
<script lang="ts">
  import type { Snippet } from 'svelte';

  type Variant = 'bordered' | 'prominent' | 'tinted' | 'destructive';
  type Size = 'mini' | 'small' | 'regular' | 'large' | 'xlarge';

  interface Props {
    variant?: Variant;
    size?: Size;
    disabled?: boolean;
    children: Snippet;
    onclick?: (event: MouseEvent) => void;
  }

  let {
    variant = 'bordered',
    size = 'regular',
    disabled = false,
    children,
    onclick,
  }: Props = $props();

  const VARIANT_CLASS: Record<Variant, string> = {
    bordered: '',
    prominent: 'mac-button--prominent',
    tinted: 'mac-button--tinted',
    destructive: 'mac-button--destructive',
  };

  const SIZE_CLASS: Record<Size, string> = {
    mini: 'mac-button--mini',
    small: 'mac-button--small',
    regular: '',
    large: 'mac-button--large',
    xlarge: 'mac-button--xlarge',
  };

  const classes = $derived(
    ['mac-button', VARIANT_CLASS[variant], SIZE_CLASS[size]].filter(Boolean).join(' ')
  );

  function handleClick(event: MouseEvent) {
    if (disabled) {
      event.preventDefault();
      return;
    }
    onclick?.(event);
  }
</script>

<button
  class={classes}
  type="button"
  aria-disabled={disabled ? 'true' : undefined}
  onclick={handleClick}
>
  {@render children()}
</button>
```

Disabled buttons use `aria-disabled`, not the `disabled` attribute, so they stay
focusable and the focus ring can explain why the action is unavailable.

```svelte
<!-- src/components/MacSwitch.svelte -->
<script module lang="ts">
  // Module scope, so every instance draws from the same counter and two
  // switches on one page can never share an id.
  let sequence = 0;
  export const nextSwitchId = () => `mac-switch-${++sequence}`;
</script>

<script lang="ts">
  type Size = 'mini' | 'small' | 'regular' | 'large' | 'xlarge';

  interface Props {
    checked?: boolean;
    label: string;
    size?: Size;
    disabled?: boolean;
    onchange?: (checked: boolean) => void;
  }

  let {
    checked = $bindable(false),
    label,
    size = 'regular',
    disabled = false,
    onchange,
  }: Props = $props();

  const SIZE_CLASS: Record<Size, string> = {
    mini: 'mac-switch--mini',
    small: 'mac-switch--small',
    regular: '',
    large: 'mac-switch--large',
    xlarge: 'mac-switch--xlarge',
  };

  const classes = $derived(
    ['mac-switch', SIZE_CLASS[size]].filter(Boolean).join(' ')
  );
  const id = nextSwitchId();
</script>

<label class={classes} for={id}>
  <input
    {id}
    type="checkbox"
    role="switch"
    bind:checked
    {disabled}
    aria-label={label}
    onchange={(event) => onchange?.(event.currentTarget.checked)}
  />
  <span class="mac-switch__knob"></span>
</label>
```

The knob must follow the input: the stylesheet moves it with the sibling
combinator `input:checked ~ .mac-switch__knob`, and the on-state fill comes from
`.mac-switch:has(input:checked)`. The geometry (track, knob, inset and travel)
is one token per size class, so `--large` changes the size without touching the
transition.

```svelte
<!-- src/components/MacSegmentedControl.svelte -->
<script lang="ts" generics="T extends string">
  interface Item {
    value: T;
    label: string;
  }

  interface Props {
    items: ReadonlyArray<Item>;
    value: T;
    label: string;
    disabled?: boolean;
  }

  let { items, value = $bindable(), label, disabled = false }: Props = $props();
</script>

<div class="mac-segmented" role="tablist" aria-label={label}>
  {#each items as item (item.value)}
    <button
      type="button"
      role="tab"
      aria-selected={item.value === value}
      {disabled}
      class="mac-segmented__item"
      class:mac-segmented__item--selected={item.value === value}
      onclick={() => (value = item.value)}
    >
      {item.label}
    </button>
  {/each}
</div>
```

Both the class and the ARIA state carry the selection: the class works without
JavaScript and the attribute keeps assistive technology in step. Use the state
attribute the row's role actually supports — `aria-selected` on a `role="tab"`
or `role="option"`, and `aria-current="page"` on a row inside a `<nav>`, where
`aria-selected` is not valid.

```svelte
<!-- src/components/MacPopover.svelte -->
<script lang="ts">
  import type { Snippet } from 'svelte';

  interface Props {
    trigger: Snippet;
    children: Snippet;
    label?: string;
    offset?: number;
  }

  let { trigger, children, label = 'Details', offset = 6 }: Props = $props();

  let open = $state(false);
  let host = $state<HTMLElement | null>(null);

  $effect(() => {
    if (!open) return;

    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') open = false;
    };
    const onPointerDown = (event: PointerEvent) => {
      if (!host?.contains(event.target as Node)) open = false;
    };

    document.addEventListener('keydown', onKeyDown);
    document.addEventListener('pointerdown', onPointerDown);
    return () => {
      document.removeEventListener('keydown', onKeyDown);
      document.removeEventListener('pointerdown', onPointerDown);
    };
  });
</script>

<div bind:this={host} class="relative inline-flex">
  <button
    type="button"
    class="mac-button"
    aria-haspopup="dialog"
    aria-expanded={open}
    onclick={() => (open = !open)}
  >
    {@render trigger()}
  </button>
  {#if open}
    <div
      class="mac-popover absolute top-full left-0"
      role="dialog"
      aria-label={label}
      style="margin-top: {offset}px"
    >
      {@render children()}
    </div>
  {/if}
</div>
```

Add `mac-glass mac-glass--large` to the panel's class list for the Liquid Glass
variant: the glass modifiers are declared after `.mac-popover` in the
stylesheet, so they take over the fill without a specificity fight.

```svelte
<!-- src/components/MacSearchField.svelte -->
<script lang="ts">
  interface Props {
    value?: string;
    placeholder?: string;
  }

  let { value = $bindable(''), placeholder = 'Search' }: Props = $props();
</script>

<span class="mac-search-wrap">
  <svg
    class="mac-search__icon"
    viewBox="0 0 16 16"
    fill="none"
    stroke="currentColor"
    stroke-width="1.5"
    aria-hidden="true"
  >
    <circle cx="7" cy="7" r="4.5" />
    <path d="M10.5 10.5 14 14" />
  </svg>
  <input class="mac-search" type="search" bind:value {placeholder} aria-label={placeholder} />
</span>
```

## Usage

```svelte
<!-- src/App.svelte -->
<script lang="ts">
  import MacButton from './components/MacButton.svelte';
  import MacPopover from './components/MacPopover.svelte';
  import MacSearchField from './components/MacSearchField.svelte';
  import MacSegmentedControl from './components/MacSegmentedControl.svelte';
  import MacSwitch from './components/MacSwitch.svelte';
  import { getTheme, setTheme } from './lib/theme.svelte';

  type View = 'list' | 'split' | 'board';

  const mailboxes = [
    { name: 'Inbox', detail: '12' },
    { name: 'Flagged', detail: '3' },
    { name: 'Drafts', detail: '' },
  ];

  const messages = [
    { id: 'a', title: 'Release checklist for 27.0', detail: '09:12' },
    { id: 'b', title: 'Liquid Glass review notes', detail: '08:40' },
    { id: 'c', title: 'Sidebar vibrancy measurements', detail: 'Yesterday' },
  ];

  let view = $state<View>('split');
  let query = $state('');
  let mailbox = $state('Inbox');
  let selected = $state('a');
  let unreadOnly = $state(false);
  let withAttachments = $state(false);

  const visible = $derived(
    messages.filter((message) =>
      message.title.toLowerCase().includes(query.toLowerCase())
    )
  );
</script>

<!-- A wallpaper, not a token: translucency needs something behind it. -->
<!-- check_style: allow-next-line MAC001 -- the desktop wallpaper is content, not chrome -->
<div class="grid place-items-center p-mac-40 bg-[linear-gradient(150deg,#cfe0f5,#eef1f6_55%,#dfe6ef)]">
  <div class="mac-window" style="width: 880px; height: 560px">
    <div class="mac-titlebar">
      <div class="mac-titlebar__leading">
        <MacSegmentedControl
          bind:value={view}
          label="View"
          items={[
            { value: 'list', label: 'List' },
            { value: 'split', label: 'Split' },
            { value: 'board', label: 'Board' },
          ]}
        />
      </div>
      <h1 class="mac-titlebar__title">Mailboxes</h1>
      <div class="mac-titlebar__trailing">
        <MacSwitch
          label="Dark appearance"
          checked={getTheme() === 'dark'}
          onchange={(checked) => setTheme(checked ? 'dark' : 'light')}
        />
      </div>
    </div>

    <div class="mac-toolbar mac-toolbar--glass mac-glass">
      <MacSearchField bind:value={query} />
      <span class="mac-toolbar__spacer"></span>
      <MacPopover>
        {#snippet trigger()}
          Filter
        {/snippet}
        <div class="flex flex-col gap-mac-6">
          <MacSwitch bind:checked={unreadOnly} label="Unread only" />
          <MacSwitch bind:checked={withAttachments} label="With attachments" />
        </div>
      </MacPopover>
      <MacButton variant="prominent">New Message</MacButton>
    </div>

    <div class="mac-window__body">
      <nav class="mac-sidebar" aria-label="Mailboxes">
        {#each mailboxes as item (item.name)}
          <div
            class="mac-sidebar-item"
            class:mac-sidebar-item--selected={item.name === mailbox}
            role="link"
            aria-current={item.name === mailbox ? 'page' : undefined}
            onclick={() => (mailbox = item.name)}
            onkeydown={(event) => {
              if (event.key === 'Enter' || event.key === ' ') {
                event.preventDefault();
                mailbox = item.name;
              }
            }}
            tabindex="0"
          >
            <span class="mac-sidebar-item__label">{item.name}</span>
            {#if item.detail}
              <span class="mac-sidebar-item__detail">{item.detail}</span>
            {/if}
          </div>
        {/each}
      </nav>

      <main class="mac-content">
        <h2 class="mac-content__section-title">Today</h2>
        <div role="listbox" aria-label="Messages">
          {#each visible as message (message.id)}
            <div
              class="mac-list-row"
              class:mac-list-row--selected={message.id === selected}
              role="option"
              aria-selected={message.id === selected}
              onclick={() => (selected = message.id)}
              onkeydown={(event) => {
                if (event.key === 'Enter' || event.key === ' ') {
                  event.preventDefault();
                  selected = message.id;
                }
              }}
              tabindex="0"
            >
              <span class="mac-list-row__title">{message.title}</span>
              <span class="mac-list-row__detail">{message.detail}</span>
            </div>
          {/each}
        </div>

        <div class="flex items-center gap-mac-8 mt-mac-16">
          <MacButton variant="tinted">Reply</MacButton>
          <MacButton>Forward</MacButton>
          <span class="mac-separator--vertical" style="height: 16px"></span>
          <MacButton variant="destructive">Delete</MacButton>
          <MacButton disabled>Print</MacButton>
        </div>
      </main>
    </div>
  </div>
</div>
```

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

Two consequences worth stating:

- **Alpha modifiers do not work on token colours.** `bg-accent/50` cannot blend
  a custom property that holds a finished colour. Translucency in this package is
  a stack of explicit layers, so use the token that already has the alpha you
  want (`--mac-fill-quinary`, `--mac-label-secondary`).
- **The spacing ladder is prefixed.** `p-mac-16` is 16px; Tailwind's own `p-4` is
  also 16px, and the prefix keeps the two apart.

## What makes this macOS 27 and not generic

- **Continuous corners.** Measured `border-radius` plus
  `corner-shape: superellipse(1.2)` inside `@supports`: the Apple squircle, not a
  quarter circle, and never a faked larger radius.
- **Small controls.** 24px regular, 16px mini, text saturated at 13px.
- **Two surfaces, two appearance sets.** Controls in the glass toolbar resolve to
  `--mac-on-glass-*`; the same components in the opaque content area resolve to
  `--mac-on-content-*`. The stylesheet switches them from the `.mac-glass`
  ancestor, so no component branches on theme or surface.
- **Layered translucency.** Glass is a stack of low-alpha fills with a
  multi-shadow rim over a measured blur, not one `backdrop-blur` on a semi-grey
  box.
- **Multi-layer shadows.** 2–8 layers with negative spreads.
- **Labels are alpha.** The ladder runs 85% → 3% from one ink, so hierarchy holds
  in both themes.
- **One accent, one destructive colour.** System blue appears once per window;
  system red is reserved for destructive actions.
- **The sidebar is its own surface.** Own background, own inactive state, own
  vibrancy, 24px rows, and selection that recolours the icon and detail text too.
- **The focus ring is the recipe.** A 3.5px `rgba(0, 136, 255, 0.25)` outer ring
  plus a 1px `rgba(0, 136, 255, 0.15)` inner line on `:focus-visible` only, never
  `outline: 2px solid`.
- **Dark mode is its own token set.** The dark sidebar is `rgba(46, 46, 46,
  0.85)` and the dark window is `#1E1E1E`; neither is a filter over the light
  values.

## Related

- [components and patterns](../../references/05-components.md) — the class
  inventory, state tables and the anatomy each rule above is measured from.
