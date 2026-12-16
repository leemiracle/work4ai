<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 12 Glossary · fetched 2026-11-16 -->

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