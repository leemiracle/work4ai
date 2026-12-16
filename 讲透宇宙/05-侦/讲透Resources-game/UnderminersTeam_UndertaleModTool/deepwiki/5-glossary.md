<!-- source: DeepWiki mcp.deepwiki.com · repo UnderminersTeam/UndertaleModTool · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SCRIPTS.md](SCRIPTS.md)
- [UndertaleModCli/Program.UMTLibInherited.cs](UndertaleModCli/Program.UMTLibInherited.cs)
- [UndertaleModCli/Program.cs](UndertaleModCli/Program.cs)
- [UndertaleModCli/UndertaleModCli.csproj](UndertaleModCli/UndertaleModCli.csproj)
- [UndertaleModLib/Compiler/CodeBuilder.cs](UndertaleModLib/Compiler/CodeBuilder.cs)
- [UndertaleModLib/Compiler/CompileGroup.cs](UndertaleModLib/Compiler/CompileGroup.cs)
- [UndertaleModLib/Decompiler/Assembler.cs](UndertaleModLib/Decompiler/Assembler.cs)
- [UndertaleModLib/Decompiler/GlobalDecompileContext.cs](UndertaleModLib/Decompiler/GlobalDecompileContext.cs)
- [UndertaleModLib/Models/UndertaleCode.cs](UndertaleModLib/Models/UndertaleCode.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs](UndertaleModLib/Models/UndertaleEmbeddedTexture.cs)
- [UndertaleModLib/Models/UndertaleFunction.cs](UndertaleModLib/Models/UndertaleFunction.cs)
- [UndertaleModLib/Models/UndertaleGameObject.cs](UndertaleModLib/Models/UndertaleGameObject.cs)
- [UndertaleModLib/Models/UndertaleGeneralInfo.cs](UndertaleModLib/Models/UndertaleGeneralInfo.cs)
- [UndertaleModLib/Models/UndertaleRoom.cs](UndertaleModLib/Models/UndertaleRoom.cs)
- [UndertaleModLib/Models/UndertaleSequence.cs](UndertaleModLib/Models/UndertaleSequence.cs)
- [UndertaleModLib/Models/UndertaleSprite.cs](UndertaleModLib/Models/UndertaleSprite.cs)
- [UndertaleModLib/Models/UndertaleString.cs](UndertaleModLib/Models/UndertaleString.cs)
- [UndertaleModLib/Models/UndertaleTags.cs](UndertaleModLib/Models/UndertaleTags.cs)
- [UndertaleModLib/Models/UndertaleTexturePageItem.cs](UndertaleModLib/Models/UndertaleTexturePageItem.cs)
- [UndertaleModLib/Models/UndertaleVariable.cs](UndertaleModLib/Models/UndertaleVariable.cs)
- [UndertaleModLib/Scripting/IScriptInterface.cs](UndertaleModLib/Scripting/IScriptInterface.cs)
- [UndertaleModLib/UndertaleBaseTypes.cs](UndertaleModLib/UndertaleBaseTypes.cs)
- [UndertaleModLib/UndertaleChunkTypes.cs](UndertaleModLib/UndertaleChunkTypes.cs)
- [UndertaleModLib/UndertaleChunks.cs](UndertaleModLib/UndertaleChunks.cs)
- [UndertaleModLib/UndertaleData.cs](UndertaleModLib/UndertaleData.cs)
- [UndertaleModLib/UndertaleDataExtensionMethods.cs](UndertaleModLib/UndertaleDataExtensionMethods.cs)
- [UndertaleModLib/UndertaleIO.cs](UndertaleModLib/UndertaleIO.cs)
- [UndertaleModLib/UndertaleLists.cs](UndertaleModLib/UndertaleLists.cs)
- [UndertaleModLib/UndertaleModLib.csproj](UndertaleModLib/UndertaleModLib.csproj)
- [UndertaleModLib/Util/GMImage.cs](UndertaleModLib/Util/GMImage.cs)
- [UndertaleModLib/Util/QoiConverter.cs](UndertaleModLib/Util/QoiConverter.cs)
- [UndertaleModLib/Util/TextureWorker.cs](UndertaleModLib/Util/TextureWorker.cs)
- [UndertaleModLibTests/UndertaleModLibTests.csproj](UndertaleModLibTests/UndertaleModLibTests.csproj)
- [UndertaleModTests/GameLoadingTests.cs](UndertaleModTests/GameLoadingTests.cs)
- [UndertaleModTests/GameScriptTests.cs](UndertaleModTests/GameScriptTests.cs)
- [UndertaleModTests/UndertaleModTests.csproj](UndertaleModTests/UndertaleModTests.csproj)
- [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs](UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs)
- [UndertaleModTool/Properties/AssemblyInfo.cs](UndertaleModTool/Properties/AssemblyInfo.cs)
- [UndertaleModTool/ScriptingFunctions.cs](UndertaleModTool/ScriptingFunctions.cs)
- [UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx](UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx)
- [UndertaleModTool/UndertaleModTool.csproj](UndertaleModTool/UndertaleModTool.csproj)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the UndertaleModTool repository. It serves as a reference for onboarding engineers to understand the relationship between GameMaker's file format and the library's internal abstractions.

## Core Data Structures

### UndertaleData
The root object model representing a complete GameMaker Studio data file (e.g., `data.win`, `game.unx`). It acts as a central hub providing access to all game assets through properties that map to specific chunks in the file.
*   **Implementation:** [UndertaleModLib/UndertaleData.cs:22-23]()
*   **Key Properties:** Provides lists for `Sprites`, `GameObjects`, `Rooms`, `Code`, and more [UndertaleModLib/UndertaleData.cs:118-178]().

### FORM (Chunk)
The top-level container in GameMaker's IFF-like file format. In the codebase, `UndertaleChunkFORM` manages a collection of sub-chunks.
*   **Implementation:** [UndertaleModLib/UndertaleChunks.cs:10-17]()
*   **Mechanism:** Uses a `ChunkConstructors` dictionary to map 4-character chunk names (like `SPRT`, `OBJT`) to their respective class implementations [UndertaleModLib/UndertaleChunks.cs:27-64]().

### UndertaleObject
The base interface/class for any data structure that can be serialized to or unserialized from a GameMaker data file.
*   **Implementation:** [UndertaleModLib/UndertaleBaseTypes.cs]() (Referenced in [UndertaleModLib/Models/UndertaleCode.cs:19]())
*   **Lifecycle:** Involves `Serialize` and `Unserialize` methods using `UndertaleWriter` and `UndertaleReader`.

---

## Asset & Model Terminology

### UndertaleResource
A specialized `UndertaleObject` that represents a named game asset.
*   **Subtypes:** 
    *   `UndertaleNamedResource`: Includes a `Name` property of type `UndertaleString` [UndertaleModLib/Models/UndertaleRoom.cs:19]().
    *   `IProjectAsset`: Interface for assets that can be tracked within a mod project context [UndertaleModLib/Models/UndertaleRoom.cs:19]().

### Chunks
Specific 4-letter identifiers for data sections in the GameMaker format:
| Chunk Name | Description | Model Class |
| :--- | :--- | :--- |
| `GEN8` | General Information | `UndertaleGeneralInfo` [UndertaleModLib/UndertaleChunks.cs:29]() |
| `SPRT` | Sprites | `UndertaleSprite` [UndertaleModLib/UndertaleChunks.cs:35]() |
| `CODE` | Bytecode entries | `UndertaleCode` [UndertaleModLib/UndertaleChunks.cs:51]() |
| `OBJT` | Game Objects | `UndertaleGameObject` [UndertaleModLib/UndertaleChunks.cs:44]() |
| `TXTR` | Texture Pages | `UndertaleEmbeddedTexture` [UndertaleModLib/UndertaleChunks.cs:55]() |

### Texture Blob
The raw binary data of an image (PNG, QOI, or BZ2 compressed) stored within the `TXTR` chunk.
*   **Handling:** Managed via `SerializeBlob` and `UnserializeBlob` to handle specific padding requirements (0x80 alignment) [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:144-191]().

---

## GML & Scripting Concepts

### Bytecode / Instructions
The Virtual Machine (VM) instructions used by GameMaker.
*   **UndertaleInstruction:** Represents a single opcode and its operands [UndertaleModLib/Models/UndertaleCode.cs:19]().
*   **Opcode:** Enumeration of operations like `Add`, `Call`, `Push`, `Pop`, and `Cmp` [UndertaleModLib/Models/UndertaleCode.cs:24-59]().

### IScriptInterface
A contract that allows C# scripts (.csx files) to interact with the tool's internal state. It is implemented by both the GUI host and the CLI.
*   **Implementation:** [UndertaleModLib/Scripting/IScriptInterface.cs]()
*   **Usage in CLI:** [UndertaleModCli/Program.cs:30]()

### Underanalyzer
An external submodule integrated into the tool to provide advanced decompilation logic and game-specific heuristics.
*   **Reference:** [UndertaleModLib/UndertaleModLib.csproj:85]()

---

## Code Entity Mapping

### Diagram: Data Serialization Flow
This diagram shows how raw file data is transformed into high-level C# objects.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Data File (.win)"]
        B["Game Assets"]
        C["Bytecode"]
    end

    subgraph "Code Entity Space"
        A --> D["UndertaleReader"]
        D --> E["UndertaleChunkFORM"]
        E --> F["UndertaleData"]
        F --> G["UndertaleResource (e.g., UndertaleSprite)"]
        F --> H["UndertaleCode"]
        H --> I["UndertaleInstruction"]
    end

    D -- "Reads Chunks" --> E
    E -- "Populates" --> F
    F -- "Exposes" --> G
```
**Sources:** [UndertaleModLib/UndertaleChunks.cs:113-130](), [UndertaleModLib/UndertaleData.cs:98-178](), [UndertaleModLib/Models/UndertaleCode.cs:16-19]()

### Diagram: UI to Library Integration
This diagram bridges the GUI components to the underlying library models.

```mermaid
graph LR
    subgraph "User Interface (UndertaleModTool)"
        UI["MainWindow"]
        ED["UndertaleCodeEditor"]
        SV["SearchPanel"]
    end

    subgraph "Core Library (UndertaleModLib)"
        LIB["UndertaleData"]
        MOD["UndertaleCode"]
        DEC["GlobalDecompileContext"]
    end

    ED -- "Edits" --> MOD
    ED -- "Uses" --> DEC
    UI -- "Holds" --> LIB
    LIB -- "Contains" --> MOD
```
**Sources:** [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:48-53](), [UndertaleModLib/UndertaleData.cs:178]()

---

## UI Specifics

### DataUserControl
The base class for editor tabs in the WPF GUI.
*   **Example:** `UndertaleCodeEditor` inherits from `DataUserControl` [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:48]().

### AvalonEdit Integration
The third-party text editor component used for GML and Assembly editing.
*   **Syntax Highlighting:** Configured via `.xshd` files (e.g., `GML.xshd`) [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:100-104]().

---

## Miscellaneous Terms

*   **YYC (YoYo Compiler):** A GameMaker export mode that compiles GML to C++ instead of VM bytecode. UndertaleModTool primarily supports **VM** games [README.md:51]().
*   **Single File Build:** A distribution format where all dependencies are bundled into one executable [README.md:42]().
*   **Padding:** GameMaker files require specific byte alignments (e.g., 4-byte for strings, 0x80-byte for textures). The library handles this automatically during serialization [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:156-157]().

**Sources:**
*   [UndertaleModLib/UndertaleData.cs:22-178]()
*   [UndertaleModLib/UndertaleChunks.cs:10-64]()
*   [UndertaleModLib/Models/UndertaleCode.cs:19-114]()
*   [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:144-191]()
*   [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:48-104]()
*   [README.md:42-51]()