<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 2 GPUI Framework · fetched 2026-11-19 -->

# GPUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gpui/build.rs](crates/gpui/build.rs)
- [crates/gpui/resources/windows/gpui.rc](crates/gpui/resources/windows/gpui.rc)
- [crates/gpui/src/app.rs](crates/gpui/src/app.rs)
- [crates/gpui/src/app/async_context.rs](crates/gpui/src/app/async_context.rs)
- [crates/gpui/src/app/context.rs](crates/gpui/src/app/context.rs)
- [crates/gpui/src/app/entity_map.rs](crates/gpui/src/app/entity_map.rs)
- [crates/gpui/src/element.rs](crates/gpui/src/element.rs)
- [crates/gpui/src/elements/deferred.rs](crates/gpui/src/elements/deferred.rs)
- [crates/gpui/src/elements/div.rs](crates/gpui/src/elements/div.rs)
- [crates/gpui/src/gestures.rs](crates/gpui/src/gestures.rs)
- [crates/gpui/src/gpui.rs](crates/gpui/src/gpui.rs)
- [crates/gpui/src/hot_reload.rs](crates/gpui/src/hot_reload.rs)
- [crates/gpui/src/inspector.rs](crates/gpui/src/inspector.rs)
- [crates/gpui/src/interactive.rs](crates/gpui/src/interactive.rs)
- [crates/gpui/src/platform.rs](crates/gpui/src/platform.rs)
- [crates/gpui/src/view.rs](crates/gpui/src/view.rs)
- [crates/gpui/src/window.rs](crates/gpui/src/window.rs)
- [crates/gpui_ios/src/ios/events.rs](crates/gpui_ios/src/ios/events.rs)
- [crates/gpui_ios/src/ios/window.rs](crates/gpui_ios/src/ios/window.rs)

</details>



GPUI is Zed's GPU-accelerated UI framework, implemented primarily in the `crates/gpui/` crate and supported by platform-specific crates. It defines the foundation for application lifecycle management, reactive state via entities, window creation and rendering, event dispatch, input processing, and cross-platform abstractions.

This page provides a high-level overview of the framework’s main concepts, architecture, and components. Detailed technical information and implementation specifics are covered in the linked child pages:

- **[App Context and Entity System](#2.1)** — Covers the `App` struct, entity lifecycle, entity map, subscriptions, async contexts, and executors.
- **[Rendering Pipeline and Layout](#2.2)** — Discusses scene construction, layout with Div and Taffy, text system, GPU submission, and platform renderers.
- **[Input Handling and Key Dispatch](#2.3)** — Details keyboard event dispatch, focus handling, action registration, gesture recognition, and mouse routing.
- **[UI Component Library](#2.4)** — Documents components in the `ui` crate, icons, styling conventions, and component previews.

---

## Crate Family and Architecture

The GPUI framework is modularized into several crates, each responsible for different facets of the system:

| Crate           | Purpose                                                                                         |
| --------------- | ----------------------------------------------------------------------------------------------- |
| `gpui`          | Core API and logic: application context, windows, entity system, event dispatch, and rendering. |
| `gpui_macros`   | Procedural macros for entity definitions, element rendering, and action registration.            |
| `gpui_util`     | Utility libraries: result extensions, benchmarking, and common helpers.                          |
| `gpui_macos`    | macOS platform integration using AppKit and Metal GPU rendering.                                |
| `gpui_linux`    | Linux platform integration (Wayland/X11 support).                                               |
| `gpui_windows`  | Windows platform support.                                                                       |
| `gpui_wgpu`     | Cross-platform GPU backend leveraging the `wgpu` crate.                                        |
| `gpui_web`      | WebAssembly platform support, experimental.                                                    |

### Code Entity Mapping: Core Framework

The following diagram maps high-level architectural concepts to their corresponding code entities in the GPUI core crates:

```mermaid
graph TD
    subgraph "Natural Language Space"
        nl_app["Application Builder"]
        nl_platform["Platform Interface"]
        nl_rendering["Rendering Pipeline"]
        nl_executors["Async Executors"]
    end

    subgraph "Code Entity Space"
        Application["Application (crates/gpui/src/app.rs)"]
        PlatformTrait["Platform (crates/gpui/src/platform.rs)"]
        Scene["Scene (crates/gpui/src/window.rs)"]
        BackgroundExecutor["BackgroundExecutor (crates/gpui/src/app.rs)"]
    end

    nl_app --> Application
    nl_platform --> PlatformTrait
    nl_rendering --> Scene
    nl_executors --> BackgroundExecutor
```

Sources: [crates/gpui/src/app.rs:1-183](), [crates/gpui/src/platform.rs:1-182](), [crates/gpui/src/window.rs:1-169]()

---

## Application Lifecycle and Context

The `Application` struct and `AppCell` serve as the primary entry points to configure and start a GPUI application, encapsulating platform selection, executors, and startup configuration [crates/gpui/src/app.rs:85-181](). Once running, the `App` struct acts as the core runtime context managing the `EntityMap`, global singletons, and async scheduling [crates/gpui/src/app.rs:1-190]().

For details on entity allocation, lifecycle management, subscriptions, and async context integration, see [App Context and Entity System](#2.1).

Sources: [crates/gpui/src/app.rs:1-190]()

---

## Windows, Elements, and Rendering

GPUI windows are managed via `WindowHandle` and the concrete `Window` struct, which coordinates layout engines like Taffy, a `WindowInvalidator` for dirty tracking, and a GPU rendering `Scene` [crates/gpui/src/window.rs:125-169](). The UI itself is composed of hierarchical elements anchored by `div`, which provides layout, styling, and interactivity bindings [crates/gpui/src/elements/div.rs:1-16]().

For details on the full rendering pipeline, layout calculation, text systems, and platform-specific renderers, see [Rendering Pipeline and Layout](#2.2).

### System Diagram: Window and Element Relations

```mermaid
graph TD
    WindowHandle["WindowHandle"]
    Window["Window (crates/gpui/src/window.rs)"]
    WindowInvalidator["WindowInvalidator"]
    Scene["Scene"]
    DivElement["Div (crates/gpui/src/elements/div.rs)"]

    WindowHandle --> Window
    Window --> WindowInvalidator
    Window --> Scene
    Scene --> DivElement
```

Sources: [crates/gpui/src/window.rs:125-169](), [crates/gpui/src/elements/div.rs:1-16]()

---

## Input Handling and Key Dispatch

GPUI provides a comprehensive event dispatch pipeline supporting keyboard shortcuts, mouse routing, touch input, and multi-phase event propagation (`Capture` and `Bubble` phases) [crates/gpui/src/window.rs:95-123](). Gesture recognizers translate raw touch events into higher-level interactions like scrolling and panning [crates/gpui/src/gestures.rs:1-104]().

For details on keymap resolution, action registration, focus tracking, and hitbox routing, see [Input Handling and Key Dispatch](#2.3).

Sources: [crates/gpui/src/window.rs:95-123](), [crates/gpui/src/gestures.rs:1-104]()

---

## UI Component Library

GPUI applications build rich user interfaces using a shared library of reusable components, icons, and layout primitives. These components adhere to Zed's unified design system, ensuring consistent spacing, typography, and styling conventions across panels, pickers, and modals.

For details on available components, icon sets, component previews, and styling rules, see [UI Component Library](#2.4).

Sources: [crates/gpui/src/elements/div.rs:1-16]()

---

## Platform Abstraction

The `Platform` trait abstracts OS-level windowing, input processing, timers, and clipboard services [crates/gpui/src/platform.rs:1-182](). Concrete platform implementations provide native window integration and GPU rendering access.

### Code Entity Mapping: Platform Layer

```mermaid
graph TD
    subgraph "Natural Language Space"
        nl_trait["Platform Abstraction"]
        nl_visibility["Window Visibility"]
        nl_activation["Activation Policy"]
    end

    subgraph "Code Entity Space"
        PlatformTrait["Platform (crates/gpui/src/platform.rs)"]
        WindowVisibility["WindowVisibility (crates/gpui/src/platform.rs)"]
        ActivationPolicy["ActivationPolicy (crates/gpui/src/platform.rs)"]
    end

    nl_trait --> PlatformTrait
    nl_visibility --> WindowVisibility
    nl_activation --> ActivationPolicy
```

Sources: [crates/gpui/src/platform.rs:1-182]()

---

