<!-- source: DeepWiki mcp.deepwiki.com · repo katana-project/slicer · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/lib/components/icons/index.ts](src/lib/components/icons/index.ts)
- [src/lib/components/pane/code/code.svelte](src/lib/components/pane/code/code.svelte)
- [src/lib/components/pane/code/index.ts](src/lib/components/pane/code/index.ts)
- [src/lib/components/pane/search/dropdown.svelte](src/lib/components/pane/search/dropdown.svelte)
- [src/lib/components/pane/search/search.svelte](src/lib/components/pane/search/search.svelte)
- [src/lib/components/pane/structure/summary.svelte](src/lib/components/pane/structure/summary.svelte)
- [src/lib/disasm/index.ts](src/lib/disasm/index.ts)
- [src/lib/event/handler.ts](src/lib/event/handler.ts)
- [src/lib/event/index.ts](src/lib/event/index.ts)
- [src/lib/script.ts](src/lib/script.ts)
- [src/lib/workspace/analysis/index.ts](src/lib/workspace/analysis/index.ts)
- [src/lib/workspace/analysis/search.ts](src/lib/workspace/analysis/search.ts)
- [src/lib/workspace/analysis/types.ts](src/lib/workspace/analysis/types.ts)
- [src/lib/workspace/analysis/worker.ts](src/lib/workspace/analysis/worker.ts)
- [src/lib/workspace/index.ts](src/lib/workspace/index.ts)
- [src/locale/en.json](src/locale/en.json)
- [vite.config.ts](vite.config.ts)

</details>



This page provides definitions for terms specific to the Slicer codebase, offering insights into their purpose, implementation, and relevant code locations.

## Entry
An `Entry` represents a single item within the workspace, such as a file, an archive, a class, or a member of a class. It encapsulates the data and metadata associated with that item.
[src/lib/workspace/index.ts:58-63]()

### EntryType
`EntryType` is an enum that categorizes the type of an `Entry`. This helps in determining how an entry should be processed or displayed.
Possible values include:
*   `FILE`: A generic file.
*   `ARCHIVE`: A compressed archive (e.g., ZIP, JAR).
*   `CLASS`: A Java class file, identified after analysis.
*   `MEMBER`: A specific method or field within a `CLASS` entry.
*   `BINARY_XML`: An Android binary XML file.
[src/lib/workspace/index.ts:30-38]()

### ClassEntry
A `ClassEntry` is a specialized `Entry` representing a Java class. It extends the base `Entry` interface with properties specific to class analysis, such as the parsed bytecode `Node`, detected `entryPoints`, and `characteristics`.
[src/lib/workspace/index.ts:70-75]()

### MemberEntry
A `MemberEntry` is a further specialization of `ClassEntry`, representing a specific method or field within a class. It includes a `member` property that holds the details of the method or field.
[src/lib/workspace/index.ts:77-80]()

## Workspace
The `Workspace` refers to the collection of all `Entry` objects currently loaded and managed by Slicer. It's where all loaded files, archives, and analyzed classes reside. The `entries` writable store holds a `Map` of entry names to `Entry` objects.
[src/lib/workspace/index.ts:171]()

## Pane
A `Pane` is a UI component that displays specific content within the Slicer application. Panes are highly customizable and can be arranged by the user. Examples include the project tree, code viewer, and search results.
[src/locale/en.json:68-72]()

## Tab
A `Tab` represents a specific view or document open within a `Pane`. Each tab has a `TabType` and can display different kinds of content, such as code, a class structure, or a graph.
[src/lib/script.ts:144-156]()

### TabPosition
`TabPosition` defines where a tab is located within the UI layout. This can influence how tabs are rendered and managed.
[src/lib/event/handler.ts:27]()

## Disassembler
A `Disassembler` is an interface for tools that convert bytecode (like Java `.class` files) into human-readable source code. Slicer supports multiple disassembler backends.
[src/lib/disasm/index.ts:11-22]()

### Built-in Disassemblers
Slicer includes several built-in disassemblers, each with its own strengths and characteristics:
*   **JASM**: A custom disassembler for Java bytecode, often used for low-level views.
    [src/lib/disasm/builtin/jasm.ts]()
*   **CFR**: A popular Java decompiler.
    [src/lib/disasm/builtin/cfr.ts]()
*   **Procyon**: Another well-known Java decompiler.
    [src/lib/disasm/builtin/procyon.ts]()
*   **Vineflower (VF)**: A modern Java decompiler.
    [src/lib/disasm/builtin/vf.ts]()
*   **Slicer**: A custom disassembler, likely for specific internal representations or optimizations.
    [src/lib/disasm/builtin/slicer.ts]()

These disassemblers are managed by the `all` writable store in `src/lib/disasm/index.ts:24-32` and can be added or removed dynamically.

## Interpretation
`Interpretation` defines how the content of an `Entry` is displayed in the code pane. This enum dictates the rendering mode, such as plain text, hexadecimal, or decompiled class code.
[src/lib/components/pane/code/index.ts:8-13]()

### Interpretation Detection
The `detectInterpretation` function determines the most suitable `Interpretation` for a given `Entry` based on its type and extension.
[src/lib/components/pane/code/index.ts:34-41]()

## Transformer
A `Transformer` is a mechanism to modify the bytecode or data of an `Entry`. These can be used for various purposes, such as deobfuscation or code manipulation. Transformers can be applied at different `TransformationPoint`s in the analysis pipeline.
[src/lib/workspace/analysis/transform.ts]()

## Mapping
`Mapping` refers to the process and data used to rename obfuscated identifiers (like class, method, and field names) back to their original, more readable names. Slicer supports various mapping formats.
[src/lib/workspace/analysis/mapping/index.ts]()

## AnalysisState
`AnalysisState` is an enum that tracks the current level of analysis performed on an `Entry`.
*   `NONE`: No analysis has been performed.
*   `PARTIAL`: Basic analysis has been completed (e.g., magic header detection, basic class parsing).
*   `FULL`: Comprehensive analysis, including full class node parsing and characteristic detection.
[src/lib/workspace/analysis/index.ts:17-21]()

## EntryPointType
`EntryPointType` is an enum that identifies common entry points in Java applications, such as `main` methods, Java agents, or specific plugin entry points for platforms like Bukkit, BungeeCord, Velocity, Forge, and Fabric. These are detected during the analysis phase.
[src/lib/workspace/analysis/types.ts:10-20]()
[src/lib/components/pane/structure/summary.svelte:134-141]()

## CharacteristicType
`CharacteristicType` is an enum that describes notable characteristics of a class, such as whether it's an annotation, enum, interface, or if it contains native methods. These are also detected during analysis.
[src/lib/workspace/analysis/types.ts:20]()
[src/lib/components/pane/structure/summary.svelte:142]()

## ProtoScript
A `ProtoScript` is an internal representation of a user-provided script before it is fully loaded and executed. It contains metadata like the script's URL, name, ID, and its current `ScriptState`.
[src/lib/script.ts:72-79]()

### ScriptState
`ScriptState` indicates the current status of a `ProtoScript`.
*   `UNLOADED`: The script is not active.
*   `LOADED`: The script has been successfully loaded and is active.
*   `FAILED`: The script failed to load or execute.
[src/lib/script.ts:66-70]()

## ScriptContext
`ScriptContext` provides the API and environment for user-defined scripts to interact with Slicer. It exposes various functionalities, such as workspace manipulation, UI interactions, and event handling.
[src/lib/script.ts:55]()

## Cancellable
A `Cancellable` is a utility type that wraps an asynchronous operation, allowing it to be cancelled before completion. This is crucial for long-running tasks like disassembling large files or performing extensive searches, preventing resource waste and improving responsiveness.
[src/lib/utils/index.ts:10]()
[src/lib/disasm/index.ts:4]()
[src/lib/components/pane/code/code.svelte:28]()

## Persisted Store
A `persisted store` is a Svelte store whose value is automatically saved to and loaded from persistent storage (e.g., `localStorage` or `IndexedDB`). This allows user preferences and application state to persist across browser sessions.
[src/lib/state.ts]()

## GraphType
`GraphType` is an enum used to specify the type of graph to be displayed, such as a control flow graph, call graph, or inheritance graph.
[src/lib/workspace/analysis/graphs/types.ts]()

## HPROF
`HPROF` refers to the Heap Profiling format, a binary format used to dump the Java heap. Slicer can parse and analyze HPROF files.
[src/lib/reader/hprof.ts]()

## AXML
`AXML` stands for Android Binary XML. This is a compact binary representation of XML files used in Android applications (e.g., `AndroidManifest.xml`, layout files). Slicer can interpret and display these files.
[src/lib/reader/axml.ts]()
[src/lib/components/pane/code/index.ts:81-89]()

## JASM
`JASM` is a custom disassembler backend for Java bytecode, developed as part of the Katana Project. It provides a low-level, assembly-like view of Java class files.
[package.json:30]()
[vite.config.ts:22]()
[src/lib/disasm/builtin/jasm.ts]()

## Analysis Worker
An `AnalysisWorker` is a Web Worker responsible for performing computationally intensive analysis tasks in the background, preventing the main UI thread from freezing. These workers handle tasks like bytecode parsing, entry point detection, and characteristic collection.
[src/lib/workspace/analysis/worker.ts]()
[src/lib/workspace/analysis/index.ts:12-13]()

## SearchQuery
A `SearchQuery` object defines the parameters for a search operation within the workspace. It includes the `QueryType` (e.g., string, regex), the search `value`, `SearchMode` (e.g., partial match, exact match), and whether to search for `ref`erences.
[src/lib/workspace/analysis/search.ts:10-15]()
[src/lib/components/pane/search/search.svelte:51]()

## SearchMode
`SearchMode` specifies how the search query should be matched against the content.
*   `PARTIAL_MATCH`: Matches if the query is a substring.
*   `EXACT_MATCH`: Matches only if the query is identical.
*   `REGEX`: Treats the query as a regular expression.
[src/lib/workspace/analysis/search.ts:17-21]()
[src/lib/components/pane/search/search.svelte:26]()

## SearchResult
A `SearchResult` object contains the details of a single match found during a search operation, including the `entry` where it was found and the matched `value`.
[src/lib/workspace/analysis/search.ts:23-26]()
[src/lib/components/pane/search/search.svelte:29]()

## QueryType
`QueryType` defines the nature of the search query.
*   `STRING`: A plain text string.
*   `REGEX`: A regular expression.
[src/lib/workspace/analysis/search.ts:28-31]()
[src/lib/components/pane/search/search.svelte:25]()

## Code Pointers Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Entry["Entry (File, Archive, Class, Member)"]
        NL_EntryType["EntryType (FILE, ARCHIVE, CLASS, MEMBER, BINARY_XML)"]
        NL_ClassEntry["ClassEntry (Java Class)"]
        NL_MemberEntry["MemberEntry (Method/Field)"]
        NL_Workspace["Workspace (Collection of Entries)"]
        NL_Pane["Pane (UI Component)"]
        NL_Tab["Tab (View within a Pane)"]
        NL_TabPosition["TabPosition (Tab Layout)"]
        NL_Disassembler["Disassembler (Bytecode to Source)"]
        NL_Interpretation["Interpretation (Content Display Mode)"]
        NL_Transformer["Transformer (Bytecode Modifier)"]
        NL_Mapping["Mapping (Deobfuscation Data)"]
        NL_AnalysisState["AnalysisState (Analysis Progress)"]
        NL_EntryPointType["EntryPointType (App Entry Points)"]
        NL_CharacteristicType["CharacteristicType (Class Properties)"]
        NL_ProtoScript["ProtoScript (Script Definition)"]
        NL_ScriptState["ScriptState (Script Status)"]
        NL_ScriptContext["ScriptContext (Script API)"]
        NL_Cancellable["Cancellable (Cancelable Async Ops)"]
        NL_PersistedStore["Persisted Store (Persistent State)"]
        NL_GraphType["GraphType (Type of Graph)"]
        NL_HPROF["HPROF (Heap Dump Format)"]
        NL_AXML["AXML (Android Binary XML)"]
        NL_JASM["JASM (Custom Java Disassembler)"]
        NL_AnalysisWorker["Analysis Worker (Background Analysis)"]
        NL_SearchQuery["SearchQuery (Search Parameters)"]
        NL_SearchMode["SearchMode (Match Type)"]
        NL_SearchResult["SearchResult (Single Match)"]
        NL_QueryType["QueryType (Query Format)"]
    end

    subgraph "Code Entity Space"
        CE_Entry["Entry interface (src/lib/workspace/index.ts:58-63)"]
        CE_EntryType["EntryType enum (src/lib/workspace/index.ts:30-38)"]
        CE_ClassEntry["ClassEntry interface (src/lib/workspace/index.ts:70-75)"]
        CE_MemberEntry["MemberEntry interface (src/lib/workspace/index.ts:77-80)"]
        CE_EntriesStore["entries writable store (src/lib/workspace/index.ts:171)"]
        CE_PaneLocale["pane.* locale keys (src/locale/en.json:68-72)"]
        CE_TabInterface["Tab interface (src/lib/script.ts:144-156)"]
        CE_TabPositionEnum["TabPosition enum (src/lib/event/handler.ts:27)"]
        CE_DisassemblerInterface["Disassembler interface (src/lib/disasm/index.ts:11-22)"]
        CE_InterpretationEnum["Interpretation enum (src/lib/components/pane/code/index.ts:8-13)"]
        CE_DetectInterpretationFn["detectInterpretation() (src/lib/components/pane/code/index.ts:34-41)"]
        CE_TransformFn["transform() (src/lib/workspace/analysis/transform.ts)"]
        CE_MappingsStore["mappings writable store (src/lib/workspace/analysis/mapping/index.ts)"]
        CE_AnalysisStateEnum["AnalysisState enum (src/lib/workspace/analysis/index.ts:17-21)"]
        CE_EntryPointTypeEnum["EntryPointType enum (src/lib/workspace/analysis/types.ts:10-20)"]
        CE_CharacteristicTypeEnum["CharacteristicType enum (src/lib/workspace/analysis/types.ts:22-30)"]
        CE_ProtoScriptInterface["ProtoScript interface (src/lib/script.ts:72-79)"]
        CE_ScriptStateEnum["ScriptState enum (src/lib/script.ts:66-70)"]
        CE_ScriptContextInterface["ScriptContext interface (src/lib/script.ts:55)"]
        CE_CancellableType["Cancellable type (src/lib/utils/index.ts:10)"]
        CE_PersistedStoreFn["persisted store functions (src/lib/state.ts)"]
        CE_GraphTypeEnum["GraphType enum (src/lib/workspace/analysis/graphs/types.ts)"]
        CE_HPROFReader["HPROF reader (src/lib/reader/hprof.ts)"]
        CE_AXMLReader["AXML reader (src/lib/reader/axml.ts)"]
        CE_JASMDep["@run-slicer/jasm (package.json:30)"]
        CE_AnalysisWorkerClass["AnalysisWorker class (src/lib/workspace/analysis/worker.ts)"]
        CE_SearchQueryInterface["SearchQuery interface (src/lib/workspace/analysis/search.ts:10-15)"]
        CE_SearchModeEnum["SearchMode enum (src/lib/workspace/analysis/search.ts:17-21)"]
        CE_SearchResultInterface["SearchResult interface (src/lib/workspace/analysis/search.ts:23-26)"]
        CE_QueryTypeEnum["QueryType enum (src/lib/workspace/analysis/search.ts:28-31)"]
    end

    NL_Entry --> CE_Entry
    NL_EntryType --> CE_EntryType
    NL_ClassEntry --> CE_ClassEntry
    NL_MemberEntry --> CE_MemberEntry
    NL_Workspace --> CE_EntriesStore
    NL_Pane --> CE_PaneLocale
    NL_Tab --> CE_TabInterface
    NL_TabPosition --> CE_TabPositionEnum
    NL_Disassembler --> CE_DisassemblerInterface
    NL_Interpretation --> CE_InterpretationEnum
    NL_Interpretation --> CE_DetectInterpretationFn
    NL_Transformer --> CE_TransformFn
    NL_Mapping --> CE_MappingsStore
    NL_AnalysisState --> CE_AnalysisStateEnum
    NL_EntryPointType --> CE_EntryPointTypeEnum
    NL_CharacteristicType --> CE_CharacteristicTypeEnum
    NL_ProtoScript --> CE_ProtoScriptInterface
    NL_ScriptState --> CE_ScriptStateEnum
    NL_ScriptContext --> CE_ScriptContextInterface
    NL_Cancellable --> CE_CancellableType
    NL_PersistedStore --> CE_PersistedStoreFn
    NL_GraphType --> CE_GraphTypeEnum
    NL_HPROF --> CE_HPROFReader
    NL_AXML --> CE_AXMLReader
    NL_JASM --> CE_JASMDep
    NL_AnalysisWorker --> CE_AnalysisWorkerClass
    NL_SearchQuery --> CE_SearchQueryInterface
    NL_SearchMode --> CE_SearchModeEnum
    NL_SearchResult --> CE_SearchResultInterface
    NL_QueryType --> CE_QueryTypeEnum
```
Sources:
[src/lib/workspace/index.ts:58-63]()
[src/lib/workspace/index.ts:30-38]()
[src/lib/workspace/index.ts:70-75]()
[src/lib/workspace/index.ts:77-80]()
[src/lib/workspace/index.ts:171]()
[src/locale/en.json:68-72]()
[src/lib/script.ts:144-156]()
[src/lib/event/handler.ts:27]()
[src/lib/disasm/index.ts:11-22]()
[src/lib/components/pane/code/index.ts:8-13]()
[src/lib/components/pane/code/index.ts:34-41]()
[src/lib/workspace/analysis/transform.ts]()
[src/lib/workspace/analysis/mapping/index.ts]()
[src/lib/workspace/analysis/index.ts:17-21]()
[src/lib/workspace/analysis/types.ts:10-20]()
[src/lib/components/pane/structure/summary.svelte:134-141]()
[src/lib/workspace/analysis/types.ts:20]()
[src/lib/components/pane/structure/summary.svelte:142]()
[src/lib/script.ts:72-79]()
[src/lib/script.ts:66-70]()
[src/lib/script.ts:55]()
[src/lib/utils/index.ts:10]()
[src/lib/disasm/index.ts:4]()
[src/lib/components/pane/code/code.svelte:28]()
[src/lib/state.ts]()
[src/lib/workspace/analysis/graphs/types.ts]()
[src/lib/reader/hprof.ts]()
[src/lib/reader/axml.ts]()
[src/lib/components/pane/code/index.ts:81-89]()
[package.json:30]()
[vite.config.ts:22]()
[src/lib/disasm/builtin/jasm.ts]()
[src/lib/workspace/analysis/worker.ts]()
[src/lib/workspace/analysis/index.ts:12-13]()
[src/lib/workspace/analysis/search.ts:10-15]()
[src/lib/components/pane/search/search.svelte:51]()
[src/lib/workspace/analysis/search.ts:17-21]()
[src/lib/components/pane/search/search.svelte:26]()
[src/lib/workspace/analysis/search.ts:23-26]()
[src/lib/components/pane/search/search.svelte:29]()
[src/lib/workspace/analysis/search.ts:28-31]()
[src/lib/components/pane/search/search.svelte:25]()

## Data Flow for Code Pane Interpretation

```mermaid
graph TD
    A[User opens Entry in Code Pane] --> B{Entry Type?};

    B -- "EntryType.CLASS or EntryType.MEMBER" --> C[detectInterpretation(Entry) -> Interpretation.CLASS];
    B -- "EntryType.BINARY_XML" --> D[detectInterpretation(Entry) -> Interpretation.BINARY_XML];
    B -- "Other EntryType" --> E[detectInterpretation(Entry) -> Interpretation.TEXT or Interpretation.HEX];

    C --> F[User selects Disassembler];
    D --> G[AXML Reader Worker];
    E --> H[Text/Hex Reader Worker];

    F --> I[disassemble(ClassEntry, Disassembler) or disassembleMethod(MemberEntry, Member, Disassembler)];
    I --> J{Disassembler Cache?};
    J -- "Cache Hit" --> K[Return Cached Value];
    J -- "Cache Miss" --> L[Disassembler Worker (e.g., JASM, CFR, VF, Procyon)];

    L --> M[Raw Disassembly Output];
    K --> N[CodeMirror Editor];
    M --> N;
    G --> N;
    H --> N;

    N --> O[Code Pane UI (src/lib/components/pane/code/code.svelte)];

    subgraph "Code Entities"
        CE_Entry["Entry (src/lib/workspace/index.ts:58-63)"]
        CE_EntryType["EntryType (src/lib/workspace/index.ts:30-38)"]
        CE_InterpretationEnum["Interpretation (src/lib/components/pane/code/index.ts:8-13)"]
        CE_DetectInterpretationFn["detectInterpretation() (src/lib/components/pane/code/index.ts:34-41)"]
        CE_DisassemblerInterface["Disassembler (src/lib/disasm/index.ts:11-22)"]
        CE_DisassembleFn["disassemble() (src/lib/disasm/index.ts:129-140)"]
        CE_DisassembleMethodFn["disassembleMethod() (src/lib/disasm/index.ts:142-160)"]
        CE_DisassemblerCache["DisassemblyCache (src/lib/disasm/index.ts:59-61)"]
        CE_AXMLWorker["w.axml() (src/lib/components/pane/code/index.ts:81-89)"]
        CE_HexWorker["w.hex() (src/lib/components/pane/code/index.ts:79-80)"]
        CE_CodeEditorComponent["CodeEditor (src/lib/components/editor/editor.svelte)"]
        CE_CodePaneSvelte["code.svelte (src/lib/components/pane/code/code.svelte)"]
    end

    A --> CE_Entry;
    B --> CE_EntryType;
    C --> CE_InterpretationEnum;
    D --> CE_InterpretationEnum;
    E --> CE_InterpretationEnum;
    B --> CE_DetectInterpretationFn;
    F --> CE_DisassemblerInterface;
    I --> CE_DisassembleFn;
    I --> CE_DisassembleMethodFn;
    J --> CE_DisassemblerCache;
    G --> CE_AXMLWorker;
    H --> CE_HexWorker;
    N --> CE_CodeEditorComponent;
    O --> CE_CodePaneSvelte;
```
Sources:
[src/lib/workspace/index.ts:58-63]()
[src/lib/workspace/index.ts:30-38]()
[src/lib/components/pane/code/index.ts:8-13]()
[src/lib/components/pane/code/index.ts:34-41]()
[src/lib/disasm/index.ts:11-22]()
[src/lib/disasm/index.ts:129-140]()
[src/lib/disasm/index.ts:142-160]()
[src/lib/disasm/index.ts:59-61]()
[src/lib/components/pane/code/index.ts:81-89]()
[src/lib/components/pane/code/index.ts:79-80]()
[src/lib/components/editor/editor.svelte]()
[src/lib/components/pane/code/code.svelte]()