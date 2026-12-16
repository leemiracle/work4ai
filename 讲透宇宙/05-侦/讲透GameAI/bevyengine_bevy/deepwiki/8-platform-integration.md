<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 8 Platform Integration · fetched 2026-11-12 -->

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_window/Cargo.toml
- crates/bevy_window/src/event.rs
- crates/bevy_window/src/lib.rs
- crates/bevy_window/src/monitor.rs
- crates/bevy_window/src/raw_handle.rs
- crates/bevy_window/src/system.rs
- crates/bevy_window/src/window.rs
- crates/bevy_winit/src/converters.rs
- crates/bevy_winit/src/lib.rs
- crates/bevy_winit/src/state.rs
- crates/bevy_winit/src/system.rs
- crates/bevy_winit/src/winit_config.rs
- crates/bevy_winit/src/winit_windows.rs
- examples/app/return_after_run.rs
- examples/input/mouse_grab.rs
- examples/ui/window_fallthrough.rs
- examples/window/monitor_info.rs
- examples/window/window_settings.rs

</details>



**Purpose**: This page introduces Bevy's platform integration layer, which provides OS-level windowing, event handling, and input management. The integration is primarily implemented through `bevy_winit`, which bridges the platform-agnostic `bevy_window` abstractions with the cross-platform `winit` library.

**Scope**: This parent page provides a high-level overview of Bevy's platform integration architecture and core initialization via `WinitPlugin`. 
- For detailed window management mechanisms, see [Window Management](#8.1). 
- For event loop implementation details, see [Event Loop and Application Lifecycle](#8.2). 
- For input system conversion and processing, see [Input Systems](#8.3). 
- For platform-specific considerations for mobile, WASM, and `no_std` targets, see [Mobile, WASM, and no_std Targets](#8.4).

---

## Architecture Overview

Bevy's platform integration follows a two-layer architecture:

1. **Platform-Agnostic Layer** (`bevy_window`): Defines abstract window concepts, events, and components that work across all platforms [crates/bevy_window/src/lib.rs:8-11]().
2. **Platform-Specific Layer** (`bevy_winit`): Implements platform integration using the `winit` library, translating between Bevy's abstractions and OS-specific windowing APIs [crates/bevy_winit/src/lib.rs:8-13]().

### Code Entity Association Diagram

This diagram bridges the conceptual layers to the specific code entities used in the Bevy codebase.

```mermaid
graph TB
    subgraph "Application Code (ECS Space)"
        UserSys["User Systems"]
        WindowComp["Window Component"]
        WindowEvents["WindowEvent Message"]
    end

    subgraph "Platform-Agnostic Layer (bevy_window)"
        WindowPlugin["WindowPlugin"]
        WindowType["Window struct"]
        CursorOptions["CursorOptions"]
        EventTypes["Event Types:<br/>WindowResized, CursorMoved, etc."]
    end

    subgraph "Platform-Specific Layer (bevy_winit)"
        WinitPlugin["WinitPlugin"]
        WinitWindows["WinitWindows resource"]
        WinitAppRunnerState["WinitAppRunnerState"]
        EventConversion["converters.rs"]
    end

    subgraph "OS Integration (winit crate)"
        EventLoop["EventLoop<WinitUserEvent>"]
        WinitWindow["winit::window::Window"]
        WinitWindowEvent["winit::event::WindowEvent"]
    end

    UserSys --> WindowComp
    UserSys --> WindowEvents

    WindowComp --> WindowType
    WindowPlugin --> WindowType
    WindowPlugin --> EventTypes

    WinitPlugin --> EventLoop
    WinitPlugin --> WinitAppRunnerState
    WinitWindows --> WinitWindow

    WinitAppRunnerState --> EventLoop
    EventConversion --> WinitWindowEvent
    EventConversion --> EventTypes

    EventLoop --> WinitWindowEvent
    WinitWindow --> WinitWindowEvent

    WinitPlugin -.uses.-> WindowPlugin
    EventConversion -.converts.-> EventTypes
```

Sources: [crates/bevy_winit/src/lib.rs:10-42](), [crates/bevy_window/src/lib.rs:8-33](), [crates/bevy_winit/src/state.rs:51-98]()

---

## WinitPlugin: The Primary Platform Interface

The `WinitPlugin` is the entry point for platform integration. It initializes the windowing system, creates the event loop, and sets up the application runner.

### Plugin Configuration Lifecycle

```mermaid
graph LR
    subgraph "WinitPlugin::build() Execution"
        Plugin["WinitPlugin { run_on_any_thread }"]
        EventLoopBuilder["EventLoop::with_user_event()"]
        PlatformConfig["Platform-specific cfg blocks"]
        Resources["init_resource::<br/>WinitMonitors, WinitSettings"]
        Runner["app.set_runner(winit_runner)"]
        Systems["add_systems(Last, ...)<br/>changed_windows, despawn_windows"]
    end

    Plugin --> EventLoopBuilder
    EventLoopBuilder --> PlatformConfig
    PlatformConfig --> Resources
    Resources --> Runner
    Runner --> Systems
```

The `WinitPlugin::build` method [crates/bevy_winit/src/lib.rs:86-172]() performs these key steps:

1. **Event Loop Creation**: Constructs a `winit::event_loop::EventLoop<WinitUserEvent>` using a builder that can be configured for multi-threaded support on Linux, Windows, and macOS [crates/bevy_winit/src/lib.rs:87-139]().
2. **Resource Initialization**: Inserts `WinitMonitors`, `WinitSettings`, and `EventLoopProxyWrapper` to allow cross-thread communication with the loop [crates/bevy_winit/src/lib.rs:153-156]().
3. **Runner Replacement**: Sets the app's runner to `winit_runner`, which manages the transition into the `winit` event loop [crates/bevy_winit/src/lib.rs:158]().
4. **System Registration**: Adds systems in the `Last` schedule to synchronize window state changes and handle cleanup [crates/bevy_winit/src/lib.rs:159-168]().

Sources: [crates/bevy_winit/src/lib.rs:86-178]()

---

## Window Management

The `bevy_window` crate provides platform-independent window management through ECS components and events, while `bevy_winit` maps these to actual OS windows.

For detailed documentation on the `Window` component structure, `WinitWindows` mapping, monitor selection, and raw handle wrappers, see [Window Management](#8.1).

Sources: [crates/bevy_window/src/window.rs:152-164](), [crates/bevy_winit/src/winit_windows.rs:28-42]()

---

## Event Loop and Application Lifecycle

The `bevy_winit` crate translates `winit` events to Bevy's platform-agnostic event types using the `ApplicationHandler` trait implemented by `WinitAppRunnerState`.

For detailed information on the `winit` event loop, update modes (Continuous vs. Reactive), application lifecycle states, and handler callbacks, see [Event Loop and Application Lifecycle](#8.2).

Sources: [crates/bevy_winit/src/state.rs:51-144](), [crates/bevy_winit/src/state.rs:146-184]()

---

## Input Systems

Bevy converts platform-specific raw events into structured input resources like `ButtonInput<KeyCode>` and message streams for mouse, keyboard, touch, and gamepad events.

For details on input event conversion (`converters.rs`), keyboard focus loss handling, and integration with `bevy_input` and `bevy_gilrs`, see [Input Systems](#8.3).

Sources: [crates/bevy_winit/src/converters.rs:1-30](), [crates/bevy_winit/src/system.rs:141-178]()

---

## Mobile, WASM, and no_std Targets

Bevy supports diverse deployment targets beyond standard desktop environments, including Android, iOS, WebAssembly (WASM), and constrained `no_std` environments.

For information on Android activity handling (`bevy_android`), WASM canvas integration and tooling, and `no_std` configuration via `bevy_platform`, see [Mobile, WASM, and no_std Targets](#8.4).

Sources: [crates/bevy_winit/src/lib.rs:129-135](), [crates/bevy_winit/src/system.rs:101-111]()

---

