<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · extra page Extraction System · fetched 2026-11-19 -->

# Extraction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extractors/built-in.ts](src/extractors/built-in.ts)
- [src/extractors/index.ts](src/extractors/index.ts)
- [src/extractors/node-walker.ts](src/extractors/node-walker.ts)
- [src/extractors/types.ts](src/extractors/types.ts)
- [src/tests/tree-walker.test.ts](src/tests/tree-walker.test.ts)
- [src/transformers/component.ts](src/transformers/component.ts)

</details>



## Purpose and Scope

The Extraction System provides a flexible, composable architecture for selectively extracting data from Figma design files. This system enables optimization of LLM context windows by allowing clients to specify exactly which properties they need—layout only, text content only, visual styles only, or any combination thereof.

This page covers the extractor architecture, built-in extractors, global variable deduplication, and post-processing optimizations. For information about how extracted data is transformed into CSS-compatible formats, see **3.4.2 Data Transformers**. For the overall data processing flow, see **3.4 Data Processing Pipeline**.

**Sources:** [src/extractors/types.ts:92-103](), [src/extractors/index.ts:1-34]()

---

## System Overview

The Extraction System operates as a **single-pass tree traversal** with pluggable extractor functions. Instead of extracting all data unconditionally, clients compose an array of `ExtractorFn` functions that run during traversal, each appending its relevant data to the output node.

This design enables:
- **Context optimization**: Extract only what the LLM needs for a specific task.
- **Single tree walk**: All extractors run in one pass, regardless of how many are active.
- **Composability**: Mix and match extractors for domain-specific use cases.
- **Extensibility**: Add custom extractors without modifying core logic.

### Single-Pass Extraction Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        FigmaNode["FigmaDocumentNode<br/>from @figma/rest-api-spec"]
        ExtractorConfig["ExtractorFn[]<br/>e.g., allExtractors<br/>or [layoutExtractor, textExtractor]"]
    end
    
    subgraph "extractFromDesign Function"
        InitContext["Initialize TraversalContext<br/>globalVars = {styles: {}}"]
        TraverseTree["processNodeWithExtractors()<br/>Recursive single-pass traversal"]
    end
    
    subgraph "Per-Node Processing"
        CreateResult["Create SimplifiedNode<br/>{id, type, name}"]
        ApplyExtractors["Apply each ExtractorFn<br/>in sequence"]
        ProcessChildren["Recursively process children"]
        AfterChildren["Call afterChildren callback<br/>e.g., collapseSvgContainers"]
    end
    
    subgraph "Built-in Extractors"
        LayoutE["layoutExtractor<br/>buildSimplifiedLayout"]
        TextE["textExtractor<br/>buildFormattedText, extractTextStyle"]
        VisualsE["visualsExtractor<br/>parsePaint, buildSimplifiedStrokes"]
        ComponentE["componentExtractor<br/>simplifyComponentProperties"]
    end
    
    subgraph "Shared State"
        GlobalVars["GlobalVars.styles<br/>Record<string, StyleTypes>"]
        ParentRef["TraversalContext.parent<br/>FigmaDocumentNode"]
    end
    
    subgraph "Output"
        SimplifiedDesign["SimplifiedDesign<br/>{nodes, globalVars, elements}"]
    end
    
    FigmaNode --> TraverseTree
    ExtractorConfig --> TraverseTree
    TraverseTree --> InitContext
    InitContext --> CreateResult
    
    CreateResult --> ApplyExtractors
    ApplyExtractors --> LayoutE
    ApplyExtractors --> TextE
    ApplyExtractors --> VisualsE
    ApplyExtractors --> ComponentE
    
    LayoutE -->|"mutates result"| CreateResult
    TextE -->|"mutates result"| CreateResult
    VisualsE -->|"mutates result"| CreateResult
    ComponentE -->|"mutates result"| CreateResult
    
    LayoutE -->|"uses findOrCreateVar"| GlobalVars
    TextE -->|"uses registerStyle"| GlobalVars
    VisualsE -->|"uses registerStyle"| GlobalVars
    
    LayoutE -->|"references"| ParentRef
    
    ApplyExtractors --> ProcessChildren
    ProcessChildren --> AfterChildren
    AfterChildren --> SimplifiedDesign
```

**Key Functions:**
- `extractFromDesign()`: Entry point for extraction pipeline [src/extractors/node-walker.ts:36-67]().
- `processNodeWithExtractors()`: Recursive single-pass traversal implementation [src/extractors/node-walker.ts:72-139]().
- `findOrCreateVar()`: Content-addressed deduplication of styles [src/extractors/built-in.ts:61-88]().
- `registerStyle()`: Registers a style, preferring Figma named styles when available [src/extractors/built-in.ts:94-111]().
- `collapseSvgContainers()`: Post-processing optimization [src/extractors/built-in.ts:285-305]().

**Sources:** [src/extractors/node-walker.ts:36-139](), [src/extractors/built-in.ts:61-111](), [src/extractors/built-in.ts:285-305]()

---

## Core Architecture

### ExtractorFn Type

An `ExtractorFn` is a function that receives a Figma node, the output object being built, and shared context, then mutates the output object to add extracted properties:

```typescript
export type ExtractorFn = (
  node: FigmaDocumentNode,
  result: SimplifiedNode,
  context: TraversalContext,
) => void;
```

**Parameters:**
- `node`: Raw Figma node from the REST API [src/extractors/types.ts:99]().
- `result`: Partially built `SimplifiedNode` that the extractor mutates [src/extractors/types.ts:100]().
- `context`: Shared traversal context containing `globalVars`, `parent`, and `traversalState` [src/extractors/types.ts:101]().

**Sources:** [src/extractors/types.ts:92-103]()

### TraversalContext and State

The `TraversalContext` provides the environment for the walk, while `TraversalState` holds mutable counters and caches that persist across the entire run.

```mermaid
graph LR
    subgraph "TraversalContext (src/extractors/types.ts)"
        GlobalVars["globalVars: GlobalVars"]
        Parent["parent?: FigmaDocumentNode"]
        TState["traversalState: TraversalState"]
        NodeCount["nodeCounter: NodeCounter"]
        
        subgraph "GlobalVars"
            Styles["styles: Record<string, StyleTypes>"]
        end
        
        subgraph "TraversalState"
            CompPropDefs["componentPropertyDefinitions"]
            TSCount["tsCounter: number"]
            NamedKeys["namedStyleKeys: Set<string>"]
        end
    end
    
    Styles -->|"Deduplicated"| LayoutV["layout_*"]
    Styles -->|"Deduplicated"| StyleV["style_*"]
    Styles -->|"Deduplicated"| FillV["fill_*"]
    Styles -->|"Deduplicated"| TSV["ts1, ts2..."]
```

**Key Components:**
- `globalVars.styles`: A record of all hoisted styles. Keyed by content hash or named style ID [src/extractors/types.ts:20-22]().
- `traversalState.tsCounter`: Sequential counter for inline text-style overrides (`ts1`, `ts2`) to keep references short in markdown [src/extractors/types.ts:50-55]().
- `traversalState.namedStyleKeys`: Tracks which keys in `globalVars` represent intentional design system styles to prevent them from being inlined during finalization [src/extractors/types.ts:57-63]().
- `nodeCounter`: Used to yield the event loop every 100 nodes via `maybeYield()` to prevent blocking [src/extractors/node-walker.ts:18-25]().

**Sources:** [src/extractors/types.ts:20-64](), [src/extractors/node-walker.ts:18-25]()

---

## Built-in Extractors

### layoutExtractor

Extracts positioning, sizing, and flexbox/grid properties by calling `buildSimplifiedLayout()` and storing the result in `globalVars`.

**Implementation:** [src/extractors/built-in.ts:116-121]()

**Key behaviors:**
- Uses `context.parent` to determine alignment behavior relative to the parent container [src/extractors/built-in.ts:117]().
- Deduplicates layout objects with identical properties using `findOrCreateVar` with the `layout` prefix [src/extractors/built-in.ts:119]().
- Only hoists to `globalVars` if the layout contains meaningful properties (more than just one key) [src/extractors/built-in.ts:118]().

**Sources:** [src/extractors/built-in.ts:116-121](), [src/transformers/layout.ts:1-20]()

### textExtractor

Extracts text content and typography styles.

**Implementation:** [src/extractors/built-in.ts:149-169]()

**Key behaviors:**
- For `TEXT` nodes, it uses `buildFormattedText()` which handles markdown formatting and per-character style overrides [src/extractors/built-in.ts:152-153]().
- Inline overrides are registered via `registerInlineTextStyle()`, which uses short `tsN` IDs for token efficiency [src/extractors/built-in.ts:134-144]().
- Base typography is registered via `registerStyle()`, which prefers Figma named styles [src/extractors/built-in.ts:166]().

**Sources:** [src/extractors/built-in.ts:149-169](), [src/transformers/text.ts:11-17]()

### visualsExtractor

Extracts fills, strokes, effects, opacity, and border radius.

**Implementation:** [src/extractors/built-in.ts:174-232]()

**Key behaviors:**
- **Fill Collapsing**: An all-solid stack of fills is collapsed into a single resolved color to remove layer-order ambiguity for LLMs [src/extractors/built-in.ts:183-185]().
- **Style Deduplication**: Uses `registerStyle` for fills and effects. Note that strokes use the `fill` prefix because stroke colors are structurally identical to fills in Figma [src/extractors/built-in.ts:197]().
- **Border Radius**: Converts complex corner radii into a simplified CSS-like string [src/extractors/built-in.ts:226-231]().
- **Visibility**: Only processes visible fills/strokes via `isVisible` filter [src/extractors/built-in.ts:181]().

**Sources:** [src/extractors/built-in.ts:174-232](), [src/transformers/style.ts:9-10]()

### componentExtractor

Extracts component definitions and instance property values.

**Implementation:** [src/extractors/built-in.ts:237-257]()

**Key behaviors:**
- For `COMPONENT` and `COMPONENT_SET` nodes, it simplifies property definitions using `simplifyPropertyDefinitions()` [src/extractors/built-in.ts:238-243]().
- For `INSTANCE` nodes, it maps property values via `simplifyComponentProperties()` and property references via `simplifyPropertyReferences()` [src/extractors/built-in.ts:246-256]().
- Properties are stripped of their `#nodeId` suffix (e.g., "On Sale#341:0" becomes "On Sale") for readability [src/transformers/component.ts:28-31]().

**Sources:** [src/extractors/built-in.ts:237-257](), [src/transformers/component.ts:1-86]()

---

## Convenience Combinations

The system provides pre-composed extractor arrays for common use cases.

| Export | Extractors Included | Use Case |
| :--- | :--- | :--- |
| `allExtractors` | Layout, Text, Visuals, Component | Default full extraction [src/extractors/built-in.ts:262]() |
| `layoutAndText` | Layout, Text | Structural and content analysis [src/extractors/built-in.ts:267]() |
| `contentOnly` | Text | Copywriting and SEO audits [src/extractors/built-in.ts:272]() |
| `visualsOnly` | Visuals | Design system and styling audits [src/extractors/built-in.ts:277]() |
| `layoutOnly` | Layout | Pure layout/wireframe analysis [src/extractors/built-in.ts:282]() |

**Sources:** [src/extractors/built-in.ts:259-283]()

---

## Style Deduplication and Hoisting

The system uses a `WeakMap` based caching mechanism to deduplicate styles within a single extraction run.

### findOrCreateVar Logic
1. **Serialization**: The style value is serialized using `stableStringify` [src/extractors/built-in.ts:63]().
2. **Hashing**: A SHA-1 hash of the stringified value is created [src/extractors/built-in.ts:70]().
3. **Collision Guard**: The hash is truncated to 8 characters. If a collision occurs (the ID is already taken by a different value), the truncation length is increased until the ID is unique [src/extractors/built-in.ts:78-83]().
4. **Hoisting**: The value is stored in `globalVars.styles` and the ID is returned to the node [src/extractors/built-in.ts:85-87]().

**Sources:** [src/extractors/built-in.ts:28-88]()

---

## SVG Container Collapsing

The `collapseSvgContainers` function is an `afterChildren` hook that simplifies the tree by identifying containers that contain only vector data.

**Implementation:** [src/extractors/built-in.ts:285-305]()

### Eligible Types
A node is considered "SVG-eligible" if its type is one of: `IMAGE-SVG`, `VECTOR`, `BOOLEAN_OPERATION`, `STAR`, `LINE`, `ELLIPSE`, `REGULAR_POLYGON`, or `RECTANGLE` [src/extractors/built-in.ts:260]().

### Logic
- If a `FRAME`, `GROUP`, or `INSTANCE` has children, and **every** child is SVG-eligible, the container is collapsed [src/extractors/built-in.ts:290-296]().
- The container's `type` is changed to `IMAGE-SVG` [src/extractors/built-in.ts:299]().
- The `children` array is emptied, effectively pruning the vector sub-tree from the final output [src/extractors/built-in.ts:300]().

**Sources:** [src/extractors/built-in.ts:285-305](), [src/extractors/built-in.ts:260]()

---

