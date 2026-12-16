# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [demo/screenshot-viewwindow.png](demo/screenshot-viewwindow.png)
- [demo/screenshot.png](demo/screenshot.png)

</details>



`windbg-decompile-ext` is an x64 WinDbg extension DLL that provides automated pseudocode generation and structural program analysis directly inside the debugger. By combining low-level disassembly powered by Zydis [README.md:21], deterministic control-flow and data-flow analyzer passes, and LLM prompt generation with local verification loops, `!decomp` bridges raw binary execution states with readable pseudo-C [README.md:7-46].

For installation, setup, environment variables, and configuration options, see [Getting Started and Configuration](#1.1). For command-line switches, view modes, caching, and troubleshooting flows, see [!decomp Command Reference](#1.2).

## High-Level Architecture

The extension is partitioned into a WinDbg-facing presentation/transport module (`src/extension`) and a core static analysis and verification library (`src/shared`) [README.md:9-12]. 

```mermaid
graph TD
    WinDbg["WinDbg Debugger Engine"] --> ExtDLL["Extension DLL src/extension"]
    ExtDLL --> SharedLib["Shared Library src/shared"]
    SharedLib --> Zydis["Zydis Disassembler third_party/zydis"]
    ExtDLL --> LLM["LLM Provider HTTP API"]
    
    subgraph NaturalLanguageSpace
        User["User Command !decomp"]
        PseudoC["Generated Pseudo-C Output"]
    end

    subgraph CodeEntitySpace
        CmdHandler["Extension Entrypoint src/extension/extension.cpp"]
        Client["LLM Client src/extension/llm_client.cpp"]
        Analyzer["Analysis Pipeline src/shared/analyzer.cpp"]
        Verifier["Verifier Pass src/shared/verifier.cpp"]
    end

    User --> CmdHandler
    CmdHandler --> Analyzer
    Analyzer --> Client
    Client --> LLM
    LLM --> Client
    Client --> Verifier
    Verifier --> PseudoC
```
Sources: [README.md:9-12], [README.md:21-46]

## Core Pipeline Stages

The execution flow of a `!decomp` invocation transitions through distinct structural phases, mapping raw memory addresses or symbols into verified high-level representations:

```mermaid
graph LR
    Target["Target Resolution src/extension/extension.cpp"] --> Disasm["Zydis Disassembly src/shared/analyzer.cpp"]
    Disasm --> Facts["Analyzer Facts src/shared/analyzer.cpp"]
    Facts --> Prompt["Prompt Assembly src/shared/llm_chunk_prompt_facts.cpp"]
    Prompt --> LLMCall["HTTP Client src/extension/llm_client.cpp"]
    LLMCall --> Verify["Verifier Engine src/shared/verifier.cpp"]
    Verify --> Output["DML / View Rendering src/extension/extension.cpp"]
```
Sources: [README.md:21-46], [ROADMAP.md:14-33]

1. **Target Resolution & Disassembly**: Resolves symbols or raw addresses via DbgEng APIs, determining function boundaries and decoding instruction streams using Zydis [README.md:19-22].
2. **Analysis & Fact Building**: Constructs SSA-lite values, control-flow regions, ABI facts, type recovery hints, and evidence graphs [README.md:23-34].
3. **Prompt Construction & LLM Request**: Compresses structured analyzer facts using ranked selection and spread sampling, dispatching queries via the LLM client transport [README.md:35, 43-44].
4. **Verification & Rendering**: Evaluates generated pseudo-C against recovered evidence and constraints before outputting formatted text or DML links to WinDbg [README.md:36, 45].

Sources: [README.md:19-46], [ROADMAP.md:14-33]

## Child Pages

- [Getting Started and Configuration](#1.1) — Details on loading `decomp.dll` in WinDbg, adjusting `decomp.llm.json` settings (endpoints, models, timeouts, themes), environment variables, and authentication files.
- [!decomp Command Reference](#1.2) — Comprehensive documentation of command flags (`/view:*`, `/limit:*`, `/last:*`, `/fix:*`, `/doctor`, `/deobf`, `/timeout`, `/verbose`), history, caching, and replay mechanics.

---

# Page: Getting Started and Configuration

# Getting Started and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp.llm.json.example](decomp.llm.json.example)

</details>



This section covers the initial setup and configuration required to run the `windbg-decompile-ext` extension inside a Windows x64 WinDbg session [README.md:1-20](). It details extension loading procedures, the structure and fields of the `decomp.llm.json` settings file, environment variable handling, and authentication integration [README.md:47-68, decomp.llm.json.example:1-33]().

---

## Loading the Extension in WinDbg

To use the extension, load the built 64-bit `decomp.dll` module into WinDbg using the standard `.load` command [README.md:47-56]():

```text
.load C:\path\to\decomp.dll
!decomp /doctor
```

Once loaded, running `!decomp /doctor` validates the local setup, reporting configuration status, provider endpoint parameters, timeout thresholds, chunking configurations, and DML capabilities without triggering any network calls [README.md:58-67]().

```
Sources: [README.md:47-68]()
```

---

## Configuration File (`decomp.llm.json`)

The extension looks for a configuration file named `decomp.llm.json` in the working directory or designated paths to configure the LLM provider, inference limits, chunking thresholds, and DML/syntax highlighting preferences [decomp.llm.json.example:1-33]().

### Configuration Schema

| Setting Key | Type | Description |
| :--- | :--- | :--- |
| `provider` | string | The LLM backend provider (e.g., `"openai-compatible"`) [decomp.llm.json.example:2-2]() |
| `endpoint` | string | HTTP/HTTPS URL for the chat completions API [decomp.llm.json.example:3-3]() |
| `model` | string | Target model identifier string [decomp.llm.json.example:4-4]() |
| `api_key_env` | string | Environment variable name containing the bearer/API key [decomp.llm.json.example:5-5]() |
| `timeout_ms` | integer | Request timeout threshold in milliseconds [decomp.llm.json.example:6-6]() |
| `max_completion_tokens` | integer | Maximum output token count limit [decomp.llm.json.example:7-7]() |
| `force_chunked` | boolean | Forces multi-pass chunked analysis regardless of size [decomp.llm.json.example:8-8]() |
| `chunk_trigger_instructions` | integer | Instruction count threshold to trigger chunking [decomp.llm.json.example:9-9]() |
| `chunk_trigger_blocks` | integer | Basic block count threshold to trigger chunking [decomp.llm.json.example:10-10]() |
| `chunk_block_limit` | integer | Maximum blocks processed per chunk window [decomp.llm.json.example:11-11]() |
| `chunk_count_limit` | integer | Maximum total chunks allowed per function [decomp.llm.json.example:12-12]() |
| `syntax_highlighting` | object | Color token mappings for terminal/DML rendering [decomp.llm.json.example:20-32]() |

```
Sources: [decomp.llm.json.example:1-33]()
```

---

## Environment Variables and Authentication

The extension retrieves sensitive credentials dynamically to prevent plaintext storage in configuration files. 

- **API Keys**: Controlled via the environment variable specified in `api_key_env` (commonly `OPENAI_API_KEY`) [decomp.llm.json.example:5-5]().
- **ChatGPT Auth File**: For sessions backed by alternative local adapters or authentication helper files, the extension checks standard credential storage paths. 
- **Security Policy**: Secret values, bearer tokens, and query strings are explicitly omitted from diagnostic output streams generated by `/doctor` commands [README.md:67-67]().

```
Sources: [README.md:67-67](), [decomp.llm.json.example:1-33]()
```

---

## Configuration Data Flow and Resolution

The diagram below illustrates how configuration files, environment variables, and debugger state converge during extension initialization and command dispatch.

```mermaid
graph TD
    A["WinDbgSession"] -->|Loads| B["decomp.dll"]
    B -->|Reads| C["decomp.llm.json"]
    B -->|Queries| D["EnvironmentVariables"]
    C -->|Provides| E["LlmConfigSettings"]
    D -->|Provides| F["APIKeyAuth"]
    E -->|InitializedInto| G["ExtensionModuleState"]
    F -->|InitializedInto| G
    G -->|Executes| H["!decomp /doctor"]
    G -->|Executes| I["!decomp target"]
```

```
Sources: [README.md:47-68](), [decomp.llm.json.example:1-33]()
```

---

## Mapping Settings to Code Entities

To trace configuration options into code components, use the following mapping between configuration attributes and their internal representations:

```mermaid
graph LR
    subgraph "Configuration Space"
        S1["provider / endpoint"]
        S2["timeout_ms"]
        S3["syntax_highlighting"]
        S4["chunk_trigger_instructions"]
    end
    subgraph "Code Entity Space"
        C1["llm_client.cpp"]
        C2["ExtensionModuleState"]
        C3["DmlRenderer"]
        C4["BuildAnalysisFacts"]
    end
    S1 -->|ConfiguresTransport| C1
    S2 -->|SetsTimeout| C1
    S3 -->|ThemesOutput| C3
    S4 -->|TriggersChunking| C4
```

```
Sources: [README.md:1-46](), [decomp.llm.json.example:1-33]()
```

---

# Page: !decomp Command Reference

# !decomp Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [src/extension/extension.cpp](src/extension/extension.cpp)

</details>



## Purpose and Scope

This page documents the complete command-line interface of the `!decomp` WinDbg extension command. It covers target resolution, execution switches (`/view:*`, `/limit:*`, `/last:*`, `/fix:*`, `/doctor`, `/deobf`, `/timeout`, `/verbose`), and the internal caching, replay, and history mechanics implemented in `src/extension/extension.cpp` [src/extension/extension.cpp:1-270]() and configured via `README.md` [README.md:53-105]().

---

## Command Syntax and Target Resolution

The `!decomp` command is invoked from the WinDbg prompt. It accepts an optional combination of switch arguments and a target specification, which can be a module-qualified symbol, exported function name, raw x64 address, or a quoted string containing spaces [README.md:47-74]():

```text
!decomp [switches] [module!FunctionName | address | "quoted target"]
```

Target resolution parses the input string, queries `IDebugSymbols3` interfaces for symbol boundaries, unwind data, and heuristic function ranges when given an inner address [README.md:69-74]().

```mermaid
graph TD
    A["UserCommandInput"] --> B["ExtensionCommandEntry"]
    B --> C["ParseSwitchesAndTarget"]
    C --> D{"IsDoctorMode"}
    D -- Yes --> E["RunDoctorDiagnostics"]
    D -- No --> F["ResolveTargetSymbolOrAddress"]
    F --> G["BuildAnalysisPipeline"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Command dispatch and target resolution flow mapping input strings to internal analyzer invocation.*

Sources: `README.md:47-74](), [src/extension/extension.cpp:1-270`

---

## Output and View Switches (`/view:*`)

The `/view:*` parameter controls the output format and verbosity of the command, suppressing or exposing specific analysis pipelines and LLM calls [README.md:85-105]().

| Switch Option | Description | LLM Invocation |
| --- | --- | --- |
| `/view:brief` | Prints target, confidence, summary, and first uncertainty or verifier warning [README.md:98](). | Yes |
| `/view:explain` | Adds evidence, control-flow, type-hint, observed-behavior, and call-target sections [README.md:99](). | Yes |
| `/view:json` | Prints machine-readable request and response JSON, suppressing DML and progress [README.md:100](). | Yes |
| `/view:facts` | Prints analyzer facts only and disables the LLM path [README.md:101](). | No |
| `/view:prompt` | Prints the exact system prompt, user prompt, and prompt facts. Disables LLM call [README.md:102](). | No |
| `/view:data` | Prints a stable JSON snapshot intended for WinDbg JavaScript/NatVis-style automation [README.md:103](). | No |
| `/view:analyzer` | Renders the deterministic analyzer-only pseudocode path without calling the LLM [README.md:104](). | No |
| `/view:plan` | Performs local analysis and prints a preflight plan without calling the LLM or updating cache [README.md:105](). | No |

```mermaid
graph TD
    V["SwitchViewSelector"] --> B["brief"]
    V --> E["explain"]
    V --> J["json"]
    V --> F["facts"]
    V --> P["prompt"]
    V --> D["data"]
    V --> A["analyzer"]
    V --> PL["plan"]

    style V fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style A fill:#fff,stroke:#333,stroke-width:2px
    style PL fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: View mode branching based on `/view:*` command options.*

Sources: `README.md:85-105]()`

---

## Analysis Control and Filtering Switches

Additional switches govern fact generation depth, obfuscation handling, and execution bounds:

- `/deobf:on` / `/deobf:off`: Controls whether OLLVM-style obfuscation facts (control-flow flattening dispatchers, semantic edges, and opaque-predicate dead edges) are allowed to guide pseudocode rewrite and verifier checks [README.md:33]().
- `/limit:*`: Restricts block counts, instruction ranges, or prompt fact volume when analyzing excessively large functions.
- `/timeout`: Configures transport-level HTTP read timeouts and watchdog limits for LLM client requests.
- `/verbose`: Enables detailed progress streams for local analysis completion, chunk progress, retry notices, merge start, and verification checks even in non-diagnostic views [README.md:83]().

Sources: `README.md:33](), [README.md:83`

---

## Correction and Override Switches (`/fix:*`)

User correction switches allow manual injection of type constraints, signature hints, and behavioral overrides into the analysis facts before prompting or verification [README.md:38]():

- `/fix:type`: Overrides or constrains recovered parameter/local types with high confidence [ROADMAP.md:73]().
- `/fix:field`: Injects struct field offset constraints [ROADMAP.md:73]().
- `/fix:noreturn`: Forces no-return attribution on targeted utility or error-handling functions.
- `/fix:rename`: Applies symbol or local variable rename mappings.

Sources: `README.md:38](), [ROADMAP.md:71-74`

---

## Diagnostics and Environment Switches (`/doctor`)

The `/doctor` switch runs configuration and environment verification without requiring an active debug target or invoking network providers [README.md:65]().

- `!decomp /doctor`: Reports configuration file paths, load status, provider/model/endpoint summaries, auth presence (without exposing secrets), timeout/token/chunking settings, DML support, session class, processor type, and PDB caveats [README.md:65]().
- `!decomp /doctor:net`: Accepted as an explicit network-check request; reports provider ping status or skips according to extension policy [README.md:66]().
- Security: Secret values such as API keys, bearer tokens, refresh tokens, and URL query strings are explicitly redacted from output [README.md:67]().

Sources: `README.md:58-68`

---

## Caching, Replay, and History Behavior

The extension maintains session state and artifact management:

- **Result Cache**: Normal LLM and analyzer outputs are cached against module identity, function RVA, and bytecode hashes to prevent redundant provider calls during iterative debugging sessions.
- **History and Replay (`/last:*`)**: The `/last` switch replays the most recent decompilation session output from internal buffers without re-running local analysis or network calls.
- **Cache Invalidation**: Using `/refresh` or modifying binary targets invalidates stale summary caches and triggers fresh fact extraction.

Sources: `ROADMAP.md:77-79](), [ROADMAP.md:129-130`

---

# Page: Extension Module (src/extension)

# Extension Module (src/extension)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extension/decomp.def](src/extension/decomp.def)
- [src/extension/extension.cpp](src/extension/extension.cpp)
- [src/extension/version.rc.in](src/extension/version.rc.in)

</details>



The extension module serves as the WinDbg-facing DLL (`decomp.dll`) for the `windbg-decompile-ext` codebase [src/extension/decomp.def:1-7]. It bridges native WinDbg debugging engine (`dbgeng`) interfaces with the shared analysis pipeline and LLM transport layers. This page provides a high-level overview of the extension's architecture, exports, command dispatching, DML rendering, and LLM interaction components.

For comprehensive details on specific sub-components, refer to the respective child pages:
- [Extension Entrypoint and DbgEng Integration](#2.1)
- [LLM Client and Transport](#2.2)
- [Prompt Construction](#2.3)

---

## Architecture and Component Overview

The extension module is initialized when WinDbg loads `decomp.dll` and invokes its exported entrypoints [src/extension/decomp.def:1-7]. Command arguments passed to the `!decomp` extension command are parsed within `src/extension/extension.cpp`, triggering memory reads, symbol lookups, and disassembler integration using Zydis [src/extension/extension.cpp:10-83].

```mermaid
graph TD
    sub-title "Figure 1: Extension Module Architecture & Command Dispatch"
    A["User Command (!decomp)"] --> B["DecompCommand" src/extension/extension.cpp:5]
    B --> C["DebugApi Interfaces" src/extension/extension.cpp:58-68]
    C --> D["IDebugSymbols3 / IDebugDataSpaces4" src/extension/extension.cpp:64-66]
    B --> E["Prompt Construction" src/extension/extension.cpp:40]
    B --> F["llm_client.h" src/extension/extension.cpp:40]
    F --> G["DML Output Rendering" src/extension/extension.cpp:8-55]
```
Sources: `src/extension/decomp.def:1-7`, `src/extension/extension.cpp:1-68`

---

## 2.1 Extension Entrypoint and DbgEng Integration

The extension exports standard WinDbg extension entrypoints (`DebugExtensionInitialize`, `DebugExtensionUninitialize`, and `decomp=DecompCommand`) as defined in the module definition file [src/extension/decomp.def:1-7]. When invoked, `DecompCommand` initializes the `DebugApi` wrapper struct, maintaining COM pointers to `IDebugClient`, `IDebugControl`, `IDebugSymbols3`, and `IDebugDataSpaces4` [src/extension/extension.cpp:58-68]. 

These interfaces are used to inspect target memory, query PDB symbols, retrieve function boundaries, and format output using Debugger Markup Language (DML). For detailed information on command parsing logic, symbol resolution, and memory reading routines, see [Extension Entrypoint and DbgEng Integration](#2.1).

Sources: `src/extension/decomp.def:1-7`, `src/extension/extension.cpp:58-68`

---

## 2.2 LLM Client and Transport

Once instructions are decoded and analysis facts are assembled, the extension communicates with LLM providers to generate pseudo-C code. The network transport layer is implemented in `llm_client.h` and `llm_client.cpp`, utilizing WinHTTP to handle HTTP requests, JSON payloads, authentication adapters (such as ChatGPT auth files), mock providers for testing, and configurable retries and timeouts [src/extension/extension.cpp:40].

```mermaid
graph TD
    sub-title "Figure 2: LLM Client and Transport Pipeline"
    H["DecompCommand" src/extension/extension.cpp:5] --> I["llm_client.h" src/extension/extension.cpp:40]
    I --> J["WinHTTP Transport" src/extension/extension.cpp:40]
    I --> K["OpenAI-Compatible Provider" src/extension/extension.cpp:40]
    I --> L["Mock Provider / Auth Adapter" src/extension/extension.cpp:40]
```
Sources: `src/extension/extension.cpp:40`

For further details regarding HTTP session handling, response parsing, and error recovery policies, see [LLM Client and Transport](#2.2).

---

## 2.3 Prompt Construction

Prompt construction bridges raw analyzer facts with the LLM's natural language understanding space. Analyzer facts (such as control-flow regions, IR values, block value states, and type hints) are filtered, ranked by signal strength, and formatted into structured prompts. 

This process includes specialized sub-passes such as chunked multi-pass analysis for large functions and verifier feedback loops to correct syntax or logic errors generated in previous iterations [src/extension/extension.cpp:38-44].

```mermaid
graph TD
    sub-title "Figure 3: Prompt Construction & Verification Feedback"
    M["analyzer.h facts" src/extension/extension.cpp:38] --> N["Prompt Construction" src/extension/extension.cpp:40]
    N --> O["High-Signal Ranking & Spread Sampling" src/extension/extension.cpp:40]
    O --> P["verifier.h Feedback Loop" src/extension/extension.cpp:44]
    P --> Q["LLM Request Payload" src/extension/extension.cpp:40]
```
Sources: `src/extension/extension.cpp:38-44`

For deep dives into fact ranking algorithms, multi-pass chunking, and verifier integration, consult the child pages:
- [Prompt Construction](#2.3)
- [Chunked Multi-Pass Analysis](#2.3.1)
- [Verifier Feedback Loop](#2.3.2)

---

# Page: Extension Entrypoint and DbgEng Integration

# Extension Entrypoint and DbgEng Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extension/decomp.def](src/extension/decomp.def)
- [src/extension/extension.cpp](src/extension/extension.cpp)
- [third_party/dbgeng/inc/DbgModel.h](third_party/dbgeng/inc/DbgModel.h)
- [third_party/dbgeng/inc/dbgeng.h](third_party/dbgeng/inc/dbgeng.h)

</details>



The extension module (`src/extension`) acts as the WinDbg-facing interface for `windbg-decompile-ext`. It exposes the native exports required by the DbgEng engine, manages COM-based debugging interfaces (`IDebugSymbols3`, `IDebugDataSpaces4`, `IDebugControl`, etc.), handles command-line arguments passed to the `!decomp` command, reads target process memory, queries PDB symbols, and renders outputs using Debugger Markup Language (DML).

---

## Module Exports and Lifecycle

WinDbg extensions are standard Win32 DLLs that export specific entrypoints recognized by the debugger engine. The module definition file `src/extension/decomp.def` defines the exported symbols for `decomp.dll`:

* `DebugExtensionInitialize`: Called when WinDbg loads the extension DLL.
* `DebugExtensionUninitialize`: Called when the extension is unloaded or debugging session ends.
* `decomp`: Maps the user-facing command `!decomp` to the internal C++ command handler `DecompCommand`.

Sources: [src/extension/decomp.def:1-6]()

---

## DbgEng Interface Management (`DebugApi`)

To interact with the target process, symbol stores, and execution control, the extension encapsulates DbgEng COM interfaces into a unified `DebugApi` structure. 

The primary interfaces initialized and utilized by the extension include:
* `IDebugClient`: Manages client sessions and creates auxiliary objects.
* `IDebugControl` / `IDebugControl4`: Controls execution state, output callbacks, and evaluation.
* `IDebugSymbols3` / `IDebugSymbols5`: Resolves symbols, module boundaries, line numbers, and type information from PDBs.
* `IDebugDataSpaces4`: Reads and writes target virtual and physical memory.
* `IDebugRegisters2`: Accesses register states for analysis and context evaluation.

These interfaces are stored in `ComPtr` wrappers within the anonymous namespace of `src/extension/extension.cpp`.

```mermaid
graph TD
    A["WinDbg Engine"] -->|"Loads DLL"| B["DebugExtensionInitialize"]
    B --> C["DecompCommand Entrypoint"]
    C --> D["DebugApi Struct"]
    D --> E["IDebugClient"]
    D --> F["IDebugControl"]
    D --> G["IDebugSymbols3"]
    D --> H["IDebugDataSpaces4"]
    D --> I["IDebugRegisters2"]

    sub5["Sources: [src/extension/decomp.def:1-6](), [src/extension/extension.cpp:58-68]()"]
    style sub5 fill:none,stroke:none
```
Sources: [src/extension/decomp.def:1-6](), [src/extension/extension.cpp:58-68]()

---

## Command Dispatch and Argument Parsing (`DecompCommand`)

When a user executes `!decomp` inside WinDbg, the engine invokes `DecompCommand`. This function parses command-line switches, extracts target function scopes, interacts with the analysis and LLM client layers, and formats the output.

Supported switches handled during command parsing include:
* `/view:*`: Controls view modes (e.g., IR, raw assembly, evidence graph).
* `/limit:*`: Sets instruction or block limits for decompilation chunks.
* `/last:*`: Replays or inspects the last analysis artifact cache.
* `/fix:*`: Applies manual type overrides or prompt adjustments.
* `/doctor`: Runs self-diagnostic checks on the environment and LLM configuration.
* `/deobf`: Triggers OLLVM/obfuscation fact extraction routines.
* `/timeout`: Configures request timeouts for the LLM client.
* `/verbose`: Enables detailed logging to the debugger console.

Sources: [src/extension/extension.cpp:1-11659]()

---

## Memory Reads and Symbol Resolution

To build analysis facts and decode instructions, the extension bridges DbgEng memory and symbol APIs with the shared analysis library (`decomp_shared`).

### Memory Reading
Target virtual memory is accessed using `IDebugDataSpaces4::ReadVirtual`. The extension reads contiguous instruction bytes and function region boundaries into standard byte vectors (`std::vector<uint8_t>`) for consumption by Zydis and the static analyzer.

### Symbol and Type APIs
* **Symbol Lookup**: `IDebugSymbols3::GetNameByOffset` and `GetSymbolByOffset` translate instruction pointers and function entrypoints into symbol names and displacements.
* **Module Enumeration**: Determines module base addresses and size bounds to scope disassembly regions.
* **PDB Type Queries**: Queries complex data structures, field offsets, and type IDs to supply type hints to the analysis pipeline.

```mermaid
graph TD
    A["DecompCommand"] -->|"Query Symbol"| B["IDebugSymbols3"]
    A -->|"Read Memory"| C["IDebugDataSpaces4"]
    B -->|"Module & Offset"| D["SymbolLookupResult"]
    C -->|"Virtual Address Space"| E["Function Region Bytes"]
    E --> F["Zydis Decoder / Analyzer"]

    sub6["Sources: [src/extension/extension.cpp:58-96]()"]
    style sub6 fill:none,stroke:none
```
Sources: [src/extension/extension.cpp:58-96]()

---

## DML (Debugger Markup Language) Output

The extension uses DbgEng's DML capabilities to render rich, interactive text in the WinDbg console. 

Key features of the DML output generator:
* **Syntax Highlighting**: Translates pseudo-tokens (`decomp::PseudoToken`) into color-coded DML tags (keywords, types, variables, comments).
* **Interactive Links**: Generates clickable command links (`<exec cmd="!decomp ...">`) allowing users to jump to specific functions, view raw blocks, or trigger re-analysis directly from the WinDbg UI.
* **Error and Doctor Reporting**: Formats diagnostic errors and verifier feedback clearly within the debugger window.

Sources: [src/extension/extension.cpp:1-11659]()

---

# Page: LLM Client and Transport

# LLM Client and Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decomp/llm_client.h](include/decomp/llm_client.h)
- [src/extension/llm_client.cpp](src/extension/llm_client.cpp)

</details>



## Purpose and Scope

The LLM Client and Transport component (`include/decomp/llm_client.h` and `src/extension/llm_client.cpp`) manages communication between the WinDbg extension and Large Language Model (LLM) backends. It handles configuration parsing, provider selection (including OpenAI-compatible endpoints and ChatGPT subscription/auth-file adapters), low-level HTTP transport via WinHTTP, chunked multi-pass request planning, retry logic, token pressure management, and response grounding. 

Sources: `include/decomp/llm_client.h:1-114`, `src/extension/llm_client.cpp:1-255`

---

## Configuration and Provider Architecture

The client configuration is governed by `LlmClientConfig`, which specifies connection properties, provider names, model parameters, timeouts, token budgets, and highlight preferences (`include/decomp/llm_client.h:34-56`). 

The configuration loading routine (`LoadLlmClientConfig`) resolves paths, environment variables, and parses JSON settings files (`include/decomp/llm_client.h:65-68`). Supported provider types include OpenAI-compatible endpoints and ChatGPT backends (`src/extension/llm_client.cpp:38-44`).

```mermaid
graph TD
    UserConfig["User Configuration File decomp.llm.json"] --> LoadCfg["LoadLlmClientConfig(LlmClientConfig&, std::string&, bool)"]
    EnvVars["Environment Variables"] --> LoadCfg
    LoadCfg --> ValidCfg["LlmClientConfig Object"]
    ValidCfg --> ProvCheck["IsChatGptProvider(const LlmClientConfig&)"]
    ProvCheck -->|True| ChatGptAdapter["ChatGPT Auth-File Adapter"]
    ProvCheck -->|False| OpenAiAdapter["OpenAI-Compatible Provider"]
```
Sources: `include/decomp/llm_client.h:34-68`, `src/extension/llm_client.cpp:38-216`

---

## WinHTTP Request Pipeline and Transport

Transport execution utilizes the Win32 WinHTTP API (`src/extension/llm_client.cpp:8`). The `AnalyzeWithLlm` function orchestrates request payload generation, WinHTTP session initialization, header configuration, timeout enforcement, and response parsing (`include/decomp/llm_client.h:78-82`).

```mermaid
graph TD
    Req["AnalyzeRequest"] --> PrepPayload["BuildDebugPromptDump / Protocol Serialization"]
    PrepPayload --> WinOpen["WinHttpOpen / WinHttpConnect"]
    WinOpen --> WinReq["WinHttpOpenRequest / WinHttpSendRequest"]
    WinReq --> ReadResp["WinHttpReadData"]
    ReadResp --> ParseResp["AnalyzeResponse Parsing"]
    ParseResp --> ErrCheck["DebugIsProviderTokenPressureError"]
    ErrCheck -->|Token Pressure| AdjustBudget["DebugChooseTokenPressureCompletionBudget"]
    AdjustBudget --> WinReq
```
Sources: `include/decomp/llm_client.h:78-106`, `src/extension/llm_client.cpp:8`

---

## Chunk Planning and Execution

When decompilation targets exceed single-pass instruction or block thresholds, the module constructs a chunk plan via `SummarizeLlmChunkPlan` (`include/decomp/llm_client.h:74-76`). Trigger thresholds such as `ChunkTriggerInstructions` and `ChunkTriggerBlocks` govern when chunked execution is activated (`include/decomp/llm_client.h:45-46`).

Sources: `include/decomp/llm_client.h:44-50`, `include/decomp/llm_client.h:58-76`

---

## Debug Prompts, Policies, and Grounding

The client provides extensive introspection and debug dump utilities (`include/decomp/llm_client.h:84-92`) to inspect prompt construction across single-pass, first-chunk, merge, and verifier-feedback scenarios. Output policies and grounding filters are applied post-response to ensure semantic consistency with the binary analysis facts (`include/decomp/llm_client.h:107-113`).

Sources: `include/decomp/llm_client.h:84-113`

---

# Page: Prompt Construction

# Prompt Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decomp/llm_prompt_facts.h](include/decomp/llm_prompt_facts.h)
- [src/extension/llm_prompt_facts.cpp](src/extension/llm_prompt_facts.cpp)

</details>



## Purpose and Scope

The prompt construction module is responsible for transforming raw analyzer facts (`AnalysisFacts`) into structured JSON payloads and skeleton pseudo-C code suitable for LLM consumption. Implemented primarily across `include/decomp/llm_prompt_facts.h` and `src/extension/llm_prompt_facts.cpp`, this component handles high-signal ranking, spread sampling, and size constraint enforcement to keep prompts within model token limits while retaining critical control-flow, type hints, and obfuscation facts.

For detailed information on chunking strategies or verifier feedback loops, refer to the child pages:
- [Chunked Multi-Pass Analysis](#2.3.1)
- [Verifier Feedback Loop](#2.3.2)

Sources: `include/decomp/llm_prompt_facts.h:1-75`(), `src/extension/llm_prompt_facts.cpp:1-37`()

---

## Core Prompt Assembly Pipeline

The prompt assembly engine extracts parameters, constructs function skeletons, and serializes various analyzer insights (such as blocks, IR values, type hints, and memory accesses) into bounded JSON structures. 

Parameter estimation and skeleton generation are handled by functions like `BuildAnalyzerSkeletonParams` and `BuildAnalyzerSkeletonPseudoC`, which inspect PDB metadata or register usage patterns when debug symbols are absent.

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub6["Natural Language Space"]
    
    sub5 --> A[AnalyzeRequest] --> B[BuildAnalyzerSkeletonParams]
    sub5 --> C[BuildAnalyzerSkeletonPseudoC]
    sub5 --> D[BuildChunkGlobalFactsJson]
    
    B --> E["TypedNameConfidence Vector"]
    C --> F["Skeleton Pseudo-C String"]
    D --> G["JSON Fact Payloads"]
    
    E --> H["LLM Request Prompt"]
    F --> H
    G --> H
    
    H --> sub6
```

Sources: `include/decomp/llm_prompt_facts.h:76-147`(), `src/extension/llm_prompt_facts.cpp:39-224`()

---

## High-Signal Ranking and Spread Sampling

To prevent token overflows when analyzing large functions, prompt construction enforces strict limits using predefined constants. Selection predicates (e.g., `IsPromptBlockSelected`, `IsPromptSiteSelected`, `IsPromptSemanticEdgeSelected`) filter and prioritize high-confidence items across blocks, obfuscation dispatchers, and opaque predicates.

```mermaid
graph TD
    sub7["Code Entity Space"]
    sub8["Natural Language Space"]
    
    sub7 --> I[AnalysisFacts] --> J[Selection Predicates]
    
    J --> K["IsPromptBlockSelected"]
    J --> L["IsPromptSiteSelected"]
    J --> M["IsPromptSemanticEdgeSelected"]
    
    K --> N["High-Signal Filtering"]
    L --> N
    M --> N
    
    N --> O["Bounded JSON / Text Arrays"]
    O --> sub8
```

Key constants defined in `include/decomp/llm_prompt_facts.h:15-74`() govern these constraints:
- `kPromptRegionLimit`: Maximum regions included (`8`)
- `kPromptBlockLimit`: Maximum basic blocks included (`48`)
- `kPromptFactLimit`: Maximum general facts included (`32`)
- `kPromptEvidenceNodeLimit` and `kPromptEvidenceEdgeLimit`: Limits for evidence graph elements (`64` and `96`)

Sources: `include/decomp/llm_prompt_facts.h:15-74`(), `src/extension/llm_prompt_facts.cpp:81-224`()

---

## Related Documentation

- [Chunked Multi-Pass Analysis](#2.3.1)
- [Verifier Feedback Loop](#2.3.2)

Sources: `include/decomp/llm_prompt_facts.h:1-147`()

---

# Page: Chunked Multi-Pass Analysis

# Chunked Multi-Pass Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp.llm.json.example](decomp.llm.json.example)
- [src/extension/llm_chunk_prompt_facts.cpp](src/extension/llm_chunk_prompt_facts.cpp)
- [src/extension/llm_chunk_prompt_facts.h](src/extension/llm_chunk_prompt_facts.h)

</details>



## Purpose and Scope

When analyzing large or complex functions that exceed standard LLM context or token output limits, `windbg-decompile-ext` activates a chunked multi-pass analysis pipeline. This mechanism breaks down the control flow graph (CFG) of a function into overlapping basic block chunks, queries the LLM independently for each chunk, and synthesizes the results via a final merge pass. 

The implementation resides primarily in `src/extension/llm_chunk_prompt_facts.cpp` and `src/extension/llm_chunk_prompt_facts.h`, governed by thresholds defined in configuration files like `decomp.llm.json.example`.

Sources: `src/extension/llm_chunk_prompt_facts.h`, `src/extension/llm_chunk_prompt_facts.cpp`, `decomp.llm.json.example`

---

## Chunk Triggers and Configuration Limits

The extension decides whether to engage the chunked analyzer based on configuration options and function complexity metrics (instruction count and basic block count). 

Configuration parameters defined in `decomp.llm.json.example` dictate these boundaries:
- `force_chunked`: Explicit override to force chunking regardless of size [`decomp.llm.json.example:8-8`]().
- `chunk_trigger_instructions`: Instruction count threshold that triggers chunking [`decomp.llm.json.example:9-9`]().
- `chunk_trigger_blocks`: Basic block count threshold that triggers chunking [`decomp.llm.json.example:10-10`]().
- `chunk_block_limit`: Maximum number of basic blocks assigned to a single chunk plan [`decomp.llm.json.example:11-11`]().
- `chunk_count_limit`: Maximum number of chunks allowed per function [`decomp.llm.json.example:12-12`]().
- `chunk_completion_tokens` and `merge_completion_tokens`: Token allocation limits for per-chunk and merge completions [`decomp.llm.json.example:13-14`]().
- `kChunkOverlapBlocks`: Fixed overlap size (`2` blocks) between adjacent chunks to maintain context across boundaries [`src/extension/llm_chunk_prompt_facts.h:12-12`]().

Sources: `decomp.llm.json.example`, `src/extension/llm_chunk_prompt_facts.h`

---

## Chunk Planning and Data Flow

Before prompt generation, the analyzer partitions the function's basic blocks into a sequence of `ChunkPlan` objects. Each plan tracks its slot index, total chunks, and assigned block indices [`src/extension/llm_chunk_prompt_facts.h:22-28`]().

```mermaid
graph TD
    AnalyzeRequest["AnalyzeRequest"] --> CheckLimits{"Exceeds Triggers?"}
    CheckLimits -- Yes --> ChunkPlanner["Chunk Planner"]
    ChunkPlanner --> Plan1["ChunkPlan Slot 0"]
    ChunkPlanner --> Plan2["ChunkPlan Slot 1 (with kChunkOverlapBlocks)"]
    Plan1 --> BuildChunkFacts["BuildChunkFactsJson"]
    Plan2 --> BuildChunkFacts
    BuildChunkFacts --> LLMPerChunk["Per-Chunk LLM Prompt"]
    LLMPerChunk --> ChunkAnalysis["ChunkAnalysis Structs"]
    ChunkAnalysis --> MergePass["BuildMergeFactsJson"]
```
*Figure 1: Chunk Planning and Per-Chunk Data Flow (Code Entity Space)*

Sources: `src/extension/llm_chunk_prompt_facts.h`, `src/extension/llm_chunk_prompt_facts.cpp`

---

## Per-Chunk Prompt Construction

For each individual chunk plan, `BuildChunkFactsJson` builds a dedicated JSON payload containing serialized facts relevant to that subset of instructions and blocks [`src/extension/llm_chunk_prompt_facts.h:64-66`]().

Key helper functions involved in per-chunk preparation include:
- `CollectInstructionsForBlocks()`: Gathers all disassembly instructions corresponding to a set of block indices [`src/extension/llm_chunk_prompt_facts.cpp:61-92`]().
- `FindMiddleInterestingInstructionIndex()`: Locates focal points such as calls, conditional branches, or memory dereferences near the middle of a chunk window [`src/extension/llm_chunk_prompt_facts.cpp:94-131`]().
- `BuildInstructionWindowFromPointers()`: Generates limited instruction sliding windows using `kPromptInstructionWindowLimit` [`src/extension/llm_chunk_prompt_facts.cpp:133-197`]().
- `BuildChunkAnalyzerSkeletonPseudoC()`: Constructs a partial pseudo-C function shell (`_chunk`) to guide the LLM on state preservation and cross-chunk references [`src/extension/llm_chunk_prompt_facts.cpp:199-233`]().

Sources: `src/extension/llm_chunk_prompt_facts.h`, `src/extension/llm_chunk_prompt_facts.cpp`

---

## Merge Pass and Policy Enforcement

Once all individual chunks are processed into `ChunkAnalysis` results, the merge pass combines them into a cohesive final output [`src/extension/llm_chunk_prompt_facts.h:30-41`]().

```mermaid
graph TD
    ChunkAnalyses["std::vector<ChunkAnalysis>"] --> BuildMerge["BuildMergeFactsJson"]
    BuildMerge --> MergePrompt["Merge LLM Prompt"]
    MergePrompt --> MergeResponse["Synthesized Pseudo-C Output"]
    MergeResponse --> PostPolicy["BuildMergeOutputPostPolicy"]
    PostPolicy --> PolicyCheck["MergeOutputPostPolicy Validation"]
    PolicyCheck --> ApplyPolicy["ApplyMergeOutputPostPolicy"]
    ApplyPolicy --> FinalResponse["Final AnalyzeResponse"]
```
*Figure 2: Merge Pass Architecture and Policy Pipeline (Code Entity Space)*

### Merge Policies and Post-Processing

The merge pass enforces structural and confidence guarantees via policy structures defined in `src/extension/llm_chunk_prompt_facts.h`:
- `MergeConfidencePolicy`: Establishes a `RecommendedConfidenceCeiling` (e.g., `0.90`) along with `CeilingReasons` when coverage gaps or uncertainties exist [`src/extension/llm_chunk_prompt_facts.h:43-47`]().
- `MergeAcceptancePolicy`: Evaluates blocking issues, coverage statements, and evidence rewrites [`src/extension/llm_chunk_prompt_facts.h:49-55`]().
- `MergeOutputPostPolicy`: Combines confidence and acceptance policies to modulate the final response [`src/extension/llm_chunk_prompt_facts.h:57-62`]().
- `ApplyMergeOutputPostPolicy()`: Mutates the `AnalyzeResponse` to enforce policy ceilings and attach review requirements [`src/extension/llm_chunk_prompt_facts.h:78-80`]().
- Coverage tracking helpers (`BuildMergeCoveredBlockIndexSet`, `CountValidMergeCoveredBlocks`, `CountMergeUncoveredBlocks`) ensure that all basic blocks in the original request are properly accounted for across the chunk plans [`src/extension/llm_chunk_prompt_facts.cpp:20-60`]().

Sources: `src/extension/llm_chunk_prompt_facts.h`, `src/extension/llm_chunk_prompt_facts.cpp`

---

# Page: Verifier Feedback Loop

# Verifier Feedback Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decomp/llm_verifier_feedback.h](include/decomp/llm_verifier_feedback.h)
- [src/extension/llm_verifier_feedback.cpp](src/extension/llm_verifier_feedback.cpp)

</details>



## Purpose and Scope

The Verifier Feedback Loop subsystem is responsible for translating quality and semantic validation failures—identified by the pseudo-C verifier (`VerifyReport`)—into actionable correction prompts for subsequent LLM generation attempts. When the generated pseudo-C contains errors, ungrounded control-flow claims, missing arguments, or dataflow anomalies, this component constructs a targeted retry feedback prompt (`BuildVerifierFeedbackPrompt`) and decides whether another iteration is warranted based on issue severity and count.

Sources: [include/decomp/llm_verifier_feedback.h:1-16](), [src/extension/llm_verifier_feedback.cpp:1-177]()

---

## Core API and Functions

The module exports a concise set of functions defined in `include/decomp/llm_verifier_feedback.h` and implemented in `src/extension/llm_verifier_feedback.cpp`:

* `decomp::CountHardVerifierIssues(const VerifyReport& report)`: Evaluates a verification report and returns the total number of issues classified as errors (`severity == "error"`).
* `decomp::ShouldRetryWithVerifierFeedback(const VerifyReport& report)`: Determines whether the number and nature of verification issues justify an automatic retry pass.
* `decomp::ShouldAcceptVerifierFeedbackRetry(const VerifyReport& originalReport, const VerifyReport& retryReport)`: Compares the verification results of an original attempt versus a retry attempt to decide if progress was made.
* `decomp::std::string BuildVerifierFeedbackPrompt(const VerifyReport& report)`: Iterates through verification issues, maps them against known correction rules, and aggregates structured hint directives into a retry prompt string.

Sources: [include/decomp/llm_verifier_feedback.h:10-15](), [src/extension/llm_verifier_feedback.cpp:165-185]()

---

## Verifier Issue Correction Rules

The feedback generator relies on a rule-matching engine (`VerifierIssueCorrectionRule`) that groups specific verification issue error/warning codes into targeted semantic correction hints [src/extension/llm_verifier_feedback.h:1-16](), [src/extension/llm_verifier_feedback.cpp:13-147]().

```mermaid
graph TD
    A["VerifyReport"] --> B["CountHardVerifierIssues"]
    A --> C["BuildVerifierFeedbackPrompt"]
    C --> D["VerifierIssueCorrectionRule Matcher"]
    D --> E["obfuscation.* Rules"]
    D --> F["control_flow.* Rules"]
    D --> G["call.* / identifier.* Rules"]
    E --> H["BuildVerifierIssueCorrectionHint"]
    F --> H
    G --> H
    H --> I["Retry Prompt Content"]

    subCodes["Code Entity Space: decomp::BuildVerifierFeedbackPrompt"]
    style subCodes fill:none,stroke:none
```
*Sources: [include/decomp/llm_verifier_feedback.h:10-15](), [src/extension/llm_verifier_feedback.cpp:13-163]()*

### Rule Categories and Mappings

1. **Obfuscation Rules**: Catches ungrounded dead edges (`obfuscation.dead_edge_claim_without_opaque_predicate`, `obfuscation.dead_edge_claim_without_matching_evidence`, `obfuscation.dead_edge_rendered_as_live`), substitution errors, and raw dispatcher loops without uncertainty [src/extension/llm_verifier_feedback.cpp:37-64]().
2. **Control Flow Rules**: Detects invented control-flow edges (`control_flow.edge_claim_without_evidence`), loops missing back-edges (`control_flow.loop_without_back_edge`), and ungrounded switch cases [src/extension/llm_verifier_feedback.cpp:67-91]().
3. **Branch and Evidence Rules**: Flags branch structures missing normalization evidence and low coverage indicators (`evidence.missing_for_high_confidence`, `evidence_graph.missing`) [src/extension/llm_verifier_feedback.cpp:93-118]().
4. **Dataflow and Call Signatures**: Addresses unconverged value states, omitted or excess call arguments (`call.arguments_omitted`, `call.arguments_excess`), and undefined result placeholders (`identifier.undefined_result_placeholder`) [src/extension/llm_verifier_feedback.cpp:120-146]().

Sources: [src/extension/llm_verifier_feedback.cpp:35-147]()

---

## Feedback Loop Architecture

The feedback loop integrates between analysis generation passes and transport execution, acting as a quality gate that feeds structured diagnostics back into the model context.

```mermaid
graph TD
    subgraph "Natural Language & LLM Space"
        LLM["LLM Client Transport"] -->| "Generates Pseudo-C" | Output["Raw Pseudo-C Output"]
    end

    subgraph "Code Entity Space: Analysis & Verification"
        Output --> Verifier["decomp::Verifier (verifier.h)"]
        Verifier --> Report["decomp::VerifyReport"]
        Report --> CountCheck["decomp::CountHardVerifierIssues"]
        CountCheck --> RetryEval{"decomp::ShouldRetryWithVerifierFeedback"}
        
        RetryEval -->| "True" | FeedbackBuilder["decomp::BuildVerifierFeedbackPrompt"]
        FeedbackBuilder -->| "Appends Hints" | NextPrompt["Next Chunk / Retry Prompt"]
        NextPrompt --> LLM
    end

    style LLM fill:none,stroke:none
    style Verifier fill:none,stroke:none
```
*Sources: [include/decomp/llm_verifier_feedback.h:10-15](), [src/extension/llm_verifier_feedback.cpp:1-177]()*

---

## Fallback and Wildcard Matching

If an issue code does not match any explicit `VerifierIssueCorrectionRule` entry, the module checks for prefix matches. For instance, any issue code starting with `obfuscation.` invokes a generalized heuristic warning [src/extension/llm_verifier_feedback.cpp:157-160]():

```cpp
if (StartsWithInsensitive(issue.Code, "obfuscation."))
{
    return "Revise the obfuscation claim using only grounded obfuscation and semantic_control_flow facts, or lower confidence and move the claim to uncertainties.";
}
```

If no rules or prefixes match, an empty string is returned, omitting that specific issue from the feedback prompt while still allowing other valid hints to guide the retry attempt [src/extension/llm_verifier_feedback.cpp:162-163]().

Sources: [src/extension/llm_verifier_feedback.cpp:157-163]()

---

# Page: Shared Analysis Library (decomp_shared)

# Shared Analysis Library (decomp_shared)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decomp/analyzer.h](include/decomp/analyzer.h)
- [include/decomp/json.h](include/decomp/json.h)
- [include/decomp/protocol.h](include/decomp/protocol.h)
- [include/decomp/verifier.h](include/decomp/verifier.h)

</details>



The `decomp_shared` static library is the core analysis engine of `windbg-decompile-ext`. It provides architecture-agnostic and target-independent facilities for binary analysis, control-flow graph (CFG) reconstruction, static analysis state tracking, protocol serialization, a lightweight JSON implementation, and pseudo-C code verification. By encapsulating these routines into a standalone library, both the extension module and offline snapshot tests can share identical analytical logic.

For details on individual sub-systems, see the child pages:
- [Analyzer and AnalysisFacts](#3.1)
- [Verifier](#3.2)
- [Protocol, JSON and Pseudo-Token Utilities](#3.3)

---

## 3.1 Analyzer and AnalysisFacts

The analyzer component is responsible for transforming raw assembly bytes, disassembler output, and debugging context into a rich, structured intermediate representation known as `AnalysisFacts`. The primary entrypoint for this pipeline is `BuildAnalysisFacts`, which coordinates function range recovery, control-flow graph construction, SSA-lite value state propagation, ABI fact extraction, type hinting, and obfuscation detection [include/decomp/analyzer.h:11-20]().

Derived facts and graph structures are managed via helper functions such as `RefreshDerivedAnalysisFacts`, `RefreshEvidenceGraph`, and `ApplyRecoveredSwitchTargets` [include/decomp/analyzer.h:22-24](). Hashing utilities like `ComputeSha256Hex` are also provided for artifact caching [include/decomp/analyzer.h:26-26]().

```mermaid
graph TD
    sub0["Raw Inputs"] --> sub1["decomp::BuildAnalysisFacts"]
    sub1 --> sub2["include/decomp/analyzer.h:11"]
    sub2 --> sub3["AnalysisFacts"]
    sub3 --> sub4["decomp::RefreshDerivedAnalysisFacts"]
    sub3 --> sub5["decomp::RefreshEvidenceGraph"]
    sub3 --> sub6["decomp::ApplyRecoveredSwitchTargets"]
```
*Figure 1: Analyzer pipeline architecture linking high-level analysis tasks to code entities.*

For deep technical details on the analysis pipeline, structures, and evidence graphs, refer to [Analyzer and AnalysisFacts](#3.1).

Sources: `include/decomp/analyzer.h`

---

## 3.2 Verifier

The verifier component validates the pseudo-C code generated by the LLM against the ground-truth binary and static analysis facts. Exposed through `VerifyResponse` and `BuildSuggestedFixes`, the verifier checks for correctness issues such as invalid branch targets, incorrect call arity, use-before-def variables, dead stores, unhandled return paths, and missing evidence grounding [include/decomp/verifier.h:9-12]().

```mermaid
graph TD
    sub0["AnalyzeResponse"] --> sub1["decomp::VerifyResponse"]
    sub1 --> sub2["include/decomp/verifier.h:9"]
    sub2 --> sub3["VerifyReport"]
    sub3 --> sub4["decomp::BuildSuggestedFixes"]
    sub4 --> sub5["include/decomp/verifier.h:10"]
    sub5 --> sub6["SuggestedFix"]
```
*Figure 2: Verifier workflow bridging response validation to suggested fix generation.*

For information on verification rules, confidence scoring, and feedback loops, see [Verifier](#3.2).

Sources: `include/decomp/verifier.h`

---

## 3.3 Protocol, JSON and Pseudo-Token Utilities

To communicate with language models and handle internal configurations, `decomp_shared` implements a robust serialization and parsing layer. This includes request/response protocol serializers (`SerializeAnalyzeRequest`, `ParseAnalyzeRequest`, etc.) [include/decomp/protocol.h:10-15](), a self-contained DOM-style JSON parser and serializer (`JsonValue`, `ParseJson`, `SerializeJson`) [include/decomp/json.h:10-70](), pseudo-token lexing helpers for syntax highlighting, and string utility helpers.

```mermaid
graph TD
    sub0["Protocol Structs"] --> sub1["decomp::SerializeAnalyzeRequest"]
    sub1 --> sub2["include/decomp/protocol.h:10"]
    sub2 --> sub3["decomp::JsonValue"]
    sub3 --> sub4["include/decomp/json.h:10"]
    sub4 --> sub5["decomp::ParseJson"]
    sub5 --> sub6["include/decomp/json.h:68"]
```
*Relationship between protocol structures, JSON serialization, and the `JsonValue` parser.*

For complete documentation on JSON parsing, wire protocol specifications, and pseudo-token lexing, consult [Protocol, JSON and Pseudo-Token Utilities](#3.3).

Sources: `include/decomp/json.h`, `include/decomp/protocol.h`

---

# Page: Analyzer and AnalysisFacts

# Analyzer and AnalysisFacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [include/decomp/analyzer.h](include/decomp/analyzer.h)
- [src/shared/analyzer.cpp](src/shared/analyzer.cpp)

</details>



## Purpose and Scope

The Analyzer component within the `decomp_shared` library is responsible for extracting structured semantic facts from raw disassembled x64 instructions and binary module metadata before any LLM interaction occurs [ROADMAP.md:34](). By executing deterministic static analysis, the extension maximizes the accuracy of control-flow, register tracking, ABI conventions, type hints, and obfuscation patterns.

The primary entry point for this phase is `BuildAnalysisFacts`, declared in `include/decomp/analyzer.h` [include/decomp/analyzer.h:11-20]() and implemented in `src/shared/analyzer.cpp` [src/shared/analyzer.cpp:1-27](). Subsequent helper routines (`RefreshDerivedAnalysisFacts`, `RefreshEvidenceGraph`, and `ApplyRecoveredSwitchTargets`) refine these facts into a cohesive graph structure [include/decomp/analyzer.h:22-24]().

This page serves as a high-level parent overview of the analysis pipeline. For detailed descriptions of data structures, refer to [Core Data Types](#3.1.1), and for control-flow graphs and evidence mapping, refer to [Evidence Graph and Control-Flow Regions](#3.1.2).

Sources: `include/decomp/analyzer.h`, `src/shared/analyzer.cpp`, `ROADMAP.md`

---

## 1. The `BuildAnalysisFacts` Pipeline

The static analysis pipeline takes raw inputs—such as raw instruction bytes, disassembled Zydis instructions, function region boundaries, and WinDbg debug session context—and constructs a comprehensive `AnalysisFacts` structure. 

The pipeline proceeds in several ordered phases:
1. **Instruction & Block Parsing**: Groups instructions into basic blocks and identifies branch targets and fall-throughs.
2. **IR Value & SSA-Like Tracking**: Extracts intermediate representation value facts, copy/constant canonicalization, and dead-definition hints [ROADMAP.md:21]().
3. **Control-Flow Region Recovery**: Discovers natural loops, `if/else` conditionals, and switch dispatchers using dominator trees [ROADMAP.md:22]().
4. **ABI & Idiom Analysis**: Identifies shadow/home slots, stack pointer deltas, prolog/epilog sequences, tail-calls, and SIMD/floating-point vector zero idioms [ROADMAP.md:23-24]().
5. **Obfuscation Detection**: Flags OLLVM-style control-flow flattening, opaque predicates, and substitution patterns when present [ROADMAP.md:27]().
6. **Evidence Graph Refresh & Switch Target Recovery**: Links all isolated facts into a unified graph and resolves indirect/virtual call targets and switch jump tables [ROADMAP.md:46]().

```mermaid
graph TD
    A["RawInputs: bytes, regions, rawInstructions"] --> B["BuildAnalysisFacts"]
    B --> C["BasicBlock&CFGConstruction"]
    C --> D["IRValues&BlockValueStates"]
    D --> E["ABIFacts&TypeHints"]
    E --> F["RefreshDerivedAnalysisFacts"]
    F --> G["RefreshEvidenceGraph"]
    G --> H["ApplyRecoveredSwitchTargets"]
    H --> I["AnalysisFactsOutput"]

    sub-sections
    classDef default fill:#none,stroke:#333,stroke-width:1px;
    style A fill:#none,stroke:#333,stroke-width:1px;
    style B fill:#none,stroke:#333,stroke-width:1px;
    style I fill:#none,stroke:#333,stroke-width:1px;
```

Sources: `include/decomp/analyzer.h`, `src/shared/analyzer.cpp`, `ROADMAP.md`

---

## 2. Function Ranges, CFG, and Control-Flow Regions

Function range recovery scans the module's symbol entries and executable sections to determine valid instruction boundaries (`FunctionRegion`). The analyzer builds a Control Flow Graph (CFG) where nodes represent basic blocks and edges represent conditional, unconditional, or indirect branches.

Dominator tree calculations are subsequently applied over the CFG to identify high-level control-flow structures such as natural loops, conditional branches, and switch statements. For an in-depth breakdown of block relationships, dominator analysis, and DML grounding, see [Evidence Graph and Control-Flow Regions](#3.1.2).

Sources: `include/decomp/analyzer.h`, `src/shared/analyzer.cpp`, `ROADMAP.md`

---

## 3. IR Values, Block Value States, and Reaching Definitions

To bridge raw assembly registers and high-level variables, the analyzer builds SSA-like IR value facts (`ir_values`) and tracks live-in and live-out reaching definitions per basic block (`block_value_states`) [ROADMAP.md:21,63](). 

This tracking connects memory accesses, stack slot modifications, and register renames across basic block boundaries. It enables the verifier and prompt builder to detect dead stores, stale stack arguments, partial register writes, and use-before-def anomalies [ROADMAP.md:62]().

Sources: `include/decomp/analyzer.h`, `src/shared/analyzer.cpp`, `ROADMAP.md`

---

## 4. ABI Facts, Type Hints, and Idioms

The analyzer evaluates x64 Application Binary Interface (ABI) conventions to record stack adjustments, shadow space usage, prolog/epilog bounds, and tail-call conditions [ROADMAP.md:23](). 

Furthermore, it integrates PDB symbol information (when available) to extract parameter names, local variable types, field offsets, and enum definitions [ROADMAP.md:26](). Heuristic pattern matchers also recognize common idioms—such as vector zero-initialization sequences—to prevent false-positive semantic interpretations [ROADMAP.md:24]().

Sources: `include/decomp/analyzer.h`, `src/shared/analyzer.cpp`, `ROADMAP.md`

---

## 5. Obfuscation Facts and Deobfuscation Readiness

When dealing with hardened binaries, the analyzer scans for OLLVM-style obfuscation patterns, including control-flow flattening state variables, bogus control flow blocks with opaque predicates, and instruction substitutions [ROADMAP.md:27](). 

Controlled via the `/deobf:on|off` command switch, these facts guide the rewrite and prompt generation phases to attempt semantic deobfuscation before prompting the LLM [ROADMAP.md:28]().

Sources: `include/decomp/analyzer.h`, `src/shared/analyzer.cpp`, `ROADMAP.md`

---

## 6. Evidence Graph and Switch Target Recovery

To ensure that disparate facts do not remain isolated, `RefreshEvidenceGraph` establishes a unified graph where instructions, basic blocks, IR values, memory accesses, ABI facts, and call targets become interconnected nodes and edges [ROADMAP.md:46](). 

Additionally, `ApplyRecoveredSwitchTargets` parses jump tables and compare-trees to recover switch targets and associate them with their respective basic blocks [ROADMAP.md:19,25](). For further details on graph provenance, confidence scoring, and control-flow structuring, consult [Evidence Graph and Control-Flow Regions](#3.1.2).

```mermaid
graph TD
    sub-sections["Code Entity Space Mapping"]
    BuildAnalysisFacts["BuildAnalysisFacts"] --> RefreshDerivedAnalysisFacts["RefreshDerivedAnalysisFacts"]
    RefreshDerivedAnalysisFacts --> RefreshEvidenceGraph["RefreshEvidenceGraph"]
    RefreshEvidenceGraph --> ApplyRecoveredSwitchTargets["ApplyRecoveredSwitchTargets"]
    ApplyRecoveredSwitchTargets --> AnalysisFacts["AnalysisFacts Structure"]

    style BuildAnalysisFacts fill:#none,stroke:#333,stroke-width:1px;
    style RefreshDerivedAnalysisFacts fill:#none,stroke:#333,stroke-width:1px;
    style RefreshEvidenceGraph fill:#none,stroke:#333,stroke-width:1px;
    style ApplyRecoveredSwitchTargets fill:#none,stroke:#333,stroke-width:1px;
    style AnalysisFacts fill:#none,stroke:#333,stroke-width:1px;
```

Sources: `include/decomp/analyzer.h`, `src/shared/analyzer.cpp`, `ROADMAP.md`

---

## 7. Core Data Types Overview

All facts generated by the analyzer populate structured containers defined in `types.h`. These include module metadata (`ModuleInfo`), configuration options (`DecompOptions`), function ranges (`FunctionRegion`), instruction representations (`DisassembledInstruction`), and call target information (`CallTargetInfo`).

For a comprehensive specification of these underlying data structures and record types, see [Core Data Types](#3.1.1).

Sources: `include/decomp/analyzer.h`, `ROADMAP.md`

---

# Page: Core Data Types

# Core Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decomp/analyzer.h](include/decomp/analyzer.h)
- [include/decomp/types.h](include/decomp/types.h)

</details>



This page details the foundational data structures and enums defined in `include/decomp/types.h` and utilized throughout the `decomp_shared` analysis pipeline and extension module. These structures represent session contexts, disassembly artifacts, control-flow constructs, intermediate representation (IR) values, and recovered semantic facts used to feed the LLM prompt and verification engines.

---

## 1. Session Context and Configuration Structures

The analysis engine requires configuration flags, module layout boundaries, and session metadata to drive memory reads and symbol resolution.

*   `DebugSessionKind`: Distinguishes whether the target debugging context is live user-mode, live kernel-mode, or unknown (`[include/decomp/types.h:9-14]()`).
*   `AnalysisMode`: Specifies whether analysis operates on live memory or a static file image (`[include/decomp/types.h:16-20]()`).
*   `DecompOptions`: Comprehensive configuration structure housing output format flags (`JsonOutput`, `BriefOutput`, `ExplainOutput`, etc.), execution parameters (`TimeoutMs`, `MaxInstructions`), and string override vectors (`NoReturnOverrides`, `TypeOverrides`, `FieldOverrides`, `RenameOverrides`) (`[include/decomp/types.h:22-53]()`).
*   `ModuleInfo`: Captures PE header details including `ImageName`, `ModuleName`, base address (`Base`), image size (`Size`), and symbol types (`[include/decomp/types.h:61-69]()`).
*   `FunctionRegion`: Represents contiguous memory boundaries (`Start` and `End`) for a target function being analyzed (`[include/decomp/types.h:55-59]()`).

```
Sources: [include/decomp/types.h:9-69]()
```

---

## 2. Disassembly and Instruction Structures

Low-level instruction decoding relies on Zydis wrappers that populate instruction streams and basic block boundaries.

*   `DisassembledInstruction`: Encapsulates a decoded machine instruction including its address range (`Address`, `EndAddress`), raw text representations (`Text`, `Mnemonic`, `OperandText`), and instruction classification flags (`IsConditionalBranch`, `IsUnconditionalBranch`, `IsCall`, `IsReturn`, `IsIndirect`, `BranchTarget`) (`[include/decomp/types.h:90-105]()`).
*   `BasicBlock`: Defines a basic block node in the control-flow graph (CFG) via an identifier (`Id`), address range (`StartAddress`, `EndAddress`), contained instruction addresses (`InstructionAddresses`), successor block identifiers (`Successors`), and terminal status (`HasTerminal`) (`[include/decomp/types.h:107-115]()`).
*   `MemoryAccess`: Records memory operand attributes such as displacement, base/index registers, width bits, RIP-relative status, stack frame relativity, and stack pointer deltas (`[include/decomp/types.h:140-158]()`).

```cpp
struct DisassembledInstruction
{
    uint64_t Address = 0;
    uint64_t EndAddress = 0;
    std::string Text;
    std::string Mnemonic;
    std::string OperandText;
    bool IsConditionalBranch = false;
    bool IsUnconditionalBranch = false;
    bool IsCall = false;
    bool IsReturn = false;
    uint64_t BranchTarget = 0;
    bool HasBranchTarget = false;
};
```

```
Sources: [include/decomp/types.h:90-115](), [include/decomp/types.h:140-158]()
```

---

## 3. Intermediate Representation (IR) and Value States

The analyzer builds an SSA-lite intermediate representation to track variable lifetimes, reaching definitions, and expression merges across basic blocks.

*   `IrValue`: Represents an intermediate value assignment inside a block, capturing its definition site (`DefSite`), target register/variable, expression string, canonical form, and classification flags (`IsConstant`, `IsCopy`, `IsDead`) (`[include/decomp/types.h:217-231]()`).
*   `ReachingValue`: Tracks variables crossing block boundaries with their associated `ValueId`, canonical representation, and storage class (`[include/decomp/types.h:233-240]()`).
*   `BlockValueState`: Manages data flow facts for a basic block, including `LiveIn` and `LiveOut` reaching values, convergence status, and confidence scores (`[include/decomp/types.h:242-249]()`).
*   `ValueMerge`: Records phi-like value convergence points (`ValueMerge`) where multiple predecessor blocks feed incoming values into a common variable (`[include/decomp/types.h:208-215]()`).

```
Sources: [include/decomp/types.h:208-249]()
```

---

## 4. Semantic Facts and Control-Flow Constructs

High-level analysis extracts function signatures, stack usage, switch dispatchers, and obfuscation artifacts.

*   `CallSite` and `CallArgumentFact`: Detail function invocation points, target symbols, return status, argument ordinal positions, locations, and type hints (`[include/decomp/types.h:117-123]`, `[include/decomp/types.h:188-197]()`).
*   `SwitchInfo`: Captures switch-case table properties including `TableAddress`, `CaseCount`, `DefaultTarget`, range bounds, and resolved `CaseTargets` (`[include/decomp/types.h:125-138]()`).
*   `RecoveredArgument` and `RecoveredLocal`: Represent function parameters and local stack/register variables, storing names, storage locations, type hints, read/write counts, and confidence scores (`[include/decomp/types.h:160-186]()`).
*   `StackFrameFacts` and `StackPointerFact`: Track stack allocation size, saved non-volatile registers, cookie usage, frame pointer presence, and delta tracking per site (`[include/decomp/types.h:71-88]()`).
*   `ObfuscationDispatcher` and `RecoveredControlFlowEdge`: Support OLLVM and custom control-flow flattening deobfuscation by identifying header blocks, state variables, and recovered conditional edges (`[include/decomp/types.h:251-279]()`).

```
Sources: [include/decomp/types.h:71-138](), [include/decomp/types.h:160-197](), [include/decomp/types.h:251-279]()
```

---

## 5. Data Flow Architecture

The following diagram illustrates how raw inputs are parsed into core data structures within `decomp::BuildAnalysisFacts` (`[include/decomp/analyzer.h:11-20]()`) and subsequently consumed by the analysis pipeline.

```mermaid
graph TD
    A["RawInputBytes"] --> B["decomp::BuildAnalysisFacts"]
    C["DebugSessionKind"] --> B
    D["DecompOptions"] --> B
    E["ModuleInfo"] --> B

    B --> F["std::vector<DisassembledInstruction>"]
    B --> G["std::vector<BasicBlock>"]
    B --> H["std::vector<IrValue>"]
    B --> I["std::vector<RecoveredLocal>"]
    B --> J["SwitchInfo"]

    F --> K["decomp::RefreshDerivedAnalysisFacts"]
    G --> K
    H --> L["decomp::RefreshEvidenceGraph"]
    I --> L
    J --> M["decomp::ApplyRecoveredSwitchTargets"]

    K --> N["AnalysisFacts"]
    L --> N
    M --> N

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
```

```
Sources: [include/decomp/analyzer.h:11-25](), [include/decomp/types.h:22-138](), [include/decomp/types.h:217-249]()
```

---

# Page: Evidence Graph and Control-Flow Regions

# Evidence Graph and Control-Flow Regions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [src/shared/analyzer.cpp](src/shared/analyzer.cpp)

</details>



## Purpose and Scope
This section details the implementation of the unified **Evidence Graph** and dominator-based **Control-Flow Regions** within the `decomp_shared` static library [ROADMAP.md:43-87](). The evidence graph unifies disparate analyzer facts (such as instructions, basic blocks, IR values, memory accesses, type hints, and call targets) into a coherent node-and-edge structure with explicit confidence scores and block provenance. Concurrently, dominator-based control-flow region structuring transforms basic block graphs into hierarchical region trees (`FunctionRegion`), enabling robust identification of natural loops, if/else conditionals, and switch dispatchers before LLM prompt generation and verifier cross-checking [ROADMAP.md:52-70]().

Sources: `ROADMAP.md:43-87`

---

## Unified Evidence Graph Architecture
The evidence graph establishes a single source of truth for semantic facts extracted during the analysis pipeline. Rather than treating instructions, basic blocks, IR values, and memory operations as isolated facts, the analyzer binds them into a graph structure where nodes represent semantic entities and edges represent data-flow, control-flow, or provenance relationships.

Each semantic node in the graph carries structural metadata:
- `site`: The instruction address or RVA where the fact originates.
- `block_id`: The basic block identifier containing the evidence.
- `confidence`: A numerical score or tier reflecting the certainty of the extracted fact (e.g., PDB-backed vs. heuristic guess).

```mermaid
graph TD
    subgraph "Code Entity Space"
        AnalysisAnalyzer["decomp::Analyzer"]
        EvidenceGraphStruct["EvidenceGraph"]
        BlockValueStates["block_value_states"]
        IrValues["ir_values"]
    end

    subgraph "Natural Language Space"
        SemanticNode["Semantic Node (Instruction/Memory/Type)"]
        GraphEdge["Graph Edge (Live-In/Live-Out/Def-Use)"]
        ConfidenceScoring["Confidence Scoring & Grounding"]
    end

    AnalysisAnalyzer --> EvidenceGraphStruct
    EvidenceGraphStruct --> SemanticNode
    SemanticNode --> GraphEdge
    GraphEdge --> ConfidenceScoring
    BlockValueStates --> IrValues
```

Sources: `ROADMAP.md:43-65`, `src/shared/analyzer.cpp:1-219`

---

## Dominator-Based Control-Flow Regions
Control-flow analysis moves beyond flat basic-block adjacency by constructing a hierarchical region tree (`FunctionRegion`). Using dominator and post-dominator information calculated over the control-flow graph (CFG), the analyzer identifies structured programming constructs.

The analyzer recognizes and classifies several region types:
- **Natural Loops**: Back-edges identified via dominator trees, exposing loop headers, body blocks, and exit conditions.
- **If/Else Conditionals**: Branch divergence points and their corresponding join nodes.
- **Switch Dispatchers**: Jump tables or compare-trees translated into multi-way branch regions with case and default metadata.
- **Irreducible Regions**: Unstructured control flow preserved as explicit uncertainty nodes rather than forced into invalid pseudo-C structures [ROADMAP.md:67-70]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        CFGBuild["BuildAnalysisFacts"]
        FunctionRegion["FunctionRegion Struct"]
        NaturalLoop["Natural Loop Struct"]
        SwitchMetadata["Switch Target Recovery"]
    end

    subgraph "Control-Flow Region Processing"
        DominatorTree["Dominator Tree Calculation"]
        RegionTree["Hierarchical Region Tree"]
        IrreducibleFallback["Irreducible Region Fallback"]
    end

    CFGBuild --> DominatorTree
    DominatorTree --> FunctionRegion
    FunctionRegion --> NaturalLoop
    FunctionRegion --> SwitchMetadata
    FunctionRegion --> RegionTree
    RegionTree --> IrreducibleFallback
```

Sources: `ROADMAP.md:16-33`, `ROADMAP.md:66-70`

---

## Confidence Scoring and DML Grounding
To bridge raw disassembly and LLM-generated pseudo-C, the evidence graph maintains strict confidence scoring. Facts derived from high-signal sources (such as private PDB symbols, explicit ABI prologues, or explicit stack-slot assignments) receive high confidence weights. Heuristic guesses (such as unverified register aliasing or guessed argument counts) receive lower confidence weights.

The verifier utilizes these graph connections and confidence scores to validate the LLM output:
- Verifies that branch targets point to valid graph nodes.
- Cross-checks call arity against recovered argument edges.
- Penalizes hallucinated variables that lack backing nodes in the evidence graph.

```mermaid
graph TD
    subgraph "Code Entity Space"
        VerifierCheck["decomp::Verifier"]
        EvidenceGraphValidation["Evidence Graph Validation"]
        DmlOutput["DML Grounding Renderer"]
    end

    subgraph "Verification and Grounding Space"
        ConfidencePenalty["Confidence Penalty Calculation"]
        IssueDetection["Verifier Issue Detection"]
        InteractiveDml["Interactive DML Display"]
    end

    VerifierCheck --> EvidenceGraphValidation
    EvidenceGraphValidation --> IssueDetection
    IssueDetection --> ConfidencePenalty
    ConfidencePenalty --> DmlOutput
    DmlOutput --> InteractiveDml
```

Sources: `ROADMAP.md:31-33`, `ROADMAP.md:52-58`

---

## Summary of Data Structures and Flow
The following table summarizes the key components involved in evidence graph generation and control-flow structuring:

| Component / Structure | Role in Analysis Pipeline | Code Reference |
|-----------------------|---------------------------|----------------|
| `EvidenceGraph` | Unifies instructions, blocks, IR values, and memory accesses into common nodes/edges. | `ROADMAP.md:52-57` |
| `FunctionRegion` | Represents hierarchical control-flow blocks (loops, if/else, switch). | `ROADMAP.md:66-70` |
| `block_value_states` | Tracks per-block live-in and live-out reaching definitions. | `ROADMAP.md:59-64` |
| `ir_values` | Captures SSA-like intermediate representation facts and def-use hints. | `ROADMAP.md:21-23` |

Sources: `ROADMAP.md:16-87`, `src/shared/analyzer.cpp:1-20`

---

# Page: Verifier

# Verifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decomp/verifier.h](include/decomp/verifier.h)
- [src/shared/verifier.cpp](src/shared/verifier.cpp)

</details>



## Purpose and Scope

The Verifier component is responsible for validating LLM-generated pseudo-C code, summaries, and control-flow claims against the analyzer's ground truth (`AnalysisFacts`). It inspects branch targets, call arity, use-before-def patterns, dead stores, return paths, evidence grounding, and confidence metrics to produce a detailed verification report and suggested fixes.

Sources: `include/decomp/verifier.h:1-13`, `src/shared/verifier.cpp:1-16`

---

## Core Verification API

The verification subsystem exposes two primary entrypoints within the `decomp` namespace: `VerifyResponse` and `BuildSuggestedFixes`. These functions evaluate an `AnalyzeRequest` and an `AnalyzeResponse` containing the LLM output against the underlying analysis facts.

### Key API Functions

- `VerifyResponse`: Evaluates the generated pseudo-C and summary against `AnalysisFacts` in the request, returning a `VerifyReport` containing issues, warnings, and error flags [include/decomp/verifier.h:9]().
- `BuildSuggestedFixes`: Analyzes verification failures to construct remediation instructions and `SuggestedFix` structures [include/decomp/verifier.h:10-12]().

```mermaid
graph TD
    A["AnalyzeRequest"] --> C["decomp::VerifyResponse"]
    B["AnalyzeResponse"] --> C
    C --> D["VerifyReport"]
    C --> E["decomp::BuildSuggestedFixes"]
    E --> F["std::vector<SuggestedFix>"]

    sub:VerificationPipeline["Verification Pipeline Space"]
    C -.-> sub:VerificationPipeline
```
*Figure 1: Verifier API and Data Flow bridging request/response structures to verification reports.*

Sources: `include/decomp/verifier.h:1-13`, `src/shared/verifier.cpp:1-16`

---

## Control-Flow and Branch Validation

The verifier cross-references textual mentions of control-flow structures (such as loops, switches, and branches) against the control-flow graph (CFG) and normalized instruction facts.

### Graph and Mention Analysis Helpers

- `ParseBlockNumber`: Extracts integer block indices from block identifiers like `bb0`, `bb1` [src/shared/verifier.cpp:19-34]().
- `GraphHasBackEdge`: Scans `facts.ControlFlow` for natural loops or inspects block successors for backwards edges (`to <= from`) [src/shared/verifier.cpp:36-62]().
- `MentionsLoop`: Checks if the response summary or code tokens reference `for`, `while`, or `do` [src/shared/verifier.cpp:68-74]().
- `MentionsSwitch`: Determines whether the summary or code contains switch constructs [src/shared/verifier.cpp:76-80]().
- `MentionsNoReturn`: Checks for `noreturn` declarations or attributes in the summary and pseudo-C [src/shared/verifier.cpp:82-88]().
- `MentionsBranch`: Inspects code tokens for `if`/`else` or checks summary text for branch mentions [src/shared/verifier.cpp:108-113]().
- `HasConditionalBranchEvidence`: Verifies if `facts.NormalizedConditions` or conditional branch instructions exist in the disassembly [src/shared/verifier.cpp:115-131]().

```mermaid
graph TD
    NL["LLM Pseudo-C & Summary Space"] -->| MentionsLoop | ML["MentionsLoop / MentionsSwitch"]
    NL -->| MentionsBranch | MB["MentionsBranch / MentionsNoReturn"]
    
    CE["AnalysisFacts & CFG Space"] -->| GraphHasBackEdge | GE["CFG Natural Loops & Back-Edges"]
    CE -->| HasConditionalBranchEvidence | BE["NormalizedConditions & Instructions"]

    ML --> V["decomp::VerifyResponse"]
    MB --> V
    GE --> V
    BE --> V
```
*Figure 2: Bridging Natural Language control-flow mentions to Code Entity graph structures.*

Sources: `src/shared/verifier.cpp:19-144`

---

## Issue Reporting and Evidence Grounding

When inconsistencies are detected between the LLM output and the low-level analysis facts, the verifier populates a `VerifyReport` through internal utility functions.

### Issue Collection

- `AddIssue`: Appends a `VerificationIssue` with a specific error code, severity level, message, and evidence string to the report, while mirroring the message into the warnings collection [src/shared/verifier.cpp:159-173]().

Sources: `src/shared/verifier.cpp:159-173`

---

# Page: Protocol, JSON and Pseudo-Token Utilities

# Protocol, JSON and Pseudo-Token Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decomp/json.h](include/decomp/json.h)
- [include/decomp/protocol.h](include/decomp/protocol.h)
- [include/decomp/pseudo_tokens.h](include/decomp/pseudo_tokens.h)
- [include/decomp/string_utils.h](include/decomp/string_utils.h)
- [src/shared/json.cpp](src/shared/json.cpp)
- [src/shared/protocol.cpp](src/shared/protocol.cpp)
- [src/shared/pseudo_tokens.cpp](src/shared/pseudo_tokens.cpp)

</details>



## Purpose and Scope
This section covers the foundational utility infrastructure within the `decomp_shared` static library. This includes self-contained JSON parsing and serialization (`decomp::JsonValue`), protocol request/response serialization (`decomp::protocol`), pseudo-token lexing for syntax highlighting and AST/pseudo-code post-processing (`decomp::pseudo_tokens`), and general string manipulation helpers (`decomp::string_utils`).

---

## 1. Self-Contained JSON Parser and Serializer (`json.h`)

The codebase implements a lightweight, dependency-free JSON parser and DOM representation to avoid heavy external dependencies within WinDbg extension constraints.

### Key Data Structures and Functions
- **`decomp::JsonValue`**: Represents a dynamic JSON entity. It supports six primitive and container types via `JsonValue::Type`: `Null`, `Boolean`, `Number`, `String`, `Array`, and `Object` [include/decomp/json.h:13-21]().
- **Accessors and Modifiers**: Provides factory methods (`MakeNull`, `MakeBoolean`, `MakeNumber`, `MakeString`, `MakeArray`, `MakeObject`) and type-checking predicates (`IsNull`, `IsBoolean`, `IsNumber`, `IsString`, `IsArray`, `IsObject`) [include/decomp/json.h:25-38]().
- **DOM Access**: Container values expose `GetArray()`, `GetObject()`, `PushBack()`, `Set()`, and `Find()` [include/decomp/json.h:43-51]().
- **`ParseJson` / `SerializeJson`**: Converts raw JSON text into a `JsonParseResult` containing a `JsonValue` tree, or serializes a `JsonValue` back into formatted text [include/decomp/json.h:61-69]().

```mermaid
graph TD
    A["Raw JSON Text"] --> B["decomp::ParseJson"]
    B --> C["decomp::JsonParseResult"]
    C --> D["decomp::JsonValue DOM"]
    D --> E["decomp::SerializeJson"]
    E --> F["Formatted JSON Output"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: JSON Parse and Serialization Pipeline.*

Sources: `include/decomp/json.h:1-71`, `src/shared/json.cpp:14-274`

---

## 2. Protocol Serialization (`protocol.h`)

The protocol module manages the schema translation between core analysis data structures (`AnalyzeRequest`, `AnalyzeResponse`, and internal fact records) and JSON representations suitable for LLM transport or snapshot testing.

### Key Serialization APIs
- **`SerializeAnalyzeRequest` / `SerializeAnalyzeResponse`**: Converts analysis request and response structures into JSON strings with optional pretty-printing [include/decomp/protocol.h:10-11]().
- **`ParseAnalyzeRequest` / `ParseAnalyzeResponse`**: Validates and parses incoming JSON strings back into strongly typed structures [include/decomp/protocol.h:13-14]().
- **`ToJson` Overloads**: Translates internal types such as `FunctionRegion`, `ModuleInfo`, `StackFrameFacts`, `DisassembledInstruction`, `BasicBlock`, `CallSite`, `SwitchInfo`, and `MemoryAccess` into `JsonValue` dictionaries [src/shared/protocol.cpp:12-147]().

```mermaid
graph TD
    A["decomp::AnalyzeRequest"] --> B["decomp::ToJson"]
    B --> C["decomp::JsonValue Object"]
    C --> D["decomp::SerializeAnalyzeRequest"]
    D --> E["Serialized JSON Payload"]
    
    F["decomp::AnalyzeResponse"] --> G["decomp::ToJson"]
    G --> H["decomp::JsonValue Object"]
    H --> I["decomp::SerializeAnalyzeResponse"]
    I --> J["Serialized JSON Payload"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Protocol Translation Architecture.*

Sources: `include/decomp/protocol.h:1-18`, `src/shared/protocol.cpp:1-3141`

---

## 3. Pseudo-Token Lexer for Syntax Highlighting (`pseudo_tokens.h`)

The pseudo-token utility transforms raw pseudo-C strings generated by the LLM into structured tokens for DML rendering and syntax highlighting inside WinDbg.

### Core Functions and Classification
- **`TokenizePseudoCode`**: Parses a raw pseudo-code string and returns an ordered vector of `PseudoCodeToken` structures [include/decomp/pseudo_tokens.h:9]().
- **`EnsurePseudoCodeTokens`**: Populates the token stream inside an `AnalyzeResponse` if not already present [include/decomp/pseudo_tokens.h:10]().
- **`ClassifyIdentifier`**: Scans string tokens against predefined C/C++ keyword tables (`kKeywords`) and primitive type tables (`kTypes`) to assign semantic kinds such as `"keyword"`, `"type"`, or `"identifier"` [src/shared/pseudo_tokens.cpp:60-87]().

```mermaid
graph TD
    A["Raw Pseudo-C String"] --> B["decomp::TokenizePseudoCode"]
    B --> C["decomp::ClassifyIdentifier"]
    C --> D["Vector of PseudoCodeToken"]
    D --> E["decomp::EnsurePseudoCodeTokens"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Pseudo-Token Lexing Pipeline.*

Sources: `include/decomp/pseudo_tokens.h:1-11`, `src/shared/pseudo_tokens.cpp:1-513`

---

## 4. String Utilities (`string_utils.h`)

The `string_utils.h` header provides inline helper routines used throughout the codebase for formatting, parsing, and text sanitization.

### Important Utility Functions
- **Trimming and Case Conversion**: `TrimCopy`, `ToLowerAscii`, `StartsWithInsensitive`, `ContainsInsensitive` [include/decomp/string_utils.h:14-59]().
- **Hex Formatting**: `HexU64` and `HexS64` format integer values into standard uppercase hexadecimal strings with `0x` prefixes [include/decomp/string_utils.h:61-83]().
- **Parsing and Tokenization**: `TryParseUnsigned` handles base-10, base-16 (`0x` or trailing `h`), and backtick-separated integer literals [include/decomp/string_utils.h:153-216](). `TokenizeCommandLine` splits command strings honoring double quotes [include/decomp/string_utils.h:117-151]().
- **Sanitization**: `StripCodeFences` removes markdown code blocks (` ``` `) from LLM responses [include/decomp/string_utils.h:218-236]().
- **Identifiers**: `MakeRequestId` generates unique request identifiers using steady clock timestamps [include/decomp/string_utils.h:238-244]().

Sources: `include/decomp/string_utils.h:1-246`

---

# Page: Build System and Tooling

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [scripts/Build.ps1](scripts/Build.ps1)

</details>



This page provides an overview of the build system and toolchain orchestration for `windbg-decompile-ext`, covering CMake configuration targets, PowerShell build automation scripts, and automated snapshot testing. The codebase relies entirely on a CMake-driven C++20 build pipeline tailored for Windows targets, coordinated via helper PowerShell modules.

For detailed technical breakdowns of targets, scripting logic, and test harnesses, refer to the child pages:
- [CMake Targets and Dependency Resolution](#4.1)
- [Build Scripts](#4.2)
- [Snapshot Testing](#4.3)

---

## Build System Architecture

The build infrastructure bridges developer invocation via PowerShell scripts down to CMake targets, third-party vendored dependencies (such as Zydis and DbgEng SDK headers), and automated verification suites.

```mermaid
graph TD
    PS["PowerShell Scripts<br/>scripts/Build.ps1"] -->|Invokes| CMake["CMake Configuration<br/>CMakeLists.txt"]
    CMake -->|Resolves| Zydis["Zydis Dependency<br/>third_party/zydis"]
    CMake -->|Resolves| DbgEng["DbgEng SDK<br/>third_party/dbgeng"]
    CMake -->|Generates Version| RC["Version Resource<br/>generated/decomp_version.rc"]
    CMake -->|Builds Targets| Targets["Build Targets<br/>decomp_shared / decomp_extension / decomp_snapshot_tests"]
    Targets -->|Verified By| Tests["Snapshot Tests<br/>tests/snapshot_tests.cpp"]

    subgraph CodeEntitySpace
        PS
        CMake
        Zydis
        DbgEng
        RC
        Targets
        Tests
    end
```

Sources: [CMakeLists.txt:1-181](), [scripts/Build.ps1:1-121]()

---

## 4.1. CMake Targets and Dependency Resolution

The root `CMakeLists.txt` establishes the project structure, enforces C++20 requirements (`CMAKE_CXX_STANDARD 20`), applies strict MSVC compilation warnings (`/W4`, `/EHsc`, `/permissive-`), and manages external dependencies [CMakeLists.txt:1-97](). 

Key aspects handled by the configuration include:
- **Target Distribution**: Defining libraries and executables like `decomp_shared`, `decomp_extension`, and `decomp_snapshot_tests`.
- **Zydis Integration**: Supporting `auto`, `vendor`, or `fetch` resolution strategies for the Zydis disassembler [CMakeLists.txt:13-58]().
- **DbgEng SDK Path Resolution**: Automatically locating Windows Debugging Tools headers (`dbgeng.h`) and import libraries across standard registry paths, environment variables (`DEBUGGERS_ROOT`), or vendored trees [CMakeLists.txt:81-180]().
- **Version Resource Generation**: Reading version strings from `version.txt` to dynamically generate Windows resource files (`decomp_version.rc`) [CMakeLists.txt:60-80]().

For detailed target breakdowns and fallback logic, see [CMake Targets and Dependency Resolution](#4.1).

Sources: [CMakeLists.txt:1-181]()

---

## 4.2. Build Scripts

To simplify local development and continuous integration, a suite of PowerShell scripts under `scripts/` orchestrates environment setup, CMake invocation, build configurations, and release packaging [scripts/Build.ps1:1-121]().

The primary scripts include:
- **`Build.ps1`**: The main orchestration entrypoint handling generator selection, architecture configuration (`x64`), debug/release types, and symbol API options [scripts/Build.ps1:1-121]().
- **`BuildCommon.ps1`**: Shared helper functions for path resolution, CMake discovery, and process logging.
- **`Build-Legacy.ps1` & `Configure-VisualStudio.ps1`**: Specialized helpers for legacy toolchains and IDE environment initialization.
- **`Invoke-ReleaseBuild.ps1`**: Packaging script for distribution artifacts.

For parameters, script usage, and automation workflows, see [Build Scripts](#4.2).

Sources: [scripts/Build.ps1:1-121]()

---

## 4.3. Snapshot Testing

The build ecosystem includes regression validation through snapshot tests (`decomp_snapshot_tests`). These tests verify prompt serialization, analyzer output consistency, and client mock transport behavior against known good references without needing a live WinDbg instance attached.

For details on test harnesses, implementation files (`tests/snapshot_tests.cpp`), and test execution, see [Snapshot Testing](#4.3).

Sources: [.gitignore:1-15]()

---

# Page: CMake Targets and Dependency Resolution

# CMake Targets and Dependency Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/extension/version.rc.in](src/extension/version.rc.in)

</details>



## Purpose and Scope
This section details the CMake-based build configuration for `windbg-decompile-ext`. It covers the core build rules, C++20 standard enforcement, Zydis disassembler dependency acquisition (supporting both vendored trees and `FetchContent`), automated DbgEng SDK path resolution, MSVC compiler flag enforcement, and dynamic version resource generation from `version.txt`.

Sources: `[CMakeLists.txt:1-181]()`, `[src/extension/version.rc.in:1-33]()`

---

## Zydis Vendor-vs-Fetch Resolution

The build system permits flexible integration of the Zydis disassembler library via the `DECOMP_ZYDIS_SOURCE` cache variable, which accepts `auto`, `vendor`, or `fetch` [CMakeLists.txt:13-15](). 

### Configuration Logic
- **`vendor`**: Forces the use of the local source tree specified by `DECOMP_VENDORED_ZYDIS_DIR` (`third_party/zydis`), setting `ZYAN_ZYCORE_PATH` to its internal dependency directory and invoking `add_subdirectory` [CMakeLists.txt:33-47]().
- **`fetch`**: Bypasses the local tree and downloads Zydis `v4.1.1` via CMake's `FetchContent` module [CMakeLists.txt:50-58]().
- **`auto`**: Checks if `CMakeLists.txt` exists under `DECOMP_VENDORED_ZYDIS_DIR`. If present, it resolves to vendor mode; otherwise, it falls back to `fetch` [CMakeLists.txt:35-39]().

Zydis sub-options are strictly forced to build as a static library with examples, tools, and tests disabled to minimize build overhead [CMakeLists.txt:25-29]().

```mermaid
graph TD
    A["User Configuration: DECOMP_ZYDIS_SOURCE"] --> B{"Value Check"}
    B -->|"vendor"| C["Set _decomp_zydis_use_vendor = ON"]
    B -->|"fetch"| D["Call FetchContent_Declare (v4.1.1)"]
    B -->|"auto"| E{"EXISTS third_party/zydis/CMakeLists.txt?"}
    E -->|Yes| C
    E -->|No| D
    C --> F["Set ZYAN_ZYCORE_PATH and add_subdirectory"]
    D --> G["FetchContent_MakeAvailable(zydis)"]
```
*Diagram 1: Zydis Resolution Pipeline linking user input to `[CMakeLists.txt:13-58]()` code entities.*

Sources: `[CMakeLists.txt:13-58]()`

---

## DbgEng Path Resolution and SDK Layout

To compile the WinDbg extension (`src/extension`), the build system must locate the Debugging Tools for Windows SDK headers (`dbgeng.h`) and import libraries (`dbgeng.lib`). 

### Resolution Order
The function `try_resolve_dbgeng_layout` scans candidate directories against known SDK relative paths (`sdk/inc`, `inc`, `sdk/lib/amd64/dbgeng.lib`, etc.) [CMakeLists.txt:99-131](). Candidate roots are evaluated in the following sequence:
1. Explicit cache variables `DBGENG_INCLUDE_DIR` and `DBGENG_LIBRARY` [CMakeLists.txt:136-142]()
2. Local fallback `third_party/dbgeng` [CMakeLists.txt:144-146]()
3. Explicit `DEBUGGERS_ROOT` cache or environment variables (`DEBUGGERS_ROOT`, `DBGENG_ROOT`) [CMakeLists.txt:148-158]()
4. Default Windows Kits 10 installation paths under `ProgramFiles(x86)` and `ProgramW6432` [CMakeLists.txt:160-168]()

```mermaid
graph TD
    A["Start DbgEng Resolution"] --> B{"Explicit Variables Set?"}
    B -->|Yes| C["Validate DBGENG_INCLUDE_DIR and DBGENG_LIBRARY"]
    B -->|No| D["Build _debugger_root_candidates List"]
    D --> E["third_party/dbgeng"]
    D --> F["DEBUGGERS_ROOT / DBGENG_ROOT Env"]
    D --> G["Windows Kits 10 SDK Paths"]
    E & F & G --> H["try_resolve_dbgeng_layout(candidate)"]
    H --> I{"dbgeng.h & dbgeng.lib found?"}
    I -->|Yes| J["Assign _resolved_dbgeng_include and _resolved_dbgeng_library"]
    I -->|No| K["Fail or Continue Search"]
```
*Diagram 2: DbgEng SDK Discovery linking build system logic to `[CMakeLists.txt:99-180]()` search routines.*

Sources: `[CMakeLists.txt:99-180]()`

---

## MSVC Compiler Flags and Warnings

All targets utilize a common configuration helper function `set_common_warnings` when built with MSVC [CMakeLists.txt:86-97](). C++20 standard compliance is strictly enforced across the project [CMakeLists.txt:9-11]().

### Compilation Flags Applied
- `/W4`: Enables high-level warning level 4 [CMakeLists.txt:91]()
- `/EHsc`: Standard C++ exception handling [CMakeLists.txt:92]()
- `/permissive-`: Enforces strict standards conformance [CMakeLists.txt:93]()
- `/D_CRT_SECURE_NO_WARNINGS`: Suppresses legacy CRT deprecation warnings [CMakeLists.txt:94]()

Sources: `[CMakeLists.txt:9-11]`, `[CMakeLists.txt:86-97]()`

---

## Version Resource Generation

The project reads a four-part numeric version string (e.g., `1.0.0.0`) from `version.txt` in the root source directory [CMakeLists.txt:60-70](). 

### Generation Pipeline
1. Reads and strips whitespace from `version.txt` [CMakeLists.txt:65-66]()
2. Validates the version format via regular expression (`^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$`) [CMakeLists.txt:68-70]()
3. Replaces periods with commas to produce comma-separated version blocks for Windows resource scripts (`DECOMP_FILE_VERSION_COMMAS`) [CMakeLists.txt:72]()
4. Configures `src/extension/version.rc.in` into `generated/decomp_version.rc` using CMake's `configure_file` [CMakeLists.txt:75-79]()

The resulting resource template defines metadata such as `CompanyName` (`kernullist`), `FileDescription`, `InternalName` (`decomp`), and `OriginalFilename` (`decomp.dll`) [src/extension/version.rc.in:1-33]().

Sources: `[CMakeLists.txt:60-79]`, `[src/extension/version.rc.in:1-33]()`

---

# Page: Build Scripts

# Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Build-Legacy.ps1](scripts/Build-Legacy.ps1)
- [scripts/Build.ps1](scripts/Build.ps1)
- [scripts/BuildCommon.ps1](scripts/BuildCommon.ps1)
- [scripts/Configure-VisualStudio.ps1](scripts/Configure-VisualStudio.ps1)
- [scripts/Invoke-ReleaseBuild.ps1](scripts/Invoke-ReleaseBuild.ps1)
- [scripts/Prepare-DbgengVendor.ps1](scripts/Prepare-DbgengVendor.ps1)
- [scripts/Prepare-ZydisVendor.ps1](scripts/Prepare-ZydisVendor.ps1)

</details>



The purpose of this page is to document the PowerShell-based build scripts located in the `scripts/` directory of `windbg-decompile-ext`. These scripts handle environment discovery, dependency resolution, CMake configuration, compilation orchestration, release version bumping, and third-party dependency vendoring (Zydis and DbgEng SDK).

---

## 1. Common Build Infrastructure (`BuildCommon.ps1`)

`scripts/BuildCommon.ps1` provides shared helper functions used across the build pipeline. It configures strict PowerShell execution mode (`Set-StrictMode -Version Latest`, `$ErrorActionPreference = 'Stop'`) and supplies critical path resolution and process execution primitives [scripts/BuildCommon.ps1:1-229]().

### Key Functions

| Function Name | Description | Code Reference |
| :--- | :--- | :--- |
| `Get-ProjectRoot` | Returns the parent directory of the script root (repository root). | [scripts/BuildCommon.ps1:4-7]() |
| `Get-DbgengVendorRoot` | Resolves the local `third_party\dbgeng` path. | [scripts/BuildCommon.ps1:9-12]() |
| `Test-DbgengIncludeDir` | Validates that a directory contains `dbgeng.h`. | [scripts/BuildCommon.ps1:14-27]() |
| `Test-DbgengLibraryPath` | Validates that `dbgeng.lib` exists at the specified path. | [scripts/BuildCommon.ps1:29-41]() |
| `Test-DebuggersRootCandidate` | Tests multiple standard Windows Kits / Debuggers directory layouts. | [scripts/BuildCommon.ps1:43-78]() |
| `Resolve-DebuggersRoot` | Locates the Debugging Tools for Windows x64 SDK root across environment variables and standard install paths. | [scripts/BuildCommon.ps1:80-117]() |
| `Resolve-DbgengExplicitPaths` | Validates and returns explicit include and library overrides. | [scripts/BuildCommon.ps1:119-156]() |
| `Resolve-CMakePath` | Discovers `cmake.exe` via PATH, Program Files, or Visual Studio `vswhere.exe`. | [scripts/BuildCommon.ps1:158-200]() |
| `Invoke-LoggedProcess` | Executes external processes (like CMake) and logs commands with arguments, throwing on non-zero exit codes. | [scripts/BuildCommon.ps1:202-217]() |
| `Get-ArtifactPaths` | Returns the expected path for `decomp.dll` for a given configuration. | [scripts/BuildCommon.ps1:219-229]() |

Sources: [scripts/BuildCommon.ps1:1-229]()

---

## 2. Core Orchestration Script (`Build.ps1`)

`scripts/Build.ps1` is the main entry point for configuring and building the extension. It accepts parameters for generators, architectures, configurations, Zydis source selection, and DbgEng paths [scripts/Build.ps1:1-18]().

### Execution Flow

1. Sources `scripts/BuildCommon.ps1` [scripts/Build.ps1:23]().
2. Determines the default build directory (`build` or `build-legacy`) [scripts/Build.ps1:25-29]().
3. Resolves explicit DbgEng paths or falls back to `Resolve-DebuggersRoot` [scripts/Build.ps1:31-39]().
4. Locates CMake via `Resolve-CMakePath` [scripts/Build.ps1:33]().
5. Optionally cleans the build directory if `-Clean` is specified [scripts/Build.ps1:63-67]().
6. Configures the CMake project if `CMakeCache.txt` is missing or `-Reconfigure` is requested, passing `-DDECOMP_ZYDIS_SOURCE`, `-DDECOMP_USE_SYMBOL_ENTRY_APIS`, and SDK paths [scripts/Build.ps1:69-98]().
7. Builds the solution in parallel unless `-ConfigureOnly` is specified [scripts/Build.ps1:104-118]().
8. Outputs the final extension artifact path [scripts/Build.ps1:120-121]().

```mermaid
graph TD
    A["Start Build.ps1"] --> B["Dot-source BuildCommon.ps1"]
    B --> C["Resolve-CMakePath"]
    C --> D{"Explicit DbgEng?"}
    D -- "Yes" --> E["Resolve-DbgengExplicitPaths"]
    D -- "No" --> F["Resolve-DebuggersRoot"]
    E --> G{"Clean?"}
    F --> G
    G -- "Yes" --> H["Remove-Item BuildDir"]
    G -- "No" --> I{"Needs Configure?"}
    H --> I
    I -- "Yes" --> J["Invoke-LoggedProcess cmake -S ... -B ..."]
    I -- "No" --> K["Skip Configure Step"]
    J --> L{"ConfigureOnly?"}
    K --> L
    L -- "No" --> M["Invoke-LoggedProcess cmake --build --parallel"]
    L -- "Yes" --> N["Get-ArtifactPaths"]
    M --> N
    N --> O["End Build"]

    sub:BuildScriptBridge["Code Entity Mapping"]
    style sub:BuildScriptBridge fill:none,stroke:none
    sub:BuildScriptBridge --> C1["Resolve-CMakePath()"]
    sub:BuildScriptBridge --> C2["Resolve-DebuggersRoot()"]
    sub:BuildScriptBridge --> C3["Invoke-LoggedProcess()"]
```
*Figure 1: Control flow and function mapping for `Build.ps1`.*

Sources: [scripts/Build.ps1:1-121](), [scripts/BuildCommon.ps1:1-229]()

---

## 3. Legacy DbgEng and Visual Studio Wrappers

To simplify developer workflows, wrapper scripts forward preset parameters to `Build.ps1`:

- **`scripts/Build-Legacy.ps1`**: Invokes `Build.ps1` with `-LegacyDbgeng`, setting `-BuildDir` to `build-legacy` and disabling modern symbol entry APIs [scripts/Build-Legacy.ps1:1-41]().
- **`scripts/Configure-VisualStudio.ps1`**: A convenience wrapper targeting Visual Studio 2022 generators in the default `build` directory [scripts/Configure-VisualStudio.ps1:1-35]().

Sources: [scripts/Build-Legacy.ps1:1-41](), [scripts/Configure-VisualStudio.ps1:1-35]()

---

## 4. Release Automation (`Invoke-ReleaseBuild.ps1`)

`scripts/Invoke-ReleaseBuild.ps1` automates version bumping and release builds [scripts/Invoke-ReleaseBuild.ps1:1-131]().

### Implementation Details

1. Reads the four-part version string (e.g. `1.0.0.0`) from `version.txt` via `Get-FileVersionString` [scripts/Invoke-ReleaseBuild.ps1:23-42]().
2. Increments the fourth build number component using `Get-IncrementedBuildVersion` [scripts/Invoke-ReleaseBuild.ps1:44-53]().
3. Writes the updated version back to `version.txt` via `Set-FileVersionString` [scripts/Invoke-ReleaseBuild.ps1:55-63]().
4. If `-SkipBuild` is present, exits early [scripts/Invoke-ReleaseBuild.ps1:71-75]().
5. Invokes `Build.ps1` with `-Reconfigure` [scripts/Invoke-ReleaseBuild.ps1:77-117]().
6. **Rollback Safety**: If the build throws an exception, `try/catch` catches the error, logs a warning, and restores `version.txt` to its original version [scripts/Invoke-ReleaseBuild.ps1:115-129]().

```mermaid
graph TD
    A["Invoke-ReleaseBuild.ps1"] --> B["Get-FileVersionString (version.txt)"]
    B --> C["Get-IncrementedBuildVersion"]
    C --> D["Set-FileVersionString (New Version)"]
    D --> E{"SkipBuild?"}
    E -- "Yes" --> F["Exit"]
    E -- "No" --> G["Try: Build.ps1 -Reconfigure"]
    G --> H{"Build Success?"}
    H -- "Yes" --> I["Complete Release Build"]
    H -- "No" --> J["Catch: Restore version.txt to Previous Version"]
    J --> K["Throw Exception"]

    sub:ReleaseBridge["Code Entity Mapping"]
    style sub:ReleaseBridge fill:none,stroke:none
    sub:ReleaseBridge --> R1["Get-FileVersionString()"]
    sub:ReleaseBridge --> R2["Get-IncrementedBuildVersion()"]
    sub:ReleaseBridge --> R3["Set-FileVersionString()"]
```
*Figure 2: Release version management pipeline and rollback safety.*

Sources: [scripts/Invoke-ReleaseBuild.ps1:1-131]()

---

## 5. Dependency Vendoring Scripts

When offline or building without full Windows Kits installed, dependencies can be vendored locally under `third_party/`.

### DbgEng Preparation (`Prepare-DbgengVendor.ps1`)

Copies `dbgeng.h` and `dbgeng.lib` into `third_party/dbgeng/inc/` and `third_party/dbgeng/lib/` [scripts/Prepare-DbgengVendor.ps1:1-90]().

- **`Resolve-FileFromRoot`**: Searches candidate paths (`sdk\inc\dbgeng.h`, `inc\dbgeng.h`, `dbgeng.h`) or performs recursive searches for missing header/library files [scripts/Prepare-DbgengVendor.ps1:11-43]().
- Validates discovered paths and populates the destination directory [scripts/Prepare-DbgengVendor.ps1:69-87]().

Sources: [scripts/Prepare-DbgengVendor.ps1:1-90]()

### Zydis Preparation (`Prepare-ZydisVendor.ps1`)

Clones or copies the Zydis disassembler and its Zycore dependency into `third_party/zydis/` [scripts/Prepare-ZydisVendor.ps1:1-105]().

- **`Test-ZydisSourceTree`**: Validates the presence of `CMakeLists.txt`, `include/Zydis/Zydis.h`, and `dependencies/zycore/CMakeLists.txt` [scripts/Prepare-ZydisVendor.ps1:11-25]().
- **`Copy-ZydisTree`**: Cleans target destinations and copies source trees excluding `.git` and `.github` folders [scripts/Prepare-ZydisVendor.ps1:27-46]().
- If `-SourcePath` is omitted, uses `git clone --depth 1` with recursive submodule initialization to fetch Zydis v4.1.1 into a temporary directory [scripts/Prepare-ZydisVendor.ps1:63-101]().

Sources: [scripts/Prepare-ZydisVendor.ps1:1-105]()

---

# Page: Snapshot Testing

# Snapshot Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/snapshot_test_helpers.h](tests/snapshot_test_helpers.h)
- [tests/snapshot_tests.cpp](tests/snapshot_tests.cpp)

</details>



## Purpose and Scope
Snapshot testing provides a programmatic validation framework for the `decomp_shared` analysis pipeline and LLM prompt generation logic. Located in `tests/snapshot_tests.cpp` and `tests/snapshot_test_helpers.h`, these tests construct deterministic binary instruction streams, execute analysis passes (such as control-flow region recovery, evidence graph construction, and prompt JSON serialization), and assert structural correctness against expected snapshots without requiring an active WinDbg debugging session or live LLM backend connectivity.

Sources: `[tests/snapshot_tests.cpp:1-218]()`, `[tests/snapshot_test_helpers.h:1-236]()`

---

## 1. Test Helpers and Assertion Framework
The helper module `tests/snapshot_test_helpers.h` implements assertion utilities and JSON inspection routines used across the snapshot test suite. It maintains a global failure counter `g_failures` and provides robust path-based traversal for inspecting serialized prompt and merge fact structures.

### Key Helper Functions
* `Expect(bool condition, const std::string& message)`: Evaluates a boolean condition, increments `g_failures` and logs `FAIL: <message>` to `std::cerr` if false `[tests/snapshot_test_helpers.h:16-23]()`.
* `FindJsonPath(const decomp::JsonValue& root, std::initializer_list<std::string> path)`: Traverses nested `JsonValue` object fields along a given path, returning `nullptr` if any segment is missing or non-object `[tests/snapshot_test_helpers.h:30-47]`.
* `ExpectJsonObjectPath(...)`, `ExpectJsonArrayPath(...)`, `ExpectJsonBooleanPath(...)`, `ExpectJsonNumberPath(...)`: Type-checked path lookups that invoke `Expect` to validate schema types `[tests/snapshot_test_helpers.h:49-111]()`.
* `ParseDebugPromptFactsJson(const std::string& promptDump)`: Extracts and parses the `prompt_facts_json:\n` marker payload from a debug prompt dump string into a `decomp::JsonValue` object `[tests/snapshot_test_helpers.h:131-153]()`.
* `ParseDebugMergeFactsJson(const std::string& mergePromptDump)`: Extracts and parses the `merge_facts_json:\n` marker payload for chunked multi-pass analysis `[tests/snapshot_test_helpers.h:185-207]()`.
* `HasIssueCode(const decomp::VerifyReport& report, const std::string& code)`: Inspects verification reports for specific issue codes `[tests/snapshot_test_helpers.h:222-233]()`.

```mermaid
graph TD
    Root["JsonValue Root"] --> FindPath["FindJsonPath"]
    FindPath --> TypeCheck{"IsObject / IsArray?"}
    TypeCheck -->|Yes| ReturnNode["Return JsonValue Pointer"]
    TypeCheck -->|No| ReturnNull["Return nullptr"]
    PromptStr["Prompt Dump String"] --> ParseMarker["ParseDebugPromptFactsJson"]
    ParseMarker --> ParseJson["decomp::ParseJson"]
    ParseJson --> ValidObj["Verified JsonObject"]

    sub:Sources ["Sources: tests/snapshot_test_helpers.h:30-153"]
    style sub:Sources fill:none,stroke:none
```
Sources: `[tests/snapshot_test_helpers.h:16-153]()`

---

## 2. Test Scene Builders and Instruction Factories
The file `tests/snapshot_tests.cpp` houses the core test cases and mock factories. It constructs synthetic machine instructions and packages them into `decomp::AnalysisFacts` objects to exercise the analyzer without real binaries.

### Instruction and Block Factories
* `MakeInstruction(...)`: Instantiates a `decomp::DisassembledInstruction` with specified addresses, mnemonic, and operands, automatically computing operation text and classifying control flow properties (calls, returns, indirect branches) `[tests/snapshot_tests.cpp:18-37]()`.
* `MakeBranch(...)`: Wraps `MakeInstruction` to create conditional or unconditional jump instructions with pre-calculated branch target addresses `[tests/snapshot_tests.cpp:39-49]()`.
* `BuildDiamondFacts()`: Constructs a synthetic module containing a diamond-shaped control-flow graph (conditional branch with two diverging blocks converging back) and executes `decomp::BuildAnalysisFacts` `[tests/snapshot_tests.cpp:171-204]()`.
* `BuildSwitchTargetFacts()`: Builds instruction streams with switch-case dispatch patterns to test target recovery logic `[tests/snapshot_tests.cpp:206-218]()`.

```mermaid
graph TD
    MakeInst["MakeInstruction"] --> InstStruct["decomp::DisassembledInstruction"]
    MakeBranch["MakeBranch"] --> BranchStruct["decomp::DisassembledInstruction"]
    BranchStruct --> BuildDiamond["BuildDiamondFacts"]
    BuildDiamond --> BuildFacts["decomp::BuildAnalysisFacts"]
    BuildSwitch["BuildSwitchTargetFacts"] --> BuildFacts

    sub:Sources ["Sources: tests/snapshot_tests.cpp:18-49,171-218"]
    style sub:Sources fill:none,stroke:none
```
Sources: `[tests/snapshot_tests.cpp:18-49]`, `[tests/snapshot_tests.cpp:171-218]()`

---

## 3. Snapshot Verification Workflow
Snapshot tests ensure that code modifications do not inadvertently alter the structure of analysis facts, prompt payloads, or verification diagnostics.

```mermaid
sequenceDiagram
    participant Test as "tests/snapshot_tests.cpp"
    participant Helpers as "tests/snapshot_test_helpers.h"
    participant Analyzer as "decomp::BuildAnalysisFacts"
    participant Protocol as "decomp::JsonValue"

    Test->>Analyzer: "BuildDiamondFacts() / BuildSwitchTargetFacts()"
    Analyzer-->>Test: "decomp::AnalysisFacts"
    Test->>Protocol: "Serialize / Extract Prompt Facts"
    Protocol-->>Helpers: "ParseDebugPromptFactsJson()"
    Helpers->>Test: "ExpectJsonBooleanPath / ExpectJsonObjectPath"
    Test->>Test: "Assert g_failures == 0"

    Note over Test,Protocol: "Sources: tests/snapshot_tests.cpp:171-204, tests/snapshot_test_helpers.h:131-153"
```
Sources: `[tests/snapshot_tests.cpp:171-204]()`, `[tests/snapshot_test_helpers.h:131-153]()`

---

## 4. Execution and Integration
Snapshot tests are compiled into the `decomp_snapshot_tests` CMake target (see section 4.1). Running the resulting executable executes all registered test cases and returns a non-zero exit code if any `Expect` assertion fails, integrating seamlessly into continuous integration and build pipelines.

Sources: `[tests/snapshot_test_helpers.h:16-23]()`

---

# Page: Third-Party Dependencies

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/dbgeng/inc/dbgeng.h](third_party/dbgeng/inc/dbgeng.h)
- [third_party/zydis/README.md](third_party/zydis/README.md)

</details>



## Purpose and Scope

The `windbg-decompile-ext` extension vendors its external dependencies directly into the repository under the `third_party/` directory. This ensures a fully self-contained, reproducible build pipeline without requiring developers to pre-install external SDKs, Driver Development Kits (WDK), or separate disassembler packages. 

This page provides a high-level overview of the vendored third-party trees and their roles within the extension. For deep technical details, build configurations, and API usages, refer to the child pages:
- [Vendored DbgEng SDK](#5.1)
- [Zydis Disassembler](#5.2) (including [Zycore Support Library](#5.2.1))

```mermaid
title "Third-Party Dependency Architecture"
graph TD
    subcode["windbg-decompile-ext Codebase"]
    subtp["third_party Directory"]

    subcode --> |"Includes Headers"| subtp
    subtp --> DbgEng["third_party/dbgeng"]
    subtp --> Zydis["third_party/zydis"]
    
    DbgEng --> DbgHeaders["dbgeng.h & dbghelp.h"]
    Zydis --> ZydisEngine["Zydis Disassembly Engine"]
    Zydis --> ZycoreLib["Zycore Support Library"]
```

Sources: `third_party/dbgeng/inc/dbgeng.h`, `third_party/zydis/README.md`

---

## 5.1. Vendored DbgEng SDK

The `third_party/dbgeng` directory contains the required Microsoft Debugger Engine header files and import libraries. Vendoring these headers allows the extension to compile against modern DbgEng and DbgModel interfaces (`IDebugClient`, `IDebugControl`, `IDebugSymbols3`) across various build machine configurations without relying on a pre-installed Windows SDK or WDK version.

The core interface definitions such as `IDebugClient`, `IDebugControl`, and related COM-like structures are declared in `third_party/dbgeng/inc/dbgeng.h` [third_party/dbgeng/inc/dbgeng.h:1-147](). 

For full details on the specific header layout, import libraries, and how the extension initializes these COM interfaces, see [Vendored DbgEng SDK](#5.1).

Sources: `third_party/dbgeng/inc/dbgeng.h`

---

## 5.2. Zydis Disassembler

The `third_party/zydis` directory houses version 4.1.1 of the Zydis x86/x86-64 disassembler library. Zydis is chosen for its high performance, thread-safe design, complete absence of dynamic memory allocation (`malloc`), and lack of external dependencies (not even `libc`) [third_party/zydis/README.md:20-32]().

The extension uses Zydis to decode raw machine code bytes fetched from target memory into structured instruction representations, feeding the analysis pipeline (`decomp_shared`).

```mermaid
title "Disassembly and Debugger Integration Flow"
graph TD
    Ext["extension.cpp"] --> |"Reads Memory"| DataSpaces["IDebugDataSpaces"]
    Ext --> |"Decodes Buffer"| ZydisDecode["ZydisDecoderDecodeBuffer"]
    ZydisDecode --> ZydisRepo["third_party/zydis"]
    Ext --> |"Resolves Symbols"| Symbols["IDebugSymbols3"]
    Symbols --> DbgEngRepo["third_party/dbgeng/inc/dbgeng.h"]
```

For details on Zydis build options, include/src layout, and integration specifics, see [Zydis Disassembler](#5.2) and its foundational support module [Zycore Support Library](#5.2.1).

Sources: `third_party/zydis/README.md`

---

# Page: Vendored DbgEng SDK

# Vendored DbgEng SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/dbgeng/inc/DbgModel.h](third_party/dbgeng/inc/DbgModel.h)
- [third_party/dbgeng/inc/dbgeng.h](third_party/dbgeng/inc/dbgeng.h)
- [third_party/dbgeng/inc/dbghelp.h](third_party/dbgeng/inc/dbghelp.h)
- [third_party/dbgeng/inc/engextcpp.cpp](third_party/dbgeng/inc/engextcpp.cpp)
- [third_party/dbgeng/inc/engextcpp.hpp](third_party/dbgeng/inc/engextcpp.hpp)
- [third_party/dbgeng/inc/extsfns.h](third_party/dbgeng/inc/extsfns.h)
- [third_party/dbgeng/inc/wdbgexts.h](third_party/dbgeng/inc/wdbgexts.h)
- [third_party/dbgeng/lib/dbgeng.lib](third_party/dbgeng/lib/dbgeng.lib)
- [third_party/dbgeng/lib/dbghelp.lib](third_party/dbgeng/lib/dbghelp.lib)

</details>



The purpose and scope of this page is to document the vendored Microsoft Debugger Engine SDK located in `third_party/dbgeng/`. This directory contains all required C/C++ header files (`dbgeng.h`, `dbghelp.h`, `DbgModel.h`, `wdbgexts.h`, `extsfns.h`, `engextcpp.hpp`, `engextcpp.cpp`) and import libraries (`dbgeng.lib`, `dbghelp.lib`) necessary to build the `windbg-decompile-ext` extension DLL without depending on an external Windows SDK or local WinDbg installation paths.

---

## 1. Core Engine and Data Model Headers

The core debugging interfaces are provided by `dbgeng.h`, `dbghelp.h`, and `DbgModel.h`. These headers expose COM-based APIs used by the extension to inspect target processes, read virtual memory, resolve symbols, and manipulate debugger state.

- `dbgeng.h` defines the primary engine interfaces such as `IDebugClient`, `IDebugControl`, `IDebugSymbols`, and `IDebugDataSpaces`, alongside engine exception codes like `ERROR_DBG_CANCELLED` and `ERROR_DBG_TIMEOUT` [third_party/dbgeng/inc/dbgeng.h:38-39]().
- `dbghelp.h` provides image help routines, structures like `LOADED_IMAGE` [third_party/dbgeng/inc/dbghelp.h:90-109](), and symbol search APIs such as `SymFindDebugInfoFile` and `SymFindFileInPath` [third_party/dbgeng/inc/dbghelp.h:143-149]().
- `DbgModel.h` defines the Debugger Data Model interfaces (`IModelObject`, `IDataModelManager`) and the `Location` structure used to encapsulate virtual address spaces and host-defined state [third_party/dbgeng/inc/DbgModel.h:40-51]().

```mermaid
graph TD
    A["ExtensionModule"] -->|uses| B["dbgeng.h"]
    A -->|uses| C["dbghelp.h"]
    A -->|uses| D["DbgModel.h"]
    B -->|defines| E["IDebugClient"]
    B -->|defines| F["IDebugControl"]
    C -->|defines| G["LOADED_IMAGE"]
    D -->|defines| H["Location"]
```
*Figure 5.1.1: Core SDK Header Dependencies and Code Entities*

Sources:
- `third_party/dbgeng/inc/dbgeng.h`
- `third_party/dbgeng/inc/dbghelp.h`
- `third_party/dbgeng/inc/DbgModel.h`

---

## 2. C++ Extension Framework (`engextcpp`)

The `engextcpp.hpp` and `engextcpp.cpp` files implement the Microsoft EngExtCpp C++ extension framework. This framework simplifies debugger extension development by translating HRESULT return codes into C++ exceptions and providing RAII-based state holders.

- **Exception Hierarchy**: Errors are routed through `ExtException` [third_party/dbgeng/inc/engextcpp.hpp:116-157]() and specialized subclasses including `ExtRemoteException`, `ExtStatusException`, `ExtInterruptException`, `ExtCheckedPointerException`, and `ExtInvalidArgumentException` [third_party/dbgeng/inc/engextcpp.hpp:159-195]().
- **State Holders**: RAII classes such as `ExtCurrentThreadHolder`, `ExtCurrentProcessHolder`, `ExtEffectiveProcessorTypeHolder`, and `ExtRadixHolder` automatically save and restore debugger context on scope exit [third_party/dbgeng/inc/engextcpp.cpp:68-178]().
- **Checked Pointers**: `ExtCheckedPointer` wraps engine interface pointers to enforce non-NULL checks and throw exceptions upon invalid access [third_party/dbgeng/inc/engextcpp.hpp:207-236]().
- **Command Dispatch**: `ExtCommandDesc` manages registered extension commands and parses argument lists [third_party/dbgeng/inc/engextcpp.cpp:186-261]().

```mermaid
graph TD
    A["ExtException"] -->|subclasses| B["ExtRemoteException"]
    A -->|subclasses| C["ExtStatusException"]
    A -->|subclasses| D["ExtInterruptException"]
    A -->|subclasses| E["ExtCheckedPointerException"]
    A -->|subclasses| F["ExtInvalidArgumentException"]
    G["ExtExtension"] -->|uses| H["ExtCheckedPointer"]
    I["ExtCurrentThreadHolder"] -->|restores| G
    J["ExtCurrentProcessHolder"] -->|restores| G
```
*Figure 5.1.2: EngExtCpp Exception and State Management Architecture*

Sources:
- `third_party/dbgeng/inc/engextcpp.hpp`
- `third_party/dbgeng/inc/engextcpp.cpp`

---

## 3. Legacy and Specialized Extension Headers

Additional compatibility headers support legacy callback signatures and kernel-mode structures:

- `wdbgexts.h` defines legacy `PWINDBG_OUTPUT_ROUTINE`, `PWINDBG_GET_EXPRESSION`, `PWINDBG_DISASM`, and `PWINDBG_READ_PROCESS_MEMORY_ROUTINE64` function pointer types [third_party/dbgexts/inc/wdbgexts.h:76-180]().
- `extsfns.h` provides definitions for known extension functions and triage structures like `DEBUG_DEVICE_OBJECT_INFO`, `DEBUG_DRIVER_OBJECT_INFO`, and `DEBUG_IRP_INFO` used when interacting with `kdexts.dll` [third_party/dbgeng/inc/extsfns.h:47-204]().

Sources:
- `third_party/dbgeng/inc/wdbgexts.h`
- `third_party/dbgeng/inc/extsfns.h`

---

## 4. Import Libraries

The extension links against the pre-compiled COFF archive import libraries located in `third_party/dbgeng/lib/`:
- `dbgeng.lib` provides import thunks for engine factory functions such as `DebugCreate`, `DebugCreateEx`, `DebugConnect`, and `DebugConnectWide` [third_party/dbgeng/lib/dbgeng.lib:3-17]().
- `dbghelp.lib` supplies symbol and image parsing entry points for debugging helper routines.

Sources:
- `third_party/dbgeng/lib/dbgeng.lib`
- `third_party/dbgeng/lib/dbghelp.lib`

---

# Page: Zydis Disassembler

# Zydis Disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/zydis/CMakeLists.txt](third_party/zydis/CMakeLists.txt)
- [third_party/zydis/LICENSE](third_party/zydis/LICENSE)
- [third_party/zydis/Makefile](third_party/zydis/Makefile)
- [third_party/zydis/README.md](third_party/zydis/README.md)
- [third_party/zydis/assets/amalgamate.py](third_party/zydis/assets/amalgamate.py)
- [third_party/zydis/assets/porting-guide-v3-v4.md](third_party/zydis/assets/porting-guide-v3-v4.md)
- [third_party/zydis/cmake/zydis-config.cmake.in](third_party/zydis/cmake/zydis-config.cmake.in)

</details>



The `windbg-decompile-ext` extension vendors Zydis v4.1.1 under `third_party/zydis/` [third_party/zydis/CMakeLists.txt:8-8] to provide high-performance, lightweight x86 and x86-64 (AMD64) instruction decoding [third_party/zydis/README.md:18-18]. Zydis operates without dynamic memory allocation (`malloc`) and is thread-safe by design [third_party/zydis/README.md:24-25], making it ideal for embedding inside the WinDbg extension runtime.

Sources: `third_party/zydis/CMakeLists.txt:8-8`, `third_party/zydis/README.md:18-25`

---

## 1. Build Options and Configuration

Zydis exposes several CMake options to tailor feature sets and build configurations [third_party/zydis/CMakeLists.txt:20-70]. Within the codebase, Zydis is typically built as a static library linking against its dependency, Zycore [third_party/zydis/CMakeLists.txt:148-154].

Key build switches defined in [third_party/zydis/CMakeLists.txt]() include:
- `ZYDIS_MINIMAL_MODE`: Forces minimal decoder runtime options [third_party/zydis/CMakeLists.txt:24-26].
- `ZYDIS_FEATURE_DECODER`: Enables instruction decoding [third_party/zydis/CMakeLists.txt:27-29].
- `ZYDIS_FEATURE_ENCODER`: Enables instruction encoding functionality [third_party/zydis/CMakeLists.txt:30-32].
- `ZYDIS_FEATURE_FORMATTER`: Enables instruction formatting [third_party/zydis/CMakeLists.txt:33-35].
- `ZYDIS_FEATURE_AVX512` and `ZYDIS_FEATURE_KNC`: Enables extended ISA instruction support [third_party/zydis/CMakeLists.txt:36-41].
- `ZYAN_SYSTEM_ZYCORE`: Controls whether to use a system-installed Zycore package or the vendored submodule path (`ZYAN_ZYCORE_PATH`) [third_party/zydis/CMakeLists.txt:73-80].

```mermaid
graph TD
    A["CMakeLists.txt"] --> B["Zydis Target Config"]
    B --> C["ZYDIS_FEATURE_DECODER"]
    B --> D["ZYDIS_FEATURE_FORMATTER"]
    B --> E["ZYDIS_FEATURE_ENCODER"]
    B --> F["locate_zycore()"]
    F --> G["Zycore Dependency"]
```
*Sources: `third_party/zydis/CMakeLists.txt:20-154`*

---

## 2. Include, Source Layout, and Amalgamation

The Zydis source tree is structured around standard public headers, internal sources, and amalgamation tooling [third_party/zydis/assets/amalgamate.py:10-17]. 

- `include/`: Public headers for consumers (`Zydis/Zydis.h`, etc.) [third_party/zydis/CMakeLists.txt:157-157].
- `src/`: Internal implementation source files [third_party/zydis/CMakeLists.txt:160-160].
- `assets/amalgamate.py`: A Python utility script that bundles public headers and internal source files into a single-header / single-source distribution (`Zydis.h` and `Zydis.c`) [third_party/zydis/assets/amalgamate.py:10-17, third_party/zydis/README.md:103-112].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["AmalgamatedDistribution"]
        S2["PublicHeaders"]
    end
    subgraph "CodeEntitySpace"
        E1["amalgamate.py"]
        E2["include/Zydis/Zydis.h"]
        E3["src/Decoder.c"]
    end
    S1 --> E1
    S2 --> E2
    E1 --> E3
```
*Sources: `third_party/zydis/assets/amalgamate.py:10-17`, `third_party/zydis/CMakeLists.txt:157-160`*

---

## 3. Tools and Testing

Zydis includes command-line utilities and test suites to verify decoding correctness [third_party/zydis/README.md:141-143, third_party/zydis/Makefile:1-28]:
- `ZydisInfo`: A command-line inspection tool used to view comprehensive metadata about specific instructions [third_party/zydis/README.md:141-143].
- Test Suite: Integrated via `ctest` in the `Makefile` and CMake targets (`ZYDIS_BUILD_TESTS`) [third_party/zydis/Makefile:26-27, third_party/zydis/CMakeLists.txt:62-64].

Sources: `third_party/zydis/README.md:141-143`, `third_party/zydis/Makefile:26-27`, `third_party/zydis/CMakeLists.txt:62-64`

---

## 4. Instruction Decoding in the Extension

The decompiler extension uses Zydis v4 APIs to parse raw machine code buffers into structured instruction representations [third_party/zydis/assets/porting-guide-v3-v4.md:26-36]. Key decoder updates utilized in v4 include:
- Separation of instruction decoding and operand decoding via functions like `ZydisDecoderDecodeInstruction` and `ZydisDecoderDecodeOperands` [third_party/zydis/assets/porting-guide-v3-v4.md:26-27].
- Structured CPU and FPU flag access masks replacing older flag arrays (`ZydisAccessedFlags`) [third_party/zydis/assets/porting-guide-v3-v4.md:34-36].
- Granular operand type identification, such as `ZYDIS_MEMOP_TYPE_VSIB` for vector SIB memory operands [third_party/zydis/assets/porting-guide-v3-v4.md:7-11].

Sources: `third_party/zydis/assets/porting-guide-v3-v4.md:7-36`

---

## 5. Zycore Support Library

Zydis relies heavily on its underlying support library, Zycore, for foundational data structures, status codes, and platform abstractions. 

For complete details on Zycore's architecture, headers, and build integration, see [Zycore Support Library](#5.2.1).

Sources: `third_party/zydis/CMakeLists.txt:73-141`

---

# Page: Zycore Support Library

# Zycore Support Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/zydis/dependencies/zycore/CMakeLists.txt](third_party/zydis/dependencies/zycore/CMakeLists.txt)
- [third_party/zydis/dependencies/zycore/README.md](third_party/zydis/dependencies/zycore/README.md)
- [third_party/zydis/dependencies/zycore/examples/String.c](third_party/zydis/dependencies/zycore/examples/String.c)
- [third_party/zydis/dependencies/zycore/examples/Vector.c](third_party/zydis/dependencies/zycore/examples/Vector.c)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Memory.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Memory.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Process.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Process.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Synchronization.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Synchronization.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Terminal.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Terminal.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/API/Thread.h](third_party/zydis/dependencies/zycore/include/Zycore/API/Thread.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Allocator.h](third_party/zydis/dependencies/zycore/include/Zycore/Allocator.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/ArgParse.h](third_party/zydis/dependencies/zycore/include/Zycore/ArgParse.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Atomic.h](third_party/zydis/dependencies/zycore/include/Zycore/Atomic.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Bitset.h](third_party/zydis/dependencies/zycore/include/Zycore/Bitset.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Comparison.h](third_party/zydis/dependencies/zycore/include/Zycore/Comparison.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Defines.h](third_party/zydis/dependencies/zycore/include/Zycore/Defines.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Format.h](third_party/zydis/dependencies/zycore/include/Zycore/Format.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Internal/AtomicGNU.h](third_party/zydis/dependencies/zycore/include/Zycore/Internal/AtomicGNU.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Internal/AtomicMSVC.h](third_party/zydis/dependencies/zycore/include/Zycore/Internal/AtomicMSVC.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/LibC.h](third_party/zydis/dependencies/zycore/include/Zycore/LibC.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/List.h](third_party/zydis/dependencies/zycore/include/Zycore/List.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Object.h](third_party/zydis/dependencies/zycore/include/Zycore/Object.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/Status.h](third_party/zydis/dependencies/zycore/include/Zycore/Status.h)
- [third_party/zydis/dependencies/zycore/include/Zycore/String.h](third_party/zydis/dependencies/zycore/include/Zycore/String.h)

</details>



## Purpose and Scope

The Zycore Support Library (`zycore-c`) is an internal, platform-independent foundation library vendored as a dependency of Zydis. It provides fundamental data types, custom macros, assertions, container abstractions (`ZyanVector`, `ZyanList`, `ZyanString`), atomic operations, memory management wrappers, and platform-specific OS abstractions (`API/Memory.h`, `API/Thread.h`, `API/Synchronization.h`) to support environments ranging from standard user-space applications to custom runtime environments without a full LibC implementation (`ZYAN_NO_LIBC`).

Sources: `third_party/zydis/dependencies/zycore/README.md:1-26`, `third_party/zydis/dependencies/zycore/CMakeLists.txt:1-173`

---

## Architecture and Core Component Mapping

The following diagram maps the high-level concepts of the Zycore support library to their concrete header implementations and data structures within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PlatformIndependentTypes"]
        B["DynamicContainers"]
        C["MemoryManagement"]
        D["SynchronizationAndAtomics"]
    end

    subgraph "CodeEntitySpace"
        A --> E["ZycoreTypesAndDefines[\"include/Zycore/Defines.h, include/Zycore/Types.h\"]"]
        B --> F["ZyanVectorAndString[\"include/Zycore/Vector.h, include/Zycore/String.h\"]"]
        C --> G["ZyanAllocator[\"include/Zycore/Allocator.h, include/Zycore/API/Memory.h\"]"]
        D --> H["ZyanAtomicAndCriticalSection[\"include/Zycore/Atomic.h, include/Zycore/API/Synchronization.h\"]"]
    end
```
Sources: `third_party/zydis/dependencies/zycore/CMakeLists.txt:146-173`, `third_party/zydis/dependencies/zycore/README.md:9-26`

---

## Core Types, Status Codes, and Assertions

Zycore defines an independent type system (`ZyanU8`, `ZyanI32`, `ZyanUSize`, `ZyanBool`) and error handling mechanism (`ZyanStatus`). 
- Status codes are checked using helper macros like `ZYAN_CHECK()` which inspects a `ZyanStatus` return value and returns early on failure.
- Assertions are controlled via `ZYAN_ASSERT()` and can be forced active even in release builds via the `ZYAN_FORCE_ASSERTS` configuration flag.

Sources: `third_party/zydis/dependencies/zycore/CMakeLists.txt:31-64`, `third_party/zydis/dependencies/zycore/README.md:11-18`, `third_party/zydis/dependencies/zycore/examples/String.c:48-55`

---

## Containers and Strings

Zycore provides type-safe container structures that manage their own memory allocations or operate over static buffers:

- **`ZyanString` and `ZyanStringView`**: Managed text buffers (`include/Zycore/String.h`) supporting dynamic growth, custom buffer initialization via `ZyanStringInitCustomBuffer`, and efficient read-only views via `ZyanStringView`.
- **`ZyanVector`**: Dynamic contiguous array (`include/Zycore/Vector.h`) supporting push/pop operations, binary search (`ZyanVectorBinarySearch`), and custom growth factors.
- **`ZyanList`**: Doubly-linked list container (`include/Zycore/List.h`).
- **`ZyanBitset`**: Packed bit array (`include/Zycore/Bitset.h`).

```mermaid
graph TD
    subgraph "ContainerWorkflow"
        I["ZyanStringInit[\"examples/String.c:101-101\"]"] --> J["ZyanStringAppend[\"examples/String.c:81-81\"]"]
        J --> K["ZyanStringGetData[\"examples/String.c:50-50\"]"]
        K --> L["ZyanStringDestroy[\"examples/String.c:105-105\"]"]
        
        M["ZyanVectorPushBack[\"examples/Vector.c:100-100\"]"] --> N["ZyanVectorDeleteRange[\"examples/Vector.c:105-105\"]"]
        N --> O["ZyanVectorBinarySearch[\"examples/Vector.c:186-187\"]"]
    end
```
Sources: `third_party/zydis/dependencies/zycore/examples/String.c:48-122`, `third_party/zydis/dependencies/zycore/examples/Vector.c:89-197`, `third_party/zydis/dependencies/zycore/CMakeLists.txt:158-168`

---

## Memory Management and Allocator

Memory allocation is virtualized via the `ZyanAllocator` abstraction (`include/Zycore/Allocator.h`). 

- **`ZyanAllocator`**: Defines function pointers for allocation (`allocate`), reallocation (`reallocate`), and deallocation (`deallocate`).
- **`ZyanAllocatorDefault()`**: Returns the default heap allocator relying on standard LibC memory routines when available.
- **Platform Virtual Memory API**: `include/Zycore/API/Memory.h` exposes wrappers around OS-specific primitives like `ZyanMemoryVirtualProtect` and `ZyanMemoryVirtualFree` for page-level protection changes and memory release.

Sources: `third_party/zydis/dependencies/zycore/include/Zycore/Allocator.h:46-132`, `third_party/zydis/dependencies/zycore/include/Zycore/API/Memory.h:56-130`, `third_party/zydis/dependencies/zycore/examples/String.c:128-177`

---

## Concurrency, Atomics, and Synchronization

To support multi-threaded disassembler pipelines and thread-safe caches, Zycore implements cross-compiler atomic primitives and synchronization constructs:

- **Atomics (`include/Zycore/Atomic.h`)**: Wraps 32-bit (`ZyanAtomic32`), 64-bit (`ZyanAtomic64`), and pointer-sized (`ZyanAtomicPointer`) variables, supplying compare-and-swap operations (`ZyanAtomicCompareExchange`), increments, and decrements.
- **Critical Sections (`include/Zycore/API/Synchronization.h`)**: Cross-platform mutex encapsulation mapping to `CRITICAL_SECTION` on Windows and `pthread_mutex_t` on POSIX systems via `ZyanCriticalSectionInitialize`, `ZyanCriticalSectionEnter`, and `ZyanCriticalSectionLeave`.
- **Thread Local Storage (`include/Zycore/API/Thread.h`)**: Abstracts thread identification (`ZyanThreadId`) and TLS slots (`ZyanThreadTlsIndex`).

Sources: `third_party/zydis/dependencies/zycore/include/Zycore/Atomic.h:49-68,150-180`, `third_party/zydis/dependencies/zycore/include/Zycore/API/Synchronization.h:48-121`, `third_party/zydis/dependencies/zycore/include/Zycore/API/Thread.h:48-164`

---

## LibC Abstraction and Platform APIs

When building under `ZYAN_NO_LIBC`, Zycore provides internal fallbacks. When LibC is present, it exposes auxiliary OS integration layers:

- **Process Utilities (`include/Zycore/API/Process.h`)**: Implements instruction cache flushing via `ZyanProcessFlushInstructionCache`.
- **Terminal Control (`include/Zycore/API/Terminal.h`)**: Manages ANSI/VT100 escape sequences and TTY detection (`ZyanTerminalEnableVT100`, `ZyanTerminalIsTTY`).
- **Argument Parsing (`include/Zycore/ArgParse.h`)**: Provides robust command-line argument parsing routines (`ZyanArgParse`, `ZyanArgParseEx`) supporting boolean flags, value parameters, and required checks.

Sources: `third_party/zydis/dependencies/zycore/include/Zycore/API/Process.h:54-63`, `third_party/zydis/dependencies/zycore/include/Zycore/API/Terminal.h:109-152`, `third_party/zydis/dependencies/zycore/include/Zycore/ArgParse.h:51-165`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [include/decomp/analyzer.h](include/decomp/analyzer.h)
- [include/decomp/pseudo_tokens.h](include/decomp/pseudo_tokens.h)
- [include/decomp/types.h](include/decomp/types.h)
- [include/decomp/verifier.h](include/decomp/verifier.h)

</details>



## Purpose and Scope

This glossary defines codebase-specific terms, architectural concepts, data structures, and external integrations used throughout `windbg-decompile-ext`. Each entry links to relevant definitions, files, and classes within the codebase to serve as a technical reference for developers working with the extension and shared analysis library (`decomp_shared`).

Sources: `README.md:1-46` [README.md:1-46]

---

## 1. Core Analyzer & Fact Structures

### AnalysisFacts
`AnalysisFacts` is the primary aggregate data structure produced by the local analysis pipeline. It encapsulates all recovered metadata for a target function, including basic blocks, disassembled instructions, stack frame facts, memory accesses, type hints, call targets, and evidence graphs.
- **Defined in**: `[include/decomp/types.h:1-279]()`
- **Builder**: `BuildAnalysisFacts(...)` in `[include/decomp/analyzer.h:11-20]()`

### EvidenceGraph
A unified graph structure that links high-signal analyzer facts, PDB metadata, and observed debugger behavior back to specific instruction addresses and basic blocks (`BasicBlock`). Nodes and edges represent semantic relationships, enabling the verifier and prompt generator to cross-reference claims against concrete code sites.
- **Defined in**: `[ROADMAP.md:52-57]()`, `[README.md:34]()`
- **Refresher**: `RefreshEvidenceGraph(AnalysisFacts& facts)` in `[include/decomp/analyzer.h:23-23]()`

### SSA-lite
A lightweight static single assignment (SSA) style recovery mechanism tailored for x64 assembly. It tracks incoming register arguments, stack-slot locals, merge candidates (`ValueMerge`), and normalized branch conditions without full-blown SSA dominance frontier computation.
- **Referenced in**: `[README.md:23-23]()`, `[ROADMAP.md:21-21]()`

### ir_values
Low-level intermediate representation (IR) value facts generated during analysis. Each `IrValue` captures definition sites, target registers/locals, expression strings, canonicalized copies/constants, and use-def chain linkages (`uses`).
- **Defined in**: `[include/decomp/types.h:217-231]()`
- **Referenced in**: `[README.md:24-24]()`

### block_value_states
Per-block reaching definitions maintaining `LiveIn` and `LiveOut` sets of register and stack-slot values (`ReachingValue`). This structure tracks converged variable states across basic block boundaries to assist alias analysis and verifier checks.
- **Defined in**: `[include/decomp/types.h:242-249]()`
- **Referenced in**: `[ROADMAP.md:63-63]()`

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Concept"]
    A["Per-Block Reaching Definitions"] --> B["Live-In and Live-Out Variables"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
    C["decomp::BlockValueState"] --> D["std::vector<decomp::ReachingValue> LiveIn"]
    C --> E["std::vector<decomp::ReachingValue> LiveOut"]
    D --> F["decomp::ReachingValue"]
    E --> F
    end
    A -.-> C
    Sources: [include/decomp/types.h:233-249](), [ROADMAP.md:59-65]()
```

Sources: `[include/decomp/analyzer.h:11-23]()`, `[include/decomp/types.h:217-249]()`, `[README.md:23-34]()`, `[ROADMAP.md:52-65]()`

---

## 2. Control Flow, ABI, and Semantics

### control_flow regions
Dominator-backed control flow structures representing natural loops, if/else branch candidates, switch statements, and irreducible control flow. Rather than relying solely on raw basic block jumps, control flow regions structure the CFG hierarchically.
- **Referenced in**: `[README.md:26-26]()`, `[ROADMAP.md:67-70]()`

### ABI facts
Metadata capturing the Microsoft x64 calling convention mechanics. This includes shadow/home slots, stack pointer deltas (`StackPointerFact`), prolog/epilog recognition, tail calls, thunks, import-wrapper candidates, and SIMD/FP argument registers (`xmm0` through `xmm3`).
- **Defined in**: `[include/decomp/types.h:71-88]()`
- **Referenced in**: `[README.md:27-28]()`

### type_hints
Inferred type constraints associated with pointer-like values, stack locals, structure field offsets, scaled-index arrays, enum-like comparisons, bitflag tests, and vtable access patterns.
- **Referenced in**: `[README.md:29-29]()`, `[ROADMAP.md:72-74]()`

### idioms
Recognized assembly patterns and library signatures, including memory/string helper routines, security cookies (`__security_cookie`), stack probes (`__chkstk`), heap allocators, aggregate initializers, and RIP-relative global/import loads.
- **Referenced in**: `[README.md:30-30]()`

### callee_summaries & CallTargetInfo
`CallTargetInfo` and interprocedural callee summaries describe direct calls, register/memory indirect calls, virtual call targets, return types, parameter models, side effects, memory effects, and ownership hints.
- **Referenced in**: `[README.md:31-31]()`, `[ROADMAP.md:77-79]()`

Sources: `[include/decomp/types.h:71-138]()`, `[README.md:26-31]()`, `[ROADMAP.md:67-79]()`

---

## 3. Presentation, Processing, and Verification

### pseudo tokens
Lexed structural elements of generated pseudo-C code (`PseudoCodeToken`). Used by the extension and DML renderers for syntax highlighting and symbol navigation.
- **Defined in**: `[include/decomp/pseudo_tokens.h:9-11]()`
- **Referenced in**: `[README.md:36-36]()`

### DML
Desktop Markup Language used by WinDbg to render clickable hyperlinks, colored text, and structured tables in the debugger output window. The extension uses DML for entry point, basic block, evidence, and call-target navigation.
- **Referenced in**: `[README.md:36-36]()`, `[ROADMAP.md:41-41]()`

### DbgEng
Microsoft's Debugger Engine API (`dbgeng.h`, `dbghelp.h`) used by `src/extension` to interact with live memory, symbols, stack frames, and modules in WinDbg.
- **Referenced in**: `[README.md:20-20]()`, `[README.md:50-55]()`

### TTD
Time Travel Debugging. Observed behavior facts derived from execution history, such as register argument samples, memory write hotspots, and query suggestions when debugging under a TTD trace.
- **Referenced in**: `[README.md:40-40]()`, `[ROADMAP.md:80-83]()`

### Zydis & Zycore
`Zydis` is the vendored x86/x64 disassembler library used to decode instruction bytes into stable mnemonics and operands (`DisassembledInstruction`). `Zycore` is Zydis's foundational support library providing vector, string, status, and allocator primitives.
- **Referenced in**: `[README.md:15-21]()`, `[ROADMAP.md:17-17]()`

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Concept"]
    A["LLM Output Verification"] --> B["Detecting Pseudo-C Rule Violations"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
    C["decomp::VerifyResponse"] --> D["decomp::VerifyReport"]
    E["decomp::BuildSuggestedFixes"] --> D
    F["decomp::VerifyResponse VerifyResponse"] --> C
    end
    A -.-> C
    Sources: [include/decomp/verifier.h:9-12]()
```

### OLLVM deobfuscation
Analysis capabilities targeting OLLVM-style control-flow flattening, bogus control-flow predicates, and scalar instruction substitution idioms. Controlled via `/deobf:on|off`.
- **Referenced in**: `[README.md:32-33]()`, `[ROADMAP.md:27-28, 88-93]()`

### chunked pass
A multi-pass analysis and prompting strategy used for large functions that exceed single-prompt token limits or instruction thresholds, breaking analysis into block chunks and merging results.
- **Referenced in**: `[README.md:83-83]()`, `[ROADMAP.md:29-29]()`

### verifier issues
Errors, warnings, or confidence penalties produced by `VerifyResponse` when generated pseudo-C violates recovered constraints (e.g., mismatching call arity, use-before-def, dead stores, broken return paths, or invalid branch targets).
- **Defined in**: `[include/decomp/verifier.h:9-9]()`
- **Referenced in**: `[README.md:45-45]()`, `[ROADMAP.md:84-86]()`

### /fix overrides
User correction command switches (`/fix:type`, `/fix:field`, `/fix:rename`, `/fix:noreturn`) that inject high-confidence constraints into the analysis pipeline to override heuristics or private PDB gaps.
- **Referenced in**: `[README.md:38-38]()`, `[ROADMAP.md:73-73]()`

### artifact cache
Local caching layer for analysis results, prompts, and callee summaries, enabling fast replay via `/view:last:*` and persistent cache lookups.
- **Referenced in**: `[README.md:83-83]()`, `[ROADMAP.md:77-79]()`

### decomp.llm.json
The external configuration file governing LLM client settings, including API endpoints, provider types, model names, request timeouts, chunking thresholds, and UI display themes.
- **Referenced in**: `[README.md:65-65]()`

### doctor mode
A diagnostic command mode invoked via `!decomp /doctor` or `!decomp /doctor:net` that inspects extension load status, configuration paths, provider parameters, DML support, and session attributes without executing target analysis or calling network endpoints.
- **Referenced in**: `[README.md:58-65]()`

Sources: `[include/decomp/pseudo_tokens.h:9-11]()`, `[include/decomp/verifier.h:9-12]()`, `[README.md:15-83]()`, `[ROADMAP.md:27-86]()`