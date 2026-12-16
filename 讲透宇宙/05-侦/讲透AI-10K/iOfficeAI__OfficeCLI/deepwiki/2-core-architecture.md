<!-- source: DeepWiki mcp.deepwiki.com · repo iOfficeAI/OfficeCLI · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/officecli/BatchTypes.cs](src/officecli/BatchTypes.cs)
- [src/officecli/CommandBuilder.Add.cs](src/officecli/CommandBuilder.Add.cs)
- [src/officecli/CommandBuilder.Batch.cs](src/officecli/CommandBuilder.Batch.cs)
- [src/officecli/CommandBuilder.Dump.cs](src/officecli/CommandBuilder.Dump.cs)
- [src/officecli/CommandBuilder.Plugins.cs](src/officecli/CommandBuilder.Plugins.cs)
- [src/officecli/CommandBuilder.Set.cs](src/officecli/CommandBuilder.Set.cs)
- [src/officecli/CommandBuilder.cs](src/officecli/CommandBuilder.cs)
- [src/officecli/Core/DocumentLimits.cs](src/officecli/Core/DocumentLimits.cs)
- [src/officecli/Core/IDocumentHandler.cs](src/officecli/Core/IDocumentHandler.cs)
- [src/officecli/Core/OutputFormatter.cs](src/officecli/Core/OutputFormatter.cs)
- [src/officecli/Core/Plugins/DumpReaderInvoker.cs](src/officecli/Core/Plugins/DumpReaderInvoker.cs)
- [src/officecli/Core/Plugins/ExporterInvoker.cs](src/officecli/Core/Plugins/ExporterInvoker.cs)
- [src/officecli/Core/Plugins/FormatHandlerProxy.cs](src/officecli/Core/Plugins/FormatHandlerProxy.cs)
- [src/officecli/Core/Plugins/FormatHandlerSession.cs](src/officecli/Core/Plugins/FormatHandlerSession.cs)
- [src/officecli/Core/Plugins/PluginManifest.cs](src/officecli/Core/Plugins/PluginManifest.cs)
- [src/officecli/Core/Plugins/PluginProcess.cs](src/officecli/Core/Plugins/PluginProcess.cs)
- [src/officecli/Core/Plugins/PluginRegistry.cs](src/officecli/Core/Plugins/PluginRegistry.cs)
- [src/officecli/Handlers/DocumentHandlerFactory.cs](src/officecli/Handlers/DocumentHandlerFactory.cs)
- [src/officecli/McpServer.cs](src/officecli/McpServer.cs)
- [src/officecli/ResidentServer.cs](src/officecli/ResidentServer.cs)

</details>



The Core Architecture of OfficeCLI provides a unified, format-agnostic infrastructure for interacting with Microsoft Office documents (`.docx`, `.xlsx`, `.pptx`). It abstracts the complexities of the OpenXML SDK into a consistent set of interfaces and data models, enabling high-level semantic queries and mutations across Word, Excel, and PowerPoint.

## System Design Overview

The architecture is built on a three-layer model:

1. **Semantic Layer**: Provides human-readable and AI-friendly views of document content (e.g., text, outlines, or issues) via methods like `ViewAsText()` and `ViewAsAnnotated()` [src/officecli/Core/Plugins/FormatHandlerProxy.cs:28-42]().
2. **Query Layer**: Implements a path-based DOM (Document Object Model) for precise addressing, retrieval (`get`/`query`), and modification (`set`/`add`/`remove`) [src/officecli/Core/Plugins/FormatHandlerProxy.cs:63-122]().
3. **Raw Layer**: Offers direct XML access and part manipulation for low-level operations that bypass semantic abstractions [src/officecli/Core/Plugins/FormatHandlerProxy.cs:150-153]().

These layers collectively support complex manipulation workflows while enabling fallback to raw XML or plugins when necessary.

### Bridging Natural Language to Code Entities

The following diagrams illustrate how natural language input maps down to concrete code entities in OfficeCLI's core.

**Document Handler Selection**

This flow shows how a file path extension is dispatched to a specific handler implementing the `IDocumentHandler` interface through the `DocumentHandlerFactory` [src/officecli/Handlers/DocumentHandlerFactory.cs:12-98]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User command: open file.docx or file.pptx"]
        B["User command: add paragraph, set cell, query slide"]
    end

    subgraph "Code Entity Space"
        DF["DocumentHandlerFactory.Open(filePath)"]
        IH["IDocumentHandler Interface"]
        WH["WordHandler (.docx)"]
        EH["ExcelHandler (.xlsx)"]
        PH["PowerPointHandler (.pptx)"]
        FHP["FormatHandlerProxy (Plugins)"]
    end

    A -->|File extension| DF
    B -->|Operation call| IH
    DF --> IH
    IH <|-- WH
    IH <|-- EH
    IH <|-- PH
    IH <|-- FHP
```

Sources: [src/officecli/Handlers/DocumentHandlerFactory.cs:12-98](), [src/officecli/Core/IDocumentHandler.cs:12-65](), [src/officecli/Core/Plugins/FormatHandlerProxy.cs:20-160]()

**Document State to Output Formatting**

This diagram traces how internal document representations flow to CLI output, optionally formatted in JSON with warnings.

```mermaid
graph LR
    subgraph "Internal Document Representation"
        DN["DocumentNode (universal DTO)"]
    end

    subgraph "Formatting and Serialization"
        OF["OutputFormatter"]
        WC["WarningContext (captures warnings)"]
        JSC["AppJsonContext (System.Text.Json serialization)"]
    end

    subgraph "CLI Output"
        JSON["JSON envelope"]
        TXT["Plain text output"]
    end

    DN --> OF
    WC --> OF
    OF --> JSC --> JSON
    OF --> TXT
```

The `OutputFormatter` leverages `System.Text.Json` with pre-generated source code via `AppJsonContext` for efficient serialization [src/officecli/Core/OutputFormatter.cs:101-135](). It also integrates runtime warnings collected during document operations via `WarningContext`, wrapping responses in a structured envelope [src/officecli/Core/OutputFormatter.cs:79-99](), [src/officecli/Core/OutputFormatter.cs:181-193]().

Sources: [src/officecli/Core/OutputFormatter.cs:79-134](), [src/officecli/Core/OutputFormatter.cs:136-193]()

---

## Shared Infrastructure Components

### IDocumentHandler Interface and Factory

At the core lies the `IDocumentHandler` interface, a formal contract implemented by each document format handler. It defines the three-layer API including `ViewAsText()`, `Get()`, `Query()`, `Set()`, `Add()`, and `Remove()`. `DocumentHandlerFactory` validates file integrity (rejecting 0-byte files and decompression bombs) and selects the appropriate handler based on extension [src/officecli/Handlers/DocumentHandlerFactory.cs:12-65]().

For in-depth details on interface methods, plugin extension via `FormatHandlerProxy`, and rendering abstractions, see [Document Handler Interface and Factory](#2.1).

Sources: [src/officecli/Core/IDocumentHandler.cs:12-65](), [src/officecli/Handlers/DocumentHandlerFactory.cs:12-156](), [src/officecli/Core/Plugins/FormatHandlerProxy.cs:20-160]()

### DocumentNode and Path System

`DocumentNode` is the canonical data model representing any document element. It provides a path string using a 1-based XPath-like syntax for stable addressing and a format dictionary for property values. 

For specifics on the universal structure, path normalization, selector parsing, and OpenXML element mapping, see [DocumentNode and Path System](#2.2).

Sources: [src/officecli/Core/OutputFormatter.cs:25-31](), [src/officecli/Core/Plugins/FormatHandlerProxy.cs:63-81]()

### Resident Mode and Batch Execution

To improve performance, OfficeCLI uses a **Resident Mode** background process (`ResidentServer`) that keeps documents in memory via named pipes, avoiding repeated open/save costs [src/officecli/ResidentServer.cs:14-75](). The **Batch Execution** system (`CommandBuilder.Batch.cs`) allows replaying multiple operations in a single cycle with lenient JSON mappings [src/officecli/CommandBuilder.Batch.cs:50-116](), [src/officecli/BatchTypes.cs:9-65]().

For operational details, IPC protocols, and `AtomicPackageWriter`, see [Resident Mode and Batch Execution](#2.3).

Sources: [src/officecli/ResidentServer.cs:14-135](), [src/officecli/CommandBuilder.Batch.cs:50-116](), [src/officecli/BatchTypes.cs:9-65]()

### Cross-Cutting Utilities and Subsystems

OfficeCLI includes a broad set of shared infrastructure components handling specialized domains:

- **Shared Utilities and Helpers**: Cross-cutting tools including `ParseHelpers`, `EmuConverter`, `GenericXmlQuery`, and `RawXmlHelper`. See [Shared Utilities and Helpers](#2.4).
- **Chart Infrastructure**: Shared chart subsystem (`ChartHelper`, `ChartExBuilder`, `ChartPresets`, `FormulaParser`). See [Chart Infrastructure](#2.5).
- **Live Preview (Watch Server)**: SSE relay and WatchNotifier IPC for live-reload browser previews. See [Live Preview: Watch Server](#2.6).
- **Formula Evaluator and Dynamic Arrays**: Built-in Excel formula evaluation engine for write-time numeric cache population. See [Formula Evaluator and Dynamic Arrays](#2.7).
- **Diagram System**: Mermaid-to-native-shapes diagram compiler (`MermaidParser`, `DiagramCompiler`). See [Diagram System](#2.8).
- **Markdown, Import, and Template Merging**: Content ingestion paths including MarkdownParser and CSV/TSV import. See [Markdown, Import, and Template Merging](#2.9).

---

## Core Subsystems Summary

| Subsystem | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Document Handlers** | Format dispatch, plugin proxying, and core CRUD. | `DocumentHandlerFactory.cs`, `FormatHandlerProxy.cs` |
| **Path System** | DOM path addressing, 1-based indexing, and selectors. | `OutputFormatter.cs`, `CommandBuilder.Set.cs` |
| **Resident & Batch** | In-memory background server and multi-command batch execution. | `ResidentServer.cs`, `CommandBuilder.Batch.cs` |
| **Shared Utilities** | Unit conversion, color resolution, and raw XML manipulation. | `RawXmlHelper.cs`, `OutputFormatter.cs` |
| **Chart Infrastructure** | Chart building, presets, and SVG rendering across handlers. | `CommandBuilder.GetQuery.cs` |
| **Live Preview** | SSE relay and IPC for browser-based live-reload previews. | `ResidentServer.cs`, `CommandBuilder.cs` |
| **Formula Engine** | Excel formula evaluation and numeric cache population. | `ResidentServer.cs` |
| **Diagram System** | Mermaid-to-native-shapes diagram compilation. | `CommandBuilder.Add.cs` |
| **Ingestion & Templates** | Markdown parsing, CSV/TSV import, and template merging. | `CommandBuilder.Batch.cs` |

Please refer to the dedicated child pages for deep dives into each subsystem:

- [Document Handler Interface and Factory](#2.1)
- [DocumentNode and Path System](#2.2)
- [Resident Mode and Batch Execution](#2.3)
- [Shared Utilities and Helpers](#2.4)
- [Chart Infrastructure](#2.5)
- [Live Preview: Watch Server](#2.6)
- [Formula Evaluator and Dynamic Arrays](#2.7)
- [Diagram System](#2.8)
- [Markdown, Import, and Template Merging](#2.9)

---

Sources: [src/officecli/Handlers/DocumentHandlerFactory.cs:12-156](), [src/officecli/ResidentServer.cs:14-135](), [src/officecli/CommandBuilder.Batch.cs:50-116](), [src/officecli/Core/OutputFormatter.cs:136-193]()

---

