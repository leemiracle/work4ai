<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · page 1 Overview · fetched 2026-11-16 -->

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

