<!-- source: DeepWiki mcp.deepwiki.com · repo L4ys/IDA-WPP-Remover · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [preview.gif](preview.gif)
- [wpp_remover.py](wpp_remover.py)

</details>



## Purpose and Scope

`IDA-WPP-Remover` is an IDA Pro plugin designed to remove Windows Performance Profiling (`WPP`) tracing calls from Hex-Rays decompiler output [README.md:1-6](). By eliminating these repetitive instrumentation calls, the plugin significantly improves the readability of pseudocode during binary analysis [README.md:1-6](). The plugin activates automatically upon detecting a Windows PE file and integrates a context-menu toggle directly into the Hex-Rays pseudocode view [README.md:10-11, 30-33].

For detailed instructions on setting up the plugin across platforms, see [Installation and Setup](#1.1). For details on utilizing the context menu action and viewing decompilation differences, see [Usage and UI](#1.2).

Sources: [README.md:1-6](), [wpp_remover.py:103-105]()

---

## The Problem: WPP Tracing Clutter

Windows binaries that utilize software tracing frequently invoke specialized logging functions (typically prefixed with `WPP_SF_`). These functions pass format strings, activity guids, and various arguments to tracing providers. When decompiled via Hex-Rays, every logging statement expands into bulky, repetitive function calls that obscure the actual control flow and business logic of the target function. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WindowsTracingCalls"] --> B["DecompilerClutter"]
    end
    subgraph "CodeEntitySpace"
        C["f_PE"] --> D["wpp_remover_optimizer_t"]
        D --> E["WPP_SF_*"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Bridging binary tracing concepts to `wpp_remover_optimizer_t` and `WPP_SF_*` targets.*

Sources: [README.md:37-39](), [wpp_remover.py:18-22]()

---

## The Solution: Microcode Optimization Pass

The plugin solves this clutter problem by implementing a custom Hex-Rays microcode optimization pass via `wpp_remover_optimizer_t` [README.md:37-39](), [wpp_remover.py:7-11](). During the microcode generation phase, the optimizer inspects instruction blocks (`optblock_t`) for call instructions (`m_call`) referencing global variables (`mop_v`) whose resolved names begin with `"WPP_SF_"` [wpp_remover.py:18-20](). 

When a match is found, the instruction is replaced with a NOP (`make_nop`), effectively scrubbing the telemetry boilerplate before the high-level C pseudocode is generated [README.md:37-39](), [wpp_remover.py:21]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        F["MicrocodePass"] --> G["InstructionReplacement"]
    end
    subgraph "CodeEntitySpace"
        H["optblock_t"] --> I["m_call"]
        I --> J["mop_v"]
        J --> K["make_nop"]
    end
    
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Microcode optimization pipeline mapping `optblock_t` traversal to `make_nop` substitution.*

Sources: [README.md:37-39](), [wpp_remover.py:7-25]()

---

## Child Pages

- [Installation and Setup](#1.1) — Covers installation procedures using `hcli` or manual file placement into IDA Pro plugin directories, alongside platform compatibility requirements [README.md:12-29]().
- [Usage and UI](#1.2) — Covers the 'Toggle WPP Remover' context menu integration within the pseudocode view widget and expected visual outcomes [README.md:30-35](), [wpp_remover.py:27-35]().

Sources: [README.md:12-35](), [wpp_remover.py:27-35]()

---

