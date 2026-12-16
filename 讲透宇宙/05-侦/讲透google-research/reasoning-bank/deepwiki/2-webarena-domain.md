<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/reasoning-bank · page 2 WebArena Domain · fetched 2026-11-24 -->

# WebArena Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [WebArena/config_files/generate_config_files.py](WebArena/config_files/generate_config_files.py)
- [WebArena/run.sh](WebArena/run.sh)
- [WebArena/webarena_patch.py](WebArena/webarena_patch.py)

</details>



The **WebArena Domain** in ReasoningBank provides a robust framework for evaluating and improving autonomous web-browsing agents. It integrates the [WebArena benchmark](https://webarena.dev/) with the ReasoningBank self-evolving memory loop, allowing agents to learn from past trajectories to solve complex, multi-step tasks across realistic web environments like GitLab, Map, and E-commerce sites.

### Environment & Topology

The WebArena implementation relies on `browsergym` to provide a standardized interface between the LLM-based agents and the web browser [README.md:48-50](). The environment is typically hosted locally via Docker containers to ensure reproducibility and safety.

The system topology consists of several local services mapped to specific environment variables, which are injected into the task configurations during runtime. Note that the repo ships a patched `webarena` harness at `third_party/webarena/` to improve evaluation stability [README.md:71-76]().

| Service | Local URL | Environment Variable |
| :--- | :--- | :--- |
| **Shopping** | `http://127.0.0.1:8082` | `WA_SHOPPING` |
| **Shopping Admin** | `http://127.0.0.1:8020/admin` | `WA_SHOPPING_ADMIN` |
| **Reddit** | `http://127.0.0.1:8030` | `WA_REDDIT` |
| **GitLab** | `http://127.0.0.1:8040` | `WA_GITLAB` |
| **Wikipedia** | `http://127.0.0.1:8060/...` | `WA_WIKIPEDIA` |
| **Map** | `http://127.0.0.1:8086` | `WA_MAP` |

**Sources:**
* [WebArena/run.sh:22-28]() (Environment variable exports)
* [WebArena/config_files/generate_config_files.py:25-30]() (Placeholder replacement logic)
* [README.md:71-76]() (Vendored webarena tree details)

### The ReasoningBank Memory Loop

The core value proposition of the WebArena domain is the application of the **Reasoning Memory** loop. Instead of treating every task as a "cold start," the system orchestrates a pipeline that generates trajectories, evaluates them, and induces high-level reasoning insights (memories) that are retrieved for future attempts [README.md:9-14]().

#### High-Level Orchestration
The primary entry point for this loop is `pipeline_memory.py`, which sequences the following operations [WebArena/run.sh:31-31]():
1.  **Run:** Execute the agent on a set of tasks using `run.py`.
2.  **Evaluate:** Determine success/failure using `evaluate_trajectory.py`.
3.  **Induce:** Extract reasoning "lessons" from successful or failed attempts using `induce_memory.py`.
4.  **Retrieve:** Use `select_memory` during subsequent runs to augment the agent's prompt with relevant past experiences.

#### Entity Relationship Diagram
This diagram illustrates how code entities interact to move from a raw web task to a memory-augmented agent execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskIntent["Task Intent (e.g., 'Find a product')"]
        MemoryItem["Reasoning Memory (.jsonl / .txt)"]
    end

    subgraph "Code Entity Space"
        RunScript["WebArena/run.py"]
        MemSelect["memory_management.py: select_memory()"]
        GenericAgent["agents/legacy/agent.py: GenericAgent"]
        BrowserGym["browsergym.experiments: ExpArgs"]
    end

    TaskIntent -->|Loaded from config| RunScript
    RunScript -->|Queries| MemSelect
    MemoryItem -->|Retrieved by| MemSelect
    MemSelect -->|Injected into| GenericAgent
    GenericAgent -->|Executes via| BrowserGym
    BrowserGym -->|Interacts with| LocalServices["Local Web Services (WA_SHOPPING, etc)"]
```

**Sources:**
* [WebArena/run.sh:31-31]() (Pipeline execution orchestration)
* [README.md:59-63]() (Directory structure and component roles)

### Core Components

The WebArena domain is divided into several specialized subsystems. For detailed technical documentation, refer to the following child pages:

#### [WebArena Agents](#2.1)
Covers the implementation of `GenericAgent` and `DemoAgent`. These agents process complex observations—including Accessibility Trees (AXTree), DOM, and screenshots—and map them to actions like `bid` (element ID-based clicking) or `coord` (coordinate-based clicking).
*   **Key Files:** `WebArena/agents/`

#### [Memory Pipeline (WebArena)](#2.2)
Documents the lifecycle of memory: how trajectories are parsed, how embeddings are used for RAG (Retrieval-Augmented Generation), and the specific format of the `.jsonl` memory files stored in `memories_reasoningbank/`.
*   **Key Files:** `WebArena/pipeline_memory.py`, `WebArena/memory_management.py`, `.gitignore:7-7`

#### [Trajectory Evaluation (WebArena)](#2.3)
Details the LLM-as-a-judge system that determines if an agent successfully completed a task. It uses vision-capable models to inspect final screenshots and text logs against the original intent.
*   **Key Files:** `WebArena/autoeval/`, `WebArena/evaluate_trajectory.py`

#### [WebArena Utilities & Configuration](#2.4)
Explains the infrastructure required to run experiments, including the `clients.py` LLM abstraction, task configuration generation from `test.raw.json`, and the `run.py` CLI arguments.
*   **Key Files:** `WebArena/run.py`, `WebArena/config_files/generate_config_files.py`, `WebArena/webarena_patch.py`

### Execution Workflow

The standard execution flow for a WebArena experiment is managed via `run.py`. For scaling experiments involving multiple trials and self-contrast reasoning, `pipeline_scaling.py` and `induce_scaling.py` are used [README.md:86-87]().

```mermaid
sequenceDiagram
    participant CLI as WebArena/run.py
    participant MS as memory_management:select_memory
    participant BG as browsergym:ExpArgs
    participant AG as GenericAgent

    CLI->>MS: Get relevant memories for task_name
    MS-->>CLI: Return mem_items (Title/Content)
    CLI->>CLI: Write memories to temporary memory_path
    CLI->>BG: Initialize environment (headless, slow_mo)
    CLI->>AG: Initialize agent with memory_path
    AG->>AG: Construct prompt with past reasoning
```

**Sources:**
* [WebArena/run.sh:18-31]() (Environment setup and execution command)
* [README.md:81-87]() (Instructions for running standard vs scaling pipelines)
* [WebArena/config_files/generate_config_files.py:22-38]() (Config generation workflow)

---

