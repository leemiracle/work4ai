<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/soundcraft · page 5 User Interface (ui-egui) · fetched 2026-11-16 -->

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)

</details>



The `crates/ui-egui` crate provides the egui-based graphical user interface for SoundCraft [crates/ui-egui/src/lib.rs:1-5]. The UI functions as a thin presentation and control shell over `soundcraft_engine::Engine`: it renders engine state, manages user interaction states, and triggers engine operations by executing commands [crates/ui-egui/src/lib.rs:3-4]. Because of this decoupling, the UI layer can be replaced or run headless without altering the underlying core domain model or audio engine.

This page serves as a high-level overview of the `ui-egui` layer. For specific implementation details, refer to the individual child sections below.

```mermaid
graph TD
    subgraph NaturalLanguage["User Interaction Space"]
        A["MainWindow View Switch"]
        B["UI State Serialization"]
        C["Gesture Tracking"]
    end

    subgraph CodeSpace["Code Entity Space (ui-egui)"]
        D["MainWindow (crates/ui-egui/src/lib.rs:42)"]
        E["UiState (crates/ui-egui/src/lib.rs:50)"]
        F["Gesture (crates/ui-egui/src/lib.rs:188)"]
        G["Engine (soundcraft_engine::Engine)"]
    end

    A --> D
    B --> E
    C --> F
    E --> G
```
Sources: [crates/ui-egui/src/lib.rs:42-192]()

---

## 5.1 SoundApp and UI State

The central application controller coordinates the main event loop, while `UiState` maintains all persistent window visibility flags, docking workspaces, panel configurations, and theme preferences [crates/ui-egui/src/lib.rs:48-104]. `UiState` implements serde serialization, enabling external automation agents to inspect and modify UI configurations programmatically [crates/ui-egui/src/lib.rs:47-48]. This section also covers ballistic meter displays (`MeterDisplay`), mouse gesture handling (`Gesture`), and autosave mechanics [crates/ui-egui/src/lib.rs:176-192].

For details, see [SoundApp and UI State](#5.1).

Sources: [crates/ui-egui/src/lib.rs:48-192]()

---

## 5.2 Edit Window

The edit window provides the primary timeline canvas for arranging audio, MIDI, and automation clips across tracks. It handles rulers, track headers, playlists, timeline zooming/scrolling, and interactive mouse tools for editing clip boundaries, crossfades, and selections.

For details, see [Edit Window](#5.2).

Sources: [crates/ui-egui/src/lib.rs:11-11]()

---

## 5.3 Mix Window and Panels

The mix window (`mix_window`) renders mixer channel strips, insert slots, send controls, I/O routing matrices, and EQ/dynamics curves [crates/ui-egui/src/lib.rs:17,67]. Docking panels (`docking`) and floating windows manage workspace layouts, supporting customizable strip views and narrow mixing modes [crates/ui-egui/src/lib.rs:10,51,66].

For details, see [Mix Window and Panels](#5.3).

Sources: [crates/ui-egui/src/lib.rs:10-17], [crates/ui-egui/src/lib.rs:51-68]()

---

## 5.4 Menus, Shortcuts and Command Palette

Menu tree construction (`menus`), keyboard shortcut parsing and dispatch (`shortcuts`), and the quick-search command palette (`palette`) bridge user input directly to engine commands and UI actions [crates/ui-egui/src/lib.rs:15,19,22]. UI command aliases map key combinations and menu items to unified execution targets.

For details, see [Menus, Shortcuts and Command Palette](#5.4).

Sources: [crates/ui-egui/src/lib.rs:15-22]()

---

## 5.5 Dialogs, Windows and Editors

This subsystem encapsulates modal dialogs (`dialogs`), operational tools (`ops_windows`), auxiliary plugin and system windows (`extra_windows`, `windows`), the dedicated MIDI editor (`midi_editor`), score editor (`score_editor`), and the video window/track (`video_window`, `video_track`) [crates/ui-egui/src/lib.rs:8-28].

For details, see [Dialogs, Windows and Editors](#5.5).

Sources: [crates/ui-egui/src/lib.rs:8-28]()

---

## 5.6 Widgets, Theme and Fonts

Shared custom UI widgets (`widgets`), theme styling (`theme`), font loading (`fonts`), icon sets (`icons`), and auxiliary views such as the credits screen comprise the foundational styling layer of the application [crates/ui-egui/src/lib.rs:8-27].

For details, see [Widgets, Theme and Fonts](#5.6).

Sources: [crates/ui-egui/src/lib.rs:8-27]()

---

```mermaid
graph TD
    subgraph Subsystems["ui-egui Submodules"]
        H["edit_window (crates/ui-egui/src/edit_window.rs)"]
        I["mix_window (crates/ui-egui/src/mix_window.rs)"]
        J["palette (crates/ui-egui/src/palette.rs)"]
        K["dialogs (crates/ui-egui/src/dialogs.rs)"]
        L["widgets (crates/ui-egui/src/widgets.rs)"]
    end

    subgraph Core["Root UI Layer"]
        M["UiState (crates/ui-egui/src/lib.rs:50)"]
        N["Engine Integration (soundcraft_engine)"]
    end

    M --> H
    M --> I
    M --> J
    M --> K
    M --> L
    H --> N
    I --> N
    J --> N
```
Sources: [crates/ui-egui/src/lib.rs:1-29], [crates/ui-egui/src/lib.rs:50-104]()

---

