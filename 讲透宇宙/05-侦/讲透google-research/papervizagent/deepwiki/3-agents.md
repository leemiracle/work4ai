<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/papervizagent · page 3 Agents · fetched 2026-11-24 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/__init__.py](agents/__init__.py)
- [agents/base_agent.py](agents/base_agent.py)

</details>



This page covers the shared abstractions that all agents in PaperVizAgent inherit from: the `BaseAgent` class, its constructor contract, and the `process(data)` interface. It also serves as the navigation hub for each agent's dedicated documentation.

For information on how agents are assembled into pipelines by experiment mode, see [Agent Pipeline and Experiment Modes](#2.1). For details on how `PaperVizProcessor` instantiates and sequences these agents, see [Architecture](#2).

---

## The `BaseAgent` Abstraction

All agents in `agents/` inherit from `BaseAgent`, defined in [agents/base_agent.py](). This class establishes the shared interface every agent must implement.

**Class:** `BaseAgent` ([agents/base_agent.py:28-52]())

### Constructor

```
BaseAgent(model_name, system_prompt, exp_config)
```

Every subclass calls this constructor with the same three arguments:

| Parameter | Type | Description |
|---|---|---|
| `model_name` | `str` | The text or image model identifier string (e.g., `"gemini-2.0-flash"`). Passed down from `ExpConfig`. |
| `system_prompt` | `str` | A task-specific system prompt string. Each subclass supplies its own prompt at instantiation time. |
| `exp_config` | `ExpConfig` | The shared experiment configuration object (see [Configuration](#1.2)). Carries API keys, task name, mode, and model settings. |

These three values are stored as instance attributes `self.model_name`, `self.system_prompt`, and `self.exp_config` ([agents/base_agent.py:38-39]()).

### The `process(data)` Contract

```
async def process(data: Dict[str, Any], **kwargs) -> Dict[str, Any]
```

`process` is declared as an `@abstractmethod` ([agents/base_agent.py:41-52]()). All agents must implement it. The contract is:

- **Input:** A shared `data` dictionary (`Dict[str, Any]`) that flows through the entire pipeline.
- **Output:** The same `data` dictionary, mutated in place with new keys written by this agent.
- **Async:** All `process` implementations are `async`, allowing the orchestrator to `await` them and to run multiple pipeline instances concurrently.

The dictionary-passing pattern means agents communicate exclusively through `data`. No agent calls another agent directly — the pipeline sequencing is handled by `PaperVizProcessor`.

**Agent interaction with the shared data dict:**

```mermaid
flowchart LR
    D0["data dict (input)"]
    subgraph "BaseAgent.process(data)"
        READ["reads existing keys\n(e.g. top10_references)"]
        WRITE["writes new keys\n(e.g. target_diagram_desc0)"]
    end
    D1["data dict (output)"]
    D0 --> READ --> WRITE --> D1
```

Sources: [agents/base_agent.py]()

---

## Agent Inventory

The `agents/` directory contains eight modules. Seven implement active pipeline roles; one defines the shared base.

```mermaid
classDiagram
    class BaseAgent {
        +model_name: str
        +system_prompt: str
        +exp_config: ExpConfig
        +process(data, **kwargs)*
    }
    class RetrieverAgent
    class PlannerAgent
    class StylistAgent
    class VisualizerAgent
    class CriticAgent
    class VanillaAgent
    class PolishAgent

    BaseAgent <|-- RetrieverAgent
    BaseAgent <|-- PlannerAgent
    BaseAgent <|-- StylistAgent
    BaseAgent <|-- VisualizerAgent
    BaseAgent <|-- CriticAgent
    BaseAgent <|-- VanillaAgent
    BaseAgent <|-- PolishAgent
```

Sources: [agents/base_agent.py](), [agents/retriever_agent.py](), [agents/planner_agent.py](), [agents/stylist_agent.py](), [agents/visualizer_agent.py](), [agents/critic_agent.py](), [agents/vanilla_agent.py](), [agents/polish_agent.py]()

---

## Agent Roles at a Glance

The table below maps each agent to its file, its primary role, the keys it **reads** from `data`, and the keys it **writes** to `data`.

| Agent Class | File | Role | Key Inputs from `data` | Key Outputs to `data` |
|---|---|---|---|---|
| `RetrieverAgent` | `agents/retriever_agent.py` | Selects reference examples from the benchmark dataset | `content`, `visual_intent` | `top10_references`, `retrieved_examples` |
| `PlannerAgent` | `agents/planner_agent.py` | Generates a textual description of the target figure using retrieved references | `retrieved_examples` or `top10_references` | `target_{task}_desc0` |
| `StylistAgent` | `agents/stylist_agent.py` | Refines the planner's description to conform to NeurIPS style guidelines | `target_{task}_desc0` | `target_{task}_stylist_desc0` |
| `VisualizerAgent` | `agents/visualizer_agent.py` | Produces images from descriptions (matplotlib code for plots; direct image generation for diagrams) | `target_{task}_stylist_desc0` or critic output keys | `target_{task}_..._base64_jpg` |
| `CriticAgent` | `agents/critic_agent.py` | Reviews the current image against the description and proposes revisions | Current description + image keys | `critic_suggestions{round}`, `target_{task}_critic_desc{round}` |
| `VanillaAgent` | `agents/vanilla_agent.py` | Baseline: generates output directly without planning or refinement | `content`, `visual_intent` | `target_{task}_base64_jpg` |
| `PolishAgent` | `agents/polish_agent.py` | Applies style-guide-driven improvements to a ground-truth image | Ground truth image + style guide | `polished_{task}_base64_jpg` |

Sources: [agents/base_agent.py](), [README.md:23-30]()

---

## Pipeline Placement

The diagram below maps each agent class to its position in the full pipeline and shows the file where it is defined.

```mermaid
flowchart TD
    subgraph "agents/retriever_agent.py"
        RA["RetrieverAgent\n.process(data)"]
    end
    subgraph "agents/planner_agent.py"
        PA["PlannerAgent\n.process(data)"]
    end
    subgraph "agents/stylist_agent.py"
        SA["StylistAgent\n.process(data)"]
    end
    subgraph "agents/visualizer_agent.py"
        VA["VisualizerAgent\n.process(data)"]
    end
    subgraph "agents/critic_agent.py"
        CA["CriticAgent\n.process(data)"]
    end

    RA -->|"data[top10_references]"| PA
    PA -->|"data[target_{task}_desc0]"| SA
    SA -->|"data[target_{task}_stylist_desc0]"| VA
    VA <-->|"iterative rounds"| CA
```

`VanillaAgent` and `PolishAgent` are used in separate, non-standard flows and do not appear in this pipeline sequence.

Sources: [agents/base_agent.py](), [utils/paperviz_processor.py](), [README.md:119-124]()

---

## Detailed Agent Pages

| Page | Agent | Summary |
|---|---|---|
| [Retriever Agent](#3.1) | `RetrieverAgent` | Four retrieval modes (`auto`, `manual`, `random`, `none`), JSON parsing via `json_repair`, candidate pool from `ref.json`. |
| [Planner Agent](#3.2) | `PlannerAgent` | Multi-modal prompt construction, base64 reference image encoding, writes `target_{task}_desc0`. |
| [Stylist Agent](#3.3) | `StylistAgent` | Reads NeurIPS style guide from disk, writes `target_{task}_stylist_desc0`. |
| [Visualizer Agent](#3.4) | `VisualizerAgent` | Two generation backends (matplotlib execution vs. direct image API), scans all description keys, short-circuits on `"No changes needed."` |
| [Critic Agent](#3.5) | `CriticAgent` | Multi-modal review loop, round-indexed key schema, terminates or feeds back to `VisualizerAgent`. |
| [Vanilla Agent](#3.6) | `VanillaAgent` | Baseline single-step generation, bypasses all planning and refinement. |
| [Polish Agent](#3.7) | `PolishAgent` | Two-step style-guide-driven enhancement of ground-truth images, separate `text_model_name` and `image_model_name`. |

---

