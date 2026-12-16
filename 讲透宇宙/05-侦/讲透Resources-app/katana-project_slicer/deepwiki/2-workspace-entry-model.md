<!-- source: DeepWiki mcp.deepwiki.com · repo katana-project/slicer · page 2 Workspace & Entry Model · fetched 2026-11-16 -->

# Workspace & Entry Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/icons/index.ts](src/lib/components/icons/index.ts)
- [src/lib/components/pane/structure/summary.svelte](src/lib/components/pane/structure/summary.svelte)
- [src/lib/workspace/analysis/types.ts](src/lib/workspace/analysis/types.ts)
- [src/lib/workspace/index.ts](src/lib/workspace/index.ts)

</details>



The Workspace in slicer is the central hub for all loaded data, its representation, and the subsequent analysis. This page provides a high-level overview of how data is ingested, transformed into `Entry` objects, and managed within the application. Detailed explanations of each component are provided in the linked child pages.

## Data Loading and Entry Representation

slicer can load various types of data, including individual files, ZIP archives, and remote resources. Once loaded, this raw data is abstracted and represented as `Entry` objects. An `Entry` is a fundamental data structure that encapsulates the raw data along with metadata such as its type, name, and current analysis state. Different types of entries exist to represent specific data structures, such as `ClassEntry` for Java class files and `MemberEntry` for individual class members. The system also supports aliases and transformations, allowing for flexible data handling and renaming.

For details, see [Entries, Data Sources and Loading](#2.1).

### Entry Object Model

The core `Entry` interface and its specialized forms are defined in [src/lib/workspace/index.ts:58-80]().

```typescript
export interface Entry extends Named {
    type: EntryType;
    parent?: Entry;
    data: Data;
    state: AnalysisState;
}

export interface ArchiveEntry extends Entry {
    type: EntryType.ARCHIVE;
    archive: Zip;
}

export interface ClassEntry extends Entry {
    type: EntryType.CLASS | EntryType.MEMBER;
    node: Node;
    entryPoints: EntryPointType[];
    characteristics: CharacteristicType[];
}

export interface MemberEntry extends ClassEntry {
    type: EntryType.MEMBER;
    member: Member;
}
```

The `EntryType` enum categorizes the nature of the data:
```typescript
export const enum EntryType {
    FILE = "file",
    ARCHIVE = "archive",

    // post-analysis types
    CLASS = "class",
    MEMBER = "member",
    BINARY_XML = "binary_xml",
}
```
Sources: [src/lib/workspace/index.ts:30-38]()

### Entry Lifecycle Diagram

```mermaid
graph TD
    A[Raw Data] --> B{Data Source};
    B -- "File/URL" --> C[Data Abstraction (Data)];
    C --> D[Entry Creation (Entry)];
    D -- "Type: FILE, ARCHIVE" --> E[Initial Analysis (AnalysisState.NONE)];
    E -- "Analyze (analyze())" --> F[Full Analysis (AnalysisState.FULL)];
    F -- "Class File" --> G[ClassEntry];
    F -- "Member" --> H[MemberEntry];
    F -- "Binary XML" --> I[BinaryXmlEntry];
    G -- "Transform (transform())" --> J[Transformed ClassEntry];
    H -- "Transform (transform())" --> K[Transformed MemberEntry];
    J --> L[Workspace (entries store)];
    K --> L;
    I --> L;
    D -- "Alias (aliasEntry())" --> M[Aliased Entry];
    M --> L;

    subgraph "Code Entities"
        B -- "fileData(), memoryData(), zipData()" --> C;
        C -- "Entry interface" --> D;
        D -- "EntryType enum" --> D;
        E -- "analyze(), AnalysisState" --> F;
        G -- "ClassEntry interface" --> G;
        H -- "MemberEntry interface" --> H;
        J -- "transform()" --> J;
        K -- "transform()" --> K;
        L -- "entries writable store" --> L;
        M -- "aliasEntry()" --> M;
    end
```
Sources: [src/lib/workspace/index.ts:58-80](), [src/lib/workspace/index.ts:30-38](), [src/lib/workspace/index.ts:27](), [src/lib/workspace/index.ts:150-163](), [src/lib/workspace/index.ts:171]()

## Format Readers

The `reader/` subsystem is responsible for parsing and interpreting various file formats. This includes specialized readers for common binary formats like hexadecimal data, Android binary XML, and HPROF heap dumps. To maintain application responsiveness, computationally intensive parsing tasks are often offloaded to Web Workers.

For details, see [Format Readers](#2.2).

## JDK Classpath & Source Lookup

slicer provides support for managing the JDK classpath, which is crucial for accurate Java bytecode analysis and decompilation. This subsystem assists in resolving source code for disassembled classes and includes helpers for parsing Java language constructs. This enables features like displaying original source code alongside bytecode and providing context-aware analysis.

For details, see [JDK Classpath & Source Lookup](#2.3).

## Workspace Management

The `entries` writable store [src/lib/workspace/index.ts:171]() holds all currently loaded `Entry` objects. This store is central to the workspace, allowing other parts of the application to access and manipulate the loaded data. The workspace also manages background analysis tasks and reacts to changes in mappings, triggering re-analysis when necessary [src/lib/workspace/index.ts:181-195]().

### Entry Point and Characteristic Types

`ClassEntry` objects can have associated `EntryPointType` and `CharacteristicType` values, which are used to identify specific behaviors or roles of a class. These types are defined in [src/lib/workspace/analysis/types.ts:1-20]().

```typescript
export enum EntryPointType {
    MAIN = "main",
    AGENT = "agent",
    MINECRAFT_BUKKIT = "minecraft.bukkit",
    MINECRAFT_BUNGEE = "minecraft.bungee",
    MINECRAFT_VELOCITY = "minecraft.velocity",
    MINECRAFT_FORGE = "minecraft.forge",
    MINECRAFT_FABRIC = "minecraft.fabric",
}

export enum CharacteristicType {
    CLASS_LOADING = "class-loading",
    ENCRYPTION = "encryption",
    FILE_IO = "file-io",
    NETWORK_IO = "network-io",
    OBJECT_SERDES = "object-serdes",
    REFLECTION = "reflection",
    NATIVE_CODE = "native-code",
    PROCESS_MANIPULATION = "process-manipulation",
}
```
These types are used throughout the UI, for example, in the structure pane summary to group and display classes by their identified entry points and characteristics [src/lib/components/pane/structure/summary.svelte:31-73](). Icons are also provided for these types [src/lib/components/icons/index.ts:125-137]().

### Workspace Data Flow

```mermaid
graph TD
    A[User Action: Load File/Archive] --> B(Data Sources);
    B -- "fileData(), zipData(), memoryData()" --> C[Data Abstraction (Data)];
    C --> D[Entry Creation];
    D -- "EntryType.FILE, EntryType.ARCHIVE" --> E[entries writable store];
    E -- "New/Updated Entries" --> F[Analysis Pipeline];
    F -- "analyze(), analyzeBackground()" --> G[AnalysisState Update];
    G -- "ClassEntry, MemberEntry" --> E;
    E -- "mappings.subscribe()" --> F;
    F -- "transform()" --> H[Transformed Entry];
    H --> E;
    E -- "derived stores (classes)" --> I[UI Components];
    I -- "entryIcon(), classIcon()" --> J[Icon Rendering];
    I -- "handler.open(entry)" --> K[Tab/Pane Display];

    subgraph "Code Entities"
        B -- "src/lib/workspace/data.ts" --> C;
        D -- "Entry interface" --> D;
        E -- "src/lib/workspace/index.ts:171" --> E;
        F -- "src/lib/workspace/analysis/index.ts" --> F;
        G -- "AnalysisState enum" --> G;
        H -- "src/lib/workspace/index.ts:82-104" --> H;
        I -- "src/lib/components/pane/structure/summary.svelte" --> I;
        J -- "src/lib/components/icons/index.ts:119-142" --> J;
        K -- "src/lib/event/handler.ts" --> K;
    end
```
Sources: [src/lib/workspace/index.ts:171](), [src/lib/workspace/index.ts:181-195](), [src/lib/workspace/analysis/types.ts:1-20](), [src/lib/components/pane/structure/summary.svelte:31-73](), [src/lib/components/icons/index.ts:125-137](), [src/lib/workspace/index.ts:82-104]()

---

