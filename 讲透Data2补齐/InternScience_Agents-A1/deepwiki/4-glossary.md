<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · page 4 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/IF/README.md](evaluation/IF/README.md)
- [evaluation/MLE/README.md](evaluation/MLE/README.md)
- [evaluation/Science/README.md](evaluation/Science/README.md)
- [evaluation/Search/README.md](evaluation/Search/README.md)
- [evaluation/Search/inference/agent.py](evaluation/Search/inference/agent.py)
- [evaluation/Search/judger/judge.py](evaluation/Search/judger/judge.py)
- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



This page provides definitions and technical context for codebase-specific terms, abbreviations, and domain concepts utilized in the **Agents-A1** repository. It serves as a reference for onboarding engineers to understand the architectural components, evaluation metrics, and external service integrations.

## Core Architectural Terms

### Agent Horizon
The "horizon" refers to the maximum length and complexity of agentic trajectories the model can handle while maintaining coherence. Agents-A1 scales this to an average of **45K tokens** [README.md:31-31](). This is achieved via a long-horizon knowledge-action infrastructure that integrates external knowledge, observations, and verifier outcomes [README.md:31-31]().

### Multi-Teacher Domain-Routed On-Policy Distillation
A training stage where knowledge is transferred from specialized domain-level teacher models to a unified student model [README.md:31-31](). It utilizes **Salient Vocabulary Alignment** to improve transfer efficiency across six heterogeneous domains [README.md:31-31]().

### Solution Tree Navigation (MLE)
In Machine Learning Engineering tasks, the agent treats optimization as a growing tree of solution nodes [evaluation/MLE/README.md:90-94]().
*   **Root Node**: Created by `write_full_code` when starting a fresh line of attack [evaluation/MLE/README.md:110-110]().
*   **Child Node**: Created by `patch_code` for incremental refinement [evaluation/MLE/README.md:111-111]().
*   **Observation**: Attached to a node after `execute_code`, including stdout, metrics, and artifacts [evaluation/MLE/README.md:93-94]().

### Multi-Turn ReAct Loop
The reasoning framework used in the search evaluation pipeline, following a "Reasoning + Acting" cycle [evaluation/Search/README.md:3-3]().

**Natural Language to Code Entity Space: Search Inference**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Question"]
        B["Tool Execution"]
        C["Reasoning Chain"]
        D["Final Answer"]
    end

    subgraph "Code Entity Space (evaluation/Search/)"
        direction LR
        E["MultiTurnReactAgent"] --> F["call_server()"]
        F --> G["OpenAI Client"]
        E --> H["TOOL_MAP"]
        H --> I["Visit()"]
        H --> J["Search()"]
        H --> K["PythonInterpreter()"]
        E --> L["_extract_reasoning()"]
        E --> M["<answer> tags"]
    end

    A -.-> E
    B -.-> H
    C -.-> L
    D -.-> M
```
**Sources:** [evaluation/Search/README.md:134-138](), [evaluation/Search/inference/agent.py:30-35](), [evaluation/Search/inference/agent.py:44-57](), [evaluation/Search/inference/agent.py:60-60]()

## Benchmark Definitions

### Long-Horizon Search Benchmarks
| Term | Definition | Source |
| :--- | :--- | :--- |
| **GAIA** | General AI Assistant benchmark focusing on tasks requiring tool use and multi-modality. | [evaluation/Search/README.md:7-7]() |
| **BrowseComp** | Web browsing comprehension benchmark. Uses a `retry@5` strategy and 300-call limit. | [evaluation/Search/README.md:8-13]() |
| **SEAL-0** | Search-augmented evaluation benchmark. | [evaluation/Search/README.md:10-10]() |
| **XBench** | Cross-lingual deep search benchmark (English/Chinese). | [evaluation/Search/README.md:11-11]() |

### Scientific & Engineering Benchmarks
| Term | Definition | Source |
| :--- | :--- | :--- |
| **MLE-bench Lite** | 22 Kaggle competitions spanning vision, NLP, and tabular data to test ML engineering. | [evaluation/MLE/README.md:21-23]() |
| **HLE w/ tools** | Humanity's Last Exam; evaluated using a tool-augmented pipeline (search, visit, code, scholar). | [evaluation/Science/README.md:10-19]() |
| **HiPhO / FS-O / FS-R** | Frontier science benchmarks (Olympiad and Research levels) using unified inference parameters. | [evaluation/Science/README.md:27-70]() |
| **MatTools** | Materials science benchmark utilizing a `pymatgen` source corpus. | [evaluation/Tools/README.md:14-14]() |
| **$\tau^2$-Bench** | Conversational agent evaluation across airline, retail, and telecom domains. | [evaluation/Tools/README.md:13-13]() |

## Tooling & Infrastructure Components

### External Services
*   **Serper**: Provides the backend for the `google_search` and `scholar` tools [evaluation/Search/README.md:37-37]().
*   **Jina**: Used for web page content extraction and markdown conversion in `tool_visit.py` [evaluation/Search/README.md:38-38]().
*   **SandboxFusion**: A sandboxed environment for executing Python code safely via `tool_python.py` [evaluation/Search/README.md:39-39]().

### MLE Harness Tools
The `evaluation/MLE/` harness defines specific code-manipulation tools:
*   `write_full_code`: Creates a new script [evaluation/MLE/README.md:110-110]().
*   `patch_code`: Applies localized edits [evaluation/MLE/README.md:111-111]().
*   `analyze`: Spawns a sub-agent for isolated data investigation [evaluation/MLE/README.md:123-123]().
*   `write_notes`: Persistent memory that survives context compaction [evaluation/MLE/README.md:121-121]().

**Natural Language to Code Entity Space: Evaluation Judger**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Judge Model Selection"]
        B["Correctness Logic"]
        C["Dataset-Specific Rubric"]
    end

    subgraph "Code Entity Space (evaluation/Search/judger/)"
        D["resolve_judge()"]
        E["is_correct_judgement()"]
        F["call_llm_judge()"]
        
        subgraph "Internal Parsers"
            G["_judge_xbench()"]
            H["_judge_hle()"]
            I["_judge_browsecomp()"]
        end
    end

    A --> D
    B --> E
    C --> F
    F --> G
    F --> H
    F --> I
```
**Sources:** [evaluation/Search/judger/judge.py:62-63](), [evaluation/Search/judger/judge.py:66-92](), [evaluation/Search/judger/judge.py:95-135]()

## Metrics & Parameters

### Inference Hyperparameters
The codebase frequently refers to "Qwen3.5 aligned" parameters [evaluation/IF/README.md:16-24]():
*   `temperature`: Typically 1.0 for IF/MLE and 0.6 for Search/Science [evaluation/IF/README.md:18-18](), [evaluation/Search/inference/agent.py:97-97]().
*   `presence_penalty`: Set to 1.5 to reduce repetition in long-horizon tasks [evaluation/IF/README.md:22-22]().
*   `top_k`: Usually set to 20 [evaluation/IF/README.md:20-20]().

### Performance Metrics
*   **Medal Rate**: The primary metric for MLE-bench, representing the fraction of tasks earning a Kaggle gold, silver, or bronze medal [evaluation/MLE/README.md:75-75]().
*   **Pass@k**: Used in search benchmarks (specifically `retry@5` for BrowseComp) [evaluation/Search/README.md:13-13]().
*   **SOTA**: "State of the Art" performance, claimed for Agents-A1 on Seal-0, HiPhO, and IFEval [README.md:47-47]().

**Sources:**
* [README.md:31-31]()
* [README.md:47-47]()
* [evaluation/Search/README.md:3-39]()
* [evaluation/Search/inference/agent.py:30-102]()
* [evaluation/Search/judger/judge.py:62-135]()
* [evaluation/MLE/README.md:21-123]()
* [evaluation/IF/README.md:16-24]()
* [evaluation/Science/README.md:10-70]()
* [evaluation/Tools/README.md:13-14]()