<!-- source: DeepWiki mcp.deepwiki.com · repo llnl/OGhidra · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java](OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java)
- [README.md](README.md)
- [benchmark/metrics/evaluator.py](benchmark/metrics/evaluator.py)
- [src/_execution_agent_rank_method.py](src/_execution_agent_rank_method.py)
- [src/active_session.py](src/active_session.py)
- [src/bridge.py](src/bridge.py)
- [src/context_manager.py](src/context_manager.py)
- [src/coverage_tracker.py](src/coverage_tracker.py)
- [src/external_client.py](src/external_client.py)
- [src/memory_models.py](src/memory_models.py)
- [src/session_compactor.py](src/session_compactor.py)
- [src/session_store.py](src/session_store.py)
- [tests/analyze_logs.py](tests/analyze_logs.py)
- [tests/read_log.py](tests/read_log.py)
- [tests/test_coverage_tracker.py](tests/test_coverage_tracker.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and domain concepts used throughout OGhidra. It serves as a reference for onboarding engineers to understand how high-level concepts map to specific implementation details in the source code.

## Core System Concepts

### Agentic Loop
The iterative process where the system moves through planning, execution, and review phases. Unlike a simple request-response model, the Agentic Loop allows the AI to refine its plan based on actual data retrieved from Ghidra before providing a final answer.
*   **Implementation**: Controlled by the `Bridge` class in `src/bridge.py`.
*   **Sources**: [src/bridge.py:45-47](), [README.md:45-47]()

### Phase (Planning/Execution/Review)
The distinct stages of the processing pipeline. 
1.  **Planning**: The LLM generates a multi-step strategy.
2.  **Execution**: The system performs tool calls (e.g., decompilation, cross-reference lookups).
3.  **Review**: The LLM synthesizes results and determines if the task is complete or requires another loop.
*   **Implementation**: `OllamaClient.generate_with_phase` or `ExternalClient.generate` with the `phase` parameter.
*   **Sources**: [src/ollama_client.py:150-160](), [src/external_client.py:130-159](), [README.md:33-43]()

### Bridge
The central orchestrator of the Python application. It manages the lifecycle of a user query, coordinates between the LLM clients and the Ghidra client, and maintains the session state.
*   **Implementation**: `class Bridge` in `src/bridge.py`.
*   **Sources**: [src/bridge.py:64-115]()

### GhidraMCP
A Ghidra plugin that implements an HTTP server to expose Ghidra's internal Java API as a set of RESTful endpoints. It acts as the "Model Context Protocol" (MCP) layer for the binary analysis environment.
*   **Implementation**: `class GhidraMCPPlugin` in `OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java`.
*   **Sources**: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:81-111]()

---

## Context and Memory Management

### CAG (Cache-Augmented Generation)
A system that optimizes LLM performance by maintaining a local cache of Ghidra data (Knowledge Cache) and session history (Session Cache). This reduces redundant tool calls and helps stay within token limits.
*   **Implementation**: `CAGManager` class.
*   **Sources**: [src/bridge.py:160-168]()

### RAG (Retrieval-Augmented Generation)
The use of vector embeddings to search and retrieve relevant past analysis or documentation to inform the current prompt.
*   **Implementation**: Handled via `OllamaClient.embed()` and session history storage.
*   **Sources**: [src/ollama_client.py:280-300](), [README.md:155-156]()

### Context Budget
The maximum number of tokens or characters allocated for a single LLM request. The system dynamically partitions this budget between system prompts, history, and tool results.
*   **Implementation**: `class ContextBudget` in `src/context_manager.py`.
*   **Sources**: [src/context_manager.py:186-200]()

### Session Compactor
A utility that reduces the size of the conversation history by pruning less relevant messages or summarizing older interactions to fit within the `ContextBudget`.
*   **Implementation**: `class SessionCompactor` in `src/session_compactor.py`.
*   **Sources**: [src/bridge.py:36-37](), [src/bridge.py:149-156]()

### Smart Truncation / Tiered Context
A strategy where recent tool results are kept in full detail, while older results are either summarized or truncated to references (IDs).
*   **Implementation**: `ContextManager.get_display_content` with `detail_level`.
*   **Sources**: [src/context_manager.py:47-57](), [src/context_manager.py:135-146]()

### Result Cache
A storage mechanism for tool outputs that allows the system to refer back to previous data without re-executing expensive Ghidra operations.
*   **Implementation**: `class ResultCache` in `src/context_manager.py`.
*   **Sources**: [src/context_manager.py:59-71]()

---

## Analysis and Tracking

### LeadTracker
A system for managing "leads" or points of interest discovered during analysis (e.g., a suspicious string or a function called near a crypto API). It maintains a priority queue for the agent to investigate.
*   **Implementation**: `class LeadTracker` in `src/lead_tracker.py`.
*   **Sources**: [src/bridge.py:40](), [src/bridge.py:180-190]()

### CoverageTracker
A security-focused checklist that tracks which parts of a standard analysis workplan (like MITRE ATT&CK patterns) have been completed for a given binary.
*   **Implementation**: `class CoverageTracker` in `src/coverage_tracker.py`.
*   **Sources**: [src/bridge.py:39](), [src/bridge.py:180-190]()

### ExecutionGate
A safety and control mechanism that triggers specific actions or stops the loop based on events, such as a tool returning an error or a specific pattern being found.
*   **Implementation**: `class ExecutionGatekeeper` in `src/execution_gate.py`.
*   **Sources**: [src/bridge.py:32-34]()

### Ranking
The process of using the LLM to filter large tool outputs (e.g., a list of 500 functions) down to the most relevant items based on the current goal.
*   **Implementation**: `_execution_agent_rank` function.
*   **Sources**: [src/_execution_agent_rank_method.py:6-18]()

---

## Data Structures and Mapping

### Bridge Architecture: Code to Concept Mapping
The following diagram maps high-level system components to their respective classes and files in the codebase.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User)"
        U["User Query"]
    end

    subgraph "Python Logic Space (Bridge)"
        B["Bridge (src/bridge.py)"]
        CP["CommandParser (src/command_parser.py)"]
        CM["ContextManager (src/context_manager.py)"]
        SM["SessionMemory (src/models/memory.py)"]
    end

    subgraph "Ghidra Entity Space (Plugin)"
        GP["GhidraMCPPlugin (GhidraMCPPlugin.java)"]
        HE["HTTP Endpoints (/methods, /decompile)"]
    end

    U --> B
    B --> CP
    B --> CM
    B --> SM
    B -- "HTTP Requests" --> HE
    HE --> GP
```
*   **Sources**: [src/bridge.py:64-115](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:158-163]()

### Session Data Flow
The flow of data from a live session into persistent storage.

**Session Persistence Mapping**
```mermaid
graph LR
    subgraph "Runtime Objects"
        AS["ActiveSessionManager (src/active_session.py)"]
        SR["SessionRecord (src/memory_models.py)"]
        TR["ToolCallRecord (src/memory_models.py)"]
    end

    subgraph "Storage Layer"
        HS["SessionHistoryStore (src/session_store.py)"]
        JL["JSONL File (session_history.jsonl)"]
    end

    AS --> SR
    SR --> TR
    AS -- "save_session()" --> HS
    HS -- "model_dump_json()" --> JL
```
*   **Sources**: [src/active_session.py:12-15](), [src/memory_models.py:34-45](), [src/session_store.py:21-28]()

---

## Evaluation and Benchmarking

### SemanticEvaluator
The core engine for measuring the quality of AI-generated function summaries against ground truth.
*   **Implementation**: `class SemanticEvaluator` in `benchmark/metrics/evaluator.py`.
*   **Sources**: [benchmark/metrics/evaluator.py:89-101]()

### Combined Score
A weighted metric calculated as: 35% BERTScore + 35% SentenceBERT + 15% ROUGE-L + 15% LLM-as-Judge.
*   **Implementation**: `EvaluationResult.combined_score` property.
*   **Sources**: [benchmark/metrics/evaluator.py:39-56]()

### BERTScore / SentenceBERT / ROUGE-L
*   **BERTScore**: Uses contextual embeddings to find similarity.
*   **SentenceBERT (SBERT)**: Uses cosine similarity of sentence-level embeddings.
*   **ROUGE-L**: Measures the longest common subsequence between texts.
*   **Sources**: [benchmark/metrics/evaluator.py:134-155]()

### LLM-as-Judge
A method where a highly capable LLM (like GPT-4 or a large local model) acts as a qualitative evaluator of another model's output.
*   **Sources**: [benchmark/metrics/evaluator.py:157-164]()

---

## Security Domain Terms

*   **PEB Walking**: A technique used by malware to find the base address of system modules (like `kernel32.dll`) by traversing the Process Environment Block, avoiding the use of standard APIs like `GetModuleHandle`.
*   **API Hashing**: Obfuscating which system APIs a program uses by storing hashes of the function names instead of strings and resolving them at runtime.
*   **MITRE ATT&CK**: A globally accessible knowledge base of adversary tactics and techniques based on real-world observations.
*   **Smart Enumeration**: The automated process of identifying and categorizing binary features (strings, imports, functions) to build a queryable knowledge graph.
*   **Sources**: [README.md:25-26](), [src/_execution_agent_rank_method.py:50-53]()