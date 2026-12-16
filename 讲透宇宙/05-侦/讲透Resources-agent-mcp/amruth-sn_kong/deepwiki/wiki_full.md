# Page: Kong Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__main__.py](kong/__main__.py)
- [kong/banner.py](kong/banner.py)
- [kong/config.py](kong/config.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_config.py](tests/test_config.py)
- [uv.lock](uv.lock)

</details>



This document provides a practical guide to installing Kong and running your first binary analysis. It covers system requirements, environment setup, and the basic workflow from configuration through analysis execution. For detailed installation instructions, see [Installation and Dependencies](#2.1). For a complete tutorial with example output, see [Quick Start Guide](#2.2).

---

## Purpose and Scope

Kong is an AI-powered reverse engineering system that analyzes stripped binaries and produces annotated source code, structured metadata, and updated Ghidra projects. This page walks you through the initial setup process and your first analysis workflow. We focus on the three essential steps:

1. **Environment validation** — Ensuring Ghidra, JDK, and API credentials are properly configured
2. **Setup command** — Running `kong setup` to verify your environment
3. **First analysis** — Executing `kong analyze` on a test binary

For information about the internal analysis pipeline, see [Five-Phase Pipeline](#3.2). For advanced configuration options, see [Configuration Management](#10.3).

---

## System Requirements

Kong requires specific external dependencies before it can analyze binaries. The system has three critical components that must be properly configured:

| Component | Requirement | Purpose | Auto-Detection |
|-----------|------------|---------|----------------|
| **Python** | 3.11+ | Runtime environment | Via interpreter |
| **Ghidra** | 11.x | Binary analysis platform | ENV or Homebrew |
| **JDK** | 21+ | Required by Ghidra | JAVA_HOME or system |
| **LLM API** | Valid key | LLM analysis engine | `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` |
| **Python Libraries** | See below | Core dependencies | pip/poetry/uv |

### Python Dependencies

```
Title: Core Python Dependencies
```

| Library | Version | Purpose |
|---------|---------|---------|
| `pyghidra` | 2.2.1+ | Ghidra Python bindings |
| `jpype1` | 1.6.0+ | Java-Python bridge |
| `anthropic` | 0.40+ | Anthropic (Claude) API client |
| `openai` | 1.0+ | OpenAI (GPT) API client |
| `click` | 8.1+ | CLI framework |
| `textual` | 1.0+ | TUI interface |
| `rich` | 13.0+ | Terminal formatting |
| `lief` | 0.15+ | Binary parsing |
| `z3-solver` | 4.12+ | Deobfuscation engine |
| `json-repair` | 0.58.5+ | Repair malformed JSON from LLMs |

**Sources:** [pyproject.toml:22-33]()

---

## CLI Command Structure

Kong provides four commands through its CLI interface. Understanding this structure helps navigate the initial setup workflow.

```mermaid
graph TB
    CLI["kong CLI<br/>(kong.__main__.cli)"]
    
    Setup["kong setup<br/>@cli.command()<br/>Guided configuration"]
    Info["kong info<br/>@cli.command()<br/>Binary inspection"]
    Analyze["kong analyze<br/>@cli.command()<br/>Full analysis pipeline"]
    Eval["kong eval<br/>@cli.command(name='eval')<br/>Quality assessment"]
    
    CLI --> Setup
    CLI --> Info
    CLI --> Analyze
    CLI --> Eval
    
    Setup --> CheckAPIKey["check_api_key()<br/>kong.banner:88-90"]
    Setup --> GhidraConfig["GhidraConfig()<br/>kong.config:26-34"]
    
    Info --> GhidraClient["GhidraClient<br/>kong.ghidra.client"]
    
    Analyze --> Supervisor["Supervisor<br/>kong.agent.supervisor"]
    Analyze --> CreateLLMClient["create_llm_client()<br/>kong.__main__:56-74"]
    
    Eval --> eval_score["eval_score()<br/>kong.evals.harness"]
```

**Sources:** [kong/__main__.py:56-74](), [kong/__main__.py:129-150](), [kong/__main__.py:191-210](), [kong/__main__.py:213-239](), [kong/__main__.py:242-269](), [kong/banner.py:88-90](), [kong/config.py:26-34]()

---

## Environment Setup Workflow

Before running any analysis, Kong validates your environment through the `kong setup` command. This interactive workflow checks for required dependencies and provides installation guidance.

```mermaid
stateDiagram-v2
    [*] --> RunSetup: kong setup
    
    RunSetup --> CheckAPIKey: Execute setup()
    
    state CheckAPIKey {
        [*] --> GetEnabledProviders: get_enabled_providers()
        GetEnabledProviders --> LoopProviders: For each provider (Anthropic, OpenAI, Custom)
        LoopProviders --> LoadDotenv: _load_dotenv(provider)
        LoadDotenv --> EnvCheck: check_api_key(provider)
        EnvCheck --> KeyFound: API key found for provider
        EnvCheck --> PromptUser: Key missing for provider
        
        PromptUser --> SelectProvider: User selects provider
        SelectProvider --> EnterKey: User enters API key
        EnterKey --> SaveKey: save_setup()
        SaveKey --> KeyFound
        
        KeyFound --> MaskDisplay: Mask key for display
    }
    
    CheckAPIKey --> CheckGhidra: Step 2
    
    state CheckGhidra {
        [*] --> InitConfig
        InitConfig --> FindInstall: GhidraConfig()
        FindInstall --> CheckEnvVar: GHIDRA_INSTALL_DIR?
        CheckEnvVar --> Found: Path exists
        CheckEnvVar --> CheckHomebrew: Not set
        
        CheckHomebrew --> BrewQuery: subprocess.run(['brew', '--prefix', 'ghidra'])
        BrewQuery --> Found: Success
        BrewQuery --> CheckCommon: Command failed
        
        CheckCommon --> GlobSearch: glob.glob('/Applications/ghidra*')
        GlobSearch --> Found: Match found
        GlobSearch --> NotFound: No match
        
        Found --> VerifyAnalyzeHeadless: Check support/analyzeHeadless
        NotFound --> DisplayInstructions: Show install steps
    }
    
    CheckGhidra --> DisplayStatus
    
    DisplayStatus --> AllGood: All dependencies OK
    DisplayStatus --> MissingDeps: Some missing
    
    AllGood --> [*]: Ready for analysis
    MissingDeps --> [*]: Follow instructions
```

### Setup Command Implementation

The `setup` command in [kong/__main__.py:242-269]() orchestrates environment validation through two distinct checks:

**Step 1: API Key Validation**
- Iterates through enabled LLM providers (Anthropic, OpenAI, Custom) using `get_enabled_providers()` [kong/__main__.py:28]().
- For each provider, it calls `check_api_key()` [kong/banner.py:88-90]() which attempts to load the API key from environment variables or `.env` files using `_load_dotenv()` [kong/banner.py:63-86]().
- If a key is missing, the user is prompted to select a provider and enter their API key, which is then saved using `save_setup()` [kong/__main__.28]().
- Displays masked key if found: `sk-ant-...last4` or `sk-...last4`.

**Step 2: Ghidra Detection**
- Instantiates `GhidraConfig()` [kong/config.py:26-34]() which triggers automatic detection via `find_ghidra_install()` [kong/config.py:9]().
- Searches in order: `GHIDRA_INSTALL_DIR` → Homebrew → Common paths.
- Verifies `support/analyzeHeadless` script exists.
- Displays installation instructions if not found.

**Sources:** [kong/__main__.py:28](), [kong/__main__.py:242-269](), [kong/banner.py:63-90](), [kong/config.py:9](), [kong/config.py:26-34]()

---

## First Analysis Workflow

Once your environment is configured, the `kong analyze` command executes the full analysis pipeline. The workflow differs between headless and TUI modes.

```mermaid
graph TB
    InvokeAnalyze["User runs: kong analyze binary.elf"]
    
    ParseArgs["Parse CLI arguments<br/>kong.__main__:191-210"]
    CreateConfig["Build KongConfig<br/>ghidra, output, headless flags"]
    
    ValidateEnv["Environment checks"]
    ResolveProvider["resolve_provider()<br/>kong.__main__:94-127"]
    CheckAPI["check_api_key()<br/>kong.banner:88-90"]
    CheckGhidra["config.ghidra.install_dir<br/>kong.config:26-34"]
    
    InitGhidra["Initialize GhidraClient<br/>kong.ghidra.client:131-135"]
    OpenBinary["client.open()<br/>May take 30-60s on first run"]
    GetBinaryInfo["client.get_binary_info()<br/>Architecture, format, compiler"]
    
    InitLLM["create_llm_client()<br/>kong.__main__:56-74"]
    
    CreateSupervisor["Supervisor(client, config, llm_client)<br/>kong.agent.supervisor:160"]
    
    ChooseMode{Execution mode?}
    
    HeadlessMode["Headless Mode<br/>supervisor.on_event(print_event)<br/>kong.__main__:200"]
    TUIMode["TUI Mode<br/>KongApp(supervisor)<br/>kong.__main__:203"]
    
    RunPipeline["supervisor.run()<br/>Execute five-phase pipeline"]
    
    DisplayStats["_print_final_stats()<br/>kong.__main__:152-189"]
    
    OutputFiles["Output files generated<br/>analysis.json<br/>decompiled.c<br/>events.log"]
    
    InvokeAnalyze --> ParseArgs
    ParseArgs --> CreateConfig
    CreateConfig --> ValidateEnv
    
    ValidateEnv --> ResolveProvider
    ResolveProvider --> CheckAPI
    CheckAPI --> CheckGhidra
    
    CheckGhidra --> InitGhidra
    InitGhidra --> OpenBinary
    OpenBinary --> GetBinaryInfo
    GetBinaryInfo --> InitLLM
    InitLLM --> CreateSupervisor
    
    CreateSupervisor --> ChooseMode
    
    ChooseMode -->|"--headless"| HeadlessMode
    ChooseMode -->|"default"| TUIMode
    
    HeadlessMode --> RunPipeline
    TUIMode --> RunPipeline
    
    RunPipeline --> DisplayStats
    DisplayStats --> OutputFiles
```

**Sources:** [kong/__main__.py:56-74](), [kong/__main__.py:94-127](), [kong/__main__.py:152-189](), [kong/__main__.py:191-210](), [kong/banner.py:88-90](), [kong/config.py:26-34]()

### Analyze Command Parameters

The `analyze` command accepts several configuration options defined in [kong/__main__.py:191-210]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `binary` | Path | Required | Path to stripped binary file |
| `--headless` | Flag | False | Run without TUI (for CI/Docker) |
| `--output` / `-o` | Path | `./kong_output` | Output directory. |
| `--format` / `-f` | Choice | `["source", "json", "ghidra"]` | Output formats: source, json, ghidra |
| `--ghidra-dir` | Path | Auto-detected | Override Ghidra installation path |
| `--provider` | Choice | Auto-detected | LLM provider: `anthropic`, `openai`, `custom` |
| `--model` | String | `claude-opus-4-6` (Anthropic), `gpt-4o` (OpenAI) | LLM model to use |
| `--base-url` | URL | None | Base URL for custom (OpenAI-compatible) LLM provider |

### Execution Mode Comparison

Kong supports two execution modes based on the `--headless` flag:

**Headless Mode** [kong/__main__.py:200]()
- Prints events directly to console via `print_event()` callback.
- Styled output using Rich library color codes.
- Suitable for CI/CD pipelines and Docker containers.
- Events logged immediately as they occur.

**TUI Mode** [kong/__main__.py:203]()
- Launches interactive Textual-based interface via `KongApp`.
- Real-time progress widgets updated by event stream.
- Supports pause/resume/export controls.
- Default mode for interactive terminal sessions.

**Sources:** [kong/__main__.py:191-210]()

---

## Understanding Analysis Outputs

After a successful analysis run, Kong generates multiple output files in the configured output directory (default: `./kong_output`):

| File | Format | Purpose |
|------|--------|---------|
| `decompiled.c` | C source | Reconstructed source code with inferred names and types |
| `analysis.json` | JSON | Structured metadata: functions, signatures, confidence scores |
| `events.log` | Text | Complete trace of analysis pipeline events |
| `*.gzf` | Ghidra | Updated Ghidra project file (if `ghidra` format selected) |

### Analysis Statistics Display

Both execution modes conclude by displaying analysis statistics via `_print_final_stats()` in [kong/__main__.py:152-189]():

```
Results: 45/50 functions named (40 renamed, 5 confirmed)
Confidence: 30 high, 10 med, 5 low
LLM calls: 47
  claude-opus-4-6: 47 calls, $2.3450
Tokens: 1,234,567 in / 89,012 out / 1,323,579 total
Cost: $2.3450
Duration: 324.5s
```

**Metrics Explained:**
- **named/total_functions** — How many functions received names (vs original count).
- **renamed** — Functions that received new names (were previously unnamed/generic).
- **confirmed** — Functions that kept their original names (matched signatures).
- **Confidence levels** — Distribution of name confidence scores: high (≥80), medium (≥50), low (<50).
- **LLM calls** — Number of API requests to the LLM.
- **Tokens** — Total input and output tokens used by the LLM.
- **Cost** — Total USD cost of LLM API usage (not tracked for custom providers).

**Sources:** [kong/__main__.py:152-189]()

---

## Environment Validation Code Paths

Understanding how Kong validates your environment helps troubleshoot setup issues. Here are the key validation functions and their file locations:

### API Key Detection

```mermaid
graph LR
    check_api_key["check_api_key(provider)<br/>kong/banner.py:88-90"]
    _load_dotenv["_load_dotenv(provider)<br/>kong/banner.py:63-86"]
    
    EnvCheck["Check os.environ[ENV_VAR]"]
    LoadCwd["Load .env from cwd"]
    LoadPkgRoot["Load .env from package root"]
    
    check_api_key --> _load_dotenv
    _load_dotenv --> EnvCheck
    EnvCheck -->|"Not found"| LoadCwd
    LoadCwd -->|"Not found"| LoadPkgRoot
    LoadPkgRoot --> EnvCheck
    
    EnvCheck -->|"Found"| Return["Return True"]
    LoadPkgRoot -->|"Still missing"| ReturnFalse["Return False"]
```

The API key validation follows this search order for a given `LLMProvider` (e.g., `ANTHROPIC_API_KEY` for Anthropic, `OPENAI_API_KEY` for OpenAI):
1. Check the specific environment variable (e.g., `ANTHROPIC_API_KEY`) in the current environment.
2. Load `.env` from the current working directory.
3. Load `.env` from the package root (two levels up from `kong/banner.py`).
4. Parse lines starting with `{ENV_VAR}=`.
5. Return `True` if found, `False` otherwise.

**Sources:** [kong/banner.py:43-50](), [kong/banner.py:63-90]()

### Ghidra Installation Detection

The `GhidraConfig` class performs automatic detection through `find_ghidra_install()` [kong/config.py:9]() which searches in this priority order:

1. **Environment Variable:** `GHIDRA_INSTALL_DIR` if set and valid.
2. **Homebrew:** `brew --prefix ghidra` → `{prefix}/libexec`.
3. **Common Paths:** Glob patterns like `/Applications/ghidra*`, `/opt/ghidra*`.
4. **Validation:** Verify `support/analyzeHeadless` script exists.

Similarly, JDK detection through `find_java_home()` searches:

1. **Environment Variable:** `JAVA_HOME` if version ≥ 21.
2. **macOS Utility:** `/usr/libexec/java_home -v 21`.
3. **Homebrew OpenJDK:** `brew --prefix openjdk` → `{prefix}/libexec/openjdk.jdk/Contents/Home`.
4. **Version Check:** Parse `java -version` output to ensure JDK 21+.

**Sources:** [kong/config.py:9]()

---

## Quick Command Reference

Here's a quick reference for the four main Kong commands:

| Command | Purpose | Example |
|---------|---------|---------|
| `kong setup` | Validate environment configuration | `kong setup` |
| `kong info <binary>` | Display binary metadata without analysis | `kong info ./binary.elf` |
| `kong analyze <binary>` | Run full analysis pipeline | `kong analyze ./binary.elf --output ./results` |
| `kong eval <json> <source>` | Evaluate analysis quality against ground truth | `kong eval ./analysis.json ./original_source.c` |

### Common Usage Patterns

**Initial Setup and First Analysis:**
```bash
# Step 1: Verify environment
export ANTHROPIC_API_KEY="sk-ant-..." # Or OPENAI_API_KEY="sk-..."
kong setup

# Step 2: Quick binary inspection
kong info ./target_binary

# Step 3: Run analysis
kong analyze ./target_binary --output ./results

# Step 4: (Optional) Evaluate against known source
kong eval ./results/analysis.json ./original_source.c
```

**Headless CI/CD Usage:**
```bash
# Run without TUI for automated pipelines
kong analyze ./binary.elf --headless --output ./output --format json
```

**Sources:** [kong/__main__.py:129-269]()

---

## What Happens During Analysis

When you run `kong analyze`, the system executes a five-phase pipeline orchestrated by the `Supervisor` class. Here's a high-level overview of what happens:

```mermaid
graph LR
    Start["Binary loaded<br/>in Ghidra"]
    
    Phase1["TRIAGE<br/>Enumerate functions<br/>Match signatures<br/>Build work queue"]
    
    Phase2["ANALYSIS<br/>Process functions<br/>bottom-up<br/>LLM analysis"]
    
    Phase3["CLEANUP<br/>Unify types<br/>Retry signatures"]
    
    Phase4["SYNTHESIS<br/>Refine globals<br/>Cross-function<br/>analysis"]
    
    Phase5["EXPORT<br/>Generate outputs<br/>analysis.json<br/>decompiled.c"]
    
    Start --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
```

Each phase emits events that are routed to either the console (headless mode) or TUI widgets (interactive mode). The complete pipeline is described in [Five-Phase Pipeline](#3.2).

**Key Points:**
- **Triage** identifies which functions need analysis and their dependencies.
- **Analysis** uses an LLM (e.g., Claude, GPT) to infer function names, parameters, and return types.
- **Cleanup** resolves type conflicts and applies deferred signature matches.
- **Synthesis** performs cross-function refinement of global variables and struct definitions.
- **Export** writes final results in multiple formats.

**Sources:** High-level diagrams provided in context

---

## Next Steps

After completing your first analysis, explore these topics:

- **[Installation and Dependencies](#2.1)** — Detailed setup instructions including Python dependencies, Ghidra, JDK, and API keys.
- **[Quick Start Guide](#2.2)** — Step-by-step tutorial for running your first binary analysis.
- **[Command Line Interface](#6.1)** — Complete CLI reference with all options.
- **[Text User Interface (TUI)](#6.2)** — TUI controls and widgets documentation.
- **[Five-Phase Pipeline](#3.2)** — Detailed explanation of analysis stages.
- **[Evaluation and Metrics](#7)** — How to assess analysis quality.

For troubleshooting installation issues, see [Installation and Dependencies](#2.1). For advanced configuration options, see [Configuration Management](#10.3).

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [kong/ghidra/environment.py](kong/ghidra/environment.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides comprehensive setup instructions for Kong, covering Python dependencies, external tools (Ghidra, JDK), and environment configuration. For a practical walkthrough of running your first analysis after installation, see [Quick Start Guide](#2.2). For runtime configuration options beyond installation, see [Configuration Management](#10.3).

---

## System Requirements

Kong requires a modern Python environment and several external dependencies to function. The core requirements are:

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| Python | 3.11+ | Runtime environment [pyproject.toml:7]() |
| Ghidra | 11.x | Binary analysis and decompilation |
| JDK | 21+ | Required by Ghidra [kong/ghidra/environment.py:33]() |
| Anthropic API | Claude 3.5+ | LLM-powered analysis |

**Operating System Support**: Kong is tested on macOS and Linux. Windows is not officially supported due to Ghidra integration complexities, though WSL2 may work.

**Sources**: [pyproject.toml:7](), [kong/ghidra/environment.py:33]()

---

## Python Dependencies

### Core Dependencies

Kong's runtime dependencies are specified in [pyproject.toml:22-33]() and fall into several categories:

```mermaid
graph TB
    Kong["kong-re package"]
    
    subgraph "CLI and UI Layer"
        Click["click >= 8.1<br/>CLI framework"]
        Rich["rich >= 13.0<br/>Terminal formatting"]
        Textual["textual >= 1.0<br/>TUI framework"]
    end
    
    subgraph "External Integration"
        Anthropic["anthropic >= 0.40<br/>LLM client"]
        OpenAI["openai >= 1.0<br/>LLM client"]
        PyGhidra["pyghidra >= 2.2.1<br/>Ghidra bindings"]
        JPype["jpype1 >= 1.6.0<br/>Java-Python bridge"]
    end
    
    subgraph "Analysis Tools"
        LIEF["lief >= 0.15<br/>Binary parsing"]
        Z3["z3-solver >= 4.12<br/>Symbolic analysis"]
        JsonRepair["json-repair >= 0.58.5<br/>LLM response parsing"]
    end
    
    Kong --> Click
    Kong --> Rich
    Kong --> Textual
    Kong --> Anthropic
    Kong --> OpenAI
    Kong --> PyGhidra
    Kong --> JPype
    Kong --> LIEF
    Kong --> Z3
    Kong --> JsonRepair
    
    PyGhidra --> JPype
```

**Dependency Roles**:

- **click**: Powers the CLI entry point defined in [pyproject.toml:41]()
- **rich**: Provides styled console output throughout Kong
- **anthropic**: Official Anthropic SDK for Claude API access [pyproject.toml:25]()
- **openai**: Official OpenAI SDK for GPT-4o access [pyproject.toml:26]()
- **textual**: Implements the interactive TUI [pyproject.toml:27]()
- **lief**: Parses binary file formats to extract metadata [pyproject.toml:28]()
- **z3-solver**: Performs symbolic analysis during deobfuscation [pyproject.toml:29]()
- **pyghidra**: Python bindings for Ghidra's API [pyproject.toml:30]()
- **jpype1**: Java Native Interface bridge required by PyGhidra [pyproject.toml:31]()
- **json-repair**: Recovers malformed JSON from LLM responses [pyproject.toml:32]()

### Development Dependencies

Optional dependencies for testing are defined in [pyproject.toml:43-47]():

- **pytest >= 8.0**: Test framework
- **pytest-asyncio >= 0.24**: Async test support

**Sources**: [pyproject.toml:22-33](), [pyproject.toml:43-47]()

---

## Installation Methods

Kong supports multiple Python package managers. The package is published as `kong-re` on PyPI.

### Using UV (Recommended)

Kong uses `uv` for project management and dependency resolution [uv.lock:1]().

```bash
# Install from PyPI
uv pip install kong-re

# Or run directly without installing
uv run kong --help
```

### Development Installation

For contributors working on Kong's source code:

```bash
git clone https://github.com/amruth-sn/kong
cd kong
uv sync --all-extras
```

This will create a virtual environment and install all dependencies including dev tools [pyproject.toml:43-47]().

**Sources**: [pyproject.toml:1-51](), [uv.lock:1-13](), [.github/workflows/ci.yml:24-25]()

---

## External Dependencies

### Ghidra Installation

Kong requires Ghidra 11.x. The `kong.ghidra.environment` module handles automatic discovery of the installation.

#### Detection Strategy

Kong auto-detects Ghidra installations using a multi-stage fallback mechanism in `find_ghidra_install()`:

```mermaid
graph TD
    Start["find_ghidra_install()"]
    CheckEnv["Check GHIDRA_INSTALL_DIR<br/>environment variable"]
    EnvValid{"Directory exists?"}
    CheckBrew["Run 'brew --prefix ghidra'"]
    BrewValid{"Homebrew installation<br/>found?"}
    CheckCommon["Search common paths:<br/>/Applications/ghidra_*<br/>/opt/ghidra_*"]
    CommonValid{"Valid Ghidra<br/>directory found?"}
    Success["Return installation path"]
    Failure["Return None"]
    
    Start --> CheckEnv
    CheckEnv --> EnvValid
    EnvValid -->|"Yes"| Success
    EnvValid -->|"No"| CheckBrew
    CheckBrew --> BrewValid
    BrewValid -->|"Found"| Success
    BrewValid -->|"Not found"| CheckCommon
    CheckCommon --> CommonValid
    CommonValid -->|"Found"| Success
    CommonValid -->|"Not found"| Failure
```

**Sources**: [kong/ghidra/environment.py:87-125]()

### JDK Installation

Ghidra requires Java Development Kit (JDK) version 21 or higher [kong/ghidra/environment.py:33]().

#### Detection Strategy

The `find_java_home()` function implements the following discovery logic:

```mermaid
graph TD
    Start["find_java_home(min_version=21)"]
    CheckEnv["Check JAVA_HOME<br/>environment variable"]
    CheckVersion["Check version via<br/>_java_version()"]
    VersionValid{"Version >= 21?"}
    UseMacOS["Try /usr/libexec/java_home<br/>(macOS only)"]
    CheckBrew["Check Homebrew:<br/>brew --prefix openjdk@21"]
    Success["Return JAVA_HOME path"]
    Failure["Return None"]
    
    Start --> CheckEnv
    CheckEnv --> CheckVersion
    CheckVersion --> VersionValid
    VersionValid -->|"Yes"| Success
    VersionValid -->|"No"| UseMacOS
    UseMacOS --> Success
    UseMacOS -->|"Not found"| CheckBrew
    CheckBrew --> Success
    CheckBrew --> Failure
```

**Sources**: [kong/ghidra/environment.py:33-84]()

### LLM API Access

Kong requires an API key to access Claude (Anthropic) or GPT-4o (OpenAI).

#### API Key Configuration

Kong checks for `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` in the environment.

**Option 1: Environment Variable**
```bash
export ANTHROPIC_API_KEY=sk-ant-api03-...
```

**Option 2: .env File**
Create a `.env` file in your current working directory:
```text
ANTHROPIC_API_KEY=sk-ant-api03-...
```

**Sources**: [pyproject.toml:25-26]()

---

## Environment Variables Reference

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `ANTHROPIC_API_KEY` | Yes (if using Claude) | None | Authenticates with Anthropic API |
| `OPENAI_API_KEY` | Yes (if using GPT) | None | Authenticates with OpenAI API |
| `GHIDRA_INSTALL_DIR` | No | Auto-detect | Overrides Ghidra installation path [kong/ghidra/environment.py:98]() |
| `JAVA_HOME` | No | Auto-detect | Overrides JDK installation path [kong/ghidra/environment.py:43]() |

---

## Verification

### Automated Verification

The CI pipeline verifies the environment across Python versions 3.11 through 3.14 using `uv sync` and `uv run pytest`.

```bash
# Run the test suite locally
uv run pytest
```

**Sources**: [.github/workflows/ci.yml:10-28]()

### Manual Verification

**Check JDK Version**:
Kong uses `_java_version()` to parse `java -version` output. You can verify this manually:
```bash
java -version # Should show "21.x.x"
```

**Check Ghidra Path**:
Verify that your installation directory contains the headless analyzer:
```bash
ls $GHIDRA_INSTALL_DIR/support/analyzeHeadless
```

**Sources**: [kong/ghidra/environment.py:15-30](), [kong/ghidra/environment.py:122]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__main__.py](kong/__main__.py)
- [kong/db.py](kong/db.py)
- [kong/llm/probe.py](kong/llm/probe.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_db.py](tests/test_db.py)
- [tests/test_probe.py](tests/test_probe.py)
- [tests/test_setup_wizard.py](tests/test_setup_wizard.py)

</details>



## Purpose and Scope

This guide walks you through running your first binary analysis with Kong, from verifying your environment to interpreting the results. It assumes you have already completed installation. For detailed installation instructions, see [Installation and Dependencies](#2.1). For comprehensive documentation on each pipeline phase, see [Five-Phase Pipeline](#3.2).

This guide covers:
- Verifying your environment with `kong setup`
- Inspecting binary metadata with `kong info`
- Running a complete analysis with `kong analyze`
- Understanding output files and formats
- Choosing between interactive TUI and headless execution modes

---

## Command Workflow Overview

```mermaid
graph TD
    Start["User with stripped binary"] --> Setup["kong setup"]
    Setup --> |"Environment OK"| Info["kong info ./binary"]
    Info --> |"Binary loaded"| Analyze["kong analyze ./binary"]
    Analyze --> |"Default"| TUI["Interactive TUI Mode (KongApp)"]
    Analyze --> |"--headless flag"| Headless["Headless Console Mode"]
    TUI --> Output["Output Files Generated"]
    Headless --> Output
    Output --> Eval["kong eval analysis.json source.c"]
    
    Setup --> |"Missing API key or Ghidra"| FixEnv["Fix environment issues"]
    FixEnv --> Setup
```

**Sources:** [kong/__main__.py:129-150](), [kong/__main__.py:191-224](), [kong/__main__.py:226-273](), [kong/__main__.py:311-344]()

---

## Step 1: Verify Environment Setup

Before analyzing binaries, verify that Kong can access required dependencies and configured LLM providers.

### Running the Setup Command

```bash
kong setup
```

The `setup` command performs guided environment verification and persists configuration to a local SQLite database [kong/db.py:20-34]().

**Sources:** [kong/__main__.py:311-344](), [kong/db.py:26-34]()

### What Gets Checked

```mermaid
graph LR
    SetupCmd["setup command"] --> CheckAPI["Check Provider API Keys"]
    CheckAPI --> |"Found"| DisplayKey["Display masked key"]
    CheckAPI --> |"Missing"| PromptKey["Prompt for key input"]
    DisplayKey --> CheckGhidra["Check Ghidra installation"]
    PromptKey --> CheckGhidra
    CheckGhidra --> |"Found"| DisplayPath["Display install_dir path"]
    CheckGhidra --> |"Missing"| InstallHelp["Show install instructions"]
    DisplayPath --> Complete["Save to config.db"]
    InstallHelp --> Manual["User installs Ghidra"]
```

**Environment Variables and Providers:**

| Provider | API Key Variable | Detection Method |
|----------|------------------|------------------|
| `ANTHROPIC` | `ANTHROPIC_API_KEY` | `check_api_key(LLMProvider.ANTHROPIC)` |
| `OPENAI` | `OPENAI_API_KEY` | `check_api_key(LLMProvider.OPENAI)` |
| `CUSTOM` | N/A (User provided) | `probe_endpoint(config)` |

**Sources:** [kong/__main__.py:311-344](), [kong/banner.py:19-22](), [kong/llm/probe.py:21-26](), [kong/db.py:117-129]()

### Example Output

When environment is configured correctly:

```
Step 1: Anthropic (Claude)
  Found: sk-ant-...xyz4

Step 2: Ghidra
  Found: /opt/homebrew/Caskroom/ghidra/11.2/ghidra_11.2_PUBLIC

All set! Run kong analyze <binary> to get started.
```

**Sources:** [kong/__main__.py:311-344]()

---

## Step 2: Inspect Binary Metadata

Before running full analysis, inspect the binary with `kong info` to verify Ghidra can load it and see function statistics.

### Running Info Command

```bash
kong info ./path/to/binary
```

**Sources:** [kong/__main__.py:226-273]()

### Info Command Flow

```mermaid
sequenceDiagram
    participant CLI as "kong info"
    participant GhidraClient as "GhidraClient"
    participant Ghidra as "Ghidra Program DB"
    
    CLI->>GhidraClient: __init__(binary_path, config)
    GhidraClient->>Ghidra: Load binary via PyGhidra
    Ghidra-->>GhidraClient: Program handle
    CLI->>GhidraClient: get_binary_info()
    GhidraClient-->>CLI: BinaryInfo
    CLI->>GhidraClient: list_functions()
    GhidraClient-->>CLI: List[FunctionInfo]
    CLI->>CLI: Display metadata + function counts
```

**Sources:** [kong/__main__.py:226-273](), [kong/ghidra/client.py:29-35]()

### Example Output

```
Binary: stripped_binary
Path: /home/user/binaries/stripped_binary
Arch: x86:LE:64:default
Format: Executable and Linking Format (ELF)
Endianness: little
Word Size: 64-bit
Compiler: gcc
Functions: 247
  EXTERNAL: 45
  REGULAR: 202
```

The function classification breakdown shows:
- **EXTERNAL**: Imported library functions (not analyzed)
- **REGULAR**: User-defined functions (targets for analysis)

**Sources:** [kong/__main__.py:249-270]()

---

## Step 3: Run Your First Analysis

The `kong analyze` command runs the complete five-phase pipeline: Triage → Analysis → Cleanup → Synthesis → Export.

### Basic Analysis Command

```bash
kong analyze ./path/to/binary
```

This launches the interactive TUI (`KongApp`) by default [kong/__main__.py:171-181]().

**Sources:** [kong/__main__.py:191-224]()

### Command Options

| Option | Default | Description |
|--------|---------|-------------|
| `--headless` | `false` | Run without TUI (for CI/Docker environments) |
| `--output`, `-o` | `./kong_output` | Output directory path |
| `--format`, `-f` | `source`, `json` | Output formats: `source`, `json`, `ghidra` |
| `--provider` | Auto-detected | Choose LLM provider (`anthropic`, `openai`, `custom`) |
| `--model` | Default per provider | Override the LLM model used |

**Sources:** [kong/__main__.py:193-216](), [kong/__main__.py:43-46]()

### Analysis Initialization Flow

```mermaid
graph TB
    AnalyzeCmd["kong analyze"] --> ResolveProvider["resolve_provider()"]
    ResolveProvider --> CreateConfig["Create KongConfig"]
    CreateConfig --> CreateGhidraClient["Create GhidraClient"]
    CreateGhidraClient --> CreateLLMClient["create_llm_client()"]
    CreateLLMClient --> CreateSupervisor["Create Supervisor"]
    CreateSupervisor --> ChooseMode{"Execution mode?"}
    ChooseMode --> |"--headless flag"| HeadlessRun["supervisor.run() with print_event"]
    ChooseMode --> |"Default"| TUIRun["Launch KongApp(supervisor)"]
```

**Sources:** [kong/__main__.py:56-74](), [kong/__main__.py:94-126](), [kong/__main__.py:152-181](), [kong/agent/supervisor.py:17-40]()

---

## Step 4: Understanding Output Files

Analysis results are written to the output directory (default: `./kong_output/`).

### Output Directory Structure

```mermaid
graph TB
    OutputDir["kong_output/"] --> AnalysisJSON["analysis.json"]
    OutputDir --> DecompiledC["decompiled.c"]
    OutputDir --> EventsLog["events.log"]
    OutputDir --> GhidraDB["binary.gzf (Ghidra project)"]
    
    AnalysisJSON --> JSONStructure["Structured metadata:<br/>- functions[]<br/>- stats<br/>- token_usage"]
    
    DecompiledC --> SourceFormat["Formatted C source:<br/>- Recovered signatures<br/>- Decompiled bodies"]
    
    EventsLog --> EventTrace["Pipeline trace:<br/>- Phase events<br/>- Function events"]
```

**Sources:** [kong/agent/supervisor.py:153-154](), [kong/__main__.py:152-189]()

### Final Statistics Display

After analysis completes, Kong displays summary statistics including token usage and cost tracking [kong/__main__.py:152-189]().

```
Results: 198/247 functions named (154 renamed, 44 confirmed)
Confidence: 142 high, 48 med, 8 low
LLM calls: 203
Tokens: 245,871 in / 18,934 out / 264,805 total
  claude-opus-4-6: 203 calls, $12.3456
Cost: $12.3456
Duration: 487.3s
```

**Sources:** [kong/__main__.py:157-188]()

---

## Execution Modes

Kong supports two execution modes optimized for different environments.

### Interactive TUI Mode (Default)

Launched when `--headless` flag is **not** provided. Displays real-time pipeline progress with interactive controls via `KongApp`.

**Sources:** [kong/__main__.py:171-181](), [kong/tui/app.py:34]()

### Headless Console Mode

Optimized for CI/CD pipelines and automated workflows. Uses a simple event printer instead of the full TUI.

```bash
kong analyze ./binary --headless
```

**Sources:** [kong/__main__.py:160-169]()

---

## Evaluating Analysis Quality

After analysis completes, evaluate results against ground truth source code using the `eval` command.

### Running Evaluation

```bash
kong eval ./kong_output/analysis.json ./original_source.c
```

**Sources:** [kong/__main__.py:276-309]()

### Evaluation Metrics

The evaluation harness calculates accuracy by comparing predicted symbols and types against ground truth:

- **Symbol Accuracy**: Measures how closely the predicted function names match the original source names [tests/test_cli.py:84]().
- **Type Accuracy**: Measures the correctness of recovered function signatures and types.

**Sources:** [kong/__main__.py:276-309](), [tests/test_cli.py:62-85]()

---

## Troubleshooting Common Issues

### API Key and Connectivity Issues

**Error:** `No API keys found for any configured provider.`

**Solution:**
Run `kong setup` to configure providers or ensure environment variables like `ANTHROPIC_API_KEY` are set [kong/__main__.py:124-126]().

### Ghidra Not Found

**Error:** `Ghidra is not installed or not found`

**Solution:**
Ensure Ghidra is in your PATH or set `GHIDRA_INSTALL_DIR`. Kong provides specific installation instructions if it fails to find a local install [tests/test_cli.py:32-47]().

### Custom Provider Validation

If using a local LLM (e.g., Ollama, vLLM), use the `custom` provider with a base URL. Kong will probe the endpoint to ensure it is OpenAI-compatible before starting analysis [kong/llm/probe.py:29-47]().

**Sources:** [kong/__main__.py:61-71](), [kong/llm/probe.py:29-47]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARKS.md](BENCHMARKS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [kong/__init__.py](kong/__init__.py)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/ghidra/__init__.py](kong/ghidra/__init__.py)
- [kong/ghidra/types.py](kong/ghidra/types.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)

</details>



This document provides a comprehensive overview of Kong's architectural design, including its layered structure, component relationships, data flow patterns, and state management strategies. It focuses on the high-level organization of the system and how the major components interact.

For detailed implementation of specific components, see [Component Overview](#3.1). For the analysis pipeline's sequential phases, see [Five-Phase Pipeline](#3.2). For observability and event routing, see [Event System and Observability](#3.3).

---

## Overview and Purpose

Kong implements a **layered architecture** that cleanly separates concerns across user interfaces, orchestration logic, analysis components, and external system integrations. The architecture follows these core principles:

- **Separation of concerns**: Each layer has a well-defined responsibility.
- **Abstraction of external dependencies**: Direct dependencies on Ghidra and LLM providers are isolated behind client interfaces.
- **Event-driven observability**: All significant operations emit structured events for monitoring.
- **Bottom-up data dependencies**: Functions are analyzed in dependency order to maximize context.
- **Stateful pipeline**: Results accumulate across phases and feed into subsequent operations.

The system is designed for both **interactive use** (via TUI) and **headless automation** (CLI), with the same backend pipeline serving both execution modes.

**Sources**: [README.md:16-28](), [README.md:72-114](), [kong/agent/supervisor.py:1-54]()

---

## System Layers

Kong organizes into four primary layers:

| Layer | Responsibility | Key Components |
|-------|---------------|----------------|
| **User Interface** | CLI commands, TUI widgets, event formatting | `kong/__main__.py`, `kong/tui/app.py` |
| **Orchestration** | Pipeline control, phase sequencing, event emission | `kong/agent/supervisor.py` |
| **Analysis** | Triage, function analysis, cleanup, synthesis, export | `kong/agent/triage.py`, `kong/agent/analyzer.py`, `kong/synthesis/semantic.py` |
| **External Integration** | Abstracted interfaces to Ghidra and LLM services | `kong/ghidra/client.py`, `kong/agent/analyzer.py` (LLMClient) |

This layering ensures that changes to external dependencies (e.g., switching from Anthropic to OpenAI) only require modifications to the integration layer, not the core analysis logic.

**Sources**: [README.md:37-47](), [kong/agent/supervisor.py:56-82]()

---

## Component Architecture

The following diagram maps Kong's major components to their concrete implementations in the codebase:

**Component Interaction Map**
```mermaid
graph TB
    subgraph UserInterfaces["User Interface Layer"]
        CLI["CLI Entry<br/>kong.__main__.cli"]
        TUI["Textual TUI<br/>kong.tui.app.KongApp"]
    end
    
    subgraph Orchestration["Orchestration Layer"]
        Supervisor["Supervisor<br/>kong.agent.supervisor.Supervisor"]
        Config["KongConfig<br/>kong.config.KongConfig"]
        Events["Event<br/>kong.agent.events.Event"]
    end
    
    subgraph AnalysisPhases["Analysis Components"]
        TriageAgent["TriageAgent<br/>kong.agent.triage.TriageAgent"]
        Analyzer["Analyzer<br/>kong.agent.analyzer.Analyzer"]
        Deobfuscator["Deobfuscator<br/>kong.agent.deobfuscator.Deobfuscator"]
        SemanticSynthesizer["SemanticSynthesizer<br/>kong.synthesis.semantic.SemanticSynthesizer"]
        ExportSource["export_source<br/>kong.export.source.export_source"]
        ExportJSON["export_json<br/>kong.export.structured.export_json"]
    end
    
    subgraph ExternalClients["External Integration Layer"]
        GhidraClient["GhidraClient<br/>kong.ghidra.client.GhidraClient"]
        LLMClient["LLMClient Protocol<br/>kong.agent.analyzer.LLMClient"]
        SignatureDB["SignatureDB<br/>kong.agent.signatures.SignatureDB"]
    end
    
    subgraph ExternalServices["External Services"]
        Ghidra["Ghidra<br/>PyGhidra + JPype bridge"]
        Claude["LLM API<br/>Anthropic / OpenAI"]
        SigFiles["Signature Files<br/>kong/signatures/*.json"]
    end
    
    CLI -->|"creates"| Config
    CLI -->|"creates"| Supervisor
    CLI -->|"launches"| TUI
    
    TUI -->|"receives events"| Events
    Supervisor -->|"emits"| Events
    
    Config -->|"configures"| Supervisor
    
    Supervisor -->|"phase 1"| TriageAgent
    Supervisor -->|"phase 2"| Analyzer
    Supervisor -->|"phase 4"| SemanticSynthesizer
    Supervisor -->|"phase 5"| ExportSource
    Supervisor -->|"phase 5"| ExportJSON
    
    TriageAgent -->|"uses"| GhidraClient
    TriageAgent -->|"uses"| SignatureDB
    Analyzer -->|"uses"| GhidraClient
    Analyzer -->|"uses"| LLMClient
    Analyzer -->|"optional"| Deobfuscator
    Deobfuscator -->|"uses"| LLMClient
    SemanticSynthesizer -->|"uses"| LLMClient
    
    GhidraClient -->|"PyGhidra/JPype"| Ghidra
    LLMClient -->|"SDK"| Claude
    SignatureDB -->|"loads"| SigFiles
```

**Key Architectural Relationships:**

1. **`Supervisor` is the central orchestrator**: All phases are invoked by `Supervisor.run()` [kong/agent/supervisor.py:116-147]().
2. **Client abstraction**: `GhidraClient` and `LLMClient` isolate external dependencies [kong/agent/supervisor.py:56-66]().
3. **Event-driven monitoring**: Every component emits events through `Supervisor._emit()` [kong/agent/supervisor.py:92-94]().
4. **Configuration cascade**: `KongConfig` contains sub-objects like `OutputConfig` and `LLMConfig` [kong/config.py]().

**Sources**: [kong/agent/supervisor.py:47-82](), [README.md:72-114]()

---

## Data Flow Architecture

Kong processes data through a series of accumulations, transformations, and writebacks:

**Code Entity Data Flow**
```mermaid
flowchart TB
    subgraph Inputs["System Inputs"]
        Binary["Binary File<br/>Stripped ELF/PE/Mach-O"]
        APIKey["API_KEY<br/>Environment variable"]
        ConfigFile["KongConfig<br/>kong.config.KongConfig"]
    end
    
    subgraph GhidraState["Ghidra Program State"]
        GhidraClient["GhidraClient<br/>kong.ghidra.client.GhidraClient"]
        DecompCache["Decompilation Cache<br/>Supervisor._decompilation_cache"]
    end
    
    subgraph WorkState["Pipeline State"]
        WorkQueue["WorkQueue<br/>kong.agent.queue.WorkQueue"]
        ResultsDict["Results Dictionary<br/>Supervisor.results"]
        StructAccum["StructAccumulator<br/>Supervisor.struct_accumulator"]
        AnalysisStats["AnalysisStats<br/>Supervisor.stats"]
    end
    
    subgraph ContextBuilding["Context Assembly"]
        Normalizer["normalize<br/>kong.normalizer.syntactic.normalize"]
        ContextBuilder["Analyzer._build_context"]
    end
    
    subgraph LLMInteraction["LLM Processing"]
        BatchPrompt["Batch Prompt Builder<br/>Supervisor._build_chunk_prompt"]
        LLMClient["LLMClient<br/>analyze_function_batch"]
        ResponseParser["Analyzer._parse_response"]
    end
    
    subgraph Outputs["System Outputs"]
        UpdatedProgram["Ghidra DB<br/>Renamed symbols"]
        AnalysisJSON["analysis.json<br/>export_json"]
        DecompiledC["decompiled.c<br/>export_source"]
        EventsLog["events.log<br/>Event stream"]
    end
    
    Binary -->|"loads"| GhidraClient
    ConfigFile -->|"initializes"| WorkQueue
    
    GhidraClient -->|"enumerates"| WorkQueue
    GhidraClient -->|"decompiles"| DecompCache
    
    WorkQueue -->|"provides items"| ContextBuilder
    DecompCache -->|"raw C code"| Normalizer
    Normalizer -->|"cleaned code"| ContextBuilder
    ResultsDict -->|"known callee names"| ContextBuilder
    
    ContextBuilder -->|"context"| BatchPrompt
    BatchPrompt -->|"request"| LLMClient
    APIKey -->|"auth"| LLMClient
    
    LLMClient -->|"JSON"| ResponseParser
    ResponseParser -->|"FunctionResult"| ResultsDict
    ResultsDict -->|"structs"| StructAccum
    ResultsDict -->|"counts"| AnalysisStats
    
    ResultsDict -->|"writeback"| GhidraClient
    StructAccum -->|"unified types"| GhidraClient
    
    ResultsDict -->|"aggregates"| AnalysisJSON
    DecompCache -->|"aggregates"| DecompiledC
    AnalysisStats -->|"includes"| AnalysisJSON
```

**Critical Data Flows:**

1. **Triage → Work queue**: `TriageAgent` enumerates functions and builds a `WorkQueue` with BFS ordering from the call graph [kong/agent/supervisor.py:149-199]().
2. **Context building**: Decompilation is retrieved from `_decompilation_cache` [kong/agent/supervisor.py:83-86](), normalized through `normalize()` [kong/normalizer/syntactic.py](), and combined with already-analyzed callee names from `self.results`.
3. **LLM Processing**: Results are parsed into `FunctionResult` objects [kong/agent/models.py](), stored in `self.results`, and struct proposals are collected in `self.struct_accumulator` [kong/agent/supervisor.py:68-74]().
4. **Ghidra Writeback**: Names and signatures are applied via the `GhidraClient` during the analysis and cleanup phases.

**Sources**: [kong/agent/supervisor.py:149-199](), [kong/agent/supervisor.py:83-86](), [kong/agent/models.py:16-29]()

---

## State Management

Kong maintains several stateful components throughout the pipeline:

### Supervisor State

The `Supervisor` class [kong/agent/supervisor.py:47-82]() maintains the primary state:

- `self.results`: A dictionary mapping addresses to `FunctionResult` objects.
- `self.queue`: A `WorkQueue` containing pending analysis items.
- `self.stats`: An `AnalysisStats` object tracking timing and success metrics.
- `self.struct_accumulator`: Collects discovered struct definitions for later unification.
- `self._decompilation_cache`: Caches strings returned from `GhidraClient.get_decompilation`.

### Pause/Resume Coordination

For interactive TUI use, the supervisor supports pause/resume via threading primitives [kong/agent/supervisor.py:100-110]():

```python
def pause(self) -> None:
    self._paused = True
    self._resume_event.clear()

def resume(self) -> None:
    self._paused = False
    self._resume_event.set()

def _wait_if_paused(self) -> None:
    """Block until resumed. No-op if not paused."""
    self._resume_event.wait()
```

**Sources**: [kong/agent/supervisor.py:56-82](), [kong/agent/supervisor.py:100-110]()

---

## Configuration Architecture

Kong's configuration follows a hierarchical structure defined in `KongConfig` [kong/config.py]().

- **GhidraConfig**: Manages paths for Ghidra installation and JDK.
- **LLMConfig**: Manages provider settings and API keys.
- **OutputConfig**: Manages where analysis results are stored.

Configuration is assembled from CLI arguments, environment variables, and auto-detection of the Ghidra environment.

**Sources**: [kong/config.py:21-27](), [kong/ghidra/environment.py:3-5]()

---

## Batch Processing Architecture

Kong implements **batch processing** for functions to minimize LLM API costs and latency.

1. **Chunking**: The `Supervisor` groups functions into chunks based on character limits and function counts.
2. **Sequential Fallback**: Functions detected as obfuscated are processed individually to allow for agentic deobfuscation loops [kong/agent/supervisor.py:14-15]().
3. **Writeback**: As each batch completes, results are recorded and immediately written back to Ghidra so that subsequent callers benefit from renamed callees.

**Sources**: [kong/agent/supervisor.py:14-15](), [README.md:37-47]()

---

## Error Handling Strategy

Kong implements **graceful degradation** throughout the pipeline:

- **Analysis Failures**: If an LLM call fails for a chunk, the error is caught, and the individual functions are marked with an error status in `FunctionResult.error` [kong/agent/models.py]().
- **Ghidra Interaction**: Errors in writing back to the program database are logged, but do not necessarily halt the entire pipeline.
- **Fatal Errors**: Unexpected exceptions in the main loop are caught by the `Supervisor`, which emits a `RUN_ERROR` event before re-raising [kong/agent/supervisor.py:130-136]().

**Sources**: [kong/agent/supervisor.py:130-136](), [kong/agent/models.py:16-29]()

---

# Page: Component Overview

# Component Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/__init__.py](kong/agent/__init__.py)
- [kong/agent/analyzer.py](kong/agent/analyzer.py)
- [kong/agent/deobfuscator.py](kong/agent/deobfuscator.py)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/ghidra/client.py](kong/ghidra/client.py)
- [kong/llm/__init__.py](kong/llm/__init__.py)
- [kong/llm/limits.py](kong/llm/limits.py)
- [tests/test_agent_analyzer.py](tests/test_agent_analyzer.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Kong's major system components, their responsibilities, and how they interact to perform binary analysis. The focus is on architectural relationships and component boundaries rather than implementation details.

For detailed implementation of specific components, see:
- **Supervisor implementation**: [4.1 Supervisor]()
- **Analyzer implementation**: [4.2 Analyzer]()
- **LLM integration details**: [4.3 LLM Integration]()
- **Ghidra integration details**: [4.4 Ghidra Integration]()

For understanding the analysis workflow, see [3.2 Five-Phase Pipeline]().

---

## Layered Architecture

Kong's architecture follows a strict layered design separating concerns by abstraction level. The system is organized into four primary layers with clear dependency flows.

### Architecture Layers

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        CLI["CLI<br/>kong/__main__.py<br/>Entry point commands"]
        TUI["TUI<br/>kong/tui/app.py<br/>KongApp class"]
    end
    
    subgraph Orchestration["Orchestration Layer"]
        Supervisor["Supervisor<br/>kong/agent/supervisor.py<br/>Pipeline controller"]
        Config["KongConfig<br/>kong/config.py<br/>Configuration manager"]
    end
    
    subgraph Analysis["Analysis Layer"]
        TriageAgent["TriageAgent<br/>kong/agent/triage.py<br/>Function enumeration"]
        Analyzer["Analyzer<br/>kong/agent/analyzer.py<br/>Per-function analysis"]
        Deobfuscator["Deobfuscator<br/>kong/agent/deobfuscator.py<br/>Obfuscation removal"]
        SemanticSynthesizer["SemanticSynthesizer<br/>kong/synthesis/semantic.py<br/>Cross-function refinement"]
        ExportModules["Export Modules<br/>kong/export/source.py<br/>kong/export/structured.py"]
    end
    
    subgraph External["External Interface Layer"]
        GhidraClient["GhidraClient<br/>kong/ghidra/client.py<br/>Binary analysis abstraction"]
        AnthropicClient["AnthropicClient<br/>kong/llm/client.py<br/>LLM API abstraction"]
    end
    
    CLI --> Supervisor
    TUI --> Supervisor
    Config --> Supervisor
    
    Supervisor --> TriageAgent
    Supervisor --> Analyzer
    Supervisor --> SemanticSynthesizer
    Supervisor --> ExportModules
    
    TriageAgent --> GhidraClient
    Analyzer --> GhidraClient
    Analyzer --> AnthropicClient
    Analyzer --> Deobfuscator
    Deobfuscator --> AnthropicClient
    SemanticSynthesizer --> AnthropicClient
    
    GhidraClient -.->|"JPype/PyGhidra"| Ghidra[("Ghidra<br/>External Process")]
    AnthropicClient -.->|"HTTPS"| Claude[("Claude API<br/>External Service")]
```

**Sources**: [kong/agent/supervisor.py:1-30](), [kong/agent/analyzer.py:1-28](), [kong/ghidra/client.py:1-30]()

---

## Core Components

### Supervisor

The `Supervisor` class ([kong/agent/supervisor.py:47-82]()) is the central orchestration component that manages the entire analysis pipeline. It coordinates all phases and owns the global analysis state.

**Key Responsibilities**:
- Initialize and configure all analysis components [kong/agent/supervisor.py:56-75]()
- Execute the five-phase pipeline sequentially [kong/agent/supervisor.py:116-129]()
- Maintain global state: results cache, work queue, statistics [kong/agent/supervisor.py:67-71]()
- Emit events for observability and UI updates [kong/agent/supervisor.py:92-94]()
- Manage pause/resume for interactive mode [kong/agent/supervisor.py:100-111]()

**Critical State**:

| State Field | Type | Purpose |
|-------------|------|---------|
| `results` | `dict[int, FunctionResult]` | Per-function analysis results indexed by address [kong/agent/supervisor.py:69]() |
| `queue` | `WorkQueue` | Bottom-up ordered work items [kong/agent/supervisor.py:67]() |
| `stats` | `AnalysisStats` | Aggregate metrics (functions analyzed, etc.) [kong/agent/supervisor.py:68]() |
| `struct_accumulator` | `StructAccumulator` | Collects struct proposals across functions [kong/agent/supervisor.py:74]() |
| `_decompilation_cache` | `dict[int, str]` | Memoized decompilation [kong/agent/supervisor.py:80]() |

**Main Entry Point**:
- `run()` method ([kong/agent/supervisor.py:116-147]()) executes the pipeline and returns results.

**Sources**: [kong/agent/supervisor.py:47-147](), [tests/test_agent_supervisor.py:49-82]()

---

### Analyzer

The `Analyzer` class ([kong/agent/analyzer.py:146-163]()) performs the core per-function analysis by gathering context, invoking the LLM, parsing responses, and writing results back to Ghidra.

**Key Responsibilities**:
- Build rich analysis context from decompilation, caller/callee snippets, and strings [kong/agent/analyzer.py:208-234]()
- Construct prompts for LLM consumption [kong/agent/analyzer.py:184-185]()
- Parse LLM JSON responses into `LLMResponse` objects [kong/agent/analyzer.py:84-99]()
- Write analysis results (names, signatures, comments) back to Ghidra [kong/agent/analyzer.py:189]()
- Handle obfuscated functions via `Deobfuscator` integration [kong/agent/analyzer.py:179-182]()

**Context Building Flow**:

```mermaid
graph LR
    WorkItem["WorkItem<br/>(function + metadata)"]
    
    WorkItem --> GetDecomp["get_decompilation()<br/>via GhidraClient"]
    WorkItem --> GetCallers["Caller snippets<br/>via _get_snippets()"]
    WorkItem --> GetCallees["Callee snippets<br/>via _get_snippets()"]
    WorkItem --> GetStrings["Referenced strings<br/>via _get_referenced_strings()"]
    WorkItem --> GetKnown["Known functions<br/>from results cache"]
    
    GetDecomp --> Normalize["normalize()<br/>syntactic cleanup"]
    
    Normalize --> Context["AnalysisContext"]
    GetCallers --> Context
    GetCallees --> Context
    GetStrings --> Context
    GetKnown --> Context
    
    Context --> BuildPrompt["_build_prompt()<br/>Markdown assembly"]
    BuildPrompt --> Prompt["LLM Prompt"]
```

**Critical Methods**:

| Method | Purpose |
|--------|---------|
| `analyze()` | Main entry point for single-function analysis [kong/agent/analyzer.py:165-206]() |
| `_build_context()` | Assemble all context from Ghidra and previous results [kong/agent/analyzer.py:208-234]() |
| `_write_back()` | Apply LLM results to Ghidra (rename, signature, comments) [kong/agent/analyzer.py:189]() |

**Sources**: [kong/agent/analyzer.py:146-234](), [tests/test_agent_analyzer.py:60-144]()

---

### LLM Client (AnthropicClient)

The `LLMClient` protocol ([kong/agent/analyzer.py:61-82]()) defines the interface for LLM interaction, implemented by concrete clients like `AnthropicClient`.

**Key Responsibilities**:
- Send analysis prompts to LLM API [kong/agent/analyzer.py:70]()
- Handle both single-function and batch analysis modes [kong/agent/analyzer.py:81]()
- Track token usage and costs per model [kong/agent/analyzer.py:65-68]()
- Support tool-use workflows for deobfuscation [kong/agent/analyzer.py:72-79]()

**Token Usage Tracking**:

The client maintains a `TokenUsage` object ([kong/agent/analyzer.py:65]()) that tracks consumption.

```mermaid
graph TB
    LLMClient["LLMClient Protocol"]
    TokenUsage["TokenUsage<br/>kong/llm/usage.py"]
    
    LLMClient -->|"owns"| TokenUsage
    
    TokenUsage --> ModelLimits["ModelLimits<br/>kong/llm/limits.py"]
    
    ModelLimits --> Stats["max_prompt_chars<br/>max_chunk_functions<br/>max_output_tokens"]
    
    TokenUsage --> Aggregate["Aggregate properties:<br/>total_cost_usd"]
```

**Sources**: [kong/agent/analyzer.py:61-82](), [kong/llm/limits.py:10-46]()

---

### Ghidra Client

The `GhidraClient` class ([kong/ghidra/client.py:53-61]()) provides the abstraction layer between Kong and the Ghidra binary analysis platform. It manages the PyGhidra bridge.

**Key Responsibilities**:
- Launch and manage Ghidra JVM via PyGhidra [kong/ghidra/client.py:84-97]()
- Enumerate functions and retrieve metadata [kong/ghidra/client.py:132-185]()
- Retrieve decompilation from Ghidra's decompiler [kong/ghidra/client.py:187-205]()
- Apply analysis results back to Ghidra database [kong/ghidra/client.py:150-185]()

**Initialization Flow**:

```mermaid
sequenceDiagram
    participant Kong
    participant GhidraClient
    participant PyGhidra
    participant Ghidra
    
    Kong->>GhidraClient: __init__(binary_path)
    GhidraClient->>GhidraClient: find_ghidra_install()
    GhidraClient->>PyGhidra: start(install_dir)
    PyGhidra->>Ghidra: Start JVM
    GhidraClient->>PyGhidra: open_program(binary_path)
    PyGhidra-->>GhidraClient: _flat_api & _program
    GhidraClient-->>Kong: Client ready
```

**Sources**: [kong/ghidra/client.py:53-205]()

---

## Supporting Components

### TriageAgent

**Purpose**: Performs initial function enumeration, signature matching, and builds the work queue in bottom-up order [kong/agent/supervisor.py:149-199]().

**Sources**: [kong/agent/supervisor.py:19](), [kong/agent/supervisor.py:157-168]()

---

### Deobfuscator

**Purpose**: Detects and removes common obfuscation techniques using LLM-driven tool-use [kong/agent/deobfuscator.py:1-5]().

**Capabilities**:
- Classify obfuscation: control flow flattening, bogus control flow, string encryption, etc. [kong/agent/deobfuscator.py:74-93]()
- Orchestrate deobfuscation with symbolic tool access [kong/agent/deobfuscator.py:168-188]()

**Sources**: [kong/agent/deobfuscator.py:149-188](), [kong/agent/analyzer.py:179-182]()

---

### SemanticSynthesizer

**Purpose**: Performs cross-function semantic analysis (Phase 4) to unify global variables and refine names [kong/agent/supervisor.py:29]().

**Sources**: [kong/agent/supervisor.py:29](), [kong/agent/supervisor.py:128]()

---

### WorkQueue

**Purpose**: Maintains ordered list of functions to analyze, ensuring bottom-up traversal [kong/agent/supervisor.py:17]().

**Sources**: [kong/agent/supervisor.py:67](), [kong/agent/supervisor.py:165]()

---

## Component Interaction Patterns

### Single Function Analysis Flow

This diagram maps the analysis of one function to specific code entities:

```mermaid
sequenceDiagram
    participant Supervisor["Supervisor<br/>kong/agent/supervisor.py"]
    participant Analyzer["Analyzer<br/>kong/agent/analyzer.py"]
    participant GhidraClient["GhidraClient<br/>kong/ghidra/client.py"]
    participant LLM["LLMClient Protocol"]
    
    Supervisor->>Analyzer: analyze(WorkItem)
    
    Analyzer->>GhidraClient: get_decompilation(addr)
    GhidraClient-->>Analyzer: C source
    
    Analyzer->>Analyzer: normalize(source)
    
    Analyzer->>LLM: analyze_function(prompt)
    LLM-->>Analyzer: LLMResponse
    
    Analyzer->>Analyzer: _write_back(addr, LLMResponse)
    Analyzer->>GhidraClient: rename_function(addr, name)
    Analyzer->>GhidraClient: set_function_signature(addr, sig)
    
    Analyzer-->>Supervisor: FunctionResult
```

**Sources**: [kong/agent/analyzer.py:165-206](), [kong/agent/supervisor.py:494-523]()

---

### Event Propagation Pattern

All major operations emit events through the `Supervisor` for observability:

```mermaid
graph LR
    Component["Supervisor / Analyzer"]
    
    Component -->|"_emit(Event)"| Supervisor["Supervisor<br/>kong/agent/supervisor.py"]
    
    Supervisor --> Listener["EventCallback<br/>kong/agent/events.py"]
    
    Listener --> TUI["KongApp<br/>kong/tui/app.py"]
    Listener --> Log["logger"]
```

**Sources**: [kong/agent/supervisor.py:88-94](), [kong/agent/events.py:15]()

---

## Data Structures and Models

### FunctionResult

**Location**: [kong/agent/models.py]()

Represents the complete analysis result for a single function [kong/agent/analyzer.py:190-202]().

| Field | Type | Description |
|-------|------|-------------|
| `address` | `int` | Function address [kong/agent/analyzer.py:98]() |
| `name` | `str` | Inferred function name [kong/agent/analyzer.py:87]() |
| `signature` | `str` | Full C signature [kong/agent/analyzer.py:88]() |
| `confidence` | `int` | Confidence level [kong/agent/analyzer.py:89]() |

**Sources**: [kong/agent/analyzer.py:85-99](), [kong/agent/models.py]()

---

### AnalysisContext

**Location**: [kong/agent/analyzer.py:134-144]()

Contains all context assembled for analyzing a single function.

| Field | Type | Description |
|-------|------|-------------|
| `function` | `FunctionInfo` | Target function metadata [kong/agent/analyzer.py:136]() |
| `decompilation` | `str` | Normalized C pseudocode [kong/agent/analyzer.py:137]() |
| `binary_info` | `BinaryInfo` | Architecture, compiler, format [kong/agent/analyzer.py:138]() |

**Sources**: [kong/agent/analyzer.py:134-144]()

---

# Page: Five-Phase Pipeline

# Five-Phase Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARKS.md](BENCHMARKS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [kong/agent/events.py](kong/agent/events.py)
- [kong/agent/models.py](kong/agent/models.py)
- [kong/agent/prompts.py](kong/agent/prompts.py)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/agent/type_recovery.py](kong/agent/type_recovery.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)

</details>



## Purpose and Scope

This document describes Kong's five-phase analysis pipeline, the sequential workflow that transforms a stripped binary into analyzed, named functions with recovered types. The pipeline is orchestrated by the `Supervisor` class and consists of: **Triage**, **Analysis**, **Cleanup**, **Synthesis**, and **Export**.

The pipeline is designed to bridge the gap between raw binary data (Ghidra's "Code Entity Space") and semantic understanding (LLM's "Natural Language Space") by building context incrementally.

| Phase | Primary Code Entity | Primary Operation |
|:---|:---|:---|
| **Triage** | `FunctionInfo`, `WorkQueue` | Enumeration and Dependency Ordering |
| **Analysis** | `FunctionResult`, `Analyzer` | LLM-driven Decompilation Recovery |
| **Cleanup** | `UnifiedStruct`, `StructAccumulator` | Type Unification and Re-application |
| **Synthesis** | `SynthesisResult`, `SemanticSynthesizer` | Global Semantic Unification |
| **Export** | `ExportData`, `export_source` | Structured Output Generation |

---

## Pipeline Overview

The five-phase pipeline is a strictly sequential state machine where each phase completes before the next begins. The `Supervisor` class in [kong/agent/supervisor.py:47-206]() orchestrates the entire workflow.

### Phase Sequence Diagram

```mermaid
stateDiagram-v2
    [*] --> TRIAGE
    
    state TRIAGE {
        [*] --> enumerate_functions
        enumerate_functions --> match_signatures
        match_signatures --> build_call_graph
        build_call_graph --> populate_queue
        populate_queue --> [*]
    }
    
    TRIAGE --> ANALYSIS
    
    state ANALYSIS {
        [*] --> chunk_clean_functions
        chunk_clean_functions --> analyze_obfuscated
        analyze_obfuscated --> [*]
    }
    
    ANALYSIS --> CLEANUP
    
    state CLEANUP {
        [*] --> unify_structs
        unify_structs --> retry_signatures
        retry_signatures --> [*]
    }
    
    CLEANUP --> SYNTHESIS
    
    state SYNTHESIS {
        [*] --> unify_globals
        unify_globals --> synthesize_structs
        synthesize_structs --> refine_names
        refine_names --> [*]
    }
    
    SYNTHESIS --> EXPORT
    
    state EXPORT {
        [*] --> generate_source
        generate_source --> generate_json
        generate_json --> [*]
    }
    
    EXPORT --> [*]
```

**Sources:** [kong/agent/supervisor.py:125-129](), [kong/agent/events.py:11-16](), [README.md:76-114]()

---

## Supervisor.run() - Pipeline Execution

The main entry point is `Supervisor.run()`, which executes all five phases sequentially and returns the final results dictionary.

### Method Signature

```python
def run(self) -> dict[int, FunctionResult]
```
[kong/agent/supervisor.py:116-116]()

### Execution Flow

```mermaid
graph TD
    Start["Supervisor.run()"] --> InitStats["Initialize AnalysisStats<br/>stats.start_time = time.time()"]
    InitStats --> EmitStart["emit RUN_START event"]
    EmitStart --> Triage["_run_triage()"]
    Triage --> Analysis["_run_analysis()"]
    Analysis --> Cleanup["_run_cleanup()"]
    Cleanup --> Synthesis["_run_synthesis()"]
    Synthesis --> Export["_run_export()"]
    Export --> EndStats["stats.end_time = time.time()"]
    EndStats --> EmitComplete["emit RUN_COMPLETE event"]
    EmitComplete --> Return["return self.results"]
    
    Triage -.-> ErrorHandler["Exception Handler"]
    Analysis -.-> ErrorHandler
    Cleanup -.-> ErrorHandler
    Synthesis -.-> ErrorHandler
    Export -.-> ErrorHandler
    ErrorHandler --> EmitError["emit RUN_ERROR event"]
    EmitError --> Raise["raise exception"]
```

**Sources:** [kong/agent/supervisor.py:116-147]()

### Phase Execution Pattern

Each phase follows a consistent execution pattern:

| Step | Action | Event Emitted |
|------|--------|---------------|
| 1 | Emit `PHASE_START` event | `EventType.PHASE_START` |
| 2 | Execute phase-specific logic | Various phase-specific events |
| 3 | Emit `PHASE_COMPLETE` event | `EventType.PHASE_COMPLETE` |

**Sources:** [kong/agent/supervisor.py:151-155](), [kong/agent/supervisor.py:207-211](), [kong/agent/events.py:19-21]()

---

## Phase 1: TRIAGE

The Triage phase establishes the analysis foundation by enumerating all functions, matching known signatures, and building the work queue in dependency order.

### Triage Workflow

```mermaid
flowchart TD
    Start["_run_triage()"] --> EmitStart["emit PHASE_START<br/>phase=Phase.TRIAGE"]
    EmitStart --> CreateAgent["triage = TriageAgent(client, signature_db)"]
    CreateAgent --> RunTriage["result = triage.run()"]
    
    RunTriage --> StoreBinary["self.binary_info = result.binary_info"]
    StoreBinary --> StoreFunctions["self.functions = result.functions"]
    StoreFunctions --> BuildIndex["self._functions_by_addr = {f.address: f}"]
    BuildIndex --> StoreStrings["self.strings = result.strings"]
    StoreStrings --> StoreQueue["self.queue = result.queue"]
    
    StoreQueue --> UpdateStats["stats.total_functions = queue_size<br/>stats.signature_matches = matched_count"]
    UpdateStats --> EmitEnum["emit TRIAGE_FUNCTIONS_ENUMERATED"]
    EmitEnum --> EmitSig["emit TRIAGE_SIGNATURES_MATCHED"]
    EmitSig --> EmitQueue["emit TRIAGE_QUEUE_BUILT"]
    EmitQueue --> CheckLang{"language != 'C'?"}
    CheckLang -->|Yes| EmitLang["emit language detection event"]
    CheckLang -->|No| EmitComplete
    EmitLang --> EmitComplete["emit PHASE_COMPLETE"]
```

**Sources:** [kong/agent/supervisor.py:149-206](), [kong/agent/triage.py]()

### Supervisor State After Triage

After triage completes, the `Supervisor` has populated several key attributes that serve as the context for subsequent phases:

```python
self.triage_result: TriageResult
self.binary_info: BinaryInfo
self.functions: list[FunctionInfo]
self._functions_by_addr: dict[int, FunctionInfo]
self.strings: list[StringEntry]
self.queue: WorkQueue  # Ordered bottom-up (leaf functions first)
```

**Sources:** [kong/agent/supervisor.py:159-166](), [kong/agent/triage.py]()

---

## Phase 2: ANALYSIS

The Analysis phase processes functions in bottom-up call graph order. Functions are divided into two streams: clean functions analyzed in large batches (chunks), and obfuscated functions analyzed sequentially with agentic deobfuscation.

### Analysis Strategy: Chunked vs Sequential

```mermaid
flowchart TD
    Start["_run_analysis()"] --> GetItems["all_items = queue.all_items()"]
    GetItems --> IterateItems["for item in all_items"]
    IterateItems --> CheckTrivial{"classification<br/>== 'trivial'?"}
    
    CheckTrivial -->|Yes| SkipTrivial["Create FunctionResult<br/>skipped=True"]
    CheckTrivial -->|No| GetDecomp["decompilation = _get_decompilation(addr)"]
    
    GetDecomp --> ClassifyObf["techniques = classify_obfuscation(decomp)"]
    ClassifyObf --> CheckObf{"techniques<br/>found?"}
    
    CheckObf -->|Yes| AddSeq["sequential_items.append(item)"]
    CheckObf -->|No| Normalize["normalized = normalize(decompilation)"]
    Normalize --> AddChunk["chunk_items.append((item, normalized))"]
    
    AddSeq --> NextItem["Next item"]
    AddChunk --> NextItem
    NextItem --> ProcessChunks["_analyze_chunks(chunk_items)"]
    ProcessChunks --> ProcessSeq["_analyze_function_sequential(item)"]
```

**Sources:** [kong/agent/supervisor.py:207-299](), [kong/agent/deobfuscator.py:14-14](), [kong/normalizer/syntactic.py:28-28]()

### Chunk Analysis and Prompts

Clean functions are batched together to reduce LLM overhead and costs. The `Supervisor` uses `MAX_PROMPT_CHARS` (400,000) and `MAX_CHUNK_FUNCTIONS` (120) to split the work queue into manageable batches.

**Sources:** [kong/agent/supervisor.py:32-34](), [kong/agent/supervisor.py:301-338]()

### LLM Context Mapping

This diagram illustrates how code entities from Ghidra are mapped to the `BATCH_SYSTEM_PROMPT` and `OUTPUT_SCHEMA` during Phase 2.

```mermaid
graph LR
    subgraph "Ghidra Code Entity Space"
        FI["FunctionInfo (Address, Size)"]
        DC["Decompilation (C Code)"]
        XR["Cross-References (Callers/Callees)"]
    end

    subgraph "LLM Prompt Space"
        BP["BATCH_SYSTEM_PROMPT"]
        BS["BATCH_OUTPUT_SCHEMA"]
        CH["### 0xADDR: NAME (SIZE bytes)"]
    end

    subgraph "Natural Language Space"
        NR["Function Name Reasoning"]
        CL["Classification (crypto, io, etc)"]
        CM["Semantic Comments"]
    end

    FI --> CH
    DC --> CH
    CH --> BP
    BP --> NR
    BP --> CL
    BP --> CM
    NR --> BS
    CL --> BS
    CM --> BS
```

**Sources:** [kong/agent/prompts.py:99-124](), [kong/agent/supervisor.py:461-492]()

---

## Phase 3: CLEANUP

The Cleanup phase unifies struct type proposals accumulated during analysis and retries signatures that failed to apply initially due to missing type definitions.

### Struct Unification Logic

The `StructAccumulator` in [kong/agent/type_recovery.py:38-139]() collects `StructProposal` objects. Proposals are grouped if they share the same name and total size. Within a group, the `UnifiedStruct` is formed by picking the most descriptive names for fields at each offset using `_pick_best_field`.

**Sources:** [kong/agent/type_recovery.py:68-139](), [kong/agent/type_recovery.py:141-155]()

### Cleanup Workflow

```mermaid
flowchart TD
    Start["_run_cleanup()"] --> Unify["unified = struct_accumulator.unify()"]
    Unify --> Apply["apply_unified_structs(client, unified)"]
    Apply --> Pending["Find pending_signatures"]
    Pending --> Retry["Retry client.set_function_signature()"]
```

**Sources:** [kong/agent/supervisor.py:550-627](), [kong/agent/type_recovery.py:158-197]()

---

## Phase 4: SYNTHESIS

The Synthesis phase performs a final pass over all analyzed functions to ensure global consistency. It uses the `SemanticSynthesizer` to refine function names based on the complete picture of the binary.

### Semantic Mapping

```mermaid
graph LR
    subgraph "Function Result Space"
        FR1["FunctionResult A"]
        FR2["FunctionResult B"]
    end

    subgraph "SemanticSynthesizer (Synthesis Phase)"
        SS["synthesize(results, decompilations)"]
    end

    subgraph "Refined Output Space"
        NR["Name Refinements (addr -> name)"]
        GU["Global Variable Unification"]
        SSY["Synthesized Structs"]
    end

    FR1 --> SS
    FR2 --> SS
    SS --> NR
    SS --> GU
    SS --> SSY
```

**Sources:** [kong/synthesis/semantic.py:29-29](), [kong/agent/supervisor.py:629-717]()

---

## Phase 5: EXPORT

The final phase generates the requested output files. It aggregates all data into an `ExportData` object and calls the appropriate export functions.

### Export Outputs

| Function | Output File | Source |
|:---|:---|:---|
| `export_source()` | `decompiled.c` | [kong/export/source.py:22-22]() |
| `export_json()` | `analysis.json` | [kong/export/structured.py:23-23]() |

**Sources:** [kong/agent/supervisor.py:719-786](), [kong/agent/models.py:14-28]()

---

## Event System and Statistics

The pipeline emits `Event` objects at every significant transition. These are tracked by `AnalysisStats` to provide real-time metrics.

### Key Statistics Recorded

*   **Analyzed/Total**: Progress through the work queue.
*   **Confidence Buckets**: High (>=80), Medium (>=50), Low (<50).
*   **LLM Calls**: Total API calls made across all phases.
*   **Renamed/Confirmed**: Ratio of functions where the LLM provided a new name vs. confirmed the existing one.

**Sources:** [kong/agent/models.py:14-65](), [kong/agent/events.py:19-51](), [kong/agent/supervisor.py:525-548]()

---

# Page: Event System and Observability

# Event System and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/events.py](kong/agent/events.py)
- [kong/agent/models.py](kong/agent/models.py)
- [kong/agent/prompts.py](kong/agent/prompts.py)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/agent/type_recovery.py](kong/agent/type_recovery.py)
- [kong/tui/__init__.py](kong/tui/__init__.py)
- [kong/tui/app.py](kong/tui/app.py)
- [kong/tui/widgets.py](kong/tui/widgets.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)
- [tests/test_tui.py](tests/test_tui.py)

</details>



This page documents Kong's event-driven observability system, which provides real-time monitoring, logging, and control over the analysis pipeline. The event system enables multiple consumption modes (interactive TUI, headless console output, and persistent logging) while maintaining a clean separation between pipeline logic and presentation.

## Event Architecture Overview

Kong implements a publish-subscribe event model where the `Supervisor` acts as the central event producer, emitting structured events throughout the analysis pipeline. Multiple consumers subscribe to this event stream to provide observability:

### Event System Flow
Title: Event System Architecture
```mermaid
graph TB
    subgraph "Event Producer"
        Supervisor["Supervisor<br/>kong/agent/supervisor.py"]
    end
    
    subgraph "Event Registration"
        on_event["on_event(callback)<br/>Register listener"]
        _emit["_emit(event)<br/>Broadcast to all listeners"]
        listeners["_listeners: list[EventCallback]"]
    end
    
    subgraph "Event Consumers"
        HeadlessCallback["print_event()<br/>Headless mode console"]
        TUICallback["KongApp._on_supervisor_event()<br/>TUI mode handler"]
        EventLog["events.log<br/>Persistent log file"]
    end
    
    subgraph "Event Data Structures"
        Event["Event<br/>type, phase, message, data"]
        EventType["EventType enum<br/>RUN_START, FUNCTION_COMPLETE, etc."]
        Phase["Phase enum<br/>TRIAGE, ANALYSIS, etc."]
    end
    
    Supervisor -->|registers via| on_event
    on_event -->|stores in| listeners
    Supervisor -->|_emit invokes| _emit
    _emit -->|iterates| listeners
    listeners -->|invokes| HeadlessCallback
    listeners -->|invokes| TUICallback
    listeners -->|writes to| EventLog
    
    _emit -->|creates| Event
    Event -->|contains| EventType
    Event -->|contains| Phase
```

**Sources:** [kong/agent/supervisor.py:88-94](), [kong/agent/events.py:11-62]()

## Event Taxonomy

Kong emits a rich taxonomy of events defined in `kong.agent.events.EventType`. These events are typically associated with a specific `Phase` (TRIAGE, ANALYSIS, CLEANUP, SYNTHESIS, EXPORT).

### Lifecycle and Phase Events

| Event Type | Description | Emitted By |
|------------|-------------|------------|
| `RUN_START` | Analysis pipeline starting | [kong/agent/supervisor.py:119-122]() |
| `RUN_COMPLETE` | Analysis pipeline completed successfully | [kong/agent/supervisor.py:139-146]() |
| `RUN_ERROR` | Fatal error occurred | [kong/agent/supervisor.py:131-135]() |
| `PHASE_START` | Phase beginning (e.g., TRIAGE) | [kong/agent/supervisor.py:151-155]() |

### Analysis Phase Events

| Event Type | Description | Data Payload |
|------------|-------------|--------------|
| `FUNCTION_START` | Function analysis beginning | `address`, `name`, `size` |
| `FUNCTION_COMPLETE` | Function analysis succeeded | `address`, `name`, `confidence` |
| `FUNCTION_ERROR` | Function analysis failed | `address`, `error` |
| `FUNCTION_SKIPPED` | Function skipped (trivial/thunk) | `address`, `skip_reason` |
| `DEOBFUSCATION_DETECTED`| Obfuscation identified | `address`, `techniques` |

**Sources:** [kong/agent/events.py:19-51](), [kong/agent/supervisor.py:119-146]()

## Event Structure

Events are represented by the `Event` dataclass.

### Event Entity Relationship
Title: Event Data Models
```mermaid
classDiagram
    class Event {
        +EventType type
        +Phase phase
        +dict data
        +str message
    }
    
    class EventType {
        <<enumeration>>
        RUN_START
        PHASE_START
        FUNCTION_COMPLETE
        LLM_CALL_START
        CLEANUP_TYPE_CREATED
    }
    
    class Phase {
        <<enumeration>>
        TRIAGE
        ANALYSIS
        CLEANUP
        SYNTHESIS
        EXPORT
    }
    
    Event --> EventType
    Event --> Phase
```

**Event Emission Pattern:**
The `Supervisor` maintains a list of `EventCallback` listeners and broadcasts to them using `_emit`.

[kong/agent/supervisor.py:88-94]()
```python
    def on_event(self, callback: EventCallback) -> None:
        """Register an event listener."""
        self._listeners.append(callback)

    def _emit(self, event: Event) -> None:
        for cb in self._listeners:
            cb(event)
```

**Sources:** [kong/agent/events.py:54-62](), [kong/agent/supervisor.py:88-94]()

## Event Consumers: TUI Integration

The Text User Interface (TUI) is the primary consumer of events, using them to drive real-time widget updates.

### TUI Event Bridge
Title: TUI Event Handling Flow
```mermaid
graph LR
    subgraph "Supervisor Thread"
        Sup["Supervisor.run()"]
        Emit["_emit(Event)"]
    end
    
    subgraph "TUI Thread Bridge"
        Callback["KongApp._on_supervisor_event"]
        Post["post_message(AgentEvent)"]
    end
    
    subgraph "Main TUI Thread"
        OnEvent["KongApp.on_agent_event"]
        Prog["ProgressWidget.update_progress"]
        Log["AgentLog.log_event"]
        Header["BinaryHeader.set_info"]
    end
    
    Sup --> Emit
    Emit --> Callback
    Callback --> Post
    Post --> OnEvent
    OnEvent --> Prog
    OnEvent --> Log
    OnEvent --> Header
```

**Thread-Safe Bridging:**
The TUI registers a listener that bridges events from the background analysis thread to the Textual message loop using `call_from_thread`.

[kong/tui/app.py:69-76]()
```python
    def on_mount(self) -> None:
        self._start_time = time.time()
        self.supervisor.on_event(self._on_supervisor_event)
        self.run_worker(self._run_analysis, thread=True)
        self.set_interval(1, self._tick)

    def _on_supervisor_event(self, event: Event) -> None:
        self.call_from_thread(self.post_message, AgentEvent(event))
```

**Widget Updates:**
Specific event types trigger updates to UI components. For example, `TRIAGE_FUNCTIONS_ENUMERATED` updates the `BinaryHeader`.

[kong/tui/app.py:89-97]()
```python
        if event.type == EventType.TRIAGE_FUNCTIONS_ENUMERATED:
            binary_data = event.data.get("binary_info", {})
            header = self.query_one(BinaryHeader)
            header.set_info(
                name=self.supervisor.binary_info.name if self.supervisor.binary_info else "unknown",
                arch=binary_data.get("arch", ""),
                fmt=binary_data.get("format", ""),
                compiler=binary_data.get("compiler", ""),
            )
```

**Sources:** [kong/tui/app.py:69-118](), [kong/tui/widgets.py:13-30]()

## Observability Data Structures

### Analysis Statistics
The `AnalysisStats` class tracks cumulative progress and confidence metrics.

[kong/agent/models.py:14-42]()
```python
@dataclass
class AnalysisStats:
    """Aggregate statistics for the full run."""
    total_functions: int = 0
    analyzed: int = 0
    renamed: int = 0
    confirmed: int = 0
    high_confidence: int = 0
    # ...
```

### Cost and Token Tracking
The `StatusBar` widget monitors LLM costs and timing by polling the `llm_client` and `supervisor.stats` during the TUI `_tick` interval.

[kong/tui/app.py:120-135]()
```python
    def _tick(self) -> None:
        now = time.time()
        # ... calculation of elapsed time ...
        llm_calls = self.supervisor.stats.llm_calls
        cost = 0.0
        llm_client = getattr(self.supervisor, "llm_client", None)
        if llm_client is not None and hasattr(llm_client, "total_cost_usd"):
            cost = llm_client.total_cost_usd
        status_bar = self.query_one(StatusBar)
        status_bar.update_status(
            elapsed=elapsed,
            llm_calls=llm_calls,
            cost=cost,
            paused=self.supervisor.is_paused,
        )
```

**Sources:** [kong/agent/models.py:14-65](), [kong/tui/app.py:120-135](), [kong/tui/widgets.py:101-145]()

## Interactive Control Flow

The observability system also enables interactive control through the `Supervisor`'s pause/resume mechanism, which uses a `threading.Event`.

[kong/agent/supervisor.py:77-80]()
```python
        self._paused: bool = False
        self._resume_event = threading.Event()
        self._resume_event.set()
```

The pipeline calls `_wait_if_paused()` at granular intervals (e.g., between function analyses) to check the state of the `_resume_event`.

[kong/agent/supervisor.py:108-110]()
```python
    def _wait_if_paused(self) -> None:
        """Block until resumed. No-op if not paused."""
        self._resume_event.wait()
```

**Sources:** [kong/agent/supervisor.py:77-110](), [kong/tui/app.py:137-145]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/analyzer.py](kong/agent/analyzer.py)
- [kong/agent/deobfuscator.py](kong/agent/deobfuscator.py)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/ghidra/client.py](kong/ghidra/client.py)
- [kong/llm/client.py](kong/llm/client.py)
- [kong/llm/usage.py](kong/llm/usage.py)
- [tests/test_agent_analyzer.py](tests/test_agent_analyzer.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)
- [tests/test_llm_client.py](tests/test_llm_client.py)

</details>



This document provides a detailed technical overview of Kong's four primary components: the **Supervisor**, **Analyzer**, **LLM Client**, and **Ghidra Client**. These components form the core execution layer of Kong's analysis pipeline.

For architectural context and how these components fit into the broader system, see [System Architecture](#3). For detailed implementation specifics of individual components, see their respective pages: [Supervisor](#4.1), [Analyzer](#4.2), [LLM Integration](#4.3), and [Ghidra Integration](#4.4).

---

## Component Summary

The four core components have distinct responsibilities within Kong's analysis workflow:

| Component | Primary Class | Location | Purpose |
|-----------|--------------|----------|---------|
| **Supervisor** | `Supervisor` | [kong/agent/supervisor.py:47]() | Orchestrates the five-phase analysis pipeline, manages state, coordinates all other components |
| **Analyzer** | `Analyzer` | [kong/agent/analyzer.py:146]() | Builds analysis context, constructs LLM prompts, parses responses, writes results to Ghidra |
| **LLM Client** | `AnthropicClient` | [kong/llm/client.py:25]() | Abstracts LLM API interaction, manages token usage, handles prompt caching and batching |
| **Ghidra Client** | `GhidraClient` | [kong/ghidra/client.py:53]() | Abstracts Ghidra interaction via PyGhidra, provides binary analysis primitives |

**Sources:** [kong/agent/supervisor.py:1-72](), [kong/agent/analyzer.py:1-206](), [kong/llm/client.py:1-170](), [kong/ghidra/client.py:53-206]()

---

## Component Interaction Architecture

```mermaid
graph TB
    Supervisor["Supervisor<br/>(kong.agent.supervisor.Supervisor)"]
    Analyzer["Analyzer<br/>(kong.agent.analyzer.Analyzer)"]
    LLMClient["AnthropicClient<br/>(kong.llm.client.AnthropicClient)"]
    GhidraClient["GhidraClient<br/>(kong.ghidra.client.GhidraClient)"]
    
    subgraph "External Dependencies"
        GhidraProcess["Ghidra JVM Process<br/>(via PyGhidra)"]
        AnthropicAPI["Anthropic API<br/>(claude-opus-4-6)"]
    end
    
    subgraph "Supporting Components"
        TriageAgent["TriageAgent<br/>(kong.agent.triage.TriageAgent)"]
        SemanticSynthesizer["SemanticSynthesizer<br/>(kong.synthesis.semantic.SemanticSynthesizer)"]
        Deobfuscator["Deobfuscator<br/>(kong.agent.deobfuscator.Deobfuscator)"]
        SignatureDB["SignatureDB<br/>(kong.agent.signatures.SignatureDB)"]
    end
    
    subgraph "Data Structures"
        WorkQueue["WorkQueue<br/>(kong.agent.queue.WorkQueue)"]
        ResultsDict["results: dict[int, FunctionResult]"]
        StatsTracker["AnalysisStats<br/>(kong.agent.models.AnalysisStats)"]
    end
    
    Supervisor -->|"creates & manages"| Analyzer
    Supervisor -->|"constructs with"| LLMClient
    Supervisor -->|"constructs with"| GhidraClient
    Supervisor -->|"delegates triage to"| TriageAgent
    Supervisor -->|"delegates synthesis to"| SemanticSynthesizer
    Supervisor -->|"maintains"| WorkQueue
    Supervisor -->|"accumulates"| ResultsDict
    Supervisor -->|"tracks metrics in"| StatsTracker
    
    Analyzer -->|"calls analyze_function()"| LLMClient
    Analyzer -->|"calls get_decompilation()"| GhidraClient
    Analyzer -->|"calls rename_function()"| GhidraClient
    Analyzer -->|"optionally uses"| Deobfuscator
    
    TriageAgent -->|"uses"| GhidraClient
    TriageAgent -->|"uses"| SignatureDB
    SemanticSynthesizer -->|"uses"| LLMClient
    Deobfuscator -->|"uses"| LLMClient
    Deobfuscator -->|"uses"| GhidraClient
    
    LLMClient -->|"HTTP requests"| AnthropicAPI
    GhidraClient -->|"JPype bridge"| GhidraProcess
```

**Interaction Flow:**
1. `Supervisor.__init__()` accepts `GhidraClient` and optionally `LLMClient` as constructor arguments [kong/agent/supervisor.py:56-62]().
2. During `Supervisor.run()`, it instantiates `TriageAgent`, `Analyzer`, and `SemanticSynthesizer` as needed [kong/agent/supervisor.py:157]().
3. `Analyzer` receives both clients during construction and uses them throughout the analysis lifecycle [kong/agent/analyzer.py:155-163]().
4. All components operate on shared data structures like `WorkQueue`, `results` dict, and `AnalysisStats` [kong/agent/supervisor.py:67-69]().

**Sources:** [kong/agent/supervisor.py:56-72](), [kong/agent/analyzer.py:146-163]()

---

## Supervisor: Pipeline Orchestrator

The `Supervisor` class is Kong's central controller, implementing the state machine that drives the five-phase analysis pipeline.

### Supervisor Class Structure

```mermaid
classDiagram
    class Supervisor {
        +GhidraClient client
        +KongConfig config
        +LLMClient llm_client
        +SignatureDB sig_db
        +WorkQueue queue
        +AnalysisStats stats
        +dict~int,FunctionResult~ results
        +StructAccumulator struct_accumulator
        -list~EventCallback~ _listeners
        -bool _paused
        -dict~int,str~ _decompilation_cache
        
        +__init__(client, config, llm_client, signature_db)
        +run() dict~int,FunctionResult~
        +on_event(callback) void
        +pause() void
        +resume() void
        +export() void
        -_run_triage() void
        -_run_analysis() void
        -_run_cleanup() void
        -_run_synthesis() void
        -_run_export() void
    }
    
    class WorkQueue {
        +int total
    }
    
    class AnalysisStats {
        +int total_functions
        +int analyzed
        +int named
        +float start_time
        +float end_time
    }
    
    class FunctionResult {
        +int address
        +str original_name
        +str name
        +str signature
        +int confidence
        +str classification
        +bool signature_applied
    }
    
    Supervisor --> WorkQueue
    Supervisor --> AnalysisStats
    Supervisor --> FunctionResult
```

### Key Supervisor Methods

| Method | Purpose |
|--------|---------|
| `run()` | Entry point: executes all five phases sequentially, emits lifecycle events [kong/agent/supervisor.py:116-147]() |
| `_run_triage()` | Phase 1: delegates to `TriageAgent`, builds work queue [kong/agent/supervisor.py:149-205]() |
| `_run_analysis()` | Phase 2: processes functions via chunked or sequential analysis [kong/agent/supervisor.py:207-299]() |
| `_run_cleanup()` | Phase 3: unifies struct types, retries failed signatures [kong/agent/supervisor.py:550-627]() |
| `_run_synthesis()` | Phase 4: performs cross-function semantic refinement [kong/agent/supervisor.py:629-717]() |
| `_run_export()` | Phase 5: generates output files (decompiled.c, analysis.json) [kong/agent/supervisor.py:719-786]() |

### Supervisor State Management

The Supervisor maintains several critical state structures:

**Persistent State (survives across phases):**
- `results: dict[int, FunctionResult]` - Accumulates analysis results for all functions [kong/agent/supervisor.py:69]().
- `queue: WorkQueue` - Bottom-up ordered work queue [kong/agent/supervisor.py:67]().
- `stats: AnalysisStats` - Tracks aggregate metrics [kong/agent/supervisor.py:68]().
- `struct_accumulator: StructAccumulator` - Collects struct proposals from all functions [kong/agent/supervisor.py:74]().
- `_decompilation_cache: dict[int, str]` - Memoizes decompilation fetches from Ghidra [kong/agent/supervisor.py:80]().

**Sources:** [kong/agent/supervisor.py:56-82](), [kong/agent/supervisor.py:116-147]()

---

## Analyzer: Context Assembly and LLM Interaction

The `Analyzer` class handles the analysis of individual functions by building rich context, generating prompts, and parsing LLM responses.

### Analyzer Class Structure

```mermaid
classDiagram
    class Analyzer {
        +GhidraClient client
        +LLMClient llm
        -Deobfuscator _deobfuscator
        
        +__init__(client, llm_client, deobfuscator)
        +analyze(item, binary_info, known_results, strings, known_types, model) FunctionResult
        -_build_context(item, binary_info, known_results, strings, known_types) AnalysisContext
        -_build_prompt(context) str
        -_write_back(addr, response) bool
        +parse_llm_json(raw) LLMResponse$
        +parse_llm_json_batch(raw) list~LLMResponse~$
    }
    
    class AnalysisContext {
        +FunctionInfo function
        +str decompilation
        +BinaryInfo binary_info
        +list~FunctionSnippet~ caller_snippets
        +list~FunctionSnippet~ callee_snippets
        +list~str~ referenced_strings
        +dict~int,str~ known_functions
        +list~StructDefinition~ known_types
    }
    
    class LLMResponse {
        +str name
        +str signature
        +int confidence
        +str classification
        +str comments
        +str reasoning
        +list~VariableRename~ variables
        +list~StructProposal~ struct_proposals
        +int address
    }
    
    Analyzer --> AnalysisContext : builds
    Analyzer --> LLMResponse : parses from LLM
```

### Analysis Pipeline Flow

```mermaid
sequenceDiagram
    participant S as Supervisor
    participant A as Analyzer
    participant G as GhidraClient
    participant L as LLMClient
    
    S->>A: analyze(item, binary_info, known_results, strings)
    
    A->>A: _build_context(item, ...)
    A->>G: get_decompilation(addr)
    G-->>A: raw_decompilation
    A->>A: normalize(decompilation)
    
    A->>A: _build_prompt(context)
    A->>L: analyze_function(prompt, model)
    L-->>A: raw_json_response
    
    A->>A: parse_llm_json(raw_json_response)
    A->>A: _write_back(addr, response)
    
    A->>G: rename_function(addr, new_name)
    A->>G: set_function_signature(addr, signature)
    
    A-->>S: FunctionResult
```

### Context Building Strategy

The Analyzer assembles a comprehensive `AnalysisContext` for each function:

**Primary Decompilation** [kong/agent/analyzer.py:219]():
- Fetches function decompilation via `GhidraClient.get_decompilation()`.
- Applies syntactic normalization to clean Ghidra artifacts.

**Caller/Callee Snippets** [kong/agent/analyzer.py:221-222]():
- Limits: 3 callers, 5 callees.
- Includes first 10 lines of each related function [kong/agent/analyzer.py:248]().
- Resolved names prioritize already-analyzed results [kong/agent/analyzer.py:255-262]().

**String References** [kong/agent/analyzer.py:264-276]():
- Uses `GhidraClient.get_xrefs_from()` to find data references.
- Filters string database to those referenced by the function.

**Sources:** [kong/agent/analyzer.py:208-234](), [kong/agent/analyzer.py:236-276]()

---

## LLM Client: Protocol and Usage

Kong abstracts LLM interaction behind the `LLMClient` protocol, allowing the core analysis logic to remain decoupled from specific API implementations.

### LLMClient Protocol

The protocol [kong/agent/analyzer.py:61-82]() defines three analysis modes:

1. **Single Function Analysis** (`analyze_function`): Standard mode for sequential processing.
2. **Tool-Augmented Analysis** (`analyze_with_tools`): For deobfuscation with iterative tool use.
3. **Batch Analysis** (`analyze_function_batch`): Process multiple functions in one prompt.

### Token Usage Tracking

The `AnthropicClient` tracks token consumption across all API calls using the `TokenUsage` class [kong/llm/client.py:46](). Cost calculation occurs at the model level, with pricing tiers defined for models like `claude-opus-4-6` and `claude-haiku-4-5-20251001` [kong/llm/usage.py:25-38]().

**Sources:** [kong/agent/analyzer.py:61-82](), [kong/llm/client.py:25-46](), [kong/llm/usage.py:25-38]()

---

## Ghidra Client: Binary Analysis Interface

The `GhidraClient` abstracts all interaction with the Ghidra reverse engineering platform through PyGhidra [kong/ghidra/client.py:53]().

### Critical Operations

| Operation | Method | Purpose |
|-----------|--------|---------|
| **Decompilation** | `get_decompilation(addr)` | Invokes Ghidra's decompiler, returns C pseudocode [kong/ghidra/client.py:187-205]() |
| **Function Enumeration** | `list_functions()` | Returns all functions in the binary [kong/ghidra/client.py:132-148]() |
| **Renaming** | `rename_function(addr, name)` | Updates function name in Ghidra database [kong/ghidra/client.py:245-253]() |
| **Cross-References** | `get_xrefs_from(addr)` | Returns all code/data references from address [kong/ghidra/client.py:214-227]() |

The client operates through the **PyGhidra bridge**, which uses JPype to launch a Ghidra JVM process and expose Java APIs to Python [kong/ghidra/client.py:84-97]().

**Sources:** [kong/ghidra/client.py:53-253]()

---

## Batch Processing Architecture

Kong optimizes LLM API usage by batching multiple functions into a single prompt when possible.

**Batching Strategy** [kong/agent/supervisor.py:301-338]():

1. **Chunk Size Limits**:
   - `MAX_PROMPT_CHARS = 400_000` characters [kong/agent/supervisor.py:33]().
   - `MAX_CHUNK_FUNCTIONS = 120` functions [kong/agent/supervisor.py:34]().
   
2. **Chunk Building Algorithm** [kong/agent/supervisor.py:301-338]():
   - Sort functions by decompilation length.
   - Build prompt incrementally, measuring character count.
   
3. **Response Matching** [kong/agent/supervisor.py:408-458]():
   - LLM returns list of results with `address` field.
   - Responses matched to functions via `by_addr[func.address]`.

**Sources:** [kong/agent/supervisor.py:33-34](), [kong/agent/supervisor.py:301-459]()

---

## Error Handling and Resilience

### Robust JSON Parsing

The Analyzer uses a two-stage JSON parsing strategy [kong/agent/analyzer.py:448-469]():

1. **Stage 1**: Strip markdown fences with `strip_markdown_fences()` [kong/agent/analyzer.py:47-58]().
2. **Stage 2**: Attempt `json.loads()`, fall back to `json_repair.loads()` on failure [kong/agent/analyzer.py:454-461]().

This handles common LLM output issues like wrapping JSON in markdown code blocks or trailing commas.

**Sources:** [kong/agent/analyzer.py:47-58](), [kong/agent/analyzer.py:448-469]()

---

## Thread Safety and Pause/Resume

The Supervisor supports pause/resume functionality for TUI interaction [kong/agent/supervisor.py:97-110]():

- `_paused: bool` - State flag [kong/agent/supervisor.py:77]().
- `_resume_event: threading.Event` - Synchronization primitive [kong/agent/supervisor.py:78]().
- `_wait_if_paused()` - Blocks the analysis thread until `resume()` is called [kong/agent/supervisor.py:108-110]().

**Sources:** [kong/agent/supervisor.py:77-110]()

---

# Page: Supervisor

# Supervisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/events.py](kong/agent/events.py)
- [kong/agent/models.py](kong/agent/models.py)
- [kong/agent/prompts.py](kong/agent/prompts.py)
- [kong/agent/queue.py](kong/agent/queue.py)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/agent/type_recovery.py](kong/agent/type_recovery.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)

</details>



The `Supervisor` class is the central orchestration component in Kong's analysis pipeline. It coordinates the execution of all five analysis phases (Triage → Analysis → Cleanup → Synthesis → Export), manages shared state across phases, emits events for observability, and provides interactive control capabilities.

---

## Class Overview and Initialization

The `Supervisor` class is defined in [kong/agent/supervisor.py:47-62]() and serves as the main entry point for executing Kong's analysis workflow. It accepts a `GhidraClient`, configuration, and optional `LLMClient` and `SignatureDB` instances.

### Constructor Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `client` | `GhidraClient` | Interface to Ghidra for binary analysis operations | Required |
| `config` | `KongConfig` | System configuration including output settings | Required |
| `llm_client` | `LLMClient \| None` | Optional LLM client for AI-powered analysis | `None` |
| `signature_db` | `SignatureDB \| None` | Database of known function signatures | Creates new instance |

The constructor initializes all state containers, event infrastructure, and caching mechanisms used throughout the pipeline execution [kong/agent/supervisor.py:63-81]().

**Sources:** [kong/agent/supervisor.py:47-81]()

---

## State Management

The Supervisor maintains several critical state containers that accumulate data as the pipeline progresses.

### State Containers Diagram

```mermaid
graph TB
    subgraph Supervisor["Supervisor Class [kong/agent/supervisor.py:47]"]
        queue["queue: WorkQueue [kong/agent/queue.py:24]"]
        results["results: dict[int, FunctionResult] [kong/agent/models.py:68]"]
        stats["stats: AnalysisStats [kong/agent/models.py:14]"]
        decompCache["_decompilation_cache: dict[int, str]"]
        structAccum["struct_accumulator: StructAccumulator [kong/agent/type_recovery.py:38]"]
        triageResult["triage_result: TriageResult | None"]
        synthesisResult["_synthesis_result: SynthesisResult | None"]
    end
    
    subgraph Metadata["Binary Metadata"]
        binaryInfo["binary_info: BinaryInfo | None"]
        functions["functions: list[FunctionInfo]"]
        funcByAddr["_functions_by_addr: dict[int, FunctionInfo]"]
        strings["strings: list[StringEntry]"]
    end
    
    subgraph EventSystem["Event System [kong/agent/events.py]"]
        listeners["_listeners: list[EventCallback]"]
        pauseState["_paused: bool"]
        resumeEvent["_resume_event: threading.Event"]
    end
    
    queue -->|populates| results
    results -->|feeds| structAccum
    results -->|updates| stats
    triageResult -->|initializes| queue
    triageResult -->|provides| binaryInfo
    triageResult -->|provides| functions
    functions -->|builds| funcByAddr
    decompCache -->|speeds up| results
```

**Sources:** [kong/agent/supervisor.py:56-81](), [kong/agent/queue.py:24](), [kong/agent/models.py:14](), [kong/agent/models.py:68](), [kong/agent/type_recovery.py:38]()

### Core State Entities

*   **`self.results`**: Maps function addresses to `FunctionResult` objects containing analyzed names, signatures, and confidence [kong/agent/supervisor.py:69]().
*   **`self._decompilation_cache`**: Memoization cache for Ghidra decompilations to avoid redundant expensive calls [kong/agent/supervisor.py:80]().
*   **`self.stats`**: Aggregates metrics (analyzed, renamed, confidence buckets) via `AnalysisStats.record_result()` [kong/agent/supervisor.py:68](), [kong/agent/models.py:43-65]().
*   **`self.struct_accumulator`**: Collects `StructProposal` objects emitted by the LLM for unification in Phase 3 [kong/agent/supervisor.py:74](), [kong/agent/type_recovery.py:38-48]().

**Sources:** [kong/agent/supervisor.py:68-80](), [kong/agent/models.py:43-65](), [kong/agent/type_recovery.py:38-48]()

---

## Pipeline Execution Flow

The `run()` method orchestrates all five pipeline phases sequentially [kong/agent/supervisor.py:116-147]().

### Run Method State Machine

```mermaid
stateDiagram-v2
    [*] --> run_start: "run() called [kong/agent/supervisor.py:116]"
    
    run_start --> _run_triage: "stats.start_time = time.time()<br/>Emit RUN_START"
    
    _run_triage --> _run_analysis: "Triage complete [kong/agent/supervisor.py:125]"
    
    _run_analysis --> _run_cleanup: "Analysis complete [kong/agent/supervisor.py:126]"
    
    _run_cleanup --> _run_synthesis: "Cleanup complete [kong/agent/supervisor.py:127]"
    
    _run_synthesis --> _run_export: "Synthesis complete [kong/agent/supervisor.py:128]"
    
    _run_export --> run_complete: "Export complete [kong/agent/supervisor.py:129]"
    
    run_complete --> [*]: "Emit RUN_COMPLETE<br/>Return results"
    
    _run_triage --> error: "Exception"
    _run_analysis --> error: "Exception"
    _run_cleanup --> error: "Exception"
    _run_synthesis --> error: "Exception"
    _run_export --> error: "Exception"
    
    error --> [*]: "Emit RUN_ERROR [kong/agent/supervisor.py:131]"
```

**Sources:** [kong/agent/supervisor.py:116-147]()

### Phase Methods

| Method | Responsibilities | State Modified |
|--------|-----------------|----------------|
| `_run_triage()` | Enumerate functions, match signatures, build `WorkQueue` [kong/agent/supervisor.py:149-205]() | `functions`, `queue`, `binary_info` |
| `_run_analysis()` | Batch LLM analysis, handle obfuscation, writeback [kong/agent/supervisor.py:207-299]() | `results`, `stats`, `struct_accumulator` |
| `_run_cleanup()` | Unify structs via `StructAccumulator.unify()` and apply [kong/agent/supervisor.py:550-627]() | Ghidra DB, `results` |
| `_run_synthesis()` | Cross-function semantic refinement [kong/agent/supervisor.py:629-717]() | `results`, Ghidra DB |
| `_run_export()` | Generate `decompiled.c` and `analysis.json` [kong/agent/supervisor.py:719-786]() | Filesystem |

**Sources:** [kong/agent/supervisor.py:149-786]()

---

## Event System Integration

The Supervisor emits structured `Event` objects [kong/agent/events.py:55-60]() for TUI/CLI consumption.

### Event Emission Architecture

```mermaid
graph LR
    subgraph "Supervisor Logic [kong/agent/supervisor.py]"
        run["run()"]
        triage["_run_triage()"]
        analysis["_run_analysis()"]
    end
    
    subgraph "Event System [kong/agent/events.py]"
        emit["_emit(event: Event) [kong/agent/supervisor.py:92]"]
        EventType["EventType Enum [kong/agent/events.py:19]"]
    end
    
    run -->|RUN_START| emit
    triage -->|TRIAGE_QUEUE_BUILT| emit
    analysis -->|FUNCTION_COMPLETE| emit
    
    emit -->|iterates| listeners["_listeners: list[EventCallback]"]
    listeners --> callback["TUI/CLI Callback"]
```

**Sources:** [kong/agent/supervisor.py:88-95](), [kong/agent/events.py:19-53](), [kong/agent/events.py:55-60]()

---

## Interactive Control: Pause and Resume

The Supervisor supports pausing execution mid-pipeline using a `threading.Event` [kong/agent/supervisor.py:78-79]().

*   **`pause()`**: Clears the resume event, causing the next `_wait_if_paused()` call to block [kong/agent/supervisor.py:100-102]().
*   **`resume()`**: Sets the resume event, unblocking the analysis thread [kong/agent/supervisor.py:104-106]().
*   **`_wait_if_paused()`**: Block point checked before each function analysis and batch chunk [kong/agent/supervisor.py:108-110]().

**Sources:** [kong/agent/supervisor.py:78-110]()

---

## Batch Processing and Chunking

The Analysis phase groups functions into chunks to optimize LLM usage [kong/agent/supervisor.py:340-459]().

*   **`MAX_PROMPT_CHARS`**: 400,000 character limit per batch [kong/agent/supervisor.py:33]().
*   **`MAX_CHUNK_FUNCTIONS`**: 120 function limit per batch [kong/agent/supervisor.py:34]().
*   **`_split_into_chunks()`**: Dynamically partitions the `WorkQueue` based on character counts and function limits [kong/agent/supervisor.py:301-338]().

**Sources:** [kong/agent/supervisor.py:33-34](), [kong/agent/supervisor.py:301-338](), [kong/agent/supervisor.py:340-459]()

---

## Synthesis and Cleanup

### Type Recovery (Phase 3)
The Supervisor uses `StructAccumulator` to merge `StructProposal` objects [kong/agent/type_recovery.py:38](). Proposals are grouped by name and unified by merging fields at identical offsets [kong/agent/type_recovery.py:68-81](). The Supervisor then calls `apply_unified_structs` to create types in Ghidra [kong/agent/supervisor.py:586]().

### Semantic Synthesis (Phase 4)
The `SemanticSynthesizer` performs cross-function analysis to unify global variables and refine function names [kong/agent/supervisor.py:661-670](). The Supervisor applies these refinements by calling `client.rename_function` for each updated name [kong/agent/supervisor.py:697-703]().

**Sources:** [kong/agent/supervisor.py:586](), [kong/agent/supervisor.py:661-703](), [kong/agent/type_recovery.py:38-81]()

---

## Testing

The Supervisor is tested in `tests/test_agent_supervisor.py`.
*   **Lifecycle**: `test_all_five_phases_run` ensures the pipeline completes in order [tests/test_agent_supervisor.py:63-74]().
*   **Triage**: `test_triage_builds_queue` verifies call-graph-aware ordering [tests/test_agent_supervisor.py:99-115]().
*   **Analysis**: `test_chunk_analysis_emits_events` validates batch processing events [tests/test_agent_supervisor.py:143-166]().

**Sources:** [tests/test_agent_supervisor.py:63-166]()

---

# Page: Analyzer

# Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/analyzer.py](kong/agent/analyzer.py)
- [kong/agent/events.py](kong/agent/events.py)
- [kong/agent/models.py](kong/agent/models.py)
- [kong/agent/prompts.py](kong/agent/prompts.py)
- [kong/agent/type_recovery.py](kong/agent/type_recovery.py)
- [tests/test_agent_analyzer.py](tests/test_agent_analyzer.py)
- [tests/test_type_recovery.py](tests/test_type_recovery.py)

</details>



The **Analyzer** is the core component responsible for analyzing individual functions using LLM-powered reverse engineering. It assembles rich context from Ghidra, constructs prompts, interacts with the LLM to obtain structured analysis results, and writes the findings back to Ghidra's program database.

For information about the broader five-phase pipeline that orchestrates the Analyzer, see [Five-Phase Pipeline](#3.2). For details on LLM client interaction and token tracking, see [LLM Integration](#4.3). For deobfuscation capabilities that integrate with the Analyzer, see [Deobfuscation Pipeline](#8.1).

**Sources:** [kong/agent/analyzer.py:1-7]()

---

## Overview

The `Analyzer` class ([kong/agent/analyzer.py:146-164]()) takes a `WorkItem` from the analysis queue and performs a complete analysis cycle:

1. **Context Building** - Gathers decompilation, caller/callee snippets, strings, known functions, and struct types.
2. **Normalization** - Cleans Ghidra decompiler artifacts using syntactic normalization via `normalize()` ([kong/agent/analyzer.py:219]()).
3. **Prompt Construction** - Assembles a structured prompt for the LLM.
4. **LLM Interaction** - Sends the prompt to the LLM (e.g., Claude) and receives a structured JSON response.
5. **Response Parsing** - Extracts function name, signature, confidence, comments, and struct proposals using `parse_llm_json()` ([kong/agent/analyzer.py:448-487]()).
6. **Writeback** - Updates Ghidra with the analysis results (name, signature, comments) via `_write_back()` ([kong/agent/analyzer.py:391-418]()).

The Analyzer operates as a stateless transformer: each invocation of `analyze()` is independent, with all necessary context explicitly provided as parameters.

**Sources:** [kong/agent/analyzer.py:165-206]()

---

## Class Structure and Dependencies

The following diagram maps the Python classes used by the Analyzer to their roles in the system.

### Analyzer Class Diagram
```mermaid
classDiagram
    class Analyzer {
        +GhidraClient client
        +LLMClient llm
        +Deobfuscator _deobfuscator
        +analyze(WorkItem, BinaryInfo, dict, list) FunctionResult
        +build_batch_prompt(list) str
        -_build_context() AnalysisContext
        -_build_prompt() str
        -_write_back() bool
        -_get_snippets() list
        -_resolve_name() str
        -_get_referenced_strings() list
        +parse_llm_json(str) LLMResponse
        +parse_llm_json_batch(str) list
        -_parse_struct_proposals(dict) list
    }
    
    class AnalysisContext {
        +FunctionInfo function
        +str decompilation
        +BinaryInfo binary_info
        +list~FunctionSnippet~ caller_snippets
        +list~FunctionSnippet~ callee_snippets
        +list~str~ referenced_strings
        +dict~int,str~ known_functions
        +list~StructDefinition~ known_types
    }
    
    class LLMResponse {
        +str name
        +str signature
        +int confidence
        +str classification
        +str comments
        +str reasoning
        +list~VariableRename~ variables
        +list~StructProposal~ struct_proposals
        +str raw
        +int input_tokens
        +int output_tokens
        +int address
    }
    
    class FunctionSnippet {
        +int address
        +str name
        +str snippet
    }
    
    class StructProposal {
        +str name
        +int total_size
        +list~StructFieldProposal~ fields
        +str used_by_param
        +int source_function
    }
    
    class StructFieldProposal {
        +str name
        +str data_type
        +int offset
        +int size
    }
    
    class VariableRename {
        +str old_name
        +str new_name
    }
    
    class WorkItem {
        +FunctionInfo function
        +list~int~ callers
        +list~int~ callees
    }
    
    class FunctionResult {
        +int address
        +str original_name
        +str name
        +str signature
        +int confidence
        +str classification
        +str comments
        +bool signature_applied
        +list~StructProposal~ struct_proposals
    }
    
    Analyzer --> GhidraClient : "uses"
    Analyzer --> LLMClient : "uses"
    Analyzer --> Deobfuscator : "optional"
    Analyzer ..> WorkItem : "input"
    Analyzer ..> FunctionResult : "output"
    Analyzer --> AnalysisContext : "builds"
    Analyzer --> LLMResponse : "parses"
    AnalysisContext --> FunctionSnippet : "contains"
    LLMResponse --> StructProposal : "contains"
    LLMResponse --> VariableRename : "contains"
    StructProposal --> StructFieldProposal : "contains"
```

**Sources:** [kong/agent/analyzer.py:84-145](), [kong/agent/analyzer.py:146-164](), [kong/agent/queue.py:18-24](), [kong/agent/models.py:68-86]()

---

## Analysis Workflow

The `analyze()` method implements the complete analysis pipeline for a single function. It integrates deobfuscation if techniques are detected.

### Execution Flow
```mermaid
stateDiagram-v2
    [*] --> BuildContext
    
    state BuildContext {
        [*] --> GetDecompilation
        GetDecompilation --> NormalizeDecompilation
        NormalizeDecompilation --> GetCallerSnippets
        GetCallerSnippets --> GetCalleeSnippets
        GetCalleeSnippets --> GetReferencedStrings
        GetReferencedStrings --> BuildKnownFunctionsMap
        BuildKnownFunctionsMap --> [*]
    }
    
    BuildContext --> ClassifyObfuscation
    
    ClassifyObfuscation --> CheckObfuscation
    CheckObfuscation --> Deobfuscate : "obfuscation detected"
    CheckObfuscation --> BuildPrompt : "clean"
    
    Deobfuscate --> ParseResponse
    BuildPrompt --> CallLLM
    CallLLM --> ParseResponse
    
    state ParseResponse {
        [*] --> StripMarkdownFences
        StripMarkdownFences --> ParseJSON
        ParseJSON --> JSONRepair : "parse failure"
        ParseJSON --> ExtractFields : "success"
        JSONRepair --> ExtractFields
        ExtractFields --> ParseStructProposals
        ParseStructProposals --> [*]
    }
    
    ParseResponse --> WriteBack
    
    state WriteBack {
        [*] --> RenameFunction
        RenameFunction --> SetSignature
        SetSignature --> AddComment
        AddComment --> [*]
    }
    
    WriteBack --> BuildFunctionResult
    BuildFunctionResult --> [*]
```

**Sources:** [kong/agent/analyzer.py:165-206](), [tests/test_agent_analyzer.py:60-144]()

---

## Context Building

The `_build_context()` method assembles all information needed to analyze a function. This provides the LLM with a comprehensive understanding of the function's role and relationships.

### Context Components

| Component | Source | Purpose |
|-----------|--------|---------|
| **Decompilation** | `GhidraClient.get_decompilation()` | The target function's C pseudocode |
| **Binary Info** | `BinaryInfo` | Architecture, format, compiler metadata |
| **Caller Snippets** | `_get_snippets()` | Shows how this function is used (limit: 3) |
| **Callee Snippets** | `_get_snippets()` | Shows what this function calls (limit: 5) |
| **Referenced Strings** | `_get_referenced_strings()` | String literals used by the function |
| **Known Functions** | `known_results` | Already-identified function names |
| **Known Types** | `known_types` | Available struct definitions for signature resolution |

### Context Assembly Flow
```mermaid
flowchart TD
    WorkItem["WorkItem<br/>function, callers, callees"]
    
    GetDecomp["GhidraClient.get_decompilation()<br/>Raw C pseudocode"]
    Normalize["normalize()<br/>kong/normalizer/syntactic.py"]
    NormalizedDecomp["Normalized decompilation<br/>undefined4 → int<br/>x + -5 → x - 5"]
    
    GetCallers["_get_snippets(callers)<br/>limit=3"]
    GetCallees["_get_snippets(callees)<br/>limit=5"]
    CallerSnippets["list[FunctionSnippet]<br/>First 10 lines each"]
    CalleeSnippets["list[FunctionSnippet]<br/>First 10 lines each"]
    
    GetXRefs["GhidraClient.get_xrefs_from()"]
    FilterStrings["Filter StringEntry list<br/>by cross-reference addresses"]
    ReferencedStrings["list[str]"]
    
    KnownResults["dict[int, FunctionResult]"]
    BuildKnownMap["Filter: name exists<br/>not skipped, not error"]
    KnownFunctions["dict[int, str]<br/>addr → name mapping"]
    
    KnownTypes["list[StructDefinition]<br/>From cleanup phase"]
    
    Context["AnalysisContext<br/>Assembled context object"]
    
    WorkItem --> GetDecomp
    GetDecomp --> Normalize
    Normalize --> NormalizedDecomp
    
    WorkItem --> GetCallers
    WorkItem --> GetCallees
    KnownResults --> GetCallers
    KnownResults --> GetCallees
    GetCallers --> CallerSnippets
    GetCallees --> CalleeSnippets
    
    WorkItem --> GetXRefs
    GetXRefs --> FilterStrings
    FilterStrings --> ReferencedStrings
    
    KnownResults --> BuildKnownMap
    BuildKnownMap --> KnownFunctions
    
    NormalizedDecomp --> Context
    CallerSnippets --> Context
    CalleeSnippets --> Context
    ReferencedStrings --> Context
    KnownFunctions --> Context
    KnownTypes --> Context
```

**Sources:** [kong/agent/analyzer.py:208-234](), [kong/agent/analyzer.py:236-277]()

---

## Prompt Construction

The `_build_prompt()` method ([kong/agent/analyzer.py:278-341]()) converts the `AnalysisContext` into a structured markdown prompt.

### Prompt Sections
1. **Binary Metadata**: Arch, format, and compiler.
2. **Target Function**: Name, address, and size.
3. **Decompilation**: The normalized C code in a code fence.
4. **Strings**: Referenced string literals.
5. **Call Graph**: Snippets of calling and called functions.
6. **Knowledge Base**: Map of addresses to already-identified names and known struct layouts.

### Batching
For efficiency, `build_batch_prompt()` ([kong/agent/analyzer.py:343-389]()) combines multiple function contexts into a single prompt. This uses `BATCH_SYSTEM_PROMPT` ([kong/agent/prompts.py:99-105]()) and `BATCH_OUTPUT_SCHEMA` ([kong/agent/prompts.py:108-124]()) to instruct the LLM to return a JSON array.

**Sources:** [kong/agent/analyzer.py:278-389](), [kong/agent/prompts.py:31-124]()

---

## Response Parsing

Parsing is designed to be resilient against LLM artifacts and partial outputs.

### Single Response Parsing
`parse_llm_json()` ([kong/agent/analyzer.py:448-487]()) performs the following:
1. **Strip Fences**: Removes markdown code blocks using `strip_markdown_fences()` ([kong/agent/analyzer.py:47-58]()).
2. **Repair**: Uses `json_repair.loads()` ([kong/agent/analyzer.py:456]()) to fix common JSON syntax errors.
3. **Extraction**: Maps JSON fields to `LLMResponse` attributes.
4. **Struct Proposals**: Calls `_parse_struct_proposals()` ([kong/agent/analyzer.py:421-445]()) to extract memory layout suggestions.

### Error Handling
If parsing fails even after repair, it returns an empty `LLMResponse` with a reasoning field describing the error ([kong/agent/analyzer.py:483-487]()).

**Sources:** [kong/agent/analyzer.py:45-58](), [kong/agent/analyzer.py:421-487]()

---

## Ghidra Writeback

The `_write_back()` method ([kong/agent/analyzer.py:391-418]()) applies results to the Ghidra database.

### Writeback Flow
```mermaid
flowchart TD
    Response["LLMResponse"]
    
    CheckName{"response.name<br/>non-empty?"}
    RenameFn["GhidraClient.rename_function()<br/>Update function name"]
    RenameFail["Log warning<br/>Continue processing"]
    
    CheckSig{"response.signature<br/>non-empty?"}
    SetSig["GhidraClient.set_function_signature()<br/>Apply signature"]
    SigSuccess["Return True<br/>Signature applied"]
    SigFail["Log debug<br/>Return False<br/>Will retry in cleanup"]
    
    CheckComment{"response.comments<br/>non-empty?"}
    AddComment["GhidraClient.add_comment()<br/>Add plate comment"]
    CommentFail["Log warning<br/>Continue processing"]
    
    Done["Writeback complete"]
    
    Response --> CheckName
    CheckName -->|"Yes"| RenameFn
    CheckName -->|"No"| CheckSig
    RenameFn -->|"Exception"| RenameFail
    RenameFn -->|"Success"| CheckSig
    RenameFail --> CheckSig
    
    CheckSig -->|"Yes"| SetSig
    CheckSig -->|"No"| CheckComment
    SetSig -->|"Exception"| SigFail
    SetSig -->|"Success"| SigSuccess
    SigSuccess --> CheckComment
    SigFail --> CheckComment
    
    CheckComment -->|"Yes"| AddComment
    CheckComment -->|"No"| Done
    AddComment --> Done
    AddComment -->|"Exception"| CommentFail
    CommentFail --> Done
```

### Signature Success Tracking
The method returns `True` only if the signature was successfully applied via `client.set_function_signature()` ([kong/agent/analyzer.py:410-415]()). If it fails (e.g., due to an unknown struct type), it returns `False`, signaling the `Supervisor` to retry during the Cleanup phase.

**Sources:** [kong/agent/analyzer.py:391-418](), [tests/test_agent_analyzer.py:123-144]()

---

## Type Recovery and Struct Proposals

During analysis, the LLM may identify struct patterns (pointer parameters accessed at fixed offsets).

1. **Detection**: The LLM includes `struct_proposals` in its JSON response based on instructions in `OUTPUT_SCHEMA` ([kong/agent/prompts.py:79-89]()).
2. **Accumulation**: These are captured in `FunctionResult.struct_proposals` ([kong/agent/models.py:83]()).
3. **Unification**: In the Cleanup phase, `StructAccumulator` ([kong/agent/type_recovery.py:38-139]()) merges proposals with the same name and compatible offsets.
4. **Application**: `apply_unified_structs()` ([kong/agent/type_recovery.py:158-197]()) creates the structs in Ghidra and retypes function parameters.

**Sources:** [kong/agent/type_recovery.py:38-197](), [kong/agent/prompts.py:79-96](), [kong/agent/models.py:83]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/__init__.py](kong/agent/__init__.py)
- [kong/agent/events.py](kong/agent/events.py)
- [kong/agent/models.py](kong/agent/models.py)
- [kong/agent/prompts.py](kong/agent/prompts.py)
- [kong/agent/type_recovery.py](kong/agent/type_recovery.py)
- [kong/llm/__init__.py](kong/llm/__init__.py)
- [kong/llm/client.py](kong/llm/client.py)
- [kong/llm/limits.py](kong/llm/limits.py)
- [kong/llm/openai_client.py](kong/llm/openai_client.py)
- [kong/llm/usage.py](kong/llm/usage.py)
- [tests/test_llm_client.py](tests/test_llm_client.py)
- [tests/test_openai_client.py](tests/test_openai_client.py)

</details>



## Purpose and Scope

This document describes Kong's integration with Large Language Models (LLMs) for automated function analysis and deobfuscation. While Kong primarily targets the Anthropic Claude API via `AnthropicClient`, it also supports OpenAI models through `OpenAIClient`. This layer handles token usage tracking, cost calculation, response parsing, and agentic tool-use loops.

For details on the analysis logic that utilizes these clients, see [Analyzer](4.2). For the broader context of the analysis pipeline, see [Phase 2: Analysis](5.2).

---

## Architecture Overview

Kong abstracts LLM interactions behind the `LLMClient` protocol (defined in `kong.agent.analyzer`), ensuring the core analysis engine remains decoupled from specific API providers.

### Component Interaction Diagram

```mermaid
graph TB
    Analyzer["Analyzer<br/>kong/agent/analyzer.py"]
    Protocol["LLMClient Protocol<br/>analyze_function()<br/>analyze_function_batch()<br/>analyze_with_tools()"]
    
    subgraph Clients ["LLM Client Implementations"]
        Anthropic["AnthropicClient<br/>kong/llm/client.py"]
        OpenAI["OpenAIClient<br/>kong/llm/openai_client.py"]
    end
    
    Usage["TokenUsage<br/>kong/llm/usage.py"]
    Limits["ModelLimits<br/>kong/llm/limits.py"]
    
    Analyzer -->|"calls via protocol"| Protocol
    Anthropic -.->|"implements"| Protocol
    OpenAI -.->|"implements"| Protocol
    
    Anthropic -->|"tracks"| Usage
    OpenAI -->|"tracks"| Usage
    
    Analyzer -->|"checks limits"| Limits
    
    style Protocol fill:none,stroke-dasharray: 5 5
    style Anthropic fill:none
    style OpenAI fill:none
```

**Sources:** [kong/agent/analyzer.py:59-74](), [kong/llm/client.py:25-35](), [kong/llm/openai_client.py:41-51]()

---

## Client Implementations

### AnthropicClient

The `AnthropicClient` is the primary implementation using the Anthropic SDK. It leverages specific features like **Prompt Caching** to reduce costs during iterative analysis.

- **Initialization:** Sets up the SDK with a default model (typically `claude-opus-4-6`) and a retry limit of 5 [kong/llm/client.py:37-46]().
- **Prompt Caching:** Methods like `analyze_function` and `analyze_with_tools` use the `cache_control: {"type": "ephemeral"}` header on system prompts to trigger Anthropic's caching mechanism [kong/llm/client.py:57-58]().

### OpenAIClient

The `OpenAIClient` provides compatibility with GPT-4o and reasoning models (o1/o3). It includes a translation layer `_convert_tools_to_openai` to map Anthropic-style tool schemas to OpenAI's function-calling format [kong/llm/openai_client.py:26-38]().

### Request/Response Flow

Both clients follow a similar sequence for single-function analysis:

```mermaid
sequenceDiagram
    participant A as Analyzer
    participant C as LLMClient
    participant API as LLM API (Anthropic/OpenAI)
    
    A->>C: analyze_function(prompt)
    C->>API: Send Request (System + User Messages)
    API-->>C: JSON/Text Response + Usage Metadata
    C->>C: _record_usage(response)
    C->>A: parse_llm_json(raw_text)
    Note over A: Writes to Ghidra
```

**Sources:** [kong/llm/client.py:48-74](), [kong/llm/openai_client.py:65-85]()

---

## Token Usage and Cost Tracking

Kong maintains a sophisticated tracking system in `kong/llm/usage.py` that calculates real-time costs based on published API pricing.

### Pricing Registry

The `PRICING_REGISTRY` contains `PricingTier` objects for various models, accounting for input, output, and cache-related rates [kong/llm/usage.py:25-38]().

| Model Category | Input (per 1M) | Output (per 1M) | Cache Read |
|:--- |:--- |:--- |:--- |
| **Claude Opus** | $5.00 | $25.00 | $0.50 (10% of input) |
| **GPT-4o** | $2.50 | $10.00 | $1.25 (50% of input) |
| **o1** | $15.00 | $60.00 | $7.50 (50% of input) |

### Usage Accumulation

The `TokenUsage` class aggregates data across multiple models used during a single session [kong/llm/usage.py:74-100]().

```mermaid
classDiagram
    class TokenUsage {
        +dict by_model
        +total_tokens: int
        +total_cost_usd: float
        +calls: int
    }
    class ModelTokenUsage {
        +input_tokens: int
        +output_tokens: int
        +cache_read_tokens: int
        +cache_creation_tokens: int
        +cost_usd(model_name) float
    }
    TokenUsage "1" *-- "many" ModelTokenUsage
```

**Sources:** [kong/llm/usage.py:56-100]()

---

## Batch Processing and Limits

To optimize throughput and cost, Kong groups multiple small functions into a single LLM request using `analyze_function_batch` [kong/llm/client.py:76-99]().

### Model Limits

The `kong/llm/limits.py` module defines constraints to prevent context window overflow or "lost in the middle" effects [kong/llm/limits.py:11-24]().

| Model | Max Prompt Chars | Max Functions/Batch |
|:--- |:--- |:--- |
| **Claude (all)** | 400,000 | 120 |
| **GPT-4o** | 350,000 | 80 |
| **o1** | 400,000 | 40 |

### Rate Limiting

The `RateLimiter` class implements a token-bucket style mechanism to respect API RPM (Requests Per Minute) and TPM (Tokens Per Minute) limits [kong/llm/limits.py:54-114]().

**Sources:** [kong/llm/limits.py:32-46](), [kong/llm/client.py:81-86]()

---

## Agentic Tool-Use Loop

For deobfuscation, Kong uses an iterative loop where the LLM can call external tools (e.g., symbolic executors) to simplify code before providing a final analysis.

### Deobfuscation Workflow

```mermaid
sequenceDiagram
    participant C as LLMClient
    participant API as LLM API
    participant E as ToolExecutor
    
    C->>API: System Prompt + Obfuscated Code + Tool Definitions
    loop Tool Interaction
        API-->>C: stop_reason="tool_use" (Request Tool X)
        C->>E: execute(tool_name, arguments)
        E-->>C: Tool Output (Simplified Code/Trace)
        C->>API: Send Tool Result
    end
    API-->>C: stop_reason="end_turn" (Final JSON Analysis)
    C->>C: Analyzer.parse_llm_json()
```

**Sources:** [kong/llm/client.py:101-170](), [kong/llm/openai_client.py:108-187]()

---

## Prompt Management

Prompts are defined in `kong/agent/prompts.py` and are designed to enforce strict JSON output.

- **`SYSTEM_PROMPT`**: Sets the persona of an expert reverse engineer and provides analysis rules [kong/agent/prompts.py:31-37]().
- **`OUTPUT_SCHEMA`**: Defines the exact JSON structure expected, including `name`, `confidence`, `classification`, and `struct_proposals` [kong/agent/prompts.py:68-96]().
- **`BATCH_SYSTEM_PROMPT`**: Instructs the model to return a JSON array of results for multiple functions [kong/agent/prompts.py:99-105]().

**Sources:** [kong/agent/prompts.py:5-28](), [kong/agent/prompts.py:108-124]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__init__.py](kong/__init__.py)
- [kong/agent/deobfuscator.py](kong/agent/deobfuscator.py)
- [kong/ghidra/__init__.py](kong/ghidra/__init__.py)
- [kong/ghidra/client.py](kong/ghidra/client.py)
- [kong/ghidra/environment.py](kong/ghidra/environment.py)
- [kong/ghidra/types.py](kong/ghidra/types.py)
- [tests/test_ghidra_client.py](tests/test_ghidra_client.py)
- [tests/test_ghidra_environment.py](tests/test_ghidra_environment.py)

</details>



## Purpose and Scope

This page documents Kong's integration with Ghidra, the NSA's open-source reverse engineering platform. Kong uses Ghidra in-process via PyGhidra and JPype to perform binary analysis, decompilation, and program database manipulation. This integration enables Kong to load stripped binaries, enumerate functions, extract decompilation, build call graphs, and write back recovered names, types, and signatures.

For information about how the `GhidraClient` is used within the analysis pipeline, see [System Architecture](). For details about specific pipeline phases that interact with Ghidra, see [Analysis Pipeline Phases]().

---

## Integration Architecture

Kong implements a multi-layer abstraction stack to interact with Ghidra's Java-based codebase from Python. The integration is in-process (not client-server), providing direct access to Ghidra's program database without RPC overhead.

### Layered Architecture

```mermaid
graph TB
    Kong["Kong Core System<br/>(Python)"]
    GhidraClient["GhidraClient<br/>kong/ghidra/client.py"]
    PyGhidra["PyGhidra<br/>Python bindings for Ghidra APIs"]
    JPype["JPype<br/>Python-Java bridge<br/>JVM in-process"]
    GhidraJVM["Ghidra JVM<br/>Java classes and APIs<br/>Program, Function, Decompiler"]
    
    Kong -->|"calls"| GhidraClient
    GhidraClient -->|"uses"| PyGhidra
    PyGhidra -->|"wraps"| JPype
    JPype -->|"executes"| GhidraJVM
    
    GhidraClient -.->|"returns"| DataStructs["Data Structures<br/>FunctionInfo, BinaryInfo<br/>XRef, StructDefinition"]
```

**Sources:** [kong/ghidra/client.py:1-5](), [kong/ghidra/client.py:13-14](), [kong/ghidra/client.py:53-61]()

### Component Responsibilities

| Component | Role | Implementation |
|-----------|------|----------------|
| `GhidraClient` | High-level API for Kong's binary analysis operations | [kong/ghidra/client.py:53-83]() |
| Environment Detection | Auto-discovers Ghidra and JDK installations | [kong/ghidra/environment.py:1-12]() |
| Data Types | Python dataclasses representing Ghidra entities | [kong/ghidra/types.py:1-184]() |
| PyGhidra | Provides Pythonic wrappers over Ghidra's Java APIs | [kong/ghidra/client.py:13]() |
| JPype | Java Virtual Machine bridge for Python | [kong/ghidra/client.py:1-5]() |

**Sources:** [kong/ghidra/client.py:1-5](), [kong/ghidra/environment.py:1-12](), [kong/ghidra/types.py:1-184]()

---

## GhidraClient

The `GhidraClient` class [kong/ghidra/client.py:53]() provides the primary interface between Kong and Ghidra. It manages the lifecycle of a Ghidra program instance and exposes methods for binary analysis operations.

### Client Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: "GhidraClient(binary_path, install_dir)"
    Created --> Opening: "client.open()"
    Opening --> EnvironmentCheck: "find_ghidra_install()"
    EnvironmentCheck --> JVMSetup: "pyghidra.start(install_dir)"
    JVMSetup --> BinaryImport: "pyghidra.open_program(binary_path)"
    BinaryImport --> Ready: "Program loaded"
    
    Ready --> Operations: "list_functions()<br/>get_decompilation()<br/>get_binary_info()<br/>set_function_name()"
    Operations --> Ready
    
    Ready --> Closing: "client.close()"
    Closing --> [*]: "Cleanup context"
    
    EnvironmentCheck --> Error: "Ghidra not found"
    BinaryImport --> Error: "Binary load failed"
    Error --> [*]
```

**Sources:** [kong/ghidra/client.py:63-114](), [kong/ghidra/environment.py:87-125]()

### Key Methods

The `GhidraClient` exposes operations that Kong's pipeline phases use extensively:

| Method | Purpose | Returns | Definition |
|--------|---------|---------|------------|
| `open()` | Initialize PyGhidra JVM and open the binary | `GhidraClient` | [kong/ghidra/client.py:84-97]() |
| `close()` | Close the program and release resources | `None` | [kong/ghidra/client.py:99-109]() |
| `get_binary_info()` | Extract metadata (arch, format, compiler) | `BinaryInfo` | [kong/ghidra/client.py:116-130]() |
| `list_functions()` | Enumerate all functions in the binary | `list[FunctionInfo]` | [kong/ghidra/client.py:132-148]() |
| `get_function_info(addr)` | Get detailed info (params, local vars) | `FunctionInfo` | [kong/ghidra/client.py:150-185]() |
| `get_decompilation(addr)` | Get decompiled C source for a function | `str` | [kong/ghidra/client.py:187-205]() |

**Sources:** [kong/ghidra/client.py:84-205]()

### Exception Handling

The client defines a custom exception type `GhidraClientError` [kong/ghidra/client.py:37-38]() for wrapping all Ghidra-related errors, such as calling properties before the program is opened [kong/ghidra/client.py:74-82]() or decompilation failures [kong/ghidra/client.py:197-201]().

---

## Environment Detection

Kong automatically detects Ghidra and JDK installations to minimize manual configuration. The detection logic is implemented in [kong/ghidra/environment.py]().

### Detection Flow

```mermaid
flowchart TD
    Start["Environment Setup"]
    
    Start --> CheckGhidraEnv["Check GHIDRA_INSTALL_DIR"]
    CheckGhidraEnv -->|"Set"| ValidateGhidra["Validate directory"]
    CheckGhidraEnv -->|"Not set"| TryHomebrew["brew --prefix ghidra"]
    
    ValidateGhidra -->|"Valid"| GhidraFound["Ghidra: Found"]
    ValidateGhidra -->|"Invalid"| TryHomebrew
    
    TryHomebrew -->|"Success"| CheckLibexec["Check for libexec/"]
    TryHomebrew -->|"Failed"| TryCommonPaths["Try /opt/ghidra*, /Applications/ghidra*"]
    
    CheckLibexec -->|"Exists"| GhidraFound
    CheckLibexec -->|"Missing"| TryCommonPaths
    
    TryCommonPaths -->|"Found"| GhidraFound
    TryCommonPaths -->|"Not found"| GhidraNotFound["Ghidra: Not found"]
    
    GhidraFound --> CheckJavaEnv["Check JAVA_HOME"]
    
    CheckJavaEnv -->|"Set"| CheckJavaVersion["Check major version >= 21"]
    CheckJavaEnv -->|"Not set"| TryMacOSUtil["/usr/libexec/java_home -v 21+"]
    
    CheckJavaVersion -->|">= 21"| JavaFound["JDK: Found"]
    CheckJavaVersion -->|"< 21"| TryMacOSUtil
    
    TryMacOSUtil -->|"Success"| CheckJavaVersion
    TryMacOSUtil -->|"Failed"| TryBrewJDK["brew --prefix openjdk@21"]
    
    TryBrewJDK -->|"Found"| JavaFound
    TryBrewJDK -->|"Failed"| JavaNotFound["JDK: Not found"]
```

**Sources:** [kong/ghidra/environment.py:15-125](), [tests/test_ghidra_environment.py:17-126]()

### Detection Functions

#### `find_ghidra_install()`

Searches for Ghidra installation in the following order:
1. `GHIDRA_INSTALL_DIR` environment variable [kong/ghidra/environment.py:97-100]().
2. Homebrew installation (`brew --prefix ghidra`) [kong/ghidra/environment.py:102-116]().
3. Common installation paths (`/opt/ghidra*`, `/Applications/ghidra*`) [kong/ghidra/environment.py:118-123]().

**Sources:** [kong/ghidra/environment.py:87-125]()

#### `find_java_home(min_version=21)`

Searches for compatible JDK (version 21+) by checking `JAVA_HOME` [kong/ghidra/environment.py:42-48](), macOS `java_home` utility [kong/ghidra/environment.py:50-61](), and Homebrew packages [kong/ghidra/environment.py:65-82]().

**Sources:** [kong/ghidra/environment.py:33-84]()

---

## Data Structures

Kong defines Python dataclasses in [kong/ghidra/types.py]() to represent Ghidra entities. These provide type-safe, Pythonic interfaces over the underlying Java objects.

### Core Data Types

```mermaid
classDiagram
    class BinaryInfo {
        +str arch
        +str format
        +str endianness
        +int word_size
        +str compiler
        +str name
        +int min_address
        +int max_address
    }
    
    class FunctionInfo {
        +int address
        +str name
        +int size
        +bool is_thunk
        +list~ParameterInfo~ params
        +str return_type
        +list~VariableInfo~ local_vars
        +str calling_convention
        +FunctionClassification classification
    }
    
    class FunctionClassification {
        <<enumeration>>
        IMPORTED
        THUNK
        TRIVIAL
        SMALL
        MEDIUM
        LARGE
    }
    
    class XRef {
        +int from_addr
        +int to_addr
        +str ref_type
    }
    
    class StructDefinition {
        +str name
        +int size
        +list~StructField~ fields
    }
    
    class StructField {
        +str name
        +str data_type
        +int offset
        +int size
    }
    
    FunctionInfo --> FunctionClassification
    StructDefinition --> StructField
```

**Sources:** [kong/ghidra/types.py:9-108]()

### FunctionClassification

The `_classify` helper [kong/ghidra/client.py:41-50]() categorizes functions based on instruction count:
- `THUNK`: If `is_thunk` is true [kong/ghidra/client.py:42-43]().
- `TRIVIAL`: Size <= 16 [kong/ghidra/client.py:44-45]().
- `SMALL`: Size <= 64 [kong/ghidra/client.py:46-47]().
- `MEDIUM`: Size <= 256 [kong/ghidra/client.py:48-49]().
- `LARGE`: Size > 256 [kong/ghidra/client.py:50]().

**Sources:** [kong/ghidra/client.py:41-50](), [kong/ghidra/types.py:9-15]()

---

## Deobfuscator Integration

The `Deobfuscator` agent [kong/agent/deobfuscator.py:149]() utilizes the `GhidraClient` to perform tool-driven deobfuscation.

### Deobfuscation Flow

```mermaid
graph TD
    Analyzer["Analyzer Agent"] --> Deob["Deobfuscator Agent"]
    Deob --> Classify["classify_obfuscation(decompiled)"]
    Classify -->|"Matches Patterns"| Techs["List[ObfuscationType]"]
    Deob -->|"LLM analyze_with_tools"| Tools["ToolExecutor(GhidraClient)"]
    
    subgraph "Ghidra Interaction"
        Tools -->|"Call"| GC["GhidraClient"]
        GC -->|"get_decompilation"| Decomp["C Code"]
        GC -->|"get_xrefs_to"| XRefs["XRefs"]
    end
```

**Sources:** [kong/agent/deobfuscator.py:74-93](), [kong/agent/deobfuscator.py:149-188]()

### Obfuscation Detection
The system uses regex patterns to detect common obfuscation techniques in decompiled code:
- **Control Flow Flattening**: Detects `while(1)` loops with `switch` statements and multiple cases [kong/agent/deobfuscator.py:96-103]().
- **Bogus Control Flow**: Searches for opaque predicates [kong/agent/deobfuscator.py:52-57](), [kong/agent/deobfuscator.py:106-108]().
- **Instruction Substitution**: Identifies complex arithmetic identities [kong/agent/deobfuscator.py:59-63](), [kong/agent/deobfuscator.py:111-113]().
- **String Encryption**: Detects XOR loops or stack-string patterns [kong/agent/deobfuscator.py:65-71](), [kong/agent/deobfuscator.py:116-119]().

**Sources:** [kong/agent/deobfuscator.py:45-132]()

---

# Page: Analysis Pipeline Phases

# Analysis Pipeline Phases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARKS.md](BENCHMARKS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)

</details>



## Purpose and Scope

This document provides an overview of Kong's five-phase analysis pipeline: the sequential execution model, data dependencies between phases, and how the `Supervisor` orchestrates the entire workflow. Each phase is covered in detail in its respective child page:

- [Phase 1: Triage](#5.1) — Function enumeration and signature matching
- [Phase 2: Analysis](#5.2) — LLM-driven function analysis
- [Phase 3: Cleanup](#5.3) — Type unification and signature retry
- [Phase 4: Synthesis](#5.4) — Cross-function semantic refinement
- [Phase 5: Export](#5.5) — Output generation

For architectural context, see [System Architecture](#3). For component implementation details, see [Supervisor](#4.1) and [Analyzer](#4.2).

---

## Pipeline Architecture

Kong's analysis pipeline is a **strict sequential state machine** where each phase must complete before the next begins. The `Supervisor` class orchestrates all five phases and emits structured events for observability.

### Sequential Execution Model

```mermaid
stateDiagram-v2
    [*] --> TRIAGE
    
    TRIAGE --> ANALYSIS: "TriageResult produced"
    ANALYSIS --> CLEANUP: "All functions analyzed"
    CLEANUP --> SYNTHESIS: "Types unified, signatures retried"
    SYNTHESIS --> EXPORT: "Cross-function refinements applied"
    EXPORT --> [*]: "Output files written"
    
    note right of TRIAGE
        Supervisor._run_triage()
        - Function enumeration
        - Signature matching
        - Call graph construction
        - Work queue building
    end note
    
    note right of ANALYSIS
        Supervisor._run_analysis()
        - Bottom-up function analysis
        - LLM interaction
        - Deobfuscation
        - Ghidra writeback
    end note
    
    note right of CLEANUP
        Supervisor._run_cleanup()
        - Struct unification
        - Signature retry
    end note
    
    note right of SYNTHESIS
        Supervisor._run_synthesis()
        - Global variable unification
        - Struct synthesis
        - Name refinement
    end note
    
    note right of EXPORT
        Supervisor._run_export()
        - decompiled.c generation
        - analysis.json generation
        - Ghidra DB writeback
    end note
```

**Sources:** [kong/agent/supervisor.py:125-129](), [README.md:76-114]()

### Supervisor Orchestration

The `Supervisor.run()` method drives the entire pipeline:

```mermaid
graph TB
    run["Supervisor.run()"]
    triage["_run_triage()"]
    analysis["_run_analysis()"]
    cleanup["_run_cleanup()"]
    synthesis["_run_synthesis()"]
    export["_run_export()"]
    
    run --> triage
    triage --> analysis
    analysis --> cleanup
    cleanup --> synthesis
    synthesis --> export
    
    triage_result["TriageResult<br/>- functions<br/>- queue<br/>- binary_info<br/>- strings"]
    results_dict["results: dict[int, FunctionResult]<br/>- Updated incrementally<br/>- Cached in Supervisor"]
    struct_acc["StructAccumulator<br/>- Collects proposals<br/>- Unified in cleanup"]
    synthesis_result["SynthesisResult<br/>- globals<br/>- structs<br/>- name_refinements"]
    export_data["ExportData<br/>- Aggregates all results"]
    
    triage --> triage_result
    triage_result --> analysis
    analysis --> results_dict
    analysis --> struct_acc
    results_dict --> cleanup
    struct_acc --> cleanup
    cleanup --> synthesis
    results_dict --> synthesis
    synthesis --> synthesis_result
    synthesis_result --> export
    results_dict --> export
    export --> export_data
```

**Sources:** [kong/agent/supervisor.py:116-147](), [kong/agent/supervisor.py:56-82]()

---

## Phase Summary

The following table provides a high-level overview of each phase's responsibilities, inputs, outputs, and key components:

| Phase | Method | Primary Responsibility | Key Inputs | Key Outputs | Event Types |
|-------|--------|----------------------|------------|-------------|-------------|
| **TRIAGE** | `_run_triage()` | Enumerate functions, match signatures, build work queue | Binary file, signature DB | `TriageResult`, `WorkQueue`, function list | `TRIAGE_FUNCTIONS_ENUMERATED`<br/>`TRIAGE_SIGNATURES_MATCHED`<br/>`TRIAGE_QUEUE_BUILT` |
| **ANALYSIS** | `_run_analysis()` | Analyze functions with LLM, detect/remove obfuscation | `WorkQueue`, Ghidra decompilation | `FunctionResult` per function, struct proposals | `FUNCTION_START`<br/>`FUNCTION_COMPLETE`<br/>`FUNCTION_ERROR`<br/>`DEOBFUSCATION_DETECTED` |
| **CLEANUP** | `_run_cleanup()` | Unify struct proposals, retry failed signatures | `StructAccumulator`, pending signatures | Unified struct types in Ghidra | `CLEANUP_TYPES_UNIFIED`<br/>`CLEANUP_TYPE_CREATED`<br/>`CLEANUP_SIGNATURES_RETRIED` |
| **SYNTHESIS** | `_run_synthesis()` | Cross-function analysis, global naming consistency | All `FunctionResult`s, decompilations | `SynthesisResult` with refinements | `SYNTHESIS_GLOBALS_UNIFIED`<br/>`SYNTHESIS_STRUCTS_SYNTHESIZED`<br/>`SYNTHESIS_NAMES_REFINED` |
| **EXPORT** | `_run_export()` | Generate output files, write to Ghidra DB | `ExportData` aggregation | `analysis.json`, `decompiled.c`, `events.log` | `EXPORT_FILE` |

**Sources:** [kong/agent/supervisor.py:149-199](), [kong/agent/events.py:1-50]()

---

## Data Dependencies Between Phases

Each phase produces data that subsequent phases consume. The `Supervisor` maintains these data structures throughout the pipeline:

```mermaid
graph LR
    subgraph "Phase 1: TRIAGE"
        T1["TriageAgent.run()"]
        T2["TriageResult"]
    end
    
    subgraph "Supervisor State"
        queue["self.queue: WorkQueue"]
        functions["self.functions: list[FunctionInfo]"]
        binary_info["self.binary_info: BinaryInfo"]
        strings["self.strings: list[StringEntry]"]
        results["self.results: dict[int, FunctionResult]"]
        struct_acc["self.struct_accumulator: StructAccumulator"]
        decomp_cache["self._decompilation_cache: dict[int, str]"]
        synthesis_res["self._synthesis_result: SynthesisResult"]
    end
    
    subgraph "Phase 2: ANALYSIS"
        A1["Analyzer.analyze()"]
        A2["FunctionResult per function"]
    end
    
    subgraph "Phase 3: CLEANUP"
        C1["StructAccumulator.unify()"]
        C2["apply_unified_structs()"]
    end
    
    subgraph "Phase 4: SYNTHESIS"
        S1["SemanticSynthesizer.synthesize()"]
        S2["SynthesisResult"]
    end
    
    subgraph "Phase 5: EXPORT"
        E1["export_source()"]
        E2["export_json()"]
    end
    
    T1 --> T2
    T2 --> queue
    T2 --> functions
    T2 --> binary_info
    T2 --> strings
    
    queue --> A1
    binary_info --> A1
    strings --> A1
    results --> A1
    decomp_cache --> A1
    
    A1 --> A2
    A2 --> results
    A2 --> struct_acc
    
    struct_acc --> C1
    C1 --> C2
    
    results --> S1
    decomp_cache --> S1
    S1 --> S2
    S2 --> synthesis_res
    
    results --> E1
    decomp_cache --> E1
    synthesis_res --> E1
    binary_info --> E1
    
    results --> E2
    binary_info --> E2
```

**Sources:** [kong/agent/supervisor.py:56-82](), [kong/agent/supervisor.py:116-147]()

### Critical Data Structures

#### `TriageResult`
Produced by Phase 1, consumed by Phase 2. Contains:
- `functions: list[FunctionInfo]` — All functions enumerated from the binary [kong/agent/triage.py:19]()
- `queue: WorkQueue` — Functions ordered bottom-up from call graph [kong/agent/triage.py:19]()
- `binary_info: BinaryInfo` — Architecture, compiler, format metadata [kong/agent/triage.py:19]()
- `strings: list[StringEntry]` — All strings extracted from binary [kong/agent/triage.py:19]()
- `matched_count: int` — Number of signature matches [kong/agent/triage.py:19]()

#### `results: dict[int, FunctionResult]`
Central accumulator updated throughout Phase 2. Each `FunctionResult` contains:
- `name: str` — Recovered function name [kong/agent/models.py:16]()
- `signature: str` — Function signature (return type + parameters) [kong/agent/models.py:16]()
- `confidence: int` — LLM confidence score (0-100) [kong/agent/models.py:16]()
- `struct_proposals: list[StructProposal]` — Struct types discovered [kong/agent/models.py:16]()
- `obfuscation_techniques: list[str]` — Detected obfuscation [kong/agent/models.py:16]()

#### `StructAccumulator`
Collects `StructProposal` objects during Phase 2, unified in Phase 3 via `unify()` method. [kong/agent/type_recovery.py:20]()

#### `SynthesisResult`
Produced by Phase 4, applied during Phase 5. Contains:
- `globals: dict[str, str]` — Global variable name mappings [kong/synthesis/semantic.py:29]()
- `structs: list[StructDefinition]` — Cross-function synthesized structs [kong/synthesis/semantic.py:29]()
- `name_refinements: dict[str, str]` — Address → refined function name [kong/synthesis/semantic.py:29]()

**Sources:** [kong/agent/triage.py:19](), [kong/agent/models.py:16](), [kong/agent/type_recovery.py:20](), [kong/synthesis/semantic.py:29]()

---

## Control Flow and State Management

### Execution Entry Point

The `Supervisor.run()` method is the single entry point for the entire pipeline:

```mermaid
sequenceDiagram
    participant CLI as "CLI / TUI"
    participant Sup as "Supervisor"
    participant Phase as "Phase Methods"
    participant Events as "Event Listeners"
    
    CLI->>Sup: run()
    Sup->>Events: RUN_START
    
    Sup->>Phase: _run_triage()
    Phase->>Events: PHASE_START (TRIAGE)
    Phase->>Events: TRIAGE_* events
    Phase->>Events: PHASE_COMPLETE (TRIAGE)
    
    Sup->>Phase: _run_analysis()
    Phase->>Events: PHASE_START (ANALYSIS)
    loop "For each function"
        Phase->>Events: FUNCTION_START
        Phase->>Events: FUNCTION_COMPLETE
    end
    Phase->>Events: PHASE_COMPLETE (ANALYSIS)
    
    Sup->>Phase: _run_cleanup()
    Phase->>Events: PHASE_START (CLEANUP)
    Phase->>Events: CLEANUP_* events
    Phase->>Events: PHASE_COMPLETE (CLEANUP)
    
    Sup->>Phase: _run_synthesis()
    Phase->>Events: PHASE_START (SYNTHESIS)
    Phase->>Events: SYNTHESIS_* events
    Phase->>Events: PHASE_COMPLETE (SYNTHESIS)
    
    Sup->>Phase: _run_export()
    Phase->>Events: PHASE_START (EXPORT)
    Phase->>Events: EXPORT_FILE events
    Phase->>Events: PHASE_COMPLETE (EXPORT)
    
    Sup->>Events: RUN_COMPLETE
    Sup-->>CLI: results dict
```

**Sources:** [kong/agent/supervisor.py:116-147](), [tests/test_agent_supervisor.py:63-74]()

### Pause/Resume Mechanism

The `Supervisor` supports pausing and resuming during the Analysis phase. This is primarily used by the TUI for interactive control:

| Method | Behavior | Used By |
|--------|----------|---------|
| `pause()` | Sets `_paused = True`, clears `_resume_event` | TUI 'p' keybind |
| `resume()` | Sets `_paused = False`, sets `_resume_event` | TUI 'p' keybind |
| `_wait_if_paused()` | Blocks until `_resume_event` is set | Called before each chunk in `_run_analysis()` |

**Sources:** [kong/agent/supervisor.py:97-111]()

### Error Handling

Each phase method wraps its execution in try-except blocks. Errors are handled as follows:

1. **Phase-level errors**: Emitted as `RUN_ERROR` event, pipeline halts [kong/agent/supervisor.py:130-136]()
2. **Function-level errors** (Analysis phase): Captured as `FunctionResult` with `error` field, pipeline continues [tests/test_agent_supervisor.py:168-189]()
3. **Synthesis errors**: Logged, synthesis skipped, pipeline continues

```mermaid
graph TD
    start["Supervisor.run()"]
    triage["_run_triage()"]
    analysis["_run_analysis()"]
    error_event["Emit RUN_ERROR event"]
    raise["raise exception"]
    
    start --> triage
    triage -->|"exception"| error_event
    error_event --> raise
    
    triage -->|"success"| analysis
    analysis -->|"exception"| error_event
    
    func_error["Function analysis error"]
    func_result["FunctionResult(error=str(e))"]
    continue["Continue to next function"]
    
    analysis --> func_error
    func_error --> func_result
    func_result --> continue
```

**Sources:** [kong/agent/supervisor.py:124-136](), [tests/test_agent_supervisor.py:168-189]()

---

## Decompilation Caching

To avoid redundant calls to Ghidra's decompiler, the `Supervisor` maintains a decompilation cache:

```python
# Initialized in __init__
self._decompilation_cache: dict[int, str] = {} [kong/agent/supervisor.py:80]

# Lazy-loaded via getter
def _get_decompilation(self, addr: int) -> str:
    if addr not in self._decompilation_cache:
        self._decompilation_cache[addr] = self.client.get_decompilation(addr)
    return self._decompilation_cache[addr] [kong/agent/supervisor.py:83-86]
```

This cache is populated during:
- **Phase 2 (Analysis)**: When building context for each function
- **Phase 4 (Synthesis)**: When gathering decompilations for cross-function analysis
- **Phase 5 (Export)**: When generating the final `decompiled.c` output

**Sources:** [kong/agent/supervisor.py:80-86]()

---

## Event-Driven Observability

Every phase emits structured events that enable real-time monitoring via TUI or headless console output. The event flow follows this pattern:

```mermaid
graph LR
    subgraph "Event Producers"
        triage["_run_triage()"]
        analysis["_run_analysis()"]
        cleanup["_run_cleanup()"]
        synthesis["_run_synthesis()"]
        export["_run_export()"]
    end
    
    subgraph "Event Emission"
        emit["Supervisor._emit(event)"]
    end
    
    subgraph "Event Listeners"
        tui["TUI Widgets"]
        headless["print_event()"]
        log["events.log"]
    end
    
    triage --> emit
    analysis --> emit
    cleanup --> emit
    synthesis --> emit
    export --> emit
    
    emit --> tui
    emit --> headless
    emit --> log
```

### Event Lifecycle Per Phase

Each phase emits:
1. `PHASE_START` — Phase begins [kong/agent/supervisor.py:151-155]()
2. Phase-specific progress events (e.g., `FUNCTION_COMPLETE`, `CLEANUP_TYPE_CREATED`)
3. `PHASE_COMPLETE` — Phase ends

Example from Analysis phase:

```
PHASE_START (ANALYSIS)
  → FUNCTION_START (0x00401000)
  → FUNCTION_COMPLETE (0x00401000)
  → FUNCTION_START (0x00401050)
  → DEOBFUSCATION_DETECTED (0x00401050)
  → FUNCTION_COMPLETE (0x00401050)
  ...
PHASE_COMPLETE (ANALYSIS)
```

**Sources:** [kong/agent/supervisor.py:88-95](), [kong/agent/events.py:1-50]()

---

## Phase Execution Order Rationale

The strict sequential ordering exists for the following data dependency reasons:

| Dependency | Reason |
|------------|--------|
| **TRIAGE → ANALYSIS** | Analysis requires the work queue (bottom-up ordered), function list, and binary metadata from triage |
| **ANALYSIS → CLEANUP** | Cleanup unifies struct proposals accumulated during analysis |
| **CLEANUP → SYNTHESIS** | Synthesis requires all function results to be finalized and struct types to be unified |
| **SYNTHESIS → EXPORT** | Export applies synthesis refinements to decompilations before writing output files |

Attempting to reorder phases would break these invariants. For example:
- Running SYNTHESIS before ANALYSIS → No function results to synthesize
- Running CLEANUP before ANALYSIS → No struct proposals to unify
- Running EXPORT before SYNTHESIS → Name refinements not applied

**Sources:** [kong/agent/supervisor.py:116-147](), [README.md:76-114]()

---

## Statistics Tracking

The `Supervisor` maintains an `AnalysisStats` object that tracks metrics across all phases:

```mermaid
graph TB
    stats["AnalysisStats"]
    
    triage_metrics["Triage Metrics:<br/>- total_functions<br/>- signature_matches"]
    analysis_metrics["Analysis Metrics:<br/>- analyzed<br/>- named<br/>- renamed<br/>- confirmed<br/>- high/medium/low_confidence<br/>- llm_calls<br/>- skipped<br/>- errors"]
    timing["Timing:<br/>- start_time<br/>- end_time<br/>- duration_seconds"]
    
    stats --> triage_metrics
    stats --> analysis_metrics
    stats --> timing
    
    record_result["stats.record_result(FunctionResult)"]
    analysis_metrics -.->|"updated by"| record_result
```

The `record_result()` method is called for each function in Phase 2:

- Increments `analyzed` counter
- Increments confidence bucket (`high_confidence`, `medium_confidence`, `low_confidence`)
- Increments `named` if function has a new name
- Increments `llm_calls` based on `FunctionResult.llm_calls`
- Increments `skipped` or `errors` if applicable

**Sources:** [kong/agent/supervisor.py:68](), [kong/agent/models.py:9](), [tests/test_agent_supervisor.py:191-195]()

---

## Next Steps

For detailed information on each phase:

- [Phase 1: Triage](#5.1) — Function enumeration, signature matching, call graph construction
- [Phase 2: Analysis](#5.2) — Bottom-up function analysis, context building, LLM interaction
- [Phase 3: Cleanup](#5.3) — Struct unification, signature retry logic
- [Phase 4: Synthesis](#5.4) — Cross-function semantic analysis and name refinement
- [Phase 5: Export](#5.5) — Output file generation and Ghidra DB writeback

For implementation details of core components, see [Supervisor](#4.1) and [Analyzer](#4.2).

**Sources:** [README.md:37-41](), [kong/agent/supervisor.py:1-147]()

---

# Page: Phase 1: Triage

# Phase 1: Triage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/queue.py](kong/agent/queue.py)
- [kong/agent/signatures.py](kong/agent/signatures.py)
- [kong/agent/triage.py](kong/agent/triage.py)
- [kong/signatures/crypto.json](kong/signatures/crypto.json)
- [kong/signatures/stdlib.json](kong/signatures/stdlib.json)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_agent_queue.py](tests/test_agent_queue.py)
- [tests/test_agent_triage.py](tests/test_agent_triage.py)

</details>



## Purpose and Scope

The Triage phase is the first of Kong's five-phase analysis pipeline. It establishes the foundation for all subsequent analysis by enumerating functions in the binary, identifying known library functions through signature matching, detecting compiler/language hints, and constructing a dependency-ordered work queue for analysis.

This page documents the Triage phase implementation, its outputs, and how it prepares the pipeline for function-level analysis. For information about the subsequent analysis of individual functions, see [Phase 2: Analysis](). For the overall pipeline architecture, see [Five-Phase Pipeline]().

---

## Overview

The Triage phase performs four primary operations:

1. **Function Enumeration** — Extract all function metadata from Ghidra's program database [kong/agent/triage.py:89-90]().
2. **Classification** — Categorize functions by size and type (trivial, small, medium, large, thunk, external) [kong/ghidra/types.py]().
3. **Signature Matching** — Identify known standard library and cryptographic functions using a name-based lookup [kong/agent/signatures.py:113-135]().
4. **Work Queue Construction** — Build a bottom-up dependency-ordered queue based on the call graph [kong/agent/queue.py:36-82]().

The phase is orchestrated by `Supervisor._run_triage()` which delegates to `TriageAgent` and produces a `TriageResult` containing all discovered metadata.

**Sources:** [kong/agent/triage.py:70-107](), [kong/agent/queue.py:24-82](), [kong/agent/signatures.py:45-135]()

---

## Triage Workflow

```mermaid
flowchart TD
    Start["Supervisor._run_triage()"] --> CreateAgent["Create TriageAgent(client, signature_db)"]
    CreateAgent --> RunTriage["TriageAgent.run()"]
    
    subgraph TriageAgent_run ["TriageAgent.run()"]
    RunTriage --> GetBinary["client.get_binary_info()"]
    GetBinary --> ListFunctions["client.list_functions()"]
    ListFunctions --> GetStrings["client.get_strings()"]
    
    GetStrings --> BuildCallGraph["_build_call_graph()"]
    BuildCallGraph --> MatchSigs["_match_signatures()"]
    MatchSigs --> DetectLang["_detect_language()"]
    DetectLang --> BuildQueue["_build_queue()"]
    end
    
    BuildQueue --> ReturnResult["Return TriageResult"]
    ReturnResult --> End["Phase complete"]
```

**Sources:** [kong/agent/triage.py:87-106](), [kong/agent/triage.py:108-115](), [kong/agent/triage.py:117-122](), [kong/agent/triage.py:124-175](), [kong/agent/triage.py:177-189]()

---

## Function Enumeration and Classification

### Enumeration Process

Function enumeration retrieves all functions from Ghidra's program database via `GhidraClient.list_functions()`. Each function is represented as a `FunctionInfo` object containing the address, name, size, and classification.

**Sources:** [kong/agent/triage.py:90](), [kong/ghidra/types.py:10-18]()

### Classification and Filtering

During work queue construction, functions are filtered based on their `FunctionClassification`. By default, `IMPORTED` and `THUNK` types are excluded from the analysis queue.

| Classification | Treatment in Queue | Source |
|----------------|-------------------|--------|
| `IMPORTED` | Skipped | [kong/agent/queue.py:53-55]() |
| `THUNK` | Skipped | [kong/agent/queue.py:54-55]() |
| `MEDIUM`/`LARGE`| Included | [kong/agent/queue.py:57-61]() |

**Sources:** [kong/agent/queue.py:51-61](), [tests/test_agent_queue.py:32-42]()

---

## Signature Matching

### Signature Database Structure

Kong maintains signature databases for known library functions in JSON format. These are loaded into a `SignatureDB` which maintains a normalized name index for fast lookup.

- `kong/signatures/stdlib.json` — C standard library functions (malloc, memcpy, etc.) [kong/signatures/stdlib.json:1-33]()
- `kong/signatures/crypto.json` — Cryptographic functions (AES, SHA256, etc.) [kong/signatures/crypto.json:1-118]()

```mermaid
graph LR
    subgraph "Signature Files"
        JSON["*.json files"]
    end
    
    subgraph "SignatureDB"
        Load["SignatureDB.load_file()"]
        Index["_name_index"]
        Normalize["_normalize()"]
    end
    
    subgraph "Matching Logic"
        Match["SignatureDB.match_functions()"]
        Lookup["SignatureDB.lookup()"]
    end
    
    JSON --> Load
    Load --> Normalize
    Normalize --> Index
    Match --> Lookup
    Lookup --> Index
```

**Sources:** [kong/agent/signatures.py:45-135](), [kong/agent/signatures.py:56-62]()

### Normalization and Aliases

To increase hit rates, `SignatureDB` normalizes names by stripping leading underscores and lowercasing them (e.g., `__memcpy` matches `memcpy`). It also indexes functions by their `aliases` defined in the JSON files.

**Sources:** [kong/agent/signatures.py:56-62](), [kong/agent/signatures.py:86-87](), [tests/test_agent_signatures.py:57-78]()

---

## Call Graph and Work Queue Construction

### Call Graph Construction

The `TriageAgent` builds a `CallGraph` containing adjacency lists of callers and callees for every function by querying the Ghidra xrefs.

**Sources:** [kong/agent/triage.py:20-28](), [kong/agent/triage.py:108-115]()

### Bottom-Up Work Queue Ordering

The `WorkQueue` is ordered bottom-up to ensure leaf functions are analyzed before their callers. This allows the LLM to use the results of analyzed callees as context when analyzing the caller.

1. **Depth Calculation**: `_compute_depths` uses a BFS upward from leaf nodes (functions with no callees).
2. **Priority**: `WorkItem` priority is calculated as `depth * 1,000,000 + func.size`. This ensures depth is the primary sort key, and smaller functions are analyzed first within the same depth.

```mermaid
flowchart TD
    subgraph QueueBuilding ["WorkQueue.build()"]
    Filter["Filter Analyzable Functions"] --> Depths["_compute_depths() via BFS"]
    Depths --> CreateItems["Create WorkItems with Priority"]
    CreateItems --> Sort["Sort by Priority (Ascending)"]
    end
    
    subgraph DepthLogic ["_compute_depths()"]
    Leaves["Identify Leaves (No Callees)"] --> Assign0["Depth = 0"]
    Assign0 --> Upward["Traverse Upward via Reverse Adjacency"]
    Upward --> MaxDepth["depth = max(callee_depths) + 1"]
    end
```

**Sources:** [kong/agent/queue.py:63-81](), [kong/agent/queue.py:84-132](), [tests/test_agent_queue.py:56-101]()

---

## Language and Compiler Detection

`TriageAgent._detect_language` uses heuristics to identify the source language and compiler, which provides critical context for the LLM during Phase 2.

| Language | Indicators | Source |
|----------|------------|--------|
| **Go** | Functions starting with `runtime.` or `main.main` | [kong/agent/triage.py:136-143]() |
| **Rust** | Mangled symbols containing `_ZN` and `17h` | [kong/agent/triage.py:145-148]() |
| **C++** | Mangled symbols (`_ZN`, `_ZSt`), `std::` namespace, or "vtable" in strings | [kong/agent/triage.py:151-163]() |
| **Compiler**| Strings containing "GCC:" or "clang" | [kong/agent/triage.py:165-173]() |

**Sources:** [kong/agent/triage.py:124-175](), [tests/test_agent_triage.py:161-202]()

---

## Triage Output: TriageResult

The output of this phase is a `TriageResult` object, which encapsulates the entire state required for the Analysis phase.

| Field | Type | Description |
|-------|------|-------------|
| `binary_info` | `BinaryInfo` | Architecture, format, and compiler info |
| `functions` | `list[FunctionInfo]` | All functions found in the binary |
| `strings` | `list[StringEntry]` | All strings extracted from the binary |
| `call_graph` | `CallGraph` | The adjacency lists for the binary |
| `signature_matches`| `list[SignatureMatch]`| Functions identified as standard library/crypto |
| `language_hints` | `LanguageHints` | Detected source language and compiler |
| `queue` | `WorkQueue` | The ordered queue of functions to analyze |

**Sources:** [kong/agent/triage.py:40-48](), [kong/agent/triage.py:98-106]()

---

# Page: Phase 2: Analysis

# Phase 2: Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/analyzer.py](kong/agent/analyzer.py)
- [kong/agent/deobfuscator.py](kong/agent/deobfuscator.py)
- [kong/ghidra/client.py](kong/ghidra/client.py)
- [tests/test_agent_analyzer.py](tests/test_agent_analyzer.py)
- [tests/test_deobfuscator.py](tests/test_deobfuscator.py)
- [tests/test_llm_tools.py](tests/test_llm_tools.py)

</details>



## Purpose and Scope

Phase 2: Analysis is the core processing phase where Kong analyzes each function in the binary using large language models (LLMs). This phase takes the work queue built during [Phase 1: Triage](#5.1), processes functions in bottom-up order to ensure callees are analyzed before callers, and produces function names, signatures, and type information for each function.

For information about how functions are initially enumerated and prioritized, see [Phase 1: Triage](#5.1). For information about post-processing of analysis results, see [Phase 3: Cleanup](#5.3) and [Phase 4: Synthesis](#5.4).

**Sources:** [kong/agent/analyzer.py:1-6](), [kong/agent/analyzer.py:165-206]()

## Overview

The Analysis phase implements two distinct processing strategies managed by the `Supervisor`:

| Strategy | Use Case | Implementation |
|----------|----------|----------------|
| **Batch Processing** | Clean, non-obfuscated functions | Multiple functions analyzed in a single LLM call for cost efficiency |
| **Sequential Processing** | Obfuscated functions | Individual function analysis with deobfuscation tool use via `Deobfuscator` |

The phase emits granular events (`FUNCTION_START`, `FUNCTION_COMPLETE`, `FUNCTION_ERROR`, `DEOBFUSCATION_DETECTED`) that drive both headless and TUI observability.

**Sources:** [kong/agent/analyzer.py:179-188](), [kong/agent/deobfuscator.py:149-158]()

## Analysis Phase Flow

```mermaid
flowchart TD
    Start["Supervisor._run_analysis()"] --> Classify["Classify All Functions"]
    
    Classify --> Trivial["Skip Trivial Functions"]
    Classify --> Obfuscated["Detect Obfuscation<br/>classify_obfuscation()"]
    
    Obfuscated --> ChunkList["Build chunk_items list<br/>(clean functions)"]
    Obfuscated --> SeqList["Build sequential_items list<br/>(obfuscated functions)"]
    
    ChunkList --> BatchProcess["_analyze_chunks()<br/>Batch LLM Analysis"]
    
    BatchProcess --> ChunkLoop["For each chunk:"]
    ChunkLoop --> EmitStart["Emit FUNCTION_START"]
    EmitStart --> BuildPrompt["_build_chunk_prompt()"]
    BuildPrompt --> LLMBatch["llm_client.analyze_function_batch()"]
    LLMBatch --> ParseBatch["Analyzer.parse_llm_json_batch()"]
    ParseBatch --> MatchAddr["Match responses to functions<br/>by address"]
    MatchAddr --> Writeback1["Analyzer._write_back()"]
    Writeback1 --> Record1["_record_analysis_result()"]
    Record1 --> NextChunk{More chunks?}
    NextChunk -->|Yes| ChunkLoop
    NextChunk -->|No| SeqProcess
    
    SeqList --> SeqProcess["Process Sequential Items"]
    SeqProcess --> SeqLoop["For each obfuscated function:"]
    SeqLoop --> EmitSeqStart["Emit FUNCTION_START"]
    EmitSeqStart --> SeqAnalyze["Analyzer.analyze()<br/>with Deobfuscator"]
    SeqAnalyze --> Writeback2["Analyzer._write_back()"]
    Writeback2 --> Record2["_record_analysis_result()"]
    Record2 --> NextSeq{More sequential?}
    NextSeq -->|Yes| SeqLoop
    NextSeq -->|No| PhaseComplete["Emit PHASE_COMPLETE"]
```

**Sources:** [kong/agent/analyzer.py:165-206](), [kong/agent/deobfuscator.py:74-93](), [kong/agent/analyzer.py:489-520]()

## Bottom-Up Processing Strategy

Functions are processed in a specific order determined during the Triage phase. The work queue ensures that:

1. **Callees are analyzed before callers** - When analyzing a function, all functions it calls have already been named.
2. **Context accumulates** - Each analysis can reference previously identified functions by name.
3. **Type information propagates** - Struct proposals from callees inform caller analysis.

This ordering is critical because the LLM prompt includes snippets of already-analyzed callees, providing rich context about what functions do based on their callees' names and signatures.

**Sources:** [kong/agent/analyzer.py:177-177](), [kong/agent/analyzer.py:221-222]()

## Context Building

The `Analyzer._build_context()` method [kong/agent/analyzer.py:208-234]() assembles comprehensive context for analyzing a single function. The `AnalysisContext` dataclass [kong/agent/analyzer.py:134-144]() contains:

| Field | Purpose | Source |
|-------|---------|--------|
| `function` | Target function metadata | `WorkItem.function` |
| `decompilation` | Normalized decompiled code | `GhidraClient.get_decompilation()` + `normalize()` |
| `binary_info` | Architecture, format, compiler | `BinaryInfo` metadata |
| `caller_snippets` | Context from calling functions | `_get_snippets(item.callers)` |
| `callee_snippets` | Context from called functions | `_get_snippets(item.callees)` |
| `referenced_strings` | String literals referenced | `_get_referenced_strings()` |
| `known_functions` | Already-analyzed function names | Filtered from `known_results` |
| `known_types` | Previously recovered struct definitions | `list[StructDefinition]` |

```mermaid
flowchart TD
    Start["Analyzer._build_context()"] --> GetDecomp["GhidraClient.get_decompilation()"]
    GetDecomp --> Normalize["Syntactic Normalization<br/>normalize()"]
    
    Normalize --> GetCallers["_get_snippets(callers, limit=3)"]
    GetCallers --> GetCallees["_get_snippets(callees, limit=5)"]
    
    GetCallees --> GetStrings["_get_referenced_strings(addr, strings)"]
    GetStrings --> FilterKnown["Map known_results to<br/>address-name dictionary"]
    
    FilterKnown --> BuildContext["Create AnalysisContext"]
    
    subgraph "Snippet Extraction"
        SnipStart["For each addr:"] --> ResolveName["Resolve name from results<br/>or Ghidra"]
        ResolveName --> GetSnipDecomp["GhidraClient.get_decompilation()"]
        GetSnipDecomp --> Truncate["Take first 10 lines"]
    end
```

**Sources:** [kong/agent/analyzer.py:208-234](), [kong/agent/analyzer.py:236-253](), [kong/ghidra/client.py:187-205]()

## LLM Interaction and Deobfuscation

Kong uses a specialized logic for functions identified as obfuscated. The `Deobfuscator` class [kong/agent/deobfuscator.py:149-188]() orchestrates an LLM-driven loop that can call symbolic tools to simplify expressions or trace state machines.

### Obfuscation Detection
The `classify_obfuscation` function [kong/agent/deobfuscator.py:74-93]() uses regex patterns to identify:
- **Control Flow Flattening (CFF)**: Large switch statements inside a `while(1)` loop [kong/agent/deobfuscator.py:96-103]().
- **Bogus Control Flow**: Opaque predicates like `(x * (x + 1)) % 2 == 0` [kong/agent/deobfuscator.py:106-108]().
- **Instruction Substitution**: Complex bitwise identities [kong/agent/deobfuscator.py:111-113]().
- **String Encryption**: XOR loops or stack-string construction [kong/agent/deobfuscator.py:116-119]().

### Tool-Enabled Analysis
When deobfuscating, Kong uses `llm_client.analyze_with_tools` [kong/agent/analyzer.py:72-79](). The `ToolExecutor` [kong/llm/tools.py:13-14]() provides the LLM with capabilities such as:
- `simplify_expression`: Uses symbolic logic to resolve opaque predicates [kong/llm/tools.py:47-62]().
- `eliminate_dead_code`: Removes branches determined to be unreachable [kong/llm/tools.py:63-72]().
- `identify_crypto_constants`: Searches for S-Boxes or magic numbers [kong/llm/tools.py:81-91]().

**Sources:** [kong/agent/deobfuscator.py:1-188](), [kong/llm/tools.py:1-112]()

## Response Parsing and JSON Recovery

Kong implements robust JSON parsing with fallback mechanisms via `json_repair`.

```mermaid
flowchart TD
    Start["Analyzer.parse_llm_json()"] --> StripFences["strip_markdown_fences()<br/>Remove markdown wrappers"]
    
    StripFences --> TryParse["Try: json.loads()"]
    TryParse -->|No| TryRepair["Try: json_repair.loads()"]
    
    TryRepair --> ValidateDict["Validate fields:<br/>name, signature, confidence"]
    ValidateDict --> ParseStructs["_parse_struct_proposals()"]
    ParseStructs --> BuildResponse["Build LLMResponse"]
```

The `_parse_struct_proposals` method [kong/agent/analyzer.py:421-445]() is particularly important for recovering data structures. It extracts:
- `total_size`: The inferred size of the struct.
- `fields`: A list of `StructFieldProposal` including offset and size [kong/agent/analyzer.py:108-113]().

**Sources:** [kong/agent/analyzer.py:448-487](), [kong/agent/analyzer.py:421-445](), [kong/agent/analyzer.py:45-58]()

## Ghidra Writeback

The `Analyzer._write_back()` method [kong/agent/analyzer.py:391-418]() applies analysis results to the Ghidra database using the `GhidraClient`.

1. **Renaming**: Calls `client.rename_function(addr, response.name)` [kong/agent/analyzer.py:398]().
2. **Signatures**: Calls `client.set_function_signature(addr, response.signature)` [kong/agent/analyzer.py:403]().
3. **Comments**: Calls `client.add_comment(addr, response.comments)` [kong/agent/analyzer.py:414]().

If a signature application fails (e.g., due to a missing custom type), it returns `False`, allowing the system to track that the signature needs to be reapplied in the Cleanup phase.

**Sources:** [kong/agent/analyzer.py:391-418](), [kong/ghidra/client.py:218-243]()

## Code Entity Reference

| Symbol | Type | File | Purpose |
|--------|------|------|---------|
| `Analyzer` | Class | [kong/agent/analyzer.py:146]() | Orchestrates single function analysis pipeline |
| `AnalysisContext` | Dataclass | [kong/agent/analyzer.py:134]() | Container for LLM context (decomp, snippets, strings) |
| `LLMResponse` | Dataclass | [kong/agent/analyzer.py:85]() | Container for structured LLM output |
| `Deobfuscator` | Class | [kong/agent/deobfuscator.py:149]() | Manages tool-use loop for obfuscated code |
| `ToolExecutor` | Class | [kong/llm/tools.py:13]() | Executes symbolic tools called by the LLM |
| `VariableRename` | Dataclass | [kong/agent/analyzer.py:102]() | Mapping for local variable deobfuscation |
| `StructProposal` | Dataclass | [kong/agent/analyzer.py:116]() | Inferred memory layout for structures |

**Sources:** [kong/agent/analyzer.py:1-521](), [kong/agent/deobfuscator.py:1-188](), [kong/llm/tools.py:1-112]()

---

# Page: Phase 3: Cleanup

# Phase 3: Cleanup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/events.py](kong/agent/events.py)
- [kong/agent/models.py](kong/agent/models.py)
- [kong/agent/prompts.py](kong/agent/prompts.py)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/agent/type_recovery.py](kong/agent/type_recovery.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)
- [tests/test_type_recovery.py](tests/test_type_recovery.py)

</details>



## Purpose and Scope

Phase 3: Cleanup is the third stage in Kong's five-phase analysis pipeline, executing after Phase 2: Analysis and before Phase 4: Synthesis. This phase performs two critical post-analysis tasks:

1.  **Struct Type Unification**: Consolidates struct type proposals collected during function analysis into unified type definitions and applies them to the Ghidra project database.
2.  **Signature Retry**: Retries applying function signatures that failed during the analysis phase, now that dependent struct types have been created.

This phase ensures that type information is consistently applied across the codebase and resolves previously failed operations that depended on type definitions that didn't exist at the time.

Sources: [kong/agent/supervisor.py:127](), [kong/agent/supervisor.py:550-627](), [kong/agent/type_recovery.py:1-7]()

---

## Phase Entry Point and Orchestration

The cleanup phase is orchestrated by the `Supervisor._run_cleanup()` method, which is invoked as the third step in the pipeline's sequential execution.

**Execution Trigger:**
The `Supervisor.run()` method drives the pipeline through the following sequence:
`_run_triage()` → `_run_analysis()` → `_run_cleanup()` → `_run_synthesis()` → `_run_export()`.

The phase begins by emitting a `PHASE_START` event with `Phase.CLEANUP` and concludes with a `PHASE_COMPLETE` event containing statistics about created structs.

Sources: [kong/agent/supervisor.py:116-129](), [kong/agent/supervisor.py:550-556]()

---

## Struct Type Unification

### Why Unification is Required

During Phase 2: Analysis, the LLM analyzes functions independently and may propose struct definitions for complex data types. However, multiple functions may reference the same underlying struct type using different names or slightly different field definitions. For example, a `cJSON` struct might be seen partially by different functions; one might see only the `type` and `valueint` fields, while another sees the `next` and `prev` pointers.

The unification process consolidates these proposals into canonical struct definitions that can be registered in Ghidra's type system.

Sources: [kong/agent/type_recovery.py:103-111](), [kong/agent/supervisor.py:560-576]()

### The StructAccumulator

The `StructAccumulator` is instantiated during `Supervisor` initialization and collects struct proposals throughout the analysis phase.

```python
# Supervisor.__init__
self.struct_accumulator = StructAccumulator()
```

Each time a function analysis completes with struct proposals, they are added to the accumulator via `add_proposals(func_addr, proposals)`. This method tags each proposal with its `source_function` to track which functions suggested which types.

Sources: [kong/agent/supervisor.py:74](), [kong/agent/type_recovery.py:57-66]()

### Unification Process

The cleanup phase checks if any struct proposals were collected. If `proposal_count > 0`, it triggers the unification algorithm:

1.  **Grouping**: `_group_proposals()` clusters proposals by name.
2.  **Merging**: `_merge_group()` identifies the "winning" name (most frequent) and merges fields by offset.
3.  **Field Selection**: `_pick_best_field()` chooses the most descriptive name (e.g., preferring `socket_fd` over `field_0x0`) and the most specific type (preferring `int` over `undefined4`).
4.  **Sizing**: The final struct size is the maximum of all proposed sizes or the end of the last merged field.

Sources: [kong/agent/type_recovery.py:68-138](), [kong/agent/type_recovery.py:141-155]()

### Applying Unified Structs to Ghidra

The `apply_unified_structs` function takes the `UnifiedStruct` objects and performs the following:
1.  Calls `client.create_struct(us.definition)` to register the type in Ghidra.
2.  Iterates through `applications` to find which function parameters should use this type.
3.  Calls `client.apply_type_to_param()` to update the function signatures in Ghidra.

Sources: [kong/agent/type_recovery.py:158-197]()

---

## Signature Retry Logic

### Why Signatures Fail Initially

During Phase 2: Analysis, the LLM proposes function signatures that may reference custom struct types. When the analyzer attempts to apply these signatures via `GhidraClient.set_function_signature()`, the operation can fail if the signature references a struct type that hasn't been created in Ghidra yet. In such cases, `FunctionResult.signature_applied` is set to `False`.

Sources: [kong/agent/models.py:82](), [kong/agent/supervisor.py:593-596]()

### Retry Process

The cleanup phase identifies functions eligible for signature retry:
```python
pending_signatures = [
    r for r in self.results.values()
    if r.signature and not r.signature_applied and not r.skipped and not r.error
]
```

For each pending signature, the cleanup phase attempts to reapply it. Now that struct types have been unified and created in the previous step of the cleanup phase, signatures that previously failed due to missing types should succeed.

Sources: [kong/agent/supervisor.py:593-610]()

---

## Cleanup Phase Control Flow

```mermaid
stateDiagram-v2
    [*] --> EmitPhaseStart
    
    EmitPhaseStart --> CheckStructProposals: "Initialize structs_created = 0"
    
    state CheckStructProposals <<choice>>
    CheckStructProposals --> UnifyStructs: "proposal_count > 0"
    CheckStructProposals --> CheckPendingSignatures: "proposal_count = 0"
    
    state UnifyStructs {
        [*] --> CallUnify: "struct_accumulator.unify()"
        CallUnify --> EmitTypesUnified: "Returns list[UnifiedStruct]"
        EmitTypesUnified --> ApplyToGhidra: "apply_unified_structs()"
        ApplyToGhidra --> EmitTypeCreated: "For each struct"
        EmitTypeCreated --> UpdateCount
        UpdateCount --> [*]
    }
    
    UnifyStructs --> CheckPendingSignatures
    
    state CheckPendingSignatures <<choice>>
    CheckPendingSignatures --> RetrySignatures: "pending_signatures list populated"
    CheckPendingSignatures --> EmitPhaseComplete: "No pending signatures"
    
    state RetrySignatures {
        [*] --> IterateResults
        IterateResults --> TrySetSignature: "For each pending result"
        TrySetSignature --> MarkApplied: "Success"
        TrySetSignature --> LogFailure: "Exception"
        MarkApplied --> CountSuccess
        LogFailure --> NextResult
        CountSuccess --> NextResult
        NextResult --> IterateResults: "More results"
        NextResult --> EmitRetryEvent: "Done"
        EmitRetryEvent --> [*]
    }
    
    RetrySignatures --> EmitPhaseComplete
    EmitPhaseComplete --> [*]
```
**Diagram: Cleanup Phase State Machine**
Sources: [kong/agent/supervisor.py:550-627]()

---

## Data Flow Through Cleanup

```mermaid
flowchart TB
    subgraph "Supervisor Instance"
        AnalysisResults["self.results<br/>dict[int, FunctionResult]"]
        StructAccum["self.struct_accumulator<br/>StructAccumulator"]
    end
    
    subgraph "Type Recovery Module"
        UnifyCall["StructAccumulator.unify()"]
        ApplyStructs["apply_unified_structs()"]
    end
    
    subgraph "Ghidra Client"
        GhidraTypeDB["Ghidra Type Manager"]
        GhidraFuncDB["Ghidra Function Database"]
    end
    
    AnalysisResults -->|"Read struct_proposals"| UnifyCall
    StructAccum -->|"Read proposals"| UnifyCall
    UnifyCall -->|"UnifiedStruct list"| ApplyStructs
    ApplyStructs -->|"create_struct()"| GhidraTypeDB
    
    AnalysisResults -->|"Filter pending"| SetSig["client.set_function_signature()"]
    SetSig -->|"Update signature"| GhidraFuncDB
    SetSig -->|"Update signature_applied flag"| AnalysisResults
```
**Diagram: Data Flow and Entity Mapping**
Sources: [kong/agent/supervisor.py:550-627](), [kong/agent/type_recovery.py:158-197]()

---

## Event Emission During Cleanup

The cleanup phase emits structured events to provide observability:

| Event Type | When Emitted | Data Payload |
|------------|--------------|--------------|
| `PHASE_START` | Beginning of cleanup | `phase=Phase.CLEANUP` |
| `CLEANUP_TYPES_UNIFIED` | After struct unification completes | `proposals`, `unified` counts |
| `CLEANUP_TYPE_CREATED` | For each unified struct created | `name`, `size`, `fields` |
| `CLEANUP_SIGNATURES_RETRIED` | After signature retry completes | `pending`, `succeeded` counts |
| `PHASE_COMPLETE` | End of cleanup | `structs_created` count |

Sources: [kong/agent/supervisor.py:552-627](), [kong/agent/events.py:35-37]()

---

## Error Handling

### Graceful Degradation

The cleanup phase implements defensive error handling:

1.  **Struct Creation Failures**: If `client.create_struct()` fails for a specific struct, it is logged, and the loop continues to the next struct.
2.  **Signature Retry Failures**: Individual signature retry failures are caught and logged at debug level but do not halt execution. This allows the phase to continue even if some signatures still cannot be applied (e.g., due to LLM-generated syntax errors).

Sources: [kong/agent/supervisor.py:604-608](), [kong/agent/type_recovery.py:172-177]()

---

# Page: Phase 4: Synthesis

# Phase 4: Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/synthesis/__init__.py](kong/synthesis/__init__.py)
- [kong/synthesis/semantic.py](kong/synthesis/semantic.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)
- [tests/test_synthesis.py](tests/test_synthesis.py)

</details>



Phase 4: Synthesis is the fourth stage in Kong's five-phase analysis pipeline, performing cross-function semantic analysis after individual function analysis is complete. Unlike Phase 2 (see [5.2]()), which analyzes functions in isolation, Synthesis examines the entire analyzed binary holistically to unify global variables, synthesize struct definitions, and refine function names based on cross-function patterns.

For information about Phase 3 (type unification and signature retries), see [5.3](). For information about Phase 5 (output generation), see [5.5]().

---

## Purpose and Scope

The Synthesis phase addresses limitations of per-function analysis by leveraging global context. During Phase 2, the Analyzer processes functions independently and lacks visibility into how variables and data structures are used across the entire binary. Synthesis performs three core tasks:

1. **Global Variable Unification**: Rename Ghidra's auto-generated global variable names (e.g., `DAT_100008000`) to meaningful identifiers based on cross-function usage patterns.
2. **Struct Synthesis**: Identify data structures by detecting consistent field access patterns across multiple functions.
3. **Name Refinement**: Improve function names when the holistic view reveals better naming choices than the isolated per-function analysis.

Sources: [kong/synthesis/semantic.py:1-2](), [kong/agent/supervisor.py:3-3](), [kong/synthesis/semantic.py:57-72]()

---

## Architecture Overview

### Component Relationships

```mermaid
graph TB
    Supervisor["Supervisor<br/>kong/agent/supervisor.py"]
    SemanticSynthesizer["SemanticSynthesizer<br/>kong/synthesis/semantic.py"]
    LLMClient["LLMClient<br/>kong/agent/analyzer.py"]
    
    Results["dict[int, FunctionResult]<br/>All phase 2 results"]
    DecompCache["Decompilation Cache<br/>dict[int, str]"]
    SynthesisResult["SynthesisResult<br/>globals, structs, name_refinements"]
    
    UpdatedDecomp["Updated Decompilations<br/>Globals replaced"]
    UpdatedResults["Updated FunctionResults<br/>Names refined"]
    GhidraClient["GhidraClient<br/>kong/ghidra/client.py"]
    
    Supervisor -->|"_run_synthesis()"| SemanticSynthesizer
    Results -->|"list[FunctionResult]"| SemanticSynthesizer
    DecompCache -->|"dict[int, str]"| SemanticSynthesizer
    
    SemanticSynthesizer -->|"synthesize()"| LLMClient
    LLMClient -->|"LLMResponse"| SemanticSynthesizer
    SemanticSynthesizer -->|returns| SynthesisResult
    
    SynthesisResult -->|"apply_to_decompilations()"| UpdatedDecomp
    SynthesisResult -->|"name_refinements"| UpdatedResults
    SynthesisResult -->|"name_refinements"| GhidraClient
    
    UpdatedDecomp -->|"used in Phase 5"| ExportPhase["Export Phase"]
    UpdatedResults -->|"used in Phase 5"| ExportPhase
```

**Diagram: Synthesis Phase Data Flow**

The `Supervisor._run_synthesis()` method orchestrates the synthesis operation by collecting all analysis results and decompilations, invoking `SemanticSynthesizer.synthesize()`, and applying the results to both the in-memory data structures and the Ghidra database.

Sources: [kong/agent/supervisor.py:128-128](), [kong/synthesis/semantic.py:32-47](), [kong/agent/supervisor.py:69-82]()

---

## Synthesis Pipeline

### Phase Execution Flow

```mermaid
stateDiagram-v2
    [*] --> CheckLLMClient
    
    CheckLLMClient --> EmitPhaseStart: LLM client exists
    CheckLLMClient --> SkipSynthesis: No LLM client
    
    EmitPhaseStart --> CollectDecompilations
    CollectDecompilations --> NormalizeCode
    NormalizeCode --> CheckEmpty
    
    CheckEmpty --> BuildPrompt: Decompilations available
    CheckEmpty --> SkipSynthesis: No decompilations
    
    BuildPrompt --> ExtractGlobals
    ExtractGlobals --> FilterMultiUse
    FilterMultiUse --> CapFunctions
    CapFunctions --> PrioritizeByXrefs
    PrioritizeByXrefs --> FormatPrompt
    
    FormatPrompt --> CallLLM
    CallLLM --> ParseResponse: Success
    CallLLM --> HandleError: Exception
    
    ParseResponse --> EmitGlobalsEvent
    EmitGlobalsEvent --> EmitStructsEvent
    EmitStructsEvent --> ApplyNameRefinements
    
    ApplyNameRefinements --> UpdateResults
    UpdateResults --> UpdateGhidra
    UpdateGhidra --> EmitNamesEvent
    EmitNamesEvent --> StoreResult
    StoreResult --> EmitComplete
    
    HandleError --> EmitComplete
    SkipSynthesis --> EmitComplete
    EmitComplete --> [*]
```

**Diagram: Synthesis Phase State Machine**

The synthesis phase is skipped if no LLM client is available or if no decompilations were collected during Phase 2. Otherwise, it proceeds through prompt building, LLM invocation, response parsing, and result application.

Sources: [kong/agent/supervisor.py:128-128](), [kong/synthesis/semantic.py:45-47]()

---

## Core Components

### SemanticSynthesizer Class

The `SemanticSynthesizer` class ([kong/synthesis/semantic.py:32-37]()) is the primary implementation of the synthesis logic. It is initialized with an `LLMClient` and provides methods for building synthesis prompts, parsing responses, and applying results.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `synthesize()` | Perform complete synthesis operation | `list[FunctionResult]`, `dict[int, str]` | `SynthesisResult` |
| `_build_synthesis_prompt()` | Construct LLM prompt | `list[FunctionResult]`, `dict[int, str]` | `str` |
| `_extract_globals()` | Find global variable references | `dict[int, str]` | `tuple[dict, dict]` |
| `_parse_response()` | Parse LLM JSON response | `str` | `SynthesisResult` |
| `apply_to_decompilations()` | Apply global renamings | `SynthesisResult`, `dict[int, str]` | `dict[int, str]` |

Sources: [kong/synthesis/semantic.py:32-163]()

### SynthesisResult Data Structure

The `SynthesisResult` dataclass ([kong/synthesis/semantic.py:25-29]()) encapsulates the three outputs of synthesis:

```python
@dataclass
class SynthesisResult:
    globals: dict[str, str]              # DAT_XXXXXXXX -> meaningful_name
    structs: list[dict[str, object]]     # Struct definitions
    name_refinements: dict[str, str]     # 0xADDRESS -> better_name
```

- **globals**: Maps Ghidra's auto-generated global variable names (e.g., `DAT_100008000`) to meaningful identifiers.
- **structs**: List of struct definitions with name, fields, types, and offsets.
- **name_refinements**: Maps function addresses (as hex strings) to improved function names.

Sources: [kong/synthesis/semantic.py:25-29]()

---

## Global Variable Analysis

### Global Extraction Process

```mermaid
graph TB
    Decompilations["Decompilations<br/>dict[int, str]"]
    Pattern["_DAT_PATTERN<br/>Regex: DAT_[0-9a-fA-F]+"]
    
    Decompilations -->|"for each function"| Scan
    Pattern -->|"re.finditer()"| Scan["Scan Code"]
    
    Scan -->|"match.group(0)"| GlobalsMap["globals_map<br/>dict[str, set[int]]"]
    Scan -->|"count per function"| XrefCounts["xref_counts<br/>dict[int, int]"]
    
    GlobalsMap -->|"len(addrs) >= 2"| MultiUse["Multi-use Globals<br/>Used in 2+ functions"]
    MultiUse -->|"included in prompt"| Prompt["Synthesis Prompt"]
    
    XrefCounts -->|"sort by count"| Priority["Function Priority"]
    Priority -->|"cap at 50"| Prompt
```

**Diagram: Global Variable Extraction and Filtering**

The `_extract_globals()` method ([kong/synthesis/semantic.py:122-130]()) scans all decompilations for Ghidra's auto-generated global variable names using the pattern `DAT_[0-9a-fA-F]+`. It builds two data structures:

1. **globals_map**: Maps each global name to the set of function addresses that reference it.
2. **xref_counts**: Tracks the total number of global references per function (used for prioritization).

Only globals referenced in **2 or more functions** are included in the synthesis prompt, as single-use globals lack cross-function context for meaningful naming.

Sources: [kong/synthesis/semantic.py:22-23](), [kong/synthesis/semantic.py:122-130](), [kong/synthesis/semantic.py:86-88]()

### Example Global Unification

Consider the following scenario:

**Input Decompilations:**
```c
// Function at 0x401000
void FUN_00401000(void) {
    int local_8 = DAT_100008000;
    int local_c = DAT_100004000;
    printf("%d", local_8 + local_c);
}

// Function at 0x402000
void FUN_00402000(void) {
    int val = DAT_100008000;
    return val * 2;
}
```

**Synthesis Analysis:**
- `DAT_100008000`: Referenced in both functions → included in prompt.
- `DAT_100004000`: Referenced in one function → excluded from global variables section.

**Synthesis Result:**
```json
{
    "globals": {
        "DAT_100008000": "g_counter"
    }
}
```

**Applied Output:**
```c
// Function at 0x401000 (after synthesis)
void FUN_00401000(void) {
    int local_8 = g_counter;
    int local_c = DAT_100004000;
    printf("%d", local_8 + local_c);
}
```

Sources: [tests/test_synthesis.py:46-59](), [kong/synthesis/semantic.py:149-152](), [tests/test_synthesis.py:117-128]()

---

## Prompt Construction

### Prompt Structure

The synthesis prompt ([kong/synthesis/semantic.py:49-119]()) is structured to provide the LLM with complete context for cross-function analysis:

```mermaid
graph TB
    PromptStart["Prompt Header:<br/>Task Description"]
    
    PromptStart --> Instructions["Instructions:<br/>1. Rename globals<br/>2. Synthesize structs<br/>3. Refine names"]
    Instructions --> JSONTemplate["JSON Template:<br/>Expected output format"]
    
    JSONTemplate --> CheckGlobals{Multi-use<br/>globals exist?}
    CheckGlobals -->|Yes| GlobalsSection["## Global Variables<br/>DAT_X referenced by: func_a, func_b"]
    CheckGlobals -->|No| FunctionsSection
    
    GlobalsSection --> FunctionsSection["## Functions and Decompilations"]
    FunctionsSection --> CheckCount{Function<br/>count > 50?}
    
    CheckCount -->|Yes| SortByXrefs["Sort by xref_counts"]
    CheckCount -->|No| AllFunctions["Include all functions"]
    
    SortByXrefs --> CapAt50["Take top 50"]
    CapAt50 --> FormatFunctions["Format each function:<br/>### name (0xADDR)<br/>Classification, Confidence<br/>```c code ```"]
    AllFunctions --> FormatFunctions
    
    FormatFunctions --> FinalPrompt["Complete Prompt"]
```

**Diagram: Synthesis Prompt Construction Logic**

Sources: [kong/synthesis/semantic.py:49-119]()

### Function Prioritization

When the number of analyzed functions exceeds `SYNTHESIS_FUNCTION_CAP` (50), the synthesizer prioritizes functions with the most global variable references ([kong/synthesis/semantic.py:106-109]()):

```python
eligible = [r for r in results if r.address in decompilations]
if len(eligible) > SYNTHESIS_FUNCTION_CAP:
    eligible.sort(key=lambda r: xref_counts.get(r.address, 0), reverse=True)
    eligible = eligible[:SYNTHESIS_FUNCTION_CAP]
```

This ensures that the LLM receives the functions most relevant to global variable analysis, even when the binary contains hundreds of functions.

Sources: [kong/synthesis/semantic.py:20-20](), [kong/synthesis/semantic.py:106-109](), [tests/test_synthesis.py:185-211]()

---

## LLM Interaction

### Synthesis Request

The synthesizer makes a single LLM call per binary using the `analyze_function()` method of the `LLMClient` ([kong/synthesis/semantic.py:45-47]()):

```python
def synthesize(
    self,
    results: list[FunctionResult],
    decompilations: dict[int, str],
    model: str | None = None,
) -> SynthesisResult:
    prompt = self._build_synthesis_prompt(results, decompilations)
    response = self.llm.analyze_function(prompt, model=model)
    return self._parse_response(response.raw)
```

Sources: [kong/synthesis/semantic.py:45-47]()

### Response Parsing

The `_parse_response()` method ([kong/synthesis/semantic.py:133-146]()) handles LLM responses robustly:

```mermaid
graph TB
    RawResponse["LLM Response<br/>response.raw"]
    
    RawResponse --> StripFences["strip_markdown_fences()<br/>Remove ```json and ```"]
    StripFences --> ParseJSON["json.loads()"]
    
    ParseJSON -->|Success| ExtractFields["Extract fields:<br/>globals, structs, name_refinements"]
    ParseJSON -->|JSONDecodeError| EmptyResult["Return SynthesisResult()<br/>Empty dicts/lists"]
    
    ExtractFields --> ValidateTypes["dict.get() with defaults"]
    ValidateTypes --> ConstructResult["SynthesisResult(<br/>globals=...,<br/>structs=...,<br/>name_refinements=...)"]
    
    ConstructResult --> ReturnResult["Return SynthesisResult"]
    EmptyResult --> ReturnResult
```

**Diagram: Synthesis Response Parsing Flow**

The parser handles Markdown code fences and malformed JSON gracefully by returning an empty `SynthesisResult` if parsing fails.

Sources: [kong/synthesis/semantic.py:133-146](), [tests/test_synthesis.py:145-183]()

---

## Result Application

### Global Variable Replacement

The `apply_to_decompilations()` method ([kong/synthesis/semantic.py:154-162]()) replaces global variable names in decompilation strings:

```python
def apply_to_decompilations(
    self,
    result: SynthesisResult,
    decompilations: dict[int, str],
) -> dict[int, str]:
    return {
        addr: self._apply_globals(code, result.globals)
        for addr, code in decompilations.items()
    }
```

The `_apply_globals()` helper ([kong/synthesis/semantic.py:149-152]()) performs simple string replacement:

```python
@staticmethod
def _apply_globals(code: str, globals_map: dict[str, str]) -> str:
    for dat_name, meaningful_name in globals_map.items():
        code = code.replace(dat_name, meaningful_name)
    return code
```

Sources: [kong/synthesis/semantic.py:149-162]()

---

## Testing

### Test Coverage

The synthesis module has comprehensive test coverage ([tests/test_synthesis.py:1-272]()):

| Test Class | Focus Area | Key Tests |
|------------|-----------|-----------|
| `TestGlobalExtraction` | Global variable detection | Multi-function extraction, empty cases |
| `TestPromptBuilding` | Prompt construction | Multi-use globals, single-use exclusion, function inclusion |
| `TestResponseParsing` | LLM response handling | Valid JSON, markdown fences, empty responses, partial responses |
| `TestSynthesisCap` | Function prioritization | 50-function cap, xref prioritization |

Sources: [tests/test_synthesis.py:1-272]()

### Mock LLM Client

Tests use a `FakeLLMClient` ([tests/test_synthesis.py:20-44]()) that satisfies the `LLMClient` protocol without making real API calls.

Sources: [tests/test_synthesis.py:20-44]()

---

## Summary

Phase 4: Synthesis is a lightweight but powerful phase that leverages the complete analysis results to perform cross-function semantic improvements. By making a single LLM call with holistic context, it unifies global variables, synthesizes data structures, and refines function names that were suboptimal in isolated analysis.

**Key Characteristics**:
- **Input**: All `FunctionResult` objects and decompilations from Phase 2.
- **Process**: Single LLM call with complete binary context.
- **Output**: `SynthesisResult` with globals, structs, and name refinements.
- **Cost**: One LLM call per binary.

Sources: [kong/synthesis/semantic.py:32-47](), [kong/agent/supervisor.py:128-128]()

---

# Page: Phase 5: Export

# Phase 5: Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/export/__init__.py](kong/export/__init__.py)
- [kong/export/source.py](kong/export/source.py)
- [kong/export/structured.py](kong/export/structured.py)
- [kong/llm/tools.py](kong/llm/tools.py)
- [kong/state/__init__.py](kong/state/__init__.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)
- [tests/test_export_source.py](tests/test_export_source.py)
- [tests/test_export_structured.py](tests/test_export_structured.py)

</details>



## Purpose and Scope

Phase 5: Export is the final phase in Kong's five-phase analysis pipeline. Its purpose is to transform accumulated analysis results into human-readable and machine-processable output formats. This phase collects all function results, decompilations, statistics, and token usage data, then generates output files according to the configured formats.

This page covers the export phase implementation, output format specifications, and file generation logic. For the overall pipeline orchestration, see [System Architecture](). For details on the preceding phase, see [Phase 4: Synthesis](). For configuration of output formats and directories, see [Configuration Management]().

---

## Overview

The export phase aggregates all analysis artifacts and writes them to disk in structured formats. It runs after all other phases have completed, ensuring that synthesis refinements and type unifications are reflected in the final output.

**Sources:** [kong/agent/supervisor.py:112-147](), [kong/agent/supervisor.py:719-786]()

```mermaid
graph TB
    subgraph "Export Phase Inputs"
        Results["results<br/>dict[int, FunctionResult]"]
        DecompCache["_decompilation_cache<br/>dict[int, str]"]
        Stats["stats<br/>AnalysisStats"]
        BinInfo["binary_info<br/>BinaryInfo"]
        SynthResult["_synthesis_result<br/>SynthesisResult | None"]
        TokenUsage["llm_client.usage<br/>TokenUsage"]
    end
    
    subgraph "Export Preparation"
        FilterResults["Filter exportable results<br/>(non-skipped, non-error)"]
        GatherDecomp["Gather decompilations<br/>for exportable functions"]
        Normalize["normalize()<br/>Clean Ghidra artifacts"]
        ApplySynth["synthesizer.apply_to_decompilations()<br/>Apply name refinements"]
    end
    
    subgraph "Export Data Assembly"
        ED_Class["ExportData<br/>- binary_info<br/>- stats<br/>- results<br/>- decompilations<br/>- token_usage<br/>- duration_seconds"]
    end
    
    subgraph "Output Generation"
        SourceExport["export_source()<br/>kong/export/source.py"]
        JSONExport["export_json()<br/>kong/export/structured.py"]
    end
    
    subgraph "Output Files"
        DecompiledC["decompiled.c<br/>Formatted C source<br/>with headers"]
        AnalysisJSON["analysis.json<br/>Machine-readable<br/>metadata"]
    end
    
    Results --> FilterResults
    DecompCache --> GatherDecomp
    FilterResults --> GatherDecomp
    GatherDecomp --> Normalize
    Normalize --> ApplySynth
    SynthResult --> ApplySynth
    
    Results --> ED_Class
    Stats --> ED_Class
    BinInfo --> ED_Class
    TokenUsage --> ED_Class
    ApplySynth --> ED_Class
    
    ED_Class --> SourceExport
    ED_Class --> JSONExport
    
    SourceExport --> DecompiledC
    JSONExport --> AnalysisJSON
```

**Sources:** [kong/agent/supervisor.py:719-786](), [kong/export/source.py:33-42]()

---

## Phase Execution Flow

The export phase is invoked by `Supervisor._run_export()` and can also be triggered manually via `Supervisor.export()` (e.g., from TUI keybindings).

```mermaid
stateDiagram-v2
    [*] --> PhaseStart: PHASE_START event
    
    PhaseStart --> CreateOutputDir: mkdir(parents=True)
    CreateOutputDir --> FilterResults: Get exportable addresses
    
    FilterResults --> GatherDecompilations: For each exportable addr
    GatherDecompilations --> NormalizeCode: normalize(decomp)
    
    NormalizeCode --> CheckSynthesis: Has _synthesis_result?
    CheckSynthesis --> ApplySynthesis: Yes
    CheckSynthesis --> CollectUsage: No
    ApplySynthesis --> CollectUsage: synthesizer.apply_to_decompilations()
    
    CollectUsage --> BuildExportData: Create ExportData instance
    
    BuildExportData --> CheckSourceFormat: "source" in formats?
    CheckSourceFormat --> ExportSource: Yes
    CheckSourceFormat --> CheckJSONFormat: No
    ExportSource --> EmitSourceEvent: EXPORT_FILE event
    
    EmitSourceEvent --> CheckJSONFormat: Continue
    CheckJSONFormat --> ExportJSON: Yes
    CheckJSONFormat --> PhaseComplete: No
    ExportJSON --> EmitJSONEvent: EXPORT_FILE event
    
    EmitJSONEvent --> PhaseComplete: Continue
    PhaseComplete --> [*]: PHASE_COMPLETE event
```

**Sources:** [kong/agent/supervisor.py:112-114](), [kong/agent/supervisor.py:719-786]()

---

## ExportData Structure

The `ExportData` dataclass encapsulates all information needed to generate outputs. It serves as the single data contract between the supervisor and export functions.

| Field | Type | Description |
|-------|------|-------------|
| `binary_info` | `BinaryInfo` | Binary metadata (arch, format, compiler, name) |
| `stats` | `AnalysisStats` | Aggregate statistics (functions analyzed, renamed, confidence breakdown, LLM calls, duration) |
| `results` | `dict[int, FunctionResult]` | Per-function analysis results indexed by address |
| `decompilations` | `dict[int, str]` | Normalized decompilations indexed by address, with synthesis applied |
| `token_usage` | `TokenUsage` | LLM token consumption and cost breakdown by model |
| `duration_seconds` | `float` | Total pipeline execution time |
| `provider` | `LLMProvider | None` | The LLM provider used for the analysis |

**Sources:** [kong/export/source.py:33-42]()

The supervisor builds this structure at lines [kong/agent/supervisor.py:749-759]():

```mermaid
graph LR
    subgraph "Data Sources"
        BinInfo["self.binary_info"]
        Stats["self.stats"]
        Results["self.results"]
        Decomps["decompilations (normalized)"]
        Usage["self.llm_client.usage"]
    end
    
    subgraph "ExportData Construction"
        ED["ExportData(...)"]
    end
    
    BinInfo --> ED
    Stats --> ED
    Results --> ED
    Decomps --> ED
    Usage --> ED
    
    ED --> Exports["export_source() / export_json()"]
```

**Sources:** [kong/agent/supervisor.py:749-759]()

---

## Source Code Export

The `export_source()` function generates a human-readable C source file with comprehensive metadata headers.

### File Structure

The output file (`decompiled.c`) follows this structure:

```mermaid
graph TB
    Start["decompiled.c"] --> Header["File Header<br/>Binary metadata<br/>Statistics<br/>LLM cost"]
    
    Header --> Sections["Function Sections<br/>Grouped by classification"]
    
    Sections --> CryptoSection["Crypto Section"]
    Sections --> NetworkSection["Networking Section"]
    Sections --> IOSection["I/O Section"]
    Sections --> MemSection["Memory Management Section"]
    Sections --> StringSection["String Operations Section"]
    Sections --> MathSection["Math Section"]
    Sections --> InitSection["Initialization Section"]
    Sections --> CleanupSection["Cleanup Section"]
    Sections --> HandlerSection["Handlers Section"]
    Sections --> ParserSection["Parsers Section"]
    Sections --> UtilSection["Utilities Section"]
    Sections --> UnknownSection["General Section"]
    
    CryptoSection --> Function1["Function with DocBlock<br/>+ Decompilation"]
    NetworkSection --> Function2["Function with DocBlock<br/>+ Decompilation"]
```

**Sources:** [kong/export/source.py:14-27](), [kong/export/source.py:94-116]()

### Section Organization

Functions are grouped by their `classification` field into predefined sections. The `SECTION_ORDER` constant defines the display order:

| Section Key | Display Label | Priority |
|-------------|---------------|----------|
| `crypto` | Crypto | 0 |
| `networking` | Networking | 1 |
| `io` | I/O | 2 |
| `memory` | Memory Management | 3 |
| `string` | String Operations | 4 |
| `math` | Math | 5 |
| `init` | Initialization | 6 |
| `cleanup` | Cleanup | 7 |
| `handler` | Handlers | 8 |
| `parser` | Parsers | 9 |
| `utility` | Utilities | 10 |
| `unknown` | General | 11 (default) |

Within each section, functions are sorted by address in ascending order.

**Sources:** [kong/export/source.py:14-27](), [kong/export/source.py:104-113]()

### Header Format

The file header is generated by `_format_header()` and includes:

```
/* ============================================================
 * Binary:   <name>
 * Arch:     <architecture>
 * Format:   <format>
 * Compiler: <compiler>
 *
 * Functions: <total> total, <analyzed> analyzed, <skipped> skipped, <errors> errors
 * Renamed:   <renamed> | Confirmed: <confirmed>
 * LLM calls: <llm_calls>
 * Duration:  <minutes>m <seconds>s
 * Cost:      $<cost_usd>
 * ============================================================ */
```

**Sources:** [kong/export/source.py:44-63]()

### Function Format

Each function is prefixed with a documentation block generated by `_format_function()`:

```
/**
 * @name  <function_name>
 * @brief <comments>
 * @confidence <confidence>%
 * @classification <classification>
 * @address 0x<address>
 */
<decompilation>
```

The decompilation is taken from `ExportData.decompilations`, which already has synthesis refinements applied (if synthesis ran).

**Sources:** [kong/export/source.py:66-80]()

### Export Logic Flow

```mermaid
graph TD
    Start["export_source(data, output_path)"] --> FormatHeader["_format_header(data)"]
    
    FormatHeader --> GetIncludable["_includable_results(data)<br/>Filter skipped/error results"]
    
    GetIncludable --> GroupSections["Group by classification<br/>sections: dict[str, list[FunctionResult]]"]
    
    GroupSections --> IterateSections["For each section in SECTION_ORDER"]
    
    IterateSections --> CheckEmpty{"Section has<br/>functions?"}
    CheckEmpty -->|No| NextSection["Continue to next section"]
    CheckEmpty -->|Yes| SortByAddr["Sort functions by address"]
    
    SortByAddr --> WriteSectionHeader["Write section header comment"]
    WriteSectionHeader --> WriteFunctions["For each function:<br/>_format_function() + decompilation"]
    
    WriteFunctions --> NextSection
    NextSection --> MoreSections{"More sections?"}
    MoreSections -->|Yes| IterateSections
    MoreSections -->|No| WriteFile["output_path.write_text()"]
    
    WriteFile --> Return["Return output_path"]
```

**Sources:** [kong/export/source.py:94-116]()

---

## JSON Export

The `export_json()` function generates structured metadata in JSON format for machine processing. It produces the `analysis.json` file.

### Structure
The JSON output is divided into three primary sections:

1.  **binary**: Metadata about the target binary, including architecture, format, and compiler.
2.  **stats**: High-level analysis metrics such as confidence breakdowns, LLM call counts, and total cost.
3.  **functions**: A list of detailed function entries for all successfully analyzed (non-skipped, non-errored) functions.

**Sources:** [kong/export/structured.py:59-73]()

### Data Mapping

| Section | Code Entity | Fields |
|---------|-------------|--------|
| `binary` | `_build_binary_section` | `name`, `path`, `arch`, `format`, `endianness`, `word_size`, `compiler` |
| `stats` | `_build_stats_section` | `total_functions`, `analyzed`, `named`, `renamed`, `confirmed`, `high_confidence`, `medium_confidence`, `low_confidence`, `skipped`, `errors`, `llm_calls`, `duration_seconds`, `cost_usd`, `cost_tracking` |
| `functions` | `_build_function_entry` | `address`, `original_name`, `name`, `signature`, `confidence`, `classification`, `comments`, `reasoning`, `obfuscation_techniques` |

**Sources:** [kong/export/structured.py:11-56]()

---

## Integration with Synthesis

If the synthesis phase produced results (`self._synthesis_result` is not None), the export phase applies those refinements to decompilations before writing output files.

```mermaid
graph TB
    subgraph "Synthesis Result Contents"
        SynthResult["_synthesis_result: SynthesisResult"]
        Globals["globals: list[GlobalVariable]<br/>Unified global names"]
        Structs["structs: list[StructDefinition]<br/>Synthesized type definitions"]
        Refinements["name_refinements: dict[str, str]<br/>addr -> new_name mappings"]
    end
    
    subgraph "Export Application"
        CheckSynth["if self._synthesis_result"]
        ApplyToDecomp["synthesizer.apply_to_decompilations()<br/>Replace function names in code"]
        UpdatedDecomp["decompilations: dict[int, str]<br/>With refined names"]
    end
    
    SynthResult --> CheckSynth
    Refinements --> ApplyToDecomp
    CheckSynth -->|Yes| ApplyToDecomp
    CheckSynth -->|No| SkipSynth["Use original decompilations"]
    ApplyToDecomp --> UpdatedDecomp
    
    UpdatedDecomp --> ExportData["ExportData.decompilations"]
```

**Sources:** [kong/agent/supervisor.py:740-744]()

The `name_refinements` from synthesis are used to update the `decompilations` dictionary. The `apply_to_decompilations()` call ensures the decompilation text also uses refined names for consistency across the entire exported source.

**Sources:** [kong/agent/supervisor.py:740-744]()

---

## Configuration and Output Control

### Output Directory

The output directory is determined by `self.config.output.directory` and is created with parents if it doesn't exist:

```python
output_dir = self.config.output.directory
output_dir.mkdir(parents=True, exist_ok=True)
```

**Sources:** [kong/agent/supervisor.py:727-728]()

### Output Formats

The `self.config.output.formats` list controls which formats are generated. Each format in the list triggers the corresponding export:

| Format String | Output File | Export Function |
|---------------|-------------|-----------------|
| `"source"` | `decompiled.c` | `export_source()` |
| `"json"` | `analysis.json` | `export_json()` |

**Sources:** [kong/agent/supervisor.py:761-779]()

### Manual Export Trigger

The TUI can trigger export before the pipeline completes using the public `export()` method:

```python
def export(self) -> None:
    """Trigger export manually (e.g. from TUI keybind)."""
    self._run_export()
```

This allows users to save partial results while analysis is still running.

**Sources:** [kong/agent/supervisor.py:112-114]()

---

## Event Emissions

The export phase emits structured events for monitoring and logging:

### Phase Lifecycle Events

```mermaid
graph LR
    Start["PHASE_START<br/>phase=EXPORT<br/>message='Starting export...'"] 
    Start --> Files["EXPORT_FILE<br/>(per output file)<br/>data: path, format"]
    Files --> Complete["PHASE_COMPLETE<br/>phase=EXPORT<br/>message='Export complete'<br/>data: output_dir"]
```

**Sources:** [kong/agent/supervisor.py:721-725](), [kong/agent/supervisor.py:765-779](), [kong/agent/supervisor.py:781-786]()

### File Export Events

For each generated file, an `EXPORT_FILE` event is emitted:

```python
self._emit(Event(
    type=EventType.EXPORT_FILE,
    phase=Phase.EXPORT,
    message=f"Exported {path}",
    data={"path": str(path), "format": "source"},
))
```

The `format` field indicates the output type (`"source"` or `"json"`).

**Sources:** [kong/agent/supervisor.py:765-770](), [kong/agent/supervisor.py:772-779]()

---

## Decompilation Cache Usage

The export phase leverages the supervisor's decompilation cache (`self._decompilation_cache`) to avoid redundant calls to Ghidra:

```mermaid
graph LR
    Export["Export Phase"] --> CheckCache{"addr in<br/>_decompilation_cache?"}
    CheckCache -->|Yes| UseCache["Return cached decompilation"]
    CheckCache -->|No| FetchGhidra["client.get_decompilation(addr)"]
    FetchGhidra --> CacheIt["Store in cache"]
    CacheIt --> Return["Return decompilation"]
    UseCache --> Normalize["normalize()"]
    Return --> Normalize
```

**Sources:** [kong/agent/supervisor.py:80-86](), [kong/agent/supervisor.py:734-738]()

The cache is populated during the analysis phase, so export simply reads from it. Each decompilation is normalized via `normalize()` to clean up Ghidra artifacts before export.

**Sources:** [kong/agent/supervisor.py:734-738](), [kong/normalizer/syntactic.py:1-1]()

---

## Performance Considerations

### Decompilation Gathering

The export phase iterates through all exportable results and fetches decompilations. With the decompilation cache, this is O(n) where n is the number of exportable functions, with each lookup being O(1).

### Synthesis Application

If synthesis ran, `apply_to_decompilations()` performs string replacements across all decompilations. This is O(n*m) where n is the number of decompilations and m is the number of name refinements.

### File Writing

Both `export_source()` and `export_json()` build the complete output in memory before writing once to disk, minimizing I/O operations.

**Sources:** [kong/agent/supervisor.py:730-744](), [kong/export/source.py:94-116](), [kong/export/structured.py:59-73]()

---

## Summary

Phase 5: Export transforms Kong's accumulated analysis artifacts into consumable output formats:

1. **Aggregates** all function results, decompilations, statistics, and token usage into an `ExportData` container.
2. **Applies** synthesis refinements to decompilations for consistency across the binary.
3. **Organizes** functions into thematic sections by classification (Crypto, Networking, etc.).
4. **Formats** output as human-readable C source with rich metadata blocks.
5. **Generates** machine-readable JSON for downstream tooling and evaluation.
6. **Emits** events for TUI/CLI feedback and logging.

**Sources:** [kong/agent/supervisor.py:719-786](), [kong/export/source.py:1-116](), [kong/export/structured.py:1-74]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__main__.py](kong/__main__.py)
- [kong/tui/__init__.py](kong/tui/__init__.py)
- [kong/tui/app.py](kong/tui/app.py)
- [kong/tui/widgets.py](kong/tui/widgets.py)
- [tests/test_tui.py](tests/test_tui.py)

</details>



Kong provides two distinct user interfaces to accommodate different workflow requirements: a command-line interface (CLI) for automated and scripted environments, and an interactive text-based user interface (TUI) for real-time monitoring. Both interfaces share a common backend pipeline orchestrated by the `Supervisor` but present analysis progress and results in different formats optimized for their respective use cases.

This page provides an architectural overview of how Kong's user interfaces operate and interact with the analysis pipeline. For detailed command-line reference including all flags and options, see [Command Line Interface](#6.1). For comprehensive TUI documentation including widgets and keybindings, see [Text User Interface (TUI)](#6.2).

## Interface Architecture

Kong's interface layer sits above the orchestration layer and consumes events emitted by the `Supervisor` during analysis. The choice between CLI and TUI modes is made at application startup via the `--headless` flag. Both modes share the same underlying event-driven communication pattern.

### Interface Selection and Data Flow
The diagram below illustrates how the entry point resolves the UI mode and bridges the "Natural Language Space" of user commands to the "Code Entity Space" of the UI implementation.

```mermaid
graph TB
    Main["kong/__main__.py<br/>CLI Entry Point"]
    
    subgraph "CLI Commands (Click)"
        AnalyzeCmd["analyze command"]
        InfoCmd["info command"]
        SetupCmd["setup command"]
        EvalCmd["eval command"]
    end
    
    subgraph "Interface Selection Logic"
        HeadlessCheck{"--headless flag?"}
        HeadlessMode["Headless Mode<br/>print_event callback"]
        TUIMode["TUI Mode<br/>KongApp instance"]
    end
    
    subgraph "Analysis Backend"
        Supervisor["Supervisor<br/>kong/agent/supervisor.py"]
        EventEmitter["Event Emission<br/>EventType enum"]
    end
    
    subgraph "TUI Entities (Textual)"
        KongApp["KongApp<br/>kong/tui/app.py"]
        BinaryHeader["BinaryHeader widget"]
        ProgressWidget["ProgressWidget"]
        AgentLog["AgentLog"]
        StatusBar["StatusBar"]
    end
    
    Main --> AnalyzeCmd
    Main --> InfoCmd
    Main --> SetupCmd
    Main --> EvalCmd
    
    AnalyzeCmd --> HeadlessCheck
    HeadlessCheck -->|"Yes"| HeadlessMode
    HeadlessCheck -->|"No"| TUIMode
    
    HeadlessMode --> Supervisor
    TUIMode --> KongApp
    KongApp --> Supervisor
    
    Supervisor --> EventEmitter
    EventEmitter -->|"Events"| HeadlessMode
    EventEmitter -->|"Events via AgentEvent"| KongApp
    
    KongApp --> BinaryHeader
    KongApp --> ProgressWidget
    KongApp --> AgentLog
    KongApp --> StatusBar
```
**Sources:** [kong/__main__.py:129-151](), [kong/__main__.py:191-223](), [kong/tui/app.py:38-67]()

## CLI Command Structure

The CLI is built with the Click framework and provides four primary commands, each serving a distinct purpose in the Kong workflow:

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `analyze` | Execute full analysis pipeline | `--headless`, `--output`, `--format`, `--provider`, `--model` |
| `info` | Display binary metadata without analysis | `--ghidra-dir` |
| `setup` | Guided configuration of providers and keys | None |
| `eval` | Score analysis against ground truth | Positional args for binary and truth |

The `analyze` command is the primary entry point. It resolves the `LLMProvider` (Anthropic, OpenAI, or Custom) based on CLI overrides, database defaults, or available environment variables [kong/__main__.py:94-126]().

**Sources:** [kong/__main__.py:191-223](), [kong/__main__.py:225-274](), [kong/__main__.py:276-305](), [kong/__main__.py:94-126]()

## Event-Driven Communication Model

Both interface modes consume events from the `Supervisor` using a callback-based architecture. The `Supervisor` maintains a list of event callbacks and invokes them whenever significant analysis milestones occur.

### Event Processing Pipeline
This diagram shows the sequence of event handling between the threaded backend and the UI frontends.

```mermaid
sequenceDiagram
    participant Supervisor
    participant EventSystem as "Event System"
    participant HeadlessCallback as "print_event<br/>(headless)"
    participant TUICallback as "_on_supervisor_event<br/>(TUI)"
    participant KongApp
    participant Widgets

    Supervisor->>EventSystem: Emit Event (e.g., FUNCTION_COMPLETE)
    
    alt Headless Mode
        EventSystem->>HeadlessCallback: invoke callback
        HeadlessCallback->>HeadlessCallback: Determine style from EVENT_STYLES
        HeadlessCallback->>Console: Print styled message
    else TUI Mode
        EventSystem->>TUICallback: invoke callback
        TUICallback->>TUICallback: call_from_thread
        TUICallback->>KongApp: post_message(AgentEvent)
        KongApp->>KongApp: on_agent_event handler
        KongApp->>Widgets: Update widget reactive state
        Widgets->>Widgets: Re-render
    end
```
**Sources:** [kong/__main__.py:145-170](), [kong/tui/app.py:75-76](), [kong/tui/app.py:81-118]()

### Headless Mode Event Handling
In headless mode, the `print_event` callback function maps `EventType` to Rich console styles and immediately prints formatted messages. This provides a real-time stream suitable for logging and CI. The style mapping is defined at [kong/__main__.py:146-154]().

### TUI Mode Event Handling
The TUI mode uses a message-passing system to bridge threads. The `Supervisor` runs in a worker thread while the Textual UI runs in the main thread. Events are bridged using the `AgentEvent` message class [kong/tui/app.py:30-36]() and Textual's `call_from_thread` mechanism.

## Interface Component Mapping

The following table shows how different aspects of the analysis pipeline are represented in each interface mode:

| Analysis Aspect | Headless Mode | TUI Mode Widget |
|-----------------|---------------|-----------------|
| Binary metadata | Printed at startup | `BinaryHeader` [kong/tui/widgets.py:13-30]() |
| Current phase | Printed on `PHASE_START` | `ProgressWidget.phase_name` [kong/tui/widgets.py:49-50]() |
| Function progress | Printed on `FUNCTION_COMPLETE` | `ProgressWidget.update_progress` [kong/tui/widgets.py:52-54]() |
| Confidence | Printed in final stats | `ProgressWidget.update_confidence` [kong/tui/widgets.py:56-60]() |
| Event stream | Styled console print | `AgentLog` [kong/tui/widgets.py:83-99]() |
| LLM usage / cost | Printed in final stats | `StatusBar` [kong/tui/widgets.py:101-155]() |

## Analysis Statistics Display

At the conclusion of an analysis run, both interfaces display a summary via `_print_final_stats` [kong/__main__.py:152-189](). This includes:
- **Function Stats**: Named, renamed, and confirmed counts [kong/__main__.py:157-159]().
- **Confidence Breakdown**: High, medium, and low confidence counts [kong/__main__.py:161-163]().
- **Token Usage**: Input, output, and total tokens, broken down by model [kong/__main__.py:166-182]().
- **Cost**: Total USD cost (disabled for custom providers) [kong/__main__.py:183-187]().

**Sources:** [kong/__main__.py:152-189](), [kong/llm/usage.py:1-50]()

## Interactive Controls (TUI)

The TUI provides interactive control over the analysis pipeline via keyboard bindings [kong/tui/app.py:48-52]():
- **`p` (Pause/Resume)**: Toggles the `Supervisor` pause state. The TUI tracks `_paused_total` to ensure the elapsed time clock remains accurate [kong/tui/app.py:137-145]().
- **`q` (Quit)**: Safely pauses the supervisor and exits the app [kong/tui/app.py:147-149]().
- **`e` (Export Now)**: Triggers an immediate `supervisor.export()` in a background worker thread [kong/tui/app.py:151-155]().

**Sources:** [kong/tui/app.py:48-52](), [kong/tui/app.py:137-155](), [tests/test_tui.py:22-37]()

## Configuration and Setup

The `setup` command [kong/__main__.py:225-274]() provides an interactive wizard for:
- **API Key Configuration**: Validating and saving keys for Anthropic or OpenAI [kong/__main__.py:22-25]().
- **Provider Resolution**: Picking the best available provider based on environment or user preference [kong/__main__.py:94-126]().
- **Ghidra Detection**: Verifying the presence of the Ghidra installation required for analysis [kong/config.py:1-50]().

**Sources:** [kong/__main__.py:225-274](), [kong/db.py:27-28]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__main__.py](kong/__main__.py)
- [kong/db.py](kong/db.py)
- [kong/llm/probe.py](kong/llm/probe.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_db.py](tests/test_db.py)
- [tests/test_probe.py](tests/test_probe.py)
- [tests/test_setup_wizard.py](tests/test_setup_wizard.py)

</details>



The Command Line Interface (CLI) is Kong's primary user-facing entry point, providing commands for binary analysis, environment setup, binary inspection, and evaluation. The CLI is built using the Click framework and implemented in [`kong/__main__.py`](). All commands interact with Kong's core analysis pipeline, Ghidra client, and LLM integration through well-defined interfaces.

For information about the interactive Text User Interface that can be launched from the CLI, see [Text User Interface (TUI)](#6.2). For details on the underlying analysis pipeline that the CLI orchestrates, see [Five-Phase Pipeline](#3.2).

---

## Command Structure

Kong provides four primary commands, each serving a distinct workflow in the reverse engineering process.

```mermaid
graph TB
    CLI["cli()<br/>kong/__main__.py:133"]
    
    AnalyzeCmd["analyze command<br/>kong/__main__.py:191"]
    InfoCmd["info command<br/>kong/__main__.py:292"]
    SetupCmd["setup command<br/>kong/__main__.py:335"]
    EvalCmd["eval command<br/>kong/__main__.py:416"]
    
    Supervisor["Supervisor<br/>kong/agent/supervisor.py"]
    GhidraClient["GhidraClient<br/>kong/ghidra/client.py"]
    EvalHarness["eval_score()<br/>kong/evals/harness.py"]
    KongConfig["KongConfig<br/>kong/config.py"]
    
    TUI["KongApp<br/>kong/tui/app.py"]
    HeadlessMode["print_event callback<br/>kong/__main__.py:249"]
    
    CLI --> AnalyzeCmd
    CLI --> InfoCmd
    CLI --> SetupCmd
    CLI --> EvalCmd
    
    AnalyzeCmd --> KongConfig
    AnalyzeCmd --> GhidraClient
    AnalyzeCmd --> Supervisor
    AnalyzeCmd --> TUI
    AnalyzeCmd --> HeadlessMode
    
    InfoCmd --> GhidraClient
    
    SetupCmd --> GhidraConfig["GhidraConfig<br/>kong/config.py"]
    
    EvalCmd --> EvalHarness
```

**Sources:** [kong/__main__.py:129-150](), [kong/__main__.py:191-289](), [kong/__main__.py:292-332](), [kong/__main__.py:335-413](), [kong/__main__.py:416-448]()

---

## Global Options

The CLI provides global options that apply to all commands:

| Option | Flag | Description | Default |
|--------|------|-------------|---------|
| `--version` | - | Display Kong version | - |
| `--verbose` | `-v` | Enable verbose output | `False` |
| `--help` | - | Show command help | - |

The verbose flag is stored in the Click context object and passed to configuration objects for use throughout the pipeline.

**Sources:** [kong/__main__.py:130-140]()

---

## Provider Resolution and LLM Clients

Kong supports multiple LLM providers: Anthropic, OpenAI, and Custom (OpenAI-compatible). The CLI resolves which provider to use based on a precedence hierarchy: CLI flag > DB default > any enabled key.

```mermaid
graph TD
    Resolve["resolve_provider()<br/>kong/__main__.py:94"]
    CLIOverride["--provider flag"]
    DBDefault["get_default_provider()<br/>kong/db.py:78"]
    DBEnabled["get_enabled_providers()<br/>kong/db.py:88"]
    
    Resolve --> CLIOverride
    CLIOverride -- "If set" --> ValidateOverride["Check API Key"]
    CLIOverride -- "If not set" --> DBDefault
    DBDefault -- "If exists" --> ValidateDefault["Check API Key"]
    DBDefault -- "If not exists" --> DBEnabled
    
    CreateClient["create_llm_client()<br/>kong/__main__.py:56"]
    CreateClient -- "Anthropic" --> AnthropicClient["AnthropicClient<br/>kong/llm/client.py"]
    CreateClient -- "OpenAI" --> OpenAIClient["OpenAIClient<br/>kong/llm/openai_client.py"]
    CreateClient -- "Custom" --> CustomClient["OpenAIClient (with base_url)<br/>kong/llm/openai_client.py"]
```

**Sources:** [kong/__main__.py:56-74](), [kong/__main__.py:94-126](), [kong/db.py:78-95]()

---

## analyze Command

The `analyze` command is Kong's primary workflow, executing the full five-phase analysis pipeline on a stripped binary.

### Syntax

```bash
kong analyze <binary> [OPTIONS]
```

### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `binary` | Path | Yes | Path to the binary file to analyze |

### Options

| Option | Flag | Type | Default | Description |
|--------|------|------|---------|-------------|
| `--headless` | - | Flag | `False` | Run without TUI (for CI/Docker environments) |
| `--output` | `-o` | Path | `./kong_output` | Output directory for results |
| `--format` | `-f` | Choice | `["source", "json"]` | Output formats: `source`, `json`, `ghidra` (can specify multiple) |
| `--provider` | `-p` | Choice | - | Override LLM provider (`anthropic`, `openai`, `custom`) |
| `--model` | `-m` | String | - | Override LLM model name |
| `--base-url` | - | URL | - | Base URL for custom providers |

**Sources:** [kong/__main__.py:191-225]()

### Execution Flow

```mermaid
stateDiagram-v2
    [*] --> ParseArgs
    
    ParseArgs --> ResolveProvider: "resolve_provider()"
    ResolveProvider --> CreateConfig: "KongConfig()"
    CreateConfig --> PrintHeader: "print_analyze_header()"
    
    PrintHeader --> ProbeEndpoint: "probe_endpoint()"
    ProbeEndpoint --> CheckGhidra: Endpoint Valid
    ProbeEndpoint --> Exit1: Auth/Connection Failure
    
    CheckGhidra --> OpenBinary: Ghidra found
    CheckGhidra --> Exit2: Ghidra not found
    
    OpenBinary --> CreateClients: "GhidraClient.open()"
    CreateClients --> PrintInfo: Display binary info
    
    PrintInfo --> ChooseMode
    
    state ChooseMode {
        [*] --> CheckHeadless
        CheckHeadless --> HeadlessMode: "--headless flag"
        CheckHeadless --> TUIMode: "default"
        
        state HeadlessMode {
            [*] --> RegisterCallback
            RegisterCallback --> RunSupervisor: "supervisor.on_event(print_event)"
            RunSupervisor --> PrintStats: "supervisor.run()"
        }
        
        state TUIMode {
            [*] --> LaunchTUI
            LaunchTUI --> RunApp: "KongApp(supervisor)"
            RunApp --> PrintStats: "app.run()"
        }
    }
    
    ChooseMode --> Cleanup
    Cleanup --> Exit: "_print_final_stats()"
```

**Sources:** [kong/__main__.py:228-289](), [kong/llm/probe.py:21-26]()

### Headless vs TUI Mode

**Headless Mode** (with `--headless` flag):
- Events are printed to console via the `print_event` callback [`kong/__main__.py:249-263`]().
- Suitable for CI/CD pipelines or scripted execution.
- Events are styled with Rich console formatting based on event type.

**TUI Mode** (default):
- Launches interactive Textual-based user interface [`kong/__main__.py:279-281`]().
- Provides real-time progress visualization with widgets.
- TUI is lazily imported to avoid loading Textual dependencies in headless mode.

### Final Statistics

At pipeline completion, both headless and TUI modes print a summary to the console using `_print_final_stats()` [`kong/__main__.py:152-189`](). This includes:
- **Results**: Functions named, renamed, and confirmed.
- **Confidence**: Breakdown of high, medium, and low confidence levels.
- **LLM usage**: Total calls and token counts (input/output/total).
- **Cost**: USD cost calculation (disabled for custom providers) [`kong/__main__.py:183-187`]().

**Sources:** [kong/__main__.py:152-189]()

---

## info Command

The `info` command provides quick binary inspection without running the full analysis pipeline. It loads the binary into Ghidra and displays metadata and function counts.

### Syntax

```bash
kong info <binary> [OPTIONS]
```

### Implementation Details

The info command:
1. Opens the binary via `GhidraClient.open()` [`kong/__main__.py:311-313`]().
2. Retrieves binary info via `client.get_binary_info()`.
3. Lists all functions via `client.list_functions()`.
4. Counts functions by classification (trivial, small, medium, large) using `Counter` [`kong/__main__.py:317-320`]().
5. Displays architecture, format, endianness, and word size [`kong/__main__.py:321-330`]().

**Sources:** [kong/__main__.py:292-332]()

---

## setup Command

The `setup` command provides an interactive wizard to configure LLM providers and verify the Ghidra environment.

### Syntax

```bash
kong setup
```

### Configuration Storage

Kong uses a SQLite database located at `~/.config/kong/config.db` to persist settings.
- `is_setup_complete()`: Checks if the wizard has been finished [`kong/db.py:74-75`]().
- `save_setup()`: Persists enabled providers, the default provider, and custom configurations [`kong/db.py:117-129`]().
- `get_custom_config()`: Retrieves local model settings like `custom_base_url` and `custom_model` [`kong/db.py:108-114`]().

**Sources:** [kong/db.py:20-34](), [kong/db.py:117-129]()

### Validation Steps

1. **Provider Selection**: Users choose between Anthropic, OpenAI, or Custom providers.
2. **API Key Verification**: Checks environment variables or prompts for input. Keys are masked for display (e.g., `sk-ant-...1234`) [`tests/test_setup_wizard.py:73-83`]().
3. **Endpoint Probing**: Uses `probe_endpoint()` to validate connectivity and auth before saving [`kong/llm/probe.py:21-26`]().
4. **Ghidra Detection**: Verifies `GHIDRA_INSTALL_DIR` or auto-detects common paths.

**Sources:** [kong/__main__.py:335-413](), [kong/llm/probe.py:21-26]()

---

## eval Command

The `eval` command scores a Kong analysis against ground truth source code, computing symbol and type accuracy metrics.

### Syntax

```bash
kong eval <analysis.json> <source.c>
```

### Implementation

The eval command:
1. Calls `eval_score()` from the evaluation harness [`kong/__main__.py:431-432`]().
2. Receives a `Scorecard` object with aggregated metrics.
3. Displays overall symbol accuracy (word-based similarity) and type accuracy [`kong/__main__.py:434-436`]().
4. Prints a per-function breakdown of scores [`kong/__main__.py:438-443`]().

**Sources:** [kong/__main__.py:416-448](), [tests/test_cli.py:62-85]()

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | For Anthropic | API key for Claude models |
| `OPENAI_API_KEY` | For OpenAI | API key for GPT models |
| `GHIDRA_INSTALL_DIR` | No | Override for Ghidra installation path |
| `KONG_CONFIG_DIR` | No | Override for SQLite DB and config storage [`kong/db.py:16-17`]() |

**Sources:** [kong/db.py:16-17](), [kong/banner.py:19-21]()

---

## Error Handling and Probing

Kong performs "pre-flight" checks to avoid expensive Ghidra startups if the LLM backend is unavailable.

### Endpoint Probing
The `probe_endpoint` function in [`kong/llm/probe.py`]() validates connectivity:
- **Custom**: Calls `models.list()` on the provided `base_url` [`kong/llm/probe.py:29-34`]().
- **OpenAI**: Validates the `api_key` against the official models endpoint [`kong/llm/probe.py:49-53`]().
- **Anthropic**: Validates the key via the Anthropic SDK [`kong/llm/probe.py:62-66`]().

### CLI Exit Codes
- `0`: Success.
- `1`: Failure (Missing Ghidra, Invalid API Key, Binary not found).

**Sources:** [kong/llm/probe.py:21-73](), [tests/test_cli.py:25-47]()

---

# Page: Text User Interface (TUI)

# Text User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/events.py](kong/agent/events.py)
- [kong/agent/models.py](kong/agent/models.py)
- [kong/agent/prompts.py](kong/agent/prompts.py)
- [kong/agent/type_recovery.py](kong/agent/type_recovery.py)
- [kong/tui/__init__.py](kong/tui/__init__.py)
- [kong/tui/app.py](kong/tui/app.py)
- [kong/tui/widgets.py](kong/tui/widgets.py)
- [tests/test_tui.py](tests/test_tui.py)

</details>



The Text User Interface (TUI) provides an interactive, terminal-based interface for monitoring Kong's analysis pipeline in real-time. It displays live progress, event logs, statistics, and allows users to pause, resume, or export analysis results during execution.

For information about the headless CLI mode, see [Command Line Interface](6.1). For details on the event system that powers the TUI, see [Event System and Observability](3.3).

## Overview

The TUI is Kong's default execution mode when analyzing binaries. It runs the Supervisor's analysis pipeline in a background thread while presenting a live-updating interface with four main areas: binary metadata header, progress tracking, scrollable event log, and status bar with keybindings.

The TUI is built on the [Textual](https://textual.textualize.io/) framework, which provides reactive widgets, layout management, and an event loop. The TUI implementation is deliberately lazy-loaded in the CLI entry point to avoid importing Textual dependencies when running in headless mode.

**Sources:** [kong/tui/app.py:1-156](), [kong/tui/widgets.py:1-155]()

## Component Architecture

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MainCLI["kong/__main__.py<br/>analyze() function"]
    end
    
    subgraph "Textual Application"
        KongApp["KongApp<br/>kong/tui/app.py:38-156<br/>Main application controller"]
    end
    
    subgraph "Custom Widgets"
        BinaryHeader["BinaryHeader<br/>kong/tui/widgets.py:13-30<br/>Binary metadata display"]
        ProgressWidget["ProgressWidget<br/>kong/tui/widgets.py:32-81<br/>Phase & progress tracking"]
        AgentLog["AgentLog<br/>kong/tui/widgets.py:83-99<br/>Event log with timestamps"]
        StatusBar["StatusBar<br/>kong/tui/widgets.py:101-155<br/>Footer with keybindings"]
    end
    
    subgraph "Analysis Pipeline"
        Supervisor["Supervisor<br/>kong/agent/supervisor.py<br/>Runs in worker thread"]
    end
    
    subgraph "Event Bridge"
        AgentEventMsg["AgentEvent<br/>kong/tui/app.py:30-36<br/>Message wrapper"]
        EventCallback["_on_supervisor_event()<br/>kong/tui/app.py:75-76<br/>Thread-safe event relay"]
    end
    
    subgraph "Textual Framework"
        App["textual.app.App"]
        Widget["textual.widget.Widget"]
        Message["textual.message.Message"]
        Static["textual.widgets.Static"]
        RichLog["textual.widgets.RichLog"]
    end
    
    MainCLI -->|"creates & runs"| KongApp
    KongApp -->|"inherits"| App
    KongApp -->|"registers callback"| Supervisor
    KongApp -->|"spawns worker thread"| Supervisor
    
    Supervisor -->|"emits Event"| EventCallback
    EventCallback -->|"posts"| AgentEventMsg
    AgentEventMsg -->|"inherits"| Message
    AgentEventMsg -->|"received by"| KongApp
    
    KongApp -->|"composes"| BinaryHeader
    KongApp -->|"composes"| ProgressWidget
    KongApp -->|"composes"| AgentLog
    KongApp -->|"composes"| StatusBar
    
    BinaryHeader -->|"inherits"| Static
    ProgressWidget -->|"inherits"| Widget
    AgentLog -->|"inherits"| RichLog
    StatusBar -->|"inherits"| Static
```

**Diagram: TUI Component Architecture and Inheritance**

The `KongApp` class orchestrates the entire TUI, composing four custom widgets and bridging supervisor events from the worker thread to the Textual message system. Each widget inherits from Textual base classes and is responsible for rendering a specific portion of the interface.

**Sources:** [kong/tui/app.py:38-68](), [kong/tui/widgets.py:13-155]()

## KongApp: Main Application Controller

The `KongApp` class [kong/tui/app.py:38-156]() is the entry point for the TUI. It manages the application lifecycle, coordinates widget updates, and handles user input.

### Initialization and State

```mermaid
graph LR
    subgraph "KongApp State"
        supervisor["supervisor: Supervisor<br/>kong/agent/supervisor.py"]
        start_time["_start_time: float<br/>Analysis start timestamp"]
        paused_total["_paused_total: float<br/>Accumulated pause duration"]
        pause_start["_pause_start: float | None<br/>Current pause start time"]
        completed["_completed: int<br/>Functions analyzed"]
        total["_total: int<br/>Total functions to analyze"]
    end
    
    subgraph "Initialization"
        init["__init__(supervisor)"]
        mount["on_mount()"]
    end
    
    init -->|"stores reference"| supervisor
    init -->|"initializes to 0.0"| start_time
    init -->|"initializes to 0.0"| paused_total
    init -->|"initializes to None"| pause_start
    init -->|"initializes to 0"| completed
    init -->|"initializes to 0"| total
    
    mount -->|"records time.time()"| start_time
    mount -->|"registers callback"| supervisor
    mount -->|"spawns thread"| supervisor
```

**Diagram: KongApp State Management**

The app maintains timing state to calculate elapsed duration (excluding paused time) and progress counters to track analysis completion. Timing calculations account for both total paused duration and any currently active pause.

**Sources:** [kong/tui/app.py:54-73]()

### Widget Composition

The `compose()` method [kong/tui/app.py:63-67]() defines the widget layout:

| Widget | Purpose | Height | Update Frequency |
|--------|---------|--------|------------------|
| `BinaryHeader` | Display binary metadata (name, arch, format, compiler) | 1 line | Once on triage complete |
| `ProgressWidget` | Show current phase, progress bar, confidence breakdown | 3 lines | Per function completion |
| `AgentLog` | Scrollable event log with timestamps | Fills remaining space | Per event |
| `StatusBar` | Keybindings, LLM calls, cost, elapsed time | 1 line | Every 1 second (ticker) |

The layout is vertical with the status bar docked to the bottom via CSS [kong/tui/app.py:43-46]().

**Sources:** [kong/tui/app.py:63-67](), [kong/tui/widgets.py:13-155]()

### Keybindings

The TUI supports three interactive commands via the `BINDINGS` list [kong/tui/app.py:48-52]():

| Key | Action | Method | Behavior |
|-----|--------|--------|----------|
| `p` | Pause/Resume | `action_toggle_pause()` | Pauses supervisor, tracks pause duration |
| `q` | Quit | `action_quit_app()` | Pauses supervisor, exits application |
| `e` | Export Now | `action_export_now()` | Runs export phase in worker thread |

The pause action [kong/tui/app.py:137-145]() manages pause timing to correctly calculate elapsed time, excluding paused periods from the duration displayed in the status bar.

**Sources:** [kong/tui/app.py:48-52](), [kong/tui/app.py:137-155]()

## Event Flow and Thread Safety

The TUI operates in a multi-threaded environment where the Supervisor runs analysis in a worker thread while the Textual event loop handles UI updates in the main thread.

```mermaid
sequenceDiagram
    participant Supervisor as "Supervisor<br/>(Worker Thread)"
    participant Callback as "_on_supervisor_event<br/>(Worker Thread)"
    participant Textual as "Textual Event Loop<br/>(Main Thread)"
    participant Handler as "on_agent_event<br/>(Main Thread)"
    participant Widgets as "Widgets<br/>(Main Thread)"
    
    Supervisor->>Callback: emit(Event)
    Note over Callback: Called in worker thread
    Callback->>Textual: call_from_thread(post_message, AgentEvent)
    Note over Textual: Thread-safe message post
    Textual->>Handler: on_agent_event(AgentEvent)
    Note over Handler: Dispatches to widgets
    Handler->>Widgets: update_progress()
    Handler->>Widgets: log_event()
    Handler->>Widgets: set_info()
    Handler->>Widgets: update_phase()
    Note over Widgets: Reactive properties trigger re-render
```

**Diagram: Event Flow Across Thread Boundary**

### Thread-Safe Event Bridging

The `_on_supervisor_event()` callback [kong/tui/app.py:75-76]() is registered with the Supervisor and invoked from the worker thread whenever an event occurs. It uses `call_from_thread()` to safely post an `AgentEvent` message to the Textual event loop, which then dispatches it to `on_agent_event()` in the main thread.

The `AgentEvent` class [kong/tui/app.py:30-36]() is a simple message wrapper that carries the supervisor's `Event` object [kong/agent/events.py:55-60]() across the thread boundary.

**Sources:** [kong/tui/app.py:30-36](), [kong/tui/app.py:69-79](), [kong/agent/events.py:55-60]()

### Event Dispatching

The `on_agent_event()` method [kong/tui/app.py:81-118]() receives `AgentEvent` messages and updates widgets based on event type:

| Event Type | Widget Updated | Action |
|------------|----------------|--------|
| `TRIAGE_FUNCTIONS_ENUMERATED` | `BinaryHeader` | Set binary metadata (arch, format, compiler) [kong/tui/app.py:89-97]() |
| `TRIAGE_QUEUE_BUILT` | `ProgressWidget` | Initialize total function count [kong/tui/app.py:99-101]() |
| `PHASE_START` | `ProgressWidget` | Update phase name [kong/tui/app.py:103-105]() |
| `FUNCTION_COMPLETE`, `FUNCTION_SKIPPED` | `ProgressWidget` | Increment completed count, update confidence [kong/tui/app.py:107-115]() |
| All events | `AgentLog` | Append formatted log entry with timestamp [kong/tui/app.py:118]() |

Event messages are styled using the `EVENT_STYLES` dictionary [kong/tui/app.py:15-27](), which maps event types to Rich style strings.

**Sources:** [kong/tui/app.py:81-118](), [kong/tui/app.py:15-27]()

## Widget Details

### BinaryHeader

The `BinaryHeader` widget [kong/tui/widgets.py:13-30]() displays a single line of binary metadata at the top of the interface.

**Display Format:**
```
Binary: <name> | <arch> <fmt> | <compiler>
```
The widget is updated via `set_info()` [kong/tui/widgets.py:27-30](), which is called when the TUI receives the `TRIAGE_FUNCTIONS_ENUMERATED` event [kong/tui/app.py:89-97]().

**Sources:** [kong/tui/widgets.py:13-30](), [kong/tui/app.py:89-97]()

### ProgressWidget

The `ProgressWidget` [kong/tui/widgets.py:32-81]() displays the current analysis phase, a progress bar, and confidence level breakdown.

**Reactive Properties:**
It uses Textual `reactive` properties [kong/tui/widgets.py:42-47]() for `phase_name`, `completed`, `total`, and confidence counts (`high`, `medium`, `low`).

**Confidence Breakdown:**
The confidence stats are retrieved from `AnalysisStats` [kong/agent/models.py:14-65]() via the Supervisor. The TUI visualizes these using colored indicators:
- High (>= 80): Green [kong/tui/widgets.py:71]()
- Medium (>= 50): Yellow [kong/tui/widgets.py:73]()
- Low (< 50): Red [kong/tui/widgets.py:75]()

**Sources:** [kong/tui/widgets.py:32-81](), [kong/agent/models.py:59-64]()

### AgentLog

The `AgentLog` widget [kong/tui/widgets.py:83-99]() extends `RichLog` to provide a scrollable, timestamped event log.

**Log Entry Format:**
```
[HH:MM:SS] <event message>
```
The `log_event()` method [kong/tui/widgets.py:93-98]() applies styles defined in `EVENT_STYLES` [kong/tui/app.py:15-27]().

**Sources:** [kong/tui/widgets.py:83-99](), [kong/tui/app.py:15-27]()

### StatusBar

The `StatusBar` widget [kong/tui/widgets.py:101-155]() displays a footer with keybindings and real-time statistics.

**Update Mechanism:**
The status bar is updated every second by the `_tick()` method [kong/tui/app.py:120-135](), which calculates elapsed time, LLM calls, and total cost. Cost is pulled directly from the `llm_client.total_cost_usd` attribute if available [kong/tui/app.py:128]().

**Sources:** [kong/tui/widgets.py:101-155](), [kong/tui/app.py:120-136]()

## Threading Model

```mermaid
graph TB
    subgraph "Main Thread"
        TextualLoop["Textual Event Loop"]
        KongAppMain["KongApp Methods<br/>on_agent_event()<br/>action_toggle_pause()<br/>action_quit_app()"]
        WidgetUpdates["Widget Updates<br/>Reactive re-rendering"]
        StatusTick["Status Ticker<br/>1s interval"]
    end
    
    subgraph "Worker Thread 1"
        SupervisorRun["supervisor.run()<br/>kong/agent/supervisor.py<br/>Five-phase pipeline"]
        EventCallback["_on_supervisor_event<br/>Thread callback"]
    end
    
    subgraph "Worker Thread 2 (on-demand)"
        ExportWorker["supervisor.export()<br/>Manual export trigger"]
    end
    
    subgraph "Thread-Safe Operations"
        CallFromThread["call_from_thread()<br/>Message posting"]
        SupervisorPause["supervisor.pause()<br/>Thread-safe control"]
        SupervisorResume["supervisor.resume()<br/>Thread-safe control"]
    end
    
    TextualLoop -->|"spawns on mount"| SupervisorRun
    TextualLoop -->|"schedules interval"| StatusTick
    
    SupervisorRun -->|"emits events"| EventCallback
    EventCallback -->|"uses"| CallFromThread
    CallFromThread -->|"posts AgentEvent"| TextualLoop
    TextualLoop -->|"dispatches"| KongAppMain
    KongAppMain -->|"updates"| WidgetUpdates
    
    KongAppMain -->|"pause action"| SupervisorPause
    KongAppMain -->|"resume action"| SupervisorResume
    KongAppMain -->|"spawns worker"| ExportWorker
    
    StatusTick -->|"queries state"| SupervisorRun
    StatusTick -->|"updates"| WidgetUpdates
```

**Diagram: TUI Threading Architecture**

The TUI uses `run_worker(..., thread=True)` [kong/tui/app.py:72]() to ensure the analysis pipeline does not block the UI. Manual exports triggered by the `e` key also run in a separate worker thread [kong/tui/app.py:152]().

**Sources:** [kong/tui/app.py:69-79](), [kong/tui/app.py:120-155]()

---

# Page: Evaluation and Metrics

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__main__.py](kong/__main__.py)
- [kong/evals/__init__.py](kong/evals/__init__.py)
- [kong/evals/harness.py](kong/evals/harness.py)
- [kong/evals/metrics.py](kong/evals/metrics.py)
- [tests/test_evals.py](tests/test_evals.py)

</details>



This document describes Kong's evaluation framework for assessing analysis quality against ground truth source code. The evaluation system compares Kong's analysis output (`analysis.json`) with original C source code to compute accuracy metrics for function names and type signatures.

For detailed information on specific metrics algorithms and matching logic, see [Evaluation Framework](#7.1). For guidance on interpreting results and confidence levels, see [Interpreting Results](#7.2).

## Purpose and Scope

Kong's evaluation system serves two primary purposes:

1. **Quality Assessment**: Quantitatively measure how accurately Kong reverse engineers stripped binaries by comparing its output against known-good source code.
2. **Regression Testing**: Track improvements or regressions in analysis quality across different versions of Kong or changes to prompts and models.

The evaluation framework consists of a CLI command (`kong eval`), ground truth extraction from C source files via `extract_ground_truth` [kong/evals/harness.py:40-52](), a greedy function matching algorithm `match_functions` [kong/evals/metrics.py:187-218](), and two core metrics: symbol accuracy and type accuracy.

**Sources**: [kong/__main__.py:276-305](), [kong/evals/harness.py:1-106]()

## Evaluation Pipeline Architecture

The evaluation pipeline processes Kong's analysis output and ground truth source code through several stages to produce a scored report.

```mermaid
flowchart TD
    Input1["analysis.json<br/>(Kong output)"]
    Input2["source.c<br/>(Ground truth)"]
    
    LoadAnalysis["load_analysis()<br/>kong/evals/harness.py:55"]
    ExtractTruth["extract_ground_truth()<br/>kong/evals/harness.py:40"]
    
    PredList["Predicted Functions<br/>list[dict]"]
    TruthList["Ground Truth Functions<br/>list[dict]"]
    
    MatchFunc["match_functions()<br/>kong/evals/metrics.py:187<br/>Greedy best-match pairing"]
    
    Matches["Matched Pairs<br/>list[tuple[pred, truth, score]]"]
    
    ScoreSymbol["symbol_accuracy()<br/>kong/evals/metrics.py:71"]
    ScoreType["type_accuracy()<br/>kong/evals/metrics.py:151"]
    
    Scorecard["Scorecard<br/>- symbol_accuracy<br/>- type_accuracy<br/>- per_function details<br/>- llm_calls, cost, duration"]
    
    Display["CLI Output<br/>Summary + Per-Function Scores"]
    
    Input1 --> LoadAnalysis
    Input2 --> ExtractTruth
    
    LoadAnalysis --> PredList
    ExtractTruth --> TruthList
    
    PredList --> MatchFunc
    TruthList --> MatchFunc
    
    MatchFunc --> Matches
    
    Matches --> ScoreSymbol
    Matches --> ScoreType
    
    ScoreSymbol --> Scorecard
    ScoreType --> Scorecard
    
    Scorecard --> Display
```

**Pipeline Flow**:

| Stage | Input | Output | Purpose |
|-------|-------|--------|---------|
| Load Analysis | `analysis.json` | `list[dict]` with predicted names/signatures | Parse Kong's analysis results via `load_analysis` [kong/evals/harness.py:55-59]() |
| Extract Truth | `source.c` | `list[dict]` with actual names/signatures | Parse ground truth functions via `extract_ground_truth` [kong/evals/harness.py:40-52]() |
| Match Functions | Predicted + Truth lists | Paired tuples | Align predicted functions to truth via `match_functions` [kong/evals/metrics.py:187-218]() |
| Score Symbols | Matched pairs | Per-function symbol scores | Measure name accuracy via `symbol_accuracy` [kong/evals/metrics.py:71-106]() |
| Score Types | Matched pairs | Per-function type scores | Measure signature accuracy via `type_accuracy` [kong/evals/metrics.py:151-184]() |
| Aggregate | All scores + metadata | `Scorecard` | Compute averages and collect stats in `score` [kong/evals/harness.py:61-105]() |

**Sources**: [kong/evals/harness.py:61-105](), [kong/evals/metrics.py:187-218](), [kong/__main__.py:276-305]()

## Evaluation Command

The `kong eval` command provides the CLI interface to the evaluation system. It is implemented within the main CLI group [kong/__main__.py:129-150]().

### Command Syntax

```bash
kong eval <analysis.json> <source.c>
```

### Arguments

- `analysis_json`: Path to Kong's analysis output file (JSON format).
- `source_file`: Path to ground truth C source code.

### Output Format

The command produces a structured report containing averages and per-function details. The match indicator logic classifies results based on `symbol_accuracy`:
- **OK**: Symbol accuracy ≥ 0.8.
- **~~**: Symbol accuracy > 0 but < 0.8.
- **NO**: Symbol accuracy = 0 (no match).

**Sources**: [kong/__main__.py:276-305](), [kong/evals/harness.py:61-105]()

## Ground Truth Extraction

Kong extracts ground truth function signatures from C source files using regex-based parsing defined by `_FUNC_PATTERN` [kong/evals/harness.py:31-37]().

### Extraction Process

```mermaid
flowchart LR
    Source["C Source File"]
    Pattern["_FUNC_PATTERN<br/>Regex Matcher<br/>kong/evals/harness.py:31"]
    
    Matches["Function Matches"]
    
    Extract["Extract Components:<br/>- Return type<br/>- Function name<br/>- Parameters"]
    
    Truth["GroundTruth<br/>functions: list[dict]"]
    
    Source --> Pattern
    Pattern --> Matches
    Matches --> Extract
    Extract --> Truth
```

### Pattern Matching

The extraction uses a multi-line regex pattern [kong/evals/harness.py:31-37] that captures:
- Optional `static` keyword.
- Return type (including pointers).
- Function name.
- Parameter string.

### Supported Constructs

| Construct | Example | Extracted Components |
|-----------|---------|----------------------|
| Basic function | `int add(int a, int b) {` | `name: "add"`, `signature: "int add(int a, int b)"` |
| Static function | `static void helper(void) {` | `name: "helper"`, `signature: "void helper(void)"` |
| Pointer return | `char *strdup(const char *s) {` | `name: "strdup"`, `signature: "char * strdup(const char * s)"` |

**Sources**: [kong/evals/harness.py:31-52](), [tests/test_evals.py:186-224]()

## Function Matching Algorithm

Kong uses a greedy best-match algorithm in `match_functions` [kong/evals/metrics.py:187-218]() to pair predicted functions with ground truth functions based on `symbol_accuracy`.

### Matching Strategy

```mermaid
flowchart TD
    Predicted["Predicted Functions<br/>N items"]
    Truth["Truth Functions<br/>M items"]
    
    CartesianPairs["Generate All Pairs<br/>N × M pairs"]
    
    ComputeScores["Compute symbol_accuracy<br/>for each pair"]
    
    ScoredPairs["Scored Pairs<br/>list[(pred_idx, truth_idx, score)]"]
    
    SortDesc["Sort by score<br/>(descending)"]
    
    GreedyMatch["Greedy Selection<br/>Skip if pred or truth already matched<br/>Skip if score = 0"]
    
    MatchedPairs["Final Matches<br/>list[(pred, truth, score)]"]
    
    UnmatchedPred["Unmatched Predictions<br/>paired with None"]
    
    Predicted --> CartesianPairs
    Truth --> CartesianPairs
    
    CartesianPairs --> ComputeScores
    ComputeScores --> ScoredPairs
    ScoredPairs --> SortDesc
    SortDesc --> GreedyMatch
    GreedyMatch --> MatchedPairs
    GreedyMatch --> UnmatchedPred
```

### Algorithm Properties

- **Greedy Assignment**: Pairs are sorted by score descending [kong/evals/metrics.py:201]().
- **No Reuse**: Each truth index is tracked in `used_truth_indices` to ensure one-to-one matching [kong/evals/metrics.py:192-210]().
- **Zero-Score Filtering**: Matches are only made if `sc > 0.0` [kong/evals/metrics.py:207]().
- **Unmatched Handling**: Predictions without a valid truth match are paired with `None` [kong/evals/metrics.py:216]().

**Sources**: [kong/evals/metrics.py:187-218](), [tests/test_evals.py:267-294]()

## Scoring Metrics

Kong computes two primary accuracy metrics: symbol accuracy and type accuracy.

### Symbol Accuracy

Symbol accuracy [kong/evals/metrics.py:71-106]() measures semantic similarity between names using tokenization and synonym expansion.

#### Normalization Pipeline

The `_normalize_name` function [kong/evals/metrics.py:43-51]() performs:
1. Underscore replacement.
2. camelCase/PascalCase splitting via regex.
3. Lowercasing.
4. Noise word removal (e.g., "of", "the", "and") [kong/evals/metrics.py:27]().

#### Synonym Handling

Kong uses `_SYNONYM_GROUPS` [kong/evals/metrics.py:8-20]() to recognize equivalent terms like `search`/`find` or `buffer`/`buf`. The `_synonym_recall` function [kong/evals/metrics.py:60-68]() calculates the fraction of truth tokens covered by the prediction (exact or synonym).

#### Scoring Tiers

| Condition | Score |
|-----------|-------|
| Exact string match | `1.0` |
| Same token set, different order | `0.9` |
| All truth tokens present (superset) | `0.8` |
| Partial overlap | `recall * 0.7` |
| No overlap | `0.0` |

**Sources**: [kong/evals/metrics.py:8-106](), [tests/test_evals.py:29-97]()

### Type Accuracy

Type accuracy [kong/evals/metrics.py:151-184]() scores predicted signatures against ground truth, resolving Ghidra-specific types via `_TYPE_ALIASES` [kong/evals/metrics.py:29-40]().

#### Type Normalization

The `_normalize_type` function [kong/evals/metrics.py:109-121]():
- Strips qualifiers (`const`, `unsigned`, `signed`).
- Resolves aliases (e.g., `undefined4` → `int`, `byte` → `char`).
- Preserves pointer stars.

#### Scoring Components

Type accuracy is a weighted sum [kong/evals/metrics.py:166-184]():
1. **Return Type Match**: `0.4` if normalized return types match.
2. **Param Count Match**: `0.3` if number of parameters is identical.
3. **Param Type Match**: Up to `0.3` based on the ratio of matching parameter types.

**Sources**: [kong/evals/metrics.py:109-184](), [tests/test_evals.py:99-184]()

## Scorecard Data Structure

The `Scorecard` dataclass [kong/evals/harness.py:19-28]() aggregates all metrics and metadata for a binary analysis.

| Field | Description |
|-------|-------------|
| `binary` | Name of the binary analyzed |
| `symbol_accuracy` | Average symbol score across matched functions |
| `type_accuracy` | Average type score across matched functions |
| `llm_calls` | Total number of LLM interactions [kong/evals/harness.py:102]() |
| `duration_seconds` | Wall-clock time for analysis [kong/evals/harness.py:103]() |
| `cost_usd` | Estimated cost of LLM usage [kong/evals/harness.py:104]() |

**Sources**: [kong/evals/harness.py:19-28](), [kong/evals/harness.py:61-105]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/evals/__init__.py](kong/evals/__init__.py)
- [kong/evals/harness.py](kong/evals/harness.py)
- [kong/evals/metrics.py](kong/evals/metrics.py)
- [kong/llm/probe.py](kong/llm/probe.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_evals.py](tests/test_evals.py)
- [tests/test_probe.py](tests/test_probe.py)

</details>



The evaluation framework provides quantitative assessment of Kong's analysis quality by comparing its output against ground truth source code. It computes **symbol accuracy** (how well function names match) and **type accuracy** (how well signatures match), producing a detailed `Scorecard` with per-function metrics.

This page documents the evaluation algorithms and data structures. For instructions on running evaluations via the CLI, see [Command Line Interface](). For guidance on interpreting the resulting metrics, see [Interpreting Results]().

## Overview

The evaluation harness implements a four-stage pipeline:

1. **Load Analysis** - Parse Kong's `analysis.json` output.
2. **Extract Ground Truth** - Parse C source code to extract function signatures.
3. **Match Functions** - Associate predicted functions with ground truth using greedy best-match.
4. **Compute Metrics** - Calculate symbol and type accuracy scores.

```mermaid
graph TD
    subgraph "Inputs"
        AnalysisJSON["analysis.json<br/>(Kong output)"]
        SourceC["source.c<br/>(Ground truth)"]
    end
    
    subgraph "Harness Pipeline"
        LoadAnalysis["load_analysis()<br/>Extract function list"]
        ExtractTruth["extract_ground_truth()<br/>Parse C source"]
        MatchFuncs["match_functions()<br/>Greedy best-match"]
        ComputeScores["Compute Metrics<br/>symbol_accuracy()<br/>type_accuracy()"]
    end
    
    subgraph "Outputs"
        ScorecardOut["Scorecard<br/>- Aggregate metrics<br/>- Per-function details<br/>- Cost/duration stats"]
    end
    
    AnalysisJSON --> LoadAnalysis
    SourceC --> ExtractTruth
    
    LoadAnalysis --> MatchFuncs
    ExtractTruth --> MatchFuncs
    
    MatchFuncs --> ComputeScores
    ComputeScores --> ScorecardOut
```

**Evaluation Workflow**: The `score()` function orchestrates the pipeline.

Sources: [kong/evals/harness.py:61-105]()

The entry point is the `score()` function in [kong/evals/harness.py:61-105](), which orchestrates the entire evaluation pipeline and returns a `Scorecard` object containing aggregate and per-function metrics.

## Data Structures

### GroundTruth

Represents the parsed ground truth from C source code.

```python
@dataclass
class GroundTruth:
    functions: list[dict[str, str]]
```

Each function dict contains:
- `name`: The function name (e.g., `"hash_string"`)
- `signature`: Full C signature (e.g., `"unsigned int hash_string(const char *s)"`)

Sources: [kong/evals/harness.py:13-15]()

### Scorecard

The final evaluation report containing all metrics and metadata.

| Field | Type | Description |
|-------|------|-------------|
| `binary` | `str` | Binary name being evaluated |
| `total_functions` | `int` | Total functions in binary |
| `functions_analyzed` | `int` | Functions analyzed by Kong |
| `symbol_accuracy` | `float` | Average symbol accuracy (0.0-1.0) |
| `type_accuracy` | `float` | Average type accuracy (0.0-1.0) |
| `per_function` | `list[dict]` | Per-function detailed metrics |
| `llm_calls` | `int` | Total LLM API calls made |
| `duration_seconds` | `float` | Analysis duration |
| `cost_usd` | `float` | Estimated cost in USD |

Each entry in `per_function` contains:
- `predicted_name`: Kong's predicted name
- `truth_name`: Ground truth name (empty if unmatched)
- `symbol_accuracy`: Per-function symbol score
- `type_accuracy`: Per-function type score

Sources: [kong/evals/harness.py:18-28](), [kong/evals/harness.py:95-105]()

## Ground Truth Extraction

The `extract_ground_truth()` function parses C source files using regex to extract function signatures.

### Function Signature Pattern

The regex pattern `_FUNC_PATTERN` matches C function definitions:

```python
_FUNC_PATTERN = re.compile(
    r"^(?:static\s+)?"
    r"((?:\w+[\s*]+)+)"
    r"(\w+)\s*"
    r"\(([^)]*)\)\s*\{",
    re.MULTILINE,
)
```

This pattern captures:
- **Group 1**: Return type with optional pointer stars
- **Group 2**: Function name
- **Group 3**: Parameter list

The pattern explicitly requires an opening brace `{` to avoid matching control flow statements or declarations.

Sources: [kong/evals/harness.py:31-37](), [tests/test_evals.py:186-224]()

### Extraction Process

```mermaid
flowchart TD
    ReadFile["Read C source file"]
    ApplyRegex["Apply _FUNC_PATTERN regex"]
    ExtractGroups["Extract groups:<br/>return_type, name, params"]
    BuildSignature["Build signature string:<br/>'return_type name(params)'"]
    AppendFunction["Append to functions list"]
    
    ReadFile --> ApplyRegex
    ApplyRegex --> ExtractGroups
    ExtractGroups --> BuildSignature
    BuildSignature --> AppendFunction
    AppendFunction --> ApplyRegex
```

**Ground Truth Extraction**: Regex-based parsing of C function definitions.

Sources: [kong/evals/harness.py:40-52]()

## Function Matching Algorithm

The `match_functions()` function implements greedy best-match pairing between predicted and ground truth functions based on `symbol_accuracy`.

### Matching Strategy

```mermaid
graph TB
    subgraph "Phase 1: Score All Pairs"
        ScoreAll["For each (predicted, truth) pair:<br/>Compute symbol_accuracy score"]
        BuildPairs["Build scored_pairs list:<br/>(pred_idx, truth_idx, score)"]
        ScoreAll --> BuildPairs
    end
    
    subgraph "Phase 2: Greedy Assignment"
        SortDesc["Sort pairs by score<br/>(descending)"]
        Iterate["Iterate sorted pairs"]
        CheckUsed{"Pred or truth<br/>already used?"}
        CheckScore{"Score > 0.0?"}
        Assign["Assign match<br/>Mark both as used"]
        Skip["Skip pair"]
        
        SortDesc --> Iterate
        Iterate --> CheckUsed
        CheckUsed -->|No| CheckScore
        CheckUsed -->|Yes| Skip
        CheckScore -->|Yes| Assign
        CheckScore -->|No| Skip
        Assign --> Iterate
        Skip --> Iterate
    end
    
    subgraph "Phase 3: Build Results"
        BuildResults["For each predicted function:<br/>Add (pred, truth, score) or<br/>(pred, None, 0.0) if unmatched"]
    end
    
    BuildPairs --> SortDesc
    Iterate --> BuildResults
```

**Greedy Function Matching**: Best-score pairs are matched first, with no reuse.

Sources: [kong/evals/metrics.py:187-218]()

### Algorithm Properties

- **No truth reuse**: Each ground truth function can match at most one predicted function.
- **Predicted priority**: All predicted functions are iterated; those that cannot find a match receive a score of 0.0.
- **Score-based priority**: Pairs with higher `symbol_accuracy` are assigned first.

Sources: [kong/evals/metrics.py:191-210]()

## Symbol Accuracy Metric

The `symbol_accuracy()` function scores how well a predicted function name matches the ground truth, accounting for synonyms and word order.

### Scoring Tiers

| Score | Condition | Example |
|-------|-----------|---------|
| **1.0** | Exact string match | `"init_key"` → `"init_key"` |
| **0.9** | Same word set, different order | `"key_init"` → `"init_key"` |
| **0.8** | All truth words present (exact or synonym) | `"linked_list_search"` → `"find"` |
| **recall × 0.7** | Partial overlap | `"xor_buffer"` → `"xor_encode"` |
| **0.0** | No overlap | `"foo"` → `"bar"` |

Sources: [kong/evals/metrics.py:71-106](), [tests/test_evals.py:67-97]()

### Name Normalization

Before comparison, names are normalized via `_normalize_name()`:
1. Split on underscores.
2. Split camelCase into tokens.
3. Remove noise words (e.g., `"the"`, `"a"`, `"of"`).

Sources: [kong/evals/metrics.py:43-50](), [tests/test_evals.py:29-49]()

### Synonym Groups

The metric recognizes semantic equivalence across groups like `{"create", "make", "new", "alloc"}` or `{"search", "find", "lookup"}`.

Sources: [kong/evals/metrics.py:8-25](), [tests/test_evals.py:51-65]()

## Type Accuracy Metric

The `type_accuracy()` function scores how well a predicted function signature matches the ground truth.

### Signature Parsing

The `_parse_signature()` function extracts components from a C signature, stripping qualifiers like `const` and resolving pointers.

Sources: [kong/evals/metrics.py:123-148](), [tests/test_evals.py:119-139]()

### Component-Based Scoring

| Component | Weight | Condition |
|-----------|--------|-----------|
| Return type match | **0.4** | Normalized types are equal |
| Parameter count match | **0.3** | Same number of parameters |
| Parameter type matches | **0.3** | Fraction of matching param types |

Sources: [kong/evals/metrics.py:151-184](), [tests/test_evals.py:141-184]()

### Type Normalization

Ghidra-specific types are mapped to standard C types via `_TYPE_ALIASES` (e.g., `undefined4` → `int`, `byte` → `char`).

Sources: [kong/evals/metrics.py:29-40](), [kong/evals/metrics.py:109-120](), [tests/test_evals.py:99-117]()

## Scorecard Generation

The `score()` function orchestrates the full evaluation pipeline and populates the `Scorecard`.

```mermaid
flowchart TD
    LoadJSON["load_analysis()<br/>Parse analysis.json"]
    ExtractC["extract_ground_truth()<br/>Parse source.c"]
    Match["match_functions()<br/>Greedy best-match"]
    
    subgraph "Compute Per-Function Scores"
        IterMatches["For each match"]
        HasTruth{"Has truth<br/>entry?"}
        ComputeSym["symbol_accuracy()"]
        ComputeType["type_accuracy()"]
        AppendZeros["Append 0.0, 0.0"]
        
        IterMatches --> HasTruth
        HasTruth -->|Yes| ComputeSym
        HasTruth -->|No| AppendZeros
        ComputeSym --> ComputeType
        ComputeType --> IterMatches
        AppendZeros --> IterMatches
    end
    
    Average["Compute averages:<br/>avg(sym_scores)<br/>avg(type_scores)"]
    ExtractStats["Extract stats from JSON:<br/>llm_calls, duration, cost"]
    BuildScorecard["Build Scorecard object"]
    
    LoadJSON --> Match
    ExtractC --> Match
    Match --> IterMatches
    IterMatches --> Average
    Average --> ExtractStats
    ExtractStats --> BuildScorecard
```

Sources: [kong/evals/harness.py:61-105]()

## Code Entity Reference

### Primary Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `score()` | [kong/evals/harness.py:61-105]() | Main entry point for evaluation |
| `extract_ground_truth()` | [kong/evals/harness.py:40-52]() | Parse C source to extract functions |
| `match_functions()` | [kong/evals/metrics.py:187-218]() | Greedy best-match pairing |
| `symbol_accuracy()` | [kong/evals/metrics.py:71-106]() | Score function name similarity |
| `type_accuracy()` | [kong/evals/metrics.py:151-184]() | Score signature similarity |

### Data Structures

| Class | Location | Purpose |
|-------|----------|---------|
| `GroundTruth` | [kong/evals/harness.py:13-15]() | Holds parsed ground truth functions |
| `Scorecard` | [kong/evals/harness.py:18-28]() | Final evaluation report |

Sources: [kong/evals/harness.py](), [kong/evals/metrics.py]()

---

# Page: Interpreting Results

# Interpreting Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/evals/__init__.py](kong/evals/__init__.py)
- [kong/evals/harness.py](kong/evals/harness.py)
- [kong/evals/metrics.py](kong/evals/metrics.py)
- [kong_output_liblzma/liblzma_analysis.json](kong_output_liblzma/liblzma_analysis.json)
- [kong_output_liblzma/liblzma_decompiled.c](kong_output_liblzma/liblzma_decompiled.c)
- [tests/test_evals.py](tests/test_evals.py)

</details>



This page explains how to interpret the metrics, statistics, and accuracy scores produced by Kong's analysis pipeline. After running `kong analyze` or `kong eval`, Kong produces several types of output containing quantitative measures of analysis quality, performance, and cost. Understanding these metrics is essential for assessing whether the analysis achieved acceptable accuracy for reverse engineering purposes.

For information about running evaluations and the evaluation framework itself, see [Evaluation Framework](#7.1). For details on the Export phase that generates these outputs, see [Phase 5: Export](#5.5).

---

## Analysis Statistics

Kong tracks comprehensive statistics throughout the analysis pipeline, collected in the `AnalysisStats` class and exported to both `analysis.json` and the header of `decompiled.c`.

### Statistics Structure

```mermaid
graph TB
    subgraph "AnalysisStats Fields"
        TotalFunctions["total_functions<br/>All functions enumerated"]
        Analyzed["analyzed<br/>Functions processed by LLM"]
        Skipped["skipped<br/>Known library functions"]
        Errors["errors<br/>Analysis failures"]
        Renamed["renamed<br/>Functions given new names"]
        Confirmed["confirmed<br/>Signature matches validated"]
        LLMCalls["llm_calls<br/>Total API requests"]
        Duration["duration_seconds<br/>Total pipeline time"]
    end
    
    subgraph "Confidence Breakdown"
        High["high (90-100%)<br/>Strong confidence"]
        Medium["medium (70-89%)<br/>Moderate confidence"]
        Low["low (50-69%)<br/>Weak confidence"]
        VeryLow["very_low (<50%)<br/>Uncertain"]
    end
    
    TotalFunctions --> Analyzed
    TotalFunctions --> Skipped
    Analyzed --> Errors
    Analyzed --> Renamed
    Skipped --> Confirmed
    
    Analyzed --> High
    Analyzed --> Medium
    Analyzed --> Low
    Analyzed --> VeryLow
    
    style TotalFunctions fill:#f9f9f9
    style Analyzed fill:#f9f9f9
```

Sources: [kong/agent/models.py](), [kong/export/source.py:39-58]()

### Reading the Header

The `decompiled.c` file header displays key statistics in a compact format:

| Field | Meaning | Interpretation |
|-------|---------|----------------|
| **Functions** | `total / analyzed / skipped / errors` | Total enumerated, LLM-analyzed, matched signatures, failed analyses |
| **Renamed** | Count of functions given new names | Higher is better; indicates successful semantic analysis |
| **Confirmed** | Count of signature matches validated | Library functions correctly identified during Triage |
| **LLM calls** | Total API requests to Claude | Affects cost; fewer is better due to batching |
| **Duration** | Total pipeline execution time | Includes all five phases |
| **Cost** | Total USD spent on LLM tokens | Computed from `TokenUsage` object |

**Example Header:**
```c
/* ============================================================
 * Binary:   liblzma.so
 * Arch:     x86_64
 * Format:   ELF
 * Compiler: GCC
 *
 * Functions: 142 total, 89 analyzed, 47 skipped, 6 errors
 * Renamed:   83 | Confirmed: 47
 * LLM calls: 12
 * Duration:  8m 24.3s
 * Cost:      $2.4567
 * ============================================================ */
```

**Interpretation:**
- **89/142 analyzed:** 37% of functions were user code requiring LLM analysis
- **47 skipped:** 33% matched known library signatures (stdlib, crypto)
- **6 errors:** 4% failure rate, usually from parsing issues or API errors
- **83 renamed:** 93% rename success rate (83/89) — high quality analysis
- **12 LLM calls:** Aggressive batching (89 functions in 12 calls = ~7.4 functions per batch)

Sources: [kong/export/source.py:39-58]()

---

## Symbol Accuracy Metrics

The `symbol_accuracy()` function scores how well a predicted function name matches ground truth. It returns a value in `[0.0, 1.0]` using a recall-weighted scoring system that prioritizes capturing semantic concepts over exact string matches.

### Scoring Tiers

```mermaid
graph LR
    Input["Predicted vs Truth Names"] --> Normalize["Normalize<br/>_normalize_name()"]
    Normalize --> ExactMatch{"Exact<br/>String<br/>Match?"}
    ExactMatch -->|Yes| Score100["1.0<br/>Perfect match"]
    ExactMatch -->|No| TokenizeAndNormalize["Tokenize:<br/>camelCase → tokens<br/>snake_case → tokens"]
    
    TokenizeAndNormalize --> SameSet{"Same<br/>Word Set?"}
    SameSet -->|Yes| Score90["0.9<br/>Reordered words"]
    SameSet -->|No| SynonymCheck["Check Synonyms<br/>_synonym_recall()"]
    
    SynonymCheck --> FullRecall{"Recall<br/>= 1.0?"}
    FullRecall -->|Yes| Score80["0.8<br/>Superset with synonyms"]
    FullRecall -->|No| PartialRecall{"Recall<br/>> 0.0?"}
    PartialRecall -->|Yes| ScorePartial["recall × 0.7<br/>Partial overlap"]
    PartialRecall -->|No| Score00["0.0<br/>No overlap"]
    
    style Score100 fill:#d4edda
    style Score90 fill:#d4edda
    style Score80 fill:#fff3cd
    style ScorePartial fill:#fff3cd
    style Score00 fill:#f8d7da
```

Sources: [kong/evals/metrics.py:71-106]()

### Score Interpretation

| Score Range | Meaning | Example |
|-------------|---------|---------|
| **1.0** | Exact string match | `init_key` = `init_key` |
| **0.9** | Same words, different order | `init_key` vs `key_init` |
| **0.8** | All truth words captured (exact or synonym) | `linked_list_insert_head` vs `insert` |
| **0.5-0.7** | Partial overlap (scaled by recall) | `xor_buffer` vs `xor_encode` (50% recall → 0.35) |
| **0.0** | No semantic overlap | `foo` vs `bar` |

### Synonym Expansion

Kong recognizes semantic equivalence through synonym groups, allowing predicted names to use alternative terminology:

```mermaid
graph TB
    subgraph "Synonym Groups"
        Group1["search / find / lookup"]
        Group2["node / entry / element"]
        Group3["buffer / buf"]
        Group4["encode / encrypt"]
        Group5["decode / decrypt"]
        Group6["delete / remove"]
        Group7["create / make / new / alloc"]
        Group8["insert / add / push"]
    end
    
    Example1["Predicted: 'search_tree'"] -.-> Group1
    Example2["Truth: 'find_node'"] -.-> Group1
    Example2 -.-> Group2
    
    Result["symbol_accuracy = 0.8<br/>Full recall via synonyms"]
    
    Example1 --> Result
    Example2 --> Result
```

Sources: [kong/evals/metrics.py:8-25]()

### Normalization Process

Before comparison, names undergo multi-step normalization in `_normalize_name()`:

1. **Case conversion:** All text lowercased
2. **Delimiter splitting:** `my_func_name` → `["my", "func", "name"]`
3. **camelCase splitting:** `myFuncName` → `["my", "func", "name"]`
4. **Noise word removal:** `{"or", "from", "the", "a", "of", "to", "and"}` discarded
5. **Synonym expansion:** Each token mapped to equivalence class

**Example:**
```
Input:    "remove_entry_from_list"
Tokens:   ["remove", "entry", "from", "list"]
Filtered: ["remove", "entry", "list"]  (removed "from")
Synonyms: {remove, delete}, {entry, node, element}, {list}

Truth:    "delete_node"
Tokens:   ["delete", "node"]
Synonyms: {remove, delete}, {entry, node, element}

Recall:   2/2 = 1.0 (all truth tokens matched via synonyms)
Score:    0.8 (full recall, superset tier)
```

Sources: [kong/evals/metrics.py:43-50](), [kong/evals/metrics.py:53-58](), [kong/evals/metrics.py:60-68]()

---

## Type Accuracy Metrics

The `type_accuracy()` function scores function signatures by comparing return types and parameter types. It uses a component-based scoring system that awards partial credit for partially correct signatures.

### Scoring Components

```mermaid
graph TB
    Signature["Function Signature"] --> Parse["Parse Signature<br/>_parse_signature()"]
    Parse --> ReturnType["Return Type"]
    Parse --> ParamTypes["Parameter Types List"]
    
    ReturnType --> NormalizeRet["Normalize Type<br/>_normalize_type()"]
    ParamTypes --> NormalizeParams["Normalize Each Type"]
    
    NormalizeRet --> CompareRet{"Return<br/>Match?"}
    CompareRet -->|Yes| Score04["+ 0.4"]
    CompareRet -->|No| Score00a["+ 0.0"]
    
    NormalizeParams --> CountMatch{"Param<br/>Count<br/>Match?"}
    CountMatch -->|Yes| Score03["+ 0.3"]
    CountMatch -->|No| Score00b["+ 0.0"]
    
    NormalizeParams --> TypeMatch["Compare Param Types"]
    TypeMatch --> MatchRatio["match_count / max(len(pred), len(truth))"]
    MatchRatio --> Score03b["+ (ratio × 0.3)"]
    
    Score04 --> Total["Total Score"]
    Score00a --> Total
    Score03 --> Total
    Score00b --> Total
    Score03b --> Total
    
    style Score04 fill:#d4edda
    style Score03 fill:#d4edda
    style Score03b fill:#d4edda
```

Sources: [kong/evals/metrics.py:151-184]()

### Component Weights

| Component | Weight | Rationale |
|-----------|--------|-----------|
| **Return type match** | 0.4 | Most important for understanding function purpose |
| **Parameter count match** | 0.3 | Structural correctness indicator |
| **Individual param type matches** | 0.3 | Fine-grained type accuracy |

**Maximum score:** 1.0 (exact signature match)  
**Minimum score:** 0.0 (no components match)

### Type Normalization

Before comparison, types undergo normalization in `_normalize_type()` to handle Ghidra's type system artifacts:

**Ghidra Alias Resolution:**
```
undefined4  → int
undefined8  → long
undefined2  → short
undefined1  → char
uint        → int
byte        → char
dword       → int
qword       → long
word        → short
```

**Qualifier Stripping:**
```
const int       → int
unsigned int    → int
signed char     → char
```

**Pointer Preservation:**
```
char *          → char *
const char *    → char *
int **          → int **
```

Sources: [kong/evals/metrics.py:29-40](), [kong/evals/metrics.py:109-120]()

### Example Scoring

**Case 1: Exact match**
```
Predicted: "int add(int a, int b)"
Truth:     "int add(int a, int b)"
Score:     1.0
```

**Case 2: Return type correct, params differ**
```
Predicted: "int process(float x, float y)"
Truth:     "int handle(int a, int b)"

Return type: int = int       → +0.4
Param count: 2 = 2           → +0.3
Param types: 0/2 match       → +0.0
Total:                         0.7
```

**Case 3: Ghidra artifacts normalized**
```
Predicted: "uint hash(byte * str)"
Truth:     "unsigned int hash(const char * s)"

After normalization:
Predicted: "int hash(char * str)"
Truth:     "int hash(char * s)"

Return type: int = int       → +0.4
Param count: 1 = 1           → +0.3
Param types: char * = char * → +0.3
Total:                         1.0
```

Sources: [kong/evals/metrics.py:151-184](), [tests/test_evals.py:141-184]()

---

## Confidence Levels

Kong assigns a confidence percentage (0-100%) to each analyzed function, indicating the LLM's certainty about the proposed name and signature. This is stored in `FunctionResult.confidence`.

### Confidence Ranges

| Range | Category | Interpretation | Typical Causes |
|-------|----------|----------------|----------------|
| **90-100%** | High | Strong confidence; likely correct | Clear purpose, descriptive decompilation, strong context from callees |
| **70-89%** | Medium | Moderate confidence; probably correct | Some ambiguity, limited context, generic operations |
| **50-69%** | Low | Weak confidence; uncertain | Obfuscated code, insufficient context, complex logic |
| **< 50%** | Very Low | Very uncertain; likely incorrect | Deobfuscation artifacts, corrupt decompilation, no semantic clues |

### Confidence Distribution in Stats

The `AnalysisStats` object breaks down analyzed functions by confidence tier:

```python
stats.confidence_high      # Count with 90-100% confidence
stats.confidence_medium    # Count with 70-89% confidence
stats.confidence_low       # Count with 50-69% confidence
stats.confidence_very_low  # Count with < 50% confidence
```

**Example interpretation:**
```
Analyzed: 89 functions
  High:    67 (75%)  ← Most results are high confidence
  Medium:  18 (20%)
  Low:      3 (3%)
  Very Low: 1 (1%)   ← Review this function manually
```

Sources: [kong/agent/models.py](), [kong/export/source.py:50-52]()

### Using Confidence for Manual Review

Functions with low confidence scores should be prioritized for manual review. In the `decompiled.c` output, each function's confidence is listed in its documentation comment:

```c
/**
 * @name  xor_encrypt_buffer
 * @brief XOR-based encryption on buffer
 * @confidence 95%
 * @classification crypto
 * @address 0x00401234
 */
```

A systematic review workflow:
1. Filter `analysis.json` for `confidence < 70`
2. Manually inspect decompilation in Ghidra
3. Validate against surrounding caller/callee context
4. Correct names in Ghidra if needed
5. Re-export if corrections are made

Sources: [kong/export/source.py:61-75]()

---

## Token Usage and Cost Metrics

Kong tracks detailed token consumption and cost for all LLM API calls through the `TokenUsage` and `ModelTokenUsage` classes.

### TokenUsage Structure

```mermaid
graph TB
    subgraph "TokenUsage Object"
        ByModel["by_model: dict[str, ModelTokenUsage]"]
    end
    
    subgraph "ModelTokenUsage Fields"
        InputTokens["input_tokens<br/>Prompt tokens sent"]
        OutputTokens["output_tokens<br/>Response tokens received"]
        CacheCreation["cache_creation_tokens<br/>Tokens written to prompt cache"]
        CacheRead["cache_read_tokens<br/>Tokens read from cache"]
        Calls["calls<br/>Number of API requests"]
    end
    
    subgraph "Computed Properties"
        TotalCost["total_cost_usd<br/>Sum across all models"]
        TotalTokens["total_tokens<br/>input + output"]
    end
    
    ByModel --> InputTokens
    ByModel --> OutputTokens
    ByModel --> CacheCreation
    ByModel --> CacheRead
    ByModel --> Calls
    
    InputTokens --> TotalTokens
    OutputTokens --> TotalTokens
    InputTokens --> TotalCost
    OutputTokens --> TotalCost
    CacheCreation --> TotalCost
    CacheRead --> TotalCost
```

Sources: [kong/llm/usage.py:36-62](), [kong/llm/usage.py:16-32]()

### Cost Calculation

Cost is computed using model-specific pricing in `ModelTokenUsage.cost_usd()`:

```python
# Pricing per 1M tokens (as of implementation)
"claude-opus-4-6":    ($5.00 input,  $25.00 output)
"claude-sonnet-4-6":  ($3.00 input,  $15.00 output)
"claude-haiku-4-5":   ($1.00 input,  $5.00 output)

# Cache pricing
cache_write_rate = input_rate × 1.25   # 25% premium for cache creation
cache_read_rate  = input_rate × 0.10   # 90% discount for cache hits

# Total cost formula
cost = (input_tokens / 1M × input_rate)
     + (output_tokens / 1M × output_rate)
     + (cache_creation_tokens / 1M × cache_write_rate)
     + (cache_read_tokens / 1M × cache_read_rate)
```

Sources: [kong/llm/usage.py:7-12](), [kong/llm/usage.py:23-32]()

### Example Cost Breakdown

```
Model: claude-opus-4-6

Input tokens:           250,000  × $5.00/1M  = $1.25
Output tokens:           50,000  × $25.00/1M = $1.25
Cache creation tokens:  180,000  × $6.25/1M  = $1.13
Cache read tokens:    2,400,000  × $0.50/1M  = $1.20
                                    Total      = $4.83

Effective savings from caching:
  Without cache: (250K + 2.4M) × $5.00/1M = $13.25
  With cache:    $1.25 + $1.20            = $2.45
  Savings:       $10.80 (81% reduction)
```

Prompt caching is automatically used for:
- Function decompilations (cached per function)
- Caller/callee context (reused across dependent functions)
- System prompts and examples

Sources: [kong/llm/usage.py:23-32]()

### Token Usage in analysis.json

The exported `analysis.json` includes a `token_usage` section:

```json
{
  "token_usage": {
    "by_model": {
      "claude-opus-4-6": {
        "input_tokens": 250000,
        "output_tokens": 50000,
        "cache_creation_tokens": 180000,
        "cache_read_tokens": 2400000,
        "calls": 12
      }
    },
    "total_cost_usd": 4.83
  }
}
```

**Interpreting token counts:**
- **High input tokens:** Large binary with many functions or long decompilations
- **High cache_read_tokens:** Effective reuse of context (good)
- **High calls:** Poor batching (should be 5-10 functions per batch)
- **High output tokens:** Complex analyses with detailed explanations

Sources: [kong/export/source.py:35]()

---

## Per-Function Results in Scorecard

When running `kong eval`, the `Scorecard` object includes a `per_function` list that details metrics for each analyzed function.

### Scorecard Structure

```mermaid
graph TB
    Scorecard["Scorecard Object"] --> Binary["binary: str"]
    Scorecard --> TotalFunctions["total_functions: int"]
    Scorecard --> FunctionsAnalyzed["functions_analyzed: int"]
    Scorecard --> SymbolAccuracy["symbol_accuracy: float<br/>Average across all functions"]
    Scorecard --> TypeAccuracy["type_accuracy: float<br/>Average across all functions"]
    Scorecard --> PerFunction["per_function: list[dict]"]
    Scorecard --> LLMCalls["llm_calls: int"]
    Scorecard --> Duration["duration_seconds: float"]
    Scorecard --> CostUSD["cost_usd: float"]
    
    PerFunction --> FuncEntry["Per-function entry"]
    
    subgraph "Per-Function Entry"
        PredName["predicted_name: str"]
        TruthName["truth_name: str"]
        SymScore["symbol_accuracy: float"]
        TypeScore["type_accuracy: float"]
    end
    
    FuncEntry --> PredName
    FuncEntry --> TruthName
    FuncEntry --> SymScore
    FuncEntry --> TypeScore
```

Sources: [kong/evals/harness.py:19-28](), [kong/evals/harness.py:103-122]()

### Example Per-Function Output

```json
{
  "per_function": [
    {
      "predicted_name": "xor_encrypt_buffer",
      "truth_name": "xor_encode",
      "symbol_accuracy": 0.7,
      "type_accuracy": 1.0
    },
    {
      "predicted_name": "initialize_crypto_context",
      "truth_name": "init_crypto",
      "symbol_accuracy": 0.8,
      "type_accuracy": 0.9
    },
    {
      "predicted_name": "FUN_00401234",
      "truth_name": "parse_header",
      "symbol_accuracy": 0.0,
      "type_accuracy": 0.4
    }
  ]
}
```

**Interpreting the examples:**

1. **xor_encrypt_buffer vs xor_encode:**
   - Symbol: 0.7 (partial overlap: "xor" matches, "encrypt"/"encode" are synonyms, but "buffer" is extra)
   - Type: 1.0 (signature perfect match)
   - **Assessment:** Semantic understanding correct, name overly descriptive

2. **initialize_crypto_context vs init_crypto:**
   - Symbol: 0.8 (superset: all truth tokens captured via synonyms)
   - Type: 0.9 (minor parameter type mismatch)
   - **Assessment:** High quality result

3. **FUN_00401234 vs parse_header:**
   - Symbol: 0.0 (no analysis performed, kept Ghidra default)
   - Type: 0.4 (return type correct, params wrong)
   - **Assessment:** Analysis failed or was skipped

Sources: [kong/evals/harness.py:103-122]()

### Function Matching Algorithm

The `match_functions()` algorithm in the evaluation harness uses a greedy best-match strategy:

1. Compute `symbol_accuracy` for all (predicted, truth) pairs
2. Sort pairs by score (descending)
3. Greedily match: highest score first, no reuse of truth entries
4. Unmatched predicted functions receive score 0.0

This ensures each ground truth function matches at most one prediction, even if multiple predictions have the same name (e.g., from analysis errors).

Sources: [kong/evals/harness.py:187-218]()

---

## Interpreting Overall Quality

A holistic assessment combines multiple metrics:

### High-Quality Analysis Indicators

- **Symbol accuracy > 0.85:** Most names semantically correct
- **Type accuracy > 0.80:** Signatures largely accurate
- **Confidence distribution:** >70% of functions in "high" tier
- **Renamed ratio > 0.80:** 80%+ of analyzed functions successfully renamed
- **Error rate < 5%:** Minimal analysis failures

### Red Flags

- **Symbol accuracy < 0.60:** Systematic naming issues; review prompts or Ghidra output quality
- **High error count:** Parsing failures, API issues, or decompilation quality problems
- **Low renamed ratio:** LLM not proposing new names (confidence too low, or overly cautious)
- **High cost per function:** Inefficient batching or excessive context

### Example Quality Assessment

```
Scorecard:
  binary:              my_binary
  total_functions:     150
  functions_analyzed:  98
  symbol_accuracy:     0.87
  type_accuracy:       0.82
  llm_calls:           14
  duration_seconds:    420.5 (7m 0.5s)
  cost_usd:            3.42

Confidence breakdown:
  High:    78 (80%)
  Medium:  16 (16%)
  Low:      4 (4%)
  Very Low: 0 (0%)

Assessment: EXCELLENT
- 87% symbol accuracy indicates strong semantic understanding
- 82% type accuracy shows good signature inference
- 80% high confidence shows LLM certainty
- 7 functions/batch (98/14) demonstrates effective batching
- $3.42 for 98 functions = $0.035/function (efficient)
```

Sources: [kong/evals/harness.py:129-139](), [kong/export/source.py:39-58]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/analyzer.py](kong/agent/analyzer.py)
- [kong/llm/client.py](kong/llm/client.py)
- [kong/llm/usage.py](kong/llm/usage.py)
- [tests/test_agent_analyzer.py](tests/test_agent_analyzer.py)
- [tests/test_llm_client.py](tests/test_llm_client.py)

</details>



This document covers specialized capabilities in Kong that extend beyond the core analysis pipeline. These features address complex challenges in binary reverse engineering: obfuscated code, cost optimization, and decompiler artifact cleanup.

For detailed information on the core analysis workflow, see [Five-Phase Pipeline](#3.2). For evaluation and metrics, see [Evaluation and Metrics](#7). For basic usage and configuration, see [Getting Started](#2).

---

## Overview

Kong implements four advanced subsystems that enhance analysis quality and efficiency:

| Subsystem | Purpose | Key Components |
|-----------|---------|----------------|
| **Deobfuscation Pipeline** | Detects and removes code obfuscation using symbolic analysis and tool-augmented LLM reasoning | `kong.agent.deobfuscator`, `classify_obfuscation` |
| **Token Usage Tracking** | Monitors LLM API consumption and computes analysis costs per model and per function | `kong.llm.usage.TokenUsage`, `ModelTokenUsage` |
| **Batch Processing** | Groups multiple functions into single LLM requests to reduce API overhead | `analyze_function_batch`, `BATCH_SYSTEM_PROMPT` |
| **Syntactic Normalization** | Cleans decompiler artifacts before LLM analysis to reduce token waste and improve comprehension | `kong.normalizer.syntactic.normalize` |

These subsystems operate at different points in the analysis lifecycle but share a common goal: maximizing the quality-to-cost ratio of LLM-driven reverse engineering.

---

## Advanced Feature Integration

The following diagram shows where each advanced capability integrates into Kong's analysis pipeline within the `Analyzer` class:

**Diagram: Advanced Pipeline Integration**
```mermaid
graph TB
    subgraph "Analyzer.analyze() [kong/agent/analyzer.py]"
        GetDecomp["Get Decompilation<br/>GhidraClient.get_decompilation()"]
        Normalize["Syntactic Normalization<br/>normalize()"]
        CheckObf["Classify Obfuscation<br/>classify_obfuscation()"]
        Deobf["Deobfuscation Pipeline<br/>Deobfuscator.deobfuscate()"]
        BuildContext["Build Context<br/>_build_context()"]
        BatchDecision{"Batch<br/>Eligible?"}
        SingleAnalysis["Single LLM Call<br/>analyze_function()"]
        BatchAnalysis["Batch LLM Call<br/>analyze_function_batch()"]
        TrackTokens["Track Token Usage<br/>_record_usage()"]
        ParseResponse["Parse Response<br/>parse_llm_json()"]
    end
    
    GetDecomp --> Normalize
    Normalize --> CheckObf
    CheckObf -->|"Obfuscated"| Deobf
    CheckObf -->|"Clean"| BuildContext
    Deobf --> BuildContext
    BuildContext --> BatchDecision
    BatchDecision -->|"Yes"| BatchAnalysis
    BatchDecision -->|"No"| SingleAnalysis
    SingleAnalysis --> TrackTokens
    BatchAnalysis --> TrackTokens
    TrackTokens --> ParseResponse
```

**Sources:** [kong/agent/analyzer.py:165-206](), [kong/agent/analyzer.py:219-219](), [kong/agent/analyzer.py:179-182]()

---

## Deobfuscation Pipeline Overview

Kong's deobfuscation capability allows the system to identify obfuscation patterns and iteratively remove them using tool-augmented reasoning.

### Deobfuscation Workflow

The `Analyzer` uses the `classify_obfuscation` utility to determine if a function requires the specialized `Deobfuscator` agent. If detected, the `Deobfuscator` enters a loop (up to `max_rounds`) using tools like Z3 or pattern simplifiers via the `analyze_with_tools` interface in `AnthropicClient`.

**Diagram: Deobfuscation Logic Flow**
```mermaid
sequenceDiagram
    participant A as [Analyzer]
    participant C as [classify_obfuscation]
    participant D as [Deobfuscator]
    participant L as [AnthropicClient]
    participant T as [ToolExecutor]
    
    A->>C: Check decompilation
    C-->>A: List[ObfuscationTechnique]
    
    alt techniques is not empty
        A->>D: deobfuscate(context, techniques)
        loop Max 10 Rounds
            D->>L: analyze_with_tools()
            L-->>D: tool_use request
            D->>T: execute(name, input)
            T-->>D: result_str
            D->>L: Feed tool_result
        end
        D-->>A: LLMResponse (Cleaned)
    else No Obfuscation
        A->>L: analyze_function(prompt)
        L-->>A: LLMResponse
    end
```

**Sources:** [kong/agent/analyzer.py:179-188](), [kong/llm/client.py:101-170](), [kong/agent/analyzer.py:72-79]()

For detailed implementation, see [Deobfuscation Pipeline](#8.1).

---

## Token Usage and Cost Tracking

Kong tracks token consumption and calculates costs in real-time. This is managed by the `TokenUsage` and `ModelTokenUsage` classes in `kong.llm.usage`.

### TokenUsage Data Structure

The system maintains a `PRICING_REGISTRY` mapping model names to `PricingTier` objects, which include rates for input, output, cache creation (cache write), and cache reads.

**Diagram: Token Usage Entity Mapping**
```mermaid
classDiagram
    class AnthropicClient {
        +TokenUsage usage
        -_record_usage(message, model)
    }
    class TokenUsage {
        +dict by_model
        +float total_cost_usd
        +_get(model) ModelTokenUsage
    }
    class ModelTokenUsage {
        +int input_tokens
        +int output_tokens
        +int cache_creation_tokens
        +int cache_read_tokens
        +int calls
        +cost_usd(model) float
    }
    class PricingTier {
        +float input_rate
        +float output_rate
        +float cache_write_rate
        +float cache_read_rate
    }
    
    AnthropicClient *-- TokenUsage
    TokenUsage "1" *-- "many" ModelTokenUsage
    ModelTokenUsage ..> PricingTier : uses for calculation
```

### Cost Calculation and Caching

The `ModelTokenUsage.cost_usd` method calculates the financial impact of an analysis session. Kong explicitly tracks Anthropic's ephemeral prompt caching, where `cache_creation_input_tokens` and `cache_read_input_tokens` are recorded to provide accurate billing estimates.

| Token Type | Claude Opus 4-6 Rate | Source |
|------------|---------------------|--------|
| Input (Base) | $5.00 / 1M | [kong/llm/usage.py:27]() |
| Output | $25.00 / 1M | [kong/llm/usage.py:27]() |
| Cache Write | $6.25 / 1M | [kong/llm/usage.py:27]() |
| Cache Read | $0.50 / 1M | [kong/llm/usage.py:27]() |

**Sources:** [kong/llm/usage.py:11-38](), [kong/llm/usage.py:56-70](), [kong/llm/client.py:183-192](), [tests/test_llm_client.py:136-154]()

For detailed cost analysis, see [Token Usage and Cost Tracking](#8.2).

---

## Batch Processing Optimization

To minimize API latency and cost, Kong supports batching multiple function analyses into a single LLM request via `analyze_function_batch`.

### Batch Processing Workflow

The `AnthropicClient` uses the `BATCH_SYSTEM_PROMPT` and `BATCH_OUTPUT_SCHEMA` to instruct the model to return a JSON array of results. The `Analyzer` then parses this using `parse_llm_json_batch`.

**Diagram: Batch Analysis Data Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        API["AnthropicClient.analyze_function_batch()"]
        Prompt["BATCH_SYSTEM_PROMPT"]
        Parser["Analyzer.parse_llm_json_batch()"]
        Result["List[LLMResponse]"]
    end
    
    subgraph "Natural Language Space"
        User["'Analyze these 5 functions...'"]
        Model["Claude (Batch Mode)"]
    end
    
    API -->|Uses| Prompt
    Prompt -->|Sends| User
    User -->|Inference| Model
    Model -->|Returns JSON Array| Parser
    Parser -->|Produces| Result
```

**Sources:** [kong/llm/client.py:76-99](), [tests/test_llm_client.py:181-193]()

For implementation details, see [Batch Processing Optimization](#8.3).

---

## Syntactic Normalization

Ghidra's decompiler often produces "noisy" code (e.g., `undefined4`, complex pointer arithmetic for simple array access). The `normalize` function cleanses this text before it is sent to the LLM.

### Normalization Integration

The `Analyzer` calls `normalize` immediately after fetching code from the `GhidraClient`. This ensures that the context built for the LLM is as clean as possible, reducing token usage and improving the model's ability to recognize common C patterns.

[kong/agent/analyzer.py:219]():
```python
decompilation = normalize(self.client.get_decompilation(func.address))
```

**Sources:** [kong/agent/analyzer.py:21-21](), [kong/agent/analyzer.py:219-219]()

For detailed transformation rules, see [Syntactic Normalization](#8.4).

---

## Subsection Navigation

For detailed documentation on each advanced capability:

- [Deobfuscation Pipeline](#8.1) — How Kong detects and removes obfuscation: control flow flattening, bogus control flow, string encryption, VM protection
- [Token Usage and Cost Tracking](#8.2) — Understanding LLM token consumption, cost estimation by model, and prompt caching
- [Batch Processing Optimization](#8.3) — How Kong batches function analysis to reduce LLM API calls and costs
- [Syntactic Normalization](#8.4) — Cleaning up Ghidra decompiler artifacts before LLM analysis

---

# Page: Deobfuscation Pipeline

# Deobfuscation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/deobfuscator.py](kong/agent/deobfuscator.py)
- [kong/ghidra/client.py](kong/ghidra/client.py)
- [kong/patterns/bogus_cf.md](kong/patterns/bogus_cf.md)
- [kong/patterns/cff.md](kong/patterns/cff.md)
- [kong/patterns/instruction_sub.md](kong/patterns/instruction_sub.md)
- [kong/patterns/string_encrypt.md](kong/patterns/string_encrypt.md)
- [kong/patterns/vmprotect.md](kong/patterns/vmprotect.md)
- [kong/symbolic/__init__.py](kong/symbolic/__init__.py)
- [kong/symbolic/dead_code.py](kong/symbolic/dead_code.py)
- [kong/symbolic/simplifier.py](kong/symbolic/simplifier.py)
- [tests/test_deobfuscator.py](tests/test_deobfuscator.py)
- [tests/test_llm_tools.py](tests/test_llm_tools.py)
- [tests/test_symbolic.py](tests/test_symbolic.py)

</details>



The Deobfuscation Pipeline is Kong's specialized system for detecting and removing obfuscation from binary decompiler output. When obfuscation techniques are identified in a function's decompilation, Kong runs an agentic deobfuscation pass using LLM-guided tool execution and symbolic analysis to simplify the code before performing final semantic analysis.

## Purpose and Scope

Obfuscation techniques deliberately make decompiled code difficult to understand by introducing artificial complexity. The deobfuscation pipeline addresses this by:

1.  **Heuristic Classification**: Identifying specific obfuscation patterns (CFF, Bogus CF, etc.) using regex-based heuristics [kong/agent/deobfuscator.py:74-93]().
2.  **Pattern Context Injection**: Loading specialized prompt fragments that guide the LLM on how to reverse specific techniques [kong/agent/deobfuscator.py:134-146]().
3.  **Symbolic Tool Access**: Providing the LLM with tools to simplify arithmetic, solve opaque predicates via Z3, and trace state machines [kong/llm/tools.py:10-36]().
4.  **Dead Code Elimination**: Rewriting the decompiled C source to remove unreachable branches proven false by symbolic analysis [kong/symbolic/dead_code.py:26-37]().

## Integration with Analysis Pipeline

The deobfuscation pipeline integrates into the `Analyzer` as an optional preprocessing step during Phase 2 (Analysis).

**Diagram: Deobfuscation Logic Flow**

```mermaid
flowchart TD
    Start["Analyzer.analyze()"] --> Context["Build AnalysisContext"]
    Context --> CheckDeob["Deobfuscator configured?"]
    
    CheckDeob -->|Yes| Classify["classify_obfuscation(decompilation)"]
    CheckDeob -->|No| Normal["Standard LLM Analysis"]
    
    Classify --> Found{"Techniques found?"}
    Found -->|Yes| DeobPass["Deobfuscator.deobfuscate()"]
    Found -->|No| Normal
    
    DeobPass --> ToolLoop["Agentic Tool Loop<br/>(LLM + ToolExecutor)"]
    ToolLoop --> Simplify["z3 Symbolic Simplification"]
    Simplify --> DCE["Dead Code Elimination"]
    
    DCE --> FinalResponse["LLMResponse (Cleaned)"]
    Normal --> FinalResponse
    
    FinalResponse --> Writeback["Ghidra Writeback"]
```
Sources: [kong/agent/analyzer.py:167-199](), [kong/agent/deobfuscator.py:168-187]()

## Obfuscation Detection Heuristics

Kong uses `classify_obfuscation` to detect patterns in the decompiled string before sending it to the LLM [kong/agent/deobfuscator.py:74]().

| Technique | Detection Logic | Code Entity |
| :--- | :--- | :--- |
| **Control Flow Flattening** | `while(1)` loop containing a `switch` with 4+ hex cases. | `_detect_cff` [kong/agent/deobfuscator.py:96-103]() |
| **Bogus Control Flow** | Multiple opaque predicate patterns (e.g., `(x*(x+1))%2`). | `_detect_bogus_cf` [kong/agent/deobfuscator.py:106-108]() |
| **Instruction Substitution** | Complex identities like `(~a & b) | (a & ~b)` for XOR. | `_detect_instruction_sub` [kong/agent/deobfuscator.py:111-113]() |
| **String Encryption** | XOR loops or high-density stack-string assignments. | `_detect_string_encrypt` [kong/agent/deobfuscator.py:116-119]() |
| **VM Protection** | Large dispatch switches (15+ cases) in long functions (>200 lines). | `_detect_vmprotect` [kong/agent/deobfuscator.py:122-131]() |

Sources: [kong/agent/deobfuscator.py:45-72]()

## Symbolic Toolset (`DEOBFUSCATION_TOOLS`)

The `Deobfuscator` provides the LLM with a `ToolExecutor` that interfaces with Ghidra and symbolic solvers [kong/agent/deobfuscator.py:179-186]().

### 1. Symbolic Simplification (`simplify_expression`)
Uses Z3 to parse C-style expressions into BitVectors and check for tautologies or contradictions [kong/symbolic/simplifier.py:32-42]().
*   **Opaque Predicate Detection**: If an expression like `(x ^ x) == 0` is passed, Z3 proves it is `ALWAYS_TRUE` [kong/symbolic/simplifier.py:78-84]().
*   **Arithmetic Reduction**: Reduces `(a ^ b) + 2 * (a & b)` to a canonical form representing `a + b` [kong/symbolic/simplifier.py:59-65]().

### 2. Dead Code Elimination (`eliminate_dead_code`)
Once a predicate is resolved as `ALWAYS_TRUE` or `ALWAYS_FALSE`, this tool rewrites the source text [kong/symbolic/dead_code.py:26-37]().
*   If `if (pred)` is `ALWAYS_TRUE`, the tool unwraps the "then" block and deletes the "else" [kong/symbolic/dead_code.py:74-75]().
*   If `ALWAYS_FALSE`, it deletes the "then" block and keeps the "else" [kong/symbolic/dead_code.py:77-78]().

### 3. State Machine Tracing (`trace_state_machine`)
Used for Control Flow Flattening. It extracts state transitions from the CFG by analyzing P-code `COPY` operations to the state variable [kong/symbolic/state_machine.py:27-28]().

Sources: [kong/llm/tools.py:10-36](), [tests/test_llm_tools.py:18-36]()

## Agentic Deobfuscation Flow

When `Deobfuscator.deobfuscate` is called, it triggers a multi-turn conversation between the LLM and the `ToolExecutor` [kong/agent/deobfuscator.py:168-187]().

**Diagram: Tool Execution Architecture**

```mermaid
classDiagram
    class Deobfuscator {
        +client: GhidraClient
        +llm: LLMClient
        +deobfuscate(context, techniques)
    }
    class ToolExecutor {
        +client: GhidraClient
        +call_count: int
        +execute(name, args)
    }
    class Simplifier {
        +simplify_expression(expr)
    }
    class DeadCode {
        +eliminate_dead_code(source, predicates)
    }
    class StateMachine {
        +trace_state_machine_from_cfg(cfg, pcode)
    }

    Deobfuscator --> ToolExecutor : initializes
    ToolExecutor --> Simplifier : uses z3
    ToolExecutor --> DeadCode : rewrites C
    ToolExecutor --> StateMachine : analyzes P-code
    ToolExecutor --> GhidraClient : fetches CFG/Pcode
```
Sources: [kong/agent/deobfuscator.py:149-166](), [kong/llm/tools.py:38-45](), [kong/symbolic/simplifier.py:32](), [kong/symbolic/dead_code.py:26]()

## Recovery Strategies by Technique

### Control Flow Flattening (CFF)
1.  **Identify** the state variable (e.g., `iVar1`).
2.  **Trace** transitions using `trace_state_machine` to build a state graph [kong/patterns/cff.md:102-104]().
3.  **Reconstruct** structured `if/else` and `while` loops from the graph [kong/patterns/cff.md:105-108]().

### Bogus Control Flow (BCF)
1.  **Scan** branch conditions.
2.  **Resolve** predicates using `simplify_expression` [kong/patterns/bogus_cf.md:81-82]().
3.  **Prune** unreachable branches using `eliminate_dead_code` [kong/patterns/bogus_cf.md:83-86]().

### Instruction Substitution
1.  **Extract** complex arithmetic.
2.  **Canonicalize** via Z3 to find the simplest equivalent operation (e.g., replacing `~a + 1` with `-a`) [kong/patterns/instruction_sub.md:80-82]().

### VM Protection
1.  **Detect** dispatcher loop and `VIP` (Virtual Instruction Pointer) [kong/patterns/vmprotect.md:9-12]().
2.  **Identify** handler table and virtual opcodes [kong/patterns/vmprotect.md:39-41]().
3.  *Note: Full lifting of VM bytecode is currently out of scope for Kong MVP [kong/patterns/vmprotect.md:37-38]().*

Sources: [kong/patterns/cff.md:99-110](), [kong/patterns/bogus_cf.md:79-89](), [kong/patterns/instruction_sub.md:78-85](), [kong/patterns/vmprotect.md:44-50]()

---

# Page: Token Usage and Cost Tracking

# Token Usage and Cost Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/__init__.py](kong/agent/__init__.py)
- [kong/llm/__init__.py](kong/llm/__init__.py)
- [kong/llm/client.py](kong/llm/client.py)
- [kong/llm/limits.py](kong/llm/limits.py)
- [kong/llm/usage.py](kong/llm/usage.py)
- [tests/test_llm_client.py](tests/test_llm_client.py)

</details>



This document explains how Kong tracks LLM token consumption and estimates costs across analysis runs. Token tracking is implemented through the `TokenUsage` and `ModelTokenUsage` classes, which accumulate metrics for all API calls and calculate costs based on per-model pricing.

For information about the LLM integration architecture, see [LLM Integration](4.3). For batch processing strategies that reduce token usage, see [Batch Processing Optimization](8.3).

---

## Purpose and Scope

Kong performs extensive LLM API calls during binary analysis. The token usage tracking system provides:

1.  **Real-time cost monitoring** during analysis runs.
2.  **Per-model usage breakdown** when multiple models (e.g., Claude Opus for complex logic and Haiku for batching) are used.
3.  **Prompt caching metrics** showing cache hit rates and savings.
4.  **Rate limiting and context window management** to prevent API errors.

All token tracking occurs transparently within the `AnthropicClient` and `OpenAIClient` classes. Every API call automatically records input tokens, output tokens, cache creation tokens, and cache read tokens.

---

## Token Categories and Pricing

Kong tracks four distinct token categories, each with different pricing implications. The system uses a `PricingTier` dataclass to store rates per million tokens.

| Token Type | Description | Cost Multiplier | Tracked In |
| :--- | :--- | :--- | :--- |
| **Input Tokens** | Tokens in user prompts sent to the LLM | 1.0× base rate | `input_tokens` |
| **Output Tokens** | Tokens generated by the LLM | ~5× base rate | `output_tokens` |
| **Cache Creation Tokens** | Input tokens written to prompt cache (Anthropic) | 1.25× base rate | `cache_creation_tokens` |
| **Cache Read Tokens** | Input tokens read from prompt cache | 0.1× - 0.5× base rate | `cache_read_tokens` |

The `PRICING_REGISTRY` contains hardcoded rates for supported models like `claude-opus-4-6`, `claude-sonnet-4-6`, and `gpt-4o`.

**Sources:** [kong/llm/usage.py:10-38](), [kong/llm/client.py:183-191]()

---

## Data Structure Architecture

The following diagram bridges the high-level usage concepts to the specific Python entities responsible for tracking.

```mermaid
classDiagram
    class ModelTokenUsage {
        +int input_tokens
        +int output_tokens
        +int cache_creation_tokens
        +int cache_read_tokens
        +int calls
        +cost_usd(model: str) float
    }
    
    class TokenUsage {
        +dict~str, ModelTokenUsage~ by_model
        +_get(model: str) ModelTokenUsage
        +input_tokens int
        +output_tokens int
        +total_tokens int
        +calls int
        +total_cost_usd float
    }
    
    class AnthropicClient {
        +TokenUsage usage
        +str model
        +_record_usage(message, model)
        +total_cost_usd float
    }
    
    class ModelLimits {
        +int max_prompt_chars
        +int max_chunk_functions
        +int max_output_tokens
    }
    
    TokenUsage "1" --o "0..*" ModelTokenUsage : "stores per-model stats"
    AnthropicClient "1" --* "1" TokenUsage : "updates during API calls"
    ModelLimits "1" -- "1" AnthropicClient : "governs batch sizes"
    
    note for ModelTokenUsage "kong/llm/usage.py"
    note for TokenUsage "kong/llm/usage.py"
    note for ModelLimits "kong/llm/limits.py"
```

### ModelTokenUsage
The `ModelTokenUsage` class tracks token consumption for a single model identifier. It provides the `cost_usd()` method which looks up the `PricingTier` from the registry to calculate the dollar amount.

**Sources:** [kong/llm/usage.py:55-70]()

### TokenUsage
The `TokenUsage` class is the primary container for all usage metrics. It maintains a mapping of model names to `ModelTokenUsage` objects. It provides aggregate properties like `total_cost_usd` which sums costs across all models used during the session.

**Sources:** [kong/llm/usage.py:73-100]()

---

## Rate Limiting and Model Limits

To ensure stability during high-concurrency analysis, Kong implements a `RateLimiter` and model-specific constraints.

### RateLimiter
The `RateLimiter` class in `kong/llm/limits.py` uses a token-bucket style approach to manage Requests-Per-Minute (RPM) and Tokens-Per-Minute (TPM).
*   **`wait_if_needed(estimated_tokens)`**: Blocks the thread if making a request would exceed configured limits.
*   **`record_request(tokens_used)`**: Updates the internal logs after a successful API response.

### ModelLimits
Different models have different context windows and performance characteristics. `ModelLimits` defines:
*   `max_prompt_chars`: Safe upper bound on prompt length.
*   `max_chunk_functions`: Caps how many functions are analyzed in one batch (e.g., 120 for Claude, 80 for GPT-4o).

**Sources:** [kong/llm/limits.py:10-46](), [kong/llm/limits.py:54-114]()

---

## Implementation Flow: Usage Recording

The sequence below illustrates how token metadata from an Anthropic API response is ingested into the tracking system.

```mermaid
sequenceDiagram
    participant Analyzer as "kong.agent.analyzer.Analyzer"
    participant Client as "kong.llm.client.AnthropicClient"
    participant API as "Anthropic SDK / API"
    participant Usage as "kong.llm.usage.TokenUsage"
    participant MU as "kong.llm.usage.ModelTokenUsage"
    
    Analyzer->>Client: analyze_function(prompt)
    Client->>API: messages.create(system, messages)
    API-->>Client: Message(usage=UsageMetadata)
    
    Client->>Client: _record_usage(message, model)
    Client->>Usage: _get(model)
    Usage-->>Client: MU Instance
    
    Client->>MU: Increment input_tokens, output_tokens
    Client->>MU: Increment cache_creation_tokens, cache_read_tokens
    Client->>MU: Increment calls
    
    Client-->>Analyzer: LLMResponse(input_tokens, output_tokens)
```

### Automatic Attribution
Every call to `analyze_function`, `analyze_function_batch`, or `analyze_with_tools` invokes `_record_usage()`. This method extracts the `usage` object from the API response and updates the internal `TokenUsage` state.

**Sources:** [kong/llm/client.py:68](), [kong/llm/client.py:93](), [kong/llm/client.py:140](), [kong/llm/client.py:183-202]()

---

## Prompt Caching Mechanics

Kong leverages Anthropic's ephemeral prompt caching to reduce costs by up to 90% for repeated context.

1.  **Cache Control**: In `AnthropicClient`, the `system` prompt (which includes the `SYSTEM_PROMPT` and `OUTPUT_SCHEMA`) is wrapped in a list containing `cache_control: {"type": "ephemeral"}`.
2.  **Tracking**: The `ModelTokenUsage` specifically tracks `cache_creation_tokens` (billed at 1.25x) and `cache_read_tokens` (billed at 0.1x).
3.  **Efficiency**: Since the system prompt and schema are identical across hundreds of function analysis calls, only the first call pays the creation fee; all subsequent calls in the session read from the cache.

**Sources:** [kong/llm/client.py:54-58](), [kong/llm/client.py:116-120](), [kong/llm/usage.py:27-30]()

---

## Cost Calculation Formula

The total cost is calculated by the `ModelTokenUsage.cost_usd` method using the following logic:

```python
cost = (input_tokens / 1M * input_rate) +
       (output_tokens / 1M * output_rate) +
       (cache_creation / 1M * cache_write_rate) +
       (cache_read / 1M * cache_read_rate)
```

If a model is not found in the `PRICING_REGISTRY`, it defaults to a standard tier (Input: $3.0/M, Output: $15.0/M).

**Sources:** [kong/llm/usage.py:23-25](), [kong/llm/usage.py:63-70]()

---

# Page: Batch Processing Optimization

# Batch Processing Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/__init__.py](kong/agent/__init__.py)
- [kong/agent/analyzer.py](kong/agent/analyzer.py)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/llm/__init__.py](kong/llm/__init__.py)
- [kong/llm/limits.py](kong/llm/limits.py)
- [tests/test_agent_analyzer.py](tests/test_agent_analyzer.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)

</details>



## Purpose and Scope

This document describes Kong's batch processing optimization system, which groups multiple function analyses into single LLM API calls to reduce costs and improve throughput. The system intelligently splits functions into chunks based on prompt size constraints, executes batch analyses, and distributes responses back to individual functions.

For information about LLM token usage tracking, see [8.2 Token Usage and Cost Tracking](). For details on the analysis phase itself, see [5.2 Phase 2: Analysis]().

---

## Why Batch Processing?

Kong's batch processing addresses three critical performance concerns:

| Problem | Solution | Impact |
|---------|----------|---------|
| **High API costs** | Multiple functions per API call | ~10-100x cost reduction |
| **Network latency** | Fewer round-trips to LLM service | Faster analysis completion |
| **Context sharing** | LLM sees multiple functions together | Better cross-function understanding |

Individual function analysis would require one API call per function. For a binary with 500 functions, this would mean 500 separate LLM invocations. Batch processing reduces this to ~5-20 chunks, depending on function complexity.

**Sources:** [kong/agent/supervisor.py:207-299]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Input: Work Queue"
        AllItems["WorkQueue<br/>from BFS traversal"]
    end
    
    subgraph "Classification Phase"
        AllItems --> Classify["classify_obfuscation()"]
        Classify --> TrivialCheck["Check FunctionClassification"]
        TrivialCheck -->|"TRIVIAL"| SkipList["Skipped Functions"]
        TrivialCheck -->|"obfuscated"| Sequential["Sequential Items"]
        TrivialCheck -->|"clean"| BatchPool["Batchable Items"]
    end
    
    subgraph "Batch Processing Pipeline"
        BatchPool --> Normalize["normalize()<br/>Clean Ghidra artifacts"]
        Normalize --> Sort["Sort by<br/>decompilation length"]
        Sort --> Split["_split_into_chunks()<br/>Enforce ModelLimits"]
        Split --> Chunks["Chunk List"]
        Chunks --> AnalyzeLoop["_analyze_chunks()"]
        AnalyzeLoop --> BuildPrompt["_build_chunk_prompt()"]
        BuildPrompt --> LLMCall["llm_client.analyze_function_batch()"]
        LLMCall --> ParseBatch["parse_llm_json_batch()"]
        ParseBatch --> Distribute["Distribute LLMResponse<br/>by address matching"]
        Distribute --> Writeback["_write_back()<br/>per function"]
    end
    
    subgraph "Sequential Processing Fallback"
        Sequential --> SeqLoop["Per-function loop"]
        SeqLoop --> Deobfuscate["_analyze_function_sequential()"]
        Deobfuscate --> SeqResult["FunctionResult"]
    end
    
    SkipList --> Results["results: dict[int, FunctionResult]"]
    Writeback --> Results
    SeqResult --> Results
```

**Diagram: Batch Processing Flow**

The system performs three-way classification:
1. **Trivial functions**: Immediately marked as skipped in `FunctionResult` [kong/agent/supervisor.py:234-245]().
2. **Obfuscated functions**: Analyzed sequentially with deobfuscation tools via `_analyze_function_sequential` [kong/agent/supervisor.py:494-523]().
3. **Clean functions**: Batched together for efficient processing via `_analyze_chunks` [kong/agent/supervisor.py:340-459]().

**Sources:** [kong/agent/supervisor.py:207-259](), [kong/agent/supervisor.py:340-459]()

---

## Batch Preparation Phase

### Function Classification

```mermaid
flowchart TD
    Start["WorkItem from queue"] --> GetDecomp["_get_decompilation()"]
    GetDecomp --> ClassifyObf["classify_obfuscation(decompilation)"]
    ClassifyObf -->|"techniques detected"| AddSeq["sequential_items.append()"]
    ClassifyObf -->|"no obfuscation"| Normalize["normalize(decompilation)"]
    Normalize --> AddChunk["chunk_items.append((item, decomp))"]
    
    AddSeq --> SeqPath["Sequential Analysis Path"]
    AddChunk --> ChunkPath["Batch Analysis Path"]
```

**Diagram: Function Classification Decision Tree**

Each function is evaluated for obfuscation techniques (control flow flattening, bogus control flow, etc.) using `classify_obfuscation` [kong/agent/deobfuscator.py:14-14](). Obfuscated functions require tool-assisted analysis and cannot be batched [kong/agent/supervisor.py:247-254]().

**Sources:** [kong/agent/supervisor.py:247-254](), [kong/agent/analyzer.py:179-179]()

### Sorting Strategy

Before chunking, batchable functions are sorted by decompilation length (ascending):

```python
# [kong/agent/supervisor.py:349-349]()
items.sort(key=lambda x: len(x[1]))
```

This ensures smaller functions are grouped together, maximizing the number of functions per chunk and improving prompt efficiency.

**Sources:** [kong/agent/supervisor.py:349]()

---

## Chunk Size Calculation

### Size Constraints

Kong enforces limits defined in `ModelLimits` when building chunks [kong/llm/limits.py:11-24]():

| Constraint | Value (Default) | Rationale |
|------------|-------|-----------|
| `max_prompt_chars` | 400,000 | Anthropic/OpenAI model context limits |
| `max_chunk_functions` | 120 | Prevent LLM confusion with too many tasks |
| `max_output_tokens` | 16,384 | Ensure sufficient space for JSON array output |

**Sources:** [kong/llm/limits.py:26-30](), [kong/agent/supervisor.py:301-305]()

### Dynamic Chunking Algorithm

```mermaid
flowchart TD
    Start["Input: items<br/>(WorkItem, decompilation) pairs"] --> GetLimits["get_model_limits(model)"]
    GetLimits --> CalcOverhead["Build overhead prompt:<br/>binary info + known functions"]
    CalcOverhead --> CalcAvail["available = limits.max_prompt_chars - overhead_len"]
    CalcAvail --> InitChunk["current_chunk = []<br/>current_chars = 0"]
    InitChunk --> Loop{"More items?"}
    
    Loop -->|"yes"| BuildEntry["Build function entry:<br/>address, name, decompilation<br/>in markdown format"]
    BuildEntry --> CheckFit{"current_chars + entry_len > available<br/>OR<br/>len(current_chunk) >= limits.max_chunk_functions?"}
    
    CheckFit -->|"yes, full"| SaveChunk["chunks.append(current_chunk)<br/>current_chunk = []<br/>current_chars = 0"]
    SaveChunk --> AddItem["current_chunk.append((item, decomp))<br/>current_chars += entry_len"]
    
    CheckFit -->|"no, space available"| AddItem
    AddItem --> Loop
    
    Loop -->|"no"| SaveLast{"current_chunk not empty?"}
    SaveLast -->|"yes"| SaveFinal["chunks.append(current_chunk)"]
    SaveLast -->|"no"| Done["Return chunks"]
    SaveFinal --> Done
```

**Diagram: Chunk Building Algorithm**

The algorithm `_split_into_chunks` [kong/agent/supervisor.py:301-338]() measures the **actual prompt size** by building the prompt structure and counting characters. This accounts for formatting overhead (markdown fences, headers, addresses).

**Sources:** [kong/agent/supervisor.py:301-338](), [kong/llm/limits.py:49-51]()

---

## Batch Execution

### Prompt Construction

The `_build_chunk_prompt` method [kong/agent/supervisor.py:461-492]() assembles a structured prompt that:
1. Provides `BinaryInfo` context once.
2. Lists `known_functions` for cross-referencing.
3. Includes each function's decompilation in markdown code blocks labeled by address.

**Sources:** [kong/agent/supervisor.py:461-492]()

### Batch API Call

The `Supervisor` calls `analyze_function_batch` on the `LLMClient` [kong/agent/supervisor.py:387-389](). This protocol method is implemented by specific providers (e.g., Anthropic, OpenAI) to handle the multi-function request [kong/agent/analyzer.py:81-81]().

**Sources:** [kong/agent/supervisor.py:387-389](), [kong/agent/analyzer.py:81-81]()

---

## Response Parsing and Distribution

### Response Format

The LLM returns a JSON array where each entry corresponds to one analyzed function. Kong uses `json_repair` to handle malformed LLM outputs [kong/agent/analyzer.py:15-15]().

```json
[
  {
    "address": "0x00401234",
    "name": "parse_config",
    "signature": "int parse_config(char *filename, Config *cfg)",
    "confidence": 85,
    "classification": "io",
    "comments": "Reads configuration from file",
    "reasoning": "...",
    "struct_proposals": [...]
  }
]
```

**Sources:** [kong/agent/analyzer.py:489-520]()

### Address-Based Distribution

```mermaid
flowchart TD
    Responses["List of LLMResponse objects"] --> BuildMap["Build address map:<br/>by_addr = {r.address: r}"]
    BuildMap --> IterateChunk{"For each (item, decomp)<br/>in chunk"}
    
    IterateChunk --> LookupAddr["response = by_addr.get(func.address)"]
    LookupAddr --> CheckMatch{"response exists<br/>AND response.name?"}
    
    CheckMatch -->|"yes"| WriteBack["analyzer._write_back()<br/>Rename, set signature, add comments"]
    WriteBack --> CreateSuccess["Create FunctionResult<br/>with analysis data"]
    CreateSuccess --> Record["_record_analysis_result()"]
    
    CheckMatch -->|"no"| CreateError["Create FunctionResult<br/>with error: 'No matching response'"]
    CreateError --> EmitError["Emit FUNCTION_ERROR event"]
    EmitError --> Record
    
    Record --> IterateChunk
```

**Diagram: Response Distribution Flow**

The `_analyze_chunks` method [kong/agent/supervisor.py:408-458]() matches `LLMResponse` objects to `WorkItem` addresses. If a match is found, `Analyzer._write_back` [kong/agent/analyzer.py:254-282]() applies the changes to Ghidra.

**Sources:** [kong/agent/supervisor.py:408-458](), [kong/agent/analyzer.py:254-282]()

---

## Obfuscation Handling (Sequential Fallback)

Obfuscated functions require iterative tool calls via `Deobfuscator` [kong/agent/deobfuscator.py:31-31](), which makes batching infeasible.

```mermaid
graph TB
    SeqItem["Sequential Item<br/>(obfuscated function)"] --> EmitStart["Emit FUNCTION_START event"]
    EmitStart --> Analyze["_analyze_function_sequential()"]
    
    subgraph "Deobfuscation Pipeline"
        Analyze --> CreateDeobf["Create Deobfuscator instance"]
        CreateDeobf --> CreateAnalyzer["Create Analyzer with deobfuscator"]
        CreateAnalyzer --> AnalyzeCall["analyzer.analyze()<br/>with deobfuscator enabled"]
    end
    
    AnalyzeCall --> Result["FunctionResult<br/>with techniques and tool calls"]
    Result --> Record["_record_analysis_result()"]
```

**Diagram: Sequential Processing Pipeline**

**Sources:** [kong/agent/supervisor.py:494-523](), [kong/agent/analyzer.py:179-188]()

---

## Cost and Performance Implications

### API Call Reduction

Example analysis of a medium-sized binary (500 functions):

| Approach | API Calls | Estimated Cost | Duration |
|----------|-----------|----------------|------------|
| **Sequential** | 500 | $50.00 | 50 minutes |
| **Batched (120/call)** | 5 | $3.50 | 4 minutes |

### Chunk Size vs. Success Rate

Kong uses `max_chunk_functions = 120` as an empirically determined sweet spot [kong/llm/limits.py:28-28](). The length-based sorting helps maintain quality by grouping similar-complexity functions [kong/agent/supervisor.py:349-349]().

---

## Event Emission During Batch Processing

Kong emits granular events throughout batch processing to ensure UI responsiveness:

1. `EVENT_TYPE.FUNCTION_START`: Emitted for every function in a chunk before the API call [kong/agent/supervisor.py:356-372]().
2. `EVENT_TYPE.FUNCTION_COMPLETE`: Emitted as each response is processed and written back [kong/agent/supervisor.py:446-451]().
3. `EVENT_TYPE.FUNCTION_ERROR`: Emitted if the LLM fails to return a result for a specific address in the batch [kong/agent/supervisor.py:431-438]().

**Sources:** [kong/agent/supervisor.py:356-451]()

---

## Configuration and Tuning

Batch parameters are controlled via `ModelLimits` in `kong/llm/limits.py`.

| Constant | File | Purpose |
|----------|----------|---------|
| `max_prompt_chars` | [kong/llm/limits.py:21]() | Prevents context window overflow |
| `max_chunk_functions` | [kong/llm/limits.py:22]() | Limits LLM attention span per call |
| `max_output_tokens` | [kong/llm/limits.py:23]() | Reserves space for the large JSON response |

**Sources:** [kong/llm/limits.py:11-46]()

---

# Page: Syntactic Normalization

# Syntactic Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/agent/analyzer.py](kong/agent/analyzer.py)
- [kong/normalizer/__init__.py](kong/normalizer/__init__.py)
- [kong/normalizer/syntactic.py](kong/normalizer/syntactic.py)
- [tests/test_agent_analyzer.py](tests/test_agent_analyzer.py)
- [tests/test_normalizer.py](tests/test_normalizer.py)

</details>



**Purpose**: Syntactic normalization is the process of cleaning up Ghidra decompiler artifacts before presenting decompiled code to the LLM for analysis. This preprocessing step removes syntactically valid but semantically confusing constructs that the Ghidra decompiler generates, improving LLM comprehension and reducing hallucinations.

**Scope**: This document covers the normalization transformations applied to decompiled C code retrieved from Ghidra before it is included in LLM prompts. For information about semantic refinement across functions, see [Semantic Synthesis [5.4]](). For deobfuscation of deliberately obfuscated code, see [Deobfuscation Pipeline [8.1]]().

---

## Overview

Ghidra's decompiler produces syntactically valid C code that accurately represents the assembly semantics, but it often includes artifacts that are unfamiliar or confusing to LLMs trained primarily on human-written code. These artifacts include:

- **Undefined types**: `undefined4`, `undefined8`, etc., instead of standard C types like `int` or `long`.
- **Awkward arithmetic**: Expressions like `x + -5` instead of the more natural `x - 5`.
- **Compiler optimizations artifacts**: Explicitly represented modulo operations using division and multiplication.
- **Redundant assignments**: Dead null assignments inside conditional blocks.

The `normalize()` function in [kong/normalizer/syntactic.py:6-13]() transforms these artifacts into conventional C idioms, making the code more accessible to the LLM without changing its semantic meaning.

**Sources**: [kong/normalizer/syntactic.py:6-13](), [kong/agent/analyzer.py:219]()

---

## Normalization in the Analysis Pipeline

Syntactic normalization occurs immediately after retrieving decompilation from Ghidra and before any context is assembled for the LLM. The transformation is applied to:

1. **Target function decompilation**: The primary function being analyzed [kong/agent/analyzer.py:219]().
2. **Caller snippets**: Code from functions that call the target [kong/agent/analyzer.py:254]().
3. **Callee snippets**: Code from functions called by the target [kong/agent/analyzer.py:254]().

### Pipeline Data Flow

The following diagram illustrates how the `Analyzer` class coordinates with the `normalize` function to prepare the `AnalysisContext`.

```mermaid
flowchart TD
    subgraph GhidraRetrieval["Ghidra Decompilation Retrieval"]
        GetDecomp["GhidraClient.get_decompilation(addr)"]
        RawDecomp["Raw Decompilation\nundefined4 counter;\ncounter = counter + -1;"]
    end
    
    subgraph Normalization["Syntactic Normalization [kong/normalizer/syntactic.py]"]
        NormalizeFunc["normalize()"]
        CleanArith["_clean_negative_literals()"]
        RecoverMod["_recover_modulo()"]
        InferTypes["_infer_undefined_types()"]
        RemoveDead["_remove_dead_null_assignments()"]
        
        NormalizeFunc --> CleanArith
        CleanArith --> RecoverMod
        RecoverMod --> InferTypes
        InferTypes --> RemoveDead
    end
    
    subgraph ContextAssembly["Context Assembly [kong/agent/analyzer.py]"]
        BuildContext["Analyzer._build_context()"]
        AnalysisContext["AnalysisContext\nwith normalized code"]
    end
    
    GetDecomp --> RawDecomp
    RawDecomp --> NormalizeFunc
    RemoveDead --> CleanedDecomp["Cleaned Decompilation"]
    CleanedDecomp --> BuildContext
    BuildContext --> AnalysisContext
```

**Sources**: [kong/agent/analyzer.py:208-223](), [kong/normalizer/syntactic.py:6-13]()

---

## Normalization Transformations

The `normalize()` function executes a sequence of regex-based and pattern-matching passes to clean the code.

### 1. Arithmetic Normalization
Ghidra's decompiler often produces expressions like `x + -5` where a more natural representation would be `x - 5`. The `_clean_negative_literals` function uses regex to collapse these additions of negative constants.

| Artifact Pattern | Normalized Form | Rationale |
|-----------------|----------------|-----------|
| `x + -5` | `x - 5` | Converts awkward addition of negative to natural subtraction |
| `*local_8 + -0x54` | `*local_8 - 0x54` | Handles hexadecimal constants [tests/test_normalizer.py:12-13]() |

**Sources**: [kong/normalizer/syntactic.py:16-17](), [tests/test_normalizer.py:8-30]()

### 2. Modulo Recovery
Optimizing compilers often replace modulo operations with a combination of division and multiplication (e.g., `x - (x / 5) * 5`). Ghidra decompiles these literally. The `_recover_modulo` function detects these patterns and restores the `%` operator.

- **Standard Form**: `x - (x / 5) * 5` → `x % 5` [tests/test_normalizer.py:32-33]()
- **Negative Multiplier Form**: `x + (x / 10) * -10` → `x % 10` [tests/test_normalizer.py:35-36]()
- **Cast Wrapped**: `(char)(expr) + (char)((expr) / N) * -N` → `(char)((expr) % N)` [kong/normalizer/syntactic.py:74-120]()

**Sources**: [kong/normalizer/syntactic.py:20-71](), [kong/normalizer/syntactic.py:74-120]()

### 3. Type Inference
Kong attempts to upgrade `undefined4` and `undefined8` types to standard C types based on usage patterns.

| Inferred Type | Pattern Detected | Code Logic |
|---------------|------------------|------------|
| `int` | Loop counters (e.g., `for(i=0; i<n; i++)`) | `_is_loop_counter` [kong/normalizer/syntactic.py:146-152]() |
| `int` | Accumulators (e.g., `sum = 0; sum += x;`) | `_is_accumulator` [kong/normalizer/syntactic.py:155-160]() |
| `long` | Pointer-like usage (e.g., `ptr == NULL`, `* (int *)ptr`) | `_is_pointer_like` [kong/normalizer/syntactic.py:163-168]() |

**Sources**: [kong/normalizer/syntactic.py:123-143](), [tests/test_normalizer.py:66-118]()

### 4. Dead Null Assignment Removal
Ghidra occasionally generates redundant assignments inside null-check blocks, such as:
```c
if (ptr == (char *)0x0) {
    ptr = (char *)0x0; // Redundant
}
```
The `_remove_dead_null_assignments` function identifies and strips these assignments while preserving other logic in the block.

**Sources**: [kong/normalizer/syntactic.py:171-187](), [tests/test_normalizer.py:120-142]()

---

## Integration in Analyzer

The `Analyzer` class applies normalization during the context assembly phase. This ensures that the LLM never sees raw Ghidra artifacts in the prompt.

```mermaid
sequenceDiagram
    participant A as "Analyzer"
    participant G as "GhidraClient"
    participant N as "normalize()"
    
    A->>G: get_decompilation(0x1000)
    G-->>A: "undefined4 i; for(i=0; i<10; i++) { x = x + -1; }"
    A->>N: normalize(raw_code)
    Note over N: _clean_negative_literals<br/>_infer_undefined_types
    N-->>A: "int i; for(i=0; i<10; i++) { x = x - 1; }"
    Note over A: Prompt now contains clean C code
```

**Sources**: [kong/agent/analyzer.py:219](), [kong/agent/analyzer.py:254]()

---

## Impact on LLM Analysis

Syntactic normalization provides several technical benefits:

1. **Reduced Token Confusion**: LLMs are trained on human code; `undefined4` is a low-probability token compared to `int`, potentially leading to lower confidence in reasoning.
2. **Improved Logic Recognition**: Recovering `%` (modulo) allows the LLM to identify standard algorithms (like ROT13 or hashing) that are obscured by Ghidra's expanded arithmetic [tests/test_normalizer.py:59-64]().
3. **Consistency**: By normalizing caller and callee snippets [kong/agent/analyzer.py:254](), the entire context presented to the LLM uses a unified set of type and arithmetic conventions.

**Sources**: [tests/test_normalizer.py:144-167](), [kong/agent/analyzer.py:208-234]()

---

# Page: Example: liblzma Backdoor Analysis

# Example: liblzma Backdoor Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARKS.md](BENCHMARKS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [kong_output_liblzma/liblzma_analysis.json](kong_output_liblzma/liblzma_analysis.json)
- [kong_output_liblzma/liblzma_decompiled.c](kong_output_liblzma/liblzma_decompiled.c)

</details>



This page demonstrates Kong's capabilities through a complete analysis of the infamous liblzma backdoor (CVE-2024-3094), a sophisticated supply chain attack discovered in the XZ Utils compression library in March 2024. This real-world example illustrates how Kong handles obfuscated, malicious binaries with complex control flow and anti-analysis techniques.

The analysis results referenced in this document are based on the backdoored `liblzma.so.5.4.1` from XZ Utils 5.6.1. For general information about Kong's analysis pipeline, see [Five-Phase Pipeline](#3.2).

## Overview of the liblzma Backdoor

In March 2024, the discovery of a malicious maintainer embedding a backdoor into XZ Utils revealed one of the most sophisticated supply chain attacks in history. The backdoored `liblzma.so.5.4.1` hijacked OpenSSH's RSA signature verification to execute arbitrary commands. The malicious functions were hand-written to blend in with legitimate compression code, featuring no symbols, no obvious strings, and no exports. [BENCHMARKS.md:3-7]()

**Binary Characteristics**

| Property | Value |
|----------|-------|
| Architecture | x86-64 |
| SHA-256 | 9acd9fe4c12438db133a512eda0aaf6534daa18a8db6b002b214f48b73fb16ee |
| Format | ELF 64-bit LSB shared object, stripped |
| Functions | 558 enumerated (396 queued) |
| Analysis Time | 15 minutes |
| Analysis Cost | $6.63 (using Claude Opus) |

Sources: [BENCHMARKS.md:9-56](), [kong_output_liblzma/liblzma_analysis.json:1-3]()

## Analysis Workflow

Kong's analysis of the liblzma backdoor followed the standard five-phase pipeline orchestrated by the Supervisor. [README.md:72-114]()

```mermaid
graph TB
    Binary["liblzma.so.5.4.1<br/>Stripped Binary<br/>558 functions"]
    
    subgraph "Phase 1: Triage"
        Enumerate["Function Enumeration<br/>558 functions discovered"]
        CallGraph["Call Graph Construction<br/>Build dependency order"]
        Signatures["Signature Matching<br/>Identify stdlib/crypto<br/>Skip known code"]
    end
    
    subgraph "Phase 2: Analysis"
        Queue["Work Queue (BFS)<br/>Bottom-up processing<br/>396 functions to analyze"]
        ContextBuild["Context Building<br/>Decompilation + callees<br/>+ strings + xrefs"]
        ObfDetect["Obfuscation Detection<br/>Flagged potential CFF"]
        LLMAnalysis["LLM Analysis<br/>Name + type recovery"]
        Writeback["Ghidra Writeback<br/>Update symbols immediately"]
    end
    
    subgraph "Phase 3-4: Cleanup & Synthesis"
        UnifyStructs["Struct Unification<br/>Synthesize definitions"]
        NameRefine["Name Refinement<br/>Cross-function consistency"]
    end
    
    subgraph "Phase 5: Export"
        GenJSON["analysis.json<br/>Function metadata"]
        GenSource["decompiled.c<br/>Annotated source"]
    end
    
    Binary --> Enumerate
    Enumerate --> CallGraph
    CallGraph --> Signatures
    
    Signatures --> Queue
    Queue --> ContextBuild
    ContextBuild --> ObfDetect
    ObfDetect --> LLMAnalysis
    LLMAnalysis --> Writeback
    Writeback --> UnifyStructs
    
    UnifyStructs --> NameRefine
    NameRefine --> GenJSON
    GenJSON --> GenSource
```

Sources: [README.md:72-114](), [BENCHMARKS.md:9-16]()

## Backdoor Kill Chain Reconstruction

Kong independently identified the core backdoor functions and reconstructed the attack chain with no prior knowledge of the CVE. [BENCHMARKS.md:18-21]()

### Key Malicious Functions Recovered

| Recovered Function Name | Confidence | Role in Attack |
|-------------------------|------------|----------------|
| `init_rsa_public_decrypt` | 95% | Parses ELF dynamic symbols to locate `RSA_public_decrypt` |
| `function_hook_replace` | 90% | Overwrites GOT entry, handles memory protection swaps |
| `rsa_public_decrypt_wrapper` | 95% | The Hook: Intercepts RSA verification, checks for magic value |
| `initialize_cipher_context` | 92% | Sets up ChaCha20 state (256-bit key, 96-bit nonce) |
| `chacha20_encrypt` | 95% | Decrypts shellcode embedded in RSA signature data |

Sources: [BENCHMARKS.md:22-29]()

### Analysis of `rsa_public_decrypt_wrapper`
Kong's reasoning for the hook function was remarkably precise:
> *"XZ backdoor: intercepts RSA_public_decrypt. When running as root and magic matches, decrypts and executes shellcode via ChaCha20."* [BENCHMARKS.md:30-32]()

## Legitimate Code Recovery

Beyond the implant, Kong correctly recovered the breadth of `liblzma` functionality, which served as the "camouflage" for the backdoor. [BENCHMARKS.md:36-38]()

*   **Compression Engines**: LZMA/LZMA2 encoders/decoders, match finders, and range coders.
*   **Integrity Checks**: CRC32/CRC64 (including CLMUL-accelerated versions) and SHA-256.
*   **Filters**: Branch-Call-Jump (BCJ) filters for x86, ARM64, and RISC-V.
*   **False Positive Handling**: Five functions were flagged for potential control-flow flattening but correctly identified as legitimate state resumption machines inherent to the streaming API. [BENCHMARKS.md:40-41]()

## Analysis Statistics

Kong analyzed the binary with high efficiency, demonstrating the power of the bottom-up, context-aware approach. [BENCHMARKS.md:9-16]()

| Metric | Value |
|--------|-------|
| Total Functions Queued | 396 |
| Functions Successfully Analyzed | 355 |
| High Confidence (>=80%) | 308 (87%) |
| Medium Confidence (60-79%) | 33 (9%) |
| Low Confidence (<60%) | 14 (4%) |
| Total Cost | $6.63 |
| Duration | 15 minutes |

Sources: [BENCHMARKS.md:9-16]()

## Reproducing the Analysis

To reproduce these results, use the backdoored `liblzma.so.5.4.1` (SHA-256: `9acd9fe4...`). [BENCHMARKS.md:48-56]()

```bash
# Verify the hash of the suspicious binary
shasum -a 256 liblzma.so.5.4.1

# Run the Kong analysis pipeline
kong analyze ./liblzma.so.5.4.1 --headless --output ./kong_output_liblzma
```

### Output Artifacts
The analysis produces two primary files:
1.  `analysis.json`: Structured results containing function metadata and roles. [kong_output_liblzma/liblzma_analysis.json:1-3]()
2.  `decompiled.c`: A 25,972-line annotated decompilation where malicious functions are named and documented. [kong_output_liblzma/liblzma_decompiled.c:1]()

Sources: [BENCHMARKS.md:60-69]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [ROADMAP.md](ROADMAP.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This guide provides information for developers who want to contribute to Kong or extend its functionality. It covers development environment setup, dependency management, build processes, and development workflows.

For detailed information on specific development topics, see:
- Project code organization and module structure: [Project Structure](#10.1)
- Running tests and test conventions: [Testing](#10.2)  
- Configuration system internals: [Configuration Management](#10.3)

---

## Development Environment Setup

Kong requires Python 3.11 or higher and several external dependencies. The project uses modern Python packaging standards and supports multiple package managers.

### Prerequisites

| Component | Requirement | Detection Method |
|-----------|-------------|------------------|
| Python | ≥3.11 | `python --version` [pyproject.toml:7]() |
| JDK | ≥21 | Auto-detected via `JAVA_HOME` or system paths |
| Ghidra | 11.x | Required for `pyghidra` integration |
| API Key | Anthropic | `ANTHROPIC_API_KEY` environment variable |

### Installation for Development

Kong supports multiple package managers for development installations. The project uses `uv` for lightning-fast dependency resolution and workspace management [uv.lock:1-13]().

**Using UV (recommended):**
```bash
uv sync --all-extras
```

**Using pip:**
```bash
pip install -e ".[dev]"
```

The `dev` optional dependency group includes testing frameworks: `pytest>=8.0` and `pytest-asyncio>=0.24` [pyproject.toml:44-47]().

**Sources:** [pyproject.toml:7, 44-47](), [uv.lock:1-13]()

---

## Package Metadata and Build System

Kong is distributed as `kong-re` on PyPI and uses the `hatchling` build backend for PEP 517 compliant packaging [pyproject.toml:2, 50-51]().

### Project Configuration

```mermaid
graph TB
    subgraph "Package Metadata"
        ProjectToml["pyproject.toml"]
        PackageName["name: kong-re"]
        Version["version: 0.2.2"]
        EntryPoint["scripts:<br/>kong = kong.__main__:cli"]
    end
    
    subgraph "Build System"
        BuildBackend["build-backend:<br/>hatchling.build"]
        BuildRequires["requires: [hatchling]"]
        WheelTarget["targets.wheel:<br/>packages = [kong]"]
    end
    
    subgraph "Python Package"
        MainModule["kong/__main__.py<br/>cli() function"]
    end
    
    ProjectToml --> PackageName
    ProjectToml --> Version
    ProjectToml --> EntryPoint
    ProjectToml --> BuildBackend
    
    BuildBackend --> BuildRequires
    BuildBackend --> WheelTarget
    
    EntryPoint --> MainModule
    WheelTarget --> MainModule
```

The `kong` command-line tool is registered as an entry point that invokes `kong.__main__:cli` [pyproject.toml:40-41](). The package version is managed in [pyproject.toml:3]().

**Sources:** [pyproject.toml:1-51]()

---

## Dependency Architecture

Kong's dependency stack is organized into layers that separate concerns between binary analysis, LLM interaction, and specialized tasks.

```mermaid
graph TB
    subgraph "Core Dependencies"
        Click["click >= 8.1<br/>CLI framework"]
        Rich["rich >= 13.0<br/>Terminal formatting"]
    end
    
    subgraph "Binary Analysis Stack"
        PyGhidra["pyghidra >= 2.2.1<br/>Ghidra Python bindings"]
        JPype["jpype1 >= 1.6.0<br/>Java-Python bridge"]
        LIEF["lief >= 0.15<br/>Binary parsing"]
    end
    
    subgraph "LLM Integration"
        Anthropic["anthropic >= 0.40<br/>Claude API client"]
        OpenAI["openai >= 1.0<br/>OpenAI API client"]
        JSONRepair["json-repair >= 0.58.5<br/>Malformed JSON recovery"]
    end
    
    subgraph "Deobfuscation"
        Z3["z3-solver >= 4.12<br/>SMT solver"]
    end
    
    subgraph "Test Dependencies"
        Pytest["pytest >= 8.0"]
        PytestAsync["pytest-asyncio >= 0.24"]
    end
    
    subgraph "Kong Entry Points"
        CLI["kong.__main__:cli"]
    end
    
    CLI --> Click
    CLI --> Rich
    CLI --> PyGhidra
    CLI --> Anthropic
    CLI --> OpenAI
    CLI --> Z3
    PyGhidra --> JPype
```

### Core Production Dependencies

All production dependencies are specified in [pyproject.toml:22-33]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `click` | ≥8.1 | CLI framework [pyproject.toml:23]() |
| `rich` | ≥13.0 | Terminal formatting [pyproject.toml:24]() |
| `anthropic` | ≥0.40 | Anthropic API client [pyproject.toml:25]() |
| `openai` | ≥1.0 | OpenAI API client [pyproject.toml:26]() |
| `textual` | ≥1.0 | TUI framework [pyproject.toml:27]() |
| `lief` | ≥0.15 | Binary format parsing [pyproject.toml:28]() |
| `z3-solver` | ≥4.12 | Symbolic execution [pyproject.toml:29]() |
| `pyghidra` | ≥2.2.1 | Ghidra Python bindings [pyproject.toml:30]() |
| `json-repair` | ≥0.58.5 | Recovery of malformed LLM JSON [pyproject.toml:32]() |

**Sources:** [pyproject.toml:22-33]()

---

## Build and Package Management

### Building Distributions

Kong uses Hatchling as its build backend [pyproject.toml:50-51]().

```bash
# Using uv to build
uv build
```

The wheel target explicitly specifies that only the `kong` package should be included [pyproject.toml:53-54]().

### CI/CD and Automation

Kong uses GitHub Actions for continuous integration and deployment:
- **CI Workflow**: Runs tests across Python versions 3.11 through 3.14 using `uv` [.github/workflows/ci.yml:8-28]().
- **Publish Workflow**: Automatically builds and publishes to PyPI when a version tag (e.g., `v*`) is pushed [.github/workflows/publish.yml:3-42]().

**Sources:** [pyproject.toml:49-54](), [.github/workflows/ci.yml:1-29](), [.github/workflows/publish.yml:1-43]()

---

## Development Workflow

### Testing Changes Locally

After making code changes, test them using the editable installation:

```bash
# Run full analysis on a test binary
kong analyze /path/to/binary

# Verify environment setup
kong setup
```

### Running Tests

Kong uses `pytest` for its test suite. Test configuration is defined in [pyproject.toml:56-57]():

```bash
# Run all tests using uv
uv run pytest
```

The CI pipeline automatically runs `uv run pytest` on every pull request to the `main` branch [.github/workflows/ci.yml:4-28]().

**Sources:** [pyproject.toml:56-57](), [.github/workflows/ci.yml:4-28]()

---

## Roadmap and Future Contributions

The `ROADMAP.md` file tracks planned features and improvements. Contributions are particularly welcome in these areas:

- **LLM Support**: OpenAI SDK support is currently planned [ROADMAP.md:2]().
- **Disassemblers**: Future support for IDA Pro, Radare2, and Hopper [ROADMAP.md:7-9]().
- **Analysis Engine**: Support for Capstone disassembler and VEX lifting (angr stack) [ROADMAP.md:4]().
- **UI/UX**: Web-based GUI and TUI upgrades [ROADMAP.md:10-11]().

**Sources:** [ROADMAP.md:1-14]()

---

## Licensing

Kong is licensed under the **Apache-2.0** license [pyproject.toml:6](). This permissive license allows for broad use and modification while providing an express grant of patent rights from contributors to users.

**Sources:** [pyproject.toml:6]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__init__.py](kong/__init__.py)
- [kong/agent/events.py](kong/agent/events.py)
- [kong/agent/models.py](kong/agent/models.py)
- [kong/agent/prompts.py](kong/agent/prompts.py)
- [kong/agent/type_recovery.py](kong/agent/type_recovery.py)
- [kong/banner.py](kong/banner.py)
- [kong/config.py](kong/config.py)
- [kong/export/__init__.py](kong/export/__init__.py)
- [kong/ghidra/__init__.py](kong/ghidra/__init__.py)
- [kong/ghidra/types.py](kong/ghidra/types.py)
- [kong/llm/tools.py](kong/llm/tools.py)
- [kong/state/__init__.py](kong/state/__init__.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_export_source.py](tests/test_export_source.py)

</details>



This page documents the physical organization of Kong's source code: directory structure, module layout, key files, and how the codebase maps to the architectural components.

---

## Overview

Kong is structured as a Python package (`kong-re`) with a modular architecture. The codebase is organized into domain-specific subdirectories under the `kong/` package root. The project uses modern Python tooling: `hatchling` for builds, `uv` for dependency management, and `pytest` for testing.

**Sources:** [kong/__init__.py:1-4](), [kong/config.py:1-61]()

---

## Root Directory Layout

The repository root contains configuration files, documentation, and the main `kong/` package directory:

| Path | Purpose |
|------|---------|
| `kong/` | Main package directory containing all source code |
| `tests/` | Test suite directory (pytest configuration) |
| `pyproject.toml` | Project metadata, dependencies, build configuration |
| `README.md` | Primary documentation and usage guide |

**Sources:** [kong/__init__.py:1-4](), [tests/test_config.py:1-38]()

---

## Package Directory Structure

The `kong/` directory contains the complete implementation organized into functional modules:

```mermaid
graph TB
    root["kong/"]
    
    root --> init["__init__.py<br/>Package version: 0.2.2"]
    root --> config["config.py<br/>KongConfig, GhidraConfig, OutputConfig"]
    root --> banner["banner.py<br/>ASCII art, API key checks"]
    
    root --> agent["agent/<br/>Analysis Pipeline"]
    root --> ghidra["ghidra/<br/>Ghidra Integration"]
    root --> llm["llm/<br/>LLM Client"]
    root --> export["export/<br/>Output Generation"]
    root --> symbolic["symbolic/<br/>Symbolic Analysis"]
    
    agent --> analyzer["analyzer.py<br/>LLM-driven analysis"]
    agent --> prompts["prompts.py<br/>System prompts"]
    agent --> events["events.py<br/>Event types"]
    agent --> models["models.py<br/>AnalysisStats, FunctionResult"]
    agent --> type_recovery["type_recovery.py<br/>StructAccumulator"]
    
    ghidra --> gclient["client.py<br/>GhidraClient interface"]
    ghidra --> gtypes["types.py<br/>FunctionInfo, StructDefinition"]
    ghidra --> genv["environment.py<br/>Ghidra installation detection"]
    
    llm --> ltools["tools.py<br/>DEOBFUSCATION_TOOLS"]
    
    symbolic --> dead_code["dead_code.py<br/>Dead code elimination"]
    symbolic --> simplifier["simplifier.py<br/>Expression simplification"]
    symbolic --> state_machine["state_machine.py<br/>CFF tracing"]
```

**Sources:** [kong/__init__.py:1-4](), [kong/agent/events.py:1-60](), [kong/agent/type_recovery.py:1-201](), [kong/ghidra/types.py:1-184](), [kong/llm/tools.py:1-198]()

---

## Core Module Descriptions

### `kong/config.py` - Configuration Management

Contains dataclasses for managing Kong's runtime state:
- `KongConfig`: Top-level configuration container [kong/config.py:55-61]().
- `GhidraConfig`: Manages Ghidra installation and project paths [kong/config.py:27-35]().
- `LLMConfig`: Configures providers (Anthropic, OpenAI, Custom) and token limits [kong/config.py:44-52]().
- `OutputConfig`: Defines output directories and formats (source, json, ghidra) [kong/config.py:38-41]().

**Sources:** [kong/config.py:1-61]()

### `kong/agent/` - Analysis Pipeline Components

The `agent/` directory contains the core logic for the analysis pipeline and state management:

| Module | Primary Classes/Functions | Purpose |
|--------|--------------------------|---------|
| `events.py` | `Phase`, `EventType`, `Event` | Defines the taxonomy of events emitted for TUI/CLI consumption [kong/agent/events.py:11-60](). |
| `models.py` | `AnalysisStats`, `FunctionResult` | Data models for tracking analysis progress and per-function results [kong/agent/models.py:14-86](). |
| `prompts.py` | `SYSTEM_PROMPT`, `OUTPUT_SCHEMA` | LLM prompt templates for analysis and deobfuscation [kong/agent/prompts.py:31-124](). |
| `type_recovery.py` | `StructAccumulator`, `UnifiedStruct` | Collects and merges `StructProposal` objects to create concrete types in Ghidra [kong/agent/type_recovery.py:31-66](). |

**Sources:** [kong/agent/events.py:1-60](), [kong/agent/models.py:1-86](), [kong/agent/type_recovery.py:1-201]()

### `kong/ghidra/` - Ghidra Integration

Provides the bridge between Python and the Ghidra decompiler:

| Module | Primary Classes | Purpose |
|--------|----------------|---------|
| `types.py` | `FunctionInfo`, `BinaryInfo`, `StructDefinition`, `ControlFlowGraph` | Data transfer objects representing Ghidra entities [kong/ghidra/types.py:19-168](). |
| `environment.py` | `find_ghidra_install()` | Logic to locate Ghidra on the local filesystem [kong/ghidra/environment.py:9-9](). |

**Sources:** [kong/ghidra/types.py:1-184](), [kong/config.py:9-34]()

### `kong/llm/` - LLM and Tools Integration

Defines how Kong interacts with Large Language Models, particularly for deobfuscation:

| Module | Primary Components | Purpose |
|--------|--------------------|---------|
| `tools.py` | `DEOBFUSCATION_TOOLS` | Anthropic-style tool schemas for `simplify_expression`, `trace_state_machine`, etc. [kong/llm/tools.py:27-170](). |
| `tools.py` | `ToolCallRecord` | Records history of tool usage during an analysis session [kong/llm/tools.py:191-196](). |

**Sources:** [kong/llm/tools.py:1-198]()

---

## Pipeline Execution and Data Flow

The following diagram illustrates how data flows through the system components during an analysis run, mapping NL concepts to code entities.

```mermaid
graph TD
    subgraph "Phase 1 & 2: Analysis"
        GC["GhidraClient"] -- "fetch" --> FI["FunctionInfo"]
        FI -- "input" --> AN["Analyzer"]
        AN -- "prompt" --> SP["SYSTEM_PROMPT"]
        AN -- "call" --> LLM["LLM Client"]
    end

    subgraph "Phase 3: Cleanup"
        LLM -- "StructProposal" --> SA["StructAccumulator"]
        SA -- "unify()" --> US["UnifiedStruct"]
        US -- "apply" --> GC
    end

    subgraph "Phase 5: Export"
        FR["FunctionResult"] -- "collect" --> ED["ExportData"]
        ED -- "render" --> ES["export_source()"]
        ES -- "write" --> OUT["output.c"]
    end

    AN -- "record_result()" --> AS["AnalysisStats"]
    AN -- "emit" --> EV["Event"]
```

**Sources:** [kong/agent/type_recovery.py:38-48](), [kong/agent/models.py:43-65](), [tests/test_export_source.py:104-113](), [kong/agent/prompts.py:68-91]()

---

## Symbolic Analysis Subsystem

The `symbolic/` module (referenced via `tools.py`) provides the mathematical heavy lifting for deobfuscation.

```mermaid
graph LR
    subgraph "Code Entity Space"
        SE["simplify_expression"]
        EDC["eliminate_dead_code"]
        TSM["trace_state_machine"]
    end

    subgraph "Natural Language Space"
        OP["Opaque Predicates"]
        CFF["Control Flow Flattening"]
        DC["Dead Code"]
    end

    OP --> SE
    CFF --> TSM
    DC --> EDC
```

**Sources:** [kong/llm/tools.py:27-117](), [kong/agent/prompts.py:40-66]()

---

## Versioning and Banners

Kong uses semantic versioning defined in the package root. The `banner.py` module handles the visual presentation and environment checks for API keys.

- **Version:** `0.2.2` [kong/__init__.py:3-3]()
- **Banner:** ASCII art and version display [kong/banner.py:15-40]()
- **API Checks:** Validates `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` before analysis [kong/banner.py:88-94]()

**Sources:** [kong/__init__.py:1-4](), [kong/banner.py:1-131]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_agent_queue.py](tests/test_agent_queue.py)
- [tests/test_agent_triage.py](tests/test_agent_triage.py)
- [tests/test_ghidra_client.py](tests/test_ghidra_client.py)
- [tests/test_ghidra_environment.py](tests/test_ghidra_environment.py)
- [uv.lock](uv.lock)

</details>



This document describes Kong's test suite organization, testing conventions, and patterns for verifying system correctness. The test suite covers the supervisor orchestration, analyzer logic, LLM integration, Ghidra client, CLI, and TUI components.

For information about the evaluation framework (comparing analysis results against ground truth), see [Evaluation Framework](#7.1).

---

## Test Organization

Kong's test suite is located in the `tests/` directory and uses `pytest` as the test framework. Tests are organized by component, with each test file corresponding to a major system module.

### Test File Structure

| Test File | Component Tested | Primary Focus |
|-----------|-----------------|---------------|
| `test_agent_supervisor.py` | Supervisor | Pipeline orchestration, lifecycle, phase execution |
| `test_agent_analyzer.py` | Analyzer | Context building, LLM interaction, response parsing |
| `test_agent_triage.py` | Triage Agent | Signature matching, language detection, call graph |
| `test_agent_queue.py` | WorkQueue | Function ordering, priority, progress tracking |
| `test_cli.py` | CLI | Command-line interface, argument validation |
| `test_tui.py` | TUI | Widget rendering, status display |
| `test_ghidra_client.py` | GhidraClient | Ghidra API interactions, decompilation, function listing |
| `test_ghidra_environment.py` | Ghidra Environment | Installation detection, JDK discovery |

**Sources:** [tests/test_agent_supervisor.py:1-477](), [tests/test_agent_analyzer.py:1-434](), [tests/test_agent_triage.py:1-207](), [tests/test_agent_queue.py:1-180](), [tests/test_cli.py:1-68](), [tests/test_tui.py:1-39](), [tests/test_ghidra_client.py:1-200](), [tests/test_ghidra_environment.py:1-127]()

---

## Test Architecture

The following diagram shows how test classes interact with the components under test and their mocking strategy:

```mermaid
graph TB
    subgraph "Test Classes"
        TestSupervisorLifecycle["TestSupervisorLifecycle"]
        TestSupervisorTriage["TestSupervisorTriage"]
        TestSupervisorAnalysis["TestSupervisorAnalysis"]
        TestAnalyzerAnalyze["TestAnalyzerAnalyze"]
        TestAnalyzerContext["TestAnalyzerContext"]
        TestParseLLMJson["TestParseLLMJson"]
        TestSignatureDB["TestSignatureDB"]
        TestTriageAgent["TestTriageAgent"]
        TestWorkQueueBasic["TestWorkQueueBasic"]
        TestWorkQueueOrdering["TestWorkQueueOrdering"]
        TestGhidraClient["TestConnection<br/>TestBinaryInfo<br/>TestListFunctions"]
        TestCLI["test_analyze_*<br/>test_setup_*<br/>test_eval_*"]
        TestTUI["TestBinaryHeader<br/>TestStatusBar"]
    end
    
    subgraph "Components Under Test"
        Supervisor["Supervisor<br/>kong.agent.supervisor"]
        Analyzer["Analyzer<br/>kong.agent.analyzer"]
        SignatureDB["SignatureDB<br/>kong.agent.signatures"]
        TriageAgent["TriageAgent<br/>kong.agent.triage"]
        WorkQueue["WorkQueue<br/>kong.agent.queue"]
        GhidraClientImpl["GhidraClient<br/>kong.ghidra.client"]
        CLI["CLI<br/>kong.__main__"]
        TUIWidgets["TUI Widgets<br/>kong.tui.widgets"]
    end
    
    subgraph "Mock Infrastructure"
        MockGhidra["_make_client()<br/>Mock GhidraClient"]
        MockLLM["_mock_llm()<br/>Mock AnthropicClient"]
        MockFS["tmp_path fixture<br/>Temporary filesystem"]
        Patches["@patch decorators<br/>Environment mocking"]
    end
    
    TestSupervisorLifecycle -->|"instantiates"| Supervisor
    TestSupervisorTriage -->|"instantiates"| Supervisor
    TestSupervisorAnalysis -->|"instantiates"| Supervisor
    
    TestAnalyzerAnalyze -->|"instantiates"| Analyzer
    TestAnalyzerContext -->|"instantiates"| Analyzer
    TestParseLLMJson -->|"calls static method"| Analyzer
    
    TestSignatureDB -->|"instantiates"| SignatureDB
    TestTriageAgent -->|"instantiates"| TriageAgent
    TestWorkQueueBasic -->|"instantiates"| WorkQueue
    TestWorkQueueOrdering -->|"instantiates"| WorkQueue

    TestGhidraClient -->|"instantiates"| GhidraClientImpl
    
    TestCLI -->|"invokes via CliRunner"| CLI
    TestTUI -->|"instantiates"| TUIWidgets
    
    TestSupervisorLifecycle -.->|"uses"| MockGhidra
    TestSupervisorLifecycle -.->|"uses"| MockFS
    TestSupervisorAnalysis -.->|"uses"| MockLLM
    
    TestAnalyzerAnalyze -.->|"uses"| MockGhidra
    TestAnalyzerAnalyze -.->|"uses"| MockLLM
    TestAnalyzerContext -.->|"uses"| MockGhidra

    TestTriageAgent -.->|"uses"| MockGhidra
    TestTriageAgent -.->|"uses"| SignatureDB
    
    TestCLI -.->|"uses"| Patches
    TestCLI -.->|"uses"| MockFS

    TestGhidraClient -.->|"uses"| Patches
    TestGhidraClient -.->|"uses"| MockFS
```

**Sources:** [tests/test_agent_supervisor.py:15-28](), [tests/test_agent_analyzer.py:46-58](), [tests/test_agent_triage.py:16-30](), [tests/test_agent_queue.py:13-14](), [tests/test_ghidra_client.py:57-83](), [tests/test_cli.py:8-10]()

---

## Mocking Patterns

Kong tests extensively mock external dependencies to isolate components and enable fast, deterministic testing.

### GhidraClient Mocking

The `_make_client()` helper creates a mock `GhidraClient` with sensible defaults:

```python
def _make_client(functions=None, binary_info=None, strings=None):
    """Create a mock GhidraClient."""
    client = MagicMock()
    client.get_binary_info.return_value = binary_info or BinaryInfo(...)
    client.list_functions.return_value = functions or []
    client.get_strings.return_value = strings or []
    client.get_callers.return_value = []
    client.get_callees.return_value = []
    client.get_decompilation.return_value = "void stub(void) { return; }"
    return client
```

This pattern allows tests to override specific behaviors while maintaining realistic defaults for unrelated methods.

**Sources:** [tests/test_agent_supervisor.py:15-28](), [tests/test_agent_analyzer.py:52-58](), [tests/test_agent_triage.py:16-30]()

### LLM Response Mocking

Tests mock LLM responses using the `_mock_llm()` helper and `LLMResponse` objects:

```python
def _mock_llm(response: LLMResponse):
    llm = MagicMock()
    llm.analyze_function.return_value = response
    return llm
```

For batch analysis testing, `_batch_response_with_addresses()` extracts addresses from prompts and generates appropriate responses:

```python
def _batch_response_with_addresses(prompt: str, **kwargs) -> list[LLMResponse]:
    """Mock batch response that extracts addresses from chunk prompt headers."""
    import re
    addresses = re.findall(r"### (0x[0-9a-fA-F]+):", prompt)
    return [
        LLMResponse(
            name=f"func_{i}",
            confidence=80,
            classification="utility",
            address=int(addr, 16),
        )
        for i, addr in enumerate(addresses)
    ]
```

This enables realistic testing of the chunked analysis pipeline without actual LLM API calls.

**Sources:** [tests/test_agent_supervisor.py:34-47](), [tests/test_agent_analyzer.py:46-50]()

### Environment Mocking

CLI and environment tests use `@patch` decorators to mock system environment and external tool detection:

```python
@patch.dict("os.environ", {"ANTHROPIC_API_KEY": "sk-ant-test"})
@patch("kong.config.find_ghidra_install", return_value=None)
def test_analyze_no_ghidra_installed(tmp_path):
    """When Ghidra is not installed, show install instructions."""
    # ...
```

**Sources:** [tests/test_cli.py:19-32](), [tests/test_ghidra_environment.py:18-52]()

---

## Test Categories

### Supervisor Tests

The `TestSupervisorLifecycle` class verifies the five-phase pipeline execution:

| Test Method | Verification |
|-------------|--------------|
| `test_run_emits_start_and_complete` | `RUN_START` and `RUN_COMPLETE` events emitted |
| `test_all_five_phases_run` | All phases execute in order: TRIAGE → ANALYSIS → CLEANUP → SYNTHESIS → EXPORT |
| `test_run_with_no_functions` | Graceful handling of empty binaries |

```mermaid
graph LR
    TestSetup["Test Setup<br/>_make_client()"] --> CreateSupervisor["Supervisor(client, config)"]
    CreateSupervisor --> RegisterCallback["sup.on_event(events.append)"]
    RegisterCallback --> RunPipeline["sup.run()"]
    RunPipeline --> VerifyEvents["Assert event sequence"]
    
    VerifyEvents --> CheckStart["types[0] == RUN_START"]
    VerifyEvents --> CheckPhases["phase_starts == [TRIAGE, ANALYSIS, ...]"]
    VerifyEvents --> CheckComplete["types[-1] == RUN_COMPLETE"]
```

**Sources:** [tests/test_agent_supervisor.py:49-82]()

### Triage Phase Tests

`TestSupervisorTriage` verifies function enumeration and queue building:

- **`test_triage_enumerates_functions`**: Verifies `TRIAGE_FUNCTIONS_ENUMERATED` event with correct total count
- **`test_triage_builds_queue`**: Validates queue filtering (excludes thunks, includes analyzable functions)

**Sources:** [tests/test_agent_supervisor.py:84-115]()

### Analysis Phase Tests

`TestSupervisorAnalysis` covers the core analysis loop:

| Test Method | Purpose |
|-------------|---------|
| `test_skips_trivial_functions` | Functions marked `TRIVIAL` are skipped with reason |
| `test_produces_results_for_each_function` | Every function gets a `FunctionResult` |
| `test_chunk_analysis_emits_events` | `FUNCTION_START`/`FUNCTION_COMPLETE` events emitted |
| `test_handles_chunk_error` | LLM failures produce error events and results |

The chunked pipeline integration tests verify batch processing:

```mermaid
graph TB
    Setup["5 functions in queue"] --> BuildChunk["Build batch prompt<br/>analyzer.build_batch_prompt()"]
    BuildChunk --> MockCall["mock_llm.analyze_function_batch()"]
    MockCall --> ParseBatch["_batch_response_with_addresses()<br/>Extract addresses from prompt"]
    ParseBatch --> GenerateResults["Generate LLMResponse per address"]
    GenerateResults --> Verify["Assert all 5 functions named"]
```

**Sources:** [tests/test_agent_supervisor.py:117-189](), [tests/test_agent_supervisor.py:417-477]()

### Analyzer Tests

`TestAnalyzerAnalyze` verifies the analyzer's core functionality:

- **Context building**: Includes decompilation, binary info, caller/callee snippets, strings, known functions
- **LLM interaction**: Correct prompt construction and response handling
- **Ghidra writeback**: Calls `rename_function`, `set_function_signature`, `add_comment`
- **Error handling**: Writeback failures don't crash analysis

```mermaid
graph TB
    AnalyzeCall["analyzer.analyze(item, binary_info, known, strings)"]
    
    AnalyzeCall --> BuildContext["_build_context()"]
    BuildContext --> GetDecomp["client.get_decompilation()"]
    BuildContext --> Normalize["syntactic_normalizer.normalize()"]
    BuildContext --> GetCallers["Fetch caller/callee snippets"]
    BuildContext --> FilterStrings["Match referenced strings"]
    
    BuildContext --> CallLLM["llm_client.analyze_function(prompt)"]
    CallLLM --> ParseJSON["parse_llm_json(response.raw)"]
    ParseJSON --> CreateResult["FunctionResult(...)"]
    
    CreateResult --> WritebackName["client.rename_function()"]
    CreateResult --> WritebackSig["client.set_function_signature()"]
    CreateResult --> WritebackComment["client.add_comment()"]
    
    WritebackName --> Return["return result"]
    WritebackSig --> Return
    WritebackComment --> Return
```

**Sources:** [tests/test_agent_analyzer.py:60-144](), [tests/test_agent_analyzer.py:146-251]()

### Signature Matching Tests

`TestSignatureDB` verifies the loading and lookup of function signatures:

- **`test_load_stdlib`**: Loads standard library signatures.
- **`test_lookup_exact`**: Finds exact matches.
- **`test_lookup_alias`**: Finds matches via aliases (e.g., `__libc_malloc` to `malloc`).
- **`test_lookup_normalized_underscores`**: Handles Ghidra's `__` prefix stripping.
- **`test_match_functions`**: Matches a list of `FunctionInfo` objects against the database.

**Sources:** [tests/test_agent_triage.py:34-109]()

### Language Detection Tests

`TestLanguageDetection` verifies the `TriageAgent`'s ability to identify programming languages based on function names and strings:

- **`test_detect_go`**: Detects Go based on `runtime.newproc`, `runtime.goexit`.
- **`test_detect_rust`**: Detects Rust based on mangled names like `_ZN4core3ptr17h8a2e1234abcdef00E`.
- **`test_detect_cpp`**: Detects C++ based on mangled names like `_ZN5MyApp4initEv` or `_ZSt4cout`.
- **`test_detect_cpp_from_vtable_strings`**: Detects C++ from "vtable for MyClass" strings.
- **`test_detect_c_default`**: Defaults to C if no other language is detected.

**Sources:** [tests/test_agent_triage.py:160-207]()

### Work Queue Tests

`TestWorkQueueBasic` and `TestWorkQueueOrdering` verify the `WorkQueue` functionality:

- **`test_build_simple`**: Correctly builds a queue from functions.
- **`test_next_consumes`**: `next()` retrieves an item and removes it.
- **`test_skips_imported_and_thunks`**: Excludes `IMPORTED` and `THUNK` functions.
- **`test_leaves_before_callers`**: Prioritizes leaf functions (no callees) first.
- **`test_same_depth_smaller_first`**: Prioritizes smaller functions at the same call graph depth.
- **`test_diamond_call_graph`**: Handles complex call graph structures correctly.
- **`test_completed_tracking`**: Accurately tracks completed and remaining items.

**Sources:** [tests/test_agent_queue.py:13-180]()

### JSON Parsing Tests

`TestParseLLMJson` and `TestParseBatchJson` verify robust response parsing:

- **Clean JSON**: Standard JSON objects parsed correctly
- **Fenced JSON**: Markdown code fences stripped (````json ... ````)
- **Invalid JSON**: Graceful degradation with error messages
- **Recovery**: Trailing commas and truncated objects handled
- **Batch parsing**: JSON arrays with address fields

**Sources:** [tests/test_agent_analyzer.py:253-295](), [tests/test_agent_analyzer.py:386-434]()

### Decompilation Cache Tests

`TestDecompilationCache` verifies memoization:

```python
def test_cached_decompilation_avoids_redundant_ghidra_calls(self, tmp_path):
    client = _make_client(functions=[_func(0x1000, "FUN_1000")])
    sup = Supervisor(client, config)
    sup._decompilation_cache[0x1000] = "cached code"
    
    result = sup._get_decompilation(0x1000)
    assert result == "cached code"
    client.get_decompilation.assert_not_called()
```

This ensures Ghidra is queried only once per function, even when accessed multiple times during context building.

**Sources:** [tests/test_agent_supervisor.py:376-397]()

### Export Tests

`TestSupervisorExport` validates output generation:

- **Source file**: `decompiled.c` created when format includes `"source"`
- **JSON file**: `analysis.json` created when format includes `"json"`
- **Events**: `EXPORT_FILE` events emitted for each output format
- **Ghidra format**: Skipped (no file generation, only DB updates)

**Sources:** [tests/test_agent_supervisor.py:259-313]()

### Synthesis Tests

`TestSupervisorSynthesis` verifies cross-function analysis:

- **Phase execution**: Synthesis phase runs when LLM client available
- **Skip conditions**: Synthesis skipped without LLM or with no results
- **Event tracking**: `PHASE_START` and `PHASE_COMPLETE` events emitted

**Sources:** [tests/test_agent_supervisor.py:315-374]()

### CLI Tests

CLI tests use Click's `CliRunner` for isolated command execution:

| Test Function | Command | Verification |
|---------------|---------|--------------|
| `test_analyze_missing_binary` | `analyze /nonexistent` | Non-zero exit code |
| `test_analyze_no_ghidra_installed` | `analyze <binary>` | Install instructions displayed |
| `test_setup_with_key_set` | `setup` | API key detection and masking |
| `test_eval_with_test_data` | `eval <json> <source>` | Scorecard generation |

**Sources:** [tests/test_cli.py:13-68]()

### TUI Tests

TUI tests verify widget rendering and state updates:

```python
def test_set_info_formats_correctly(self) -> None:
    widget = BinaryHeader()
    widget.set_info(
        name="test.bin",
        arch="x86_64",
        fmt="ELF",
        compiler="GCC",
    )
    expected = "Binary: test.bin | x86_64 ELF | GCC"
    assert widget._content == expected
```

**Sources:** [tests/test_tui.py:8-39]()

### Ghidra Client Tests

`TestConnection`, `TestBinaryInfo`, `TestListFunctions`, and `TestDecompilation` verify the `GhidraClient`'s interaction with the underlying PyGhidra/Ghidra API:

- **`test_close_clears_state`**: Ensures client state is reset after closing.
- **`test_operations_before_open_raise`**: Verifies `GhidraClientError` is raised if operations are attempted before `open()`.
- **`test_open_nonexistent_binary_raises`**: Checks for error when opening a non-existent binary.
- **`test_context_manager`**: Ensures proper resource management with `with` statements.
- **`test_get_binary_info`**: Retrieves correct binary metadata (name, arch, endianness, word size, format, compiler).
- **`test_list_functions`**: Lists functions with correct addresses, names, and classifications (TRIVIAL, SMALL, MEDIUM, LARGE, THUNK).
- **`test_get_decompilation_success`**: Successfully decompiles a function and returns C code.

**Sources:** [tests/test_ghidra_client.py:85-200]()

### Ghidra Environment Tests

Environment detection tests verify installation and JDK discovery logic:

```mermaid
graph TB
    TestGhidra["TestFindGhidraInstall"] --> EnvVar["test_env_var<br/>GHIDRA_INSTALL_DIR"]
    TestGhidra --> Homebrew["test_homebrew<br/>brew --prefix ghidra"]
    TestGhidra --> Common["test_common_path<br/>glob /Applications/ghidra_*"]
    
    TestJava["TestFindJavaHome"] --> JavaHome["test_existing_java_home_sufficient<br/>JAVA_HOME env var"]
    TestJava --> JavaHomeOld["test_existing_java_home_too_old<br/>Find JDK 21 via brew"]
    TestJava --> MacOS["test_macos_java_home_utility<br/>/usr/libexec/java_home"]
    TestJava --> HomebrewJDK["test_homebrew_openjdk<br/>brew --prefix openjdk"]
```

**Sources:** [tests/test_ghidra_environment.py:17-127]()

---

## Testing Utilities

### Helper Functions

Kong tests define reusable helpers for creating test fixtures:

| Helper | Purpose | Location |
|--------|---------|----------|
| `_make_client()` | Create mock `GhidraClient` | [tests/test_agent_supervisor.py:15-28](), [tests/test_agent_triage.py:16-30]() |
| `_func()` | Create `FunctionInfo` object | [tests/test_agent_supervisor.py:30-32](), [tests/test_agent_triage.py:13-14](), [tests/test_agent_queue.py:9-10]() |
| `_item()` | Create `WorkItem` with callers/callees | [tests/test_agent_analyzer.py:31-37]() |
| `_mock_llm()` | Create mock LLM client | [tests/test_agent_analyzer.py:46-50]() |
| `_binary_info()` | Create `BinaryInfo` object | [tests/test_agent_analyzer.py:39-44]() |
| `_mock_program()` | Create mock Ghidra Program | [tests/test_ghidra_client.py:13-34]() |
| `_mock_address()` | Create mock Ghidra Address | [tests/test_ghidra_client.py:37-41]() |
| `_mock_function()` | Create mock Ghidra Function | [tests/test_ghidra_client.py:44-54]() |

**Sources:** [tests/test_agent_supervisor.py:15-32](), [tests/test_agent_analyzer.py:24-58](), [tests/test_agent_triage.py:13-30](), [tests/test_agent_queue.py:9-10](), [tests/test_ghidra_client.py:13-54]()

### Pytest Fixtures

Tests leverage pytest's built-in `tmp_path` fixture for filesystem isolation:

```python
def test_export_creates_source_file(self, tmp_path):
    config = KongConfig(output=OutputConfig(
        directory=tmp_path / "out",
        formats=["source"],
    ))
    sup = Supervisor(client, config)
    sup.run()
    
    assert (tmp_path / "out" / "decompiled.c").exists()
```

Additionally, `pytest-asyncio` is used for asynchronous tests, and custom fixtures like `mock_pyghidra` and `client` (for `GhidraClient`) are defined.

**Sources:** [tests/test_agent_supervisor.py:260-271](), [pyproject.toml:47](), [tests/test_ghidra_client.py:57-83]()

---

## AnalysisStats Testing

`TestAnalysisStats` validates statistics tracking during analysis:

```mermaid
graph TB
    CreateStats["stats = AnalysisStats(total_functions=10)"]
    
    RecordRenamed["record_result(renamed function)"] --> IncrementAnalyzed["analyzed++"]
    IncrementAnalyzed --> IncrementRenamed["renamed++"]
    IncrementRenamed --> CheckConfidence["Update confidence bucket"]
    
    RecordSkipped["record_result(skipped function)"] --> IncrementSkipped["skipped++"]
    
    RecordError["record_result(error function)"] --> IncrementErrors["errors++"]
    
    RecordConfirmed["record_result(unchanged name)"] --> IncrementConfirmed["confirmed++"]
    
    CreateStats --> RecordRenamed
    CreateStats --> RecordSkipped
    CreateStats --> RecordError
    CreateStats --> RecordConfirmed
```

Key test cases:

- **Renamed functions**: Increment `analyzed`, `renamed`, `named`, and confidence bucket
- **Skipped functions**: Increment `skipped`, don't increment `analyzed`
- **Errors**: Increment `errors`, don't increment `analyzed`
- **Confirmed names**: Increment `analyzed`, `confirmed`, `named`, but not `renamed`
- **Confidence buckets**: High (70+), medium (40-70), low (<40)
- **Name rate**: `(renamed + confirmed) / total_functions`

**Sources:** [tests/test_agent_supervisor.py:191-258]()

---

## Running Tests

### Basic Execution

All tests can be run using `uv run pytest` from the project root. This command ensures that `pytest` is executed within the project's virtual environment, using the dependencies specified in `pyproject.toml` (including `pytest` and `pytest-asyncio` from the `dev` dependency group).

```bash
uv run pytest
```

The `pyproject.toml` file specifies the `testpaths` for `pytest` to be the `tests` directory [pyproject.toml:57-57]().

### Continuous Integration

The project uses GitHub Actions for continuous integration, which automatically runs tests on pull requests. The `ci.yml` workflow [.github/workflows/ci.yml:1-29]() sets up different Python versions (3.11, 3.12, 3.13, 3.14) and executes `uv run pytest` to ensure compatibility and correctness across environments.

```yaml
# .github/workflows/ci.yml
name: CI

on:
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.11", "3.12", "3.13", "3.14"]

    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
        with:
          version: "latest"
      - name: Set up Python ${{ matrix.python-version }}
        run: uv python install ${{ matrix.python-version }}
      - name: Install dependencies
        run: uv sync --all-extras
      - name: Run tests
        run: uv run pytest
```

### Specific Test Files

```bash
uv run pytest tests/test_agent_supervisor.py
```

### Individual Test Classes

```bash
uv run pytest tests/test_agent_supervisor.py::TestSupervisorLifecycle
```

### Individual Test Methods

```bash
uv run pytest tests/test_agent_supervisor.py::TestSupervisorLifecycle::test_all_five_phases_run
```

### Verbose Output

```bash
uv run pytest -v tests/
```

### Show Print Statements

```bash
uv run pytest -s tests/
```

**Sources:** [pyproject.toml:44-47](), [pyproject.toml:56-57](), [.github/workflows/ci.yml:1-29]()

---

## Test Coverage Map

The following table maps components to their test coverage:

| Component | Test File | Coverage Focus |
|-----------|-----------|----------------|
| `kong.agent.supervisor.Supervisor` | `test_agent_supervisor.py` | Lifecycle, phases, orchestration, caching |
| `kong.agent.analyzer.Analyzer` | `test_agent_analyzer.py` | Context building, LLM interaction, parsing |
| `kong.agent.signatures.SignatureDB` | `test_agent_triage.py` | Signature loading, lookup, matching |
| `kong.agent.triage.TriageAgent` | `test_agent_triage.py` | Language detection, call graph construction |
| `kong.agent.queue.WorkQueue` | `test_agent_queue.py` | Function ordering, priority, progress |
| `kong.agent.models.AnalysisStats` | `test_agent_supervisor.py` | Statistics tracking, confidence buckets |
| `kong.__main__.cli` | `test_cli.py` | Command validation, error handling |
| `kong.tui.widgets.*` | `test_tui.py` | Widget rendering, status formatting |
| `kong.ghidra.client.GhidraClient` | `test_ghidra_client.py` | Ghidra API interactions, decompilation, function listing |
| `kong.ghidra.environment.*` | `test_ghidra_environment.py` | Environment detection, path discovery |

**Sources:** [tests/test_agent_supervisor.py:1](), [tests/test_agent_analyzer.py:1](), [tests/test_agent_triage.py:1](), [tests/test_agent_queue.py:1](), [tests/test_cli.py:1](), [tests/test_tui.py:1](), [tests/test_ghidra_client.py:1](), [tests/test_ghidra_environment.py:1]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__main__.py](kong/__main__.py)
- [kong/banner.py](kong/banner.py)
- [kong/config.py](kong/config.py)
- [kong/db.py](kong/db.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_db.py](tests/test_db.py)
- [tests/test_setup_wizard.py](tests/test_setup_wizard.py)

</details>



Kong's configuration system manages settings across environment variables, `.env` files, CLI options, and default values. This page documents the configuration architecture, configuration sources, and how settings flow through the system.

For information about CLI command structure and user-facing options, see [Command Line Interface](#6.1). For system-level architectural concerns, see [System Architecture](#3).

---

## Configuration Architecture

Kong uses a hierarchical configuration model with three primary configuration classes that encapsulate related settings. The configuration objects are created at CLI invocation time and passed to the Supervisor for orchestration.

```mermaid
graph TB
    subgraph "Configuration Classes"
        KongConfig["KongConfig<br/>Main configuration container"]
        GhidraConfig["GhidraConfig<br/>install_dir: str | None"]
        OutputConfig["OutputConfig<br/>directory: Path<br/>formats: list[str]"]
        LLMConfig["LLMConfig<br/>provider: LLMProvider<br/>model: str | None<br/>api_key: str | None<br/>base_url: str | None<br/>max_prompt_chars: int | None<br/>max_chunk_functions: int | None<br/>max_output_tokens: int | None"]
    end

    subgraph "Configuration Sources (Priority Order)"
        CLI["CLI Options<br/>--output, --format, --ghidra-dir<br/>--headless, --verbose, --provider, --model, etc."]
        EnvVars["Environment Variables<br/>ANTHROPIC_API_KEY<br/>OPENAI_API_KEY<br/>GHIDRA_INSTALL_DIR<br/>JAVA_HOME"]
        DotEnv[".env Files<br/>cwd/.env<br/>package_root/.env"]
        DB["Persistent DB<br/>(SQLite)"]
        Defaults["Default Values<br/>output=./kong_output<br/>formats=[source, json]<br/>LLMProvider.ANTHROPIC"]
    end

    CLI -->|"overrides"| EnvVars
    EnvVars -->|"overrides"| DotEnv
    DotEnv -->|"overrides"| DB
    DB -->|"overrides"| Defaults

    CLI -->|"creates"| KongConfig
    KongConfig -->|"contains"| GhidraConfig
    KongConfig -->|"contains"| OutputConfig
    KongConfig -->|"contains"| LLMConfig

    KongConfig -->|"passed to"| Supervisor["Supervisor"]
    Supervisor -->|"accesses"| GhidraConfig
    Supervisor -->|"accesses"| OutputConfig
    Supervisor -->|"accesses"| LLMConfig
```

**Configuration Class Hierarchy**

| Class | Attributes | Purpose |
|-------|-----------|---------|
| `KongConfig` | `ghidra: GhidraConfig`<br/>`llm: LLMConfig`<br/>`output: OutputConfig`<br/>`headless: bool`<br/>`verbose: bool` | Top-level configuration container that aggregates all settings |
| `GhidraConfig` | `install_dir: str \| None`<br/>`project_dir: str`<br/>`project_name: str` | Ghidra installation path and project settings |
| `OutputConfig` | `directory: Path`<br/>`formats: list[str]` | Output directory and export formats (source, json, ghidra) |
| `LLMConfig` | `provider: LLMProvider`<br/>`model: str \| None`<br/>`api_key: str \| None`<br/>`base_url: str \| None`<br/>`max_prompt_chars: int \| None`<br/>`max_chunk_functions: int \| None`<br/>`max_output_tokens: int \| None` | LLM provider, model, API key, and other LLM-specific parameters |

Sources: [kong/config.py:54-61](), [kong/config.py:27-30](), [kong/config.py:38-41](), [kong/config.py:44-52]()

---

## Configuration Sources and Priority

Kong resolves configuration values using a priority hierarchy, with CLI options taking precedence over environment variables, which override `.env` files, which override values stored in the persistent SQLite database, which override defaults.

```mermaid
flowchart TD
    Start["Configuration Resolution"]

    Start --> CheckCLI{"CLI option<br/>provided?"}
    CheckCLI -->|"Yes"| UseCLI["Use CLI value"]
    CheckCLI -->|"No"| CheckEnv{"Environment<br/>variable set?"}

    CheckEnv -->|"Yes"| UseEnv["Use environment value"]
    CheckEnv -->|"No"| CheckDotEnv{"Value in<br/>.env file?"}

    CheckDotEnv -->|"Yes"| UseDotEnv["Use .env value"]
    CheckDotEnv -->|"No"| CheckDB{"Value in<br/>persistent DB?"}

    CheckDB -->|"Yes"| UseDB["Use DB value"]
    CheckDB -->|"No"| UseDefault["Use default value"]

    UseCLI --> Final["Final Configuration Value"]
    UseEnv --> Final
    UseDotEnv --> Final
    UseDB --> Final
    UseDefault --> Final
```

**Configuration Source Precedence**

| Priority | Source | Example | Typical Use Case |
|----------|--------|---------|------------------|
| 1 (Highest) | CLI Options | `--output /tmp/analysis`, `--provider openai` | Per-invocation overrides |
| 2 | Environment Variables | `export GHIDRA_INSTALL_DIR=/opt/ghidra`, `OPENAI_API_KEY=sk-...` | Shell/system-level settings |
| 3 | `.env` Files | `ANTHROPIC_API_KEY=sk-ant-...` | Local development secrets |
| 4 | Persistent DB | `default_provider=anthropic`, `custom_base_url=...` | User-configured defaults via `kong setup` |
| 5 (Lowest) | Default Values | `./kong_output`, `LLMProvider.ANTHROPIC` | Sensible fallbacks |

Sources: [kong/__main__.py:94-126](), [kong/banner.py:43-66](), [kong/db.py:37-114]()

---

## Environment Variable Management

### API Key Resolution

Kong requires an LLM API key for interaction. The key resolution process follows a multi-step lookup with `.env` file support for local development.

```mermaid
flowchart LR
    Start["check_api_key(provider)"]

    Start --> GetEnvVarName["_env_var_for(provider)"]
    GetEnvVarName --> CheckEnv{"API_KEY_VAR<br/>in os.environ?"}
    CheckEnv -->|"Yes"| ReturnTrue["Return True"]

    CheckEnv -->|"No"| LoadDotEnv["_load_dotenv(provider)"]
    LoadDotEnv --> CheckCwd{"Check<br/>cwd/.env"}
    CheckCwd -->|"Found"| ParseCwd["Parse and set<br/>API_KEY_VAR"]
    CheckCwd -->|"Not found"| CheckPkg{"Check<br/>package_root/.env"}

    CheckPkg -->|"Found"| ParsePkg["Parse and set<br/>API_KEY_VAR"]
    CheckPkg -->|"Not found"| ReturnFalse["Return False"]

    ParseCwd --> ReturnTrue
    ParsePkg --> ReturnTrue
```

The `.env` file parsing logic searches for lines matching `API_KEY_VAR=<value>`, stripping quotes and comments:

- **Current directory**: `cwd/.env` is checked first
- **Package root**: `package_root/.env` (two levels up from `banner.py`) is checked second
- **Format**: `ANTHROPIC_API_KEY=sk-ant-...` or `ANTHROPIC_API_KEY="sk-ant-..."`

Sources: [kong/banner.py:43-94]()

### Ghidra Installation Detection

The `GhidraConfig` class auto-detects the Ghidra installation directory through multiple detection strategies:

1. **Environment variable**: `GHIDRA_INSTALL_DIR` if set explicitly
2. **Auto-detection**: Platform-specific searches (e.g., Homebrew on macOS, standard paths) via `find_ghidra_install()` [kong/ghidra/environment.py]()
3. **Manual override**: `--ghidra-dir` CLI option

The detection result is stored in `GhidraConfig.install_dir` as either a `str` path or `None` if not found. The `__post_init__` method of `GhidraConfig` handles the auto-detection if `install_dir` is not provided during initialization [kong/config.py:32-34]().

Sources: [kong/__main__.py:209](), [kong/config.py:27-34]()

---

## Configuration Class Details

### KongConfig

The main configuration container created by the CLI entry point. It aggregates all configuration settings and is passed to the `Supervisor` for orchestration.

**Creation Pattern**:
```python
config = KongConfig(
    ghidra=GhidraConfig(install_dir=ghidra_dir),
    llm=LLMConfig(
        provider=provider,
        model=model,
        api_key=api_key,
        base_url=base_url,
        max_prompt_chars=max_prompt_chars,
        max_chunk_functions=max_chunk_functions,
        max_output_tokens=max_output_tokens,
    ),
    output=OutputConfig(directory=Path(output), formats=list(formats)),
    headless=headless,
    verbose=ctx.obj["verbose"],
)
```
Sources: [kong/__main__.py:256-267]()

| Attribute | Type | Source | Description |
|-----------|------|--------|-------------|
| `ghidra` | `GhidraConfig` | Composite | Ghidra-specific settings |
| `llm` | `LLMConfig` | Composite | LLM-specific settings |
| `output` | `OutputConfig` | Composite | Output directory and formats |
| `headless` | `bool` | `--headless` flag | Disable TUI for CI/Docker environments |
| `verbose` | `bool` | `--verbose` flag | Enable verbose logging output |

Sources: [kong/config.py:54-61]()

### GhidraConfig

Encapsulates Ghidra installation settings. The `install_dir` attribute is either auto-detected or manually specified.

**Creation Pattern**:
```python
ghidra_config = GhidraConfig(install_dir=ghidra_dir)
```
Sources: [kong/__main__.py:257]()

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `install_dir` | `str \| None` | Auto-detected | Path to Ghidra installation directory |
| `project_dir` | `str` | `/tmp/kong_ghidra` | Directory for Ghidra projects |
| `project_name` | `str` | `kong_project` | Name of the Ghidra project |

The `install_dir` is validated before use. If `None`, the system prints an error and exits:

```
[red]Ghidra is not installed or not found.[/red]

Install Ghidra and try again:
  brew install ghidra

Or set GHIDRA_INSTALL_DIR to your Ghidra installation path.
```
Sources: [kong/__main__.py:270-277]()

Sources: [kong/config.py:27-34]()

### OutputConfig

Specifies output directory and export formats for analysis results.

**Creation Pattern**:
```python
output = OutputConfig(
    directory=Path(output),
    formats=list(formats)
)
```
Sources: [kong/__main__.py:263-264]()

| Attribute | Type | Default | Valid Values | Description |
|-----------|------|---------|--------------|-------------|
| `directory` | `Path` | `./kong_output` | Any writable path | Output directory for all artifacts |
| `formats` | `list[str]` | `["source", "json", "ghidra"]` | `source`, `json`, `ghidra` | Export formats to generate |

**Output Format Descriptions**:

- `source`: Generates `decompiled.c` with formatted function source code
- `json`: Generates `analysis.json` with structured analysis metadata
- `ghidra`: Updates the Ghidra project database with analysis results

Sources: [kong/config.py:38-41]()

### LLMConfig

Encapsulates settings related to Large Language Model interaction.

**Creation Pattern**:
```python
llm_config = LLMConfig(
    provider=provider,
    model=model,
    api_key=api_key,
    base_url=base_url,
    max_prompt_chars=max_prompt_chars,
    max_chunk_functions=max_chunk_functions,
    max_output_tokens=max_output_tokens,
)
```
Sources: [kong/__main__.py:258-262]()

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `provider` | `LLMProvider` | `LLMProvider.ANTHROPIC` | The LLM service provider (Anthropic, OpenAI, Custom) |
| `model` | `str \| None` | `None` (defaults to `claude-opus-4-6` or `gpt-4o`) | Specific LLM model to use |
| `api_key` | `str \| None` | `None` | API key for the LLM provider |
| `base_url` | `str \| None` | `None` | Base URL for custom LLM endpoints |
| `max_prompt_chars` | `int \| None` | `None` | Maximum characters allowed in an LLM prompt |
| `max_chunk_functions` | `int \| None` | `None` | Maximum number of functions to process in a single LLM chunk |
| `max_output_tokens` | `int \| None` | `None` | Maximum tokens expected in LLM output |

The `LLMProvider` enum defines the supported providers: `ANTHROPIC`, `OPENAI`, and `CUSTOM` [kong/config.py:12-15](). The `display_name` property provides a human-readable name for each provider [kong/config.py:17-24]().

Sources: [kong/config.py:44-52](), [kong/config.py:12-24]()

---

## CLI Option Processing

The `analyze` command demonstrates the full configuration processing pipeline:

```mermaid
flowchart TD
    CLI["kong analyze binary<br/>--output DIR<br/>--format FMT<br/>--ghidra-dir PATH<br/>--headless<br/>--verbose<br/>--provider PROV<br/>--model MODEL<br/>--base-url URL<br/>--api-key KEY<br/>--max-prompt-chars N<br/>--max-chunk-functions N<br/>--max-output-tokens N"]

    CLI --> ParseArgs["Click parses arguments"]
    ParseArgs --> ResolveProvider["resolve_provider()<br/>(CLI > DB > Env)"]
    ParseArgs --> CreateGhidra["Create GhidraConfig<br/>install_dir from --ghidra-dir or auto-detect"]
    ParseArgs --> CreateOutput["Create OutputConfig<br/>directory from --output<br/>formats from --format"]
    ParseArgs --> CreateLLM["Create LLMConfig<br/>provider, model, api_key, base_url, etc.<br/>(CLI > DB > Env)"]
    ParseArgs --> GetFlags["Extract flags<br/>headless from --headless<br/>verbose from ctx.obj"]

    ResolveProvider --> CreateLLM
    CreateGhidra --> AssembleConfig["Assemble KongConfig"]
    CreateOutput --> AssembleConfig
    CreateLLM --> AssembleConfig
    GetFlags --> AssembleConfig

    AssembleConfig --> ValidateKey["Validate API key<br/>check_api_key()"]
    ValidateKey -->|"Missing"| ErrorKey["Print error<br/>SystemExit(1)"]
    ValidateKey -->|"Present"| ValidateGhidra["Validate Ghidra<br/>config.ghidra.install_dir"]

    ValidateGhidra -->|"None"| ErrorGhidra["Print error<br/>SystemExit(1)"]
    ValidateGhidra -->|"Valid"| CreateSupervisor["Create Supervisor<br/>with config"]

    CreateSupervisor --> CheckMode{"headless?"}
    CheckMode -->|"Yes"| RunHeadless["Run headless mode<br/>print_event callback"]
    CheckMode -->|"No"| RunTUI["Launch TUI<br/>KongApp"]
```

**CLI Options Table**

| Option | Type | Default | Description | Configuration Target |
|--------|------|---------|-------------|---------------------|
| `--output`, `-o` | Path | `./kong_output` | Output directory | `OutputConfig.directory` |
| `--format`, `-f` | Choice (multi) | `["source", "json", "ghidra"]` | Output formats | `OutputConfig.formats` |
| `--ghidra-dir` | Path | Auto-detected | Ghidra install path | `GhidraConfig.install_dir` |
| `--headless` | Flag | `False` | Disable TUI | `KongConfig.headless` |
| `--verbose`, `-v` | Flag | `False` | Enable verbose output | `KongConfig.verbose` |
| `--provider` | `LLMProvider` | `ANTHROPIC` (or DB default) | LLM provider to use | `LLMConfig.provider` |
| `--model` | String | Provider default | Specific LLM model | `LLMConfig.model` |
| `--base-url` | String | `None` | Base URL for custom LLM | `LLMConfig.base_url` |
| `--api-key` | String | Env var | API key for LLM | `LLMConfig.api_key` |
| `--max-prompt-chars` | Integer | `None` | Max prompt size | `LLMConfig.max_prompt_chars` |
| `--max-chunk-functions` | Integer | `None` | Max functions per chunk | `LLMConfig.max_chunk_functions` |
| `--max-output-tokens` | Integer | `None` | Max output tokens | `LLMConfig.max_output_tokens` |

Sources: [kong/__main__.py:192-249]()

---

## Configuration Validation

Kong validates configuration at multiple checkpoints before beginning analysis:

```mermaid
stateDiagram-v2
    [*] --> Parse_CLI_Args

    Parse_CLI_Args --> Create_Config_Objects
    Create_Config_Objects --> Print_Header
    Print_Header --> Resolve_LLM_Provider
    Resolve_LLM_Provider --> Validate_API_Key

    Validate_API_Key --> API_Key_Missing: check_api_key() == False
    Validate_API_Key --> Validate_Ghidra: check_api_key() == True

    API_Key_Missing --> Print_Setup_Instructions
    Print_Setup_Instructions --> Exit_Error_1: SystemExit(1)

    Validate_Ghidra --> Ghidra_Missing: config.ghidra.install_dir is None
    Validate_Ghidra --> Open_Binary: install_dir is valid Path

    Ghidra_Missing --> Print_Ghidra_Instructions
    Print_Ghidra_Instructions --> Exit_Error_1

    Open_Binary --> GhidraClientError: Exception raised
    Open_Binary --> Analysis_Start: Success

    GhidraClientError --> Print_Error
    Print_Error --> Exit_Error_1

    Analysis_Start --> [*]
    Exit_Error_1 --> [*]
```

**Validation Sequence**:

1. **LLM Provider Resolution**: `resolve_provider()` determines the active LLM provider based on CLI, persistent DB, and environment variables [kong/__main__.py:94-126]().
2. **API Key Validation** [kong/__main__.py:268-269]()
   - Calls `check_api_key()` to verify the API key for the resolved provider exists.
   - If missing, prints setup instructions and exits with code 1.
3. **Ghidra Validation** [kong/__main__.py:270-277]()
   - Checks `config.ghidra.install_dir is not None`.
   - If missing, prints installation instructions and exits with code 1.
4. **Binary Access Validation** [kong/__main__.py:279-289]()
   - Attempts to open binary with `GhidraClient.open()`.
   - Catches `GhidraClientError` and exits gracefully if binary cannot be loaded.

Sources: [kong/__main__.py:94-126](), [kong/__main__.py:268-289]()

---

## Configuration Flow Through System

This diagram shows how configuration objects flow from CLI creation through to component usage:

```mermaid
flowchart TD
    subgraph "CLI Layer [kong/__main__.py]"
        AnalyzeCmd["analyze() command<br/>Lines 191-300"]
        InfoCmd["info() command<br/>Lines 303-341"]
        SetupCmd["setup() command<br/>Lines 344-409"]
    end

    subgraph "Configuration Construction"
        AnalyzeCmd -->|"creates"| KongConfigInst["KongConfig instance<br/>Lines 256-267"]
        KongConfigInst -->|"embeds"| GhidraConfigInst["GhidraConfig(install_dir)<br/>Line 257"]
        KongConfigInst -->|"embeds"| OutputConfigInst["OutputConfig(directory, formats)<br/>Lines 263-264"]
        KongConfigInst -->|"embeds"| LLMConfigInst["LLMConfig(provider, model, api_key, base_url, ...)<br/>Lines 258-262"]

        InfoCmd -->|"creates"| GhidraConfigInfo["GhidraConfig(install_dir)<br/>Line 310"]
        SetupCmd -->|"creates"| GhidraConfigSetup["GhidraConfig()<br/>Line 372"]
    end

    subgraph "Component Usage"
        KongConfigInst -->|"passed to"| SupervisorInit["Supervisor.__init__<br/>Line 290"]
        SupervisorInit -->|"accesses"| ConfigAttr["config.output<br/>config.ghidra<br/>config.llm<br/>config.headless<br/>config.verbose"]

        GhidraConfigInst -->|"used by"| GhidraClientInit["GhidraClient.__init__<br/>Lines 280-283"]
        GhidraConfigInfo -->|"used by"| GhidraClientInfo["GhidraClient (info)<br/>Lines 316-319"]

        LLMConfigInst -->|"used by"| CreateLLMClient["create_llm_client()<br/>Lines 56-74"]
        CreateLLMClient --> LLMClientInst["AnthropicClient or OpenAIClient"]
        LLMClientInst --> SupervisorInit
    end

    subgraph "Runtime Access"
        SupervisorInit -->|"stores"| SupervisorState["Supervisor.config"]
        SupervisorState -->|"accessed during"| Pipeline["Five-phase pipeline<br/>TRIAGE → ANALYSIS →<br/>CLEANUP → SYNTHESIS → EXPORT"]
        Pipeline -->|"reads"| OutputSettings["output.directory<br/>output.formats"]
        Pipeline -->|"reads"| LLMSettings["llm.provider<br/>llm.model<br/>llm.max_prompt_chars<br/>..."]
        Pipeline -->|"reads"| ExecutionMode["headless<br/>verbose"]
    end
```

**Configuration Lifecycle**:

1. **CLI Parsing**: Click framework extracts arguments and options.
2. **Object Construction**: Configuration objects created with CLI values, resolved LLM provider, and auto-detected Ghidra path.
3. **Validation**: Environment and file system checks, including API key presence and Ghidra installation.
4. **Component Initialization**: Config passed to `Supervisor` and `GhidraClient`. `create_llm_client()` uses `LLMConfig` to instantiate the correct LLM client.
5. **Runtime Access**: Pipeline phases read configuration as needed.
6. **Export**: `OutputConfig` determines which files to generate.

Sources: [kong/__main__.py:191-300](), [kong/__main__.py:303-341](), [kong/__main__.py:344-409](), [kong/__main__.py:56-74]()

---

## Persistent Configuration (SQLite)

Kong uses a SQLite database to store persistent configuration, primarily for the `setup` command. This allows users to set default LLM providers and custom LLM endpoint details that persist across sessions.

The database file is located at `~/.config/kong/config.db` by default, but can be overridden by the `KONG_CONFIG_DIR` environment variable [kong/db.py:12-13]().

```mermaid
graph TD
    User["User Interaction (kong setup)"]
    User --> CLI["kong/__main__.py:setup()"]
    CLI --> SaveSetup["kong/db.py:save_setup()"]
    SaveSetup --> WriteConfigs["kong/db.py:write_configs()"]
    WriteConfigs --> ConnectDB["_connect()"]
    ConnectDB --> SQLiteDB["~/.config/kong/config.db"]

    CLI --> ResolveProvider["kong/__main__.py:resolve_provider()"]
    ResolveProvider --> GetDefaultProvider["kong/db.py:get_default_provider()"]
    GetDefaultProvider --> ReadConfig["kong/db.py:read_config()"]
    ReadConfig --> SQLiteDB

    CLI --> GetEnabledProviders["kong/db.py:get_enabled_providers()"]
    GetEnabledProviders --> ReadConfig
    GetEnabledProviders --> SQLiteDB

    CLI --> GetCustomConfig["kong/db.py:get_custom_config()"]
    GetCustomConfig --> ReadConfig
    GetCustomConfig --> SQLiteDB
```

**Key Database Functions**:

- `_connect()`: Establishes a connection to the SQLite database and ensures the `config` table exists [kong/db.py:26-34]().
- `read_config(key: str)`: Retrieves a configuration value by key [kong/db.py:37-45]().
- `write_config(key: str, value: str)`: Stores or updates a single configuration key-value pair [kong/db.py:48-59]().
- `write_configs(pairs: dict[str, str])`: Stores or updates multiple configuration key-value pairs in a single transaction [kong/db.py:61-72]().
- `is_setup_complete()`: Checks if the initial setup wizard has been completed [kong/db.py:75]().
- `get_default_provider()`: Retrieves the user's default LLM provider [kong/db.py:78-86]().
- `get_enabled_providers()`: Retrieves a list of LLM providers enabled by the user [kong/db.py:89-97]().
- `get_custom_config()`: Retrieves custom LLM configuration settings (e.g., `base_url`, `model`) [kong/db.py:108-114]().
- `save_setup(...)`: A high-level function to save the results of the `setup` wizard, including enabled providers, default provider, and custom LLM settings [kong/db.py:117-130]().

Sources: [kong/db.py:1-130](), [kong/__main__.py:26](), [kong/__main__.py:94-126]()

---

## Setup Command Configuration

The `setup` command provides interactive configuration assistance:

```mermaid
flowchart TD
    Start["kong setup"]

    Start --> Banner["Print banner"]
    Banner --> CheckAPIKey{"Check API keys for<br/>Anthropic, OpenAI"}

    CheckAPIKey --> DisplayStatus["Display status (Found/Not set)"]
    DisplayStatus --> PromptEnabled["Prompt user to enable providers"]
    PromptEnabled --> PromptDefault["Prompt user for default provider"]

    PromptDefault --> HandleCustom{"If Custom provider selected"}
    HandleCustom --> PromptCustomURL["Prompt for custom_base_url"]
    HandleCustom --> PromptCustomModel["Prompt for custom_model"]
    HandleCustom --> PromptCustomAPIKey["Prompt for custom_api_key (optional)"]
    HandleCustom --> PromptCustomMaxPromptChars["Prompt for custom_max_prompt_chars"]
    HandleCustom --> PromptCustomMaxChunkFunctions["Prompt for custom_max_chunk_functions"]
    HandleCustom --> PromptCustomMaxOutputTokens["Prompt for custom_max_output_tokens"]

    PromptCustomOutputTokens --> SaveSetup["kong/db.py:save_setup()<br/>(enabled, default, custom_config)"]
    SaveSetup --> CheckGhidra["Check Ghidra installation<br/>GhidraConfig()"]

    CheckGhidra --> GhidraFound{"install_dir<br/>is not None?"}

    GhidraFound -->|"Yes"| DisplayPath["Display install path"]
    GhidraFound -->|"No"| PrintInstructions["Print installation<br/>instructions<br/>(brew/download)"]

    DisplayPath --> FinalCheck{"All configured?"}
    PrintInstructions --> FinalCheck

    FinalCheck -->|"Yes"| Success["Print success message:<br/>kong analyze <binary>"]
    FinalCheck -->|"No"| Warning["Print warning:<br/>dependencies missing"]
```

The `setup` command performs the following configuration tasks:

- **LLM Provider Selection**: Guides the user through enabling Anthropic, OpenAI, or a custom LLM provider, and setting a default.
- **API Key Management**: Checks for existing keys (from environment or `.env`), prompts for new keys, and validates format.
- **Custom LLM Configuration**: If `CUSTOM` provider is selected, prompts for `base_url`, `model`, `api_key`, and various token/chunk limits.
- **Ghidra Detection**: Auto-detects installation, provides platform-specific install instructions.
- **Persistent Storage**: Saves selected providers and custom LLM settings to the SQLite database via `save_setup()` [kong/db.py:117-130]().
- **Status Reporting**: Displays masked credentials and installation paths for verification.

Sources: [kong/__main__.py:344-409]()

---

## Configuration in Context Switching

Kong supports two execution modes (headless vs TUI) based on the `headless` configuration flag:

| Mode | Trigger | Configuration Impact |
|------|---------|---------------------|
| **Headless** | `--headless` flag | `config.headless = True`<br/>Uses `print_event` callback<br/>Outputs to console |
| **TUI** | Default (no flag) | `config.headless = False`<br/>Launches `KongApp`<br/>Interactive widget updates |

The mode selection occurs after configuration validation:

```python
if config.headless:
    supervisor.on_event(print_event)
    supervisor.run()
else:
    from kong.tui.app import KongApp
    app = KongApp(supervisor)
    app.run()
```
Sources: [kong/__main__.py:292-298]()

Both modes receive the same `Supervisor` instance with identical configuration, ensuring consistent analysis behavior regardless of UI choice.

Sources: [kong/__main__.py:292-298]()

---

## Summary

Kong's configuration system provides a flexible, layered approach to managing settings:

- **Hierarchical Structure**: `KongConfig` aggregates `GhidraConfig`, `OutputConfig`, and `LLMConfig`.
- **Priority Resolution**: CLI > Environment > `.env` > Persistent DB > Defaults.
- **Persistent Storage**: SQLite database stores user-defined defaults and custom LLM settings.
- **Validation Gates**: Multi-stage validation prevents runtime failures.
- **Mode Flexibility**: Single configuration model supports both headless and interactive modes.
- **Developer Experience**: `.env` file support and guided `setup` command simplify onboarding.

Sources: [kong/__main__.py](), [kong/banner.py:43-66](), [kong/config.py](), [kong/db.py]()

---

# Page: XDA ML Subsystem

# XDA ML Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [crates/kong-ml/src/detector.rs](crates/kong-ml/src/detector.rs)
- [crates/kong-ml/src/lib.rs](crates/kong-ml/src/lib.rs)
- [crates/kong-ml/tests/xda_integration.rs](crates/kong-ml/tests/xda_integration.rs)
- [tools/xda/configs/finetune.yaml](tools/xda/configs/finetune.yaml)
- [tools/xda/scripts/Dockerfile.corpus](tools/xda/scripts/Dockerfile.corpus)
- [tools/xda/scripts/build_corpus.sh](tools/xda/scripts/build_corpus.sh)
- [tools/xda/scripts/fetch_debian_pkgs.sh](tools/xda/scripts/fetch_debian_pkgs.sh)
- [tools/xda/src/finetune.py](tools/xda/src/finetune.py)

</details>



The **XDA (Cross-Design Architecture)** ML subsystem is a specialized machine learning component within Kong designed for **function boundary detection**. It addresses the "stripped binary" problem where symbol tables are missing, making it difficult for traditional disassemblers to identify where functions begin and end.

XDA uses a transformer-based architecture to perform sequence labeling on raw machine code bytes, classifying each byte as a non-function, function start, or function body.

### System Overview

The subsystem is split between a high-performance Rust inference engine (`kong-ml`) and a Python-based training and experimentation pipeline (`tools/xda`).

#### Component Interaction: Byte to Boundary
The following diagram illustrates how raw bytes from an `AmbiguousRegion` are transformed into `FunctionBoundary` entities.

**Diagram: XDA Inference Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (Rust)"
        A["AmbiguousRegion"] -- "raw bytes" --> B["ByteTokenizer"]
        B -- "Token IDs" --> C["XdaModel (Transformer)"]
        C -- "Logits" --> D["XdaDetector"]
        D -- "Softmax + Merge" --> E["BytePrediction"]
        E -- "Extraction" --> F["FunctionBoundary"]
    end

    subgraph "Natural Language Space"
        G["'Function Start'"]
        H["'Function Body'"]
        I["'Non-Function'"]
    end

    E -.-> G
    E -.-> H
    E -.-> I
```
**Sources:** [crates/kong-ml/src/detector.rs:4-24](), [crates/kong-ml/src/detector.rs:116-140]()

---

### Core Components

#### XDA Detector and Inference
The `XdaDetector` in the `kong-ml` crate manages the lifecycle of a prediction request. It implements a sliding window approach to handle binaries of arbitrary length.

*   **Sliding Window:** It processes bytes in windows (default 512 bytes) with a stride (default 256 bytes) to ensure context continuity at the edges of windows [crates/kong-ml/src/detector.rs:37-38]().
*   **Averaging Logic:** Overlapping predictions from the sliding windows are merged by averaging confidence scores before the final boundary extraction [crates/kong-ml/src/detector.rs:149-166]().
*   **Hardware Acceleration:** Inference supports **Metal** on macOS via the `candle-core` backend, falling back to CPU otherwise [crates/kong-ml/src/lib.rs:9-23]().

For implementation details on the Rust crate, see **[XDA Model Architecture and Inference](#11.1)**.

#### Training and Fine-tuning
The training pipeline uses PyTorch to train the transformer models. It supports pre-training on large corpora and fine-tuning for specific architectures.

*   **Class Weights:** To handle the imbalance between "function start" bytes (rare) and "function body" bytes (common), the trainer applies square-root dampened class weights [tools/xda/src/finetune.py:74-81]().
*   **Configuration:** Model hyperparameters (e.g., 12 layers, 768 hidden size) are defined in YAML configurations [tools/xda/configs/finetune.yaml:1-5]().

For the training workflow and optimization strategies, see **[XDA Training Pipeline](#11.2)**.

#### Corpus Generation
The subsystem includes automated scripts to build massive datasets of paired stripped and debug-info binaries.

*   **Synthetic Corpus:** `build_corpus.sh` uses `zig cc` or cross-gcc to compile diverse C sources at multiple optimization levels (`O0` to `Os`) [tools/xda/scripts/build_corpus.sh:89-108]().
*   **Debian Corpus:** `Dockerfile.corpus` and `fetch_debian_pkgs.sh` automate the extraction of binaries and their corresponding `.debug` files from Debian repositories [tools/xda/scripts/Dockerfile.corpus:7-30](), [tools/xda/scripts/fetch_debian_pkgs.sh:13-40]().

For details on dataset construction, see **[Corpus Generation](#11.3)**.

---

### Data Structures

The subsystem bridges raw binary data to semantic function structures used by the rest of the Kong pipeline.

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `AmbiguousRegion` | A block of bytes in a binary that lacks metadata. | [crates/kong-ml/src/detector.rs:4-4]() |
| `BytePrediction` | Per-byte label (0: non-func, 1: start, 2: body) and confidence. | [crates/kong-ml/src/detector.rs:19-24]() |
| `FunctionBoundary` | The final result containing start address, end address, and confidence. | [crates/kong-ml/src/detector.rs:4-4]() |

**Diagram: Training Data Preparation**
```mermaid
graph LR
    subgraph "Corpus Generation (Shell/Docker)"
        A["fetch_debian_pkgs.sh"] --> B["/out/pairs/"]
        C["build_corpus.sh"] --> B
    end

    subgraph "Dataset Entity Space (Python)"
        B --> D["ByteDataset"]
        D --> E["ByteTokenizer"]
        E --> F["train.json / val.json"]
    end

    subgraph "Model Space"
        F --> G["XdaModel (PyTorch)"]
    end
```
**Sources:** [tools/xda/scripts/fetch_debian_pkgs.sh:8-9](), [tools/xda/src/finetune.py:65-66](), [tools/xda/src/finetune.py:83-85]()

---

### Sub-Pages

1.  **[XDA Model Architecture and Inference](#11.1)**: Detailed look at the `kong-ml` crate, `XdaDetector`, and the Rust inference engine.
2.  **[XDA Training Pipeline](#11.2)**: Guide to training new models, loss functions, and the PyTorch implementation.
3.  **[Corpus Generation](#11.3)**: Technical details on `build_corpus.sh`, Debian package fetching, and dataset formatting.

**Sources:**
- [crates/kong-ml/src/detector.rs:1-210]()
- [crates/kong-ml/src/lib.rs:1-33]()
- [tools/xda/src/finetune.py:1-186]()
- [tools/xda/scripts/build_corpus.sh:1-110]()
- [tools/xda/scripts/fetch_debian_pkgs.sh:1-46]()
- [tools/xda/configs/finetune.yaml:1-24]()

---

# Page: XDA Model Architecture and Inference

# XDA Model Architecture and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/kong-ml/Cargo.toml](crates/kong-ml/Cargo.toml)
- [crates/kong-ml/src/config.rs](crates/kong-ml/src/config.rs)
- [crates/kong-ml/src/detector.rs](crates/kong-ml/src/detector.rs)
- [crates/kong-ml/src/lib.rs](crates/kong-ml/src/lib.rs)
- [crates/kong-ml/src/main.rs](crates/kong-ml/src/main.rs)
- [crates/kong-ml/src/model.rs](crates/kong-ml/src/model.rs)
- [crates/kong-ml/src/registry.rs](crates/kong-ml/src/registry.rs)
- [crates/kong-ml/src/tokenizer.rs](crates/kong-ml/src/tokenizer.rs)
- [crates/kong-ml/tests/xda_integration.rs](crates/kong-ml/tests/xda_integration.rs)
- [crates/kong-types/Cargo.toml](crates/kong-types/Cargo.toml)
- [crates/kong-types/src/binary.rs](crates/kong-types/src/binary.rs)
- [crates/kong-types/src/function.rs](crates/kong-types/src/function.rs)
- [crates/kong-types/src/lib.rs](crates/kong-types/src/lib.rs)
- [crates/kong-types/src/main.rs](crates/kong-types/src/main.rs)

</details>



The `kong-ml` crate provides a high-performance Rust implementation for function boundary detection using the XDA (Cross-Domain Analysis) transformer model. This subsystem is responsible for identifying function start and end points in binary regions where traditional symbolic analysis or heuristics (like those in Ghidra) might fail or produce ambiguous results.

## Overview and Purpose

XDA is a transformer-based architecture optimized for binary code. In Kong, it is used primarily during the triage and analysis phases to resolve `AmbiguousRegion` objects [crates/kong-ml/src/detector.rs:42-44](). The system tokenizes raw bytes, runs them through a specialized BERT-like model, and produces per-byte labels to identify function starts and bodies.

Key features of the implementation include:
*   **Hardware Acceleration**: Support for Apple Metal (GPU) and CPU backends via the `candle` framework [crates/kong-ml/src/lib.rs:9-23]().
*   **Multi-Architecture Support**: Pre-trained models for X86_64, Aarch64, ARM, and RISCV64 [crates/kong-types/src/binary.rs:7-12]().
*   **Sliding Window Inference**: Handles arbitrary length binary sections by processing overlapping windows [crates/kong-ml/src/detector.rs:78-100]().

**Sources:** [crates/kong-ml/src/lib.rs:1-23](), [crates/kong-ml/src/detector.rs:9-16](), [crates/kong-types/src/binary.rs:7-12]()

---

## Model Architecture

The XDA model is built upon the BERT architecture but specialized for binary byte-level sequences. It is implemented using the `candle` ML framework.

### Configuration and Hyperparameters
The `XdaConfig` struct defines the model dimensions. By default, it uses a 12-layer transformer with 768 hidden units and 12 attention heads [crates/kong-ml/src/config.rs:19-32]().

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `vocab_size` | 261 | 256 bytes + 5 special tokens [crates/kong-ml/src/tokenizer.rs:13-18]() |
| `hidden_size` | 768 | Dimension of the encoder layers |
| `num_labels` | 3 | Labels: 0 (Non-function), 1 (Start), 2 (Body) [crates/kong-ml/src/detector.rs:22]() |
| `max_position_embeddings` | 514 | 512 byte window + [CLS] and [SEP] tokens |

### Data Flow: Byte to Prediction
The following diagram illustrates how raw binary data is transformed into function boundaries within the `kong-ml` subsystem.

**Code Entity to ML Space Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (kong-types)"
        A["AmbiguousRegion"] --> B["bytes: Vec<u8>"]
    end

    subgraph "Natural Language Space (kong-ml)"
        B --> C["ByteTokenizer::encode"]
        C --> D["input_ids: Tensor"]
        D --> E["XdaModel::forward"]
        E --> F["logits: Tensor"]
        F --> G["Softmax / Predictions"]
    end

    subgraph "Code Entity Space (kong-types)"
        G --> H["FunctionBoundary"]
        H --> I["DetectionSource::Ml"]
    end
```

**Sources:** [crates/kong-ml/src/config.rs:7-32](), [crates/kong-ml/src/detector.rs:20-24](), [crates/kong-ml/src/tokenizer.rs:1-8]()

---

## Byte Tokenization

Unlike standard NLP models that use WordPiece or BPE, XDA uses a `ByteTokenizer`. This tokenizer treats every possible byte value (0-255) as a unique token, supplemented by five special control tokens [crates/kong-ml/src/tokenizer.rs:10-21]().

### Special Tokens
*   `pad_id` (256): Used to align sequences in a batch.
*   `cls_id` (257): Prepend to every sequence for classification tasks.
*   `sep_id` (258): Marks the end of the byte sequence.
*   `mask_id` (259): Used during pre-training.
*   `unk_id` (260): For unknown tokens.

The `encode` function wraps raw bytes in `[CLS]` and `[SEP]` tags and applies padding/truncation to a fixed `max_length` (typically 514) [crates/kong-ml/src/tokenizer.rs:30-42]().

**Sources:** [crates/kong-ml/src/tokenizer.rs:1-42]()

---

## Inference Pipeline

The `XdaDetector` manages the end-to-end inference process, including windowing, batching, and post-processing of results.

### 1. Sliding Window Generation
Because binary sections can be megabytes in size, the detector splits the input into overlapping windows.
*   **Window Size**: 512 bytes [crates/kong-ml/src/detector.rs:37]().
*   **Stride**: 256 bytes [crates/kong-ml/src/detector.rs:38]().

This overlap ensures that function boundaries occurring at the edge of one window are captured accurately by the next [crates/kong-ml/src/detector.rs:82-97]().

### 2. Batch Execution
The `run_batch` function converts these windows into tensors and executes the model on the `preferred_device` [crates/kong-ml/src/detector.rs:102-122](). It skips the `[CLS]` and `[SEP]` tokens when extracting the raw byte predictions [crates/kong-ml/src/detector.rs:126]().

### 3. Prediction Merging
Overlapping predictions are merged using an averaging strategy. For every byte in the original sequence, the detector tracks the sum of confidence scores for each of the 3 labels across all windows that covered that byte [crates/kong-ml/src/detector.rs:155-166]().

### 4. Boundary Extraction
The final step converts the merged byte labels into `FunctionBoundary` objects. A new boundary is started when a byte is labeled as `1` (Start) with confidence exceeding the `confidence_threshold` [crates/kong-ml/src/detector.rs:199-200]().

**Inference Orchestration Diagram**
```mermaid
sequenceDiagram
    participant R as AmbiguousRegion
    participant D as XdaDetector
    participant T as ByteTokenizer
    participant M as XdaModel

    R->>D: predict_region(region)
    D->>D: create_windows(bytes)
    loop For each Window
        D->>T: encode(window)
        T-->>D: input_ids
    end
    D->>M: forward(input_ids, mask)
    M-->>D: logits
    D->>D: merge_predictions(avg_scores)
    D->>D: extract_boundaries()
    D-->>R: Vec<FunctionBoundary>
```

**Sources:** [crates/kong-ml/src/detector.rs:58-75](), [crates/kong-ml/src/detector.rs:149-192](), [crates/kong-ml/src/detector.rs:194-209]()

---

## Model Registry and Loading

The `ModelRegistry` handles the discovery and loading of model weights (`.safetensors`) and configurations (`.json`) from the local filesystem [crates/kong-ml/src/registry.rs:11-14]().

### Model Resolution
Models are stored in a platform-specific data directory (e.g., `~/.local/share/kong/models`) and follow a specific naming convention:
*   **Weights**: `xda_{arch}.safetensors` [crates/kong-ml/src/registry.rs:77-78]()
*   **Config**: `xda_{arch}_config.json` [crates/kong-ml/src/registry.rs:80-82]()

The registry uses `VarBuilder::from_mmaped_safetensors` to efficiently load weights directly into memory-mapped tensors, minimizing RAM overhead [crates/kong-ml/src/registry.rs:56-62]().

**Sources:** [crates/kong-ml/src/registry.rs:16-38](), [crates/kong-ml/src/registry.rs:50-67]()

---

# Page: XDA Training Pipeline

# 11.2. XDA Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/xda/.python-version](tools/xda/.python-version)
- [tools/xda/README.md](tools/xda/README.md)
- [tools/xda/configs/finetune.yaml](tools/xda/configs/finetune.yaml)
- [tools/xda/configs/pretrain.yaml](tools/xda/configs/pretrain.yaml)
- [tools/xda/main.py](tools/xda/main.py)
- [tools/xda/pyproject.toml](tools/xda/pyproject.toml)
- [tools/xda/scripts/export_all.sh](tools/xda/scripts/export_all.sh)
- [tools/xda/scripts/finetune_all.sh](tools/xda/scripts/finetune_all.sh)
- [tools/xda/scripts/pretrain_all.sh](tools/xda/scripts/pretrain_all.sh)
- [tools/xda/scripts/train_all.sh](tools/xda/scripts/train_all.sh)
- [tools/xda/src/__init__.py](tools/xda/src/__init__.py)
- [tools/xda/src/build_dataset.py](tools/xda/src/build_dataset.py)
- [tools/xda/src/dataset.py](tools/xda/src/dataset.py)
- [tools/xda/src/export.py](tools/xda/src/export.py)
- [tools/xda/src/extract_labels.py](tools/xda/src/extract_labels.py)
- [tools/xda/src/finetune.py](tools/xda/src/finetune.py)
- [tools/xda/src/model.py](tools/xda/src/model.py)
- [tools/xda/src/pretrain.py](tools/xda/src/pretrain.py)
- [tools/xda/src/tokenizer.py](tools/xda/src/tokenizer.py)
- [tools/xda/tests/test_dataset.py](tools/xda/tests/test_dataset.py)
- [tools/xda/tests/test_extract_labels.py](tools/xda/tests/test_extract_labels.py)
- [tools/xda/tests/test_model.py](tools/xda/tests/test_model.py)
- [tools/xda/tests/test_tokenizer.py](tools/xda/tests/test_tokenizer.py)

</details>



This page details the process of training and fine-tuning the XDA transformer model for function boundary detection. This includes corpus generation, dataset preparation, pre-training, fine-tuning, and model export. The XDA model is a BERT-like architecture designed to classify each byte in a binary as either "non-function", "function start", or "function body".

## Overview of the Training Pipeline

The XDA training pipeline involves several stages to produce a robust function boundary detection model:

1.  **Corpus Generation**: Creating a large collection of binaries with ground truth function boundary information. This is covered in detail in [11.3. Corpus Generation]().
2.  **Dataset Preparation**: Processing the raw binaries and their ground truth labels into a format suitable for model training. This involves extracting byte sequences and corresponding labels, then chunking them into fixed-size windows.
3.  **Pre-training (Masked Byte Modeling)**: Training the XDA model on a large corpus using a self-supervised objective (Masked Byte Modeling). This helps the model learn general byte-level representations. This step is primarily for non-x86 architectures where pre-trained models might not be readily available.
4.  **Fine-tuning (Function Boundary Classification)**: Adapting the pre-trained or a scratch-initialized model to the specific task of function boundary detection using labeled data.
5.  **Export**: Saving the trained model in a format suitable for inference.

### XDA Model Architecture

The XDA model is based on a BERT encoder with a token classification head [tools/xda/src/model.py:35-46](). The `XdaConfig` dataclass [tools/xda/src/model.py:8-20]() defines the hyperparameters for the model, including `vocab_size` (261 for 256 byte values + 5 special tokens), `hidden_size`, `num_hidden_layers`, `num_attention_heads`, `intermediate_size`, `max_position_embeddings` (512 byte window + `[CLS]` + `[SEP]`), and `num_labels` (3 for non-function, function start, function body).

The `XdaModel` class [tools/xda/src/model.py:35-46]() consists of:
*   An `encoder` which is a `BertModel` from the Hugging Face `transformers` library [tools/xda/src/model.py:41]().
*   A `classifier` which is a 2-layer MLP (Multi-Layer Perceptron) with a GELU activation and dropout, mapping the encoder's hidden states to the `num_labels` logits [tools/xda/src/model.py:42-46]().

```mermaid
graph TD
    A[Input Bytes] --> B(ByteTokenizer)
    B --> C[Input IDs]
    C --> D[XdaModel]
    D -- "BertModel (Encoder)" --> E[Last Hidden State]
    E -- "nn.Linear" --> F[Classifier Hidden Layer]
    F -- "GELU, Dropout" --> G[Classifier Output Layer]
    G -- "nn.Linear" --> H[Logits (Batch, SeqLen, 3)]
    H --> I{Loss Function}
    I --> J[Optimizer]
    J --> D
```
**Diagram: XDA Model Architecture and Training Flow**
Sources: [tools/xda/src/model.py:35-46]()

## Dataset Preparation

The dataset preparation involves two main steps: extracting function boundaries from ELF binaries with DWARF debug information and then chunking these labeled bytes into fixed-size windows.

### 1. Extracting Function Boundaries

The `extract_function_boundaries` function [tools/xda/src/extract_labels.py:3-39]() uses `pyelftools` to parse ELF binaries and extract function start and end addresses from DWARF debug information.

```python
def extract_function_boundaries(elf_path: str) -> list[dict]:
    """Extract function start/end addresses from DWARF debug info.

    Returns list of {"name": str | None, "start": int, "end": int}.
    """
    # ... implementation details ...
```
Sources: [tools/xda/src/extract_labels.py:3-39]()

The `generate_byte_labels` function [tools/xda/src/extract_labels.py:41-73]() then takes the ELF path and the extracted boundaries to produce a byte sequence of the `.text` section and a corresponding list of labels. Each byte is labeled as:
*   `0`: non-function
*   `1`: function\_start
*   `2`: function\_body

```python
def generate_byte_labels(
    elf_path: str,
    boundaries: list[dict],
) -> tuple[bytes, list[int]]:
    """Generate per-byte labels for the .text section.

    Labels: 0 = non-function, 1 = function_start, 2 = function_body.
    Returns (text_section_bytes, labels).
    """
    # ... implementation details ...
```
Sources: [tools/xda/src/extract_labels.py:41-73]()

### 2. Chunking Labeled Bytes

The `chunk_labeled_bytes` function [tools/xda/src/dataset.py:7-25]() takes the `text_bytes` and `labels` and divides them into overlapping fixed-size windows. This is crucial for training the transformer model, which operates on fixed-length sequences.

*   `window_size`: The length of each chunk (e.g., 512 bytes).
*   `stride`: The overlap between consecutive chunks (e.g., 256 bytes).

The `ByteDataset` class [tools/xda/src/dataset.py:28-54]() is a PyTorch `Dataset` that prepares these chunks for the model. It tokenizes the raw bytes using `ByteTokenizer` [tools/xda/src/dataset.py:44]() and adds special tokens (`[CLS]`, `[SEP]`) and their corresponding attention masks. Labels for special tokens are set to `-100` so they are ignored by the `CrossEntropyLoss` [tools/xda/src/dataset.py:48]().

```mermaid
graph TD
    A[ELF Binary] --> B{extract_function_boundaries}
    B --> C[Function Boundaries (start, end, name)]
    C --> D{generate_byte_labels}
    D --> E[Text Section Bytes]
    D --> F[Per-byte Labels (0, 1, 2)]
    E & F --> G{chunk_labeled_bytes}
    G --> H[List of Chunks (bytes, labels)]
    H --> I[ByteDataset]
    I --> J[DataLoader]
```
**Diagram: Dataset Preparation Flow**
Sources: [tools/xda/src/extract_labels.py:3-73](), [tools/xda/src/dataset.py:7-54]()

## Pre-training

Pre-training uses a Masked Byte Modeling (MBM) objective, similar to Masked Language Modeling in BERT. This step is particularly useful for architectures where large pre-trained models are not readily available.

The `MaskedByteDataset` class [tools/xda/src/pretrain.py:18-56]() is responsible for creating masked inputs and labels for the MBM task. For each byte in a chunk, with a probability `mask_prob`, it is either replaced by a `[MASK]` token, a random byte, or left unchanged. The original byte is used as the label for the masked positions, while unmasked positions have their labels set to `-100`.

The `pretrain` function [tools/xda/src/pretrain.py:59-149]() orchestrates the pre-training process:
1.  Loads configuration from a YAML file (e.g., `configs/pretrain.yaml`).
2.  Initializes `MaskedByteDataset` and `DataLoader`.
3.  Initializes `XdaModel` with `num_labels` set to `tokenizer.vocab_size` for byte prediction [tools/xda/src/pretrain.py:95]().
4.  Sets up `AdamW` optimizer, `LinearLR` scheduler with warmup, and `CrossEntropyLoss` [tools/xda/src/pretrain.py:98-110]().
5.  Iterates through epochs, performing forward and backward passes, and saving checkpoints periodically [tools/xda/src/pretrain.py:116-148]().

The `scripts/pretrain_all.sh` script [tools/xda/scripts/pretrain_all.sh:1-47]() automates pre-training for `aarch64`, `arm`, and `riscv64` architectures. It uses `configs/pretrain.yaml` as the base configuration and saves checkpoints to `checkpoints/pretrain_{arch}/pretrain_final.pt`.

## Fine-tuning

Fine-tuning adapts the pre-trained model (or a model initialized from scratch) to the specific task of function boundary classification.

The `finetune` function [tools/xda/src/finetune.py:53-200]() handles the fine-tuning process:
1.  Loads configuration from a YAML file (e.g., `configs/finetune.yaml`).
2.  Determines the training device (CUDA, MPS, or CPU) [tools/xda/src/finetune.py:57-61]().
3.  Loads training and validation chunks from `train.json` and `val.json` files [tools/xda/src/finetune.py:64-65]().
4.  Calculates class weights for the `CrossEntropyLoss` to handle class imbalance (non-function bytes are much more common than function start/body bytes) [tools/xda/src/finetune.py:69-82]().
5.  Initializes `ByteDataset` and `DataLoader` for training and validation [tools/xda/src/finetune.py:84-95]().
6.  Initializes `XdaModel` with `num_labels=3` (non-function, function start, function body) [tools/xda/src/finetune.py:97-103]().
7.  Loads pre-trained weights if `pretrained_checkpoint` is specified in the config or if resuming from a checkpoint [tools/xda/src/finetune.py:106-119](). For pre-training, only the encoder weights are loaded [tools/xda/src/finetune.py:116]().
8.  Sets up `AdamW` optimizer, `LinearLR` scheduler with warmup, and `CrossEntropyLoss` with class weights [tools/xda/src/finetune.py:122-133]().
9.  Uses `torch.amp.GradScaler` for mixed-precision training if `fp16` is enabled [tools/xda/src/finetune.py:134-135]().
10. Logs training progress and validation metrics (precision, recall, F1-score) to TensorBoard using `SummaryWriter` [tools/xda/src/finetune.py:139-141]().
11. Evaluates the model on the validation set using the `evaluate` function [tools/xda/src/finetune.py:19-50]() at the end of each epoch.
12. Saves the best model checkpoint based on the F1-score for "function\_start" [tools/xda/src/finetune.py:190-193]().

The `evaluate` function [tools/xda/src/finetune.py:19-50]() calculates True Positives (TP), False Positives (FP), and False Negatives (FN) for each class (non-function, function start, function body) and then computes precision, recall, and F1-score.

The `scripts/finetune_all.sh` script [tools/xda/scripts/finetune_all.sh:1-70]() automates fine-tuning for `x86_64`, `aarch64`, `arm`, and `riscv64`.
*   For `x86_64`, it can optionally load a CUMLSec pre-trained checkpoint if `CUMLSEC_CHECKPOINT` is set [tools/xda/scripts/finetune_all.sh:43-45](). Otherwise, it trains from scratch.
*   For other architectures, it attempts to load the pre-training checkpoint generated by `pretrain_all.sh` [tools/xda/scripts/finetune_all.sh:47-50]().

```mermaid
graph TD
    A[Pre-trained Model (Encoder)] --> B[XdaModel (Fine-tuning)]
    C[Labeled Chunks (train.json, val.json)] --> D[ByteDataset]
    D --> E[DataLoader]
    E --> B
    B -- "Logits (Batch, SeqLen, 3)" --> F[CrossEntropyLoss (with class weights)]
    F --> G[Optimizer (AdamW)]
    G --> B
    B -- "Validation Data" --> H{evaluate}
    H --> I[Metrics (Precision, Recall, F1)]
    I --> J[TensorBoard]
    B -- "Best F1-score" --> K[Save Checkpoint (best.pt)]
```
**Diagram: Fine-tuning Process**
Sources: [tools/xda/src/finetune.py:53-200]()

## Export

After fine-tuning, the best model checkpoint is exported for inference. The `tools/xda/src/export.py` script (not fully provided but referenced) is responsible for this step. It typically involves loading the PyTorch model and saving its state dictionary in a format that can be easily loaded by the Rust inference engine (e.g., `safetensors`).

The `scripts/export_all.sh` script (not fully provided but referenced) automates the export process for all fine-tuned architectures.

## Configuration Files

The training and fine-tuning processes are configured via YAML files:

*   `configs/pretrain.yaml`: Defines model architecture and training parameters for pre-training.
    *   `model`: `hidden_size`, `num_hidden_layers`, `num_attention_heads`, `intermediate_size`.
    *   `training`: `epochs`, `batch_size`, `learning_rate`, `warmup_ratio`, `weight_decay`, `fp16`, `mask_probability`, `mask_token_ratio`.
    *   `output`: `checkpoint_dir`, `save_every_n_epochs`.
Sources: [tools/xda/configs/pretrain.yaml]()

*   `configs/finetune.yaml`: Defines model architecture and training parameters for fine-tuning.
    *   `model`: Same as pre-train.
    *   `training`: `epochs`, `batch_size`, `learning_rate`, `warmup_ratio`, `weight_decay`, `fp16`.
    *   `data`: `window_size`, `stride`.
    *   `output`: `checkpoint_dir`, `save_best`.
    *   `pretrained_checkpoint`: Path to a pre-trained model to initialize from.
Sources: [tools/xda/configs/finetune.yaml]()

Sources: [tools/xda/src/finetune.py:53-200](), [tools/xda/src/pretrain.py:59-149](), [tools/xda/src/dataset.py:7-54](), [tools/xda/src/extract_labels.py:3-73](), [tools/xda/src/model.py:8-46](), [tools/xda/configs/finetune.yaml](), [tools/xda/configs/pretrain.yaml](), [tools/xda/scripts/pretrain_all.sh:1-47](), [tools/xda/scripts/finetune_all.sh:1-70]()

---

# Page: Corpus Generation

# 11.3. Corpus Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tools/xda/scripts/Dockerfile.corpus](tools/xda/scripts/Dockerfile.corpus)
- [tools/xda/scripts/build_corpus.sh](tools/xda/scripts/build_corpus.sh)
- [tools/xda/scripts/convert_cumlsec.py](tools/xda/scripts/convert_cumlsec.py)
- [tools/xda/scripts/fetch_debian_pkgs.sh](tools/xda/scripts/fetch_debian_pkgs.sh)

</details>



This page details the process of generating training corpora for the XDA machine learning subsystem. The corpus generation involves two main approaches: compiling synthetic C binaries with varying optimization levels and extracting stripped binaries paired with their debug information from Debian packages. These processes are orchestrated by `build_corpus.sh`, `Dockerfile.corpus`, and `fetch_debian_pkgs.sh`.

## Synthetic Binary Corpus Generation

The `build_corpus.sh` script is responsible for cross-compiling a set of synthetic C programs for various architectures and optimization levels. This generates a diverse set of binaries, some with debug information and some stripped, which are crucial for training models that can handle different compilation scenarios.

### Implementation Details

The script takes two arguments: the target architecture (`ARCH`) and the output directory (`OUT`) [tools/xda/scripts/build_corpus.sh:9-10]().

1.  **Cross-Compiler Setup**:
    The script first determines the appropriate cross-compiler (`CC`) and `strip` utility based on the provided `ARCH` (e.g., `x86_64-linux-gnu-gcc` for `x86_64`) [tools/xda/scripts/build_corpus.sh:13-20](). It also supports using `zig cc` as a fallback if a native cross-compiler is not found [tools/xda/scripts/build_corpus.sh:22-28]().

2.  **Source File Generation**:
    It creates a temporary directory (`SOURCES_DIR`) and populates it with several C source files [tools/xda/scripts/build_corpus.sh:34-36](). These source files (`algorithms.c`, `string_ops.c`, `state_machine.c`) are designed to contain diverse programming constructs, including sorting algorithms, string manipulation, and state machines, to ensure a rich training dataset [tools/xda/scripts/build_corpus.sh:39-87]().

3.  **Compilation Loop**:
    For each generated source file, the script iterates through different GCC optimization levels (`O0`, `O1`, `O2`, `O3`, `Os`) [tools/xda/scripts/build_corpus.sh:90-91]().
    For each source and optimization level, two versions of the binary are produced:
    *   `_debug`: Compiled with debug symbols (`-g`) [tools/xda/scripts/build_corpus.sh:93, 101]().
    *   `_stripped`: A copy of the debug binary, then stripped of its symbols using `strip` (or `zig cc -s`) [tools/xda/scripts/build_corpus.sh:94-95, 98-99, 102-103]().

### Data Flow

```mermaid
graph TD
    A[Start build_corpus.sh] --> B{Determine Cross-Compiler};
    B --> C{Generate C Source Files};
    C --> D[Loop: For each Source File];
    D --> E[Loop: For each Optimization Level (O0-Os)];
    E --> F[Compile with -g: ${name}_${opt}_debug];
    F --> G[Copy to ${name}_${opt}_stripped];
    G --> H[Strip Symbols from ${name}_${opt}_stripped];
    H --> E;
    E --> D;
    D --> I[Corpus Built in OUT_DIR];

    subgraph "Source Files"
        C1[algorithms.c]
        C2[string_ops.c]
        C3[state_machine.c]
    end

    C --> C1;
    C --> C2;
    C --> C3;

    subgraph "Output Binaries"
        O1[${OUT}/${name}_${opt}_debug]
        O2[${OUT}/${name}_${opt}_stripped]
    end

    F --> O1;
    H --> O2;
```
**Diagram 1: Synthetic Corpus Generation Data Flow**

Sources:
*   [tools/xda/scripts/build_corpus.sh:1-110]()

## Debian Package Corpus Generation

The `Dockerfile.corpus` and `fetch_debian_pkgs.sh` work together to create a corpus of real-world binaries extracted from Debian packages. This process focuses on obtaining stripped binaries and their corresponding debug symbol files, which are essential for training models to recover information from stripped executables.

### `Dockerfile.corpus`

This Dockerfile sets up a Debian `bookworm` environment with necessary tools like `file`, `binutils`, `coreutils`, `grep`, `tar`, `curl`, `wget`, `openssh-client`, `openssl`, `sqlite3`, `lua5.4`, `vim-tiny`, `tmux`, and `git` [tools/xda/scripts/Dockerfile.corpus:7-15]().
Crucially, it adds the `bookworm-debug` repository and installs debug symbol packages (`*-dbgsym`) for many common utilities [tools/xda/scripts/Dockerfile.corpus:21-28](). This ensures that when `fetch_debian_pkgs.sh` runs, it can find the debug information for the stripped binaries.
The `fetch_debian_pkgs.sh` script is copied into the Docker image as `/extract.sh` and set as the default command [tools/xda/scripts/Dockerfile.corpus:32-35]().

### `fetch_debian_pkgs.sh`

This script runs inside the Docker container created by `Dockerfile.corpus`. Its purpose is to find ELF binaries in standard system paths (`/usr/bin/*`, `/usr/sbin/*`, `/usr/lib/*/lib*.so*`) and pair them with their corresponding debug symbol files.

### Implementation Details

1.  **Output Directory**: It creates an output directory `/out/pairs` inside the container, which is typically mounted to a host directory during `docker run` [tools/xda/scripts/fetch_debian_pkgs.sh:8-9]().
2.  **Binary Discovery**: It iterates through common binary paths to find potential ELF executables and shared libraries [tools/xda/scripts/fetch_debian_pkgs.sh:14](). It uses the `file` command to confirm if a file is an ELF binary [tools/xda/scripts/fetch_debian_pkgs.sh:18-19]().
3.  **Debug Info Lookup**: For each ELF binary, it attempts to locate its debug information:
    *   First, it checks the standard Debian debug path: `/usr/lib/debug/<original-path>.debug` [tools/xda/scripts/fetch_debian_pkgs.sh:23]().
    *   If not found, it tries to locate debug info based on the `Build ID` embedded in the binary. It extracts the `Build ID` using `readelf` and constructs the path `/usr/lib/debug/.build-id/<prefix>/<suffix>.debug` [tools/xda/scripts/fetch_debian_pkgs.sh:26-31]().
4.  **Pairing and Copying**: If both the binary and its debug information are found, they are copied into a dedicated subdirectory within `/out/pairs/` named after the binary (e.g., `/out/pairs/coreutils/binary` and `/out/pairs/coreutils/debug`) [tools/xda/scripts/fetch_debian_pkgs.sh:34-38]().

### Data Flow

```mermaid
graph TD
    A[Host: docker build -f Dockerfile.corpus] --> B[Docker Image: debian:bookworm];
    B --> C[Docker Image: apt-get update & install tools];
    C --> D[Docker Image: Add bookworm-debug repo];
    D --> E[Docker Image: apt-get install *-dbgsym];
    E --> F[Docker Image: COPY fetch_debian_pkgs.sh /extract.sh];
    F --> G[Host: docker run -v /host/corpus:/out xda-corpus];
    G --> H[Container: /extract.sh starts];
    H --> I[Container: Loop through /usr/bin, /usr/sbin, /usr/lib];
    I --> J{Is file an ELF binary?};
    J -- Yes --> K{Find debug info: /usr/lib/debug/<path>.debug};
    K -- Not found --> L{Find debug info: /usr/lib/debug/.build-id/<id>.debug};
    L -- Found --> M[Create /out/pairs/<binary_name>];
    M --> N[Copy binary to /out/pairs/<binary_name>/binary];
    N --> O[Copy debug info to /out/pairs/<binary_name>/debug];
    O --> I;
    J -- No --> I;
    K -- Not found --> I;
    L -- Not found --> I;
    I --> P[Container: Extraction Complete];
    P --> Q[Host: Corpus available in /host/corpus];

    subgraph "Dockerfile.corpus"
        B; C; D; E; F;
    end

    subgraph "fetch_debian_pkgs.sh"
        H; I; J; K; L; M; N; O; P;
    end
```
**Diagram 2: Debian Package Corpus Generation Data Flow**

Sources:
*   [tools/xda/scripts/Dockerfile.corpus:1-36]()
*   [tools/xda/scripts/fetch_debian_pkgs.sh:1-46]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARKS.md](BENCHMARKS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [crates/kong-ml/src/detector.rs](crates/kong-ml/src/detector.rs)
- [crates/kong-ml/src/lib.rs](crates/kong-ml/src/lib.rs)
- [crates/kong-ml/tests/xda_integration.rs](crates/kong-ml/tests/xda_integration.rs)
- [kong/__main__.py](kong/__main__.py)
- [kong/agent/analyzer.py](kong/agent/analyzer.py)
- [kong/agent/supervisor.py](kong/agent/supervisor.py)
- [kong/llm/client.py](kong/llm/client.py)
- [kong/llm/usage.py](kong/llm/usage.py)
- [kong/patterns/bogus_cf.md](kong/patterns/bogus_cf.md)
- [kong/patterns/cff.md](kong/patterns/cff.md)
- [kong/patterns/instruction_sub.md](kong/patterns/instruction_sub.md)
- [kong/patterns/string_encrypt.md](kong/patterns/string_encrypt.md)
- [kong/patterns/vmprotect.md](kong/patterns/vmprotect.md)
- [kong/symbolic/__init__.py](kong/symbolic/__init__.py)
- [kong/symbolic/dead_code.py](kong/symbolic/dead_code.py)
- [tests/test_agent_analyzer.py](tests/test_agent_analyzer.py)
- [tests/test_agent_supervisor.py](tests/test_agent_supervisor.py)
- [tests/test_llm_client.py](tests/test_llm_client.py)

</details>



This glossary defines technical terms, domain concepts, and codebase-specific jargon used within Kong. It serves as a reference for engineers to map high-level reverse engineering concepts to their specific implementations in the Kong source code.

## Core System Terms

### Supervisor
The central orchestrator of the analysis pipeline. It manages the transition between the five phases (Triage, Analysis, Cleanup, Synthesis, Export) and handles event dispatching to the UI [kong/agent/supervisor.py:47-54]().
*   **Implementation**: `Supervisor` class [kong/agent/supervisor.py:56-147]().
*   **Data Flow**: Orchestrates data between `TriageAgent`, `Analyzer`, and `SemanticSynthesizer`.

### Triage
The first phase of the pipeline where the binary is indexed. It involves enumerating functions, matching signatures, and determining the optimal analysis order [kong/agent/supervisor.py:149-198]().
*   **Implementation**: `TriageAgent` [kong/agent/triage.py:19]().

### Bottom-Up Analysis
A strategy where functions are analyzed starting from the "leaves" of the call graph (functions that call no others) and moving toward the entry point. This ensures that when a caller is analyzed, its callees have already been named and typed, providing better context for the LLM [README.md:39-40]().

### Work Item
A unit of work representing a single function to be analyzed, including its address, original name, and identified callers/callees [kong/agent/queue.py:17]().

---

## Analysis & LLM Concepts

### Context Window (Rich Context)
The specific set of data sent to the LLM to analyze a function. Unlike simple decompiler output, Kong's context includes cross-references (XRefs), string references, and snippets of callers/callees [kong/agent/analyzer.py:134-143]().
*   **Implementation**: `AnalysisContext` dataclass [kong/agent/analyzer.py:134-143]().

### Agentic Deobfuscation
A specialized sub-pipeline that uses an LLM in a tool-use loop to identify and remove obfuscation patterns (like control flow flattening or string encryption) before final analysis [README.md:44-44](), [kong/agent/analyzer.py:179-182]().

### Synthesis
The phase where global consistency is enforced. It unifies variable names across function boundaries and builds complex struct definitions based on observed memory access patterns [kong/agent/supervisor.py:255-273]().
*   **Implementation**: `SemanticSynthesizer` [kong/synthesis/semantic.py:29]().

### Syntactic Normalization
A preprocessing step that cleans up Ghidra decompiler artifacts (e.g., resolving negative literals, removing dead assignments) to reduce token noise for the LLM [README.md:43-43]().
*   **Implementation**: `normalize` function [kong/normalizer/syntactic.py:28]().

---

## Machine Learning (XDA) Terms

### XDA (Cross-Domain Analysis)
The transformer-based ML subsystem used for identifying function boundaries in stripped binaries where Ghidra's standard analysis might fail [README.md:11.1]().
*   **Implementation**: `XdaModel` [crates/kong-ml/src/model.rs:6]() and `XdaDetector` [crates/kong-ml/src/detector.rs:9]().

### Sliding Window Inference
The process of moving a fixed-size window (e.g., 512 bytes) across a binary region to perform byte-level classification, then merging the results [crates/kong-ml/src/detector.rs:37-38]().

---

## Code Entity Mapping Diagrams

### Analysis Pipeline Flow
This diagram maps the natural language phases of the analysis to the specific classes and methods that execute them.

```mermaid
graph TD
    subgraph "Supervisor Loop [kong/agent/supervisor.py]"
        Start["run()"] --> Triage["_run_triage()"]
        Triage --> Analysis["_run_analysis()"]
        Analysis --> Cleanup["_run_cleanup()"]
        Cleanup --> Synthesis["_run_synthesis()"]
        Synthesis --> Export["_run_export()"]
    end

    Triage -.-> TriageAgent["TriageAgent.run() [kong/agent/triage.py]"]
    Analysis -.-> AnalyzerInst["Analyzer.analyze() [kong/agent/analyzer.py]"]
    Synthesis -.-> SemSyn["SemanticSynthesizer.run() [kong/synthesis/semantic.py]"]
    Export -.-> ExpSrc["export_source() [kong/export/source.py]"]
```
Sources: [kong/agent/supervisor.py:116-147](), [README.md:76-114]()

### LLM Interaction Architecture
This diagram bridges the concept of "LLM Analysis" to the specific client implementations and data structures.

```mermaid
graph LR
    subgraph "Logic Space"
        Analyzer["Analyzer [kong/agent/analyzer.py]"]
        Context["AnalysisContext"]
    end

    subgraph "Provider Space"
        Protocol["LLMClient (Protocol)"]
        Anthropic["AnthropicClient [kong/llm/client.py]"]
        OpenAI["OpenAIClient [kong/llm/openai_client.py]"]
    end

    subgraph "Data Space"
        Response["LLMResponse [kong/agent/analyzer.py]"]
        Usage["TokenUsage [kong/llm/usage.py]"]
    end

    Analyzer -->|builds| Context
    Analyzer -->|calls| Protocol
    Protocol <|-- Anthropic
    Protocol <|-- OpenAI
    Anthropic -->|returns| Response
    Anthropic -->|updates| Usage
```
Sources: [kong/agent/analyzer.py:61-82](), [kong/agent/analyzer.py:146-164](), [kong/llm/client.py:25-46](), [kong/llm/usage.py:74-101]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **XRef** | Cross-reference; a link showing where a function or data is used. | [kong/ghidra/types.py:20]() |
| **Thunk** | A small piece of code used to jump to another function (often for shared libraries). | [kong/ghidra/types.py:12]() |
| **Stripped** | A binary with symbol tables and debug information removed. | [README.md:19-20]() |
| **Writeback** | The process of committing LLM-generated names and types back into the Ghidra database. | [kong/agent/analyzer.py:189-206]() |
| **Confidence** | A 0-100 score returned by the LLM indicating its certainty in the analysis. | [kong/agent/analyzer.py:89-89]() |
| **Token Usage** | Tracking of input/output tokens to calculate API costs. | [kong/llm/usage.py:56-71]() |

Sources: [kong/agent/analyzer.py:89-206](), [kong/ghidra/types.py:12-20](), [kong/llm/usage.py:56-71](), [README.md:19-20]()