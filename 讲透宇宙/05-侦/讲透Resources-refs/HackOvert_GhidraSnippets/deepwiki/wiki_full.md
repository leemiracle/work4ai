# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



*Ghidra Snippets* is a technical collection of Python (Jython) examples designed to demonstrate the practical application of [Ghidra](https://ghidra-sre.org/) APIs [README.md:1-2](). It serves as a reference for reverse engineers and security researchers looking to automate binary analysis tasks, ranging from simple program inspection to complex P-Code emulation.

The repository bridges the gap between Ghidra's high-level convenience wrappers and its underlying Java class hierarchy, providing a path for developers to transition from basic scripting to advanced module development [README.md:2-4]().

### API Ecosystem Mapping

The following diagram illustrates how the codebase maps natural language analysis concepts to specific Ghidra code entities and API tiers.

**Code Entity Mapping: API Tiers**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simple Scripting"]
        B["Low-level Analysis"]
        C["Debugging"]
    end

    subgraph "Code Entity Space"
        direction LR
        FlatAPI["FlatProgramAPI"]
        FlatDec["FlatDecompilerAPI"]
        FlatDbg["FlatDebuggerAPI"]
        Complex["Complex API (Ghidra Core)"]
    end

    A --> FlatAPI
    A --> FlatDec
    B --> Complex
    C --> FlatDbg

    FlatAPI -.-> [README.md:121-137]
    FlatDec -.-> [README.md:167-182]
    FlatDbg -.-> [README.md:22-22]
```
**Sources:** [README.md:1-2](), [README.md:121-126](), [README.md:167-168]()

---

### Getting Started

To use these snippets, users typically operate within the Ghidra Script Manager. The primary entry point for any script is the `GhidraState`, which provides access to the `currentProgram`, `currentAddress`, and other environment variables [README.md:130-131]().

For detailed setup instructions, environment configuration, and tips on accessing the built-in documentation via **Help → Ghidra API Help**, see [Getting Started](#1.1).

**Sources:** [README.md:8-9](), [README.md:130-132]()

---

### API Tiers: Flat API vs. Complex API

GhidraSnippets categorizes development into two primary tiers:

1.  **Flat APIs**: Stable, simplified wrappers like `FlatProgramAPI`, `FlatDecompilerAPI`, and `FlatDebuggerAPI`. These are recommended for most common tasks due to their ease of use [README.md:121-123]().
2.  **Complex API**: The full Ghidra Java class hierarchy. This is used when the Flat APIs lack the necessary granularity, such as direct P-Code manipulation or custom AST plotting [README.md:4-4]().

For a comparison of these tiers and guidance on when to transition from one to the other, see [API Tiers: Flat API vs. Complex API](#1.2).

**Sources:** [README.md:2-4](), [README.md:121-123]()

---

### Analysis Workflow

The snippets are organized to follow a standard reverse engineering workflow, moving from high-level project management to deep instruction-level analysis.

**Analysis Entity Relationship**
```mermaid
graph TD
    subgraph "Data Model"
        Project["GhidraProject"]
        Program["ProgramDB"]
        Function["FunctionDB"]
    end

    subgraph "Analysis Components"
        Decompiler["DecompInterface"]
        PCode["PcodeOpAST"]
        Emulator["EmulatorHelper"]
    end

    Project -- "contains" --> Program
    Program -- "contains" --> Function
    Function -- "analyzed by" --> Decompiler
    Decompiler -- "produces" --> PCode
    PCode -- "emulated by" --> Emulator

    Project -.-> [README.md:29-30]
    Program -.-> [README.md:38-39]
    Function -.-> [README.md:46-52]
    PCode -.-> [README.md:101-102]
```

| Section | Description |
| :--- | :--- |
| **Projects & Programs** | Managing `GhidraProject` and inspecting `ProgramDB` properties like memory sections. |
| **Function Analysis** | Enumerating functions and performing cross-reference (XREF) analysis. |
| **Instructions & Blocks** | Low-level traversal of `InstructionDB` and `BasicBlockModel`. |
| **Decompiler Interface** | Leveraging `DecompInterface` for C-style output and variable recovery. |
| **P-Code & Emulation** | Static analysis of `PcodeOp` and dynamic execution via `EmulatorHelper`. |

**Sources:** [README.md:27-112](), [README.md:171-175]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the setup and execution of Ghidra scripts using the Jython (Python 2.7) environment. It covers the essential entry points for script execution, methods for accessing comprehensive API documentation, and the foundational `GhidraState` object that facilitates interaction between the Ghidra UI and the underlying data model.

## The Ghidra Scripting Environment

Ghidra scripts are primarily written in Java or Python (via Jython). The environment provides a bridge between the script and the active Ghidra session. Every script executed within the Ghidra GUI has access to a set of pre-defined state variables and utility methods provided by the `GhidraScript` base class.

### Accessing API Documentation

Developing effective scripts requires navigating the extensive Ghidra class hierarchy. Documentation can be accessed through three primary channels:

1.  **Local API Help**: Within the Ghidra UI, navigate to **Help** $\rightarrow$ **Ghidra API Help**. This opens a local Javadoc viewer containing the documentation for the specific version of Ghidra currently installed `[README.md:8-8]()`.
2.  **Online Reference**: The community-maintained site [ghidra.re](https://ghidra.re/ghidra_docs/api/index.html) provides a searchable online version of the API docs `[README.md:9-9]()`.
3.  **Introspection**: Since Jython is interactive, you can use the `dir()` function to inspect objects at runtime to see available methods and fields `[README.md:134-134]()`.

### The Script Entry Point: GhidraState

The `GhidraState` object is the primary mechanism for a script to identify its context, such as which program is currently open or what address the user has selected in the Listing view.

In the Python environment, the `getState()` function returns the current `GhidraState` instance. This object is used to retrieve the `Program` object, which is the root for most analysis tasks `[README.md:130-131]()`.

#### Execution Data Flow

The following diagram illustrates how a script transitions from the Ghidra environment into the specific API tiers used in the snippets.

**Script Initialization Flow**
```mermaid
graph TD
    subgraph "Ghidra Environment"
        ENV["Ghidra UI Session"]
    end

    subgraph "Entry Point Entities"
        GS["GhidraState (via getState())"]
        GP["currentProgram (ProgramDB)"]
    end

    subgraph "API Initialization"
        FP["FlatProgramAPI"]
        FD["FlatDecompilerAPI"]
        CA["Complex API (Direct Java Calls)"]
    end

    ENV --> GS
    GS -->|getCurrentProgram| GP
    GP --> FP
    FP --> FD
    GP --> CA
```
**Sources:** `[README.md:128-137]()`, `[README.md:171-175]()`

## Initializing the Flat APIs

The `FlatProgramAPI` and `FlatDecompilerAPI` are convenience wrappers designed to simplify common tasks. While limited compared to the full "Complex API," they are the recommended starting point for most scripts `[README.md:122-122]()`.

### FlatProgramAPI Setup
The `FlatProgramAPI` provides high-level access to functions, data, and instructions. It is initialized by passing the current `Program` instance to its constructor.

```python
from ghidra.program.flatapi import FlatProgramAPI

state = getState() # Get the current GhidraState
program = state.getCurrentProgram() # Extract the Program (ProgramDB)
fpapi = FlatProgramAPI(program) # Initialize the Flat API

print(fpapi.currentProgram)
print(fpapi.firstFunction)
```
**Sources:** `[README.md:128-137]()`

### FlatDecompilerAPI Setup
The `FlatDecompilerAPI` requires an initialized `FlatProgramAPI` to function, as it operates on the program context provided by the flat interface `[README.md:168-168]()`.

```python
from ghidra.app.decompiler.flatapi import FlatDecompilerAPI
from ghidra.program.flatapi import FlatProgramAPI

fpapi = FlatProgramAPI(getState().getCurrentProgram())
fdapi = FlatDecompilerAPI(fpapi)

# Decompile a function by name
main_decomp = fdapi.decompile(fpapi.getFunction('main'))
print(main_decomp)
```
**Sources:** `[README.md:171-180]()`

## System Mapping: UI to Code Entities

To effectively use the snippets, it is important to map the visual elements of the Ghidra UI to the programmatic entities used in the scripts.

**Ghidra UI to API Entity Mapping**
```mermaid
graph LR
    subgraph "Ghidra UI Element"
        UI_PROJ["Project Window"]
        UI_LIST["Listing View"]
        UI_DEC["Decompiler View"]
    end

    subgraph "Code Entity (Class)"
        CE_PROJ["GhidraProject / ProjectLocator"]
        CE_PROG["Program / ProgramDB"]
        CE_FUNC["Function / FunctionDB"]
        CE_DEC["DecompileResults / HighFunction"]
    end

    UI_PROJ --- CE_PROJ
    UI_LIST --- CE_PROG
    UI_LIST --- CE_FUNC
    UI_DEC --- CE_DEC
```
**Sources:** `[README.md:29-30]()`, `[README.md:38-39]()`, `[README.md:46-47]()`, `[README.md:83-84]()`

## Key Implementation Details

| Component | Class/Method | Role |
| :--- | :--- | :--- |
| **State Provider** | `getState()` | Entry point to retrieve the active environment state. |
| **Program Context** | `getCurrentProgram()` | Returns the `ProgramDB` instance representing the loaded binary. |
| **Flat API (Core)** | `FlatProgramAPI` | Provides `getFirstFunction()`, `getFunctionAt()`, and basic analysis triggers. |
| **Flat API (Decomp)** | `FlatDecompilerAPI` | Provides `decompile()` to get C-like output from a `Function` object. |
| **Introspection** | `dir(object)` | Jython built-in used to discover methods on Ghidra Java objects. |

**Sources:** `[README.md:121-137]()`, `[README.md:167-182]()`

---

# Page: API Tiers: Flat API vs. Complex API

# API Tiers: Flat API vs. Complex API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Ghidra's API design follows a two-tier architecture intended to balance ease of use with deep analytical power. The **Flat APIs** serve as stable, high-level convenience wrappers for common reverse engineering tasks, while the **Complex API** provides direct access to the underlying Java class hierarchy for advanced manipulation of Ghidra's data model [README.md:2-4]().

## Tier Overview

| Tier | Primary Classes | Purpose | Stability |
| :--- | :--- | :--- | :--- |
| **Flat API** | `FlatProgramAPI`, `FlatDecompilerAPI`, `FlatDebuggerAPI` | Convenience wrappers for common tasks (searching, simple decompilation, listing functions). | High (Stable interface) |
| **Complex API** | `ProgramDB`, `FunctionManager`, `DecompInterface`, `PcodeOpAST` | Fine-grained control over the program database, AST analysis, and PCode emulation. | Variable (Internal implementation) |

[README.md:121-122]()

## The Flat APIs

The Flat APIs are designed to be the entry point for most scripts. They abstract away the complexity of managing managers and transactions, providing a "flat" list of methods for interacting with a program [README.md:121-122]().

### FlatProgramAPI
The `FlatProgramAPI` provides access to program-level entities like functions, data, and instructions [README.md:124-125](). It is initialized using the current `Program` object, typically retrieved via `getState().getCurrentProgram()` [README.md:130-132]().

Key capabilities include:
*   **Navigation:** `firstFunction`, `firstInstruction`, `getAddressFactory` [README.md:155-157]().
*   **Analysis:** `analyze`, `analyzeAll`, `disassemble` [README.md:147-151]().
*   **Search:** `findStrings`, `getBookmarks` [README.md:153-158]().

### FlatDecompilerAPI
The `FlatDecompilerAPI` simplifies interaction with the Ghidra Decompiler. It requires an instance of `FlatProgramAPI` to function [README.md:167-168](). Its primary utility is the `decompile()` method, which returns a string representation of the pseudo-C code for a given function [README.md:179-180]().

### Flat API Initialization Flow
The following diagram illustrates how the Flat APIs are instantiated within a script environment.

**Diagram: Flat API Initialization**
```mermaid
graph TD
    subgraph "Script Environment"
        State["GhidraState (via getState())"]
        Prog["Program (ProgramDB)"]
    end

    subgraph "Flat API Tier"
        FPAPI["FlatProgramAPI(program)"]
        FDAPI["FlatDecompilerAPI(fpapi)"]
    end

    State -->|".getCurrentProgram()"| Prog
    Prog -->|initializes| FPAPI
    FPAPI -->|initializes| FDAPI
    
    FPAPI -.->|wraps| Mgrs["Program Managers (Listing, FunctionManager, etc.)"]
```
Sources: [README.md:127-132](), [README.md:170-175]()

## The Complex API

The "Complex API" is a catch-all term for the full Ghidra Java class hierarchy. While the Flat APIs provide methods like `getFunction(name)`, the Complex API requires interacting with the `FunctionManager` and `Function` objects directly [README.md:2-4]().

### When to use the Complex API
Transitioning to the Complex API is necessary when the Flat API's simplicity becomes a limitation, specifically for:
1.  **Low-level PCode Analysis:** Interacting with `PcodeOpAST` and `Varnode` objects [README.md:75-76]().
2.  **Custom Decompiler Tuning:** Using `DecompInterface` to set specific timeouts or simplification styles [README.md:83-84]().
3.  **Emulation:** Utilizing `EmulatorHelper` to execute PCode [README.md:100]().
4.  **Complex Graphing:** Building custom call graphs using the `DirectedGraph` API [README.md:110]().

### Data Flow: Flat to Complex
Many Flat API methods actually return Complex API objects. For example, `fpapi.getFunction('main')` returns a `Function` object (specifically `FunctionDB`), which is part of the Complex API [README.md:179-180]().

**Diagram: Entity Relationship (Flat vs Complex)**
```mermaid
graph LR
    subgraph "Flat API Convenience"
        F_GetFunc["FlatProgramAPI.getFunction(name)"]
        F_Decomp["FlatDecompilerAPI.decompile(function)"]
    end

    subgraph "Complex API Entities"
        C_Func["ghidra.program.model.listing.Function"]
        C_HighFunc["ghidra.program.model.pcode.HighFunction"]
        C_Mgr["ghidra.program.model.listing.FunctionManager"]
    end

    F_GetFunc -->|returns| C_Func
    C_Mgr -->|manages| C_Func
    F_Decomp -->|internally uses| C_HighFunc
    C_Func -->|provides| C_HighFunc
```
Sources: [README.md:179-180](), [README.md:46-48](), [README.md:83-84]()

## Comparison Summary

| Feature | Flat API Approach | Complex API Approach |
| :--- | :--- | :--- |
| **Get Function** | `getFunction("main")` [README.md:179]() | `currentProgram.getFunctionManager().getFunctions(true)` [README.md:46]() |
| **Decompile** | `fdapi.decompile(func)` [README.md:179]() | `DecompInterface.decompileFunction(func, 60, monitor)` [README.md:83]() |
| **XRefs** | `getReferencesTo(addr)` [README.md:49]() | `ReferenceManager.getReferencesTo(addr)` [README.md:49]() |
| **Instruction** | `firstInstruction` [README.md:156]() | `Listing.getInstructions(addrSet, true)` [README.md:66]() |

Sources: [README.md:121-125](), [README.md:167-170](), [README.md:4-5]()

---

# Page: Projects and Programs

# Projects and Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section provides an overview of Ghidra's hierarchical data model, moving from the top-level organizational structure (Projects) down to the individual binaries being analyzed (Programs). In the Ghidra scripting environment, navigating this hierarchy is the first step for any automated analysis task.

Ghidra scripts typically interact with these entities through the `GhidraState`, which provides access to the active project and the currently focused program.

## Data Model Overview

Ghidra organizes work into a two-tiered system:
1.  **Project**: A container (represented on disk as a `.gpr` file and a `.rep` folder) that holds multiple programs, version history, and user-specific data.
2.  **Program**: A specific binary or executable image (represented in the API as `ProgramDB`) that contains memory blocks, symbols, and functions.

The following diagram illustrates the relationship between these entities and the code classes used to access them.

### Project and Program Entity Mapping
**Title: Ghidra Project and Program Hierarchy**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Project["Ghidra Project"]
        ProgramEntity["Binary / Executable"]
        DiskLocation["File System Path"]
    end

    subgraph "Code Entity Space"
        State["GhidraState"]
        ProjectClass["Project / DefaultProject"]
        ProgramClass["Program / ProgramDB"]
        Locator["ProjectLocator"]
        Folder["RootGhidraFolder"]
    end

    State -- "getProject()" --> ProjectClass
    State -- "getCurrentProgram()" --> ProgramClass
    ProjectClass -- "getProjectLocator()" --> Locator
    ProjectClass -- "getProjectData().getRootFolder()" --> Folder
    Folder -- "contains" --> ProgramClass
    
    Project --- ProjectClass
    ProgramEntity --- ProgramClass
    DiskLocation --- Locator
```
**Sources:** [README.md:130-132](), [README.md:214-218](), [README.md:231-236]()

---

## Working with Projects

A Ghidra Project serves as the workspace. Scripts often need to query the project to find other related binaries or to determine where analysis results are being stored on the host filesystem. 

Key classes involved in project management include:
*   `ProjectLocator`: Used to retrieve the project's name and its physical path on the disk [README.md:214-222]().
*   `ProjectFileManager`: Manages the files within the project.
*   `RootGhidraFolder`: Allows a script to iterate through all programs stored within the project tree [README.md:231-240]().

Projects can be either **Private** (local to the user) or **Shared** (hosted on a Ghidra Server for collaboration).

For code snippets and detailed API usage, see [Working with Projects](#2.1).

**Sources:** [README.md:27-32](), [README.md:214-240]()

---

## Working with Programs

The `Program` (specifically `ProgramDB` at runtime) is the primary object for most analysis scripts. It represents the disassembled binary and provides access to all its metadata.

Scripts frequently perform the following high-level tasks:
*   **Identification**: Retrieving the program name and the original executable path from which it was imported [README.md:262-269]().
*   **Memory Inspection**: Enumerating `MemoryBlock` objects to understand the layout of the binary (e.g., `.text`, `.data` sections) and their respective sizes [README.md:280-290]().

### Program Structure Mapping
**Title: Program Memory and Metadata Mapping**
```mermaid
graph LR
    subgraph "Program (ProgramDB)"
        direction TB
        Metadata["Metadata / File Path"]
        MemTable["Memory Table"]
    end

    subgraph "Code Entities"
        PName["program.getName()"]
        PLoc["program.getExecutablePath()"]
        MBlock["MemoryBlock"]
    end

    Metadata --> PName
    Metadata --> PLoc
    MemTable -- "getBlocks()" --> MBlock
```
**Sources:** [README.md:262-269](), [README.md:280-285]()

For code snippets regarding memory blocks and program metadata, see [Working with Programs](#2.2).

**Sources:** [README.md:36-41](), [README.md:262-290]()

---

# Page: Working with Projects

# Working with Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details how to programmatically manage and navigate Ghidra Projects. In Ghidra, a project is the top-level container that organizes programs, version control information, and user data. Understanding the relationship between the `GhidraProject`, `ProjectLocator`, and the underlying file system is essential for scripts that need to perform bulk analysis across multiple binaries or locate project resources on disk.

## Project Structure and Locators

A Ghidra project can be either **Private** (local to the user's machine) or **Shared** (hosted on a Ghidra Server for collaboration). Regardless of the type, every project is identified by a `ProjectLocator`, which encapsulates the project's name and its physical path on the local file system.

### Project Identification
To retrieve information about the currently open project, scripts typically access the `Project` object via the `GhidraState`. From there, the `ProjectLocator` provides the project's disk path and name.

| Class/Method | Description |
| :--- | :--- |
| `state.getProject()` | Retrieves the active `Project` instance from the current script state [README.md:215-217](). |
| `Project.getProjectLocator()` | Returns the `ProjectLocator` object containing metadata about the project's location [README.md:218-218](). |
| `ProjectLocator.getName()` | Returns the string name of the project [README.md:220-220](). |
| `ProjectLocator.getProjectDir()` | Returns a `File` object representing the `.rep` directory on disk [README.md:221-221](). |

### Mapping Code Entities to Project Concepts
The following diagram illustrates how the script state maps to physical project entities on disk.

**Project Data Flow: State to Disk**
```mermaid
graph TD
    subgraph "Ghidra Script State"
        A["GhidraState"] -- "getProject()" --> B["Project (DefaultProject)"]
    end

    subgraph "Metadata Space"
        B -- "getProjectLocator()" --> C["ProjectLocator"]
        C -- "getName()" --> D["Project Name (String)"]
        C -- "getProjectDir()" --> E["Project Directory (File)"]
    end

    subgraph "Physical Disk Space"
        E --> F[".rep Directory"]
        D --> G[".gpr Project File"]
    end
```
**Sources:** [README.md:214-222]()

## Listing Programs in a Project

Navigating the contents of a project involves interacting with the `ProjectFileManager` and the folder hierarchy. Programs are stored in a tree-like structure starting from the `RootGhidraFolder`.

### Implementation Details
To iterate through all programs in a project, a script must:
1. Access the `ProjectFileManager` from the `Project` object [README.md:231-233]().
2. Retrieve the `RootGhidraFolder` [README.md:234-234]().
3. Recursively or linearly traverse the folder to find `DomainFile` objects [README.md:236-237]().

A `DomainFile` represents a file within the Ghidra project (such as a program or a data type archive). To check if a file is an executable program, scripts verify if the `DomainObject` associated with the file is an instance of `Program`.

**Program Discovery Logic**
```mermaid
graph TD
    subgraph "Project Hierarchy"
        PFM["ProjectFileManager"] -- "getUserFolder()" --> RF["RootGhidraFolder"]
        RF -- "getFiles()" --> DF["DomainFile[]"]
    end

    subgraph "Type Resolution"
        DF -- "getDomainObjectType()" --> DOT["DomainObject Type"]
        DOT -- "Check if Program" --> P["ProgramDB"]
    end

    subgraph "Properties"
        DF -- "getName()" --> DN["File Name"]
        DF -- "getPathname()" --> DP["Internal Project Path"]
    end
```
**Sources:** [README.md:230-245]()

### Code Example: Project Inventory
The following logic demonstrates how to list all programs currently contained within the active project:

```python
# Access the project and its file manager
project = state.getProject()
file_manager = project.getProjectFileManager()
root_folder = file_manager.getUserFolder()

# Iterate through files in the root folder
for f in root_folder.getFiles():
    # Print the name and internal project path
    print("Program: {} (Path: {})".format(f.getName(), f.getPathname()))
```
**Sources:** [README.md:231-245]()

## Shared vs. Private Projects

Ghidra distinguishes between project types based on how data is stored and synchronized.

*   **Private Projects:** All data is stored locally in the `.rep` directory. The `Project` instance is typically a `DefaultProject`.
*   **Shared Projects:** These involve a connection to a Ghidra Server. Files must be "Checked Out" to be modified. In scripts, you can determine if a project is shared by checking if the `Project` instance implements `SharedProject` or by inspecting the `ProjectLocator` for server connection details.

| Feature | Private Project | Shared Project |
| :--- | :--- | :--- |
| **Storage** | Local Disk | Local Cache + Remote Server |
| **Class** | `ghidra.framework.model.DefaultProject` | `ghidra.framework.protocol.ghidra.GhidraFolder` (Backend) |
| **Versioning** | Optional (Local) | Required (Server-side) |

**Sources:** [README.md:214-245](), [README.md:1233-1245]()

---

# Page: Working with Programs

# Working with Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details how to inspect and query individual `ProgramDB` objects within a Ghidra project. While a project manages the storage and organization of files, the `Program` object represents the actual analyzed binary, including its executable path, memory layout, and metadata.

## Program Metadata and Identity

In Ghidra's scripting environment, the currently active program is typically retrieved via `ghidra.app.nav.GhidraState`. The resulting object is usually an instance of `ghidra.program.database.ProgramDB`. Key metadata such as the program's name and its original location on the local filesystem (where it was imported from) can be accessed through the `Program` interface.

### Retrieving Program Information
The `currentProgram` variable is globally available in the Ghidra script environment. It provides methods to identify the binary's origin and its internal Ghidra name.

| Information | Method | Return Type |
| :--- | :--- | :--- |
| **Program Name** | `currentProgram.getName()` | `String` |
| **Executable Path** | `currentProgram.getExecutablePath()` | `String` |
| **Address Factory** | `currentProgram.getAddressFactory()` | `AddressFactory` |

### Data Flow: Program Metadata Retrieval
The following diagram illustrates the relationship between the `GhidraState` and the `ProgramDB` object used to extract identity information.

**Program Identity Resolution**
```mermaid
graph TD
    subgraph "Ghidra Environment"
        State["GhidraState (getState())"]
    end

    subgraph "Program Entity Space"
        Prog["ProgramDB (currentProgram)"]
        Name["getName()"]
        Path["getExecutablePath()"]
    end

    State -->|getCurrentProgram| Prog
    Prog --> Name
    Prog --> Path

    style Prog stroke-dasharray: 5 5
```

**Sources:**
- [README.md:130-135]()
- [README.md:218-223]()

---

## Inspecting Memory Sections

Ghidra represents the memory layout of a program through the `Memory` class, which contains a collection of `MemoryBlock` objects. Each block corresponds to a section of the binary (e.g., `.text`, `.data`, `.rodata`).

### Memory Enumeration
To inspect the memory layout, you access the `Memory` manager from the program and iterate through the available blocks. Each `MemoryBlock` provides details about its purpose, size, and address range.

| Property | Method | Description |
| :--- | :--- | :--- |
| **Block Name** | `block.getName()` | The name of the section (e.g., ".text"). |
| **Size** | `block.getSize()` | The size of the section in bytes. |
| **Start Address** | `block.getStart()` | The base `Address` of the section. |
| **End Address** | `block.getEnd()` | The final `Address` of the section. |

### Implementation Detail: Section Listing
The implementation involves retrieving the `Memory` object and iterating over the array returned by `getBlocks()`.

```python
# Implementation Reference: README.md:231-235
memory = currentProgram.getMemory()
for block in memory.getBlocks():
    print("Name: {} Size: {}".format(block.getName(), block.getSize()))
```

### Entity Mapping: Memory Structure
This diagram maps the logical concept of "Program Sections" to the specific Ghidra Java classes and methods used to access them.

**Memory Block Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        Sect["Program Sections"]
        Size["Section Size"]
    end

    subgraph "Code Entity Space (ghidra.program.model.mem)"
        P["ProgramDB"]
        M["Memory (getMemory())"]
        MB["MemoryBlock (getBlocks())"]
        GN["getName()"]
        GS["getSize()"]
    end

    Sect --> MB
    Size --> GS
    P --> M
    M --> MB
    MB --> GN
    MB --> GS
```

**Sources:**
- [README.md:39-39]()
- [README.md:231-235]()

---

## Summary of Key Classes

| Class | Role |
| :--- | :--- |
| `ghidra.program.database.ProgramDB` | The primary implementation of the `Program` interface; represents the loaded binary. |
| `ghidra.program.model.mem.Memory` | Manages the memory map of the program, including all blocks and bytes. |
| `ghidra.program.model.mem.MemoryBlock` | Represents a contiguous segment of memory with specific permissions and names. |

**Sources:**
- [README.md:131-131]()
- [README.md:160-160]()
- [README.md:231-231]()

---

# Page: Function Analysis

# Function Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Function-level analysis is a primary entry point for most reverse engineering tasks in Ghidra. The `GhidraSnippets` repository provides a variety of patterns for discovering functions, analyzing their relationships through cross-references, and programmatically recovering semantics using decompiler-assisted string analysis.

This page serves as a high-level overview of these capabilities. For detailed implementation details and code snippets, refer to the specific child pages linked in each section.

## Function Discovery and Navigation

Locating functions is the first step in automated analysis. Ghidra provides multiple ways to access function objects depending on whether you are iterating the entire binary, looking up a specific entry point, or searching for a known symbol.

Key mechanisms include:
*   **Enumeration**: Iterating through all functions using the `FunctionManager` or the `FlatProgramAPI` convenience methods like `getFirstFunction` and `getFunctionAfter`.
*   **Lookup by Address**: Retrieving a `Function` object at a specific `Address` or finding the function containing a specific address.
*   **Lookup by Name**: Finding functions by their symbol name, which may return multiple results in the case of overloaded or shadowed symbols.

For implementation details, see [Enumerating and Locating Functions](#3.1).

### Mapping Function Discovery
The following diagram illustrates the relationship between the `Program` and its internal function management structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Binary Entry Point"]
        ["Symbol Table"]
        ["Function List"]
    end

    subgraph "Code Entity Space"
        [ProgramDB] --> [FunctionManager]
        [FunctionManager] -- "getFunctions()" --> [FunctionIterator]
        [FunctionIterator] -- "next()" --> [Function]
        [ProgramDB] -- "getSymbolTable()" --> [SymbolTable]
        [SymbolTable] -- "getGlobalFunctions(name)" --> [Function]
    end

    ["Binary Entry Point"] -.-> [Function]
    ["Symbol Table"] -.-> [SymbolTable]
    ["Function List"] -.-> [FunctionIterator]
```
Sources: [README.md:136-136](), [README.md:155-155]()

## Relationship and Argument Analysis

Once a function of interest is identified, the next step is often to understand its context within the program. This involves finding its callers (Cross-References) and determining how it is being used by inspecting the arguments passed to it.

GhidraSnippets demonstrates how to:
1.  Use `getReferencesTo()` to find all call sites of a target function.
2.  Utilize the `DecompInterface` to transform raw machine code into a `HighFunction` AST.
3.  Inspect `PcodeOpAST` objects to extract the values or variables being passed into function parameters.

For details on analyzing call sites and parameters, see [Cross-References and Call Argument Analysis](#3.2).

Sources: [README.md:49-51]()

## Automated Semantic Recovery

In many binaries, particularly malware or firmware, function names are stripped. However, functions often interact with strings (e.g., logging, command dispatchers, or error messages) that can be used to infer their purpose.

GhidraSnippets provides a sophisticated pattern for automated renaming:
*   **Dispatcher Identification**: Locating a central function that handles multiple tasks (e.g., `register_command`).
*   **Xref Tracing**: Iterating through all callers of the dispatcher.
*   **String Extraction**: Using the decompiler to find string constants passed as arguments to these calls.
*   **Symbol Application**: Using `setName()` to apply the discovered string as the new function name for the handler.

For the full automation workflow, see [Renaming Functions Based on Strings](#3.3).

### Renaming Workflow: Strings to Symbols
This diagram bridges the conceptual goal of "labeling code" with the specific Ghidra API entities used to perform the task.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ["Dispatcher"]
        ["String Constant"]
        ["Handler Function"]
    end

    subgraph "Code Entity Space"
        [Function] -- "getReferencesTo" --> [Reference]
        [Reference] -- "getFromAddress" --> [PcodeOpAST]
        [PcodeOpAST] -- "Input[1]" --> [Varnode]
        [Varnode] -- "DataRef" --> [StringLiteral]
        [StringLiteral] -- "setName()" --> [Function]
    end

    ["Dispatcher"] -.-> [Function]
    ["String Constant"] -.-> [StringLiteral]
    ["Handler Function"] -.-> [Function]
```
Sources: [README.md:52-52]()

## Summary Table of Function APIs

| Task | Primary API Class | Key Method(s) |
| :--- | :--- | :--- |
| **Iteration** | `FunctionManager` | `getFunctions()` |
| **Lookup** | `FlatProgramAPI` | `getFunctionAt()`, `getFunction()` |
| **Callers** | `ReferenceManager` | `getReferencesTo()` |
| **Arguments** | `PcodeOpAST` | `getInput()` |
| **Metadata** | `Function` | `setName()`, `setComment()` |

Sources: [README.md:46-52](), [README.md:125-137]()

---

# Page: Enumerating and Locating Functions

# Enumerating and Locating Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides technical snippets and explanations for discovering, iterating, and looking up functions within a binary using the Ghidra API. It covers both the simplified **FlatProgramAPI** and the more robust **Complex API** (specifically `FunctionManager`).

## Function Enumeration Strategies

There are two primary ways to iterate through all functions in a program: using the sequential "After" pattern or using the `FunctionManager` iterator.

### Sequential Iteration (Flat API)
The `FlatProgramAPI` provides a simple way to start at the beginning of a program and move forward. This is useful for simple scripts that do not require complex filtering.

*   `getFirstFunction()`: Returns the first function in the program's address space [README.md:136-136]().
*   `getFunctionAfter(Function current)`: Returns the next function following the provided function object.

### Manager-based Iteration (Complex API)
For more comprehensive access, the `FunctionManager` (accessible via `currentProgram.getFunctionManager()`) provides an iterator that can traverse functions in address order.

```python
fm = currentProgram.getFunctionManager()
# Get all functions in address order
functions = fm.getFunctions(True) 

for func in functions:
    print("Found {} at {}".format(func.getName(), func.getEntryPoint()))
```

**Sources:** [README.md:46-46](), [README.md:124-137](), [README.md:255-263]()

---

## Locating Functions by Address

When you have a specific memory address and need to identify the associated function, Ghidra offers two distinct methods depending on whether the address is the entry point or contained within the function body.

| Method | Scope | Return Value |
| :--- | :--- | :--- |
| `getFunctionAt(Address)` | Exact Match | Returns a `Function` only if the address is the **entry point**. |
| `getFunctionContaining(Address)` | Range Match | Returns a `Function` if the address falls anywhere within the function's body. |

### Implementation Example
The following logic demonstrates retrieving a function name from a specific hex address [README.md:267-272]().

```python
# Convert hex string to Address object
addr = parseAddress("0x00401234")

# Lookup function containing this address
func = getFunctionContaining(addr)

if func:
    print("Address is inside: " + func.getName())
```

**Sources:** [README.md:47-47](), [README.md:267-276]()

---

## Locating Functions by Name

In binaries with symbols (or after manual renaming), functions can be retrieved by their string name. Because Ghidra supports namespaces and overloaded functions, searching by name may return multiple results.

*   `getGlobalFunctions(String name)`: Returns a list of all functions matching the name in the global namespace.
*   `getFunction(String name)`: A Flat API convenience method that returns the first function matching the name.

### Implementation Example
```python
# Finding a function by name
target_name = "main"
functions = getGlobalFunctions(target_name)

for f in functions:
    print("Found {} at {}".format(f.getName(), f.getEntryPoint()))
```

**Sources:** [README.md:48-48](), [README.md:280-289]()

---

## Data Flow and Entity Mapping

The following diagrams illustrate how natural language queries map to Ghidra's internal class structures and how data flows through the discovery process.

### Discovery Logic Mapping
This diagram maps common reverse engineering questions to the specific Ghidra API entities used to answer them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q1["'What is the first function?'"]
        Q2["'What function is at this address?'"]
        Q3["'Find all functions named malloc'"]
    end

    subgraph "Code Entity Space"
        FlatAPI["FlatProgramAPI"]
        FM["FunctionManager (ProgramDB)"]
        Addr["Address / AddressFactory"]
        Func["Function object"]
    end

    Q1 -->|calls| FlatAPI
    FlatAPI -->|returns| Func
    
    Q2 -->|requires| Addr
    Addr -->|passed to| FM
    FM -->|returns| Func
    
    Q3 -->|searches| FM
    FM -->|returns| ListFunc["List<Function>"]
```
**Sources:** [README.md:124-137](), [README.md:255-263](), [README.md:267-276]()

### Function Lookup Flow
This diagram tracks the flow of data from a raw input (like a hex string or function name) to a `Function` object.

```mermaid
sequenceDiagram
    participant User as Script Input
    participant Program as currentProgram (ProgramDB)
    participant Manager as FunctionManager
    participant Result as Function Object

    User->>Program: parseAddress("0x401000")
    Program-->>User: Address Object
    User->>Manager: getFunctionContaining(Address)
    Manager->>Manager: Search AddressMap
    Manager-->>Result: Instance of Function
    Result->>User: getName() / getEntryPoint()
```
**Sources:** [README.md:255-263](), [README.md:267-276](), [README.md:280-289]()

---

## Summary Table of Key Classes

| Class/Interface | Role | Source |
| :--- | :--- | :--- |
| `FlatProgramAPI` | High-level convenience methods for function discovery. | [README.md:124-125]() |
| `FunctionManager` | The core interface for managing and querying all functions in a `Program`. | [README.md:255-257]() |
| `Function` | Represents a discovered function; provides access to name, entry point, and body. | [README.md:259-263]() |
| `Address` | Represents a specific location in the program's memory space. | [README.md:270-272]() |

**Sources:** [README.md:124-162](), [README.md:255-289]()

---

# Page: Cross-References and Call Argument Analysis

# Cross-References and Call Argument Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section covers the technical implementation for discovering where a function is called and programmatically analyzing the arguments passed to it. This process combines Ghidra's reference management system with the Decompiler's Abstract Syntax Tree (AST) to resolve data flow at specific call sites.

## Finding Function Callers

Ghidra tracks cross-references (xrefs) through the `ReferenceManager`. To find all locations where a specific function is invoked, you use `getReferencesTo()`. This returns an array of `Reference` objects, which can be filtered to identify call-specific instructions.

### Implementation Flow
1. **Locate Target**: Identify the destination `Function` object.
2. **Retrieve References**: Call `getReferencesTo(target_address)` to get all incoming pointers.
3. **Filter Call Sites**: Iterate through references and verify the reference type (e.g., `UNCONDITIONAL_CALL`).

[README.md:429-445]()

### Natural Language to Code Entity Mapping: References
The following diagram maps the conceptual "Xref" to the Ghidra API entities used to navigate them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Find all callers of X'"]
        B["'Cross-reference'"]
    end

    subgraph "Code Entity Space"
        C["FlatProgramAPI.getFunction(name)"]
        D["ReferenceManager.getReferencesTo(Address)"]
        E["Reference.getFromAddress()"]
    end

    A --> C
    B --> D
    D --> E
```
**Sources:** [README.md:429-445](), [README.md:124-137]()

## Call Argument Analysis via PcodeOpAST

While finding a call site is straightforward, determining what arguments were passed requires the Decompiler. The `DecompInterface` produces a `HighFunction`, which contains `PcodeOpAST` objects. These objects represent the "Refined PCode" where `CALL` operations explicitly link to their arguments as `Varnodes`.

### Analyzing Arguments at a Specific Address
To analyze arguments at a single call site, the script must:
1. Decompile the function containing the call site.
2. Iterate through the `PcodeOpAST` operations until the one matching the call address is found.
3. Inspect the `Input` Varnodes of the `CALL` op. Input 0 is typically the destination address; Inputs 1..N represent the function arguments.

[README.md:448-500]()

### Bulk Analysis Across All Xrefs
For malware analysis or vulnerability research (e.g., finding all calls to `system()` to check for command injection), the process is automated by iterating over all cross-references and performing decompiler analysis at each `FromAddress`.

[README.md:503-575]()

### Data Flow: From Reference to Argument Value
This diagram illustrates the data transformation from a raw address reference to a resolved argument variable.

```mermaid
graph TD
    ref["Reference (fromAddress)"] --> func["getFunctionContaining(fromAddress)"]
    func --> decomp["DecompInterface.decompileFunction()"]
    decomp --> high["HighFunction.getPcodeOps(fromAddress)"]
    high --> pcode["PcodeOpAST (OpCode: CALL)"]
    pcode --> args["PcodeOpAST.getInputs()"]
    args --> var["VarnodeAST (Argument Value)"]

    subgraph "Entities"
        ref
        pcode
        var
    end
```
**Sources:** [README.md:503-575](), [README.md:448-500]()

## Key Classes and Methods

| Class | Method | Purpose |
| :--- | :--- | :--- |
| `FlatProgramAPI` | `getReferencesTo(Address)` | Retrieves all incoming references to a location. [README.md:434-434]() |
| `DecompInterface` | `decompileFunction(Function, int, TaskMonitor)` | Invokes the decompiler to generate the AST. [README.md:465-467]() |
| `HighFunction` | `getPcodeOps(Address)` | Returns the PCode operations associated with a specific address. [README.md:483-483]() |
| `PcodeOpAST` | `getOpcode()` | Identifies the operation type (e.g., `PcodeOp.CALL`). [README.md:486-486]() |
| `PcodeOpAST` | `getInput(int)` | Retrieves a specific argument (Varnode) by index. [README.md:493-493]() |

## Implementation Example: Bulk Xref Analysis

When analyzing multiple call sites, it is critical to manage the decompiler's lifecycle. The `DecompInterface` should be opened once and reused. The script iterates through the results of `getReferencesTo()`, finds the caller function using `getFunctionContaining()`, and then searches the decompiler's PCode output for the matching `CALL` operation.

[README.md:503-575]()

### Handling Argument Types
Arguments are returned as `Varnode` objects. To resolve these into meaningful values (like constant integers or stack offsets), additional processing is required:
* **Constants**: Check `Varnode.isConstant()` and use `Varnode.getOffset()`.
* **Stack Variables**: Use `HighSymbol` mapping to resolve the offset to a variable name.

[README.md:723-778]()

**Sources:**
* [README.md:429-445]() (Xref enumeration)
* [README.md:448-500]() (Single site argument analysis)
* [README.md:503-575]() (Bulk Xref argument analysis)
* [README.md:723-778]() (Varnode and variable resolution)

---

# Page: Renaming Functions Based on Strings

# Renaming Functions Based on Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Automated function renaming is a powerful pattern for recovering program semantics, especially in binaries where symbols have been stripped or obfuscated. This technique relies on identifying a "dispatcher" or "registration" function that associates a function pointer with a human-readable string (e.g., a command name, an API endpoint, or a callback identifier). By tracing cross-references to this dispatcher and analyzing the arguments passed at each call site, scripts can automatically apply meaningful names to anonymous handler functions.

## Architectural Overview

The renaming process follows a multi-stage pipeline that bridges the gap between raw memory addresses and high-level C-like semantics provided by the Ghidra decompiler.

### Renaming Logic Flow

The following diagram illustrates the data flow from the initial identification of a dispatcher function to the final application of a new name via the `Function.setName()` method.

**Dispatcher to Handler Renaming Pipeline**
```mermaid
graph TD
    subgraph "Identification Phase"
        A["Target Dispatcher (e.g., register_handler)"] --> B["getReferencesTo(dispatcher_addr)"]
    end

    subgraph "Decompilation Phase"
        B --> C["Iterate Callers"]
        C --> D["DecompInterface.decompileFunction()"]
        D --> E["Extract PcodeOpAST (CALL)"]
    end

    subgraph "Argument Recovery"
        E --> F["Varnode 1: String Argument"]
        E --> G["Varnode 2: Function Pointer"]
        F --> H["Data.getValue() / getString()"]
        G --> I["Varnode.getAddress()"]
    end

    subgraph "Transformation"
        H --> J["Clean/Sanitize String"]
        I --> K["getFunctionAt(target_addr)"]
        J & K --> L["Function.setName(new_name, USER_DEFINED)"]
    end
```
**Sources:** [README.md:52-52](), [functions/rename_functions_based_on_strings.py:1-55]()

## Implementation Details

The implementation leverages the `DecompInterface` to perform a "Refined PCode" analysis. Unlike raw disassembly, the decompiler's AST allows the script to reliably identify which arguments correspond to the string identifier and which correspond to the target function pointer, even across different calling conventions or compiler optimizations.

### Key Components

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Dispatcher** | The function that accepts a string and a pointer. | `getGlobalFunctions("register_command")` |
| **Call Site** | The location where a handler is being registered. | `Reference.getFromAddress()` |
| **PcodeOpAST** | The high-level operation representing the call. | `PcodeOp.CALL` |
| **Varnode** | The storage location (register/stack) for arguments. | `PcodeOp.getInput(index)` |
| **Renamer** | The final API call to update the database. | `Function.setName()` |

### Entity Relationship Mapping

This diagram maps the natural language concepts of "Functions" and "Arguments" to the specific Ghidra API classes used in `rename_functions_based_on_strings.py`.

**Code Entity Mapping**
```mermaid
classDiagram
    class "Program" as ProgramDB {
        +getFunctionManager()
        +getListing()
    }
    class "Dispatcher" as Function {
        +getSymbol()
        +getReferencesTo()
    }
    class "Decompiler" as DecompInterface {
        +decompileFunction()
    }
    class "Abstract Syntax Tree" as HighFunction {
        +getPcodeOps()
    }
    class "Call Operation" as PcodeOpAST {
        +getOpcode() CALL
        +getInput(int index) Varnode
    }
    class "Handler Pointer" as Varnode {
        +getAddress()
        +getDef()
    }

    ProgramDB *-- Function
    Function ..> DecompInterface : "Analyzed by"
    DecompInterface --> HighFunction
    HighFunction *-- PcodeOpAST
    PcodeOpAST --> Varnode : "Argument 0..N"
    Varnode ..> Function : "Points to Handler"
```
**Sources:** [functions/rename_functions_based_on_strings.py:17-48](), [README.md:101-103]()

## Automated Renaming Procedure

The process is encapsulated in a script that iterates through every location where the dispatcher is called.

1.  **Initialize Decompiler:** A `DecompInterface` is set up and initialized against the current program [functions/rename_functions_based_on_strings.py:17-21]().
2.  **Locate Dispatcher:** The script finds the address of the registration function (e.g., `register_command`) [functions/rename_functions_based_on_strings.py:24-25]().
3.  **Trace Xrefs:** Using `getReferencesTo()`, the script identifies every caller of the dispatcher [functions/rename_functions_based_on_strings.py:28-28]().
4.  **Analyze PCode:** For each caller, the script:
    *   Decompiles the calling function [functions/rename_functions_based_on_strings.py:32-32]().
    *   Iterates through `PcodeOpAST` objects to find the `CALL` to the dispatcher [functions/rename_functions_based_on_strings.py:37-39]().
    *   Extracts the `Varnode` representing the string argument and the `Varnode` representing the function pointer [functions/rename_functions_based_on_strings.py:41-43]().
5.  **Apply Name:** The string value is read from memory, sanitized, and applied to the function at the target address using `setName(new_name, SourceType.USER_DEFINED)` [functions/rename_functions_based_on_strings.py:46-55]().

### Handling Obfuscation
This pattern is particularly effective against binaries that use a central "API Resolver" or "Command Dispatcher." By focusing on the `PcodeOpAST`, the script can often resolve arguments that have been moved through multiple registers or stack slots, a task that is difficult with simple regex-based disassembly scanning.

**Sources:** [functions/rename_functions_based_on_strings.py:1-55](), [README.md:50-52]()

---

# Page: Instructions, Basic Blocks, and Variables

# Instructions, Basic Blocks, and Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level overview of low-level program structure analysis within Ghidra. It covers the hierarchy of program data from individual machine instructions to logical control-flow structures (basic blocks) and the recovery of high-level variables from lower-level PCode representations.

Ghidra maps binary data into these structures to facilitate both automated analysis and manual reverse engineering. Understanding how to navigate these entities programmatically allows for the creation of powerful scripts for vulnerability research and malware analysis.

### Low-Level Structure Relationship
The following diagram illustrates how machine instructions are grouped into basic blocks and how variables are recovered from the operations within those blocks.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["Machine Instruction"]
        Block["Basic Block"]
        Variable["Local Variable/Parameter"]
    end

    subgraph "Code Entity Space"
        InstructionDB["ghidra.program.database.code.InstructionDB"]
        CodeBlock["ghidra.program.model.block.CodeBlock"]
        HighSymbol["ghidra.program.model.pcode.HighSymbol"]
        Varnode["ghidra.program.model.pcode.Varnode"]
        
        InstructionDB -->|"Grouped into"| CodeBlock
        CodeBlock -->|"Contains"| InstructionDB
        InstructionDB -->|"Generates"| Varnode
        Varnode -->|"Maps to"| HighSymbol
    end
```
Sources: [README.md:64-78](), [README.md:124-137]()

---

### Working with Instructions
Instructions are the smallest unit of executable code in Ghidra. They represent the decoded machine operations at a specific address. Through the `Listing` interface and `InstructionDB` objects, scripts can inspect raw bytes, mnemonics, and operands. 

Common tasks include:
* **Iteration**: Enumerating all instructions within a function to perform signature matching or data-flow tracking.
* **Flow Analysis**: Identifying indirect control flow, such as `CALL` or `JMP` instructions that target registers instead of static addresses.
* **Statistics**: Counting mnemonic frequencies (e.g., `NOP`, `XOR`, `MOV`) across a binary to identify compiler patterns or obfuscation.

For details, see [Working with Instructions](#4.1).

**Sources:** [README.md:64-70]()

---

### Working with Basic Blocks
A Basic Block is a sequence of instructions with exactly one entry point and one exit point, representing a linear path of execution. Ghidra uses the `BasicBlockModel` to partition functions into these blocks, which form the nodes of a Control Flow Graph (CFG).

Key concepts include:
* **Block Models**: Using `SimpleBlockModel` or `IsolatedBlockModel` to discover code boundaries.
* **Navigation**: Iterating through a block's sources (predecessors) and destinations (successors) to map execution paths.
* **Quirks**: Handling specific Ghidra behaviors, such as how `CALL` instructions are treated within the block model.

For details, see [Working with Basic Blocks](#4.2).

**Sources:** [README.md:57-61]()

---

### Working with Variables and Varnodes
Variable recovery is the process of mapping raw storage locations (registers or stack offsets) back to logical program variables. In Ghidra, this often involves interacting with `Varnodes`—the atoms of the PCode intermediate representation.

This section covers:
* **Varnode Resolution**: Using helper functions like `get_stack_var_from_varnode` to identify which variable a specific piece of data belongs to.
* **PCode AST**: Recursively unwrapping nested `PcodeOpAST` chains (like `CAST` or `INT_ADD`) to resolve complex variable references.
* **High-Level Symbols**: Interacting with `HighSymbol`, `HighLocal`, and the `LocalSymbolMap` provided by the decompiler to access recovered variable names and types.

For details, see [Working with Variables and Varnodes](#4.3).

**Variable Recovery Mapping**
```mermaid
graph LR
    subgraph "Storage"
        REG["Register"]
        STK["Stack Offset"]
    end

    subgraph "Intermediate Representation"
        VN["Varnode"]
        PC["PcodeOpAST"]
    end

    subgraph "High-Level Analysis"
        HS["HighSymbol"]
        VAR["Named Variable"]
    end

    REG --> VN
    STK --> VN
    VN --> PC
    PC --> HS
    HS --> VAR
```
Sources: [README.md:73-78](), [README.md:84-85]()

**Sources:** [README.md:73-78]()

---

# Page: Working with Instructions

# Working with Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides technical snippets and explanations for iterating, inspecting, and analyzing machine instructions within a Ghidra program. It covers the transition from high-level function disassembly to low-level instruction properties such as mnemonics, raw bytes, and register-based control flow.

## Iterating Instructions in a Function

To inspect the instructions within a specific function, Ghidra utilizes the `Listing` interface. By obtaining the `Listing` object from the current program, scripts can access `CodeUnit` objects, which represent instructions or data.

The `Listing.getCodeUnits(AddressSetView, boolean)` method is used to iterate through all code units within the address range defined by a function's body [README.md:522-525]().

### Implementation Details
1.  **Retrieve Listing**: The `Listing` object is accessed via `currentProgram.getListing()` [README.md:520]().
2.  **Define Range**: The function's entry point and body provide the `AddressSetView` required to constrain the iterator [README.md:522]().
3.  **Inspect Instruction**: Each `Instruction` object allows access to:
    *   **Address**: `getMinAddress()` [README.md:526]().
    *   **Mnemonic**: `getMnemonicString()` [README.md:526]().
    *   **Raw Bytes**: `getBytes()` [README.md:528]().

### Data Flow: Disassembly Inspection
The following diagram illustrates the flow from a `Function` object to individual instruction attributes.

**Instruction Extraction Flow**
```mermaid
graph TD
    subgraph "Ghidra Program Model"
        A["Function"] -->|getBody()| B["AddressSetView"]
        C["ProgramDB"] -->|getListing()| D["Listing"]
    end

    subgraph "Iteration Logic"
        D -->|getCodeUnits(AddressSetView, true)| E["Instruction Iterator"]
        B --> E
        E -->|next()| F["Instruction (CodeUnit)"]
    end

    subgraph "Code Entity Attributes"
        F -->|getMinAddress()| G["Address"]
        F -->|getMnemonicString()| H["Mnemonic (String)"]
        F -->|getBytes()| I["byte[]"]
    end
```
**Sources:** [README.md:515-535]()

## Identifying Indirect Control Flow

A common task in vulnerability research and reverse engineering is identifying indirect jumps or calls (e.g., `CALL RAX` or `JMP [RBX]`). This requires inspecting the `FlowType` of an instruction and analyzing its operands.

### Detection Logic
1.  **Iterate Program**: The script iterates through every instruction in the program using `currentProgram.getListing().getInstructions(true)` [README.md:550]().
2.  **Check Flow Type**: The `getFlowType()` method returns a `FlowType` object. The script checks if this type is a call (`isCall()`) or a jump (`isJump()`) [README.md:552-553]().
3.  **Verify Register Usage**: For instructions identified as calls or jumps, the script inspects the first operand. If the operand type is a register (checked via `getOperandType(0)` and `OperandType.REGISTER`), it is flagged as an indirect register-based branch [README.md:554-555]().

### Mapping Code Entities to Control Flow Concepts
This diagram maps the Ghidra API classes to the logical process of finding indirect branches.

**Indirect Branch Detection Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        Direction["'Is it a call or jump?'"]
        Target["'Is the target a register?'"]
    end

    subgraph "Code Entity Space"
        Direction -->|checks| FT["ghidra.program.model.symbol.FlowType"]
        FT -->|methods| FTM["isCall() / isJump()"]
        Target -->|checks| OT["ghidra.program.model.lang.OperandType"]
        OT -->|bitmask| OTM["REGISTER"]
        
        Inst["InstructionDB"] -->|calls| FT
        Inst -->|calls| OT
    end
```
**Sources:** [README.md:546-563]()

## Mnemonic Frequency Analysis

Global analysis of mnemonics is useful for identifying compiler signatures, architecture-specific patterns, or unusual code constructs. This is achieved by iterating the entire program listing and aggregating the mnemonic strings.

### Global Mnemonic Counting
The script uses a dictionary to store counts, iterating through every instruction in the binary [README.md:577-584]().

| Class/Method | Purpose |
| :--- | :--- |
| `currentProgram.getListing().getInstructions(forward)` | Returns an iterator for all instructions in the program [README.md:581](). |
| `Instruction.getMnemonicString()` | Returns the human-readable string of the instruction (e.g., "MOV", "PUSH") [README.md:582](). |

### Implementation Snippet Logic
```python
# Conceptual logic from README.md:577-584
mnemonics = {}
instructions = currentProgram.getListing().getInstructions(True)
for ins in instructions:
    m = ins.getMnemonicString()
    mnemonics[m] = mnemonics.get(m, 0) + 1
```

**Sources:** [README.md:572-592]()

---

# Page: Working with Basic Blocks

# Working with Basic Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains how to interact with Ghidra's control-flow model using the `BasicBlockModel`. It covers the enumeration of blocks within a function, analyzing block destinations, and navigating the nuances of Ghidra's block decomposition logic.

## Overview of the BasicBlockModel

In Ghidra, a basic block is a sequence of instructions with one entry point and one exit point, representing a straight-line code segment. The `BasicBlockModel` is the primary interface used to partition a program's address space into these blocks.

The model provides methods to identify blocks containing specific addresses and to traverse the graph by following "destinations" (outgoing edges) or "sources" (incoming edges).

### Key Classes and Methods
*   **`BasicBlockModel`**: The engine used to discover and iterate over code blocks [README.md:630-631]().
*   **`getCodeBlocksContaining()`**: Returns an array of `CodeBlock` objects that contain a given address range [README.md:634-635]().
*   **`getDestinations()`**: An iterator used to find all blocks that the current block can transition to [README.md:642-643]().

**Sources:** [README.md:621-653]()

---

## Enumerating Blocks in a Function

To analyze a function's structure, you typically retrieve the `BasicBlockModel` and query it for blocks within the function's body.

### Implementation Pattern
1.  Initialize a `BasicBlockModel` using the current program [README.md:630-631]().
2.  Obtain the address range of the target function using `getBody()` [README.md:634-635]().
3.  Use `getCodeBlocksContaining()` to retrieve all blocks within that range [README.md:634-635]().
4.  Iterate through the blocks and their destinations to reconstruct the control flow [README.md:642-648]().

### Mapping Code to Concepts: Block Iteration
The following diagram illustrates how the Ghidra API entities relate to the logical flow of block enumeration.

**Basic Block Discovery Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Target Function"]
        B["Control Flow Graph"]
        C["Edge/Transition"]
    end

    subgraph "Code Entity Space"
        A --- F["Function (e.g., 'main')"]
        F -- "getBody()" --> R["AddressSetView"]
        R -- "getCodeBlocksContaining()" --> BBM["BasicBlockModel"]
        BBM -- "returns" --> CB["CodeBlock"]
        CB -- "getDestinations()" --> D["CodeBlockReferenceIterator"]
        D -- "next()" --> CBR["CodeBlockReference"]
        CBR -- "getDestinationAddress()" --> DA["Address"]
    end
```
**Sources:** [README.md:628-648]()

---

## Handling the CALL Instruction Quirk

A known behavior in Ghidra's `BasicBlockModel` is how it handles `CALL` instructions. In many architectures, a `CALL` is treated as a transition. When iterating destinations, if a block ends in a `CALL`, the model may return a destination that points back to the start of the *current* function or a different function entirely.

### The Problem
When using `getDestinations()` on a block ending in a `CALL`, the `CodeBlockReference` might point to the entry point of the called function. If you are trying to map internal function flow, this can lead to "escaping" the current function scope.

### The Workaround
To ensure you are only processing blocks that belong to the function of interest, you should validate the destination address using `getFunctionAt()`. If `getFunctionAt(dest_address)` returns a function object, it indicates the transition is a call to an external or different function, rather than a local branch.

**Logic Flow for Destination Filtering**
```mermaid
graph TD
    node_start["CodeBlock (Current)"] --> node_iter["getDestinations()"]
    node_iter --> node_ref["CodeBlockReference"]
    node_ref --> node_addr["getDestinationAddress()"]
    node_addr --> node_check{"getFunctionAt(addr)?"}
    node_check -- "Returns Function" --> node_call["Treat as CALL (External)"]
    node_check -- "Returns None" --> node_branch["Treat as BRANCH (Internal)"]
```
**Sources:** [README.md:642-653]()

---

## Technical Example: Block Detail Extraction

The following table summarizes the data points typically extracted during basic block analysis as shown in the snippets.

| Data Point | Method / Logic | Description |
| :--- | :--- | :--- |
| **Block Name** | `getName()` | The label or default name assigned to the block [README.md:639](). |
| **Start Address** | `getFirstStartAddress()` | The entry point of the basic block [README.md:639](). |
| **Destinations** | `getDestinations()` | Iterator for all outgoing control flow edges [README.md:642](). |
| **External Call** | `getFunctionAt(addr)` | Workaround to identify if a destination is a function call [README.md:645-647](). |

### Code Implementation Detail
The snippet in [README.md:621-653]() demonstrates the full loop:
1.  It gets the function body [README.md:634]().
2.  It iterates through all `CodeBlock` objects in that body [README.md:637]().
3.  For each block, it checks every destination [README.md:642]().
4.  It specifically checks if the destination is a function to distinguish between internal jumps and external calls [README.md:645-647]().

**Sources:** [README.md:621-653]()

---

# Page: Working with Variables and Varnodes

# Working with Variables and Varnodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details how to resolve and interact with variables within Ghidra's P-Code framework. While machine instructions operate on registers and memory addresses, the decompiler abstracts these into `Varnodes` and `HighSymbols`. Navigating these abstractions is critical for tasks such as tracing data flow, identifying stack-based local variables, and recovering high-level type information.

### Overview of Variable Resolution

In Ghidra's decompiler AST, variables are represented as `VarnodeAST` objects. However, these objects do not always directly map to a named variable. Often, a variable is the result of a calculation (e.g., a stack pointer plus an offset). To recover the actual `HighSymbol` or stack variable associated with a P-Code operation, GhidraSnippets provides helper patterns to unwrap nested P-Code operations.

| Entity | Description |
| :--- | :--- |
| **Varnode** | A formal triple: (Address Space, Offset, Size). The building block of P-Code. |
| **VarnodeAST** | A Varnode that is part of a decompiler syntax tree, linked to the `PcodeOpAST` that generated it. |
| **HighSymbol** | The decompiler's representation of a high-level variable (name, type, etc.). |
| **HighLocal** | A specific type of `HighSymbol` representing a local variable. |
| **LocalSymbolMap** | A container within a `HighFunction` that stores all discovered local symbols. |

Sources: [README.md:75-76](), [README.md:84-84]()

---

### Retrieving High Functions

Before resolving variables, you must obtain a `HighFunction` via the `DecompInterface`. This object provides the context necessary for the decompiler to map raw addresses and offsets back to logical symbols.

**High Function Retrieval Flow**

```mermaid
graph TD
    subgraph "Ghidra Code Entity Space"
        A["Function"] -->|decompileFunction| B["DecompileResults"]
        B -->|getHighFunction| C["HighFunction"]
        C -->|getLocalSymbolMap| D["LocalSymbolMap"]
        D -->|getSymbols| E["HighSymbol / HighLocal"]
    end

    subgraph "Natural Language Space"
        N1["Raw Binary Function"]
        N2["Decompiler Output"]
        N3["Variable Database"]
    end

    A --- N1
    B --- N2
    D --- N3
```

Sources: [README.md:83-84]()

---

### Resolving Stack Variables

A common challenge in P-Code analysis is identifying when a `Varnode` refers to a stack variable. This is rarely a direct reference; it often involves a `CAST` or `INT_ADD` operation relative to the stack pointer.

#### Simple Resolution: `get_stack_var_from_varnode`
For a basic `VarnodeAST`, the script checks if the Varnode represents an address in the stack space. It then uses the `LocalSymbolMap` to look up the symbol at that specific offset.

#### Recursive Resolution: `get_vars_from_varnode`
In complex P-Code, a variable might be nested behind several operations. The `get_vars_from_varnode` pattern recursively unwraps the following:
1.  **CAST**: Skips the cast and inspects the input Varnode.
2.  **INT_ADD**: If one input is a constant and the other is a pointer (like the stack pointer), it calculates the resulting offset to find the variable.

**Recursive Unwrapping Logic**

```mermaid
graph TD
    node_start["VarnodeAST"] --> is_def{Has Def Op?}
    is_def -- "No" --> is_stack{Is Stack Space?}
    is_stack -- "Yes" --> find_sym["Lookup in LocalSymbolMap"]
    
    is_def -- "Yes" --> op_type{Op Mnemonic}
    op_type -- "CAST" --> unwrap_cast["Recurse on Input 0"]
    op_type -- "INT_ADD" --> check_ptr["Check for Stack Pointer"]
    check_ptr --> calc_offset["Calculate Offset"]
    calc_offset --> find_sym
    
    unwrap_cast --> is_def
```

Sources: [README.md:75-76](), [README.md:102-103]()

---

### Working with Bitness and Masks

When calculating offsets or addresses from P-Code constants, it is essential to account for the program's bitness. Ghidra constant Varnodes may contain sign-extended values that need to be masked to the appropriate size (e.g., 32-bit or 64-bit) to match the `AddressSpace` requirements.

Key classes used for bitness-aware resolution:
*   **`AddressSpace`**: Used to verify if a Varnode belongs to `stack`, `register`, or `unique` spaces.
*   **`LocalSymbolMap`**: Accessed via `HighFunction.getLocalSymbolMap()`, this is the primary authority for mapping offsets to `HighSymbol` objects. [README.md:84-84]()

---

### Implementation Summary

The following table summarizes the data flow from a raw `PcodeOpAST` to a human-readable variable name.

| Step | Operation | Entity Involved |
| :--- | :--- | :--- |
| 1 | Iterate P-Code Ops | `HighFunction.getPcodeOps()` |
| 2 | Extract Input Varnode | `PcodeOpAST.getInput(index)` |
| 3 | Resolve Definition | `VarnodeAST.getDef()` |
| 4 | Match Symbol | `LocalSymbolMap.getSymbol(address)` |
| 5 | Access Metadata | `HighSymbol.getName()`, `HighSymbol.getDataType()` |

Sources: [README.md:84-84](), [README.md:102-102]()

---

# Page: Decompiler Interface

# Decompiler Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The decompiler is one of Ghidra's most powerful components, transforming low-level machine code into a high-level pseudo-C representation. In the `GhidraSnippets` codebase, the decompiler is accessed primarily through the `DecompInterface` class for complex analysis and `FlatDecompilerAPI` for quick tasks. This interface provides not only the human-readable source code but also the underlying `HighFunction` and `PcodeOpAST` structures required for automated program analysis.

### Architectural Overview

The decompiler operates as a separate process that communicates with Ghidra. To use it, a script must initialize a `DecompInterface`, associate it with the current program, and then call `decompileFunction`.

#### Decompiler Interaction Flow
This diagram illustrates how a script moves from a raw `Function` object to high-level analysis entities using the `DecompInterface`.

Title: Decompiler Analysis Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        "C Source Code"
        "Local Variables"
        "Function Logic"
    end

    subgraph "Code Entity Space"
        Function["ghidra.program.model.listing.Function"]
        DI["ghidra.app.decompiler.DecompInterface"]
        DR["ghidra.app.decompiler.DecompileResults"]
        HF["ghidra.program.model.pcode.HighFunction"]
        LSM["ghidra.program.model.pcode.LocalSymbolMap"]

        Function --> DI
        DI -- "decompileFunction()" --> DR
        DR -- "getDecompiledFunction().getC()" --> "C Source Code"
        DR -- "getHighFunction()" --> HF
        HF -- "getLocalSymbolMap()" --> LSM
        LSM -- "getSymbols()" --> "Local Variables"
    end
```
Sources: [README.md:175-180](), [README.md:630-645](), [README.md:670-685]()

---

### Core Usage Patterns

The `GhidraSnippets` repository categorizes decompiler usage into three primary functional areas:

#### 1. Printing Decompiled Code
For tasks that only require the pseudo-C text (e.g., exporting code or quick inspection), the `FlatDecompilerAPI` provides a simplified wrapper. For more control, such as setting timeouts or specific decompiler options, the `DecompInterface` is used directly to retrieve a `DecompiledFunction` object.

For details, see [Printing Decompiled Code](#5.1).

#### 2. Extracting Variable Information
Beyond text, the decompiler performs "variable recovery," mapping stack offsets and registers to named high-level variables (`HighSymbol`). By accessing the `HighFunction` from the `DecompileResults`, scripts can iterate through the `LocalSymbolMap` to extract data types, storage locations, and variable names.

For details, see [Extracting Variable Information from the Decompiler](#5.2).

#### 3. Working with Comments
The decompiler integrates various types of comments into its output. While some comments are manually placed by users, others (Automatic Comments) are generated by Ghidra's analysis engine to explain complex operations. These are accessed via the `CodeUnit` and `DisplayableEol` APIs.

For details, see [Working with Comments](#5.3).

---

### Key API Components

The following table summarizes the primary classes used when interacting with the decompiler interface:

| Class | Role | Source |
| :--- | :--- | :--- |
| `FlatDecompilerAPI` | High-level wrapper for quick decompilation tasks. | [README.md:167-175]() |
| `DecompInterface` | The main engine for configuring and executing decompilation. | [README.md:630-635]() |
| `DecompileResults` | Container for the output of a decompilation attempt, including errors and ASTs. | [README.md:640-645]() |
| `HighFunction` | The decompiler's internal representation of a function, including refined P-Code. | [README.md:680-685]() |
| `LocalSymbolMap` | A collection of all variables (parameters and locals) identified by the decompiler. | [README.md:688-692]() |

### Decompiler Logic Mapping
This diagram bridges the script logic to the specific Ghidra entities used to resolve program state.

Title: Variable and Symbol Resolution
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Variable Name"
        "Data Type"
        "Stack Offset"
    end

    subgraph "Code Entity Space"
        HS["HighSymbol"]
        VD["Varnode"]
        DT["DataType"]
        
        HS -- "getName()" --> "Variable Name"
        HS -- "getDataType()" --> DT
        DT -- "getName()" --> "Data Type"
        HS -- "getStorage()" --> VD
        VD -- "getOffset()" --> "Stack Offset"
    end
```
Sources: [README.md:688-710](), [README.md:585-600]()

---
**Next Steps:**
- To simply print C code, proceed to [Printing Decompiled Code](#5.1).
- To perform deep analysis on variables and types, proceed to [Extracting Variable Information from the Decompiler](#5.2).

---

# Page: Printing Decompiled Code

# Printing Decompiled Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes how to programmatically decompile functions and retrieve pseudo-C output. Ghidra provides two primary ways to interact with the decompiler: the high-level `FlatDecompilerAPI` for quick string output, and the more robust `DecompInterface` for detailed analysis and metadata retrieval.

## Decompiler API Selection

When choosing an interface for decompilation, consider the depth of information required:

| Feature | `FlatDecompilerAPI` | `DecompInterface` |
| :--- | :--- | :--- |
| **Complexity** | Low (Simple wrapper) | Moderate (Requires setup/cleanup) |
| **Output** | String (Pseudo-C) | `DecompileResults` object |
| **Metadata** | None | Full Access (PCode, Varnodes, HighFunction) |
| **State** | Managed internally | Managed by script (must `openProgram`) |

### Using FlatDecompilerAPI

The `FlatDecompilerAPI` is a convenience wrapper around the decompiler. It is the fastest way to get a string representation of a function's pseudo-C code [README.md:167-175]().

```python
from ghidra.app.decompiler.flatapi import FlatDecompilerAPI
from ghidra.program.flatapi import FlatProgramAPI

# Initialize APIs
fpapi = FlatProgramAPI(getState().getCurrentProgram())
fdapi = FlatDecompilerAPI(fpapi)

# Decompile a function by name
main_decomp = fdapi.decompile(fpapi.getFunction('main'))
print(main_decomp)
```
**Sources:** [README.md:171-180]()

## Using DecompInterface for Detailed Output

For most technical tasks beyond simple printing, the `DecompInterface` is preferred. It provides access to `DecompileResults`, which contains both the C code and the `HighFunction` representation used for deeper analysis [README.md:653-662]().

### Implementation Pattern

1. **Initialize**: Create a `DecompInterface` instance [README.md:656]().
2. **Open Program**: Use `openProgram(program)` to prepare the decompiler for the specific binary [README.md:657]().
3. **Decompile**: Call `decompileFunction(function, timeout, monitor)` [README.md:659]().
4. **Extract**: Use `getDecompiledFunction().getC()` to retrieve the code string [README.md:661]().

### Data Flow: From Function to Pseudo-C

The following diagram illustrates the transformation of a `Function` object into a C-code string using the Complex API entities.

**Decompilation Logic Flow**
```mermaid
graph TD
    subgraph "Ghidra API Entities"
        A["Function (ProgramDB)"] --> B["DecompInterface"]
        B --> C["DecompileResults"]
        C --> D["DecompiledFunction"]
        D --> E["String (Pseudo-C)"]
    end

    subgraph "Method Calls"
        B -- "decompileFunction()" --> C
        C -- "getDecompiledFunction()" --> D
        D -- "getC()" --> E
    end
```
**Sources:** [README.md:653-661]()

## Code Snippet: Printing Decompiled Code

This snippet demonstrates the standard boilerplate for using the `DecompInterface` to print the decompiled source of the function currently at the cursor (`currentLocation`).

```python
from ghidra.app.decompiler import DecompInterface
from ghidra.util.task import ConsoleTaskMonitor

# 1. Setup the Decompiler Interface
program = getCurrentProgram()
decomp_interface = DecompInterface()
decomp_interface.openProgram(program)

# 2. Get the function at the current cursor location
func = getFunctionContaining(currentAddress)

if func:
    # 3. Decompile the function
    # Arguments: function, timeout (seconds), task monitor
    results = decomp_interface.decompileFunction(func, 0, ConsoleTaskMonitor())
    
    # 4. Check for success and print the C code
    if results.decompileCompleted():
        decomp_func = results.getDecompiledFunction()
        print(decomp_func.getC())
    else:
        print("Decompilation failed: {}".format(results.getErrorMessage()))
else:
    print("No function found at current address.")
```
**Sources:** [README.md:653-666]()

## Entity Mapping: API to Output

This diagram maps the code entities involved in the decompilation process to the specific roles they play in generating the final output.

**Entity Role Mapping**
```mermaid
graph LR
    subgraph "Input Space"
        InputFunc["Function Object"]
    end

    subgraph "Processing Space (DecompInterface)"
        Logic["Decompiler Engine"]
        Results["DecompileResults"]
    end

    subgraph "Output Space"
        Code["getC() -> Pseudo-C String"]
        High["getHighFunction() -> AST/PCode"]
    end

    InputFunc --> Logic
    Logic --> Results
    Results --> Code
    Results --> High
```
**Sources:** [README.md:653-662](), [README.md:682-685]()

## Key Classes Summary

| Class | Description |
| :--- | :--- |
| `DecompInterface` | The primary engine for performing decompilation. Requires `openProgram()` before use [README.md:656-657](). |
| `DecompileResults` | The container returned after decompilation. Contains status flags and the resulting function data [README.md:659-661](). |
| `DecompiledFunction` | A wrapper for the generated C code and the mapping between the code and the program addresses [README.md:661](). |
| `ConsoleTaskMonitor` | A dummy monitor used to track progress or allow cancellation in long-running decompilation tasks [README.md:659](). |

**Sources:** [README.md:653-666]()

---

# Page: Extracting Variable Information from the Decompiler

# Extracting Variable Information from the Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Ghidra Decompiler provides a high-level representation of a function's variables that is far more descriptive than the raw stack offsets or registers found in the disassembly listing. By interfacing with the `DecompInterface`, scripts can access the `HighFunction` and its associated `LocalSymbolMap` to recover names, data types, and storage details for both local variables and parameters.

### Implementation Overview

To extract variable information, a script must first initialize a `DecompInterface` and perform a full decompilation of the target function. This process populates the `HighFunction` object, which serves as the entry point for accessing the decompiler's internal symbol table.

#### Data Flow and Key Classes

The following diagram illustrates the relationship between the core Ghidra classes used to navigate from a `Function` to its individual `HighSymbol` objects.

**Variable Recovery Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Function to Analyze"]
        B["Symbol Table"]
        C["Variable Properties"]
    end

    subgraph "Code Entity Space"
        A --> F["ghidra.program.model.listing.Function"]
        F --> DI["ghidra.app.decompiler.DecompInterface"]
        DI --> DR["ghidra.app.decompiler.DecompileResults"]
        DR --> HF["ghidra.program.model.pcode.HighFunction"]
        HF --> LSM["ghidra.program.model.pcode.LocalSymbolMap"]
        LSM --> HS["ghidra.program.model.pcode.HighSymbol"]
        HS --> C
    end

    F -- "decompileFunction()" --> DR
    DR -- "getHighFunction()" --> HF
    HF -- "getLocalSymbolMap()" --> LSM
    LSM -- "getSymbols()" --> HS
```
Sources: [README.md:1243-1262](), [README.md:1270-1282]()

### Accessing HighFunction and Symbols

The `HighFunction` represents the decompiler's "refined" view of a function. Unlike the `Function` object in the standard listing, the `HighFunction` contains `HighSymbol` objects that link variables to their specific `Varnode` storage.

To retrieve these symbols:
1. Initialize `DecompInterface` and call `openProgram` [README.md:1243-1247]().
2. Execute `decompileFunction` to obtain `DecompileResults` [README.md:1250-1250]().
3. Call `getHighFunction()` on the results [README.md:1252-1252]().
4. Access the `LocalSymbolMap` via `getLocalSymbolMap()` and iterate through the symbols using `getSymbols()` [README.md:1255-1257]().

**Symbol Resolution Logic**
```mermaid
graph LR
    subgraph "Decompiler Analysis"
        direction TB
        S1["DecompInterface.decompileFunction()"]
        S2["HighFunction"]
        S3["LocalSymbolMap"]
    end

    subgraph "Variable Metadata"
        direction TB
        M1["Name (getName)"]
        M2["DataType (getDataType)"]
        M3["Storage (getStorage)"]
        M4["Is Parameter (isParameter)"]
    end

    S1 --> S2
    S2 --> S3
    S3 -->|"Iterate Symbols"| M1
    S3 -->|"Iterate Symbols"| M2
    S3 -->|"Iterate Symbols"| M3
    S3 -->|"Iterate Symbols"| M4
```
Sources: [README.md:1255-1282]()

### Symbol Metadata Fields

Each `HighSymbol` object provides several methods to extract the refined variable information recovered by the decompiler's data-flow analysis.

| Field | Method | Description |
| :--- | :--- | :--- |
| **Name** | `getName()` | The name assigned by the decompiler (e.g., `local_38`, `uVar1`, or a user-defined name) [README.md:1271-1271](). |
| **Data Type** | `getDataType()` | The recovered `DataType` object, representing the variable's C-type (e.g., `int`, `char *`) [README.md:1272-1272](). |
| **Storage** | `getStorage()` | The physical location of the variable, such as a register (e.g., `RAX`) or a stack offset (e.g., `Stack[0x8]`) [README.md:1273-1273](). |
| **Size** | `getSize()` | The size of the variable in bytes [README.md:1274-1274](). |
| **PC Address** | `getPCAddress()` | The program counter address where this symbol is first defined or valid [README.md:1275-1275](). |
| **Is Parameter** | `isParameter()` | A boolean flag indicating if the symbol is a function argument [README.md:1276-1276](). |

Sources: [README.md:1270-1282]()

### Annotated Output Example

When iterating symbols in a standard function (e.g., `main`), the decompiler typically identifies both local stack variables and parameters passed via registers. Below is an example of the information extracted from a `HighSymbol` iteration:

```text
--- Symbol Information ---
Name:           choice
Data Type:      int
Storage:        Stack[0x-3c]
Size:           4
PC Address:     00401234
Is Parameter:   False

Name:           argc
Data Type:      int
Storage:        EDI
Size:           4
PC Address:     00401200
Is Parameter:   True
```
Sources: [README.md:1284-1300]()

### Handling Variable Storage

One of the primary advantages of using the decompiler for variable extraction is its ability to resolve `Varnode` storage. While the `FlatProgramAPI` might only show raw stack offsets, the `HighSymbol.getStorage()` method returns a `VariableStorage` object that correctly identifies whether a variable lives in a register, on the stack, or in a unique (temporary) space created during decompilation [README.md:1273-1273]().

For variables located on the stack, the storage string will typically follow the format `Stack[0x<offset>]`. This offset is relative to the function's frame base, which the decompiler normalizes across different architectures [README.md:1273-1273]().

Sources: [README.md:1255-1273]()

---

# Page: Working with Comments

# Working with Comments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the programmatic management of Ghidra's commenting system. Ghidra supports five distinct types of manual comments (EOL, PRE, POST, PLATE, and REPEATABLE) which are stored as part of the program's `CodeUnit` data. Additionally, this section covers **Automatic Comments**, which are volatile, analysis-generated annotations that do not persist in the same way as standard comments.

## Comment Types and Storage

Ghidra categorizes comments into five types, each serving a specific visual and structural purpose in the Listing view. These comments are accessed via the `CodeUnit` interface, which is the base interface for both `Instruction` and `Data` objects [README.md:89-95]().

### The Five Standard Comment Types

| Comment Type | Description | Constant (CodeUnit) |
| :--- | :--- | :--- |
| **EOL** | End-of-Line comments appearing to the right of an instruction. | `CodeUnit.EOL_COMMENT` |
| **PRE** | Comments appearing immediately before the code unit. | `CodeUnit.PRE_COMMENT` |
| **POST** | Comments appearing immediately after the code unit. | `CodeUnit.POST_COMMENT` |
| **PLATE** | Comments enclosed in a bordered box above the code unit. | `CodeUnit.PLATE_COMMENT` |
| **REPEATABLE** | Comments that propagate to all referenced locations of the code unit. | `CodeUnit.REPEATABLE_COMMENT` |

### Data Flow: Retrieving Manual Comments

To retrieve a comment, you must obtain a `CodeUnit` at a specific address and call `getComment(int type)`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserComment["'User-defined note'"]
    end

    subgraph "Code Entity Space"
        Program["ProgramDB"]
        Listing["Listing"]
        CU["CodeUnit (Instruction/Data)"]
        CMT_TYPE["Comment Type Constant"]
        
        Program -- "getListing()" --> Listing
        Listing -- "getCodeUnitAt(Address)" --> CU
        CU -- "getComment(int type)" --> UserComment
    end

    Sources["Sources: [README.md:92-93]()"]
```

Sources: [README.md:92-93]()

## Programmatic Access to Standard Comments

The following logic demonstrates how to iterate through functions and extract specific comment types (e.g., EOL and PLATE) using the `Listing` and `CodeUnit` APIs.

```python
# Based on snippets in README.md
listing = currentProgram.getListing()
function = getFunctionContaining(here())

# Iterate over every instruction/data in the function
codeUnits = listing.getCodeUnits(function.getBody(), True)
for cu in codeUnits:
    # Get End-of-Line comment
    eol = cu.getComment(cu.EOL_COMMENT)
    # Get Plate comment
    plate = cu.getComment(cu.PLATE_COMMENT)
    
    if eol:
        print("Address: {} EOL: {}".format(cu.getAddress(), eol))
```

Sources: [README.md:92-93]()

## Automatic Comments

Automatic Comments are light-gray annotations generated dynamically by Ghidra's analyzers. Unlike standard comments, they are not stored in the `CodeUnit` comment fields. Instead, they are generated at runtime to provide context, such as identifying the target of a pointer or the value of a constant.

To access these, you must use the `DisplayableEol` class, which aggregates all information shown in the EOL column of the Listing [README.md:91-91]().

### Accessing Automatic Comments

```mermaid
graph TD
    subgraph "Code Entity Space"
        CU["CodeUnit"]
        DEOL["DisplayableEol"]
        Program["ProgramDB"]
        Options["Options (Comment Options)"]
        
        CU -- "Passed to Constructor" --> DEOL
        Program -- "getOptions('Listing Fields')" --> Options
        DEOL -- "getAutomaticComment()" --> AutoStr["'Automatic Comment String'"]
    end

    subgraph "Natural Language Space"
        AutoStr -- "Displayed as" --> GrayText["Light-gray text in UI"]
    end
    
    Sources["Sources: [README.md:91-91]()"]
```

### Implementation Example

The `DisplayableEol` object requires the `CodeUnit` and the program's current options to determine what should be displayed.

```python
from ghidra.app.util.viewer.field import DisplayableEol

# Get the CodeUnit at the current cursor
cu = currentProgram.getListing().getCodeUnitAt(currentAddress)

# DisplayableEol(CodeUnit, rowID, fullDisplay, maxLines, showRepeatable, showAutomatic, showRef)
# Often used with default settings to extract analysis-generated strings
eol_display = DisplayableEol(cu, True, True, True, 5, True, True)
auto_comment = eol_display.getAutomaticComment()

if auto_comment:
    print("Address: {} Auto: {}".format(cu.getAddress(), auto_comment))
```

Sources: [README.md:91-91]()

## Summary of Access Methods

| Task | Class/Method | Notes |
| :--- | :--- | :--- |
| **Read Manual Comment** | `CodeUnit.getComment(int type)` | Requires `CodeUnit` instance; returns `String`. |
| **Write Manual Comment** | `CodeUnit.setComment(int type, String)` | Persists to the program database. |
| **Read Auto Comment** | `DisplayableEol.getAutomaticComment()` | Requires `DisplayableEol` instance; transient data. |
| **Iterate Comments** | `Listing.getCodeUnits(AddressSetView, forward)` | Used to batch-process comments in a function. |

Sources: [README.md:89-95]()

---

# Page: PCode Analysis and Emulation

# PCode Analysis and Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



PCode is Ghidra's register-transfer language (RTL) designed to represent machine instructions in a platform-independent way. This intermediate representation (IR) allows analysis scripts to perform data-flow modeling, emulation, and structural analysis regardless of the underlying processor architecture (e.g., x86, ARM, MIPS).

This section covers how to interact with PCode at different levels of abstraction, from raw translation to high-level decompilation and dynamic execution.

### PCode Representation and Analysis

Ghidra provides two primary forms of PCode: **Raw PCode**, which is a direct translation of machine instructions, and **Refined PCode**, which is the output of the decompiler's simplification and data-flow analysis passes.

*   **Static Analysis**: By iterating over `PcodeOp` objects, scripts can perform program slicing to trace data dependencies or plot Abstract Syntax Trees (AST) to visualize the logic of a function.
*   **Dynamic Emulation**: Using the `EmulatorHelper` class, scripts can execute PCode snippets in a lightweight virtual environment to determine register values or memory states at specific program points.

#### System Architecture Overview

The following diagram illustrates the relationship between the Ghidra Program, the Decompiler, and the PCode analysis components.

**PCode Data Flow Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Machine Instructions"
        "Decompiled C Code"
        "Data Flow Graph"
    end

    subgraph "Code Entity Space"
        Instruction["Instruction (Listing)"]
        RawPcode["Raw PCode (PcodeOp)"]
        HighFunction["HighFunction (Decompiler)"]
        RefinedPcode["PcodeOpAST"]
        Emu["EmulatorHelper"]

        Instruction -- "translate" --> RawPcode
        RawPcode -- "DecompInterface.decompileFunction()" --> HighFunction
        HighFunction -- "contains" --> RefinedPcode
        RawPcode -- "emulate" --> Emu
        RefinedPcode -- "DecompilerUtils.getBackwardSlice()" --> Slicing["Program Slice"]
    end

    "Machine Instructions" -.-> Instruction
    "Decompiled C Code" -.-> HighFunction
    "Data Flow Graph" -.-> RefinedPcode
```
Sources: [README.md:98-105](), [README.md:115-119]()

---

### [Raw and Refined PCode](#6.1)

PCode analysis begins with understanding the two tiers of the IR. **Raw PCode** maps closely to the `Instruction` objects found in the `Listing` pane and is useful for simple instruction-level logic. **Refined PCode** (represented by `PcodeOpAST`) is generated by the decompiler and includes information about high-level variables and simplified logic (e.g., removing redundant flags).

For details on how to dump these forms and iterate through `PcodeOp` mnemonics, see [Raw and Refined PCode](#6.1).

**Key Classes:**
*   `ghidra.program.model.pcode.PcodeOp`: The base class for all PCode operations.
*   `ghidra.program.model.pcode.PcodeOpAST`: Refined PCode operations associated with the decompiler's AST.

Sources: [README.md:101-102]()

---

### [Emulating Functions with EmulatorHelper](#6.2)

The `EmulatorHelper` class provides a powerful way to execute PCode without needing a full debugger or external VM. This is particularly useful for decrypting strings, resolving indirect jumps, or calculating complex checksums during static analysis.

For a step-by-step guide on initializing the emulator, writing to registers (e.g., `RAX`, `RIP`), and stepping through execution, see [Emulating Functions with EmulatorHelper](#6.2).

**Key Methods:**
*   `writeRegister(String name, long value)`: Sets the state of the virtual CPU.
*   `step(TaskMonitor monitor)`: Executes a single PCode operation or instruction.
*   `readMemoryValue(Address addr, int size)`: Retrieves results from the virtual memory space.

Sources: [README.md:100]()

---

### [Plotting ASTs and Program Slicing](#6.3)

Advanced PCode analysis often involves visualizing the relationships between operations. **AST Plotting** allows you to export the `HighFunction` structure to formats like DOT for visualization in Graphviz. **Program Slicing** uses `DecompilerUtils` to find all instructions that contribute to a specific `Varnode` (Backward Slice) or all instructions affected by it (Forward Slice).

For details on implementing these techniques, see [Plotting ASTs and Program Slicing](#6.3).

**Code Entities:**
*   `ghidra.app.decompiler.DecompilerUtils`: Provides `getBackwardSlice()` and `getForwardSlice()`.
*   `ghidra.program.model.pcode.Varnode`: The operands (registers, constants, or memory) used by PcodeOps.

Sources: [README.md:103](), [README.md:117]()

---

### [Creating Call Graphs](#6.4)

While individual function analysis is useful, understanding the relationship between functions is critical for large-scale binaries. Using the `DirectedGraph` API, you can construct a Call Graph by iterating through function cross-references (`ReferenceManager`).

For details on building and exporting call graphs, see [Creating Call Graphs](#6.4).

**Call Graph Construction Flow**
```mermaid
graph LR
    subgraph "Analysis Logic"
        FM["FunctionManager"]
        Refs["ReferenceManager"]
        DG["DirectedGraph"]
    end

    FM -- "getFunctions()" --> F["Function"]
    F -- "getReferencesTo()" --> Refs
    Refs -- "addEdge()" --> DG
    DG -- "export" --> Result["Graph Visualization"]
```
Sources: [README.md:110]()

---

# Page: Raw and Refined PCode

# 6.1 Raw and Refined PCode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains the two primary forms of PCode available in Ghidra: **Raw PCode** and **Refined PCode**. PCode is Ghidra's Register Transfer Language (RTL), a platform-independent intermediate representation used to model the semantics of machine instructions. Understanding the transition from raw machine translation to the decompiler's high-level abstract syntax tree (AST) is critical for writing robust analysis scripts.

## Overview of PCode Types

Ghidra utilizes PCode at different stages of the analysis pipeline. The distinction lies in how much processing the decompiler has performed on the instructions.

### Raw PCode
Raw PCode is the direct translation of a machine instruction into PCode operations. It is generated by the Sleigh compiler and is visible in the Ghidra Listing pane (when enabled). Raw PCode is "stateless" in the sense that it does not account for data flow across the entire function; it only describes what a single instruction does to registers and memory [README.md:1034-1044]().

### Refined PCode (High PCode)
Refined PCode (often referred to as `PcodeOpAST`) is the result of the decompiler's analysis. During this process, the decompiler performs transformations such as constant folding, dead code elimination, and type propagation. Refined PCode is organized into a `HighFunction` and utilizes `VarnodeAST` objects, which link PCode operations together into a data-flow graph (AST) [README.md:1049-1060]().

---

## Data Flow: From Instruction to Refined PCode

The following diagram illustrates how Ghidra transforms raw binary data into the refined PCode used for high-level analysis.

### PCode Transformation Pipeline
```mermaid
graph TD
    subgraph "Listing Space (Raw)"
        A["Instruction (InstructionDB)"] -->|getPcode| B["Raw PcodeOp"]
    end

    subgraph "Decompiler Space (Refined)"
        C["DecompInterface"] -->|decompileFunction| D["DecompileResults"]
        D -->|getHighFunction| E["HighFunction"]
        E -->|getPcodeOps| F["Refined PcodeOpAST"]
    end

    B -.->|Analysis Input| C
```
**Sources:** [README.md:1034-1044](), [README.md:1049-1060](), [README.md:857-870]()

---

## Dumping Raw PCode

Raw PCode is accessed directly from an `Instruction` object. This is useful for scripts that need to understand the immediate side effects of an instruction (e.g., identifying which registers are modified) without invoking the full decompiler.

To dump raw PCode, iterate through the instructions of a function and call `getPcode()` on each [README.md:1034-1044]().

```python
# Snippet for dumping Raw PCode
func = getFunctionContaining(currentAddress)
insts = currentProgram.getListing().getInstructions(func.getBody(), True)

for inst in insts:
    print("Instruction: {} @ {}".format(inst, inst.getAddress()))
    # Raw PcodeOp array
    raw_pcode = inst.getPcode()
    for op in raw_pcode:
        print("  {}".format(op))
```
**Sources:** [README.md:1034-1044]()

---

## Dumping Refined PCode

Refined PCode requires the `DecompInterface`. Unlike Raw PCode, Refined PCode operations (`PcodeOpAST`) contain links to their inputs and outputs via `VarnodeAST`, allowing you to traverse the logic of the function as a graph.

### Implementation Logic
1.  Initialize `DecompInterface` [README.md:857-862]().
2.  Call `decompileFunction` to get `DecompileResults` [README.md:864-866]().
3.  Extract the `HighFunction` [README.md:867-868]().
4.  Iterate over `PcodeOpAST` objects using `getPcodeOps()` [README.md:1058-1060]().

```python
from ghidra.app.decompiler import DecompInterface

# Setup decompiler
decomp = DecompInterface()
decomp.openProgram(currentProgram)

# Get HighFunction
func = getFunctionContaining(currentAddress)
results = decomp.decompileFunction(func, 30, monitor)
high_func = results.getHighFunction()

# Iterate Refined PCode
if high_func:
    op_iter = high_func.getPcodeOps()
    for op in op_iter:
        print("Op: {} at {}".format(op.getMnemonic(), op.getSeqnum().getTarget()))
        # Refined PCode can be traced back to its Varnodes
        output = op.getOutput()
        if output:
            print("  Output: {}".format(output))
```
**Sources:** [README.md:857-870](), [README.md:1049-1060]()

---

## PCode Entity Mapping

This diagram bridges the gap between the Ghidra UI/Concepts and the underlying Java API classes used in the snippets.

### API Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        CON1["Machine Instruction"]
        CON2["PCode Operation"]
        CON3["Data Value/Register"]
        CON4["Function Logic"]
    end

    subgraph "Code Entity Space (API)"
        CON1 --- E1["ghidra.program.model.listing.Instruction"]
        CON2 --- E2["ghidra.program.model.pcode.PcodeOp"]
        CON3 --- E3["ghidra.program.model.pcode.Varnode"]
        CON4 --- E4["ghidra.program.model.pcode.HighFunction"]
    end

    E1 -->|getPcode| E2
    E4 -->|getPcodeOps| E2
    E2 -->|getInputs/getOutput| E3
```
**Sources:** [README.md:1034-1044](), [README.md:1049-1060](), [README.md:763-780]()

---

## Key Differences Summary

| Feature | Raw PCode | Refined (High) PCode |
| :--- | :--- | :--- |
| **Source** | `Instruction.getPcode()` | `HighFunction.getPcodeOps()` |
| **Scope** | Single instruction | Whole function analysis |
| **Class** | `PcodeOp` | `PcodeOpAST` |
| **Optimization** | None (Direct translation) | Constant folding, dead code removal |
| **Connectivity** | Disconnected | Connected via `VarnodeAST` |
| **Typical Use** | Fast, local instruction checks | Data-flow analysis, decompiler scripts |

**Sources:** [README.md:1034-1060](), [README.md:857-870]()

---

# Page: Emulating Functions with EmulatorHelper

# Emulating Functions with EmulatorHelper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide covers the `EmulatorHelper` API, which provides a high-level interface for PCode-based instruction emulation. Unlike native execution, `EmulatorHelper` simulates the effects of machine instructions by executing their underlying PCode operations within a managed state, allowing for fine-grained control over registers, memory, and execution flow.

### Overview of EmulatorHelper

The `EmulatorHelper` class is the primary entry point for dynamic analysis within Ghidra scripts. It abstracts the complexity of the underlying `Emulate` engine and provides methods to initialize state, manipulate memory/registers, and step through code.

```mermaid
graph TD
    subgraph "Initialization Space"
        A["Program (ProgramDB)"] --> B["EmulatorHelper"]
    end

    subgraph "Execution Space"
        B --> C["writeRegister()"]
        B --> D["writeMemoryValue()"]
        C --> E["step(monitor)"]
        D --> E
        E --> F["readRegister()"]
        E --> G["readMemory()"]
    end

    subgraph "Code Entities"
        B -- "uses" --> H["ghidra.app.emulator.EmulatorHelper"]
        E -- "returns" --> I["ghidra.program.model.address.Address"]
    end
```
Sources: [README.md:100-100](), [README.md:1042-1065]()

### Initializing the Emulator

To begin emulation, you must instantiate `EmulatorHelper` using the current program. The emulator will automatically use the architecture specifications (Sleigh) associated with the program.

Key initialization steps include:
1. **Instantiation**: Create the `EmulatorHelper` object.
2. **Setting the PC**: Use `writeRegister` with the program counter register (e.g., `RIP`, `EIP`, `PC`) to set the starting point.
3. **Mapping Memory**: Ensure the memory required by the function is initialized.

```python
from ghidra.app.emulator import EmulatorHelper

# Initialize emulator for the current program
emu = EmulatorHelper(currentProgram)

# Set the starting address (e.g., start of a function)
func = getFunctionAt(0x00401234)
start_addr = func.getEntryPoint()
emu.writeRegister(emu.getPCRegister(), start_addr.getOffset())
```
Sources: [README.md:1044-1052]()

### Managing State: Registers and Memory

The emulator maintains an isolated state. You must manually populate registers and memory if the code being emulated expects specific inputs (like function arguments).

#### Register Access
Registers are accessed by name. Note that register names are architecture-specific (e.g., `RAX` for x86_64, `x0` for AArch64).

| Method | Description |
| :--- | :--- |
| `getPCRegister()` | Returns the name of the Program Counter register for the current arch. |
| `writeRegister(name, value)` | Sets the value of a specific register. |
| `readRegister(name)` | Retrieves the current value of a register. |

#### Memory Access
`EmulatorHelper` provides multiple ways to interact with memory. While it can read from the program's static memory, write operations only affect the emulator's internal state.

*   **`writeMemoryValue(address, size, value)`**: Writes a numeric value of a specific byte size to an address.
*   **`writeMemory(address, bytes)`**: Writes a raw byte array to the emulator's memory.

```python
# Setting up a stack pointer
emu.writeRegister("RSP", 0x7ffffff0)

# Writing an argument to a register (System V AMD64 ABI: RDI)
emu.writeRegister("RDI", 0x1337)

# Writing data to memory
string_addr = toAddr(0x7ff00000)
emu.writeMemoryValue(string_addr, 4, 0x41414141) 
```
Sources: [README.md:1053-1061]()

### Execution Control

The execution loop typically involves stepping through instructions until a termination condition is met (e.g., reaching a specific address or a `RET` instruction).

#### Stepping and Monitoring
The `step(monitor)` method executes a single PCode operation or instruction. It returns a boolean indicating if the step was successful.

```mermaid
sequenceDiagram
    participant S as Script
    participant E as EmulatorHelper
    participant M as TaskMonitor
    
    S->>E: step(monitor)
    E->>E: Execute PCode
    E-->>S: return success (bool)
    S->>E: getExecutionAddress()
    E-->>S: return Address
```

#### The Emulation Loop
A common pattern is to loop until the `ExecutionAddress` matches a target end address.

```python
# Emulate until we hit the end of the function
end_addr = 0x004012af
while monitor.isCancelled() == False:
    curr_addr = emu.getExecutionAddress()
    if curr_addr == toAddr(end_addr):
        break
    
    # Step the emulator
    success = emu.step(monitor)
    if not success:
        print("Emulation error: {}".format(emu.getLastError()))
        break
```
Sources: [README.md:1062-1075]()

### Practical Example: Function Emulation

The following diagram illustrates the data flow when emulating a function that performs a simple calculation.

**Data Flow: Function Emulation**
```mermaid
graph LR
    subgraph "Input State"
        RDI["Register RDI (Arg 1)"]
        RSI["Register RSI (Arg 2)"]
    end

    subgraph "Emulator Engine"
        EE["EmulatorHelper.step()"]
        PC["PC / RIP"]
    end

    subgraph "Output State"
        RAX["Register RAX (Return)"]
    end

    RDI --> EE
    RSI --> EE
    PC --> EE
    EE --> RAX
```

#### Reading the Result
After the loop terminates, use `readRegister` to extract the result of the computation, usually stored in the architecture's return register (e.g., `RAX` for x64).

```python
result = emu.readRegister("RAX")
print("Function returned: 0x{:x}".format(result))
```
Sources: [README.md:1077-1080]()

### Key Classes Summary

| Class | Role |
| :--- | :--- |
| `ghidra.app.emulator.EmulatorHelper` | Main API for controlling PCode emulation. |
| `ghidra.program.model.address.Address` | Represents memory locations within the emulator. |
| `ghidra.util.task.TaskMonitor` | Used to handle script cancellation during long emulation runs. |

Sources: [README.md:1044-1080]()

---

# Page: Plotting ASTs and Program Slicing

# Plotting ASTs and Program Slicing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section covers two advanced PCode analysis techniques used to understand data flow and logic dependencies within a program. First, it explores how to visualize a function's **Abstract Syntax Tree (AST)** by mapping PCode operations and Varnodes into a graph structure. Second, it details **Program Slicing**, a method for isolating all instructions and data dependencies that contribute to (backward slice) or are affected by (forward slice) a specific value.

## Plotting a Function AST

Visualizing the relationship between PCode operations and their inputs/outputs as a graph helps in understanding complex data flows that are difficult to track in raw text. By treating `PcodeOpAST` objects as nodes and `VarnodeAST` objects as edges (or intermediate nodes), scripts can generate a directed graph of a function's logic.

### Implementation and Data Flow

The plotting process relies on the `HighFunction` obtained from the `DecompInterface` [README.md:925-932](). The script iterates through all `PcodeOpAST` objects in the function and maps their inputs and outputs. 

To visualize this in a Python environment like Jython, libraries such as `networkx` and `pydot` are used to convert the Ghidra objects into a format that can be rendered as an image (e.g., PNG or SVG).

| Entity | Role in Graph | Ghidra Class |
| :--- | :--- | :--- |
| **Node** | Represents a PCode operation (e.g., `INT_ADD`, `CALL`). | `ghidra.program.model.pcode.PcodeOpAST` |
| **Edge** | Represents the data flow (Varnodes) between operations. | `ghidra.program.model.pcode.VarnodeAST` |

### AST Visualization Logic

The following diagram illustrates how the script bridges Ghidra's internal PCode representation to a visual graph structure.

**Diagram: PCode to AST Graph Mapping**
```mermaid
graph TD
    subgraph "Ghidra Code Entity Space"
        HF["HighFunction"]
        PO["PcodeOpAST (e.g., CPUI_INT_ADD)"]
        VN_IN["Input VarnodeAST"]
        VN_OUT["Output VarnodeAST"]
    end

    subgraph "Visualization Space (networkx/pydot)"
        G["Graph Object"]
        Node1["Op Node"]
        Node2["Value Node"]
    end

    HF -- "iterates ops" --> PO
    PO -- "getInputs()" --> VN_IN
    PO -- "getOutput()" --> VN_OUT

    PO -- "add_node()" --> Node1
    VN_IN -- "add_edge()" --> Node1
    Node1 -- "add_edge()" --> VN_OUT
    VN_OUT -- "add_node()" --> Node2
```
**Sources:** [README.md:918-958]()

## Program Slicing

Program slicing is a technique used to extract the subset of a program that influences the value of a variable at a specific point (Backward Slice) or the subset that is influenced by a variable (Forward Slice). In Ghidra, this is performed at the PCode level using the `DecompilerUtils` class.

### Slicing Types

1.  **Backward Slice**: Traces the history of a `Varnode`. It answers: "What operations and variables resulted in this value?" This is highly effective for vulnerability research, such as finding the source of a buffer size argument [README.md:1158-1180]().
2.  **Forward Slice**: Traces the impact of a `Varnode`. It answers: "Where is this value used later in the program?" This is useful for tracking tainted data from an input source [README.md:1158-1180]().

### Technical Implementation

Slicing requires a `Varnode` as a starting seed. Because slicing operates on the refined data-flow graph, you must use a `VarnodeAST` retrieved from a `HighFunction` [README.md:1163-1168]().

*   **Function**: `DecompilerUtils.getBackwardSlice(seedVarnode)` [README.md:1174-1174]()
*   **Function**: `DecompilerUtils.getForwardSlice(seedVarnode)` [README.md:1177-1177]()

The result is a `Set<PcodeOp>` containing all operations involved in the slice.

### Slicing Data Flow

The diagram below shows the relationship between the Decompiler, the PCode operations, and the utility class that performs the slice.

**Diagram: Program Slicing Workflow**
```mermaid
flowchart LR
    Start["Seed VarnodeAST"] --> Utils["DecompilerUtils"]
    
    subgraph "Analysis Engine"
        Utils -- "getBackwardSlice()" --> BSlice["Set of PcodeOp (Ancestors)"]
        Utils -- "getForwardSlice()" --> FSlice["Set of PcodeOp (Descendants)"]
    end

    BSlice -- "trace to" --> Source["Constants / Input Params"]
    FSlice -- "trace to" --> Sink["Branching / Store Ops"]
```

### Example: Slicing from a Function Argument
When analyzing a function call, a researcher might want to know where the third argument comes from. The script would:
1.  Decompile the function containing the call [README.md:925-932]().
2.  Locate the `PcodeOpAST` for the `CALL` [README.md:522-525]().
3.  Extract the `VarnodeAST` for the specific argument [README.md:527-529]().
4.  Pass that Varnode to `getBackwardSlice` to see the logic that calculated it [README.md:1174-1174]().

**Sources:** [README.md:512-535](), [README.md:1158-1180]()

---

# Page: Creating Call Graphs

# Creating Call Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The purpose of a call graph is to represent the relationships between functions within a binary as a directed graph. In this graph, nodes represent functions, and directed edges represent calls from one function to another. This page explains how to build such a graph using Ghidra's `DirectedGraph` API by iterating through functions and their cross-references.

### Graph Construction Pattern

Building a call graph involves three primary steps:
1.  **Initializing the Graph**: Creating an instance of `DirectedGraph` and a `FunctionManager` to navigate the program's functions.
2.  **Iterating Functions**: Traversing every function in the program to create graph nodes.
3.  **Resolving Edges**: For each function, identifying its callers (cross-references) to draw edges from the caller to the callee.

The implementation relies on `ghidra.util.graph.DirectedGraph` and `ghidra.util.graph.Vertex` to store the structural data [README.md:1200-1215]().

#### Data Flow for Call Graph Generation

The following diagram illustrates how Ghidra entities are mapped to the graph structure:

**Entity Mapping: Program to Call Graph**
```mermaid
graph TD
    subgraph "Ghidra Code Entity Space"
        A["Program (ProgramDB)"] --> B["FunctionManager"]
        B --> C["Function"]
        C --> D["ReferenceManager"]
        D --> E["getReferencesTo(Address)"]
    end

    subgraph "Graph Logic Space"
        F["DirectedGraph"]
        G["Vertex (Function Node)"]
        H["Edge (Call Relationship)"]
    end

    C -.->|"Mapped to"| G
    E -.->|"Defines"| H
    F -.->|"Contains"| G
    F -.->|"Contains"| H
```
Sources: [README.md:1200-1210](), [README.md:1217-1225]()

### Implementation Details

The process begins by obtaining the `FunctionManager` from the current program [README.md:1217-1219](). The script then iterates through all functions using `getFunctions(true)`, which returns an iterator for functions in increasing address order [README.md:1223-1225]().

For each function found:
1.  A `Vertex` is created using the function's name [README.md:1226-1228]().
2.  The script retrieves all references to the function's entry point address [README.md:1230-1232]().
3.  If a reference is a call (identified by `isCall()`), the source function of that call is identified [README.md:1233-1236]().
4.  An edge is added to the `DirectedGraph` connecting the caller `Vertex` to the callee `Vertex` [README.md:1238-1240]().

**Call Graph Construction Logic**
```mermaid
sequenceDiagram
    participant FM as FunctionManager
    participant F as Function (Callee)
    participant RM as ReferenceManager
    participant DG as DirectedGraph
    
    FM->>F: Iterate next function
    F->>RM: getReferencesTo(entryPoint)
    loop For each Reference
        RM->>RM: check isCall()
        alt is a Call
            RM->>FM: getFunctionContaining(refSource)
            FM-->>DG: addEdge(callerVertex, calleeVertex)
        end
    end
```
Sources: [README.md:1223-1240]()

### Export and Visualization

Once the `DirectedGraph` is populated, it can be processed for external visualization. While the Ghidra API provides the internal structure, common patterns involve exporting this data to formats like DOT or GraphML.

The `DirectedGraph` class provides methods to access all vertices (`vertexSet()`) and edges (`edgeSet()`), which can be iterated to generate text-based graph descriptions [README.md:1242-1250]().

| Class/Method | Role |
| :--- | :--- |
| `ghidra.util.graph.DirectedGraph` | Container for the nodes and edges of the call graph [README.md:1200](). |
| `ghidra.util.graph.Vertex` | Represents a single function within the graph [README.md:1202](). |
| `ReferenceManager.getReferencesTo()` | Used to find all incoming pointers to a function's address [README.md:1230](). |
| `Reference.isCall()` | Filters references to ensure only actual call instructions are graphed [README.md:1234](). |
| `getFunctionContaining()` | Resolves the source address of a cross-reference back to a Function object [README.md:1236](). |

Sources: [README.md:1200-1250]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides definitions for codebase-specific terms, Ghidra API class names, and technical jargon used throughout the `GhidraSnippets` repository. It serves as a reference for onboarding engineers to understand the data structures and interfaces involved in Ghidra scripting.

## Core API Tiers

Ghidra provides different levels of abstraction for interacting with program data. The snippets in this repository transition between these tiers depending on the complexity of the task.

| Term | Definition | Key Classes |
| :--- | :--- | :--- |
| **Flat API** | A set of convenience wrappers providing stable, high-level access to Ghidra features. Designed for ease of use in scripts. | `FlatProgramAPI`, `FlatDecompilerAPI`, `FlatDebuggerAPI` |
| **Complex API** | The full Ghidra Java class hierarchy. Provides granular control but requires deeper knowledge of Ghidra's internal data models. | `ProgramDB`, `FunctionManager`, `DecompInterface` |

### API Hierarchy Mapping
The following diagram illustrates how the simplified Flat APIs relate to the underlying Complex API entities.

**Diagram: API Tier Relationship**
```mermaid
graph TD
    subgraph "Flat API Space"
        FP["FlatProgramAPI"]
        FD["FlatDecompilerAPI"]
    end

    subgraph "Complex API Space"
        PDB["ProgramDB (Program)"]
        DI["DecompInterface"]
        FM["FunctionManager"]
        L["Listing"]
    end

    FP -->|wraps| PDB
    FP -->|provides access| FM
    FP -->|provides access| L
    FD -->|requires| FP
    FD -->|uses| DI
```
**Sources:** [README.md:2-4](), [README.md:121-125](), [README.md:167-175]()

---

## Program and Project Entities

Terms related to how Ghidra organizes files and memory.

*   **Project**: A container for multiple programs and version control information.
    *   **Class**: `ghidra.framework.model.Project`
    *   **Reference**: [README.md:27-30]()
*   **Program**: A specific binary file being analyzed.
    *   **Class**: `ghidra.program.database.ProgramDB`
    *   **Reference**: [README.md:36-39]()
*   **Memory Block**: A contiguous section of memory in the program (e.g., `.text`, `.data`).
    *   **Class**: `ghidra.program.model.mem.MemoryBlock`
    *   **Reference**: [README.md:39]()

---

## Function Analysis and Decompilation

Definitions for entities encountered when analyzing code flow and high-level logic.

*   **High Function**: The decompiler's representation of a function, including recovered variables and P-Code AST.
    *   **Class**: `ghidra.program.model.pcode.HighFunction`
    *   **Reference**: [README.md:84](), [README.md:102]()
*   **Varnode**: A formal representation of a value in Ghidra (a triple of Address Space, Offset, and Size). `VarnodeAST` is the version used within the decompiler's syntax tree.
    *   **Class**: `ghidra.program.model.pcode.Varnode`, `ghidra.program.model.pcode.VarnodeAST`
    *   **Reference**: [README.md:75]()
*   **PcodeOp**: A single P-Code operation (e.g., `INT_ADD`, `CALL`, `LOAD`). `PcodeOpAST` represents an operation within the decompiler's syntax tree.
    *   **Class**: `ghidra.program.model.pcode.PcodeOp`, `ghidra.program.model.pcode.PcodeOpAST`
    *   **Reference**: [README.md:76](), [README.md:101-102]()
*   **Basic Block**: A sequence of instructions with one entry point and one exit point.
    *   **Class**: `ghidra.program.model.block.CodeBlock` (via `BasicBlockModel`)
    *   **Reference**: [README.md:57-60]()

### Code Entity Space Mapping
This diagram maps natural language analysis concepts to the specific Ghidra classes used in the snippets.

**Diagram: Analysis Concept to Code Entity**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        CF["Control Flow"]
        DF["Data Flow"]
        SC["Source Code"]
        XR["Cross References"]
    end

    subgraph "Code Entity Space"
        BBM["BasicBlockModel"]
        VNA["VarnodeAST"]
        POA["PcodeOpAST"]
        HF["HighFunction"]
        REF["ReferenceManager.getReferencesTo()"]
    end

    CF --- BBM
    DF --- VNA
    DF --- POA
    SC --- HF
    XR --- REF
```
**Sources:** [README.md:49](), [README.md:57-60](), [README.md:75-76](), [README.md:84](), [README.md:101-103]()

---

## Low-Level Analysis and Emulation

*   **Mnemonic**: The human-readable string representing a machine instruction (e.g., `MOV`, `PUSH`).
    *   **Method**: `Instruction.getMnemonicString()`
    *   **Reference**: [README.md:68]()
*   **EmulatorHelper**: A utility class used to emulate P-Code execution for a program.
    *   **Class**: `ghidra.app.emulator.EmulatorHelper`
    *   **Reference**: [README.md:100]()
*   **Program Slice**: A subset of a program's instructions that affect (or are affected by) a specific value at a specific point.
    *   **Utility**: `ghidra.app.plugin.core.decompile.actions.DecompilerUtils`
    *   **Reference**: [README.md:117]()

---

## Reference Table of Key API Entry Points

| Object | Source | Description |
| :--- | :--- | :--- |
| `currentProgram` | `getState().getCurrentProgram()` | The active program in the Ghidra tool. |
| `monitor` | Script Global Variable | A `TaskMonitor` used to check for cancellation and update progress. |
| `listing` | `currentProgram.getListing()` | Entry point for accessing instructions, data, and comments. |
| `fm` | `currentProgram.getFunctionManager()` | Entry point for iterating and searching functions. |

**Sources:** [README.md:130-132](), [README.md:154-156](), [README.md:174-175]()