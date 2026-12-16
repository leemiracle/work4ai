<!-- source: DeepWiki mcp.deepwiki.com · repo limneos/classdump-dyld · page 2 Core Dumping Engine · fetched 2026-11-16 -->

# Core Dumping Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classdumpdyldlib/classdumpdyldlib.xm](classdumpdyldlib/classdumpdyldlib.xm)
- [main.xm](main.xm)

</details>



The **Core Dumping Engine** is the central pipeline responsible for inspecting Mach-O binaries, traversing runtime images, and extracting Objective-C metadata, structures, protocols, and methods. This pipeline is shared across both primary deliverables of `classdump-dyld`: the standalone command-line interface tool and the injectable library.

For a comprehensive breakdown of the individual components that comprise this engine, refer to the child pages:
- [CLI Tool Entrypoint (main.xm)](#2.1) — Argument parsing, recursive directory sweeps, shared cache mmapping, and dispatching.
- [parseImage and Runtime Metadata Extraction](#2.2) — Dynamic image loading, runtime metadata queries, and header generation.
- [Injectable Library (classdumpdyldlib.xm)](#2.3) — Constructor initialization, in-process extraction, and C/Cycript API integrations.

---

## Pipeline Architecture Overview

The dumping engine operates by locating target images—either via file paths, directory recursion, dyld shared caches, or the active process runtime—and forwarding them to a unified parsing routine. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Command Execution"]
        Runtime["In-Process Runtime / Cycript"]
        Cache["dyld Shared Cache"]
    end

    subgraph "Code Entity Space"
        Main["main.xm:main()"]
        Lib["classdumpdyldlib.xm:constructor"]
        ListDir["main.xm:list_dir()"]
        ParseImg["parseImage()"]
        Extract["objc_copyClassNamesForImage()"]
    end

    CLI --> Main
    Runtime --> Lib
    Cache --> ListDir
    Main --> ListDir
    Main --> ParseImg
    Lib --> ParseImg
    ListDir --> ParseImg
    ParseImg --> Extract
```
*Diagram 1: Core Dumping Engine pipeline bridging high-level invocation methods to code entities.*

Sources: [main.xm:20-88](), [classdumpdyldlib.xm:115-157]()

---

## Sub-Components and Child Page Summaries

### 2.1 CLI Tool Entrypoint (`main.xm`)
The command-line tool initializes execution inside `main.xm`, where command-line flags are parsed and recursive directory traversal is managed via `list_dir` [main.xm:1-88](). When dealing with iOS system frameworks or custom root directories, it coordinates dyld shared cache parsing or falls back to standard file system scans.

For detailed information on argument handling, directory filtering rules, and shared cache parsing logic, see [CLI Tool Entrypoint (main.xm)](#2.1).

Sources: [main.xm:1-1604]()

### 2.2 `parseImage` and Runtime Metadata Extraction
At the heart of the engine is `parseImage`, which interfaces directly with the Objective-C runtime [classdumpdyldlib.xm:115-209](). It ensures libraries are loaded using `dlopen` or `dlopen_preflight`, queries class counts via `objc_copyClassNamesForImage`, and iterates through instance variables, properties, protocols, and methods to synthesize compilable header files, `-Structs.h`, and `-Symbols.h`.

For detailed information on runtime symbol querying, type encoding analysis, and header formatting, see [parseImage and Runtime Metadata Extraction](#2.2).

Sources: [classdumpdyldlib.xm:115-209]()

### 2.3 Injectable Library (`classdumpdyldlib.xm`)
The injectable library (`libclassdump-dyld.dylib`) utilizes constructor-driven entrypoints to execute dumps directly within the address space of a target host application [classdumpdyldlib.xm:1-114](). It exposes a C-based API and integrates with Cycript to allow interactive runtime class dumping.

For detailed information on constructor initialization, export definitions, and output path configuration, see [Injectable Library (classdumpdyldlib.xm)](#2.3).

Sources: [classdumpdyldlib.xm:1-114]()

---

## Control Flow & Execution Mapping

```mermaid
graph TD
    subgraph "Execution Dispatch"
        Entry["Invocation Source"]
        Filter["Target Validation & Skip Check"]
        Parse["parseImage()"]
        Write["Header File Generation"]
    end

    Entry --> Filter
    Filter --> Parse
    Parse --> Write
```
*Diagram 2: High-level control flow from invocation to disk output.*

Sources: [main.xm:88-160](), [classdumpdyldlib.xm:115-209]()

---

