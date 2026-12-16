<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · page 4 Frontend Architecture · fetched 2026-11-16 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/src/emulator/joystick_state.rs](crates/binaries/martypc_eframe/src/emulator/joystick_state.rs)
- [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs](crates/binaries/martypc_eframe/src/emulator/mouse_state.rs)
- [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs](crates/binaries/martypc_eframe/src/emulator_builder/builder.rs)
- [crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/timestep_update.rs](crates/binaries/martypc_eframe/src/timestep_update.rs)
- [crates/binaries/martypc_headless/src/lib.rs](crates/binaries/martypc_headless/src/lib.rs)
- [crates/lib/frontend/marty_config/src/lib.rs](crates/lib/frontend/marty_config/src/lib.rs)
- [crates/lib/frontend/marty_egui/src/menu/input.rs](crates/lib/frontend/marty_egui/src/menu/input.rs)
- [crates/lib/frontend/marty_egui_eframe/src/context.rs](crates/lib/frontend/marty_egui_eframe/src/context.rs)
- [crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs](crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs)
- [crates/marty_core/src/devices/serial.rs](crates/marty_core/src/devices/serial.rs)

</details>



This page describes the overall architecture of the MartyPC frontend layer: how the emulator core is separated from presentation concerns, the role of shared frontend libraries, and how the primary `martypc_eframe` binary wires everything together. For narrower topics within the frontend, see the child pages:

- Emulator initialization details: see [Emulator Initialization](#4.1)
- Event loop and GUI events: see [Event Loop and GUI Events](#4.2)
- Display pipeline: see [Display Management](#4.3)
- Input and sound: see [Input and Sound](#4.4)
- Debug GUI components: see [GUI Components and Debugger](#4.5)
- Headless and alternative frontends: see [Headless and Alternative Frontends](#4.6)

For core emulation internals that the frontend calls into, see [Core Emulation](#3).

---

## Purpose and Scope

The frontend layer is responsible for everything that `marty_core` deliberately does not handle: windowing, rendering emulator output to the screen, user input, sound output, GUI widgets, and the initialization sequence that assembles a runnable emulator from configuration files, ROM images, and disk images. The core emulation (`marty_core`) exposes a `Machine` struct and does not import any frontend crate. All cross-boundary communication flows through types defined in `marty_frontend_common`.

---

## Three-Tier Crate Hierarchy

The workspace is organized into three tiers. All members are declared in [Cargo.toml:1-21]().

| Tier | Crates | Role |
|---|---|---|
| **Core** | `marty_core`, `marty_common` | Emulation, device models, CPU |
| **Frontend Libraries** | `marty_frontend_common`, `marty_config`, `marty_egui`, `marty_egui_common`, `marty_egui_wgpu`, `marty_display_common`, `marty_videocard_renderer`, `marty_scaler_wgpu`, `marty_scaler_glow`, `display_manager_wgpu`, `marty_web_helpers` | Shared abstractions, rendering pipeline, GUI widgets, config |
| **Binaries** | `martypc_eframe`, `martypc_headless`, `martypc_desktop_wgpu`, `martypc_web_player_wgpu`, `martypc_launcher` | Executable entry points |

The default workspace member (built by `cargo build` with no arguments) is `martypc_eframe`, the primary desktop binary.

Sources: [Cargo.toml:1-24]()

---

**Diagram: Workspace Crate Dependency Graph**

```mermaid
graph TB
    subgraph "Binaries"
        martypc_eframe["martypc_eframe (default)"]
        martypc_headless["martypc_headless"]
        martypc_web_player_wgpu["martypc_web_player_wgpu"]
        martypc_desktop_wgpu["martypc_desktop_wgpu"]
    end

    subgraph "Frontend Libraries"
        marty_frontend_common["marty_frontend_common"]
        marty_config["marty_config"]
        marty_egui["marty_egui"]
        marty_egui_common["marty_egui_common"]
        display_manager_wgpu["display_manager_wgpu"]
        marty_videocard_renderer["marty_videocard_renderer"]
        marty_scaler_wgpu["marty_scaler_wgpu"]
        marty_scaler_glow["marty_scaler_glow"]
        marty_web_helpers["marty_web_helpers"]
    end

    subgraph "Core"
        marty_core["marty_core"]
        marty_common["marty_common"]
    end

    martypc_eframe --> marty_config
    martypc_eframe --> marty_frontend_common
    martypc_eframe --> marty_egui
    martypc_eframe --> display_manager_wgpu
    martypc_eframe --> marty_core

    martypc_headless --> marty_config
    martypc_headless --> marty_frontend_common
    martypc_headless --> marty_core

    martypc_web_player_wgpu --> marty_config
    martypc_web_player_wgpu --> marty_frontend_common
    martypc_web_player_wgpu --> marty_web_helpers
    martypc_web_player_wgpu --> marty_core

    marty_config --> marty_frontend_common
    marty_config --> marty_core

    display_manager_wgpu --> marty_videocard_renderer
    display_manager_wgpu --> marty_scaler_wgpu
    display_manager_wgpu --> marty_scaler_glow
    display_manager_wgpu --> marty_frontend_common

    marty_egui --> marty_frontend_common
    marty_egui --> marty_core

    marty_frontend_common --> marty_common
    marty_core --> marty_common
```

Sources: [Cargo.toml:1-21](), [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:33-77](), [crates/binaries/martypc_eframe/src/timestep_update.rs:33-47]()

---

## Core / Frontend Separation

`marty_core` defines and implements the `Machine` struct, the CPU, bus, and all device emulations. It has no dependency on any windowing, rendering, or GUI library. The frontend communicates with the core exclusively through:

- `Machine::run(cycles, exec_control)` — advances emulation by the requested number of cycles
- `Machine::get_event()` — drains the machine event queue (`MachineEvent` enum)
- Direct accessors on `Machine` for CPU state, video card framebuffers, audio streams, and peripheral state (used by the GUI debugger windows)

The `marty_frontend_common` crate defines the shared manager types (`ResourceManager`, `RomManager`, `FloppyManager`, `VhdManager`, `CartridgeManager`, `MachineManager`, `TimestepManager`) and shared data types like `JoystickMapping`, `FrontendThreadEvent`, and `GuiContextOptions` that multiple frontends can use without duplicating code.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:61-74](), [crates/binaries/martypc_eframe/src/timestep_update.rs:36-43]()

---

## Configuration Layer: `marty_config`

The `marty_config` crate owns TOML configuration parsing. Its primary output is the `ConfigFileParams` struct, which is the authoritative configuration object consumed by `EmulatorBuilder`.

```
ConfigFileParams
├── emulator: Emulator         (basedir, paths, window defs, audio, media, backend)
├── machine: Machine           (config_name, cpu, input, disassembly options)
├── gui: Gui                   (theme, zoom, disabled flag)
├── validator: Validator       (type, trigger_address, trace_file)
└── tests: Tests               (test_mode, test ranges, validation flags)
```

On native targets, `read_config_file()` reads a TOML file then overlays command-line arguments (parsed by the `bpaf` library when the `use_bpaf` feature is enabled) via `ConfigFileParams::overlay()`. On `wasm32` targets, `read_config_string()` is used, and URL query parameters are parsed instead of CLI args.

Sources: [crates/lib/frontend/marty_config/src/lib.rs:364-511]()

---

## EmulatorBuilder: Initialization Pattern

The `EmulatorBuilder` struct in `crates/binaries/martypc_eframe/src/emulator_builder/builder.rs` implements the builder pattern and produces an `Emulator` instance. It is `async` to support both native (blocking via `pollster`) and web (non-blocking) targets.

**Initialization sequence inside `EmulatorBuilder::build()`:**

```mermaid
flowchart TD
    A["EmulatorBuilder::build()"] --> B["resolve_config() -> ConfigFileParams"]
    B --> C["SoundInterface::new() + open_device() + open_stream()"]
    C --> D["ResourceManager::from_config()"]
    D --> D2["resource_manager.load_manifest() (wasm only)"]
    D2 --> E["MachineManager::new() + load_configs()"]
    E --> F["RomManager::new() + load_defs() + scan() + resolve_rom_sets()"]
    F --> G["FloppyManager::new() + scan_resource()"]
    G --> G2["VhdManager::new() + CartridgeManager::new()"]
    G2 --> H["machine_manager.get_config_with_overlays()"]
    H --> I["rom_manager.create_manifest_async()"]
    I --> J["MachineBuilder::new().with_core_config()...build()"]
    J --> K["Emulator { machine, gui, gi, ... }"]
```

Key types created during this sequence:

| Type | Crate | Purpose |
|---|---|---|
| `ConfigFileParams` | `marty_config` | Parsed configuration |
| `ResourceManager` | `marty_frontend_common` | Path resolution, file scanning |
| `MachineManager` | `marty_frontend_common` | Loads machine TOML config files |
| `RomManager` | `marty_frontend_common` | Scans and resolves ROM sets |
| `FloppyManager` | `marty_frontend_common` | Scans floppy image directories |
| `VhdManager` | `marty_frontend_common` | Scans VHD image directories |
| `CartridgeManager` | `marty_frontend_common` | Scans cartridge directories |
| `SoundInterface` | `martypc_eframe` (feature-gated) | Rodio audio or null stub |
| `HotkeyManager` | `martypc_eframe` | Hotkey binding from config |
| `ExecutionControl` | `marty_core` | Shared CPU run/pause state |
| `MachineBuilder` | `marty_core` | Constructs the `Machine` |
| `Emulator` | `martypc_eframe` | Container for all runtime state |

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:115-760]()

---

## Runtime Architecture: The Update Loop

The primary eframe binary drives execution through `process_update()`, defined in `crates/binaries/martypc_eframe/src/timestep_update.rs`. This function is called from the eframe `App::update()` callback on every frame.

`process_update()` delegates to `TimestepManager::wm_update()` (from `marty_frontend_common`), which internally partitions work into three callback tiers:

| Callback tier | Approximate frequency | Work performed |
|---|---|---|
| Per-second | Once per second | Collect `MachinePerfStats` (MHz, cycle count, frame count) |
| Per-emulation-update | Multiple times per frame | `machine.run(cycles, exec_control)` — advances emulation |
| Per-frame | Once per frame | Mouse/gamepad dispatch, machine event draining, frame rendering, GUI update |

**Diagram: `process_update()` Data Flow**

```mermaid
flowchart TD
    eframe_update["eframe App::update()"] --> process_update["process_update(emu, dm, tm)"]
    process_update --> wm_update["TimestepManager::wm_update()"]

    wm_update --> per_sec["per-second: MachinePerfStats collection"]
    wm_update --> per_emu["per-emu-update: machine.run(cycles)"]
    wm_update --> per_frame["per-frame callbacks"]

    per_frame --> mouse_dispatch["mouse.update() or renderer.update_cursor()"]
    per_frame --> gamepad_poll["GamepadInterface::poll() -> GamePort events"]
    per_frame --> machine_events["machine.get_event() drain loop"]
    per_frame --> render_frame["render_frame() -> EFrameDisplayManager"]
    per_frame --> update_egui["update_egui() -> GuiState"]

    machine_events --> checkpoint["MachineEvent::CheckpointHit -> toast"]
    machine_events --> reset["MachineEvent::Reset -> reload ROMs"]
```

Sources: [crates/binaries/martypc_eframe/src/timestep_update.rs:50-290]()

---

## GUI Layer: `marty_egui` and `GuiRenderContext`

The GUI is built with `egui` through the `marty_egui` library crate. The top-level GUI state object is `GuiState` (defined in `marty_egui::state`). It owns the menu bar, all debug/viewer windows, and an internal event queue.

`GuiRenderContext` (in `crates/lib/frontend/marty_egui_eframe/src/context.rs`) wraps an `egui::Context` and drives the render pass by calling:

- `egui::TopBottomPanel` → `state.show_menu(ui)`
- `state.show_windows(&ctx)` — all floating debug windows
- `egui::CentralPanel` — the main display area (either a widget or background)

Theme selection (via `MartyGuiTheme`) is applied separately to the menu bar and main panel via `GuiTheme::visuals()`.

**Diagram: GUI Rendering Structure**

```mermaid
flowchart TD
    GuiRenderContext_show["GuiRenderContext::show()"] --> top_panel["TopBottomPanel (menu bar)"]
    GuiRenderContext_show --> windows["state.show_windows(&ctx)"]
    GuiRenderContext_show --> window_render["window_render callback (display widget)"]
    GuiRenderContext_show --> central_panel["CentralPanel (main panel)"]

    top_panel --> show_menu["GuiState::show_menu(ui)"]
    windows --> debug_windows["CPU viewer, Memory viewer, Disassembly, etc."]
    central_panel --> main_panel_render["main_panel_render callback"]

    show_menu --> input_menu["show_input_menu()"]
    show_menu --> sound_menu["show_sound_menu()"]
    show_menu --> media_menu["show_media_menu()"]
    show_menu --> debug_menu["show_debug_menu()"]
```

Sources: [crates/lib/frontend/marty_egui_eframe/src/context.rs:43-198](), [crates/lib/frontend/marty_egui/src/menu/input.rs:32-293]()

---

## Event-Driven Communication: `GuiEvent`

User actions in the GUI are not applied immediately. Instead, `GuiState` accumulates events in an internal `event_queue` using the `GuiEvent` enum. After each frame, the frontend drains this queue and calls `handle_egui_event()` (from the eframe binary), which dispatches each event to the appropriate subsystem.

Common event categories in the `GuiEvent` enum include:

| Event variant (representative) | Effect |
|---|---|
| `VariableChanged(GuiVariableContext, GuiVariable)` | Updates emulator or GUI settings |
| `BridgeSerialPort(port_id, host_port_name, host_id)` | Connects guest serial port to host serial port |
| `ClearKeyboard` | Resets emulated keyboard state |
| `GamepadMapping` (via `GuiEnum::GamepadMapping`) | Updates joystick-to-gamepad slot mapping |

The `GuiVariable` enum wraps typed values (`GuiEnum`, `GuiFloat`, `bool`) and `GuiVariableContext` scopes them (e.g., `GuiVariableContext::Global` vs. `GuiVariableContext::SerialPort(id)`).

Sources: [crates/lib/frontend/marty_egui/src/menu/input.rs:27-293]()

---

## Input Handling

### Keyboard and Mouse

- `KeyboardData` (in `crates/binaries/martypc_eframe/src/emulator/keyboard_state.rs`) tracks modifier state and current pressed keys.
- `MouseState` (in `crates/binaries/martypc_eframe/src/emulator/mouse_state.rs`) accumulates per-frame delta X/Y, button pressed/released events, and capture state. Its `reset()` method is called after each frame's mouse data is forwarded to the emulated mouse device or the light-pen renderer.
- Mouse can operate in two modes controlled by `MouseCaptureMode`: `Mouse` (standard delta forwarding) or `LightPen` (forwarded to the video renderer as cursor position).

### Gamepad / Joystick

The `GamepadInterface` type has two concrete implementations selected at compile time by the `use_gilrs` feature flag:

| Feature | Implementation file | Backing library |
|---|---|---|
| `use_gilrs` enabled | `crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs` | `gilrs` crate |
| `use_gilrs` disabled | `crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs` | none |

Both implementations present the same interface: `poll()`, `mapping()`, `set_mapping()`, `is_joykey()`, `joykey_mapping()`, and `toggle_joykeys()`.

The `JoystickMapping` enum (in `crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs`) has two variants:
- `JoystickMapping::JoyKeys` — keyboard keys simulate joystick axes (via `JoystickState`)
- `JoystickMapping::Gamepad(GamepadId)` — a physical gamepad is mapped to a joystick slot

**Diagram: Gamepad/Joystick Dispatch**

```mermaid
flowchart TD
    gilrs_or_null["GamepadInterface (gilrs or null)"] --> poll["poll() -> Vec<GamepadEvent>"]
    poll --> connected["GamepadEvent::Connected -> update GuiState gamepads"]
    poll --> disconnected["GamepadEvent::Disconnected -> clear mapping slot"]
    poll --> gilrs_event["GamepadEvent::Event(gilrs::Event)"]

    gilrs_event --> select_id["gi.select_id(id) -> joystick slot index"]
    select_id --> axis_changed["AxisChanged -> gameport.set_stick_pos()"]
    select_id --> btn_pressed["ButtonPressed -> gameport.set_button()"]
    select_id --> btn_released["ButtonReleased -> gameport.set_button()"]

    JoystickState["JoystickState (keyboard joykeys)"] --> joy_xy["get_xy() -> (f64, f64)"]
    joy_xy --> gameport2["gameport.set_stick_pos()"]
```

Sources: [crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs:36-256](), [crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs:33-137](), [crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs:28-45](), [crates/binaries/martypc_eframe/src/emulator/joystick_state.rs:1-47](), [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs:1-57](), [crates/binaries/martypc_eframe/src/timestep_update.rs:131-243]()

---

## Sound Interface

Sound is initialized early in `EmulatorBuilder::build()` because web browsers restrict audio context creation to user-gesture events. The `SoundInterface` type is resolved at compile time:

- With the `sound` feature: a `rodio`-backed implementation opens a real audio device and stream.
- Without the `sound` feature: a null stub is used with the same API surface.

After initialization, `SoundInterface::config()` returns audio parameters consumed by `marty_core` to configure audio sample rates for emulated sound devices.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:310-337]()

---

## Feature Flags Affecting Frontend Behavior

| Feature flag | Effect |
|---|---|
| `use_wgpu` | Enables wgpu-backed rendering and display manager |
| `use_glow` | Enables OpenGL (glow) backend |
| `sound` | Enables rodio audio output |
| `use_gilrs` | Enables gilrs gamepad library |
| `use_serialport` | Enables serial port bridging to host |
| `use_bpaf` | Enables command-line argument parsing via bpaf |
| `ega`, `vga` | Enable EGA/VGA video card emulation in core |
| `cpu_validator`, `arduino_validator` | Enable CPU validation infrastructure |
| `win7` | Windows 7 compatibility mode |

Sources: [Cargo.toml:32-70](), [CHANGELOG.md:21-38]()

---

## Alternative Frontends

Beyond `martypc_eframe`, the workspace contains additional binaries targeting different use cases:

| Binary | Crate path | Purpose |
|---|---|---|
| `martypc_headless` | `crates/binaries/martypc_headless` | No GUI; used for benchmarks, CPU tests, and fuzzing |
| `martypc_desktop_wgpu` | `crates/binaries/martypc_desktop_wgpu` | Earlier wgpu-native desktop frontend |
| `martypc_web_player_wgpu` | `crates/binaries/martypc_web_player_wgpu` | WebAssembly target using wgpu |
| `martypc_launcher` | `crates/binaries/martypc_launcher` | Minimal launcher helper |

The headless frontend (`crates/binaries/martypc_headless/src/lib.rs`) runs the same initialization sequence as the eframe frontend (ResourceManager, RomManager, MachineManager, MachineBuilder) but omits all display, GUI, and sound initialization. Its `run()` function dispatches to `run_benchmark()`, `run_headless()`, `run_gentests()`, `run_runtests()`, or `run_fuzzer()` depending on the configuration. See [Headless and Alternative Frontends](#4.6) for more detail.

Sources: [crates/binaries/martypc_headless/src/lib.rs:29-270](), [Cargo.toml:16-20]()

---

