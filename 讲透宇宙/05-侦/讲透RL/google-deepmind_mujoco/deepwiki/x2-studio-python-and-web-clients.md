<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco · extra page Studio Python and Web Clients · fetched 2026-11-13 -->

# Studio Python and Web Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/MANIFEST.in](python/MANIFEST.in)
- [python/make_sdist.sh](python/make_sdist.sh)
- [python/mujoco/introspect/codegen/ast_processor.py](python/mujoco/introspect/codegen/ast_processor.py)
- [python/mujoco/introspect/codegen/generate.py](python/mujoco/introspect/codegen/generate.py)
- [python/mujoco/sample/studio/custom_sim_loop.py](python/mujoco/sample/studio/custom_sim_loop.py)
- [python/mujoco/sample/studio/filament_camera.py](python/mujoco/sample/studio/filament_camera.py)
- [python/mujoco/sample/studio/filament_multimodel.py](python/mujoco/sample/studio/filament_multimodel.py)
- [python/mujoco/sample/studio/filament_multiview.py](python/mujoco/sample/studio/filament_multiview.py)
- [python/mujoco/sample/studio/filament_render.py](python/mujoco/sample/studio/filament_render.py)
- [python/mujoco/studio/viewer.py](python/mujoco/studio/viewer.py)
- [python/mujoco/studio/web/role_transitions.cc](python/mujoco/studio/web/role_transitions.cc)
- [python/mujoco/studio/web/role_transitions.h](python/mujoco/studio/web/role_transitions.h)
- [python/mujoco/studio/web/role_transitions_test.cc](python/mujoco/studio/web/role_transitions_test.cc)
- [python/mujoco/studio/web/web_client.cc](python/mujoco/studio/web/web_client.cc)
- [python/mujoco/studio/web/web_client_local_ui.cc](python/mujoco/studio/web/web_client_local_ui.cc)
- [python/mujoco/studio/web/web_client_local_ui.h](python/mujoco/studio/web/web_client_local_ui.h)
- [python/mujoco/studio/web/web_client_remote_ui.cc](python/mujoco/studio/web/web_client_remote_ui.cc)
- [python/mujoco/studio/web/web_client_remote_ui.h](python/mujoco/studio/web/web_client_remote_ui.h)
- [python/mujoco/studio/web/web_client_remote_ui_test.cc](python/mujoco/studio/web/web_client_remote_ui_test.cc)
- [python/mujoco/studio/web/web_client_session.h](python/mujoco/studio/web/web_client_session.h)
- [studio/ux/gui.cc](studio/ux/gui.cc)
- [studio/ux/gui.h](studio/ux/gui.h)
- [studio/ux/imgui_widgets.cc](studio/ux/imgui_widgets.cc)
- [studio/ux/imgui_widgets.h](studio/ux/imgui_widgets.h)

</details>



The `python/mujoco/experimental/studio` package provides an interactive, decoupled visualization and plugin architecture for MuJoCo models. This page details the core components powering Studio's Python and web clients, including the decoupled viewer protocol, message passing infrastructure (`Snapshot` vs `Event`), viewer handles and applications, launch modes (native, web, and threaded execution), and the web server coupled with the NetImgui remote UI stack.

---

## 1. Viewer Protocol and Message-Driven Architecture

Studio replaces monolithic synchronous render loops with a decoupled architecture where the simulation thread and the viewer thread run independently. Communication between them is mediated by typed endpoints (`endpoints.ViewerEndpoint` and `endpoints.SimEndpoint`) passing `Message` objects.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["System Architecture"]
        SimThread["Simulation Thread"]
        ViewerThread["Viewer Thread"]
        SimEndpoint["Sim Endpoint"]
        ViewerEndpoint["Viewer Endpoint"]
    end

    subgraph CodeEntitySpace ["Code Entity Implementation"]
        VH["python/mujoco/experimental/studio/viewer_handle.py:ViewerHandle"] --> SE["python/mujoco/experimental/studio/endpoints.py:SimEndpoint"]
        SE --> VE["python/mujoco/experimental/studio/endpoints.py:ViewerEndpoint"]
        VE --> V["python/mujoco/experimental/studio/viewer_protocol.py:Viewer"]
    end

    SimThread --> VH
    ViewerThread --> V
    SE --- VE
```
*Diagram 1: Bridging architectural simulation/viewer separation to concrete code entities.*

Sources: `python/make_sdist.sh:1-87()`, `python/mujoco/studio/web/web_client.cc:1-1123()`

### Viewer Configuration and Lifecycle

The base class `viewer_protocol.Viewer` owns communication endpoints, plugin registries, and core visualization states. Configuration is specified via `ViewerConfig`:

- `ViewerConfig`: Defines window attributes (`title`, `width`, `height`), graphics mode (`gfx`), HTTP port (`http_port`), browser auto-launch (`open_browser`), and hot-reload behavior (`hot_reload`) [python/mujoco/make_sdist.sh:1-87]().
- `ViewerInitEvent`: Dispatched locally upon `Viewer` initialization to initialize viewer plugins (`plugin.ViewerPlugin`) [python/mujoco/make_sdist.sh:1-87]().

```mermaid
sequenceDiagram
    participant Sim as "Simulation Thread"
    participant SE as "SimEndpoint"
    participant VE as "ViewerEndpoint"
    participant Viewer as "Viewer.sync()"

    Note over Sim,Viewer: "Decoupled Asynchronous Streaming"
    Sim->>SE: "put(StateSnapshot)"
    SE-->>VE: "WebSocket / Queue Transfer"
    VE->>Viewer: "get() -> latest snapshot"
    Viewer->>Viewer: "Render Frame (Filament / ImGui)"
```
*Diagram 2: Data flow for latest-wins snapshot messaging.*

Sources: `python/mujoco/studio/web/web_client_remote_ui.cc:1-843()`, `python/mujoco/studio/web/web_client_session.h:1-254()`

### Message Types: Snapshot vs. Event

Messages derive from the base `Message` class and split into two delivery paradigms:
1. **`Snapshot`**: Latest-wins, droppable messages. Each new snapshot overwrites previous unread payloads of the same type. Used for high-frequency runtime data like `StateSnapshot` and `PerturbSnapshot`.
2. **`Event`**: Reliable, ordered, never-dropped messages queued in FIFO order. Used for discrete actions like `ExitEvent` or `KeyframeEvent`.

The utility function `messages.send_if_changes` avoids redundant messaging by comparing constructed message states before and after block execution.

Sources: `python/mujoco/studio/web/web_client_remote_ui.h:1-188()`, `python/mujoco/studio/web/web_client_session.h:1-254()`

---

## 2. Viewer App and Handle

Simulation-side interactions are governed by `ViewerHandle`, while UI layouts and standard interactive panels are encapsulated in `ViewerApp`.

### Simulation-Side Handle (`ViewerHandle`)

`ViewerHandle` runs on the simulation thread, wrapping `SimEndpoint` and managing simulation-side plugins (`SimPlugin`). 

- `SimInitEvent`: Dispatched locally on handle construction to populate `self.handle` across simulation plugins.
- **Context Management**: Implements `__enter__` and `__exit__` to cleanly broadcast termination reasons (such as unhandled exceptions via `messages.describe_exception`) to the viewer or browser upon block exit.

### Default UI Application (`ViewerApp`)

`ViewerApp` serves as the default GUI and UX provider implemented as a viewer-side plugin (`plugin.ViewerPlugin`). It provides integration with Python's logging and warnings through specialized components:
- `_StudioLogHandler`: Directs Python log records across threads directly into the Studio Console widget.
- `_ConsoleHooks`: Intercepts `warnings.showwarning`, `threading.excepthook`, and `sys.excepthook` to surface unhandled exceptions and warnings inside the Studio Console.
- `install_console_hooks()`: Registers logging hooks and activates targeted warnings filters for MuJoCo compilation logs.

Sources: `studio/ux/gui.cc:1-172()`, `studio/ux/gui.h:1-261()`

---

## 3. Launch Modes: Native, Web, and Thread

Studio supports multiple execution and deployment launch modes managed via CLI flags and their respective launchers (`launch_native.py`, `launch_web.py`, `launch_thread.py`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Launch Routing Architecture"]
        CLI["python/mujoco/experimental/studio/viewer.py:main"]
        NativeLauncher["launch_native.py"]
        WebLauncher["launch_web.py"]
        ThreadLauncher["launch_thread.py"]
    end

    subgraph CodeEntitySpace ["Runtime Launch Entities"]
        CLI -->|"gfx='opengl'"| NativeLauncher
        CLI -->|"gfx='web'"| WebLauncher
        CLI -->|"Default / Python API"| ThreadLauncher
        NativeLauncher --> NV["python/mujoco/experimental/studio/native_viewer.py:NativeViewer"]
        WebLauncher --> WV["python/mujoco/experimental/studio/web_viewer.py:WebViewer"]
        ThreadLauncher --> TV["python/mujoco/experimental/studio/endpoints.py:ThreadedViewer"]
    end
```
*Diagram 3: Launch mode routing from CLI arguments to execution backends, bridging concepts to code entities.*

Sources: `python/make_sdist.sh:1-87()`, `python/MANIFEST.in:1-9()`

### Native Mode (`NativeViewer`)
- Uses `native_viewer.py` and C++ bindings (`native_viewer_cc.cc`).
- Instantiates a `window.Window` object and leverages Google Filament via `mjrf.Context` and `renderer.Renderer`.
- Integrates Dear ImGui (`ImguiBridge`) and ImPlot contexts for immediate-mode GUI and interactive time-series charting.

### Web Mode (`WebViewer`)
- Implemented in `web_viewer.py`.
- Streams UI state and simulation states to a web browser using WebSocket proxies.
- Encapsulates headless ImGui contexts (`headless_ui.cc`) and NetImgui binary packet transmission for remote rendering.

### Threaded Mode (`launch_thread.py`)
- Runs the viewer and simulation loops inside separate threads within the same Python interpreter process using in-memory queues (`endpoints.py`).

Sources: `python/mujoco/studio/web/web_client.cc:1-1123()`, `python/mujoco/studio/web/web_client_remote_ui.cc:1-843()`

---

## 4. Web Server and NetImgui Remote UI Infrastructure

When running in web mode (`gfx='web'`), Studio launches an embedded web server (`web_server.py`) that serves the static web client assets, models, and WebSocket streams.

### Web Server Architecture (`web_server.py`)
- **HTTP Endpoint**: Serves static HTML/WASM assets (`index.html`, `web_client.wasm`, `web_client.js`) and model files over HTTP.
- **WebSocket `/ui`**: Acts as a NetImgui proxy endpoint. It streams remote Dear ImGui draw data packets between the headless simulation process and the browser client.
- **WebSocket `/state`**: Streams compact binary `StatePayload` views containing simulation states (`qpos`, `qvel`, time) and user-injected render geoms (`extra_geoms`) with latest-wins drop semantics.

### Emscripten WASM Browser Client (`web_client.cc`)
- Written in C++ targeting Emscripten (`__EMSCRIPTEN__`) [python/mujoco/studio/web/web_client.cc:19-64]().
- **`App` Structure**: Manages the WebAssembly window, Filament renderer (`mujoco::Renderer`), `ModelHolder`, `ModelScene`, and `ImguiBridge` [python/mujoco/studio/web/web_client.cc:123-160]().
- **Spectator Camera Modes**: Supports local camera control via orbit (`kSpecCamTumble`), WASD fly mode (`kSpecCamWasd`), or controller state mirroring (`kSpecCamFollow`) [python/mujoco/studio/web/web_client.cc:85-89]().
- **Performance Optimization**: Wraps `glGetError()` as a no-op via linker flags (`-Wl,--wrap=glGetError`) to eliminate synchronous GPU pipeline flushes across the JS-WASM boundary in WebGL [python/mujoco/studio/web/web_client.cc:66-71]().

Sources: `python/mujoco/studio/web/web_client.cc:1-1123()`, `python/mujoco/studio/web/web_client_remote_ui.h:1-188()`, `python/mujoco/studio/web/web_client_session.h:1-254()`

---

