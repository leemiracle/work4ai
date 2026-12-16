<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 4 Core Components · fetched 2026-11-16 -->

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

