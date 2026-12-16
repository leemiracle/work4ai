<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · page 2 Core Rendering Engine (LibWeb) · fetched 2026-12-07 -->

# Core Rendering Engine (LibWeb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Libraries/LibWeb/Bindings/Rust/src/lib.rs](Libraries/LibWeb/Bindings/Rust/src/lib.rs)
- [Libraries/LibWeb/CMakeLists.txt](Libraries/LibWeb/CMakeLists.txt)
- [Libraries/LibWeb/CSS/StyleEngineBridge.cpp](Libraries/LibWeb/CSS/StyleEngineBridge.cpp)
- [Libraries/LibWeb/CSS/StyleEngineBridge.h](Libraries/LibWeb/CSS/StyleEngineBridge.h)
- [Libraries/LibWeb/CSS/StyleEngineInput.cpp](Libraries/LibWeb/CSS/StyleEngineInput.cpp)
- [Libraries/LibWeb/CSS/StyleEngineInput.h](Libraries/LibWeb/CSS/StyleEngineInput.h)
- [Libraries/LibWeb/CSS/UpdateStyle.cpp](Libraries/LibWeb/CSS/UpdateStyle.cpp)
- [Libraries/LibWeb/DOM/Element.cpp](Libraries/LibWeb/DOM/Element.cpp)
- [Libraries/LibWeb/DOM/Element.h](Libraries/LibWeb/DOM/Element.h)
- [Libraries/LibWeb/DOM/ElementFactory.cpp](Libraries/LibWeb/DOM/ElementFactory.cpp)
- [Libraries/LibWeb/DOM/EventHandler.idl](Libraries/LibWeb/DOM/EventHandler.idl)
- [Libraries/LibWeb/DOM/Node.cpp](Libraries/LibWeb/DOM/Node.cpp)
- [Libraries/LibWeb/DOM/Node.h](Libraries/LibWeb/DOM/Node.h)
- [Libraries/LibWeb/DOM/PseudoElement.cpp](Libraries/LibWeb/DOM/PseudoElement.cpp)
- [Libraries/LibWeb/DOM/PseudoElement.h](Libraries/LibWeb/DOM/PseudoElement.h)
- [Libraries/LibWeb/Forward.h](Libraries/LibWeb/Forward.h)
- [Libraries/LibWeb/HTML/AttributeNames.h](Libraries/LibWeb/HTML/AttributeNames.h)
- [Libraries/LibWeb/HTML/EventNames.h](Libraries/LibWeb/HTML/EventNames.h)
- [Libraries/LibWeb/HTML/GlobalEventHandlers.h](Libraries/LibWeb/HTML/GlobalEventHandlers.h)
- [Libraries/LibWeb/Layout/Node.cpp](Libraries/LibWeb/Layout/Node.cpp)
- [Libraries/LibWeb/Layout/Node.h](Libraries/LibWeb/Layout/Node.h)
- [Libraries/LibWeb/Layout/TreeBuilder.cpp](Libraries/LibWeb/Layout/TreeBuilder.cpp)
- [Libraries/LibWeb/Layout/UpdateLayout.cpp](Libraries/LibWeb/Layout/UpdateLayout.cpp)
- [Libraries/LibWeb/Rust/build.rs](Libraries/LibWeb/Rust/build.rs)
- [Libraries/LibWeb/Rust/src/css/cascaded_properties.rs](Libraries/LibWeb/Rust/src/css/cascaded_properties.rs)
- [Libraries/LibWeb/Rust/src/css/custom_properties.rs](Libraries/LibWeb/Rust/src/css/custom_properties.rs)
- [Libraries/LibWeb/Rust/src/css/style/bridge.rs](Libraries/LibWeb/Rust/src/css/style/bridge.rs)
- [Libraries/LibWeb/Rust/src/css/style/computed.rs](Libraries/LibWeb/Rust/src/css/style/computed.rs)
- [Libraries/LibWeb/Rust/src/css/style/custom_property_cascade.rs](Libraries/LibWeb/Rust/src/css/style/custom_property_cascade.rs)
- [Libraries/LibWeb/Rust/src/css/style/engine_calls.rs](Libraries/LibWeb/Rust/src/css/style/engine_calls.rs)
- [Libraries/LibWeb/Rust/src/css/style/flush.rs](Libraries/LibWeb/Rust/src/css/style/flush.rs)
- [Libraries/LibWeb/Rust/src/css/style/inputs.rs](Libraries/LibWeb/Rust/src/css/style/inputs.rs)
- [Libraries/LibWeb/Rust/src/css/style/mod.rs](Libraries/LibWeb/Rust/src/css/style/mod.rs)
- [Libraries/LibWeb/Rust/src/css/style/ordering.rs](Libraries/LibWeb/Rust/src/css/style/ordering.rs)
- [Libraries/LibWeb/Rust/src/css/style/publication.rs](Libraries/LibWeb/Rust/src/css/style/publication.rs)
- [Libraries/LibWeb/Rust/src/css/style/publication/demand.rs](Libraries/LibWeb/Rust/src/css/style/publication/demand.rs)
- [Libraries/LibWeb/Rust/src/css/style/publication/pseudo.rs](Libraries/LibWeb/Rust/src/css/style/publication/pseudo.rs)
- [Libraries/LibWeb/Rust/src/css/style/style_job.rs](Libraries/LibWeb/Rust/src/css/style/style_job.rs)
- [Libraries/LibWeb/Rust/src/css/style/tests.rs](Libraries/LibWeb/Rust/src/css/style/tests.rs)
- [Libraries/LibWeb/Rust/src/css/style/tree.rs](Libraries/LibWeb/Rust/src/css/style/tree.rs)
- [Libraries/LibWeb/Rust/src/layout/abspos_inputs.rs](Libraries/LibWeb/Rust/src/layout/abspos_inputs.rs)
- [Libraries/LibWeb/Rust/src/layout/host_tables.rs](Libraries/LibWeb/Rust/src/layout/host_tables.rs)
- [Libraries/LibWeb/Rust/src/layout/layout_changes.rs](Libraries/LibWeb/Rust/src/layout/layout_changes.rs)
- [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs](Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs)
- [Libraries/LibWeb/Rust/src/layout/layout_node_arena/main_thread_entries.rs](Libraries/LibWeb/Rust/src/layout/layout_node_arena/main_thread_entries.rs)
- [Libraries/LibWeb/Rust/src/layout/mod.rs](Libraries/LibWeb/Rust/src/layout/mod.rs)
- [Libraries/LibWeb/Rust/src/layout/node_data.rs](Libraries/LibWeb/Rust/src/layout/node_data.rs)
- [Libraries/LibWeb/Rust/src/layout/node_facts.rs](Libraries/LibWeb/Rust/src/layout/node_facts.rs)
- [Libraries/LibWeb/Rust/src/layout/partial_relayout.rs](Libraries/LibWeb/Rust/src/layout/partial_relayout.rs)
- [Libraries/LibWeb/Rust/src/layout/row_reads.rs](Libraries/LibWeb/Rust/src/layout/row_reads.rs)
- [Libraries/LibWeb/Rust/src/layout/shell_reads.rs](Libraries/LibWeb/Rust/src/layout/shell_reads.rs)
- [Libraries/LibWeb/Rust/src/layout/tree_builder.rs](Libraries/LibWeb/Rust/src/layout/tree_builder.rs)
- [Libraries/LibWeb/Rust/src/layout/tree_mutation.rs](Libraries/LibWeb/Rust/src/layout/tree_mutation.rs)
- [Libraries/LibWeb/Rust/src/layout/tree_shape.rs](Libraries/LibWeb/Rust/src/layout/tree_shape.rs)
- [Libraries/LibWeb/Rust/src/layout/tree_update_marks.rs](Libraries/LibWeb/Rust/src/layout/tree_update_marks.rs)
- [Libraries/LibWeb/Rust/src/layout/update_layout.rs](Libraries/LibWeb/Rust/src/layout/update_layout.rs)
- [Libraries/LibWeb/Rust/src/layout/update_layout/main_thread_entries.rs](Libraries/LibWeb/Rust/src/layout/update_layout/main_thread_entries.rs)
- [Libraries/LibWeb/Rust/src/painting/paint_changes.rs](Libraries/LibWeb/Rust/src/painting/paint_changes.rs)
- [Libraries/LibWeb/Rust/src/render_state.rs](Libraries/LibWeb/Rust/src/render_state.rs)
- [Libraries/LibWeb/Rust/src/render_state/document_host.rs](Libraries/LibWeb/Rust/src/render_state/document_host.rs)
- [Libraries/LibWeb/Rust/src/render_state/wait.rs](Libraries/LibWeb/Rust/src/render_state/wait.rs)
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
- [Meta/Linters/check_libweb_realm_mentions.py](Meta/Linters/check_libweb_realm_mentions.py)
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



This page outlines `LibWeb`’s rendering pipeline: the C++ DOM and style-update host, the Rust style and layout state, and the preparation of painting data. It links to child pages for subsystem details. The render state belongs to a separate render thread; the document host coordinates access to it through jobs and published data. [Libraries/LibWeb/Rust/src/render_state.rs:7-13](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-54]()

For details, see:
- [DOM Implementation](#2.1)
- [CSS Style Engine](#2.2)
- [Layout System](#2.3)
- [Painting and Display Lists](#2.4)
- [HTML Parsing and Document Loading](#2.5)

Sources: [Libraries/LibWeb/Rust/src/render_state.rs:7-13](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-54]()

---

## Architecture Overview: C++ DOM to Rust Render State

The C++ DOM and style-update code serve as the host side of rendering. `DocumentHost` represents the host’s connection to a document’s render state, while Rust’s `RenderState` owns the style engine and layout arena on the render thread. The host submits work and consumes data the render state publishes; it does not directly name or access the state. [Libraries/LibWeb/Rust/src/render_state.rs:7-13](), [Libraries/LibWeb/Rust/src/render_state.rs:39-55](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-70]()

**Diagram: C++ DOM and host mapped to Rust render-state entities**
```mermaid
flowchart LR
    subgraph "C++ document host"
        DOMNode["DOM::Node\nLibraries/LibWeb/DOM/Node.cpp"] --> UpdateStyle["CSS::update_style\nLibraries/LibWeb/CSS/UpdateStyle.cpp"]
        UpdateStyle --> DocumentHost["DocumentHost\nLibraries/LibWeb/Rust/src/render_state/document_host.rs"]
    end
    subgraph "Rust render owner"
        DocumentHost --> RenderState["RenderState\nLibraries/LibWeb/Rust/src/render_state.rs"]
        RenderState --> StyleEngine["StyleEngine\nLibraries/LibWeb/Rust/src/render_state.rs"]
        RenderState --> ArenaHandle["ArenaHandle\nLibraries/LibWeb/Rust/src/render_state.rs"]
        ArenaHandle --> LayoutNodeArena["LayoutNodeArena\nLibraries/LibWeb/Rust/src/layout/layout_node_arena.rs"]
        LayoutNodeArena --> TreeBuilder["TreeBuilderState\nLibraries/LibWeb/Rust/src/layout/tree_builder.rs"]
    end
```
Sources: [Libraries/LibWeb/DOM/Node.cpp:142-165](), [Libraries/LibWeb/CSS/UpdateStyle.cpp:49-103](), [Libraries/LibWeb/Rust/src/render_state.rs:7-13](), [Libraries/LibWeb/Rust/src/render_state.rs:39-55](), [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:18-29](), [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:39-65]()

---

## 2.1. DOM Implementation

The C++ DOM layer includes `Node` and `Element` implementations, and its node implementation maintains a directory that assigns identities to nodes and reuses freed slots with generation tracking. The DOM code also connects to style, layout, and selection-related components; the details of the hierarchy and DOM APIs are covered on the child page. [Libraries/LibWeb/DOM/Node.cpp:142-165](), [Libraries/LibWeb/DOM/Node.cpp:21-62](), [Libraries/LibWeb/DOM/Element.cpp:67-82]()

For details, see [DOM Implementation](#2.1).

Sources: [Libraries/LibWeb/DOM/Node.cpp:142-165](), [Libraries/LibWeb/DOM/Node.cpp:21-62](), [Libraries/LibWeb/DOM/Element.cpp:67-82]()

---

## 2.2. CSS Style Engine

The C++ style-update path coordinates with the Rust style engine. The Rust bridge documents a batched, flat transaction boundary: C++ supplies style inputs and Rust returns style deltas and invalidation information. Rust retains style state and publishes records that layout can consume. [Libraries/LibWeb/CSS/UpdateStyle.cpp:49-103](), [Libraries/LibWeb/Rust/src/css/style/bridge.rs:7-25](), [Libraries/LibWeb/Rust/src/css/style/bridge.rs:112-142](), [Libraries/LibWeb/Rust/src/css/style/inputs.rs:101-145]()

**Diagram: C++ style update mapped to Rust style entities**
```mermaid
flowchart LR
    subgraph "C++ style host"
        UpdateStyle["CSS::update_style\nLibraries/LibWeb/CSS/UpdateStyle.cpp"] --> StyleComputer["CSS::StyleComputer\nLibraries/LibWeb/CSS/StyleComputer.cpp"]
        StyleComputer --> StyleEngineBridge["CSS::StyleEngineBridge\nLibraries/LibWeb/CSS/StyleEngineBridge.cpp"]
    end
    subgraph "Rust style state"
        StyleEngineBridge --> StyleBridge["style::bridge\nLibraries/LibWeb/Rust/src/css/style/bridge.rs"]
        StyleBridge --> StyleNodeID["StyleNodeID\nLibraries/LibWeb/Rust/src/css/style/bridge.rs"]
        StyleBridge --> FfiStyleDelta["FfiStyleDelta\nLibraries/LibWeb/Rust/src/css/style/bridge.rs"]
        FfiStyleDelta --> PublishedLayoutRecord["PublishedLayoutRecord\nLibraries/LibWeb/Rust/src/css/style/inputs.rs"]
    end
```
Sources: [Libraries/LibWeb/CSS/UpdateStyle.cpp:49-103](), [Libraries/LibWeb/Rust/src/css/style/bridge.rs:7-25](), [Libraries/LibWeb/Rust/src/css/style/bridge.rs:112-142](), [Libraries/LibWeb/Rust/src/css/style/inputs.rs:131-145]()

For details, see [CSS Style Engine](#2.2).

Sources: [Libraries/LibWeb/CSS/UpdateStyle.cpp:49-103](), [Libraries/LibWeb/Rust/src/css/style/bridge.rs:7-25](), [Libraries/LibWeb/Rust/src/css/style/inputs.rs:131-145]()

---

## 2.3. Layout System

The Rust layout system stores layout nodes in `LayoutNodeArena`. `TreeBuilderState` tracks tree-building work and style records used during a build; the style input types expose published box facts and records for layout to read. The C++ DOM and layout code include a `LayoutRustBridge` integration point. [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:26-35](), [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:39-65](), [Libraries/LibWeb/Rust/src/css/style/inputs.rs:101-145](), [Libraries/LibWeb/DOM/Node.cpp:95-101]()

For details, see [Layout System](#2.3).

Sources: [Libraries/LibWeb/Rust/src/layout/layout_node_arena.rs:26-35](), [Libraries/LibWeb/Rust/src/layout/tree_builder.rs:39-65](), [Libraries/LibWeb/Rust/src/css/style/inputs.rs:101-145](), [Libraries/LibWeb/DOM/Node.cpp:95-101]()

---

## 2.4. Painting and Display Lists

Painting preparation is coordinated through `DocumentHost`, which keeps published rows and display-list recording state. Its comments describe recordings as being made on the host thread from frames published by the render state. The painting and display-list stages are covered in detail on the child page. [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-70](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:97-103]()

For details, see [Painting and Display Lists](#2.4).

Sources: [Libraries/LibWeb/Rust/src/render_state/document_host.rs:47-70](), [Libraries/LibWeb/Rust/src/render_state/document_host.rs:97-103]()

---

## 2.5. HTML Parsing and Document Loading

The C++ `HTMLParser` is part of the document implementation, and `Libraries/LibWeb/CMakeLists.txt` lists `HTML/Parser/HTMLParser.cpp` among the LibWeb sources. Parsing and loading feed the DOM that the rendering pipeline operates on; their implementation details belong on the child page. [Libraries/LibWeb/DOM/Node.cpp:84-92](), [Libraries/LibWeb/DOM/Element.cpp:130-138](), [Libraries/LibWeb/CMakeLists.txt:174-199]()

For details, see [HTML Parsing and Document Loading](#2.5).

Sources: [Libraries/LibWeb/DOM/Node.cpp:84-92](), [Libraries/LibWeb/DOM/Element.cpp:130-138](), [Libraries/LibWeb/CMakeLists.txt:174-199]()

---

