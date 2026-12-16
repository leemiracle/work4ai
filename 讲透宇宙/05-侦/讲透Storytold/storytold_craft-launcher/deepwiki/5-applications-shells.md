<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · page 5 Applications (Shells) · fetched 2026-11-16 -->

# Applications (Shells)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/artcraft-launcher-web/Cargo.toml](apps/artcraft-launcher-web/Cargo.toml)
- [apps/artcraft-launcher-web/src/web.rs](apps/artcraft-launcher-web/src/web.rs)
- [apps/artcraft-launcher/Cargo.toml](apps/artcraft-launcher/Cargo.toml)
- [apps/artcraft-launcher/src/main.rs](apps/artcraft-launcher/src/main.rs)
- [apps/artcraft-launcher/src/motion.rs](apps/artcraft-launcher/src/motion.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/motion.rs](crates/ui-egui/src/motion.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)

</details>



## Purpose and Scope

The applications tier of the ArtCraft Launcher codebase provides the native and browser host environments that wrap and drive the platform-agnostic user interface defined in `artcraft-launcher-ui-egui`. Because the core business logic (`artcraft-launcher-core`) and UI rendering components are decoupled from specific platform runtimes, the launcher is deployed across two distinct target shells: a desktop shell (`artcraft-launcher`) built on `eframe` and native window management APIs [apps/artcraft-launcher/src/main.rs:36-130](), and a WebAssembly shell (`artcraft-launcher-web`) that compiles to the browser via `wasm-bindgen` [apps/artcraft-launcher-web/src/web.rs:68-97]().

This page serves as a high-level parent overview of these two shell implementations. For exhaustive low-level implementation details, refer to the child pages:
- [Desktop Shell: Window & Tray Lifecycle](#5.1)
- [Web (WASM) Shell](#5.2)

---

## Shell Architecture and Code Entities

The following diagram illustrates how the workspace shells interface with the shared UI library and runtime backends, mapping high-level concepts to code symbols.

```mermaid
graph TD
    sub0["Natural Language Space"] --- sub1["Code Entity Space"]
    
    style sub0 fill:none,stroke:none
    style sub1 fill:none,stroke:none

    DesktopShell[""Desktop Shell (Native Application)""] --> MainRs[""apps/artcraft-launcher/src/main.rs: main() & native_options()""]
    MainRs --> SingleInst[""artcraft-launcher-native::single_instance::claim()""]
    MainRs --> EframeRun[""eframe::run_native()""]
    
    WebShell[""Web Browser Shell (WASM)""] --> WebRs[""apps/artcraft-launcher-web/src/web.rs: start() & detect_language()""]
    WebRs --> WebRunner[""eframe::WebRunner""]

    MainRs --> SharedUi[""artcraft-launcher-ui-egui: LauncherUi & Host""]
    WebRs --> SharedUi
    
    SharedUi --> CoreLayer[""artcraft-launcher-core: Backend Protocol & Catalog""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level mapping of shell applications to core codebase entities.*

Sources: `apps/artcraft-launcher/src/main.rs:36-156`, `apps/artcraft-launcher-web/src/web.rs:19-97`

---

## 5.1 Desktop Shell: Window & Tray Lifecycle

The desktop application (`artcraft-launcher`) manages full desktop integration, single-instance claims across processes [apps/artcraft-launcher/src/main.rs:50-53](), system tray integration, window visibility states, system theme detection [apps/artcraft-launcher/src/main.rs:87-91](), and hardware-accelerated rendering options via `eframe` and `wgpu` [apps/artcraft-launcher/src/main.rs:106-114](). It coordinates graceful shutdown procedures and supports running entirely hidden in the system tray when invoked at user login [apps/artcraft-launcher/src/main.rs:95-99]().

For detailed information regarding window options, cross-platform single-instance locks, tray event loops, virtual desktop (Space) tracking on macOS, system theme monitoring on Linux, and logging integration, see [Desktop Shell: Window & Tray Lifecycle](#5.1).

Sources: `apps/artcraft-launcher/src/main.rs:36-130`

---

## 5.2 Web (WASM) Shell

The web application (`artcraft-launcher-web`) adapts the launcher UI to run inside standard web browsers via WebAssembly [apps/artcraft-launcher-web/src/web.rs:68-97](). It implements the `Host` trait through `WebHost` to query browser-level capabilities such as user motion preferences (`prefers-reduced-motion`) [apps/artcraft-launcher-web/src/web.rs:100-106](), parses URL search parameters like `?lang` for locale overrides [apps/artcraft-launcher-web/src/web.rs:31-42](), and bridges browser fetch APIs for asset and catalog inspection.

For detailed instructions on building with Trunk, initializing `wasm-bindgen`, interacting with the HTML DOM container, and managing browser-specific asynchronous command execution, see [Web (WASM) Shell](#5.2).

Sources: `apps/artcraft-launcher-web/src/web.rs:19-106`

---

