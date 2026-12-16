<!-- source: DeepWiki mcp.deepwiki.com · repo The-Pocket/PocketFlow · page 4 Agentic Coding Methodology · fetched 2026-11-19 -->

# Agentic Coding Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/core_abstraction/async.mdc](.cursor/rules/core_abstraction/async.mdc)
- [.cursor/rules/core_abstraction/batch.mdc](.cursor/rules/core_abstraction/batch.mdc)
- [.cursor/rules/core_abstraction/communication.mdc](.cursor/rules/core_abstraction/communication.mdc)
- [.cursor/rules/core_abstraction/flow.mdc](.cursor/rules/core_abstraction/flow.mdc)
- [.cursor/rules/core_abstraction/node.mdc](.cursor/rules/core_abstraction/node.mdc)
- [.cursor/rules/core_abstraction/parallel.mdc](.cursor/rules/core_abstraction/parallel.mdc)
- [.cursor/rules/design_pattern/agent.mdc](.cursor/rules/design_pattern/agent.mdc)
- [.cursor/rules/design_pattern/mapreduce.mdc](.cursor/rules/design_pattern/mapreduce.mdc)
- [.cursor/rules/design_pattern/multi_agent.mdc](.cursor/rules/design_pattern/multi_agent.mdc)
- [.cursor/rules/design_pattern/rag.mdc](.cursor/rules/design_pattern/rag.mdc)
- [.cursor/rules/design_pattern/structure.mdc](.cursor/rules/design_pattern/structure.mdc)
- [.cursor/rules/design_pattern/workflow.mdc](.cursor/rules/design_pattern/workflow.mdc)
- [.cursor/rules/guide_for_pocketflow.mdc](.cursor/rules/guide_for_pocketflow.mdc)
- [.cursor/rules/utility_function/llm.mdc](.cursor/rules/utility_function/llm.mdc)
- [.cursor/rules/utility_function/viz.mdc](.cursor/rules/utility_function/viz.mdc)
- [.cursorrules](.cursorrules)
- [docs/guide.md](docs/guide.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)
- [utils/update_pocketflow_mdc.py](utils/update_pocketflow_mdc.py)

</details>



**Purpose**: This page documents PocketFlow's human-AI collaborative development paradigm for building LLM applications. It explains the eight-step workflow where humans focus on high-level design decisions while AI agents handle implementation details, achieving the framework's core value proposition of a "10x productivity boost."

**Scope**: This methodology applies when using AI agents (e.g., Cursor AI, GitHub Copilot) to implement PocketFlow applications. For core framework abstractions, see [Core Abstractions](#2). For design pattern selection, see [Design Patterns](#3). For implementation details of specific components, see [Implementation Guide](#5).

---

## Overview

Agentic Coding is a development paradigm that divides LLM application development into two distinct roles based on the principle that **"If Humans can't specify the flow, AI Agents can't automate it!"** [[docs/guide.md:55-56]]().

| Role | Responsibilities | Primary Artifact |
|------|-----------------|----------|
| **Human** | Requirements definition, flow design, external API selection | `docs/design.md` |
| **AI Agent** | Data schema design, node implementation, code generation, testing | `main.py`, `flow.py`, `nodes.py`, `utils/` |

The methodology succeeds with PocketFlow because:
1. **Minimal abstractions**: The core framework is simple enough for AI agents to understand completely.
2. **Separation of concerns**: The `prep` -> `exec` -> `post` pattern [[.cursor/rules/core_abstraction/node.mdc:8-30]]() cleanly separates data access from compute logic.
3. **High-level specification**: The Graph + Shared Store model can be specified in natural language and Mermaid diagrams [[docs/guide.md:41-54]]().

**Workflow Diagram: Agentic Coding Process**

```mermaid
flowchart TB
    subgraph human["Human Design Phase"]
        req["1. Requirements<br/>Problem definition<br/>User stories"]
        flow["2. Flow Design<br/>Pattern selection<br/>Mermaid diagrams"]
        util["3. Utilities<br/>External APIs<br/>Integration points"]
    end
    
    subgraph ai["AI Implementation Phase"]
        data["4. Data Design<br/>Shared store schema<br/>State management"]
        node["5. Node Design<br/>prep/exec/post logic<br/>Action routing"]
        impl["6. Implementation<br/>Code generation<br/>flow.py, nodes.py"]
    end
    
    subgraph collab["Collaborative Phase"]
        opt["7. Optimization<br/>Prompt engineering<br/>Flow redesign"]
        rel["8. Reliability<br/>Test cases<br/>Error handling"]
    end
    
    req --> flow
    flow --> util
    util --> data
    data --> node
    node --> impl
    impl --> opt
    opt --> rel
    
    opt -.iterate 100s of times.-> util
    opt -.redesign.-> flow
```

**Sources**: [[docs/guide.md:11-24]](), [[.cursorrules:11-24]]()

---

## The Eight-Step Development Process

For a detailed breakdown of each step, see **[Eight-Step Development Process](#4.1)**.

### Responsibility Matrix

The following table defines human and AI involvement at each step:

| Step | Human Involvement | AI Involvement | Primary Artifact |
|------|------------------|----------------|------------------|
| 1. Requirements | ★★★ High | ★☆☆ Low | `docs/design.md` (Requirements) |
| 2. Flow Design | ★★☆ Medium | ★★☆ Medium | `docs/design.md` (Flow Design) |
| 3. Utilities | ★★☆ Medium | ★★☆ Medium | `utils/*.py` |
| 4. Data Design | ★☆☆ Low | ★★★ High | `docs/design.md` (Shared Store) |
| 5. Node Design | ★☆☆ Low | ★★★ High | `docs/design.md` (Node Steps) |
| 6. Implementation | ★☆☆ Low | ★★★ High | `flow.py`, `nodes.py`, `main.py` |
| 7. Optimization | ★★☆ Medium | ★★☆ Medium | Prompt refinement, flow redesign |
| 8. Reliability | ★☆☆ Low | ★★★ High | Test cases, retry configuration |

**Sources**: [[docs/guide.md:15-24]](), [[.cursorrules:15-24]]()

---

## Human-AI Collaboration

For details on the division of labor, see **[Human-AI Collaboration](#4.2)**.

### Human Focus: Design and Strategy
Humans define the "Brain's Body" by identifying external utility functions [[docs/guide.md:59-60]](). They understand context and constraints that AI agents may miss, such as business strategy or complex decision-making [[docs/guide.md:30-31]]().

### AI Agent Focus: Implementation and Execution
AI agents are "Documentation First" [[.cursor/rules/guide_for_pocketflow.mdc:6-15]](). They excel at designing data schemas [[docs/guide.md:94-95]](), implementing the three-step Node lifecycle [[.cursor/rules/core_abstraction/node.mdc:8-29]](), and writing comprehensive test cases [[docs/guide.md:138-141]]().

**System Mapping: Natural Language to Code Entities**

```mermaid
graph TD
    subgraph NL["Natural Language Space (Human)"]
        N1["'Search the web for news'"]
        N2["'Summarize these documents'"]
        N3["'If error, try again'"]
    end

    subgraph CE["Code Entity Space (AI)"]
        C1["utils/search_web.py"]
        C2["class SummarizeAllFiles(BatchNode)"]
        C3["Node(max_retries=3, wait=10)"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
```

**Sources**: [[docs/guide.md:26-92]](), [[.cursor/rules/core_abstraction/node.mdc:35-50]]()

---

## Project Structure and Conventions

For documentation on the standard file layout, see **[Project Structure and Conventions](#4.3)**.

PocketFlow projects follow a strict convention to ensure AI agents can easily navigate and modify the codebase.

### Standard Directory Layout
```
my_project/
├── main.py              # Entry point, initializes shared store [[docs/guide.md:320]]()
├── nodes.py             # All Node class definitions [[docs/guide.md:272]]()
├── flow.py              # Flow creation and orchestration [[docs/guide.md:302]]()
├── utils/               # External utility functions (LLM, APIs) [[docs/guide.md:72]]()
└── docs/
    └── design.md        # The 'Source of Truth' design document [[docs/guide.md:165]]()
```

### The Shared Store Contract
A core principle is using a well-designed **Shared Store**—a data contract that all nodes agree upon [[docs/guide.md:95]]().

```python
# Example Shared Store structure in main.py
shared = {
    "user": {"id": "user123", "query": "Hello"},
    "results": {},
    "history": []
}
```

**Entity Association Diagram**

```mermaid
graph LR
    subgraph DesignDoc["docs/design.md"]
        DS["'Shared Store Section'"]
        NS["'Node Steps Section'"]
    end

    subgraph CodeFiles["Python Implementation"]
        SS["shared = {} in main.py"]
        PC["class MyNode(Node) in nodes.py"]
    end

    DS -- defines structure for --> SS
    NS -- defines logic for --> PC
```

**Sources**: [[docs/guide.md:143-245]](), [[.cursor/rules/core_abstraction/communication.mdc:27-75]]()

---

## Summary of Best Practices

*   **Documentation First**: Always request and review MDC files before writing code [[.cursor/rules/guide_for_pocketflow.mdc:8-15]]().
*   **Separation of Concerns**: Keep compute logic in `exec()` and data access in `prep()`/`post()` [[.cursor/rules/core_abstraction/node.mdc:30]]().
*   **Avoid Utility Exceptions**: Let the Node's built-in retry mechanism handle failures rather than using `try...except` in utilities [[docs/guide.md:91-92]]().
*   **Iterate Frequently**: Expect to repeat the implementation and optimization steps hundreds of times [[docs/guide.md:133-136]]().

**Sources**: [[docs/guide.md:8-10]](), [[.cursor/rules/core_abstraction/node.mdc:20-22]]()

---

