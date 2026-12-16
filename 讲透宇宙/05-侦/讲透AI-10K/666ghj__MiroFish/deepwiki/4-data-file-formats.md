<!-- source: DeepWiki mcp.deepwiki.com · repo 666ghj/MiroFish · page 4 Data & File Formats · fetched 2026-11-19 -->

# Data & File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/api/simulation.py](backend/app/api/simulation.py)
- [backend/app/services/simulation_manager.py](backend/app/services/simulation_manager.py)
- [backend/tests/test_platform_profiles.py](backend/tests/test_platform_profiles.py)

</details>



MiroFish relies on a structured set of persistent data artifacts to bridge the gap between Knowledge Graph construction, multi-agent social simulation, and automated report generation. These artifacts range from high-level configuration JSONs and state tracking files to append-only action logs and relational databases used for agent memory and trace analysis.

All simulation-related data is stored under the `backend/uploads/simulations/{simulation_id}/` directory [backend/app/services/simulation_manager.py:140-143]().

### Data Artifact Relationship
The following diagram illustrates how different file formats flow through the system's major services.

**Data Flow & Code Entity Mapping**
```mermaid
graph TD
    subgraph "Preparation Phase"
        Zep["Zep Cloud / Graph"] -- "ZepEntityReader.filter_defined_entities" --> EP["Entities (In-Memory)"]
        EP -- "OasisProfileGenerator._save_twitter_csv" --> TP["twitter_profiles.csv"]
        EP -- "OasisProfileGenerator._save_reddit_json" --> RP["reddit_profiles.json"]
        EP -- "SimulationConfigGenerator.generate_config" --> SC["simulation_config.json"]
    end

    subgraph "Execution Phase"
        SC -- "SimulationRunner.run_simulation" --> SR_Proc["Simulation Subprocesses"]
        TP --> SR_Proc
        RP --> SR_Proc
        SR_Proc -- "SimulationIPCClient" --> AL["actions.jsonl"]
        SR_Proc -- "SimulationRunner._save_run_state" --> RS["run_state.json"]
    end

    subgraph "Analysis Phase"
        AL -- "ZepGraphMemoryManager.ingest_actions" --> Zep
        AL -- "ReportAgent.run_report_generation" --> RL["agent_log.jsonl"]
        Zep -- "ZepToolsService" --> RA["Report Generation"]
        RA -- "ReportManager" --> RF["Report Markdown Files"]
    end

    "SimulationManager" -- "Manages" --> Preparation
    "SimulationRunner" -- "Manages" --> Execution
    "ReportAgent" -- "Manages" --> Analysis
```
Sources: [backend/app/services/simulation_manager.py:128-137](), [backend/app/api/simulation.py:16-20](), [backend/app/services/report_agent.py:1-10](), [backend/app/services/oasis_profile_generator.py:10-12](), [backend/app/services/simulation_config_generator.py:1-4](), [backend/app/services/zep_entity_reader.py:1-4](), [backend/app/services/simulation_runner.py:204-219]()

---

## Simulation State Files
The lifecycle of a simulation is tracked via two primary state files. `state.json` acts as the persistent record for the `SimulationManager`, tracking the transition from entity extraction to configuration readiness. Once a simulation begins, `run_state.json` (managed by `SimulationRunner`) provides real-time telemetry, including round progress, active platform status, and process PIDs.

| File | Primary Manager | Key Fields |
| :--- | :--- | :--- |
| `state.json` | `SimulationManager` | `status`, `entities_count`, `config_generated`, `error` [backend/app/services/simulation_manager.py:80-101]() |
| `run_state.json` | `SimulationRunner` | `runner_status`, `current_round`, `twitter_running`, `process_pid` [backend/app/services/simulation_runner.py:171-194]() |

For details, see [Simulation State Files](#4.1).

Sources: [backend/app/services/simulation_manager.py:44-77](), [backend/app/services/simulation_runner.py:110-133]()

---

## Agent Profiles & Simulation Config
Before the OASIS engine can execute, MiroFish must translate Knowledge Graph entities into platform-specific agent personas. This involves generating two distinct profile formats and a unified simulation configuration.

*   **Profiles**: `twitter_profiles.csv` follows a flat structure for Twitter-style agents, while `reddit_profiles.json` supports the nested structures required for Reddit simulation [backend/tests/test_platform_profiles.py:23-38](). The `OasisProfileGenerator` maps extracted graph entities to `OasisAgentProfile` objects, which normalize fields like `bio`, `persona`, and `mbti` before serialization [backend/app/services/oasis_profile_generator.py:111-122]().
*   **Config**: `simulation_config.json` defines the temporal parameters based on Chinese activity patterns (e.g., `peak_hours` [backend/app/services/simulation_config_generator.py:38]()) and event triggers (initial posts, scheduled events) that govern agent behavior [backend/app/services/simulation_config_generator.py:115-128]().

For details, see [Agent Profiles & Simulation Config](#4.2).

Sources: [backend/app/services/simulation_manager.py:208-214](), [backend/app/services/simulation_config_generator.py:19-20](), [backend/app/services/oasis_profile_generator.py:111-122](), [backend/tests/test_platform_profiles.py:23-38]()

---

## Action Logs, Databases & Report Files
The output of a simulation consists of raw execution logs and structured analytical reports.

*   **Action Logs**: `actions.jsonl` is an append-only log where every `AgentAction` (posts, likes, replies) is recorded in real-time [backend/app/services/simulation_runner.py:57-68]().
*   **Trace Databases**: SQLite databases (`twitter_trace.db`, `reddit_trace.db`) are maintained by the underlying OASIS scripts for historical query support.
*   **Report Artifacts**: The `ReportAgent` produces a `reports/{report_id}/` directory containing `meta.json`, the generated `full_report.md`, and a detailed `agent_log.jsonl` [backend/app/services/report_agent.py:52-54](). This log records the ReACT reasoning steps (`react_thought` [backend/app/services/report_agent.py:153-165]()) and tool calls like `InsightForge` (deep insights) and `PanoramaSearch` (breadth search) [backend/app/services/zep_tools.py:5-9]().

**Report Generation Data Structure**
```mermaid
classDiagram
    class ReportLogger {
        +String report_id
        +String log_file_path
        +log(action, stage, details)
    }
    class InsightForgeResult {
        +String query
        +List sub_queries
        +List semantic_facts
        +List entity_insights
    }
    class PanoramaResult {
        +String query
        +List all_nodes
        +List all_edges
    }
    ReportLogger ..> InsightForgeResult : "Logs Tool Call Results"
    ReportLogger ..> PanoramaResult : "Logs Breadth Search"
```
Sources: [backend/app/services/report_agent.py:36-55](), [backend/app/services/zep_tools.py:144-174](), [backend/app/services/zep_tools.py:220-233]()

For details, see [Action Logs, Databases & Report Files](#4.3).

---

## Child Pages
*   **[Simulation State Files](#4.1)**: State machine transitions (CREATED → RUNNING → COMPLETED) and file schemas for `SimulationState`.
*   **[Agent Profiles & Simulation Config](#4.2)**: Field definitions for CSV/JSON profiles and the LLM-generated `SimulationParameters`.
*   **[Action Logs, Databases & Report Files](#4.3)**: Log formats, SQLite trace schemas, and the structure of the generated report bundles including `agent_log.jsonl`.

---

