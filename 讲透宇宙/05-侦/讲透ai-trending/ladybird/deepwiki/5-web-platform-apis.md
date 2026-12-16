<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · page 5 Web Platform APIs · fetched 2026-12-07 -->

# Web Platform APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibJS/Rust/src/api.rs](Libraries/LibJS/Rust/src/api.rs)
- [Libraries/LibJS/Rust/src/gc/embedder_cell.rs](Libraries/LibJS/Rust/src/gc/embedder_cell.rs)
- [Libraries/LibWeb/Bindings/Rust/src/bindings/conversions.rs](Libraries/LibWeb/Bindings/Rust/src/bindings/conversions.rs)
- [Libraries/LibWeb/Bindings/Rust/src/bindings/event_target.rs](Libraries/LibWeb/Bindings/Rust/src/bindings/event_target.rs)
- [Libraries/LibWeb/Bindings/Rust/src/bindings/interface.rs](Libraries/LibWeb/Bindings/Rust/src/bindings/interface.rs)
- [Libraries/LibWeb/Bindings/Rust/src/bindings/mod.rs](Libraries/LibWeb/Bindings/Rust/src/bindings/mod.rs)
- [Libraries/LibWeb/Bindings/Rust/src/bindings/promise.rs](Libraries/LibWeb/Bindings/Rust/src/bindings/promise.rs)
- [Libraries/LibWeb/Bindings/Rust/src/bindings/services.rs](Libraries/LibWeb/Bindings/Rust/src/bindings/services.rs)
- [Libraries/LibWeb/Bindings/Rust/src/dom/event.rs](Libraries/LibWeb/Bindings/Rust/src/dom/event.rs)
- [Libraries/LibWeb/Bindings/Rust/src/html/broadcast_channel.rs](Libraries/LibWeb/Bindings/Rust/src/html/broadcast_channel.rs)
- [Libraries/LibWeb/Bindings/Rust/src/html/message_port.rs](Libraries/LibWeb/Bindings/Rust/src/html/message_port.rs)
- [Libraries/LibWeb/Bindings/Rust/src/html/window.rs](Libraries/LibWeb/Bindings/Rust/src/html/window.rs)
- [Libraries/LibWeb/Bindings/Rust/src/lib.rs](Libraries/LibWeb/Bindings/Rust/src/lib.rs)
- [Libraries/LibWeb/Bindings/RustBindingsServices.cpp](Libraries/LibWeb/Bindings/RustBindingsServices.cpp)
- [Libraries/LibWeb/Bindings/RustEventTarget.cpp](Libraries/LibWeb/Bindings/RustEventTarget.cpp)
- [Libraries/LibWeb/Bindings/RustEventTarget.h](Libraries/LibWeb/Bindings/RustEventTarget.h)
- [Libraries/LibWeb/CMakeLists.txt](Libraries/LibWeb/CMakeLists.txt)
- [Libraries/LibWeb/DOM/ElementFactory.cpp](Libraries/LibWeb/DOM/ElementFactory.cpp)
- [Libraries/LibWeb/DOM/EventHandler.idl](Libraries/LibWeb/DOM/EventHandler.idl)
- [Libraries/LibWeb/Forward.h](Libraries/LibWeb/Forward.h)
- [Libraries/LibWeb/HTML/AttributeNames.h](Libraries/LibWeb/HTML/AttributeNames.h)
- [Libraries/LibWeb/HTML/EventNames.h](Libraries/LibWeb/HTML/EventNames.h)
- [Libraries/LibWeb/HTML/GlobalEventHandlers.h](Libraries/LibWeb/HTML/GlobalEventHandlers.h)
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
- [Meta/Generators/libweb_bindings/rust_bindings.py](Meta/Generators/libweb_bindings/rust_bindings.py)
- [Meta/Generators/libweb_bindings/rust_members.py](Meta/Generators/libweb_bindings/rust_members.py)
- [Meta/Generators/libweb_bindings/rust_to_idl_value.py](Meta/Generators/libweb_bindings/rust_to_idl_value.py)
- [Meta/Generators/libweb_bindings/rust_to_js_value.py](Meta/Generators/libweb_bindings/rust_to_js_value.py)
- [Meta/Generators/libweb_bindings/rust_types.py](Meta/Generators/libweb_bindings/rust_types.py)
- [Meta/Generators/libweb_bindings/rust_usage.py](Meta/Generators/libweb_bindings/rust_usage.py)
- [Meta/Linters/check_libweb_realm_mentions.py](Meta/Linters/check_libweb_realm_mentions.py)
- [Services/WebContent/Worker/WorkerHost.cpp](Services/WebContent/Worker/WorkerHost.cpp)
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

</details>



## Purpose and scope

This page surveys the Web API surface implemented in `LibWeb` beyond core rendering. It covers the bindings that expose APIs to JavaScript and the API families that connect web content to browser services and platform facilities. The implementation spans C++ and Rust: `LibWeb` includes C++ API components, while its Rust bindings crate contains Rust implementations and generated bindings that use the LibJS runtime. [Libraries/LibWeb/CMakeLists.txt:13-25](), [Libraries/LibWeb/Bindings/Rust/src/lib.rs:7-14]()

The topics below are grouped by their role in that surface. For implementation details, see the linked child pages.

**API surface and code entities**

```mermaid
flowchart LR
    WebAPIs["Web platform APIs"] --> Bindings["Bindings::PlatformObject and Bindings::Wrappable"]
    WebAPIs --> Fetch["Web::Fetch"]
    WebAPIs --> Crypto["Web::Crypto"]
    WebAPIs --> CSP["Web::ContentSecurityPolicy"]
    WebAPIs --> Media["Web::MediaCapture"]
    WebAPIs --> Graphics["Web::SVG and WebGL"]
    WebAPIs --> Storage["Web::StorageAPI"]
    WebAPIs --> Automation["Web::WebDriver"]
```

Sources: [Libraries/LibWeb/CMakeLists.txt:13-25](), [Libraries/LibWeb/Forward.h:169-174](), [Libraries/LibWeb/Forward.h:218-250](), [Libraries/LibWeb/Forward.h:116-167](), [Meta/Linters/check_libweb_realm_mentions.py:80-90](), [Meta/Linters/check_libweb_realm_mentions.py:103-130]()

**Rust implementation and bindings at a glance**

```mermaid
flowchart TB
    IDL["WebIDL definitions"] --> Generator["Meta/Generators/libweb_bindings/rust_bindings.py"]
    Generator --> Generated["Bindings/RustBindings.rs"]
    Generated --> Implementations["Libraries/LibWeb/Bindings/Rust/src/lib.rs"]
    Implementations --> JSAPI["Libraries/LibJS/Rust/src/api.rs"]
    CPP["LibWeb C++ bindings"] --> Services["Bindings/RustBindingsServices.cpp"]
    Services --> JSAPI
```

Sources: [Meta/Generators/libweb_bindings/rust_bindings.py:5-12](), [Libraries/LibWeb/Bindings/Rust/src/lib.rs:7-14](), [Libraries/LibJS/Rust/src/api.rs:7-10](), [Libraries/LibWeb/Bindings/RustBindingsServices.cpp:45-59]()

---

## 5.1. WebIDL Bindings System

WebIDL bindings connect JavaScript-visible interfaces to implementation code. The Python generator for Rust-implemented interfaces emits bindings for interface objects, constructors, attributes, and operations; it also handles overload resolution and conversions between JavaScript values and IDL values. C++ bindings still create interface and prototype objects, and can call Rust bindings for Rust-implemented interfaces or members. [Meta/Generators/libweb_bindings/rust_bindings.py:5-20](), [Meta/Generators/libweb_bindings/rust_members.py:5-8](), [Meta/Generators/libweb_bindings/rust_to_idl_value.py:5-8]()

At runtime, Rust interface implementations are stored in GC-managed cells and exposed through platform-object wrappers. C++ provides services for wrapper creation and other runtime interactions, while the Rust bindings use the LibJS embedding API. For details, see [WebIDL Bindings System](#5.1). [Libraries/LibWeb/Bindings/Rust/src/bindings/interface.rs:7-16](), [Libraries/LibWeb/Bindings/RustBindingsServices.cpp:45-59](), [Libraries/LibJS/Rust/src/api.rs:7-10]()

Sources:
- [Meta/Generators/libweb_bindings/rust_bindings.py:5-20]()
- [Meta/Generators/libweb_bindings/rust_members.py:5-8]()
- [Meta/Generators/libweb_bindings/rust_to_idl_value.py:5-8]()
- [Libraries/LibWeb/Bindings/Rust/src/bindings/interface.rs:7-16]()
- [Libraries/LibWeb/Bindings/RustBindingsServices.cpp:45-59]()
- [Libraries/LibJS/Rust/src/api.rs:7-10]()

## 5.2. Networking, Fetch and Caching

Networking APIs include the Fetch family, represented in `LibWeb` by a `Web::Fetch` namespace and Fetch engine types such as `FetchBodyDeliveryGate`, `FetchByteChannel`, and `WholeBodyTransport`. The Rust bindings crate also includes a Fetch module. For details on request dispatch, caching, and related network APIs, see [Networking, Fetch and Caching](#5.2). [Libraries/LibWeb/Forward.h:32-46](), [Libraries/LibWeb/Bindings/Rust/src/lib.rs:168-170]()

Sources:
- [Libraries/LibWeb/Forward.h:32-46]()
- [Libraries/LibWeb/Bindings/Rust/src/lib.rs:168-170]()

## 5.3. Media Playback and Capture

The API surface includes media-capture types such as `MediaStream` and `MediaStreamTrack`, and LibWeb’s C++ build includes audio-related bindings components. The Rust bindings crate also organizes modules for media APIs. For details on playback, capture, and their associated services, see [Media Playback and Capture](#5.3). [Libraries/LibWeb/Forward.h:169-174](), [Libraries/LibWeb/CMakeLists.txt:13-16](), [Libraries/LibWeb/Bindings/Rust/src/lib.rs:7-14]()

Sources:
- [Libraries/LibWeb/Forward.h:169-174]()
- [Libraries/LibWeb/CMakeLists.txt:13-16]()
- [Libraries/LibWeb/Bindings/Rust/src/lib.rs:7-14]()

## 5.4. Canvas, SVG and Graphics APIs

Graphics-related API types in LibWeb include canvas enums, offscreen rendering context identifiers, and WebGL-related types. SVG also has dedicated element implementations, including `SVGAnimationElement`. These APIs connect web-facing graphics interfaces with rendering and presentation; their implementations are covered in [Canvas, SVG and Graphics APIs](#5.4). [Libraries/LibWeb/Forward.h:129-148](), [Libraries/LibWeb/SVG/SVGAnimationElement.cpp]()

Sources:
- [Libraries/LibWeb/Forward.h:129-148]()
- [Libraries/LibWeb/SVG/SVGAnimationElement.cpp]()

## 5.5. Web Crypto and Security APIs

`LibWeb` exposes crypto types including `Crypto`, `CryptoKey`, and `SubtleCrypto`, and its build includes C++ crypto components. Security-related API areas include Content Security Policy, represented by `Policy`, `PolicyList`, and `Violation`. For details on cryptographic operations and security checks, see [Web Crypto and Security APIs](#5.5). [Libraries/LibWeb/Forward.h:218-250](), [Libraries/LibWeb/CMakeLists.txt:34-47](), [Libraries/LibWeb/CMakeLists.txt:51-52]()

Sources:
- [Libraries/LibWeb/Forward.h:218-250]()
- [Libraries/LibWeb/CMakeLists.txt:34-47]()
- [Libraries/LibWeb/CMakeLists.txt:51-52]()

## 5.6. WebDriver and DevTools

The repository’s API surface includes a `WebDriver` component, and LibWeb’s Rust bindings include a WebDriver-related realm audit entry. This page treats automation and inspection as adjacent API concerns; for details on automation connections and developer tooling, see [WebDriver and DevTools](#5.6). [Meta/Linters/check_libweb_realm_mentions.py:128-129]()

Sources:
- [Meta/Linters/check_libweb_realm_mentions.py:128-129]()

---

