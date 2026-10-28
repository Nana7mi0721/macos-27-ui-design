/**
 * macOS 27 ("Liquid Glass") — Tailwind bridge.
 * ---------------------------------------------------------------------------
 * Companion to assets/macos27.css. Every entry here is a `var(--mac-*)`
 * reference to a Tier 1 custom property, so this file duplicates no value: fix
 * a token, rebuild the stylesheet, and Tailwind follows. Load the stylesheet
 * first — the preset is meaningless without it:
 *
 *   <link rel="stylesheet" href="assets/macos27.css">
 *
 * Two consumers, both exported:
 *
 *   macos27Preset      a Tailwind v3 preset object (`presets: [macos27Preset]`)
 *   macos27V4Theme     the same map in Tailwind v4 `@theme` form, as an object
 *   macos27V4ThemeCSS  the v4 form as paste-ready CSS text
 *
 * The colour names are the twelve macOS system families plus the semantic
 * surfaces and the label ladder. Tailwind's own palettes are *extended*, never
 * replaced, so `bg-red-500` still exists while `bg-red` is system red.
 *
 * Alpha modifiers (`bg-accent/50`) do NOT work on these entries: a custom
 * property holds a finished colour, not an `rgb()` channel triple, so Tailwind
 * cannot blend it. For translucency use the mac classes or the token
 * properties directly — the package's translucency is a stack of layers, not
 * one alpha-modified fill.
 */

/* ---------------------------------------------------------------- colours */

/**
 * The twelve macOS system families, each with its vibrant sibling. `bg-blue` is
 * system blue and `bg-blue-vibrant` is the vibrancy variant that belongs on a
 * translucent surface.
 */
const FAMILY_NAMES = [
  'red',
  'orange',
  'yellow',
  'green',
  'mint',
  'teal',
  'cyan',
  'blue',
  'indigo',
  'purple',
  'pink',
  'brown',
];

function families(names) {
  const out = {};
  for (const name of names) {
    out[name] = {
      DEFAULT: 'var(--mac-' + name + ')',
      vibrant: 'var(--mac-' + name + '-vibrant)',
    };
  }
  return out;
}

export const macos27Colors = {
  // The one accent. Exactly one accent per window (CONTRACT.md §6).
  accent: 'var(--mac-accent)',
  'accent-vibrant': 'var(--mac-accent-vibrant)',
  // Destructive only: never a decorative red.
  destructive: 'var(--mac-destructive)',

  // Surfaces.
  window: 'var(--mac-window-bg)',
  sidebar: 'var(--mac-sidebar-bg)',
  'sidebar-inactive': 'var(--mac-sidebar-bg-inactive)',
  panel: 'var(--mac-panel-bg)',
  separator: 'var(--mac-separator)',

  // The alpha label ladder — text is opacity on one ink, never a set of greys.
  label: {
    primary: 'var(--mac-label-primary)',
    secondary: 'var(--mac-label-secondary)',
    tertiary: 'var(--mac-label-tertiary)',
    quaternary: 'var(--mac-label-quaternary)',
    quinary: 'var(--mac-label-quinary)',
    seximal: 'var(--mac-label-seximal)',
  },

  // Labels that sit ON the accent fill.
  'label-on-accent': {
    DEFAULT: 'var(--mac-label-on-accent)',
    secondary: 'var(--mac-label-on-accent-secondary)',
    tertiary: 'var(--mac-label-on-accent-tertiary)',
    quaternary: 'var(--mac-label-on-accent-quaternary)',
    quinary: 'var(--mac-label-on-accent-quinary)',
    seximal: 'var(--mac-label-on-accent-seximal)',
  },

  // The SURFACE fill ramp (10/8/5/3/2%). Not the label ladder, and not
  // appearance.*.Fills — three different things share the word "fill".
  fill: {
    primary: 'var(--mac-fill-primary)',
    secondary: 'var(--mac-fill-secondary)',
    tertiary: 'var(--mac-fill-tertiary)',
    quaternary: 'var(--mac-fill-quaternary)',
    quinary: 'var(--mac-fill-quinary)',
  },

  // Control bodies: off = the grey pill, on = the accent.
  control: {
    on: 'var(--mac-control-on-idle)',
    off: 'var(--mac-control-off-idle)',
  },

  ...families(FAMILY_NAMES),
};

/* ----------------------------------------------------------------- radii */

/**
 * metric.radius is per size class, not one scale, and buttons go `pill` at
 * large and xlarge. `rounded-control` is the regular rung, the package
 * default.
 */
export const macos27Radii = {
  control: 'var(--mac-radius-control-regular)',
  'control-mini': 'var(--mac-radius-control-mini)',
  'control-small': 'var(--mac-radius-control-small)',
  'control-regular': 'var(--mac-radius-control-regular)',
  'control-large': 'var(--mac-radius-control-large)',
  'control-xlarge': 'var(--mac-radius-control-xlarge)',
  button: 'var(--mac-radius-button-regular)',
  'button-mini': 'var(--mac-radius-button-mini)',
  'button-small': 'var(--mac-radius-button-small)',
  'button-regular': 'var(--mac-radius-button-regular)',
  'button-large': 'var(--mac-radius-button-large)',
  'button-xlarge': 'var(--mac-radius-button-xlarge)',
  well: 'var(--mac-radius-well-regular)',
  'well-mini': 'var(--mac-radius-well-mini)',
  'well-small': 'var(--mac-radius-well-small)',
  'well-regular': 'var(--mac-radius-well-regular)',
  'well-large': 'var(--mac-radius-well-large)',
  'well-xlarge': 'var(--mac-radius-well-xlarge)',
  'checkbox-mini': 'var(--mac-radius-checkbox-mini)',
  'checkbox-small': 'var(--mac-radius-checkbox-small)',
  'checkbox-regular': 'var(--mac-radius-checkbox-regular)',
  'checkbox-large': 'var(--mac-radius-checkbox-large)',
  'checkbox-xlarge': 'var(--mac-radius-checkbox-xlarge)',
  menu: 'var(--mac-radius-menu)',
  tooltip: 'var(--mac-radius-tooltip)',
  'group-box': 'var(--mac-radius-group-box)',
  window: 'var(--mac-radius-window)',
  panel: 'var(--mac-radius-panel)',
  popover: 'var(--mac-radius-popover)',
  notification: 'var(--mac-radius-notification)',
  alert: 'var(--mac-radius-alert)',
  pill: 'var(--mac-radius-pill)',
};

/* ------------------------------------------------------------------ type */

const stylesV3 = {
  'large-title': 'large-title',
  title1: 'title1',
  title2: 'title2',
  title3: 'title3',
  headline: 'headline',
  body: 'body',
  callout: 'callout',
  subheadline: 'subheadline',
  footnote: 'footnote',
  caption1: 'caption1',
  caption2: 'caption2',
};

function fontSizeTuple(style) {
  return [
    'var(--mac-text-' + style + '-size)',
    {
      lineHeight: 'var(--mac-text-' + style + '-line)',
      fontWeight: 'var(--mac-text-' + style + '-weight)',
    },
  ];
}

export const macos27FontSizes = {};
for (const [name, style] of Object.entries(stylesV3)) {
  macos27FontSizes[name] = fontSizeTuple(style);
}

/**
 * Loose and tight leading are compositional, so they are not extra sizes:
 * `text-body` plus `leading-[calc(var(--mac-text-body-line)+2px)]`. There is no
 * `--mac-text-*-line-loose` property.
 */
export const macos27FontWeights = {
  regular: 'var(--mac-weight-regular)',
  medium: 'var(--mac-weight-medium)',
  semibold: 'var(--mac-weight-semibold)',
  bold: 'var(--mac-weight-bold)',
  heavy: 'var(--mac-weight-heavy)',
};

export const macos27FontFamilies = {
  sans: 'var(--mac-font-sans)',
  mono: 'var(--mac-font-mono)',
};

/* --------------------------------------------------------------- spacing */

/**
 * The package's own spacing ladder — DERIVED, not a token (NAMING.md §9,
 * references/04-metrics.md §6): the kit records no spacing scale. The keys
 * carry a prefix on purpose: `p-mac-16` means 16px, whereas Tailwind's own
 * `p-4` is 16px and would collide.
 */
export const macos27Spacing = {
  'mac-4': 'var(--mac-space-4)',
  'mac-6': 'var(--mac-space-6)',
  'mac-8': 'var(--mac-space-8)',
  'mac-10': 'var(--mac-space-10)',
  'mac-12': 'var(--mac-space-12)',
  'mac-16': 'var(--mac-space-16)',
  'mac-20': 'var(--mac-space-20)',
  'mac-24': 'var(--mac-space-24)',
  'mac-32': 'var(--mac-space-32)',
  'mac-40': 'var(--mac-space-40)',
};

/* --------------------------------------------------------------- shadows */

/**
 * Every one of these is a multi-layer stack with negative spreads. Never
 * replace one with `0 1px 2px rgba(0,0,0,.2)` — a single soft shadow is the
 * most recognisable tell of a fake macOS surface.
 */
export const macos27Shadows = {
  'window-active': 'var(--mac-shadow-window-active)',
  'window-inactive': 'var(--mac-shadow-window-inactive)',
  panel: 'var(--mac-shadow-panel)',
  'focus-ring': 'var(--mac-focus-ring-shadow)',
  'glass-regular-small': 'var(--mac-glass-regular-small-shadow)',
  'glass-regular-medium': 'var(--mac-glass-regular-medium-shadow)',
  'glass-regular-large': 'var(--mac-glass-regular-large-shadow)',
  'glass-menus': 'var(--mac-glass-menus-shadow)',
  'glass-dock': 'var(--mac-glass-dock-shadow)',
  'glass-notification': 'var(--mac-glass-notification-shadow)',
};

/* ------------------------------------------------------- blur and motion */

/** Measured Sketch backdrop blurs (blur.*). Theme-resolved where they differ. */
export const macos27Blurs = {
  window: 'var(--mac-blur-window)',
  'window-inactive': 'var(--mac-blur-window-inactive)',
  sidebar: 'var(--mac-blur-sidebar)',
  'sidebar-inactive': 'var(--mac-blur-sidebar-inactive)',
  toolbar: 'var(--mac-blur-toolbar)',
  menu: 'var(--mac-blur-menu)',
  'menu-bar-item': 'var(--mac-blur-menu-bar-item)',
  popover: 'var(--mac-blur-popover)',
  notification: 'var(--mac-blur-notification)',
  'scroll-edge': 'var(--mac-blur-scroll-edge)',
  'scroll-edge-soft': 'var(--mac-blur-scroll-edge-soft)',
  // The five material weights are an APPROXIMATION: the kit records no blur
  // for a bare material.
  'material-ultra-thin': 'var(--mac-blur-material-ultra-thin)',
  'material-thin': 'var(--mac-blur-material-thin)',
  'material-regular': 'var(--mac-blur-material-regular)',
  'material-thick': 'var(--mac-blur-material-thick)',
  'material-ultra-thick': 'var(--mac-blur-material-ultra-thick)',
};

/**
 * motion.duration and motion.easing are marked DERIVED in the token file: the
 * kit encodes no timings, so every transition in this package is already an
 * approximation. Use these names rather than writing your own cubic-bezier.
 */
export const macos27Durations = {
  instant: 'var(--mac-duration-instant)',
  fast: 'var(--mac-duration-fast)',
  base: 'var(--mac-duration-base)',
  slow: 'var(--mac-duration-slow)',
  panel: 'var(--mac-duration-panel)',
};

export const macos27Easings = {
  standard: 'var(--mac-ease-standard)',
  out: 'var(--mac-ease-out)',
  spring: 'var(--mac-ease-spring)',
};

/* ---------------------------------------------------- component classes */

/**
 * The `mac-*` component layer: every class tools/NAMING.md §12.1 registers,
 * grouped by component. Generated from that table by tools/build_css.py —
 * change the registry, never this object. Each name is a class the
 * stylesheet defines, so a component can be lifted with
 * `macos27Components.segmentedControl`, and `macos27ComponentClasses` is
 * the same set as one sorted list for a coverage check or a purge safelist.
 *
 * This object is per row of §12.1 and is not deduplicated: `mac-button--popup`
 * and `mac-button--pulldown` are named by two rows each, so the grouped names
 * outnumber the flat list by two. The two exports are set-equal — keep it.
 */
export const macos27Components = {
  'button': [
    'mac-button', 'mac-button--prominent', 'mac-button--tinted',
    'mac-button--destructive', 'mac-button--borderless',
    'mac-button--popup', 'mac-button--pulldown', 'mac-button--toggle',
    'mac-button--mini', 'mac-button--small', 'mac-button--large',
    'mac-button--xlarge',
  ],
  'pop-up-pulldown': [
    'mac-popup', 'mac-pulldown', 'mac-button--popup',
    'mac-button--pulldown',
  ],
  'combo-box': [
    'mac-combo', 'mac-combo__field', 'mac-combo__well',
  ],
  'disclosure-button': [
    'mac-disclosure',
  ],
  'text-field': [
    'mac-input', 'mac-input-wrap', 'mac-input__adornment',
  ],
  'search-field': [
    'mac-search-wrap', 'mac-search', 'mac-search__icon',
    'mac-search__clear',
  ],
  'checkbox': [
    'mac-checkbox', 'mac-checkbox__box',
  ],
  'radio-button': [
    'mac-radio', 'mac-radio__box',
  ],
  'switch': [
    'mac-switch-wrap', 'mac-switch', 'mac-switch--on', 'mac-switch--mini',
    'mac-switch--small', 'mac-switch--large', 'mac-switch--xlarge',
    'mac-switch__knob',
  ],
  'segmented-control': [
    'mac-segmented', 'mac-segmented__item',
    'mac-segmented__item--selected',
  ],
  'slider': [
    'mac-slider', 'mac-slider__input', 'mac-slider__knob',
  ],
  'stepper': [
    'mac-stepper', 'mac-stepper--bare', 'mac-stepper__field',
    'mac-stepper__buttons', 'mac-stepper__button',
    'mac-stepper__button--down',
  ],
  'progress': [
    'mac-progress', 'mac-progress--small', 'mac-progress--indeterminate',
    'mac-progress__bar', 'mac-progress__fill',
  ],
  'spinner': [
    'mac-spinner', 'mac-spinner--regular',
  ],
  'menu': [
    'mac-menu', 'mac-menu__header', 'mac-menu__separator', 'mac-menu-item',
    'mac-menu-item--destructive', 'mac-menu-item__check',
    'mac-menu-item__label', 'mac-menu-item__shortcut',
  ],
  'toolbar': [
    'mac-toolbar', 'mac-toolbar--glass', 'mac-toolbar__item',
    'mac-toolbar__separator', 'mac-toolbar__spacer',
  ],
  'sidebar': [
    'mac-sidebar', 'mac-sidebar__header', 'mac-sidebar-item',
    'mac-sidebar-item--selected', 'mac-sidebar-item__icon',
    'mac-sidebar-item__label', 'mac-sidebar-item__detail',
  ],
  'list-table': [
    'mac-list', 'mac-list-row', 'mac-list-row--selected',
    'mac-list-row__title', 'mac-list-row__detail',
  ],
  'popover': [
    'mac-popover', 'mac-popover--panel', 'mac-popover__arrow',
    'mac-popover__title', 'mac-popover__row', 'mac-popover__value',
    'mac-popover__buttons',
  ],
  'tooltip': [
    'mac-tooltip',
  ],
  'alert': [
    'mac-alert', 'mac-alert__icon', 'mac-alert__title', 'mac-alert__body',
    'mac-alert__buttons', 'mac-alert__button',
  ],
  'sheet': [
    'mac-sheet-scrim',
  ],
  'notification': [
    'mac-notification', 'mac-notification__icon',
    'mac-notification__title', 'mac-notification__time',
  ],
  'tab-bar': [
    'mac-tabbar', 'mac-tabbar__tab', 'mac-tabbar__tab--selected',
  ],
  'colour-well': [
    'mac-color-well', 'mac-color-well__swatch',
  ],
  'group-box': [
    'mac-group-box',
  ],
  'scrollbar': [
    'mac-scroll',
  ],
  'window': [
    'mac-window', 'mac-window--inactive', 'mac-window--panel',
    'mac-window__body', 'mac-window__traffic', 'mac-window__light',
    'mac-window__light--close', 'mac-window__light--minimize',
    'mac-window__light--expand',
  ],
  'titlebar': [
    'mac-titlebar', 'mac-titlebar__leading', 'mac-titlebar__title',
    'mac-titlebar__subtitle', 'mac-titlebar__trailing',
  ],
  'content': [
    'mac-content', 'mac-content__section-title',
  ],
  'separator': [
    'mac-separator', 'mac-separator--vertical',
  ],
  'material': [
    'mac-material', 'mac-material--ultra-thin', 'mac-material--thin',
    'mac-material--thick', 'mac-material--ultra-thick',
  ],
  'glass': [
    'mac-glass', 'mac-glass--small', 'mac-glass--small-inactive',
    'mac-glass--small-tinted', 'mac-glass--large', 'mac-glass--dock',
    'mac-glass--menus', 'mac-glass--notification',
  ],
  'text': [
    'mac-text-large-title', 'mac-text-title1', 'mac-text-title2',
    'mac-text-title3', 'mac-text-headline', 'mac-text-body',
    'mac-text-callout', 'mac-text-subheadline', 'mac-text-footnote',
    'mac-text-caption1', 'mac-text-caption2', 'mac-text--em',
    'mac-text--loose', 'mac-text--tight',
  ],
  'utilities': [
    'mac-focus-ring', 'mac-icon', 'mac-icon--sm', 'mac-icon--xs',
    'mac-hidden', 'mac-adornment', 'mac-tabular',
  ],
};

/**
 * The same names as one sorted list, deduplicated. Its length is the number
 * of distinct classes §12.1 defines — two fewer than the grouped object,
 * which repeats two cross-listed names — and it is what a project purges or
 * safelists as a set.
 */
export const macos27ComponentClasses = [
    'mac-adornment', 'mac-alert', 'mac-alert__body', 'mac-alert__button',
    'mac-alert__buttons', 'mac-alert__icon', 'mac-alert__title',
    'mac-button', 'mac-button--borderless', 'mac-button--destructive',
    'mac-button--large', 'mac-button--mini', 'mac-button--popup',
    'mac-button--prominent', 'mac-button--pulldown', 'mac-button--small',
    'mac-button--tinted', 'mac-button--toggle', 'mac-button--xlarge',
    'mac-checkbox', 'mac-checkbox__box', 'mac-color-well',
    'mac-color-well__swatch', 'mac-combo', 'mac-combo__field',
    'mac-combo__well', 'mac-content', 'mac-content__section-title',
    'mac-disclosure', 'mac-focus-ring', 'mac-glass', 'mac-glass--dock',
    'mac-glass--large', 'mac-glass--menus', 'mac-glass--notification',
    'mac-glass--small', 'mac-glass--small-inactive',
    'mac-glass--small-tinted', 'mac-group-box', 'mac-hidden', 'mac-icon',
    'mac-icon--sm', 'mac-icon--xs', 'mac-input', 'mac-input-wrap',
    'mac-input__adornment', 'mac-list', 'mac-list-row',
    'mac-list-row--selected', 'mac-list-row__detail',
    'mac-list-row__title', 'mac-material', 'mac-material--thick',
    'mac-material--thin', 'mac-material--ultra-thick',
    'mac-material--ultra-thin', 'mac-menu', 'mac-menu-item',
    'mac-menu-item--destructive', 'mac-menu-item__check',
    'mac-menu-item__label', 'mac-menu-item__shortcut', 'mac-menu__header',
    'mac-menu__separator', 'mac-notification', 'mac-notification__icon',
    'mac-notification__time', 'mac-notification__title', 'mac-popover',
    'mac-popover--panel', 'mac-popover__arrow', 'mac-popover__buttons',
    'mac-popover__row', 'mac-popover__title', 'mac-popover__value',
    'mac-popup', 'mac-progress', 'mac-progress--indeterminate',
    'mac-progress--small', 'mac-progress__bar', 'mac-progress__fill',
    'mac-pulldown', 'mac-radio', 'mac-radio__box', 'mac-scroll',
    'mac-search', 'mac-search-wrap', 'mac-search__clear',
    'mac-search__icon', 'mac-segmented', 'mac-segmented__item',
    'mac-segmented__item--selected', 'mac-separator',
    'mac-separator--vertical', 'mac-sheet-scrim', 'mac-sidebar',
    'mac-sidebar-item', 'mac-sidebar-item--selected',
    'mac-sidebar-item__detail', 'mac-sidebar-item__icon',
    'mac-sidebar-item__label', 'mac-sidebar__header', 'mac-slider',
    'mac-slider__input', 'mac-slider__knob', 'mac-spinner',
    'mac-spinner--regular', 'mac-stepper', 'mac-stepper--bare',
    'mac-stepper__button', 'mac-stepper__button--down',
    'mac-stepper__buttons', 'mac-stepper__field', 'mac-switch',
    'mac-switch--large', 'mac-switch--mini', 'mac-switch--on',
    'mac-switch--small', 'mac-switch--xlarge', 'mac-switch-wrap',
    'mac-switch__knob', 'mac-tabbar', 'mac-tabbar__tab',
    'mac-tabbar__tab--selected', 'mac-tabular', 'mac-text--em',
    'mac-text--loose', 'mac-text--tight', 'mac-text-body',
    'mac-text-callout', 'mac-text-caption1', 'mac-text-caption2',
    'mac-text-footnote', 'mac-text-headline', 'mac-text-large-title',
    'mac-text-subheadline', 'mac-text-title1', 'mac-text-title2',
    'mac-text-title3', 'mac-titlebar', 'mac-titlebar__leading',
    'mac-titlebar__subtitle', 'mac-titlebar__title',
    'mac-titlebar__trailing', 'mac-toolbar', 'mac-toolbar--glass',
    'mac-toolbar__item', 'mac-toolbar__separator', 'mac-toolbar__spacer',
    'mac-tooltip', 'mac-window', 'mac-window--inactive',
    'mac-window--panel', 'mac-window__body', 'mac-window__light',
    'mac-window__light--close', 'mac-window__light--expand',
    'mac-window__light--minimize', 'mac-window__traffic',
];

/* ------------------------------------------------------------- v4 @theme */

/**
 * Tailwind v4 consumes flat `--namespace-name` keys. `--color-accent` gives
 * `bg-accent` / `text-accent`, `--radius-window` gives `rounded-window`,
 * `--text-body--line-height` pairs a size with its leading, and `--blur-menu`
 * gives `backdrop-blur-menu`.
 */
function flatten(prefix, entries, transform) {
  const out = {};
  for (const [name, value] of Object.entries(entries)) {
    const key = '--' + prefix + '-' + name;
    out[key] = transform ? transform(value, name) : value;
  }
  return out;
}

/** Nested Tailwind colour objects become flat v4 keys: label.primary ->
 *  --color-label-primary. */
function flattenColors(node, path) {
  const out = {};
  for (const [name, value] of Object.entries(node)) {
    const key =
      path === '' ? name : name === 'DEFAULT' ? path : path + '-' + name;
    if (value && typeof value === 'object') {
      Object.assign(out, flattenColors(value, key));
    } else {
      out['--color-' + key] = value;
    }
  }
  return out;
}

export const macos27V4Theme = {
  ...flattenColors(macos27Colors, ''),
  ...flatten('radius', macos27Radii),
  ...flatten('font', macos27FontFamilies),
  ...flatten('font-weight', macos27FontWeights),
  ...flatten('spacing', macos27Spacing),
  ...flatten('shadow', macos27Shadows),
  ...flatten('blur', macos27Blurs),
  ...Object.fromEntries(
    Object.entries(macos27Durations).map(([name, value]) => [
      '--transition-duration-' + name,
      value,
    ])
  ),
  ...Object.fromEntries(
    Object.entries(macos27Easings).map(([name, value]) => [
      '--ease-' + name,
      value,
    ])
  ),
  ...Object.fromEntries(
    Object.entries(macos27FontSizes).map(([name, [size, options]]) => [
      '--text-' + name,
      size,
    ])
  ),
  ...Object.fromEntries(
    Object.entries(macos27FontSizes).flatMap(([name, [, options]]) => [
      ['--text-' + name + '--line-height', options.lineHeight],
      ['--text-' + name + '--font-weight', options.fontWeight],
    ])
  ),
};

/** The v4 theme as CSS you can paste into a stylesheet. */
export const macos27V4ThemeCSS = [
  '@import "tailwindcss";',
  '@import "./macos27.css";',
  '',
  '@custom-variant dark (&:where([data-theme="dark"], [data-theme="dark"] *));',
  '',
  '@theme {',
  ...Object.entries(macos27V4Theme).map(([key, value]) => '  ' + key + ': ' + value + ';'),
  '}',
  '',
].join('\n');

/* ------------------------------------------------------------ v3 preset */

/**
 * The attribute, not the media query — and that is a measurement, not a taste.
 * The documented array form
 *   ['variant', ['&:not(.light *)', '@media (prefers-color-scheme: dark)']]
 * generates NOTHING on Tailwind 3.4.19: two warnings ("your selector must
 * contain `&`") and zero rules, because of the bare `@media` entry. So does
 * every other spelling that puts a media query in that array. The single
 * selector below generates the utilities and prints no warning, and it is the
 * same selector the v4 `@custom-variant` line above emits, so the two paths
 * agree. macos27.css still resolves the attribute AND the OS media query for
 * every `--mac-*` token, so colours switch on their own; a `dark:` utility is
 * only for the rare layout that must differ.
 */
export const macos27DarkMode = [
  'variant',
  '&:where([data-theme="dark"], [data-theme="dark"] *)',
];

export const macos27Preset = {
  darkMode: macos27DarkMode,
  theme: {
    extend: {
      colors: macos27Colors,
      borderRadius: macos27Radii,
      fontFamily: macos27FontFamilies,
      fontWeight: macos27FontWeights,
      fontSize: macos27FontSizes,
      spacing: macos27Spacing,
      boxShadow: macos27Shadows,
      blur: macos27Blurs,
      backdropBlur: macos27Blurs,
      transitionDuration: { ...macos27Durations },
      transitionTimingFunction: {
        ...macos27Easings,
      },
    },
  },
};

export default macos27Preset;
