<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 3 System Architecture · fetched 2026-11-16 -->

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

