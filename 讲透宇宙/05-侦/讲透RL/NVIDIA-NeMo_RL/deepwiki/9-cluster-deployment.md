<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 9 Cluster Deployment · fetched 2026-11-13 -->

# Cluster Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cluster.md](docs/cluster.md)
- [docs/design-docs/logger.md](docs/design-docs/logger.md)
- [docs/testing.md](docs/testing.md)
- [infra/kind/get-helm.sh](infra/kind/get-helm.sh)
- [infra/kind/get-kubectl.sh](infra/kind/get-kubectl.sh)
- [infra/nrl_k8s/src/nrl_k8s/cli.py](infra/nrl_k8s/src/nrl_k8s/cli.py)
- [infra/nrl_k8s/src/nrl_k8s/defaults/defaults.example.yaml](infra/nrl_k8s/src/nrl_k8s/defaults/defaults.example.yaml)
- [infra/nrl_k8s/src/nrl_k8s/inspect.py](infra/nrl_k8s/src/nrl_k8s/inspect.py)
- [infra/nrl_k8s/src/nrl_k8s/k8s.py](infra/nrl_k8s/src/nrl_k8s/k8s.py)
- [infra/nrl_k8s/src/nrl_k8s/manifest.py](infra/nrl_k8s/src/nrl_k8s/manifest.py)
- [infra/nrl_k8s/src/nrl_k8s/orchestrate.py](infra/nrl_k8s/src/nrl_k8s/orchestrate.py)
- [infra/nrl_k8s/src/nrl_k8s/schema.py](infra/nrl_k8s/src/nrl_k8s/schema.py)
- [infra/nrl_k8s/tests/unit/test_manifest.py](infra/nrl_k8s/tests/unit/test_manifest.py)
- [infra/nrl_k8s/tests/unit/test_orchestrate.py](infra/nrl_k8s/tests/unit/test_orchestrate.py)
- [nemo_rl/distributed/ray_actor_environment_registry.py](nemo_rl/distributed/ray_actor_environment_registry.py)
- [nemo_rl/distributed/virtual_cluster.py](nemo_rl/distributed/virtual_cluster.py)
- [ray.sub](ray.sub)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/distributed/test_topology_placement.py](tests/unit/distributed/test_topology_placement.py)
- [tests/unit/distributed/test_virtual_cluster.py](tests/unit/distributed/test_virtual_cluster.py)

</details>



This page provides an overview of deploying NeMo RL on distributed compute clusters. It covers the containerization strategy, Ray cluster lifecycle management, and platform options. For platform-specific deployment instructions, see [SLURM Deployment](#9.1) and [Kubernetes Deployment](#9.2). For debugging and interactive development workflows, see [Interactive Development and Debugging](#9.3).

## Deployment Architecture Overview

NeMo RL uses a container-based deployment model where all training and inference workloads run inside Docker containers managed by Ray. The deployment architecture consists of three layers:

NeMo RL Cluster Deployment Layers
```mermaid
graph TB
    subgraph "Platform_Layer"
        [SLURM_Scheduler] -->|srun_containers| [Ray_Head_Node]
        [K8S_KubeRay_Operator] -->|pod_specs| [Ray_Head_Node]
    end

    subgraph "Ray_Cluster_Layer"
        [Ray_Head_Node] --- [Ray_Worker_Node_1]
        [Ray_Head_Node] --- [Ray_Worker_Node_2]
        [Ray_Head_Node] --- [DASHBOARD_PORT_8265]
    end

    subgraph "Container_Layer"
        [nemo_rl_Container] --> [PY_EXECUTABLES_BASE]
        [nemo_rl_Container] --> [PY_EXECUTABLES_VLLM]
    end

    subgraph "Execution_Layer"
        [Driver_Script] -->|ray.remote| [Policy_Actors]
        [Driver_Script] -->|ray.remote| [Generation_Actors]
        [Policy_Actors] -->|uses| [PY_EXECUTABLES_MCORE]
        [Generation_Actors] -->|uses| [PY_EXECUTABLES_VLLM]
    end

    [Ray_Head_Node] --> [nemo_rl_Container]
    [Ray_Worker_Node_1] --> [nemo_rl_Container]
```

**Sources:** [ray.sub:50-136](), [nemo_rl/distributed/virtual_cluster.py:55-78](), [docs/cluster.md:3-80]()

The architecture separates concerns across four layers:

| Layer | Responsibility | Key Components |
|---|---|---|
| **Platform Layer** | Resource allocation, job scheduling | SLURM (`sbatch`/`srun`) or Kubernetes (KubeRay, `nrl-k8s`) |
| **Ray Cluster Layer** | Distributed execution, actor placement | Head node (`PORT` 1200), worker nodes with placement groups |
| **Container Layer** | Environment isolation, dependency management | Docker image with multiple `uv` virtual environments |
| **Execution Layer** | Training/inference logic | Driver script, Policy/Generation actors |

## Containerization Strategy

NeMo RL uses a multi-stage Docker build to create optimized containers with isolated virtual environments for different backend combinations. This is critical for managing conflicting dependencies between backends like vLLM and Megatron.

### Environment Isolation

The container manages multiple Python environments to avoid dependency hell, abstracted via the `PY_EXECUTABLES` class [nemo_rl/distributed/virtual_cluster.py:55-78]():

| Environment | Purpose | Selection Extra |
|---|---|---|
| **SYSTEM** | System Python executable | `sys.executable` [nemo_rl/distributed/virtual_cluster.py:57]() |
| **BASE** | Core NeMo RL logic | `uv run --locked --directory {git_root}` [nemo_rl/distributed/virtual_cluster.py:59]() |
| **VLLM** | vLLM generation | `--extra vllm` [nemo_rl/distributed/virtual_cluster.py:62]() |
| **FSDP** | DTensor/FSDP2 training | `--extra fsdp` [nemo_rl/distributed/virtual_cluster.py:65]() |
| **AUTOMODEL** | NeMo AutoModel backend | `--extra automodel` [nemo_rl/distributed/virtual_cluster.py:68]() |
| **MCORE** | Megatron-Core training | `--extra mcore` [nemo_rl/distributed/virtual_cluster.py:71]() |
| **NEMO_GYM** | NeMo Gym environments | `--extra nemo_gym` [nemo_rl/distributed/virtual_cluster.py:74]() |
| **SGLANG** | SGLang generation | `--extra sglang` [nemo_rl/distributed/virtual_cluster.py:77]() |
| **TRTLLM** | TensorRT-LLM generation | `--extra trtllm` [nemo_rl/distributed/virtual_cluster.py:80]() |

**Sources:** [nemo_rl/distributed/virtual_cluster.py:55-80](), [nemo_rl/distributed/ray_actor_environment_registry.py:18-63](), [tests/unit/conftest.py:113-197]()

Ray actors are launched using these specific commands to ensure they load the correct shared libraries and dependencies. This is handled by setting `PY_EXECUTABLES.BASE` (or others) as the executable path in Ray task/actor definitions, as seen in `ACTOR_ENVIRONMENT_REGISTRY` [nemo_rl/distributed/ray_actor_environment_registry.py:33-63]().

## Ray Cluster Lifecycle Management

NeMo RL manages Ray clusters through the `RayVirtualCluster` class and the `init_ray` utility.

### Cluster Initialization Flow

NeMo RL Cluster Initialization Logic
```mermaid
graph TD
    A[init_ray()] --> B{Is Ray already initialized?};
    B -- Yes --> C[Check for CUDA_VISIBLE_DEVICES mismatch];
    C -- Mismatch --> D[ray.shutdown()];
    D --> E[ray.init(address="auto", resources={...})];
    C -- No mismatch --> F[Reuse existing Ray cluster];
    B -- No --> E;
    E --> G[RayVirtualCluster._init_placement_groups()];
    G --> H{Placement Group Creation Attempts};
    H -- Success --> I[Placement Group Ready];
    H -- Failure (ResourceInsufficientError) --> J[Retry with exponential backoff];
    J -- Max retries exhausted --> K[Raise ResourceInsufficientError];
    I --> L[Topology-aware sorting of bundles];
    L --> M[Assign bundles to placement groups];

    subgraph "Topology Awareness"
        L --> N[Read NVLINK_DOMAIN_PREFIX from Ray resources];
        L --> O[Read TOPO_RANK_KEY from Ray resources];
        N & O --> P[Sort nodes by NVLink domain and topological rank];
    end
```

**Sources:** [nemo_rl/distributed/virtual_cluster.py:21-28](), [nemo_rl/distributed/virtual_cluster.py:103-134](), [tests/unit/conftest.py:29-30](), [tests/unit/distributed/test_virtual_cluster.py:141-177](), [tests/unit/distributed/test_virtual_cluster.py:61-139]()

Key lifecycle steps:
- **init_ray()**: Attempts to attach to an existing cluster using `ray.init(address="auto")` [tests/unit/conftest.py:29-30](). It also handles reinitialization if `CUDA_VISIBLE_DEVICES` changes, ensuring correct GPU visibility [tests/unit/distributed/test_virtual_cluster.py:141-177]().
- **Placement Group Initialization**: The `RayVirtualCluster` class manages the creation of Ray placement groups, retrying with exponential backoff if resources are temporarily insufficient [tests/unit/distributed/test_virtual_cluster.py:61-139]().
- **Topology Awareness**: The cluster detects physical topology using custom Ray resources like `topo_rank` [nemo_rl/distributed/virtual_cluster.py:122]() and `nvlink_domain_` [nemo_rl/distributed/virtual_cluster.py:115]() to optimize rank placement across NVLink switches. This ensures that communication-intensive actors are placed on physically proximate nodes [tests/unit/distributed/test_topology_placement.py:137-161]().
- **Port Ranges**: To avoid collisions with the OS ephemeral range, NeMo RL uses strict port layouts (e.g., 1400-1999 for `DEFAULT_MASTER_PORT_RANGE`) [nemo_rl/distributed/virtual_cluster.py:80-117]().

## Deployment Platform Options

### SLURM Deployment

SLURM deployment uses the `ray.sub` script to manage the Ray cluster lifecycle on HPC systems.

**Key Features:**
- **GRES Detection**: The `maybe_gres_arg` function automatically detects GPU resources via `sinfo` to set the appropriate `--gres=gpu:X` flags [ray.sub:43-59]().
- **Port Management**: Configures internal Ray ports (e.g., `NODE_MANAGER_PORT` 1301, `OBJECT_MANAGER_PORT` 1303) to avoid the OS ephemeral range [ray.sub:104-110]().
- **Interactive Mode**: If no `COMMAND` is provided, the cluster remains idle, and a `[JOB_ID]-attach.sh` script is generated for interactive debugging [docs/cluster.md:43-80]().
- **Environment Variables**: Supports various environment variables for configuration, including `CONTAINER`, `MOUNTS`, `HF_HOME`, `WANDB_API_KEY`, and `GPUS_PER_NODE` [docs/cluster.md:98-152]().

For details, see [SLURM Deployment](#9.1).

### Kubernetes Deployment

Kubernetes deployment leverages the KubeRay operator and specialized tooling like `nrl-k8s`.

**Key Features:**
- **nrl-k8s CLI**: A command-line utility for managing `RayCluster` and `RayJob` manifests [infra/nrl_k8s/src/nrl_k8s/cli.py:14-38](). It supports various modes like `INTERACTIVE` and `BATCH` [infra/nrl_k8s/src/nrl_k8s/cli.py:135-136]().
- **Disaggregated Architecture**: Supports splitting generation, gym, and training into separate clusters, each with its own `RayCluster` manifest [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:14-31]().
- **KAI Scheduler**: Integrates with the KAI scheduler for gang-scheduling and topology-aware placement on NVIDIA clusters.
- **Manifest Generation**: The `nrl-k8s` tool generates Kubernetes manifests for `RayCluster`, `ComputeDomain`, `DynamoGraphDeployment`, and `ResourceClaimTemplate` [infra/nrl_k8s/src/nrl_k8s/manifest.py]().

For details, see [Kubernetes Deployment](#9.2).

## Resource and Port Configuration

NeMo RL requires specific port ranges to be open for Ray's internal communication and backend services.

| Component | Default Port / Range | Source Reference |
|---|---|---|
| Ray Head Node Port | 1200 | [ray.sub:112]() |
| Ray Client Server Port | 1201 | [ray.sub:113]() |
| Ray Dashboard | 8265 | [ray.sub:115]() |
| Node Manager Port | 1301 | [ray.sub:104]() |
| Object Manager Port | 1303 | [ray.sub:105]() |
| Runtime Env Agent Port | 1305 | [ray.sub:106]() |
| Dashboard Agent gRPC Port | 1307 | [ray.sub:107]() |
| Metrics Export Port | 1309 | [ray.sub:108]() |
| Master Address / TCPStore | 1400-1999 | [nemo_rl/distributed/virtual_cluster.py:114-117]() |
| NeMo RL Generation HTTP Servers | 3000-4999 | [nemo_rl/distributed/virtual_cluster.py:97-98]() |
| NeMo Gym HTTP Servers | 5000-5999 | [nemo_rl/distributed/virtual_cluster.py:99-100]() |
| vLLM Engine Rendezvous | 7000+ (100 per engine) | [nemo_rl/distributed/virtual_cluster.py:103-104]() |
| SGLang Router | 8600-8799 | [nemo_rl/distributed/virtual_cluster.py:110-111]() |
| SGLang Prometheus Metrics | 8800-8999 | [nemo_rl/distributed/virtual_cluster.py:112-113]() |

**Sources:** [ray.sub:104-115](), [nemo_rl/distributed/virtual_cluster.py:97-117]()

---
**Sources:**
- [ray.sub:1-157]()
- [nemo_rl/distributed/virtual_cluster.py:34-178]()
- [docs/cluster.md:1-180]()
- [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:14-61]()
- [infra/nrl_k8s/src/nrl_k8s/cli.py:14-206]()
- [tests/unit/conftest.py:74-197]()
- [nemo_rl/distributed/ray_actor_environment_registry.py:18-63]()
- [tests/unit/distributed/test_virtual_cluster.py:61-177]()
- [tests/unit/distributed/test_topology_placement.py:137-161]()

---

