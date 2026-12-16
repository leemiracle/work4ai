<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 6 Diagram Management System · fetched 2026-11-19 -->

# Diagram Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat-input.tsx](components/chat-input.tsx)
- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [components/save-dialog.tsx](components/save-dialog.tsx)
- [contexts/diagram-context.tsx](contexts/diagram-context.tsx)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/utils.ts](lib/utils.ts)

</details>



## Purpose and Scope

This document covers the diagram management subsystem responsible for storing, validating, rendering, and persisting draw.io diagrams in Next AI Draw.io. The system handles the complete lifecycle of diagrams from AI-generated XML to user-visible canvas updates, including state management, XML validation/fixing, version history, and export functionality.

For AI model integration and tool calling mechanics, see [Backend: Chat API & AI Integration](#4). For the chat interface components that trigger diagram operations, see [Frontend: Chat Interface Components](#5).

## System Architecture

The Diagram Management System consists of five major subsystems that work together to provide reliable diagram rendering and manipulation. It bridges the gap between the AI's natural language intent and the low-level `mxGraph` XML required by Draw.io.

### Diagram Management Architecture

```mermaid
graph TB
    subgraph "State Management Layer"
        DC["DiagramContext<br/>(contexts/diagram-context.tsx)"]
        State["chartXML, latestSvg,<br/>diagramHistory"]
    end
    
    subgraph "Validation Layer"
        Validate["validateAndFixXml()<br/>(lib/utils.ts)"]
        AutoFix["autoFixXml()<br/>13-step repair pipeline"]
        Check["isMxCellXmlComplete()<br/>Structure validation"]
    end
    
    subgraph "Rendering Layer"
        DrawIORef["drawioRef<br/>(DrawIoEmbedRef)"]
        Iframe["react-drawio iframe"]
        PostMsg["postMessage protocol"]
    end
    
    subgraph "Operations Layer"
        Operations["applyDiagramOperations()<br/>(lib/utils.ts)"]
        ReplaceNodes["replaceNodes()"]
        Extract["extractCompleteMxCells()"]
    end
    
    subgraph "Persistence Layer"
        History["diagramHistory[]<br/>(svg + xml)"]
        Export["saveDiagramToFile()<br/>(drawio/png/svg)"]
        VLM["captureValidationPng()<br/>VLM Validation"]
    end
    
    DC --> State
    DC --> DrawIORef
    DC --> History
    
    State --> Validate
    Validate --> AutoFix
    Validate --> Check
    
    Extract --> Operations
    Operations --> ReplaceNodes
    ReplaceNodes --> DrawIORef
    
    DrawIORef --> Iframe
    Iframe --> PostMsg
    PostMsg --> DC
    
    History --> Export
    DrawIORef --> Export
    DrawIORef --> VLM
```

**Sources:** [contexts/diagram-context.tsx:15-41](), [lib/utils.ts:8-130](), [components/chat-message-display.tsx:39-45]()

## Core Data Flow

The following diagram maps the complete flow from AI-generated XML to rendered diagram, showing how each subsystem processes the data:

### XML Processing Pipeline

```mermaid
sequenceDiagram
    participant Tool as "Tool: display_diagram"
    participant Display as "ChatMessageDisplay<br/>(chat-message-display.tsx)"
    participant Utils as "XML Utilities<br/>(lib/utils.ts)"
    participant Context as "DiagramContext<br/>loadDiagram()"
    participant DrawIO as "DrawIoEmbedRef"
    
    Tool->>Display: Raw XML String (Streaming)
    Display->>Utils: extractCompleteMxCells(xml)
    Utils-->>Display: Filtered valid mxCells
    Display->>Utils: validateAndFixXml(xml)
    Utils->>Utils: 13-step repair pipeline
    Utils-->>Display: {valid: true, fixed: xml}
    Display->>Context: loadDiagram(fixedXml)
    Context->>DrawIO: drawioRef.current.load({xml})
    DrawIO-->>Context: export event (SVG/XML)
    Context->>Context: setChartXML() & setLatestSvg()
```

**Sources:** [components/chat-message-display.tsx:195-210](), [contexts/diagram-context.tsx:169-200](), [lib/utils.ts:95-128]()

## State Management

### DiagramContext State Structure

The `DiagramContext` provider maintains the authoritative state for the current diagram and provides methods for manipulation:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `chartXML` | `string` | Current diagram XML (full `mxfile` structure) [contexts/diagram-context.tsx:46]() |
| `latestSvg` | `string` | Most recent SVG export (includes embedded XML) [contexts/diagram-context.tsx:47]() |
| `diagramHistory` | `{svg: string, xml: string}[]` | Array of historical diagram versions [contexts/diagram-context.tsx:48-50]() |
| `isDrawioReady` | `boolean` | Tracks whether drawio iframe has loaded [contexts/diagram-context.tsx:51]() |
| `drawioRef` | `MutableRefObject` | Reference to `react-drawio` component [contexts/diagram-context.tsx:54]() |

For details, see [Diagram Context Provider](#6.1).

## XML Validation and Auto-Fix System

The validation system implements structural checks and a comprehensive repair pipeline to ensure AI-generated XML is renderable by the Draw.io engine.

### Validation Pipeline

The `validateAndFixXml` function in `lib/utils.ts` serves as the entry point for the repair pipeline. It handles common AI hallucination patterns such as:
- **Truncated XML**: Using `isMxCellXmlComplete` [lib/utils.ts:66-87]() to detect partial output by checking for valid closing tags like `/>` or `</mxCell>`.
- **Illegal Characters**: Escaping unescaped characters in attribute values [lib/utils.ts:42-52]().
- **Structural Duplication**: Removing duplicate structural attributes like `edge`, `parent`, or `vertex` [lib/utils.ts:42-50]().

For details, see [XML Validation & Auto-Fix Pipeline](#6.3) and [Draw.io XML Structure Reference](#6.4).

## Diagram Operations System

### ID-Based Manipulation

Instead of full diagram regeneration, the system supports surgical updates via `applyDiagramOperations` [components/chat-message-display.tsx:40](). This allows the AI to perform:
- **Update**: Modify existing cells by ID.
- **Add**: Inject new nodes or edges into the existing graph.
- **Delete**: Remove cells with recursive cleanup.

The `extractCompleteMxCells` function [lib/utils.ts:95-128]() is critical for streaming updates, as it uses regex patterns (`/<mxCell\s+[^>]*\/>/g`) to filter out partial XML tags during the LLM's token generation, preventing the editor from crashing on malformed input.

For details, see [Diagram Operations System](#6.5).

## Version History and Export

### History Tracking

The system maintains a history of diagram states in `diagramHistory`. A snapshot is captured before major AI edits via `handleExport` [contexts/diagram-context.tsx:90-98](), allowing users to restore previous versions from the history panel.

### Multi-Format Export

The `saveDiagramToFile` function [contexts/diagram-context.tsx:28-33]() and the `SaveDialog` component [components/save-dialog.tsx:61-82]() support exporting to:
- **.drawio**: Standard Draw.io XML format.
- **.png**: Rasterized image (supports VLM validation via `captureValidationPng` [contexts/diagram-context.tsx:139-167]()).
- **.svg**: Vector format (includes embedded XML for re-editing).
- **.drawio.svg**: Compressed XML embedded in SVG.

For details, see [Version History & Export System](#6.6).

## Draw.io Embed Integration

The application integrates Draw.io via an embedded iframe using `react-drawio`. Communication is handled via the `postMessage` protocol.

- **Initialization**: `onDrawioLoad` [contexts/diagram-context.tsx:63-72]() ensures the editor is ready and restores the previous diagram after component remounts.
- **Theme Sync**: The system synchronizes the editor theme and UI style (e.g., "atlas", "min", "sketch") with the application's global settings.

For details, see [DrawIO Embed Integration](#6.2).

## Shape Libraries Reference

The system provides access to a catalog of Draw.io shape libraries, enabling the AI to generate diagrams with specific icons and styles (e.g., AWS, Azure, GCP, Kubernetes, Material Design). These libraries are documented in markdown files under `docs/shape-libraries/` [docs/shape-libraries/material_design.md:1-367]().

The `get_shape_library` tool [lib/system-prompts.ts:54-57]() allows the AI to query these libraries to discover available icon shapes and their correct XML syntax before generating diagrams. This prevents the AI from hallucinating incorrect shape names or styles.

For details, see [Shape Libraries Reference](#6.7).

**Sources:** [contexts/diagram-context.tsx:63-72](), [components/save-dialog.tsx:61-82](), [lib/utils.ts:27-29](), [components/chat-message-display.tsx:39-45](), [docs/shape-libraries/material_design.md:1-367](), [lib/system-prompts.ts:54-57]()

---

