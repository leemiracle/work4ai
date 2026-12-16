<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · extra page Host Configuration Reference · fetched 2026-12-07 -->

# Host Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/host/src/alpagym_host/conf/default.yaml](packages/host/src/alpagym_host/conf/default.yaml)
- [packages/host/src/alpagym_host/conf/deploy/local.yaml](packages/host/src/alpagym_host/conf/deploy/local.yaml)
- [packages/host/src/alpagym_host/conf/deploy/slurm.yaml](packages/host/src/alpagym_host/conf/deploy/slurm.yaml)
- [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml](packages/host/src/alpagym_host/conf/policy/alpamayo.yaml)
- [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml](packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml)
- [packages/host/src/alpagym_host/conf/reward/metrics.yaml](packages/host/src/alpagym_host/conf/reward/metrics.yaml)
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml](packages/host/src/alpagym_host/conf/reward/progress_safety.yaml)
- [packages/host/src/alpagym_host/conf/run/public_2507_1epoch.yaml](packages/host/src/alpagym_host/conf/run/public_2507_1epoch.yaml)
- [packages/host/src/alpagym_host/conf/topology/local_colocated_1gpu.yaml](packages/host/src/alpagym_host/conf/topology/local_colocated_1gpu.yaml)
- [packages/host/src/alpagym_host/conf/topology/local_disaggregated_2gpu.yaml](packages/host/src/alpagym_host/conf/topology/local_disaggregated_2gpu.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml](packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_2_2.yaml](packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_2_2.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_distributed_shared_cosmos_2_3.yaml](packages/host/src/alpagym_host/conf/topology/slurm_distributed_shared_cosmos_2_3.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_full_node_1_3_4.yaml](packages/host/src/alpagym_host/conf/topology/slurm_full_node_1_3_4.yaml)
- [packages/host/src/alpagym_host/conf/topology/slurm_partial_node_1_2_1.yaml](packages/host/src/alpagym_host/conf/topology/slurm_partial_node_1_2_1.yaml)
- [packages/host/src/alpagym_host/conf/transport/disk.yaml](packages/host/src/alpagym_host/conf/transport/disk.yaml)
- [packages/host/src/alpagym_host/conf/transport/nccl.yaml](packages/host/src/alpagym_host/conf/transport/nccl.yaml)
- [packages/host/src/hydra_plugins/alpagym_config_discovery/__init__.py](packages/host/src/hydra_plugins/alpagym_config_discovery/__init__.py)
- [packages/host/src/hydra_plugins/alpagym_config_discovery/search_path_plugin.py](packages/host/src/hydra_plugins/alpagym_config_discovery/search_path_plugin.py)

</details>



The AlpaGym host configuration system is built on **Hydra**, providing a hierarchical, composable schema for defining Reinforcement Learning (RL) experiments. It manages the lifecycle of a run by orchestrating simulator topologies, policy parameters, reward functions, and hardware deployment settings (Local vs. Slurm).

## Configuration Architecture

The configuration is structured into several primary groups that define the execution environment and RL logic. The discovery of these configurations is handled by the `AlpagymSearchPathPlugin` [packages/host/src/hydra_plugins/alpagym_config_discovery/search_path_plugin.py:7-21](), which ensures that the `alpagym_host.conf` package is available to Hydra.

### Configuration Groups Relationship
The following diagram illustrates how different configuration groups interact to form a complete `resolved_config` [packages/host/src/alpagym_host/conf/default.yaml:27-27]().

**Hydra Configuration Composition**
```mermaid
graph TD
    subgraph "Base Layer"
        Default["default.yaml"]
        Schema["config_schema.yaml"]
    end

    subgraph "Deployment & Topology"
        Deploy["deploy/ (local | slurm)"]
        Topo["topology/ (colocated | disaggregated)"]
    end

    subgraph "RL Logic"
        Policy["policy/ (alpamayo)"]
        Reward["reward/ (distance_to_gt | metrics)"]
        Transport["transport/ (disk | nccl)"]
    end

    subgraph "Experiment Overrides"
        Run["run/ (dataset | batch_size)"]
        Exp["experiment/ (one-off tweaks)"]
    end

    Default --> Schema
    Default --> Deploy
    Default --> Topo
    Default --> Policy
    Default --> Reward
    Default --> Transport
    Run -.-> Default
    Exp -.-> Run
```
**Sources:** [packages/host/src/alpagym_host/conf/default.yaml:1-12](), [packages/host/src/hydra_plugins/alpagym_config_discovery/search_path_plugin.py:7-21]()

---

## Core Configuration Groups

### 1. Default Schema (`default.yaml`)
The `default.yaml` file serves as the root schema. It defines global paths like `run_root` [packages/host/src/alpagym_host/conf/default.yaml:14-14]() and `cache_root_dir` [packages/host/src/alpagym_host/conf/default.yaml:19-19]().

Key parameters include:
*   **`expected_valid_steps`**: The number of policy steps the trainer's packer expects per rollout [packages/host/src/alpagym_host/conf/default.yaml:47-47]().
*   **`alpasim`**: Controls the AlpaSim checkout via `repo_url` and `repo_ref` [packages/host/src/alpagym_host/conf/default.yaml:66-67](), and defines Wizard arguments like `topology` and `control_timestep_us` [packages/host/src/alpagym_host/conf/default.yaml:71-75]().
*   **`perf`**: Configures instrumentation, including `sample_every_n` and resource monitoring intervals [packages/host/src/alpagym_host/conf/default.yaml:85-98]().

**Sources:** [packages/host/src/alpagym_host/conf/default.yaml:1-167]()

### 2. Deployment Presets (`deploy/`)
Deployment presets determine how the AlpaGym CLI behaves when launched.

| Preset | Command | Description |
| :--- | :--- | :--- |
| `local` | `run` | Executes the host CLI inline in the current shell [packages/host/src/alpagym_host/conf/deploy/local.yaml:4-4](). |
| `slurm` | `submit` | Submits a Slurm job using the configured `partition`, `account`, and `container_image` [packages/host/src/alpagym_host/conf/deploy/slurm.yaml:5-17](). |

**Sources:** [packages/host/src/alpagym_host/conf/deploy/local.yaml:1-13](), [packages/host/src/alpagym_host/conf/deploy/slurm.yaml:1-34]()

### 3. Topology Presets (`topology/`)
Topologies define the physical mapping of processes to GPUs and nodes.

*   **`local_colocated_1gpu`**: Sets `backend: local_process` and runs AlpaSim and Cosmos on a single GPU [packages/host/src/alpagym_host/conf/topology/local_colocated_1gpu.yaml:8-17]().
*   **`slurm_distributed_1_1_1`**: A 3-node Slurm configuration (1 Policy node, 1 Rollout node, 1 AlpaSim node) [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml:10-18](). It overrides the transport to `nccl` for cross-node data flow [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml:7-7]().

**Sources:** [packages/host/src/alpagym_host/conf/topology/local_colocated_1gpu.yaml:1-21](), [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml:1-34]()

---

## Policy and Reward Configuration

### Policy Config (`policy/alpamayo.yaml`)
Defines the `InferenceModel` and `Policy` behavior. It specifies the `kind: alpamayo` [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml:2-2](), input resolutions [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml:12-12](), and sampling parameters like `top_p` and `temperature` [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml:22-24]().

### Reward Config (`reward/`)
Rewards are defined as a list of `terms`.
*   **`distance_to_gt`**: Penalizes deviation from ground truth trajectory [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml:4-5]().
*   **`metrics`**: Assigns weights to simulator metrics like `progress` or `collision_any` [packages/host/src/alpagym_host/conf/reward/metrics.yaml:4-9]().

**Sources:** [packages/host/src/alpagym_host/conf/policy/alpamayo.yaml:1-35](), [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml:1-6](), [packages/host/src/alpagym_host/conf/reward/metrics.yaml:1-10]()

---

## Data Flow: Config to Execution

The configuration determines the `Transport` mechanism used to move episodes from Rollout Workers to Trainers.

**Transport Selection Logic**
```mermaid
graph LR
    subgraph "Host Config Decision"
        A["Topology Choice"] --> B{Cross-Node?}
        B -- "No (Local/Colocated)" --> C["transport: disk"]
        B -- "Yes (Distributed)" --> D["transport: nccl"]
    end

    subgraph "Code Entity Space"
        C --> E["DiskEpisodeWriter"]
        D --> F["NcclEpisodeWriter"]
        E --> G["JSON Artifacts"]
        F --> H["NCCL Tensors"]
    end
```
**Sources:** [packages/host/src/alpagym_host/conf/topology/slurm_distributed_1_1_1.yaml:7-7](), [packages/host/src/alpagym_host/conf/default.yaml:6-6]()

### Execution Overrides (`run/`)
Specific experiments are defined in the `run/` directory. For example, `public_2507_1epoch.yaml` overrides the `test_suite_id` and configures Cosmos training hyperparameters like `train_batch_per_replica` and `mini_batch` sizes [packages/host/src/alpagym_host/conf/run/public_2507_1epoch.yaml:4-19]().

---

## Configuration Parameter Reference

| Group | Parameter | Description |
| :--- | :--- | :--- |
| `execution` | `backend` | Either `local_process` or `slurm` [packages/host/src/alpagym_host/conf/default.yaml:24-24](). |
| `cosmos` | `mode` | `colocated` (Policy+Rollout share GPU) or `disaggregated` [packages/host/src/alpagym_host/conf/default.yaml:101-101](). |
| `cosmos.train` | `optm_lr` | Learning rate for the AdamW optimizer [packages/host/src/alpagym_host/conf/default.yaml:111-111](). |
| `cosmos.rollout`| `prefetch_rollout`| Overlaps batch generation with simulation [packages/host/src/alpagym_host/conf/default.yaml:157-157](). |
| `alpasim` | `wizard_args` | Dictionary of arguments passed to the AlpaSim Wizard launcher [packages/host/src/alpagym_host/conf/default.yaml:70-83](). |

**Sources:** [packages/host/src/alpagym_host/conf/default.yaml:21-167]()

---

