<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/reasoning-bank · extra page Test-Time Scaling Pipeline (WebArena) · fetched 2026-11-24 -->

# Test-Time Scaling Pipeline (WebArena)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/induce_memory.py](WebArena/induce_memory.py)
- [WebArena/induce_scaling.py](WebArena/induce_scaling.py)
- [WebArena/pipeline_scaling.py](WebArena/pipeline_scaling.py)
- [third_party/src/minisweagent/memory/induce_memory.py](third_party/src/minisweagent/memory/induce_memory.py)

</details>



The Test-Time Scaling Pipeline provides a specialized infrastructure for executing multiple parallel trials of WebArena tasks and inducing collective reasoning memories from the resulting set of trajectories. Unlike the standard memory pipeline which typically processes single trajectories, the scaling pipeline focuses on **Self-Contrast Reasoning** and **Action Workflow Modeling (AWM)** by comparing successful and failed attempts across N-parallel trials.

## Pipeline Orchestration

The scaling experiment is managed by `pipeline_scaling.py`, which automates the lifecycle of parallel execution and subsequent memory induction. It iterates through task IDs defined in `config_files` and launches multiple asynchronous agent instances for each task.

### Multi-Trial Execution
For every task, the pipeline spawns `num_trials` subprocesses. To avoid environment interference during parallel execution, it dynamically assigns different ports to the WebArena services (e.g., `WA_SHOPPING`, `WA_GITLAB`) using a `start_port` offset [WebArena/pipeline_scaling.py:43-61]().

### Data Flow Diagram
The following diagram illustrates how `pipeline_scaling.py` coordinates the parallel execution and the flow of trajectory data into the induction engine.

**Scaling Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "Orchestrator: pipeline_scaling.py"
        A["load_config_files"] --> B["Iterate task_ids"]
        B --> C["Spawn N Trials (Popen)"]
        C --> D["Wait for exit_codes"]
        D --> E["Call induce_scaling.py"]
    end

    subgraph "Trial Execution (run.py)"
        C1["Trial 0 (Port 8010)"]
        C2["Trial 1 (Port 8011)"]
        CN["Trial N (Port 8010+N)"]
    end

    subgraph "Induction (induce_scaling.py)"
        E --> F["load_trajectory (all trials)"]
        F --> G["LLM: PARALLEL_SI / PARALLEL_AWM_SI"]
        G --> H["Save to memories_scaling/"]
    end

    C1 & C2 & CN -->|Results Dir| D
```
Sources: [WebArena/pipeline_scaling.py:24-78](), [WebArena/induce_scaling.py:164-199]()

---

## Memory Induction from Multiple Trajectories

The `induce_scaling.py` script is responsible for processing the output of the N trials. It extracts "thinking" blocks and "action" sequences from the agent logs to build a comprehensive view of the task attempts.

### Key Induction Functions
*   `load_trajectory(folder)`: Scans the result directory for compressed step files (`step_*.pkl.gz`), extracts the agent's chat messages, and reconstructs the sequence of thoughts [WebArena/induce_scaling.py:73-85]().
*   `extract_think_and_action(path)`: Parses raw log files to pair `browsergym.experiments.loop` INFO logs (thinking) with the subsequent `action:` blocks [WebArena/induce_scaling.py:87-121]().
*   `get_info(f, status)`: Aggregates the task intent (query) from the JSON config and the reconstructed trajectory into a dictionary for the LLM prompt [WebArena/induce_scaling.py:145-162]().
*   `format_trajectory(think_list, action_list)`: Formats the extracted thought and action pairs into a structured XML-like string using `<think>` and `<action>` tags for LLM consumption [WebArena/induce_scaling.py:123-129]().

### Induction Strategies
The pipeline supports different induction modes via specific system prompts:

| Prompt Constant | Strategy Name | Description |
| :--- | :--- | :--- |
| `PARALLEL_SI` | Self-Contrast Reasoning | Compares successful vs. failed trajectories to identify patterns that consistently lead to success and mistakes to avoid [WebArena/induce_scaling.py:29](), [WebArena/induce_scaling.py:196](). |
| `PARALLEL_AWM_SI` | Action Workflow Modeling | Identifies repetitive subsets of actions across multiple tasks to extract reusable sub-routines (workflows) [WebArena/induce_scaling.py:29](). |

**Induction Code Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        P_SI["PARALLEL_SI (Prompt)"]
        P_AWM["PARALLEL_AWM_SI (Prompt)"]
        CLI["CLIENT_DICT (Client)"]
        IND["main() in induce_scaling.py"]
    end

    subgraph "Natural Language Reasoning"
        SC["Self-Contrast Reasoning"]
        WF["Workflow Extraction"]
        FB["Cross-Trajectory Feedback"]
    end

    IND -->|uses| P_SI
    IND -->|uses| P_AWM
    P_SI -.->|implements| SC
    P_AWM -.->|implements| WF
    SC -.-> FB
```
Sources: [WebArena/induce_scaling.py:193-197](), [WebArena/induce_scaling.py:29-30]()

---

## Scaling vs. Standard Memory Pipeline

The scaling pipeline differs from the standard `pipeline_memory.py` in its handling of evidence and storage. While the standard pipeline uses `induce_memory.py` to reflect on a single outcome, `induce_scaling.py` aggregates data across `num_samples` to generate more robust memory items.

### Comparative Table

| Feature | Standard Pipeline (`pipeline_memory.py`) | Scaling Pipeline (`pipeline_scaling.py`) |
| :--- | :--- | :--- |
| **Input** | Single trajectory (Success or Failure) | Multiple trajectories (Mixed outcomes) |
| **Induction Mode** | `SUCCESSFUL_SI` or `FAILED_SI` | `PARALLEL_SI` or `PARALLEL_AWM_SI` |
| **Storage** | `memories/` directory | `memories_scaling/` directory |
| **Goal** | Individual task reflection | Discovering generalizable strategies across trials |
| **Parallelism** | Sequential tasks | Parallel trials per task |

### Directory Structure: `memories_scaling/`
The scaling pipeline organizes induced memories by website category rather than task ID, facilitating broader retrieval:
*   `memories_scaling/{website}.jsonl`: Contains the raw JSON objects of induced memory items, including the query and the LLM-generated insights [WebArena/pipeline_scaling.py:74]().
*   `memories_scaling/{website}.txt`: Stores the human-readable or formatted version of the memories used for injection during inference [WebArena/pipeline_scaling.py:58]().

### Reward Criteria
Both `induce_memory.py` and `induce_scaling.py` support two methods for determining task success during induction:
1.  **Ground Truth (`gt`)**: Uses the environment's `cum_reward` from `summary_info.json` [WebArena/induce_memory.py:124-125](), [WebArena/induce_scaling.py:174-175]().
2.  **Automated Evaluation (`autoeval`)**: Uses the reward model (`rm`) score from the LLM-as-a-judge output [WebArena/induce_memory.py:126-127](), [WebArena/induce_scaling.py:176-177]().

Sources: [WebArena/pipeline_scaling.py:58-74](), [WebArena/induce_scaling.py:199-200](), [WebArena/induce_memory.py:123-135]()

---

