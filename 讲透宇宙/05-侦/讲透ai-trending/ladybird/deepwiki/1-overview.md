<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Documentation/AdvancedBuildInstructions.md](Documentation/AdvancedBuildInstructions.md)
- [Libraries/LibGC/CrossHeapMember.h](Libraries/LibGC/CrossHeapMember.h)
- [Libraries/LibGC/Ptr.h](Libraries/LibGC/Ptr.h)
- [Libraries/LibGC/Root.h](Libraries/LibGC/Root.h)
- [Libraries/LibGC/WeakHashMap.h](Libraries/LibGC/WeakHashMap.h)
- [Libraries/LibJS/Rust/CMakeLists.txt](Libraries/LibJS/Rust/CMakeLists.txt)
- [Libraries/LibWeb/Bindings/Rust/src/lib.rs](Libraries/LibWeb/Bindings/Rust/src/lib.rs)
- [Libraries/LibWeb/CMakeLists.txt](Libraries/LibWeb/CMakeLists.txt)
- [Libraries/LibWeb/DOM/ElementFactory.cpp](Libraries/LibWeb/DOM/ElementFactory.cpp)
- [Libraries/LibWeb/DOM/EventHandler.idl](Libraries/LibWeb/DOM/EventHandler.idl)
- [Libraries/LibWeb/Forward.h](Libraries/LibWeb/Forward.h)
- [Libraries/LibWeb/HTML/AttributeNames.h](Libraries/LibWeb/HTML/AttributeNames.h)
- [Libraries/LibWeb/HTML/EventNames.h](Libraries/LibWeb/HTML/EventNames.h)
- [Libraries/LibWeb/HTML/GlobalEventHandlers.h](Libraries/LibWeb/HTML/GlobalEventHandlers.h)
- [Libraries/LibWeb/Page/Page.cpp](Libraries/LibWeb/Page/Page.cpp)
- [Libraries/LibWeb/Page/Page.h](Libraries/LibWeb/Page/Page.h)
- [Libraries/LibWeb/SVG/AttributeNames.h](Libraries/LibWeb/SVG/AttributeNames.h)
- [Libraries/LibWeb/SVG/SVGAnimateElement.cpp](Libraries/LibWeb/SVG/SVGAnimateElement.cpp)
- [Libraries/LibWeb/SVG/SVGAnimateElement.h](Libraries/LibWeb/SVG/SVGAnimateElement.h)
- [Libraries/LibWeb/SVG/SVGAnimateElement.idl](Libraries/LibWeb/SVG/SVGAnimateElement.idl)
- [Libraries/LibWeb/SVG/SVGAnimationElement.cpp](Libraries/LibWeb/SVG/SVGAnimationElement.cpp)
- [Libraries/LibWeb/SVG/SVGAnimationElement.h](Libraries/LibWeb/SVG/SVGAnimationElement.h)
- [Libraries/LibWeb/SVG/SVGAnimationElement.idl](Libraries/LibWeb/SVG/SVGAnimationElement.idl)
- [Libraries/LibWeb/SVG/SVGSetElement.cpp](Libraries/LibWeb/SVG/SVGSetElement.cpp)
- [Libraries/LibWeb/SVG/SVGSetElement.h](Libraries/LibWeb/SVG/SVGSetElement.h)
- [Libraries/LibWeb/SVG/SVGSetElement.idl](Libraries/LibWeb/SVG/SVGSetElement.idl)
- [Libraries/LibWeb/SVG/TagNames.h](Libraries/LibWeb/SVG/TagNames.h)
- [Libraries/LibWeb/idl_files.cmake](Libraries/LibWeb/idl_files.cmake)
- [Libraries/LibWebView/Application.cpp](Libraries/LibWebView/Application.cpp)
- [Libraries/LibWebView/Application.h](Libraries/LibWebView/Application.h)
- [Libraries/LibWebView/ApplyHistoryStep.cpp](Libraries/LibWebView/ApplyHistoryStep.cpp)
- [Libraries/LibWebView/ApplyHistoryStep.h](Libraries/LibWebView/ApplyHistoryStep.h)
- [Libraries/LibWebView/CanonicalNavigable.cpp](Libraries/LibWebView/CanonicalNavigable.cpp)
- [Libraries/LibWebView/CanonicalNavigable.h](Libraries/LibWebView/CanonicalNavigable.h)
- [Libraries/LibWebView/CanonicalTraversable.cpp](Libraries/LibWebView/CanonicalTraversable.cpp)
- [Libraries/LibWebView/CanonicalTraversable.h](Libraries/LibWebView/CanonicalTraversable.h)
- [Libraries/LibWebView/SessionHistory.cpp](Libraries/LibWebView/SessionHistory.cpp)
- [Libraries/LibWebView/SessionHistory.h](Libraries/LibWebView/SessionHistory.h)
- [Libraries/LibWebView/ViewImplementation.cpp](Libraries/LibWebView/ViewImplementation.cpp)
- [Libraries/LibWebView/ViewImplementation.h](Libraries/LibWebView/ViewImplementation.h)
- [Libraries/LibWebView/WebContentClient.cpp](Libraries/LibWebView/WebContentClient.cpp)
- [Libraries/LibWebView/WebContentClient.h](Libraries/LibWebView/WebContentClient.h)
- [Libraries/LibWebView/WebContentPage.cpp](Libraries/LibWebView/WebContentPage.cpp)
- [Libraries/LibWebView/WebContentPage.h](Libraries/LibWebView/WebContentPage.h)
- [Meta/CMake/check_skia_confinement.cmake](Meta/CMake/check_skia_confinement.cmake)
- [Meta/CMake/cmake_options.cmake](Meta/CMake/cmake_options.cmake)
- [Meta/CMake/compile_options.cmake](Meta/CMake/compile_options.cmake)
- [Meta/CMake/cpack_package_format.cmake](Meta/CMake/cpack_package_format.cmake)
- [Meta/CMake/cpack_project_config.cmake](Meta/CMake/cpack_project_config.cmake)
- [Meta/CMake/environment.cmake](Meta/CMake/environment.cmake)
- [Meta/CMake/flatpak/angle/angle-install.sh](Meta/CMake/flatpak/angle/angle-install.sh)
- [Meta/CMake/ladybird_helper_processes.cmake](Meta/CMake/ladybird_helper_processes.cmake)
- [Meta/CMake/lgpl-libraries.txt](Meta/CMake/lgpl-libraries.txt)
- [Meta/CMake/licenses.cmake](Meta/CMake/licenses.cmake)
- [Meta/CMake/packaging.cmake](Meta/CMake/packaging.cmake)
- [Meta/CMake/presets/CMakeBasePresets.json](Meta/CMake/presets/CMakeBasePresets.json)
- [Meta/CMake/presets/CMakeUnixPresets.json](Meta/CMake/presets/CMakeUnixPresets.json)
- [Meta/CMake/rust_crate.cmake](Meta/CMake/rust_crate.cmake)
- [Meta/CMake/sanitizers.cmake](Meta/CMake/sanitizers.cmake)
- [Meta/CMake/setup_ccache.cmake](Meta/CMake/setup_ccache.cmake)
- [Meta/CMake/utils.cmake](Meta/CMake/utils.cmake)
- [Meta/CMake/vcpkg/distribution-triplets/distribution.cmake](Meta/CMake/vcpkg/distribution-triplets/distribution.cmake)
- [Meta/Fuzzers/README.md](Meta/Fuzzers/README.md)
- [Meta/Linters/check_libweb_realm_mentions.py](Meta/Linters/check_libweb_realm_mentions.py)
- [Meta/Utils/vcpkg_deps.py](Meta/Utils/vcpkg_deps.py)
- [Meta/generate-licenses.py](Meta/generate-licenses.py)
- [Meta/ladybird.py](Meta/ladybird.py)
- [Services/WebContent/ConnectionFromClient.cpp](Services/WebContent/ConnectionFromClient.cpp)
- [Services/WebContent/ConnectionFromClient.h](Services/WebContent/ConnectionFromClient.h)
- [Services/WebContent/PageClient.cpp](Services/WebContent/PageClient.cpp)
- [Services/WebContent/PageClient.h](Services/WebContent/PageClient.h)
- [Services/WebContent/WebContentClient.ipc](Services/WebContent/WebContentClient.ipc)
- [Services/WebContent/WebContentServer.ipc](Services/WebContent/WebContentServer.ipc)
- [Tests/CMakeLists.txt](Tests/CMakeLists.txt)
- [Tests/LibWeb/CMakeLists.txt](Tests/LibWeb/CMakeLists.txt)
- [Tests/LibWeb/Crash/Editing/selectstart-listener-shortens-the-text.html](Tests/LibWeb/Crash/Editing/selectstart-listener-shortens-the-text.html)
- [Tests/LibWeb/Text/expected/SVG/animate-element-values.txt](Tests/LibWeb/Text/expected/SVG/animate-element-values.txt)
- [Tests/LibWeb/Text/expected/SVG/animation-element-begin-and-dom-methods.txt](Tests/LibWeb/Text/expected/SVG/animation-element-begin-and-dom-methods.txt)
- [Tests/LibWeb/Text/expected/SVG/animation-element-event-handlers.txt](Tests/LibWeb/Text/expected/SVG/animation-element-event-handlers.txt)
- [Tests/LibWeb/Text/expected/all-window-properties.txt](Tests/LibWeb/Text/expected/all-window-properties.txt)
- [Tests/LibWeb/Text/expected/selectstart-event-on-mouse-selection.txt](Tests/LibWeb/Text/expected/selectstart-event-on-mouse-selection.txt)
- [Tests/LibWeb/Text/expected/wpt-import/svg/idlharness.window.txt](Tests/LibWeb/Text/expected/wpt-import/svg/idlharness.window.txt)
- [Tests/LibWeb/Text/input/SVG/animation-element-begin-and-dom-methods.html](Tests/LibWeb/Text/input/SVG/animation-element-begin-and-dom-methods.html)
- [Tests/LibWeb/Text/input/SVG/animation-element-event-handlers.html](Tests/LibWeb/Text/input/SVG/animation-element-event-handlers.html)
- [Tests/LibWeb/Text/input/SVG/set-element-dur-and-fill.html](Tests/LibWeb/Text/input/SVG/set-element-dur-and-fill.html)
- [Tests/LibWeb/Text/input/selectstart-event-on-mouse-selection.html](Tests/LibWeb/Text/input/selectstart-event-on-mouse-selection.html)
- [Tests/LibWebView/TestCanonicalBrowsingContextGroup.cpp](Tests/LibWebView/TestCanonicalBrowsingContextGroup.cpp)
- [Tests/LibWebView/TestSessionHistory.cpp](Tests/LibWebView/TestSessionHistory.cpp)
- [Tests/WebContent/CMakeLists.txt](Tests/WebContent/CMakeLists.txt)
- [Tests/WebContent/TestWorkerPageHost.cpp](Tests/WebContent/TestWorkerPageHost.cpp)
- [UI/CMakeLists.txt](UI/CMakeLists.txt)
- [UI/cmake/InstallRules.cmake](UI/cmake/InstallRules.cmake)
- [Utilities/CMakeLists.txt](Utilities/CMakeLists.txt)

</details>



## Purpose and scope

This page introduces Ladybird’s main engine and application components, and shows how the browser-facing `LibWebView` layer connects to page execution in `WebContent`. It is a parent page: see the child pages for details on process management, building and code generation, and the C++/Rust boundary. [Libraries/LibWebView/Application.h:85-109](), [Services/WebContent/ConnectionFromClient.cpp:122-129]()

Sources: [Libraries/LibWebView/Application.h:85-109](), [Services/WebContent/ConnectionFromClient.cpp:122-129]()

---

## Major Libraries and Services

Ladybird’s codebase separates browser-facing coordination from page execution. `LibWebView::Application` exposes browser-level services and manages access to components such as the request-server and image-decoder managers. In `WebContent`, `ConnectionFromClient` creates a `PageHost` and connects page execution to browser and compositor clients. [Libraries/LibWebView/Application.h:85-109](), [Libraries/LibWebView/Application.h:136-141](), [Services/WebContent/ConnectionFromClient.cpp:122-141]()

The table identifies the components in scope for this overview. The listed libraries and services are starting points for navigation, not a complete inventory of their responsibilities. `LibWeb`’s build source list shows its broad coverage of browser-engine subsystems, including CSS, DOM, and compositor integration. [Libraries/LibWeb/CMakeLists.txt:27-39](), [Libraries/LibWeb/CMakeLists.txt:53-75](), [Libraries/LibWeb/CMakeLists.txt:174-199]()

| Component type | Name | High-level place in the architecture |
|---|---|---|
| Library | `LibWeb` | Web engine, with CSS, DOM, and compositor-related code. [Libraries/LibWeb/CMakeLists.txt:27-39](), [Libraries/LibWeb/CMakeLists.txt:53-75](), [Libraries/LibWeb/CMakeLists.txt:174-199]() |
| Library | `LibJS` | JavaScript engine; used by `WebContent`. [Services/WebContent/ConnectionFromClient.cpp:33-39]() |
| Library | `LibWebView` | Browser/application-facing layer, including `WebView::Application` and `WebView::ViewImplementation`. [Libraries/LibWebView/Application.h:85-109](), [Libraries/LibWebView/ViewImplementation.h:134-148]() |
| Library | `LibGfx` | Graphics library referenced by the view and page-execution layers. [Libraries/LibWebView/ViewImplementation.h:33-38](), [Services/WebContent/ConnectionFromClient.cpp:28-33]() |
| Library | `LibMedia` | Media library referenced by page execution. [Services/WebContent/PageClient.cpp:16-29]() |
| Library | `LibCompositing` | Compositing library referenced by the browser-facing view layer. [Libraries/LibWebView/ViewImplementation.h:26-28]() |
| Service | `WebContent` | Hosts page execution; its client connection creates a `PageHost`. [Services/WebContent/ConnectionFromClient.cpp:122-129]() |
| Service | `Compositor` | A separate compositor connection is exposed to `WebContent`. [Services/WebContent/ConnectionFromClient.cpp:137-142]() |
| Service | `Hub` | Covered in [Multi-Process Architecture](#1.1). |
| Service | `RequestServer` | Browser application exposes request-server management and client access. [Libraries/LibWebView/Application.h:136-141]() |
| Service | `MediaServer` | Part of the service architecture; see [Multi-Process Architecture](#1.1). |
| Service | `WebWorker` | Worker-thread support is referenced by `WebContent` page execution. [Services/WebContent/ConnectionFromClient.cpp:154-176]() |

Sources: [Libraries/LibWeb/CMakeLists.txt:27-39](), [Libraries/LibWeb/CMakeLists.txt:53-75](), [Libraries/LibWeb/CMakeLists.txt:174-199](), [Libraries/LibWebView/Application.h:85-109](), [Libraries/LibWebView/Application.h:136-141](), [Libraries/LibWebView/ViewImplementation.h:26-38](), [Services/WebContent/ConnectionFromClient.cpp:28-39](), [Services/WebContent/ConnectionFromClient.cpp:122-142](), [Services/WebContent/ConnectionFromClient.cpp:154-176](), [Services/WebContent/PageClient.cpp:16-29]()

**Diagram: Browser-facing and page-execution code entities**

```mermaid
graph TD
    App["WebView::Application"] -->|"browser-level coordination"| View["WebView::ViewImplementation"]
    View -->|"associated page state"| Traversable["CanonicalTraversable"]
    Traversable -->|"hosts"| Page["WebContentPage"]
    Page -->|"page client connection"| Client["WebContent::ConnectionFromClient"]
    Client -->|"creates"| Host["PageHost"]
    Client -->|"uses"| Web["LibWeb"]
    Client -->|"uses"| JS["LibJS"]
    Client -->|"connects to"| Compositor["Web::Compositor::CompositorConnection"]
```

Sources: [Libraries/LibWebView/Application.h:85-109](), [Libraries/LibWebView/ViewImplementation.h:134-148](), [Libraries/LibWebView/CanonicalTraversable.cpp:34-39](), [Libraries/LibWebView/WebContentPage.cpp:163-199](), [Services/WebContent/ConnectionFromClient.cpp:122-142]()

**Diagram: Page identity from browser concepts to code entities**

```mermaid
graph LR
    Browser["Browser view"] -->|"represented by"| View["WebView::ViewImplementation"]
    Tab["Top-level tab"] -->|"represented by"| Traversable["CanonicalTraversable"]
    PageConcept["Page hosted for a tab"] -->|"represented by"| WebContentPage["WebContentPage"]
    Navigable["Navigable"] -->|"canonical form"| Canonical["CanonicalNavigable"]
    Canonical -->|"active document"| Document["CanonicalDocument"]
    WebContentPage -->|"references"| Traversable
```

Sources: [Libraries/LibWebView/ViewImplementation.cpp:89-103](), [Libraries/LibWebView/CanonicalTraversable.cpp:34-39](), [Libraries/LibWebView/CanonicalNavigable.cpp:33-61](), [Libraries/LibWebView/WebContentPage.cpp:163-199]()

---

## Architecture Overview: Multi-Process and Hybrid C++/Rust

The code exposes process and IPC boundaries between browser-side coordination and page execution: `WebContent::ConnectionFromClient` is an IPC connection, and `WebContent` can hold a connection to the compositor. The browser application also exposes request-server and image-decoder management. The complete process model and endpoints are covered in [Multi-Process Architecture](#1.1). [Services/WebContent/ConnectionFromClient.cpp:122-142](), [Libraries/LibWebView/Application.h:136-141]()

The codebase combines C++ components with Rust-backed parts; this overview does not assign specific subsystem ownership across the language boundary. For the crates, FFI conventions, and ownership model, see [C++/Rust Hybrid Architecture](#1.3). Build and generator details are covered in [Build System and Code Generation](#1.2). [Libraries/LibWeb/CMakeLists.txt:1-3](), [Libraries/LibWeb/CMakeLists.txt:108-128]()

Sources: [Services/WebContent/ConnectionFromClient.cpp:122-142](), [Libraries/LibWebView/Application.h:136-141](), [Libraries/LibWeb/CMakeLists.txt:1-3](), [Libraries/LibWeb/CMakeLists.txt:108-128]()

---

