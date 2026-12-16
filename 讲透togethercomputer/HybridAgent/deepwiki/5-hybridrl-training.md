<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/HybridAgent · page 5 HybridRL Training · fetched 2026-12-02 -->

# HybridRL Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_rl/README.md](hybrid_rl/README.md)
- [hybrid_rl/__init__.py](hybrid_rl/__init__.py)
- [hybrid_rl/config.py](hybrid_rl/config.py)

</details>



This page provides an overview of HybridRL, a reinforcement learning subsystem that scales agentic reasoning by learning when to think in latent space and when to act via text. Using group-relative policy optimization (GRPO) over hybrid trajectories with live tools and exact rollout replay, HybridRL trains models to balance computational depth and external API interactions [hybrid_rl/README.md:1-9](). 

For technical details, see the child pages:
- [Rollout and Trajectory Collection](#5.1) — Hybrid policy rollout, trajectory representation, data loading of math/qa parquet tasks.
- [Rewards and Advantages](#5.2) — `r_correct` / `r_format` / `r_tool` reward terms, group normalization, GRPO objective and clipping.
- [Policy Update: Exact Rollout Replay](#5.3) — Replaying trajectories in embedding space, policy forward, minibatching, optimizer setup, frozen HybridLink.
- [Distributed Training Loop and Launch](#5.4) — `hybrid_rl/train.py` step loop, `dist.py` process-group utilities, `scripts/run_hybrid_rl.sh` env vars, logs/metrics/checkpoints.

Sources:
- `hybrid_rl/README.md:1-9`
- `hybrid_rl/__init__.py:1-4`

---

## 5.1 Rollout and Trajectory Collection

During training, each step samples a group of hybrid trajectories per question via hybrid policy rollout [hybrid_rl/README.md:3-8](). Data loading handles parquet files with abilities like `math` or `qa`, ground truth dictionaries, and extra info [hybrid_rl/README.md:18-20](). Presets and task parameters govern the rollout length, tool-call caps, and latent step bounds [hybrid_rl/config.py:8-27, hybrid_rl/README.md:33]().

For detailed information on hybrid policy rollout, trajectory representation, and parquet data loading, see [Rollout and Trajectory Collection](#5.1).

Sources:
- `hybrid_rl/README.md:3-8`
- `hybrid_rl/README.md:18-20`
- `hybrid_rl/config.py:8-27`
- `hybrid_rl/README.md:33`

---

## 5.2 Rewards and Advantages

Trajectory scoring combines correctness, format validation, and tool usage bonuses into a composite reward: $r = r_{\text{correct}} + r_{\text{format}} + r_{\text{tool}}$ [hybrid_rl/README.md:5-8](). 

| Term | Math Task | Search / QA Task |
|---|---|---|
| `r_correct` | Math-Verify equivalence of boxed answer, `0` or `1` [hybrid_rl/README.md:14]() | Token-level F1 of boxed answer, in `[0, 1]` [hybrid_rl/README.md:14]() |
| `r_format` | `0` or penalty (`-1.0`) for malformed tags or missing answers [hybrid_rl/config.py:41, hybrid_rl/README.md:15]() | Same format validation rules [hybrid_rl/README.md:15]() |
| `r_tool` | Small bonus (`0.1`) when correct and tools are used [hybrid_rl/config.py:40, hybrid_rl/README.md:16]() | Same tool bonus [hybrid_rl/README.md:16]() |

Group-normalized advantages feed into the GRPO objective with clipping parameters (`CLIP_EPS = 0.2`) [hybrid_rl/README.md:6]().

```mermaid
graph TD
    A["RawTrajectory"] --> B["ComputeCorrectness r_correct"]
    A --> C["ValidateFormat r_format"]
    A --> D["EvaluateToolUsage r_tool"]
    B --> E["CombinedReward r_total"]
    C --> E
    D --> E
    E --> F["GroupNormalization"]
    F --> G["AdvantageComputation"]
```
*Figure 5.1: Reward and advantage mapping from natural language trajectories to code-level evaluation structures.*

For details on reward terms, group normalization, and the GRPO objective, see [Rewards and Advantages](#5.2).

Sources:
- `hybrid_rl/README.md:5-16`
- `hybrid_rl/config.py:40-48`

---

## 5.3 Policy Update: Exact Rollout Replay

Policy updates re-evaluate sampled text positions by replaying recorded trajectories in embedding space, while `HybridLink` remains frozen [hybrid_rl/README.md:6-8](). Minibatching, gradient clipping (`MAX_GRAD_NORM = 1.0`), and Adam optimization update the model weights [hybrid_rl/config.py:44-53, hybrid_rl/README.md:7]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        T1["Hybrid Trajectory Collection"]
        T2["Embedding Space Replay"]
    end
    subgraph CodeEntitySpace
        C1["HybridAgentModel"]
        C2["HybridLink (Frozen)"]
        C3["Adam Optimizer Step"]
    end
    T1 --> T2
    T2 --> C1
    C1 --> C2
    C1 --> C3
```
*Figure 5.2: Bridging natural language trajectory space to code execution entities in `HybridAgentModel` during exact rollout replay.*

For details on embedding space replay, policy forward passes, and optimizer configurations, see [Policy Update: Exact Rollout Replay](#5.3).

Sources:
- `hybrid_rl/README.md:6-8`
- `hybrid_rl/config.py:44-53`

---

## 5.4 Distributed Training Loop and Launch

Distributed training relies on data parallelism across nodes and GPUs, configured via environment variables and launch scripts [hybrid_rl/README.md:25-31](). The training loop coordinates step execution, logging to `train.log`, `metrics.jsonl`, `rollouts.jsonl`, and periodic checkpointing [hybrid_rl/README.md:37](). Configuration is managed via `HybridRLConfig` and command-line arguments [hybrid_rl/config.py:60-106]().

For details on the `hybrid_rl/train.py` step loop, process-group utilities, and launch scripts, see [Distributed Training Loop and Launch](#5.4).

Sources:
- `hybrid_rl/README.md:25-37`
- `hybrid_rl/config.py:60-107`

---

