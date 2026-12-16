<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 3 Quick Start Guide · fetched 2026-11-19 -->

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/data.rst](docs/api/data.rst)
- [docs/api/single_controller.rst](docs/api/single_controller.rst)
- [docs/examples/gsm8k_example.rst](docs/examples/gsm8k_example.rst)
- [docs/examples/skypilot_examples.rst](docs/examples/skypilot_examples.rst)
- [docs/start/multinode.rst](docs/start/multinode.rst)
- [docs/start/quickstart.rst](docs/start/quickstart.rst)
- [docs/start/ray_debug_tutorial.rst](docs/start/ray_debug_tutorial.rst)
- [examples/tutorial/README.md](examples/tutorial/README.md)
- [examples/tutorial/skypilot/README.md](examples/tutorial/skypilot/README.md)
- [examples/tutorial/slurm/ray_on_slurm.slurm](examples/tutorial/slurm/ray_on_slurm.slurm)

</details>



This page serves as the entry point for running your first end-to-end reinforcement learning workflow with **verl**, focusing on training a language model with PPO on the GSM8K math dataset [docs/start/quickstart.rst:3-7]().

As a parent page, this section provides a high-level conceptual overview of setting up your first training run and scaling across clusters. For step-by-step walkthroughs and multi-node execution guides, see the child pages below:
- [GSM8K PPO Walkthrough](#3.1) — Detailed instructions on data preprocessing, running the PPO training script, and evaluating metrics.
- [Multi-Node and Cluster Launch](#3.2) — Tutorials for scaling distributed training across multiple nodes using Ray, Slurm, and SkyPilot.

Sources: [docs/start/quickstart.rst:3-7]()

---

## Overview of the Quick Start Workflow

Training a model with PPO in `verl` involves preparing a formatted dataset, acquiring a base instruct model, and orchestrating distributed workers via Ray [docs/start/quickstart.rst:16-37](). The framework uses a rule-based reward function to score generated responses against ground-truth math solutions [docs/start/quickstart.rst:84-90]().

Title: PPO Training Architecture and Code Entities
```mermaid
graph TD
    EntryPoint["verl.trainer.main_ppo"] --> Trainer["RayPPOTrainer"]
    Trainer --> WorkerGroup["RayWorkerGroup"]
    WorkerGroup --> ActorWorker["ActorRolloutRefWorker"]
    WorkerGroup --> CriticWorker["TrainingWorker"]
    ActorWorker --> RolloutEngine["vLLMRollout"]
    ActorWorker --> TrainingEngine["FSDPEngine"]
    Trainer --> DataInterface["DataProto"]
```
Sources: [docs/start/quickstart.rst:102-127](), [docs/api/data.rst:6-11](), [docs/api/single_controller.rst:27-28]()

Title: End-to-End Dataflow and Worker Coordination
```mermaid
graph LR
    Dataset["examples/data_preprocess/gsm8k.py"] --> Parquet["DataProto parquet"]
    Parquet --> Trainer["RayPPOTrainer.fit"]
    Trainer --> Rollout["vLLMRollout.generate_sequences"]
    Rollout --> Reward["verl.utils.reward_score.gsm8k.py"]
    Reward --> Advantage["Advantage Estimation"]
    Advantage --> Update["Actor/Critic Parameter Update"]
```
Sources: [docs/start/quickstart.rst:66-90](), [docs/api/data.rst:6-11]()

Sources: [docs/start/quickstart.rst:16-90](), [docs/api/data.rst:6-11]()

---

## 3.1. GSM8K PPO Walkthrough

The GSM8K walkthrough demonstrates how to convert raw elementary school math problems into parquet format, configure model paths (`Qwen/Qwen2.5-0.5B-Instruct`), and launch rule-based reward PPO training [docs/start/quickstart.rst:43-90](). The example uses `verl.trainer.main_ppo` [docs/start/quickstart.rst:102]() with specific Hydra configurations for data, model, and trainer settings [docs/start/quickstart.rst:103-127]().

For comprehensive instructions on setting up your environment, running the preprocessing script `examples/data_preprocess/gsm8k.py`, executing `verl.trainer.main_ppo`, and analyzing console metrics, see [GSM8K PPO Walkthrough](#3.1).

Sources: [docs/start/quickstart.rst:43-128](), [docs/examples/gsm8k_example.rst:25-49]()

---

## 3.2. Multi-Node and Cluster Launch

Scaling beyond a single GPU involves orchestrating multiple worker groups across cluster nodes. `verl` integrates natively with cluster management layers to handle resource allocation and inter-node communication. The `trainer.nnodes` and `trainer.n_gpus_per_node` configurations in the PPO training script control the distributed setup [docs/start/quickstart.rst:123-124](). Ray's `runtime_env.py_executable` can be configured to ensure consistent Python environments across all workers, especially when using `uv` for dependency management [docs/start/quickstart.rst:33-35]().

`verl` supports launching distributed training jobs on Ray clusters, Slurm, and cloud platforms via SkyPilot. For Ray, you can manually start head and worker nodes and submit jobs using `ray job submit` [docs/start/multinode.rst:10-68](). For Slurm, a provided template `examples/tutorial/slurm/ray_on_slurm.slurm` demonstrates how to set up a Ray cluster and launch a PPO job [examples/tutorial/slurm/ray_on_slurm.slurm:1-135](). SkyPilot configurations are available in `examples/tutorial/skypilot/` for deploying PPO and GRPO training on Kubernetes or various cloud providers [docs/start/multinode.rst:70-82]().

For tutorials on deploying and managing training jobs across multi-node clusters using Ray, Slurm, and SkyPilot, see [Multi-Node and Cluster Launch](#3.2).

Sources: [docs/start/quickstart.rst:33-35](), [docs/start/quickstart.rst:123-124](), [docs/start/multinode.rst:10-82](), [examples/tutorial/slurm/ray_on_slurm.slurm:1-135](), [examples/tutorial/skypilot/README.md:1-115]()

---

