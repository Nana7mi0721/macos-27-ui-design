# Patterns

Ten whole-window recipes assembled from the components in [`./05-components.md`](./05-components.md), followed by an anti-pattern gallery of the specific mistakes this visual language punishes. Read it when you know which components to use and need to know how they sit together: window proportions, where the toolbar band ends and the content begins, which surface owns a translucent fill, and how a screen behaves when the window loses focus. Every dimension here is either measured in the kit or inherited from [`./04-metrics.md`](./04-metrics.md); nothing is redefined. Where a recipe needs a value that belongs to another document, this file states the value and names the owner. Every example carries a local `<style>` block so that it renders standalone; that block is redundant once you link [`../assets/macos27.css`](../assets/macos27.css), which is authoritative for every value it ships — the same rule, and the `hidden` caveat, are in [`./05-components.md`](./05-components.md) §1. Class names that appear below and ship nowhere in the sheet are the composition's own: `.mac-window__panes`, `.mac-window--settings`, `.mac-window--onboarding`, `.mac-row`, `.mac-inspector`, `.mac-inspector__section`, `.mac-inspector__title`, `.mac-sheet`, `.mac-sheet-host`, `.mac-sheet__title`, `.mac-sheet__buttons`, `.mac-empty`, `.mac-empty__body`, `.mac-empty__icon`, `.mac-empty__title` and the `.mac-onboarding__*` family. Each one is defined in the `<style>` block of the recipe that uses it, and none of them is a shipped class you can reach for.

## Contents
- [1. Document window with sidebar, toolbar and content](#1-document-window-with-sidebar-toolbar-and-content) · [2. Settings window](#2-settings-window)
- [3. Inspector panel](#3-inspector-panel) · [4. Modal sheet](#4-modal-sheet) · [5. Alert dialog](#5-alert-dialog)
- [6. Menu-bar app popover](#6-menu-bar-app-popover) · [7. Empty state](#7-empty-state) · [8. Onboarding window](#8-onboarding-window)
- [9. Search-driven list with filters](#9-search-driven-list-with-filters) · [10. Contextual menu over content](#10-contextual-menu-over-content)
- [11. Anti-pattern gallery](#11-anti-pattern-gallery)

## 1. Document window with sidebar, toolbar and content
Use this for the main window of an app that has more than one collection to browse: a file browser, a mail client, a notes app, a code editor. It is the reference layout, and the other nine recipes are variations on it. The window is one surface with two panes; the toolbar band spans the full width above both.

The proportions: a 720px window with a 256px sidebar leaves 464px of content. The sidebar is the measured 256px example width; the content pane takes the remainder and is the only part that scrolls.

```html
<div class="mac-window">
  <header class="mac-titlebar">
    <div class="mac-window__traffic" aria-hidden="true"><span class="mac-window__light mac-window__light--close"></span><span class="mac-window__light mac-window__light--minimize"></span><span class="mac-window__light mac-window__light--expand"></span></div>
    <div class="mac-titlebar__leading"><span class="mac-titlebar__title">Library</span></div>
    <div class="mac-titlebar__trailing"><button class="mac-toolbar__item" aria-label="Sidebar">…</button><span class="mac-toolbar__separator" role="separator"></span><button class="mac-toolbar__item" aria-label="New">…</button></div>
  </header>
  <div class="mac-window__panes"><nav class="mac-sidebar">…</nav><main class="mac-content">…</main></div>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-window { width: 720px; border-radius: var(--mac-radius-window); background: var(--mac-window-bg); backdrop-filter: blur(var(--mac-blur-window)); box-shadow: var(--mac-shadow-window-active); overflow: hidden; }
  .mac-titlebar { position: relative; display: flex; align-items: center; gap: 8px; height: 52px; padding: 0 8px; background: var(--mac-glass-regular-small-bg); backdrop-filter: blur(var(--mac-blur-toolbar)); box-shadow: var(--mac-glass-regular-small-shadow); }  /* position: relative keeps the absolutely positioned lights inside this band; the 6px toolbar blur, registered as --mac-blur-toolbar */
  .mac-window__traffic { position: absolute; top: 50%; left: 8px; display: flex; gap: 9px; transform: translateY(-50%); }  /* out of flow, exactly as the sheet's `.mac-window__traffic` rule draws it; 14px lights at 0, 23, 46: 3 x 14 + 2 x 9 = 60 wide, so the cluster runs 8..68 from the band's left edge */
  .mac-titlebar__leading { position: absolute; left: 0; right: 0; text-align: center; pointer-events: none; }  /* the title centres on the band, not after the lights, and can never eat a click on the controls */
  .mac-titlebar__title { font-size: var(--mac-text-body-size); font-weight: var(--mac-weight-bold); color: var(--mac-label-primary); }
  .mac-titlebar__trailing { display: flex; align-items: center; gap: 1px; margin-left: auto; }  /* the only in-flow child, so it trails the band */
  .mac-window__panes { display: flex; height: 480px; }
  .mac-window--inactive .mac-titlebar { background: var(--mac-glass-regular-small-inactive-bg); box-shadow: var(--mac-glass-regular-small-inactive-shadow); }
</style>
```

| Part | Measured value | Owner |
|---|---|---|
| Window radius | 16px, continuous corner smoothing 0.6 | `--mac-radius-window` |
| Window shadow, active / inactive | `0 36px 100px rgba(0,0,0,0.4)` + `0 0 1px rgba(0,0,0,0.8)` / `0 16px 32px rgba(0,0,0,0.2)` + the same 1px line | `shadow.windowActive` / `shadow.windowInactive` |
| Titlebar height | 52px = the 36px xlarge control plus two 8px insets; derived, not measured | the sheet's `--- Titlebar and toolbar ---` note |
| Sidebar width | 256px; rows 40px tall at large (the sheet ships the 32px Medium row), icon column `14…38` at large / `14…34` at medium, label at `x=42` / `x=38`, 4px icon-to-label gap | `05-components.md` §8.3 |
| Toolbar item | 36px tall, pill radius, 37px pitch; separator 3x16 | `05-components.md` §8.2 |
| Sidebar fill | `rgba(250,250,250,0.8)` light active, `#F4F4F4` inactive; `rgba(12,12,12,0.85)` / `rgba(46,46,46,0.85)` dark | `color.background.sidebar` |
| Backdrop blur | 100px window, 80px dark; 100px sidebar | `--mac-blur-window`, `--mac-blur-sidebar` |
| Window width | none in the sheet: `.mac-window` ships no width, so the page owns the box | page furniture |
**Which 52px band.** The kit measures control heights inside toolbars but records no toolbar band height ([`./04-metrics.md`](./04-metrics.md)), so 52px is a derived band, not a measured one: the sheet's `--- Titlebar and toolbar ---` note derives it as the 36px xlarge control plus two 8px insets, and both `.mac-titlebar` and `.mac-toolbar` are 52px tall. They are two jobs, not two steps. `.mac-titlebar` is the identity row — traffic lights, title, subtitle — with the traffic out of flow and the title centred on the band. `.mac-toolbar` is a row of controls, 36px items in the xlarge band and 24px items in a medium band, and it is the class that carries the `border-bottom` and the 6px blur which mark where the chrome ends and the content begins. A window uses one of them as its top chrome: this recipe puts the trailing controls in the `.mac-titlebar` band and gives that band the toolbar's glass stack, because a sidebar window's title row and its controls are one row. A document window with a subtitle and a full command row stacks `.mac-titlebar` above `.mac-toolbar` and pays 104px of chrome for it.
**What is behind the glass.** A translucent surface has nothing to be translucent about unless the page paints something opaque behind it, and `backdrop-filter` blurs what is *behind* the element — a window over an opaque page paints a flat rectangle. `assets/recipes/vanilla.md:38-48` puts a wallpaper gradient on `body`, marks it as deliberately not a token and carries a `check_style` pragma for it; do the same on any page that shows a macOS window. Do not blur the app's own chrome to fake the depth: the window is the glass, and the page is what sits behind it.
**Which widths the page owns.** Where a control has a canonical size the sheet fixes it — `256px` on `.mac-sidebar` and `240px` on its rows, `260px` on `.mac-alert`, `344px` on `.mac-notification`, `min-width: 160px` on `.mac-menu`, `min-width: 230px` on `.mac-popover`, `120px` across the pop-up, pulldown and combo family, `64px` on `.mac-stepper__field`, `48px` on `.mac-color-well`, `44px` on `.mac-tabbar__tab`, `36px` on `.mac-toolbar__item`, `min-width: 94px` on `.mac-button--toggle`, `min-width: 30px` on `.mac-segmented__item`, and `width: 100%` on `.mac-slider`, `.mac-progress`, `.mac-combo__field` and `.mac-alert__button`. What the page owns is the window box and every content-driven width. `.mac-window`, `.mac-input` and `.mac-search-wrap` ship none, and `.mac-search` ships no width either — it ships `max-width: 100%`, because an `<input>` carries an intrinsic width of its own (measured 210px) which overflowed a 159px toolbar slot by 51px with nothing to stop it. The `max-width` keeps the intrinsic width where there is room and yields in a narrow slot. The window's own box and every content-driven width are page furniture: `assets/recipes/vanilla.md:49-52` scopes its example to `880x560` under the comment that nothing there is part of the design system. Pick the window size the composition needs, then let the panes divide it; a `.mac-window` left at its content width grows and shrinks as the content does.
**Components present.** window chrome (§9.4)
**State model.** Active and inactive are a real state pair, not a brightness filter: the window swaps `--mac-shadow-window-active` for `--mac-shadow-window-inactive`, the toolbar band swaps the `Regular - Small` stack for `Regular - Small - Inactive`, the sidebar swaps `--mac-sidebar-bg` for `--mac-sidebar-bg-inactive`, and the traffic lights go from their three colours to `rgba(0,0,0,0.15)` with an inner `rgba(0,0,0,0.06)` shadow. A selected sidebar row keeps its fill when the window is inactive — what is selected is still selected.

## 2. Settings window
Use this for a preferences window opened from the app menu, with few enough panes that a toolbar-style tab bar works. A settings window is not a document window: its title is the app name, and its content is a stack of form rows grouped by section rather than a scrolling list. System Settings has been a sidebar window since macOS 13, so a sidebar is not wrong here — the kit's preferences canvas draws none, and this recipe follows the kit's canvas. Add one when the panes are numerous enough to need it, and this recipe becomes recipe 1 with a form where the list was.

```html
<div class="mac-window mac-window--settings">
  <header class="mac-titlebar">
    <div class="mac-window__traffic" aria-hidden="true">…</div>
    <div class="mac-tabbar" role="tablist" aria-label="Settings">
      <button class="mac-tabbar__tab mac-tabbar__tab--selected" role="tab" aria-selected="true">General</button>
      <button class="mac-tabbar__tab" role="tab" aria-selected="false">Advanced</button>
    </div>
  </header>
  <main class="mac-content">
    <fieldset class="mac-group-box"><legend>General</legend>
      <label class="mac-row"><span>Open at login</span><span class="mac-switch">…</span></label>
      <label class="mac-row"><span>Check for updates</span><span class="mac-switch">…</span></label>
    </fieldset>
  </main>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-window--settings { width: 560px; }
  .mac-window--settings .mac-titlebar { height: 56px; padding: 0 8px; justify-content: center; }  /* the tab bar centres on the band; the 60px light cluster is out of flow, so centred content clears it */
  .mac-tabbar { display: flex; height: 30px; padding-top: 2px; }
  .mac-tabbar__tab { width: 44px; height: 28px; border-radius: 9px; }  /* 44px pitch: 5 tabs span 220px */
  .mac-row { display: flex; align-items: center; justify-content: space-between; min-height: var(--mac-control-height-regular); gap: 12px; }
</style>
```

| Part | Measured value |
|---|---|
| Utility-panel toolbar | 280x56; title at `99.15,-0.5`, tab bar at `30,23` |
| Tab bar | 220x30, five 44x28 tabs at a 44px pitch, 2px top inset |
| Selected tab | radius 9, the four-fill `Regular - Small` stack + thirteen shadows + a 4/6 blur; unselected has no fill |
| Form row | control height 24px regular; label at `--mac-label-primary`, secondary text `--mac-label-secondary` |
| Group box | radius 12, one fill layer `rgba(0,0,0,0.03)` light / `rgba(255,255,255,0.03)` dark, no border |
**Components present.** tab bar (§9.6), group box (§9.5), switch (§6.2), checkbox and radio (§6.1), pop-up (§5.2), text field (§5.4), buttons (§5.1).
**State model.** The tab bar is a single-selection control: exactly one tab carries `aria-selected="true"` and the band fill, and focus is drawn with the shared focus ring rather than the selection fill, so a focused-but-unselected tab is distinguishable from the selected one. Panes swap in place; the window does not resize between them, which is why the content area is the taller of the two panes.

## 3. Inspector panel
Use this when the user needs to see and edit attributes of the current selection while the content stays visible. An inspector is a separate surface that floats over or beside the window, not a third pane of it: the markup carries `.mac-popover`, so the surface is that class's shipped default — 20px radius, the `Regular - Medium` glass stack, one wide `0 18px 46px rgba(0,0,0,0.25)` first shadow layer — and `.mac-inspector` adds only the working width and the vertical rhythm.

```html
<aside class="mac-popover mac-inspector" aria-label="Inspector">
  <h2 class="mac-inspector__title">Position</h2>
  <label class="mac-row"><span>X</span><input class="mac-input" type="text" value="128"></label>
  <label class="mac-row"><span>Y</span><input class="mac-input" type="text" value="64"></label>
  <section class="mac-inspector__section">
    <h3 class="mac-inspector__title">Opacity</h3>
    <input class="mac-slider__input" type="range" value="100" aria-label="Opacity">
  </section>
</aside>
<!-- The same page's stylesheet. -->
<style>
  .mac-inspector { width: 240px; }  /* the surface, its 16px padding and its 20px radius are .mac-popover's */
  .mac-inspector__title { margin: 0 0 var(--mac-space-8); font-size: var(--mac-text-body-size); font-weight: var(--mac-weight-semibold); color: var(--mac-label-secondary); }
  .mac-inspector__section { margin-top: var(--mac-space-12); }
  .mac-row { display: flex; align-items: center; justify-content: space-between; min-height: var(--mac-control-height-regular); gap: 12px; }
</style>
```

| Part | Measured value |
|---|---|
| Surface | `.mac-popover` supplies all of it, and this recipe does not re-declare any of it: radius 20px (`metric.radius.popover`), the `glass."Regular - Medium"` fill — `rgba(255,255,255,0.7)` + `rgba(191,191,191,0.1)` light, `rgba(26,26,26,0.5)` + `rgba(26,26,26,0.9)` + `#1A1A1A` dark — `--mac-glass-regular-medium-shadow` (nine layers, first blur 46 light / 48 dark), a 30px backdrop blur, and 16px padding |
| Width | 240px working width: `.mac-popover`'s 16px padding each side around a 208px control column |
| Row rhythm | 24px control-height rows, `var(--mac-space-12)` between groups |
| Section heading | 13px semibold, `--mac-label-secondary` |
**Components present.** popover surface (§9.1), text field (§5.4), slider (§7.1), stepper (§7.2), segmented control (§6.3), colour well (§9.5).
**State model.** An inspector follows the window's active state through its shadow, not its fill: it keeps the glass fill but drops to `--mac-shadow-panel`'s quieter weight when the window is inactive. Fields inside it keep their own focus ring, and an inspector with a focused field is still not the key window's selection.

## 4. Modal sheet
Use this for a decision or a short task that must be resolved before the user can continue, and that belongs to a specific window. A sheet is attached to the window's top edge and the window behind it is dimmed with `rgba(171,171,171,0.6)` light / `rgba(23,23,23,0.62)` dark.

```html
<div class="mac-sheet-host">
  <div class="mac-sheet-scrim" aria-hidden="true"></div>
  <section class="mac-sheet" role="dialog" aria-modal="true" aria-labelledby="sheet-title">
    <h2 class="mac-sheet__title" id="sheet-title">New Folder</h2>
    <input class="mac-input" type="text" value="Untitled Folder">
    <div class="mac-sheet__buttons"><button class="mac-button">Cancel</button><button class="mac-button mac-button--prominent">Create</button></div>
  </section>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-sheet-host { position: relative; }
  /* check_style: allow-next-line MAC001 — #ABABAB@0.6 is Alerts/Light/Window Modal Overlay, a measured kit literal with no token leaf */
  .mac-sheet-scrim { position: absolute; inset: 0; background: rgba(171, 171, 171, 0.6); }  /* token: the Alerts modal overlay; dark rgba(23, 23, 23, 0.62) */
  .mac-sheet { position: absolute; top: 0; left: 50%; transform: translateX(-50%); width: 420px; padding: 20px; border-radius: 0 0 var(--mac-radius-popover) var(--mac-radius-popover); background: var(--mac-glass-regular-large-bg); backdrop-filter: blur(46px); box-shadow: var(--mac-glass-regular-large-shadow); }
  .mac-sheet__title { margin: 0 0 12px; font-size: var(--mac-text-body-size); font-weight: var(--mac-weight-bold); color: var(--mac-label-primary); }
  .mac-sheet__buttons { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }
</style>
```
**Components present.** window chrome (§9.4), text field (§5.4), buttons (§5.1), alert surface values (§9.2).
**State model.** A sheet is modal to its window and not to the application: other windows stay usable, and the sheet animates from the top edge with `--mac-duration-panel` (350ms, derived) on `--mac-ease-standard`. Escape cancels; Return presses the prominent button, which is the only button in the sheet that carries the accent fill.

## 5. Alert dialog
Use this when the user must confirm something destructive or acknowledge information, and there is nothing to type. An alert is small, centred, and deliberately unglamorous: 260px wide, radius 26, and every button in it is 28px tall with a pill radius — the alert button is its own size class, not the 24px regular button.

```html
<div class="mac-sheet-scrim">
  <div class="mac-alert" role="alertdialog" aria-labelledby="a1" aria-describedby="a2">
    <svg class="mac-alert__icon" viewBox="0 0 16 16" aria-hidden="true">…</svg>
    <h2 class="mac-alert__title" id="a1">Save this message as a draft?</h2>
    <p class="mac-alert__body" id="a2">You can find it again in Drafts.</p>
    <div class="mac-alert__buttons"><button class="mac-button mac-alert__button">Cancel</button><button class="mac-button mac-button--prominent mac-alert__button">Save</button></div>
  </div>
</div>
```

| Part | Measured value |
|---|---|
| Frame, side by side / stacked | 260x170 / 260x238 |
| Background | radius 26, `glass."Regular - Large"`: `rgba(255,255,255,0.7)` + `rgba(191,191,191,0.1)` light |
| Icon | 72x72 with `0 1px 2px rgba(0,0,0,0.25)` |
| Title / body | SFPro-Bold 13px/16 `rgba(0,0,0,0.85)` at `6,0 w=216 h=16`; body 13px/16 `#363636` at `6,26` |
| Button row | at `16,126`: two 110x28 with an 8px gutter, or three 228x28 with a 6px gutter |
| Button fills | Cancel `rgba(0,0,0,0.07)` light / `rgba(255,255,255,0.08)` dark; Preferred `#0088FF` / `#0091FF` |
**Components present.** alert (§9.2), buttons (§5.1).
**State model.** Cancel is focused by default when the action is destructive, so a stray Return does not delete anything. Only the preferred button takes the accent; a destructive action takes `--mac-destructive` (`#FF383C` light / `#FF4245` dark) and never the accent, because the accent already means "the expected choice" everywhere else in the package.

## 6. Menu-bar app popover
Use this for a background app whose whole interface is a popover hanging from its menu-bar item: a timer, a clipboard history, a sync status. The popover is 230px wide, radius 20, blurred at 30px, and its arrow points at the menu-bar item it belongs to.

```html
<div class="mac-popover" role="dialog" aria-label="Timer">
  <div class="mac-popover__arrow" aria-hidden="true"></div>
  <h2 class="mac-popover__title">Timer</h2>
  <div class="mac-popover__row"><span>Focus</span><span class="mac-popover__value">25:00</span></div>
  <div class="mac-popover__buttons"><button class="mac-button">Reset</button><button class="mac-button mac-button--prominent">Start</button></div>
</div>
```

**Why the `<h2>` is safe here.** `.mac-popover__title` is a bare class — specificity `(0,1,0)` — and the sheet contains no element-qualified selector at all, so a page rule on the same class wins and the element name is free. What broke a page in the acceptance run was a page-authored title class that set no `font-size` of its own: the `<h2>` fell back to the UA heading size, which is `1.5em` of whatever the popover sets — 19.5px inside a 13px popover, enough to push the row below it out of the panel. The sheet's reset now neutralises `h1` … `h6`, so that markup resolves to the component's 13px instead; a page-authored title class must still set its own `--mac-text-*` pair, which every local block in this file does.

| Part | Measured value |
|---|---|
| Panel | 230px wide (the kit's 12 popover positions are all 230x230 canvases) |
| Radius / blur | 20px / 30px |
| Fill and shadow | `glass."Regular - Medium"` — light `rgba(255,255,255,0.7)` + `rgba(191,191,191,0.1)`; shadow `0 18px 46px rgba(0,0,0,0.25)` first |
| Arrow | a 12x12 square rotated 45 degrees, showing 12x6; inset 24px from the near edge |
| Menu-bar item | 24px tall in a 34px bar; idle glyph `#8E8E8E`, selected item blurred at 30px |
| Rows inside | control height 24px, label `--mac-label-primary`, value `--mac-label-secondary` |
**Components present.** popover (§9.1), buttons (§5.1), menu item (§8.1), tooltip (§9.1) for a long-press hint.
**State model.** The popover has no inactive state of its own — it closes when the app loses focus rather than dimming. A control's appearance set follows the **surface** it sits on, and the popover is a vibrant surface: `glass."Regular - Medium"` is `#FFFFFF@0.7` plus `#BFBFBF@0.1` over a 30px backdrop, and `.mac-popover` sits in the over-glass re-pointing block alongside `.mac-menu` and `.mac-sidebar`, so controls inside it take `appearance.onGlass` — there is no opacity threshold at which a vibrant surface becomes a content surface. The default surface is the measured glass pair (`--mac-glass-regular-medium-bg`, `--mac-glass-regular-medium-shadow`, a 30px backdrop blur, no hairline). The opaque reading is the opt-in exception, not a second spec: `.mac-popover--panel` is an opaque card, and it is a house convenience rather than a kit surface — the kit draws no opaque popover, and the class exists for the case where a form reads better on a solid card. Its own surface is opaque, and — because the re-point matches any `.mac-popover` — its controls keep the Over-glass set until the root-mirror pass lets `.mac-popover--panel` restore the content-area values; a popover on the toolbar band reads Over-glass on both counts.

## 7. Empty state
Use this when a collection is legitimately empty — not while it is loading, and not after a failed search. An empty state names the collection, says what would fill it, and offers the one action that would.

```html
<div class="mac-empty">
  <svg class="mac-empty__icon" viewBox="0 0 16 16" aria-hidden="true">…</svg>
  <h2 class="mac-empty__title">No Documents</h2>
  <p class="mac-empty__body">Documents you add appear here and sync to your other devices.</p>
  <button class="mac-button mac-button--prominent">Add Document</button>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-empty { display: grid; justify-items: center; gap: 8px; max-width: 320px; margin: 0 auto; padding: 48px 16px; text-align: center; }
  .mac-empty__icon { width: 72px; height: 72px; color: var(--mac-label-quaternary); }  /* the alert's measured 72x72 icon box */
  .mac-empty__title { margin: 0; font-size: var(--mac-text-title3-size); font-weight: var(--mac-weight-semibold); color: var(--mac-label-primary); }
  .mac-empty__body { margin: 0 0 8px; font-size: var(--mac-text-body-size); line-height: var(--mac-text-body-line); color: var(--mac-label-secondary); }
</style>
```
**Components present.** icon grid (§3 of `05-components.md`), buttons (§5.1), list row (§8.4) as the surrounding frame.
**State model.** An empty state has one action at most. A loading state is a progress indicator in place of the list, not an empty state with a spinner in it, and a no-results state keeps the search field visible and swaps the copy — the difference tells the user whether to wait or to retype.

## 8. Onboarding window
Use this for the first run of an app: a short sequence of one-idea panes ending in a single action. It is a window, not a sheet, because there is no window behind it to attach to.

```html
<div class="mac-window mac-window--onboarding">
  <div class="mac-onboarding__art" aria-hidden="true">…</div>
  <div class="mac-onboarding__body">
    <h1 class="mac-onboarding__title">Welcome to Library</h1>
    <p class="mac-onboarding__text">Library keeps your documents together and available offline.</p>
    <div class="mac-onboarding__buttons"><button class="mac-button">Learn More</button><button class="mac-button mac-button--prominent">Get Started</button></div>
    <div class="mac-onboarding__pages" aria-hidden="true"><span class="mac-onboarding__page mac-onboarding__page--current"></span><span class="mac-onboarding__page"></span><span class="mac-onboarding__page"></span></div>
  </div>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-window--onboarding { width: 560px; }
  .mac-onboarding__art { height: 200px; background: var(--mac-fill-quinary); }  /* replace with the app's own artwork */
  .mac-onboarding__body { display: grid; justify-items: center; gap: 8px; padding: 24px; text-align: center; }
  .mac-onboarding__title { margin: 0; font-size: var(--mac-text-title1-size); font-weight: var(--mac-weight-bold); color: var(--mac-label-primary); }
  .mac-onboarding__text { margin: 0 0 8px; max-width: 400px; font-size: var(--mac-text-body-size); line-height: calc(var(--mac-text-body-line) + 2px);  /* loose leading is compositional per tools/NAMING.md §5 */ color: var(--mac-label-secondary); }
  .mac-onboarding__buttons { display: flex; gap: 8px; }
  .mac-onboarding__pages { display: flex; gap: 6px; margin-top: 12px; }
  .mac-onboarding__page { width: 6px; height: 6px; border-radius: var(--mac-radius-pill); background: var(--mac-label-quaternary); }
  .mac-onboarding__page--current { background: var(--mac-label-secondary); }
</style>
```
**Components present.** window chrome (§9.4), buttons (§5.1), progress indicator (§7.3) if a setup step is genuinely long.
**State model.** One prominent button per pane, placed last. Back is a bordered button and never an icon-only control, because the whole window is one decision at a time. A page-dot row is a position indicator, not a control: if the user can jump between panes, use a segmented control instead so the affordance matches the behaviour.

## 9. Search-driven list with filters
Use this for a collection the user narrows rather than browses: mail, files, a song library. The search field sits in the toolbar, the filters sit under it, and the results are list rows that keep their selected state while the query changes.

```html
<div class="mac-window">
  <header class="mac-titlebar">
    <div class="mac-window__traffic" aria-hidden="true">…</div>
    <div class="mac-search-wrap"><input class="mac-search" type="search" placeholder="Search" aria-label="Search"></div>
    <div class="mac-segmented" role="tablist" aria-label="View"><button class="mac-segmented__item" role="tab" aria-selected="true">All</button><button class="mac-segmented__item" role="tab" aria-selected="false">Unread</button></div>
  </header>
  <main class="mac-content"><div class="mac-list" role="listbox">…</div></main>
</div>
<!-- The same page's stylesheet. -->
<style>
  .mac-titlebar { justify-content: flex-end; }  /* the search field and the filter trail the band; the 60px light cluster is out of flow at left 8px, so in-flow content starts clear of it */
</style>
```

| Part | Measured value |
|---|---|
| Search field in a toolbar band | 159x36 at the xlarge band, 149x24 at the medium band; pill radius |
| Search insets | magnifier at `x=8`, text at `x=32`, clear button at `x=100` (4px from the right edge) |
| Filter control | segmented control, content-sized: `min-width: 30px` and `padding: 0 10px` per segment, so two segments carrying word labels measure 95.59px; the kit's 60x24 duo is the drawn instance and the shipped control draws no separator |
| Result row | 24px regular / 28px large, selected fill `--mac-accent` with `--mac-label-on-accent` |
| No-results copy | body 13px/16 `--mac-label-secondary`, centred in the list area |
**Components present.** search field (§5.4), segmented control (§6.3), list row (§8.4), progress indicator (§7.3) for an in-flight query, scrollbar (§9.5).
**State model.** Three distinct states and three distinct affordances: loading shows a spinner in the list area, empty shows the empty state with its one action, no-results keeps the query visible in the still-focused field and swaps only the copy. Selection survives a query change — the selected row ids are held by the model, so narrowing the list and widening it again does not silently drop the selection.

## 10. Contextual menu over content
Use this for actions on the thing under the pointer: right-click on a row, a canvas object, a file. The menu is 160px wide, radius 8, and its fill and seven-layer shadow come from `glass.Menus`.

```html
<div class="mac-menu" role="menu" style="left: 240px; top: 180px">
  <button class="mac-menu-item" role="menuitem"><span class="mac-menu-item__check"></span><span class="mac-menu-item__label">Open</span><span class="mac-menu-item__shortcut">…</span></button>
  <button class="mac-menu-item" role="menuitem"><span class="mac-menu-item__check"></span><span class="mac-menu-item__label">Rename</span></button>
  <div class="mac-menu__separator" role="separator"></div>
  <button class="mac-menu-item mac-menu-item--destructive" role="menuitem"><span class="mac-menu-item__check"></span><span class="mac-menu-item__label">Move to Trash</span></button>
</div>
```

| Part | Measured value |
|---|---|
| Panel | 160px wide, radius 8, blur 20px |
| Fill | `rgba(230,230,230,0.55)` light / `rgba(90,90,90,0.5)` dark |
| Shadow | seven layers: `0 4px 24px rgba(0,0,0,0.3)`, a 0.5px black line, two `8px/-4px` layers, two half-pixel lines at `#262626`, and a 1px `rgba(102,102,102,0.15)` outer line |
| Item | 24px tall (22 small, 19 mini); checkmark gutter 11x16; shortcut column 66x26 with 12x16 modifier glyphs |
| Separator / header | 11px / 24px tall |
| Destructive item | label `--mac-destructive` |
| Offset from the pointer | 4px right and 4px down, flipping at the viewport edge |
**Components present.** menu, menu item, keyboard shortcut (§8.1).
**State model.** Hover and keyboard highlight are the same single-row state, so arrowing through a menu and moving the pointer look identical. Submenus open after the highlight rests, and a disabled item keeps its position and dims its label rather than disappearing — a menu whose items move between openings is a menu the user cannot learn.

## 11. Anti-pattern gallery
Each pair below is a value that gets written and the value the kit measures, with the reason. The wrong column is not a straw man: every entry is a mistake that survives a code review because it looks plausible in isolation.

| # | Wrong | Right | Why |
|---|---|---|---|
| 1 | Link colour `#0000EE`, underlined | `--mac-accent` (`#0088FF` light / `#0091FF` dark), no underline until hover | The web-blue link is the fastest way to make a macOS window read as a web page; macOS uses the one accent for interactive text and reserves underline for state, not identity |
| 2 | Button height 44px, body text 17px | Control height 24px regular (16 mini … 36 xlarge), body 13px/16 | 44px controls and 17px body are iOS sizes; on a Mac they make a two-button row consume a third of a settings pane |
| 3 | `backdrop-filter: blur(20px)` on a `rgba(255,255,255,0.7)` fill | The full stack: `rgba(0,0,0,0.25)`, `rgba(255,255,255,0.25)`, `rgba(68,68,68,0.6)`, `rgba(248,248,248,0.2)` + thirteen shadows for the toolbar band | Translucency in this language is a layered stack; one blur over one alpha reads as fog, and the surface loses the directional light that makes it read as a physical pane |
| 4 | Dark mode as `filter: invert(1) hue-rotate(180deg)` | The token's dark branch per property | Light and dark are separately drawn: dark borders are white-alpha, dark disabled states are *dimmer* than light disabled states, and inverting a light surface produces borders no kit layer draws |
| 5 | One radius — `border-radius: 8px` on everything | Per family: control 6, button large/xlarge pill, checkbox 5.5, menu 8, group box 12, window 16, popover 20, alert 26, pill 9999 | Radius encodes a component's role and size class; a single radius flattens the hierarchy and makes a 16px checkbox and a 260px alert claim the same weight |
| 6 | `box-shadow: 0 2px 4px rgba(0,0,0,0.2)` | The surface's multi-layer stack, 2 to 8 layers with negative spreads | A single soft shadow is Material elevation: it says "floating card". The kit's shadows are directional and layered — a wide ambient layer plus one-pixel light and dark lines that read as an edge |
| 7 | Emoji as an icon, or an SF Symbols codepoint in text | An inline `<svg>` on the 16x16 grid, 1.5px stroke, `currentColor` | An emoji is a colour bitmap that ignores the label colour and differs per platform; a symbol codepoint renders as a box on the web. Neither can inherit the disabled or selected state |
| 8 | `font-size: 16px` for body copy | 13px body / 16px line height; text saturates at 13px from regular up | macOS body text is 13px; 16px body forces wider windows and shorter lines, and it breaks the relationship between a control's label and its own height |
| 9 | `background: linear-gradient(#4AA3FF, #0066CC)` on a button | `#0088FF` plus one `rgba(0,0,0,0.03)` layer in light idle; `#0078F0` on click | A gradient button is a 2010s web convention; the kit's accent button is flat colour with a single 3% overlay, and it changes by *darkening*, not by gaining a gradient |
| 10 | Dark background `#000000` | `#1E1E1E` window and panel; `#000000` only as the active window fill for a dark window *with* a sidebar | Pure black removes the separation between a window and the desktop behind it, and it kills the half-pixel light lines the kit uses as edges. `#000000` appears in the kit as one specific layered surface, not as the default dark |
| 11 | Card inside a card inside a card, each with its own radius and shadow | One surface per elevation layer, four layers total | Nested translucent cards multiply blur and shadow, and each nesting level dims the content again. Depth in this language comes from the four named layers, not from recursion |
| 12 | Everything centred, `text-align: center` on every block | Left-aligned text in panes and lists; centring only in an alert, an empty state or an onboarding pane | Centred body text destroys the left reading edge that a long list depends on; macOS centres only short, self-contained messages |
| 13 | `outline: 2px solid blue` on focus | `0 0 0 3.5px rgba(0,136,255,0.25)` outside plus `0 0 0 1px rgba(0,136,255,0.15)` inside | The focus ring in the kit is two layers with different alphas, replacing the border rather than sitting beside it; `outline` also ignores the border radius on a pill control |
| 14 | A sidebar built as a `<div>` with `background: #F2F2F2` | `rgba(250,250,250,0.8)` active / `#F4F4F4` inactive with its own blur, row height and selected fill | The sidebar is a distinct surface with an active and an inactive state and its own vibrancy; a flat grey panel loses the vibrancy and makes the selected row look like a table selection |
| 15 | Accent used for a destructive action ("Delete" in `#0088FF`) | Destructive uses `--mac-destructive`; exactly one accent per window | The accent means "the expected choice". A destructive action in the accent colour trains the user to click it, which is the opposite of what a confirmation is for |
| 16 | Window radius 8px, no corner smoothing | 16px with continuous-corner smoothing 0.6 | A circular corner on a 16px radius leaves a visible notch where the straight edge meets the curve; the continuous corner is what the whole kit is drawn with |

## Related
- [`./01-foundations.md`](./01-foundations.md) — the four elevation layers and the surface model these recipes arrange
- [`./02-color.md`](./02-color.md) — every colour named above, the accent rules and the material weights
- [`./03-typography.md`](./03-typography.md) — the text styles quoted as `--mac-text-*`
- [`./04-metrics.md`](./04-metrics.md) — the size ladder, radii, paddings and hit targets
- [`./05-components.md`](./05-components.md) — the measured anatomy behind every component in the "Components present" lines
- [`./07-verification.md`](./07-verification.md) — the self-check for a radius, a control height or a shadow stack that drifted
- [`../assets/demo.html`](../assets/demo.html) — a live page built from these recipes
- [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json) — the frozen values
