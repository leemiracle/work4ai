<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · page 4 User Interface (artcraft-launcher-ui-egui) · fetched 2026-11-16 -->

# User Interface (artcraft-launcher-ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/app.rs](crates/ui-egui/src/app.rs)
- [crates/ui-egui/src/views.rs](crates/ui-egui/src/views.rs)

</details>



The `artcraft-launcher-ui-egui` crate is the shared graphical user interface library for the Craft Launcher, built on top of the `egui` and `eframe` immediate-mode GUI frameworks. It defines the application state machine, layout views, design system widgets, modal dialogs, and internationalization infrastructure consumed by both the desktop and WebAssembly shells.

For details, see the child pages:
- [LauncherUi State Machine](#4.1)
- [Views: Grid, Table, Header & Footer](#4.2)
- [Widgets & Design System](#4.3)
- [Dialogs & Settings UI](#4.4)
- [Internationalization](#4.5)

```mermaid
graph TD
    UI["artcraft-launcher-ui-egui"] --> App["app.rs LauncherUi & Host"]
    UI --> Views["views.rs Grid & Table"]
    UI --> Widgets["widgets.rs & theme.rs"]
    UI --> Dialogs["dialogs.rs & settings.rs"]
    UI --> I18n["i18n.rs Engine"]
```
Sources: [crates/ui-egui/src/app.rs:1-63](), [crates/ui-egui/src/views.rs:1-50](), [crates/ui-egui/src/dialogs.rs:1-30]()

---

## 4.1 LauncherUi State Machine

The central coordinator of the user interface is `LauncherUi`, defined in `crates/ui-egui/src/app.rs`. It maintains application state, manages communication with backend workers through the `Backend` trait, processes incoming events, triggers background checks, and controls error popups and toasts [crates/ui-egui/src/app.rs:33-145]().

The UI lifecycle relies on the `Host` trait to abstract shell-specific capabilities that `egui` cannot handle natively, such as managing the system tray, opening native notifications, querying desktop environments, and checking system motion preferences [crates/ui-egui/src/app.rs:33-63]().

```mermaid
graph TD
    MainLoop["LauncherUi::update"] --> Poll["backend.poll_events"]
    Poll --> HandleEvent["Process Backend Events"]
    HandleEvent --> DrawHeader["header()"]
    DrawHeader --> DrawViews["toolbar() & views"]
    DrawViews --> DrawDialogs["dialogs()"]
```
Sources: [crates/ui-egui/src/app.rs:33-145]()

For comprehensive details on the state machine, event loops, and host abstractions, see [LauncherUi State Machine](#4.1).

---

## 4.2 Views: Grid, Table, Header & Footer

The primary layout engine is housed in `crates/ui-egui/src/views.rs`. It renders the top navigation header, toolbars, filtering controls, and the two core view modes: a card-based grid layout and a structured table layout [crates/ui-egui/src/views.rs:1-126]().

Views manage primary user actions such as installing, updating, retrying, and launching applications via the `Primary` action resolver [crates/ui-egui/src/views.rs:42-50](). They also coordinate context menus, release notes drawers, and screenshot inspectors.

For layout rendering rules, filter mechanics, and primary action routing, see [Views: Grid, Table, Header & Footer](#4.2).

---

## 4.3 Widgets & Design System

The visual identity of the launcher is defined by custom primitives in `crates/ui-egui/src/widgets.rs` and the design token system in `crates/ui-egui/src/theme.rs`. The design language emphasizes hairline borders, monochrome label styling, square controls, and explicit structural layout cells.

This crate manages typography tokens, font loading, custom window title bars, and asset icon rendering, ensuring consistent cross-platform presentation across Linux, macOS, and Windows.

For widget primitives, token definitions, and font configuration, see [Widgets & Design System](#4.3).

---

## 4.4 Dialogs & Settings UI

Modal interactions and user preferences are handled by `crates/ui-egui/src/dialogs.rs` and `crates/ui-egui/src/settings.rs`. The dialog engine supports confirmation modals for uninstalls, settings configuration panels, launcher update prompts, and release notes viewers [crates/ui-egui/src/app.rs:71-90]().

Preferences such as theme choices, filter states, and installation paths are serialized and persisted across sessions using structured models managed by the settings subsystem.

For modal implementations and preference persistence structures, see [Dialogs & Settings UI](#4.4).

---

## 4.5 Internationalization

The internationalization (i18n) engine powers localized rendering across multiple languages, including CJK font fallback resolution and plural rule handling [crates/ui-egui/src/app.rs:147-153](). Translation catalogs are parsed from tab-separated value (TSV) files, supporting runtime locale switching and string formatting macros (`tl!`, `tn!`, `trn!`).

For details on translation catalogs, pluralization rules, CJK font coverage, and locale detection, see [Internationalization](#4.5).

---

