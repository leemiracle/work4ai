<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · page 2 Extension Module (src/extension) · fetched 2026-11-16 -->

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

