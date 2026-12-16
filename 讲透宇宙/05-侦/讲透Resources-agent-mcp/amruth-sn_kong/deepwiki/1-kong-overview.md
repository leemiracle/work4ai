<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 1 Kong Overview · fetched 2026-11-16 -->

# Kong Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARKS.md](BENCHMARKS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [assets/github-banner.png](assets/github-banner.png)
- [assets/kong-demo.gif](assets/kong-demo.gif)
- [assets/kong-logo-sm.png](assets/kong-logo-sm.png)
- [assets/kong-logo.png](assets/kong-logo.png)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a high-level introduction to Kong, an AI-powered reverse engineering system that automates the analysis of stripped binaries. It covers Kong's core purpose, key capabilities, system architecture, and primary workflows. For installation instructions and environment setup, see [Getting Started](). For detailed documentation of individual components and pipeline phases, see [System Architecture]() and [Core Components]().

## What is Kong?

Kong is an automated reverse engineering system that recovers high-level context from stripped binaries. When a binary is compiled without debug symbols, it loses all function names, type information, variable names, and struct layouts—leaving only raw assembly and machine-generated identifiers like `FUN_00401a30`. Kong uses a combination of static analysis (via Ghidra), machine learning (via XDA), and LLM-driven inference (via Claude/GPT-4o) to recover this lost context, transforming opaque binaries back into readable, well-named code.

### The Problem: Context Recovery is Time-Intensive

Reverse engineering stripped binaries is mechanically simple but time-intensive. The core challenge is pattern matching: recognizing standard library functions, inferring types from usage patterns, and propagating names through call graphs. These tasks are repetitive and follow predictable patterns, making them ideal candidates for automation. However, simply pointing an LLM at raw decompiler output produces poor results because the model lacks:

- **Calling context**: What functions call this function, and what do they already know?
- **Cross-reference information**: What strings, data, and code paths reference this function?
- **Structural context**: How does this function fit into the binary's overall architecture?

### Kong's Solution: Context-Rich, Ordered Analysis

Kong solves this by orchestrating a multi-phase pipeline that:

1. **Builds rich context** from Ghidra's program database (call graphs, cross-references, string references, data flow).
2. **Orders analysis by dependency**, processing leaf functions first so callers benefit from already-named callees [README.md:39-40]().
3. **Matches known patterns** via signature databases before expensive LLM inference [README.md:42-42]().
4. **Deobfuscates** heavily protected functions using an agentic pipeline [README.md:44-44]().
5. **Synthesizes globally** across all functions to unify naming conventions and type definitions [README.md:41-41]().

The result is a binary where `FUN_00401a30` becomes `parse_http_header`, with recovered structs, parameter names, and calling conventions—all without manual intervention [README.md:19-20]().

**Sources:** [README.md:16-28](), [README.md:35-46]()

## Key Capabilities

### Core Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Fully Autonomous Pipeline** | Single-command execution of Triage → Analysis → Cleanup → Synthesis → Export | [`kong/agent/supervisor.py`]() |
| **In-Process Ghidra Integration** | Direct access to Ghidra's program database via PyGhidra/JPype, no RPC overhead | [`kong/ghidra/client.py`]() |
| **Call-Graph-Ordered Analysis** | Bottom-up processing ensures callees are named before callers | [`kong/agent/queue.py`]() |
| **Rich Context Windows** | LLM prompts include decompilation + cross-refs + caller/callee signatures | [`kong/agent/analyzer.py`]() |
| **Signature Matching** | Known stdlib/crypto functions identified by pattern, skipping LLM inference | [`kong/agent/signatures.py`]() |
| **Agentic Deobfuscation** | Detects and removes control flow flattening, bogus control flow, VM protection | [`kong/deobfuscation/`]() |
| **Semantic Synthesis** | Post-analysis pass unifies naming conventions and synthesizes struct definitions | [`kong/synthesis/semantic.py`]() |
| **Syntactic Normalization** | Cleans decompiler artifacts (modulo recovery, negative literals) before LLM | [`kong/normalizer/syntactic.py`]() |
| **Cost Tracking** | Per-model token usage and cost estimation with prompt caching support | [`kong/llm/client.py`]() |
| **Evaluation Framework** | Built-in scoring against ground-truth source code | [`kong/evals/harness.py`]() |
| **XDA Subsystem** | ML-based function boundary detection and binary classification | [`kong-ml/`]() |

### User Interfaces

Kong provides two execution modes:

- **Headless Mode**: CLI-based execution with event streaming to console, suitable for CI/automation [README.md:37-37]().
- **TUI Mode**: Interactive terminal UI with real-time progress, pause/resume controls, and event visualization [README.md:33-33]().

Both modes are driven by the same backend pipeline orchestrated by the `Supervisor` class.

**Sources:** [README.md:35-48](), [pyproject.toml:22-33]()

## System Architecture

### High-Level Component Map

The following diagram maps Kong's logical components to their code implementations:

Title: Kong System Component Map
```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Entry Point<br/>'kong/__main__.py'<br/>click.group()"]
        TUI["TUI Application<br/>'kong/tui/app.py'<br/>KongApp(Textual.App)"]
    end
    
    subgraph "Configuration Layer"
        KongConfig["'KongConfig'<br/>kong/config.py<br/>binary_path, output_dir, headless"]
        GhidraConfig["'GhidraConfig'<br/>kong/config.py<br/>install_dir, java_home"]
        OutputConfig["'OutputConfig'<br/>kong/config.py<br/>formats, write_source"]
    end
    
    subgraph "Orchestration Core"
        Supervisor["'Supervisor'<br/>kong/agent/supervisor.py<br/>Five-phase pipeline controller"]
        EventBus["Event System<br/>kong/agent/events.py<br/>Phase, AnalysisEvent"]
    end
    
    subgraph "Analysis Agents"
        Triage["'run_triage()'<br/>kong/agent/triage.py<br/>Function enumeration"]
        Analyzer["'Analyzer'<br/>kong/agent/analyzer.py<br/>LLM-driven analysis"]
        Queue["'WorkQueue'<br/>kong/agent/queue.py<br/>BFS call graph ordering"]
        Signatures["'match_signatures()'<br/>kong/agent/signatures.py<br/>stdlib.json, crypto.json"]
        Deobfuscator["Deobfuscation Pipeline<br/>kong/deobfuscation/<br/>Control flow analysis"]
        XDA["XDA ML Subsystem<br/>kong-ml/<br/>Function Boundary Detection"]
    end
    
    subgraph "Post-Processing"
        Cleanup["'run_cleanup()'<br/>kong/agent/cleanup.py<br/>Type unification"]
        Synthesis["'SemanticSynthesizer'<br/>kong/synthesis/semantic.py<br/>Cross-function refinement"]
        Export["'export_results()'<br/>kong/export/source.py<br/>analysis.json, decompiled.c"]
    end
    
    subgraph "External Service Clients"
        GhidraClient["'GhidraClient'<br/>kong/ghidra/client.py<br/>launch_ghidra(), get_function_info()"]
        LLMClient["'AnthropicClient' / 'OpenAIClient'<br/>kong/llm/client.py<br/>analyze_function(), track_usage()"]
    end
    
    CLI --> KongConfig
    CLI --> Supervisor
    TUI --> Supervisor
    
    KongConfig --> Supervisor
    GhidraConfig --> GhidraClient
    OutputConfig --> Export
    
    Supervisor --> EventBus
    Supervisor --> Triage
    Supervisor --> Analyzer
    Supervisor --> Cleanup
    Supervisor --> Synthesis
    Supervisor --> Export
    
    Triage --> GhidraClient
    Triage --> Signatures
    Triage --> Queue
    Triage --> XDA
    
    Analyzer --> GhidraClient
    Analyzer --> LLMClient
    Analyzer --> Deobfuscator
    Analyzer --> Queue
    
    Cleanup --> GhidraClient
    Synthesis --> LLMClient
    Export --> GhidraClient
    
    EventBus --> CLI
    EventBus --> TUI
```

**Sources:** [README.md:72-114](), [kong/__main__.py:41-41](), [pyproject.toml:40-41]()

### Five-Phase Pipeline Architecture

The `Supervisor` class in [`kong/agent/supervisor.py`]() orchestrates a strictly sequential five-phase pipeline [README.md:74-75]():

Title: Kong Five-Phase Pipeline Flow
```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    state Initialization {
        [*] --> LoadConfig
        LoadConfig --> LaunchGhidra
        LaunchGhidra --> CreateSupervisor
        CreateSupervisor --> [*]
    }
    
    Initialization --> Phase1_Triage
    
    state Phase1_Triage {
        [*] --> enumerate_functions
        enumerate_functions --> match_signatures
        match_signatures --> build_call_graph
        build_call_graph --> classify_functions
        classify_functions --> build_work_queue
        build_work_queue --> [*]
    }
    
    Phase1_Triage --> Phase2_Analysis
    
    state Phase2_Analysis {
        [*] --> pop_from_queue
        pop_from_queue --> check_signature_matched
        check_signature_matched --> skip_function: Matched
        check_signature_matched --> build_context: Unmatched
        build_context --> normalize_decompilation
        normalize_decompilation --> check_obfuscation
        check_obfuscation --> run_deobfuscation: Detected
        check_obfuscation --> call_llm: Clean
        run_deobfuscation --> call_llm
        call_llm --> parse_response
        parse_response --> writeback_to_ghidra
        writeback_to_ghidra --> cache_result
        skip_function --> cache_result
        cache_result --> pop_from_queue: More functions
        cache_result --> [*]: Queue empty
    }
    
    Phase2_Analysis --> Phase3_Cleanup
    
    state Phase3_Cleanup {
        [*] --> unify_struct_types
        unify_struct_types --> retry_failed_signatures
        retry_failed_signatures --> [*]
    }
    
    Phase2_Analysis --> Phase4_Synthesis
    
    state Phase4_Synthesis {
        [*] --> gather_all_functions
        gather_all_functions --> unify_global_variables
        unify_global_variables --> synthesize_struct_definitions
        synthesize_struct_definitions --> refine_function_names
        refine_function_names --> [*]
    }
    
    Phase4_Synthesis --> Phase5_Export
    
    state Phase5_Export {
        [*] --> aggregate_results
        aggregate_results --> write_analysis_json
        write_analysis_json --> write_decompiled_c
        write_decompiled_c --> update_ghidra_database
        update_ghidra_database --> [*]
    }
    
    Phase5_Export --> Complete
    Complete --> [*]
```

**Sources:** [README.md:76-114](), [README.md:117-124]()

## External Dependencies and Data Flow

Kong interfaces with Ghidra for binary analysis and LLM providers (Anthropic/OpenAI) for inference.

Title: Data Flow and Service Interaction
```mermaid
flowchart TD
    subgraph "Input Sources"
        Binary["Stripped Binary<br/>ELF/PE/Mach-O"]
        APIKey["ANTHROPIC_API_KEY / OPENAI_API_KEY"]
        SignatureDB["'stdlib.json' / 'crypto.json'"]
    end
    
    subgraph "Ghidra Stack"
        PyGhidra["'pyghidra' Bridge"]
        GhidraClient["'GhidraClient'<br/>kong/ghidra/client.py"]
        ProgramDB["'FlatProgramAPI'<br/>Ghidra Database"]
    end
    
    subgraph "Analysis Pipeline"
        Supervisor["'Supervisor'<br/>kong/agent/supervisor.py"]
        WorkQueue["'WorkQueue'<br/>BFS Call Graph Order"]
        ContextBuilder["'Analyzer._build_context()'"]
    end
    
    subgraph "LLM Stack"
        LLMClient["'AnthropicClient' / 'OpenAIClient'"]
        ClaudeAPI["Claude-3.5-Sonnet / Opus"]
        GPT4o["GPT-4o"]
        TokenTracker["'track_usage()'"]
    end
    
    subgraph "Output Artifacts"
        AnalysisJSON["'analysis.json'"]
        DecompiledC["'decompiled.c'"]
    end
    
    Binary --> GhidraClient
    GhidraClient --> ProgramDB
    
    ProgramDB --> Supervisor
    Supervisor --> WorkQueue
    WorkQueue --> ContextBuilder
    
    SignatureDB --> Supervisor
    ContextBuilder --> LLMClient
    APIKey --> LLMClient
    LLMClient --> ClaudeAPI
    LLMClient --> GPT4o
    
    LLMClient --> TokenTracker
    TokenTracker --> Supervisor
    
    Supervisor --> AnalysisJSON
    ProgramDB --> DecompiledC
```

**Sources:** [README.md:104-124](), [pyproject.toml:22-33]()

## Technology Stack

Kong is built on the following core technologies:

| Component | Library | Version | Purpose |
|-----------|---------|---------|---------|
| **Runtime** | Python | 3.11+ | Core language [pyproject.toml:7-7]() |
| **Binary Analysis** | Ghidra | 11.x | NSA reverse engineering platform [README.md:38-38]() |
| **Python-Java Bridge** | JPype | 1.6.0+ | Enable PyGhidra integration [pyproject.toml:31-31]() |
| **Ghidra Bindings** | PyGhidra | 2.2.1+ | Python interface to Ghidra [pyproject.toml:30-30]() |
| **LLM Clients** | Anthropic / OpenAI | 0.40+ / 1.0+ | Inference API wrappers [pyproject.toml:25-26]() |
| **Symbolic Analysis** | Z3-solver | 4.12+ | Deobfuscation constraint solving [pyproject.toml:29-29]() |
| **CLI Framework** | Click | 8.1+ | Command-line interface [pyproject.toml:23-23]() |
| **TUI Framework** | Textual | 1.0+ | Terminal user interface [pyproject.toml:27-27]() |
| **Binary Parsing** | LIEF | 0.15+ | PE/ELF/Mach-O format parsing [pyproject.toml:28-28]() |
| **ML Inference** | kong-ml (Rust) | - | XDA model for boundary detection |

**Sources:** [pyproject.toml:22-33](), [README.md:35-48]()

## Case Study: liblzma Backdoor

Kong's effectiveness is demonstrated by its autonomous analysis of the XZ backdoor (CVE-2024-3094). In a stripped binary with 558 functions, Kong reconstructed the full kill chain in **15 minutes** for **$6.63** [BENCHMARKS.md:9-9]().

- **Functions Analyzed**: 355 / 396 queued [BENCHMARKS.md:13-13]().
- **Confidence**: 87% high confidence (>=80%) [BENCHMARKS.md:14-14]().
- **Findings**: Reconstructed `init_rsa_public_decrypt`, `function_hook_replace`, and `chacha20_encrypt` [BENCHMARKS.md:22-28]().

**Sources:** [BENCHMARKS.md:1-48]()

---

