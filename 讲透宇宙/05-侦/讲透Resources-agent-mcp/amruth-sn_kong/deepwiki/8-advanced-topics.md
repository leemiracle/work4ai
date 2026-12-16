<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 8 Advanced Topics · fetched 2026-11-16 -->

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

