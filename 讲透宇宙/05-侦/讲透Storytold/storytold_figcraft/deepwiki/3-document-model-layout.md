<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/figcraft · page 3 Document Model & Layout · fetched 2026-11-16 -->

# Document Model & Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/doc/src/props.rs](crates/doc/src/props.rs)
- [crates/engine/src/cmd/props.rs](crates/engine/src/cmd/props.rs)
- [crates/engine/src/codegen.rs](crates/engine/src/codegen.rs)
- [crates/engine/src/devinspect.rs](crates/engine/src/devinspect.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/format/src/rest/props.rs](crates/format/src/rest/props.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)

</details>



The Document Model & Layout subsystem forms the structural and geometric core of FigCraft, implemented primarily across `crates/doc`, `crates/layout`, and parts of `crates/engine`. A design file is represented as a pure data model centered around a `Document` struct which maintains hierarchical trees of `Node`s [crates/doc/src/lib.rs:153-159](). Derived geometry, layout calculations (including Figma-style auto layout and grid tracks), text handling, and design system primitives (components, styles, and variables) build upon this foundation.

This page provides a high-level overview of the scene graph, property management, and layout pipelines. For detailed specifications, refer to the respective child pages:
- [Nodes & Properties](#3.1)
- [Auto Layout & Constraints](#3.2)
- [Text Engine](#3.3)
- [Components, Styles & Variables](#3.4)

---

## Document Scene Graph Architecture

The following diagram bridges the natural language concept of the design document structure to the concrete code entities defined in `crates/doc`.

Title: Document Scene Graph Mapping

```mermaid
graph TD
    Document["Document"] -->|holds pages| PageList["pages: Vec<NodeId>"]
    Document -->|stores nodes| NodeMap["nodes: imbl::OrdMap<NodeId, Arc<Node>>"]
    NodeMap -->|contains| NodeStruct["Node"]
    NodeStruct -->|has kind| NodeKindEnum["NodeKind"]
    NodeKindEnum -->|variant| Frame["NodeKind::Frame"]
    NodeKindEnum -->|variant| Text["NodeKind::Text(TextData)"]
    NodeKindEnum -->|variant| Vector["NodeKind::Vector(VectorNetwork)"]
    NodeKindEnum -->|variant| Component["NodeKind::Component"]
    NodeKindEnum -->|variant| Instance["NodeKind::Instance"]
    NodeStruct -->|has layout| ChildLayout["ChildLayout struct"]
    NodeStruct -->|has props| StrokeProps["StrokeProps struct"]
```

Sources: [crates/doc/src/lib.rs:153-196](), [crates/doc/src/node.rs:66-126](), [crates/doc/src/props.rs:71-91]()

---

## 3.1 Nodes & Properties

Nodes are the fundamental building blocks of a document, identified globally via stable `NodeId` identifiers [crates/doc/src/lib.rs:44-47](). Every node shares a unified set of common properties—such as transform matrices, bounding box dimensions (`width`, `height`), opacity, visibility, blend modes, and stroke configurations—while specialized behaviors are encapsulated within the `NodeKind` enum (e.g., `Rectangle`, `Ellipse`, `Text`, `Component`, `Instance`, `BooleanOp`) [crates/doc/src/node.rs:66-126](). Properties are modified transactionally through command interpreters and inspected into structured JSON representations for agents and user interfaces [crates/engine/src/inspect.rs:9-22]().

The property application pipeline handles strokes (`StrokeProps`), fill paints, effects (like shadows and blurs), masking semantics (`MaskType`), and constraints [crates/doc/src/node.rs:135-146](), [crates/doc/src/props.rs:71-91](). For a thorough breakdown of node variants, property definition schemas (`PropDef`), and the property application workflow, see [Nodes & Properties](#3.1).

Sources: [crates/doc/src/node.rs:36-126](), [crates/doc/src/props.rs:71-91](), [crates/engine/src/inspect.rs:9-112]()

---

## 3.2 Auto Layout & Constraints

Layout derivation in FigCraft is handled by `crates/layout`, which implements Figma-style auto layout models [crates/layout/src/lib.rs:1-14](). Frames can act as flex containers (stacking children horizontally or vertically with wrapping, gaps, and padding) or grid containers with track definitions. Sizing behaviors are categorized into `Fixed`, `Hug` (sizing to fit content), and `Fill` (sharing available container space) [crates/layout/src/lib.rs:1-12]().

The layout engine executes top-down and bottom-up passes across pages via functions like `layout_page` and `layout_frame`, ensuring sizing coherence (`coherent_sizing`) and constraint application for absolute or un-flowed children [crates/layout/src/lib.rs:120-152](). 

The following diagram associates the layout execution concepts with their corresponding functions in `crates/layout`.

Title: Auto Layout Pipeline Mapping

```mermaid
graph TD
    PagePass["layout_page(doc, page, measure)"] -->|traverses subtree| Subtree["doc.subtree(page)"]
    Subtree -->|invokes per frame| FramePass["layout_frame(doc, id, measure)"]
    FramePass -->|filters children| FlowChildren["flow_children(doc, frame)"]
    FramePass -->|measures text| MeasureTrait["Measure trait"]
    FramePass -->|validates bounds| ClampSize["clamp_size()"]
    FramePass -->|reconciles rules| CoherentSizing["coherent_sizing(doc, id)"]
```

Sources: [crates/layout/src/lib.rs:17-34](), [crates/layout/src/lib.rs:120-152]()

For detailed specifications on layout algorithms, track definitions, and constraint handling, see [Auto Layout & Constraints](#3.2).

---

## 3.3 Text Engine

The text subsystem handles font discovery, text shaping, multi-line paragraph layout, metrics calculation, and auto-sizing behaviors (`TextAutoResize`) [crates/layout/src/lib.rs:17-20](). Text nodes store their payload as `TextData` within the `NodeKind::Text` variant [crates/doc/src/node.rs:105]().

The text engine integrates closely with the layout crate via the `Measure` trait, allowing containers to query natural text bounds and baseline offsets dynamically without coupling layout logic directly to font parsing dependencies [crates/layout/src/lib.rs:24-34](). For further details on typography metrics, text editing sessions, and IME integration, see [Text Engine](#3.3).

Sources: [crates/doc/src/node.rs:105](), [crates/layout/src/lib.rs:24-34]()

---

## 3.4 Components, Styles & Variables

FigCraft supports sophisticated design systems through components, instances, property definitions (`PropDef`), local styles, and design tokens/variables [crates/doc/src/node.rs:36-63](). Instances maintain bindings back to their main components while preserving structural and property overrides [crates/doc/src/node.rs:119-124]().

Variables and modes allow tokens to adapt dynamically across themes, while team libraries manage assets shared across documents. For complete documentation on component instantiation, style resolution, and variable binding, see [Components, Styles & Variables](#3.4).

Sources: [crates/doc/src/node.rs:36-63](), [crates/doc/src/node.rs:109-124]()

---

