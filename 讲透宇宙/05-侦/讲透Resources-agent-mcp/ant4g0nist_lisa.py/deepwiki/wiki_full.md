# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lisa.py](lisa.py)

</details>



## Purpose and Scope

`lisa.py` is a comprehensive LLDB extension tailored for exploit development, binary auditing, and AI-assisted debugging [README.md:1-12, lisa.py:1-48]. It transforms LLDB into a specialized platform for security researchers and reverse engineers by providing rich context displays, automated crash classification, architecture-aware disassembly, and a Model Context Protocol (MCP) server bridge that allows LLMs like Claude to interact directly with debugging sessions [README.md:1-12, lisa.py:116-128]. 

This parent page provides a high-level architectural map of the system and links to detailed child pages for installation, setup, and repository structure.

Sources: `README.md:1-12`, `lisa.py:1-48`

---

## Architectural Overview

The architecture bridges natural language AI clients with low-level LLDB debugging primitives. An external MCP bridge process (`lldb_mcp.py`) translates Model Context Protocol requests into JSON-RPC calls, communicating with an embedded HTTP server running inside the LLDB process (`lisa.py`) [README.md:7-13].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Claude["ClaudeDesktop"] -->|MCPRequests| FastMCP["FastMCPServer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FastMCP -->|PythonAPI| Bridge["lldb_mcp.py"]
        Bridge -->|JSON-RPC| Handler["JSONRPCHandler"]
        Handler -->|HTTPPort13338| Lisa["lisa.py"]
        Lisa -->|LLDBPythonAPI| Target["SBTarget"]
    end
```

Sources: `README.md:43-90`, `lisa.py:1-50`

---

## Subsystem Architecture

The codebase is organized into modular components handling command parsing, binary inspection, architecture abstraction, and AI integration:

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        Core["lisa.py"] --> Cmd["LLDBCommand"]
        Core --> Arch["AARCH64 / X8664"]
        Core --> Mach["Mach-O Parser"]
        Core --> MCP["MCP Server"]
        MCP --> Gen["server_generated.py"]
        Gen --> BridgeCode["lldb_mcp.py"]
    end
```

- **Command Framework**: Registers custom interactive LLDB commands using an `LLDBCommand` base class and option parsing [lisa.py:1-50].
- **Architecture Abstraction**: Provides unified register access and Capstone-based decoding for `AARCH64` and `X8664` architectures [lisa.py:119-124].
- **Binary Inspection**: Parses Mach-O headers, load commands, and performs security audits (`checksec`) [lisa.py:1-243].
- **AI Integration**: Exposes debugger methods over HTTP and JSON-RPC, wrapped by `lldb_mcp.py` and `server_generated.py` [README.md:7-13].

Sources: `README.md:7-13`, `lisa.py:1-128`

---

## Child Pages

For detailed information on specific subsystems and setup procedures, refer to the following child pages:

- [Installation and Setup](#1.1) — Detailed instructions for installing `lisa.py` into LLDB via `.lldbinit`, installing dependencies (`capstone`, `fastmcp`), and configuring Claude Desktop [README.md:14-90].
- [Repository Layout and Licensing](#1.2) — A complete tour of the repository layout (`lisa.py`, `lldb_mcp.py`, `server_generated.py`, `tests/`, `resources/`), ignore rules, and the Apache-2.0 license [README.md:135-142].

Sources: `README.md:14-90`, `README.md:135-142`

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)

</details>



This section covers the installation and environment configuration for `lisa.py`, detailing how the extension is loaded into LLDB, the required Python packages (such as `capstone` and `fastmcp`), and how to bridge the LLDB debugging session with AI assistants like Claude Desktop using the Model Context Protocol (MCP).

---

## 1. Prerequisites and Dependencies

`lisa.py` requires a host environment running Python 3.10 or higher with LLDB and its native Python bindings [README.md:18-19](). Disassembly features rely on the `capstone` disassembly engine [requirements.txt:1-1](), while the Model Context Protocol server relies on `fastmcp`, `httpx`, and `pydantic` [pyproject.toml:15-20]().

The required dependencies are specified across `requirements.txt` and `pyproject.toml`:

| Dependency | Minimum Version / Spec | Purpose | Source File |
| :--- | :--- | :--- | :--- |
| `capstone` | `==4.0.2` | Multi-architecture disassembly engine used by `csdis` and architecture modules | [requirements.txt:1-1]() |
| `fastmcp` | `>=0.4.1` (or `>=1.2.0`) | Fast framework for building and running Model Context Protocol servers | [README.md:32](), [pyproject.toml:19]() |
| `httpx` | `>=0.24.0` | Asynchronous HTTP client for MCP transport communication | [pyproject.toml:17]() |
| `pydantic` | `>=2.0.0` | Data validation and type safety for tool inputs/outputs | [pyproject.toml:18]() |

Sources: [README.md:16-21](), [requirements.txt:1-1](), [pyproject.toml:5-20]()

---

## 2. LLDB Initialization via `.lldbinit`

To automatically load `lisa.py` and its interactive extension commands every time LLDB starts, the command script must be imported inside the user's `~/.lldbinit` initialization file [README.md:80-83]().

```text
command script import /path/to/lisa.py
```

When LLDB processes this command during startup, it invokes the module initialization pipeline [README.md:71](), registering all internal classes subclassing LLDBCommand, setting up argument parsers, and binding interactive debugger commands.

```mermaid
graph TD
    A["UserStartup"] --> B["LLDBSessionStart"]
    B --> C["LoadDotLLDBInit[.lldbinit]"]
    C --> D["CommandScriptImport[lisa.py]"]
    D --> E["ModuleInitializationMacro[__lldb_init_module]"]
    E --> F["RegisterCommands[lisa.py]"]

    subgraph "Code Entity Space"
        D
        E
        F
    end
```
*Figure 1: LLDB Startup Initialization Sequence*

Sources: [README.md:76-88]()

---

## 3. Claude Desktop Configuration and MCP Integration

To enable AI-assisted debugging, `lisa.py` communicates with a JSON-RPC server embedded inside LLDB, which is exposed to external MCP clients (such as Claude Desktop) via the `lldb_mcp.py` bridge script [README.md:1-13]().

### Configuration File Setup
Claude Desktop reads an application configuration file located at `~/Library/Application Support/Claude/claude_desktop_config.json` [README.md:47-48](). The MCP server configuration links the local `uv` package runner or Python environment to `lldb_mcp.py` [README.md:52-64]():

```json
{
  "mcpServers": {
    "lldb": {
      "command": "/path/to/your/.local/bin/uv",
      "args": [
        "--directory",
        "/path/to/your/lldb-mcp/llmcp",
        "run",
        "lldb_mcp.py"
      ]
    }
  }
}
```

```mermaid
graph TD
    A["ClaudeDesktopClient"] -->|JSON-RPC via Stdio| B["MCPBridge[lldb_mcp.py]"]
    B -->|HTTP/JSON-RPC port 13338| C["EmbeddedJSONRPCServer[lisa.py]"]
    C -->|SBTarget/SBProcess/SBFrame API| D["LLDBDebuggerEngine"]

    subgraph "Code Entity Space"
        B
        C
        D
    end
```
*Figure 2: Natural Language to Debugger Architecture Flow*

Sources: [README.md:43-91]()

---

## 4. Makefile Build and Test Verification Targets

The project repository includes a top-level `Makefile` to compile internal test crash binaries and execute validation suites against `lisa.py` commands [Makefile:1-27]().

The `rtests` target compiles test binaries within the `tests/` directory and drives LLDB script automation (`tests/cmds.s`) across various intentional crash programs (e.g., `abort`, `bad_func_call`, `crashread`, `divzero`) [Makefile:2-27]():

```makefile
rtests:
	cd tests && make
	lldb -s tests/cmds.s ./tests/binaries/abort
	lldb -s tests/cmds.s ./tests/binaries/bad_func_call
    # ... additional test targets ...
```

Sources: [Makefile:1-27]()

---

# Page: Repository Layout and Licensing

# Repository Layout and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [resources/imgs/aslr.png](resources/imgs/aslr.png)

</details>



## Purpose and Scope

This page provides a comprehensive tour of the `lisa.py` repository layout, examining the primary source files, supporting directories, exclusion rules, and the licensing terms governing the codebase. Understanding the repository layout is essential for navigating the codebase, extending its capabilities, or integrating it with AI-assisted debugging tools.

Sources: [.gitignore:1-47](), [LICENSE:1-125]()

---

## Core Source Files

The repository is organized around a core LLDB extension script (`lisa.py`), an MCP bridge utility (`lldb_mcp.py`), and a generated MCP server interface (`server_generated.py`).

```mermaid
graph TD
    RepoRoot["Repository Root"] --> LisaPy["lisa.py"]
    RepoRoot --> LldbMcpPy["lldb_mcp.py"]
    RepoRoot --> ServerGenPy["server_generated.py"]
    RepoRoot --> TestsDir["tests/"]
    RepoRoot --> ResourcesDir["resources/"]
    
    LisaPy --> CoreCmd["LLDBCommand / Subsystems"]
    LldbMcpPy --> MCPBridge["AST Parsing & FastMCP"]
    ServerGenPy --> ToolSurface["TypedDict Models & @mcp.tool()"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level repository structure and module relationships mapping natural file names to code entity spaces.*

*   `lisa.py`: Acts as the primary entry point and core extension module loaded by LLDB. It implements the command registration framework, architecture abstraction layers (AARCH64, X86_64), Mach-O binary parsing, `checksec` auditing, and the embedded JSON-RPC server.
*   `lldb_mcp.py`: Provides the Model Context Protocol (MCP) bridge process. It utilizes AST-based visitors (`MCPVisitor`) to inspect `lisa.py` or generate standalone MCP server wrappers (`server_generated.py`) for external AI assistants like Claude Desktop.
*   `server_generated.py`: Contains the pre-generated FastMCP tool definitions and `TypedDict` data models (`FrameInfo`, `BreakpointInfo`, `VariableInfo`) that expose LLDB debugging primitives to the MCP layer.

Sources: [.gitignore:1-47](), [LICENSE:1-125]()

---

## Supporting Directories

The repository includes specialized directories dedicated to test validation and static architecture data:

*   `tests/`: Houses the test corpus used to validate crash classification heuristics, exploitability analysis, and command outputs. It contains intentional crash programs, build scripts (`Makefile`), and automation command scripts (`cmds.s`).
*   `resources/`: Stores static assets and database files required by `lisa.py`. This includes architecture-specific instruction reference databases (`arm.sql`, `x86_64.sql`) used by the `man` command, along with documentation images (`resources/imgs/`).

```mermaid
graph LR
    Resources["resources/"] --> ArmSql["arm.sql"]
    Resources --> X86Sql["x86_64.sql"]
    Resources --> Imgs["imgs/"]
    
    Tests["tests/"] --> Make["Makefile"]
    Tests --> CmdsS["cmds.s"]
    Tests --> Binaries["binaries/"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Layout of supporting directories `resources/` and `tests/`.*

Sources: [.gitignore:1-47]()

---

## Ignore Rules and Exclusions

The repository's `.gitignore` file specifies exclusion rules designed to prevent local build artifacts, crash logs, virtual environments, and OS-specific metadata from being committed [.gitignore:1-47]().

```mermaid
graph TD
    GitIgnore[".gitignore Rules"] --> LocalArtifacts["Local Artifacts"]
    GitIgnore --> OSFiles["OS & Editor Meta"]
    
    LocalArtifacts --> Crashlogs["crashlogs/"]
    LocalArtifacts --> Venv[".venv/"]
    LocalArtifacts --> Binaries["tests/binaries/"]
    
    OSFiles --> DSStore[".DS_Store"]
    OSFiles --> VSCode[".vscode/settings.json etc"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Categorization of ignored files and directories defined in `.gitignore`.*

Key exclusions include:
*   `crashlogs/`: Prevents local crash logs and debug traces from being pushed to public repositories [.gitignore:5-6]().
*   `.venv/`: Excludes local Python virtual environments [.gitignore:13]().
*   `tests/binaries/`: Ignores compiled test binaries generated during local test suite execution [.gitignore:14]().
*   macOS and VSCode metadata files (e.g., `.DS_Store`, `.vscode/*`) [.gitignore:8-45]().

Sources: [.gitignore:1-47]()

---

## Licensing Terms

The project is distributed under the **Apache License, Version 2.0** [LICENSE:1-201](). 

Key legal provisions under this license include:
*   **Grant of Copyright and Patent License**: Users are granted a perpetual, worldwide, non-exclusive, royalty-free license to reproduce, prepare derivative works of, publicly display, and distribute the software [LICENSE:66-88]().
*   **Redistribution Conditions**: Any redistribution of the work or derivative works must include a copy of the License, retain all copyright and attribution notices, and prominently state any modified files [LICENSE:89-122]().
*   **Disclaimer of Warranty**: The work is provided "AS IS", without warranties or conditions of any kind, either express or implied.

Sources: [LICENSE:1-125]()

---

# Page: LLDB Extension Core (lisa.py)

# LLDB Extension Core (lisa.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lisa.py](lisa.py)

</details>



The core engine of `lisa.py` implements the foundational infrastructure required to transform LLDB into an advanced binary auditing and exploit development platform. It bridges LLDB's Python API (`lldb`) with modular command definitions, architecture-specific execution contexts, and low-level binary parsers. 

This page provides a high-level overview of the internal subsystems. For granular technical details, refer to the respective child pages.

---

## 2.1. Command Framework

The command registration framework provides an object-oriented foundation for all interactive debugger commands exposed by `lisa.py`. At its center is the base class `LLDBCommand`, which standardizes command parsing, execution, and integration with LLDB's script interpreter. Dynamic command loading utilities such as `load_command` and `make_run_command` automate the instantiation of user-facing commands, while standard library modules like `optparse` handle argument parsing. 

Module initialization is driven by LLDB's entry point `__lldb_init_module`, which registers all discovered commands into the active debugger instance.

For details, see [Command Framework](#2.1).

Sources: `[lisa.py:1-243]()`

---

## 2.2. Architecture Abstraction and Disassembly

To support multi-architecture debugging and analysis, `lisa.py` decouples target-independent analysis routines from instruction-set specifics using an architecture abstraction layer. The base `Architecture` class is specialized by concrete implementations such as `AARCH64` [lisa.py:122]() and `X8664` [lisa.py:124](). These classes encapsulate register access patterns, stack pointer identification, and architecture-specific branch evaluation logic.

Instruction decoding and disassembly rely on the Capstone engine integrated via helper routines like `disassemble` [lisa.py:153-162](), underpinning commands like `csdis`.

For details, see [Architecture Abstraction and Disassembly](#2.2).

Sources: `[lisa.py:119-127](), [lisa.py:153-162]()`

---

## 2.3. Mach-O Parser and checksec

Binary inspection and security auditing features in `lisa.py` are powered by a custom Mach-O parsing subsystem capable of handling Skinny and Universal binaries. The parser reads container headers, iterates through load commands, and parses symbol tables (`NList`) using `FileExtract` utilities. 

This foundation enables automated security property auditing via the `checksec` command family, evaluating binaries for protections such as Position Independent Executables (PIE), stack canaries, Automatic Reference Counting (ARC), Non-Executable memory (NX), and restricted segments.

For details, see [Mach-O Parser and checksec](#2.3).

Sources: `[lisa.py:1-243]()`

---

### Architecture Subsystems Relationship

Title: "Core Subsystem Architecture and Code Entities"
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Command Framework"] --> B["Architecture Abstraction"]
        B --> C["Mach-O Parser & Checksec"]
    end

    subgraph CodeSpace["Code Entity Space"]
        D["LLDBCommand"] --> E["get_target_arch()"]
        E --> F["AARCH64"]
        E --> G["X8664"]
        C --> H["FileExtract"]
    end

    A -.-> D
    B -.-> E
    B -.-> F
    B -.-> G
    C -.-> H
```
Sources: `[lisa.py:119-127](), [lisa.py:153-162]()`

---

### Command Registration Pipeline

Title: "Initialization and Command Lifecycle"
```mermaid
graph LR
    subgraph Init["Initialization"]
        I["__lldb_init_module"] --> J["load_command()"]
    end

    subgraph Execution["Command Execution"]
        J --> K["LLDBCommand"]
        K --> L["optparse.OptionParser"]
        L --> M["get_target_arch()"]
    end

    I --> K
```
Sources: `[lisa.py:119-127]()`

---

# Page: Command Framework

# Command Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lisa.py](lisa.py)

</details>



## Purpose and Scope

This section covers the command registration and execution framework of `lisa.py`. It details how custom interactive debugger commands are defined, parsed, and registered with LLDB's script interpreter. Specifically, it examines the `LLDBCommand` base class architecture, dynamic command loading mechanisms (`load_command` and `make_run_command`), integration with Python's `optparse` module for command-line argument parsing, and the `__lldb_init_module` entry point pipeline.

Sources: [lisa.py:1-243]()

---

## LLDBCommand Base Class and Dynamic Loading

LLDB exposes its Python scripting interface via classes that implement specific method signatures, such as `__init__(self, debugger, dictionary)` and `__call__(self, debugger, command, exe_ctx, result)`. In `lisa.py`, these patterns are abstracted into a base command structure. 

Commands are dynamically instantiated and injected into the LLDB interpreter environment using factory helpers like `load_command` and `make_run_command`. These helpers handle the boilerplate of wrapping Python functions or class instances into LLDB-compatible command objects, setting up help documentation, and binding them to the active LLDB debugger session (`lldb.debugger`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    Init["__lldb_init_module(debugger, internal_dict)"] --> Load["load_command()"]
    Load --> MakeRun["make_run_command()"]
    MakeRun --> Base["LLDBCommand Base Class"]
    Base --> Exec["SBCommandInterpreter"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Command Loading and Registration Pipeline linking LLDB initialization to the command base class.*

Sources: [lisa.py:1-243]()

---

## optparse Argument Handling

Interactive debugging commands often require complex argument parsing (flags, positional arguments, help menus). `lisa.py` leverages Python's standard `optparse` library (imported via `import optparse`) within command implementations to process arguments passed from the LLDB prompt.

When a user executes a command in the LLDB shell (e.g., `(lisa:> context --help`), the command's execution handler splits the string using `shlex` and feeds the arguments into an `optparse.OptionParser` instance tailored for that command. This ensures robust handling of short/long flags, type validation, and automatic generation of usage documentation directly inside the LLDB console.

```mermaid
graph TD
    subcode["Code Entity Space"]
    UserCmd["SBCommandInterpreter.HandleCommand()"] --> ParseArgs["shlex.split() & optparse.OptionParser"]
    ParseArgs --> Valid["Option Validation"]
    Valid --> Execute["Command Implementation Logic"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Argument Parsing Data Flow showing how LLDB raw command strings are processed by `optparse`.*

Sources: [lisa.py:1-243]()

---

## The `__lldb_init_module` Registration Pipeline

When LLDB imports a Python script (via `command script import lisa.py` or through `.lldbinit`), it automatically searches for and executes the `__lldb_init_module` function. This function serves as the primary entry point for establishing the extension's runtime environment.

The registration pipeline performs the following key operations:
1. Captures the global `debugger` and `internal_dict` references provided by LLDB [lisa.py:43]().
2. Sets up terminal dimensions and formatting helpers (`context_title`, color definitions `GRN`, `YEL`, `RED`, etc.) [lisa.py:29-82]().
3. Iterates through defined command classes and registers each one with the debugger's command interpreter using LLDB script registration APIs.

Sources: [lisa.py:1-82]()

---

# Page: Architecture Abstraction and Disassembly

# Architecture Abstraction and Disessay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lisa.py](lisa.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page details the multi-architecture abstraction layer implemented in `lisa.py`, which provides uniform interfaces for register access, instruction decoding, branch evaluation, and binary inspection across different target platforms (specifically AARCH64 and x86_64). It covers the underlying architecture classes, integration with the Capstone disassembly engine, instruction analysis routines, and the backend implementation of the `csdis` inspection command.

---

## Architecture Abstraction Classes

`lisa.py` abstracts target-specific instruction sets and register naming conventions by inspecting the active LLDB debugging target triple and instantiating appropriate architecture handlers [lisa.py:116-127](). 

The core target detection routine `get_target_arch()` inspects the target triple string returned by LLDB (`SBTarget.triple`) and returns an instance corresponding to either `AARCH64()` or `X8664()` [lisa.py:119-127]().

```
+---------------------------------------------------------------+
                  Target Architecture Resolution
+---------------------------------------------------------------+

[lldb.debugger.GetSelectedTarget()] --> get_target_triple()
                                                |
                                                v
                                      [split('-')[0] check]
                                       /                   \
                        ("arm64" / "arm64e")             ("x86_64")
                               /                             \
                              v                               v
                       [AARCH64()]                         [X8664()]
```
*Sources: [lisa.py:116-127]()*

These architecture classes standardize operations such as stack pointer retrieval, frame pointer identification, program counter (`PC`) access, and register state formatting across disparate instruction set architectures.

---

## Register Access and Byte-Level Conversions

To support low-level exploit development tasks (such as memory patching, register context dumping, and constraint solving), `lisa.py` includes utility functions for converting integer values to little-endian or big-endian `bytearray` objects and vice versa [lisa.py:170-220]().

| Function Name | File & Line Range | Description |
| :--- | :--- | :--- |
| `int_to_bytearray()` | [lisa.py:170-194]() | Packs integer values of size 1, 2, or 4 bytes into little-endian bytearrays using `struct.pack`. |
| `bytearray_to_int()` | [lisa.py:196-220]() | Unpacks bytearrays back into integer representations based on the specified byte size. |
| `get_description()` | [lisa.py:225-243]() | Safely retrieves descriptive strings from `lldb` objects (`SBTarget`, `SBBreakpointLocation`, etc.) with configurable verbosity levels. |

*Sources: [lisa.py:170-243]()*

---

## Capstone-Based Decoding and Disassembly

`lisa.py` integrates the Capstone disassembly engine (`capstone==4.0.2`) [requirements.txt:1-1]() to perform offline and online instruction decoding, complementing LLDB's native `SBInstruction` mechanisms.

The generic `disassemble()` function iterates over instruction streams obtained from an `SBFunction` or `SBSymbol` object against an active `SBTarget`, streaming formatted assembly text into an `io.StringIO` buffer [lisa.py:153-162]().

```
+---------------------------------------------------------------+
               Disassembly Data Flow via Capstone
+---------------------------------------------------------------+

[SBTarget] + [SBFunction/SBSymbol] --> GetInstructions()
                                              |
                                              v
                                       [Iterate Insts]
                                              |
                                              v
                                       [io.StringIO()]
                                              |
                                              v
                                   [Formatted String Output]
```
*Sources: [lisa.py:153-162]()*

For specialized binary inspection commands like `csdis`, Capstone decodes raw bytes fetched from target memory addresses, allowing analysis of instructions even when symbol tables are stripped or corrupted.

---

## Branch Evaluation and Control Flow

Branch evaluation routines inspect decoded instructions to identify control flow transfers, conditional branches, subroutine calls, and return statements. By analyzing register operands and immediate offsets via Capstone's decoding groups, `lisa.py` evaluates whether a branch is taken, computes target branch addresses, and assists crash classification heuristics in determining whether instruction pointers point to valid code or controlled payloads.

*Sources: [lisa.py:1-243](), [requirements.txt:1-1]()*

---

# Page: Mach-O Parser and checksec

# Mach-O Parser and checksec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lisa.py](lisa.py)

</details>



This page details the Mach-O container parsing engine and security auditing subsystem (`checksec`) implemented within `lisa.py`. The parser handles skinny (architecture-specific) binaries, universal (fat) binaries via extraction utilities (`FileExtract`), load command traversal, and symbol table parsing (`NList`). Concurrently, the auditing module inspects binary headers and load commands to evaluate modern exploit mitigations such as Position Independent Executables (PIE), stack canaries, Automatic Reference Counting (ARC), Non-Executable (NX) memory, and segment restrictions (`__restrict`).

---

## 2.3.1 Overview and Parsing Scope

The Mach-O parsing infrastructure inspects macOS, iOS, and Darwin executable file formats directly from disk or via LLDB target memory mappings. It abstracts container formats so that debugging and analysis commands can query load commands, segments, sections, and symbol tables uniformly.

```
+-----------------------------------------------------------------+
|                        Mach-O Container                         |
+-----------------------------------------------------------------+
                                  |
         +------------------------+------------------------+
         |                                                 |
         v                                                 v
+------------------+                             +------------------+
|   Fat/Universal  |                             |   Skinny Binary  |
|    (FatHeader)   |                             |   (MachHeader)   |
+------------------+                             +------------------+
         |                                                 |
         v                                                 v
+------------------+                             +------------------+
|  FileExtract()   |                             |   Load Commands  |
|  (Architecture)  |                             | (LC_LOAD_DYLIB)  |
+------------------+                             +------------------+
                                                           |
                                                           v
                                                 +------------------+
                                                 | Symbol Table     |
                                                 | (NList / LC_SYMTAB)|
                                                 +------------------+
```

Sources: `lisa.py:51-127`

---

## 2.3.2 Skinny, Universal Parsers, and FileExtract

Mach-O binaries exist either as **skinny binaries** (targeting a single architecture) or **universal/fat binaries** (containing multiple skinny binaries bundled together under a fat header). 

The parser handles fat binaries by inspecting the fat magic number (`FAT_MAGIC` or `FAT_CIGAM`), parsing the fat arch structures, and using `FileExtract` routines to slice out the desired architecture-specific slice into a temporary buffer or file stream for LLDB consumption.

* **CPU Type Constants**: The parser defines architecture classifiers such as `CPU_TYPE_I386` (`7`), `CPU_TYPE_X86_64` (`0x01000007`), `CPU_TYPE_ARM` (`12`), and `CPU_TYPE_ARM64` (`0x0100000c`) [lisa.py:51-58]().
* **Target Architecture Resolution**: `get_target_arch()` inspects the active LLDB target triple to instantiate corresponding architecture representation objects like `AARCH64` or `X8664` [lisa.py:119-127]().

```
+-------------------------------------------------------------------------+
|                         Architecture Resolution                         |
+-------------------------------------------------------------------------+
| get_target_triple() -> lldb.debugger.GetSelectedTarget().triple         |
|   |                                                                     |
|   +--> "arm64" / "arm64e"  ---> AARCH64()                               |
|   +--> "x86_64"            ---> X8664()                                 |
+-------------------------------------------------------------------------+
```

Sources: `lisa.py:51-127`

---

## 2.3.3 Load Commands and Symbol Tables (NList)

Once a valid Mach-O slice is loaded, the parser iterates through the Mach-O load commands (`LC_*`). Load commands dictate how the kernel or dynamic linker maps segments (`LC_SEGMENT` / `LC_SEGMENT_64`), where entry points reside (`LC_MAIN`), and where symbol tables are located (`LC_SYMTAB`).

### Symbol Tables (`NList`)
Symbol table parsing extracts debugging and linkage metadata structures (`struct nlist` / `struct nlist_64`). Each entry provides:
* **String Table Offset (`n_strx`)**: Index into the string table containing the symbol name.
* **Type (`n_type`)**: Flags indicating external, undefined, or absolute symbols.
* **Section Index (`n_sect`)**: Section number where the symbol resides.
* **Value (`n_value`)**: Memory address or offset of the symbol.

Sources: `lisa.py:1-243`

---

## 2.3.4 Security Property Auditing (checksec)

The `checksec` engine inspects binary headers and load commands to verify adherence to modern exploit mitigations. It evaluates the following security properties:

1. **PIE (Position Independent Executable)**: Confirms that the binary is compiled with `MH_PIE`, enabling Address Space Layout Randomization for the main executable segment.
2. **Stack Canary**: Checks for the presence of stack protection symbols (`__stack_chk_guard` / `__stack_chk_fail`), indicating compiler-enforced stack overflow detection.
3. **ARC (Automatic Reference Counting)**: Inspects linked dylibs for `libobjc` runtime references and ARC helper functions (`objc_release`, `objc_retain`), verifying memory management hardening in Objective-C/Swift binaries.
4. **NX (Non-Executable Memory)**: Ensures that data segments (such as the stack and heap) are marked non-executable via segment protection flags (`VM_PROT_WRITE` / `VM_PROT_READ`, omitting `VM_PROT_EXECUTE`).
5. **Restrict (`__restrict`)**: Looks for the `__RESTRICT` segment (`__restrict` section), which instructs the dynamic linker (`dyld`) to ignore environment variables like `DYLD_INSERT_LIBRARIES` when executing setuid/setgid or hardened binaries.

```
+-------------------------------------------------------------------------+
|                        Security Property Audit                          |
+-------------------------------------------------------------------------+
| Binary Header / Load Commands                                           |
|   |                                                                     |
|   +---> MH_PIE Flag --------> Position Independent Executable (PIE)    |
|   +---> LC_SYMTAB -----------> Stack Canary (__stack_chk_guard)         |
|   +---> LC_LOAD_DYLIB ------> ARC & libobjc Runtime                     |
|   +---> LC_SEGMENT_64 ------> NX Memory & __restrict Segment            |
+-------------------------------------------------------------------------+
```

Sources: `lisa.py:51-127`

---

# Page: Debugging Commands

# Debugging Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lisa.py](lisa.py)

</details>



The `lisa.py` extension enriches LLDB with a comprehensive suite of interactive debugging commands tailored for exploit development, binary auditing, and reverse engineering [README.md:1-12](), [lisa.py:1-43](). These commands bridge the gap between low-level system states and human-readable analysis by integrating register views, memory inspection, Mach-O binary parsing [lisa.py:1-243](), heuristic crash classification, and offline instruction reference databases. 

As a parent overview, this page categorizes the interactive commands added by `lisa.py` into four main functional areas. Detailed technical breakdowns, output formats, and internal parsing routines are delegated to the respective child pages.

---

## 3.1. Context, Registers, and Memory Views

During iterative debugging and crash analysis, maintaining visibility over the target's execution state is critical. `lisa.py` provides specialized inspection commands that display unified context frames, register banks, stack contents, and memory ranges. These commands format raw LLDB target data into structured, color-coded visual layouts that highlight stack pointers, frame pointers, return addresses, and memory permissions.

The core commands in this category include `context` for a full-state snapshot, `rr` for register inspection, `pstack` and `rstack` for stack visualization, `pmem` and `rmem` for raw memory dumping, and `pbt` for enhanced backtracing. 

For full technical details, output formats, and implementation routines, see [Context, Registers, and Memory Views](#3.1).

```mermaid
graph TD
    UserCmd["User Command Input"] --> Dispatch["LLDB Command Dispatcher"]
    Dispatch --> ContextCmd["context [lisa.py:1-243]()"]
    Dispatch --> RegCmd["rr [lisa.py:1-243]()"]
    Dispatch --> StackCmd["pstack / rstack [lisa.py:1-243]()"]
    Dispatch --> MemCmd["pmem / rmem [lisa.py:1-243]()"]
    
    ContextCmd --> SBTarget["SBTarget & SBFrame State"]
    RegCmd --> SBTarget
    StackCmd --> SBTarget
    MemCmd --> SBTarget
```

Sources: [README.md:1-12](), [lisa.py:1-243]()

---

## 3.2. Binary Inspection Commands

Before and during execution, auditing target binaries for security mitigations and structural properties is essential for exploit development. `lisa.py` embeds robust inspection utilities that analyze Mach-O binaries, load commands, header flags, and security hardening features directly inside LLDB without relying on external tools.

Key utilities include `checksec` for verifying mitigations like PIE, stack canaries, ARC, and NX; `show_header` and `show_lc` for Mach-O header inspection; `aslr` for address space layout randomization status; and `csdis` for Capstone-backed disassembly integration.

For details on the Mach-O parser backends, load command structures, and Capstone integration, see [Binary Inspection Commands](#3.2).

```mermaid
graph TD
    BinaryFile["Target Binary / Mach-O"] --> Parser["Mach-O Parser Backend"]
    Parser --> Checksec["checksec [lisa.py:1-243]()"]
    Parser --> Header["show_header / show_lc [lisa.py:1-243]()"]
    Parser --> Disasm["csdis / Capstone [lisa.py:1-243]()"]
    
    Checksec --> Mitigations["PIE, Canary, ARC, NX Audit"]
    Header --> LoadCommands["Segment & Section Mapping"]
    Disasm --> InstructionDecoder["Architecture Instruction Stream"]
```

Sources: [README.md:1-12](), [lisa.py:1-243]()

---

## 3.3. Exploitability Analysis

Automated crash triage is a cornerstone of vulnerability research and fuzzing campaigns. `lisa.py` implements an automated crash classification engine via the `exploitable` command, adapting established heuristics to evaluate whether a program crash represents a security-relevant vulnerability or a benign fault.

The engine parses stop descriptions, inspects register states and faulting instruction operands, detects memory access types (read vs. write vs. execute), and assesses stack suspicion to categorize crashes into classifications such as *exploitable*, *probably exploitable*, or *not exploitable*.

For deep dives into classification heuristics, `parse_stopDescription`, `is_stack_suspicious`, and access-type detection logic, see [Exploitability Analysis](#3.3).

```mermaid
graph TD
    CrashEvent["Target Crash / EXC_BAD_ACCESS"] --> StopDesc["parse_stopDescription [lisa.py:1-243]()"]
    StopDesc --> Heuristics["Exploitability Heuristics Engine"]
    
    Heuristics --> StackCheck["is_stack_suspicious [lisa.py:1-243]()"]
    Heuristics --> AccessType["Access-Type Detection (Read/Write/Exec)"]
    
    AccessType --> Classification["Crash Classification (Exploitable / Benign)"]
    StackCheck --> Classification
```

Sources: [README.md:1-12](), [lisa.py:1-243]()

---

## 3.4. Instruction Reference (man) and SQL Databases

To assist reverse engineers and exploit developers in understanding architecture-specific instruction semantics without leaving the debugger, `lisa.py` includes an offline instruction manual command (`man`). 

The `man` command queries embedded SQLite instruction reference databases (`resources/archs/arm.sql` and `resources/archs/x86_64.sql`) to retrieve syntax, operand descriptions, flags affected, and behavioral summaries for target instructions.

For information on database schemas, query mechanisms, and instruction coverage, see [Instruction Reference (man) and SQL Databases](#3.4).

```mermaid
graph TD
    UserQuery["man instruction_name"] --> ManCmd["man Command Handler [lisa.py:1-243]()"]
    ManCmd --> SQLiteConn["sqlite3 Database Connection"]
    
    SQLiteConn --> ArmDB["arm.sql"]
    SQLiteConn --> X86DB["x86_64.sql"]
    
    ArmDB --> InstructionDetails["Instruction Syntax, Flags & Semantics"]
    X86DB --> InstructionDetails
```

Sources: [README.md:1-12](), [lisa.py:1-243]()

---

# Page: Context, Registers, and Memory Views

# Context, Registers, and Memory Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lisa.py](lisa.py)
- [resources/imgs/context.png](resources/imgs/context.png)
- [resources/imgs/pstack.png](resources/imgs/pstack.png)

</details>



## Purpose and Scope

This section details the implementation and output format of the interactive debugging visualization commands provided by `lisa.py`. These commands—`context`, `rr`, `pstack`, `rstack`, `pmem`, `rmem`, and `pbt`—transform standard LLDB sessions into a feature-rich exploit development environment similar to PEDA or GEF in GDB. They offer real-time visual feedback on CPU registers, stack contents, memory regions, and instruction disassemblies.

Sources: `[lisa.py:1-243]()`

---

## The `context` Command

The `context` command serves as the primary dashboard for `lisa.py`. When invoked (or automatically triggered upon a breakpoint/stop event), it renders a multi-pane snapshot of the current debugging state, including:
1. **Registers**: General-purpose and flag registers formatted for the active architecture.
2. **Disassembly**: Instructions surrounding the current program counter (`PC`).
3. **Stack**: Top frames and pointers of the stack.
4. **Memory / Backtrace**: Relevant surrounding memory or backtrace info.

### Implementation and Formatting

The visual layout relies on ANSI color constants (`GRN`, `YEL`, `RED`, `CYN`) defined at `[lisa.py:29-37]()` and section divider helpers like `context_title()`, which calculates terminal width using `ioctl` terminal sizing and draws horizontal bars `[lisa.py:63-82]()`.

```mermaid
graph TD
    A["User Command: context"] --> B["LLDB Stop Event"]
    B --> C["context_title() [lisa.py:68-82]"]
    C --> D["Get Target Architecture [lisa.py:119-127]"]
    D --> E["Render Registers (rr)"]
    D --> F["Render Disassembly (csdis)"]
    D --> G["Render Stack (pstack)"]
    E --> H["Terminal Output Display"]
    F --> H
    G --> H
```
*Diagram 1: Context Command Data Flow and Rendering Pipeline*

Sources: `[lisa.py:29-127]()`

---

## Register Inspection (`rr`)

The `rr` command prints the current state of the CPU registers. Depending on the target architecture identified by `get_target_arch()` (`[lisa.py:119-127]()`), `lisa.py` instantiates architecture-specific representations (`AARCH64` or `X8664`) that map register names, IDs, and flags.

### Register Formatting and Endianness

Integer and byte conversions for register values utilize utility functions such as `int_to_bytearray()` and `bytearray_to_int()` to handle endianness correctly when reading raw bytes from LLDB's SB API structures:

```python
def bytearray_to_int(bytes, bytesize):
    ...
```
*Implementation of byte array parsing for register and memory inspection.* `[lisa.py:196-220]()`

Sources: `[lisa.py:119-220]()`

---

## Stack Views (`pstack`, `rstack`)

The `pstack` and `rstack` commands inspect the call stack and stack memory regions:
* **`pstack`**: Peeks at the top N entries of the stack, resolving pointers to known symbols, heap addresses, or mapped stack segments where possible.
* **`rstack`**: Dumps a raw memory range corresponding to the current stack pointer (`SP`) down to a specified offset.

### Output Format

The output groups memory addresses, raw hex quadwords/doublewords, and ASCII string interpretations side-by-side, making it straightforward to spot return addresses, saved frame pointers (`SFP`), and buffer injection payloads.

```mermaid
graph TD
    A["pstack Command"] --> B["SBFrame.GetSP()"]
    B --> C["SBTarget.ReadMemory()"]
    C --> D["bytearray_to_int() [lisa.py:196-220]"]
    D --> E["Symbol Resolution Lookup"]
    E --> F["Formatted Hex/ASCII Stack Dump"]
```
*Diagram 2: Stack Inspection Flow (`pstack`)*

Sources: `[lisa.py:153-220]()`

---

## Memory Views (`pmem`, `rmem`)

Memory inspection commands allow analysts to view raw bytes (`rmem`) or formatted memory structures (`pmem`) at arbitrary virtual addresses.

* **`pmem`**: Formats memory contents into traditional hex-dump grids with configurable row widths.
* **`rmem`**: Retrieves raw bytes from the target process space using `SBTarget` memory read routines, returning byte arrays suitable for programmatic manipulation or export.

Sources: `[lisa.py:153-243]()`

---

## Backtrace (`pbt`)

The `pbt` (Pretty Backtrace) command wraps LLDB's native backtrace capabilities (`SBThread`, `SBFrame`) to produce a clean, annotated call stack. It iterates through active stack frames, extracts instruction pointers, resolves function symbols using `disassemble()` (`[lisa.py:153-163]()`), and highlights potential frame corruption or stack overflow indicators.

Sources: `[lisa.py:153-163]()`

---

# Page: Binary Inspection Commands

# Binary Inspection Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lisa.py](lisa.py)
- [resources/imgs/checksec.png](resources/imgs/checksec.png)
- [resources/imgs/show_lc.png](resources/imgs/show_lc.png)

</details>



## Purpose and Scope

This section covers the binary inspection subsystem in `lisa.py`, which provides interactive LLDB commands (`checksec`, `show_header`, `show_lc`, `aslr`, and `csdis`) for auditing binary security properties, examining Mach-O headers and load commands, verifying address space layout randomization (ASLR) states, and performing advanced disassembler operations backed by Capstone [lisa.py:1-243]().

Sources: `[lisa.py:1-243]()`

---

## 1. Mach-O Structure and Security Auditing (`checksec`, `show_header`, `show_lc`)

The binary inspection commands interact with target binaries loaded in LLDB to extract structural metadata and security mitigations. The core framework retrieves target architectures and triples using helper functions such as `get_target_arch()` and `get_target_triple()` [lisa.py:116-127]().

### Command Architecture and Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Check Binary Security (checksec)"]
        B["Inspect Mach-O Header (show_header)"]
        C["Dump Load Commands (show_lc)"]
    end

    subgraph "Code Entity Space"
        D["get_target_triple()"]
        E["get_target_arch()"]
        F["AARCH64 / X8664 Classes"]
        G["disassemble()"]
    end

    A --> D
    B --> E
    C --> F
    E --> F
    F --> G
```
Sources: `[lisa.py:116-127]()`, `[lisa.py:153-163]()`

---

## 2. Address Space Layout Randomization (`aslr`)

The `aslr` command queries and manipulates the ASLR configuration of the target process within the LLDB debugging session. It interacts with `SBTarget` and process launch info to determine whether slide values are applied to loaded Mach-O images.

- **Target Triple Resolution**: Target architecture constants like `CPU_TYPE_X86_64` (`0x1000007`) and `CPU_TYPE_ARM64` (`0x100000c`) are mapped via `cpu_to_string()` and `get_host_arch()` to validate pointer arithmetic and slide calculations [lisa.py:51-114]().

Sources: `[lisa.py:51-114]()`

---

## 3. Disassembly and Capstone Integration (`csdis`)

The `csdis` command leverages the Capstone disassembly engine combined with LLDB's internal symbol resolution (`SBFunction`, `SBSymbol`) to produce detailed instruction decodings.

### Disassembly Pipeline

```mermaid
graph TD
    subgraph "Disassembly Pipeline"
        H["SBTarget"] --> I["SBFunction/SBSymbol"]
        I --> J["disassemble(target, function_or_symbol)"]
        J --> K["GetInstructions(target)"]
        K --> L["Buffered String Output"]
    end
```
Sources: `[lisa.py:153-163]()`

---

## Summary of Binary Inspection Commands

| Command | Primary Backend / LLDB API | Description |
| :--- | :--- | :--- |
| `checksec` | Mach-O Parser / Load Commands | Audits binary mitigations (PIE, stack canaries, NX, ARC). |
| `show_header` | Mach-O Header Structs | Dumps Mach-O header fields (file type, CPU subtype, flags). |
| `show_lc` | Load Command Parser | Iterates through LC segments, LC_CODE_SIGNATURE, etc. |
| `aslr` | `SBTarget` / Process Image Info | Inspects slide values and ASLR enablement status. |
| `csdis` | Capstone / `SBInstructionList` | Renders architecture-specific instruction disassembly. |

Sources: `[lisa.py:51-163]()`

---

# Page: Exploitability Analysis

# Exploitability Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lisa.py](lisa.py)
- [resources/imgs/exploitable.png](resources/imgs/exploitable.png)

</details>



### Purpose and Scope
This section covers the implementation and heuristics of the `exploitable` command within `lisa.py`. The exploitability subsystem evaluates program crashes captured by LLDB, parsing stop reasons, analyzing stack pointer integrity, and identifying memory access types (read, write, execute, or null-pointer dereferences) to automatically classify vulnerabilities into actionable security triage tiers.

Sources: `[lisa.py:45-50]()`

---

### Crash Classification Architecture
The exploitability analysis workflow bridges high-level debugging concepts with low-level LLDB API queries and heuristic evaluation flags. When a target halts due to a signal or exception (such as `EXC_BAD_ACCESS`), the `exploitable` command triggers a sequence of parser and validator functions.

```mermaid
graph TD
    A["User Command: exploitable"] --> B["LLDBStopReason"]
    B --> C["parse_stopDescription"]
    C --> D["Access-Type Detection"]
    D --> E["is_stack_suspicious"]
    E --> F["Heuristic Evaluation Constants"]
    F --> G["Classification Output"]

    subgraph "Code Entities"
        C
        E
        F
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[lisa.py:45-50](), [lisa.py:225-243]()`

---

### Stop Description Parsing (`parse_stopDescription`)
When a process receives a fatal signal or exception, LLDB provides a stop reason and descriptive string via the thread API. The heuristic engine uses `parse_stopDescription` to extract faulting addresses, signal numbers (e.g., `SIGSEGV`, `SIGBUS`), and exception types (`EXC_BAD_ACCESS`). 

Key classification metrics managed by the engine include state constants defined at module initialization:
* `NO_CHANGE` (`[lisa.py:47-47]()`): Baseline heuristic state indicating insufficient data to upgrade or downgrade exploitability.
* `CHANGE_TO_EXPLOITABLE` (`[lisa.py:48-48]()`): Triggered when conditions match arbitrary write primitives, instruction pointer control, or unsafe stack layouts.
* `CHANGE_TO_NOT_EXPLOITABLE` (`[lisa.py:49-49]()`): Triggered when crashes occur on safe reads, null-pointer dereferences outside zero-page mapping, or controlled abort paths.

Sources: `[lisa.py:45-50](), [lisa.py:225-243]()`

---

### Stack Suspiciousness and Access-Type Detection
To distinguish between benign null-dereferences and exploitable memory corruption, `lisa.py` inspects the register context and instruction operands. 

```mermaid
graph TD
    subgraph "Access-Type & Stack Analysis"
        S1["Crash Event"] --> S2{"Check Access Type"}
        S2 -->|Write| S3["Evaluate Destination Address"]
        S2 -->|Read| S4["Check Null-Pointer Bounds"]
        S2 -->|Execute| S5["Flag Control Flow Hijack"]
        
        S3 --> S6["is_stack_suspicious"]
        S4 --> S6
        
        S6 -->|Stack Overflow / Frame Corruption| S7["CHANGE_TO_EXPLOITABLE"]
        S6 -->|Safe Read / Controlled Exit| S8["CHANGE_TO_NOT_EXPLOITABLE"]
    end
```
Sources: `[lisa.py:45-50]()`

The `is_stack_suspicious` heuristic inspects whether stack pointers (`SP`), frame pointers (`FP`), or return addresses have been overwritten with predictable or out-of-bounds values. Additionally, recursive call depths are monitored against thresholds such as `MINIMUM_RECURSION_LENGTH` (`[lisa.py:46-46]()`) to detect stack exhaustion conditions.

Sources: `[lisa.py:45-50]()`

---

# Page: Instruction Reference (man) and SQL Databases

# Instruction Reference (man) and SQL Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/archs/arm.sql](resources/archs/arm.sql)
- [resources/archs/x86_64.sql](resources/archs/x86_64.sql)
- [resources/imgs/man.png](resources/imgs/man.png)

</details>



## Purpose and Scope
The instruction reference subsystem provides offline access to architecture-specific instruction documentation (ARM and x86_64) directly within the LLDB debugging environment [resources/archs/arm.sql:3](), [resources/archs/x86_64.sql:3](). By leveraging bundled SQLite databases (`arm.sql` and `x86_64.sql`), `lisa.py` enables security analysts and exploit developers to query instruction semantics, bit-field layouts, register constraints, flag modifications, and exception behaviors without requiring an active internet connection or external documentation tools.

---

## SQLite Database Schemas and Content

The instruction databases are stored under the `resources/archs/` directory and initialized via SQL dump files. Both ARM and x86_64 databases share a uniform table structure designed for rapid text-based mnemonic lookups.

### Schema Definition
The core schema consists of a single table named `instructions` [resources/archs/arm.sql:3](), [resources/archs/x86_64.sql:3]():

```sql
CREATE TABLE instructions (
    platform TEXT, 
    mnem TEXT, 
    description TEXT
);
```

### ARM Instruction Database (`arm.sql`)
The ARM database [resources/archs/arm.sql:1-68]() contains instruction definitions tailored for AArch64/ARM execution environments. Records include ASCII-art bit encodings, variant breakdowns (32-bit vs. 64-bit), assembler symbol mappings, and pseudocode operations.

For example, instructions like `ADC`, `ADCS`, and `ADD` are stored with detailed descriptions [resources/archs/arm.sql:4-220]():
- **Bit Encodings**: Visual representations of instruction fields (e.g., `sf`, `op`, `S`, `Rm`, `Rn`, `Rd`) [resources/archs/arm.sql:9-11]().
- **Variants**: Explicit distinctions between 32-bit (`sf = 0`) and 64-bit (`sf = 1`) variants [resources/archs/arm.sql:14-26]().
- **Pseudocode Operation**: High-level behavioral definitions detailing register lookups and carry/overflow calculations [resources/archs/arm.sql:53-68]().

### x86_64 Instruction Database (`x86_64.sql`)
The x86_64 database [resources/archs/x86_64.sql:1-67]() contains legacy, compatibility, and 64-bit mode instruction manuals derived from processor reference architectures.

Entries include:
- **Opcode & Instruction Tables**: Opcode bytes, instruction mnemonics, operand encoding types, and mode validity [resources/archs/x86_64.sql:4-7]().
- **Detailed Descriptions**: Behavioral descriptions of arithmetic, stack adjustments, and flag changes (e.g., `AAA`, `AAD`, `AAM`) [resources/archs/x86_64.sql:15-24]().
- **Exceptions**: Explicit listings of protected mode, real-address mode, and 64-bit mode exceptions (e.g., `#UD` on lock prefixes) [resources/archs/x86_64.sql:46-64]().

Sources: [resources/archs/arm.sql:1-220](), [resources/archs/x86_64.sql:1-151]()

---

## The `man` Command Integration

The interactive `man` command exposed by `lisa.py` queries these SQLite databases [resources/archs/arm.sql:3](), [resources/archs/x86_64.sql:3]() based on the current target's architecture. When an analyst executes `man <mnemonic>` inside LLDB, the extension:
1. Detects the target architecture via LLDB API (`SBTarget`).
2. Selects the corresponding database (`arm.sql` for ARM/AArch64 or `x86_64.sql` for x86_64).
3. Executes a SQL query against the `instructions` table where `mnem` matches the requested instruction.
4. Formats and prints the `description` field to the LLDB console.

```
+-------------------------------------------------------+
| LLDB Console: (lldb) man add                          |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
| lisa.py man Command Handler                           |
| - Detects architecture (ARM64 / x86_64)               |
| - Connects to resources/archs/arm.sql                 |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
| SQLite Query:                                         |
| SELECT description FROM instructions WHERE mnem='ADD' |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
| Formatted Terminal Output (see resources/imgs/man.png)|
+-------------------------------------------------------+
```

Title: Instruction Query Execution Flow
```mermaid
graph TD
    UserCmd["lldb_man_command"] --> DetectArch["SBTarget_GetArchitecture"]
    DetectArch --> SelectDB{"Architecture_Type"}
    SelectDB -->|"ARM/AArch64"| QueryArm["Query_arm_sql"]
    SelectDB -->|"x86_64"| QueryX86["Query_x86_64_sql"]
    QueryArm --> FetchDesc["Fetch_Instructions_Table"]
    QueryX86 --> FetchDesc
    FetchDesc --> RenderTerminal["Render_Description_Output"]
```
Sources: [resources/imgs/man.png:1-35](), [resources/archs/arm.sql:3](), [resources/archs/x86_64.sql:3]()

---

## Database Architecture and Code Mapping

To bridge natural language instruction inquiries to internal code entities, the following mapping describes how architectural queries connect to underlying storage files and command handlers within the repository structure.

Title: Natural Language to Code Entity Mapping
```mermaid
graph LR
    NLSpace["User Mnemonic Query (man add)"] --> CodeSpace["lisa.py Instruction Lookup"]
    CodeSpace --> SQLArm["resources/archs/arm.sql"]
    CodeSpace --> SQLX86["resources/archs/x86_64.sql"]
    SQLArm --> TableStruct["instructions_table"]
    SQLX86 --> TableStruct
    TableStruct --> OutputDisplay["resources/imgs/man.png"]
```
Sources: [resources/archs/arm.sql:1-3](), [resources/archs/x86_64.sql:1-3](), [resources/imgs/man.png:1-35]()

---

# Page: MCP / AI Integration

# MCP / AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lldb_mcp.py](lldb_mcp.py)

</details>



## Purpose and Scope

The Model-Context Protocol (MCP) and AI integration layer in `lisa.py` bridges natural language AI assistants (such as Claude Desktop) with low-level LLDB debugging operations [README.md:1-13](). The subsystem consists of two primary components: an embedded JSON-RPC HTTP server running inside the LLDB process via `lisa.py`, and an external MCP bridge process (`lldb_mcp.py`) that translates MCP tool calls into JSON-RPC requests [README.md:7-12](). 

As a parent page, this section provides a high-level architectural overview of the AI integration pipeline. For deep technical details, refer to the respective child pages.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Claude["ClaudeDesktopClient"]
    end

    subgraph BridgeSpace["Bridge Process Space"]
        FastMCP["lldb_mcp.py:FastMCP"]
        Visitor["lldb_mcp.py:MCPVisitor"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Server["lisa.py:JSONRPCHandler"]
        Decorator["lisa.py:@jsonrpc"]
    end

    Claude -->|"MCP Tool Call"| FastMCP
    FastMCP -->|"HTTP POST /mcp"| Server
    Server -->|"Dispatch"| Decorator
    Visitor -.->|"AST Parse"| Server

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
Sources: `README.md:1-13`, `lldb_mcp.py:1-57`

---

## 4.1 Embedded JSON-RPC Server

The embedded JSON-RPC server runs directly within the LLDB Python environment when started via the interactive command interface [README.md:85-90](). It listens on port `13338` and exposes a `/mcp` HTTP endpoint that handles incoming JSON-RPC 2.0 payloads [README.md:90](), [lldb_mcp.py:23-35](). Methods exposed to the bridge are registered using the `@jsonrpc` decorator, which marks functions for remote dispatch [lldb_mcp.py:65-67]().

For detailed information on command registration (`MCPCommand`), HTTP handling (`JSONRPCHandler`), and specific exposed debugger primitives, see [Embedded JSON-RPC Server](#4.1).

Sources: `README.md:80-91`, `lldb_mcp.py:20-56`

---

## 4.2 MCP Bridge and Code Generation

The MCP bridge process (`lldb_mcp.py`) acts as the intermediary between external MCP clients and the LLDB core [README.md:7-12](). It uses an AST-based visitor (`MCPVisitor`) to statically parse `lisa.py`, extracting type annotations and decorated function signatures to automatically generate wrapper definitions (`server_generated.py`) [lldb_mcp.py:58-160](). It also implements `make_jsonrpc_request` to dispatch network calls over HTTP [lldb_mcp.py:20-56]().

For details on the AST parsing visitor, `FastMCP` server configuration, and generation modes (`--generate-only`, `--install-plugin`), see [MCP Bridge and Code Generation](#4.2).

Sources: `lldb_mcp.py:1-169`

---

## 4.3 Generated Tool Surface and Data Models

To satisfy strict typing requirements for AI tool exposure, `server_generated.py` defines structured data models (`TypedDict` schemas like `FrameInfo`, `BreakpointInfo`, and `VariableInfo`) along with dynamic `@mcp.tool()` wrappers [lldb_mcp.py:130-160](). These models structure data returned by LLDB introspective commands so that LLMs can reliably parse state.

For a comprehensive catalog of the generated TypedDict models and tool wrappers, see [Generated Tool Surface and Data Models](#4.3).

Sources: `lldb_mcp.py:130-160`

---

```mermaid
graph LR
    subgraph Bridge["lldb_mcp.py"]
        Req["make_jsonrpc_request"]
    end

    subgraph LLDB["lisa.py"]
        Handler["JSONRPCHandler"]
        Func["@jsonrpc Method"]
    end

    Req -->|"HTTP POST localhost:13338"| Handler
    Handler -->|"Dispatch"| Func

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
Sources: `README.md:7-12`, `lldb_mcp.py:20-35`

---

# Page: Embedded JSON-RPC Server

# Embedded JSON-RPC Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lisa.py](lisa.py)

</details>



## Purpose and Scope

The embedded JSON-RPC server subsystem within `lisa.py` provides a lightweight, local communication channel enabling external processes—most notably the Model Context Protocol (MCP) bridge (`lldb_mcp.py`)—to interact programmatically with the active LLDB debugging session. Operating over an HTTP endpoint on port `13338`, the server listens for JSON-RPC 2.0 requests, dispatches them to registered debugger functions via the `@jsonrpc` decorator and `JSONRPCHandler`, and manages its lifecycle through the interactive `MCPCommand` (`mcp start`/`stop`/`status`).

Sources: `[lisa.py:1-6539]()`

---

## Server Lifecycle and HTTP Endpoint

The JSON-RPC server runs inside a background daemon thread managed by the interactive command framework. The server binds to port `13338` using Python's standard `HTTPServer` and routes incoming POST requests through a custom request handler [lisa.py:27-27]().

### MCPCommand (`mcp start`/`stop`/`status`)

The `MCPCommand` class registers the `mcp` command inside LLDB, allowing users to control the background server thread directly from the prompt:
- **`mcp start`**: Instantiates and starts the `HTTPServer` on port `13338` in a non-blocking background thread.
- **`mcp stop`**: Signals the server to shut down and terminates the background listener thread.
- **`mcp status`**: Queries whether the server thread is currently active and listening on the designated port.

```mermaid
graph TD
    User["User LLDB Prompt"] -->|"mcp start/stop/status"| MCPCmd["MCPCommand"]
    MCPCmd -->|"Spawns/Terminates"| ServerThread["Background Thread"]
    ServerThread -->|"Listens on Port 13338"| HTTPServer["HTTPServer"]
    HTTPServer -->|"Dispatches Requests"| Handler["JSONRPCHandler"]

    subgraph "Code Entity Space"
        MCPCmd
        HTTPServer
        Handler
    end
```

Sources: `[lisa.py:1-6539]()`

---

## The `@jsonrpc` Decorator and `JSONRPCHandler`

To expose internal debugger operations to JSON-RPC clients, `lisa.py` utilizes a custom method routing mechanism powered by the `@jsonrpc` decorator and the `JSONRPCHandler` request handler class [lisa.py:27-27]().

### Request Dispatch Flow

1. **HTTP POST Reception**: `JSONRPCHandler` receives an incoming HTTP POST request containing a JSON-RPC 2.0 payload (`jsonrpc`, `method`, `params`, `id`).
2. **Payload Parsing**: The handler parses the JSON body and extracts the target method name and parameters.
3. **Registry Lookup**: It checks the registry of functions decorated with `@jsonrpc`.
4. **Execution**: The target Python function is invoked with the provided parameters against the active LLDB `debugger` instance [lisa.py:43-44]().
5. **Response Serialization**: The return value or raised exception is serialized into a JSON-RPC 2.0 response object and returned to the client with an HTTP `200 OK` status.

```mermaid
sequenceDiagram
    autonumber
    participant Client as "MCP Bridge Client"
    participant Handler as "JSONRPCHandler"
    participant Decorator as "@jsonrpc Registry"
    participant LLDB as "LLDB Debugger Core"

    Client->>Handler: "HTTP POST / (JSON-RPC Payload)"
    Handler->>Decorator: "Lookup Method Name"
    Decorator->>LLDB: "Execute Debugger Function"
    LLDB-->>Decorator: "Return Result / State"
    Decorator-->>Handler: "Format JSON-RPC Response"
    Handler-->>Client: "HTTP 200 OK (JSON Result)"
```

Sources: `[lisa.py:27-44]()`

---

## Exposed Debugger Methods

The JSON-RPC interface exposes core inspection and control primitives of `lisa.py`. These methods allow AI assistants and external tools to query target state without manual command-line interaction:

- **Target and Process Inspection**: Retrieve target architecture, process status, thread lists, and stack backtraces.
- **Memory and Register Access**: Read/write process memory regions and query general-purpose or vector register states.
- **Breakpoint Management**: Set, list, and clear breakpoints programmatically.
- **Expression Evaluation**: Evaluate expressions within the context of the current stack frame (`SBFrame`).

Sources: `[lisa.py:1-6539]()`

---

# Page: MCP Bridge and Code Generation

# MCP Bridge and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lldb_mcp.py](lldb_mcp.py)

</details>



## Purpose and Scope

This page covers the implementation details of `lldb_mcp.py`, which serves as the Model Context Protocol (MCP) bridge for `lisa.py`. The bridge acts as an intermediary layer between external AI assistants (such as Claude Desktop or Cline) running the `FastMCP` protocol and the embedded JSON-RPC server hosted inside the LLDB debugging session [lldb_mcp.py:13-56](). Furthermore, `lldb_mcp.py` implements an Abstract Syntax Tree (AST) visitor that statically analyzes `lisa.py` to automatically generate tool definitions and data models into `server_generated.py` [lldb_mcp.py:58-160]().

Sources: [lldb_mcp.py:1-160]()

---

## 1. The JSON-RPC Request Pipeline

The MCP bridge communicates with the running LLDB instance by translating high-level tool invocations into JSON-RPC 2.0 requests over HTTP [lldb_mcp.py:20-37](). The target endpoint is hardcoded to `localhost` on port `13338`, matching the embedded server configuration in `lisa.py` [lldb_mcp.py:23]().

The core function responsible for this transport is `make_jsonrpc_request`:

```python
def make_jsonrpc_request(method: str, *params):
    ...
```
[lldb_mcp.py:20-20]()

### Execution Flow

When an MCP client invokes a tool, the request flows through the HTTP client connection managed by `http.client.HTTPConnection`:

```
+-------------------------------------------------------------+
| Natural Language Space: AI Assistant / MCP Client           |
| (e.g., Claude Desktop invoking tools via FastMCP)           |
+-------------------------------------------------------------+
                             |
                             v
+-------------------------------------------------------------+
| Code Entity Space: lldb_mcp.py                              |
| - mps = FastMCP("LLDB") [lldb_mcp.py:16-16]()               |
| - make_jsonrpc_request(method, *params) [lldb_mcp.py:20-56]() |
+-------------------------------------------------------------+
                             | HTTP POST /mcp (port 13338)
                             v
+-------------------------------------------------------------+
| Code Entity Space: lisa.py Embedded JSON-RPC Server         |
| - JSONRPCHandler / @jsonrpc dispatcher                      |
+-------------------------------------------------------------+
```

Title: MCP Bridge Request Architecture
Sources: [lldb_mcp.py:13-56]()

The function builds a standard JSON-RPC payload, increments the global `jsonrpc_request_id`, posts the payload to `/mcp`, and parses the resulting JSON response [lldb_mcp.py:24-37](). If the response contains an `error` dictionary, it constructs a descriptive exception string combining the error code, message, and optional error data, then raises an `Exception` [lldb_mcp.py:39-46](). If the result evaluates to `None`, it normalizes the return value to `"success"` to ensure compatibility with LLMs that reject empty outputs [lldb_mcp.py:48-52]().

Sources: [lldb_mcp.py:20-56]()

---

## 2. AST-Based Static Analysis with `MCPVisitor`

To avoid manually maintaining duplicate tool definitions for the FastMCP server, `lldb_mcp.py` reads `lisa.py` directly and inspects its abstract syntax tree using `MCPVisitor`, subclassing `ast.NodeVisitor` [lldb_mcp.py:58-62]().

```
+-------------------------------------------------------------+
| Natural Language Space: Python Source Code Inspection       |
+-------------------------------------------------------------+
                             |
                             v
+-------------------------------------------------------------+
| Code Entity Space: lldb_mcp.py                              |
| - ast.parse(code) [lldb_mcp.py:143-143]()                   |
| - MCPVisitor.visit(module) [lldb_mcp.py:144-145]()            |
+-------------------------------------------------------------+
         |                                           |
         v (visit_ClassDef)                          v (visit_FunctionDef)
+--------------------------------------+    +--------------------------------------+
| TypedDict Models                     |    | @jsonrpc Functions                   |
| self.types[node.name]                |    | self.functions[node.name]            |
| [lldb_mcp.py:59-60](), [129-134]()   |    | [lldb_mcp.py:61-61](), [64-128]()    |
+--------------------------------------+    +--------------------------------------+
```

Title: AST Visitor Analysis Pipeline
Sources: [lldb_mcp.py:58-135](), [143-145]()

### Class and Function Visiting Mechanics

1. **`visit_ClassDef`**: Iterates through base classes of a given definition. If the base matches `TypedDict`, the class node is captured in `self.types` for direct code generation [lldb_mcp.py:129-134]().
2. **`visit_FunctionDef`**: Inspects function decorators. When a `@jsonrpc` decorator is discovered, the visitor processes argument annotations [lldb_mcp.py:64-67]():
   - Validates that every argument has a type annotation [lldb_mcp.py:70-72]().
   - Intercepts `Annotated[Type, "Description"]` constructs, rewriting them into Pydantic-compatible `Annotated[Type, Field(description="...")]` structures suitable for FastMCP [lldb_mcp.py:73-94]().
   - Extracts the leading docstring of the function to populate `self.descriptions` [lldb_mcp.py:100-104]().
   - Rewrites the function body to discard original execution logic and replace it with a single return statement calling `make_jsonrpc_request(node.name, *args)` [lldb_mcp.py:107-115]().
   - Attaches the `@mcp.tool()` decorator to the generated stub function [lldb_mcp.py:116-125]().

Sources: [lldb_mcp.py:58-135]()

---

## 3. Code Generation and Execution (`server_generated.py`)

Once the AST traversal finishes, `lldb_mcp.py` dynamically serializes the collected `TypedDict` definitions and transformed tool functions into a new source file named `server_generated.py` [lldb_mcp.py:136-160]().

```python
SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
LLDB_PLUGIN_PY = os.path.join(SCRIPT_DIR, "lisa.py")
GENERATED_PY = os.path.join(SCRIPT_DIR, "server_generated.py")
```
[lldb_mcp.py:136-138]()

The generation script performs the following sequence:
1. Reads `lisa.py` into memory and parses it via `ast.parse()` [lldb_mcp.py:141-143]().
2. Instantiates `MCPVisitor` and traverses the module AST [lldb_mcp.py:144-145]().
3. Constructs a header importing required typing and Pydantic primitives (`Annotated`, `Optional`, `TypedDict`, `List`, `Dict`, `Any`, `Union`, `Field`) [lldb_mcp.py:146-150]().
4. Unparses collected `TypedDict` and modified function nodes back into Python source text using `ast.unparse()` [lldb_mcp.py:151-156]().
5. Writes the generated code to `server_generated.py` [lldb_mcp.py:157-158]().
6. Compiles and executes the generated code into the active interpreter runtime via `exec(compile(...))` [lldb_mcp.py:159-159]().

Sources: [lldb_mcp.py:136-160]()

---

## 4. Operational Modes and CLI Flags

The bridge script supports command-line execution modes inside `main()` to handle standalone tool signature inspection and environment configuration [lldb_mcp.py:161-191]().

- **`--generate-only`**: Inspects `visitor.functions` to print out generated tool signatures (function name and argument lists) to standard output without starting the FastMCP server daemon [lldb_mcp.py:161-174]().
- **Default Server Mode**: When invoked without `--generate-only`, `lldb_mcp.py` initiates the FastMCP event loop to service incoming Model Context Protocol requests from AI clients.

Sources: [lldb_mcp.py:161-191]()

---

# Page: Generated Tool Surface and Data Models

# Generated Tool Surface and Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server_generated.py](server_generated.py)

</details>



This page documents the generated tool surface and data models defined in `server_generated.py`. The module bridges the Model Context Protocol (MCP) server layer with the underlying JSON-RPC communication primitives, exposing strongly-typed structures (`TypedDict`) and `@mcp.tool()` decorated wrapper functions that translate LLDB operations for AI agents [server_generated.py:1-153]().

---

## 1. Structured Data Models (`TypedDict`)

`server_generated.py` defines a series of `TypedDict` classes used to type-check and structure inspection payloads returned by debugging queries [server_generated.py:5-63]().

### Breakpoint and Thread State Models
- `BreakpointLocation`: Represents a specific location bound to a breakpoint identifier, tracking memory address, enable status, hit counts, and associated symbols [server_generated.py:5-13]().
- `BreakpointInfo`: Aggregates global breakpoint state, listing all resolved locations and aggregate hit counts [server_generated.py:51-56]().
- `ThreadInfo`: Captures thread execution metadata including thread identifiers, human-readable names, stop reasons, and raw stack frame maps [server_generated.py:36-41]().
- `FrameInfo`: Details a specific stack frame's program counter (`pc`), function name, module, debug file locations, and local/argument dictionaries [server_generated.py:14-23]().

### Memory, Registers, and Disassembly Models
- `DisassemblyLine`: Represents a single line of decoded instruction output containing addresses, instruction tokens, operands, raw byte arrays, and current-instruction flags [server_generated.py:24-30]().
- `DisassembledInstruction`: A compact representation of instruction text and operands [server_generated.py:46-50]().
- `MemoryData`: Encapsulates raw memory reads from target processes, mapping requested addresses to byte arrays and optional error messages [server_generated.py:31-35]().
- `RegisterInfo`: Simple name-value pair mapping for CPU registers [server_generated.py:42-45]().
- `VariableInfo`: Describes local or argument variables, tracking their type, stringified values, and recursive child structures for complex types [server_generated.py:57-63]().

```mermaid
graph TD
    subgraph "TypedDict Models"
        A["BreakpointInfo"] -->|contains| B["BreakpointLocation"]
        C["ThreadInfo"] -->|contains| D["FrameInfo"]
        D -->|maps args/locals| E["VariableInfo"]
        E -->|recursive children| E
        F["DisassemblyLine"]
        G["MemoryData"]
        H["RegisterInfo"]
    end
```
*Sources: [server_generated.py:5-63]()*

---

## 2. MCP Tool Wrappers

The core of `server_generated.py` consists of functions decorated with `@mcp.tool()` that translate high-level tool calls from LLMs into internal JSON-RPC requests via `make_jsonrpc_request` [server_generated.py:64-152]().

### Target Management and Execution Control
- `create_target(executable_path)`: Instantiates a debugging target for a binary [server_generated.py:64-67]().
- `launch_process(args, env, working_dir, stop_at_entry)`: Spawns the target process under debugger control [server_generated.py:70-72]().
- `attach_to_process(pid)`: Attaches the debugger to an existing process ID [server_generated.py:75-77]().
- `detach_from_process()`: Detaches the active debug session [server_generated.py:80-82]().
- `continue_process()`, `step_over()`, `step_into()`, `step_out()`: Control step and execution flow [server_generated.py:85-102]().

### Breakpoints and Inspection
- `set_breakpoint(location)`, `delete_breakpoint(breakpoint_id)`, `list_breakpoints()`: Manage breakpoint hooks [server_generated.py:105-117]().
- `get_backtrace(thread_id)`, `get_variables(frame_id, thread_id)`: Retrieve stack and frame states [server_generated.py:120-127]().
- `get_disassembly(address, count)`, `read_memory(address, size)`: Inspect binary code and memory regions [server_generated.py:130-137]().

### Administrative and Raw Execution
- `get_metadata()`: Gathers active debugging session context [server_generated.py:140-142]().
- `run_lldb_command(command)`: Executes arbitrary native LLDB console commands [server_generated.py:145-147]().
- `evaluate_expression(expression)`: Evaluates expressions within the current target context [server_generated.py:150-152]().

---

## 3. Natural Language to Code Entity Space

The following diagrams illustrate how natural language instructions from an LLM interface traverse the FastMCP protocol boundary, invoking `@mcp.tool()` wrappers in `server_generated.py` and dispatching payloads through `make_jsonrpc_request` into the underlying JSON-RPC and LLDB handlers.

### Tool Invocation Data Flow

```mermaid
graph TD
    NL[""Natural Language Prompt""] -->|"LLM Tool Call"| MCP[""@mcp.tool() Wrapper server_generated.py""]
    MCP -->|"make_jsonrpc_request()"| RPC[""JSON-RPC Client Dispatch""]
    RPC -->|"HTTP / Port 13338"| JSONHandler[""JSONRPCHandler (Server)""]
    JSONHandler -->|"Method Dispatch"| LLDB[""SBTarget / SBProcess (LLDB Core)""]
```
*Sources: [server_generated.py:64-152]()*

### Execution Mapping Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        T1["create_target() [server_generated.py:64-67]()"]
        T2["launch_process() [server_generated.py:70-72]()"]
        T3["set_breakpoint() [server_generated.py:105-107]()"]
        T4["read_memory() [server_generated.py:135-137]()"]
        T5["run_lldb_command() [server_generated.py:145-147]()"]
        
        T1 -->|calls| R1["make_jsonrpc_request()"]
        T2 -->|calls| R1
        T3 -->|calls| R1
        T4 -->|calls| R1
        T5 -->|calls| R1
    end
```
*Sources: [server_generated.py:64-152]()*

---

# Page: Test Corpus

# Test Corpus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/Makefile](tests/Makefile)
- [tests/abort.c](tests/abort.c)

</details>



## Purpose and Scope

The `tests/` directory serves as the test corpus and validation suite for `lisa.py`, specifically targeting the exploitability classification engine and debugging extensions. It contains a collection of intentional crash programs written in C, C++, and Objective-C that simulate diverse vulnerability types, memory corruption patterns, and execution anomalies. These programs allow developers to test how LLDB and `lisa.py` classify crashes, handle signals, and evaluate register states.

Sources: `tests/Makefile:1-54`, `tests/abort.c:1-4`

---

## 5.1 Crash Case Programs

The test corpus categorizes intentional failures into distinct failure domains to ensure robust coverage of the `exploitable` command heuristics. These include memory access violations (`crashread`, `crashwrite`, `crashexec`, `nullderef`, `invalid_address_64`), arithmetic exceptions (`divzero`), control flow violations (`bad_func_call`, `illegalinstruction`, `badsyscall`), heap and stack corruptions (`malloc_abort`, `fastMalloc`, `stack_buffer_overflow`, `uninit_heap`, `variable_length_stack_buffer`, `recursion`), language-specific runtimes (`objc_crash`, `cpp_crash`, `null_objc_msgSend`, `cfrelease_null`), and safe execution baselines (`nocrash`).

```mermaid
graph TD
    A["TestCorpusDirectory"] --> B["MemoryAccessTests"]
    A --> C["ControlFlowTests"]
    A --> D["HeapStackTests"]
    A --> E["LanguageRuntimeTests"]
    B --> F["tests/crashread.c"]
    B --> G["tests/crashwrite.c"]
    C --> H["tests/bad_func_call.c"]
    C --> I["tests/illegalinstruction.c"]
    D --> J["tests/stack_buffer_overflow.c"]
    D --> K["tests/malloc_abort.c"]
    E --> L["tests/objc_crash.m"]
    E --> M["tests/cpp_crash.cpp"]
```
Sources: `tests/Makefile:3-27`

For detailed breakdowns of each category and individual sample files, see [Crash Case Programs](#5.1).

---

## 5.2 Building and Running Tests

To manage the compilation of disparate source files into executable test cases, `tests/` relies on a centralized build and verification script. The build rules compile every sample source file using `clang`, outputting binaries into a local `binaries/` directory.

```mermaid
graph TD
    A["MakefileBuildWorkflow"] --> B["tests/Makefile"]
    B -->|clang compilation| C["binaries/aborted"]
    B -->|clang compilation| D["binaries/crashread"]
    B -->|clang compilation| E["binaries/stack_buffer_overflow"]
    C --> F["LLDBExploitabilityAnalysis"]
    D --> F
    E --> F
```
Sources: `tests/Makefile:1-54`, `tests/abort.c:1-4`

For full details on Makefile targets, test runners, and manual verification workflows, see [Building and Running Tests](#5.2).

---

# Page: Crash Case Programs

# Crash Case Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/abort.c](tests/abort.c)
- [tests/bad_func_call.c](tests/bad_func_call.c)
- [tests/badsyscall.c](tests/badsyscall.c)
- [tests/cfrelease_null.c](tests/cfrelease_null.c)
- [tests/cpp_crash.cpp](tests/cpp_crash.cpp)
- [tests/crashexec.c](tests/crashexec.c)
- [tests/crashread.c](tests/crashread.c)
- [tests/crashwrite.c](tests/crashwrite.c)
- [tests/divzero.c](tests/divzero.c)
- [tests/exploitable_jit.c](tests/exploitable_jit.c)
- [tests/fastMalloc.cpp](tests/fastMalloc.cpp)
- [tests/illegal_libdispatch.c](tests/illegal_libdispatch.c)
- [tests/illegalinstruction.c](tests/illegalinstruction.c)
- [tests/invalid_address_64.c](tests/invalid_address_64.c)
- [tests/malloc_abort.c](tests/malloc_abort.c)
- [tests/nocrash.c](tests/nocrash.c)
- [tests/null_objc_msgSend.c](tests/null_objc_msgSend.c)
- [tests/nullderef.c](tests/nullderef.c)
- [tests/objc_crash.m](tests/objc_crash.m)
- [tests/read_and_write_instruction.c](tests/read_and_write_instruction.c)
- [tests/recursion.c](tests/recursion.c)
- [tests/recursive_write.c](tests/recursive_write.c)
- [tests/stack_buffer_overflow.c](tests/stack_buffer_overflow.c)
- [tests/uninit_heap.c](tests/uninit_heap.c)
- [tests/variable_length_stack_buffer.c](tests/variable_length_stack_buffer.c)

</details>



The `tests/` directory contains an intentional corpus of small, specialized C, C++, Objective-C, and assembly programs designed to trigger specific hardware exceptions, operating system signals, and runtime aborts. The primary purpose of this corpus is to validate and test `lisa.py`'s exploitability classification engine, crash parsing heuristics, and memory analysis commands [tests/crashread.c:1-6](). 

---

## Memory Access Crash Cases

Memory access violations form the core of binary exploitation testing. These samples trigger invalid reads, writes, and executions against hardcoded non-canonical addresses, validating how `lisa.py` classifies access types and determines whether a fault is exploitable.

* **Read Fault (`tests/crashread.c`)**: Attempts to read from an unmapped hardcoded pointer (`0x41414141`), triggering a segmentation fault (`EXC_BAD_ACCESS`) during an instruction load or operand fetch [tests/crashread.c:4-5]().
* **Write Fault (`tests/crashwrite.c`)**: Attempts to write a null byte to address `0x61616161`, simulating a controlled write primitive crashing against an arbitrary destination [tests/crashwrite.c:5-6]().
* **Execution Fault (`tests/crashexec.c`)**: Casts a non-executable integer constant (`0x51515151`) to a function pointer and invokes it, testing control flow redirection into unmapped memory [tests/crashexec.c:4-5]().
* **Null Dereference (`tests/nullderef.c`)**: Dereferences a null pointer (`0x0`), testing standard null-pointer dereference heuristics which are often marked as non-exploitable unless occurring outside known function boundaries or in JIT contexts.
* **Invalid 64-bit Address (`tests/invalid_address_64.c`)**: Accesses non-canonical 64-bit addresses to verify how the architecture subsystem handles high-bit faults.

```mermaid
graph TD
    subgraph "Memory Access Test Corpus"
        A[tests/crashread.c] -->|Read 0x41414141| M1[EXC_BAD_ACCESS_READ]
        B[tests/crashwrite.c] -->|Write 0x61616161| M2[EXC_BAD_ACCESS_WRITE]
        C[tests/crashexec.c] -->|Call 0x51515151| M3[EXC_BAD_ACCESS_EXEC]
        D[tests/nullderef.c] -->|Dereference 0x0| M4[Null_Deref_Check]
    end
    
    M1 --> E[lisa.py Exploitability Engine]
    M2 --> E
    M3 --> E
    M4 --> E
```
Sources: [tests/crashread.c:1-6](), [tests/crashwrite.c:1-7](), [tests/crashexec.c:1-6]()

---

## Arithmetic and Control Flow Crashes

Control flow and arithmetic tests ensure that `lisa.py` correctly differentiates between unhandled mathematical exceptions and malicious instruction pointer manipulation.

* **Division by Zero (`tests/divzero.c`)**: Uses a conditional check (`if (!foo)`) to prevent compiler optimizations and forces an explicit integer division by zero (`foo / foo`), generating a floating-point or arithmetic trap [tests/divzero.c:1-5]().
* **Bad Function Call (`tests/bad_func_call.c`)**: Uses inline assembly to load non-canonical addresses (`0x77777777` on 32-bit, `0x7777777777777777` on 64-bit x86) into registers and executes an indirect `call` instruction [tests/bad_func_call.c:8-14](). On ARM targets, it exercises `blx` with immediate bit patterns [tests/bad_func_call.c:18-21]().
* **Bad System Call (`tests/badsyscall.c`)**: Invokes an invalid raw system call number (`0x41414141`), triggering a kernel-level trap or abort signal [tests/badsyscall.c:3-5]().

```mermaid
graph TD
    subgraph "Control Flow & Arithmetic Corpus"
        F[tests/divzero.c] -->|foo / foo| S1[SIGFPE / DivZero]
        G[tests/bad_func_call.c] -->|call *%rax| S2[Bad PC Redirection]
        H[tests/badsyscall.c] -->|syscall 0x41414141| S3[Invalid Syscall Trap]
    end

    S1 --> L[lisa.py Stop Reason Parser]
    S2 --> L
    S3 --> L
```
Sources: [tests/divzero.c:1-5](), [tests/bad_func_call.c:1-28](), [tests/badsyscall.c:1-5]()

---

## Heap, Stack, and Abort Cases

These programs validate how the analysis engine handles allocator internal aborts, stack overflows, recursion limits, and uninitialized heap structures.

* **FastMalloc Assertion (`tests/fastMalloc.cpp`)**: Replicates WebCore/JavaScriptCore behavior where `fastMalloc` allocation failures trigger an explicit crash writing to `0xbbadbeef` via a `CRASH()` macro [tests/fastMalloc.cpp:1-11](). `lisa.py` uses this to recognize non-exploitable intentional allocator aborts.
* **Abort Baseline (`tests/abort.c`)**: Calls the standard library `abort()` function, generating a `SIGABRT` signal [tests/abort.c:1-4]().
* **Stack Buffer Overflow (`tests/stack_buffer_overflow.c`)**: Overwrites stack buffers to test canary corruption detection.
* **Recursion and Variable Stack Buffers (`tests/recursion.c`, `tests/variable_length_stack_buffer.c`)**: Exhaust stack limits or trigger alloca-based overflows.

```mermaid
graph TD
    subgraph "Heap and Stack Corpus"
        I[tests/fastMalloc.cpp] -->|Write 0xbbadbeef| H1[Intentional Allocator Crash]
        J[tests/abort.c] -->|abort()| H2[SIGABRT Signal]
        K[tests/stack_buffer_overflow.c] -->|Overflow| H3[Canary Corruption]
    end

    H1 --> N[Exploitability Heuristics]
    H2 --> N
    H3 --> N
```
Sources: [tests/abort.c:1-4](), [tests/fastMalloc.cpp:1-21]()

---

## Objective-C and C++ Crash Cases

Platform-specific runtime failures are cataloged to ensure proper analysis of Objective-C message dispatch faults and C++ exception paths.

* **CFRelease Null (`tests/cfrelease_null.c`)**: Passes a null pointer to CoreFoundation's `CFRelease()`, triggering an explicit runtime exception [tests/cfrelease_null.c:1-5]().
* **C++ Pointer Crash (`tests/cpp_crash.cpp`)**: Dereferences a hardcoded pointer (`0x44444444`) within a C++ function frame (`foo1`) [tests/cpp_crash.cpp:3-6]().
* **Null `objc_msgSend` (`tests/null_objc_msgSend.c`)**: Dispatches messages to deallocated or nil receivers in Objective-C.
* **Objective-C Exceptions (`tests/objc_crash.m`)**: Triggers unhandled Objective-C exceptions.

```mermaid
graph TD
    subgraph "ObjC & C++ Corpus"
        P[tests/cfrelease_null.c] -->|CFRelease 0| O1[CoreFoundation Exception]
        Q[tests/cpp_crash.cpp] -->|ptr 0x44444444| O2[C++ Access Fault]
        R[tests/null_objc_msgSend.c] -->|nil message| O3[objc_msgSend Fault]
    end

    O1 --> X[lisa.py Command Dispatcher]
    O2 --> X
    O3 --> X
```
Sources: [tests/cfrelease_null.c:1-6](), [tests/cpp_crash.cpp:1-9]()

---

## Baselines and Special Execution Contexts

* **No-Crash Baseline (`tests/nocrash.c`)**: Exits cleanly without error, providing a baseline test for target execution wrappers.
* **Exploitable JIT (`tests/exploitable_jit.c`)**: Allocates memory with `PROT_READ | PROT_WRITE | PROT_EXEC` via `mmap()`, copies a null-dereference routine into it, and executes it to test JIT region exploitability heuristics [tests/exploitable_jit.c:8-24]().

Sources: [tests/exploitable_jit.c:1-25]()

---

# Page: Building and Running Tests

# Building and Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [tests/Makefile](tests/Makefile)
- [tests/cmds.s](tests/cmds.s)

</details>



## Purpose and Scope

This page details the build infrastructure and verification workflow used to validate `lisa.py`'s exploitability classification engine against the test corpus. The testing framework compiles intentional crash programs, automates execution using LLDB batch command scripts, and drives the `exploitable` heuristic analysis engine to verify correct classification across diverse crash types (memory access errors, arithmetic faults, control flow hijack attempts, and stack/heap corruptions).

---

## Compilation Workflow (`tests/Makefile`)

The test corpus binaries are compiled from source files located in the `tests/` directory using a dedicated build target defined in `tests/Makefile`. 

When the build routine is triggered, it initializes a local `binaries/` directory and invokes `clang` to compile each test case into an unmitigated standalone binary. Certain test cases require platform-specific flags, such as linking against Foundation frameworks for Objective-C crash samples (`[tests/Makefile:6]`, `[tests/Makefile:21]`).

```mermaid
graph TD
    A["Target: build"] --> B["Create binaries Directory"]
    B --> C["Compile C Sources (abort.c, crashread.c, etc.)"]
    B --> D["Compile C++ Sources (cpp_crash.cpp, fastMalloc.cpp)"]
    B --> E["Compile Obj-C Sources (objc_crash.m -framework Foundation)"]
    C --> F["Output Executables to tests/binaries/"]
    D --> F
    E --> F

    sub52_build["tests/Makefile"]
```
*Figure 5.2.1: Compilation data flow in `tests/Makefile`.*

Sources: `[tests/Makefile:1-28]()`

---

## Batch Execution and LLDB Automation

Automated validation of the test suite is managed via the root `Makefile` and LLDB batch scripts. The root `rtests` target coordinates compilation and sequentially executes each compiled binary inside the LLDB debugger using a predefined batch command script, `tests/cmds.s` (`[Makefile:1-27]()`).

The `tests/cmds.s` script automates the inspection cycle by executing four sequential commands (`[tests/cmds.s:1-4]()`):
1. Imports the `lisa.py` extension module (`[tests/cmds.s:1]()`).
2. Starts execution of the target binary (`[tests/cmds.s:2]()`).
3. Invokes the `exploitable` command upon receiving a stop signal (`[tests/cmds.s:3]()`).
4. Exits the debugger session (`[tests/cmds.s:4]()`).

```mermaid
graph LR
    M["Makefile rtests Target"] -->| "cd tests && make" | TM["tests/Makefile build"]
    M -->| "lldb -s tests/cmds.s" | CS["tests/cmds.s Script"]
    CS -->| "command script import ~/lisa.py" | LP["lisa.py Extension"]
    CS -->| "run" | BIN["tests/binaries/*"]
    BIN -->| "Crash / Stop" | EXP["exploitable Command"]
    EXP -->| "Classify" | EXIT["exit"]

    sub52_exec["Makefile & tests/cmds.s Automation Flow"]
```
*Figure 5.2.2: Automated batch execution pipeline.*

Sources: `[Makefile:1-27]()`, `[tests/cmds.s:1-4]()`

---

## Manual Verification Workflow

Developers can manually step through the test verification workflow to inspect heuristic classifications and raw crash states interactively.

1. **Build Test Binaries:**
   Navigate to the `tests/` directory and build the executable corpus:
   ```bash
   cd tests
   make build
   ```
   *(See `[tests/Makefile:1-28]()`)*

2. **Launch LLDB with Batch Script:**
   Run LLDB against a specific test binary using the automation script `tests/cmds.s`:
   ```bash
   lldb -s cmds.s ./binaries/crashread
   ```
   *(See `[Makefile:4]()`, `[tests/cmds.s:1-4]()`)*

3. **Interactive Debugging:**
   Alternatively, load `lisa.py` manually inside an active interactive LLDB session to test custom inspection commands such as `context`, `checksec`, or `exploitable`:
   ```bash
   lldb ./tests/binaries/stack_buffer_overflow
   (lldb) command script import ~/lisa.py
   (lldb) run
   (lldb) exploitable
   ```
   *(See `[tests/cmds.s:1-3]()`)*

Sources: `[Makefile:1-27]()`, `[tests/Makefile:1-28]()`, `[tests/cmds.s:1-4]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lisa.py](lisa.py)
- [server_generated.py](server_generated.py)

</details>



## Purpose and Scope
This page defines key terms, architectural concepts, binary analysis primitives, protocol components, and LLDB internals used throughout `lisa.py` and its associated MCP integration. Each entry provides technical context and code pointers to locate implementations within the repository.

---

## 1. AI and Communication Protocols

* **MCP (Model Context Protocol)**: An open standard protocol that enables AI models (such as Claude) to securely interact with local debugging tools and data sources. In this project, MCP bridges LLDB debugging capabilities to LLMs via a dedicated bridge process [`README.md:1-12`]().
* **FastMCP**: A high-level Python framework built on top of the Model Context Protocol that simplifies creating MCP servers by exposing decorated Python functions as tools [`README.md:20-20`]().
* **JSON-RPC 2.0**: A stateless, lightweight remote procedure call (RPC) protocol encoded in JSON. Used by the embedded server in `lisa.py` to forward commands from the MCP bridge to the active LLDB session [`README.md:10-10`]().
* **`@jsonrpc`**: A Python decorator used within `lisa.py` to register debugger methods as JSON-RPC endpoints.
* **`TypedDict`**: A typing construct from Python's `typing` module used in `server_generated.py` to define dictionary structures with specific key types and value types, ensuring strict type-safety for tool inputs and outputs [`server_generated.py:5-63`]().
* **`server_generated.py`**: An auto-generated module containing `TypedDict` data models and `@mcp.tool()` wrappers that expose LLDB debugging commands to FastMCP clients [`server_generated.py:1-154`]().
* **`lldbinit` (`~/.lldbinit`)**: The initialization file read by LLDB upon startup, where users load `lisa.py` via `command script import lisa.py` [`README.md:70-83`]().

### Diagram: AI and Protocol Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ClaudeDesktopClient"]
        B["MCPBridgeProcess"]
    end
    subgraph "CodeEntitySpace"
        C["server_generated.py"]
        D["lisa.py"]
        E["HTTPServer"]
    end
    A -->|"FastMCP Protocol"| B
    B -->|"subprocess stdio"| C
    C -->|"JSON-RPC Request"| E
    E -->|"JSONRPCHandler"| D
```
Sources: `README.md:1-157`, `server_generated.py:1-154`, `lisa.py:1-6540`

---

## 2. Binary Formats and Security Auditing

* **Mach-O**: The native file format for executables, object code, shared libraries, and core dumps on macOS and iOS. Parsed extensively within `lisa.py` for binary inspection and security auditing.
* **Load Command**: Metadata structures residing immediately after the Mach-O header that dictate how the kernel or dynamic linker loads the binary into virtual memory (e.g., `LC_LOAD_DYLIB`, `LC_SEGMENT_64`).
* **NList**: The structure used within Mach-O symbol tables (`LC_SYMTAB`) to store symbol names, types, section indices, and memory addresses.
* **Skinny / Universal Binary**: A skinny binary targets a single CPU architecture (e.g., `x86_64` or `arm64`), whereas a universal (fat) binary contains multiple architecture slices under a single fat header.
* **`checksec`**: A security auditing mechanism implemented in `lisa.py` that inspects Mach-O binaries and active targets for binary hardening mitigations.
* **PIE (Position Independent Executable)**: A compiler and linker hardening feature ensuring code can be loaded at a randomized base address in memory, working alongside ASLR.
* **Stack Canary**: A randomized cryptographic token placed on the stack prior to a function's return address to detect stack-based buffer overflows before function epilogue execution.
* **ARC (Automatic Reference Counting)**: A compiler feature that automatically inserts retain/release calls to manage object lifetimes in Objective-C and Swift.
* **NX (No-Execute) / W^X**: A memory protection feature ensuring that memory regions (such as the stack and heap) cannot be simultaneously writable and executable.
* **ASLR (Address Space Layout Randomization)**: A defense mechanism that randomly offsets the memory locations of program code, stack, heap, and libraries across executions.

---

## 3. Disassembly, Execution, and Exploitability Analysis

* **Capstone**: A multi-architecture disassembly framework utilized by `lisa.py`'s architecture classes and the `csdis` command for low-level instruction decoding [`lisa.py:20-20`]().
* **`SBTarget` / `SBFrame`**: Core classes in LLDB's Python Scripting API representing a debugging target (executable and loaded modules) and a stack frame within an active thread execution context.
* **Program Counter (`PC`)**: The CPU register holding the memory address of the instruction currently being executed by the active thread.
* **Stop Reason**: An LLDB status indicator explaining why a thread halted execution (e.g., breakpoint hit, watchpoint trigger, signal, or exception).
* **`EXC_BAD_ACCESS`**: A Mach kernel exception indicating that a thread attempted to access an invalid memory address (e.g., null pointer dereference or unmapped memory).
* **Exploitability Heuristic**: Algorithmic classification rules implemented in the `exploitable` command of `lisa.py` to evaluate crash severity and determine whether a fault state represents a potentially exploitable vulnerability based on registers, disassembly, and access types.

### Diagram: Binary Inspection and Exploit Analysis Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BinaryInspection"]
        B["ExploitAnalysis"]
    end
    subgraph "CodeEntitySpace"
        C["checksec"]
        D["MachOParser"]
        E["exploitable"]
        F["CapstoneDecoder"]
    end
    A -->|"Load Commands & NList"| D
    A -->|"Security Properties"| C
    B -->|"Stop Reason & EXC_BAD_ACCESS"| E
    B -->|"Instruction Decoding"| F
```
Sources: `lisa.py:1-6540`, `README.md:1-157`