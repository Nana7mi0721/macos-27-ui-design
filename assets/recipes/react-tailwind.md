# Document window — React 18 + Tailwind

The same window as the vanilla recipe, plus `Switch`, `SegmentedControl` and
`Popover` as typed components. Tailwind supplies layout; `macos27.css` supplies
the material. The preset maps every token onto a utility, so no colour, radius
or shadow is typed in a component.

## Install

```bash
npm install -D tailwindcss@^3.4
# from the package root, regenerate the stylesheet you import below
python tools/build_css.py
```

Copy `assets/macos27.css` and `assets/tailwind.preset.js` into your project, for
example `src/macos27.css` and `src/macos27.preset.js`.

## Tailwind configuration

```js
// tailwind.config.js
import { macos27Preset } from './src/macos27.preset.js';

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  presets: [macos27Preset],
};
```

The preset sets `darkMode` to the **attribute**
(`&:where([data-theme="dark"], [data-theme="dark"] *)`), not to a media query —
measured, not a preference: every spelling that puts a bare
`@media (prefers-color-scheme: dark)` into that array generates nothing on
Tailwind 3.4.x (two warnings, zero rules), and the sheet already resolves the
media query for every `--mac-*` token, so a `dark:` utility is only for a layout
that must differ inside an explicitly themed page. It extends Tailwind's own
palettes rather than replacing them. Every entry is a `var(--mac-*)` reference,
so `bg-window` is `var(--mac-window-bg)` and follows the theme with no `dark:`
variant:

```tsx
<header className="flex items-center gap-mac-8 h-[52px] px-mac-12 bg-sidebar"></header>
```

Tailwind v4 uses the `@theme` form instead; the preset exports it as both an
object and paste-ready text:

```css
/* app.css */
@import "tailwindcss";
@import "./macos27.css";
/* paste macos27V4ThemeCSS from its @custom-variant line down: the export
   repeats these two @import lines at the top, and pasting them a second
   time pulls the whole sheet in twice */
```

### Import the stylesheet once

```tsx
// src/main.tsx
import './macos27.css';
import './app.css';
import { createRoot } from 'react-dom/client';
import { App } from './App';

createRoot(document.getElementById('root')!).render(<App />);
```

Tailwind's preflight and the package reset coexist: `macos27.css` resets only
what macOS components need (`box-sizing`, font smoothing, tabular numerals) and
leaves your page typography alone.

## Theme handling

`data-theme` on `<html>` has three states: absent follows the operating system,
`"light"` and `"dark"` pin it. One hook owns it.

```tsx
// src/useTheme.ts
import { useCallback, useEffect, useState } from 'react';

export type Theme = 'system' | 'light' | 'dark';

export function useTheme(): [Theme, (next: Theme) => void] {
  const [theme, setTheme] = useState<Theme>('system');

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'system') {
      delete root.dataset.theme;
    } else {
      root.dataset.theme = theme;
    }
  }, [theme]);

  const update = useCallback((next: Theme) => setTheme(next), []);
  return [theme, update];
}

/** True while the effective appearance is dark, whichever side chose it. */
export function useIsDark(): boolean {
  const [isDark, setIsDark] = useState(false);

  useEffect(() => {
    const root = document.documentElement;
    const media = window.matchMedia('(prefers-color-scheme: dark)');
    const read = () =>
      setIsDark(
        root.dataset.theme === 'dark' ||
          (root.dataset.theme !== 'light' && media.matches)
      );
    read();
    media.addEventListener('change', read);
    const observer = new MutationObserver(read);
    observer.observe(root, { attributes: true, attributeFilter: ['data-theme'] });
    return () => {
      media.removeEventListener('change', read);
      observer.disconnect();
    };
  }, []);

  return isDark;
}
```

## Components

```tsx
// src/components/Button.tsx
import type { ButtonHTMLAttributes, ReactNode } from 'react';

export type ButtonVariant = 'bordered' | 'prominent' | 'tinted' | 'destructive';
export type ButtonSize = 'mini' | 'small' | 'regular' | 'large' | 'xlarge';

const VARIANT_CLASS: Record<ButtonVariant, string> = {
  bordered: '',
  prominent: 'mac-button--prominent',
  tinted: 'mac-button--tinted',
  destructive: 'mac-button--destructive',
};

const SIZE_CLASS: Record<ButtonSize, string> = {
  mini: 'mac-button--mini',
  small: 'mac-button--small',
  regular: '',
  large: 'mac-button--large',
  xlarge: 'mac-button--xlarge',
};

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  children: ReactNode;
}

export function Button({
  variant = 'bordered',
  size = 'regular',
  className = '',
  children,
  ...rest
}: ButtonProps) {
  const classes = ['mac-button', VARIANT_CLASS[variant], SIZE_CLASS[size], className]
    .filter(Boolean)
    .join(' ');
  return (
    <button className={classes} type="button" {...rest}>
      {children}
    </button>
  );
}
```

Disabled buttons use `aria-disabled`, not the `disabled` attribute, so they stay
focusable and the focus ring can explain why the action is unavailable. Wire the
click guard in your handler:

```tsx
export function Button({ onClick, ...rest }: ButtonProps) {
  return (
    <button
      onClick={(event) => {
        if (event.currentTarget.getAttribute('aria-disabled') === 'true') {
          event.preventDefault();
          return;
        }
        onClick?.(event);
      }}
      {...rest}
    />
  );
}
```

### Switch

The markup is fixed: the native checkbox first, then the knob as a sibling, both
inside the `.mac-switch` label. The knob's travel is a token per size class, so
the size modifier changes the geometry without touching the transition.

```tsx
// src/components/Switch.tsx
import { useId } from 'react';
import type { ChangeEvent } from 'react';

export type ControlSize = 'mini' | 'small' | 'regular' | 'large' | 'xlarge';

const SIZE_CLASS: Record<ControlSize, string> = {
  mini: 'mac-switch--mini',
  small: 'mac-switch--small',
  regular: '',
  large: 'mac-switch--large',
  xlarge: 'mac-switch--xlarge',
};

export interface SwitchProps {
  checked: boolean;
  onCheckedChange: (checked: boolean) => void;
  /** Accessible name. Rendered next to the control by the caller, or off-screen. */
  label: string;
  size?: ControlSize;
  disabled?: boolean;
}

export function Switch({
  checked,
  onCheckedChange,
  label,
  size = 'regular',
  disabled = false,
}: SwitchProps) {
  const id = useId();
  const classes = ['mac-switch', SIZE_CLASS[size]].filter(Boolean).join(' ');

  return (
    <span className="inline-flex items-center gap-mac-6">
      <label className={classes} htmlFor={id}>
        <input
          id={id}
          type="checkbox"
          role="switch"
          checked={checked}
          disabled={disabled}
          aria-label={label}
          onChange={(event: ChangeEvent<HTMLInputElement>) =>
            onCheckedChange(event.currentTarget.checked)
          }
        />
        <span className="mac-switch__knob" />
      </label>
    </span>
  );
}
```

`checked` is the only state the component owns; the visual on/off comes from
`.mac-switch input:checked`, so a controlled React state and the rendered track
can never disagree.

### SegmentedControl

```tsx
// src/components/SegmentedControl.tsx
export interface SegmentedItem<T extends string> {
  value: T;
  label: string;
}

export interface SegmentedControlProps<T extends string> {
  items: ReadonlyArray<SegmentedItem<T>>;
  value: T;
  onChange: (value: T) => void;
  label: string;
  disabled?: boolean;
}

export function SegmentedControl<T extends string>({
  items,
  value,
  onChange,
  label,
  disabled = false,
}: SegmentedControlProps<T>) {
  return (
    <div className="mac-segmented" role="tablist" aria-label={label}>
      {items.map((item) => {
        const selected = item.value === value;
        return (
          <button
            key={item.value}
            type="button"
            role="tab"
            aria-selected={selected}
            disabled={disabled}
            className={
              selected
                ? 'mac-segmented__item mac-segmented__item--selected'
                : 'mac-segmented__item'
            }
            onClick={() => onChange(item.value)}
          >
            {item.label}
          </button>
        );
      })}
    </div>
  );
}
```

Both the class and the ARIA state carry the selection: the class works without
JavaScript and the attribute keeps assistive technology in step. Use the state
attribute the row's role actually supports — `aria-selected` on a `role="tab"`
or `role="option"`, and `aria-current="page"` on a row inside a `<nav>`, where
`aria-selected` is not valid.

### Popover

A popover is the panel surface at radius 20. It is anchored, not absolutely
positioned by hand, and it closes on Escape and on an outside press.

```tsx
// src/components/Popover.tsx
import { useEffect, useRef, useState } from 'react';
import type { ReactNode } from 'react';

export interface PopoverProps {
  /** Rendered inside .mac-button; receives the open state. */
  trigger: (open: boolean) => ReactNode;
  children: ReactNode;
  /** Distance from the trigger in px. */
  offset?: number;
}

export function Popover({ trigger, children, offset = 6 }: PopoverProps) {
  const [open, setOpen] = useState(false);
  const hostRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setOpen(false);
    };
    const onPointerDown = (event: PointerEvent) => {
      if (!hostRef.current?.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener('keydown', onKeyDown);
    document.addEventListener('pointerdown', onPointerDown);
    return () => {
      document.removeEventListener('keydown', onKeyDown);
      document.removeEventListener('pointerdown', onPointerDown);
    };
  }, [open]);

  return (
    <div className="relative inline-flex" ref={hostRef}>
      <button
        type="button"
        className="mac-button"
        aria-haspopup="dialog"
        aria-expanded={open}
        onClick={() => setOpen((value) => !value)}
      >
        {trigger(open)}
      </button>
      {open ? (
        <div
          className="mac-popover absolute top-full left-0"
          role="dialog"
          aria-label="Details"
          style={{ marginTop: `${offset}px` }}
        >
          {children}
        </div>
      ) : null}
    </div>
  );
}
```

Add `mac-glass mac-glass--large` to the popover's class list for the Liquid
Glass variant. The glass modifiers are declared after `.mac-popover` in the
stylesheet, so they take over the fill without a specificity fight.

### SearchField

```tsx
// src/components/SearchField.tsx
import type { ChangeEvent } from 'react';

export interface SearchFieldProps {
  value: string;
  onValueChange: (value: string) => void;
  placeholder?: string;
}

export function SearchField({
  value,
  onValueChange,
  placeholder = 'Search',
}: SearchFieldProps) {
  return (
    <span className="mac-search-wrap">
      <svg
        className="mac-search__icon"
        viewBox="0 0 16 16"
        fill="none"
        stroke="currentColor"
        strokeWidth={1.5}
        aria-hidden="true"
      >
        <circle cx={7} cy={7} r={4.5} />
        <path d="M10.5 10.5 14 14" />
      </svg>
      <input
        className="mac-search"
        type="search"
        value={value}
        placeholder={placeholder}
        aria-label={placeholder}
        onChange={(event: ChangeEvent<HTMLInputElement>) =>
          onValueChange(event.currentTarget.value)
        }
      />
    </span>
  );
}
```

## Usage

```tsx
// src/App.tsx
import { useState } from 'react';
import { Button } from './components/Button';
import { Popover } from './components/Popover';
import { SearchField } from './components/SearchField';
import { SegmentedControl } from './components/SegmentedControl';
import { Switch } from './components/Switch';
import { useTheme } from './useTheme';

type View = 'list' | 'split' | 'board';

const MAILBOXES = [
  { name: 'Inbox', detail: '12', unread: true },
  { name: 'Flagged', detail: '3', unread: false },
  { name: 'Drafts', detail: '', unread: false },
];

const MESSAGES = [
  { id: 'a', title: 'Release checklist for 27.0', detail: '09:12' },
  { id: 'b', title: 'Liquid Glass review notes', detail: '08:40' },
  { id: 'c', title: 'Sidebar vibrancy measurements', detail: 'Yesterday' },
];

export function App() {
  const [theme, setTheme] = useTheme();
  const [view, setView] = useState<View>('split');
  const [query, setQuery] = useState('');
  const [mailbox, setMailbox] = useState('Inbox');
  const [selected, setSelected] = useState('a');

  const visible = MESSAGES.filter((message) =>
    message.title.toLowerCase().includes(query.toLowerCase())
  );

  return (
    // A wallpaper, not a token: translucency needs something behind it.
    // check_style: allow-next-line MAC001 -- the desktop wallpaper is content, not chrome
    <div className="grid place-items-center p-mac-40 bg-[linear-gradient(150deg,#cfe0f5,#eef1f6_55%,#dfe6ef)]">
      <div className="mac-window" style={{ width: 880, height: 560 }}>
        <div className="mac-titlebar">
          <div className="mac-titlebar__leading">
            <SegmentedControl
              label="View"
              value={view}
              onChange={setView}
              items={[
                { value: 'list', label: 'List' },
                { value: 'split', label: 'Split' },
                { value: 'board', label: 'Board' },
              ]}
            />
          </div>
          <h1 className="mac-titlebar__title">Mailboxes</h1>
          <div className="mac-titlebar__trailing">
            <Switch
              label="Dark appearance"
              checked={theme === 'dark'}
              onCheckedChange={(checked) => setTheme(checked ? 'dark' : 'light')}
            />
          </div>
        </div>

        <div className="mac-toolbar mac-toolbar--glass mac-glass">
          <SearchField value={query} onValueChange={setQuery} />
          <span className="mac-toolbar__spacer" />
          <Popover trigger={() => 'Filter'}>
            <div className="flex flex-col gap-mac-6">
              <Switch label="Unread only" checked={false} onCheckedChange={() => {}} />
              <Switch label="With attachments" checked={false} onCheckedChange={() => {}} />
            </div>
          </Popover>
          <Button variant="prominent">New Message</Button>
        </div>

        <div className="mac-window__body">
          <nav className="mac-sidebar" aria-label="Mailboxes">
            {MAILBOXES.map((item) => (
              <div
                key={item.name}
                className={
                  item.name === mailbox
                    ? 'mac-sidebar-item mac-sidebar-item--selected'
                    : 'mac-sidebar-item'
                }
                role="link"
                aria-current={item.name === mailbox ? 'page' : undefined}
                tabIndex={0}
                onClick={() => setMailbox(item.name)}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' || event.key === ' ') {
                    event.preventDefault();
                    setMailbox(item.name);
                  }
                }}
              >
                <span className="mac-sidebar-item__label">{item.name}</span>
                {item.detail ? (
                  <span className="mac-sidebar-item__detail">{item.detail}</span>
                ) : null}
              </div>
            ))}
          </nav>

          <main className="mac-content">
            <h2 className="mac-content__section-title">Today</h2>
            <div role="listbox" aria-label="Messages">
              {visible.map((message) => (
                <div
                  key={message.id}
                  className={
                    message.id === selected
                      ? 'mac-list-row mac-list-row--selected'
                      : 'mac-list-row'
                  }
                  role="option"
                  aria-selected={message.id === selected}
                  tabIndex={0}
                  onClick={() => setSelected(message.id)}
                  onKeyDown={(event) => {
                    if (event.key === 'Enter' || event.key === ' ') {
                      event.preventDefault();
                      setSelected(message.id);
                    }
                  }}
                >
                  <span className="mac-list-row__title">{message.title}</span>
                  <span className="mac-list-row__detail">{message.detail}</span>
                </div>
              ))}
            </div>
            <div className="flex items-center gap-mac-8 mt-mac-16">
              <Button variant="tinted">Reply</Button>
              <Button>Forward</Button>
              <span className="mac-separator--vertical" style={{ height: 16 }} />
              <Button variant="destructive">Delete</Button>
              <Button aria-disabled="true">Print</Button>
            </div>
          </main>
        </div>
      </div>
    </div>
  );
}
```

## Token to class mapping

Read this table before you reach for a raw value. The left column is the token
path in `assets/macos27.tokens.json`, the middle column is the Tier 1 property
the preset resolves, and the right column is what you write.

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
- **Small controls.** 24px regular, 16px mini, text saturated at 13px. Tailwind's
  default `py-2 px-4 text-base` button is 42px tall and instantly off-system.
- **Two surfaces, two appearance sets.** Controls in the glass toolbar resolve to
  `--mac-on-glass-*`; the same components in the opaque content area resolve to
  `--mac-on-content-*`. The stylesheet switches them from the `.mac-glass`
  ancestor, so no component branches on theme or surface.
- **Layered translucency.** Glass is a stack of low-alpha fills with a
  multi-shadow rim over a measured blur, not one `backdrop-blur` on a semi-grey
  box.
- **Multi-layer shadows.** 2–8 layers with negative spreads. `shadow-md` and
  `shadow-window-active` are not interchangeable.
- **Labels are alpha.** The ladder runs 85% → 3% from one ink. Tailwind's
  `text-gray-500` is a different colour in light and dark by construction.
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
