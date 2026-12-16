<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 6 Reproductions and Validation · fetched 2026-11-13 -->

# Reproductions and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reproductions/README.md](docs/reproductions/README.md)
- [docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json](docs/reproductions/data/starvla-libero/LIBEROBenchmark_libero_spatial.json)
- [docs/reproductions/dexbotic.md](docs/reproductions/dexbotic.md)
- [docs/reproductions/groot.md](docs/reproductions/groot.md)
- [docs/reproductions/openpi.md](docs/reproductions/openpi.md)
- [docs/reproductions/running-guide.md](docs/reproductions/running-guide.md)
- [docs/reproductions/starvla.md](docs/reproductions/starvla.md)

</details>



The reproductions and validation program provides systematic verification that `vla-eval` successfully reproduces published Vision-Language-Action (VLA) model scores across diverse upstream codebases, model architectures, and standardized robotics benchmarks [docs/reproductions/README.md:1-3](). This page serves as a high-level overview of the reproduction infrastructure, measurement protocols, verification codes, and links to detailed child guides and reports [docs/reproductions/README.md:1-3]().

Sources: `docs/reproductions/README.md:1-3`()

---

## Reproduction Infrastructure Overview

The reproduction framework bridges external model implementations and standardized benchmark environments through containerized evaluation shards, WebSocket communication protocols, and SQLite recording backends [docs/reproductions/running-guide.md:37-52](). 

```mermaid
graph TD
    subgraph "Model Server Space"
      A["PredictModelServer"] -->| "configs/model_servers/" | B["daemons.py"]
    end
    subgraph "Orchestration Space"
      C["cmd_run (orchestrator.py)"] -->| "WebSocket + msgpack" | A
      C -->| "SQLite RecordingStore" | D["results/recording.sqlite"]
    end
    subgraph "Benchmark Container Space"
      E["Benchmark ABC"] -->| "Docker / Charliecloud" | C
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: High-level mapping of reproduction components to code entities [docs/reproductions/running-guide.md:31-52]().*

Sources: `docs/reproductions/running-guide.md:31-52`()

---

## 6.1 Running Reproductions

Evaluating models requires coordinating high-performance model servers with distributed benchmark containers. The running guide details hardware assumptions (such as H100-80GB and A100 setups), chunk size configurations, sharded execution loops via the CLI, and statistical verdict assignments based on binomial 95% confidence intervals [docs/reproductions/running-guide.md:5-23]() [docs/reproductions/running-guide.md:37-52]().

### Verification Verdicts

| Status Code / Label | Description | Statistical Criteria |
| :--- | :--- | :--- |
| **Reproduced** (✅) | Results align with published benchmarks. | Within binomial 95% CI of reported scores [docs/reproductions/running-guide.md:17-19](). |
| **Approximate** (🟡) | Close alignment with minor performance divergence. | Outside CI but within a $\le 5\text{pp}$ gap [docs/reproductions/running-guide.md:20](). |
| **Partial** (🔧) | Partially working pipeline with known discrepancies. | $> 5\text{pp}$ gap with identified environmental or parameter root causes [docs/reproductions/running-guide.md:21](). |
| **Not Reproduced** (❌) | Significant divergence or failure. | Fundamental pipeline mismatch or execution failure [docs/reproductions/running-guide.md:22](). |

For comprehensive execution instructions, sharding flags, supply-and-demand tuning curves, and common pitfalls, see [Running Reproductions](#6.1).

Sources: `docs/reproductions/running-guide.md:5-23]()`, `docs/reproductions/running-guide.md:37-52`()

---

## 6.2 Per-Model Reproduction Reports

The harness validates dozens of combinations of robot learning models and evaluation suites, including LIBERO, CALVIN, SimplerEnv, RoboTwin, and RoboMME [docs/reproductions/README.md:5-47](). 

```mermaid
graph TD
    subgraph "Codebase Repositories"
      X["X-VLA (2toinf/X-VLA)"] -->| "xvla.md" | R["docs/reproductions/data/"]
      G["Isaac-GR00T (NVIDIA/Isaac-GR00T)"] -->| "groot.md" | R
      P["openpi (Physical-Intelligence/openpi)"] -->| "openpi.md" | R
      S["starVLA (starVLA/starVLA)"] -->| "starvla.md" | R
      D["Dexbotic (Dexmal/dexbotic)"] -->| "dexbotic.md" | R
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Organization of per-model reproduction reports and stored telemetry data [docs/reproductions/README.md:9-31]() [docs/reproductions/starvla.md:133-137]() [docs/reproductions/groot.md:21-24]().*

Individual reproduction reports track metrics across major families:
* **X-VLA & OpenVLA-OFT**: Validated across LIBERO spatial/object/goal/long suites, CALVIN, and SimplerEnv [docs/reproductions/README.md:9-15]().
* **Isaac-GR00T**: Verified on LIBERO-N1.6 and SimplerEnv WidowX/Google Robot configurations [docs/reproductions/groot.md:6-15]().
* **openpi ($\pi_{0.5}$)**: Audited on LIBERO fine-tuned checkpoints [docs/reproductions/openpi.md:14-32]().
* **StarVLA & Dexbotic**: Evaluated using pluggable action heads, Qwen backbones, and CogACT integrations [docs/reproductions/starvla.md:6-16]() [docs/reproductions/dexbotic.md:6-13]().
* **LeRobot & MolmoBot**: Single-suite checkpoints and integration reports [docs/reproductions/README.md:27-31]().

For detailed per-model score tables, configuration parameters, and archived raw result data under `docs/reproductions/data/`, see [Per-Model Reproduction Reports](#6.2).

Sources: `docs/reproductions/README.md:9-47]()`, `docs/reproductions/starvla.md:6-16]`, `docs/reproductions/starvla.md:133-138()`, `docs/reproductions/groot.md:6-24]`, `docs/reproductions/openpi.md:14-32]`, `docs/reproductions/dexbotic.md:6-13`()

---

