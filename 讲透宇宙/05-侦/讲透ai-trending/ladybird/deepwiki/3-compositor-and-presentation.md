<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · page 3 Compositor and Presentation · fetched 2026-12-07 -->

# Compositor and Presentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibCompositing/CMakeLists.txt](Libraries/LibCompositing/CMakeLists.txt)
- [Libraries/LibCompositing/Forward.h](Libraries/LibCompositing/Forward.h)
- [Libraries/LibCompositing/Rust/src/display_list/canvas_2d_recorder.rs](Libraries/LibCompositing/Rust/src/display_list/canvas_2d_recorder.rs)
- [Libraries/LibGfx/D3DSharedTexture.h](Libraries/LibGfx/D3DSharedTexture.h)
- [Libraries/LibWeb/Bindings/Rust/src/canvas_2d/host.rs](Libraries/LibWeb/Bindings/Rust/src/canvas_2d/host.rs)
- [Libraries/LibWeb/Compositor/CompositorConnection.cpp](Libraries/LibWeb/Compositor/CompositorConnection.cpp)
- [Libraries/LibWeb/Compositor/CompositorConnection.h](Libraries/LibWeb/Compositor/CompositorConnection.h)
- [Libraries/LibWeb/Compositor/CompositorHost.cpp](Libraries/LibWeb/Compositor/CompositorHost.cpp)
- [Libraries/LibWeb/Compositor/CompositorHost.h](Libraries/LibWeb/Compositor/CompositorHost.h)
- [Services/Compositor/CMakeLists.txt](Services/Compositor/CMakeLists.txt)
- [Services/Compositor/CanvasHost.cpp](Services/Compositor/CanvasHost.cpp)
- [Services/Compositor/CanvasHost.h](Services/Compositor/CanvasHost.h)
- [Services/Compositor/CanvasSurfaceRegistry.h](Services/Compositor/CanvasSurfaceRegistry.h)
- [Services/Compositor/CompositorState.cpp](Services/Compositor/CompositorState.cpp)
- [Services/Compositor/CompositorState.h](Services/Compositor/CompositorState.h)
- [Services/Compositor/CompositorWebContentClient.ipc](Services/Compositor/CompositorWebContentClient.ipc)
- [Services/Compositor/CompositorWebContentServer.ipc](Services/Compositor/CompositorWebContentServer.ipc)
- [Services/Compositor/ConnectionFromWebContent.cpp](Services/Compositor/ConnectionFromWebContent.cpp)
- [Services/Compositor/ConnectionFromWebContent.h](Services/Compositor/ConnectionFromWebContent.h)
- [Services/Compositor/OpenGLContext.cpp](Services/Compositor/OpenGLContext.cpp)
- [Services/Compositor/OpenGLContext.h](Services/Compositor/OpenGLContext.h)
- [Services/Compositor/PresentableSurface.cpp](Services/Compositor/PresentableSurface.cpp)
- [Services/Compositor/PresentableSurface.h](Services/Compositor/PresentableSurface.h)
- [Services/Compositor/main.cpp](Services/Compositor/main.cpp)
- [Tests/Compositor/CMakeLists.txt](Tests/Compositor/CMakeLists.txt)
- [Tests/LibCompositing/CMakeLists.txt](Tests/LibCompositing/CMakeLists.txt)
- [Tests/LibWeb/Text/expected/WebGL/vertex-buffer-name-reused-after-other-context-destroyed.txt](Tests/LibWeb/Text/expected/WebGL/vertex-buffer-name-reused-after-other-context-destroyed.txt)
- [Tests/LibWeb/Text/input/WebGL/vertex-buffer-name-reused-after-other-context-destroyed.html](Tests/LibWeb/Text/input/WebGL/vertex-buffer-name-reused-after-other-context-destroyed.html)

</details>



This page provides a high-level overview of the Compositor service: how WebContent publishes rendering state, how compositor contexts are associated with presentations, and how rasterization and input handling fit into the rendering pipeline. Detailed descriptions are on the child pages [Compositor Service and Frame Pipeline](#3.1) and [Async Scrolling and Input Routing](#3.2).

Sources: [Services/Compositor/CompositorState.h:76-123](), [Services/Compositor/CompositorWebContentServer.ipc:45-58](), [Libraries/LibWeb/Compositor/CompositorConnection.h:89-104]()

---

## 3. Architecture and Data Flow

WebContent and the Compositor communicate through generated IPC endpoints. On the WebContent side, `CompositorConnection` sends compositor operations; on the service side, `ConnectionFromWebContent` receives them and connects the WebContent client to `CompositorState`. WebContent publishes display lists, visual context trees, scroll state, and optional layer plans through update messages. The compositor can associate contexts with parent contexts and bind root contexts to presentations. [Libraries/LibWeb/Compositor/CompositorConnection.h:50-63](), [Services/Compositor/ConnectionFromWebContent.h:29-31](), [Services/Compositor/CompositorWebContentServer.ipc:37-58](), [Services/Compositor/CompositorState.h:100-117]()

**Diagram: WebContent publication and compositor context management**

```mermaid
graph TD
  subgraph WebContent ["WebContent"]
    connection["Web::CompositorConnection"]
    host["Web::CompositorHost"]
    connection --> host
  end
  subgraph Service ["Compositor service"]
    endpoint["ConnectionFromWebContent"]
    state["CompositorState"]
    core["CompositorCore"]
    endpoint --> state
    state --> core
  end
  ipc["CompositorWebContentServer.ipc"]
  connection --> ipc
  ipc --> endpoint
  state -->|"registers clients and contexts"| contexts["Web::CompositorContextId"]
  state -->|"binds contexts to"| presentation["CompositorStateClient presentation"]
```

Sources: [Libraries/LibWeb/Compositor/CompositorConnection.h:50-63](), [Services/Compositor/ConnectionFromWebContent.h:29-31](), [Services/Compositor/CompositorWebContentServer.ipc:37-58](), [Services/Compositor/CompositorState.h:76-117]()

The service’s build configuration includes `CompositorState.cpp`, `DisplayListPlayerSkia.cpp`, and the Rust `compositor_core` crate. `CompositorState` is constructed with a Skia backend context and forwards incoming messages to its compositor core. These are the main code-level pieces connecting published rendering state to rasterization; backend and presentation details belong on the frame-pipeline child page. [Services/Compositor/CompositorState.cpp:37-75](), [Services/Compositor/CMakeLists.txt:1-45](), [Services/Compositor/CMakeLists.txt:61-65]()

**Diagram: Code entities in the rasterization path**

```mermaid
graph LR
  update["CompositorWebContentServer.ipc update_display_list"]
  connection["ConnectionFromWebContent"]
  state["CompositorState"]
  core["CompositorCore"]
  player["DisplayListPlayerSkia"]
  skia["Skia backend"]
  update --> connection
  connection --> state
  state --> core
  core --> player
  player --> skia
```

Sources: [Services/Compositor/CompositorWebContentServer.ipc:51-58](), [Services/Compositor/ConnectionFromWebContent.h:65-80](), [Services/Compositor/CompositorState.cpp:37-75](), [Services/Compositor/CMakeLists.txt:1-18](), [Services/Compositor/CMakeLists.txt:61-65]()

---

## 3.1 Compositor Service and Frame Pipeline

`CompositorState` registers WebContent clients and presentation clients, manages compositor contexts, and binds contexts to presentations. The WebContent IPC includes updates for display lists, visual context trees, scroll state, and layer plans. The service build includes `DisplayListPlayerSkia` and Skia-related implementation files, while `CompositorState` receives a `SkiaBackendContext`. [Services/Compositor/CompositorState.h:76-123](), [Services/Compositor/CompositorState.cpp:37-75](), [Services/Compositor/CompositorWebContentServer.ipc:51-58](), [Services/Compositor/CMakeLists.txt:1-18]()

`CompositorHost` provides WebContent-side context and canvas operations, and `CompositorConnection` bridges those operations to the Compositor. The frame-pipeline child page covers the details of resources, backing stores, video, backends, presentation, and the WebContent paint stage. For details, see [Compositor Service and Frame Pipeline](#3.1). [Libraries/LibWeb/Compositor/CompositorHost.h:78-109](), [Libraries/LibWeb/Compositor/CompositorConnection.h:59-88]()

Sources: [Services/Compositor/CompositorState.h:76-123](), [Services/Compositor/CompositorState.cpp:37-75](), [Services/Compositor/CompositorWebContentServer.ipc:51-58](), [Services/Compositor/CMakeLists.txt:1-18](), [Libraries/LibWeb/Compositor/CompositorHost.h:78-109](), [Libraries/LibWeb/Compositor/CompositorConnection.h:59-88]()

---

## 3.2 Async Scrolling and Input Routing

The WebContent compositor API exposes operations for sending wheel events to the compositor, letting a wheel step through, canceling a wheel gesture, and retrieving pending asynchronous scroll updates. It also exposes callbacks for mouse, key, and pinch events. These interfaces provide the boundary between compositor-side input handling and WebContent; the routing rules and main-thread hit testing are covered in the child page. [Libraries/LibWeb/Compositor/CompositorConnection.h:91-100](), [Libraries/LibWeb/Compositor/CompositorConnection.h:114-119]()

**Diagram: Input routing interfaces**

```mermaid
graph TD
  input["Wheel event"]
  handle["CompositorContextHandle"]
  host["CompositorHost"]
  connection["CompositorConnection"]
  compositor["Compositor service"]
  callback["WebContent input callbacks"]
  input --> handle
  handle -->|"take_wheel_event_from_main_thread"| host
  host --> connection
  connection -->|"wheel_event / wheel_event_let_through"| compositor
  compositor --> callback
```

Sources: [Libraries/LibWeb/Compositor/CompositorHost.h:78-104](), [Libraries/LibWeb/Compositor/CompositorHost.cpp:56-68](), [Libraries/LibWeb/Compositor/CompositorConnection.h:89-100](), [Libraries/LibWeb/Compositor/CompositorConnection.h:114-119]()

For details on `AsyncScrollTree`, wheel gesture routing and latching, scroll state, and main-thread hit testing, see [Async Scrolling and Input Routing](#3.2). [Libraries/LibWeb/Compositor/CompositorConnection.h:89-100]()

---

