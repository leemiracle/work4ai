<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · page 2 Evaluation Framework · fetched 2026-11-22 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/IF/README.md](evaluation/IF/README.md)
- [evaluation/MLE/README.md](evaluation/MLE/README.md)
- [evaluation/Science/README.md](evaluation/Science/README.md)
- [evaluation/Search/README.md](evaluation/Search/README.md)
- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



The Agents-A1 evaluation framework is an open-source suite designed to benchmark autonomous agents across five distinct domains: long-horizon search, scientific tool-use, instruction following, machine learning engineering, and scientific research. The codebase is primarily located in the `evaluation/` directory and provides standardized pipelines for inference, tool interaction, and automated judging.

### Evaluation Domain Overview

The framework partitions agent capabilities into specialized evaluation tracks, each utilizing specific datasets and toolsets.

| Domain | Benchmarks | Primary Tooling |
| :--- | :--- | :--- |
| **Long-Horizon Search** | GAIA, BrowseComp, SEAL, XBench | Web Search, Web Read, Python Interpreter |
| **Scientific Tools** | MatTools, MolBench, τ²-Bench, VitaBench | Domain-specific APIs (Materials, Chemistry, Retail) |
| **Instruction Following** | IFBench, IFEval, LongBench-v2 | Chain-of-Thought reasoning |
| **MLE Engineering** | MLE-bench Lite | Filesystem, GPU execution, Solution Tree |
| **Scientific Research** | HLE, HiPhO, FrontierScience (O/R) | Search, Scholar, Code, Visit |

**Sources:**
- [evaluation/Search/README.md:5-12]()
- [evaluation/Tools/README.md:11-17]()
- [evaluation/IF/README.md:5-7]()
- [evaluation/MLE/README.md:21-23]()
- [evaluation/Science/README.md:5-8]()

---

### Core Components & Orchestration

The framework bridges the "Natural Language Space" (user questions/goals) to the "Code Entity Space" (tool execution and environment interaction) through a ReAct-based loop.

#### System Architecture Diagram
The following diagram illustrates how the `run_inference.py` orchestrator manages the agentic loop and tool dispatching.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Dataset JSONL (Question/Answer)"]
        Judge["LLM Judger (evaluate.py)"]
    end

    subgraph "Inference Orchestrator"
        Runner["run_inference.py"]
        Pool["ThreadPoolExecutor"]
        Agent["MultiTurnReactAgent"]
    end

    subgraph "Code Entity Space (Tools)"
        T1["tool_search.py (Serper API)"]
        T2["tool_visit.py (Jina API)"]
        T3["tool_python.py (SandboxFusion)"]
    end

    Input --> Runner
    Runner --> Pool
    Pool --> Agent
    Agent -- "Tool Calls" --> T1
    Agent -- "Tool Calls" --> T2
    Agent -- "Tool Calls" --> T3
    T1 -- "Observation" --> Agent
    T2 -- "Observation" --> Agent
    T3 -- "Observation" --> Agent
    Agent -- "Final Prediction" --> Judge
```

**Sources:**
- [evaluation/Search/README.md:134-140]()
- [evaluation/Search/README.md:142-146]()

---

### Evaluation Domains

#### 1. Long-Horizon Search Evaluation
This domain focuses on the agent's ability to perform multi-step deep research using web-based tools. It supports benchmarks like **GAIA** and **BrowseComp**. The pipeline uses a `MultiTurnReactAgent` that can perform up to 300 LLM calls per run to solve complex queries.

For details, see [Long-Horizon Search Evaluation](#2.1).

**Sources:**
- [evaluation/Search/README.md:1-13]()
- [evaluation/Search/README.md:138-138]()

#### 2. Scientific Agentic Tools Evaluation
This suite evaluates the model's proficiency in using specialized scientific libraries and interactive environments. It includes **MatTools** (materials science), **MolBench** (molecular optimization), **τ²-Bench** (conversational tools), and **VitaBench** (interactive tasks).

For details, see [Scientific Agentic Tools Evaluation](#2.2).

**Sources:**
- [evaluation/Tools/README.md:1-17]()

#### 3. Instruction Following Evaluation
Focuses on the model's strict adherence to formatting and constraint-based instructions using **IFEval**, **IFBench**, and **LongBench-v2**. These evaluations typically use a temperature of 1.0 and a repetition penalty of 1.0 to align with standard benchmark protocols.

For details, see [Instruction Following Evaluation](#2.3).

**Sources:**
- [evaluation/IF/README.md:1-61]()

#### 4. Machine Learning Engineering Evaluation
The MLE domain uses **MLE-bench Lite** (22 Kaggle competitions) to test the agent's ability to perform end-to-end data science. The harness utilizes a unique "Solution Tree" approach where the agent can author, patch, and execute code iteratively over a 12-hour budget.

#### MLE Tool-to-Entity Mapping
This diagram shows the relationship between agent actions and the underlying engineering harness entities.

```mermaid
graph LR
    subgraph "Agent Actions"
        A1["write_full_code"]
        A2["patch_code"]
        A3["execute_code"]
        A4["analyze"]
    end

    subgraph "Harness Entities"
        E1["Root Node"]
        E2["Child Node"]
        E3["Observation (stdout/metrics)"]
        E4["Sub-agent Context"]
    end

    A1 --> E1
    A2 --> E2
    A3 --> E3
    A4 --> E4
```

For details, see [Machine Learning Engineering Evaluation](#2.4).

**Sources:**
- [evaluation/MLE/README.md:88-100]()
- [evaluation/MLE/README.md:107-123]()

#### 5. Scientific Research Evaluation
This domain evaluates high-level scientific reasoning using **HLE** (Human-Level English), **HiPhO**, and **FrontierScience**. Agents are provided with a standardized set of four tool types: `search`, `visit`, `code`, and `scholar`.

For details, see [Scientific Research Evaluation](#2.5).

**Sources:**
- [evaluation/Science/README.md:1-71]()

---

