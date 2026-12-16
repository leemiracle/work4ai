<!-- source: DeepWiki mcp.deepwiki.com · repo iOfficeAI/OfficeCLI · page 3 PowerPoint Handler (.pptx) · fetched 2026-11-19 -->

# PowerPoint Handler (.pptx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/Core/DrawingEffectsHelper.cs](src/officecli/Core/DrawingEffectsHelper.cs)
- [src/officecli/Core/ElementRollback.cs](src/officecli/Core/ElementRollback.cs)
- [src/officecli/Core/EmuConverter.cs](src/officecli/Core/EmuConverter.cs)
- [src/officecli/Core/RawXmlHelper.cs](src/officecli/Core/RawXmlHelper.cs)
- [src/officecli/Core/WordIndentAliases.cs](src/officecli/Core/WordIndentAliases.cs)
- [src/officecli/Handlers/ExcelHandler.cs](src/officecli/Handlers/ExcelHandler.cs)
- [src/officecli/Handlers/PowerPointHandler.cs](src/officecli/Handlers/PowerPointHandler.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.Text.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Add.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Effects.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.RunFormat.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs](src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.Table.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs](src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs)
- [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs](src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Filters.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Media.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Notes.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Notes.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Resources.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Resources.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.Shape.cs)
- [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs](src/officecli/Handlers/Pptx/PptxBatchEmitter.cs)

</details>



The `PowerPointHandler` is a partial-class system providing comprehensive support for reading, writing, and previewing Microsoft PowerPoint `.pptx` files [src/officecli/Handlers/PowerPointHandler.cs:12-14](). Implementing the `IDocumentHandler` interface [src/officecli/Handlers/PowerPointHandler.cs:12-13](), it exposes a path-based semantic API over the complex OpenXML Presentation Document model. This handler enables AI agents and CLI users to inspect and mutate presentation content, including slides, shapes, placeholders, animations, tables, charts, 3D models, and slide transitions.

Each aspect of the handler’s functionality is organized into focused partial class files, coordinating to parse, build, modify, and preview presentation components with fidelity and performance in mind.

---

## Architecture Overview

To manage the intricate structure of PowerPoint files, the handler subdivides responsibilities into dedicated source files, layered by task:

- **Query Layer:** Implements the path-based `Get()` and `Query()` APIs that traverse slides, shapes, and other elements to produce the uniform `DocumentNode` data model tree [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-28]().
- **Mutation Layer:** Supports atomic `Set()` and `Add()` operations for updating or inserting elements across a wide range of types [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-16](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-18]().
- **Property Management:** Applies detailed shape properties, fills, and effects through dedicated subsystems [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:13-17]().
- **Animation & Slide Management:** Handles slide animation effects, transitions, and slide lifecycle operations [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:12-16]().
- **HTML Preview Generation:** Renders slides to HTML/CSS/SVG for live previews [src/officecli/Handlers/PowerPointHandler.cs:12-13]().
- **Batch Emitter:** Transcribes a live presentation into a sequence of CLI commands for document reconstruction via `PptxBatchEmitter` [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-20]().

The following diagram bridges natural language inputs and CLI commands to the underlying `PowerPointHandler` code entities:

Title: PowerPointHandler System Architecture
```mermaid
graph TD
    subgraph "NaturalLanguage/CLI Space"
        CLI["CLI Command"] --> CLICmd["officecli pptx get/set/add"]
        Path["Target Path"] --> DOMPath["DOM Path: /slide[1]/shape[2]"]
    end

    subgraph "Code Entity Space (PowerPointHandler)"
        PptxHandler["PowerPointHandler.cs"]
        PptxQuery["PowerPointHandler.Query.cs"]
        PptxNodeBuilder["PowerPointHandler.NodeBuilder.cs"]
        PptxAddShape["PowerPointHandler.Add.Shape.cs"]
        PptxSet["PowerPointHandler.Set.cs"]
        PptxShapeProps["PowerPointHandler.ShapeProperties.cs"]
        PptxAnimations["PowerPointHandler.Animations.cs"]
        PptxBatchEmit["PptxBatchEmitter.cs"]
    end

    CLICmd --> PptxHandler
    DOMPath --> PptxQuery
    PptxQuery --> PptxNodeBuilder
    PptxHandler --> PptxAddShape
    PptxHandler --> PptxSet
    PptxSet --> PptxShapeProps
    PptxAddShape --> PptxAnimations
    PptxHandler --> PptxBatchEmit

    PptxNodeBuilder -- "Creates" --> DocumentNode["DocumentNode"]
    PptxSet -- "Updates" --> OpenXmlPresentation["DocumentFormat.OpenXml.Presentation"]
    PptxBatchEmit -- "Generates" --> BatchItems["BatchItems"]
```

**Sources:** [src/officecli/Handlers/PowerPointHandler.cs:12-16](), [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-28](), [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-118](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-16](), [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-20]()

---

## Core Subsystems

### 3.1. Reading and Querying Slides
This subsystem interprets the presentation package and traverses its OpenXML parts to build a tree of `DocumentNode` instances. The core entrypoint is `Get(string path, int depth = 1)` in `PowerPointHandler.Query.cs`, which normalizes paths and materializes node hierarchies [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-25](). Child nodes and containers are built via helper routines in `NodeBuilder.cs` [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-118](), resolving placeholder inheritance, theme colors, and layout properties.

For details, see [Reading and Querying Slides](#3.1).

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:18-28](), [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:111-118]()

---

### 3.2. Modifying Presentations: Set and Add
This subsystem provides a path-driven mutation API for updates (`Set()`) and insertions (`Add()`). Property dictionaries are routed to target elements via `Set()` [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-16](), while shape and connector additions are handled by specialized partials like `Add.Shape.cs` and `Add.Misc.cs` [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-18](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:17-22](). It also manages shape IDs, structural movements, and atomic rollbacks.

For details, see [Modifying Presentations: Set and Add](#3.2).

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-16](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-18](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:17-22]()

---

### 3.3. Shape Properties, Fill, and Effects
Visual properties, fills, outlines, and effects are managed through `ShapeProperties.cs` and related utility modules. The handler distinguishes between attribute-level run properties and child-level elements [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:52-64](), supporting shadows, glows, reflections, and raw drawing effects with strict schema ordering [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:94-109]().

For details, see [Shape Properties, Fill, and Effects](#3.3).

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:52-64](), [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:94-109]()

---

### 3.4. Animations, Comments, and Slide Management
Temporal sequences, timing trees, and slide-level operations are coordinated across animation and management partials. `PowerPointHandler.Animations.cs` validates animation parameters, durations, classes, and transitions [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:20-52](), while slide lifecycle helpers handle reordering, master/layout bindings, and morph transitions.

For details, see [Animations, Comments, and Slide Management](#3.4).

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:20-52]()

---

### 3.5. HTML and SVG Preview Generation
The preview subsystem converts presentation models into visual representations via `ViewAsHtml()`, `RenderSlideHtml()`, and `ViewAsSvg()`. It resolves theme colors, placeholder inheritance, and applies layout styles to generate web-compatible previews.

For details, see [HTML and SVG Preview Generation](#3.5).

**Sources:** [src/officecli/Handlers/PowerPointHandler.cs:12-16]()

---

### 3.6. Pptx Batch Emitter (dump)
`PptxBatchEmitter` and its partial classes serialize a live presentation package into a replayable sequence of CLI batch commands (`dump --format batch`) [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-79](). It handles resource emission, deferred slide links, and auxiliary parts filtering.

For details, see [Pptx Batch Emitter (dump)](#3.6).

**Sources:** [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-79]()

---

## Path Resolution Flow

The handler maps incoming CLI paths to specific OpenXML presentation elements or packaging parts using dedicated resolution patterns.

| Path Pattern | Resolved Element Type | Primary Resolver Method |
| :--- | :--- | :--- |
| `/slide[N]` | `SlidePart` | `GetSlideParts()` [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:100-101]() |
| `/slide[N]/shape[M]` | `Shape` | `ResolveShape()` [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs:24-24]() |
| `/slide[N]/group[K]` | `GroupShape` | `ResolveSlideOrGroupAddParent()` [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:21-21]() |
| `/slidemaster[N]` | `SlideMasterPart` | `TryResolveMasterOrLayoutShapeParent()` [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-58]() |
| `/slidelayout[N]` | `SlideLayoutPart` | `TryResolveMasterOrLayoutShapeParent()` [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-58]() |

Title: PowerPoint Path Resolution Flow
```mermaid
graph LR
    InputPath["Input Path String"] --> Matcher["Path Matcher & Normalizer"]
    Matcher -- "/slide[N]" --> GetSlideParts["GetSlideParts()"]
    Matcher -- "/slide[N]/shape[M]" --> ResolveShape["ResolveShape()"]
    Matcher -- "/slide[N]/group[K]" --> ResolveParent["ResolveSlideOrGroupAddParent()"]
    Matcher -- "/slidemaster[N]" --> ResolveMaster["TryResolveMasterOrLayoutShapeParent()"]
    
    GetSlideParts --> Parts["OpenXML SlidePart"]
    ResolveShape --> Parts
    ResolveParent --> Parts
    ResolveMaster --> Parts
```

**Sources:** [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:100-101](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.Shape.cs:24-24](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Misc.cs:21-21](), [src/officecli/Handlers/Pptx/PowerPointHandler.Helpers.cs:56-58]()

---

## Summary Table: PowerPointHandler Partial Classes

| File Name | Primary Responsibilities |
| :--- | :--- |
| `PowerPointHandler.cs` | Core class, file streams, modification tracking, shape ID allocation [src/officecli/Handlers/PowerPointHandler.cs:12-144]() |
| `PowerPointHandler.Query.cs` | Path-based `Get()` and `Query()` traversal across slides and metadata [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:16-125]() |
| `PowerPointHandler.NodeBuilder.cs` | `DocumentNode` tree construction, text alignment, effect unrolling [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:14-140]() |
| `PowerPointHandler.Add.Shape.cs` | Shape, textbox, and group container insertions [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-115]() |
| `PowerPointHandler.Set.cs` | Property updates, filter matching, find-and-replace, range operations [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-115]() |
| `PowerPointHandler.ShapeProperties.cs` | Run/shape attributes, line styles, underline/strike validation [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:13-120]() |
| `PowerPointHandler.Animations.cs` | Animation validators, classes, durations, and transitions [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:12-110]() |
| `PptxBatchEmitter.cs` | Presentation-to-Batch command emission and auxiliary tracking [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-106]() |

**Sources:** [src/officecli/Handlers/PowerPointHandler.cs:12-144](), [src/officecli/Handlers/Pptx/PowerPointHandler.Query.cs:16-125](), [src/officecli/Handlers/Pptx/PowerPointHandler.NodeBuilder.cs:14-140](), [src/officecli/Handlers/Pptx/PowerPointHandler.Add.Shape.cs:15-115](), [src/officecli/Handlers/Pptx/PowerPointHandler.Set.cs:15-115](), [src/officecli/Handlers/Pptx/PowerPointHandler.ShapeProperties.cs:13-120](), [src/officecli/Handlers/Pptx/PowerPointHandler.Animations.cs:12-110](), [src/officecli/Handlers/Pptx/PptxBatchEmitter.cs:19-106]()

---

