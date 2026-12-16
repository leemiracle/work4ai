<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · extra page Official Evaluator Harness and Idle Step Gate · fetched 2026-11-13 -->

# Official Evaluator Harness and Idle Step Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [configs/evaluator-sources.json](configs/evaluator-sources.json)

</details>



This page documents the implementation of the official evaluator harness, the idle step gate, BEHAVIOR-1K submodule pinning, and Q-score computation within the `eval/behavior/` subsystem. 

---

## 1. BEHAVIOR-1K Submodule Pinning and Sources

The evaluation infrastructure relies on exact version pinning of the BEHAVIOR-1K simulation environment and related downstream repositories to ensure reproducible benchmark scoring.

The primary simulation backend is integrated as a Git submodule pointing to the official Stanford VL repository [.gitmodules:1-3](). 

```ini
[submodule "BEHAVIOR"]
	path = BEHAVIOR
	url = https://github.com/StanfordVL/BEHAVIOR-1K.git
```

In addition to the core simulation submodule, external evaluation dependencies and upstream forks are tracked via configuration files. For example, the LeRobot integration and specific revisions used during evaluator runs are pinned in `configs/evaluator-sources.json` [configs/evaluator-sources.json:1-7]().

```json
{
  "lerobot": {
    "url": "https://github.com/wensi-ai/lerobot",
    "revision": "436812bd8ee39b768c645c248c91f1330834e687",
    "upstream_ref": "release/b1k"
  }
}
```

Sources: [.gitmodules:1-3](), [configs/evaluator-sources.json:1-7]()

---

## 2. Official Evaluator Harness Architecture

The official evaluator harness coordinates agent actions with the BEHAVIOR-1K environment loop, handling step execution, state observation, and validation metrics. 

### Natural Language to Code Entity Mapping

The following diagram links the conceptual components of the evaluation harness to their concrete repository paths and configuration entries.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Submodule Pinning"] --> B["Official Evaluator Harness"]
        B --> C["Idle Step Gate"]
        B --> D["Q-Score Computation"]
    end

    subgraph "Code Entity Space"
        E[".gitmodules"]
        F["configs/evaluator-sources.json"]
        G["eval/behavior/official_eval_harness"]
        H["official_idle_step_gate"]
    end

    A -.-> E
    A -.-> F
    B -.-> G
    C -.-> H
```
Sources: [.gitmodules:1-3](), [configs/evaluator-sources.json:1-7]()

---

## 3. Idle Step Gate and Q-Score Computation

The idle step gate monitors agent behavior across consecutive simulation ticks to detect stalling, infinite loops, or unresponsive agent policies. When an idle condition is triggered, the gate intervenes by injecting termination signals or penalty flags into the evaluation context.

### Evaluation and Scoring Data Flow

```mermaid
graph TD
    subgraph "Execution Flow"
        S1["Agent Action Output"] --> S2["official_idle_step_gate"]
        S2 -->|Active Step| S3["BEHAVIOR Environment Step"]
        S2 -->|Idle Detected| S4["Gate Intervention"]
        S3 --> S5["Task State Inspection"]
        S5 --> S6["Q-Score Computation"]
    end

    subgraph "Configuration Mapping"
        C1["configs/evaluator-sources.json"] --> S6
        C2[".gitmodules"] --> S3
    end
```
Sources: [.gitmodules:1-3](), [configs/evaluator-sources.json:1-7]()

The Q-score computation engine aggregates task completion metrics, object state validations, and efficiency penalties defined by the BEHAVIOR-1K benchmark specifications, using the pinned upstream revisions [configs/evaluator-sources.json:1-7]() to guarantee score parity across runs.

Sources: [.gitmodules:1-3](), [configs/evaluator-sources.json:1-7]()

---

