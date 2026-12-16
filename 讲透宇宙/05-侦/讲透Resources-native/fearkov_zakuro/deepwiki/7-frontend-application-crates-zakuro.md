<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · page 7 Frontend Application (crates/zakuro) · fetched 2026-11-16 -->

# Frontend Application (crates/zakuro)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro/src/lib.rs](crates/zakuro/src/lib.rs)

</details>



The `crates/zakuro` crate implements the graphical frontend for the emulator using `winit` for window management and event handling, combined with `egui` for the immediate-mode graphical user interface. It manages the application lifecycle, orchestrates the main emulation loop, coordinates rendering and audio output, handles user inputs (keyboard and gamepads), and provides game library management and AOT recompilation workflows.

```mermaid
graph TD
    subgraph "Frontend Entry & Loop"
        A[crates/zakuro/src/lib.rs::run] --> B[winit::event_loop::EventLoop]
        B --> C[winit::application::ApplicationHandler]
    end
    subgraph "Submodules"
        C --> D[gui::Gui]
        C --> E[menus::Menus]
        C --> F[library::Library]
        C --> G[input::Keyboard]
        C --> H[gamepad::Gamepads]
        C --> I[recompile::Job]
    end
    subgraph "Core Integration"
        C --> J[zakuro_core::System]
        C --> K[zakuro_gpu::Backend]
    end
```
**Figure 7.1**: High-level component architecture of the `crates/zakuro` frontend crate.

Sources: `crates/zakuro/src/lib.rs:1-44`

---

## 7.1. App Event Loop & Frame Pacing

The application entry point begins at `run()`, which parses command line options, initializes persistent settings, sets up data directories, and instantiates the main application state before handing control over to the `winit` event loop [crates/zakuro/src/lib.rs:44-139](). 

For details, see [App Event Loop & Frame Pacing](#7.1).

Sources: `crates/zakuro/src/lib.rs:44-139`

---

## 7.2. GUI Menus & Actions

The graphical interface overlay rendered via `egui` handles user interaction through menus defined in `menus.rs`. User selections trigger various variants of the `Action` enum, controlling emulation states, switching between library and active game views, adjusting settings, opening cheat menus, and displaying contextual toast notifications.

For details, see [GUI Menus & Actions](#7.2).

Sources: `crates/zakuro/src/lib.rs:32-35`

---

## 7.3. Settings & Game Library

Configuration state is managed by `settings.rs`, which handles serialization, persistence, and default profile generation. The game library subsystem scans designated directories (`Library::scan`) to discover ROMs, CIAs, and associated metadata or icons for display in the launcher view.

For details, see [Settings & Game Library](#7.3).

Sources: `crates/zakuro/src/lib.rs:34-38`, `crates/zakuro/src/lib.rs:124-126`

---

## 7.4. Input: Keyboard & Gamepads

Input routing is split between keyboard handlers in `input.rs` and gamepad integration using `gilrs` in `gamepad.rs`. These systems map physical keys and buttons to emulated hardware inputs, support user re-binding, and handle replay input sources.

For details, see [Input: Keyboard & Gamepads](#7.4).

Sources: `crates/zakuro/src/lib.rs:8-10`, `crates/zakuro/src/lib.rs:72-73`

---

## 7.5. Recompilation Workflow & Toolchains

The `recompile.rs` module manages the asynchronous `Job`/`Stage` pipeline for Ahead-Of-Time (AOT) recompilation. It downloads necessary toolchains (such as Zig via `zig.rs`), detects source modifications, and dynamically hot-swaps compiled libraries into the running system.

For details, see [Recompilation Workflow & Toolchains](#7.5).

Sources: `crates/zakuro/src/lib.rs:14`, `crates/zakuro/src/lib.rs:17`, `crates/zakuro/src/lib.rs:37`

---

