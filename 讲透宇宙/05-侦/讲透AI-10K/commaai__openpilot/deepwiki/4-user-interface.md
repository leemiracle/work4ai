<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · page 4 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/selfdrive/assets/fonts/NotoSansCJKjp-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKjp-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansCJKkr-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKkr-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansCJKsc-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKsc-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansCJKtc-Regular.otf](openpilot/selfdrive/assets/fonts/NotoSansCJKtc-Regular.otf)
- [openpilot/selfdrive/assets/fonts/NotoSansThai-Regular.ttf](openpilot/selfdrive/assets/fonts/NotoSansThai-Regular.ttf)
- [openpilot/selfdrive/assets/icons_mici/usb.png](openpilot/selfdrive/assets/icons_mici/usb.png)
- [openpilot/selfdrive/ui/SConscript](openpilot/selfdrive/ui/SConscript)
- [openpilot/selfdrive/ui/mici/layouts/home.py](openpilot/selfdrive/ui/mici/layouts/home.py)
- [openpilot/selfdrive/ui/mici/onroad/hud_renderer.py](openpilot/selfdrive/ui/mici/onroad/hud_renderer.py)
- [openpilot/selfdrive/ui/ui_state.py](openpilot/selfdrive/ui/ui_state.py)
- [openpilot/system/ui/lib/application.py](openpilot/system/ui/lib/application.py)
- [openpilot/system/ui/lib/multilang.py](openpilot/system/ui/lib/multilang.py)

</details>



## Purpose and Scope

This document describes the openpilot user interface system, which provides the visual interface for both onroad driving and offroad configuration. The UI is built on [pyray](https://github.com/electronstudio/raylib-python-cffi) (Python bindings for raylib) and uses a widget-based architecture for composable UI elements.

The UI supports two primary variants: the "big UI" (`MainLayout`) optimized for comma 3/3X hardware, and the "mici" UI (`MiciMainLayout`) designed for the comma 4 [openpilot/system/ui/lib/application.py:33-33]().

For details on the primary UI framework and rendering orchestration, see [Main UI System](#4.1). For connectivity and settings, see [Network and Settings Management](#4.2). For shared widget library and assets, see [Shared Widget Library and Assets](#4.3). For audio and visual alerts, see [Sound and Alerts](#4.4).

**Sources:** [openpilot/system/ui/lib/application.py:1-40](), [openpilot/selfdrive/ui/mici/layouts/main.py:18-20]()

---

## System Architecture

The UI system follows a hierarchical architecture with `GuiApplication` at the core, managing the rendering loop, input handling, and widget rendering. The layout orchestrators manage transitions between different operational modes (home, settings, onroad), while `UIState` tracks vehicle state and synchronizes with the messaging system.

### Component Relationship Diagram

The following diagram bridges the high-level system concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Application Core [system/ui/lib/application.py]"
        GuiApp["GuiApplication<br/>Window & Rendering Loop"]
        MouseState["MouseState<br/>Touch Input Thread"]
        ModalOverlay["Modal Overlay System<br/>_modal_stack"]
    end
    
    subgraph "Layout Orchestration"
        MainLayout["MainLayout (Comma 3/3X)<br/>[selfdrive/ui/layouts/main.py]"]
        MiciMainLayout["MiciMainLayout (Comma 4)<br/>[selfdrive/ui/mici/layouts/main.py]"]
        HomeLayout["MiciHomeLayout<br/>[selfdrive/ui/mici/layouts/home.py]"]
        SettingsLayout["SettingsLayout<br/>[selfdrive/ui/mici/layouts/settings/settings.py]"]
        AugmentedRoadView["AugmentedRoadView<br/>[selfdrive/ui/mici/onroad/augmented_road_view.py]"]
    end
    
    subgraph "State Management [selfdrive/ui/ui_state.py]"
        UIState["UIState Singleton<br/>Vehicle Status"]
        Device["device Instance<br/>Interactive Timeout & Power"]
    end
    
    subgraph "Widget System [system/ui/widgets/]"
        Widget["Widget Base Class<br/>_render() / _update_state()"]
        IconWidget["IconWidget<br/>Asset Rendering"]
        UnifiedLabel["UnifiedLabel<br/>Text Rendering"]
    end
    
    subgraph "Backend Services"
        SubMaster["SubMaster<br/>cereal Messages"]
        PubMaster["PubMaster<br/>uiDebug Messages"]
    end
    
    GuiApp --> MouseState
    GuiApp --> MainLayout
    GuiApp --> MiciMainLayout
    
    MiciMainLayout --> SettingsLayout
    MiciMainLayout --> HomeLayout
    MiciMainLayout --> AugmentedRoadView
    
    MiciMainLayout -.->|reads| UIState
    MiciMainLayout -.->|reads| Device
    
    UIState --> SubMaster
    MiciMainLayout -.->|sends| PubMaster
```

**Sources:** [openpilot/system/ui/lib/application.py:204-210](), [openpilot/selfdrive/ui/ui_state.py:27-34](), [openpilot/selfdrive/ui/mici/layouts/main.py:18-58](), [openpilot/selfdrive/ui/mici/layouts/home.py:128-157]()

---

## Core Application Framework

### GuiApplication Class
The `GuiApplication` class [openpilot/system/ui/lib/application.py:204-210]() is the foundation of the UI system. It manages:
- **Window initialization** with raylib configuration flags and resolution scaling.
- **Rendering loop** that yields control to widgets each frame and manages the modal stack.
- **Font loading** and texture caching for icons and images [openpilot/system/ui/lib/application.py:208-209]().
- **FPS monitoring** to ensure smooth performance on mobile hardware [openpilot/system/ui/lib/application.py:25-28]().
- **Internationalization** via the `multilang` module, supporting fallback fonts for languages like Japanese, Korean, and Chinese [openpilot/system/ui/lib/multilang.py:22-28](), [openpilot/system/ui/lib/application.py:96-102]().

### Touch Input System
Touch input is handled in a dedicated thread running at 140Hz [openpilot/system/ui/lib/application.py:29-29](). The `MouseState` class [openpilot/system/ui/lib/application.py:145-146]() polls for touch events and buffers them for the main rendering thread to process during the next frame update.

```mermaid
sequenceDiagram
    participant TouchHW as Touch Controller<br/>(140Hz)
    participant MouseThread as MouseState Thread<br/>_run_thread()
    participant RenderLoop as Rendering Loop<br/>(60 FPS)
    participant Widget as Widget<br/>_handle_mouse_event()
    
    loop Input Polling
        TouchHW->>MouseThread: rl.poll_input_events()
        MouseThread->>MouseThread: _handle_mouse_event()
        MouseThread->>MouseThread: Append to event deque
    end
    
    loop Every Frame
        RenderLoop->>MouseThread: get_events()
        MouseThread-->>RenderLoop: MouseEvent list
        RenderLoop->>Widget: Pass events
        Widget->>Widget: Trigger internal callbacks
    end
```

**Sources:** [openpilot/system/ui/lib/application.py:145-202](), [openpilot/system/ui/lib/application.py:29-31]()

---

## Widget System

All UI elements inherit from the `Widget` base class, providing a composable architecture. The system uses specialized widgets for complex interactions:

| Widget | Purpose | File |
|--------|---------|------|
| `MiciHomeLayout` | Main offroad dashboard with status icons and version info | [openpilot/selfdrive/ui/mici/layouts/home.py:128-130]() |
| `AlertsPill` | Visual indicator for active offroad alerts with severity coloring | [openpilot/selfdrive/ui/mici/layouts/home.py:32-35]() |
| `NetworkIcon` | Dynamic WiFi/Cellular signal strength visualization | [openpilot/selfdrive/ui/mici/layouts/home.py:76-78]() |
| `Scroller` | Base container for horizontally or vertically scrollable layouts | [openpilot/selfdrive/ui/mici/layouts/main.py:18-18]() |

### Rendering Techniques
The UI utilizes advanced rendering techniques, including a specialized fragment shader for "Burn-In Mode" to highlight display risk areas [openpilot/system/ui/lib/application.py:58-84]().

**Sources:** [openpilot/system/ui/lib/application.py:58-84](), [openpilot/selfdrive/ui/mici/layouts/home.py:32-74]()

---

## State and Layout Management

### UIState: Vehicle State Tracking
The `UIState` singleton [openpilot/selfdrive/ui/ui_state.py:27-34]() subscribes to cereal messages via `SubMaster`. It tracks critical status such as whether the vehicle is started, the current engagement state, and device-specific parameters like the light sensor value [openpilot/selfdrive/ui/ui_state.py:38-63](), [openpilot/selfdrive/ui/ui_state.py:152-157]().

### MainLayout Orchestration
The `MiciMainLayout` class manages transitions between operational states using a `Scroller` container [openpilot/selfdrive/ui/mici/layouts/main.py:42-47]().

```mermaid
stateDiagram-v2
    [*] --> HOME: App Start
    
    HOME --> SETTINGS: Settings Icon Click
    HOME --> ALERTS: Alerts Pill Click
    HOME --> ONROAD: Vehicle Started & Delay Passed
    
    SETTINGS --> HOME: Back/Close
    ALERTS --> HOME: Scroll/Click
    
    ONROAD --> HOME: Vehicle Stopped
    ONROAD --> HOME: Standstill + Interactive Timeout
    
    state HOME {
        MiciHomeLayout
        StatusBar: Icons (WiFi, Exp, etc.)
    }
    
    state ONROAD {
        AugmentedRoadView
        BodyLayout: (If is_body)
    }
```

**Sources:** [openpilot/selfdrive/ui/mici/layouts/main.py:105-130](), [openpilot/selfdrive/ui/ui_state.py:110-119](), [openpilot/selfdrive/ui/mici/layouts/home.py:128-161]()

---

## Specialized UI Modules

### AugmentedRoadView
`AugmentedRoadView` provides the primary driving interface. It coordinates the camera stream with model overlays and supports user bookmarks.

### Mici UI (comma 4)
The `MiciMainLayout` is optimized for the comma 4. It includes specific components like the `OnboardingWindow` to ensure terms and training are completed before use [openpilot/selfdrive/ui/mici/layouts/main.py:59-62](). It also adapts for "Body" mode if the hardware is detected as such [openpilot/selfdrive/ui/mici/layouts/main.py:150-152]().

**Sources:** [openpilot/selfdrive/ui/mici/layouts/main.py:59-66](), [openpilot/selfdrive/ui/ui_state.py:161-166]()

---

## Performance and Debugging

The UI includes built-in tools for monitoring and optimization:
- **FPS Monitoring:** The system logs warnings if FPS drops below 90% of the target [openpilot/system/ui/lib/application.py:26-28]().
- **Recording:** Support for recording UI output to MP4 for debugging or presentation [openpilot/system/ui/lib/application.py:42-46]().
- **Strict Mode:** Optional strict execution mode for development [openpilot/system/ui/lib/application.py:37-37]().

**Sources:** [openpilot/system/ui/lib/application.py:25-47]()

---

