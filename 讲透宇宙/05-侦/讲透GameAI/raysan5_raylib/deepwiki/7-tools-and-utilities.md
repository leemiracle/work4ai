<!-- source: DeepWiki mcp.deepwiki.com · repo raysan5/raylib · page 7 Tools and Utilities · fetched 2026-11-12 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BINDINGS.md
- tools/rexm/LICENSE
- tools/rexm/Makefile
- tools/rexm/README.md
- tools/rexm/rexm.c
- tools/rexm/rexm.ico
- tools/rexm/rexm.rc
- tools/rlparser/LICENSE
- tools/rlparser/Makefile
- tools/rlparser/README.md
- tools/rlparser/output/raylib_api.json
- tools/rlparser/output/raylib_api.lua
- tools/rlparser/output/raylib_api.sexpr
- tools/rlparser/output/raylib_api.txt
- tools/rlparser/output/raylib_api.xml
- tools/rlparser/rlparser.c
- tools/rlparser/rlparser.ico
- tools/rlparser/rlparser.rc

</details>



This page provides a high-level overview of the developer tools and utilities shipped with the raylib repository. These tools support the ecosystem by automating API parsing for bindings, providing pre-configured IDE environments, and managing the extensive library of examples.

For details, see the child pages:
- [API Parser](#7.1)
- [IDE Integration](#7.2)
- [Example Manager (rexm)](#7.3)

---

## API Parser

The raylib API parser, implemented in `tools/rlparser/rlparser.c`, is a specialized tool designed to scan `raylib.h` and other header files (`rlgl.h`, `raymath.h`, `raygui.h`) to extract structured information about the API [tools/rlparser/rlparser.c:3-15](). It forms the foundation for generating language bindings across the ecosystem.

The parser extracts several token categories into internal data structures:
- **Defines**: Constants, macros, and guards (`DefineInfo`) [tools/rlparser/rlparser.c:102-108]().
- **Structs**: Field types, names, and descriptions (`StructInfo`) [tools/rlparser/rlparser.c:111-118]().
- **Aliases**: Type aliases (`AliasInfo`) [tools/rlparser/rlparser.c:120-125]().
- **Enums**: Enumerated values and associated integers (`EnumInfo`) [tools/rlparser/rlparser.c:127-135]().
- **Callbacks and Functions**: Signatures, return types, and parameter lists (`FunctionInfo`) [tools/rlparser/rlparser.c:137-146]().

The tool supports exporting parsed data into multiple formats via the `OutputFormat` enum: `DEFAULT` (text), `JSON`, `XML`, `LUA`, and `SEXPR` (S-expression) [tools/rlparser/rlparser.c:149-149]().

Natural Language Space to Code Entity Space: API Parser
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Concepts"]
        A["Header API Scanning"]
        B["Structured Token Extraction"]
        C["Multi-Format Export"]
    end

    subgraph CodeSpace["Code Entities (tools/rlparser/rlparser.c)"]
        D["rlparser.c main()"]
        E["DefineInfo struct"]
        F["StructInfo struct"]
        G["FunctionInfo struct"]
        H["OutputFormat enum"]
    end

    A --> D
    B --> E
    B --> F
    B --> G
    C --> H
```
Sources: [tools/rlparser/rlparser.c:3-15](), [tools/rlparser/rlparser.c:102-146](), [tools/rlparser/rlparser.c:149-149]()

For details on parsing constraints, output schemas, and CI workflows, see [API Parser](#7.1).

---

## IDE Integration

Raylib includes pre-configured setup files and templates for various Integrated Development Environments (IDEs) and text editors to streamline project setup and debugging.

Supported environments include:
- **VS Code**: Configurations for tasks, debugging (`launch.json`), and IntelliSense (`c_cpp_properties.json`).
- **Notepad++**: Integration scripts using `NppExec` for toolchains like MinGW and TCC, supported by utility parsers.
- **Other IDEs**: Geany batch scripts, Code::Blocks project templates, Sublime Text setups, Builder IDE configurations, and Visual Studio `raylib.sln` solution files [projects/VS2022/raylib.sln]().

For detailed configuration instructions per editor, see [IDE Integration](#7.2).

Sources: [BINDINGS.md:1-49](), [tools/rlparser/Makefile:1-38]()

---

## Example Manager (rexm)

`rexm` is a dedicated tool located in `tools/rexm/rexm.c` designed to manage raylib's collection of over 160 examples [tools/rexm/rexm.c:3-10](), [tools/rexm/README.md:4-8](). As the example suite expanded, manual tracking of Makefiles, Visual Studio `.vcxproj` files [projects/VS2022/raylib.sln](), and web deployments became complex, requiring automation.

The tool uses `rlExampleInfo` and `rlExampleTesting` structures to catalog examples and track validation states [tools/rexm/rexm.c:86-107]().

System Architecture Space: Example Manager (rexm)
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Operations"]
        OP1["Create Example"]
        OP2["Validate Collection"]
        OP3["Build and Test"]
    end

    subgraph CodeSpace["Code Entities (tools/rexm/rexm.c)"]
        TC1["rlExampleInfo struct"]
        TC2["rlExampleTesting struct"]
        TC3["rlExampleValidationStatus enum"]
        TC4["rlExampleTestingStatus enum"]
    end

    OP1 --> TC1
    OP2 --> TC3
    OP3 --> TC2
    OP3 --> TC4
```
Sources: [tools/rexm/rexm.c:86-107](), [tools/rexm/rexm.c:109-137](), [tools/rexm/README.md:47-64]()

For details on supported commands (`create`, `add`, `rename`, `remove`, `build`, `test`, `validate`, `update`), catalog files, and web CI pipelines, see [Example Manager (rexm)](#7.3).

---

