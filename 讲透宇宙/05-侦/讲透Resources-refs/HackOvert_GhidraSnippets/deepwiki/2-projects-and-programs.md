<!-- source: DeepWiki mcp.deepwiki.com · repo HackOvert/GhidraSnippets · page 2 Projects and Programs · fetched 2026-11-16 -->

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

