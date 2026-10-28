# Native mapping: SwiftUI and AppKit

The packages in this repository are HTML and CSS, and every value in them came from an Apple design kit. This document is the bridge in both directions: it maps each `--mac-*` token to the SwiftUI modifier and the AppKit class that expresses the same design decision, and it says plainly which parts of macOS a web page cannot reach. Read it when implementing the same window natively, when explaining a web approximation to a reviewer, or when deciding whether a detail is worth faking at all.

## Table of contents

- [1. How to read this document](#1-how-to-read-this-document)
- [2. Colour](#2-colour)
- [3. Typography](#3-typography)
- [4. Controls and metrics](#4-controls-and-metrics)
- [5. Materials and vibrancy](#5-materials-and-vibrancy)
- [6. Window, sidebar and toolbar](#6-window-sidebar-and-toolbar)
- [7. Motion](#7-motion)
- [8. Which toolkit](#8-which-toolkit)
- [9. What the web cannot reproduce](#9-what-the-web-cannot-reproduce)
- [10. Paste-ready SwiftUI sample](#10-paste-ready-swiftui-sample)
- [Related](#related)

## 1. How to read this document

`assets/macos27.tokens.json` is the source of truth for every number below. Where this document cites px it is quoting a token, and where a
native framework has no exact counterpart it says so instead of inventing one. Two rules apply throughout:

- **Prefer the semantic API.** SwiftUI and AppKit already ship the macOS 27 text styles, the control sizes (five in SwiftUI, four in AppKit — see §4.1), the five material weights and the two-layer focus ring. `.controlSize(.regular)` is not an approximation of `--mac-control-height-regular` — it is that value, and it keeps working when the platform changes.
- **Hardcode only what the platform cannot express.** The tokens exist because CSS has no semantic colour or control size; native code that copies them loses the reason they exist.

## 2. Colour

| Token | SwiftUI | AppKit |
|---|---|---|
| `--mac-label-primary` | `Color.primary` | `NSColor.labelColor` |
| `--mac-label-secondary` | `Color.secondary` | `.secondaryLabelColor` |
| `--mac-label-tertiary` … `-seximal` | `.tertiary`, `.quaternary`, `.quinary` | down to `.quaternaryLabelColor`; deeper rungs are rarely a distinct constant — derive them from the surface |
| `--mac-label-on-accent` | `Color.white` over the accent fill | `NSColor.alternateSelectedControlTextColor` |
| `--mac-fill-primary` … `-quinary` | `Color.primary.opacity(...)` on a `ShapeStyle` | `NSColor.controlBackgroundColor` with alpha |
| `--mac-window-bg` | `Color(nsColor: .windowBackgroundColor)` | `.windowBackgroundColor` |
| `--mac-panel-bg` | `Color(nsColor: .controlBackgroundColor)` | `.controlBackgroundColor` |
| `--mac-separator` | `Color(nsColor: .separatorColor)` | `.separatorColor` |
| `--mac-accent` | `Color.accentColor` / `Color(nsColor: .controlAccentColor)` | `NSColor.controlAccentColor` |
| `--mac-destructive` | `Color.red`, `role: .destructive` | `.systemRed`, `hasDestructiveAction = true` |
| `--mac-red` … `--mac-brown` | `Color.red`, `.orange`, `.yellow`, `.green`, `.mint`, `.teal`, `.cyan`, `.blue`, `.indigo`, `.purple`, `.pink`, `.brown` | `.systemRed` … `.systemBrown` |
| `--mac-<family>-vibrant` | a colour drawn over a `Material` takes the material's vibrancy; there is no per-colour `.vibrant` shape style | `NSColor.systemRed` — vibrancy comes from the appearance, not from the colour: an `NSVisualEffectView` material, or `NSAppearance(named: .vibrantLight)` / `(.vibrantDark)`. `NSColor.SystemEffect` has only `.none`, `.pressed`, `.deepPressed`, `.disabled` and `.rollover`, so `.withSystemEffect(.vibrant)` does not compile |

The label ladder has six rungs (85 / 50 / 25 / 10 / 5 / 3 %). SwiftUI's hierarchical styles stop at
`.quinary`, so the seximal rung has no native name: drop the element, or use `.quaternary` and accept one step
more contrast. That is a real difference, not a rounding error.

Native code carries one name per colour and resolves it from the appearance, so the token file's light and dark values collapse into one symbol — `Text("Note").foregroundStyle(.primary)`, no hex and no `isDark` branch.

| Situation | SwiftUI | AppKit |
|---|---|---|
| follow the system | default | default |
| force one window | `.preferredColorScheme(.dark)` | `window.appearance = NSAppearance(named: .darkAqua)` |
| react to a change | `@Environment(\.colorScheme)` | `NSView.viewDidChangeEffectiveAppearance()`. There is no `NSApplicationDelegate` callback for appearance: `NSApplication.effectiveAppearance` is the app-level value, and views and windows adopt `NSAppearanceCustomization` |

Two token rules survive the crossing unchanged: dark is authored, never inverted (natively the dark value is a
separate asset, so there is nothing to invert), and `#000000` is legal only where the token is black
(`surface.window.dark["With Sidebar"]`, a dark window with a sidebar).

## 3. Typography

All eleven text styles exist natively under the same names, and the token sizes are the platform sizes (13 px
body, 10 px caption floor). Use `Font` text styles, never `.system(size:)`.

| Token | SwiftUI | AppKit |
|---|---|---|
| `--mac-text-large-title-*` | `.font(.largeTitle)` | `NSFont.preferredFont(forTextStyle: .largeTitle)` |
| `--mac-text-title1-*` | `.font(.title)` | `.title1` |
| `--mac-text-title2-*` | `.font(.title2)` | `.title2` |
| `--mac-text-title3-*` | `.font(.title3)` | `.title3` |
| `--mac-text-headline-*` | `.font(.headline)` | `.headline` |
| `--mac-text-body-*` | `.font(.body)` | `.body` |
| `--mac-text-callout-*` | `.font(.callout)` | `.callout` |
| `--mac-text-subheadline-*` | `.font(.subheadline)` | `.subheadline` |
| `--mac-text-footnote-*` | `.font(.footnote)` | `.footnote` |
| `--mac-text-caption1-*`, `-caption2-*` | `.caption`, `.caption2` | `.caption1`, `.caption2` |
| `--mac-weight-*` | `.fontWeight(.medium / .semibold / .bold / .heavy)` | `NSFont.Weight.medium` … |
| `--mac-font-mono`, `--mac-tabular` | `.font(.system(.body, design: .monospaced))`, `.monospacedDigit()` | `NSFont.monospacedSystemFont(ofSize:weight:)`, `NSFont.monospacedDigitSystemFont(ofSize:weight:)`; for full control, the `NSFontDescriptor` feature `kNumberSpacingType` |

`headline` is body at semibold weight on the same 16 px line, so in SwiftUI it is
`.font(.body).fontWeight(.semibold)` rather than a second size. Fixed-width digits matter for any number that
changes in place: a timer or a byte counter using proportional digits will jitter.

## 4. Controls and metrics

### 4.1 Size classes

| Token rung | Height | SwiftUI | AppKit |
|---|---|---|---|
| `--mac-control-height-mini` | 16 px | `.controlSize(.mini)` | `NSControl.ControlSize.mini` |
| `-small` | 20 px | `.controlSize(.small)` | `.small` |
| `-regular` | 24 px | `.controlSize(.regular)` | `.regular` |
| `-large` | 28 px | `.controlSize(.large)` | `.large` |
| `-xlarge` | 36 px | `.controlSize(.extraLarge)` | no dedicated bezel geometry: set the height and let the bezel stretch |

On macOS a size class belongs to a container, so `.controlSize(.small)` on a stack resizes the controls inside
it. Two rungs in one row is a bug — the same rule the linter enforces for CSS as `MAC011`.

### 4.2 Buttons

| Token variant | SwiftUI | AppKit |
|---|---|---|
| `bordered` (the default) | `.buttonStyle(.bordered)` | `bezelStyle = .push` |
| `tinted` | `.buttonStyle(.bordered).tint(.accentColor)` | `.push` with a tinted `contentTintColor` |
| `destructive-bordered` | `.buttonStyle(.bordered).tint(.red)` | `.push`, `hasDestructiveAction = true` |
| `prominent` | `.buttonStyle(.borderedProminent)` | `bezelStyle = .push`, `keyEquivalent = "\r"` |
| `destructive-prominent` | `.buttonStyle(.borderedProminent).tint(.red)` | `.push`, `hasDestructiveAction = true` |
| a control on a glass surface (`--mac-on-glass-*`) | `.buttonStyle(.glass)` or `.buttonStyle(.glassProminent)` | `bezelStyle = .glass` |
| a toolbar glyph | `.buttonStyle(.borderless)` | `.toolbar` bezel |
| a link-styled action | `.buttonStyle(.link)` | an `NSButton` with link-styled text |

Exactly one `.borderedProminent` button per window is the native convention, and it is what "one accent per
window" means in practice. `role: .destructive` also routes the action through the system's confirmation
behaviour, which a CSS button cannot do. The AppKit push case is `.push`: Apple's reference records
`NSButton.BezelStyle.rounded` as renamed to `.push` (`deprecatedAt: 27.0`), so the older spelling compiles with a
deprecation warning. The glass control is `bezelStyle = .glass` in AppKit, and `GlassButtonStyle` or
`GlassProminentButtonStyle` — `.buttonStyle(.glass)` or `.buttonStyle(.glassProminent)` — in SwiftUI, all
macOS 26 and later.

### 4.3 Fields, pickers and the rest

| Component | SwiftUI | AppKit |
|---|---|---|
| text field (`--mac-input-*`) | `.textFieldStyle(.roundedBorder)` | `NSTextField` with `bezelStyle = .roundedBezel`; there is no `NSTextField(bezelStyle:)` initializer |
| search field | `.searchable(text:)` | `NSSearchField` |
| `--mac-segmented-*` | `Picker` + `.pickerStyle(.segmented)` | `NSSegmentedControl` |
| switch (`--mac-switch-*`) | `Toggle` + `.toggleStyle(.switch)` | `NSButton` with `.switch` |
| checkbox, radio | `Toggle`, `Picker` + `.pickerStyle(.radioGroup)` | `NSButton` checkbox, radio |
| slider, stepper, progress, spinner | `Slider`, `Stepper`, `ProgressView(value:)`, `ProgressView()` | `NSSlider`, `NSStepper`, `NSProgressIndicator` |
| list rows | `List` + `.listStyle(.inset)` | view-based `NSTableView` |
| menus | `Menu` + `.menuStyle(.borderlessButton)` | `NSMenu` |
| `--mac-popover`, `--mac-tooltip` | `.popover(isPresented:)`, `.help("…")` | `NSPopover`, `NSView.toolTip` |
| `--mac-group-box`, settings pane | `GroupBox`, `Form` + `.formStyle(.grouped)` | `NSBox`, `NSTabViewController` with a toolbar style |

Row heights, insets and the 24 px hit target (`--mac-hit-target-min`) come from these controls. If a row
measures wrong, the cause is almost always a custom container overriding `intrinsicContentSize`, not the
control.

## 5. Materials and vibrancy

| Token | SwiftUI | AppKit `NSVisualEffectView.Material` |
|---|---|---|
| `--mac-material-ultra-thin` | `.ultraThinMaterial` | `.underWindowBackground` |
| `--mac-material-thin` | `.thinMaterial` | `.sidebar`, `.headerView` |
| `--mac-material-regular` | `.regularMaterial` | `.contentBackground`, `.popover` |
| `--mac-material-thick` | `.thickMaterial` | `.menu`, `.hudWindow` |
| `--mac-material-ultra-thick` | `.ultraThickMaterial` | `.windowBackground`, `.sheet` |
| toolbar, titlebar and sidebar vibrancy | `.background(.regularMaterial)`, the toolbar's own material, `NavigationSplitView`'s sidebar | `.titlebar` or `.sidebar` with `.behindWindow` and `.followsWindowActiveState` |
| `--mac-glass-<surface>-bg` + `-shadow` | not needed: the material draws its own fills and rim | the effect view's state machine draws them |
| the same surfaces on macOS 26 and later | `.glassEffect(_:in:)` with `Glass.regular` or `Glass.clear`, `.tint(_:)` | `NSGlassEffectView` — `style = .regular` or `.clear`, `cornerRadius`, `tintColor` |
| interactive glass (the hover and pressed states of `--mac-on-glass-*`) | `.glassEffect(.regular.interactive())` | `NSGlassEffectView.effectIsInteractive` (macOS 27.0) |
| two glass shapes that must read as one — the popover body and its arrow | `GlassEffectContainer` with `.glassEffectID(_:in:)` or `.glassEffectUnion(id:namespace:)` and `.glassEffectTransition(_:)` | `NSGlassEffectContainerView` |
| the scroll edge — `--mac-blur-scroll-edge` and `--mac-blur-scroll-edge-soft` | `.scrollEdgeEffectStyle(.hard, for: .top)` or `.soft` | `NSScrollEdgeEffectStyle` through `NSTitlebarAccessoryViewController.preferredScrollEdgeEffectStyle` — macOS 26.1 |

The five `Material` weights above are still current — `NSVisualEffectView.Material` gained no glass case — so
they are the pre-26 spelling of a surface, not a retired one. On macOS 26 and later the same idea is a `Glass`
(`.regular` or `.clear`) applied with `.glassEffect(_:in:)`, with `NSGlassEffectView` (`style`, `cornerRadius`,
`tintColor`) as the AppKit counterpart; `.interactive()` and `effectIsInteractive` are the pointer response, and
`GlassEffectContainer` is what keeps two adjacent shapes from double-stacking their backdrop.

`NSVisualEffectView` has three axes and the tokens describe only one. Choose the material (above), the blending
mode (`.behindWindow` to sample the desktop and the windows behind, `.withinWindow` to sample the view's own
window) and the state (`.followsWindowActiveState` so the surface dims when the window is not key — this is what
`--mac-sidebar-bg-inactive` imitates). Get those three right and no fill needs hand-placing; get them wrong and
no amount of layering will look native.

Do not put a material where a solid surface belongs. Glass covers the sidebar, the toolbar, menus, popovers,
notifications and the HUD — not content cards.

## 6. Window, sidebar and toolbar

| Web class | SwiftUI | AppKit |
|---|---|---|
| `.mac-window` | `WindowGroup { … }` | `NSWindow` |
| `.mac-titlebar` | `.windowStyle(.hiddenTitleBar)` + `.toolbar` | `NSWindow.titlebarAppearsTransparent = true`, style mask `.fullSizeContentView` |
| unified toolbar | `.windowToolbarStyle(.unified)` | `NSWindow.toolbarStyle = .unified` |
| `.mac-toolbar` | `.toolbar { ToolbarItem … }` | `NSToolbar` |
| `.mac-sidebar` | `NavigationSplitView { … } detail: { … }` | `NSSplitViewController` with a sidebar item |
| window background | `.containerBackground(.regularMaterial, for: .window)` | an effect view behind the content view |
| titlebar separator, window drag | default | `NSWindow.titlebarSeparatorStyle`, `isMovableByWindowBackground` |

`NavigationSplitView` supplies the sidebar material, the collapse behaviour, the column resizing and the
sidebar toggle command. Reproducing those in CSS is the work `--mac-sidebar-bg`, `--mac-sidebar-bg-inactive`
and `--mac-blur-sidebar` are doing, and it is why the linter asks whether the sidebar is its own surface. The
window itself is declared in the sample in §10.

## 7. Motion

| Token | SwiftUI | Notes |
|---|---|---|
| `--mac-duration-instant` 80 ms | `.animation(.easeOut(duration: 0.08))` | presses and hover tints |
| `--mac-duration-fast` 130 ms | `.animation(.easeOut(duration: 0.13))` | control state changes |
| `--mac-duration-base` 200 ms | `.animation(.easeOut(duration: 0.2))` | the default |
| `--mac-duration-slow` 300 ms | `.animation(.smooth(duration: 0.3))` | sidebar collapse, sheets |
| `--mac-duration-panel` 350 ms | `.animation(.smooth(duration: 0.35))` | panel and window transitions |
| `--mac-ease-standard` | `.snappy` | the token curve is a web equivalent |
| `--mac-ease-out` | `.easeOut` | |
| `--mac-ease-spring` | `.spring(response: 0.3, dampingFraction: 0.7)` | the token's overshoot has no exact curve |

The token file marks these as derived: the Sketch kit encodes no timings, and the durations are the conventional web equivalents. The native framework already animates control state, window resizing and sidebar collapse, so re-animating a standard control is a defect rather than a refinement. The reduced-motion fallback is `--mac-duration-instant`, natively `@Environment(\.accessibilityReduceMotion)`.

## 8. Which toolkit

| Toolkit | Use it for | What you give up |
|---|---|---|
| SwiftUI on macOS 27 | new windows, sidebars, toolbars, forms and lists; anything that should inherit platform behaviour | a few AppKit-only details: fine-grained visual-effect configuration, unusual bezels, window-level tricks |
| AppKit | existing AppKit codebases, custom controls, windows that must control their appearance and behaviour precisely, `NSVisualEffectView` tuning | SwiftUI's declarative state handling and automatic adaptation |
| Mac Catalyst | porting an existing iPad app to the Mac | Mac idioms: menu bar, multi-window behaviour, small control sizes, toolbars, pointer interactions |
| Catalyst with "Optimize for Mac" | a quick desktop build of an iPad app | control sizes and spacing stay iOS-sized; the result reads as an iPad app in a Mac window |

SwiftUI and AppKit mix in one process: use `NSViewRepresentable` to place an `NSVisualEffectView` where
`Material` is not configurable enough, and `NSHostingView` to drop SwiftUI into an AppKit hierarchy.

## 9. What the web cannot reproduce

An agent that knows these limits designs around them instead of faking them badly. Each item says what the web
can do instead.

1. **Window-server vibrancy.** A real material samples the desktop, the wallpaper and the windows behind, and
   `NSVisualEffectView.blendingMode = .behindWindow` has no CSS equivalent: `backdrop-filter` samples only the
   pixels inside the page. A web page therefore cannot make its window translucent, only an element
   translucent over the page, and the substitute — a translucent fill over a backdrop image — is a picture of
   the desktop, not the desktop. A design that depends on seeing the wallpaper through the window cannot ship
   on the web.
2. **Traffic lights.** A page cannot draw, position, theme or react to the close, minimise and zoom buttons.
   Fake SVG circles are inert: they do not close the tab, follow the window state, or reorder for
   right-to-left systems. Do not draw them.
3. **The titlebar and toolbar as window chrome.** The browser supplies its own chrome, and a page cannot merge
   with it, hide it, or drag the window from a region. A fake titlebar inside the page is a picture of a window
   inside a window. Draw a toolbar-height band and stop there.
4. **Window state.** `--mac-sidebar-bg-inactive` and the inactive window shadow exist because the window server
   tells the app that its window lost key status. A page cannot know that: `document.hasFocus()` is about the
   document, and a blurred tab is not an inactive window. There is no reliable signal, so pick the active
   appearance and do not ship a broken inactive one.
5. **System accent colour.** Safari honours `accent-color` for native form controls, but CSS cannot read the
   accent's RGB to derive the tinted and vibrant variants. Use the token accent (`#0088FF` / `#0091FF`) and
   accept that a user with a pink system accent will not see it reflected in the page.
6. **The real focus ring.** The ring is `rgba(0,136,255,0.25)` at 3.5 px outside plus `rgba(0,136,255,0.15)`
   at 1 px inside, drawn outside the control's bounds. In CSS an ancestor with `overflow: hidden` clips it,
   `:focus-visible` heuristics differ from the AppKit rule, and the browser's own ring must be removed
   deliberately. Test the ring inside a scroll container.
7. **Reduce transparency, increase contrast.** `prefers-reduced-transparency` and `prefers-contrast: more` are
   the only hooks and support is partial. The fallback is `--mac-window-bg` in place of a material.
8. **The menu bar, the Dock and the app switcher.** A page has no menu bar, no Dock tile, no services menu, no
   Touch Bar strip and no window menu. `Menu` inside the page is the only menu a web app has.
9. **Native scrollers and gestures.** Overlay scrollers appear on scroll and fade; a web scrollbar stays
    visible unless styled, and the styling is inconsistent across browsers. Momentum, rubber-banding and
    two-finger swipe navigation belong to the browser, not the page.
10. **The window shadow and corner radius.** `--mac-shadow-window-active` is a 100 px blur at 40 % plus a 1 px
    rim, drawn by the compositor around a 16 px continuous corner. The browser window has the operating
    system's own corners and shadow; a second shadow inside the page only produces a visible seam.
11. **SF Symbols as glyphs.** The symbol font is licensed for Apple platforms, so a page cannot render a symbol
    by name. Export the path or use an icon set drawn to the same 16 px optical size, tinted with
    `currentColor` and `--mac-glyph-*`.

What the web does reproduce well, and should be used without hedging: the five control sizes, the eleven text
styles, the radius per family, the label ladder, the layered fills and shadows of a glass surface, the focus
ring recipe, the two appearance sets, the grouped form, the sidebar as a distinct surface, and the light and
dark token pairs. The visual language transfers; the compositor integration does not.

## 10. Paste-ready SwiftUI sample

A window with a sidebar, a unified toolbar, one prominent action, a switch, and a grouped settings pane. Every
line maps to a token named above.

```swift
import SwiftUI
@main
struct NotesApp: App {
    var body: some Scene {
        WindowGroup {
            ContentView()
                .frame(minWidth: 1024, minHeight: 640)             // 07-verification L1
        }
        .windowStyle(.hiddenTitleBar)                              // .mac-titlebar
        .windowToolbarStyle(.unified(showsTitle: true))            // one unified band
        .commands { SidebarCommands() }                            // Cmd-Ctrl-S
        Settings { SettingsPane() }
    }
}

struct ContentView: View {
    @State private var notes = ["Release notes", "Design review", "Open questions"]
    @State private var selection: String?
    @State private var query = ""

    var body: some View {
        NavigationSplitView {                                      // .mac-sidebar
            List(notes, id: \.self, selection: $selection) { note in
                Text(note).font(.body)                             // --mac-text-body-* 13/16
            }
            .listStyle(.sidebar)                                   // sidebar material, supplied
            .searchable(text: $query, placement: .sidebar)          // .mac-search
            .navigationSplitViewColumnWidth(min: 200, ideal: 240)
        } detail: {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {          // --mac-space-12
                    Text(selection ?? "No note selected")
                        .font(.title2)                             // --mac-text-title2-* 17/22
                    Text("Body text is 13 px on a 16 px line.")
                        .font(.body)
                        .foregroundStyle(.secondary)               // --mac-label-secondary
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(16)                                        // --mac-space-16
            }
            .containerBackground(.regularMaterial, for: .window)    // --mac-material-regular
        }
        .controlSize(.regular)                                     // 24 px controls
        .toolbar {                                                 // .mac-toolbar
            ToolbarItem(placement: .primaryAction) {
                Button("New Note") { notes.append("Untitled") }
                    .buttonStyle(.borderedProminent)               // the window's one accent
            }
        }
    }
}

struct SettingsPane: View {
    @State private var wrapLines = true
    @State private var density = "Comfortable"
    @State private var accent = Color.accentColor                  // NSColor.controlAccentColor

    var body: some View {
        Form {                                                     // .formStyle(.grouped)
            Section("Editor") {
                Toggle("Wrap long lines", isOn: $wrapLines)
                    .toggleStyle(.switch)                          // --mac-switch-*
                Picker("Density", selection: $density) {           // --mac-segmented-*
                    Text("Compact").tag("Compact")
                    Text("Comfortable").tag("Comfortable")
                }
                .pickerStyle(.segmented)
            }
            ColorPicker("Accent colour", selection: $accent)        // --mac-color-well
        }
        .formStyle(.grouped)                                       // --mac-group-box
        .controlSize(.regular)
        .frame(width: 460)
        .padding(16)
    }
}
```

`NavigationSplitView` and `.toolbar` supply the sidebar material, the toolbar vibrancy and the collapse
animation, which is why no material appears on the sidebar itself; the only explicit material is the detail
pane's window background, and the single `.borderedProminent` button is the window's one accent. To verify at
the sizes the web checklist uses, set the frame to 1024 × 640 and resize the sidebar across
`--mac-control-height-regular` rows: the toolbar should keep its items and nothing should clip.

## Related

- [`../assets/macos27.tokens.json`](../assets/macos27.tokens.json) — the values quoted in every table above.
- [`../tools/NAMING.md`](../tools/NAMING.md) — the complete `--mac-*` registry these names come from.
- [`./07-verification.md`](./07-verification.md) — the checklist and MAC code catalogue for the web side.
- [`./04-metrics.md`](./04-metrics.md) — the control sizes, radii and spacing in CSS terms.
- [`./05-components.md`](./05-components.md) — the component anatomy the button and field variants come from.
- [`../assets/macos27.css`](../assets/macos27.css) — the reference web implementation of the same values.
- [`../SKILL.md`](../SKILL.md) — where this document sits in the build order.
