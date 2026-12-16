<!-- source: DeepWiki mcp.deepwiki.com · repo mgechev/ngrev · page 3 Core Data Structures · fetched 2026-11-16 -->

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/electron/model/project.ts](src/electron/model/project.ts)
- [src/electron/model/symbol-index.ts](src/electron/model/symbol-index.ts)
- [src/shared/data-format.ts](src/shared/data-format.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the fundamental data types and structures that form the backbone of ngrev's visualization and analysis capabilities. These structures handle the representation of Angular projects as graphs, the indexing of symbols, and the configuration of visualizations.

For information about how these data structures are populated during Angular project analysis, see [Angular Analysis Engine](#5). For details on how they are consumed by the UI components, see [Visualization Components](#4.3).

## Graph Representation System

The core visualization system in ngrev represents Angular projects as directed graphs using a standardized graph data structure. The primary interfaces define nodes, edges, and complete graph configurations.

### Graph Structure

```mermaid
graph TB
    subgraph "Core Graph Types"
        Graph["Graph&lt;T&gt;<br/>nodes: Node&lt;T&gt;[]<br/>edges: Edge[]"]
        Node["Node&lt;T&gt;<br/>id: string<br/>label: string<br/>data?: T<br/>type?: SymbolType<br/>styles?: BoxTheme"]
        Edge["Edge<br/>from: string<br/>to: string<br/>direction?: Direction<br/>data?: any<br/>dashes?: boolean"]
    end
    
    subgraph "Symbol Classification"
        SymbolType["SymbolType<br/>angular: boolean<br/>type: SymbolTypes"]
        SymbolTypes["SymbolTypes enum<br/>Provider, Component<br/>Directive, Module<br/>Pipe, HtmlElement<br/>LazyModule, etc."]
    end
    
    subgraph "Configuration"
        VisualizationConfig["VisualizationConfig&lt;T&gt;<br/>layout?: Layout<br/>title: string<br/>graph: Graph&lt;T&gt;"]
        Layout["Layout enum<br/>HierarchicalLRDirected<br/>HierarchicalUDDirected<br/>Regular"]
        Direction["Direction enum<br/>From, To, Both"]
    end
    
    Graph --> Node
    Graph --> Edge
    Node --> SymbolType
    SymbolType --> SymbolTypes
    Edge --> Direction
    VisualizationConfig --> Graph
    VisualizationConfig --> Layout
```

The `Graph<T>` interface serves as the primary container for visualization data, where the generic type `T` represents the data payload attached to each node. Each `Node<T>` contains an identifier, display label, optional data payload, symbol type classification, and styling information. The `Edge` interface connects nodes with directional relationships and optional metadata.

Sources: [src/shared/data-format.ts:5-8](), [src/shared/data-format.ts:37-43](), [src/shared/data-format.ts:51-57]()

### Symbol Type Classification

The symbol classification system categorizes different Angular constructs for proper visualization and analysis:

| Symbol Type | Description | Usage |
|------------|-------------|-------|
| `Provider` | Injectable services and providers | Dependency injection analysis |
| `Component` | Angular components | Component hierarchy visualization |
| `Directive` | Structural and attribute directives | Template analysis |
| `Module` | NgModules | Module dependency graphs |
| `Pipe` | Transform pipes | Data flow analysis |
| `HtmlElement` | Plain HTML elements | Template structure |
| `LazyModule` | Lazy-loaded modules | Route-based module loading |

Sources: [src/shared/data-format.ts:10-23](), [src/shared/data-format.ts:32-35]()

## Symbol Indexing System

The symbol indexing system provides efficient lookup and categorization of Angular symbols discovered during project analysis. It maps symbol identifiers to both the raw symbol data and factory functions for creating appropriate state objects.

### Symbol Index Architecture

```mermaid
graph LR
    subgraph "Symbol Processing Pipeline"
        WorkspaceSymbols["WorkspaceSymbols<br/>(from ngast)"]
        SymbolIndexImpl["SymbolIndexImpl<br/>getIndex()<br/>clear()"]
        Index["Index<br/>Map&lt;string, SymbolData&gt;"]
    end
    
    subgraph "Symbol Data Structure"
        SymbolData["SymbolData&lt;T&gt;<br/>stateFactory: StateFactory<br/>symbol: Symbol&lt;T&gt;"]
        StateFactory["StateFactory<br/>() => State"]
    end
    
    subgraph "State Types"
        ProviderState["ProviderState"]
        PipeState["PipeState"] 
        DirectiveState["DirectiveState"]
        ModuleTreeState["ModuleTreeState"]
    end
    
    WorkspaceSymbols --> SymbolIndexImpl
    SymbolIndexImpl --> Index
    Index --> SymbolData
    SymbolData --> StateFactory
    StateFactory --> ProviderState
    StateFactory --> PipeState
    StateFactory --> DirectiveState
    StateFactory --> ModuleTreeState
```

The `SymbolIndex` singleton maintains a `Map<string, SymbolData<AnnotationNames>>` that associates symbol IDs with their corresponding data and state factory functions. When the `getIndex()` method is called with a `WorkspaceSymbols` context, it populates the index by iterating through different symbol types (injectables, pipes, modules, directives, components) and creating appropriate `SymbolData` entries.

Sources: [src/electron/model/symbol-index.ts:18](), [src/electron/model/symbol-index.ts:25-74]()

### Symbol Identification

Each symbol is uniquely identified using a combination of its file path and name:

```typescript
// From getId function
const symbolId = `${symbol.path}#${symbol.name}`;
```

This identifier format enables precise symbol lookup and prevents naming conflicts between symbols in different files. Additional utility functions classify symbols based on their file paths:

- `isAngularSymbol()` - Detects Angular framework symbols by checking for `node_modules/@angular` in the path
- `isThirdParty()` - Identifies third-party library symbols by checking for `node_modules` in the path

Sources: [src/shared/data-format.ts:85-87](), [src/shared/data-format.ts:96-102]()

## Configuration and Metadata Structures

The configuration system manages application settings, visualization parameters, and symbol metadata.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "Application Configuration"
        Config["Config<br/>showLibs: boolean<br/>showModules: boolean<br/>theme: string<br/>themes: {[key: string]: Theme}"]
        Theme["Theme<br/>(from color-map)"]
    end
    
    subgraph "Visualization Configuration"
        VisualizationConfig2["VisualizationConfig&lt;T&gt;<br/>layout?: Layout<br/>title: string<br/>graph: Graph&lt;T&gt;"]
        Layout2["Layout<br/>HierarchicalLRDirected<br/>HierarchicalUDDirected<br/>Regular"]
    end
    
    subgraph "Symbol Metadata"
        Metadata["Metadata<br/>properties: StringPair[]<br/>filePath?: string | null"]
        StringPair["StringPair<br/>key: string<br/>value: string | null"]
        IdentifiedStaticSymbol["IdentifiedStaticSymbol<br/>id: string<br/>name: string<br/>annotation: AnnotationNames<br/>path: string"]
    end
    
    Config --> Theme
    VisualizationConfig2 --> Layout2
    Metadata --> StringPair
```

The `Config` interface controls global application behavior including library visibility (`showLibs`), module display (`showModules`), and theme selection. The `VisualizationConfig<T>` interface wraps graph data with layout preferences and titles for specific visualizations.

The `Metadata` interface provides a flexible key-value structure for attaching additional information to symbols, including file path references and arbitrary properties as `StringPair` objects.

Sources: [src/shared/data-format.ts:65-70](), [src/shared/data-format.ts:72-76](), [src/shared/data-format.ts:78-83]()

## Project Data Model

The project data model provides a high-level container for Angular project analysis results.

### Project Structure

```mermaid
graph LR
    subgraph "Project Loading"
        Project["Project<br/>projectSymbols?: WorkspaceSymbols<br/>load(tsconfig: string)"]
        WorkspaceSymbols2["WorkspaceSymbols<br/>(from ngast library)"]
        TsConfig["tsconfig.json<br/>(Angular project config)"]
    end
    
    TsConfig --> Project
    Project --> WorkspaceSymbols2
    WorkspaceSymbols2 --> SymbolIndexing["Symbol Indexing Process"]
```

The `Project` class serves as the entry point for loading and analyzing Angular projects. Its `load()` method accepts a path to a `tsconfig.json` file and creates a `WorkspaceSymbols` instance that represents the entire analyzed project structure.

Sources: [src/electron/model/project.ts:3-12]()

## Data Flow Integration

These core data structures work together in a well-defined pipeline:

1. **Project Loading**: `Project.load()` creates `WorkspaceSymbols` from tsconfig.json
2. **Symbol Indexing**: `SymbolIndex.getIndex()` processes `WorkspaceSymbols` into indexed `SymbolData` entries
3. **State Creation**: `StateFactory` functions create appropriate state objects for different symbol types
4. **Graph Generation**: State objects generate `VisualizationConfig<T>` containing `Graph<T>` data
5. **Rendering**: Graph data is consumed by visualization components

This architecture provides a clean separation between data representation, indexing, state management, and visualization concerns while maintaining type safety throughout the pipeline.

Sources: [src/shared/data-format.ts:1-103](), [src/electron/model/symbol-index.ts:1-82](), [src/electron/model/project.ts:1-12]()

---

