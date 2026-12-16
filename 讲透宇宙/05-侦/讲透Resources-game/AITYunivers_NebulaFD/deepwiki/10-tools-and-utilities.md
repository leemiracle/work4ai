<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 10 Tools and Utilities · fetched 2026-11-16 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Utilities/DebugDumper.cs](Nebula.Core/Utilities/DebugDumper.cs)
- [Nebula.Tools/GameDumper/AssetDump.cs](Nebula.Tools/GameDumper/AssetDump.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs)
- [Nebula.Tools/GameDumper/GameDumper.csproj](Nebula.Tools/GameDumper/GameDumper.csproj)
- [Nebula.sln](Nebula.sln)

</details>



The `Nebula.Tools` project contains the extensible suite of utilities used to process, extract, and convert data from Clickteam Fusion applications. These tools are discovered dynamically by the CLI and operate on the unified `PackageData` model populated by the file readers.

## Nebula.Tools Infrastructure

The tools are organized within the `Nebula.Tools` solution folder [Nebula.sln:10-11](). Each tool implements the `INebulaTool` interface, allowing the `Nebula.CLI` to scan the `Tools/` directory and present available options to the user.

### Tool Execution Flow

The following diagram illustrates how tools interact with the core library and the user interface.

**Tool Discovery and Execution Logic**
```mermaid
graph TD
    subgraph "CLI Space"
        CLI["Nebula.CLI"]
        Discovery["Assembly Scanning"]
    end

    subgraph "Code Entity Space (Nebula.Tools)"
        ITool["INebulaTool Interface"]
        AD["AssetDump"]
        MP["MFAParser"]
    end

    subgraph "Data Space"
        NC["NebulaCore.PackageData"]
    end

    CLI --> Discovery
    Discovery -- "Loads" --> ITool
    ITool <|-- AD
    ITool <|-- MP
    AD -- "Reads" --> NC
    MP -- "Reads/Writes" --> NC
```
Sources: [Nebula.sln:10-13](), [Nebula.Tools/GameDumper/AssetDump.cs:8-10]()

---

## Asset Dumper

The **Asset Dumper** is a multi-purpose extraction utility designed to export raw assets from a loaded package into organized directories. It utilizes the `Spectre.Console` library to provide an interactive `MultiSelectionPrompt` for users to choose specific asset types for extraction [Nebula.Tools/GameDumper/AssetDump.cs:41-48]().

### Key Features
*   **Parallel Execution**: Selected tasks (e.g., dumping images and sounds simultaneously) are wrapped in `Task` objects and executed in parallel using `Task.WaitAll` [Nebula.Tools/GameDumper/AssetDump.cs:91-94]().
*   **Asset Categorization**: Individual dumpers handle specific data types, such as `ImageDumper`, `SoundDumper`, and `BinaryFileDumper` [Nebula.Tools/GameDumper/AssetDump.cs:56-79]().
*   **Binary Extraction**: The `BinaryFileDumper` specifically extracts embedded files while maintaining relative path structures and resolving naming conflicts [Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs:26-39]().

For details, see [Asset Dumper](#10.1).

Sources: [Nebula.Tools/GameDumper/AssetDump.cs:19-40](), [Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs:9-24]()

---

## MFA Parser

The **MFA Parser** is the primary conversion tool in NebulaFD. It transforms the chunk-based CCN runtime format back into the bank-based MFA (Multimedia Fusion Application) format used by the Clickteam Fusion editor.

### Key Features
*   **Bank Serialization**: Sequential writing of Font, Sound, Music, and Image banks.
*   **Icon Generation**: Creation of application icons, object icons, and frame thumbnails required for the editor's workspace.
*   **Image Normalization**: Uses `PrepareForMfa()` to ensure image data is compatible with editor expectations.

For details, see [MFA Parser](#10.2).

---

## Diagnostic Utilities

Nebula provides internal utilities for debugging the parsing process, primarily located within the `Nebula.Core` project but utilized by the tools.

### Debug Dumper
The `DebugDumper` is used to export raw binary chunks during the parsing process if the `Parameters.DumpAllChunks` flag is enabled [Nebula.Core/Utilities/DebugDumper.cs:11-12](). This is essential for reverse-engineering unknown chunk types or verifying decryption accuracy.

| Method | Purpose |
| :--- | :--- |
| `Clean()` | Deletes the `DebugDumps` directory to start a fresh session [Nebula.Core/Utilities/DebugDumper.cs:9-17](). |
| `Dump(...)` | Writes a specific byte range from a `ByteReader` to a `.bin` file in a categorized folder [Nebula.Core/Utilities/DebugDumper.cs:19-39](). |

**Diagnostic Data Flow**
```mermaid
graph LR
    subgraph "Core Utilities"
        DD["DebugDumper"]
    end

    subgraph "Input Stream"
        BR["ByteReader"]
    end

    subgraph "File System"
        BIN[".bin files"]
        DIR["/DebugDumps/"]
    end

    BR -- "ReadBytes()" --> DD
    DD -- "Write" --> BIN
    BIN -- "Stored in" --> DIR
```
Sources: [Nebula.Core/Utilities/DebugDumper.cs:7-40]()

---

