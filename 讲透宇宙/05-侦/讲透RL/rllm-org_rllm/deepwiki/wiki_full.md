# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the RLLM (Reinforcement Learning for Language Models) framework. It covers the core architectural components, training pipeline, and key abstractions that enable reinforcement learning-based post-training of language model agents.

For installation instructions, see [Installation and Setup](#1.1). For hands-on examples, see [Quick Start Guide](#1.2). For detailed information on specific subsystems, refer to [Core Architecture](#2), [Training Backends](#3), [Agents and Environments](#4), and [Reward System](#5).

Sources: [README.md:1-131](), [pyproject.toml:1-192]()

---

## What is RLLM

RLLM is an open-source framework for post-training language agents via reinforcement learning. It provides:

- **Unified API** for training agents across multiple backends (VERL for distributed training, Tinker for service-based training, Fireworks for API-based training)
- **Flexible agent-environment abstraction** supporting various interaction paradigms (single-step, multi-step, workflow-based, SDK-based)
- **Domain-specific implementations** for code generation, math problem solving, software engineering, and web navigation
- **Comprehensive reward system** with sandboxed code execution, symbolic/numeric grading, and task-specific evaluation

The framework is built on top of standard RL libraries (Ray, PyTorch, FSDP) and integrates with modern LLM inference engines (vLLM, SGLang) to enable scalable training from single-GPU development to multi-node distributed setups.

Sources: [README.md:24-40](), [pyproject.toml:6-8]()

---

## Core Architecture: Code Entity Mapping

The following diagram maps RLLM's conceptual components to their concrete implementations in code:

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["CLI Scripts<br/>train_agent_ppo.py<br/>train_workflow_pipeline.py"]
        AgentTrainer["AgentTrainer<br/>rllm/trainer/agent_trainer.py"]
    end
    
    subgraph "Backend Implementations"
        VerlTrainer["AgentPPOTrainer<br/>AgentWorkflowPPOTrainer<br/>rllm/trainer/verl/"]
        TinkerTrainer["TinkerAgentTrainer<br/>TinkerWorkflowTrainer<br/>rllm/trainer/tinker/"]
        FireworksTrainer["FireworksAgentWorkflowPPOTrainer<br/>rllm/trainer/verl/train_workflow_pipeline.py"]
    end
    
    subgraph "Execution Engines"
        AgentExecEngine["AgentExecutionEngine<br/>AsyncAgentExecutionEngine<br/>rllm/engine/agent_execution_engine.py"]
        WorkflowEngine["AgentWorkflowEngine<br/>rllm/engine/agent_workflow_engine.py"]
        SdkEngine["AgentSdkEngine<br/>rllm/engine/agent_sdk_engine.py"]
    end
    
    subgraph "Rollout Engines"
        VerlEngine["VerlEngine<br/>rllm/engine/rollout/verl_engine.py"]
        OpenAIEngine["OpenAIEngine<br/>rllm/engine/rollout/openai_engine.py"]
        TinkerEngine["TinkerEngine<br/>rllm/engine/rollout/tinker_engine.py"]
    end
    
    subgraph "Agent-Environment Framework"
        BaseAgent["BaseAgent<br/>rllm/agents/agent.py"]
        BaseEnv["BaseEnv<br/>rllm/environments/base/base_env.py"]
        Workflow["Workflow<br/>rllm/workflows/workflow.py"]
    end
    
    subgraph "Domain Implementations"
        FrozenLakeAgent["FrozenLakeAgent<br/>rllm/agents/frozenlake_agent.py"]
        SWEAgent["SWEAgent<br/>rllm/agents/swe/swe_agent.py"]
        WebArenaAgent["WebArenaAgent<br/>rllm/agents/webarena/"]
        FrozenLakeEnv["FrozenLakeEnv<br/>rllm/environments/frozenlake/"]
        SWEEnv["SWEEnv<br/>rllm/environments/swe/"]
        BrowserGymEnv["BrowserGymEnv<br/>rllm/environments/browsergym/"]
    end
    
    subgraph "Reward System"
        RewardFunction["RewardFunction<br/>rllm/rewards/reward_fn.py"]
        RewardCodeFn["RewardCodeFn<br/>rllm/rewards/reward_code.py"]
        RewardMathFn["RewardMathFn<br/>rllm/rewards/reward_math.py"]
    end
    
    CLI --> AgentTrainer
    AgentTrainer -->|"backend='verl'"| VerlTrainer
    AgentTrainer -->|"backend='tinker'"| TinkerTrainer
    AgentTrainer -->|"backend='fireworks'"| FireworksTrainer
    
    VerlTrainer --> AgentExecEngine
    VerlTrainer --> WorkflowEngine
    VerlTrainer --> SdkEngine
    TinkerTrainer --> AgentExecEngine
    TinkerTrainer --> WorkflowEngine
    FireworksTrainer --> WorkflowEngine
    
    AgentExecEngine --> VerlEngine
    AgentExecEngine --> OpenAIEngine
    AgentExecEngine --> TinkerEngine
    WorkflowEngine --> VerlEngine
    WorkflowEngine --> OpenAIEngine
    WorkflowEngine --> TinkerEngine
    SdkEngine --> VerlEngine
    
    AgentExecEngine --> BaseAgent
    AgentExecEngine --> BaseEnv
    WorkflowEngine --> Workflow
    
    BaseAgent --> FrozenLakeAgent
    BaseAgent --> SWEAgent
    BaseAgent --> WebArenaAgent
    BaseEnv --> FrozenLakeEnv
    BaseEnv --> SWEEnv
    BaseEnv --> BrowserGymEnv
    
    BaseEnv --> RewardFunction
    Workflow --> RewardFunction
    RewardFunction --> RewardCodeFn
    RewardFunction --> RewardMathFn
```

Sources: [rllm/trainer/agent_trainer.py:1-179](), [rllm/engine/agent_execution_engine.py:1-623](), [rllm/agents/agent.py](), [rllm/environments/base/base_env.py]()

---

## Training Pipeline: From Tasks to Model Updates

The following diagram shows the end-to-end training flow with specific code components:

```mermaid
graph LR
    subgraph "Data Loading"
        ParquetFiles["Parquet Files<br/>train.parquet, test.parquet"]
        DataLoader["DataLoader<br/>verl.utils.dataset"]
    end
    
    subgraph "Initialization"
        RayInit["Ray Init<br/>get_ppo_ray_runtime_env()<br/>rllm/trainer/verl/ray_runtime_env.py"]
        ModelLoad["Model Loading<br/>actor_rollout_ref.model.path"]
        WorkerGroups["Worker Groups<br/>ActorRollout, Critic, RefPolicy"]
    end
    
    subgraph "Trajectory Generation"
        ExecEngine["AgentExecutionEngine<br/>trajectory_generator()"]
        RolloutManager["AsyncRolloutManager<br/>VerlEngine"]
        AgentEnvLoop["agent.update_from_env()<br/>agent.update_from_model()<br/>env.step()"]
    end
    
    subgraph "Data Processing"
        EpisodeAssembly["assemble_steps()<br/>DataProtoHandler"]
        Tokenization["ChatTemplateParser<br/>convert_messages_to_tokens_and_masks()"]
        FilterSamples["CompactFilter<br/>RejectionSample<br/>config.rllm.compact_filtering"]
    end
    
    subgraph "Advantage Computation"
        AdvCompute["AdvantageEstimator<br/>GRPO/REINFORCE/GAE<br/>config.algorithm.adv_estimator"]
        StepwiseBroadcast["StepwiseAdvantage<br/>config.rllm.stepwise_advantage"]
    end
    
    subgraph "Model Updates"
        ActorUpdate["Actor.update_policy()<br/>PPO clipped objective<br/>config.actor_rollout_ref.actor"]
        CriticUpdate["Critic.update_critic()<br/>Value function loss"]
        Checkpoint["CheckpointManager<br/>config.trainer.save_freq"]
    end
    
    ParquetFiles --> DataLoader
    DataLoader --> RayInit
    RayInit --> ModelLoad
    ModelLoad --> WorkerGroups
    WorkerGroups --> ExecEngine
    ExecEngine --> RolloutManager
    RolloutManager --> AgentEnvLoop
    AgentEnvLoop --> EpisodeAssembly
    EpisodeAssembly --> Tokenization
    Tokenization --> FilterSamples
    FilterSamples --> AdvCompute
    AdvCompute --> StepwiseBroadcast
    StepwiseBroadcast --> CriticUpdate
    CriticUpdate --> ActorUpdate
    ActorUpdate --> Checkpoint
    Checkpoint --> DataLoader
```

Sources: [rllm/engine/agent_execution_engine.py:505-553](), [rllm/trainer/verl/ray_runtime_env.py:1-78]()

---

## Key Components

### AgentTrainer: Unified Training Interface

The `AgentTrainer` class provides a single entry point for training agents regardless of backend:

```python
trainer = AgentTrainer(
    workflow_class=SolverJudgeWorkflow,  # or agent_class + env_class
    workflow_args={...},                  # or agent_args + env_args
    config={...},                         # configuration overrides
    backend="verl",                       # or "tinker", "fireworks"
)
trainer.train()
```

The trainer dispatches to backend-specific implementations:
- **VERL**: Distributed PPO training with Ray ([rllm/trainer/verl/train_agent_ppo.py]())
- **Tinker**: Service-based training ([rllm/trainer/tinker/]())
- **Fireworks**: API-based pipeline training ([rllm/trainer/verl/train_workflow_pipeline.py]())

Sources: [rllm/trainer/agent_trainer.py:9-179]()

### Execution Engines: Trajectory Generation

Three execution engines handle different interaction paradigms:

| Engine | Use Case | Key Methods | File Path |
|--------|----------|-------------|-----------|
| `AgentExecutionEngine` | Direct agent-environment interaction | `run_agent_trajectory_async()`, `trajectory_generator()` | [rllm/engine/agent_execution_engine.py:26-618]() |
| `AgentWorkflowEngine` | Multi-agent workflows | `execute_workflow()`, `workflow_pool_executor()` | [rllm/engine/agent_workflow_engine.py]() |
| `AgentSdkEngine` | SDK-based function workflows | `execute_workflow()`, trace collection via `VerlProxyManager` | [rllm/engine/agent_sdk_engine.py]() |

All engines use asynchronous execution with semaphores to manage concurrency.

Sources: [rllm/engine/agent_execution_engine.py:26-623]()

### Rollout Engines: LLM Inference Abstraction

The `RolloutEngine` interface abstracts LLM inference across different backends:

| Implementation | Backend | Features | File Path |
|----------------|---------|----------|-----------|
| `VerlEngine` | vLLM/SGLang | High-throughput batch inference, async request handling | [rllm/engine/rollout/verl_engine.py]() |
| `OpenAIEngine` | OpenAI API | External API calls with retry logic | [rllm/engine/rollout/openai_engine.py]() |
| `TinkerEngine` | Tinker Service | Service-based inference via HTTP/gRPC | [rllm/engine/rollout/tinker_engine.py]() |

Key method signature:
```python
async def get_model_response(
    self, 
    prompt: list[dict] | str,
    application_id: str,
    **kwargs
) -> ModelOutput
```

Sources: [rllm/engine/agent_execution_engine.py:129-163]()

### Agent-Environment Framework

The framework provides base abstractions and domain-specific implementations:

**Base Classes:**
- `BaseAgent`: Defines `reset()`, `update_from_env()`, `update_from_model()` methods ([rllm/agents/agent.py]())
- `BaseEnv`: Defines `reset()`, `step()`, `close()`, `is_multithread_safe()` methods ([rllm/environments/base/base_env.py]())

**Domain Implementations:**
- **FrozenLake**: Simple grid navigation ([rllm/agents/frozenlake_agent.py:13-236](), [rllm/environments/frozenlake/frozenlake.py:94-296]())
- **SWE**: Software engineering tasks with R2E-Gym backend ([rllm/agents/swe/](), [rllm/environments/swe/]())
- **WebArena**: Web navigation with BrowserGym ([rllm/agents/webarena/](), [rllm/environments/browsergym/browsergym.py:8-91]())

Sources: [rllm/agents/frozenlake_agent.py:1-236](), [rllm/environments/frozenlake/frozenlake.py:1-296](), [rllm/environments/browsergym/browsergym.py:1-91]()

### Configuration System

RLLM uses Hydra and OmegaConf for hierarchical configuration management:

```yaml
# rllm/trainer/config/agent_ppo_trainer.yaml
data:
  train_batch_size: 64
  max_prompt_length: 1024
  max_response_length: 8192

actor_rollout_ref:
  model:
    path: "Qwen/Qwen3-VL-2B-Instruct"
  rollout:
    name: "vllm"
    temperature: 0.6

algorithm:
  adv_estimator: "grpo"

rllm:
  workflow:
    use_workflow: true
  stepwise_advantage:
    enable: true
```

CLI overrides follow Hydra syntax:
```bash
python train_agent_ppo.py \
    data.train_batch_size=32 \
    actor_rollout_ref.rollout.temperature=0.8
```

Sources: [rllm/trainer/agent_trainer.py:82-91](), [examples/geo3k/train_geo3k.sh:1-57]()

### Reward System

The reward system dispatches evaluation based on task type:

```python
class RewardFunction(Protocol):
    def __call__(self, task: dict, response: str) -> RewardOutput:
        ...

@dataclass
class RewardOutput:
    reward: float
    is_correct: bool
    metadata: dict
```

Domain-specific implementations:
- **Code**: Sandboxed execution with multiprocessing/firejail ([rllm/rewards/reward_code.py]())
- **Math**: Symbolic (sympy) and numeric (mathd) grading ([rllm/rewards/reward_math.py]())
- **SWE**: R2E-Gym Docker-based test execution
- **Web/GAIA**: Task-specific evaluation functions

Sources: [rllm/rewards/reward_fn.py]()

---

## Ray Runtime Environment

RLLM uses Ray for distributed execution with custom runtime configuration:

```python
def get_ppo_ray_runtime_env():
    """
    Returns Ray runtime environment with:
    - Forwarded environment variables (VLLM_, CUDA_, NCCL_, etc.)
    - Worker process setup hook for patching
    """
    env = PPO_RAY_RUNTIME_ENV["env_vars"].copy()
    env.update(_get_forwarded_env_vars())
    return {"env_vars": env}
```

The `RLLM_EXCLUDE` environment variable allows selective exclusion:
```bash
RLLM_EXCLUDE=VLLM*,CUDA*,NCCL_IB_DISABLE python train.py
```

**Forwarded Prefixes:**
`VLLM_`, `SGL_`, `SGLANG_`, `HF_`, `TOKENIZERS_`, `DATASETS_`, `TORCH_`, `PYTORCH_`, `DEEPSPEED_`, `MEGATRON_`, `NCCL_`, `CUDA_`, `CUBLAS_`, `CUDNN_`, `NV_`, `NVIDIA_`

Sources: [rllm/trainer/verl/ray_runtime_env.py:1-78](), [tests/trainer/verl/test_ray_runtime_env.py:1-240]()

---

## Multi-Backend Architecture Comparison

| Feature | VERL | Tinker | Fireworks |
|---------|------|--------|-----------|
| **Execution** | Distributed Ray workers | Single-machine or service-based | Ray orchestration + API calls |
| **Inference** | vLLM/SGLang (local) | Tinker service (HTTP/gRPC) | Fireworks API (external) |
| **Parallelism** | FSDP, model parallelism | Single-GPU or offloading | Pipeline-based |
| **Agent Support** | Direct agent-env + workflows | Direct agent-env + workflows | Workflows only |
| **Trace Collection** | VerlProxyManager + SQLite | Not supported | Not supported |
| **Use Case** | Large-scale multi-GPU training | Development, single-machine, service deployment | No local GPU, API-based |

Sources: [rllm/trainer/agent_trainer.py:30-98]()

---

## Data Flow Example: FrozenLake Training

The following diagram shows concrete code flow for training a FrozenLake agent:

```mermaid
sequenceDiagram
    participant User
    participant AgentTrainer
    participant VerlTrainer
    participant AgentExecutionEngine
    participant FrozenLakeAgent
    participant FrozenLakeEnv
    participant VerlEngine
    
    User->>AgentTrainer: __init__(agent_class=FrozenLakeAgent, env_class=FrozenLakeEnv, backend="verl")
    User->>AgentTrainer: train()
    AgentTrainer->>VerlTrainer: _train_verl()
    VerlTrainer->>AgentExecutionEngine: trajectory_generator()
    
    loop For each trajectory
        AgentExecutionEngine->>FrozenLakeEnv: reset()
        FrozenLakeEnv-->>AgentExecutionEngine: observation, info
        AgentExecutionEngine->>FrozenLakeAgent: update_from_env(observation, reward=0, done=False)
        
        loop Until done or max_steps
            AgentExecutionEngine->>VerlEngine: get_model_response(agent.chat_completions)
            VerlEngine-->>AgentExecutionEngine: ModelOutput(text, reasoning, ids)
            AgentExecutionEngine->>FrozenLakeAgent: update_from_model(response)
            FrozenLakeAgent-->>AgentExecutionEngine: Action(action_str)
            AgentExecutionEngine->>FrozenLakeEnv: step(action)
            FrozenLakeEnv-->>AgentExecutionEngine: observation, reward, done, info
            AgentExecutionEngine->>FrozenLakeAgent: update_from_env(observation, reward, done, info)
        end
        
        AgentExecutionEngine->>FrozenLakeEnv: close()
        AgentExecutionEngine-->>VerlTrainer: Trajectory
    end
    
    VerlTrainer->>VerlTrainer: assemble_episodes() → DataProto
    VerlTrainer->>VerlTrainer: compute_advantages() → GAE/GRPO
    VerlTrainer->>VerlTrainer: update_actor() → PPO update
    VerlTrainer-->>User: Training complete
```

Sources: [rllm/engine/agent_execution_engine.py:180-430](), [rllm/agents/frozenlake_agent.py:13-236](), [rllm/environments/frozenlake/frozenlake.py:94-296]()

---

## Installation Requirements

RLLM requires Python ≥ 3.10 (≥ 3.11 for Tinker backend):

**Core Dependencies:**
- `torch`, `torchvision`, `transformers` (≥4.55.0)
- `ray` (distributed execution)
- `datasets` (≥2.20.0), `pandas`, `polars` (data processing)
- `hydra-core`, `omegaconf` (configuration)
- `wandb` (logging)

**Backend-Specific:**
- VERL: `verl==0.6.1`, `vllm>=0.10.2`, `flash-attn>=2.8.1`
- Tinker: `tinker`, `tinker-cookbook` (Python ≥3.11 required)
- SDK: `litellm[proxy]`, `aiosqlite` (trace collection)

**Domain-Specific:**
- SWE: `docker`, `kubernetes`, `swebench`
- Web: `selenium`, `browsergym`, `gymnasium`
- Code: `e2b_code_interpreter`, `together`

Sources: [pyproject.toml:20-123](), [docs/getting-started/installation.md:1-103]()

---

## Next Steps

To get started with RLLM:

1. **Installation**: Follow the setup guide at [Installation and Setup](#1.1)
2. **Quick Start**: Run the FrozenLake or Solver-Judge examples at [Quick Start Guide](#1.2)
3. **Architecture Deep Dive**: Understand the system design at [Core Architecture](#2)
4. **Backend Selection**: Choose the appropriate backend at [Backend Comparison and Selection](#3.4)
5. **Custom Agents**: Implement your own agents using [Agents and Environments](#4)
6. **Reward Functions**: Create domain-specific rewards at [Reward System](#5)

For advanced features like distributed training, rejection sampling, and distillation, see [Advanced Topics](#8).

Sources: [README.md:38-100]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Purpose and Scope

This document provides comprehensive instructions for installing and configuring the rLLM framework on your system. It covers prerequisite requirements, three installation approaches, backend selection criteria, optional dependencies, and environment configuration. For information about running your first training job, see [Quick Start Guide](#1.2). For detailed backend architecture and selection guidance, see [Backend Comparison and Selection](#3.4).

---

## Prerequisites

### Python Version Requirements

rLLM requires **Python 3.10 or higher**. However, specific backends impose stricter requirements:

| Backend | Minimum Python Version | Reason |
|---------|----------------------|--------|
| `verl` | 3.10 | Compatible with PyTorch 2.8+ and vLLM |
| `tinker` | 3.11 | Required by Tinker service dependencies |

**Sources:** [README.md:40](), [docs/getting-started/installation.md:13]()

### Dependency Manager: uv

Starting with v0.2.1, rLLM's recommended dependency manager is `uv`, which provides faster package resolution and better CUDA version handling than pip. Install uv:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify Python installation:

```bash
uv python install 3.11
```

**Sources:** [docs/getting-started/installation.md:7-17]()

---

## Installation Approaches

The following diagram illustrates the three installation paths and their relationship to the codebase structure:

```mermaid
graph TB
    subgraph "Installation Entry Points"
        DirectInstall["Direct Install<br/>pip install rllm[backend]"]
        SourceInstall["Source Install<br/>git clone + uv pip install -e ."]
        DockerInstall["Docker Install<br/>docker build -t rllm"]
    end
    
    subgraph "pyproject.toml Configuration"
        CoreDeps["[project.dependencies]<br/>torch, transformers, ray<br/>datasets, hydra-core"]
        BackendExtras["[project.optional-dependencies]"]
        VerlExtra["verl = [verl==0.6.1, vllm, flash-attn]"]
        TinkerExtra["tinker = [tinker, tinker-cookbook]"]
        OptionalExtras["swe, web, code-tools<br/>smolagents, strands"]
    end
    
    subgraph "Installed Components"
        RllmPackage["rllm package<br/>rllm/trainer/<br/>rllm/agents/<br/>rllm/rewards/"]
        VerlBackend["VERL backend<br/>verl==0.6.1<br/>vllm 0.10.2-0.11.0"]
        TinkerBackend["Tinker backend<br/>tinker service client"]
        RayEnv["Ray runtime<br/>PPO_RAY_RUNTIME_ENV"]
    end
    
    DirectInstall --> CoreDeps
    SourceInstall --> CoreDeps
    DockerInstall --> CoreDeps
    
    CoreDeps --> BackendExtras
    BackendExtras --> VerlExtra
    BackendExtras --> TinkerExtra
    BackendExtras --> OptionalExtras
    
    VerlExtra --> RllmPackage
    TinkerExtra --> RllmPackage
    
    VerlExtra --> VerlBackend
    TinkerExtra --> TinkerBackend
    
    VerlBackend --> RayEnv
    TinkerBackend --> RllmPackage
    
    style CoreDeps fill:#f9f9f9
    style BackendExtras fill:#f9f9f9
    style RllmPackage fill:#e8f4f8
```

**Sources:** [pyproject.toml:20-123](), [README.md:42-83]()

### Approach A: Direct Installation

Install rLLM directly from GitHub with a specific backend:

```bash
# For VERL backend (distributed training with vLLM)
uv pip install "rllm[verl] @ git+https://github.com/rllm-org/rllm.git"

# For Tinker backend (service-based training)
uv pip install "rllm[tinker] @ git+https://github.com/rllm-org/rllm.git"
```

This approach installs rLLM as a package dependency, similar to any other Python library. It is suitable for production deployments where you do not need to modify rLLM source code.

**Sources:** [README.md:44-50]()

### Approach B: Building from Source with uv

For development or customization, clone the repository and install in editable mode:

**Step 1: Clone and Setup Environment**

```bash
git clone https://github.com/rllm-org/rllm.git
cd rllm

# Create virtual environment with Python 3.11
uv venv --python 3.11
source .venv/bin/activate
```

**Step 2: Install with Backend**

Choose one backend based on your hardware and requirements:

**Option I: VERL Backend (GPU-based distributed training)**

```bash
# Install with CUDA 12.8 support
uv pip install -e .[verl] --torch-backend=cu128
```

The `verl` extra installs the following key dependencies:
- `verl==0.6.1`: Distributed PPO training framework
- `vllm>=0.10.2,<=0.11.0`: High-throughput LLM inference
- `flash-attn>=2.8.1`: Optimized attention kernels
- `qwen-vl-utils`: Vision-language model utilities

**Option II: Tinker Backend (CPU or service-based training)**

```bash
# For GPU machines
uv pip install -e .[tinker]

# For CPU-only machines
uv pip install -e .[tinker] --torch-backend=cpu
```

The `tinker` extra requires Python 3.11+ and installs the Tinker service client for communicating with remote training infrastructure.

**Sources:** [README.md:52-81](), [docs/getting-started/installation.md:19-46](), [pyproject.toml:74-92]()

### Approach C: Docker Installation

For containerized deployments, use the provided Dockerfile:

```bash
# Build the Docker image
docker build -t rllm .

# Create and start container with GPU support
docker create --runtime=nvidia --gpus all --net=host \
  --shm-size="10g" --cap-add=SYS_ADMIN \
  -v .:/workspace/rllm -v /tmp:/tmp \
  --name rllm-container rllm sleep infinity

docker start rllm-container

# Enter the container
docker exec -it rllm-container bash
```

The Docker image is based on `verlai/verl:vllm011.latest` and includes:
- VERL v0.6.1 (editable install)
- rLLM (editable install)
- Playwright with Chromium (for web agents)

Key Docker configuration:
- `--runtime=nvidia --gpus all`: GPU access for training
- `--shm-size="10g"`: Large shared memory for Ray and data loading
- `--cap-add=SYS_ADMIN`: Required for sandboxed code execution
- `-v .:/workspace/rllm`: Mount local directory for development

**Sources:** [README.md:83-97](), [Dockerfile:1-27]()

---

## Backend Selection

rLLM supports two primary training backends, each optimized for different deployment scenarios:

| Aspect | VERL Backend | Tinker Backend |
|--------|--------------|----------------|
| **Python Version** | ≥3.10 | ≥3.11 |
| **Hardware** | Multi-GPU (8+ GPUs recommended) | Single GPU or CPU |
| **Installation** | `.[verl]` | `.[tinker]` |
| **Key Dependencies** | verl==0.6.1, vllm, flash-attn | tinker, tinker-cookbook |
| **Inference Engine** | vLLM (local) or SGLang | Tinker service (remote) |
| **Use Case** | Large-scale distributed training | Development, small-scale training |
| **Ray Required** | Yes (distributed workers) | No (direct execution) |

```mermaid
graph LR
    subgraph "Hardware Profile"
        MultiGPU["Multi-GPU Cluster<br/>8+ GPUs"]
        SingleGPU["Single GPU<br/>or CPU"]
    end
    
    subgraph "Backend Selection"
        VerlChoice["Install .[verl]<br/>VERL Backend"]
        TinkerChoice["Install .[tinker]<br/>Tinker Backend"]
    end
    
    subgraph "Core Components"
        VerlDeps["verl==0.6.1<br/>vllm 0.10.2-0.11.0<br/>flash-attn 2.8.1"]
        TinkerDeps["tinker<br/>tinker-cookbook<br/>ServiceClient"]
    end
    
    subgraph "Runtime Environment"
        RayWorkers["Ray Workers<br/>ActorRollout, Critic<br/>RefPolicy"]
        DirectExec["Direct Execution<br/>No Ray overhead"]
    end
    
    MultiGPU --> VerlChoice
    SingleGPU --> TinkerChoice
    
    VerlChoice --> VerlDeps
    TinkerChoice --> TinkerDeps
    
    VerlDeps --> RayWorkers
    TinkerDeps --> DirectExec
    
    style VerlChoice fill:#e8f4f8
    style TinkerChoice fill:#f0f8e8
```

**Sources:** [README.md:68-81](), [pyproject.toml:74-92](), [docs/getting-started/installation.md:32-46]()

### Alternative Inference Backends

For the VERL backend, you can optionally use SGLang instead of vLLM for rollout generation:

```bash
# Install SGLang after VERL installation
uv pip install sglang --torch-backend=cu128
```

SGLang provides an alternative high-throughput inference engine with different memory characteristics and scheduling strategies.

**Sources:** [docs/getting-started/installation.md:44]()

### Alternative Hardware Accelerators

VERL backend supports AMD ROCm and Huawei Ascend accelerators. For these platforms, it is strongly recommended to use VERL's official Docker containers:

- **ROCm**: [verl/docker/rocm](https://github.com/volcengine/verl/tree/main/docker/rocm)
- **Ascend**: [verl/docker/ascend](https://github.com/volcengine/verl/tree/main/docker/ascend)

**Sources:** [docs/getting-started/installation.md:46]()

---

## Optional Dependencies

rLLM provides domain-specific and framework-specific extras for additional functionality:

### Domain-Specific Extras

| Extra | Components | Use Case |
|-------|-----------|----------|
| `swe` | docker, kubernetes, swebench | Software engineering agents (SWE-Bench tasks) |
| `web` | selenium, browsergym, gymnasium | Web navigation agents (WebArena, BrowserGym) |
| `code-tools` | e2b_code_interpreter, together | Sandboxed code execution |

### Framework Integration Extras

| Extra | Components | Use Case |
|-------|-----------|----------|
| `sdk` | litellm[proxy], aiosqlite, asgiref | SDK-based workflows with trace collection |
| `smolagents` | smolagents==1.20.0 | HuggingFace smolagents integration |
| `strands` | strands-agents | Strands agent framework |
| `opentelemetry` | opentelemetry-sdk | Distributed tracing |

### Installation Example

```bash
# Install VERL backend with web and SWE support
uv pip install -e .[verl,web,swe]

# Install Tinker backend with SDK tracing
uv pip install -e .[tinker,sdk]
```

**Sources:** [pyproject.toml:84-123]()

---

## Environment Configuration

### Ray Runtime Environment

When using the VERL backend, rLLM configures Ray workers with specific environment variables for optimal distributed training. The configuration is defined in `PPO_RAY_RUNTIME_ENV`:

```mermaid
graph TB
    subgraph "Ray Initialization"
        GetEnv["get_ppo_ray_runtime_env()"]
        BaseEnv["PPO_RAY_RUNTIME_ENV"]
    end
    
    subgraph "Environment Variables"
        PredefinedVars["Predefined Vars<br/>TOKENIZERS_PARALLELISM<br/>NCCL_DEBUG<br/>VLLM_LOGGING_LEVEL<br/>CUDA_DEVICE_MAX_CONNECTIONS<br/>NCCL_CUMEM_ENABLE"]
        
        ForwardedVars["Forwarded Vars<br/>_get_forwarded_env_vars()"]
        
        Prefixes["FORWARD_PREFIXES<br/>VLLM_, SGL_, HF_<br/>TORCH_, CUDA_, NCCL_<br/>NVIDIA_, DEEPSPEED_"]
        
        ExcludeFilter["RLLM_EXCLUDE<br/>Exclusion patterns"]
    end
    
    subgraph "Worker Setup"
        WorkerHook["worker_process_setup_hook<br/>rllm.patches.verl_patch_hook.setup"]
        RayWorker["Ray Worker Process<br/>Actor/Critic/Rollout"]
    end
    
    GetEnv --> BaseEnv
    BaseEnv --> PredefinedVars
    GetEnv --> ForwardedVars
    
    ForwardedVars --> Prefixes
    Prefixes --> ExcludeFilter
    
    PredefinedVars --> WorkerHook
    ForwardedVars --> WorkerHook
    WorkerHook --> RayWorker
    
    style GetEnv fill:#e8f4f8
    style ForwardedVars fill:#f9f9f9
```

**Key Configuration Values:**

| Variable | Value | Purpose |
|----------|-------|---------|
| `TOKENIZERS_PARALLELISM` | `"true"` | Enable parallel tokenization |
| `NCCL_DEBUG` | `"WARN"` | NCCL logging level |
| `VLLM_LOGGING_LEVEL` | `"WARN"` | vLLM logging level |
| `VLLM_ALLOW_RUNTIME_LORA_UPDATING` | `"true"` | Enable LoRA weight updates |
| `CUDA_DEVICE_MAX_CONNECTIONS` | `"1"` | Prevent CUDA graph issues |
| `VLLM_USE_V1` | `"1"` | Use vLLM v1 architecture |
| `NCCL_CUMEM_ENABLE` | `"0"` | Disable NCCL CUDA memory to prevent hangs |

**Sources:** [rllm/trainer/verl/ray_runtime_env.py:3-18]()

### Environment Variable Forwarding

The `_get_forwarded_env_vars()` function automatically forwards environment variables matching specific prefixes to Ray workers. This ensures that configuration set in the main process propagates to distributed workers.

**Forwarded Prefixes:**

```python
FORWARD_PREFIXES = [
    "VLLM_", "SGL_", "SGLANG_",
    "HF_", "TOKENIZERS_", "DATASETS_",
    "TORCH_", "PYTORCH_",
    "DEEPSPEED_", "MEGATRON_",
    "NCCL_", "CUDA_", "CUBLAS_", "CUDNN_",
    "NV_", "NVIDIA_"
]
```

**Exclusion Mechanism:**

You can exclude specific variables or entire prefixes using the `RLLM_EXCLUDE` environment variable:

```bash
# Exclude specific variables
export RLLM_EXCLUDE="VLLM_DEBUG,CUDA_VISIBLE_DEVICES"

# Exclude all variables with a prefix (use * wildcard)
export RLLM_EXCLUDE="VLLM*,CUDA*"

# Mixed exclusion
export RLLM_EXCLUDE="VLLM*,CUDA*,NCCL_IB_DISABLE"
```

The exclusion logic:
1. Wildcard patterns (`VLLM*`) remove the prefix from `FORWARD_PREFIXES`
2. Specific names (`NCCL_IB_DISABLE`) are filtered from individual variables
3. The `RLLM_EXCLUDE` variable itself is never forwarded

**Sources:** [rllm/trainer/verl/ray_runtime_env.py:20-78](), [tests/trainer/verl/test_ray_runtime_env.py:1-240]()

---

## Verification

After installation, verify that rLLM and its dependencies are correctly installed:

### Check Package Installation

```bash
# Verify rLLM version
python -c "import rllm; print(rllm.__version__)"

# For VERL backend, check vLLM
python -c "import vllm; print(vllm.__version__)"

# For Tinker backend, check Tinker
python -c "import tinker; print(tinker.__version__)"
```

### Check Ray Configuration (VERL only)

```python
from rllm.trainer.verl.ray_runtime_env import get_ppo_ray_runtime_env

env = get_ppo_ray_runtime_env()
print("Ray Environment Variables:")
for key, value in env['env_vars'].items():
    print(f"  {key}={value}")
```

### Test VERL Backend

```python
import ray
from rllm.trainer.verl.ray_runtime_env import get_ppo_ray_runtime_env

# Initialize Ray with rLLM runtime environment
ray.init(runtime_env=get_ppo_ray_runtime_env())
print(f"Ray cluster resources: {ray.cluster_resources()}")
ray.shutdown()
```

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: vllm` | VERL backend not installed | Run `uv pip install -e .[verl]` |
| `ImportError: tinker` | Python version < 3.11 | Use Python 3.11+ for Tinker |
| Flash attention build fails | CUDA version mismatch | Use prebuilt wheels from `pyproject.toml` specification |
| Ray initialization fails | Environment variables not forwarded | Set `RLLM_EXCLUDE` to exclude problematic variables |

**Sources:** [pyproject.toml:1-192](), [rllm/trainer/verl/ray_runtime_env.py:1-78]()

---

## Next Steps

After successful installation:
1. Follow the [Quick Start Guide](#1.2) to run your first training job
2. Explore [Training Scripts](#7.1) for domain-specific examples
3. Review [Configuration System](#7.2) to understand Hydra configuration structure
4. For distributed training details, see [Distributed Training with Ray](#8.1)

**Sources:** [README.md:1-131](), [docs/getting-started/installation.md:1-103]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [scripts/agent/webarena/run_webarena_stepwise.sh](scripts/agent/webarena/run_webarena_stepwise.sh)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



This guide provides minimal working examples to train language model agents with rLLM using different backends and workflows. It assumes you have already completed installation as described in [Installation and Setup](#1.1). For detailed architectural information, see [Core Architecture](#2). For comprehensive configuration options, see [Training Configuration](#7).

---

## Overview of Training Modes

rLLM supports two primary training paradigms:

| Training Mode | Use Case | Key Classes | Backend Support |
|--------------|----------|-------------|-----------------|
| **Agent-Environment** | Direct RL with state transitions (e.g., FrozenLake, WebArena) | `BaseAgent`, `BaseEnv`, `AgentExecutionEngine` | VERL, Tinker |
| **Workflow-Based** | Multi-agent orchestration (e.g., Solver-Judge, SDK workflows) | `Workflow`, `AgentWorkflowEngine` | VERL, Tinker, Fireworks |

The training process is orchestrated by [`AgentTrainer`]([rllm/trainer/agent_trainer.py]()) which dispatches to backend-specific implementations based on the `backend` parameter.

**Sources:** [rllm/trainer/agent_trainer.py](), [README.md:24-24]()

---

## Training with VERL Backend

The VERL backend is designed for distributed PPO training with vLLM or SGLang for inference. This is the recommended approach for multi-GPU setups.

### Minimal Agent-Environment Example

```bash
# Set environment variables for vLLM
export VLLM_USE_V1=1
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:False"

# Train a simple agent on FrozenLake
python -m rllm.trainer.verl.train_agent_ppo \
    data.train_batch_size=32 \
    data.max_prompt_length=512 \
    data.max_response_length=256 \
    actor_rollout_ref.model.path=Qwen/Qwen3-0.6B \
    actor_rollout_ref.hybrid_engine=True \
    actor_rollout_ref.rollout.name=vllm \
    actor_rollout_ref.rollout.temperature=0.7 \
    algorithm.adv_estimator=grpo \
    trainer.n_gpus_per_node=4 \
    trainer.total_epochs=10 \
    env.name=frozenlake \
    agent.name=frozenlakeagent
```

### Configuration Structure

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["CLI: train_agent_ppo<br/>or train_workflow_pipeline"]
    end
    
    subgraph "Configuration Sections"
        DataConfig["data.*<br/>batch_size, max_lengths"]
        ModelConfig["actor_rollout_ref.model.*<br/>path, FSDP, LoRA"]
        RolloutConfig["actor_rollout_ref.rollout.*<br/>name: vllm|openai|tinker"]
        AlgoConfig["algorithm.*<br/>adv_estimator: grpo|loop"]
        TrainerConfig["trainer.*<br/>epochs, n_gpus_per_node"]
    end
    
    subgraph "Task Configuration"
        EnvConfig["env.name<br/>env.env_args.*"]
        AgentConfig["agent.name<br/>agent.max_steps"]
        WorkflowConfig["workflow_class<br/>workflow_args"]
    end
    
    CLI --> DataConfig
    CLI --> ModelConfig
    CLI --> RolloutConfig
    CLI --> AlgoConfig
    CLI --> TrainerConfig
    
    CLI --> EnvConfig
    CLI --> AgentConfig
    CLI --> WorkflowConfig
    
    EnvConfig -.->|For agent mode| AgentConfig
    WorkflowConfig -.->|For workflow mode| RolloutConfig
```

**Diagram: Configuration hierarchy for rLLM training scripts**

The configuration system uses Hydra with OmegaConf, loaded from [rllm/trainer/config/agent_ppo_trainer.yaml](). CLI arguments override defaults using dot notation (e.g., `data.train_batch_size=32`).

**Sources:** [rllm/trainer/verl/train_agent_ppo.py](), [scripts/agent/webarena/run_webarena_stepwise.sh:15-77](), [rllm/trainer/config/agent_ppo_trainer.yaml]()

---

## Training with Tinker Backend

The Tinker backend enables training on CPU-only machines or with a remote Tinker service. It requires Python 3.11+.

### Basic Tinker Example

```bash
# Ensure tinker is installed
uv pip install -e .[tinker]

# Train with tinker backend
python -m rllm.trainer.tinker.train_agent \
    backend=tinker \
    data.train_batch_size=8 \
    actor_rollout_ref.model.path=Qwen/Qwen3-0.6B \
    tinker.service_url=http://localhost:8000 \
    trainer.n_gpus_per_node=1 \
    env.name=frozenlake \
    agent.name=frozenlakeagent
```

The Tinker backend uses [`TinkerAgentTrainer`]([rllm/trainer/tinker/train_agent.py]()) which communicates with a Tinker service via HTTP/gRPC, avoiding Ray overhead for simpler deployments.

**Sources:** [README.md:76-81](), [rllm/trainer/tinker/train_agent.py](), [pyproject.toml:89-92]()

---

## Training a Workflow: Solver-Judge Pattern

Workflows enable multi-agent orchestration where different agents handle different phases. The Solver-Judge pattern is a common example where multiple solutions are generated in parallel, then a judge selects the best one.

### Workflow Training Flow

```mermaid
graph LR
    subgraph "1. Initialize"
        LoadData["Load Dataset<br/>DatasetRegistry"]
        CreateTrainer["AgentTrainer<br/>workflow_class=SolverJudgeWorkflow"]
    end
    
    subgraph "2. Workflow Execution"
        RolloutEngine["RolloutEngine<br/>VerlEngine/OpenAIEngine"]
        Solver["Solver.generate_solutions<br/>n parallel tasks"]
        Judge["Judge.judge_solutions<br/>select best"]
        RewardFn["RewardFunction<br/>evaluate selected"]
    end
    
    subgraph "3. Episode Assembly"
        Episode["Episode<br/>trajectories=[solver1..n, judge]"]
        DataProto["DataProto<br/>tokenized trajectories"]
        PPOUpdate["PPO Update<br/>ActorRolloutRef workers"]
    end
    
    LoadData --> CreateTrainer
    CreateTrainer --> RolloutEngine
    
    RolloutEngine --> Solver
    Solver --> Judge
    Judge --> RewardFn
    
    RewardFn --> Episode
    Episode --> DataProto
    DataProto --> PPOUpdate
```

**Diagram: Workflow execution pipeline from initialization to PPO update**

### Implementation Example

The following example shows the core structure of a Solver-Judge workflow. For a complete working example, see [examples/solver_judge/solver_judge_flow_colab.ipynb:192-347]().

**Key Components:**

1. **`Solver` class** ([examples/solver_judge/solver_judge_flow_colab.ipynb:221-249]()): Generates multiple solutions using `rollout_engine.get_model_response()`, returning a list of `Trajectory` objects.

2. **`Judge` class** ([examples/solver_judge/solver_judge_flow_colab.ipynb:252-300]()): Selects the best solution from candidates, returns a single `Trajectory`.

3. **`SolverJudgeWorkflow`** ([examples/solver_judge/solver_judge_flow_colab.ipynb:303-346]()): Inherits from `Workflow`, implements `async def run(task, uid) -> Episode`.

### Training Command

```bash
python -m rllm.trainer.verl.train_workflow_pipeline \
    data.train_batch_size=32 \
    actor_rollout_ref.model.path=Qwen/Qwen3-0.6B \
    actor_rollout_ref.rollout.name=vllm \
    algorithm.adv_estimator=grpo \
    rllm.workflow.use_workflow=True \
    rllm.workflow.n_parallel_tasks=64 \
    rllm.stepwise_advantage.enable=True \
    trainer.project_name=solver-judge-demo \
    workflow_class=SolverJudgeWorkflow \
    +workflow_args.n_solutions=4
```

The `+` prefix adds new configuration keys, while standard keys override defaults. The `rllm.workflow.n_parallel_tasks` parameter controls concurrent workflow executions.

**Sources:** [examples/solver_judge/solver_judge_flow_colab.ipynb:192-347](), [examples/geo3k/train_geo3k.sh:5-57]()

---

## Backend Selection Matrix

The following table helps you choose the appropriate backend for your use case:

| Backend | Hardware | Setup Complexity | Scalability | Use Case |
|---------|----------|------------------|-------------|----------|
| **VERL** | Multi-GPU (recommended) | Medium (Ray, vLLM) | High (distributed training) | Production training, large models |
| **VERL** | Single GPU | Medium | Low | Development, small models |
| **Tinker** | CPU or GPU | Low (no Ray) | Medium | Local training, service-based inference |
| **Fireworks** | None (API) | Very Low | API-limited | Prototyping, no GPU access |

**Backend Dispatch Logic:**

```mermaid
graph TB
    Init["AgentTrainer.__init__<br/>workflow_class or<br/>agent_class + env_class"]
    
    Dispatch{backend<br/>parameter}
    
    Dispatch -->|"verl"| VerlTrainer["AgentPPOTrainer or<br/>AgentWorkflowPPOTrainer<br/>(VERL backend)"]
    Dispatch -->|"tinker"| TinkerTrainer["TinkerAgentTrainer or<br/>TinkerWorkflowTrainer<br/>(Tinker backend)"]
    Dispatch -->|"fireworks"| FireworksTrainer["FireworksAgentWorkflowPPOTrainer<br/>(Fireworks API)"]
    
    Init --> Dispatch
    
    VerlTrainer --> Ray["Ray initialization<br/>get_ppo_ray_runtime_env"]
    TinkerTrainer --> Service["TinkerServiceClient<br/>HTTP/gRPC"]
    FireworksTrainer --> API["Fireworks API<br/>External inference"]
```

**Diagram: Backend selection and initialization in AgentTrainer**

The backend is selected in [`AgentTrainer.__init__`]([rllm/trainer/agent_trainer.py]()) based on the `backend` configuration parameter (default: `"verl"`).

**Sources:** [rllm/trainer/agent_trainer.py](), [README.md:68-81]()

---

## Dataset Preparation

rLLM expects datasets in parquet format with specific columns:

| Column | Type | Description |
|--------|------|-------------|
| `question` | str | The task prompt/problem statement |
| `ground_truth` | str | Expected answer (for reward computation) |
| `data_source` | str | Dataset identifier (e.g., "leetcode", "math") |
| `problem_type` | str | Type: "CODE", "MATH", "WEB", "SWE" |

Example dataset registration:

```python
from rllm.data.dataset import DatasetRegistry

# Load and preprocess your data
train_dataset = DatasetRegistry.register_dataset(
    name="my_task",
    dataset=huggingface_dataset,  # or pandas DataFrame
    split="train"
)

# Use in trainer
trainer = AgentTrainer(
    train_dataset=train_dataset,
    ...
)
```

For detailed dataset preparation, see [Dataset Preparation](#6.1).

**Sources:** [examples/solver_judge/solver_judge_flow_colab.ipynb:375-448](), [rllm/data/dataset.py]()

---

## Environment Variables

Key environment variables for VERL backend:

```bash
# vLLM configuration
export VLLM_USE_V1=1                          # Enable vLLM v1 engine
export VLLM_ATTENTION_BACKEND=FLASH_ATTN       # Use FlashAttention
export VLLM_ALLOW_LONG_MAX_MODEL_LEN=1         # Allow long contexts

# Memory optimization
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:False"

# Distributed training
export NCCL_DEBUG=WARN                         # NCCL logging level
export CUDA_VISIBLE_DEVICES=0,1,2,3            # GPU selection
```

These variables are automatically forwarded to Ray workers via [`get_ppo_ray_runtime_env()`]([rllm/trainer/verl/ray_runtime_env.py:71-77]()). The forwarding mechanism uses prefix matching defined in [`FORWARD_PREFIXES`]([rllm/trainer/verl/ray_runtime_env.py:20-37]()):

- `VLLM_*`, `CUDA_*`, `NCCL_*`, `TORCH_*`, `HF_*`, and more

To exclude specific variables, use `RLLM_EXCLUDE`:
```bash
export RLLM_EXCLUDE=VLLM*,CUDA_VISIBLE_DEVICES  # Exclude all VLLM vars and specific vars
```

**Sources:** [rllm/trainer/verl/ray_runtime_env.py:1-78](), [scripts/agent/webarena/run_webarena_stepwise.sh:3-8]()

---

## Monitoring Training

rLLM supports multiple logging backends configured via `trainer.logger`:

```bash
# Console only
trainer.logger=['console']

# WandB tracking
trainer.logger=['console','wandb']
trainer.project_name='my-project'
trainer.experiment_name='my-experiment'

# Set WandB API key
export WANDB_API_KEY=your_key_here
```

Key metrics logged during training:

- `train/reward_mean`: Average reward across episodes
- `train/actor_loss`: PPO actor loss
- `train/critic_loss`: Value function loss  
- `val/accuracy`: Validation accuracy
- `workflow/solver_acc`: Solver success rate (workflow mode)
- `workflow/judge_acc`: Judge success rate (workflow mode)

**Sources:** [examples/solver_judge/solver_judge_flow_colab.ipynb:488-491](), [scripts/agent/webarena/run_webarena_stepwise.sh:59-61]()

---

## Docker Deployment

For containerized deployments, rLLM provides a pre-configured Dockerfile:

```bash
# Build image
docker build -t rllm .

# Create container with GPU support
docker create \
    --runtime=nvidia \
    --gpus all \
    --net=host \
    --shm-size="10g" \
    --cap-add=SYS_ADMIN \
    -v .:/workspace/rllm \
    -v /tmp:/tmp \
    --name rllm-container \
    rllm sleep infinity

# Start and enter
docker start rllm-container
docker exec -it rllm-container bash

# Run training inside container
python -m rllm.trainer.verl.train_agent_ppo ...
```

The Dockerfile ([Dockerfile:1-27]()) includes:
- Base image: `verlai/verl:vllm011.latest`
- VERL v0.6.1 installation
- rLLM editable installation
- Playwright for web agents

**Sources:** [Dockerfile:1-27](), [README.md:87-97]()

---

## Next Steps

After completing this quick start guide:

1. **Explore Domain-Specific Agents**: See [Agents and Environments](#4) for SWE, WebArena, Math, and Code agents
2. **Understand Reward Functions**: Read [Reward System](#5) for code evaluation, math grading, and custom rewards  
3. **Configure Advanced Training**: Check [Training Configuration](#7) for PPO hyperparameters, FSDP, and LoRA
4. **Scale to Multiple Nodes**: Review [Distributed Training with Ray](#8.1) for multi-node setups
5. **Debug Workflows**: Use [Trace Collection and Debugging](#8.4) for trajectory inspection

For comprehensive examples, see the [`examples/`](https://github.com/rllm-org/rllm/tree/main/examples) directory in the repository.

**Sources:** [README.md:101-111]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Purpose and Scope

This document describes the fundamental architectural design of the rLLM framework, including the core abstractions for agent-environment interaction, trajectory generation, and training pipeline orchestration. It covers the main system components and their interactions at a conceptual level.

For specific implementation details of individual components, see:
- System data flow: [System Design and Data Flow](#2.1)
- Agent execution implementation: [Agent Execution Engine](#2.2)
- Multi-agent workflows: [Workflow Engine](#2.3)
- Function-based workflows: [SDK Engine](#2.4)
- Backend-specific training details: [Training Backends](#3)
- Agent and environment implementations: [Agents and Environments](#4)

---

## Layered System Architecture

rLLM is organized into seven distinct layers that separate concerns and enable flexible deployment:

```mermaid
graph TB
    subgraph Layer1["User Interface Layer"]
        CLI["CLI Entry Points<br/>train()"]
        Config["Configuration<br/>OmegaConf/Hydra"]
    end
    
    subgraph Layer2["Training Orchestration Layer"]
        AgentTrainer["AgentTrainer<br/>Backend dispatcher"]
        VerlBackend["VERL Backend<br/>Distributed training"]
        TinkerBackend["Tinker Backend<br/>Service-based training"]
        FireworksBackend["Fireworks Backend<br/>API-based training"]
    end
    
    subgraph Layer3["Execution Layer"]
        AgentExec["AgentExecutionEngine<br/>Direct agent-env"]
        WorkflowExec["AgentWorkflowEngine<br/>Multi-agent workflows"]
        SdkExec["AgentSdkEngine<br/>Function-based"]
    end
    
    subgraph Layer4["LLM Inference Layer"]
        VerlEngine["VerlEngine<br/>vLLM/SGLang"]
        OpenAIEngine["OpenAIEngine<br/>External APIs"]
        TinkerEngine["TinkerEngine<br/>Tinker service"]
    end
    
    subgraph Layer5["Domain Layer"]
        BaseAgent["BaseAgent<br/>update_from_env()<br/>update_from_model()"]
        BaseEnv["BaseEnv<br/>reset()<br/>step()"]
        Workflow["Workflow<br/>run()"]
    end
    
    CLI --> Config
    CLI --> AgentTrainer
    Config --> AgentTrainer
    
    AgentTrainer --> VerlBackend
    AgentTrainer --> TinkerBackend
    AgentTrainer --> FireworksBackend
    
    VerlBackend --> AgentExec
    VerlBackend --> WorkflowExec
    VerlBackend --> SdkExec
    TinkerBackend --> AgentExec
    TinkerBackend --> WorkflowExec
    FireworksBackend --> WorkflowExec
    
    AgentExec --> VerlEngine
    AgentExec --> OpenAIEngine
    AgentExec --> TinkerEngine
    WorkflowExec --> VerlEngine
    WorkflowExec --> OpenAIEngine
    WorkflowExec --> TinkerEngine
    SdkExec --> VerlEngine
    SdkExec --> OpenAIEngine
    SdkExec --> TinkerEngine
    
    AgentExec --> BaseAgent
    AgentExec --> BaseEnv
    WorkflowExec --> Workflow
    SdkExec --> Workflow
    
    BaseAgent --> BaseEnv
```

**System Layers:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| User Interface | Entry points and configuration | CLI scripts, Hydra configs |
| Training Orchestration | Backend selection and dispatch | `AgentTrainer` |
| Execution | Trajectory generation strategies | `AgentExecutionEngine`, `AgentWorkflowEngine`, `AgentSdkEngine` |
| LLM Inference | Model serving abstraction | `VerlEngine`, `OpenAIEngine`, `TinkerEngine` |
| Domain | Task-specific implementations | `BaseAgent`, `BaseEnv`, `Workflow` |
| Reward | Performance evaluation | Reward functions (see [Reward System](#5)) |
| Data | Dataset management | DataLoader, parquet files (see [Data Management](#6)) |

**Sources:** [README.md:1-131](), [rllm/trainer/agent_trainer.py:1-179](), [rllm/engine/agent_execution_engine.py:1-623]()

---

## Agent-Environment Interaction Model

The fundamental abstraction in rLLM is the agent-environment interaction loop, where agents perceive observations, select actions, and receive rewards:

```mermaid
graph LR
    Agent["BaseAgent<br/>FrozenLakeAgent<br/>SWEAgent<br/>WebArenaAgent"]
    Env["BaseEnv<br/>FrozenLakeEnv<br/>SWEEnv<br/>BrowserGymEnv"]
    
    Agent -->|"action = update_from_model(response)"| Env
    Env -->|"observation, reward, done, info = step(action)"| Agent
    Agent -->|"update_from_env(observation, reward, done, info)"| Agent
    
    Trajectory["Trajectory<br/>List[Step]"]
    Agent -.->|"Accumulates"| Trajectory
    
    Step["Step<br/>chat_completions<br/>thought<br/>action<br/>reward<br/>done"]
    Trajectory -.->|"Contains"| Step
```

**Core Abstractions:**

| Class | Methods | Purpose |
|-------|---------|---------|
| `BaseAgent` | `update_from_env()`, `update_from_model()`, `reset()` | Maintains conversation state, parses actions |
| `BaseEnv` | `reset()`, `step()`, `close()` | Provides observations, computes rewards |
| `Trajectory` | `steps: List[Step]` | Records complete interaction history |
| `Step` | `chat_completions`, `action`, `reward`, `done` | Single interaction turn |
| `Action` | `action` | Parsed agent output |

**Agent Update Cycle:**

1. **Environment to Agent**: `agent.update_from_env(observation, reward, done, info)` updates internal state and appends environment messages to conversation history
2. **Model Response**: External LLM generates response based on `agent.chat_completions`
3. **Agent Parsing**: `agent.update_from_model(response)` parses the response, extracts action, creates `Step` object
4. **Environment Step**: `env.step(action)` executes action and returns new observation and reward

**Sources:** [rllm/agents/frozenlake_agent.py:1-236](), [rllm/environments/frozenlake/frozenlake.py:1-296]()

---

## Execution Engine Architecture

rLLM provides three execution engine types for different interaction paradigms:

```mermaid
graph TB
    subgraph AgentExecutionEngine["AgentExecutionEngine"]
        direction TB
        AAE_Init["__init__()<br/>agent_class, env_class<br/>rollout_engine<br/>max_steps, gamma"]
        AAE_Traj["run_agent_trajectory_async()<br/>Single trajectory generation"]
        AAE_Gen["trajectory_generator()<br/>Batch trajectory generation"]
        AAE_Exec["execute_tasks()<br/>Task queue processing"]
        
        AAE_Init --> AAE_Traj
        AAE_Traj --> AAE_Gen
        AAE_Gen --> AAE_Exec
    end
    
    subgraph WorkflowEngine["AgentWorkflowEngine"]
        direction TB
        AWE_Init["__init__()<br/>workflow_class<br/>workflow_args<br/>n_parallel_tasks"]
        AWE_Run["run_workflow()<br/>Execute workflow.run()"]
        AWE_Pool["WorkflowPool<br/>Parallel workflow execution"]
        
        AWE_Init --> AWE_Run
        AWE_Run --> AWE_Pool
    end
    
    subgraph SdkEngine["AgentSdkEngine"]
        direction TB
        ASE_Init["__init__()<br/>agent_run_func<br/>VerlProxyManager"]
        ASE_Trace["Trace collection<br/>OpenTelemetry sessions"]
        ASE_Store["SqliteTraceStore<br/>Persist LLM calls"]
        
        ASE_Init --> ASE_Trace
        ASE_Trace --> ASE_Store
    end
    
    RolloutEngine["RolloutEngine<br/>get_model_response()"]
    
    AAE_Traj --> RolloutEngine
    AWE_Run --> RolloutEngine
    ASE_Trace --> RolloutEngine
```

**Execution Engine Comparison:**

| Engine | Use Case | Key Features | Input Format |
|--------|----------|--------------|--------------|
| `AgentExecutionEngine` | Direct agent-environment | Multi-step trajectories, async execution, retry logic | `agent_class`, `env_class` |
| `AgentWorkflowEngine` | Multi-agent workflows | Parallel task execution, workflow pools, episode assembly | `workflow_class` |
| `AgentSdkEngine` | Function-based workflows | Trace collection, arbitrary Python code, OpenTelemetry | `agent_run_func` |

**AgentExecutionEngine Key Methods:**

- `run_agent_trajectory_async(idx, application_id, seed, mode)`: Executes a single agent-environment interaction loop for up to `max_steps` iterations. Returns `Trajectory`, token-level data, or conversation format depending on `mode` parameter.
- `trajectory_generator(reset_seed, timing_raw, mode)`: Generates trajectories for all environments in batch using asyncio semaphore for concurrency control.
- `execute_tasks(tasks)`: Processes a queue of tasks by dynamically creating agents and environments, managing a pool of worker indices.

**Sources:** [rllm/engine/agent_execution_engine.py:26-623]()

---

## Training Pipeline Data Flow

The training pipeline transforms raw task data into model parameter updates through several stages:

```mermaid
graph LR
    subgraph Input["Input"]
        Tasks["Task dict<br/>question, ground_truth<br/>data_source"]
    end
    
    subgraph Generation["Episode Generation"]
        ExecEngine["Execution Engine<br/>AgentExecutionEngine<br/>AgentWorkflowEngine<br/>AgentSdkEngine"]
        Trajectories["Trajectories<br/>List[Step]<br/>chat_completions<br/>rewards"]
    end
    
    subgraph Processing["Data Processing"]
        Episodes["Episode Assembly<br/>Group by task"]
        Tokenization["Tokenization<br/>ChatTemplateParser<br/>convert_messages_to_tokens_and_masks"]
        DataProto["DataProto<br/>prompt_ids<br/>response_ids<br/>response_masks"]
        Filtering["Filtering<br/>rejection_sample<br/>compact_filtering"]
    end
    
    subgraph Training["Model Updates"]
        Advantages["Advantage Computation<br/>GRPO/REINFORCE/GAE<br/>stepwise_advantage"]
        PPOUpdate["PPO Updates<br/>Actor, Critic"]
    end
    
    Tasks --> ExecEngine
    ExecEngine --> Trajectories
    Trajectories --> Episodes
    Episodes --> Tokenization
    Tokenization --> DataProto
    DataProto --> Filtering
    Filtering --> Advantages
    Advantages --> PPOUpdate
```

**Data Flow Stages:**

1. **Task Loading**: Parquet files loaded via `DataLoader`, each row contains task metadata (question, ground_truth, data_source)

2. **Episode Generation**: 
   - Execution engines create agent-environment interactions
   - Each task produces one or more trajectories
   - Trajectories contain step-by-step conversation history and rewards

3. **Tokenization**:
   - `ChatTemplateParser` converts messages to token IDs using model-specific formats
   - `convert_messages_to_tokens_and_masks()` generates prompt tokens and response masks
   - Response masks indicate which tokens contribute to loss (typically only assistant tokens)

4. **Episode Assembly**:
   - Multiple trajectories grouped into `Episode` objects
   - For workflows: multiple parallel trajectories per task
   - For multi-step agents: single trajectory with multiple steps

5. **Filtering**:
   - Rejection sampling: removes tasks where all/none trajectories succeed
   - Compact filtering: masks out invalid samples (truncation, timeout, max_steps)
   - See [Rejection Sampling and Filtering](#8.2) for details

6. **Advantage Computation**:
   - Computes how much better each action is than baseline
   - Supports GRPO, REINFORCE, GAE algorithms
   - Stepwise advantage: broadcasts terminal reward to intermediate steps
   - See [Stepwise Advantage](#7.3) for details

7. **Model Updates**:
   - PPO clipped objective updates actor policy
   - Critic network learns value function
   - KL penalty prevents large policy changes

**Sources:** [rllm/engine/agent_execution_engine.py:180-430](), [rllm/agents/utils.py:1-100]() (inferred)

---

## Agent Trainer: Unified Training Interface

`AgentTrainer` provides a unified API for training agents across different backends:

```mermaid
graph TB
    User["User Code<br/>trainer = AgentTrainer(...)"]
    
    AgentTrainer["AgentTrainer<br/>__init__(workflow_class, agent_class, env_class, config, backend)"]
    
    Train["train()<br/>Dispatches to backend"]
    
    VerlPath["_train_verl()<br/>TaskRunner.remote()<br/>Ray distributed"]
    TinkerPath["_train_tinker()<br/>TinkerAgentTrainer<br/>TinkerWorkflowTrainer<br/>No Ray"]
    FireworksPath["_train_fireworks()<br/>PipelineTaskRunner.remote()<br/>Ray + Fireworks API"]
    
    User --> AgentTrainer
    AgentTrainer --> Train
    Train --> VerlPath
    Train --> TinkerPath
    Train --> FireworksPath
    
    VerlPath --> VerlComponents["Ray Init<br/>Worker Groups<br/>FSDP"]
    TinkerPath --> TinkerComponents["ServiceClient<br/>TinkerPolicyTrainer<br/>Local execution"]
    FireworksPath --> FireworksComponents["Ray Init<br/>Fireworks API<br/>Workflow only"]
```

**AgentTrainer Constructor Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `workflow_class` | `type` | Workflow class for multi-agent scenarios |
| `workflow_args` | `dict` | Arguments passed to workflow constructor |
| `agent_class` | `type` | Agent class for direct agent-env interaction |
| `env_class` | `type` | Environment class |
| `agent_args` | `dict` | Agent constructor arguments |
| `env_args` | `dict` | Environment constructor arguments |
| `config` | `dict` or `list[str]` | Configuration overrides |
| `train_dataset` | `Dataset` | Training data |
| `val_dataset` | `Dataset` | Validation data |
| `backend` | `Literal["verl", "fireworks", "tinker"]` | Training backend |
| `agent_run_func` | `Callable` | Function-based workflow (for SDK engine) |

**Backend Selection Logic:**

- **VERL**: Default backend for distributed GPU training with vLLM/SGLang inference
- **Tinker**: Service-based training for single-machine or remote inference
- **Fireworks**: API-based training for users without local GPU resources (workflow-only)

**Backend Validation Rules:**

1. Fireworks backend requires `workflow_class` (rejects `agent_class`/`env_class`)
2. When `workflow_class` is used with VERL/Tinker, `agent_class`/`env_class` must be passed via `workflow_args`
3. Cannot mix workflow and agent/env parameters at top level

**Sources:** [rllm/trainer/agent_trainer.py:9-179]()

---

## Rollout Engine Abstraction

`RolloutEngine` abstracts LLM inference across different serving backends:

```mermaid
graph TB
    Interface["RolloutEngine Interface<br/>get_model_response(messages, **kwargs)"]
    
    VerlEngine["VerlEngine<br/>AsyncRolloutManager<br/>vLLM HTTP servers"]
    OpenAIEngine["OpenAIEngine<br/>OpenAI-compatible APIs<br/>Retry logic"]
    TinkerEngine["TinkerEngine<br/>Tinker service<br/>HTTP/gRPC"]
    
    Interface --> VerlEngine
    Interface --> OpenAIEngine
    Interface --> TinkerEngine
    
    VerlEngine --> VerlDetails["vllm.AsyncLLMEngine<br/>Instrumented endpoints<br/>Log prob extraction"]
    OpenAIEngine --> OpenAIDetails["openai.AsyncOpenAI<br/>Rate limiting<br/>API retry"]
    TinkerEngine --> TinkerDetails["ServiceClient<br/>Forward/backward pass<br/>LoRA support"]
    
    ModelOutput["ModelOutput<br/>text, content, reasoning<br/>prompt_ids, completion_ids<br/>logprobs"]
    
    VerlDetails --> ModelOutput
    OpenAIDetails --> ModelOutput
    TinkerDetails --> ModelOutput
```

**RolloutEngine Interface:**

```python
async def get_model_response(
    messages: list[dict],
    application_id: str,
    **kwargs
) -> ModelOutput
```

**ModelOutput Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `text` | `str` | Generated text (thinking removed) |
| `content` | `str` | Full generated text |
| `reasoning` | `str` | Thinking tokens if available |
| `prompt_ids` | `list[int]` | Tokenized prompt |
| `completion_ids` | `list[int]` | Tokenized completion |
| `logprobs` | `list[float]` | Token log probabilities |

**Engine-Specific Features:**

- **VerlEngine**: 
  - Uses `AsyncRolloutManager` for high-throughput sampling
  - Supports vLLM or SGLang backends
  - Extracts logprobs for training
  - Handles validation vs. training sampling parameters

- **OpenAIEngine**:
  - Compatible with OpenAI, Together, Fireworks, etc.
  - Implements retry logic with exponential backoff
  - Tokenizes responses using provided tokenizer
  - Enforces max prompt/response lengths

- **TinkerEngine**:
  - Communicates with remote Tinker service
  - Supports forward and backward passes for training
  - LoRA adapter management
  - Streaming minibatch processing

**Sources:** [rllm/engine/agent_execution_engine.py:99-164]() for engine selection, [rllm/engine/rollout/]() (inferred) for implementations

---

## Chat Template Parsers

`ChatTemplateParser` handles model-specific conversation formatting:

```mermaid
graph TB
    Base["ChatTemplateParser<br/>get_parser(tokenizer, disable_thinking)"]
    
    Qwen["QwenChatTemplateParser<br/>&lt;|im_start|&gt;system<br/>&lt;|im_start|&gt;user<br/>&lt;|im_start|&gt;assistant"]
    DeepSeek["DeepseekQwenChatTemplateParser<br/>&lt;think&gt;...&lt;/think&gt;<br/>Thinking token extraction"]
    Llama["LlamaChatTemplateParser<br/>&lt;|begin_of_text|&gt;<br/>&lt;|start_header_id|&gt;"]
    
    Base --> Qwen
    Base --> DeepSeek
    Base --> Llama
    
    ParseMethod["parse(messages, add_generation_prompt)<br/>Returns formatted string"]
    TokenizeMethod["tokenize(messages)<br/>Returns token IDs"]
    
    Qwen --> ParseMethod
    DeepSeek --> ParseMethod
    Llama --> ParseMethod
    
    ParseMethod --> TokenizeMethod
```

**Parser Selection Logic:**

The `get_parser()` class method automatically selects the appropriate parser based on tokenizer type:

```python
@classmethod
def get_parser(cls, tokenizer, disable_thinking=False):
    if "qwen" in tokenizer.name_or_path.lower():
        if "deepseek" in tokenizer.name_or_path.lower():
            return DeepseekQwenChatTemplateParser(tokenizer, disable_thinking)
        return QwenChatTemplateParser(tokenizer, disable_thinking)
    elif "llama" in tokenizer.name_or_path.lower():
        return LlamaChatTemplateParser(tokenizer, disable_thinking)
    # ... other model families
```

**Key Methods:**

| Method | Purpose | Parameters |
|--------|---------|------------|
| `parse()` | Convert messages to formatted string | `messages`, `add_generation_prompt`, `is_first_msg` |
| `tokenize()` | Convert messages to token IDs | `messages` |
| `extract_thinking()` | Extract reasoning tokens | `response` |
| `remove_thinking()` | Remove reasoning from response | `response` |

**Thinking Token Handling:**

For models like DeepSeek that support reasoning:
- `` tags enclose reasoning
- `disable_thinking=True` removes thinking from responses
- Thinking extracted separately for reward computation

**Sources:** [rllm/engine/agent_execution_engine.py:90-93]() for parser initialization, [rllm/parser/]() (inferred) for implementations

---

## Multi-Step Agent Execution

`AgentExecutionEngine` supports multi-step agent trajectories where agents take multiple actions per episode:

```mermaid
graph TB
    Reset["env.reset()<br/>agent.reset()"]
    
    StepLoop["for step in range(max_steps)"]
    
    GetPrompt["prompt = agent.chat_completions"]
    ModelCall["response = get_model_response(prompt)"]
    UpdateAgent["action = agent.update_from_model(response)"]
    EnvStep["obs, reward, done, info = env.step(action)"]
    UpdateAgentEnv["agent.update_from_env(obs, reward, done, info)"]
    
    CheckDone{"done or<br/>max_steps or<br/>truncation?"}
    
    FinalReward["env.compute_final_reward()<br/>if available"]
    ComputeMC["compute_mc_return(trajectory, gamma)"]
    
    Reset --> StepLoop
    StepLoop --> GetPrompt
    GetPrompt --> ModelCall
    ModelCall --> UpdateAgent
    UpdateAgent --> EnvStep
    EnvStep --> UpdateAgentEnv
    UpdateAgentEnv --> CheckDone
    CheckDone -->|No| StepLoop
    CheckDone -->|Yes| FinalReward
    FinalReward --> ComputeMC
```

**Termination Reasons:**

| Reason | Trigger | Reward Handling |
|--------|---------|-----------------|
| `ENV_DONE` | Environment signals completion | Use environment reward |
| `MAX_STEPS` | Reached step limit | Optional final reward computation |
| `TRUNCATION` | Response length exceeded | Mask response if overlong_filter=True |
| `TIMEOUT` | Trajectory timeout exceeded | Zero reward, mask if overlong_filter=True |
| `ENV_TIMEOUT` | Single step timeout | Zero reward for step |
| `PROMPT_TRUNCATION` | Prompt too long (enforce_max_prompt_length) | Mask response |

**Token Assembly for Multi-Step:**

For `mode="Token"`, the engine assembles cumulative token sequences:
1. Initial prompt tokens from first step
2. For each subsequent step:
   - Verify prompt is cumulative (current_prompt starts with previous accumulated sequence)
   - Append new environment tokens (masked as non-loss)
   - Append completion tokens (masked as loss)
3. If non-cumulative detected, set all masks to 0 (filtered out by `filter_token_mismatch`)

**Sources:** [rllm/engine/agent_execution_engine.py:180-430](), [rllm/engine/agent_execution_engine.py:431-492]()

---

## Asynchronous Trajectory Generation

`AgentExecutionEngine` uses asyncio for efficient parallel trajectory generation:

```mermaid
graph TB
    Generator["trajectory_generator(reset_seed, mode)"]
    
    Semaphore["asyncio.Semaphore(n_parallel_agents)<br/>Limits concurrency"]
    
    TaskLaunch["launch_one_trajectory_task(env_idx)<br/>async with semaphore"]
    
    Retry["run_agent_trajectory_with_retry(idx)<br/>retry_limit attempts"]
    
    Actual["run_agent_trajectory_async(idx, application_id)<br/>Single trajectory execution"]
    
    Executor["ThreadPoolExecutor(max_workers)<br/>For env operations<br/>reset(), step(), close()"]
    
    Completed["asyncio.as_completed(tasks)<br/>Yield results as completed"]
    
    Generator --> Semaphore
    Semaphore --> TaskLaunch
    TaskLaunch --> Retry
    Retry --> Actual
    Actual --> Executor
    TaskLaunch --> Completed
```

**Concurrency Control:**

- **Semaphore**: Limits maximum concurrent trajectories to `n_parallel_agents`
- **ThreadPoolExecutor**: Handles blocking environment operations (reset, step, close) in separate threads
- **Timeout Management**: Each trajectory has `trajectory_timeout` limit, individual steps have `env_timeout`

**Task Queue Processing:**

For `execute_tasks()` method with dynamic task queue:

```python
task_queue = list(enumerate(tasks))
index_queue = asyncio.Queue(maxsize=max_concurrent)
# Pre-populate with available worker indices
for i in range(max_concurrent):
    index_queue.put_nowait(i)

async def sem_wrapper(task_id, task):
    async with semaphore:
        index = await index_queue.get()  # Get available worker slot
        try:
            self.envs[index] = env_class.from_dict(task)
            self.agents[index] = agent_class(**agent_args)
            result = await run_agent_trajectory_async(index, task_id)
            return task_id, result
        finally:
            await index_queue.put(index)  # Release worker slot
```

**Multithread Safety:**

Environments must implement `is_multithread_safe()` returning `True` for use with async engine. Examples:
- `FrozenLakeEnv`: Thread-safe (pure computation)
- `BrowserGymEnv`: Thread-safe (uses multiprocessing isolation)
- `SWEEnv`: Thread-safe with proper Docker container isolation

**Sources:** [rllm/engine/agent_execution_engine.py:505-612](), [rllm/environments/frozenlake/frozenlake.py:293-296](), [rllm/environments/browsergym/browsergym.py:88-91]()

---

## Configuration and Runtime Environment

rLLM uses Hydra for hierarchical configuration management:

```mermaid
graph TB
    subgraph ConfigSources["Configuration Sources"]
        YAML["YAML Files<br/>agent_ppo_trainer.yaml<br/>tinker_rl_trainer.yaml"]
        CLI["CLI Overrides<br/>data.train_batch_size=32"]
        Code["Code Overrides<br/>OmegaConf.create()"]
    end
    
    subgraph Hydra["Hydra Framework"]
        InitConfig["initialize_config_module()<br/>version_base, config_module"]
        Compose["compose(config_name)"]
        Merge["OmegaConf.merge()"]
    end
    
    subgraph ConfigSections["Configuration Structure"]
        DataConfig["data.*<br/>train_batch_size<br/>max_prompt_length<br/>max_response_length"]
        ModelConfig["model.*<br/>path, lora_rank<br/>enable_gradient_checkpointing"]
        AlgoConfig["algorithm.*<br/>adv_estimator, kl_coef"]
        TrainerConfig["trainer.*<br/>total_epochs, logger"]
        RLLMConfig["rllm.*<br/>workflow, stepwise_advantage<br/>compact_filtering"]
    end
    
    YAML --> Hydra
    CLI --> Hydra
    Code --> Hydra
    
    Hydra --> ConfigSections
    
    ConfigSections --> AgentTrainer["AgentTrainer(config=...)"]
```

**Configuration Override Syntax:**

```python
# Dictionary format with dot notation
config_overrides = {
    "data.train_batch_size": 32,
    "actor_rollout_ref.model.path": "Qwen/Qwen3-0.6B"
}

# List of string overrides
config_overrides = [
    "data.train_batch_size=32",
    "actor_rollout_ref.model.path=Qwen/Qwen3-0.6B"
]
```

**Key Configuration Sections:**

| Section | Key Parameters | Example Values |
|---------|----------------|----------------|
| `data.*` | `train_batch_size`, `max_prompt_length`, `max_response_length` | 32, 1024, 8192 |
| `model.*` | `path`, `lora_rank`, `enable_gradient_checkpointing` | "Qwen/Qwen3-0.6B", 0, True |
| `algorithm.*` | `adv_estimator`, `kl_coef` | "grpo", 0.001 |
| `actor_rollout_ref.actor.*` | `optim.lr`, `ppo_mini_batch_size`, `use_kl_loss` | 1e-6, 16, False |
| `actor_rollout_ref.rollout.*` | `name`, `mode`, `temperature`, `n` | "vllm", "async", 0.6, 8 |
| `rllm.workflow.*` | `use_workflow`, `n_parallel_tasks`, `retry_limit` | True, 128, 3 |
| `rllm.stepwise_advantage.*` | `enable`, `mode` | True, "per_step" |

**Ray Runtime Environment:**

For VERL backend, environment variables are forwarded to Ray workers:

```python
FORWARD_PREFIXES = [
    "VLLM_", "SGL_", "SGLANG_", "HF_", "TOKENIZERS_",
    "DATASETS_", "TORCH_", "PYTORCH_", "DEEPSPEED_",
    "MEGATRON_", "NCCL_", "CUDA_", "CUBLAS_", "CUDNN_",
    "NV_", "NVIDIA_"
]
```

Exclusion via `RLLM_EXCLUDE` environment variable:
```bash
# Exclude specific variables
export RLLM_EXCLUDE="VLLM_DEBUG,CUDA_VISIBLE_DEVICES"

# Exclude all variables with prefix
export RLLM_EXCLUDE="VLLM*,CUDA*"
```

**Sources:** [examples/solver_judge/solver_judge_flow_colab.ipynb:481-635](), [rllm/trainer/verl/ray_runtime_env.py:1-78](), [tests/trainer/verl/test_ray_runtime_env.py:1-240]()

---

# Page: System Design and Data Flow

# System Design and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)

</details>



## Overview

This page documents the end-to-end data flow in RLLM's training system, from raw task specifications to model weight updates. The system transforms data through multiple stages, each optimized for a specific operation:

**Core Data Flow:**
```
Parquet Files → DataLoader → DataProto → Execution Engine → Episode → DataProto + Tensors → PPO Update
```

**Key architectural components:**
- `AgentTrainer` [rllm/trainer/agent_trainer.py:9-179]() - Unified entry point dispatching to backends
- `AgentExecutionEngine` [rllm/engine/agent_execution_engine.py:26-623]() - Agent-environment interaction orchestration
- `AgentWorkflowEngine` [rllm/engine/agent_workflow_engine.py:24-516]() - Multi-agent workflow execution
- Backend trainers (`AgentPPOTrainer`, `AgentWorkflowPPOTrainer`, `TinkerAgentTrainer`) - PPO training implementation

The system supports two execution patterns: direct agent-environment loops and multi-agent workflows. Both patterns converge to the same `DataProto` format for PPO training.

**Sources:** [rllm/trainer/agent_trainer.py:1-179](), [rllm/engine/agent_execution_engine.py:1-623](), [rllm/engine/agent_workflow_engine.py:1-516]()

## System Architecture Layers

rLLM organizes components into seven layers. Each layer has distinct responsibilities:

### System Architecture with Code Entities

```mermaid
graph TB
    subgraph UI["User Interface"]
        AgentTrainer["AgentTrainer<br/>rllm/trainer/agent_trainer.py"]
    end
    
    subgraph Backends["Training Backends"]
        AgentPPOTrainer["AgentPPOTrainer<br/>rllm/trainer/verl/agent_ppo_trainer.py:33"]
        AgentWorkflowPPOTrainer["AgentWorkflowPPOTrainer<br/>rllm/trainer/verl/agent_workflow_trainer.py:40"]
        TinkerAgentTrainer["TinkerAgentTrainer<br/>rllm/trainer/tinker/"]
    end
    
    subgraph Engines["Execution Engines"]
        AgentExecutionEngine["AgentExecutionEngine<br/>rllm/engine/agent_execution_engine.py:26"]
        AgentWorkflowEngine["AgentWorkflowEngine<br/>rllm/engine/agent_workflow_engine.py:24"]
    end
    
    subgraph Rollout["Rollout Engines"]
        VerlEngine["VerlEngine<br/>rllm/engine/rollout/verl_engine.py:12"]
        OpenAIEngine["OpenAIEngine<br/>rllm/engine/rollout/openai_engine.py:17"]
    end
    
    subgraph Domain["Domain Components"]
        BaseAgent["BaseAgent<br/>rllm/agents/agent.py"]
        BaseEnv["BaseEnv<br/>rllm/environments/base/base_env.py"]
        Workflow["Workflow<br/>rllm/workflows/workflow.py"]
    end
    
    subgraph Data["Data Structures"]
        Episode["Episode<br/>rllm/agents/agent.py"]
        Trajectory["Trajectory<br/>rllm/agents/agent.py"]
        Step["Step<br/>rllm/agents/agent.py"]
        DataProto["DataProto<br/>verl library"]
    end
    
    AgentTrainer --> AgentPPOTrainer
    AgentTrainer --> AgentWorkflowPPOTrainer
    AgentTrainer --> TinkerAgentTrainer
    
    AgentPPOTrainer --> AgentExecutionEngine
    AgentWorkflowPPOTrainer --> AgentWorkflowEngine
    TinkerAgentTrainer --> AgentExecutionEngine
    
    AgentExecutionEngine --> VerlEngine
    AgentExecutionEngine --> OpenAIEngine
    AgentWorkflowEngine --> VerlEngine
    AgentWorkflowEngine --> OpenAIEngine
    
    AgentExecutionEngine --> BaseAgent
    AgentExecutionEngine --> BaseEnv
    AgentWorkflowEngine --> Workflow
    
    Workflow --> Episode
    Episode --> Trajectory
    Trajectory --> Step
    
    AgentWorkflowEngine --> DataProto
    AgentPPOTrainer --> DataProto
```

### Layer Descriptions

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **1. User Interface** | Unified API for training | `AgentTrainer` [rllm/trainer/agent_trainer.py:9-179]() |
| **2. Training Backends** | PPO training implementations | `AgentPPOTrainer`, `AgentWorkflowPPOTrainer`, `AgentSdkTrainer` (Verl) [rllm/trainer/verl/](), `TinkerAgentTrainer`, `TinkerWorkflowTrainer` (Tinker) [rllm/trainer/tinker/]() |
| **3. Execution Engines** | Agent-environment orchestration | `AgentExecutionEngine` [rllm/engine/agent_execution_engine.py:26-622](), `AgentWorkflowEngine` [rllm/engine/agent_workflow_engine.py:24-516]() |
| **4. Rollout & Parsing** | LLM inference and prompt formatting | `OpenAIEngine` [rllm/engine/rollout/openai_engine.py:17-231](), `VerlEngine` [rllm/engine/rollout/verl_engine.py:12-115](), `TinkerEngine`, `ChatTemplateParser` [rllm/parser/chat_template_parser.py:15-118]() |
| **5. Domain Components** | Task-specific logic | `BaseAgent` [rllm/agents/agent.py](), `BaseEnv` [rllm/environments/base/base_env.py](), `Workflow` [rllm/workflows/workflow.py]() |
| **6. Reward Functions** | Solution evaluation | `RewardCodeFn`, `RewardMathFn` [rllm/rewards/]() |
| **7. Data Structures** | Training data representation | `DataProto` (Verl), `Episode`, `Trajectory`, `Step` [rllm/agents/agent.py]() |

**Sources:** [rllm/trainer/agent_trainer.py:1-179](), [rllm/engine/agent_execution_engine.py:1-622](), [rllm/engine/agent_workflow_engine.py:1-516](), [rllm/trainer/verl/agent_ppo_trainer.py](), [rllm/trainer/verl/agent_workflow_trainer.py:40-97]()

## Entry Point: AgentTrainer

The `AgentTrainer` class [rllm/trainer/agent_trainer.py:9-179]() provides a unified API for all three training backends. Users instantiate it with either workflow components or agent/environment components.

### AgentTrainer Flow

```mermaid
graph TB
    UserCode["User Code"]
    
    InitTrainer["AgentTrainer.__init__()"]
    
    TrainCall["trainer.train()"]
    
    BackendSwitch{"self.backend"}
    
    VerlBranch["self._train_verl()"]
    TinkerBranch["self._train_tinker()"]
    FireworksBranch["self._train_fireworks()"]
    
    VerlRayInit["ray.init()<br/>runtime_env=get_ppo_ray_runtime_env()"]
    VerlTaskRunner["TaskRunner.remote()"]
    VerlRun["ray.get(runner.run.remote())"]
    
    TinkerCreate["TinkerAgentTrainer<br/>or TinkerWorkflowTrainer"]
    TinkerFit["trainer.fit_agent()"]
    
    FireworksRayInit["ray.init()"]
    FireworksTaskRunner["PipelineTaskRunner.remote()"]
    FireworksRun["ray.get(runner.run.remote())"]
    
    UserCode --> InitTrainer
    InitTrainer --> TrainCall
    TrainCall --> BackendSwitch
    
    BackendSwitch -->|"verl"| VerlBranch
    BackendSwitch -->|"tinker"| TinkerBranch
    BackendSwitch -->|"fireworks"| FireworksBranch
    
    VerlBranch --> VerlRayInit
    VerlRayInit --> VerlTaskRunner
    VerlTaskRunner --> VerlRun
    
    TinkerBranch --> TinkerCreate
    TinkerCreate --> TinkerFit
    
    FireworksBranch --> FireworksRayInit
    FireworksRayInit --> FireworksTaskRunner
    FireworksTaskRunner --> FireworksRun
```

### AgentTrainer Constructor Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `workflow_class` | `type[Workflow] \| None` | Workflow class for multi-agent training |
| `workflow_args` | `dict \| None` | Arguments passed to workflow constructor |
| `agent_class` | `type[BaseAgent] \| None` | Agent class for direct agent-env training |
| `env_class` | `type[BaseEnv] \| None` | Environment class for direct agent-env training |
| `agent_args` | `dict \| None` | Arguments passed to agent constructor |
| `env_args` | `dict \| None` | Arguments passed to environment constructor |
| `config` | `dict \| list[str] \| None` | Configuration overrides (Hydra format) |
| `train_dataset` | `Dataset \| None` | Training dataset |
| `val_dataset` | `Dataset \| None` | Validation dataset |
| `backend` | `Literal["verl", "tinker", "fireworks"]` | Backend selection |
| `agent_run_func` | `Callable \| None` | SDK-based workflow function (Verl only) |

**Validation rules:**
- Fireworks backend only supports `workflow_class` (not `agent_class`/`env_class`)
- Workflow mode cannot mix with agent/env parameters
- Either `workflow_class` or (`agent_class` + `env_class`) must be provided

**Sources:** [rllm/trainer/agent_trainer.py:9-179](), [rllm/trainer/verl/train_agent_ppo.py:55-228]()

## Training Pipeline Data Flow

The training pipeline transforms task specifications through multiple stages. Each stage converts data between different representations optimized for that stage's operations.

### End-to-End Training Pipeline with Code Functions

```mermaid
graph TB
    ParquetFiles["Parquet Files<br/>train.parquet<br/>columns: data_source, prompt, extra_info"]
    
    DataLoader["RLHFDataset<br/>verl.utils.dataset"]
    
    BatchDict["batch_dict<br/>{'extra_info': list, 'raw_prompt_ids': list}"]
    
    DataProtoInit["DataProto.from_single_dict()<br/>agent_workflow_trainer.py:178"]
    
    BatchRepeat["batch.repeat(n)<br/>agent_workflow_trainer.py:182"]
    
    ExecEngine["AgentWorkflowEngine.execute_tasks_verl()<br/>agent_workflow_engine.py:190"]
    
    Episodes["list[Episode]<br/>Episode.trajectories[Trajectory]<br/>Trajectory.steps[Step]"]
    
    TransformForVerl["transform_results_for_verl()<br/>agent_workflow_engine.py:218"]
    
    DataProtoWithTokens["DataProto<br/>batch['input_ids']<br/>batch['response_mask']<br/>non_tensor_batch['episode_ids']"]
    
    ComputeLogProb["actor_rollout_wg.compute_log_prob()<br/>agent_workflow_trainer.py:300"]
    
    AddLogProbs["batch.batch['old_log_probs']"]
    
    ComputeAdvantage["compute_advantage()<br/>verl.trainer.ppo.ray_trainer<br/>agent_workflow_trainer.py:367"]
    
    AddAdvantages["batch.batch['advantages']<br/>batch.batch['returns']"]
    
    UpdateActor["actor_rollout_wg.update_actor()<br/>agent_workflow_trainer.py:416"]
    
    GradientUpdate["PPO clipped loss<br/>FSDP backward pass"]
    
    SaveCheckpoint["_save_checkpoint()<br/>agent_workflow_trainer.py:429"]
    
    ParquetFiles --> DataLoader
    DataLoader --> BatchDict
    BatchDict --> DataProtoInit
    DataProtoInit --> BatchRepeat
    BatchRepeat --> ExecEngine
    ExecEngine --> Episodes
    Episodes --> TransformForVerl
    TransformForVerl --> DataProtoWithTokens
    DataProtoWithTokens --> ComputeLogProb
    ComputeLogProb --> AddLogProbs
    AddLogProbs --> ComputeAdvantage
    ComputeAdvantage --> AddAdvantages
    AddAdvantages --> UpdateActor
    UpdateActor --> GradientUpdate
    GradientUpdate --> SaveCheckpoint
    
    SaveCheckpoint -.->|"next epoch"| DataLoader
```

### Data Transformation Table

| Stage | Input | Output | Key Operations | Code Location |
|-------|-------|--------|----------------|---------------|
| **Load Batch** | Parquet row | `dict` with `extra_info` | Load from disk, parse JSON | [rllm/trainer/verl/agent_workflow_trainer.py:173-184]() |
| **Create DataProto** | `batch_dict` | `DataProto` | `DataProto.from_single_dict()` | [rllm/trainer/verl/agent_workflow_trainer.py:178]() |
| **Repeat Batch** | `DataProto` (N tasks) | `DataProto` (N×n samples) | `batch.repeat(n)` | [rllm/trainer/verl/agent_workflow_trainer.py:182]() |
| **Generate Episodes** | `DataProto.non_tensor_batch['extra_info']` | `list[Episode]` | Run workflows/agents | [rllm/engine/agent_workflow_engine.py:132-188]() |
| **Transform to Tokens** | `list[Episode]` | `DataProto` with tensors | Tokenize, pad, mask | [rllm/engine/agent_workflow_engine.py:218-474]() |
| **Compute Log Probs** | `DataProto` | `DataProto` with `old_log_probs` | Actor forward pass | [rllm/trainer/verl/agent_workflow_trainer.py:300-308]() |
| **Compute Advantages** | `DataProto` with rewards | `DataProto` with `advantages` | GAE/GRPO/REINFORCE | [rllm/trainer/verl/agent_workflow_trainer.py:332-375]() |
| **Update Model** | `DataProto` with advantages | Updated model weights | PPO loss, backward | [rllm/trainer/verl/agent_workflow_trainer.py:416-419]() |

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:128-479](), [rllm/engine/agent_workflow_engine.py:132-474]()

## Agent-Environment Execution Flow

The `AgentExecutionEngine` [rllm/engine/agent_execution_engine.py:26-623]() orchestrates the agent-environment interaction loop. It manages parallel trajectory generation using async/await.

### Agent-Environment Interaction Loop with Code Functions

```mermaid
graph TB
    InitEnvs["init_envs_and_agents(batch)<br/>agent_ppo_trainer.py:90<br/>env_class.from_dict(extra_info)"]
    
    TrajectoryGen["trajectory_generator()<br/>agent_execution_engine.py:505"]
    
    AsyncLoop["run_agent_trajectory_async(idx)<br/>agent_execution_engine.py:180"]
    
    EnvReset["env.reset()<br/>agent_execution_engine.py:203<br/>Returns observation"]
    
    AgentUpdate["agent.update_from_env(observation, reward, done)<br/>agent_execution_engine.py:209<br/>Updates agent.chat_completions"]
    
    ModelInference["get_model_response(messages, application_id)<br/>agent_execution_engine.py:129<br/>Calls rollout_engine"]
    
    AgentParseAction["agent.update_from_model(response)<br/>agent_execution_engine.py:259<br/>Returns Action"]
    
    EnvStep["env.step(action)<br/>agent_execution_engine.py:266<br/>Returns observation, reward, done, info"]
    
    ConvertTokens["convert_messages_to_tokens_and_masks()<br/>agent_execution_engine.py:216, 306"]
    
    StepRecord["Step object construction<br/>chat_completions, reward, done, info"]
    
    TrajectoryReward["compute_trajectory_reward(trajectory)<br/>compute_mc_return(trajectory, gamma)<br/>agent_execution_engine.py:388-389"]
    
    YieldResult["Yield trajectory or token_result<br/>agent_execution_engine.py:392-429"]
    
    InitEnvs --> TrajectoryGen
    TrajectoryGen --> AsyncLoop
    
    AsyncLoop --> EnvReset
    EnvReset --> AgentUpdate
    AgentUpdate --> ModelInference
    ModelInference --> AgentParseAction
    AgentParseAction --> EnvStep
    EnvStep --> ConvertTokens
    ConvertTokens --> StepRecord
    
    StepRecord -->|"not done"| AgentUpdate
    StepRecord -->|"done"| TrajectoryReward
    
    TrajectoryReward --> YieldResult
```

**Key Methods:**

| Method | Location | Purpose |
|--------|----------|---------|
| `trajectory_generator()` | [rllm/engine/agent_execution_engine.py:505-553]() | Async generator yielding completed trajectories |
| `run_agent_trajectory_async(idx)` | [rllm/engine/agent_execution_engine.py:180-429]() | Single trajectory execution with retry and timeout |
| `get_model_response(messages, application_id)` | [rllm/engine/agent_execution_engine.py:129-164]() | Routes to OpenAI/Verl/Tinker rollout engine |
| `assemble_steps(steps)` | [rllm/engine/agent_execution_engine.py:431-492]() | Converts step-by-step results to cumulative tokens |
| `update_envs_and_agents(envs, agents)` | [rllm/engine/agent_execution_engine.py:165-178]() | Updates internal env/agent references |

**Sources:** [rllm/engine/agent_execution_engine.py:26-623](), [rllm/trainer/verl/agent_ppo_trainer.py:90-124]()

## Workflow Execution Flow

The `AgentWorkflowEngine` [rllm/engine/agent_workflow_engine.py:24-516]() manages multi-agent workflows with parallel execution and retry logic. It uses a workflow pool pattern to reuse workflow instances across tasks.

### Workflow Execution with Code Functions

```mermaid
graph TB
    InitPool["initialize_pool()<br/>agent_workflow_engine.py:71<br/>Creates workflow_queue"]
    
    ExecuteTasks["execute_tasks_verl(batch)<br/>agent_workflow_engine.py:190<br/>Entry point from trainer"]
    
    ProcessTask["process_task_with_retry(task, task_id, rollout_idx)<br/>agent_workflow_engine.py:86<br/>retry_limit attempts"]
    
    WorkflowGet["workflow = await workflow_queue.get()<br/>agent_workflow_engine.py:101<br/>Acquire from pool"]
    
    WorkflowRun["workflow.run_with_termination_handling(task, uid)<br/>agent_workflow_engine.py:105<br/>Execute workflow"]
    
    WorkflowReturn["await workflow_queue.put(workflow)<br/>agent_workflow_engine.py:130<br/>Return to pool"]
    
    TransformResults["transform_results_for_verl(episodes, task_ids)<br/>agent_workflow_engine.py:218<br/>Convert to DataProto"]
    
    TokenizeSteps["For each trajectory.steps:<br/>chat_parser.tokenize_and_mask()<br/>or chat_parser.tokenize_and_mask_cumulative()"]
    
    PadSequences["torch.nn.utils.rnn.pad_sequence()<br/>pad_sequence_to_length()<br/>agent_workflow_engine.py:363-379"]
    
    PackDataProto["DataProto.from_dict()<br/>agent_workflow_engine.py:468<br/>tensors + non_tensors"]
    
    InitPool --> ExecuteTasks
    ExecuteTasks --> ProcessTask
    ProcessTask --> WorkflowGet
    WorkflowGet --> WorkflowRun
    WorkflowRun --> WorkflowReturn
    ProcessTask -->|"All tasks complete"| TransformResults
    TransformResults --> TokenizeSteps
    TokenizeSteps --> PadSequences
    PadSequences --> PackDataProto
```

### Episode-to-DataProto Transformation Steps

The `transform_results_for_verl()` method [rllm/engine/agent_workflow_engine.py:218-474]() performs the following transformations:

| Step | Operation | Code Location | Output |
|------|-----------|---------------|--------|
| **1. Extract Steps** | Iterate `episode.trajectories[].steps[]` | [agent_workflow_engine.py:250-361]() | Lists of steps per trajectory |
| **2. Tokenize** | `chat_parser.tokenize_and_mask()` or `tokenize_and_mask_cumulative()` | [agent_workflow_engine.py:281-344]() | `prompt_ids`, `completion_ids` tensors |
| **3. Create Masks** | Build `response_mask` from step roles | [agent_workflow_engine.py:282-344]() | Binary mask for loss computation |
| **4. Pad Sequences** | `pad_sequence()` to `max_prompt_length` / `max_response_length` | [agent_workflow_engine.py:363-379]() | Fixed-length tensors |
| **5. Concatenate** | `torch.concat([prompts, responses])` | [agent_workflow_engine.py:381]() | `input_ids` tensor |
| **6. Position IDs** | Compute cumulative or multimodal positions | [agent_workflow_engine.py:384-401]() | `position_ids` tensor |
| **7. Assign Rewards** | Place rewards at last response token | [agent_workflow_engine.py:408-415]() | `traj_rewards`, `step_rewards` tensors |
| **8. Add Metadata** | Package non-tensor data | [agent_workflow_engine.py:436-453]() | `episode_ids`, `trajectory_ids`, etc. |

**Sources:** [rllm/engine/agent_workflow_engine.py:24-516]()

## Rollout Engine Abstraction

The `RolloutEngine` protocol [rllm/engine/rollout/rollout_engine.py:55-67]() abstracts LLM inference across different backends. All engines implement `async get_model_response()` and return `ModelOutput`.

### Rollout Engine Architecture with Code Entities

```mermaid
graph TB
    RolloutProtocol["RolloutEngine<br/>rllm/engine/rollout/rollout_engine.py:55"]
    
    OpenAIImpl["OpenAIEngine<br/>rllm/engine/rollout/openai_engine.py:17<br/>openai.AsyncOpenAI"]
    VerlImpl["VerlEngine<br/>rllm/engine/rollout/verl_engine.py:12<br/>verl.AgentLoopManager"]
    TinkerImpl["TinkerEngine<br/>rllm/engine/rollout/tinker_engine.py<br/>tinker.SamplingClient"]
    
    OpenAIAPI["client.chat.completions.create()<br/>openai_engine.py:80<br/>or client.completions.create()<br/>openai_engine.py:139"]
    VerlVLLM["server_manager.generate(request_id, prompt_ids)<br/>verl_engine.py:80<br/>vLLM or SGLang HTTP"]
    TinkerService["tinker_client.sample()<br/>Tinker service"]
    
    ChatParser["ChatTemplateParser<br/>rllm/parser/chat_template_parser.py:15<br/>parse() / parse_completion()"]
    
    ModelOutput["ModelOutput<br/>rllm/engine/rollout/rollout_engine.py:6<br/>text, content, reasoning<br/>prompt_ids, completion_ids<br/>logprobs, finish_reason"]
    
    RolloutProtocol --> OpenAIImpl
    RolloutProtocol --> VerlImpl
    RolloutProtocol --> TinkerImpl
    
    OpenAIImpl --> OpenAIAPI
    VerlImpl --> VerlVLLM
    TinkerImpl --> TinkerService
    
    OpenAIImpl --> ChatParser
    VerlImpl --> ChatParser
    TinkerImpl --> ChatParser
    
    OpenAIAPI --> ModelOutput
    VerlVLLM --> ModelOutput
    TinkerService --> ModelOutput
```

### Rollout Engine Selection Logic

The execution engines instantiate rollout engines based on `engine_name` parameter:

| `engine_name` | Engine Class | Implementation | Code Location |
|---------------|-------------|----------------|---------------|
| `"openai"` | `OpenAIEngine` | `openai.AsyncOpenAI` client | [rllm/engine/rollout/openai_engine.py:17-231]() |
| `"verl"` | `VerlEngine` | `verl.AgentLoopManager` + `AsyncLLMServerManager` | [rllm/engine/rollout/verl_engine.py:12-115]() |
| `"tinker"` | `TinkerEngine` | `tinker.SamplingClient` | [rllm/engine/rollout/tinker_engine.py]() |

**Instantiation in AgentExecutionEngine:** [rllm/engine/agent_execution_engine.py:98-125]()
```python
if self.engine_name == "openai":
    self.rollout_engine = OpenAIEngine(**rollout_engine_args, ...)
elif self.engine_name == "verl":
    self.rollout_engine = VerlEngine(config=self.config, rollout_manager=rollout_engine, ...)
elif self.engine_name == "tinker":
    self.rollout_engine = TinkerEngine(**rollout_engine_args)
```

**Sources:** [rllm/engine/agent_execution_engine.py:98-125](), [rllm/engine/rollout/verl_engine.py:12-115](), [rllm/engine/rollout/openai_engine.py:17-231](), [rllm/engine/rollout/rollout_engine.py:55-67]()

## Training Backend Dispatch

The `AgentTrainer` dispatches to backend-specific trainers based on configuration:

```mermaid
graph TB
    AgentTrainerTrain["AgentTrainer.train()"]
    
    BackendCheck{"self.backend"}
    
    VerlDispatch["_train_verl()"]
    TinkerDispatch["_train_tinker()"]
    FireworksDispatch["_train_fireworks()"]
    
    VerlRay["ray.init()<br/>get_ppo_ray_runtime_env()"]
    VerlRemote["TaskRunner.remote()"]
    VerlRun["ray.get(runner.run.remote())"]
    
    TinkerTrainer["TinkerAgentTrainer<br/>or TinkerWorkflowTrainer"]
    TinkerFit["trainer.fit_agent()"]
    
    FireworksRay["ray.init()<br/>get_fireworks_ray_runtime_env()"]
    FireworksRemote["PipelineTaskRunner.remote()"]
    FireworksRun["ray.get(runner.run.remote())"]
    
    AgentTrainerTrain --> BackendCheck
    
    BackendCheck -->|"'verl'"| VerlDispatch
    BackendCheck -->|"'tinker'"| TinkerDispatch
    BackendCheck -->|"'fireworks'"| FireworksDispatch
    
    VerlDispatch --> VerlRay
    VerlRay --> VerlRemote
    VerlRemote --> VerlRun
    
    TinkerDispatch --> TinkerTrainer
    TinkerTrainer --> TinkerFit
    
    FireworksDispatch --> FireworksRay
    FireworksRay --> FireworksRemote
    FireworksRemote --> FireworksRun
```

**Backend-Specific Trainers:**

| Backend | Agent-Env Trainer | Workflow Trainer | Execution Pattern |
|---------|------------------|------------------|-------------------|
| Verl | `AgentPPOTrainer` | `AgentWorkflowPPOTrainer` | Ray distributed, hybrid actor-rollout |
| Tinker | `TinkerAgentTrainer` | `TinkerWorkflowTrainer` | Service client, streaming minibatch |
| Fireworks | Not supported | `FireworksAgentWorkflowPPOTrainer` | Ray distributed, external API |

**Sources:** [rllm/trainer/agent_trainer.py:92-179](), [rllm/trainer/verl/train_agent_ppo.py:24-228]()

## Core Data Structures

The training pipeline uses several key data structures that transform through the pipeline stages.

### Primary Data Structures

| Structure | Purpose | Key Fields | File Location |
|-----------|---------|-----------|---------------|
| `Step` | Single agent-environment interaction | `chat_completions`, `action`, `reward`, `done`, `info`, `model_output` | [rllm/agents/agent.py]() |
| `Trajectory` | Sequence of steps for one agent | `name`, `steps: list[Step]`, `reward`, `task` | [rllm/agents/agent.py]() |
| `Episode` | Collection of trajectories for one task | `trajectories: list[Trajectory]`, `id`, `termination_reason`, `is_correct`, `metrics` | [rllm/agents/agent.py]() |
| `ModelOutput` | LLM inference output | `text`, `content`, `reasoning`, `tool_calls`, `prompt_ids`, `completion_ids`, `logprobs`, `finish_reason` | [rllm/engine/rollout/rollout_engine.py:6-53]() |
| `DataProto` | Training batch (Verl) | `batch: dict[str, Tensor]`, `non_tensor_batch: dict[str, ndarray]`, `meta_info: dict` | Verl library |

### DataProto Structure Details

After `transform_results_for_verl()` [rllm/engine/agent_workflow_engine.py:218-474](), the `DataProto` contains tensors, non-tensors, and metadata:

**Tensor Fields (batch.batch):**

| Field | Shape | Dtype | Purpose | Code Location |
|-------|-------|-------|---------|---------------|
| `input_ids` | `(B, max_prompt + max_response)` | `torch.long` | Concatenated prompt + response tokens | [agent_workflow_engine.py:381]() |
| `attention_mask` | `(B, max_prompt + max_response)` | `torch.long` | Valid token positions | [agent_workflow_engine.py:391]() |
| `position_ids` | `(B, seq_len)` or `(B, 4, seq_len)` | `torch.long` | Token positions (multimodal for VLM) | [agent_workflow_engine.py:393-401]() |
| `prompts` | `(B, max_prompt_length)` | `torch.long` | Prompt tokens only | [agent_workflow_engine.py:363-370]() |
| `responses` | `(B, max_response_length)` | `torch.long` | Response tokens only | [agent_workflow_engine.py:372-379]() |
| `response_mask` | `(B, max_response_length)` | `torch.long` | 1 for tokens to compute loss on | [agent_workflow_engine.py:403-405]() |
| `traj_rewards` | `(B, max_response_length)` | `torch.float32` | Trajectory reward at last token | [agent_workflow_engine.py:408-415]() |
| `step_rewards` | `(B, max_response_length)` | `torch.float32` | Step reward at last token | [agent_workflow_engine.py:408-415]() |
| `rollout_log_probs` | `(B, max_response_length)` | `torch.float32` | Log probs from rollout (optional) | [agent_workflow_engine.py:417-425]() |

**Non-Tensor Fields (batch.non_tensor_batch):**

| Field | Dtype | Purpose | Example Value | Code Location |
|-------|-------|---------|---------------|---------------|
| `episode_ids` | `object` | Unique episode identifier | `"ep_uuid"` | [agent_workflow_engine.py:357]() |
| `trajectory_ids` | `object` | Unique trajectory identifier | `"task_id_solver"` | [agent_workflow_engine.py:268, 350]() |
| `step_ids` | `object` | Unique step identifier | `"task_id_solver_step0"` | [agent_workflow_engine.py:315, 346]() |
| `batch_ids` | `object` | Batch identifier | `"batch_uuid"` | [agent_workflow_engine.py:440]() |
| `step_nums` | `int64` | Total steps in trajectory | `3` | [agent_workflow_engine.py:351]() |
| `is_correct` | `bool` | Episode correctness | `True/False` | [agent_workflow_engine.py:358, 442]() |
| `termination_reasons` | `object` | Termination reason enum value | `"MAX_TURNS_EXCEEDED"` | [agent_workflow_engine.py:359, 443]() |
| `metrics` | `object` | Episode metrics dict | `{"time": 1.5, ...}` | [agent_workflow_engine.py:360, 444]() |
| `is_valid` | `bool` | Passed compact filtering | `True/False` | [agent_workflow_engine.py:429-434, 445]() |
| `is_last_step` | `bool` | Last step of trajectory | `True/False` | [agent_workflow_engine.py:353-354, 446]() |
| `is_pad_step` | `bool` | Padding step for batch size | `False` | [agent_workflow_engine.py:447]() |
| `chat_completions` | `object` | Chat history for distillation | `[{role, content}, ...]` | [agent_workflow_engine.py:280, 448]() |
| `multi_modal_inputs` | `object` | VLM inputs (optional) | `{image_grid_thw: ...}` | [agent_workflow_engine.py:300, 452]() |

**Meta Info (batch.meta_info):**

```python
{
    "repeat_counts": list[int]  # Number of steps per original task, for sample_level_repeat
}
```

**Sources:** [rllm/engine/agent_workflow_engine.py:218-474]()

## Stepwise Advantage Modes

rLLM supports two advantage computation modes based on `config.rllm.stepwise_advantage.enable`. This affects how trajectories are tokenized and how advantages are assigned.

### Advantage Computation Modes

```mermaid
graph TB
    StepwiseFlag{"config.rllm.stepwise_advantage.enable"}
    
    EpisodeMode["Episode-Level Mode<br/>stepwise_advantage.enable = False"]
    StepwiseMode["Stepwise Mode<br/>stepwise_advantage.enable = True"]
    
    EpisodeTokenize["Tokenize full conversation<br/>chat_parser.tokenize_and_mask_cumulative()"]
    StepwiseTokenize["Tokenize each step separately<br/>chat_parser.tokenize_and_mask()"]
    
    EpisodeBatch["1 row per trajectory<br/>reward at last token"]
    
    ModeSwitch{"stepwise_advantage.mode"}
    
    BroadcastMode["broadcast mode"]
    PerStepMode["per_step mode"]
    
    BroadcastSplit["Split batch:<br/>last_step_batch, non_last_step_batch"]
    BroadcastAdvantage["Compute advantages on last_step_batch"]
    BroadcastMerge["Broadcast advantages to non_last_step_batch<br/>_stepwise_advantage_broadcast()"]
    
    PerStepAdvantage["Compute advantages per step independently"]
    
    StepwiseBatch["Multiple rows per trajectory<br/>1 row per step"]
    
    StepwiseFlag -->|"False"| EpisodeMode
    StepwiseFlag -->|"True"| StepwiseMode
    
    EpisodeMode --> EpisodeTokenize
    EpisodeTokenize --> EpisodeBatch
    
    StepwiseMode --> StepwiseTokenize
    StepwiseTokenize --> ModeSwitch
    
    ModeSwitch -->|"broadcast"| BroadcastMode
    ModeSwitch -->|"per_step"| PerStepMode
    
    BroadcastMode --> BroadcastSplit
    BroadcastSplit --> BroadcastAdvantage
    BroadcastAdvantage --> BroadcastMerge
    BroadcastMerge --> StepwiseBatch
    
    PerStepMode --> PerStepAdvantage
    PerStepAdvantage --> StepwiseBatch
```

### Mode Comparison

| Aspect | Episode-Level | Stepwise (broadcast) | Stepwise (per_step) |
|--------|---------------|---------------------|---------------------|
| **Tokenization** | `tokenize_and_mask_cumulative()` | `tokenize_and_mask()` | `tokenize_and_mask()` |
| **Rows per trajectory** | 1 | N (number of steps) | N (number of steps) |
| **Reward location** | `traj_rewards` at last token | `step_rewards` at last token of each step | `step_rewards` at last token of each step |
| **Advantage computation** | Once per trajectory | On last steps, broadcast backward | Independent per step |
| **Use case** | Single-turn, cumulative agents | Multi-turn with final reward | Multi-turn with step rewards |
| **Config** | `enable=False` | `enable=True, mode=broadcast` | `enable=True, mode=per_step` |

**Implementation notes:**
- Broadcast mode requires splitting batch into last steps and non-last steps [rllm/trainer/verl/agent_workflow_trainer.py:265-291]()
- `_stepwise_advantage_broadcast()` copies advantages from trajectory's last step to all steps [rllm/trainer/verl/agent_ppo_trainer.py:365-399]()
- Non-cumulative trajectories trigger warnings if stepwise mode is disabled [rllm/engine/agent_workflow_engine.py:274-277]()

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:265-380](), [rllm/trainer/verl/agent_ppo_trainer.py:365-399](), [rllm/engine/agent_workflow_engine.py:274-348]()

## Configuration Flow

Configuration flows from YAML files through Hydra/OmegaConf to trainer initialization:

```mermaid
graph TB
    YAMLConfig["agent_ppo_trainer.yaml<br/>Hydra config file"]
    
    HydraLoad["@hydra.main(config_name='agent_ppo_trainer')"]
    
    OmegaConf["OmegaConf.resolve(config)<br/>Resolves symbolic values"]
    
    AgentTrainerInit["AgentTrainer(config=config)"]
    
    BackendTrainer["Backend-specific trainer<br/>AgentPPOTrainer<br/>TinkerAgentTrainer"]
    
    ExecEngine["Execution Engine<br/>max_steps from config.rllm.agent.max_steps<br/>max_response_length from config.data.max_response_length"]
    
    YAMLConfig --> HydraLoad
    HydraLoad --> OmegaConf
    OmegaConf --> AgentTrainerInit
    AgentTrainerInit --> BackendTrainer
    BackendTrainer --> ExecEngine
```

**Key Configuration Sections:**

- `config.data`: Dataset paths, batch sizes, token lengths
- `config.rllm.agent`: Agent class, max_steps, trajectory_timeout
- `config.rllm.env`: Environment class, environment arguments
- `config.rllm.workflow`: Workflow class, parallel tasks, retry limit
- `config.rllm.stepwise_advantage`: Stepwise mode configuration
- `config.rllm.rejection_sample`: Rejection sampling settings
- `config.actor_rollout_ref`: Model paths, rollout configuration
- `config.trainer`: Logging, checkpointing, validation frequency

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:1-84](), [rllm/trainer/verl/train_agent_ppo.py:24-46]()

---

# Page: Agent Execution Engine

# Agent Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)

</details>



The Agent Execution Engine is the core orchestration layer responsible for managing asynchronous agent-environment interactions during trajectory generation. It coordinates parallel execution of multiple agents, handles LLM inference through rollout engines, manages environment operations via thread pools, and transforms raw interaction data into training-ready formats. The engine supports both direct agent-environment interactions (e.g., FrozenLake) and multi-step sequential reasoning tasks (e.g., code generation, web navigation).

For workflow-based execution patterns involving multiple agents or phases, see [Workflow Engine](#2.3). For SDK-based function workflows with trace collection, see [SDK Engine](#2.4).

## Core Components

The execution engine is implemented in two classes:

- **`AgentExecutionEngine`** [rllm/engine/agent_execution_engine.py:26-618](): The primary implementation managing async trajectory generation
- **`AsyncAgentExecutionEngine`** [rllm/engine/agent_execution_engine.py:620-623](): A subclass alias for backward compatibility

### Class Structure

```mermaid
classDiagram
    class AgentExecutionEngine {
        +tokenizer
        +rollout_engine: OpenAIEngine|VerlEngine|TinkerEngine
        +chat_parser: ChatTemplateParser
        +executor: ThreadPoolExecutor
        +agents: list[BaseAgent]
        +envs: list[BaseEnv]
        +n_parallel_agents: int
        +max_steps: int
        +max_response_length: int
        +max_prompt_length: int
        +trajectory_timeout: int
        +retry_limit: int
        +gamma: float
        +overlong_filter: bool
        +get_model_response(prompt, application_id) async
        +run_agent_trajectory_async(idx, application_id, seed, mode) async
        +run_agent_trajectory_with_retry(idx, seed, mode) async
        +trajectory_generator(reset_seed, timing_raw, mode) async
        +execute_tasks(tasks) async
        +assemble_steps(steps) tuple
        +update_envs_and_agents(envs, agents)
        +shutdown()
    }
    
    class BaseAgent {
        <<interface>>
        +reset()
        +update_from_env(observation, reward, done, info)
        +update_from_model(response) Action
        +chat_completions: list
        +trajectory: Trajectory
    }
    
    class BaseEnv {
        <<interface>>
        +reset() tuple
        +step(action) tuple
        +close()
        +is_multithread_safe() bool
        +compute_final_reward() float
    }
    
    class RolloutEngine {
        <<interface>>
        +get_model_response(prompt, application_id) async
    }
    
    class ThreadPoolExecutor {
        +max_workers: int
        +submit(fn, *args)
        +shutdown()
    }
    
    AgentExecutionEngine --> BaseAgent : manages
    AgentExecutionEngine --> BaseEnv : manages
    AgentExecutionEngine --> RolloutEngine : uses
    AgentExecutionEngine --> ThreadPoolExecutor : uses
```

**Sources:** [rllm/engine/agent_execution_engine.py:26-128]()

### Initialization Parameters

The engine accepts extensive configuration parameters at initialization [rllm/engine/agent_execution_engine.py:27-51]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `engine_name` | str | "openai" | Rollout engine type: "openai", "verl", or "tinker" |
| `tokenizer` | Tokenizer | None | HuggingFace tokenizer for token-level operations |
| `rollout_engine` | RolloutEngine | None | Pre-initialized rollout engine (for VERL) |
| `chat_parser` | ChatTemplateParser | None | Parser for model-specific message formatting |
| `n_parallel_agents` | int | 128 | Maximum concurrent agent trajectories |
| `max_workers` | int | 64 | Thread pool size for environment operations |
| `trajectory_timeout` | int | None | Maximum wall-clock time per trajectory (seconds) |
| `gamma` | float | 0.2 | Discount factor for MC return computation |
| `api_retries` | int | 3 | Retry attempts for API calls |
| `retry_limit` | int | 3 | Retry attempts for trajectory generation |
| `max_steps` | int | 5 | Maximum environment steps per trajectory |
| `max_response_length` | int | 8192 | Maximum total response tokens |
| `max_prompt_length` | int | 1024 | Maximum prompt tokens |
| `enforce_max_prompt_length` | bool | False | Check prompt length at each step vs. once |
| `overlong_filter` | bool | False | Mask out trajectories exceeding limits |
| `agent_class` | type | None | Agent class for `execute_tasks` mode |
| `env_class` | type | None | Environment class for `execute_tasks` mode |

**Sources:** [rllm/engine/agent_execution_engine.py:27-93]()

## Trajectory Execution Lifecycle

### Single Trajectory Flow

The `run_agent_trajectory_async` method [rllm/engine/agent_execution_engine.py:180-429]() implements the core agent-environment interaction loop:

```mermaid
graph TB
    Start["Start Trajectory"] --> ResetEnv["Reset Environment<br/>(via executor)"]
    ResetEnv --> ResetAgent["Reset Agent<br/>agent.reset()"]
    ResetAgent --> UpdateEnv["Update Agent from Env<br/>agent.update_from_env()"]
    UpdateEnv --> CheckPromptInit{"Initial Prompt<br/>Length > Max?"}
    CheckPromptInit -->|Yes| RaiseError["Raise Exception<br/>(retry trajectory)"]
    CheckPromptInit -->|No| StartLoop["Start Step Loop"]
    
    StartLoop --> CheckEnforcedPrompt{"enforce_max_<br/>prompt_length?"}
    CheckEnforcedPrompt -->|Yes| CheckPromptLen{"Prompt > Max?"}
    CheckPromptLen -->|Yes| TermPrompt["termination_reason<br/>= PROMPT_TRUNCATION"]
    CheckPromptLen -->|No| CalcMaxTokens["max_tokens =<br/>max_response_length"]
    CheckEnforcedPrompt -->|No| CalcMaxTokensResp["max_tokens = max_response_length<br/>- response_token_len"]
    
    CalcMaxTokens --> GetModel["Get Model Response<br/>rollout_engine.get_model_response()"]
    CalcMaxTokensResp --> GetModel
    GetModel --> UpdateModel["Update Agent from Model<br/>agent.update_from_model()"]
    UpdateModel --> StepEnv["Environment Step<br/>env.step(action)<br/>(via executor with timeout)"]
    
    StepEnv --> CheckTimeout{"Env Timeout?"}
    CheckTimeout -->|Yes| TermTimeout["termination_reason<br/>= ENV_TIMEOUT"]
    CheckTimeout -->|No| UpdateEnvLoop["Update Agent from Env<br/>agent.update_from_env()"]
    
    UpdateEnvLoop --> ConvertTokens["Convert Messages to Tokens<br/>update response_token_len"]
    ConvertTokens --> CheckTruncation{"response_token_len<br/>>= max_response?"}
    CheckTruncation -->|Yes| TermTruncation["termination_reason<br/>= TRUNCATION<br/>Truncate tokens"]
    CheckTruncation -->|No| CheckTotalTimeout{"total_time >=<br/>trajectory_timeout?"}
    
    CheckTotalTimeout -->|Yes| TermGlobalTimeout["termination_reason<br/>= TIMEOUT"]
    CheckTotalTimeout -->|No| CheckDone{"done?"}
    CheckDone -->|Yes| TermDone["termination_reason<br/>= ENV_DONE"]
    CheckDone -->|No| CheckMaxSteps{"step_idx ==<br/>max_steps - 1?"}
    
    CheckMaxSteps -->|Yes| TermMaxSteps["termination_reason<br/>= MAX_STEPS"]
    CheckMaxSteps -->|No| StartLoop
    
    TermPrompt --> ApplyFilter
    TermTimeout --> ApplyFilter
    TermTruncation --> ApplyFilter
    TermGlobalTimeout --> ApplyFilter
    TermDone --> ApplyFilter
    TermMaxSteps --> ApplyFilter
    
    ApplyFilter["Apply overlong_filter<br/>(mask response if needed)"] --> ComputeFinalReward{"Has compute_<br/>final_reward?"}
    ComputeFinalReward -->|Yes| CalcReward["Compute Final Reward<br/>(via executor)"]
    ComputeFinalReward -->|No| CloseEnv
    CalcReward --> CloseEnv["Close Environment<br/>(via executor)"]
    
    CloseEnv --> ComputeTrajReward["Compute Trajectory Reward<br/>& MC Returns"]
    ComputeTrajReward --> ReturnResult["Return Result<br/>(based on mode)"]
    
    RaiseError --> End["End"]
    ReturnResult --> End
```

**Sources:** [rllm/engine/agent_execution_engine.py:180-429]()

### Execution Modes

The execution engine supports four output modes [rllm/engine/agent_execution_engine.py:391-429]():

| Mode | Return Type | Use Case |
|------|-------------|----------|
| `"Text"` | `Trajectory` | Default mode, returns full trajectory object |
| `"Token"` | dict | Returns tokenized prompt/response for training |
| `"Conversation"` | list[dict] | Returns chat completion messages |
| `"Step"` | dict | Returns step-by-step prompt/response pairs with metadata |

**Token Mode Output Structure:**
```python
{
    "prompt_tokens": torch.Tensor,      # Initial prompt token IDs
    "response_tokens": torch.Tensor,     # All response token IDs
    "response_masks": torch.Tensor,      # Loss mask (1 for assistant, 0 for user)
    "trajectory_reward": float,
    "idx": int,                          # Environment batch index
    "chat_completions": list[dict],      # Full conversation
    "metrics": {
        "steps": int,
        "reward_time": float,
        "env_time": float,
        "llm_time": float,
        "total_time": float,
        "token_mismatch": float          # 1.0 if trajectory invalid
    }
}
```

**Sources:** [rllm/engine/agent_execution_engine.py:391-429]()

## Step Assembly and Tokenization

### Assembly Process

The `assemble_steps` method [rllm/engine/agent_execution_engine.py:431-492]() transforms step-by-step results into continuous token sequences for training:

```mermaid
graph TB
    Input["Input: List of Steps<br/>{prompt, response, prompt_ids, completion_ids}"] --> InitPrompt["Extract Initial Prompt<br/>initial_prompt_ids = steps[0].prompt_ids"]
    InitPrompt --> InitAccum["accumulated_sequence = initial_prompt_ids"]
    InitAccum --> IterateSteps["Iterate Through Steps"]
    
    IterateSteps --> CheckFirstStep{"i == 0?"}
    CheckFirstStep -->|Yes| FirstStep["Add completion_ids<br/>response_tokens += completion_ids<br/>response_masks += [1] * len(completion_ids)"]
    CheckFirstStep -->|No| CheckPrefix{"current_prompt_ids[:len(accumulated)]<br/>== accumulated_sequence?"}
    
    CheckPrefix -->|No| LogWarning["Log Warning<br/>'trajectory not accumulative'<br/>is_valid_trajectory = False"]
    LogWarning --> BreakLoop["Break Loop"]
    
    CheckPrefix -->|Yes| ExtractNew["new_prompt = current_prompt_ids[len(accumulated):]<br/>Add new_prompt + completion_ids"]
    ExtractNew --> AddTokens["response_tokens += new_prompt + completion<br/>response_masks += [0] * len(new_prompt)<br/>+ [1] * len(completion)"]
    AddTokens --> UpdateAccum["accumulated_sequence = current_prompt + completion"]
    UpdateAccum --> CheckMore{"More Steps?"}
    
    FirstStep --> UpdateAccumFirst["accumulated_sequence += completion_ids"]
    UpdateAccumFirst --> CheckMore
    CheckMore -->|Yes| IterateSteps
    CheckMore -->|No| ConvertTensors
    BreakLoop --> ConvertTensors
    
    ConvertTensors["Convert to Tensors<br/>torch.tensor(*, dtype=torch.long)"] --> CheckFilter{"config.rllm.<br/>filter_token_mismatch?"}
    CheckFilter -->|Yes| ApplyFilter["response_masks *= int(is_valid_trajectory)"]
    CheckFilter -->|No| Return["Return (prompt_tokens, response_tokens,<br/>response_masks, is_valid_trajectory)"]
    ApplyFilter --> Return
```

The assembly process ensures:
1. **Cumulative Validation**: Each step's prompt must start with the accumulated sequence from previous steps
2. **Loss Masking**: Only assistant completion tokens (not user prompts) contribute to the loss
3. **Token Mismatch Detection**: Warns when retokenization causes inconsistencies

**Sources:** [rllm/engine/agent_execution_engine.py:431-492]()

### Example Assembly

For a 2-step trajectory:
```
Step 0:
  prompt_ids:     [1, 2, 3, 4]          # "User: Solve problem"
  completion_ids: [5, 6, 7]             # "Assistant: Let me think..."

Step 1:
  prompt_ids:     [1, 2, 3, 4, 5, 6, 7, 8, 9]  # Previous + "User: Continue"
  completion_ids: [10, 11, 12]                  # "Assistant: The answer is..."
```

**Assembled Result:**
```python
prompt_tokens =    [1, 2, 3, 4]                       # Initial prompt
response_tokens =  [5, 6, 7, 8, 9, 10, 11, 12]        # All subsequent tokens
response_masks =   [1, 1, 1, 0, 0,  1,  1,  1]        # 1 for assistant, 0 for user
```

**Sources:** [rllm/engine/agent_execution_engine.py:431-492]()

## Parallel Execution Architecture

### Trajectory Generator Pattern

The `trajectory_generator` method [rllm/engine/agent_execution_engine.py:505-552]() implements async batch trajectory generation:

```mermaid
graph TB
    Start["Start trajectory_generator"] --> ValidateEnvs["Validate Environments<br/>(BaseEnv, multithread_safe)"]
    ValidateEnvs --> CreateExecutor["Create ThreadPoolExecutor<br/>(max_workers = n_parallel_agents)"]
    CreateExecutor --> CheckVERL{"engine_name<br/>== 'verl'?"}
    CheckVERL -->|Yes| WakeUp["rollout_engine.wake_up()"]
    CheckVERL -->|No| CreateSemaphore
    WakeUp --> CreateSemaphore["Create Semaphore<br/>(n_parallel_agents)"]
    
    CreateSemaphore --> DefineWrapper["Define launch_one_trajectory_task<br/>(with semaphore)"]
    DefineWrapper --> CreateTasks["Create All Task Coroutines<br/>[launch_one_trajectory_task(i)<br/>for i in range(len(envs))]"]
    CreateTasks --> AsyncCompleted["asyncio.as_completed(tasks)"]
    
    AsyncCompleted --> WaitNext["Wait for Next Completion"]
    WaitNext --> YieldResult["Yield Result<br/>Print Progress"]
    YieldResult --> IncrementCount["tasks_completed += 1"]
    IncrementCount --> CheckMoreTasks{"More Tasks?"}
    
    CheckMoreTasks -->|Yes| WaitNext
    CheckMoreTasks -->|No| CheckVERLEnd{"engine_name<br/>== 'verl'?"}
    CheckVERLEnd -->|Yes| Sleep["rollout_engine.sleep()"]
    CheckVERLEnd -->|No| Shutdown
    Sleep --> Shutdown["Shutdown Executor"]
    Shutdown --> End["End"]
```

**Key Design Decisions:**

1. **Semaphore Control** [rllm/engine/agent_execution_engine.py:517](): Limits concurrent trajectories to `n_parallel_agents`
2. **As-Completed Yielding** [rllm/engine/agent_execution_engine.py:540-546](): Results are yielded as soon as available (not in order)
3. **VERL Wake/Sleep** [rllm/engine/agent_execution_engine.py:514-516, 549-550](): Manages vLLM server lifecycle
4. **Error Propagation** [rllm/engine/agent_execution_engine.py:528-533, 546-547](): Exceptions are raised immediately

**Sources:** [rllm/engine/agent_execution_engine.py:505-552]()

### Execute Tasks Pattern

The `execute_tasks` method [rllm/engine/agent_execution_engine.py:554-612]() provides an alternative execution pattern for dynamic task lists:

```mermaid
graph TB
    Start["Start execute_tasks"] --> CreateQueue["Create Task Queue<br/>enumerate(tasks)"]
    CreateQueue --> CreateSem["Create Semaphore<br/>(max_concurrent)"]
    CreateSem --> CreateIndexQueue["Create Index Queue<br/>(maxsize = max_concurrent)"]
    CreateIndexQueue --> InitIndices["Add Indices 0 to max_concurrent-1"]
    
    InitIndices --> DefineWrapper["Define sem_wrapper Coroutine"]
    DefineWrapper --> WrapperStart["sem_wrapper: Acquire Semaphore"]
    WrapperStart --> GetIndex["Get Available Index<br/>from index_queue"]
    GetIndex --> InitEnvAgent["Initialize env[index] and agent[index]<br/>from task dict"]
    InitEnvAgent --> RunTraj["run_agent_trajectory_async(index)"]
    RunTraj --> ReturnIndex["Return Index to Queue"]
    ReturnIndex --> ReturnResult["Return (task_id, trajectory)"]
    
    ReturnResult --> GatherAll["asyncio.gather(*[sem_wrapper(id, task)<br/>for id, task in task_queue])"]
    GatherAll --> BuildDict["Build Dictionary<br/>{task_id: trajectory}"]
    BuildDict --> ReorderResults["Reorder to Match Input<br/>[all_trajectories[i] for i in range(len)]"]
    ReorderResults --> ShutdownExec["Shutdown Executor"]
    ShutdownExec --> End["Return Ordered Trajectories"]
```

**Key Differences from `trajectory_generator`:**

| Feature | `trajectory_generator` | `execute_tasks` |
|---------|------------------------|-----------------|
| Environment Setup | Pre-initialized by caller | Dynamically created from task dict |
| Agent Setup | Pre-initialized by caller | Dynamically created from task dict |
| Result Order | Unordered (as-completed) | Ordered (matches input) |
| Use Case | Pre-allocated agent/env pools | Dynamic task processing |
| Index Management | Fixed mapping | Recycled index pool |

**Sources:** [rllm/engine/agent_execution_engine.py:554-612]()

## Retry and Error Handling

### Retry Wrapper

The `run_agent_trajectory_with_retry` method [rllm/engine/agent_execution_engine.py:494-503]() wraps trajectory execution with retry logic:

```python
async def run_agent_trajectory_with_retry(self, idx, seed=0, mode="Text", **kwargs):
    for _ in range(self.retry_limit):  # default: 3 attempts
        try:
            application_id = str(uuid.uuid4())  # Unique ID per attempt
            return await asyncio.wait_for(
                self.run_agent_trajectory_async(idx, application_id, seed, mode, **kwargs),
                timeout=7200  # 2 hours max per trajectory
            )
        except Exception:
            traceback.print_exc()
            continue
    traceback.print_exc()
    raise Exception(f"Trajectory {idx} cannot complete. Please check the log message")
```

**Sources:** [rllm/engine/agent_execution_engine.py:494-503]()

### Termination Reasons

The engine tracks six termination conditions [rllm/engine/agent_execution_engine.py:186-358]():

| Reason | Condition | Reward Handling |
|--------|-----------|-----------------|
| `PROMPT_TRUNCATION` | Prompt exceeds `max_prompt_length` during step | Stop immediately |
| `ENV_TIMEOUT` | Environment step exceeds `trajectory_timeout` | Set reward to 0 |
| `TRUNCATION` | Response tokens exceed `max_response_length` | Truncate tokens, optionally mask |
| `TIMEOUT` | Total time exceeds `trajectory_timeout` | Keep current reward |
| `MAX_STEPS` | Reached `max_steps` iterations | Keep current reward |
| `ENV_DONE` | Environment returns `done=True` | Normal completion |

**Overlong Filtering:** When `overlong_filter=True` [rllm/engine/agent_execution_engine.py:360-364](), trajectories terminated by `TRUNCATION`, `MAX_STEPS`, or `TIMEOUT` have their `response_masks` set to all zeros, effectively excluding them from gradient computation.

**Sources:** [rllm/engine/agent_execution_engine.py:186-385]()

## Thread Pool Management

### Environment Operations

All blocking environment operations are executed via `ThreadPoolExecutor` [rllm/engine/agent_execution_engine.py:126-127]():

```python
self.executor = ThreadPoolExecutor(max_workers=max_workers)  # default: 64
```

**Operations Delegated to Thread Pool:**

1. **`env.reset()`** [rllm/engine/agent_execution_engine.py:203]()
   ```python
   observation, info = await loop.run_in_executor(self.executor, env.reset)
   ```

2. **`env.step(action)`** [rllm/engine/agent_execution_engine.py:266]()
   ```python
   next_obs, reward, done, info = await asyncio.wait_for(
       loop.run_in_executor(self.executor, env.step, action),
       timeout=(self.trajectory_timeout - total_time)
   )
   ```

3. **`env.compute_final_reward()`** [rllm/engine/agent_execution_engine.py:369]()
   ```python
   reward = await loop.run_in_executor(self.executor, env.compute_final_reward)
   ```

4. **`env.close()`** [rllm/engine/agent_execution_engine.py:373]()
   ```python
   await loop.run_in_executor(self.executor, env.close)
   ```

**Rationale:** Environment operations often involve synchronous I/O (file system, network, subprocess), Docker containers (SWE-Bench), or browser automation (WebArena). The thread pool prevents blocking the async event loop.

**Sources:** [rllm/engine/agent_execution_engine.py:126-127, 203, 266, 369, 373]()

## Rollout Engine Integration

### Engine Dispatch

The execution engine supports three rollout engines [rllm/engine/agent_execution_engine.py:98-124]():

```mermaid
graph TB
    Init["AgentExecutionEngine.__init__"] --> CheckEngine{"engine_name?"}
    
    CheckEngine -->|"openai"| InitOpenAI["OpenAIEngine<br/>API-based inference"]
    CheckEngine -->|"verl"| InitVERL["VerlEngine<br/>vLLM/SGLang via Ray"]
    CheckEngine -->|"tinker"| InitTinker["TinkerEngine<br/>Service-based inference"]
    
    InitOpenAI --> OpenAIArgs["Pass: api_retries, tokenizer,<br/>max_prompt_length, max_response_length,<br/>disable_thinking"]
    InitVERL --> VERLArgs["Pass: config, rollout_manager,<br/>tokenizer, disable_thinking"]
    InitTinker --> TinkerArgs["Pass: rollout_engine_args"]
    
    OpenAIArgs --> Unified["Unified rollout_engine Interface"]
    VERLArgs --> Unified
    TinkerArgs --> Unified
    
    Unified --> GetResponse["get_model_response(prompt, application_id)"]
```

**Sources:** [rllm/engine/agent_execution_engine.py:98-124]()

### Model Response Method

The `get_model_response` method [rllm/engine/agent_execution_engine.py:129-163]() routes inference requests:

```python
async def get_model_response(self, prompt, application_id, **kwargs) -> str:
    sampling_params = self.sampling_params.copy()
    sampling_params.update(kwargs)
    
    if self.engine_name == "openai":
        output = await self.rollout_engine.get_model_response(
            prompt, 
            application_id=application_id, 
            enforce_max_prompt_length=False, 
            **sampling_params
        )
    elif self.engine_name == "verl":
        meta_data = sampling_params.pop("meta_info", {})
        validate = meta_data.get("validate", False)
        output = await self.rollout_engine.get_model_response(
            prompt, 
            application_id=application_id, 
            validate=validate, 
            enforce_max_prompt_length=False, 
            **sampling_params
        )
    elif self.engine_name == "tinker":
        output = await self.rollout_engine.get_model_response(
            prompt, 
            application_id=application_id, 
            enforce_max_prompt_length=False, 
            **sampling_params
        )
    
    return output
```

**Key Parameters:**
- `application_id`: Unique identifier for tracing and debugging
- `enforce_max_prompt_length`: Always set to `False` here; prompt checking happens in trajectory loop
- `validate`: VERL-specific flag for validation mode

**Sources:** [rllm/engine/agent_execution_engine.py:129-163]()

## Configuration and Initialization

### Initialization Flow

```mermaid
graph TB
    Start["Create AgentExecutionEngine"] --> StoreParams["Store Configuration Parameters<br/>(n_parallel_agents, max_steps,<br/>max_response_length, etc.)"]
    StoreParams --> InitLists["Initialize Lists<br/>agents = [None] * n_parallel_agents<br/>envs = [None] * n_parallel_agents"]
    InitLists --> CheckEnvClass{"env_class<br/>provided?"}
    
    CheckEnvClass -->|Yes| AssertMultithread["Assert env_class.is_multithread_safe()"]
    CheckEnvClass -->|No| ParseChat
    AssertMultithread --> ParseChat["Initialize ChatTemplateParser<br/>(if not provided)"]
    
    ParseChat --> CheckEngine{"engine_name?"}
    CheckEngine -->|"openai"| CreateOpenAI["Create OpenAIEngine"]
    CheckEngine -->|"verl"| CreateVERL["Create VerlEngine<br/>(use provided rollout_manager)"]
    CheckEngine -->|"tinker"| CreateTinker["Create TinkerEngine"]
    
    CreateOpenAI --> CreateExecutor["Create ThreadPoolExecutor<br/>(max_workers)"]
    CreateVERL --> CreateExecutor
    CreateTinker --> CreateExecutor
    CreateExecutor --> Ready["Engine Ready"]
```

**Multithread Safety Requirement:** If `env_class` is provided, it must return `True` from `is_multithread_safe()` [rllm/engine/agent_execution_engine.py:87-88](). This ensures environments can be safely used concurrently. Examples:
- `FrozenLakeEnv`: Returns `True` (stateless operations)
- `BrowserGymEnv`: Returns `True` (multiprocessing isolation) [rllm/environments/browsergym/browsergym.py:89-90]()

**Sources:** [rllm/engine/agent_execution_engine.py:27-128]()

### ChatTemplateParser Integration

The engine automatically creates a parser if not provided [rllm/engine/agent_execution_engine.py:90-93]():

```python
if chat_parser is None:
    self.chat_parser = ChatTemplateParser.get_parser(
        self.tokenizer, 
        disable_thinking=self.disable_thinking
    )
else:
    self.chat_parser = chat_parser
```

The parser is used for:
1. Converting messages to tokens [rllm/engine/agent_execution_engine.py:216, 306, 308]()
2. Formatting prompts [rllm/engine/agent_execution_engine.py:234, 250]()

For details on chat template parsing, see [Chat Template Parsers](#2.7).

**Sources:** [rllm/engine/agent_execution_engine.py:90-93, 216, 234, 250, 306, 308]()

## Usage Patterns

### Pattern 1: Pre-Initialized Agents/Environments

Used by VERL backend for batch training [rllm/trainer/verl/train_agent_ppo.py]():

```python
# Create engine
engine = AgentExecutionEngine(
    engine_name="verl",
    rollout_engine=rollout_manager,
    tokenizer=tokenizer,
    n_parallel_agents=128,
    max_steps=5,
    max_response_length=8192,
)

# Pre-initialize agents and environments
agents = [MyAgent() for _ in range(batch_size)]
envs = [MyEnv.from_dict(task) for task in tasks]
engine.update_envs_and_agents(envs, agents)

# Generate trajectories
async for trajectory in engine.trajectory_generator():
    process_trajectory(trajectory)
```

**Sources:** [rllm/engine/agent_execution_engine.py:165-179, 505-552]()

### Pattern 2: Dynamic Task Processing

Used for on-demand trajectory generation:

```python
# Create engine with classes
engine = AgentExecutionEngine(
    engine_name="openai",
    agent_class=MyAgent,
    env_class=MyEnv,
    agent_args={"temperature": 0.7},
    env_args={"timeout": 30},
)

# Process tasks dynamically
tasks = [{"problem": "...", "seed": i} for i in range(100)]
trajectories = await engine.execute_tasks(tasks)
```

**Sources:** [rllm/engine/agent_execution_engine.py:554-612]()

### Pattern 3: Environment Update During Training

For workflows with changing environments:

```python
# Update environments mid-training
new_envs = [MyEnv.from_dict(new_task) for new_task in new_tasks]
new_agents = [agent_class() for _ in new_envs]
engine.update_envs_and_agents(new_envs, new_agents)

# Continue generation
async for trajectory in engine.trajectory_generator():
    yield trajectory
```

**Sources:** [rllm/engine/agent_execution_engine.py:165-178]()

## Metrics and Timing

The engine tracks detailed timing metrics [rllm/engine/agent_execution_engine.py:192-195, 402-414]():

```python
metrics = {
    "steps": len(trajectory.steps),        # Number of agent-env interactions
    "reward_time": reward_time,            # Time computing final reward
    "env_time": env_time,                  # Total time in env.step()
    "llm_time": llm_time,                  # Total time in get_model_response()
    "total_time": total_time,              # Wall-clock time for trajectory
    "token_mismatch": 0.0 or 1.0          # Whether assembly failed
}
```

**Timing Breakdown:**
- `llm_time`: Sum of all `get_model_response` calls [rllm/engine/agent_execution_engine.py:242-247]()
- `env_time`: Sum of all `env.step` calls [rllm/engine/agent_execution_engine.py:263-280]()
- `reward_time`: Single `compute_final_reward` call [rllm/engine/agent_execution_engine.py:368-371]()
- `total_time`: Used for timeout checking [rllm/engine/agent_execution_engine.py:341-346]()

**Sources:** [rllm/engine/agent_execution_engine.py:192-195, 242-247, 263-280, 341-346, 368-371, 402-414]()

---

# Page: Workflow Engine

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)

</details>



The Workflow Engine (`AgentWorkflowEngine`) orchestrates the execution of multi-agent workflows during RL training. It manages a pool of workflow instances for parallel task processing, handles retries based on termination reasons, and transforms episode results into the `DataProto` format required by the training pipeline. This engine is the primary execution layer for workflow-based training, as opposed to direct agent-environment interactions ([2.2](#2.2)) or SDK-based execution ([2.4](#2.4)).

**Sources:** [rllm/engine/agent_workflow_engine.py:1-516]()

---

## Architecture Overview

The Workflow Engine sits between the training backends and the rollout engines, managing the full lifecycle of workflow execution from task initialization to result transformation:

```mermaid
graph TB
    subgraph "Training Backend Layer"
        VerlTrainer["AgentWorkflowPPOTrainer"]
        TinkerTrainer["TinkerWorkflowTrainer"]
        FireworksTrainer["FireworksAgentWorkflowPPOTrainer"]
    end
    
    subgraph "Workflow Engine"
        Engine["AgentWorkflowEngine"]
        Queue["workflow_queue<br/>(asyncio.Queue)"]
        Executor["ThreadPoolExecutor<br/>(max_workers=n_parallel_tasks)"]
        
        Engine --> Queue
        Engine --> Executor
    end
    
    subgraph "Workflow Pool"
        W1["Workflow Instance 1"]
        W2["Workflow Instance 2"]
        WN["Workflow Instance N"]
        
        Queue --> W1
        Queue --> W2
        Queue --> WN
    end
    
    subgraph "Rollout Layer"
        RolloutEngine["RolloutEngine<br/>(VerlEngine/OpenAIEngine)"]
        ChatParser["ChatTemplateParser"]
    end
    
    subgraph "Result Processing"
        Episodes["Episodes<br/>(trajectories + metadata)"]
        DataProto["DataProto<br/>(tensors + non_tensors)"]
    end
    
    VerlTrainer -->|"initialize"| Engine
    TinkerTrainer -->|"initialize"| Engine
    FireworksTrainer -->|"initialize"| Engine
    
    W1 -->|"uses"| RolloutEngine
    W2 -->|"uses"| RolloutEngine
    WN -->|"uses"| RolloutEngine
    
    RolloutEngine --> ChatParser
    
    W1 -->|"returns"| Episodes
    W2 -->|"returns"| Episodes
    WN -->|"returns"| Episodes
    
    Engine -->|"transform_results_for_verl"| DataProto
    Episodes --> DataProto
```

**Sources:** [rllm/engine/agent_workflow_engine.py:24-58](), [rllm/trainer/verl/agent_workflow_trainer.py:115-123]()

---

## Initialization and Configuration

### Engine Initialization

The `AgentWorkflowEngine` is initialized with configuration parameters that control parallelism, retry behavior, and result processing:

```mermaid
graph LR
    subgraph "Initialization Parameters"
        P1["workflow_cls<br/>(type[Workflow])"]
        P2["workflow_args<br/>(dict)"]
        P3["rollout_engine<br/>(RolloutEngine)"]
        P4["config<br/>(training config)"]
        P5["n_parallel_tasks<br/>(int, default: 128)"]
        P6["retry_limit<br/>(int, default: 3)"]
        P7["episode_logger<br/>(EpisodeLogger)"]
    end
    
    subgraph "AgentWorkflowEngine State"
        S1["workflow_queue<br/>(asyncio.Queue)"]
        S2["executor<br/>(ThreadPoolExecutor)"]
        S3["current_step<br/>(int)"]
        S4["current_mode<br/>(train/val)"]
    end
    
    P1 --> S1
    P2 --> S1
    P3 --> S1
    P5 --> S1
    P5 --> S2
    P7 --> S3
    P7 --> S4
```

**Key Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `workflow_cls` | `type[Workflow]` | Required | Workflow class to instantiate for each task |
| `workflow_args` | `dict` | `{}` | Arguments passed to workflow instances |
| `rollout_engine` | `RolloutEngine` | Required | Engine for LLM inference (VerlEngine, OpenAIEngine, etc.) |
| `n_parallel_tasks` | `int` | 128 | Number of parallel workflow instances in the pool |
| `retry_limit` | `int` | 3 | Maximum retry attempts for failed tasks |
| `raise_on_error` | `bool` | `True` | Whether to raise exceptions on permanent failures |
| `episode_logger` | `EpisodeLogger` | `None` | Optional logger for saving episodes to disk |

**Sources:** [rllm/engine/agent_workflow_engine.py:24-58](), [rllm/trainer/config/agent_ppo_trainer.yaml:33-44]()

### Workflow Pool Initialization

The workflow pool is created lazily on first use via `initialize_pool()`:

```mermaid
sequenceDiagram
    participant Trainer
    participant Engine as AgentWorkflowEngine
    participant Queue as workflow_queue
    participant Workflow as Workflow Instance
    
    Trainer->>Engine: execute_tasks(tasks)
    Engine->>Engine: initialize_pool()
    
    Note over Engine: Check if pool exists
    alt Pool not initialized
        Engine->>Queue: Create asyncio.Queue(maxsize=n_parallel_tasks)
        loop For i in range(n_parallel_tasks)
            Engine->>Workflow: __init__(rollout_engine, executor, **workflow_args)
            Workflow->>Workflow: is_multithread_safe() check
            Engine->>Queue: put_nowait(workflow)
        end
    end
    
    Note over Engine,Queue: Pool ready for task execution
```

**Thread Safety Requirement:** All workflows must implement `is_multithread_safe()` and return `True`, ensuring that workflow instances can be safely reused across multiple tasks in parallel.

**Sources:** [rllm/engine/agent_workflow_engine.py:71-84]()

---

## Task Execution Pipeline

### Execute Tasks Flow

The `execute_tasks()` method orchestrates parallel task execution with automatic retry logic:

```mermaid
graph TB
    Start["execute_tasks(tasks, task_ids)"] --> InitPool["initialize_pool()"]
    InitPool --> GenTaskStates["Generate task_states dict<br/>defaultdict with episode tracking"]
    GenTaskStates --> CreateFutures["Create futures for all tasks<br/>process_task_with_retry()"]
    
    CreateFutures --> Loop["asyncio.as_completed loop"]
    
    Loop --> GetResult["await future"]
    GetResult --> StoreEpisode["Store episode in task_states"]
    StoreEpisode --> UpdateProgress["pbar.update(1)"]
    UpdateProgress --> CheckMore{More futures?}
    
    CheckMore -->|Yes| Loop
    CheckMore -->|No| SortResults["Sort results by task_states['idx']"]
    
    SortResults --> LogEpisodes{episode_logger exists?}
    LogEpisodes -->|Yes| Log["log_episodes_batch(results, step, mode, epoch)"]
    LogEpisodes -->|No| Return["return results"]
    Log --> Return
```

**Task State Tracking:** Each unique `task_id` maintains its own state dictionary:

```python
{
    "idx": int,              # Original task order (for sorting)
    "task": dict,            # Task specification
    "episodes": list,        # Completed episodes
    "completed": int,        # Number of completed rollouts
    "total_rollouts": int,   # Total rollouts initiated
    "is_complete": bool      # Whether all rollouts finished
}
```

**Sources:** [rllm/engine/agent_workflow_engine.py:132-188]()

### Retry Logic and Termination Handling

The `process_task_with_retry()` method implements sophisticated retry logic based on termination reasons:

```mermaid
graph TB
    Start["process_task_with_retry(task, task_id, rollout_idx)"] --> GetWorkflow["await workflow_queue.get()"]
    GetWorkflow --> RetryLoop["for retry_attempt in range(1, retry_limit + 1)"]
    
    RetryLoop --> RunWorkflow["episode = await workflow.run_with_termination_handling(task, uid)"]
    RunWorkflow --> DisplayRewards["Print rewards for all trajectories"]
    
    DisplayRewards --> CheckTermination{termination_reason == ERROR?}
    
    CheckTermination -->|No| Success["Return (task_id, rollout_idx, episode)"]
    CheckTermination -->|Yes| PrintError["Print error traceback if available"]
    
    PrintError --> CheckRetries{retry_attempt < retry_limit?}
    CheckRetries -->|Yes| PrintRetry["Print retry message"]
    PrintRetry --> RetryLoop
    
    CheckRetries -->|No| CheckRaise{raise_on_error?}
    CheckRaise -->|Yes| RaiseException["raise Exception('Failed after N attempts')"]
    CheckRaise -->|No| PrintFail["Print permanent failure message"]
    
    PrintFail --> ReturnFailed["Return (task_id, rollout_idx, episode)"]
    RaiseException --> ReturnFailed
    Success --> Finally["finally: await workflow_queue.put(workflow)"]
    ReturnFailed --> Finally
```

**Termination Reasons:**

| Reason | Retry? | Description |
|--------|--------|-------------|
| `SUCCESS` | No | Workflow completed successfully |
| `ENV_DONE` | No | Environment reached terminal state |
| `MAX_TURNS_EXCEEDED` | No | Agent exceeded max turn limit |
| `MAX_RESPONSE_LENGTH_EXCEEDED` | No | Response exceeded length limit |
| `MAX_PROMPT_LENGTH_EXCEEDED` | No | Prompt exceeded length limit |
| `TIMEOUT` | No | Execution exceeded time limit |
| `ERROR` | **Yes** | Caught exception during execution |
| `UNKNOWN` | No | Unspecified termination |

**Sources:** [rllm/engine/agent_workflow_engine.py:86-130](), [rllm/workflows/workflow.py]()

---

## Result Transformation for Training

### Episode to DataProto Conversion

The `transform_results_for_verl()` method converts workflow episodes into the `DataProto` format required by the training pipeline:

```mermaid
graph TB
    Start["transform_results_for_verl(episodes, task_ids)"] --> InitLists["Initialize result lists<br/>(prompts, responses, rewards, etc.)"]
    
    InitLists --> EpisodeLoop["for episode in episodes"]
    
    EpisodeLoop --> ValidateEpisode{episode is None<br/>or no valid trajectories?}
    ValidateEpisode -->|Yes| DropEpisode["Set repeat_counts[i] = 0"]
    ValidateEpisode -->|No| TrajectoryLoop["for trajectory in episode.trajectories"]
    
    TrajectoryLoop --> CheckSteps{len(trajectory.steps) > 0?}
    CheckSteps -->|No| SkipTrajectory["Log warning and skip"]
    CheckSteps -->|Yes| CheckStepwise{stepwise_advantage.enable?}
    
    CheckStepwise -->|No| SingleStep["Process as single step<br/>Use last chat_completions<br/>or ModelOutput"]
    CheckStepwise -->|Yes| MultiStep["for step in trajectory.steps<br/>Process each step individually"]
    
    SingleStep --> Tokenize1["Tokenize with chat_parser<br/>tokenize_and_mask() or<br/>tokenize_and_mask_cumulative()"]
    MultiStep --> Tokenize2["Tokenize with chat_parser<br/>tokenize_and_mask()"]
    
    Tokenize1 --> AppendData["Append to result lists<br/>(prompts, responses, masks, rewards)"]
    Tokenize2 --> AppendData
    
    AppendData --> NextItem{More trajectories/episodes?}
    NextItem -->|Yes| TrajectoryLoop
    NextItem -->|No| Padding["Pad sequences to max lengths<br/>max_prompt_length<br/>max_response_length"]
    
    Padding --> CreateTensors["Create input_ids, attention_mask,<br/>position_ids, response_mask"]
    CreateTensors --> PlaceRewards["Place rewards at last token<br/>of each response"]
    
    PlaceRewards --> CompactFilter{compact_filtering.enable?}
    CompactFilter -->|Yes| MarkInvalid["Mark invalid samples based on<br/>termination_reason"]
    CompactFilter -->|No| CreateDataProto
    
    MarkInvalid --> CreateDataProto["DataProto.from_dict(tensors, non_tensors, meta_info)"]
    CreateDataProto --> Return["return DataProto"]
    
    DropEpisode --> NextItem
    SkipTrajectory --> NextItem
```

**Sources:** [rllm/engine/agent_workflow_engine.py:218-474]()

### Tensor Construction

The transformation pipeline creates the following tensor structure:

| Tensor | Shape | Description |
|--------|-------|-------------|
| `input_ids` | `(N, max_prompt_length + max_response_length)` | Concatenated prompt and response tokens |
| `attention_mask` | `(N, max_prompt_length + max_response_length)` | Binary mask for valid tokens |
| `position_ids` | `(N, max_prompt_length + max_response_length)` | Position indices (handles multi-modal) |
| `prompts` | `(N, max_prompt_length)` | Left-padded prompt tokens |
| `responses` | `(N, max_response_length)` | Right-padded response tokens |
| `response_mask` | `(N, max_response_length)` | Binary mask for loss computation |
| `traj_rewards` | `(N, max_response_length)` | Trajectory-level rewards (at last token) |
| `step_rewards` | `(N, max_response_length)` | Step-level rewards (at last token) |
| `rollout_log_probs` | `(N, max_response_length)` | Log probabilities from rollout (optional) |

**Non-Tensor Metadata:**

| Field | Type | Description |
|-------|------|-------------|
| `episode_ids` | `np.ndarray` | Unique identifier for each rollout |
| `trajectory_ids` | `np.ndarray` | Unique identifier for each trajectory (format: `{task_id}_{name}`) |
| `step_ids` | `np.ndarray` | Unique identifier for each step (format: `{trajectory_id}_step{idx}`) |
| `batch_ids` | `np.ndarray` | Unique identifier for the batch |
| `step_nums` | `np.ndarray` | Number of steps in each trajectory |
| `is_correct` | `np.ndarray` | Boolean correctness flag from episode |
| `termination_reasons` | `np.ndarray` | Termination reason enum values |
| `is_valid` | `np.ndarray` | Mask for compact filtering |
| `is_last_step` | `np.ndarray` | Boolean flag for last step in trajectory |
| `is_pad_step` | `np.ndarray` | Boolean flag for padding steps |
| `chat_completions` | `np.ndarray(dtype=object)` | Raw chat completion messages (for distillation) |
| `multi_modal_inputs` | `np.ndarray(dtype=object)` | Multi-modal inputs dict (optional) |

**Sources:** [rllm/engine/agent_workflow_engine.py:232-474]()

### Tokenization Modes

The engine supports three tokenization strategies based on trajectory structure:

```mermaid
graph TB
    Start{Trajectory structure?} --> CheckStepwise{stepwise_advantage.enable?}
    
    CheckStepwise -->|No| CheckMultiStep{len(steps) > 1?}
    
    CheckMultiStep -->|Yes| Cumulative["tokenize_and_mask_cumulative()<br/>Combines all steps into single sequence<br/>Masks only assistant responses"]
    CheckMultiStep -->|No| CheckModelOutput{isinstance(step.model_output, ModelOutput)?}
    
    CheckModelOutput -->|Yes| DirectTokens["Use pre-tokenized prompt_ids<br/>and completion_ids from ModelOutput"]
    CheckModelOutput -->|No| SingleTurn["tokenize_and_mask()<br/>Tokenize last assistant message only"]
    
    CheckStepwise -->|Yes| StepwiseTokenize["tokenize_and_mask()<br/>Process each step independently<br/>Each gets own reward"]
    
    Cumulative --> Output["prompt_ids, response_ids, response_mask"]
    DirectTokens --> Output
    SingleTurn --> Output
    StepwiseTokenize --> Output
```

**Cumulative Tokenization:** For multi-step trajectories without stepwise advantages, the parser concatenates all messages and creates a single prompt-response pair. This preserves conversational context while treating the entire trajectory as one training sample.

**Sources:** [rllm/engine/agent_workflow_engine.py:274-348](), [rllm/parser/chat_template_parser.py:119-169]()

---

## Integration with Training Pipeline

### Verl Backend Integration

The `execute_tasks_verl()` method provides seamless integration with the Verl training backend:

```mermaid
sequenceDiagram
    participant Trainer as AgentWorkflowPPOTrainer
    participant Engine as AgentWorkflowEngine
    participant Rollout as VerlEngine
    participant Workflow as Workflow Instances
    
    Trainer->>Engine: execute_tasks_verl(batch: DataProto)
    Engine->>Rollout: wake_up()
    Note over Rollout: Wake up all vLLM replicas
    
    Engine->>Engine: Extract tasks and task_ids from batch
    Engine->>Engine: Check batch.meta_info['validate']
    
    alt Validation mode
        Engine->>Rollout: Set rollout_engine.validate = True
        Engine->>Engine: Set current_mode = 'val'
    else Training mode
        Engine->>Engine: Set current_mode = 'train'
    end
    
    Engine->>Workflow: execute_tasks(tasks, task_ids)
    Note over Workflow: Parallel workflow execution with retries
    Workflow-->>Engine: results (list[Episode])
    
    Engine->>Engine: transform_results_for_verl(results, task_ids)
    Engine->>Rollout: sleep()
    Note over Rollout: Sleep all vLLM replicas
    
    Engine->>Engine: Reset current_mode = 'train'
    Engine-->>Trainer: DataProto with transformed results
```

**Key Integration Points:**

1. **Task Extraction:** Extracts task specifications from `batch.non_tensor_batch["extra_info"]` and task IDs from `batch.non_tensor_batch["task_ids"]`
2. **Validation Mode:** Checks `batch.meta_info.get("validate", False)` to determine if episodes should be run in validation mode
3. **Episode Logging:** Automatically logs episodes if `episode_logger` is configured
4. **Result Transformation:** Converts episodes to `DataProto` format maintaining alignment with original task order

**Sources:** [rllm/engine/agent_workflow_engine.py:190-216](), [rllm/trainer/verl/agent_workflow_trainer.py:518]()

### Episode Logging

The engine supports automatic episode logging for analysis and debugging:

```mermaid
graph LR
    subgraph "Logging Configuration"
        Config["trainer.log_episodes: true<br/>trainer.episode_log_dir: logs/project/experiment"]
    end
    
    subgraph "Logging Flow"
        SetStep["engine.set_training_step(step, mode, epoch)"]
        Execute["execute_tasks()"]
        Episodes["results: list[Episode]"]
        Logger["episode_logger.log_episodes_batch(results, step, mode, epoch)"]
    end
    
    subgraph "Output Structure"
        Dir["logs/project/experiment/episodes/"]
        TrainFiles["train_step_{step}_epoch_{epoch}.jsonl"]
        ValFiles["val_step_{step}_epoch_{epoch}.jsonl"]
    end
    
    Config --> SetStep
    SetStep --> Execute
    Execute --> Episodes
    Episodes --> Logger
    Logger --> Dir
    Dir --> TrainFiles
    Dir --> ValFiles
```

**Episode Log Format:** Each line is a JSON object containing the full episode structure including trajectories, steps, rewards, and metadata.

**Sources:** [rllm/engine/agent_workflow_engine.py:59-69](), [rllm/engine/agent_workflow_engine.py:177-186](), [rllm/trainer/verl/agent_workflow_trainer.py:109-113]()

---

## Stepwise Advantage Processing

### Broadcast Mode

In broadcast mode, the engine computes advantages only for terminal steps, then broadcasts them to intermediate steps:

```mermaid
graph TB
    Start["transform_results_for_verl()"] --> ProcessAll["Process all trajectories<br/>Create full DataProto"]
    
    ProcessAll --> MarkSteps["Mark is_last_step = True<br/>for final step of each trajectory"]
    
    MarkSteps --> Return["Return DataProto with:<br/>- All steps<br/>- step_nums (for grouping)<br/>- is_last_step (for splitting)"]
    
    Return --> TrainerReceive["Trainer receives DataProto"]
    TrainerReceive --> Split["Split into last_steps and non_last_steps<br/>based on is_last_step"]
    
    Split --> ComputeAdv["compute_advantage(last_steps)<br/>Only on terminal steps"]
    ComputeAdv --> Broadcast["_stepwise_advantage_broadcast()<br/>Copy advantages to intermediate steps"]
    
    Broadcast --> Merge["DataProto.concat([last_steps, non_last_steps])"]
```

**Advantage Broadcasting:** The trainer uses `_stepwise_advantage_broadcast()` to copy computed advantages from terminal steps to all intermediate steps of the same trajectory, based on `trajectory_ids` alignment.

**Sources:** [rllm/engine/agent_workflow_engine.py:349-361](), [rllm/trainer/verl/agent_workflow_trainer.py:356-380]()

### Per-Step Mode

In per-step mode, each step receives its own advantage based on step-level rewards:

```mermaid
graph TB
    Start["transform_results_for_verl()"] --> ProcessSteps["Process each step independently<br/>Each step is separate sample"]
    
    ProcessSteps --> StepRewards["Assign step_rewards to each step<br/>From trajectory.steps[i].reward"]
    
    StepRewards --> StepIDs["Generate unique step_ids<br/>{trajectory_id}_step{idx}"]
    
    StepIDs --> Return["Return DataProto with:<br/>- Each step as separate entry<br/>- step_rewards for advantage computation"]
    
    Return --> TrainerReceive["Trainer receives DataProto"]
    TrainerReceive --> UseStepRewards["Set token_level_rewards = step_rewards"]
    
    UseStepRewards --> UseStepIDs["Set uid = step_ids"]
    UseStepIDs --> ComputeAdv["compute_advantage(batch)<br/>Per-step advantages"]
```

**Per-Step Advantages:** Each step is treated as an independent training sample with its own reward and advantage. This is suitable for workflows where intermediate steps have meaningful sub-goals.

**Sources:** [rllm/engine/agent_workflow_engine.py:318-348](), [rllm/trainer/verl/agent_workflow_trainer.py:337-338]()

---

## Compact Filtering

The engine implements compact filtering to mask out samples with specific termination reasons before training:

```mermaid
graph LR
    subgraph "Configuration"
        Config["rllm.compact_filtering:<br/>- enable: true<br/>- mask_max_prompt_length_exceeded: true<br/>- mask_max_response_length_exceeded: true<br/>- mask_env_done: false<br/>- mask_max_turns_exceeded: true<br/>- mask_timeout: true<br/>- mask_unknown: false<br/>- mask_error: true"]
    end
    
    subgraph "Filtering Logic"
        Check["for each sample:<br/>if termination_reason matches<br/>any enabled mask"]
        Mark["is_valid[i] = False"]
    end
    
    subgraph "Training Pipeline"
        DataProto["DataProto with is_valid field"]
        Filter["Filter out invalid samples<br/>before advantage computation"]
        Train["Only train on valid samples"]
    end
    
    Config --> Check
    Check --> Mark
    Mark --> DataProto
    DataProto --> Filter
    Filter --> Train
```

**Use Case:** Compact filtering removes samples that terminated abnormally (e.g., timeout, length exceeded) before they reach the advantage computation stage. This prevents the model from learning from incomplete or truncated trajectories.

**Important:** Unlike rejection sampling (which drops entire tasks), compact filtering operates at the step/trajectory level after initial processing.

**Sources:** [rllm/engine/agent_workflow_engine.py:427-434](), [rllm/trainer/verl/agent_workflow_trainer.py:383-385]()

---

## Multi-Modal Support

The engine handles multi-modal inputs (e.g., images) throughout the transformation pipeline:

```mermaid
graph TB
    Start["Process ModelOutput<br/>with multi_modal_inputs"] --> ExtractInputs["Extract multi_modal_inputs dict<br/>from step.model_output"]
    
    ExtractInputs --> StoreList["Append to multi_modal_inputs_list"]
    
    StoreList --> CheckNonEmpty{Any non-None multi_modal_inputs?}
    
    CheckNonEmpty -->|Yes| AddToNonTensors["non_tensors['multi_modal_inputs'] =<br/>np.array(multi_modal_inputs_list, dtype=object)"]
    CheckNonEmpty -->|No| Skip["No multi_modal_inputs field"]
    
    AddToNonTensors --> PositionIDs["_handle_multimodal_position_ids()<br/>Compute position_ids for Qwen2VL"]
    
    PositionIDs --> Return["Return DataProto with<br/>multi_modal_inputs metadata"]
```

**Multi-Modal Position IDs:** For Qwen2VL models, the engine computes specialized position IDs that account for image tokens using `get_rope_index()` from the Verl library. This is critical for models that use rotary position embeddings (RoPE) with vision-language inputs.

**Sources:** [rllm/engine/agent_workflow_engine.py:300](), [rllm/engine/agent_workflow_engine.py:331](), [rllm/engine/agent_workflow_engine.py:393-409](), [rllm/engine/agent_workflow_engine.py:476-509]()

---

## Configuration Reference

### YAML Configuration

The Workflow Engine is configured through the `rllm.workflow` section of the training config:

```yaml
rllm:
  workflow:
    use_workflow: true                    # Enable workflow-based training
    name: solver_judge_workflow           # Workflow class name (for registry lookup)
    workflow_args:                        # Arguments passed to workflow instances
      timeout: 1e6                        # Per-workflow timeout in seconds
      gamma: 0.0                          # Discount factor (0.0 = no discounting)
      reward_bonus_coeff: 0.0             # Reward shaping coefficient
    n_parallel_tasks: 256                 # Size of workflow pool
    retry_limit: 3                        # Maximum retry attempts per task
    
  stepwise_advantage:
    enable: false                         # Enable step-level advantage computation
    mode: broadcast                       # [broadcast, per_step]
    normalize_by_steps: false             # Normalize advantages by number of steps
    
  compact_filtering:
    enable: false                         # Enable compact filtering
    mask_max_prompt_length_exceeded: true
    mask_max_response_length_exceeded: true
    mask_env_done: false
    mask_max_turns_exceeded: true
    mask_timeout: true
    mask_unknown: false
    mask_error: true

trainer:
  log_episodes: false                     # Enable episode logging
  episode_log_dir: logs/${trainer.project_name}/${trainer.experiment_name}
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:32-62](), [rllm/trainer/config/agent_ppo_trainer.yaml:92-93]()

### Thread Safety Requirements

All workflow classes used with the engine must be thread-safe:

```python
class MyWorkflow(Workflow):
    def is_multithread_safe(self) -> bool:
        """Return True if this workflow can be safely reused across threads.
        
        Workflows must not maintain mutable state that could cause race conditions
        when the same instance processes multiple tasks in parallel.
        """
        return True  # Must return True for use with AgentWorkflowEngine
```

The engine validates thread safety during pool initialization and raises an assertion error if any workflow returns `False`.

**Sources:** [rllm/engine/agent_workflow_engine.py:83]()

---

# Page: SDK Engine

# SDK Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/engine/agent_sdk_engine.py](rllm/engine/agent_sdk_engine.py)
- [rllm/trainer/agent_sft_trainer.py](rllm/trainer/agent_sft_trainer.py)
- [rllm/trainer/verl/agent_ppo_trainer_pipeline.py](rllm/trainer/verl/agent_ppo_trainer_pipeline.py)
- [rllm/trainer/verl/agent_sdk_trainer.py](rllm/trainer/verl/agent_sdk_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer_fireworks.py](rllm/trainer/verl/agent_workflow_trainer_fireworks.py)
- [rllm/trainer/verl/sft_dataset.py](rllm/trainer/verl/sft_dataset.py)
- [rllm/trainer/verl/train_agent_ppo_pipeline.py](rllm/trainer/verl/train_agent_ppo_pipeline.py)
- [rllm/trainer/verl/train_workflow_pipeline.py](rllm/trainer/verl/train_workflow_pipeline.py)

</details>



## Purpose and Scope

The SDK Engine (`AgentSdkEngine`) enables function-based agent workflows where users define custom Python functions that make arbitrary LLM calls. Unlike agent-environment or workflow patterns that use predefined structures, the SDK Engine provides maximum flexibility by allowing users to write freeform agent logic while automatically capturing execution traces for reinforcement learning training.

For agent-environment interaction patterns, see [Agent Execution Engine](#2.2). For structured multi-agent workflows, see [Workflow Engine](#2.3). For the overall system architecture, see [System Design and Data Flow](#2.1).

---

## Architecture Overview

The SDK Engine orchestrates the execution of user-defined agent functions across multiple tasks, collects detailed execution traces via an instrumented LLM proxy, and transforms results into training-ready format. The system operates in an event loop with asynchronous task execution and trace persistence.

**Architecture: SDK Engine in RLLM System**

```mermaid
graph TB
    subgraph "Training Loop"
        Trainer["AgentSdkTrainer<br/>(agent_sdk_trainer.py)"]
        Batch["DataProto Batch<br/>(from DataLoader)"]
    end
    
    subgraph "SDK Engine Core"
        SdkEngine["AgentSdkEngine<br/>(agent_sdk_engine.py)"]
        Executor["ThreadPoolExecutor<br/>(max_workers=n_parallel_tasks)"]
        Semaphore["asyncio.Semaphore<br/>(concurrency control)"]
    end
    
    subgraph "User Code"
        AgentFunc["agent_run_func<br/>(user-defined function)"]
        Wrapped["wrapped_agent_run_func<br/>(with session context)"]
    end
    
    subgraph "LLM Infrastructure"
        Proxy["VerlProxyManager<br/>(LiteLLM proxy)"]
        vLLMServers["vLLM HTTP Servers<br/>(instrumented)"]
        RolloutEngine["VerlEngine<br/>(rollout_manager)"]
    end
    
    subgraph "Trace Persistence"
        Store["SqliteTraceStore<br/>(db_path from config)"]
        SessionCtx["Session Context<br/>(session_name tracking)"]
    end
    
    subgraph "Output Processing"
        Episodes["Episode objects<br/>(trajectories + rewards)"]
        DataProto["DataProto<br/>(training tensors)"]
    end
    
    Trainer -->|"execute_tasks_verl(batch)"| SdkEngine
    SdkEngine -->|"initialize_pool()"| Executor
    SdkEngine -->|"process_task_with_retry"| Semaphore
    Semaphore -->|"execute with limit"| Wrapped
    Wrapped -->|"calls"| AgentFunc
    AgentFunc -->|"LLM requests"| Proxy
    Proxy -->|"routes to"| vLLMServers
    vLLMServers -->|"responses + traces"| Proxy
    Proxy -->|"persist traces"| Store
    SdkEngine -->|"flush_traces()"| Proxy
    SdkEngine -->|"get_by_session_uid"| Store
    Store -->|"Trace objects"| SdkEngine
    SdkEngine -->|"group_steps, trace_to_step"| Episodes
    Episodes -->|"transform_results_for_verl"| DataProto
    DataProto -->|"return"| Trainer
    
    SessionCtx -.->|"wraps"| Wrapped
    SessionCtx -.->|"tracks session_name"| Store
```

**Sources:** [rllm/engine/agent_sdk_engine.py:1-718](), [rllm/trainer/verl/agent_sdk_trainer.py:38-165]()

---

## AgentSdkEngine Class

The `AgentSdkEngine` class is the central component for executing SDK-based workflows. It manages task execution, trace collection, and result transformation.

### Initialization

[rllm/engine/agent_sdk_engine.py:37-86]()

```python
class AgentSdkEngine:
    def __init__(
        self, 
        agent_run_func: Callable,
        rollout_engine: RolloutEngine,
        config=None,
        n_parallel_tasks: int = 128,
        retry_limit: int = 3,
        raise_on_error: bool = True,
        proxy_config: dict | None = None,
        tracer: Optional["TracerProtocol"] = None,
        **kwargs
    )
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `agent_run_func` | `Callable` | User-defined function to execute for each task |
| `rollout_engine` | `RolloutEngine` | LLM inference engine (VerlEngine supported) |
| `config` | Config object | Training configuration (required for VERL integration) |
| `n_parallel_tasks` | `int` | Maximum parallel workflow instances (default: 128) |
| `retry_limit` | `int` | Maximum retry attempts per failed task (default: 3) |
| `raise_on_error` | `bool` | Raise exception on permanent failures (default: True) |
| `proxy_config` | `dict` | LiteLLM proxy configuration (see below) |
| `tracer` | `TracerProtocol` | Optional tracer for logging |

### Proxy Configuration

The `proxy_config` dictionary configures the LiteLLM proxy for trace collection:

| Key | Type | Purpose |
|-----|------|---------|
| `model_name` | `str` | Model name to expose (required for VERL) |
| `proxy_host` | `str` | Proxy bind address (default: "127.0.0.1") |
| `proxy_port` | `int` | Proxy port (default: 4000) |
| `mode` | `str` | "external" (manual start) or "subprocess" (auto-start) |
| `admin_token` | `str` | Admin API token (default: "my-shared-secret") |
| `db_path` | `str` | SQLite DB path (subprocess mode only) |
| `project` | `str` | Project name for traces (subprocess mode only) |
| `add_logprobs` | `bool` | Include logprobs in traces (for distillation) |

**Sources:** [rllm/engine/agent_sdk_engine.py:37-86]()

---

## Function-Based Workflows

Users define custom agent logic as a Python function (`agent_run_func`) that receives task data and returns either a reward value or a list of `TrajectoryView` objects.

### Function Signature

```python
def agent_run_func(
    metadata: dict,  # Contains session_name, task
    **task_data      # Task-specific fields (problem, data_source, etc.)
) -> Union[
    float,                           # Single reward value
    List[TrajectoryView],           # Multiple trajectories with rewards
    Tuple[float, dict],             # Reward + metrics
    Tuple[List[TrajectoryView], dict]  # Trajectories + metrics
]
```

### Metadata and Session Names

The `metadata` dict contains:
- `session_name`: Format `"{task_id}:{rollout_idx}:{attempt_idx}"` for unique identification
- `task`: Full task specification dict

Session names enable trace collection and linking traces back to specific task attempts. [rllm/engine/agent_sdk_engine.py:166-184]()

### Return Value Formats

| Return Type | Interpretation | Use Case |
|-------------|----------------|----------|
| `float` | Single trajectory reward | Simple workflows with one solution path |
| `List[TrajectoryView]` | Multiple trajectories with per-trajectory rewards | Multi-agent workflows (e.g., Solver-Judge) |
| `Tuple[float, dict]` | Reward + custom metrics | Single trajectory with logging |
| `Tuple[List[TrajectoryView], dict]` | Trajectories + custom metrics | Multi-agent with logging |

### Session Context Wrapping

The engine wraps `agent_run_func` with session context to enable automatic trace collection:

[rllm/engine/agent_sdk_engine.py:82]()

```python
self.wrapped_agent_run_func = wrap_with_session_context(
    self.agent_run_func, 
    tracer_service_name="agent-sdk-worker"
)
```

This wrapping:
1. Creates a unique session UID for each execution
2. Propagates session context to all LLM calls within the function
3. Enables trace retrieval by session UID after execution

**Sources:** [rllm/engine/agent_sdk_engine.py:166-231](), [rllm/sdk/session/base.py]() (referenced)

---

## Trace Collection System

The SDK Engine uses a sophisticated trace collection system to capture all LLM interactions during agent execution, enabling offline analysis and training data construction.

**Trace Collection Pipeline**

```mermaid
graph LR
    subgraph "Execution Phase"
        Task["Task Execution<br/>session_name assigned"]
        AgentFunc["agent_run_func<br/>makes LLM calls"]
        LiteLLM["LiteLLM Proxy<br/>(proxy_host:proxy_port)"]
        vLLM["vLLM Servers<br/>(instrumented)"]
    end
    
    subgraph "Trace Capture"
        Instrument["vLLM Instrumentation<br/>(response_logprobs added)"]
        ProxyLog["Proxy Trace Logger<br/>(async queue)"]
    end
    
    subgraph "Persistence"
        FlushSignal["flush_tracer()<br/>(timeout=60s)"]
        SQLite["SqliteTraceStore<br/>(config.rllm.sdk.store.path)"]
    end
    
    subgraph "Retrieval"
        SessionUID["session_uid<br/>(from execution)"]
        GetTraces["get_by_session_uid()<br/>(since=rollout_start_time)"]
        TraceObjs["Trace objects<br/>(id, data, session_name)"]
    end
    
    Task --> AgentFunc
    AgentFunc --> LiteLLM
    LiteLLM --> vLLM
    vLLM --> Instrument
    Instrument --> ProxyLog
    ProxyLog --> FlushSignal
    FlushSignal --> SQLite
    SessionUID --> GetTraces
    GetTraces --> SQLite
    SQLite --> TraceObjs
```

### VerlProxyManager Setup

The `VerlProxyManager` intercepts LLM calls and collects traces. Setup occurs in `_setup_verl_proxy`:

[rllm/engine/agent_sdk_engine.py:87-153]()

**Key steps:**

1. **Create VerlProxyManager** with server addresses from rollout engine
2. **Build proxy configuration** mapping vLLM servers to proxy routes
3. **Start proxy** in subprocess or external mode
4. **Enable sync storage** when using OpenTelemetry sessions (required for consistency)

### Subprocess vs External Mode

| Mode | When to Use | Lifecycle |
|------|-------------|-----------|
| `subprocess` | Automated setup, single node | Proxy starts/stops with engine |
| `external` | Manual control, distributed setup | User manages proxy lifecycle |

In subprocess mode, the proxy automatically starts with `--sync-tracer` flag when `SESSION_BACKEND == "opentelemetry"` to ensure trace persistence completes before session reads. [rllm/engine/agent_sdk_engine.py:106-147]()

### vLLM Instrumentation

The VERL backend patches vLLM servers to add response logprobs:

[rllm/trainer/verl/agent_sdk_trainer.py:86-131]()

```python
@ray.remote(num_cpus=1)
class InstrumentedvLLMHttpServer(vLLMHttpServerBase):
    def __init__(self, *args, **kwargs):
        # Import and apply instrumentation
        success = vllm_instrumentation.instrument_vllm(add_response_logprobs=True)
        super().__init__(*args, **kwargs)
```

This instrumentation:
- Adds `logprobs` field to vLLM responses
- Enables distillation mode training (student matches teacher logprobs)
- Patches are applied in each Ray worker process

**Sources:** [rllm/engine/agent_sdk_engine.py:87-153](), [rllm/trainer/verl/agent_sdk_trainer.py:80-165]()

---

## Session Management and Synchronization

The SDK Engine uses sessions to track and retrieve traces for specific task executions. Session management is critical for correctly associating LLM calls with task attempts.

### Session Naming Convention

[rllm/engine/agent_sdk_engine.py:166-184]()

Format: `"{task_id}:{rollout_idx}:{attempt_idx}"`

- `task_id`: Unique identifier for the task (UUID)
- `rollout_idx`: Rollout index for this task (0-based)
- `attempt_idx`: Retry attempt number (1-based)

Example: `"abc123-def-456:0:1"` = task abc123-def-456, first rollout, first attempt

### Session Context Propagation

When `wrapped_agent_run_func` executes, it:

1. Creates session metadata with `session_name`
2. Generates unique `session_uid` (UUID)
3. Propagates context to all nested LLM calls
4. Returns `(output, session_uid)` tuple

[rllm/engine/agent_sdk_engine.py:171-178]()

### OpenTelemetry Synchronization

When using `SESSION_BACKEND == "opentelemetry"`, synchronous storage mode is required:

[rllm/engine/agent_sdk_engine.py:106-111]()

```python
requires_sync_storage = SESSION_BACKEND == "opentelemetry"

if requires_sync_storage and proxy_mode == "external":
    logger.warning("OpenTelemetry-based sessions require synchronous storage mode...")
```

**Why synchronization matters:**
- Without sync mode: Traces may not be persisted when `get_by_session_uid` is called
- With sync mode: `flush_tracer()` blocks until all traces are written to SQLite
- Critical for correctness in distributed settings

### Trace Flushing

After all tasks complete, the engine flushes traces to storage:

[rllm/engine/agent_sdk_engine.py:401-425]()

```python
async def flush_traces(self, timeout: float = 30.0) -> bool:
    """Flush all traces to storage via LiteLLM proxy."""
    success = await self.proxy_manager.flush_tracer(timeout=timeout)
    return success
```

Flush timing in execution pipeline: [rllm/engine/agent_sdk_engine.py:286-288]()

**Sources:** [rllm/engine/agent_sdk_engine.py:166-184](), [rllm/engine/agent_sdk_engine.py:401-425](), [rllm/sdk/session/]() (referenced)

---

## Task Execution Pipeline

The SDK Engine executes tasks asynchronously with retry logic, trace collection, and episode assembly.

**Task Execution Flow**

```mermaid
graph TB
    subgraph "Input"
        Tasks["List[dict]<br/>(task specifications)"]
        TaskIDs["List[str]<br/>(UUIDs generated if None)"]
    end
    
    subgraph "Concurrent Execution"
        Semaphore["asyncio.Semaphore<br/>(limit=n_parallel_tasks)"]
        ProcessTask["process_task_with_retry<br/>(task, task_id, rollout_idx)"]
        ExecuteFunc["_execute_with_exception_handling<br/>(wrapped_agent_run_func)"]
        RetryLoop["Retry Loop<br/>(1 to retry_limit)"]
    end
    
    subgraph "Result Collection"
        Outputs["outputs dict<br/>{session_name: (output, metrics)}"]
        SessionUIDs["session_uids set<br/>(for trace retrieval)"]
        RolloutNames["rollout_session_names set<br/>(for filtering)"]
    end
    
    subgraph "Trace Assembly"
        FlushTraces["flush_traces<br/>(timeout=60s)"]
        GetTraces["store.get_by_session_uid<br/>(since=rollout_start_time)"]
        GroupSteps["group_steps<br/>(by=groupby_key, name_key=traj_name_key)"]
        BuildEpisodes["Build Episode objects<br/>(trajectories + rewards + metrics)"]
    end
    
    subgraph "Output"
        Episodes["List[Episode]<br/>(sorted by task idx)"]
    end
    
    Tasks --> ProcessTask
    TaskIDs --> ProcessTask
    ProcessTask --> Semaphore
    Semaphore --> ExecuteFunc
    ExecuteFunc --> RetryLoop
    RetryLoop -->|"success"| Outputs
    RetryLoop -->|"failure"| ExecuteFunc
    Outputs --> SessionUIDs
    Outputs --> RolloutNames
    SessionUIDs --> FlushTraces
    FlushTraces --> GetTraces
    GetTraces --> GroupSteps
    GroupSteps --> BuildEpisodes
    RolloutNames --> BuildEpisodes
    BuildEpisodes --> Episodes
```

### Process Task with Retry

[rllm/engine/agent_sdk_engine.py:186-231]()

For each task:
1. Acquire semaphore (blocks if `n_parallel_tasks` reached)
2. Format session name: `f"{task_id}:{rollout_idx}:{attempt_idx}"`
3. Execute `wrapped_agent_run_func` with task data
4. On failure: retry up to `retry_limit` times
5. On success: return `(task_id, rollout_idx, attempt_idx, output, session_uid)`

### Execute Tasks Main Loop

[rllm/engine/agent_sdk_engine.py:233-378]()

**Timing sequence:**

1. **Capture start time** (`rollout_start_time`) before launching any tasks
2. **Launch all tasks** concurrently with `asyncio.as_completed`
3. **Collect outputs** as tasks complete (progress bar updates)
4. **Flush traces** to storage (blocks until persisted)
5. **Retrieve traces** by session UIDs (filtered by `since=rollout_start_time`)
6. **Group traces** into trajectories using `group_steps`
7. **Build episodes** with rewards and metrics

### Trace to Episode Transformation

[rllm/engine/agent_sdk_engine.py:290-377]()

For each session name:

1. **Filter traces** by `session_name` in trace metadata
2. **Convert traces to steps** using `trace_to_step()`
3. **Group steps** by `groupby_key` (e.g., "trajectory_id") to form trajectories
4. **Assign rewards**:
   - If output is `float`: all trajectories get same reward
   - If output is `List[TrajectoryView]`: use per-trajectory rewards from user
5. **Collect metrics**: response lengths, prompt lengths, step counts, flush status
6. **Create Episode** object with trajectories, correctness flag, metrics

### Metrics Collected

[rllm/engine/agent_sdk_engine.py:353-369]()

| Metric | Type | Description |
|--------|------|-------------|
| `retry_attempt` | int | Which retry attempt succeeded |
| `empty` | int | 1 if no steps collected, 0 otherwise |
| `flush_success` | int | 1 if trace flush succeeded |
| `num_trajectories` | int | Number of trajectories in episode |
| `steps_collected` | int | Total steps collected from traces |
| `steps_used` | int | Steps actually used (after filtering) |
| `mean_response_len` | float | Average response token count |
| `max_response_len` | int | Maximum response token count |
| `min_response_len` | int | Minimum response token count |
| `max_prompt_len` | int | Maximum prompt token count |
| `min_prompt_len` | int | Minimum prompt token count |
| `collect_sqlite_time` | float | Time to retrieve traces from SQLite |
| `flush_time` | float | Time to flush traces to storage |

**Sources:** [rllm/engine/agent_sdk_engine.py:186-399](), [rllm/sdk/data_process.py]() (referenced)

---

## Result Transformation for Training

The SDK Engine transforms Episodes into VERL's `DataProto` format, which contains tokenized prompts, responses, rewards, and metadata tensors.

**Transformation Pipeline**

```mermaid
graph TB
    subgraph "Input"
        Episodes["List[Episode]<br/>(from execute_tasks)"]
        TaskIDs["task_ids array<br/>(original batch order)"]
    end
    
    subgraph "Extraction Phase"
        ExtractSteps["Extract Steps<br/>(from episode.trajectories)"]
        ValidateSteps["Validate Steps<br/>(skip overlong prompts)"]
    end
    
    subgraph "Tokenization Phase"
        PromptIDs["prompt_ids<br/>(from model_output)"]
        ResponseIDs["completion_ids<br/>(from model_output)"]
        RolloutLogprobs["logprobs<br/>(from model_output)"]
        Rewards["step_rewards, traj_rewards<br/>(from trajectory)"]
    end
    
    subgraph "Tensor Construction"
        PadPrompts["Pad Prompts<br/>(left pad to max_prompt_length)"]
        PadResponses["Pad Responses<br/>(right pad to max_response_length)"]
        BuildInputIDs["input_ids = concat[prompts, responses]"]
        BuildMasks["attention_mask, position_ids, response_mask"]
        PlaceRewards["Place rewards at last token<br/>(traj_rewards_batch, step_rewards_batch)"]
    end
    
    subgraph "Metadata"
        EpisodeIDs["episode_ids<br/>(task_id:rollout:attempt)"]
        TrajectoryIDs["trajectory_ids<br/>(task_id_traj_name)"]
        StepIDs["step_ids<br/>(task_id_traj_name_stepN)"]
        Termination["termination_reasons<br/>(TerminationReason enum)"]
        RepeatCounts["repeat_counts<br/>(steps per episode)"]
    end
    
    subgraph "Filtering"
        CompactFilter["Compact Filtering<br/>(mask termination reasons)"]
        IsValid["is_valid array<br/>(True/False per step)"]
    end
    
    subgraph "Output"
        DataProto["DataProto<br/>(tensors + non_tensors + meta_info)"]
    end
    
    Episodes --> ExtractSteps
    ExtractSteps --> ValidateSteps
    ValidateSteps --> PromptIDs
    ValidateSteps --> ResponseIDs
    ValidateSteps --> RolloutLogprobs
    ValidateSteps --> Rewards
    
    PromptIDs --> PadPrompts
    ResponseIDs --> PadResponses
    PadPrompts --> BuildInputIDs
    PadResponses --> BuildInputIDs
    BuildInputIDs --> BuildMasks
    Rewards --> PlaceRewards
    
    EpisodeIDs --> DataProto
    TrajectoryIDs --> DataProto
    StepIDs --> DataProto
    Termination --> CompactFilter
    CompactFilter --> IsValid
    IsValid --> DataProto
    RepeatCounts --> DataProto
    
    BuildInputIDs --> DataProto
    BuildMasks --> DataProto
    PlaceRewards --> DataProto
    RolloutLogprobs --> DataProto
```

### Transform Results for VERL

[rllm/engine/agent_sdk_engine.py:459-707]()

The `transform_results_for_verl` method performs the following transformations:

#### 1. Episode Filtering

[rllm/engine/agent_sdk_engine.py:490-504]()

Episodes are dropped if:
- `episode is None` (failed task after retries)
- All trajectories have zero steps (early termination)

Dropped episodes get `repeat_counts = 0`, removing them from the batch.

#### 2. Step Extraction and Validation

[rllm/engine/agent_sdk_engine.py:506-589]()

For each trajectory:
- Extract steps with `ModelOutput` objects
- **Skip steps with overlong prompts** (> `max_prompt_length`) to avoid OOD data
  - During rollout, model saw full prompt
  - Truncating would create train/inference mismatch
  - Log warning and continue to next step

#### 3. Tokenization

[rllm/engine/agent_sdk_engine.py:554-571]()

Extract from `ModelOutput`:
- `prompt_ids`: Tokenized prompt
- `completion_ids`: Tokenized response
- `logprobs`: Per-token log probabilities (if available)

Create response mask (all ones) for training loss computation.

#### 4. Padding and Concatenation

[rllm/engine/agent_sdk_engine.py:604-633]()

**Prompts** (left-padded):
```python
prompts_batch = pad_sequence(
    [torch.flip(i, dims=[0]) for i in prompts],  # flip for left padding
    padding_value=tokenizer.pad_token_id
).flip(dims=[1])
prompts_batch = prompts_batch[:, -max_prompt_length:]  # truncate
```

**Responses** (right-padded):
```python
response_batch = pad_sequence(
    responses,
    padding_value=tokenizer.pad_token_id
)
response_batch = response_batch[:, :max_response_length]  # truncate
```

**Input IDs**:
```python
input_ids = torch.concat([prompts_batch, response_batch], dim=1)
```

#### 5. Attention Mask and Position IDs

[rllm/engine/agent_sdk_engine.py:624-633]()

```python
# Prompt mask (left-padded)
prompt_pos = torch.arange(max_prompt_length).unsqueeze(0)
prompt_mask = prompt_pos >= (max_prompt_length - prompt_lengths.unsqueeze(1))

# Response mask (right-padded)
resp_pos = torch.arange(max_response_length).unsqueeze(0)
response_mask = resp_pos < response_lengths.unsqueeze(1)

# Combined attention mask
attention_mask = torch.cat([prompt_mask, response_mask], dim=1).long()

# Position IDs (cumulative, zeroed at padding)
position_ids = (torch.cumsum(attention_mask, dim=1) - 1) * attention_mask
```

#### 6. Reward Placement

[rllm/engine/agent_sdk_engine.py:651-659]()

Rewards are placed at the **last token** of each response:

```python
traj_rewards_batch = torch.zeros_like(response_batch, dtype=torch.float32)
step_rewards_batch = torch.zeros_like(response_batch, dtype=torch.float32)

for i, (traj_reward, step_reward) in enumerate(zip(traj_rewards, step_rewards)):
    resp_len = response_lengths[i]
    if resp_len > 0 and resp_len <= traj_rewards_batch.shape[1]:
        traj_rewards_batch[i, resp_len - 1] = traj_reward
        step_rewards_batch[i, resp_len - 1] = step_reward
```

- `traj_rewards`: Final trajectory reward (used for non-stepwise advantage)
- `step_rewards`: Per-step reward (used for stepwise advantage mode)

#### 7. Compact Filtering

[rllm/engine/agent_sdk_engine.py:661-668]()

Based on `config.rllm.compact_filtering`, mark steps as invalid if they terminated for specific reasons:

```python
is_valid = [True] * len(episode_ids)
if cf.enable:
    for i in range(len(episode_ids)):
        if (cf.mask_max_prompt_length_exceeded and termination_reason == MAX_PROMPT_LENGTH_EXCEEDED) or
           (cf.mask_max_response_length_exceeded and termination_reason == MAX_RESPONSE_LENGTH_EXCEEDED) or
           # ... other conditions
            is_valid[i] = False
```

Invalid steps are removed from training after advantage computation.

#### 8. DataProto Construction

[rllm/engine/agent_sdk_engine.py:684-707]()

**Tensors dict:**
```python
{
    "input_ids": input_ids,
    "attention_mask": attention_mask,
    "position_ids": position_ids,
    "prompts": prompts_batch,
    "responses": response_batch,
    "response_mask": traj_mask,
    "traj_rewards": traj_rewards_batch,
    "step_rewards": step_rewards_batch,
    "rollout_log_probs": rollout_logprobs_batch  # if available
}
```

**Non-tensors dict:**
```python
{
    "episode_ids": np.array(episode_ids),        # Format: "task_id:rollout_idx:retry_attempt"
    "trajectory_ids": np.array(trajectory_ids),  # Format: "task_id_trajectory_name"
    "step_ids": np.array(step_ids),             # Format: "task_id_trajectory_name_step{idx}"
    "batch_ids": np.array([uuid] * len(...)),   # Unique per batch
    "step_nums": np.array(step_nums),           # Steps per trajectory
    "is_correct": np.array(is_correct),         # Boolean per step
    "termination_reasons": np.array([...]),     # TerminationReason.value
    "metrics": np.array(metrics),               # Episode metrics
    "is_valid": np.array(is_valid),             # Compact filtering flags
    "is_last_step": np.array(is_last_step),     # Stepwise advantage flags
    "is_pad_step": np.array([False] * ...)      # Padding indicators
}
```

**Meta info:**
```python
{
    "repeat_counts": repeat_counts  # Steps per original task
}
```

**Sources:** [rllm/engine/agent_sdk_engine.py:459-707]()

---

## Integration with VERL Backend

The SDK Engine integrates with the VERL training backend through the `AgentSdkTrainer` class, which orchestrates the complete training loop including trajectory generation, advantage computation, and model updates.

### vLLM Server Instrumentation

[rllm/trainer/verl/agent_sdk_trainer.py:80-133]()

The VERL backend patches vLLM HTTP servers to add instrumentation:

```python
@ray.remote(num_cpus=1)
class InstrumentedvLLMHttpServer(vLLMHttpServerBase):
    def __init__(self, *args, **kwargs):
        # Import vllm_instrumentation module in Ray worker
        # ... module loading code ...
        success = vllm_instrumentation.instrument_vllm(add_response_logprobs=True)
        super().__init__(*args, **kwargs)
```

**Monkey-patching vLLMReplica:**
```python
_original_vllm_replica_init = vLLMReplica.__init__

def patched_vllm_replica_init(self, *args, **kwargs):
    _original_vllm_replica_init(self, *args, **kwargs)
    self.server_class = InstrumentedvLLMHttpServer
```

This ensures all vLLM replicas in the distributed system are instrumented.

### Training Loop Integration

[rllm/trainer/verl/agent_sdk_trainer.py:167-538]()

**Key integration points:**

1. **Execute tasks from batch:**
   ```python
   final_gen_batch_output = self.generate_trajectories(batch=new_batch, timing_raw=timing_raw)
   ```
   Calls `agent_execution_engine.execute_tasks_verl(batch)` which returns DataProto.

2. **Rejection sampling:**
   Filter tasks where all rollouts succeeded or all failed (no learning signal).

3. **Compute old log probs:**
   Recompute log probabilities with current actor model for PPO.

4. **Compute reference log probs:**
   Compute log probabilities with reference policy for KL penalty.

5. **Compute advantages:**
   Use stepwise or broadcast mode based on configuration.

6. **Update models:**
   Update critic and actor with PPO objectives.

### Execute Tasks VERL

[rllm/engine/agent_sdk_engine.py:427-457]()

```python
async def execute_tasks_verl(self, batch: "DataProto", **kwargs) -> "DataProto":
    # Wake up rollout engine (start vLLM servers)
    await self.rollout_engine.wake_up()
    
    # Extract tasks and task_ids from batch
    tasks = batch.non_tensor_batch["extra_info"].tolist()
    task_ids = batch.non_tensor_batch["task_ids"].tolist()
    
    # Execute workflows and collect episodes
    episodes = await self.execute_tasks(tasks, task_ids, **kwargs)
    
    # Sleep rollout engine (stop vLLM servers)
    await self.rollout_engine.sleep()
    
    # Transform episodes to DataProto
    return self.transform_results_for_verl(episodes, task_ids)
```

This method is called from the trainer's `generate_trajectories` method during each training step.

### Rollout Correction (Distillation Mode)

[rllm/trainer/verl/agent_sdk_trainer.py:336-368]()

When `rollout_log_probs` are available (from instrumented vLLM), the trainer can compute importance sampling weights:

```python
if "rollout_log_probs" in batch.batch.keys():
    rollout_old_log_probs = batch.batch["rollout_log_probs"]
    actor_old_log_probs = batch.batch["old_log_probs"]
    
    # Compute probability differences
    rollout_probs = torch.exp(rollout_old_log_probs)
    actor_probs = torch.exp(actor_old_log_probs)
    rollout_probs_diff = torch.abs(rollout_probs - actor_probs)
    
    # Compute IS weights if configured
    if rollout_corr_config is not None:
        batch, is_metrics = compute_rollout_correction_and_add_to_batch(
            batch=batch,
            rollout_corr_config=rollout_corr_config,
        )
```

This enables distillation-style training where the student model learns from a more capable teacher model's trajectory distribution.

**Sources:** [rllm/trainer/verl/agent_sdk_trainer.py:44-611](), [rllm/engine/agent_sdk_engine.py:427-457]()

---

## Usage Example

Here's a minimal example of defining an SDK-based workflow:

```python
from rllm.sdk.protocol import TrajectoryView, StepView

def my_agent_run_func(metadata, problem: str, data_source: str, **kwargs):
    """Custom agent function that makes LLM calls and returns reward."""
    session_name = metadata["session_name"]
    
    # Example: Simple problem-solving workflow
    # The LLM client will automatically use the proxy endpoint
    # and traces will be collected automatically
    
    # Make LLM call (traces automatically collected)
    response = llm_client.chat.completions.create(
        model="your-model",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": problem}
        ]
    )
    
    solution = response.choices[0].message.content
    
    # Evaluate solution (simplified)
    is_correct = evaluate_solution(solution, kwargs.get("ground_truth"))
    reward = 1.0 if is_correct else 0.0
    
    # Return reward (engine will group traces into trajectories)
    return reward

# Or return explicit trajectories with custom grouping
def multi_agent_run_func(metadata, problem: str, **kwargs):
    """Multi-agent workflow with explicit trajectory definitions."""
    # ... agent execution code ...
    
    # Define trajectories explicitly
    trajectories = [
        TrajectoryView(
            name="solver",
            steps=[step1, step2, ...],
            reward=solver_reward
        ),
        TrajectoryView(
            name="judge",
            steps=[judge_step],
            reward=final_reward
        )
    ]
    
    # Return trajectories + optional metrics
    metrics = {"num_attempts": 3, "judge_confidence": 0.95}
    return trajectories, metrics
```

**Configuration example:**

```yaml
rllm:
  sdk:
    proxy:
      host: "127.0.0.1"
      port: 4000
      mode: "subprocess"  # or "external"
      admin_token: "my-secret-token"
    store:
      path: "/tmp/traces.db"
    processing:
      groupby_key: "trajectory_id"
      traj_name_key: "trajectory_name"
  workflow:
    n_parallel_tasks: 128
    retry_limit: 3
```

**Sources:** [rllm/engine/agent_sdk_engine.py:37-718]()

---

## Summary

The SDK Engine provides a flexible framework for function-based agent workflows with automatic trace collection:

| Component | Purpose |
|-----------|---------|
| `AgentSdkEngine` | Orchestrates task execution and trace collection |
| `VerlProxyManager` | LiteLLM proxy for intercepting LLM calls |
| `SqliteTraceStore` | Persistent storage for execution traces |
| `wrap_with_session_context` | Session tracking for trace retrieval |
| `transform_results_for_verl` | Episode to DataProto transformation |

**Key advantages:**
- Maximum flexibility: Write agent logic as Python functions
- Automatic trace collection: No manual logging required
- Retry logic: Automatic retry on failures
- Distributed execution: Supports parallel task processing
- Training integration: Seamless transformation to VERL format

**When to use SDK Engine vs other patterns:**
- Use SDK Engine when you need custom control flow or complex multi-agent interactions
- Use Agent Execution Engine for simple agent-environment loops
- Use Workflow Engine for structured, predefined multi-agent workflows

**Sources:** [rllm/engine/agent_sdk_engine.py:1-718](), [rllm/trainer/verl/agent_sdk_trainer.py:1-611]()

---

# Page: Agent Trainer

# Agent Trainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Purpose and Scope

The `AgentTrainer` class provides a unified, high-level API for training reinforcement learning agents with large language models. It abstracts away the complexity of different training backends and execution patterns, allowing users to train agents by simply specifying their workflow or agent/environment classes along with a configuration.

This page covers the `AgentTrainer` initialization, configuration, and backend selection logic. For details on specific execution patterns, see:
- Direct agent-environment interaction: [Agent Execution Engine](#2.2)
- Workflow-based execution: [Workflow Engine](#2.4)
- Distributed training infrastructure: [Verl Backend](#3.1)
- Simplified training: [Tinker Backend](#3.2)
- Cloud API training: [Fireworks Backend](#3.3)

**Sources:** [rllm/trainer/agent_trainer.py:1-179]()

---

## Initialization Patterns

The `AgentTrainer` class supports three distinct initialization patterns, each corresponding to a different execution engine:

### Pattern 1: Workflow-Based Training

```python
trainer = AgentTrainer(
    workflow_class=SolverJudgeWorkflow,
    workflow_args={'agent_cls': MyAgent, 'env_cls': MyEnv},
    config=config,
    train_dataset=dataset,
    backend='verl'
)
```

Used when training requires orchestrating multiple sub-agents or complex multi-step reasoning. The workflow class handles task decomposition and trajectory assembly. Maps to `AgentWorkflowPPOTrainer` or `AgentSdkTrainer` internally.

### Pattern 2: Agent + Environment Training

```python
trainer = AgentTrainer(
    agent_class=FrozenLakeAgent,
    env_class=FrozenLakeEnv,
    agent_args={'max_steps': 5},
    env_args={'size': 8},
    config=config,
    backend='verl'
)
```

Used for direct agent-environment interaction where the agent takes single-step actions. The execution engine manages concurrent trajectory generation. Maps to `AgentPPOTrainer` internally.

### Pattern 3: SDK-Based Training

```python
def my_agent_workflow(task):
    # Custom workflow logic
    response = client.chat.completions.create(...)
    return reward

trainer = AgentTrainer(
    agent_run_func=my_agent_workflow,
    config=config,
    backend='verl'
)
```

Used when users want to define arbitrary workflows with LLM calls that get automatically traced and converted to training data. Maps to `AgentSdkTrainer` internally.

**Sources:** [rllm/trainer/agent_trainer.py:19-91]()

---

## Backend Selection Logic

```mermaid
graph TD
    AgentTrainer["AgentTrainer.__init__()"]
    ValidateBackend["Validate backend in<br/>['verl', 'fireworks', 'tinker']"]
    CheckFireworks{"backend == 'fireworks'?"}
    ValidateFireworks["Validate workflow_class<br/>exists (no agent/env)"]
    CheckWorkflowConflict{"workflow_class &&<br/>agent/env params?"}
    ErrorConflict["Raise ValueError:<br/>Cannot mix workflow<br/>with agent/env"]
    StoreParams["Store all parameters:<br/>workflow, agent, env,<br/>config, datasets"]
    
    AgentTrainer --> ValidateBackend
    ValidateBackend --> CheckFireworks
    CheckFireworks -->|Yes| ValidateFireworks
    CheckFireworks -->|No| CheckWorkflowConflict
    ValidateFireworks --> CheckWorkflowConflict
    CheckWorkflowConflict -->|Yes| ErrorConflict
    CheckWorkflowConflict -->|No| StoreParams
    
    Train["trainer.train()"]
    SelectBackend{"self.backend"}
    VerlBackend["_train_verl()"]
    TinkerBackend["_train_tinker()"]
    FireworksBackend["_train_fireworks()"]
    
    Train --> SelectBackend
    SelectBackend -->|'verl'| VerlBackend
    SelectBackend -->|'tinker'| TinkerBackend
    SelectBackend -->|'fireworks'| FireworksBackend
```

The initialization validates:
1. **Backend support**: Only `'verl'`, `'fireworks'`, or `'tinker'` are allowed
2. **Fireworks constraints**: Requires `workflow_class`; rejects `agent_class`/`env_class`
3. **Parameter conflicts**: Cannot specify both `workflow_class` and `agent_class`/`env_class` in workflow mode

**Sources:** [rllm/trainer/agent_trainer.py:50-71]()

---

## Configuration System

### Configuration Structure

The `AgentTrainer` accepts configuration in two forms:

1. **Dictionary with dot notation**:
```python
config = {"data.train_batch_size": 8, "trainer.total_epochs": 5}
```

2. **List of key-value strings**:
```python
config = ["data.train_batch_size=8", "trainer.total_epochs=5"]
```

These overrides are applied to the base configuration loaded from Hydra YAML files.

### Dataset Integration

When datasets are provided, they are automatically integrated into the configuration:

```python
trainer = AgentTrainer(
    workflow_class=MyWorkflow,
    train_dataset=Dataset(TrainDataset.TACO),
    val_dataset=Dataset(TestDataset.TACO_TEST),
    config=config
)
# Automatically sets:
# config.data.train_files = train_dataset.get_verl_data_path()
# config.data.val_files = val_dataset.get_verl_data_path()
```

**Sources:** [rllm/trainer/agent_trainer.py:27-91]()

---

## Backend Delegation

### Verl Backend Delegation

```mermaid
graph LR
    TrainVerl["_train_verl()"]
    InitRay{"Ray initialized?"}
    RayInit["ray.init() with<br/>ppo_ray_runtime_env"]
    CreateTaskRunner["TaskRunner.remote()"]
    RunRemote["ray.get(runner.run.remote())"]
    
    TrainVerl --> InitRay
    InitRay -->|No| RayInit
    InitRay -->|Yes| CreateTaskRunner
    RayInit --> CreateTaskRunner
    CreateTaskRunner --> RunRemote
    
    TaskRunnerRun["TaskRunner.run()"]
    SelectTrainer{"Execution pattern"}
    AgentPPO["AgentPPOTrainer<br/>(agent + env)"]
    WorkflowPPO["AgentWorkflowPPOTrainer<br/>(workflow)"]
    SdkPPO["AgentSdkTrainer<br/>(agent_run_func)"]
    
    RunRemote --> TaskRunnerRun
    TaskRunnerRun --> SelectTrainer
    SelectTrainer -->|"agent_class<br/>+ env_class"| AgentPPO
    SelectTrainer -->|workflow_class| WorkflowPPO
    SelectTrainer -->|agent_run_func| SdkPPO
```

The Verl backend:
1. Initializes Ray with PPO-specific runtime environment if not already initialized
2. Creates a remote `TaskRunner` actor to orchestrate training across nodes
3. The `TaskRunner.run()` method selects the appropriate trainer based on provided parameters:
   - `AgentPPOTrainer` for direct agent-environment interaction
   - `AgentWorkflowPPOTrainer` for workflow-based training
   - `AgentSdkTrainer` for SDK-based workflows with custom `agent_run_func`

**Sources:** [rllm/trainer/agent_trainer.py:124-154](), [rllm/trainer/verl/train_agent_ppo.py]()

### Tinker Backend Delegation

```mermaid
graph TD
    TrainTinker["_train_tinker()"]
    CheckWorkflow{"workflow_class<br/>provided?"}
    TinkerWorkflow["TinkerWorkflowTrainer"]
    TinkerAgent["TinkerAgentTrainer"]
    FitAgent["trainer.fit_agent()"]
    
    TrainTinker --> CheckWorkflow
    CheckWorkflow -->|Yes| TinkerWorkflow
    CheckWorkflow -->|No| TinkerAgent
    TinkerWorkflow --> FitAgent
    TinkerAgent --> FitAgent
```

The Tinker backend provides simplified single-process training:
- No Ray cluster required
- Python 3.11+ for asyncio event loop improvements
- LoRA training via Tinker service client
- Maps to `TinkerWorkflowTrainer` or `TinkerAgentTrainer` based on initialization pattern

**Sources:** [rllm/trainer/agent_trainer.py:100-122]()

### Fireworks Backend Delegation

```mermaid
graph TD
    TrainFireworks["_train_fireworks()"]
    InitRay{"Ray initialized?"}
    RayInitFW["ray.init() with<br/>fireworks runtime env"]
    CreateRunner["PipelineTaskRunner.remote()"]
    RunRemote["ray.get(runner.run.remote())"]
    FireworksTrainer["FireworksAgentWorkflowPPOTrainer"]
    
    TrainFireworks --> InitRay
    InitRay -->|No| RayInitFW
    InitRay -->|Yes| CreateRunner
    RayInitFW --> CreateRunner
    CreateRunner --> RunRemote
    RunRemote --> FireworksTrainer
```

The Fireworks backend:
- Only supports workflow-based training (no direct agent/env)
- Uses Fireworks cloud API for model inference (no local GPU for rollouts)
- Still uses local GPUs for policy gradient updates via FSDP
- Maps to `FireworksAgentWorkflowPPOTrainer` internally

**Sources:** [rllm/trainer/agent_trainer.py:156-178](), [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:1-42]()

---

## Training Loop Orchestration

### Ray TaskRunner Pattern

The Verl and Fireworks backends use a Ray remote actor pattern to coordinate distributed training:

```mermaid
sequenceDiagram
    participant User
    participant AgentTrainer
    participant Ray
    participant TaskRunner
    participant Trainer as Specific Trainer<br/>(AgentPPO/Workflow/Sdk)
    
    User->>AgentTrainer: trainer.train()
    AgentTrainer->>Ray: ray.init(runtime_env)
    AgentTrainer->>Ray: TaskRunner.remote()
    Ray-->>AgentTrainer: remote actor handle
    AgentTrainer->>TaskRunner: runner.run.remote(config, ...)
    
    TaskRunner->>TaskRunner: Load tokenizer
    TaskRunner->>TaskRunner: Create worker groups
    TaskRunner->>TaskRunner: Initialize datasets
    TaskRunner->>TaskRunner: Load reward functions
    TaskRunner->>Trainer: Initialize specific trainer
    TaskRunner->>Trainer: trainer.init_workers()
    TaskRunner->>Trainer: trainer.fit_agent()
    
    loop For each epoch
        Trainer->>Trainer: Load batch
        Trainer->>Trainer: Generate trajectories
        Trainer->>Trainer: Compute advantages
        Trainer->>Trainer: Update policy
        Trainer->>Trainer: Validate periodically
        Trainer->>Trainer: Save checkpoints
    end
    
    Trainer-->>TaskRunner: Training complete
    TaskRunner-->>AgentTrainer: Result
    AgentTrainer-->>User: Return
```

**Key aspects of the TaskRunner pattern:**

| Component | Responsibility |
|-----------|----------------|
| `AgentTrainer` | High-level API, backend selection, Ray initialization |
| `TaskRunner` (Ray actor) | Environment setup: tokenizer, datasets, reward functions, resource pools |
| Specific Trainer | Training loop: trajectory generation, advantage computation, policy updates |
| Worker Groups | Distributed computation: actor training, rollout generation, critic updates |

The `TaskRunner` runs on a dedicated CPU node (`@ray.remote(num_cpus=1)`) to avoid interference with GPU-intensive training workers. This separation ensures the driver process can efficiently orchestrate workers without competing for GPU resources.

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:52-191](), [rllm/trainer/verl/train_workflow_pipeline.py:52-191]()

---

## Parameter Validation Rules

The `AgentTrainer` enforces strict validation to prevent conflicting configurations:

| Validation Rule | Rationale |
|-----------------|-----------|
| Backend must be `'verl'`, `'tinker'`, or `'fireworks'` | Only three backends are currently supported |
| Fireworks backend requires `workflow_class` | Fireworks only supports workflow-based training, no direct agent/env |
| Fireworks backend rejects `agent_class`/`env_class` | Incompatible with workflow-only constraint |
| Fireworks backend rejects `agent_args`/`env_args` | Use `workflow_args` instead for agent/env configuration |
| Cannot mix `workflow_class` with `agent_class` in workflow mode | Workflow args should contain agent/env classes |
| Cannot mix `workflow_class` with `env_class` in workflow mode | Workflow args should contain agent/env classes |
| Cannot mix `workflow_class` with `agent_args` in workflow mode | Use `workflow_args['agent_args']` instead |
| Cannot mix `workflow_class` with `env_args` in workflow mode | Use `workflow_args['env_args']` instead |

These validations happen during `__init__()` and raise `ValueError` if violated.

**Sources:** [rllm/trainer/agent_trainer.py:50-70]()

---

## Code Entity Mapping

### Primary Classes

| User-Facing API | Backend-Specific Trainer | Execution Engine |
|-----------------|-------------------------|------------------|
| `AgentTrainer` | `AgentPPOTrainer` | `AsyncAgentExecutionEngine` |
| `AgentTrainer` | `AgentWorkflowPPOTrainer` | `AgentWorkflowEngine` |
| `AgentTrainer` | `AgentSdkTrainer` | `AgentSdkEngine` |
| `AgentTrainer` | `TinkerAgentTrainer` | `AsyncAgentExecutionEngine` |
| `AgentTrainer` | `TinkerWorkflowTrainer` | `AgentWorkflowEngine` |
| `AgentTrainer` | `FireworksAgentWorkflowPPOTrainer` | `AgentWorkflowEngine` |

### File Locations

```
rllm/trainer/
├── agent_trainer.py              # AgentTrainer (unified API)
├── verl/
│   ├── train_agent_ppo.py       # TaskRunner for verl backend
│   ├── train_workflow_pipeline.py # PipelineTaskRunner for fireworks
│   ├── agent_ppo_trainer.py     # AgentPPOTrainer
│   ├── agent_workflow_trainer.py # AgentWorkflowPPOTrainer
│   ├── agent_sdk_trainer.py     # AgentSdkTrainer
│   └── agent_workflow_trainer_fireworks.py # FireworksAgentWorkflowPPOTrainer
└── tinker/
    ├── tinker_agent_trainer.py   # TinkerAgentTrainer
    └── tinker_workflow_trainer.py # TinkerWorkflowTrainer
```

**Sources:** [rllm/trainer/agent_trainer.py](), [rllm/trainer/verl/](), [rllm/trainer/tinker/]()

---

## Usage Examples

### Basic Workflow Training

```python
from rllm.trainer.agent_trainer import AgentTrainer
from rllm.workflows.solver_judge import SolverJudgeWorkflow

config = load_config("agent_ppo_trainer")
trainer = AgentTrainer(
    workflow_class=SolverJudgeWorkflow,
    config=config,
    backend='verl'
)
trainer.train()
```

### Agent-Environment Training

```python
from rllm.trainer.agent_trainer import AgentTrainer
from rllm.agents.frozenlake_agent import FrozenLakeAgent
from rllm.environments.frozenlake.frozenlake import FrozenLakeEnv

trainer = AgentTrainer(
    agent_class=FrozenLakeAgent,
    env_class=FrozenLakeEnv,
    agent_args={'max_steps': 5},
    env_args={'size': 8, 'is_slippery': False},
    config=config,
    backend='verl'
)
trainer.train()
```

### SDK-Based Custom Workflow

```python
from rllm.trainer.agent_trainer import AgentTrainer

def my_coding_agent(task):
    # Custom workflow with LLM calls
    problem = task['problem']
    client = get_openai_client()
    
    # Solve
    solution = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": f"Solve: {problem}"}]
    )
    
    # Verify
    is_correct = verify_solution(solution.choices[0].message.content)
    return 1.0 if is_correct else 0.0

trainer = AgentTrainer(
    agent_run_func=my_coding_agent,
    config=config,
    backend='verl'
)
trainer.train()
```

**Sources:** [rllm/trainer/agent_trainer.py:1-179](), Example patterns from [rllm/trainer/verl/train_agent_ppo.py]()

---

# Page: Rollout Engines

# Rollout Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)

</details>



## Purpose and Scope

Rollout Engines abstract LLM inference during trajectory generation, providing a unified interface for generating model responses regardless of the underlying inference backend. They handle message formatting, token length enforcement, sampling parameter management, and response parsing. This abstraction enables RLLM to support multiple deployment scenarios—from local vLLM/SGLang servers to external API providers—without changing agent or workflow code.

For information about how rollout engines are used during trajectory generation, see the execution engines: [Agent Execution Engine](#2.2), [Workflow Engine](#2.3), and [SDK Engine](#2.4). For model-specific message formatting, see [Chat Template Parsers](#2.7).

---

## Architecture Overview

The rollout engine layer sits between execution engines (which orchestrate agent-environment interactions) and the actual LLM inference providers. All engines implement a common interface defined by the `RolloutEngine` base class, ensuring consistent behavior across different backends.

### System Context Diagram

```mermaid
graph TB
    subgraph "Execution Layer"
        AgentExec["AgentExecutionEngine<br/>AsyncAgentExecutionEngine"]
        WorkflowExec["AgentWorkflowEngine"]
        SdkExec["AgentSdkEngine"]
    end
    
    subgraph "Rollout Engine Layer"
        RolloutBase["RolloutEngine<br/>(Base Class)"]
        VerlEng["VerlEngine"]
        OpenAIEng["OpenAIEngine"]
        TinkerEng["TinkerEngine"]
    end
    
    subgraph "Inference Providers"
        VllmServers["vLLM/SGLang<br/>HTTP Servers"]
        OpenAIAPI["OpenAI API<br/>Compatible Endpoints"]
        TinkerSvc["Tinker Service"]
    end
    
    subgraph "Supporting Components"
        ChatParser["ChatTemplateParser"]
        ModelOutput["ModelOutput<br/>(dataclass)"]
    end
    
    AgentExec --> RolloutBase
    WorkflowExec --> RolloutBase
    SdkExec --> RolloutBase
    
    VerlEng -.implements.-> RolloutBase
    OpenAIEng -.implements.-> RolloutBase
    TinkerEng -.implements.-> RolloutBase
    
    VerlEng --> VllmServers
    OpenAIEng --> OpenAIAPI
    TinkerEng --> TinkerSvc
    
    VerlEng --> ChatParser
    OpenAIEng --> ChatParser
    
    RolloutBase --> ModelOutput
```

**Sources:** [rllm/engine/rollout/rollout_engine.py:1-67](), [rllm/engine/rollout/verl_engine.py:1-115](), [rllm/engine/rollout/openai_engine.py:1-231](), [rllm/engine/agent_workflow_engine.py:13-14,42]()

---

## RolloutEngine Base Class

The `RolloutEngine` class defines the abstract interface that all rollout engine implementations must follow.

### Core Interface

| Method | Signature | Description |
|--------|-----------|-------------|
| `get_model_response` | `async (messages: list[dict], **kwargs) -> ModelOutput` | Generate model response from conversation messages |
| `wake_up` | `async () -> None` | Optional: wake up inference servers (e.g., allocate GPUs) |
| `sleep` | `async () -> None` | Optional: put inference servers to sleep (e.g., free GPUs) |

The `get_model_response` method is the primary interface used by execution engines. It accepts a list of conversation messages in a standardized format and returns a `ModelOutput` object.

**Sources:** [rllm/engine/rollout/rollout_engine.py:55-67]()

---

## ModelOutput Dataclass

`ModelOutput` is the standardized return type for all rollout engines, containing both the raw generation and structured parsed components.

### Fields

```python
@dataclass
class ModelOutput:
    text: str | None                      # Full generated text
    content: str | None                   # Parsed content (no reasoning)
    reasoning: str | None                 # Parsed reasoning/thinking
    tool_calls: list[ToolCall] | None     # Parsed tool calls
    prompt_ids: list[int] | None          # Tokenized prompt
    completion_ids: list[int] | None      # Tokenized completion
    multi_modal_inputs: dict | None       # Image embeddings, etc.
    logprobs: list[float] | None          # Token-level log probabilities
    prompt_logprobs: list[float] | None   # Prompt token log probabilities
    prompt_length: int                    # Number of prompt tokens
    completion_length: int                # Number of completion tokens
    finish_reason: str | None             # "stop" or "length"
```

This structure separates the raw text from parsed components. For models with reasoning tokens (like DeepSeek or Qwen with `<think>` tags), the `reasoning` field contains the chain-of-thought while `content` contains the final answer. The `tool_calls` field contains structured function calls if the model invoked tools.

**Sources:** [rllm/engine/rollout/rollout_engine.py:6-53]()

---

## VerlEngine

`VerlEngine` provides inference through vLLM or SGLang backends managed by the VERL framework. It is designed for high-throughput distributed training scenarios.

### Architecture

```mermaid
graph TB
    VerlEngine["VerlEngine"]
    
    subgraph "VERL Components"
        RolloutManager["AgentLoopManager<br/>(rollout_manager)"]
        ServerManager["AsyncLLMServerManager<br/>(server_manager)"]
        RolloutReplicas["Rollout Replicas<br/>(vLLM/SGLang instances)"]
    end
    
    subgraph "Configuration"
        Config["config.actor_rollout_ref.rollout"]
        TrainParams["train_sampling_params"]
        ValParams["val_sampling_params"]
    end
    
    Parser["ChatTemplateParser"]
    Tokenizer["tokenizer"]
    Processor["processor<br/>(optional, for multimodal)"]
    
    VerlEngine --> RolloutManager
    VerlEngine --> ServerManager
    VerlEngine --> Parser
    VerlEngine --> Tokenizer
    VerlEngine --> Processor
    
    ServerManager --> RolloutReplicas
    Parser --> Tokenizer
    Parser --> Processor
    
    Config --> TrainParams
    Config --> ValParams
    TrainParams --> VerlEngine
    ValParams --> VerlEngine
```

### Initialization

The `VerlEngine` is initialized with references to VERL's rollout infrastructure:

- `rollout_manager`: The `AgentLoopManager` that manages vLLM/SGLang server instances
- `server_manager`: An `AsyncLLMServerManager` wrapper for async generation
- `tokenizer`: HuggingFace tokenizer for the model
- `processor`: Optional processor for multimodal models (e.g., Qwen2-VL)
- `config`: Configuration object containing sampling parameters and length limits

**Sources:** [rllm/engine/rollout/verl_engine.py:12-46]()

### Sampling Parameters

VerlEngine maintains separate sampling configurations for training and validation:

```python
self.train_sampling_params = dict(
    temperature=0.0 if not do_sample else config.temperature,
    top_k=config.top_k,
    top_p=config.top_p,
    logprobs=1,  # Always collect logprobs for PPO
)

self.val_sampling_params = dict(
    temperature=0.0 if not val_do_sample else config.val_temperature,
    ...
)
```

The `validate` flag (set by `AgentWorkflowEngine`) controls which parameter set is used. Training typically uses sampling (`temperature > 0`) for exploration, while validation often uses greedy decoding (`temperature = 0`).

**Sources:** [rllm/engine/rollout/verl_engine.py:29-46]()

### Generation Flow

```mermaid
sequenceDiagram
    participant Engine as VerlEngine
    participant Parser as ChatTemplateParser
    participant ServerMgr as AsyncLLMServerManager
    participant vLLM as vLLM Server
    
    Engine->>Parser: parse(messages, add_generation_prompt=True)
    Parser-->>Engine: prompt (str)
    Engine->>Engine: tokenizer.encode(prompt)
    Note over Engine: Check prompt_length <= max_prompt_length
    
    alt Multimodal Input
        Engine->>Parser: process_image_data(messages)
        Parser-->>Engine: image_data (PIL Images)
        Engine->>Engine: processor(text, images)
        Note over Engine: Get multi_modal_inputs
    end
    
    Engine->>ServerMgr: generate(request_id, prompt_ids, image_data, params)
    ServerMgr->>vLLM: HTTP request
    vLLM-->>ServerMgr: TokenOutput
    ServerMgr-->>Engine: TokenOutput(token_ids, log_probs)
    
    Engine->>Engine: tokenizer.decode(completion_ids)
    Engine->>Parser: parse_completion(completion_ids)
    Parser-->>Engine: {content, reasoning, tool_calls}
    
    Engine-->>Engine: Return ModelOutput
```

The generation process follows these steps:

1. **Message Formatting**: `ChatTemplateParser.parse()` converts messages to the model's expected format with special tokens
2. **Tokenization**: The prompt is tokenized to check length constraints
3. **Multimodal Processing**: If images are present, they're processed through the vision encoder
4. **Length Validation**: If `enforce_max_prompt_length=True` and the prompt exceeds `max_prompt_length`, a `TerminationEvent(MAX_PROMPT_LENGTH_EXCEEDED)` is raised
5. **Generation**: `AsyncLLMServerManager.generate()` dispatches to a vLLM server and awaits the result
6. **Parsing**: The completion tokens are decoded and parsed to extract content, reasoning, and tool calls
7. **ModelOutput Construction**: All components are packaged into a `ModelOutput` object

**Sources:** [rllm/engine/rollout/verl_engine.py:48-106]()

### Lifecycle Management

VerlEngine implements the optional `wake_up()` and `sleep()` methods to manage GPU resources:

```python
async def wake_up(self):
    """Wake up all rollout replica instances asynchronously."""
    await asyncio.gather(*[replica.wake_up() for replica in 
                           self.rollout_manager.rollout_replicas])

async def sleep(self):
    """Sleep all rollout replica instances asynchronously."""
    await asyncio.gather(*[replica.sleep() for replica in 
                           self.rollout_manager.rollout_replicas])
```

These methods are called by `AgentWorkflowEngine` before and after batch generation to optimize GPU memory usage. During sleep, model weights can be offloaded from GPU memory.

**Sources:** [rllm/engine/rollout/verl_engine.py:108-114]()

### Usage in Training

VerlEngine is instantiated within `AgentWorkflowPPOTrainer.init_workers()`:

```python
rollout_engine = VerlEngine(
    config=self.config,
    rollout_manager=self.async_rollout_manager,
    tokenizer=self.tokenizer,
    processor=self.processor,
)

self.agent_execution_engine = AgentWorkflowEngine(
    workflow_cls=self.workflow_class,
    workflow_args=self.workflow_args,
    rollout_engine=rollout_engine,
    ...
)
```

The engine is then passed to the workflow engine, which provides it to individual workflow instances.

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:101-123]()

---

## OpenAIEngine

`OpenAIEngine` provides inference through OpenAI-compatible API endpoints, supporting both official OpenAI models and compatible local servers (e.g., vLLM with OpenAI API mode, Ollama).

### Architecture

```mermaid
graph TB
    OpenAIEngine["OpenAIEngine"]
    
    subgraph "OpenAI Client"
        AsyncClient["openai.AsyncOpenAI"]
        ChatAPI["chat.completions.create()"]
        CompletionAPI["completions.create()"]
    end
    
    subgraph "Optional Components"
        Tokenizer["tokenizer<br/>(optional)"]
        Parser["ChatTemplateParser<br/>(if tokenizer provided)"]
    end
    
    Config["Configuration"]
    
    OpenAIEngine --> AsyncClient
    AsyncClient --> ChatAPI
    AsyncClient --> CompletionAPI
    
    OpenAIEngine -.optional.-> Tokenizer
    Tokenizer -.-> Parser
    
    Config --> OpenAIEngine
    
    style Tokenizer stroke-dasharray: 5 5
    style Parser stroke-dasharray: 5 5
```

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `""` | Model identifier (e.g., "gpt-4", "deepseek-chat") |
| `tokenizer` | `Tokenizer` | `None` | Optional tokenizer for length enforcement |
| `max_prompt_length` | `int` | `4096` | Maximum prompt tokens |
| `max_response_length` | `int` | `4096` | Maximum completion tokens |
| `max_model_length` | `int` | `None` | Total context window (if known) |
| `api_retries` | `int` | `3` | Number of retry attempts on failure |
| `base_url` | `str` | `"https://api.openai.com/v1"` | API endpoint URL |
| `api_key` | `str` | `os.getenv("OPENAI_API_KEY")` | API authentication key |
| `sampling_params` | `dict` | `{}` | Default sampling parameters |
| `tools` | `list` | `[]` | Tool definitions for function calling |
| `accumulate_reasoning` | `bool` | `False` | Include reasoning in generation |

**Sources:** [rllm/engine/rollout/openai_engine.py:17-38]()

### Dual Endpoint Support

OpenAIEngine supports two API modes depending on whether a tokenizer is provided:

1. **Chat Completions Mode** (no tokenizer): Uses `client.chat.completions.create()` directly with OpenAI message format
2. **Completions Mode** (with tokenizer): Uses `client.completions.create()` with custom-formatted prompts via `ChatTemplateParser`

The completions mode allows more control over prompt formatting and enables strict length enforcement, but requires a tokenizer. The chat completions mode is simpler but relies on the API provider's tokenization.

```python
if self.tokenizer is not None:
    self.chat_parser = ChatTemplateParser.get_parser(self.tokenizer)
    self._use_chat_completions = False  # Use completions endpoint
else:
    self._use_chat_completions = True  # Use chat completions endpoint
```

**Sources:** [rllm/engine/rollout/openai_engine.py:30-36]()

### Chat Completions Flow

For models without a local tokenizer (e.g., proprietary OpenAI models), the engine uses the chat completions endpoint:

```python
async def chat_completion(self, messages: list[dict], **kwargs) -> ModelOutput:
    sampling_params = self.sampling_params.copy()
    sampling_params.update(kwargs)
    
    create_params = self._prepare_max_tokens_param(sampling_params)
    converted_messages = self._convert_messages_to_openai_format(messages)
    
    response = await self.client.chat.completions.create(
        model=self.model,
        messages=converted_messages,
        **create_params,
        **sampling_params
    )
    
    content = response.choices[0].message.content
    reasoning = response.choices[0].message.reasoning  # For O1/O3 models
    ...
```

This mode automatically handles message formatting and supports multimodal inputs by converting PIL images to base64 strings.

**Sources:** [rllm/engine/rollout/openai_engine.py:80-138]()

### Completions Flow

When a tokenizer is provided, the engine has more control over formatting:

```python
async def completion(self, prompt: str | list[int], **kwargs) -> ModelOutput:
    if isinstance(prompt, list):
        prompt_ids = prompt
    else:
        prompt_ids = self.tokenizer.encode(prompt, add_special_tokens=False)
    
    prompt_length = len(prompt_ids)
    if enforce_max_prompt_length and prompt_length > self.max_prompt_length:
        raise TerminationEvent(TerminationReason.MAX_PROMPT_LENGTH_EXCEEDED)
    
    response = await self.client.completions.create(
        model=self.model, 
        prompt=prompt, 
        **sampling_params
    )
    
    completion_ids = response.choices[0].token_ids or self.tokenizer.encode(...)
    parsed_output = self.chat_parser.parse_completion(completion_ids)
    ...
```

This mode enables:
- Strict prompt length enforcement before making the API call
- Custom chat template formatting via `ChatTemplateParser`
- Extraction of reasoning and tool calls from completions

**Sources:** [rllm/engine/rollout/openai_engine.py:139-217]()

### Retry Logic

OpenAIEngine implements retry logic for transient failures:

```python
retries = self.api_retries
while retries > 0:
    try:
        response = await self.client.chat.completions.create(...)
        return ModelOutput(...)
    except openai.RateLimitError:
        retries -= 1
        if retries == 0:
            raise Exception("Rate limit reached")
        await asyncio.sleep(5)
    except Exception as e:
        retries -= 1
        if retries == 0:
            raise Exception(f"Error: {e}")
        await asyncio.sleep(1)
```

Rate limit errors trigger a 5-second wait, while other errors retry after 1 second. This makes training more robust against temporary API issues.

**Sources:** [rllm/engine/rollout/openai_engine.py:92-137]()

### Multimodal Support

For multimodal models, OpenAIEngine converts PIL images to base64-encoded strings:

```python
def _convert_messages_to_openai_format(self, messages: list[dict]) -> list[dict]:
    converted_messages = []
    for message in messages:
        if "images" in message and message["images"]:
            content = [{"type": "text", "text": message["content"]}]
            for img in message["images"]:
                base64_image = self._pil_to_base64(img)
                content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{base64_image}"}
                })
            converted_messages.append({"role": message["role"], "content": content})
        else:
            converted_messages.append(message)
    return converted_messages
```

This enables agents to send images (e.g., screenshots from web navigation tasks) to vision-language models.

**Sources:** [rllm/engine/rollout/openai_engine.py:42-62]()

### Usage Example

OpenAIEngine is commonly used for:

1. **Teacher models in distillation**: The teacher engine generates reference completions that the student model learns from
2. **External model evaluation**: Comparing local models against OpenAI baselines
3. **API-based training**: Training with models not available locally

Example from distillation setup:

```python
from rllm.engine.rollout.openai_engine import OpenAIEngine

teacher_engine = OpenAIEngine(
    model=teacher_model,
    base_url=config.distill.teacher_base_url,
    api_key=config.distill.teacher_api_key,
    tokenizer=teacher_tokenizer,
    max_prompt_length=config.data.max_prompt_length,
)
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:62-80]()

---

## TinkerEngine

TinkerEngine provides inference through the Tinker service, a remote model serving framework. While the implementation file is not included in the provided sources, the high-level architecture indicates it follows the same `RolloutEngine` interface but communicates with a Tinker service via HTTP/gRPC.

TinkerEngine is primarily used with the Tinker training backend for scenarios where model inference and training happen on separate services.

**Sources:** High-level system architecture diagrams (referenced in context)

---

## Integration Patterns

### Usage in Execution Engines

All three execution engines accept a `rollout_engine` parameter and use it to generate model responses:

```python
# In AgentWorkflowEngine
class AgentWorkflowEngine:
    def __init__(self, ..., rollout_engine: RolloutEngine, ...):
        self.rollout_engine = rollout_engine
    
    async def initialize_pool(self):
        for i in range(self.n_parallel_tasks):
            workflow = self.workflow_cls(
                rollout_engine=self.rollout_engine,
                ...
            )
```

Workflows then use the engine to generate responses within their `run()` method. The engine is shared across all parallel workflow instances.

**Sources:** [rllm/engine/agent_workflow_engine.py:25-84]()

### Configuration

Rollout engines are configured through the training configuration YAML:

```yaml
actor_rollout_ref:
  rollout:
    name: vllm  # or sglang
    mode: async
    temperature: 1.0
    top_k: -1
    top_p: 1.0
    val_kwargs:
      temperature: 0.0  # Greedy for validation
      
data:
  max_prompt_length: 4096
  max_response_length: 4096
```

For OpenAI-based engines (e.g., in distillation):

```yaml
rllm:
  distill:
    enable: True
    teacher_rollout_args:
      model: "gpt-4"
      base_url: "https://api.openai.com/v1"
      api_key: "sk-..."
      max_prompt_length: 32768
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:9-73]()

### Relationship with Chat Template Parsers

Both VerlEngine and OpenAIEngine (when using completions mode) instantiate a `ChatTemplateParser` to handle model-specific formatting:

```python
self.chat_parser = ChatTemplateParser.get_parser(
    tokenizer, 
    processor=processor,
    disable_thinking=config.rllm.disable_thinking
)
```

The parser automatically selects the correct implementation (QwenChatTemplateParser, DeepseekQwenChatTemplateParser, etc.) based on the tokenizer's model name. This abstraction allows workflows to use a consistent message format while the parser handles model-specific tokens like `<|im_start|>`, `<think>`, etc.

For more details on message formatting, see [Chat Template Parsers](#2.7).

**Sources:** [rllm/engine/rollout/verl_engine.py:23](), [rllm/engine/rollout/openai_engine.py:31]()

---

## Summary

The rollout engine abstraction provides a clean separation between trajectory generation logic and LLM inference infrastructure. This enables:

- **Backend Flexibility**: Switch between vLLM, OpenAI API, or Tinker without changing agent code
- **Consistent Interface**: All engines return `ModelOutput` with the same structure
- **Deployment Options**: Run locally with vLLM, use cloud APIs, or hybrid setups
- **Testing Support**: Swap in cheaper/faster models for debugging, then use production models for final training

| Engine | Use Case | Pros | Cons |
|--------|----------|------|------|
| **VerlEngine** | Distributed training with local GPUs | High throughput, full control, log probabilities | Requires GPU infrastructure |
| **OpenAIEngine** | API-based training, distillation | No GPU needed, access to frontier models | API costs, rate limits |
| **TinkerEngine** | Service-based deployment | Separates inference and training services | Requires Tinker service setup |

**Sources:** [rllm/engine/rollout/rollout_engine.py:1-67](), [rllm/engine/rollout/verl_engine.py:1-115](), [rllm/engine/rollout/openai_engine.py:1-231]()

---

# Page: Chat Template Parsers

# Chat Template Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)

</details>



## Purpose and Scope

The Chat Template Parser system provides model-specific formatting of conversational messages for different LLM architectures. It converts abstract message sequences (system, user, assistant, tool) into tokenized formats compatible with specific model families (DeepseekQwen, Qwen, Llama). The parser handles special tokens, reasoning tags, tool call formatting, and generates response masks for gradient computation during training.

For information about the overall training workflow that uses these parsers, see [Agent Trainer](#2.2). For details on model inference engines, see [Inference Engines](#8.3).

---

## Architecture Overview

### Class Hierarchy

```mermaid
graph TD
    ChatTemplateParser["ChatTemplateParser<br/>(Base Class)"]
    DeepseekQwen["DeepseekQwenChatTemplateParser"]
    Qwen["QwenChatTemplateParser"]
    Llama["LlamaChatTemplateParser"]
    
    ChatTemplateParser -->|inherits| DeepseekQwen
    ChatTemplateParser -->|inherits| Qwen
    ChatTemplateParser -->|inherits| Llama
    
    FactoryMethod["get_parser()<br/>Factory Method"]
    FactoryMethod -->|selects| DeepseekQwen
    FactoryMethod -->|selects| Qwen
    FactoryMethod -->|selects| Llama
    FactoryMethod -->|fallback| ChatTemplateParser
    
    Tokenizer["HuggingFace Tokenizer"]
    Tokenizer -->|injected into| ChatTemplateParser
    
    R1Tool["R1ToolParser"]
    QwenTool["QwenToolParser"]
    
    DeepseekQwen -->|uses| R1Tool
    Qwen -->|uses| QwenTool
```

**Sources:** [rllm/parser/chat_template_parser.py:14-102](), [rllm/parser/chat_template_parser.py:157-341](), [rllm/parser/chat_template_parser.py:343-519](), [rllm/parser/chat_template_parser.py:521-576]()

---

## Core Components

### Base ChatTemplateParser

The `ChatTemplateParser` class provides the foundation for all model-specific parsers. It initializes with a tokenizer and extracts the generation prompt by comparing tokenized outputs with and without the prompt flag.

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(tokenizer)` | Initialize with tokenizer, extract generation prompt | None |
| `parse(messages, add_generation_prompt, is_first_msg)` | Convert messages to formatted string | str |
| `tokenize_and_mask(messages)` | Tokenize and create response masks for training | tuple(prompt_ids, response_ids, response_mask) |
| `tokenize_and_mask_cumulative(messages)` | Tokenize all turns with selective masking | tuple(prompt_ids, response_ids, response_mask) |
| `get_parser(tokenizer, disable_thinking)` | Factory method to select appropriate parser | ChatTemplateParser |
| `verify_equivalence(messages)` | Verify batch vs. individual parsing equivalence | bool |

**Sources:** [rllm/parser/chat_template_parser.py:14-155]()

---

### Parser Selection Logic

The factory method `get_parser()` selects the appropriate parser based on tokenizer name/path and class:

```mermaid
graph TD
    Start["get_parser(tokenizer, disable_thinking)"]
    CheckName["Check tokenizer.name_or_path"]
    CheckClass["Check tokenizer.__class__.__name__"]
    
    Deepseek{{"contains 'deepseek'<br/>or 'deepscaler'<br/>or 'deepcoder'<br/>AND 'llama' in class"}}
    Qwen{{"contains 'qwen'<br/>or 'r2e'<br/>or 'deepswe'<br/>or 'qwen' in class"}}
    Llama{{"contains 'llama'"}}
    
    DeepseekParser["DeepseekQwenChatTemplateParser"]
    QwenParser["QwenChatTemplateParser<br/>(with disable_thinking flag)"]
    LlamaParser["LlamaChatTemplateParser"]
    Default["ChatTemplateParser<br/>(default)"]
    
    Verify["verify_equivalence(PARSER_TEST_MESSAGES)"]
    Return["Return parser instance"]
    
    Start --> CheckName
    CheckName --> CheckClass
    CheckClass --> Deepseek
    
    Deepseek -->|Yes| DeepseekParser
    Deepseek -->|No| Qwen
    
    Qwen -->|Yes| QwenParser
    Qwen -->|No| Llama
    
    Llama -->|Yes| LlamaParser
    Llama -->|No| Default
    
    DeepseekParser --> Return
    QwenParser --> Return
    LlamaParser --> Return
    Default --> Verify
    Verify --> Return
```

**Sources:** [rllm/parser/chat_template_parser.py:68-102]()

---

## Model-Specific Parsers

### DeepseekQwenChatTemplateParser

Handles Deepseek models (including DeepScaler, DeepCoder variants) that use a Qwen-like tokenizer.

**Special Tokens:**

| Token Type | Value | Purpose |
|------------|-------|---------|
| `user_token` | `<｜User｜>` | Marks user messages |
| `assistant_token` | `<｜Assistant｜>` | Marks assistant messages |
| `system_token` | `""` (empty) | System messages (no special marker) |
| `generation_prompt` | `<｜Assistant｜>

{final answer content}
```

**Message Parsing Methods:**

```mermaid
graph LR
    parse["parse(messages)"]
    
    parse_system["parse_system()<br/>Add tools if needed"]
    parse_user["parse_user()<br/>Format user content"]
    parse_assistant["parse_assistant()<br/>Handle reasoning + tool calls"]
    parse_tool["parse_tool()<br/>Format tool outputs"]
    
    parse --> parse_system
    parse --> parse_user
    parse --> parse_assistant
    parse --> parse_tool
    
    parse_assistant --> accumulate{accumulate_reasoning?}
    accumulate -->|Yes| with_reasoning["Include ` delimiter (if present)
3. Extract reasoning content from `\n\n"
```
This forces an empty thinking section, effectively disabling reasoning generation.

**Default System Message:**

If the first message is not a system message, Qwen parser automatically adds:
```
"You are Qwen, created by Alibaba Cloud. You are a helpful assistant."
```

**Tool Call Format:**

Tool calls are formatted differently than Deepseek:
```json
{
  "name": "function_name",
  "arguments": {...}
}
```

Wrapped in tool call markers from `QwenToolParser`.

**Sources:** [rllm/parser/chat_template_parser.py:343-519]()

---

### LlamaChatTemplateParser

Handles Llama 3.x model family with header-based formatting.

**Special Tokens:**

| Token Type | Value | Purpose |
|------------|-------|---------|
| `bos_token` | `<|begin_of_text|>` | Document start |
| `system_token` | `<|start_header_id|>system<|end_header_id|>\n\n` | System header |
| `user_token` | `<|start_header_id|>user<|end_header_id|>\n\n` | User header |
| `assistant_token` | `<|start_header_id|>assistant<|end_header_id|>\n\n` | Assistant header |
| `eot_token` | `<|eot_id|>` | End of turn |
| `tool_start_token` | `<|start_header_id|>tool<|end_header_id|>\n\n` | Tool header |
| `tool_response_start_token` | `<|start_header_id|>tool_response<|end_header_id|>\n\n` | Tool response header |

**Limitations:**

- `parse_completion()` not implemented (raises `NotImplementedError`)
- Tool parser not integrated (marked as TODO in comments)

**Sources:** [rllm/parser/chat_template_parser.py:521-576]()

---

## Tokenization and Masking

### Standard Tokenization (`tokenize_and_mask`)

This method processes messages for single-response training where only the last assistant message is used for gradient computation.

**Process Flow:**

```mermaid
graph TD
    Start["tokenize_and_mask(messages)"]
    
    FindLast["Find last assistant message index"]
    SplitMsgs["Split messages:<br/>prompt = messages[:last_idx]<br/>response = messages[last_idx]"]
    
    ParsePrompt["parse(prompt, add_generation_prompt=True)"]
    EncodePrompt["tokenizer.encode(prompt)"]
    
    ParseResponse["parse([response], add_generation_prompt=False)"]
    StripGen["Strip generation_prompt prefix"]
    EncodeResponse["tokenizer.encode(response)"]
    
    CreateMask["response_mask = [1] * len(response_ids)"]
    
    ToTensor["Convert to torch.tensor(dtype=torch.long)"]
    Return["Return (prompt_ids, response_ids, response_mask)"]
    
    Start --> FindLast
    FindLast --> SplitMsgs
    SplitMsgs --> ParsePrompt
    ParsePrompt --> EncodePrompt
    SplitMsgs --> ParseResponse
    ParseResponse --> StripGen
    StripGen --> EncodeResponse
    EncodeResponse --> CreateMask
    
    EncodePrompt --> ToTensor
    CreateMask --> ToTensor
    ToTensor --> Return
```

**Key Parameters:**
- `is_first_msg=True` for prompt: Adds BOS token if needed
- `accumulate_reasoning=False` for prompt: No reasoning in context
- `accumulate_reasoning=True` for response: Include reasoning tags

**Sources:** [rllm/parser/chat_template_parser.py:104-122]()

---

### Cumulative Tokenization (`tokenize_and_mask_cumulative`)

This method processes all assistant and user turns in a conversation, masking only assistant responses for gradient computation.

**Process Flow:**

```mermaid
graph TD
    Start["tokenize_and_mask_cumulative(messages)"]
    
    FindFirst["Find first assistant message index"]
    ParseInit["parse(messages[:first_idx],<br/>add_generation_prompt=True)"]
    EncodeInit["Encode initial prompt"]
    
    Loop["For each message from first_idx onwards"]
    CheckRole{"message['role']<br/>== 'assistant'?"}
    
    AssistantPath["parse([message],<br/>accumulate_reasoning=True)"]
    StripAssist["Strip generation_prompt"]
    EncodeAssist["Encode response"]
    MaskOne["Mask = [1] * len(ids)"]
    
    UserPath["parse([message],<br/>add_generation_prompt=True)"]
    EncodeUser["Encode message"]
    MaskZero["Mask = [0] * len(ids)"]
    
    Append["Append ids and mask to lists"]
    Continue["Continue loop"]
    
    Convert["Convert to torch tensors"]
    Return["Return (prompt_ids, response_ids, response_mask)"]
    
    Start --> FindFirst
    FindFirst --> ParseInit
    ParseInit --> EncodeInit
    EncodeInit --> Loop
    
    Loop --> CheckRole
    CheckRole -->|Yes| AssistantPath
    CheckRole -->|No| UserPath
    
    AssistantPath --> StripAssist
    StripAssist --> EncodeAssist
    EncodeAssist --> MaskOne
    MaskOne --> Append
    
    UserPath --> EncodeUser
    EncodeUser --> MaskZero
    MaskZero --> Append
    
    Append --> Continue
    Continue --> Loop
    Loop -->|Done| Convert
    Convert --> Return
```

**Masking Strategy:**
- Assistant messages: `response_mask = 1` (compute gradients)
- User messages: `response_mask = 0` (skip gradients)
- Only the initial prompt goes in `prompt_ids`
- All subsequent turns go in `response_ids` with appropriate masks

**Sources:** [rllm/parser/chat_template_parser.py:124-154]()

---

## Integration with Training Pipeline

### Usage in AgentPPOTrainer

The chat template parser is initialized and used through the training pipeline:

```mermaid
graph TD
    Trainer["AgentPPOTrainer"]
    InitWorkers["init_workers()"]
    
    Tokenizer["HuggingFace Tokenizer<br/>(from config.actor_rollout_ref.model.path)"]
    
    GetParser["ChatTemplateParser.get_parser(tokenizer,<br/>disable_thinking)"]
    Parser["Parser Instance"]
    
    AsyncEngine["AsyncAgentExecutionEngine"]
    VerlEngine["VerlEngine"]
    WorkflowEngine["AgentWorkflowEngine"]
    
    Trainer --> InitWorkers
    InitWorkers --> Tokenizer
    Tokenizer --> GetParser
    GetParser --> Parser
    
    InitWorkers --> AsyncEngine
    AsyncEngine --> Parser
    
    InitWorkers --> VerlEngine
    VerlEngine --> Parser
    
    InitWorkers --> WorkflowEngine
    WorkflowEngine --> Parser
    
    DisableThinking["config.rllm.disable_thinking"]
    DisableThinking --> GetParser
```

**Configuration Parameter:**

The `disable_thinking` flag is passed from training config:
```yaml
rllm:
  disable_thinking: False  # or True
```

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:64-85](), [rllm/trainer/config/agent_ppo_trainer.yaml:44]()

---

### Parser Usage in Workflow Engine

```mermaid
sequenceDiagram
    participant WorkflowEngine as AgentWorkflowEngine
    participant VerlEngine as VerlEngine
    participant Parser as ChatTemplateParser
    participant Tokenizer as HuggingFace Tokenizer
    
    WorkflowEngine->>VerlEngine: Execute workflow
    VerlEngine->>Parser: parse(messages, add_generation_prompt=True)
    Parser->>Tokenizer: apply_chat_template() or custom logic
    Tokenizer-->>Parser: Formatted string
    Parser-->>VerlEngine: Formatted prompt string
    
    VerlEngine->>VerlEngine: Generate tokens
    
    VerlEngine->>Parser: tokenize_and_mask(messages)
    Parser->>Tokenizer: encode(prompt_text)
    Parser->>Tokenizer: encode(response_text)
    Parser->>Parser: Create response_mask
    Parser-->>VerlEngine: (prompt_ids, response_ids, response_mask)
    
    VerlEngine-->>WorkflowEngine: DataProto with tokens and masks
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:70-86]()

---

## Tool Call Integration

### Tool Parser Interaction

Both `DeepseekQwenChatTemplateParser` and `QwenChatTemplateParser` integrate with tool parsers for function calling:

**DeepseekQwen Tool Format:**

```python
# Tool call structure
{
  "function": {
    "name": "search",
    "arguments": {"query": "Python programming"}
  }
}

# Formatted output
<tool_call>
function::search
```json
{"query": "Python programming"}
```
</tool_call>
```

**Qwen Tool Format:**

```python
# Tool call structure (same as above)

# Formatted output
<tool_call>
{"name": "search", "arguments": {"query": "Python programming"}}
</tool_call>
```

**Tool Output Format:**

```python
# Tool output structure
{
  "tool_outputs": [
    ToolOutput(name="search", result="...")
  ]
}

# Formatted as user message
<|im_start|>user
<tool_output>
{ToolOutput string representation}
</tool_output>
<|im_end|>
```

**Sources:** [rllm/parser/chat_template_parser.py:172-302](), [rllm/parser/chat_template_parser.py:360-481]()

---

## Testing and Verification

### Equivalence Testing

The `verify_equivalence()` method ensures that parsing messages together produces the same result as parsing them individually and concatenating:

```mermaid
graph TD
    Start["verify_equivalence(messages, verbose)"]
    
    BatchParse["batch_result = parse(messages)"]
    
    IndivLoop["For each message in messages:<br/>individual_results.append(parse([message]))"]
    
    Concat["concatenated_result = ''.join(individual_results)"]
    
    Compare{"batch_result ==<br/>concatenated_result?"}
    
    Success["Return True"]
    
    Failure["Print diff if verbose"]
    Raise["Raise AssertionError if verbose"]
    FailReturn["Return False"]
    
    Start --> BatchParse
    Start --> IndivLoop
    BatchParse --> Compare
    Concat --> Compare
    IndivLoop --> Concat
    
    Compare -->|Yes| Success
    Compare -->|No| Failure
    Failure --> Raise
    Raise --> FailReturn
```

**Test Messages:**

A standard test message set is defined in `PARSER_TEST_MESSAGES` to verify parser correctness:

```python
[
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Search for information about Python."},
    {"role": "assistant", "content": "I'll search for that.", 
     "tool_calls": [{"function": {"name": "search", 
                                   "arguments": '{"query": "Python programming"}'}}]},
    {"role": "user", "content": "What about Java?"},
    {"role": "assistant", "content": "Let me search for Java information.", 
     "tool_calls": [{"function": {"name": "search", 
                                   "arguments": '{"query": "Java programming"}'}}]},
]
```

**Sources:** [rllm/parser/chat_template_parser.py:32-66](), [rllm/parser/utils.py:1-8]()

---

## Message Format Specifications

### Message Structure

All parsers accept messages in a standardized format:

```python
{
  "role": str,           # "system", "user", "assistant", "tool"
  "content": str,        # Message content
  "reasoning": str,      # Optional: reasoning/thinking content (assistant only)
  "tool_calls": list,    # Optional: list of tool calls (assistant only)
  "tool_outputs": list,  # Optional: list of tool outputs (tool only)
}
```

### Parser-Specific Handling

| Parser | System Default | Reasoning Support | Tool Support | Multiple Tool Calls |
|--------|---------------|-------------------|--------------|-------------------|
| DeepseekQwen | No default | Yes (`<think>` tags) | R1ToolParser | Yes (wrapper) |
| Qwen | "You are Qwen..." | Yes (`<think>` tags) | QwenToolParser | Yes |
| Llama | No default | No | Partial (tokens defined) | Not implemented |
| Base | From tokenizer | No | No | No |

**Sources:** [rllm/parser/chat_template_parser.py:172-217](), [rllm/parser/chat_template_parser.py:360-399](), [rllm/parser/chat_template_parser.py:539-559]()

---

## Key Design Decisions

### Why Multiple Parser Classes?

Different model families use incompatible chat formats:
- **Token markers** differ (e.g., `<｜User｜>` vs `<|im_start|>user`)
- **Special token ordering** varies (BOS placement, EOT vs EOS)
- **Reasoning formats** differ (some use `<think>`, others don't)
- **Tool call schemas** are model-specific

A single parser cannot handle these variations without becoming unmaintainable.

### Reasoning Accumulation Flag

The `accumulate_reasoning` parameter controls whether to include reasoning content in the formatted output:
- **Training**: Include reasoning to train the model on step-by-step thinking
- **Context**: Exclude reasoning to keep context concise
- **Validation**: May vary based on evaluation requirements

### Generation Prompt Extraction

The generation prompt is extracted automatically in `__init__()` rather than hardcoded because:
1. Different tokenizer versions may use different formats
2. Special tokens may be renamed or modified
3. Ensures compatibility with tokenizer's `apply_chat_template()` when available

**Sources:** [rllm/parser/chat_template_parser.py:19-27]()

---

## Common Usage Patterns

### Pattern 1: Standard Training

```python
# In trainer initialization
tokenizer = hf_tokenizer(model_path)
parser = ChatTemplateParser.get_parser(tokenizer, disable_thinking=False)

# During trajectory generation
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": task_description},
]
formatted_prompt = parser.parse(messages, add_generation_prompt=True, is_first_msg=True)

# After generation, for training
messages.append({"role": "assistant", "content": generated_text, "reasoning": reasoning})
prompt_ids, response_ids, response_mask = parser.tokenize_and_mask(messages)
```

### Pattern 2: Multi-Turn Conversations

```python
# For cumulative agents with multiple turns
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "Question 1"},
    {"role": "assistant", "content": "Answer 1"},
    {"role": "user", "content": "Question 2"},
    {"role": "assistant", "content": "Answer 2"},
]
prompt_ids, response_ids, response_mask = parser.tokenize_and_mask_cumulative(messages)
# Only assistant responses are masked for gradient computation
```

### Pattern 3: Tool-Augmented Generation

```python
messages = [
    {"role": "user", "content": "Search for Python"},
    {"role": "assistant", "content": "Searching...", 
     "tool_calls": [{"function": {"name": "search", "arguments": {"query": "Python"}}}]},
    {"role": "tool", "tool_outputs": [ToolOutput(name="search", result="Results...")]},
    {"role": "assistant", "content": "Based on the search..."},
]
formatted = parser.parse(messages, add_generation_prompt=False)
```

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:64-85](), [rllm/engine/agent_workflow_engine.py]() (conceptual)

---

## Summary

The Chat Template Parser system provides:

1. **Model-specific formatting** through specialized parser classes
2. **Automatic parser selection** via factory method based on tokenizer identification
3. **Flexible message handling** supporting system, user, assistant, and tool roles
4. **Reasoning integration** with optional `<think>` tag wrapping
5. **Tool call support** through integration with model-specific tool parsers
6. **Training-optimized tokenization** with response masking for gradient computation
7. **Multi-turn support** through cumulative tokenization with selective masking
8. **Verification testing** to ensure parsing correctness

This abstraction allows the training pipeline to work uniformly across different model families while respecting their unique formatting requirements.

---

# Page: Training Backends

# Training Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/math_tinker/train_math_tinker.py](examples/math_tinker/train_math_tinker.py)
- [examples/math_tinker/train_math_tinker.sh](examples/math_tinker/train_math_tinker.sh)
- [examples/solver_judge_tinker/train_solver_judge_flow_tinker.py](examples/solver_judge_tinker/train_solver_judge_flow_tinker.py)
- [examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh](examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh)
- [rllm/engine/agent_sdk_engine.py](rllm/engine/agent_sdk_engine.py)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/agent_sft_trainer.py](rllm/trainer/agent_sft_trainer.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/config/tinker_rl_trainer.yaml](rllm/trainer/config/tinker_rl_trainer.yaml)
- [rllm/trainer/tinker/tinker_agent_trainer.py](rllm/trainer/tinker/tinker_agent_trainer.py)
- [rllm/trainer/tinker/tinker_data_processor.py](rllm/trainer/tinker/tinker_data_processor.py)
- [rllm/trainer/tinker/tinker_policy_trainer.py](rllm/trainer/tinker/tinker_policy_trainer.py)
- [rllm/trainer/tinker/tinker_workflow_trainer.py](rllm/trainer/tinker/tinker_workflow_trainer.py)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_ppo_trainer_pipeline.py](rllm/trainer/verl/agent_ppo_trainer_pipeline.py)
- [rllm/trainer/verl/agent_sdk_trainer.py](rllm/trainer/verl/agent_sdk_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer_fireworks.py](rllm/trainer/verl/agent_workflow_trainer_fireworks.py)
- [rllm/trainer/verl/sft_dataset.py](rllm/trainer/verl/sft_dataset.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)
- [rllm/trainer/verl/train_agent_ppo_pipeline.py](rllm/trainer/verl/train_agent_ppo_pipeline.py)
- [rllm/trainer/verl/train_workflow_pipeline.py](rllm/trainer/verl/train_workflow_pipeline.py)
- [rllm/utils/tracking.py](rllm/utils/tracking.py)

</details>



This document describes the three training backends available in RLLM: VERL, Tinker, and Fireworks. Each backend provides a different approach to model training and inference, with varying trade-offs in scalability, setup complexity, and hardware requirements. For information about the orchestration layer that dispatches to these backends, see [Agent Trainer](#2.5). For details on execution engines that run agent-environment interactions, see [Agent Execution Engine](#2.2) and [Workflow Engine](#2.3).

## Overview

RLLM supports three training backends, each optimized for different deployment scenarios:

| Backend | Use Case | Infrastructure | Model Serving | Distribution |
|---------|----------|---------------|---------------|--------------|
| **VERL** | Large-scale distributed training | Ray cluster with GPUs | vLLM/SGLang (local) | FSDP, multi-node |
| **Tinker** | Single-machine or service-based training | Local GPU or remote service | Tinker service | Single-node |
| **Fireworks** | External API-based training | Ray cluster (CPU-only) | Fireworks API (external) | Multi-node |

All backends implement a unified interface through `AgentTrainer`, allowing seamless switching between backends with minimal configuration changes. The choice of backend is controlled by the `backend` parameter when instantiating the trainer.

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:33-53](), [rllm/trainer/tinker/tinker_agent_trainer.py:40-76](), [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:42-65]()

---

## Backend Dispatch Architecture

The following diagram illustrates how training requests are routed to the appropriate backend implementation:

```mermaid
graph TB
    UserCode["User Code<br/>train_agent_ppo.py<br/>train_workflow_pipeline.py"]
    
    AgentTrainer["AgentTrainer<br/>__init__(backend='verl'/'tinker'/'fireworks')"]
    
    UserCode --> AgentTrainer
    
    BackendSwitch{Backend<br/>Selection}
    
    AgentTrainer --> BackendSwitch
    
    subgraph VERL["VERL Backend"]
        VerlAgent["AgentPPOTrainer<br/>agent_ppo_trainer.py"]
        VerlWorkflow["AgentWorkflowPPOTrainer<br/>agent_workflow_trainer.py"]
        VerlSdk["AgentSdkTrainer<br/>agent_sdk_trainer.py"]
        
        VerlDispatch{Mode}
        VerlDispatch -->|agent_class| VerlAgent
        VerlDispatch -->|workflow_class| VerlWorkflow
        VerlDispatch -->|agent_run_func| VerlSdk
    end
    
    subgraph Tinker["Tinker Backend"]
        TinkerAgent["TinkerAgentTrainer<br/>tinker_agent_trainer.py"]
        TinkerWorkflow["TinkerWorkflowTrainer<br/>tinker_workflow_trainer.py"]
        
        TinkerDispatch{Mode}
        TinkerDispatch -->|agent_class| TinkerAgent
        TinkerDispatch -->|workflow_class| TinkerWorkflow
    end
    
    subgraph Fireworks["Fireworks Backend"]
        FireworksWorkflow["FireworksAgentWorkflowPPOTrainer<br/>agent_workflow_trainer_fireworks.py"]
    end
    
    BackendSwitch -->|backend='verl'| VerlDispatch
    BackendSwitch -->|backend='tinker'| TinkerDispatch
    BackendSwitch -->|backend='fireworks'| FireworksWorkflow
    
    CommonInfra["Common Infrastructure<br/>- DataLoader<br/>- Tracking Logger<br/>- Checkpointing"]
    
    VerlAgent -.-> CommonInfra
    VerlWorkflow -.-> CommonInfra
    VerlSdk -.-> CommonInfra
    TinkerAgent -.-> CommonInfra
    TinkerWorkflow -.-> CommonInfra
    FireworksWorkflow -.-> CommonInfra
```

The dispatch logic is implemented in the `AgentTrainer` initialization, which creates backend-specific trainer instances based on the configuration. Each backend then provides specialized implementations for agent-based, workflow-based, or SDK-based training modes.

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:56-224](), [examples/math_tinker/train_math_tinker.py:19-47](), [rllm/trainer/verl/train_workflow_pipeline.py:60-180]()

---

## VERL Backend

The VERL (Versatile Reinforcement Learning) backend is designed for large-scale distributed training using Ray. It supports both FSDP (Fully Sharded Data Parallel) and Megatron parallelism strategies, with optimized memory management through parameter and optimizer offloading.

### Ray Worker Architecture

```mermaid
graph TB
    subgraph Driver["Driver Process<br/>train_agent_ppo.py"]
        TaskRunner["TaskRunner<br/>@ray.remote(num_cpus=1)"]
        RayInit["ray.init()<br/>get_ppo_ray_runtime_env()"]
    end
    
    subgraph RayCluster["Ray Cluster"]
        subgraph ActorRolloutPool["Actor/Rollout Pool<br/>RayWorkerGroup"]
            ActorWorker1["ActorRolloutRefWorker<br/>@ray.remote"]
            ActorWorker2["ActorRolloutRefWorker<br/>@ray.remote"]
            ActorWorkerN["..."]
            
            subgraph ActorWorker1
                ActorModel["Actor Model<br/>FSDP wrapped"]
                RolloutManager["AgentLoopManager<br/>vLLM servers"]
            end
        end
        
        subgraph CriticPool["Critic Pool<br/>RayWorkerGroup"]
            CriticWorker1["CriticWorker<br/>@ray.remote"]
            CriticWorker2["CriticWorker<br/>@ray.remote"]
            
            subgraph CriticWorker1
                CriticModel["Critic Model<br/>FSDP wrapped"]
            end
        end
        
        subgraph RefPool["Reference Pool<br/>RayWorkerGroup (optional)"]
            RefWorker["RefPolicyWorker<br/>@ray.remote"]
        end
        
        subgraph vLLMServers["vLLM Inference Servers"]
            vLLM1["vLLMReplica[0]<br/>HTTP Server"]
            vLLM2["vLLMReplica[1]<br/>HTTP Server"]
            vLLMN["..."]
        end
    end
    
    TaskRunner --> ActorRolloutPool
    TaskRunner --> CriticPool
    TaskRunner --> RefPool
    
    RolloutManager --> vLLM1
    RolloutManager --> vLLM2
    RolloutManager --> vLLMN
    
    ResourcePool["ResourcePoolManager<br/>GPU assignment"]
    ResourcePool -.-> ActorRolloutPool
    ResourcePool -.-> CriticPool
    ResourcePool -.-> RefPool
```

The VERL backend initializes Ray workers through the `ResourcePoolManager`, which allocates GPUs across different worker pools. Each `ActorRolloutRefWorker` contains both the policy model (for training) and a `AgentLoopManager` (for rollout generation). The critic model is hosted in separate workers to allow independent optimization.

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:98-149](), [rllm/trainer/verl/agent_ppo_trainer.py:62-88](), [verl/trainer/ppo/ray_trainer.py]()*

### Rollout Generation Flow

```mermaid
graph LR
    subgraph Driver["Driver Process"]
        Trainer["AgentPPOTrainer/<br/>AgentWorkflowPPOTrainer"]
        ExecutionEngine["AsyncAgentExecutionEngine/<br/>AgentWorkflowEngine"]
    end
    
    subgraph RayWorkers["Ray Workers"]
        ActorRollout["ActorRolloutRefWorker"]
        AsyncRolloutMgr["AsyncRolloutManager"]
    end
    
    subgraph vLLMLayer["vLLM Layer"]
        VerlEngine["VerlEngine<br/>rollout_engine.py"]
        ServerManager["AsyncLLMServerManager"]
        vLLMServer["vLLM HTTP Servers<br/>TokenOutput"]
    end
    
    Trainer --> ExecutionEngine
    ExecutionEngine --> VerlEngine
    
    VerlEngine --> ServerManager
    ServerManager --> vLLMServer
    
    vLLMServer -->|TokenOutput| ServerManager
    ServerManager -->|ModelOutput| VerlEngine
    VerlEngine -->|ModelOutput| ExecutionEngine
    
    ExecutionEngine -->|Episode/Trajectory| Trainer
    Trainer -->|DataProto| ActorRollout
```

During rollout generation, the execution engine (`AsyncAgentExecutionEngine` or `AgentWorkflowEngine`) calls the `VerlEngine`, which manages communication with vLLM servers through `AsyncLLMServerManager`. The vLLM servers return `TokenOutput` objects containing token IDs and log probabilities, which are converted to `ModelOutput` objects for agent consumption.

**Sources:** [rllm/engine/rollout/verl_engine.py:12-115](), [rllm/engine/agent_execution_engine.py:100-300](), [rllm/engine/agent_workflow_engine.py:24-189]()

### FSDP and Memory Optimization

The VERL backend uses PyTorch's FSDP (Fully Sharded Data Parallel) for model parallelism. Key optimizations include:

- **Parameter Offloading**: Model parameters are offloaded to CPU when not in use
- **Optimizer Offloading**: Optimizer states are offloaded to CPU to reduce GPU memory usage
- **Activation Checkpointing**: Intermediate activations are recomputed during backward pass
- **Gradient Accumulation**: Gradients are accumulated over multiple micro-batches

Configuration is controlled through `config.actor_rollout_ref.actor.strategy` (typically `"fsdp"` or `"fsdp2"`). The FSDP wrapping is handled automatically by the worker initialization in `ActorRolloutRefWorker.init_model()`.

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:99-124](), [verl/workers/fsdp_workers.py]()*

### Hybrid Engine Mode

VERL supports a "hybrid engine" mode where the actor (for training) and rollout (for inference) are hosted in separate worker groups. This is enabled by `config.actor_rollout_ref.hybrid_engine=True`. In hybrid mode:

- **Rollout Workers**: Host vLLM servers for fast inference
- **Actor Workers**: Host FSDP-wrapped models for gradient updates
- **Separation Benefit**: Inference and training can use different parallelism strategies

For agent training, hybrid mode is mandatory (`assert self.config.actor_rollout_ref.hybrid_engine` in [agent_ppo_trainer.py:54]()). For workflow training, it's also required ([agent_workflow_trainer.py:88]()).

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:54](), [rllm/trainer/verl/agent_workflow_trainer.py:88]()

### Training Loop

The VERL training loop follows this sequence:

1. **Load Batch**: Sample batch from `DataLoader` and repeat for rollout count
2. **Initialize Environments**: Create agent and environment instances
3. **Generate Trajectories**: Execute agent-environment interactions using vLLM
4. **Transform to DataProto**: Tokenize and convert trajectories to VERL format
5. **Compute Log Probabilities**: Calculate actor and reference policy log probs
6. **Compute Values**: Use critic to estimate state values (if using critic)
7. **Compute Advantages**: Apply advantage estimation algorithm (GRPO/REINFORCE/GAE)
8. **Update Models**: Perform gradient updates on actor and critic
9. **Validation**: Periodically evaluate on validation set
10. **Checkpoint**: Save model weights and optimizer states

The loop is implemented in `AgentPPOTrainer.fit_agent()` for agent-based training and `AgentWorkflowPPOTrainer.fit_agent()` for workflow-based training.

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:126-454](), [rllm/trainer/verl/agent_workflow_trainer.py:128-499]()

---

## Tinker Backend

The Tinker backend is designed for single-machine or service-based training, using Tinker's remote training service. It avoids Ray overhead and is suitable for smaller-scale experiments or when using a managed Tinker service.

### Architecture Overview

```mermaid
graph TB
    subgraph UserProcess["User Process"]
        TrainScript["train_math_tinker.py"]
        TinkerAgentTrainer["TinkerAgentTrainer/<br/>TinkerWorkflowTrainer"]
        TinkerPolicyTrainer["TinkerPolicyTrainer<br/>tinker_policy_trainer.py"]
        ExecutionEngine["AsyncAgentExecutionEngine/<br/>AgentWorkflowEngine"]
    end
    
    subgraph TinkerService["Tinker Service<br/>(local or remote)"]
        ServiceClient["tinker.ServiceClient<br/>base_url"]
        TrainingClient["LoRA Training Client<br/>create_lora_training_client_async()"]
        SamplingClient["Sampling Client<br/>save_weights_for_sampler_async()"]
    end
    
    subgraph Components["Tinker Components"]
        AdvComputer["TinkerAdvantageComputer<br/>advantage computation"]
        TrajFilter["TinkerTrajectoryFilter<br/>filtering logic"]
        DataProcessor["process_episodes()<br/>Episode → Datum conversion"]
    end
    
    TrainScript --> TinkerAgentTrainer
    TinkerAgentTrainer --> TinkerPolicyTrainer
    TinkerAgentTrainer --> ExecutionEngine
    
    TinkerPolicyTrainer --> ServiceClient
    ServiceClient --> TrainingClient
    ServiceClient --> SamplingClient
    
    TinkerPolicyTrainer --> AdvComputer
    TinkerPolicyTrainer --> TrajFilter
    TinkerPolicyTrainer --> DataProcessor
    
    ExecutionEngine --> SamplingClient
```

The Tinker backend consists of:

- **TinkerAgentTrainer/TinkerWorkflowTrainer**: High-level trainer managing the training loop
- **TinkerPolicyTrainer**: Handles gradient updates and checkpoint management
- **ServiceClient**: Communication with Tinker service (local or remote)
- **Data Processors**: Convert episodes to Tinker's `Datum` format

**Sources:** [rllm/trainer/tinker/tinker_agent_trainer.py:40-125](), [rllm/trainer/tinker/tinker_policy_trainer.py:29-275](), [rllm/trainer/tinker/tinker_workflow_trainer.py:32-214]()

### Streaming Training Pipeline

Tinker uses a streaming architecture to overlap trajectory generation with model training:

```mermaid
graph LR
    subgraph Pipeline["Streaming Pipeline"]
        GenStart["Start Generation"]
        
        subgraph Minibatch1["Minibatch 1"]
            Gen1["Generate Episodes<br/>async generator"]
            Train1["Train on Minibatch<br/>step(episodes, optimizer_step=False)"]
        end
        
        subgraph Minibatch2["Minibatch 2"]
            Gen2["Generate Episodes<br/>async generator"]
            Train2["Train on Minibatch<br/>step(episodes, optimizer_step=False)"]
        end
        
        subgraph MinibatchN["Minibatch N"]
            GenN["Generate Episodes<br/>async generator"]
            TrainN["Train on Minibatch<br/>step(episodes, optimizer_step=False)"]
        end
        
        OptimStep["Optimizer Step<br/>optim_step_future()"]
        SaveSampler["Save Sampler<br/>save_checkpoint_async()"]
    end
    
    GenStart --> Gen1
    Gen1 --> Train1
    Train1 --> Gen2
    Gen2 --> Train2
    Train2 --> GenN
    GenN --> TrainN
    TrainN --> OptimStep
    OptimStep --> SaveSampler
```

The key insight is that `TinkerPolicyTrainer.step()` is called with `optimizer_step=False` for each minibatch, accumulating gradients. Only after all minibatches are processed does `optim_step_future()` apply the accumulated gradients. This allows training to begin while generation is still in progress.

**Sources:** [rllm/trainer/tinker/tinker_agent_trainer.py:208-237](), [rllm/trainer/tinker/tinker_policy_trainer.py:158-225]()

### Episode to Datum Conversion

Tinker uses its own data format (`tinker.Datum`) for training. The conversion process is handled by `process_episodes()`:

```mermaid
graph TB
    Episodes["Episodes<br/>List[Episode]"]
    
    Filter["TinkerTrajectoryFilter<br/>remove invalid episodes"]
    
    Group["Group by UID<br/>TrajectoryGroup"]
    
    Advantages["TinkerAdvantageComputer<br/>compute_grpo_advantages()"]
    
    Convert["Convert to Datum<br/>trajectory_to_datum()"]
    
    Datums["Datums<br/>List[tinker.Datum]"]
    
    Episodes --> Filter
    Filter --> Group
    Group --> Advantages
    Advantages --> Convert
    Convert --> Datums
    
    subgraph DatumFields["Datum Fields"]
        PromptIDs["prompt_ids: List[int]"]
        CompletionIDs["completion_ids: List[int]"]
        Logprobs["logprobs: List[float]"]
        Advantages2["advantages: List[float]"]
    end
    
    Convert --> DatumFields
```

Each `Datum` contains:
- **prompt_ids**: Tokenized prompt
- **completion_ids**: Tokenized completion
- **logprobs**: Log probabilities from rollout
- **advantages**: Computed advantages (per-token for distillation, per-sequence otherwise)

The conversion handles both single-step and multi-step trajectories, concatenating steps as needed.

**Sources:** [rllm/trainer/tinker/tinker_data_processor.py:142-347](), [rllm/trainer/tinker/tinker_policy_trainer.py:158-225]()

### Checkpoint Management

Tinker manages two types of checkpoints:

1. **State Checkpoints**: Full training state (model, optimizer, schedule)
   - Saved every `save_freq` batches
   - Used for resuming training
   - Path format: `tinker://{uuid}/weights/{batch:06d}`

2. **Sampler Checkpoints**: Weights for inference only
   - Saved after every batch
   - Used for rollout generation
   - Path format: `tinker://{uuid}/sampler_weights/{batch:06d}`

Resume logic is handled in `TinkerPolicyTrainer.initialize_async()`:

```python
# Resume from Tinker model ID
resume_info = {
    "state_path": "tinker://uuid/weights/000060",
    "sampler_path": "tinker://uuid/sampler_weights/000060",
    "batch": 60
}
training_client = await service_client.create_training_client_from_state_async(
    resume_info["state_path"]
)
start_batch = resume_info["batch"] + 1  # Resume from next batch
```

**Sources:** [rllm/trainer/tinker/tinker_policy_trainer.py:64-154](), [rllm/trainer/tinker/tinker_agent_trainer.py:282-301]()

### Distillation Support

Tinker supports knowledge distillation where a student model learns from a teacher model's token-level log probabilities:

```mermaid
graph LR
    StudentRollout["Student Rollout<br/>completion_ids + logprobs"]
    
    TeacherEngine["OpenAIEngine<br/>teacher_rollout_args"]
    
    Alignment["Token Alignment<br/>align_and_compute_teacher_logprobs()"]
    
    PerTokenAdv["Per-Token Advantages<br/>teacher_lp - student_lp"]
    
    StudentRollout --> Alignment
    TeacherEngine --> Alignment
    Alignment --> PerTokenAdv
    
    subgraph AdvMode["Advantage Mode"]
        Standard["Standard: per-sequence advantage"]
        Distill["Distillation: per-token advantage"]
    end
    
    PerTokenAdv -.->|adv_estimator='distill'| Distill
```

When `algorithm.adv_estimator='distill'`, the system:
1. Generates rollouts with student model
2. Queries teacher model with same prompts (using `teacher_rollout_args.model`)
3. Aligns teacher/student tokens (handling tokenizer differences)
4. Computes per-token advantages: `teacher_logprob - student_logprob`

This provides fine-grained learning signal compared to sequence-level rewards.

**Sources:** [rllm/trainer/tinker/tinker_policy_trainer.py:156-190](), [rllm/trainer/tinker/tinker_data_processor.py:111-130]()

---

## Fireworks Backend

The Fireworks backend uses the Fireworks AI API for inference while performing training locally with Ray. It's designed for users who want to leverage Fireworks' managed inference infrastructure without hosting their own vLLM servers.

### Architecture

```mermaid
graph TB
    subgraph RayDriver["Ray Driver Process"]
        TaskRunner["PipelineTaskRunner<br/>@ray.remote"]
        Trainer["FireworksAgentWorkflowPPOTrainer"]
        WorkflowEngine["AgentWorkflowEngine"]
    end
    
    subgraph RayWorkers["Ray Actor Workers"]
        ActorWorker1["Actor Worker 1<br/>FSDP model"]
        ActorWorker2["Actor Worker 2<br/>FSDP model"]
        ActorWorkerN["..."]
    end
    
    subgraph FireworksAPI["Fireworks AI"]
        Deployment["Model Deployment<br/>deployment_id"]
        APIEndpoint["Inference API<br/>fireworks.ai"]
    end
    
    TaskRunner --> Trainer
    Trainer --> WorkflowEngine
    Trainer --> ActorWorker1
    Trainer --> ActorWorker2
    Trainer --> ActorWorkerN
    
    WorkflowEngine --> FireworksEngine["FireworksEngine<br/>fireworks_engine.py"]
    FireworksEngine --> Deployment
    Deployment --> APIEndpoint
    
    APIEndpoint -->|Completions| FireworksEngine
    FireworksEngine -->|Episodes| Trainer
```

The Fireworks backend:
- Uses Ray only for actor training (CPU/GPU nodes)
- Delegates all inference to Fireworks API
- Supports only workflow-based training (not direct agent-environment)
- Requires a Fireworks deployment ID in configuration

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:42-127](), [rllm/engine/rollout/fireworks_engine.py]()*

### Configuration

Key Fireworks-specific configuration parameters:

```yaml
fireworks:
  deployment_id: null  # Required: Fireworks deployment ID
  model_id_prefix: test-model
  concurrency: 32  # Parallel inference requests
  return_token_ids: true  # Get token IDs from API
```

The `deployment_id` must be created through the Fireworks console before training. The `concurrency` parameter controls how many parallel requests are sent to the Fireworks API.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:85-89](), [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:102-114]()

### Limitations

The Fireworks backend has several constraints:

- **Workflow-only**: Does not support direct agent-environment training
- **No hybrid engine**: Actor and rollout are not separated
- **API rate limits**: Subject to Fireworks API quotas
- **Network latency**: Inference latency includes network round-trips
- **Token ID support**: Requires `return_token_ids=True` in sampling params

These limitations make it best suited for prototyping or cases where local GPU resources are unavailable.

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:68-96]()

---

## Backend Configuration Mapping

The following table shows how configuration parameters map across backends:

| Parameter | VERL | Tinker | Fireworks | Description |
|-----------|------|--------|-----------|-------------|
| `model.name` | ✓ | ✓ | ✓ | Base model path/name |
| `model.lora_rank` | ✓ | ✓ | N/A | LoRA rank (Tinker only) |
| `data.train_batch_size` | ✓ | ✓ | ✓ | Training batch size |
| `data.max_prompt_length` | ✓ | ✓ | ✓ | Max prompt tokens |
| `data.max_response_length` | ✓ | ✓ | ✓ | Max completion tokens |
| `algorithm.adv_estimator` | ✓ | ✓ | ✓ | GRPO/REINFORCE/distill |
| `algorithm.gamma` | ✓ | ✓ | ✓ | Discount factor |
| `algorithm.kl_penalty` | ✓ | N/A | ✓ | KL divergence penalty |
| `training.learning_rate` | N/A | ✓ | N/A | Tinker-specific LR |
| `training.group_size` | N/A | ✓ | N/A | Tinker rollout grouping |
| `actor_rollout_ref.rollout.n` | ✓ | N/A | ✓ | VERL rollout count |
| `actor_rollout_ref.rollout.temperature` | ✓ | N/A | ✓ | VERL sampling temp |
| `sampling.temperature` | N/A | ✓ | N/A | Tinker sampling temp |
| `fireworks.deployment_id` | N/A | N/A | ✓ | Fireworks deployment |
| `tinker_base_url` | N/A | ✓ | N/A | Tinker service URL |

Note that Tinker uses `training.*` and `sampling.*` namespaces, while VERL uses `actor_rollout_ref.*` for most parameters. This reflects the different architectural approaches.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:9-94](), [rllm/trainer/config/tinker_rl_trainer.yaml:1-88]()

---

## Backend Selection Guide

### When to Use VERL

**Best for:**
- Large models (>70B parameters)
- Multi-node distributed training
- Maximum throughput requirements
- Full control over training infrastructure

**Requirements:**
- Ray cluster setup
- Multiple GPUs (minimum 2 for actor + rollout)
- vLLM or SGLang installation
- Networking between nodes

**Trade-offs:**
- Complex setup and debugging
- Requires DevOps expertise
- High infrastructure cost

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:29-47]()

### When to Use Tinker

**Best for:**
- Rapid prototyping and iteration
- Single-machine experiments
- Managed service deployments
- Simplified development workflow

**Requirements:**
- Single GPU or CPU (local mode)
- Tinker service access (remote mode)
- No Ray or distributed setup

**Trade-offs:**
- Limited scalability
- Single-node only
- Requires Tinker service for remote mode

**Sources:** [rllm/trainer/tinker/tinker_agent_trainer.py:48-88]()

### When to Use Fireworks

**Best for:**
- No local GPU access
- Quick experimentation
- Workflow-based training only
- API-based deployments

**Requirements:**
- Fireworks account and deployment
- CPU-only Ray cluster (for actor training)
- Network connectivity to Fireworks API

**Trade-offs:**
- API rate limits and costs
- Network latency for inference
- Workflow-only (no agent-environment support)
- Less control over inference

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:42-127]()

---

## Common Training Patterns

### Switching Backends

To switch between backends, change the `backend` parameter and adjust configuration accordingly:

```python
# VERL backend
trainer = AgentTrainer(
    config=verl_config,  # agent_ppo_trainer.yaml
    agent_class=MyAgent,
    env_class=MyEnv,
    backend="verl"
)

# Tinker backend
trainer = AgentTrainer(
    config=tinker_config,  # tinker_rl_trainer.yaml
    agent_class=MyAgent,
    env_class=MyEnv,
    backend="tinker"
)
```

Configuration files are backend-specific but share common sections (`data`, `algorithm`, `trainer`). Backend-specific sections (`actor_rollout_ref` for VERL, `training` for Tinker) must be adjusted when switching.

**Sources:** [examples/math_tinker/train_math_tinker.py:35-47]()

### Resuming Training

Each backend has different checkpoint formats:

**VERL:**
```python
# Automatic resume from config.trainer.default_local_dir
trainer._load_checkpoint()
```

**Tinker:**
```yaml
# Resume from local checkpoint
trainer:
  default_local_dir: /path/to/checkpoints

# Or from Tinker model ID
trainer:
  resume_from_tinker_id: 'tinker://uuid/weights/000060'
```

**Fireworks:**
```python
# Same as VERL (uses Ray checkpointing)
trainer._load_checkpoint()
```

**Sources:** [rllm/trainer/tinker/tinker_policy_trainer.py:64-154](), [rllm/trainer/verl/agent_ppo_trainer.py:142]()

---

## Implementation Details

### Ray Runtime Environment

VERL backend uses a custom Ray runtime environment defined in `get_ppo_ray_runtime_env()`:

```python
runtime_env = {
    "env_vars": {
        "TOKENIZERS_PARALLELISM": "true",
        "NCCL_DEBUG": "WARN",
        "VLLM_LOGGING_LEVEL": "INFO",
        "VLLM_ALLOW_RUNTIME_LORA_UPDATING": "True",
        # Forwarded from driver process:
        "CUDA_*", "TORCH_*", "NCCL_*", "VLLM_*"
    }
}
```

Environment variables matching specific prefixes are forwarded from the driver to Ray workers, ensuring consistent CUDA/NCCL configuration across the cluster.

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:33-37](), [rllm/trainer/verl/ray_runtime_env.py]()*

### Advantage Computation Equivalence

All backends implement equivalent advantage computation algorithms despite using different code paths:

| Algorithm | VERL | Tinker | Description |
|-----------|------|--------|-------------|
| GRPO | `compute_advantage(adv_estimator='grpo')` | `TinkerAdvantageComputer.compute_grpo_advantages()` | Reward - mean(group) |
| REINFORCE | `compute_advantage(adv_estimator='reinforce')` | `TinkerAdvantageComputer.compute_reinforce_advantages()` | Reward (no baseline) |
| Distillation | Per-token in workflow trainer | `TinkerAdvantageComputer.compute_distill_advantages_per_token()` | teacher_lp - student_lp |

The computation is mathematically equivalent but implemented differently due to the different data flow architectures.

**Sources:** [verl/trainer/ppo/ray_trainer.py]()*, [rllm/trainer/tinker/tinker_data_processor.py:38-131]()

### Data Format Transformation

Each backend uses a different internal data format:

**VERL:** `DataProto`
- Contains tensors (`input_ids`, `attention_mask`, `response_mask`, etc.)
- Contains non-tensors (`episode_ids`, `trajectory_ids`, `step_ids`, etc.)
- Used throughout the VERL training pipeline

**Tinker:** `tinker.Datum`
- Simple format: `prompt_ids`, `completion_ids`, `logprobs`, `advantages`
- Flat structure without nested episodes/trajectories
- Directly consumed by Tinker's training client

**Fireworks:** `DataProto` (same as VERL)
- Inherits from `AgentWorkflowPPOTrainer`
- Uses VERL's data structures internally

The transformation from `Episode` objects to backend-specific formats is handled by:
- VERL: `AgentWorkflowEngine.transform_results_for_verl()` 
- Tinker: `process_episodes()` in `tinker_data_processor.py`

**Sources:** [rllm/engine/agent_workflow_engine.py:218-474](), [rllm/trainer/tinker/tinker_data_processor.py:142-347]()

---

# Page: VERL Backend

# VERL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Purpose and Scope

The VERL Backend is RLLM's distributed training system designed for large-scale PPO-based reinforcement learning on multi-GPU and multi-node clusters. It leverages the [VERL library](https://github.com/volcengine/verl) (v0.6.1) and Ray for distributed orchestration, supports FSDP/Megatron model parallelism, and uses vLLM or SGLang for high-throughput inference during rollout generation.

This page covers the VERL backend's architecture, Ray infrastructure, worker groups, and training loop. For information about other backends, see Tinker Backend ([3.2](#3.2)) and Fireworks Backend ([3.3](#3.3)). For the unified trainer interface that dispatches to backends, see Agent Trainer ([2.5](#2.5)).

**Sources:** [README.md:68-75](), [rllm/trainer/verl/train_agent_ppo.py:1-228](), [pyproject.toml:74-81]()

---

## Architecture Overview

The VERL backend consists of four main components:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Ray Infrastructure** | Distributed orchestration and resource management | `TaskRunner`, `ResourcePoolManager`, `RayWorkerGroup` |
| **Training Orchestration** | PPO training loop for agent/workflow patterns | `AgentPPOTrainer`, `AgentWorkflowPPOTrainer` |
| **Worker Groups** | Specialized roles for training and inference | `ActorRolloutRefWorker`, `CriticWorker`, `AsyncActorRolloutRefWorker` |
| **Rollout Engine** | LLM inference via vLLM/SGLang | `VerlEngine`, `AsyncRolloutManager`, `AgentLoopManager` |

```mermaid
graph TB
    subgraph "Entry Point"
        TrainScript["train_agent_ppo.py<br/>main()"]
        TaskRunner["TaskRunner<br/>@ray.remote"]
    end
    
    subgraph "Training Orchestration"
        AgentPPOTrainer["AgentPPOTrainer<br/>fit_agent()"]
        AgentWorkflowPPOTrainer["AgentWorkflowPPOTrainer<br/>fit_agent()"]
    end
    
    subgraph "Ray Infrastructure"
        RayInit["ray.init()<br/>get_ppo_ray_runtime_env()"]
        ResourcePoolManager["ResourcePoolManager<br/>GPU allocation"]
        WorkerGroups["Worker Groups<br/>actor_rollout_wg<br/>critic_wg<br/>ref_policy_wg"]
    end
    
    subgraph "Worker Implementations"
        ActorWorker["ActorRolloutRefWorker<br/>FSDP/Megatron"]
        CriticWorker["CriticWorker<br/>Value function"]
        AsyncWorker["AsyncActorRolloutRefWorker<br/>Async rollout"]
    end
    
    subgraph "Rollout System"
        VerlEngine["VerlEngine<br/>get_model_response()"]
        AgentLoopManager["AgentLoopManager<br/>rollout_replicas"]
        ServerManager["AsyncLLMServerManager<br/>vLLM/SGLang"]
    end
    
    subgraph "Execution Engines"
        AgentExecEngine["AsyncAgentExecutionEngine<br/>Agent-Env interaction"]
        WorkflowEngine["AgentWorkflowEngine<br/>Workflow execution"]
    end
    
    TrainScript --> RayInit
    TrainScript --> TaskRunner
    TaskRunner --> AgentPPOTrainer
    TaskRunner --> AgentWorkflowPPOTrainer
    
    AgentPPOTrainer --> AgentExecEngine
    AgentWorkflowPPOTrainer --> WorkflowEngine
    
    AgentPPOTrainer --> ResourcePoolManager
    AgentWorkflowPPOTrainer --> ResourcePoolManager
    
    ResourcePoolManager --> WorkerGroups
    WorkerGroups --> ActorWorker
    WorkerGroups --> CriticWorker
    WorkerGroups --> AsyncWorker
    
    AgentExecEngine --> VerlEngine
    WorkflowEngine --> VerlEngine
    
    VerlEngine --> AgentLoopManager
    AgentLoopManager --> ServerManager
```

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:24-54](), [rllm/trainer/verl/agent_ppo_trainer.py:33-88](), [rllm/trainer/verl/agent_workflow_trainer.py:40-123]()

---

## Ray Infrastructure and Initialization

### Ray Runtime Environment

The VERL backend requires a carefully configured Ray runtime environment to forward essential environment variables to worker processes. The `get_ppo_ray_runtime_env()` function sets up this environment:

```mermaid
graph LR
    EnvVars["Environment Variables<br/>VLLM_*, CUDA_*, NCCL_*<br/>TORCH_*, HF_*, etc."]
    ForwardPrefixes["FORWARD_PREFIXES<br/>_get_forwarded_env_vars()"]
    RuntimeEnv["Ray Runtime Env<br/>env_vars dict"]
    WorkerProc["Worker Processes<br/>verl_patch_hook.setup"]
    
    EnvVars --> ForwardPrefixes
    ForwardPrefixes --> RuntimeEnv
    RuntimeEnv --> WorkerProc
```

The `PPO_RAY_RUNTIME_ENV` dictionary defines default environment variables and a worker setup hook:

- **Default Environment Variables** ([rllm/trainer/verl/ray_runtime_env.py:4-18]()):
  - `TOKENIZERS_PARALLELISM`: Enables parallel tokenization
  - `VLLM_USE_V1`: Enables vLLM v1 API
  - `NCCL_CUMEM_ENABLE=0`: Disables NCCL memory pooling to prevent synchronization issues
  - `CUDA_DEVICE_MAX_CONNECTIONS=1`: Reduces CUDA MPS overhead

- **Forwarded Prefixes** ([rllm/trainer/verl/ray_runtime_env.py:20-37]()):
  The system forwards environment variables with prefixes: `VLLM_`, `SGL_`, `SGLANG_`, `HF_`, `TOKENIZERS_`, `DATASETS_`, `TORCH_`, `PYTORCH_`, `DEEPSPEED_`, `MEGATRON_`, `NCCL_`, `CUDA_`, `CUBLAS_`, `CUDNN_`, `NV_`, `NVIDIA_`

- **Exclusion Mechanism** ([rllm/trainer/verl/ray_runtime_env.py:40-68]()):
  Use `RLLM_EXCLUDE` environment variable to exclude specific variables or prefix patterns:
  ```bash
  RLLM_EXCLUDE=VLLM*,CUDA*,NCCL_IB_DISABLE
  ```

**Sources:** [rllm/trainer/verl/ray_runtime_env.py:1-78](), [tests/trainer/verl/test_ray_runtime_env.py:1-240]()

### TaskRunner and Ray Initialization

Training is orchestrated through a `TaskRunner` Ray actor ([rllm/trainer/verl/train_agent_ppo.py:55-224]()):

```mermaid
graph TB
    Main["main()<br/>@hydra.main"]
    RayInit["ray.init()<br/>runtime_env"]
    TaskRunner["@ray.remote<br/>TaskRunner"]
    RunMethod["TaskRunner.run()<br/>config, workflow_class, etc."]
    
    subgraph "TaskRunner.run() Responsibilities"
        LoadModel["Load model & tokenizer<br/>hf_tokenizer, hf_processor"]
        WorkerClasses["Select worker classes<br/>FSDP/Megatron"]
        RoleMapping["Create role_worker_mapping<br/>ActorRollout, Critic, RefPolicy"]
        ResourcePool["ResourcePoolManager<br/>GPU allocation"]
        InitTrainer["Initialize Trainer<br/>AgentPPOTrainer or<br/>AgentWorkflowPPOTrainer"]
        FitAgent["trainer.fit_agent()<br/>Training loop"]
    end
    
    Main --> RayInit
    RayInit --> TaskRunner
    TaskRunner --> RunMethod
    RunMethod --> LoadModel
    LoadModel --> WorkerClasses
    WorkerClasses --> RoleMapping
    RoleMapping --> ResourcePool
    ResourcePool --> InitTrainer
    InitTrainer --> FitAgent
```

The `TaskRunner.run()` method ([rllm/trainer/verl/train_agent_ppo.py:63-224]()):

1. **Model and Tokenizer Loading** ([lines 87-95]()): Uses `copy_to_local()` to download checkpoints and initializes tokenizer/processor
2. **Worker Class Selection** ([lines 99-125]()): Chooses between FSDP and Megatron worker implementations based on `config.actor_rollout_ref.actor.strategy`
3. **Role-Worker Mapping** ([lines 130-133]()): Maps roles to Ray remote classes:
   - `Role.ActorRollout` → `ActorRolloutRefWorker` or `AsyncActorRolloutRefWorker`
   - `Role.Critic` → `CriticWorker`
   - `Role.RefPolicy` → `ActorRolloutRefWorker` (if KL penalty enabled)
4. **Resource Pool Management** ([lines 138-149]()): Defines GPU allocation across nodes
5. **Trainer Instantiation** ([lines 157-217]()): Creates appropriate trainer based on workflow/agent pattern

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:55-224](), [rllm/trainer/verl/agent_ppo_trainer.py:33-88]()

---

## Worker Groups and Resource Management

### Resource Pool Specification

The `ResourcePoolManager` allocates GPUs to worker groups ([rllm/trainer/verl/train_agent_ppo.py:138-144]()):

```python
resource_pool_spec = {
    global_pool_id: [config.trainer.n_gpus_per_node] * config.trainer.nnodes,
}
mapping = {
    Role.ActorRollout: global_pool_id,
    Role.Critic: global_pool_id,
    Role.RefPolicy: global_pool_id,  # If KL penalty enabled
}
```

This creates a single global pool where all worker roles share the available GPUs. The actual GPU assignment happens when `RayWorkerGroup` instances are created.

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:136-149]()

### Worker Group Lifecycle

The `RayPPOTrainer.init_workers()` method (inherited by both `AgentPPOTrainer` and `AgentWorkflowPPOTrainer`) creates worker groups:

```mermaid
graph TB
    InitWorkers["init_workers()"]
    
    subgraph "Worker Group Creation"
        ActorGroup["actor_rollout_wg<br/>RayWorkerGroup"]
        CriticGroup["critic_wg<br/>RayWorkerGroup<br/>(optional)"]
        RefGroup["ref_policy_wg<br/>RayWorkerGroup<br/>(optional)"]
    end
    
    subgraph "Worker Initialization"
        InitModel["init_model()<br/>Load checkpoint"]
        InitOptim["init_optimizer()<br/>Setup optimizers"]
        InitFSDP["Apply FSDP wrapping<br/>Param/optimizer offload"]
    end
    
    subgraph "Rollout Components"
        AsyncRolloutMgr["async_rollout_manager<br/>AgentLoopManager"]
        RolloutReplicas["rollout_replicas<br/>vLLM/SGLang servers"]
        VerlEngineInit["VerlEngine<br/>AsyncLLMServerManager"]
    end
    
    InitWorkers --> ActorGroup
    InitWorkers --> CriticGroup
    InitWorkers --> RefGroup
    
    ActorGroup --> InitModel
    CriticGroup --> InitModel
    RefGroup --> InitModel
    
    InitModel --> InitOptim
    InitOptim --> InitFSDP
    
    ActorGroup --> AsyncRolloutMgr
    AsyncRolloutMgr --> RolloutReplicas
    RolloutReplicas --> VerlEngineInit
```

Key worker initialization steps:

1. **Actor/Rollout Group** ([rllm/trainer/verl/agent_ppo_trainer.py:62-88]()):
   - Creates `actor_rollout_wg` with `AsyncActorRolloutRefWorker` instances
   - Initializes `AsyncAgentExecutionEngine` or `AgentWorkflowEngine`
   - Sets up `async_rollout_manager` (AgentLoopManager) with rollout replicas

2. **Critic Group** (optional, [verl source code]()):
   - Creates `critic_wg` with `CriticWorker` instances if `use_critic=True`
   - Used for value function estimation in advantage computation

3. **Reference Policy Group** (optional):
   - Creates `ref_policy_wg` if KL penalty is enabled
   - Used to compute reference log probabilities for KL divergence

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:62-88](), [rllm/trainer/verl/agent_workflow_trainer.py:98-126]()

---

## Training Loop Architecture

### AgentPPOTrainer Training Loop

The `AgentPPOTrainer.fit_agent()` method implements the PPO training loop for direct agent-environment interactions:

```mermaid
graph TB
    Start["fit_agent()"]
    LoadCheckpoint["_load_checkpoint()"]
    Validate["_validate_agent()<br/>(if val_before_train)"]
    
    subgraph "Per Epoch"
        LoadBatch["DataLoader batch"]
        InitEnvAgent["init_envs_and_agents()<br/>Create env/agent instances"]
        
        subgraph "Trajectory Generation"
            GenMode{"Stepwise?"}
            GenSteps["generate_agent_steps()<br/>Multi-step trajectories"]
            GenTraj["generate_agent_trajectory()<br/>Single trajectory"]
        end
        
        subgraph "Advantage Computation"
            ComputeValues["critic_wg.compute_values()<br/>(if use_critic)"]
            ComputeLogProbs["actor_rollout_wg.compute_log_prob()<br/>Old log probs"]
            ComputeRef["ref_policy_wg.compute_ref_log_prob()<br/>(if use_reference_policy)"]
            ComputeAdv["compute_advantage()<br/>GRPO/REINFORCE/GAE"]
        end
        
        subgraph "Model Updates"
            UpdateCritic["critic_wg.update_critic()"]
            UpdateActor["actor_rollout_wg.update_actor()"]
        end
        
        SaveCkpt["_save_checkpoint()<br/>(periodic)"]
        ValidateStep["_validate_agent()<br/>(periodic)"]
    end
    
    Start --> LoadCheckpoint
    LoadCheckpoint --> Validate
    Validate --> LoadBatch
    LoadBatch --> InitEnvAgent
    InitEnvAgent --> GenMode
    GenMode -->|enable| GenSteps
    GenMode -->|disable| GenTraj
    GenSteps --> ComputeValues
    GenTraj --> ComputeValues
    ComputeValues --> ComputeLogProbs
    ComputeLogProbs --> ComputeRef
    ComputeRef --> ComputeAdv
    ComputeAdv --> UpdateCritic
    UpdateCritic --> UpdateActor
    UpdateActor --> SaveCkpt
    SaveCkpt --> ValidateStep
    ValidateStep --> LoadBatch
```

Key training loop phases:

1. **Environment/Agent Initialization** ([rllm/trainer/verl/agent_ppo_trainer.py:90-124]()):
   - Creates environment instances from `extra_info` in batch
   - Creates agent instances with configured parameters
   - Uses `ThreadPoolExecutor` for parallel initialization

2. **Trajectory Generation** ([rllm/trainer/verl/agent_ppo_trainer.py:176-188]()):
   - If `stepwise_advantage.enable=True`: Calls `generate_agent_steps()` for multi-step trajectories
   - Otherwise: Calls `generate_agent_trajectory()` for single-step trajectories
   - Uses `AsyncAgentExecutionEngine` for async rollout

3. **Rejection Sampling** ([rllm/trainer/verl/agent_ppo_trainer.py:210-257]()):
   - Groups rewards by `uid`
   - Filters out episodes where all rollouts failed or all succeeded
   - Ensures batch size is divisible by world size

4. **Advantage Computation** ([rllm/trainer/verl/agent_ppo_trainer.py:383-392]()):
   - Computes old log probabilities from current policy
   - Computes reference log probabilities (if KL penalty enabled)
   - Computes advantages using specified estimator (GRPO/REINFORCE/GAE)

5. **Model Updates** ([rllm/trainer/verl/agent_ppo_trainer.py:414-427]()):
   - Updates critic network (if `use_critic=True`)
   - Updates actor network with PPO clipped objective
   - Implements critic warmup

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:126-455]()

### AgentWorkflowPPOTrainer Training Loop

The `AgentWorkflowPPOTrainer.fit_agent()` method implements training for workflow-based agents:

```mermaid
graph TB
    Start["fit_agent()"]
    LoadCheckpoint["_load_checkpoint()"]
    Validate["_validate_agent()<br/>(if val_before_train)"]
    
    subgraph "Per Epoch"
        LoadBatch["DataLoader batch"]
        
        subgraph "Trajectory Generation"
            GenTrajs["generate_trajectories()<br/>AgentWorkflowEngine"]
            ExecuteTasks["execute_tasks_verl()<br/>Async workflow execution"]
            Transform["transform_results_for_verl()<br/>Episodes → DataProto"]
        end
        
        subgraph "Rejection Sampling"
            GroupByUID["Group by task_ids"]
            CheckSolveRate["Check solve_all/solve_none"]
            FilterBatch["Filter and accumulate"]
        end
        
        subgraph "Advantage Computation"
            ComputeOldLogProbs["actor_rollout_wg.compute_log_prob()"]
            ComputeRefLogProbs["ref_policy_wg.compute_ref_log_prob()<br/>(optional)"]
            ComputeValues["critic_wg.compute_values()<br/>(optional)"]
            ComputeAdv["compute_advantage()"]
        end
        
        subgraph "Model Updates"
            UpdateCritic["critic_wg.update_critic()"]
            UpdateActor["actor_rollout_wg.update_actor()"]
        end
        
        ValidateStep["_validate_agent()<br/>(periodic)"]
        SaveCkpt["_save_checkpoint()<br/>(periodic)"]
    end
    
    Start --> LoadCheckpoint
    LoadCheckpoint --> Validate
    Validate --> LoadBatch
    LoadBatch --> GenTrajs
    GenTrajs --> ExecuteTasks
    ExecuteTasks --> Transform
    Transform --> GroupByUID
    GroupByUID --> CheckSolveRate
    CheckSolveRate --> FilterBatch
    FilterBatch --> ComputeOldLogProbs
    ComputeOldLogProbs --> ComputeRefLogProbs
    ComputeRefLogProbs --> ComputeValues
    ComputeValues --> ComputeAdv
    ComputeAdv --> UpdateCritic
    UpdateCritic --> UpdateActor
    UpdateActor --> ValidateStep
    ValidateStep --> SaveCkpt
    SaveCkpt --> LoadBatch
```

Key differences from `AgentPPOTrainer`:

1. **Workflow Execution** ([rllm/trainer/verl/agent_workflow_trainer.py:187-197]()):
   - Uses `AgentWorkflowEngine.execute_tasks_verl()` instead of `AsyncAgentExecutionEngine`
   - Workflows orchestrate multiple agents/phases (e.g., Solver-Judge)
   - Returns episodes with multiple trajectories

2. **Episode-Level Rejection Sampling** ([rllm/trainer/verl/agent_workflow_trainer.py:199-263]()):
   - Rejection sampling operates at episode level (task_ids) rather than trajectory level
   - Accumulates batches until `solve_partial >= train_batch_size`
   - Randomly selects tasks for training batch

3. **Stepwise Advantage Broadcasting** ([rllm/trainer/verl/agent_workflow_trainer.py:265-292]()):
   - Separates last steps from intermediate steps
   - Computes advantages on last steps only
   - Broadcasts advantages to intermediate steps

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:128-499]()

---

## VerlEngine for Rollout

The `VerlEngine` class provides LLM inference during trajectory generation via vLLM or SGLang:

```mermaid
graph TB
    VerlEngine["VerlEngine<br/>get_model_response()"]
    
    subgraph "Initialization"
        ConfigCheck["Verify rollout.name<br/>vllm or sglang"]
        RolloutMgr["rollout_manager<br/>AgentLoopManager"]
        ServerMgr["server_manager<br/>AsyncLLMServerManager"]
        ChatParser["chat_parser<br/>ChatTemplateParser"]
    end
    
    subgraph "Inference Pipeline"
        ParseMessages["chat_parser.parse()<br/>Format prompt"]
        Tokenize["tokenizer.encode()<br/>Get prompt_ids"]
        ProcessImages["processor.process_image_data()<br/>(if multimodal)"]
        CheckLength["Check max_prompt_length<br/>Raise TerminationEvent"]
        Generate["server_manager.generate()<br/>TokenOutput"]
        ParseCompletion["chat_parser.parse_completion()<br/>Extract reasoning/content"]
    end
    
    subgraph "Output"
        ModelOutput["ModelOutput<br/>text, content, reasoning<br/>tool_calls, logprobs<br/>prompt/completion_ids"]
    end
    
    VerlEngine --> ConfigCheck
    ConfigCheck --> RolloutMgr
    RolloutMgr --> ServerMgr
    ServerMgr --> ChatParser
    
    VerlEngine --> ParseMessages
    ParseMessages --> Tokenize
    Tokenize --> ProcessImages
    ProcessImages --> CheckLength
    CheckLength --> Generate
    Generate --> ParseCompletion
    ParseCompletion --> ModelOutput
```

### Key Methods and Functionality

**Initialization** ([rllm/engine/rollout/verl_engine.py:12-46]()):

- Accepts `AgentLoopManager` (rollout_manager) and creates `AsyncLLMServerManager`
- Verifies rollout backend is vllm or sglang
- Initializes `ChatTemplateParser` for model-specific formatting
- Configures train and validation sampling parameters

**get_model_response()** ([rllm/engine/rollout/verl_engine.py:48-106]()):

1. **Prompt Processing**:
   - Formats messages using `chat_parser.parse()` ([line 62]())
   - Tokenizes prompt to get `prompt_ids` ([line 63]())
   - Processes images if multimodal ([lines 65-74]())

2. **Length Enforcement**:
   - Checks prompt length against `max_prompt_length` ([lines 76-78]())
   - Raises `TerminationEvent(MAX_PROMPT_LENGTH_EXCEEDED)` if exceeded

3. **Generation**:
   - Calls `server_manager.generate()` with prompt_ids and sampling params ([line 80]())
   - Returns `TokenOutput` with token_ids and log_probs ([lines 81-82]())

4. **Completion Processing**:
   - Decodes completion_ids to text ([line 90]())
   - Parses completion using `chat_parser.parse_completion()` ([line 92]())
   - Extracts content, reasoning, and tool_calls ([lines 94-98]())

**Wake/Sleep Methods** ([rllm/engine/rollout/verl_engine.py:108-114]()):
- `wake_up()`: Activates all rollout replicas asynchronously
- `sleep()`: Deactivates all rollout replicas to free GPU memory

**Sources:** [rllm/engine/rollout/verl_engine.py:1-115](), [rllm/engine/rollout/rollout_engine.py:1-67]()

---

## FSDP Configuration and Memory Optimization

The VERL backend uses Fully Sharded Data Parallelism (FSDP) for distributed model training. Configuration is specified in the YAML config under `actor_rollout_ref.actor.fsdp_config`:

### FSDP Configuration Options

| Parameter | Purpose | Default | Memory Impact |
|-----------|---------|---------|---------------|
| `param_offload` | Offload parameters to CPU | `False` | High reduction |
| `optimizer_offload` | Offload optimizer states to CPU | `False` | High reduction |
| `gradient_offload` | Offload gradients to CPU | `False` | Medium reduction |
| `use_remove_padding` | Remove padding tokens | `True` | Medium reduction |
| `enable_gradient_checkpointing` | Recompute activations | `True` | High reduction |

**Example Configuration** ([examples/geo3k/train_geo3k.sh:26-40]()):

```yaml
actor_rollout_ref:
  actor:
    fsdp_config:
      param_offload: False      # Keep params on GPU for speed
      optimizer_offload: False  # Keep optimizer on GPU
    ulysses_sequence_parallel_size: 1  # Sequence parallelism
  rollout:
    tensor_model_parallel_size: 1  # Tensor parallelism for vLLM
    gpu_memory_utilization: 0.8    # Reserve GPU memory for vLLM
```

### Memory Optimization Strategy

```mermaid
graph LR
    subgraph "Training Phase"
        ActorGPU["Actor Model<br/>GPU Memory"]
        ActorCPU["Actor Model<br/>CPU Offload<br/>(if param_offload)"]
        OptimizerCPU["Optimizer States<br/>CPU Offload<br/>(if optimizer_offload)"]
        GradientCkpt["Gradient Checkpointing<br/>Recompute activations"]
    end
    
    subgraph "Rollout Phase"
        RolloutGPU["vLLM Server<br/>GPU Memory<br/>gpu_memory_utilization"]
        AsyncServer["Async Rollout<br/>Separate process"]
    end
    
    ActorGPU --> ActorCPU
    ActorGPU --> OptimizerCPU
    ActorGPU --> GradientCkpt
    
    RolloutGPU --> AsyncServer
```

**Memory Optimization Techniques**:

1. **Parameter Offloading** ([rllm/trainer/config/agent_ppo_trainer.yaml:26]()): Move model parameters to CPU during non-active phases
2. **Optimizer Offloading** ([rllm/trainer/config/agent_ppo_trainer.yaml:27]()): Store optimizer states (momentum, variance) on CPU
3. **Gradient Checkpointing**: Recompute activations during backward pass instead of storing them
4. **Remove Padding**: Eliminates padding tokens from computation using `use_remove_padding=True`
5. **Hybrid Engine**: Shares GPU between training (actor/critic) and inference (rollout) via async execution

**Sources:** [examples/geo3k/train_geo3k.sh:14-42](), [rllm/trainer/config/agent_ppo_trainer.yaml:1-94]()

---

## Configuration System

### Hydra Configuration Structure

The VERL backend uses Hydra for hierarchical configuration management. The base config is `agent_ppo_trainer.yaml`:

```mermaid
graph TB
    BaseConfig["ppo_trainer<br/>(from verl)"]
    AgentPPOConfig["agent_ppo_trainer.yaml<br/>RLLM overrides"]
    
    subgraph "Configuration Sections"
        Data["data.*<br/>batch_size, max_length"]
        ActorRolloutRef["actor_rollout_ref.*<br/>model, actor, rollout, ref"]
        Algorithm["algorithm.*<br/>adv_estimator, gamma, lam"]
        Trainer["trainer.*<br/>epochs, logging"]
        RLLM["rllm.*<br/>agent, env, workflow<br/>stepwise_advantage<br/>rejection_sample<br/>compact_filtering"]
    end
    
    BaseConfig --> AgentPPOConfig
    AgentPPOConfig --> Data
    AgentPPOConfig --> ActorRolloutRef
    AgentPPOConfig --> Algorithm
    AgentPPOConfig --> Trainer
    AgentPPOConfig --> RLLM
```

### Key Configuration Sections

**1. actor_rollout_ref.rollout** ([rllm/trainer/config/agent_ppo_trainer.yaml:10-15]()):
```yaml
rollout:
  mode: async                    # async | sync
  name: vllm                     # vllm | sglang
  agent:
    num_workers: 0              # Number of rollout workers
  val_kwargs:
    do_sample: True             # Sampling params for validation
```

**2. rllm.stepwise_advantage** ([rllm/trainer/config/agent_ppo_trainer.yaml:49-52]()):
```yaml
stepwise_advantage:
  enable: False                 # Enable per-step advantage computation
  mode: broadcast               # broadcast | per_step
  normalize_by_steps: False     # Normalize advantages by number of steps
```

**3. rllm.rejection_sample** ([rllm/trainer/config/agent_ppo_trainer.yaml:62-64]()):
```yaml
rejection_sample:
  enable: False                 # Enable rejection sampling
  multiplier: 1                 # Batch size multiplier for rejection sampling
```

**4. rllm.compact_filtering** ([rllm/trainer/config/agent_ppo_trainer.yaml:53-61]()):
```yaml
compact_filtering:
  enable: False                           # Filter invalid samples
  mask_max_prompt_length_exceeded: True   # Filter prompt length errors
  mask_max_response_length_exceeded: True # Filter response length errors
  mask_env_done: False                    # Filter early env termination
  mask_max_turns_exceeded: True           # Filter max turns errors
  mask_timeout: True                      # Filter timeouts
  mask_unknown: False                     # Filter unknown terminations
  mask_error: True                        # Filter error terminations
```

### Configuration Override Patterns

**Command-Line Overrides** (Hydra syntax):
```bash
python -m rllm.trainer.verl.train_agent_ppo \
    data.train_batch_size=32 \
    actor_rollout_ref.rollout.n=8 \
    rllm.stepwise_advantage.enable=True \
    trainer.logger='[console,wandb]'
```

**Programmatic Overrides** ([examples/solver_judge/solver_judge_flow_colab.ipynb:517-612]()):
```python
from omegaconf import OmegaConf
from hydra import compose, initialize_config_module

with initialize_config_module(version_base=None, config_module="rllm.trainer.config"):
    base_config = compose(config_name="agent_ppo_trainer")

overrides = OmegaConf.create({
    "data": {"train_batch_size": 32},
    "actor_rollout_ref": {
        "model": {"path": "Qwen/Qwen3-0.6B"},
        "rollout": {"name": "vllm", "mode": "async"}
    }
})

config = OmegaConf.merge(base_config, overrides)
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:1-94](), [examples/geo3k/train_geo3k.sh:1-57](), [examples/solver_judge/solver_judge_flow_colab.ipynb:514-634]()

---

## Usage Examples

### Training with AgentPPOTrainer

For direct agent-environment training (e.g., FrozenLake, SWE):

```bash
python -m rllm.trainer.verl.train_agent_ppo \
    data.train_files=/path/to/train.parquet \
    data.val_files=/path/to/val.parquet \
    rllm.agent.name=frozen_lake_agent \
    rllm.env.name=frozen_lake
```

The training script automatically:
1. Initializes Ray with `get_ppo_ray_runtime_env()` ([rllm/trainer/verl/train_agent_ppo.py:37]())
2. Creates `TaskRunner` Ray actor ([line 43]())
3. Selects agent/env classes from `AGENT_CLASS_MAPPING` and `ENV_CLASS_MAPPING` ([lines 193-196]())
4. Instantiates `AgentPPOTrainer` ([lines 205-217]())
5. Calls `trainer.fit_agent()` ([line 221]())

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:24-228]()

### Training with AgentWorkflowPPOTrainer

For workflow-based training (e.g., Solver-Judge):

```python
from rllm.trainer.agent_trainer import AgentTrainer

trainer = AgentTrainer(
    workflow_class=SolverJudgeWorkflow,
    workflow_args={
        "n_solutions": 2,
        "reward_function": reward_fn,
    },
    config=config,
    train_dataset=train_dataset,
    val_dataset=val_dataset,
)

trainer.train()
```

The `AgentTrainer.train()` method:
1. Dispatches to VERL backend based on `config.backend='verl'`
2. Calls `run_ppo_agent(config, workflow_class, workflow_args)` ([rllm/trainer/agent_trainer.py]())
3. Creates `AgentWorkflowPPOTrainer` ([rllm/trainer/verl/train_agent_ppo.py:179-190]())
4. Initializes `AgentWorkflowEngine` ([rllm/trainer/verl/agent_workflow_trainer.py:115-123]())

**Sources:** [examples/solver_judge/solver_judge_flow_colab.ipynb:622-634](), [rllm/trainer/verl/train_agent_ppo.py:169-190]()

### Multimodal Training Example

For vision-language models (e.g., Qwen3-VL):

```bash
python -m rllm.trainer.verl.train_agent_ppo \
    actor_rollout_ref.model.path=Qwen/Qwen3-VL-2B-Instruct \
    data.return_multi_modal_inputs=True \
    actor_rollout_ref.rollout.name=vllm \
    actor_rollout_ref.rollout.gpu_memory_utilization=0.8
```

The system automatically:
1. Loads processor via `hf_processor()` ([rllm/trainer/verl/train_agent_ppo.py:95]())
2. Creates `VerlEngine` with processor ([rllm/trainer/verl/agent_workflow_trainer.py:101-106]())
3. Processes images during rollout ([rllm/engine/rollout/verl_engine.py:65-74]())
4. Handles multimodal position_ids for Qwen-VL ([rllm/engine/agent_workflow_engine.py:476-509]())

**Sources:** [examples/geo3k/train_geo3k.sh:1-57](), [rllm/engine/rollout/verl_engine.py:65-74](), [rllm/engine/agent_workflow_engine.py:476-509]()

---

# Page: Tinker Backend

# Tinker Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/math_tinker/train_math_tinker.py](examples/math_tinker/train_math_tinker.py)
- [examples/math_tinker/train_math_tinker.sh](examples/math_tinker/train_math_tinker.sh)
- [examples/solver_judge_tinker/train_solver_judge_flow_tinker.py](examples/solver_judge_tinker/train_solver_judge_flow_tinker.py)
- [examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh](examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh)
- [rllm/trainer/config/tinker_rl_trainer.yaml](rllm/trainer/config/tinker_rl_trainer.yaml)
- [rllm/trainer/tinker/tinker_agent_trainer.py](rllm/trainer/tinker/tinker_agent_trainer.py)
- [rllm/trainer/tinker/tinker_data_processor.py](rllm/trainer/tinker/tinker_data_processor.py)
- [rllm/trainer/tinker/tinker_policy_trainer.py](rllm/trainer/tinker/tinker_policy_trainer.py)
- [rllm/trainer/tinker/tinker_workflow_trainer.py](rllm/trainer/tinker/tinker_workflow_trainer.py)
- [rllm/utils/tracking.py](rllm/utils/tracking.py)

</details>



## Purpose and Scope

This page documents the Tinker backend for rLLM, which provides cloud-native RL training through a service client architecture. The Tinker backend separates training (gradient computation and optimization) from sampling (trajectory generation), enabling distributed training without managing Ray infrastructure.

For the Verl backend (Ray-based distributed training), see [Verl Backend](#3.1). For workflow-specific Fireworks backend, see [Fireworks Backend](#3.3). For backend selection guidance, see [Backend Comparison and Selection](#3.4).

**Sources**: [rllm/trainer/tinker/tinker_agent_trainer.py:1-473](), [rllm/trainer/tinker/tinker_policy_trainer.py:1-313](), [rllm/trainer/config/tinker_rl_trainer.yaml:1-80]()

---

## Architecture Overview

The Tinker backend uses a **service client architecture** that communicates with remote RL training services. This design separates concerns into three distinct client types, each with specific responsibilities.

### Service Client Architecture

```mermaid
graph TB
    subgraph "Local Training Process"
        TinkerAgentTrainer["TinkerAgentTrainer<br/>__init__(), fit_agent()"]
        TinkerPolicyTrainer["TinkerPolicyTrainer<br/>initialize_async(), step()"]
        AsyncExecEngine["AsyncAgentExecutionEngine<br/>trajectory_generator()"]
        TinkerEngine["TinkerEngine<br/>set_sampling_client()"]
    end
    
    subgraph "Tinker Service Clients"
        ServiceClient["tinker.ServiceClient<br/>config.tinker_base_url"]
        TrainingClient["tinker.TrainingClient<br/>forward_backward_async()<br/>optim_step_async()"]
        SamplingClient["tinker.SamplingClient<br/>sampling for rollouts"]
    end
    
    subgraph "Remote Tinker Service"
        ModelWeights["Model Weights<br/>LoRA adapters"]
        TrainingService["Training Service<br/>loss_fn='importance_sampling'"]
        SamplingService["Sampling Service<br/>inference engine"]
    end
    
    TinkerAgentTrainer --> TinkerPolicyTrainer
    TinkerAgentTrainer --> AsyncExecEngine
    AsyncExecEngine --> TinkerEngine
    
    TinkerPolicyTrainer --> ServiceClient
    TinkerEngine --> ServiceClient
    
    ServiceClient -->|"create_lora_training_client_async()"| TrainingClient
    ServiceClient -->|"create_sampling_client(path)"| SamplingClient
    
    TrainingClient --> TrainingService
    SamplingClient --> SamplingService
    
    TrainingService --> ModelWeights
    SamplingService --> ModelWeights
    
    TrainingClient -.->|"save_weights_for_sampler_async(name)"| SamplingClient
```

**Key Components**:

- **`tinker.ServiceClient`**: Base client initialized with `config.tinker_base_url`. Constructs training and sampling clients via factory methods.
- **`tinker.TrainingClient`**: Handles gradient computation via `forward_backward_async(datums, loss_fn)` and optimization via `optim_step_async(adam_params)`. Created from base model or resumed from checkpoint path.
- **`tinker.SamplingClient`**: Handles model inference for trajectory generation. Created from training client via `create_sampling_client(sampler_path)`.

**Client Lifecycle**: `TrainingClient` is created once at initialization or resumed from `state_path`. `SamplingClient` is updated after each batch via `save_weights_for_sampler_async()` to reflect current model weights.

**Sources**: [rllm/trainer/tinker/tinker_agent_trainer.py:90-119](), [rllm/trainer/tinker/tinker_policy_trainer.py:46-151]()

---

## Training Components

### TinkerAgentTrainer

`TinkerAgentTrainer` is the main orchestrator for agent-based training. It coordinates trajectory generation, data processing, and policy updates using a streaming minibatch architecture.

**Class Definition** ([rllm/trainer/tinker/tinker_agent_trainer.py:40-47]()):

```python
class TinkerAgentTrainer:
    def __init__(self, config, agent_class, env_class, agent_args, env_args, 
                 train_dataset, val_dataset):
        self.trainer = TinkerPolicyTrainer(config, service_client)
        self.agent_execution_engine = AsyncAgentExecutionEngine(...)
        self.tokenizer = AutoTokenizer.from_pretrained(config.model.name)
        self.train_dataloader = DataLoader(train_dataset, ...)
```

**Key Methods**:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `fit_agent()` | `def fit_agent(self)` | Main training loop (sync wrapper) |
| `_fit_agent_async()` | `async def _fit_agent_async(self)` | Async training loop implementation |
| `init_envs_and_agents()` | `def init_envs_and_agents(self, batch)` | Parallel env/agent creation |
| `generate_agent_episodes()` | `async def generate_agent_episodes(...)` | Streaming episode generator |
| `validate_agent()` | `async def validate_agent(self, dataloader, sampling_client)` | Validation metrics computation |
| `convert_to_episode()` | `def convert_to_episode(self, group)` | Convert trajectory group to Episode |
| `build_interleave_batch()` | `def build_interleave_batch(self, batch, group_size)` | Repeat items for GRPO |

**Main Training Loop** ([rllm/trainer/tinker/tinker_agent_trainer.py:127-302]()):

1. **Initialization** (line 147): `await self.trainer.initialize_async(resume_from_checkpoint=True)`
2. **Optional Validation** (line 150-154): `await self.validate_agent()` if `config.trainer.val_before_train`
3. **Batch Processing Loop** (line 172-281):
   - Build interleaved batch: `build_interleave_batch(batch_data, group_size)` (line 182)
   - Initialize environments/agents: `init_envs_and_agents(batch_data)` (line 183)
   - Load weights: `rollout_engine.set_sampling_client(sampling_client)` (line 188)
   - Stream episodes: `async for minibatch_episodes in generate_agent_episodes()` (line 210)
   - Train on minibatch: `await self.trainer.step(minibatch_episodes, optimizer_step=False)` (line 225)
   - Apply optimizer: `await self.trainer.optim_step_future()` (line 233)
   - Save sampler checkpoint: `await self.trainer.save_checkpoint_async(batch_idx, kind="sampler")` (line 284)
   - Save state checkpoint: every `save_freq` batches (line 289)
4. **Periodic Validation** (line 272-277): every `test_freq` batches

**Sources**: [rllm/trainer/tinker/tinker_agent_trainer.py:40-302]()

---

### TinkerPolicyTrainer

`TinkerPolicyTrainer` handles policy updates through gradient descent. It processes episodes, computes advantages, and applies optimization steps.

**Core Responsibilities**:

```mermaid
graph LR
    Episodes["list[Episode]"]
    ProcessEpisodes["process_episodes()<br/>tinker_data_processor.py"]
    Datums["list[tinker.Datum]"]
    ForwardBackward["training_client.forward_backward_async()<br/>loss_fn='importance_sampling'"]
    OptimStep["training_client.optim_step_async()<br/>types.AdamParams"]
    SaveCheckpoint["save_checkpoint_async()<br/>checkpoint_utils"]
    
    Episodes --> ProcessEpisodes
    ProcessEpisodes --> Datums
    Datums --> ForwardBackward
    ForwardBackward --> OptimStep
    OptimStep --> SaveCheckpoint
```

**Class Definition** ([rllm/trainer/tinker/tinker_policy_trainer.py:29-62]()):

```python
class TinkerPolicyTrainer:
    def __init__(self, config, service_client: tinker.ServiceClient):
        self.config = config
        self.service_client = service_client
        self.training_client = None  # Created in initialize_async()
        self.advantage_computer = None  # TinkerAdvantageComputer
        self.trajectory_filter = None  # TinkerTrajectoryFilter
```

**Key Methods**:

| Method | Signature | Returns |
|--------|-----------|---------|
| `initialize_async()` | `async def initialize_async(resume_from_checkpoint: bool)` | `(start_batch: int, sampling_client: SamplingClient)` |
| `step()` | `async def step(episodes, learning_rate, beta1, beta2, eps, optimizer_step)` | `(logprobs: list, datums: list, metrics: dict)` |
| `save_checkpoint_async()` | `async def save_checkpoint_async(batch_idx: int, kind: str)` | `dict` with checkpoint paths |
| `create_sampling_client()` | `def create_sampling_client(sampler_path: str)` | `tinker.SamplingClient` |
| `get_last_checkpoint()` | `def get_last_checkpoint()` | `dict` or `None` |

**step() Implementation** ([rllm/trainer/tinker/tinker_policy_trainer.py:197-268]()):

```python
async def step(self, episodes, learning_rate=None, optimizer_step=True):
    # 1. Process episodes to datums (line 229-234)
    training_datums, grouping_metrics = await process_episodes(
        episodes, self.advantage_computer, self.trajectory_filter, self.config.algorithm
    )
    
    # 2. Remove mask field (line 237)
    datums_no_mask = [self._remove_mask(datum) for datum in training_datums]
    
    # 3. Forward-backward pass (line 240-243)
    fwd_bwd_future = await self.training_client.forward_backward_async(
        datums_no_mask, loss_fn="importance_sampling"
    )
    
    # 4. Optimizer step with Adam (line 246-253)
    adam_params = types.AdamParams(learning_rate, beta1, beta2, eps)
    if optimizer_step:
        optim_step_future = await self.training_client.optim_step_async(adam_params)
    
    # 5. Extract logprobs (line 256-265)
    fwd_bwd_result = await fwd_bwd_future.result_async()
    training_logprobs_D = [output["logprobs"].to_torch() 
                           for output in fwd_bwd_result.loss_fn_outputs]
    
    return training_logprobs_D, training_datums, grouping_metrics
```

**Sources**: [rllm/trainer/tinker/tinker_policy_trainer.py:29-351]()

---

### TinkerWorkflowTrainer

`TinkerWorkflowTrainer` extends `TinkerAgentTrainer` for workflow-based training. It uses `AgentWorkflowEngine` instead of `AsyncAgentExecutionEngine` for multi-agent coordination.

**Key Differences from Agent Trainer**:

- **No Environment/Agent Initialization**: Workflows manage their own agents internally
- **Workflow Execution**: Uses `AgentWorkflowEngine.execute_tasks()` to run workflows
- **Episode Metrics**: Extracts workflow-level metrics (e.g., `solver_acc`, `judge_acc`)
- **Token/Logprob Recovery**: Ensures steps have `prompt_ids`, `response_ids`, `logprobs` from model output

**Workflow Episode Generation** ([rllm/trainer/tinker/tinker_workflow_trainer.py:165-218]()):

```python
async def generate_agent_episodes(self, group_size, minibatch_size, return_metrics):
    # Execute workflows in parallel
    episodes = await self.agent_execution_engine.execute_tasks(current_batch, task_ids)
    
    # Ensure token and logprob data is populated
    episodes = self.make_sure_contain_token_and_logprob(episodes)
    
    # Extract episode-level metrics
    episode_metrics = {ep.id: ep.metrics for ep in episodes if hasattr(ep, 'metrics')}
    
    if return_metrics:
        yield episodes, episode_metrics
    else:
        yield episodes
```

**Sources**: [rllm/trainer/tinker/tinker_workflow_trainer.py:32-219]()

---

## Data Processing Pipeline

The data processing pipeline converts `Episode` objects (raw trajectory data) into `tinker.Datum` objects (training-ready format). This involves filtering, advantage computation, and data transformation.

### Data Processing Flow

```mermaid
graph TD
    Episodes["list[Episode]"]
    
    subgraph "Grouping"
        GroupingLevel{"algorithm_config.grouping_level"}
        TrajectoryGroupsDict["trajectory_groups_dict: defaultdict"]
        GroupingLevel -->|"'episode'"| EpisodeGroup["group_key = episode.id"]
        GroupingLevel -->|"'trajectory'"| TrajGroup["group_key = (task_id, trajectory.name)"]
        GroupingLevel -->|"'step'"| StepGroup["group_key = (task_id, traj.name, step_idx)"]
    end
    
    subgraph "TinkerTrajectoryFilter.filter_groups()"
        FilterConfig{"remove_constant_reward_groups"}
        FilterGroups["_all_same() check"]
        FilterConfig -->|"True"| RemoveConstant["Remove if all(abs(v - first) < 1e-8)"]
        FilterConfig -->|"False"| KeepAll["return groups unchanged"]
    end
    
    subgraph "TinkerAdvantageComputer.compute()"
        AdvEstimator{"adv_estimator"}
        ComputeGRPO["compute_grpo_advantages()"]
        ComputeREINFORCE["compute_reinforce_advantages()"]
        AdvEstimator -->|"'grpo'"| GRPO["advantages = [r - mean for r in rewards]<br/>if norm_by_std: advantages /= std"]
        AdvEstimator -->|"'reinforce'"| REINFORCE["advantages = group_rewards"]
    end
    
    subgraph "TinkerDatumBuilder.build_datum_from_trajectory()"
        BuildDatum["SequenceAccumulator"]
        MergeSteps["_is_prefix() check"]
        CreateDatum["tinker.types.Datum(model_input, loss_fn_inputs)"]
    end
    
    TrainingDatums["list[tinker.Datum]"]
    GroupingMetrics["dict: num_groups, avg_group_size, advantage/mean, advantage/std"]
    
    Episodes --> GroupingLevel
    EpisodeGroup --> TrajectoryGroupsDict
    TrajGroup --> TrajectoryGroupsDict
    StepGroup --> TrajectoryGroupsDict
    
    TrajectoryGroupsDict --> FilterConfig
    RemoveConstant --> FilterGroups
    KeepAll --> FilterGroups
    
    FilterGroups --> AdvEstimator
    GRPO --> ComputeGRPO
    REINFORCE --> ComputeREINFORCE
    
    ComputeGRPO --> BuildDatum
    ComputeREINFORCE --> BuildDatum
    BuildDatum --> MergeSteps
    MergeSteps --> CreateDatum
    CreateDatum --> TrainingDatums
    CreateDatum --> GroupingMetrics
```

**Sources**: [rllm/trainer/tinker/tinker_data_processor.py:483-766]()

---

### TinkerAdvantageComputer

Computes advantages for trajectories based on the configured RL algorithm (`grpo` or `reinforce`).

**GRPO Advantage Computation** ([rllm/trainer/tinker/tinker_data_processor.py:49-74]()):

```
advantage = reward - mean(group_rewards)

If norm_adv_by_std_in_grpo = true:
    advantage = advantage / std(advantages)
```

**REINFORCE Advantage Computation** ([rllm/trainer/tinker/tinker_data_processor.py:76-86]()):

```
advantage = reward  (no baseline)
```

**Configuration Parameters**:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `adv_estimator` | `str` | Algorithm: `"grpo"` or `"reinforce"` |
| `gamma` | `float` | Discount factor (currently unused, future for multi-step) |
| `norm_adv_by_std_in_grpo` | `bool` | Whether to normalize GRPO advantages by standard deviation |

**Sources**: [rllm/trainer/tinker/tinker_data_processor.py:38-105]()

---

### TinkerTrajectoryFilter

Filters trajectory groups to remove constant-reward groups (where all trajectories have identical rewards). This prevents zero-gradient updates.

**Filtering Logic** ([rllm/trainer/tinker/tinker_data_processor.py:130-164]()):

```
For each group:
    If remove_constant_reward_groups = true:
        If all rewards in group are identical:
            Remove group
    
If all groups would be removed:
    Keep at least one group to prevent empty batch
```

**Configuration**:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `remove_constant_reward_groups` | `bool` | `false` | Whether to filter out uniform-reward groups |

**Sources**: [rllm/trainer/tinker/tinker_data_processor.py:107-165]()

---

### TinkerDatumBuilder

Converts `Trajectory` objects (with `Step` lists) into `tinker.Datum` objects for training.

**Class Definition** ([rllm/trainer/tinker/tinker_data_processor.py:193-196]()):

```python
class TinkerDatumBuilder:
    @staticmethod
    def build_datum_from_trajectory(trajectory: Trajectory, advantage: float) -> list[tinker.Datum]
```

**Datum Structure** ([rllm/trainer/tinker/tinker_data_processor.py:234-244]()):

```python
tinker.types.Datum(
    model_input=tinker.types.ModelInput.from_ints(tokens=[int(t) for t in input_tokens]),
    loss_fn_inputs={
        "target_tokens": TensorData.from_torch(torch.tensor(target_tokens)),
        "logprobs": TensorData.from_torch(torch.tensor(all_logprobs)),
        "advantages": TensorData.from_torch(torch.tensor(all_advantages)),
        "mask": TensorData.from_torch(torch.tensor(all_mask)),
    }
)
```

**Step Merging with SequenceAccumulator** ([rllm/trainer/tinker/tinker_data_processor.py:388-452]()):

The builder uses an internal `SequenceAccumulator` class to merge consecutive steps when `_is_prefix(prev_full_sequence, current_prompt)` returns `True`:

```python
class SequenceAccumulator:
    def __init__(self):
        self.full_sequence = []  # Accumulated token IDs
        self.logprobs = []       # Accumulated logprobs
        self.advantages = []     # Accumulated advantages
        self.mask = []           # Accumulated mask values
    
    def add_step(self, step: Step, advantage: float, is_extension: bool):
        if is_extension:
            # Only add delta tokens beyond previous sequence
            delta_prompt = step.prompt_ids[len(self.full_sequence):]
        else:
            delta_prompt = step.prompt_ids
        
        # Add prompt tokens (observation) with mask=0.0
        self.full_sequence.extend(delta_prompt)
        self.logprobs.extend([0.0] * len(delta_prompt))
        self.advantages.extend([0.0] * len(delta_prompt))
        self.mask.extend([0.0] * len(delta_prompt))
        
        # Add response tokens (action) with mask=1.0
        self.full_sequence.extend(step.response_ids)
        self.logprobs.extend(step.logprobs)
        self.advantages.extend([advantage] * len(step.response_ids))
        self.mask.extend([1.0] * len(step.response_ids))
```

**Example Merging**:

```
Step 1: prompt_ids=[1,2,3], response_ids=[4,5]
Step 2: prompt_ids=[1,2,3,4,5,6], response_ids=[7,8]  ← is_prefix() = True

Merged datum:
  full_sequence = [1,2,3,4,5,6,7,8]
  mask = [0.0,0.0,0.0,1.0,1.0,1.0,1.0,1.0]  (gradient on tokens 4-8)
  input_tokens = [1,2,3,4,5,6,7]  (shifted)
  target_tokens = [2,3,4,5,6,7,8]  (shifted)
```

**Sources**: [rllm/trainer/tinker/tinker_data_processor.py:193-481]()

---

### process_episodes()

The main pipeline function that orchestrates the entire data processing flow.

**Function Signature**:

```python
def process_episodes(
    episodes: list,
    advantage_computer: TinkerAdvantageComputer,
    trajectory_filter: TinkerTrajectoryFilter,
    algorithm_config
) -> tuple[list[tinker.Datum], dict]
```

**Grouping Levels**:

| Level | Grouping Key | Use Case |
|-------|-------------|----------|
| `"episode"` | `episode.id` | Simple single-agent training |
| `"trajectory"` | `(task_id, trajectory_name)` | Multi-agent workflows (e.g., solver-judge) |
| `"step"` | `(task_id, trajectory_name, step_idx)` | Step-level advantage computation |

**Return Value**:

1. **`training_datums`**: List of `tinker.Datum` objects ready for `forward_backward_async()`
2. **`metrics`**: Dictionary with grouping and advantage statistics:
   - `grouping/num_groups`: Number of groups after filtering
   - `grouping/num_groups_before_filter`: Number of groups before filtering
   - `grouping/avg_group_size`: Average trajectories per group
   - `advantage/mean`: Mean advantage value
   - `advantage/std`: Standard deviation of advantages
   - `advantage/fraction_zero`: Fraction of near-zero advantages

**Sources**: [rllm/trainer/tinker/tinker_data_processor.py:399-514]()

---

## Streaming Minibatch Training

The Tinker backend uses a **streaming minibatch architecture** to overlap trajectory generation (I/O-bound) with training (compute-bound). This producer-consumer pattern maximizes GPU utilization.

### Streaming Architecture

```mermaid
graph TB
    subgraph "produce_episodes() Background Task"
        GenStart["asyncio.create_task()"]
        GenLoop["agent_execution_engine.trajectory_generator()"]
        GroupDict["group_dict[idx // group_size]"]
        ConvertEpisode["convert_to_episode(group)"]
        QueuePut["episode_queue.put(episode)"]
        SetCompleted["produce_completed.set()"]
        
        GenStart --> GenLoop
        GenLoop --> GroupDict
        GroupDict --> ConvertEpisode
        ConvertEpisode --> QueuePut
        QueuePut --> GenLoop
        GenLoop --> SetCompleted
    end
    
    subgraph "generate_agent_episodes() Generator"
        QueueGet["asyncio.wait_for(episode_queue.get(), timeout=0.1)"]
        MinibatchAccum["minibatch.append(episode)"]
        MinibatchReady{"len(minibatch) == minibatch_size"}
        YieldMinibatch["yield minibatch"]
        ClearMinibatch["minibatch = []"]
        
        QueueGet --> MinibatchAccum
        MinibatchAccum --> MinibatchReady
        MinibatchReady -->|"True"| YieldMinibatch
        MinibatchReady -->|"False"| QueueGet
        YieldMinibatch --> ClearMinibatch
        ClearMinibatch --> QueueGet
    end
    
    subgraph "Training Loop (_fit_agent_async)"
        AsyncFor["async for minibatch_episodes in generate_agent_episodes()"]
        TrainStep["trainer.step(minibatch_episodes, optimizer_step=False)"]
        OptimStepFuture["trainer.optim_step_future()"]
        SaveCheckpoint["trainer.save_checkpoint_async()"]
        
        AsyncFor --> TrainStep
        TrainStep --> AsyncFor
        AsyncFor -->|"loop complete"| OptimStepFuture
        OptimStepFuture --> SaveCheckpoint
    end
    
    QueuePut -.->|"asyncio.Queue"| QueueGet
    YieldMinibatch --> TrainStep
```

**Implementation Details** ([rllm/trainer/tinker/tinker_agent_trainer.py:370-450]()):

```python
async def generate_agent_episodes(self, group_size, minibatch_size):
    group_dict = defaultdict(list)
    episode_queue = asyncio.Queue()
    produce_completed = asyncio.Event()
    
    async def produce_episodes():
        # Background task: generate trajectories
        async for traj in self.agent_execution_engine.trajectory_generator():
            group_dict[traj["idx"] // group_size].append(traj)
            if len(group_dict[traj["idx"] // group_size]) == group_size:
                episode = self.convert_to_episode(group_dict[traj["idx"] // group_size])
                await episode_queue.put(episode)
        produce_completed.set()
    
    # Start producer
    producer_task = asyncio.create_task(produce_episodes())
    
    # Consumer loop
    minibatch = []
    while True:
        try:
            episode = await asyncio.wait_for(episode_queue.get(), timeout=0.1)
            minibatch.append(episode)
            if len(minibatch) == minibatch_size:
                yield minibatch
                minibatch = []
        except asyncio.TimeoutError:
            if produce_completed.is_set() and episode_queue.empty():
                break
```

**Minibatch Configuration** ([rllm/trainer/tinker/tinker_agent_trainer.py:196-198]()):

```python
num_minibatches = self.config.training.get("num_minibatches", 1)
total_batch_size = len(batch_data) // self.config.training.group_size
minibatch_size = max(1, total_batch_size // num_minibatches)
```

**Training Loop Integration** ([rllm/trainer/tinker/tinker_agent_trainer.py:210-237]()):

```python
async for minibatch_episodes in self.generate_agent_episodes(...):
    # Train on each minibatch immediately (streaming)
    logprobs, datums, metrics = await self.trainer.step(
        minibatch_episodes,
        optimizer_step=False  # Accumulate gradients
    )

# After all minibatches: apply accumulated gradients
optim_step_future = await self.trainer.optim_step_future(...)
await optim_step_future.result_async()
```

**Sources**: [rllm/trainer/tinker/tinker_agent_trainer.py:370-450](), [rllm/trainer/tinker/tinker_agent_trainer.py:196-237]()

---

## Checkpointing and Resumption

The Tinker backend supports two types of checkpoints with different purposes and update frequencies.

### Checkpoint Types

| Type | Purpose | Update Frequency | Contents |
|------|---------|------------------|----------|
| **State Checkpoint** | Full training state for resumption | Every `save_freq` batches | Model weights, optimizer state, loop state (batch number) |
| **Sampler Checkpoint** | Current model for sampling | Every batch | Model weights only (for sampling client) |

### Checkpoint Workflow

```mermaid
graph LR
    Training["Training Loop batch_idx"]
    
    subgraph "After Each Batch"
        SaveSampler["save_checkpoint_async(batch_idx, kind='sampler')"]
        PathDict["path_dict['sampler_path']"]
        CreateSampler["create_sampling_client(sampler_path)"]
        SetClient["rollout_engine.set_sampling_client()"]
    end
    
    subgraph "Every save_freq Batches"
        CheckFreq["batch_idx % save_freq == 0"]
        SaveState["save_checkpoint_async(batch_idx, kind='state')"]
        StateDict["path_dict['state_path', 'sampler_path', 'batch']"]
    end
    
    Training --> SaveSampler
    SaveSampler --> PathDict
    PathDict --> CreateSampler
    CreateSampler --> SetClient
    
    Training --> CheckFreq
    CheckFreq -->|"True"| SaveState
    SaveState --> StateDict
```

**Sampler Checkpoint** ([rllm/trainer/tinker/tinker_agent_trainer.py:282-286]()):

Saved after **every batch** via `checkpoint_utils.save_checkpoint_async()`:

```python
path_dict = await self.trainer.save_checkpoint_async(batch_idx, kind="sampler")
# Returns: {"sampler_path": "tinker://uuid/sampler_weights/000042"}
sampling_client = self.trainer.create_sampling_client(path_dict["sampler_path"])
self.agent_execution_engine.rollout_engine.set_sampling_client(sampling_client)
```

**State Checkpoint** ([rllm/trainer/tinker/tinker_agent_trainer.py:289-291]()):

Saved every `config.trainer.save_freq` batches:

```python
if batch_idx % self.config.trainer.save_freq == 0:
    await self.trainer.save_checkpoint_async(batch_idx, kind="state")
    # Returns: {"state_path": "tinker://uuid/weights/000040", 
    #          "sampler_path": "tinker://uuid/sampler_weights/000040",
    #          "batch": 40}
```

**checkpoint_utils.save_checkpoint_async()** ([rllm/trainer/tinker/tinker_policy_trainer.py:301-323]()):

```python
path_dict = await checkpoint_utils.save_checkpoint_async(
    training_client=self.training_client,
    name=f"{batch_idx:06d}",  # Format: "000042"
    log_path=self.config.trainer.default_local_dir,
    kind=kind,  # "state", "sampler", or "both"
    loop_state={"batch": batch_idx}
)
```

**Sources**: [rllm/trainer/tinker/tinker_agent_trainer.py:282-291](), [rllm/trainer/tinker/tinker_policy_trainer.py:301-323]()

---

### Resumption Strategies

The Tinker backend supports two resumption strategies: local checkpoint lookup and Tinker model ID.

**1. Local Checkpoint Lookup** ([rllm/trainer/tinker/tinker_policy_trainer.py:105-107]()):

```python
resume_info = self.get_last_checkpoint()  # Searches default_local_dir
```

Uses `checkpoint_utils.get_last_checkpoint()` to find the most recent checkpoint in `trainer.default_local_dir`.

**2. Tinker Model ID** ([rllm/trainer/tinker/tinker_policy_trainer.py:76-103]()):

```yaml
trainer:
  resume_from_tinker_id: 'tinker://7af7f6f0-e8f9-4124-ab93-e7f08eb54a9d/weights/000060'
```

Format: `tinker://{uuid}/weights/{checkpoint_name}`

- **State Path**: `tinker://{uuid}/weights/{checkpoint_name}` (for training client)
- **Sampler Path**: `tinker://{uuid}/sampler_weights/{checkpoint_name}` (for sampling client)
- **Batch Number**: Extracted from checkpoint name (e.g., `000060` → batch 60)

**Resume Logic** ([rllm/trainer/tinker/tinker_policy_trainer.py:106-131]()):

```python
if resume_info:
    # resume_info format: {"state_path": str, "sampler_path": str, "batch": int}
    logger.info(f"Resuming from checkpoint: {resume_info}")
    
    # Create training client from state checkpoint
    self.training_client = await self.service_client.create_training_client_from_state_async(
        resume_info["state_path"]  # e.g., "tinker://uuid/weights/000060"
    )
    
    # Initialize data processors (advantage computer, trajectory filter)
    self._initialize_data_processors()
    
    # Create sampling client from sampler checkpoint
    if "sampler_path" in resume_info:
        sampling_client = self.create_sampling_client(resume_info["sampler_path"])
    else:
        # Fallback: convert state_path to sampler_path
        sampler_path = resume_info["state_path"].replace("weights", "sampler_weights")
        sampling_client = self.create_sampling_client(sampler_path)
    
    # Checkpoint batch represents last completed batch
    # Resume from next batch (checkpoint_batch + 1)
    checkpoint_batch = resume_info["batch"]
    start_batch = checkpoint_batch + 1
    logger.info(f"Resuming from checkpoint at batch {checkpoint_batch}, starting at {start_batch}")
    return start_batch, sampling_client
```

**Sources**: [rllm/trainer/tinker/tinker_policy_trainer.py:64-154]()

---

## Configuration

The Tinker backend uses a YAML configuration file (`tinker_rl_trainer.yaml`) with Hydra/OmegaConf for managing training parameters.

### Configuration Structure

**Model Configuration**:

```yaml
model:
  name: "Qwen/Qwen3-8B"        # Base model to train
  lora_rank: 32                # LoRA rank
  train_unembed: true          # Train output embedding layer
  train_attn: true             # Train attention layers
  train_mlp: true              # Train MLP layers
```

**Training Configuration**:

```yaml
training:
  group_size: 16               # Rollouts per prompt (for GRPO)
  learning_rate: 2e-5          # Learning rate
  beta1: 0.9                   # Adam beta1
  beta2: 0.95                  # Adam beta2
  eps: 1e-8                    # Adam epsilon
  num_minibatches: 1           # Minibatches per batch
```

**Algorithm Configuration**:

```yaml
algorithm:
  adv_estimator: grpo          # "grpo" or "reinforce"
  gamma: 1.0                   # Discount factor
  lam: 0.95                    # GAE lambda (unused currently)
  norm_adv_by_std_in_grpo: false  # Normalize GRPO advantages by std
  grouping_level: 'trajectory'    # "episode", "trajectory", or "step"
  remove_constant_reward_groups: false  # Filter uniform-reward groups
```

**Data Configuration**:

```yaml
data:
  max_prompt_length: 2048      # Maximum prompt tokens
  max_response_length: 2048    # Maximum response tokens
  train_batch_size: 64         # Training batch size
  val_batch_size: 32           # Validation batch size
```

**Trainer Configuration**:

```yaml
trainer:
  total_epochs: 10             # Number of epochs
  logger: ['console']          # Logging backends: console, wandb, tensorboard
  project_name: 'rllm-tinker'  # Project name for logging
  experiment_name: 'default'   # Experiment name
  test_freq: 5                 # Validation frequency (batches)
  save_freq: 20                # State checkpoint frequency (batches)
  val_before_train: true       # Run validation before training
  default_local_dir: '/tmp/rllm-tinker-checkpoints'  # Checkpoint directory
  resume_from_tinker_id: null  # Tinker model ID to resume from
```

**Workflow Configuration** (workflow training only):

```yaml
workflow:
  n_parallel_tasks: 256        # Parallel workflow executions
  retry_limit: 3               # Retry limit for failed tasks
```

**Agent Configuration** (agent training only):

```yaml
agent:
  max_steps: 1                 # Steps per episode (1=single-turn)
  agent_args: {}               # Additional agent arguments
```

**Sources**: [rllm/trainer/config/tinker_rl_trainer.yaml:1-80]()

---

## Usage Examples

### Agent Training Example

**Math Agent Training** ([examples/math_tinker/train_math_tinker.py:1-52]()):

```python
import hydra
from rllm.trainer import AgentTrainer
from rllm.data.dataset import DatasetRegistry

@hydra.main(config_path="../../rllm/trainer/config", config_name="tinker_rl_trainer")
def main(config):
    # Load datasets
    train_dataset = DatasetRegistry.load_dataset("gsm8k", "train")
    test_dataset = DatasetRegistry.load_dataset("math500", "test")
    
    # Create trainer
    trainer = AgentTrainer(
        config=config,
        agent_class=MathAgentWithFewshot,
        env_class=SingleTurnEnvironment,
        agent_args={"use_fewshot": True},
        env_args={"reward_fn": math_reward_fn},
        train_dataset=train_dataset,
        val_dataset=test_dataset,
        backend="tinker"  # Use Tinker backend
    )
    
    # Train
    trainer.train()
```

**Command-Line Configuration** ([examples/math_tinker/train_math_tinker.sh:23-44]()):

```bash
python -m examples.math_tinker.train_math_tinker \
    model.name=Qwen/Qwen3-30B-A3B \
    model.lora_rank=32 \
    training.group_size=16 \
    training.learning_rate=4e-5 \
    sampling.temperature=1.0 \
    sampling.top_p=1.0 \
    algorithm.adv_estimator=grpo \
    data.train_batch_size=128 \
    trainer.test_freq=20 \
    trainer.save_freq=20 \
    trainer.default_local_dir='/tmp/rllm-tinker-math'
```

**Sources**: [examples/math_tinker/train_math_tinker.py:1-52](), [examples/math_tinker/train_math_tinker.sh:1-44]()

---

### Workflow Training Example

**Solver-Judge Workflow Training** ([examples/solver_judge_tinker/train_solver_judge_flow_tinker.py:1-30]()):

```python
import hydra
from rllm.trainer import AgentTrainer
from rllm.data.dataset import DatasetRegistry

@hydra.main(config_path="pkg://rllm.trainer.config", config_name="tinker_rl_trainer")
def main(config):
    train_dataset = DatasetRegistry.load_dataset("countdown", "train")
    test_dataset = DatasetRegistry.load_dataset("countdown", "test")
    
    trainer = AgentTrainer(
        workflow_class=SolverJudgeWorkflow,  # Workflow class instead of agent/env
        workflow_args={
            "n_solutions": 2,
            "reward_function": countdown_reward_fn,
        },
        config=config,
        train_dataset=train_dataset,
        val_dataset=test_dataset,
        backend="tinker"
    )
    trainer.train()
```

**Command-Line Configuration** ([examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh:5-26]()):

```bash
python -m examples.solver_judge_tinker.train_solver_judge_flow_tinker \
    model.name=Qwen/Qwen3-4B-Instruct-2507 \
    training.group_size=4 \
    algorithm.adv_estimator=grpo \
    algorithm.grouping_level=trajectory \  # Trajectory-level grouping for workflows
    data.train_batch_size=64 \
    trainer.test_freq=10 \
    trainer.save_freq=20
```

**Sources**: [examples/solver_judge_tinker/train_solver_judge_flow_tinker.py:1-30](), [examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh:1-27]()

---

## Key Design Decisions

### Separation of Concerns

The Tinker backend separates trajectory generation from policy updates:

- **`TinkerAgentTrainer`**: Orchestrates overall training flow, manages environments/agents
- **`TinkerPolicyTrainer`**: Handles policy updates, checkpointing, no environment logic
- **`AsyncAgentExecutionEngine`**: Generates trajectories, no training logic
- **Data Processors**: Pure functions for filtering, advantages, datum conversion

This separation enables cleaner code organization and easier testing.

**Sources**: [rllm/trainer/tinker/tinker_agent_trainer.py:1-6](), [rllm/trainer/tinker/tinker_policy_trainer.py:1-11]()

---

### Streaming Minibatch Architecture

The producer-consumer pattern enables:

1. **Overlapped I/O and Compute**: Generate episodes while training on previous minibatch
2. **Memory Efficiency**: Process smaller minibatches instead of full batch in memory
3. **Early Training Start**: Begin training before all episodes are generated

Trade-off: Single minibatch (`num_minibatches=1`) is simpler but loses overlapping benefits.

**Sources**: [rllm/trainer/tinker/tinker_agent_trainer.py:366-446]()

---

### Checkpoint Strategy

Two checkpoint types serve different purposes:

- **Sampler Checkpoints**: Updated every batch to keep rollout engine synchronized with training
- **State Checkpoints**: Updated every `save_freq` batches to enable resumption without excessive storage

This dual strategy balances training correctness (fresh model for sampling) with storage efficiency.

**Sources**: [rllm/trainer/tinker/tinker_agent_trainer.py:282-291]()

---

### Grouping Flexibility

The `grouping_level` parameter (`"episode"`, `"trajectory"`, `"step"`) enables:

- **Episode-level**: Simple single-agent training (all trajectories in episode compared)
- **Trajectory-level**: Multi-agent workflows (e.g., solver vs judge trajectories)
- **Step-level**: Fine-grained advantage computation (compare steps at same position)

This flexibility supports diverse training scenarios without code changes.

**Sources**: [rllm/trainer/tinker/tinker_data_processor.py:434-468]()

---

# Page: Fireworks Backend

# Fireworks Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/engine/agent_sdk_engine.py](rllm/engine/agent_sdk_engine.py)
- [rllm/trainer/agent_sft_trainer.py](rllm/trainer/agent_sft_trainer.py)
- [rllm/trainer/verl/agent_ppo_trainer_pipeline.py](rllm/trainer/verl/agent_ppo_trainer_pipeline.py)
- [rllm/trainer/verl/agent_sdk_trainer.py](rllm/trainer/verl/agent_sdk_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer_fireworks.py](rllm/trainer/verl/agent_workflow_trainer_fireworks.py)
- [rllm/trainer/verl/sft_dataset.py](rllm/trainer/verl/sft_dataset.py)
- [rllm/trainer/verl/train_agent_ppo_pipeline.py](rllm/trainer/verl/train_agent_ppo_pipeline.py)
- [rllm/trainer/verl/train_workflow_pipeline.py](rllm/trainer/verl/train_workflow_pipeline.py)

</details>



## Purpose and Scope

The Fireworks Backend provides API-based RL training for workflow-based agents using the Fireworks AI service. It enables users to train language models without local GPU resources by delegating inference to external APIs while performing gradient updates locally. This backend is specifically designed for workflow orchestration patterns and does not support direct agent-environment interactions.

For distributed training with local GPU resources, see [VERL Backend](#3.1). For service-based training with local models, see [Tinker Backend](#3.2). For workflow execution patterns, see [Workflow Engine](#2.3).

---

## Architecture Overview

The Fireworks backend implements a hybrid architecture where inference is delegated to external APIs while training remains local. This design enables RL training for users without GPU infrastructure for inference.

### System Architecture

```mermaid
graph TB
    subgraph "Driver Process"
        FWTrainer["FireworksAgentWorkflowPPOTrainer<br/>(fit_agent)"]
        TaskRunner["PipelineTaskRunner<br/>(Ray remote actor)"]
    end
    
    subgraph "Local Training Workers"
        ActorWG["Actor WorkerGroup<br/>(FSDP training)"]
        RolloutWG["Rollout WorkerGroup<br/>(placeholder only)"]
    end
    
    subgraph "Workflow Execution"
        WFEngine["AgentWorkflowEngine<br/>(n_parallel_tasks threads)"]
        WFPool["Workflow Pool<br/>(concurrent execution)"]
    end
    
    subgraph "Fireworks API"
        FWEngine["FireworksEngine<br/>(rollout_engine)"]
        FWAPI["Fireworks Inference API<br/>(deployment_id)"]
        FWWeights["Fireworks Model Registry<br/>(LoRA adapter upload)"]
    end
    
    subgraph "Data Flow"
        DataLoader["Train DataLoader<br/>(parquet files)"]
        DataProto["DataProto<br/>(trajectories + rewards)"]
    end
    
    TaskRunner --> FWTrainer
    FWTrainer --> DataLoader
    FWTrainer --> ActorWG
    FWTrainer --> WFEngine
    
    WFEngine --> WFPool
    WFPool --> FWEngine
    FWEngine --> FWAPI
    
    WFEngine --> DataProto
    DataProto --> FWTrainer
    
    FWTrainer --> ActorWG
    ActorWG --> FWWeights
    
    style FWTrainer fill:#ff9999
    style FWEngine fill:#99ccff
    style ActorWG fill:#99ff99
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:42-124](), [rllm/trainer/verl/train_workflow_pipeline.py:52-58]()

---

## Key Components

### FireworksAgentWorkflowPPOTrainer

The main trainer class that orchestrates Fireworks-based workflow training. It inherits from `AgentWorkflowPPOTrainer` and customizes initialization and model weight updates.

| Component | Type | Purpose |
|-----------|------|---------|
| `__init__` | Constructor | Initialize trainer with workflow class and Fireworks config |
| `init_workers` | Method | Setup local Actor workers and Fireworks inference engine |
| `fit_agent` | Method | Main training loop with rejection sampling and advantage computation |

```mermaid
graph LR
    subgraph "Initialization Flow"
        Config["config<br/>(OmegaConf)"]
        WorkflowCls["workflow_class<br/>(SolverJudgeWorkflow)"]
        
        Init["__init__"]
        InitWorkers["init_workers"]
        
        ActorPool["actor_resource_pool<br/>(training GPUs)"]
        RolloutPool["rollout_resource_pool<br/>(no GPUs)"]
        
        FWEng["FireworksEngine<br/>(deployment_id)"]
        WFEng["AgentWorkflowEngine<br/>(workflow_cls)"]
        
        Config --> Init
        WorkflowCls --> Init
        Init --> InitWorkers
        
        InitWorkers --> ActorPool
        InitWorkers --> RolloutPool
        InitWorkers --> FWEng
        InitWorkers --> WFEng
    end
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:42-124]()

### FireworksEngine

The rollout engine implementation that interfaces with the Fireworks API. It handles tokenization, sampling parameters, and API communication.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `deployment_id` | Required | Fireworks deployment identifier |
| `temperature` | From config | Sampling temperature |
| `top_p` | From config | Nucleus sampling threshold |
| `max_tokens` | max_prompt + max_response | Maximum token generation limit |
| `return_token_ids` | Optional | Return token IDs with responses |

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:102-114]()

### PipelineTaskRunner

Ray remote actor that encapsulates the entire training workflow. This class runs on a dedicated CPU node to avoid scheduling conflicts with GPU workers.

```mermaid
graph TB
    subgraph "PipelineTaskRunner.run"
        LoadConfig["Load config<br/>(OmegaConf.resolve)"]
        CopyModel["copy_to_local<br/>(actor_rollout_ref.model.path)"]
        InitTokenizer["hf_tokenizer<br/>(local_path)"]
        
        DefineWorkers["Define worker classes<br/>(FSDP strategy)"]
        CreateMapping["Create role_worker_mapping<br/>(Actor, Rollout)"]
        
        CreateResourcePool["ResourcePoolManager<br/>(resource_pool_spec)"]
        LoadRewards["load_reward_manager<br/>(reward_fn, val_reward_fn)"]
        
        CreateTrainer["FireworksAgentWorkflowPPOTrainer<br/>(config, tokenizer, ...)"]
        InitWork["trainer.init_workers"]
        FitAgent["trainer.fit_agent"]
        
        LoadConfig --> CopyModel
        CopyModel --> InitTokenizer
        InitTokenizer --> DefineWorkers
        DefineWorkers --> CreateMapping
        CreateMapping --> CreateResourcePool
        CreateResourcePool --> LoadRewards
        LoadRewards --> CreateTrainer
        CreateTrainer --> InitWork
        InitWork --> FitAgent
    end
```

**Sources:** [rllm/trainer/verl/train_workflow_pipeline.py:52-191]()

---

## Training Workflow

The Fireworks backend implements a specialized training loop that accumulates trajectories until rejection sampling criteria are met, then performs batch updates.

### Training Loop Structure

```mermaid
graph TB
    subgraph "Outer Loop"
        StartEpoch["Start epoch"]
        LoadBatch["Load batch from DataLoader"]
        
        StartEpoch --> LoadBatch
    end
    
    subgraph "Trajectory Generation"
        RepeatBatch["Repeat batch N times<br/>(rollout.n)"]
        GenTrajectories["generate_trajectories<br/>(via AgentWorkflowEngine)"]
        CollectEpisodes["Collect episodes<br/>(Episode objects)"]
        
        LoadBatch --> RepeatBatch
        RepeatBatch --> GenTrajectories
        GenTrajectories --> CollectEpisodes
    end
    
    subgraph "Rejection Sampling"
        GroupByUID["Group episodes by task_id"]
        CheckCorrectness["Check is_correct per UID"]
        FilterNone["Filter solve_none<br/>(all incorrect)"]
        FilterAll["Filter solve_all<br/>(all correct)"]
        CountPartial["Count solve_partial"]
        
        CollectEpisodes --> GroupByUID
        GroupByUID --> CheckCorrectness
        CheckCorrectness --> FilterNone
        CheckCorrectness --> FilterAll
        CheckCorrectness --> CountPartial
    end
    
    subgraph "Batch Accumulation"
        CheckBatchSize["solve_partial >= train_batch_size?"]
        AccumulateBatch["Accumulate to batch buffer"]
        SampleUIDs["Sample train_batch_size UIDs"]
        
        CountPartial --> CheckBatchSize
        CheckBatchSize -->|No| AccumulateBatch
        CheckBatchSize -->|Yes| SampleUIDs
        AccumulateBatch --> LoadBatch
    end
    
    subgraph "Training Update"
        PadWorldSize["Pad to world_size"]
        ComputeLogProbs["compute_log_prob<br/>(Actor WorkerGroup)"]
        ComputeAdv["compute_advantage<br/>(driver process)"]
        UpdateActor["update_actor<br/>(PPO objective)"]
        UpdateWeights["Update Fireworks weights<br/>(LoRA adapter)"]
        
        SampleUIDs --> PadWorldSize
        PadWorldSize --> ComputeLogProbs
        ComputeLogProbs --> ComputeAdv
        ComputeAdv --> UpdateActor
        UpdateActor --> UpdateWeights
    end
    
    UpdateWeights --> LoadBatch
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:128-476]()

### Trajectory Generation Process

The `generate_trajectories` method delegates to `AgentWorkflowEngine.execute_tasks`, which:

1. **Extracts tasks** from `DataProto.non_tensor_batch["extra_info"]`
2. **Creates workflow instances** using `workflow_cls` for each task
3. **Executes workflows** in parallel threads (controlled by `n_parallel_tasks`)
4. **Calls Fireworks API** via `FireworksEngine` for LLM inference
5. **Collects episodes** with trajectories and rewards
6. **Transforms to DataProto** with tokenized prompts/responses

```mermaid
graph LR
    subgraph "generate_trajectories"
        ExtractTasks["batch.non_tensor_batch<br/>['extra_info']"]
        ExecuteTasks["agent_execution_engine<br/>.execute_tasks_verl"]
        
        WorkflowRun["workflow.run(task)"]
        FWInference["fireworks_engine<br/>.generate"]
        CollectEpisodes["Episode objects<br/>(trajectories + rewards)"]
        Transform["transform_results<br/>(to DataProto)"]
        
        ExtractTasks --> ExecuteTasks
        ExecuteTasks --> WorkflowRun
        WorkflowRun --> FWInference
        FWInference --> CollectEpisodes
        CollectEpisodes --> Transform
    end
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:182-258]()

---

## Rejection Sampling

The Fireworks backend uses episode-level rejection sampling to filter out tasks where all attempts succeed or all fail. This ensures training batches contain diverse outcomes for effective advantage computation.

### Rejection Sampling Logic

```mermaid
graph TB
    subgraph "Per-Task Filtering"
        GetUID["Get unique task_ids"]
        
        CheckAllCorrect["All episodes correct?"]
        CheckAllIncorrect["All episodes incorrect?"]
        CheckMixed["Mixed outcomes?"]
        
        DropAll["Drop UID<br/>(solve_all)"]
        DropNone["Drop UID<br/>(solve_none)"]
        KeepPartial["Keep UID<br/>(solve_partial)"]
        
        GetUID --> CheckAllCorrect
        GetUID --> CheckAllIncorrect
        GetUID --> CheckMixed
        
        CheckAllCorrect -->|Yes| DropAll
        CheckAllIncorrect -->|Yes| DropNone
        CheckMixed -->|Yes| KeepPartial
    end
    
    subgraph "Batch Accumulation"
        CountPartial["Count solve_partial"]
        CheckSize["solve_partial >= train_batch_size?"]
        Accumulate["Accumulate to buffer"]
        Sample["Sample train_batch_size UIDs"]
        
        KeepPartial --> CountPartial
        CountPartial --> CheckSize
        CheckSize -->|No| Accumulate
        CheckSize -->|Yes| Sample
    end
```

**Implementation:**

| Step | Code Reference | Action |
|------|---------------|--------|
| 1. Group by UID | `uids == uid` | Identify all episodes for each task |
| 2. Check correctness | `candidate_is_correct.any()` | Test if any episode succeeded |
| 3. Filter solve_none | `drop_uids.add(uid)` | Drop if all failed |
| 4. Filter solve_all | `drop_uids.add(uid)` | Drop if all succeeded |
| 5. Count partial | `solve_partial += 1` | Track mixed-outcome tasks |
| 6. Accumulate | `DataProto.concat([batch, new_batch])` | Merge with buffer |
| 7. Sample | `np.random.choice(unique_uids, size=train_batch_size)` | Select training batch |

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:192-257]()

---

## Model Weight Updates

A unique feature of the Fireworks backend is its integration with the Fireworks model registry. After each training step, LoRA adapter weights are uploaded to enable the updated model for subsequent rollouts.

### Update Workflow

```mermaid
graph TB
    subgraph "Local Training"
        UpdateActor["actor_wg.update_actor<br/>(PPO gradient update)"]
        SaveCheckpoint["_save_checkpoint<br/>(periodic)"]
        
        UpdateActor --> SaveCheckpoint
    end
    
    subgraph "Checkpoint Management"
        FindLatest["find_latest_ckpt_path<br/>(default_local_dir)"]
        GetActorPath["global_step_folder/actor"]
        GetLoRAPath["actor/lora_adapter"]
        
        SaveCheckpoint --> FindLatest
        FindLatest --> GetActorPath
        GetActorPath --> GetLoRAPath
    end
    
    subgraph "Fireworks Upload"
        BuildModelID["Build model_id<br/>(prefix + global_steps)"]
        UploadWeights["fireworks_engine<br/>.update_model_weights"]
        
        GetLoRAPath --> BuildModelID
        BuildModelID --> UploadWeights
    end
    
    subgraph "Next Rollout"
        UseUpdated["Fireworks API uses<br/>updated model"]
        
        UploadWeights --> UseUpdated
    end
```

**Configuration:**

```yaml
fireworks:
  deployment_id: "your-deployment-id"
  model_id_prefix: "my-model"
  return_token_ids: true
  concurrency: 128  # max_concurrency for Rollout workers
```

**Update Process:**

1. **Actor update** completes via `actor_wg.update_actor(batch)`
2. **Checkpoint saved** to `trainer.default_local_dir/global_{step}/actor/lora_adapter`
3. **Find latest checkpoint** using `find_latest_ckpt_path`
4. **Build model ID** as `{model_id_prefix}-{global_steps}` 
5. **Upload LoRA adapter** via `fireworks_engine.update_model_weights(fireworks_model_id, lora_adapter_path)`
6. **Next rollout uses** the updated model automatically

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:410-424]()

---

## Configuration

The Fireworks backend requires specific configuration sections for proper operation.

### Required Configuration Sections

```yaml
# Fireworks-specific settings
fireworks:
  deployment_id: "accounts/{account_id}/deployments/{deployment_id}"
  model_id_prefix: "my-trained-model"
  return_token_ids: true  # Required for token-level rewards
  concurrency: 128  # Max parallel requests

# Workflow settings (required)
rllm:
  workflow:
    name: "solver_judge"  # Workflow class name
    n_parallel_tasks: 128  # Concurrent workflow executions
    retry_limit: 3  # Max retries per task
    workflow_args:
      # Workflow-specific arguments
      parallel_solver_tasks: 8

  rejection_sample:
    enable: true  # Required for batch accumulation

  stepwise_advantage:
    enable: false  # Usually disabled for single-turn workflows

# Resource allocation
trainer:
  n_gpus_per_node: 8
  n_training_gpus_per_node: 8  # All GPUs for training (no local inference)
  nnodes: 1

# Ray resource pools
actor_pool_id: "actor_pool"
rollout_pool_id: "rollout_pool"  # No GPUs allocated
```

### Resource Pool Mapping

```mermaid
graph LR
    subgraph "Resource Allocation"
        TotalGPUs["n_gpus_per_node: 8"]
        TrainingGPUs["n_training_gpus_per_node: 8"]
        RolloutGPUs["Rollout GPUs: 0"]
        
        ActorPool["actor_pool<br/>(8 GPUs per node)"]
        RolloutPoolRes["rollout_pool<br/>(0 GPUs per node)"]
        
        TotalGPUs --> TrainingGPUs
        TotalGPUs --> RolloutGPUs
        TrainingGPUs --> ActorPool
        RolloutGPUs --> RolloutPoolRes
    end
    
    subgraph "Role Mapping"
        RoleActor["Role.Actor"]
        RoleRollout["Role.Rollout"]
        
        RoleActor --> ActorPool
        RoleRollout --> RolloutPoolRes
    end
```

**Sources:** [rllm/trainer/verl/train_workflow_pipeline.py:140-157]()

---

## Training Script

The `train_workflow_pipeline.py` script provides the entry point for Fireworks-based training.

### Script Structure

```python
# Key components from train_workflow_pipeline.py

@hydra.main(config_path="../config", config_name="agent_ppo_trainer", version_base=None)
def main(config):
    run_workflow_pipeline(config)

def run_workflow_pipeline(config):
    """Initialize Ray and launch PipelineTaskRunner"""
    ray.init(runtime_env=get_ppo_ray_runtime_env(), **ray_init_settings)
    runner = PipelineTaskRunner.remote()
    ray.get(runner.run.remote(config))

@ray.remote(num_cpus=1)
class PipelineTaskRunner:
    """Ray remote actor for distributed training"""
    
    def run(self, config, workflow_class=None, workflow_args=None):
        # Load tokenizer
        # Create resource pools
        # Load reward functions
        # Instantiate FireworksAgentWorkflowPPOTrainer
        # Initialize workers
        # Run training: trainer.fit_agent()
```

**Usage:**

```bash
python -m rllm.trainer.verl.train_workflow_pipeline \
  fireworks.deployment_id=accounts/.../deployments/... \
  fireworks.model_id_prefix=my-model \
  rllm.workflow.name=solver_judge \
  data.train_files=data/train.parquet
```

**Sources:** [rllm/trainer/verl/train_workflow_pipeline.py:16-191]()

---

## Workflow Integration

The Fireworks backend exclusively uses `AgentWorkflowEngine` for trajectory generation, not `AgentExecutionEngine` or `AgentSdkEngine`.

### Workflow Execution Flow

```mermaid
graph TB
    subgraph "AgentWorkflowEngine"
        InitPool["initialize_pool<br/>(n_parallel_tasks semaphore)"]
        ExecuteTasks["execute_tasks_verl<br/>(batch: DataProto)"]
        
        ExtractInfo["Extract extra_info<br/>(task dictionaries)"]
        CreateWorkflows["Create workflow instances<br/>(workflow_cls)"]
        
        InitPool --> ExecuteTasks
        ExecuteTasks --> ExtractInfo
        ExtractInfo --> CreateWorkflows
    end
    
    subgraph "Parallel Execution"
        Semaphore["Semaphore<br/>(n_parallel_tasks)"]
        ThreadPool["ThreadPoolExecutor<br/>(async execution)"]
        
        WorkflowRun["workflow.run(task)"]
        FWGen["fireworks_engine.generate<br/>(messages)"]
        CollectReward["Compute reward<br/>(reward_fn)"]
        
        CreateWorkflows --> Semaphore
        Semaphore --> ThreadPool
        ThreadPool --> WorkflowRun
        WorkflowRun --> FWGen
        FWGen --> CollectReward
    end
    
    subgraph "Result Transformation"
        BuildEpisodes["Build Episode objects<br/>(trajectories + metrics)"]
        Transform["transform_results_for_verl<br/>(to DataProto)"]
        
        CollectReward --> BuildEpisodes
        BuildEpisodes --> Transform
    end
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:116-123]()

---

## Limitations and Constraints

The Fireworks backend has specific limitations compared to other backends:

### Architectural Constraints

| Limitation | Reason | Alternative |
|------------|--------|-------------|
| **Workflow-only** | No agent-environment interaction support | Use VERL or Tinker for agent-based training |
| **No SDK support** | No trace collection infrastructure | Use VERL with VerlProxyManager for SDK workflows |
| **Single-turn focus** | Optimized for workflows without multi-step reasoning | Use VERL for multi-step agents |
| **External API dependency** | Requires Fireworks service availability | Use VERL or Tinker for offline training |
| **LoRA only** | Full model updates not supported via API | Use VERL or Tinker for full-parameter training |

### Resource Requirements

```mermaid
graph LR
    subgraph "Required Resources"
        LocalGPUs["Local GPUs<br/>(for training only)"]
        FWAPI["Fireworks API Access<br/>(for inference)"]
        FWRegistry["Fireworks Registry<br/>(for weight uploads)"]
    end
    
    subgraph "Not Required"
        InferenceGPUs["Inference GPUs<br/>(handled by Fireworks)"]
        vLLMServers["vLLM Servers"]
        ProxyServer["LiteLLM Proxy"]
    end
    
    LocalGPUs -->|Required| Training["Training Process"]
    FWAPI -->|Required| Training
    FWRegistry -->|Required| Training
```

**When to Use Fireworks Backend:**

- ✓ Training workflow-based agents (Solver-Judge, etc.)
- ✓ Limited local GPU resources (training only)
- ✓ Need for scalable inference via external API
- ✓ Single-turn or few-turn interactions
- ✓ LoRA-based model updates

**When NOT to Use:**

- ✗ Direct agent-environment interactions (use VERL)
- ✗ SDK-based workflows with trace collection (use VERL)
- ✗ Multi-step reasoning agents (use VERL)
- ✗ Full-parameter model training (use VERL or Tinker)
- ✗ Offline training without API access (use VERL or Tinker)

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:1-476](), [rllm/trainer/verl/train_workflow_pipeline.py:1-195]()

---

# Page: Backend Comparison and Selection

# Backend Comparison and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/math_tinker/train_math_tinker.py](examples/math_tinker/train_math_tinker.py)
- [examples/math_tinker/train_math_tinker.sh](examples/math_tinker/train_math_tinker.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [examples/solver_judge_tinker/train_solver_judge_flow_tinker.py](examples/solver_judge_tinker/train_solver_judge_flow_tinker.py)
- [examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh](examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh)
- [pyproject.toml](pyproject.toml)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/config/tinker_rl_trainer.yaml](rllm/trainer/config/tinker_rl_trainer.yaml)
- [rllm/trainer/tinker/tinker_agent_trainer.py](rllm/trainer/tinker/tinker_agent_trainer.py)
- [rllm/trainer/tinker/tinker_data_processor.py](rllm/trainer/tinker/tinker_data_processor.py)
- [rllm/trainer/tinker/tinker_policy_trainer.py](rllm/trainer/tinker/tinker_policy_trainer.py)
- [rllm/trainer/tinker/tinker_workflow_trainer.py](rllm/trainer/tinker/tinker_workflow_trainer.py)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)
- [rllm/utils/tracking.py](rllm/utils/tracking.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Overview

rLLM provides three training backends that implement different training architectures while exposing a unified `AgentTrainer` interface. The backends differ in their distributed computing model, memory efficiency strategy, and hardware requirements.

| Backend | Primary Trainer Class | Core Technology | Python Requirement |
|---------|----------------------|-----------------|-------------------|
| **verl** | [AgentPPOTrainer](rllm/trainer/verl/agent_ppo_trainer.py:33), [AgentWorkflowPPOTrainer](rllm/trainer/verl/agent_workflow_trainer.py:40) | Ray + vLLM/SGLang + FSDP | ≥3.10 |
| **tinker** | [TinkerAgentTrainer](rllm/trainer/tinker/tinker_agent_trainer.py:40), [TinkerWorkflowTrainer](rllm/trainer/tinker/tinker_workflow_trainer.py:32) | Tinker Service + LoRA | ≥3.11 |
| **fireworks** | Workflow-only (API-based) | Fireworks API | ≥3.10 |

The unified interface is exposed through [rllm/trainer/\_\_init\_\_.py](), which dispatches to the appropriate backend based on the `backend` parameter. See sections [3.1](#3.1), [3.2](#3.2), and [3.3](#3.3) for backend-specific details.

**Sources:** [README.md:24-50](), [pyproject.toml:74-92](), [rllm/trainer/verl/agent_ppo_trainer.py:33-48](), [rllm/trainer/tinker/tinker_agent_trainer.py:40-56]()

---

## Backend Comparison Matrix

### Core Characteristics

| Dimension | verl Backend | tinker Backend | fireworks Backend |
|-----------|--------------|----------------|-------------------|
| **Distributed Framework** | Ray (multi-node) | asyncio (single-process) | Ray (local) + API (remote) |
| **Model Distribution** | FSDP or Megatron-LM | None (single-process) | FSDP (local training) |
| **Parameter Efficiency** | Full fine-tuning | LoRA ([TinkerPolicyTrainer](rllm/trainer/tinker/tinker_policy_trainer.py:29)) | LoRA (via API) |
| **Inference Engine** | vLLM or SGLang ([VerlEngine](rllm/engine/rollout/verl_engine.py:12)) | Tinker ([TinkerEngine](rllm/engine/rollout/tinker_engine.py)) | Fireworks API |
| **Supported Modes** | Agent-Env, Workflow, SDK | Agent-Env, Workflow | Workflow only |
| **Config File** | [agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml:1) | [tinker_rl_trainer.yaml](rllm/trainer/config/tinker_rl_trainer.yaml:1) | Uses verl config |
| **GPU Requirement** | 1+ GPUs (8+ recommended) | 0-1 GPU (CPU supported) | None (remote) |

### Training Mode Support Matrix

| Mode | verl | tinker | fireworks | Trainer Class (verl) | Trainer Class (tinker) |
|------|------|--------|-----------|---------------------|----------------------|
| **Agent-Environment** | ✓ | ✓ | ✗ | [AgentPPOTrainer](rllm/trainer/verl/agent_ppo_trainer.py:33) | [TinkerAgentTrainer](rllm/trainer/tinker/tinker_agent_trainer.py:40) |
| **Workflow** | ✓ | ✓ | ✓ | [AgentWorkflowPPOTrainer](rllm/trainer/verl/agent_workflow_trainer.py:40) | [TinkerWorkflowTrainer](rllm/trainer/tinker/tinker_workflow_trainer.py:32) |
| **SDK** | ✓ | ✗ | ✗ | [AgentSdkTrainer](rllm/trainer/verl/agent_sdk_trainer.py) | N/A |

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:33-89](), [rllm/trainer/tinker/tinker_agent_trainer.py:40-119](), [rllm/engine/rollout/verl_engine.py:12-45](), [rllm/trainer/config/agent_ppo_trainer.yaml:1-94](), [rllm/trainer/config/tinker_rl_trainer.yaml:1-94]()

---

## Backend Architecture Comparison

### Backend Architecture Diagram

This diagram maps the three backend architectures to their concrete implementations in the codebase.

```mermaid
graph TB
    subgraph "verl_backend[verl Backend: Distributed Ray Architecture]"
        verl_trainer["AgentPPOTrainer<br/>agent_ppo_trainer.py:33"]
        verl_ray["RayWorkerGroup<br/>verl.single_controller.ray"]
        verl_actor["ActorRolloutRefWorker<br/>verl.workers.fsdp_workers"]
        verl_rollout["AsyncRolloutManager<br/>VerlEngine<br/>rollout/verl_engine.py:12"]
        verl_vllm["vLLM/SGLang servers<br/>HTTP endpoints"]
        
        verl_trainer --> verl_ray
        verl_ray --> verl_actor
        verl_ray --> verl_rollout
        verl_rollout --> verl_vllm
    end
    
    subgraph "tinker_backend[tinker Backend: Single-Process LoRA]"
        tinker_trainer["TinkerAgentTrainer<br/>tinker_agent_trainer.py:40"]
        tinker_service["tinker.ServiceClient<br/>base_url config"]
        tinker_policy["TinkerPolicyTrainer<br/>tinker_policy_trainer.py:29"]
        tinker_engine["TinkerEngine<br/>rollout/tinker_engine.py"]
        tinker_client["training_client<br/>sampling_client"]
        
        tinker_trainer --> tinker_service
        tinker_trainer --> tinker_policy
        tinker_trainer --> tinker_engine
        tinker_service --> tinker_client
    end
    
    subgraph "fireworks_backend[fireworks Backend: API-Based]"
        fireworks_trainer["FireworksAgentWorkflowPPOTrainer<br/>extends AgentWorkflowPPOTrainer"]
        fireworks_engine["OpenAIEngine<br/>rollout/openai_engine.py:17"]
        fireworks_api["client.chat.completions.create<br/>model=deployment_id"]
        
        fireworks_trainer --> fireworks_engine
        fireworks_engine --> fireworks_api
    end
    
    unified["AgentTrainer interface<br/>trainer/__init__.py"]
    
    unified -.backend=verl.-> verl_trainer
    unified -.backend=tinker.-> tinker_trainer
    unified -.backend=fireworks.-> fireworks_trainer
```

**Key Classes and Files:**

- **verl:** [AgentPPOTrainer](rllm/trainer/verl/agent_ppo_trainer.py:33-89), [VerlEngine](rllm/engine/rollout/verl_engine.py:12-23), [agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml:1-94)
- **tinker:** [TinkerAgentTrainer](rllm/trainer/tinker/tinker_agent_trainer.py:40-119), [TinkerPolicyTrainer](rllm/trainer/tinker/tinker_policy_trainer.py:29-189), [tinker_rl_trainer.yaml](rllm/trainer/config/tinker_rl_trainer.yaml:1-94)
- **fireworks:** Uses verl infrastructure with [OpenAIEngine](rllm/engine/rollout/openai_engine.py:17-231)

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:33-89](), [rllm/trainer/tinker/tinker_agent_trainer.py:40-119](), [rllm/engine/rollout/verl_engine.py:12-45](), [rllm/engine/rollout/openai_engine.py:17-39](), [rllm/trainer/tinker/tinker_policy_trainer.py:29-63]()

---

## Installation

### Package Dependencies

Each backend is installed as an optional extra via [pyproject.toml](pyproject.toml:60-92):

```bash
# verl backend (Python ≥3.10)
uv pip install -e .[verl]

# tinker backend (Python ≥3.11 required)
uv pip install -e .[tinker]

# fireworks backend (uses verl infrastructure)
uv pip install -e .[verl]  # then configure API credentials
```

### Dependency Breakdown

**verl extra ([pyproject.toml:74-81]()):
```toml
verl = [
    "verl==0.6.1",
    "torch>=2.8.0",
    "vllm>=0.10.2,<=0.11.0",
    "flash-attn>=2.8.1",
    "qwen-vl-utils",  # VLM support
]
```

**tinker extra ([pyproject.toml:89-92]()):
```toml
tinker = [
    "tinker ; python_version >= '3.11'",
    "tinker-cookbook @ git+https://...",
]
```

### Hardware-Specific Installation

For CUDA 12.8 systems with verl:
```bash
uv pip install -e .[verl] --torch-backend=cu128
```

For CPU-only training with tinker:
```bash
uv pip install -e .[tinker] --torch-backend=cpu
```

See [Installation Guide](#1.1) for complete setup instructions including Docker and alternative platforms (ROCm, Ascend).

**Sources:** [pyproject.toml:74-92](), [README.md:46-81](), [docs/getting-started/installation.md:19-46]()

---

## Backend-Specific Class Hierarchy

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Verl Backend Classes"
        AgentPPOTrainer["AgentPPOTrainer<br/>(agent_ppo_trainer.py)"]
        AgentWorkflowPPOTrainer["AgentWorkflowPPOTrainer<br/>(agent_workflow_trainer.py)"]
        AgentSdkTrainer["AgentSdkTrainer<br/>(agent_sdk_trainer.py)"]
        RayPPOTrainer["RayPPOTrainer<br/>(verl.trainer.ppo.ray_trainer)"]
        
        RayPPOTrainer --> AgentPPOTrainer
        AgentPPOTrainer --> AgentWorkflowPPOTrainer
        RayPPOTrainer --> AgentSdkTrainer
    end
    
    subgraph "Tinker Backend Classes"
        TinkerAgentTrainer["TinkerAgentTrainer<br/>(tinker_agent_trainer.py)"]
        TinkerWorkflowTrainer["TinkerWorkflowTrainer<br/>(tinker_workflow_trainer.py)"]
        TinkerPolicyTrainer["TinkerPolicyTrainer<br/>(tinker_policy_trainer.py)"]
        
        TinkerAgentTrainer --> TinkerWorkflowTrainer
        TinkerAgentTrainer --> TinkerPolicyTrainer
    end
    
    subgraph "Fireworks Backend Classes"
        FireworksAgentWorkflowPPOTrainer["FireworksAgentWorkflowPPOTrainer<br/>(agent_workflow_trainer_fireworks.py)"]
        
        AgentWorkflowPPOTrainer --> FireworksAgentWorkflowPPOTrainer
    end
    
    subgraph "Unified Interface"
        AgentTrainer_Interface["AgentTrainer<br/>(trainer/__init__.py)"]
    end
    
    AgentTrainer_Interface -.backend='verl'.-> AgentPPOTrainer
    AgentTrainer_Interface -.backend='tinker'.-> TinkerAgentTrainer
    AgentTrainer_Interface -.backend='fireworks'.-> FireworksAgentWorkflowPPOTrainer
```

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:33-53](), [rllm/trainer/tinker/tinker_agent_trainer.py:40-89](), [rllm/trainer/tinker/tinker_workflow_trainer.py:32-127](), [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:42-65]()

---

## Configuration Structure

### Configuration Files

Both backends use Hydra/OmegaConf for configuration but with distinct schemas:

| Backend | Config File | Key Sections |
|---------|------------|--------------|
| verl | [agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml:1-94) | `actor_rollout_ref`, `algorithm`, `data`, `rllm`, `trainer` |
| tinker | [tinker_rl_trainer.yaml](rllm/trainer/config/tinker_rl_trainer.yaml:1-94) | `model`, `training`, `sampling`, `algorithm`, `data`, `trainer` |

### Configuration Key Mapping

Critical configuration parameters that differ between backends:

| Concept | verl Config Path | tinker Config Path |
|---------|-----------------|-------------------|
| **Rollouts per task** | `actor_rollout_ref.rollout.n` | `training.group_size` |
| **Learning rate** | `actor_rollout_ref.actor.optim.lr` | `training.learning_rate` |
| **Sampling temp** | `actor_rollout_ref.rollout.temperature` | `sampling.temperature` |
| **Advantage estimator** | `algorithm.adv_estimator` | `algorithm.adv_estimator` |
| **Batch size** | `data.train_batch_size` | `data.train_batch_size` |
| **Stepwise mode** | `rllm.stepwise_advantage.enable` | (implicit via `algorithm.grouping_level`) |

### Example: verl Configuration

```yaml
# File: rllm/trainer/config/agent_ppo_trainer.yaml
actor_rollout_ref:
  rollout:
    mode: async  # Required
    name: vllm  # or sglang
    n: 16  # Rollouts per task
    val_kwargs:
      do_sample: True
  actor:
    strategy: fsdp  # or megatron
    optim:
      lr: 1e-6

algorithm:
  adv_estimator: grpo  # or reinforce, remax
  gamma: 1.0
  norm_adv_by_std_in_grpo: true

rllm:
  stepwise_advantage:
    enable: false
    mode: broadcast  # or per_step
```

### Example: tinker Configuration

```yaml
# File: rllm/trainer/config/tinker_rl_trainer.yaml
tinker_base_url: null  # Use local service

model:
  name: "Qwen/Qwen3-8B"
  lora_rank: 32
  train_unembed: true  # Set false for Fireworks compatibility

training:
  group_size: 16  # Rollouts per task
  learning_rate: 2e-5
  num_minibatches: 1  # Streaming training

algorithm:
  adv_estimator: grpo  # or reinforce, distill
  grouping_level: trajectory  # or step
  norm_adv_by_std_in_grpo: false
```

### Runtime Overrides

Both backends support Hydra CLI overrides:

```bash
# verl
python train.py actor_rollout_ref.rollout.n=32 data.train_batch_size=128

# tinker
python train.py training.group_size=32 data.train_batch_size=128
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:1-94](), [rllm/trainer/config/tinker_rl_trainer.yaml:1-94](), [examples/math_tinker/train_math_tinker.sh:23-44](), [examples/geo3k/train_geo3k.sh:5-57]()

---

## Training Mode Support

### Supported Training Modes by Backend

```mermaid
graph LR
    subgraph "Agent-Environment Mode"
        AE_Verl["✓ Verl<br/>AgentPPOTrainer"]
        AE_Tinker["✓ Tinker<br/>TinkerAgentTrainer"]
        AE_Fireworks["✗ Fireworks<br/>Not supported"]
    end
    
    subgraph "Workflow Mode"
        W_Verl["✓ Verl<br/>AgentWorkflowPPOTrainer"]
        W_Tinker["✓ Tinker<br/>TinkerWorkflowTrainer"]
        W_Fireworks["✓ Fireworks<br/>FireworksAgentWorkflowPPOTrainer"]
    end
    
    subgraph "SDK Mode"
        SDK_Verl["✓ Verl<br/>AgentSdkTrainer"]
        SDK_Tinker["✗ Tinker<br/>Not supported"]
        SDK_Fireworks["✗ Fireworks<br/>Not supported"]
    end
```

| Training Mode | Verl | Tinker | Fireworks | Description |
|--------------|------|--------|-----------|-------------|
| **Agent-Environment** | ✓ | ✓ | ✗ | Direct `BaseAgent` + `BaseEnv` interaction |
| **Workflow** | ✓ | ✓ | ✓ | High-level workflow classes with multiple sub-agents |
| **SDK** | ✓ | ✗ | ✗ | Arbitrary user-defined workflows via `agent_run_func` |

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:33-48](), [rllm/trainer/tinker/tinker_agent_trainer.py:40-56](), [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:42-54](), [rllm/trainer/verl/agent_sdk_trainer.py:44-78]()

---

## Initialization and Execution Flow

### Backend Initialization Comparison

```mermaid
sequenceDiagram
    participant User
    participant AgentTrainer
    participant Backend
    participant Workers
    
    Note over User,Workers: Verl Backend Flow
    User->>AgentTrainer: AgentTrainer(backend='verl')
    AgentTrainer->>Backend: VerlBackend.__init__()
    Backend->>Workers: ray.init()
    Backend->>Workers: Create worker groups<br/>(Actor, Rollout, Critic, Ref)
    Workers-->>Backend: Ready
    Backend-->>AgentTrainer: Initialized
    
    Note over User,Workers: Tinker Backend Flow
    User->>AgentTrainer: AgentTrainer(backend='tinker')
    AgentTrainer->>Backend: TinkerBackend.__init__()
    Backend->>Backend: tinker.ServiceClient(base_url)
    Backend->>Backend: create_lora_training_client_async()
    Backend->>Backend: create_sampling_client()
    Backend-->>AgentTrainer: Initialized
    
    Note over User,Workers: Fireworks Backend Flow
    User->>AgentTrainer: AgentTrainer(backend='fireworks')
    AgentTrainer->>Backend: FireworksBackend.__init__()
    Backend->>Workers: Create local actor workers
    Backend->>Backend: FireworksEngine(deployment_id)
    Backend-->>AgentTrainer: Initialized
```

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:62-88](), [rllm/trainer/tinker/tinker_agent_trainer.py:89-119](), [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:68-122]()

---

## Memory and Compute Requirements

### Resource Utilization by Backend

| Backend | Training Memory | Inference Memory | CPU Cores | Typical Setup |
|---------|----------------|------------------|-----------|---------------|
| verl | ~40GB per GPU (FSDP) | ~20GB per GPU (vLLM) | 4-8 per GPU | 8x A100 80GB |
| tinker | ~8GB (LoRA r=32) | Shared with training | 4-8 | 1x A100 40GB or CPU |
| fireworks | 0 (remote) | 0 (remote) | 2-4 | API access only |

### verl Resource Management

The verl backend partitions GPUs between training and inference via [ResourcePoolManager](rllm/trainer/verl/train_agent_ppo.py:127-154):

```python
# File: rllm/trainer/verl/train_agent_ppo.py:136-144
global_pool_id = "global_pool"
resource_pool_spec = {
    global_pool_id: [config.trainer.n_gpus_per_node] * config.trainer.nnodes,
}
mapping = {
    Role.ActorRollout: global_pool_id,  # Training + inference
    Role.Critic: global_pool_id,
}
```

**Worker Group Creation ([agent_ppo_trainer.py:62-88]()):**
- `ActorRolloutRefWorker`: Handles both training (FSDP) and inference (vLLM)
- `CriticWorker`: Value function estimation
- `RefPolicy`: KL divergence computation (optional)

**Memory Optimizations:**
- FSDP parameter offloading: [agent_ppo_trainer.yaml:26]()
- Optimizer state offloading: [agent_ppo_trainer.yaml:27]()
- Gradient checkpointing: [agent_ppo_trainer.yaml:25]()

### tinker Resource Management

The tinker backend uses a single process without distributed coordination:

```python
# File: rllm/trainer/tinker/tinker_agent_trainer.py:90-94
service_client = tinker.ServiceClient(base_url=self.config.tinker_base_url)
self.trainer = TinkerPolicyTrainer(config=config, service_client=service_client)
```

**Memory Characteristics:**
- LoRA reduces trainable parameters: `model.lora_rank=32` → ~100MB checkpoint
- Training and sampling share same model instance
- Supports CPU-only training ([docs/getting-started/installation.md:33-37]())

**Streaming Architecture ([tinker_agent_trainer.py:195-238]()):**
- Minibatch streaming: `num_minibatches=1` for memory efficiency
- Asynchronous episode generation overlaps compute and sampling

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:127-154](), [rllm/trainer/verl/agent_ppo_trainer.py:62-88](), [rllm/trainer/tinker/tinker_agent_trainer.py:90-119](), [rllm/trainer/tinker/tinker_agent_trainer.py:195-238](), [docs/getting-started/installation.md:33-37]()

---

## Performance Characteristics

### Measured Throughput

Performance metrics from reference configurations:

| Metric | verl (8 GPUs) | tinker (1 GPU) | Notes |
|--------|--------------|----------------|-------|
| **Initialization** | 2-5 min | <30 sec | Ray cluster vs single process |
| **Samples/min** | 400-800 | 10-30 | Depends on model size, batch size |
| **GPU memory** | ~40GB/GPU (FSDP) | ~8GB (LoRA r=32) | With model sharding |
| **Checkpoint size** | ~10GB (full model) | ~100MB (LoRA) | Per checkpoint |
| **Validation latency** | ~5-10 min/500 samples | ~15-30 min/500 samples | Includes inference |

### Representative Configurations

**verl - VLM Training ([examples/geo3k/train_geo3k.sh]()):**
```bash
data.train_batch_size=32
actor_rollout_ref.rollout.n=8
trainer.n_gpus_per_node=8
# ~256 samples per step (32 * 8)
```

**tinker - Math Training ([examples/math_tinker/train_math_tinker.sh]()):**
```bash
data.train_batch_size=128
training.group_size=16
# 2048 samples per batch (128 * 16)
# Streaming: num_minibatches=1
```

### Bottleneck Analysis

**verl bottlenecks:**
- Ray worker initialization: 1-2 minutes
- FSDP all-gather: Scales with model size
- vLLM warmup: First batch slower

**tinker bottlenecks:**
- Single-GPU inference: No parallelism
- CPU training: 10-50x slower than GPU
- API rate limits (if using remote Tinker service)

**Sources:** [examples/geo3k/train_geo3k.sh:7-33](), [examples/math_tinker/train_math_tinker.sh:26-44](), [rllm/trainer/tinker/tinker_agent_trainer.py:195-238]()

---

## Feature Support

### Algorithm Features

| Feature | verl | tinker | Implementation |
|---------|------|--------|----------------|
| **Advantage Estimators** | GRPO, REINFORCE, REMAX | GRPO, REINFORCE, distill | [algorithm.adv_estimator](rllm/trainer/config/agent_ppo_trainer.yaml:23) |
| **Stepwise Advantage** | ✓ (broadcast/per_step) | ✓ (trajectory/step) | [rllm.stepwise_advantage](rllm/trainer/config/agent_ppo_trainer.yaml:49-52) |
| **Rejection Sampling** | ✓ | ✓ | [rllm.rejection_sample](rllm/trainer/config/agent_ppo_trainer.yaml:62-64) |
| **Distillation** | ✓ | ✓ | [algorithm.adv_estimator=distill](rllm/trainer/config/tinker_rl_trainer.yaml:34) |
| **KL Penalty** | ✓ (in reward or loss) | ✗ | [algorithm.use_kl_in_reward](rllm/trainer/config/agent_ppo_trainer.yaml) |

### Training Infrastructure

| Feature | verl | tinker | Key Classes |
|---------|------|--------|-------------|
| **FSDP** | ✓ | ✗ | [ActorRolloutRefWorker](rllm/trainer/verl/agent_ppo_trainer.py:100-103) |
| **Megatron-LM** | ✓ | ✗ | [train_agent_ppo.py:119-124]() |
| **LoRA** | ✗ | ✓ | [TinkerPolicyTrainer](rllm/trainer/tinker/tinker_policy_trainer.py:136-146) |
| **Multi-node** | ✓ (Ray) | ✗ | [trainer.nnodes](rllm/trainer/config/agent_ppo_trainer.yaml) |
| **CPU training** | ✗ | ✓ | [docs/installation.md:33-37]() |

### VLM Support

Both backends support vision-language models:

**verl:** Via [processor](rllm/trainer/verl/train_agent_ppo.py:90-95) and [Qwen2VLImageProcessor](rllm/engine/agent_workflow_engine.py:481-509)

**tinker:** Via [AutoProcessor](rllm/trainer/tinker/tinker_workflow_trainer.py:88-99) and [image_processor](rllm/engine/rollout/tinker_engine.py)

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:23-64](), [rllm/trainer/config/tinker_rl_trainer.yaml:34-46](), [rllm/trainer/verl/train_agent_ppo.py:100-124](), [rllm/trainer/tinker/tinker_policy_trainer.py:136-146](), [rllm/engine/agent_workflow_engine.py:481-509]()

---

## Checkpointing

### Checkpoint Structure

| Backend | Checkpoint Type | Size | Resumption Method |
|---------|----------------|------|-------------------|
| verl | Full FSDP state | ~10GB | [_load_checkpoint()](rllm/trainer/verl/agent_ppo_trainer.py:142) |
| tinker | LoRA weights | ~100MB | [resume_from_tinker_id](rllm/trainer/config/tinker_rl_trainer.yaml:87) |

### verl Checkpointing

Checkpoints are saved via [_save_checkpoint()](rllm/trainer/verl/agent_ppo_trainer.py:435-437):

```python
# File: rllm/trainer/verl/agent_ppo_trainer.py:435-437
if self.config.trainer.save_freq > 0 and \
   self.global_steps % self.config.trainer.save_freq == 0:
    self._save_checkpoint()
```

**Contents:**
- FSDP-sharded model state (distributed across ranks)
- Optimizer state (AdamW)
- Global step counter
- Config snapshot

**Resumption:** Automatic on trainer initialization if checkpoint exists.

### tinker Checkpointing

Checkpoints are managed by [TinkerPolicyTrainer](rllm/trainer/tinker/tinker_policy_trainer.py:283-301):

```python
# File: rllm/trainer/tinker/tinker_agent_trainer.py:283-286
path_dict = await self.trainer.save_checkpoint_async(batch_idx, kind="sampler")
sampling_client = self.trainer.create_sampling_client(path_dict["sampler_path"])

# For full state (training resumption)
await self.trainer.save_checkpoint_async(batch_idx, kind="state")
```

**Checkpoint kinds:**
- `"sampler"`: LoRA weights only (for inference)
- `"state"`: Full training state (optimizer, gradients)
- `"both"`: Combined checkpoint

**Resumption from Tinker ID:**
```yaml
# File: rllm/trainer/config/tinker_rl_trainer.yaml:87
trainer:
  resume_from_tinker_id: 'tinker://uuid/weights/000060'
```

This path is parsed in [tinker_policy_trainer.py:74-100]() to extract the checkpoint name and resume training.

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:142-437](), [rllm/trainer/tinker/tinker_policy_trainer.py:64-131](), [rllm/trainer/tinker/tinker_agent_trainer.py:283-291](), [rllm/trainer/config/tinker_rl_trainer.yaml:87]()

---

## Backend Selection

### Selection Decision Tree

```mermaid
graph TD
    Start["Requirements"]
    
    Start --> GPU{"Local GPU<br/>availability?"}
    
    GPU -->|None| FW["fireworks<br/>API-based<br/>Workflow only"]
    
    GPU -->|1+ GPUs| Scale{"Scale<br/>requirements?"}
    
    Scale -->|Multi-node| VERL["verl<br/>Ray + FSDP<br/>All modes"]
    
    Scale -->|Single node| Complexity{"Setup<br/>complexity?"}
    
    Complexity -->|Low tolerance| TINKER["tinker<br/>Single-process<br/>Agent-Env, Workflow"]
    
    Complexity -->|Can handle| Memory{"Memory<br/>constraints?"}
    
    Memory -->|Tight| TINKER
    Memory -->|Ample| Python{"Python<br/>version?"}
    
    Python -->|3.11+| TINKER
    Python -->|3.10 only| VERL
```

### Use Case Matrix

| Scenario | Recommended Backend | Rationale |
|----------|-------------------|-----------|
| Research prototype (1 GPU) | tinker | Fast iteration, low setup |
| Production training (8+ GPUs) | verl | Distributed, scalable |
| VLM with limited VRAM | tinker | LoRA memory efficiency |
| Multi-node cluster | verl | Only backend with Ray |
| SDK/function-based workflows | verl | [AgentSdkTrainer](rllm/trainer/verl/agent_sdk_trainer.py) only |
| CPU-only development | tinker | Only backend supporting CPU |
| API-based (no local GPU) | fireworks | Remote inference |

### Technical Constraints

**Choose verl if:**
- Training requires >1 node
- Need FSDP or Megatron-LM
- Using SDK mode ([agent_run_func](rllm/trainer/verl/train_agent_ppo.py:157-168))
- Have infrastructure for Ray

**Choose tinker if:**
- Python 3.11+ available
- Single GPU or CPU sufficient
- Prefer simple single-process debugging
- Need <5 minute startup time

**Choose fireworks if:**
- No local GPU access
- Only training workflows (not agent-env)
- Acceptable to use remote API

**Sources:** [README.md:24-50](), [rllm/trainer/verl/train_agent_ppo.py:157-168](), [rllm/trainer/tinker/tinker_agent_trainer.py:40-56](), [docs/getting-started/installation.md:13-46]()

---

## Usage Examples

### Example 1: Math Agent (tinker)

From [examples/math_tinker/train_math_tinker.sh:23-44]():

```bash
python -m examples.math_tinker.train_math_tinker \
    model.name=Qwen/Qwen3-30B-A3B \
    model.lora_rank=32 \
    training.group_size=16 \
    data.train_batch_size=128 \
    algorithm.adv_estimator=grpo \
    trainer.default_local_dir='/tmp/rllm-tinker-math'
```

**Key Configuration:**
- `model.lora_rank=32`: LoRA rank for parameter efficiency
- `training.group_size=16`: GRPO with 16 rollouts per task
- Agent-environment mode via [TinkerAgentTrainer](rllm/trainer/tinker/tinker_agent_trainer.py:40)

**Python Code ([examples/math_tinker/train_math_tinker.py:34-44]()):**
```python
trainer = AgentTrainer(
    config=config,
    agent_class=MathAgentWithFewshot,
    env_class=SingleTurnEnvironment,
    agent_args={"use_fewshot": True},
    env_args={"reward_fn": math_reward_fn},
    train_dataset=train_dataset,
    val_dataset=test_dataset,
    backend="tinker",
)
```

### Example 2: VLM Training (verl)

From [examples/geo3k/train_geo3k.sh:5-57]():

```bash
python -m examples.geo3k.train_geo3k \
    actor_rollout_ref.model.path=Qwen/Qwen3-VL-2B-Instruct \
    actor_rollout_ref.actor.strategy=fsdp \
    actor_rollout_ref.rollout.tensor_model_parallel_size=1 \
    actor_rollout_ref.rollout.n=8 \
    trainer.n_gpus_per_node=8 \
    data.train_batch_size=32 \
    rllm.workflow.use_workflow=True
```

**Key Configuration:**
- `actor.strategy=fsdp`: Full model sharding across GPUs
- `rollout.tensor_model_parallel_size=1`: vLLM tensor parallelism
- Workflow mode via [AgentWorkflowPPOTrainer](rllm/trainer/verl/agent_workflow_trainer.py:40)

### Example 3: Solver-Judge Workflow (tinker)

From [examples/solver_judge_tinker/train_solver_judge_flow_tinker.py:14-25]():

```python
trainer = AgentTrainer(
    workflow_class=SolverJudgeWorkflow,
    workflow_args={
        "n_solutions": 2,
        "reward_function": countdown_reward_fn,
    },
    config=config,
    backend="tinker",
)
```

**Command ([examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh:5-26]()):**
```bash
python -m examples.solver_judge_tinker.train_solver_judge_flow_tinker \
    model.name=Qwen/Qwen3-4B-Instruct-2507 \
    training.group_size=4 \
    algorithm.grouping_level=trajectory \
    data.train_batch_size=64
```

**Sources:** [examples/math_tinker/train_math_tinker.sh:23-44](), [examples/math_tinker/train_math_tinker.py:34-44](), [examples/geo3k/train_geo3k.sh:5-57](), [examples/solver_judge_tinker/train_solver_judge_flow_tinker.py:14-25](), [examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh:5-26]()

---

## Known Limitations

### Backend Constraints

| Backend | Constraint | Impact | Workaround |
|---------|-----------|--------|-----------|
| **verl** | Ray initialization overhead | 2-5 min startup | Use persistent Ray cluster |
| verl | FSDP memory overhead | ~40GB per GPU minimum | Use LoRA via tinker |
| verl | Complex configuration | Steep learning curve | Start with [examples/](examples/) |
| **tinker** | Python 3.11+ required | Install limitation | Use verl if 3.10 only |
| tinker | Single-process only | No multi-node | Use verl for scale |
| tinker | No SDK mode | Function-based workflows unsupported | Use verl [AgentSdkTrainer](rllm/trainer/verl/agent_sdk_trainer.py) |
| **fireworks** | Workflow mode only | Agent-env unsupported | Use verl or tinker |
| fireworks | API dependency | Requires internet + API key | Use verl for local |

### Version Compatibility

- verl requires `torch>=2.8.0` and `vllm>=0.10.2,<=0.11.0` ([pyproject.toml:74-81]())
- tinker requires `python_version >= '3.11'` ([pyproject.toml:89-92]())
- Both support CUDA 12.4+ via `--torch-backend=cu128`

### Unsupported Combinations

- Cannot train agent-env mode with fireworks backend
- Cannot use SDK mode with tinker backend
- Cannot run tinker on Python 3.10 (package constraint)
- verl does not support CPU-only training

**Sources:** [pyproject.toml:74-92](), [README.md:40-41](), [rllm/trainer/verl/agent_sdk_trainer.py:44-78](), [docs/getting-started/installation.md:13-46]()

---

## Cross-Backend Migration

### Configuration Translation

When migrating training scripts between backends:

| Parameter | verl Path | tinker Path | Type |
|-----------|-----------|-------------|------|
| **Rollouts per task** | `actor_rollout_ref.rollout.n` | `training.group_size` | int |
| **Learning rate** | `actor_rollout_ref.actor.optim.lr` | `training.learning_rate` | float |
| **Temperature** | `actor_rollout_ref.rollout.temperature` | `sampling.temperature` | float |
| **Advantage mode** | `rllm.stepwise_advantage.enable` | `algorithm.grouping_level` | bool / str |
| **Norm by std** | `algorithm.norm_adv_by_std_in_grpo` | `algorithm.norm_adv_by_std_in_grpo` | bool |

### Checkpoint Conversion

**verl → tinker:**
1. Extract base model from FSDP checkpoint
2. Train LoRA adapters via tinker from this base
3. Cannot directly convert FSDP state to LoRA

**tinker → verl:**
1. Load base model in verl
2. Merge LoRA weights: `base_model.merge_and_unload()`
3. Use as initialization for FSDP training

### Code Changes Required

**Trainer initialization:**

```python
# verl
trainer = AgentTrainer(..., backend="verl")

# tinker
trainer = AgentTrainer(..., backend="tinker")
```

**Config file:**

```python
# verl: Use agent_ppo_trainer.yaml
@hydra.main(config_name="agent_ppo_trainer")

# tinker: Use tinker_rl_trainer.yaml
@hydra.main(config_name="tinker_rl_trainer")
```

**Worker imports (if accessing internals):**

```python
# verl
from verl.workers.fsdp_workers import ActorRolloutRefWorker

# tinker
from rllm.trainer.tinker.tinker_policy_trainer import TinkerPolicyTrainer
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:9-94](), [rllm/trainer/config/tinker_rl_trainer.yaml:10-94](), [examples/math_tinker/train_math_tinker.sh:26-33]()

---

## Summary Table

### Quick Reference Guide

| Criterion | Best Backend | Notes |
|-----------|-------------|-------|
| **Research/Prototyping** | Tinker | Fast iteration, low setup overhead |
| **Production Scale** | Verl | Multi-node, FSDP, scalability |
| **No Local GPUs** | Fireworks | Cloud-based, API access needed |
| **VLM Training** | Verl | Better multi-GPU support |
| **CPU-only Training** | Tinker | Only backend supporting CPU |
| **Single GPU** | Tinker | LoRA more memory-efficient |
| **Multi-agent Workflows** | Tinker or Verl | Both support workflow mode |
| **Custom Workflows (SDK)** | Verl | Only backend with SDK mode |
| **Low Memory** | Tinker | LoRA reduces memory footprint |
| **High Throughput** | Verl | Distributed architecture |

**Sources:** [README.md:24-99](), [docs/getting-started/installation.md:1-103](), [pyproject.toml:60-92]()

---

# Page: Agents and Environments

# Agents and Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)

</details>



## Purpose and Scope

This document describes the agent and environment abstractions in rLLM and their domain-specific implementations. Agents define how language models interact with tasks through multi-turn reasoning, while environments provide the execution contexts for those tasks. Together, they enable reinforcement learning training across diverse problem domains.

For information about how agents and environments are orchestrated during training, see [Agent Execution Engine](#2.2). For details on reward evaluation across domains, see [Reward System](#5). For training configuration and workflows, see [Workflow Engine](#2.4).

---

## Agent and Environment Interaction Protocol

### Core Abstractions

rLLM defines two fundamental protocols for agent-environment interaction:

**BaseAgent Protocol** (`rllm/agents/agent.py`):
- Maintains conversation state via `chat_completions` property
- Implements `reset()` to initialize state for new episodes
- Processes environment observations via `update_from_env(observation, reward, done, info)`
- Processes model responses via `update_from_model(response)` and returns `Action`
- Tracks episode history in `trajectory` property containing `Trajectory` objects

**BaseEnv Protocol** (`rllm/environments/base/base_env.py`):
- Implements `reset()` returning `(observation: str, info: dict)`
- Implements `step(action)` returning `(observation: str, reward: float, done: bool, info: dict)`
- Implements `close()` for resource cleanup
- Implements `from_dict(task_dict)` class method for instantiation from task specifications
- Implements `is_multithread_safe()` class method indicating thread-safety for concurrent execution

### Interaction Flow

```mermaid
sequenceDiagram
    participant AEE as AgentExecutionEngine
    participant Agent as BaseAgent
    participant Env as BaseEnv
    participant RE as RolloutEngine
    participant Parser as ChatTemplateParser

    AEE->>Env: reset()
    Env-->>AEE: observation, info
    AEE->>Agent: update_from_env(obs, reward=0, done=False, info)
    
    loop Each Step
        Agent->>Agent: build chat_completions
        AEE->>Parser: parse(chat_completions)
        Parser-->>AEE: formatted_prompt
        AEE->>RE: get_model_response(prompt)
        RE-->>AEE: model_output (text, tokens, logprobs)
        AEE->>Agent: update_from_model(response)
        Agent-->>AEE: Action
        AEE->>Env: step(action)
        Env-->>AEE: next_obs, reward, done, info
        AEE->>Agent: update_from_env(next_obs, reward, done, info)
        
        alt Episode Complete
            break done == True
            end
        end
    end
    
    AEE->>Env: close()
```

**Sources:** [rllm/engine/agent_execution_engine.py:180-429](), [rllm/agents/agent.py]()

### Data Structures

The interaction generates structured trajectory data:

| Structure | Description | Key Fields |
|-----------|-------------|------------|
| `Step` | Single interaction turn | `observation`, `action`, `reward`, `done`, `thought`, `model_response`, `chat_completions`, `info`, `mc_return` |
| `Trajectory` | Sequence of steps for one episode | `steps: list[Step]`, `task: dict`, `reward: float`, `name: str` |
| `Action` | Wrapper for agent actions | `action: str` - the action string to execute in environment |
| `Episode` | Container for workflow executions | `trajectories: list[Trajectory]`, `task: dict`, `is_correct: bool`, `metrics: dict` |

**Sources:** [rllm/agents/agent.py:1-100]()

---

## Software Engineering Domain

### Architecture Overview

```mermaid
graph TB
    subgraph "Task Input"
        GH["GitHub Issue<br/>(instance_id, repo, problem_statement)"]
        DS["Dataset<br/>R2E-Gym/SWE-Bench"]
    end
    
    subgraph "SWE Environment"
        SWEEnv["SWEEnv<br/>rllm/environments/swe/swe.py"]
        R2E["RepoEnv<br/>r2egym.agenthub.environment.env"]
        Docker["Docker/Kubernetes<br/>Sandboxed Repository"]
        Tools["Command Files"]
        
        SWEEnv -->|wraps| R2E
        R2E -->|manages| Docker
        R2E -->|loads| Tools
    end
    
    subgraph "SWE Agent"
        SWEAgent["SWEAgent<br/>rllm/agents/swe_agent.py"]
        Scaffold["Scaffold Type<br/>r2egym/sweagent"]
        SysPrompt["System Prompts<br/>SWE_SYSTEM_PROMPT"]
        
        SWEAgent -->|uses| Scaffold
        SWEAgent -->|formats with| SysPrompt
    end
    
    subgraph "Agent Actions"
        FileEdit["file_editor<br/>view/create/str_replace/insert"]
        Search["search<br/>term + path"]
        Bash["execute_bash<br/>cmd"]
        Finish["finish<br/>submit"]
    end
    
    GH --> DS
    DS --> SWEEnv
    SWEEnv --> SWEAgent
    SWEAgent --> FileEdit
    SWEAgent --> Search
    SWEAgent --> Bash
    SWEAgent --> Finish
```

**Sources:** [rllm/environments/swe/swe.py](), [rllm/agents/swe_agent.py](), [rllm/agents/system_prompts.py:77-192]()

### SWEEnv Implementation

The `SWEEnv` class ([rllm/environments/swe/swe.py:47-189]()) provides a wrapper around R2E-Gym's `RepoEnv`:

**Initialization Parameters:**
- `entry: dict` - Task specification containing `instance_id`, `repo`, `problem_statement`, test files
- `backend: str` - Execution backend (`"docker"` or `"kubernetes"`)
- `scaffold: str` - Command scaffold type (`"r2egym"` or `"sweagent"`)
- `step_timeout: int` - Maximum seconds per step (default: 90)
- `reward_timeout: int` - Maximum seconds for reward computation (default: 300)

**Key Methods:**
- `reset()` returns task instruction string and info dict
- `step(action: str | Action)` executes commands and returns `(observation, reward, done, info)`
- `compute_final_reward()` runs test suite in sandboxed environment and returns pass/fail reward
- `from_dict(extra_info: dict)` factory method for creating instances from task dictionaries

**Scaffold Variants:**

The environment supports two command scaffolds defined by R2E-Gym:

| Scaffold | Command Files | Description |
|----------|---------------|-------------|
| `r2egym` | `file_editor.py`, `search.py`, `execute_bash.py`, `finish.py` | Advanced file editor with fine-grained control |
| `sweagent` | `str_replace_editor.py`, `execute_bash.py`, `submit.py` | Simple string-based editor |

**Sources:** [rllm/environments/swe/swe.py:24-36]()

### SWEAgent Implementation

The `SWEAgent` class ([rllm/agents/swe_agent.py:61-189]()) manages conversation state and action formatting:

**Agent Configuration:**
- `use_fn_calling: bool` - Whether to use function calling format (default: `False`)
- `format_model_response: bool` - Whether to reformat responses (default: `False`)  
- `scaffold: str` - Must match environment scaffold (`"r2egym"` or `"sweagent"`)

**System Prompts:**
- `SWE_SYSTEM_PROMPT` - XML-based function calling format ([rllm/agents/system_prompts.py:80-191]())
- `SWEAGENT_SYSTEM_PROMPT` - String replacement editor format ([rllm/agents/system_prompts.py:193-250]())

**Action Parsing:**

Actions are formatted as XML strings:
```xml
<function=file_editor>
<parameter=command>view</parameter>
<parameter=path>/testbed/myfile.py</parameter>
</function>
```

The `parse_xml_response()` function ([rllm/agents/swe_agent.py:29-56]()) extracts thought and action components from model responses.

**State Management:**
- `messages: list[dict]` - Conversation history with system, user, assistant roles
- `step: int` - Current step counter
- Automatically appends remaining steps warnings when approaching `max_steps`
- Injects token limit warnings when exceeding `TOKEN_WARNING_THRESHOLD` (28000 tokens)

**Sources:** [rllm/agents/swe_agent.py:61-189](), [rllm/agents/system_prompts.py:77-304]()

### Example Usage

```python
from rllm.environments.swe.swe import SWEEnv
from rllm.agents.swe_agent import SWEAgent
from datasets import load_dataset

# Load task
ds = load_dataset("R2E-Gym/SWE-Bench-Verified", split="test")
task = ds[0]

# Initialize environment
env = SWEEnv(
    entry=task,
    backend='kubernetes',
    scaffold='r2egym',
    step_timeout=90
)

# Initialize agent  
agent = SWEAgent(
    use_fn_calling=False,
    scaffold='r2egym'
)

# Environment lifecycle
observation, info = env.reset()
agent.update_from_env(observation, reward=0, done=False, info=info)

# Agent generates action via model
# action = agent.update_from_model(model_response)
# next_obs, reward, done, info = env.step(action)

env.close()
```

**Sources:** [examples/swe/README.md:62-75]()

---

## Web Navigation Domain

### BrowserGymEnv Architecture

```mermaid
graph TB
    subgraph "Process Isolation"
        Parent["Parent Process<br/>BrowserGymEnv"]
        Child["Child Process<br/>_worker"]
        Pipe["multiprocessing.Pipe<br/>IPC Channel"]
        
        Parent <-->|send/recv| Pipe
        Pipe <-->|send/recv| Child
    end
    
    subgraph "Browser Automation"
        Child --> GymEnv["gym.make(env_id)"]
        GymEnv --> BrowserGym["BrowserGym Environment"]
        BrowserGym --> Playwright["Playwright/Selenium"]
        Playwright --> Chrome["Chromium Browser<br/>--no-sandbox<br/>--incognito"]
    end
    
    subgraph "Supported Environments"
        MiniWoB["browsergym/miniwob<br/>Simple Web Tasks"]
        WebArena["browsergym/webarena<br/>Complex Navigation"]
        OpenEnded["browsergym/openended<br/>Custom Tasks"]
    end
    
    BrowserGym --> MiniWoB
    BrowserGym --> WebArena
    BrowserGym --> OpenEnded
```

**Sources:** [rllm/environments/browsergym/browsergym.py:1-91]()

### BrowserGymEnv Implementation

The `BrowserGymEnv` class ([rllm/environments/browsergym/browsergym.py:8-91]()) uses multiprocessing to isolate browser environments:

**Initialization:**
```python
def __init__(self, env_id="browsergym/openended", task=None, **env_kwargs):
    self.parent_conn, self.child_conn = mp.Pipe()
    self.process = mp.Process(
        target=self._worker, 
        args=(self.child_conn, env_id, task, env_kwargs)
    )
    self.process.start()
```

**Worker Process** ([rllm/environments/browsergym/browsergym.py:15-58]()) handles browser automation:
- Imports `browsergym.miniwob` to register environments
- Creates `gym.make()` with browser arguments including `--no-sandbox`, `--disable-gpu`, `--incognito`
- Listens for commands via pipe: `reset`, `step`, `close`
- Manages browser lifecycle isolated from main process

**Thread Safety:**
- Returns `True` for `is_multithread_safe()` because each instance runs in separate process
- Enables concurrent execution of multiple browser instances via `AsyncAgentExecutionEngine`

**Timeout Handling:**
- Optional `timeout` parameter for operation timeouts
- Raises `TimeoutError` if operations exceed specified duration

**Sources:** [rllm/environments/browsergym/browsergym.py:8-91]()

### Web Agent System Prompts

Web agents use specialized system prompts for different task complexities:

**MiniWoB Prompt** ([rllm/agents/system_prompts.py:1-17]()):
- Focuses on single-step actions
- Emphasizes avoiding repeated actions
- Action format: wrapped in triple backticks
- Guidelines for element selection and scroll operations

**WebArena Prompt** ([rllm/agents/system_prompts.py:37-74]()):
- Supports complex multi-step navigation
- Uses numerical labels for web elements
- Action types: `Click [Label]`, `Type [Label]; [Content]`, `Scroll [Label]; [up/down]`, `Wait`, `GoBack`, `ANSWER; [content]`
- Special guidelines for OpenStreetMap usage
- Requires final `ANSWER` action only after all subtasks complete

**Key Guidelines Enforced:**
- Execute one action per iteration
- Avoid repeating actions if webpage unchanged
- Focus on numerical labels in top-left corners
- Use filter/sort functions for queries with conditions
- Close popups with `GoBack` action

**Sources:** [rllm/agents/system_prompts.py:1-74]()

---

## Mathematical Reasoning and Code Generation

### Math Domain

Mathematical reasoning agents solve problems through multi-turn reasoning without interactive environments:

**Interaction Pattern:**
- Single-turn or multi-turn reasoning based on problem complexity
- No `BaseEnv` implementation - problems passed directly as prompts
- Output formatted with LaTeX in `<answer>...</answer>` tags
- Support for both free-response and multiple-choice formats

**Problem Types:**
- Competition mathematics (AIME, AMC, Olympiad)
- Symbolic computation requiring step-by-step reasoning
- Multiple-choice with option selection

**Answer Extraction:**
- Free response: Extract boxed answer `\boxed{...}` or tagged answer
- Multiple choice: Match to option letter (A/B/C/D/E)
- Numeric: Parse and compare with tolerance
- Symbolic: Use SymPy for algebraic equivalence

**Sources:** Based on system prompts and reward functions, though specific math agent implementations may vary by use case.

### Code Generation Domain

Code generation agents produce standalone solutions without step-by-step environment interaction:

**Task Flow:**
1. Receive problem statement (e.g., LeetCode, Codeforces, TACO)
2. Generate complete solution code
3. Extract code from response (markdown or XML format)
4. Execute in sandboxed environment with unit tests
5. Return binary pass/fail reward

**Execution Safety:**
- Sandboxed via `firejail` or Docker containers
- Resource limits: memory, CPU time, file handles
- Timeout enforcement per test case
- No network access

**Code Formats:**
- Function-based: Define function matching signature
- stdin/stdout: Read from stdin, write to stdout
- Multiple test cases with expected outputs

**Supported Platforms:**
- LeetCode: `leetcode_check_correctness`
- Codeforces: `codeforces_check_correctness`
- TACO/APPS: `taco_run_test`
- LiveCodeBench: `lcb_check_correctness`
- HumanEval+: `humanevalplus_check_correctness`

**Sources:** [rllm/rewards/code_utils/]() - specific reward implementations documented in [Code Evaluation](#5.2)

---

## Classic RL Environments

### FrozenLake Environment

```mermaid
graph TB
    subgraph "FrozenLake Grid World"
        Grid["8x8 Grid<br/>Random Start/Goal"]
        Tiles["Tile Types<br/>F=Frozen, H=Hole, S=Start, G=Goal"]
        Slippery["is_slippery<br/>Stochastic Transitions"]
        
        Grid --> Tiles
        Grid --> Slippery
    end
    
    subgraph "FrozenLakeEnv"
        GymBase["GymFrozenLakeEnv<br/>Base Class"]
        BaseEnv["BaseEnv<br/>rLLM Interface"]
        FLEnv["FrozenLakeEnv<br/>rllm/environments/frozenlake/"]
        
        FLEnv ---|inherits| GymBase
        FLEnv ---|implements| BaseEnv
    end
    
    subgraph "Action Space"
        CustomAction["Custom Actions<br/>0=None, 1=Left, 2=Down, 3=Right, 4=Up"]
        GymAction["Gym Actions<br/>0=Left, 1=Down, 2=Right, 3=Up"]
        Mapping["action_map<br/>{1:0, 2:1, 3:2, 4:3}"]
        
        CustomAction --> Mapping
        Mapping --> GymAction
    end
    
    subgraph "Observation Rendering"
        State["Grid State<br/>numpy array"]
        Render["render()<br/>mode=tiny_rgb_array"]
        TextObs["Text Observation<br/>P _ _ G<br/>O _ _ O"]
        
        State --> Render
        Render --> TextObs
    end
    
    Grid --> FLEnv
    FLEnv --> CustomAction
    FLEnv --> State
```

**Sources:** [rllm/environments/frozenlake/frozenlake.py:94-296]()

### FrozenLakeEnv Implementation

The `FrozenLakeEnv` class ([rllm/environments/frozenlake/frozenlake.py:94-296]()) wraps Gymnasium's FrozenLake with text-based observations:

**Environment Generation:**
- `generate_random_map(size, p, seed)` creates valid maps with guaranteed path from start to goal
- DFS validation ensures solvability within `MAX_STEPS` (default: 5)
- Random placement of start (S) and goal (G) positions

**Observation Rendering:**

| Mode | Description | Example Output |
|------|-------------|----------------|
| `tiny_rgb_array` | Text grid with symbols | `P _ _ _\nO _ _ O\nO _ _ G` |
| `list` | List of row strings | `["P _ _", "O _ _", ...]` |
| `state` | Integer array | `[[0,1,1], [2,1,1], ...]` |
| `rgb_array` | Gymnasium rendering | Full graphical output |

**Symbol Mapping:**
- `P` (0): Player current position
- `_` (1): Frozen tile (safe)
- `O` (2): Hole (terminates episode)
- `G` (3): Goal (success)
- `X` (4): Player fell in hole
- `√` (5): Player reached goal

**Action Space:**

Custom action space starts at 1 (vs Gymnasium's 0-based):
```python
ACTION_LOOKUP = {
    0: "None",    # Invalid action
    1: "Left",    # Mapped to Gym action 0
    2: "Down",    # Mapped to Gym action 1
    3: "Right",   # Mapped to Gym action 2
    4: "Up"       # Mapped to Gym action 3
}
```

**Reward Structure:**
- Reach goal: `+1.0`
- Fall in hole: `0`
- Invalid action: `0` (no penalty)
- Slippery tiles: Stochastic 1/3 probability of perpendicular movement

**Sources:** [rllm/environments/frozenlake/frozenlake.py:22-296]()

### FrozenLakeAgent Implementation

The `FrozenLakeAgent` class ([rllm/agents/frozenlake_agent.py:13-236]()) demonstrates agentic reasoning for grid navigation:

**System Prompts:**

Two prompt variants available ([rllm/agents/frozenlake_agent.py:15-123]()):

1. **SYSTEM_PROMPT** - Basic instructions with rules and action format
2. **MULTI_SHOT_SYSTEM_PROMPT** - Includes 5 example interactions showing:
   - Reasoning about player/goal positions
   - Planning optimal paths
   - Avoiding holes
   - Handling edge cases (player near goal but not overlapping)

**Configuration Options:**
```python
def __init__(
    self,
    max_steps: int | None = None,
    use_accumulate_thinking: bool = True,
    use_multistep_prompt: bool = False,
    use_accumulate_history: bool = True
)
```

**Response Processing:**

The agent parses model responses to extract actions ([rllm/agents/frozenlake_agent.py:186-207]()):
1. Extract text within triple backticks: ` ```action``` `
2. Map direction text to action numbers: `{"left": 1, "down": 2, "right": 3, "up": 4}`
3. Handle both text format ("left") and numeric format ("1")
4. Return invalid action (0) if parsing fails

**Observation Enhancement:**

The agent adds contextual information to environment observations ([rllm/agents/frozenlake_agent.py:136-163]()):
- Detects if position unchanged from previous step → adds invalid action warning
- Injects remaining steps counter when approaching `max_steps`
- Formats observation with step number

**Chat History Management:**

Two modes controlled by `use_accumulate_history`:
- `True`: Maintains full conversation history
- `False`: Keeps only system prompt and most recent user message (reduces context length)

**Sources:** [rllm/agents/frozenlake_agent.py:13-236]()

---

## Common Infrastructure

### Rollout Engine Integration

All agents interact with language models through the `RolloutEngine` abstraction:

```mermaid
graph LR
    subgraph "Agent Layer"
        Agent["BaseAgent<br/>chat_completions"]
    end
    
    subgraph "Execution Engine"
        AEE["AgentExecutionEngine<br/>get_model_response()"]
        Parser["ChatTemplateParser<br/>format messages"]
    end
    
    subgraph "Rollout Engines"
        OpenAI["OpenAIEngine<br/>API calls"]
        Verl["VerlEngine<br/>vLLM/SGLang"]
        Tinker["TinkerEngine<br/>Service client"]
    end
    
    subgraph "Model Response"
        Output["ModelOutput<br/>text, tokens, logprobs"]
    end
    
    Agent --> AEE
    AEE --> Parser
    Parser --> OpenAI
    Parser --> Verl
    Parser --> Tinker
    
    OpenAI --> Output
    Verl --> Output
    Tinker --> Output
    Output --> Agent
```

**Sources:** [rllm/engine/agent_execution_engine.py:129-164](), for more details see [Rollout Engines](#2.5)

### Agent-Environment Coordination

The `AgentExecutionEngine` orchestrates parallel agent-environment interactions:

**Execution Modes:**

| Mode | Class | Description | Use Case |
|------|-------|-------------|----------|
| Token | `AgentExecutionEngine` | Returns tokenized trajectories | Training with PPO/GRPO |
| Text | `AgentExecutionEngine` | Returns `Trajectory` objects | Analysis and debugging |
| Conversation | `AgentExecutionEngine` | Returns chat completion messages | Few-shot learning |
| Step | `AgentExecutionEngine` | Returns step-by-step results | Step-wise reward assignment |

**Parallel Execution:**

The engine supports concurrent trajectory generation ([rllm/engine/agent_execution_engine.py:504-551]()):
- Uses `asyncio.Semaphore` to limit concurrency to `n_parallel_agents`
- ThreadPoolExecutor for environment operations (step, reset, close)
- Async model inference via rollout engines
- Progress tracking with colored console output

**Trajectory Filtering:**

Optional `overlong_filter` parameter masks out trajectories that:
- Exceed maximum response length (`TRUNCATION`)
- Hit maximum steps (`MAX_STEPS`)
- Timeout (`TIMEOUT`)

This prevents training on incomplete or low-quality episodes.

**Token Assembly:**

The `assemble_steps()` method ([rllm/engine/agent_execution_engine.py:430-491]()) converts step-by-step interactions into continuous token sequences:
1. Verifies prompt tokens are cumulative across steps
2. Constructs response tokens: `completion_ids + next_prompt_ids + ...`
3. Generates response masks: `[1, 1, ..., 0, 0, ..., 1, 1, ...]` (1 for completions, 0 for prompts)
4. Detects token mismatches from retokenization and optionally filters them

**Sources:** [rllm/engine/agent_execution_engine.py:26-622]()

### Multi-Agent Coordination

For workflow-based training involving multiple agents (e.g., solver-judge), the `Episode` structure ([rllm/agents/agent.py:100-110]()) coordinates trajectories:

```python
@dataclass
class Episode:
    id: str
    task: dict
    trajectories: list[Trajectory]  # Multiple agent trajectories
    is_correct: bool
    metrics: dict = field(default_factory=dict)
```

This enables:
- Training multiple agents in a single episode
- Assigning different rewards to different agent roles
- Computing episode-level metrics aggregating across agents

**Sources:** [rllm/agents/agent.py:100-110](), [examples/solver_judge/solver_judge_flow_colab.ipynb:300-343]()

---

## Environment Selection and Configuration

### Task Loading

Environments are instantiated from task dictionaries using the `from_dict()` factory method:

```python
# SWE tasks
task = {
    "instance_id": "django__django-12345",
    "repo": "django/django",
    "problem_statement": "Fix bug in...",
    "backend": "kubernetes",
    "scaffold": "r2egym"
}
env = SWEEnv.from_dict(task)

# FrozenLake tasks
task = {
    "size": 8,
    "seed": 42,
    "p": 0.8,
    "max_steps": 5,
    "is_slippery": False
}
env = FrozenLakeEnv.from_dict(task)
```

**Sources:** [rllm/environments/swe/swe.py:163-188](), [rllm/environments/frozenlake/frozenlake.py:293-295]()

### Dataset Integration

rLLM environments integrate with the dataset system for training:

**Parquet Format Requirements:**
- `data_source`: Environment type identifier
- `extra_info`: JSON string containing task parameters
- Additional fields for reward functions (`ground_truth`, etc.)

**Dataset Preparation Example:**
```python
from rllm.data.dataset import DatasetRegistry
from datasets import load_dataset

# Load and preprocess
hf_dataset = load_dataset("R2E-Gym/SWE-Bench-Verified", split="test")
dataset = DatasetRegistry.register_dataset("swe", hf_dataset, "test")

# Access in training
for task in dataset:
    env = SWEEnv.from_dict(task)
    # ... training loop
```

**Sources:** [rllm/data/dataset.py](), for full details see [Dataset Preparation](#6.1)

### Multi-threading Safety

Environment implementations declare thread safety:

```python
@staticmethod
def is_multithread_safe() -> bool:
    return True  # or False
```

This enables the execution engine to determine whether to:
- Use `AsyncAgentExecutionEngine` for concurrent execution (when `True`)
- Use sequential execution (when `False`)
- Validate at runtime ([rllm/engine/agent_execution_engine.py:88-89]())

**Thread-Safe Environments:**
- `BrowserGymEnv`: Process-isolated browser instances
- Most environments: Stateless or proper state isolation

**Thread-Unsafe Environments:**
- Environments with shared global state
- Environments requiring sequential access to resources

**Sources:** [rllm/environments/browsergym/browsergym.py:88-90](), [rllm/engine/agent_execution_engine.py:88-89]()

---

# Page: Agent and Environment Interfaces

# Agent and Environment Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)

</details>



## Purpose and Scope

This document defines the core interfaces for agents and environments in the RLLM framework. The `BaseAgent` and `BaseEnv` abstract classes establish the contract for agent-environment interactions during trajectory generation. These interfaces enable consistent integration across different domains (code generation, web navigation, software engineering) and training backends.

For information about how these interfaces are used during training, see [Agent Execution Engine](#2.2). For concrete domain implementations, see [SWE Domain](#4.2), [Web Navigation Domain](#4.3), [Math and Code Domains](#4.4), and [Classic RL Environments](#4.5).

## Interface Overview

The RLLM framework uses two complementary interfaces to structure agent-environment interactions:

| Interface | Module | Primary Responsibility |
|-----------|--------|----------------------|
| `BaseAgent` | `rllm.agents.agent` | Maintain conversation state, parse model responses, track trajectory |
| `BaseEnv` | `rllm.environments.base.base_env` | Manage task state, compute rewards, provide observations |

```mermaid
graph TB
    subgraph "BaseAgent Interface"
        Agent["BaseAgent"]
        Agent --> UpdateFromEnv["update_from_env(observation, reward, done, info)"]
        Agent --> UpdateFromModel["update_from_model(response) → Action"]
        Agent --> Reset["reset()"]
        Agent --> ChatCompletions["chat_completions property"]
        Agent --> Trajectory["trajectory property"]
    end
    
    subgraph "BaseEnv Interface"
        Env["BaseEnv"]
        Env --> EnvReset["reset(task) → (observation, info)"]
        Env --> EnvStep["step(action) → (observation, reward, done, info)"]
        Env --> EnvClose["close()"]
        Env --> FromDict["from_dict(dict) → BaseEnv"]
        Env --> IsMultithread["is_multithread_safe() → bool"]
    end
    
    subgraph "Data Structures"
        ActionStruct["Action<br/>action: Any"]
        StepStruct["Step<br/>chat_completions, thought,<br/>action, model_response,<br/>observation, reward, done"]
        TrajectoryStruct["Trajectory<br/>steps: list[Step]<br/>task: dict<br/>reward: float"]
    end
    
    UpdateFromModel --> ActionStruct
    Trajectory --> TrajectoryStruct
    TrajectoryStruct --> StepStruct
```

**Diagram: Core Agent and Environment Interfaces**

Sources: [rllm/agents/frozenlake_agent.py:1-236](), [rllm/environments/frozenlake/frozenlake.py:1-296](), [rllm/environments/browsergym/browsergym.py:1-91]()

## BaseAgent Interface

The `BaseAgent` abstract class defines the agent's role in the agent-environment loop. Agents maintain conversational state, interpret model responses, and accumulate trajectory data for training.

### Required Methods

#### `update_from_env(observation, reward, done, info, **kwargs)`

Called after each environment step to update the agent's internal state with the environment's response. The agent must:
- Store the observation for the current step
- Update the trajectory with reward and termination status
- Prepare the next user message for the model

**Example implementation:**

[rllm/agents/frozenlake_agent.py:136-165]()

```python
def update_from_env(self, observation: Any, reward: float, done: bool, info: dict, **kwargs):
    # Update the last step's reward and termination status
    if self._trajectory.steps:
        cur_step = self._trajectory.steps[-1]
        cur_step.reward = reward
        cur_step.done = done
        cur_step.info = info
    
    # Prepare the next user message
    user_prompt_content = f"Current Observation ({self.step}): \n" + str(observation)
    self.messages.append({"role": "user", "content": user_prompt_content})
```

#### `update_from_model(response, **kwargs) → Action`

Called after receiving a model response to extract the action and update the agent's conversation history. The agent must:
- Parse the model's response to extract the action
- Append the assistant message to chat history
- Create a new `Step` object in the trajectory
- Return an `Action` object containing the extracted action

**Example implementation:**

[rllm/agents/frozenlake_agent.py:167-184]()

```python
def update_from_model(self, response: str, **kwargs) -> Action:
    thought, action_str = self._parse_model_response(response)
    self.messages.append({"role": "assistant", "content": response})
    
    new_step = Step(
        chat_completions=copy.deepcopy(self.chat_completions),
        thought=thought,
        action=action_str,
        model_response=response,
        observation=self.current_observation
    )
    self._trajectory.steps.append(new_step)
    
    return Action(action=action_str)
```

#### `reset()`

Reinitialize the agent's state for a new episode. This typically includes:
- Clearing the trajectory
- Resetting the message history with the system prompt
- Resetting internal counters (e.g., step count)

**Example implementation:**

[rllm/agents/frozenlake_agent.py:227-235]()

### Required Properties

#### `chat_completions: list[dict[str, str]]`

Returns the current conversation history in OpenAI chat completion format. Each message is a dictionary with `role` (system/user/assistant) and `content` keys. This property is called by the execution engine to construct prompts for the model.

[rllm/agents/frozenlake_agent.py:213-221]()

#### `trajectory: Trajectory`

Returns the current trajectory object containing all steps taken in the episode. The execution engine uses this to extract training data after trajectory completion.

[rllm/agents/frozenlake_agent.py:223-225]()

### Data Structures

```mermaid
graph LR
    subgraph "Action"
        ActionData["Action<br/>────────<br/>action: Any"]
    end
    
    subgraph "Step"
        StepData["Step<br/>────────<br/>chat_completions: list[dict]<br/>thought: str<br/>action: str<br/>model_response: str<br/>observation: Any<br/>reward: float<br/>done: bool<br/>info: dict<br/>mc_return: float"]
    end
    
    subgraph "Trajectory"
        TrajData["Trajectory<br/>────────<br/>steps: list[Step]<br/>task: dict<br/>reward: float"]
    end
    
    TrajData -->|contains| StepData
```

**Diagram: Agent Data Structures**

- **Action**: Wrapper for the parsed action from the model response [rllm/agents/frozenlake_agent.py:184]()
- **Step**: Represents a single interaction cycle (model response + environment step) [rllm/agents/frozenlake_agent.py:179]()
- **Trajectory**: Complete episode containing all steps and metadata [rllm/agents/frozenlake_agent.py:224]()

Sources: [rllm/agents/frozenlake_agent.py:1-236]()

## BaseEnv Interface

The `BaseEnv` abstract class defines the environment's role in providing observations, computing rewards, and managing task state.

### Required Methods

#### `reset(task=None) → (observation, info)`

Initialize or reinitialize the environment with a new task. The `task` parameter is typically a dictionary containing task-specific configuration (e.g., problem statement, test cases, ground truth).

**Returns:**
- `observation`: The initial observation (format depends on domain)
- `info`: Metadata dictionary with task information

**Example implementation:**

[rllm/environments/frozenlake/frozenlake.py:210-214]()

```python
def reset(self, task=None):
    task = task or {}
    self.__init__(size=task.get("size", self.size), seed=task.get("seed", self.seed))
    GymFrozenLakeEnv.reset(self, seed=self.seed)
    return self.render(mode="tiny_rgb_array"), {}
```

#### `step(action) → (observation, reward, done, info)`

Execute the agent's action and return the resulting state.

**Parameters:**
- `action`: Action from the agent (type varies by domain)

**Returns:**
- `observation`: Updated observation after taking the action
- `reward`: Reward signal for this step
- `done`: Boolean indicating episode termination
- `info`: Additional metadata dictionary

**Example implementation:**

[rllm/environments/frozenlake/frozenlake.py:227-251]()

```python
def step(self, action: int):
    if isinstance(action, Action):
        action = action.action
    action = int(action)
    
    prev_player_position = int(self.s)
    player_pos, reward, done, _, prob = GymFrozenLakeEnv.step(self, self.action_map[action])
    
    obs = self.render()
    return obs, reward, done, {"action_is_effective": prev_player_position != int(player_pos)}
```

#### `close()`

Release resources and clean up the environment. This is especially important for environments that maintain browser instances, Docker containers, or file handles.

[rllm/environments/browsergym/browsergym.py:74-80]()

### Factory Method

#### `from_dict(env_info: dict) → BaseEnv` (static)

Create an environment instance from a dictionary representation. This method enables dynamic environment creation during parallel trajectory generation.

**Example implementation:**

[rllm/environments/frozenlake/frozenlake.py:293-295]()

```python
@staticmethod
def from_dict(env_info: dict) -> "FrozenLakeEnv":
    return FrozenLakeEnv(
        size=env_info["size"],
        seed=env_info["seed"],
        p=env_info["p"],
        max_steps=env_info.get("max_steps", MAX_STEPS)
    )
```

### Thread Safety

#### `is_multithread_safe() → bool` (static)

Indicates whether the environment can be safely used from multiple threads simultaneously. This is critical for the `AgentExecutionEngine` which uses `ThreadPoolExecutor` for environment operations.

**Requirements:**
- Return `True` only if all environment methods (`reset`, `step`, `close`) are thread-safe
- The `AgentExecutionEngine` enforces this requirement [rllm/engine/agent_execution_engine.py:88]()

**Thread-safe implementation example:**

[rllm/environments/browsergym/browsergym.py:88-90]()

```python
@staticmethod
def is_multithread_safe() -> bool:
    return True  # Uses multiprocessing isolation
```

Sources: [rllm/environments/frozenlake/frozenlake.py:1-296](), [rllm/environments/browsergym/browsergym.py:1-91](), [rllm/engine/agent_execution_engine.py:88-89]()

## Agent-Environment Interaction Loop

The `AgentExecutionEngine` orchestrates the interaction between agents and environments. Understanding this loop is essential for implementing custom agents and environments.

```mermaid
sequenceDiagram
    participant AEE as AgentExecutionEngine
    participant Agent as BaseAgent
    participant Env as BaseEnv
    participant Model as RolloutEngine
    
    Note over AEE: Start Trajectory
    AEE->>Env: reset(task)
    Env-->>AEE: observation, info
    
    AEE->>Agent: reset()
    AEE->>Agent: update_from_env(observation, 0.0, False, info)
    
    loop For each step (up to max_steps)
        Agent->>Agent: Build prompt from chat_completions
        AEE->>Model: get_model_response(prompt)
        Model-->>AEE: response
        
        AEE->>Agent: update_from_model(response)
        Agent-->>AEE: Action
        
        AEE->>Env: step(action)
        Env-->>AEE: observation, reward, done, info
        
        AEE->>Agent: update_from_env(observation, reward, done, info)
        
        alt done == True
            Note over AEE: Break loop
        end
    end
    
    AEE->>Env: close()
    AEE->>Agent: Get trajectory property
    Agent-->>AEE: Trajectory object
```

**Diagram: Agent-Environment Interaction Sequence**

### Execution Flow Details

1. **Initialization Phase** [rllm/engine/agent_execution_engine.py:202-221]()
   - Environment is reset with task data
   - Agent is reset and updated with initial observation
   - Initial prompt tokens are computed for length tracking

2. **Interaction Loop** [rllm/engine/agent_execution_engine.py:223-358]()
   - Agent's `chat_completions` property provides the prompt
   - Model generates a response
   - Agent parses response and returns an `Action`
   - Environment executes action and returns new state
   - Agent updates internal state with environment response
   - Loop continues until termination (done, max_steps, timeout, truncation)

3. **Termination Handling** [rllm/engine/agent_execution_engine.py:359-385]()
   - Optional final reward computation via `compute_final_reward()` method
   - Environment cleanup via `close()`
   - Trajectory statistics aggregation (MC returns, total reward)

4. **Parallel Execution** [rllm/engine/agent_execution_engine.py:554-612]()
   - `ThreadPoolExecutor` handles concurrent environment operations
   - Each agent-environment pair runs independently
   - Semaphore controls maximum concurrency

Sources: [rllm/engine/agent_execution_engine.py:180-430]()

## Thread Safety Patterns

Different environments implement thread safety through distinct strategies based on their underlying dependencies.

```mermaid
graph TB
    subgraph "Inherently Thread-Safe"
        FrozenLake["FrozenLakeEnv<br/>────────<br/>Stateless operations<br/>No shared resources"]
    end
    
    subgraph "Process Isolation"
        BrowserGym["BrowserGymEnv<br/>────────<br/>multiprocessing.Pipe<br/>Separate process per env"]
        BrowserProcess["Worker Process<br/>────────<br/>gym.make(env_id)<br/>Message loop"]
        BrowserGym -->|"Pipe commands"| BrowserProcess
    end
    
    subgraph "Container Isolation"
        SWEEnv["SWEEnv<br/>────────<br/>Docker containers<br/>R2E-Gym backend"]
        Container["Docker Container<br/>────────<br/>Isolated filesystem<br/>Separate environment"]
        SWEEnv -->|"API calls"| Container
    end
    
    subgraph "Validation at Runtime"
        AEE["AgentExecutionEngine<br/>────────<br/>assert env.is_multithread_safe()"]
    end
    
    FrozenLake -.->|"Validation"| AEE
    BrowserGym -.->|"Validation"| AEE
    SWEEnv -.->|"Validation"| AEE
```

**Diagram: Thread Safety Implementation Patterns**

### Multiprocessing Isolation Pattern

The `BrowserGymEnv` demonstrates the multiprocessing isolation pattern:

[rllm/environments/browsergym/browsergym.py:8-59]()

```python
class BrowserGymEnv(BaseEnv):
    def __init__(self, env_id, task, **env_kwargs):
        self.parent_conn, self.child_conn = mp.Pipe()
        self.process = mp.Process(target=self._worker, args=(self.child_conn, env_id, task, env_kwargs))
        self.process.start()
    
    def _worker(self, conn, env_id, task, env_kwargs):
        env = gym.make(env_id, task_kwargs=task, **env_kwargs)
        while True:
            cmd, data = conn.recv()
            if cmd == "reset":
                obs = env.reset()
                conn.send(obs)
            elif cmd == "step":
                obs, reward, done, info = env.step(data)
                conn.send((obs, reward, done, info))
```

**Key aspects:**
- Each environment instance runs in a separate process
- Communication via `multiprocessing.Pipe`
- Guarantees isolation from threading issues
- Reports `is_multithread_safe() = True` [rllm/environments/browsergym/browsergym.py:89-90]()

### Runtime Validation

The `AgentExecutionEngine` enforces thread safety at runtime:

[rllm/engine/agent_execution_engine.py:87-89]()

```python
if env_class is not None:
    assert env_class.is_multithread_safe(), \
        "Environment must be multithread safe for async engine"
```

This assertion occurs during initialization to fail fast if an incompatible environment is provided.

Sources: [rllm/environments/browsergym/browsergym.py:1-91](), [rllm/engine/agent_execution_engine.py:87-89]()

## Implementation Checklist

When implementing custom agents and environments, ensure the following requirements are met:

### BaseAgent Implementation

| Requirement | Method/Property | Purpose |
|-------------|----------------|---------|
| ✓ Reset state | `reset()` | Clear trajectory and message history |
| ✓ Process environment feedback | `update_from_env()` | Update trajectory, prepare next prompt |
| ✓ Parse model output | `update_from_model()` | Extract action, update chat history |
| ✓ Provide conversation | `chat_completions` | Return message history for prompting |
| ✓ Provide trajectory | `trajectory` | Return trajectory for training |
| ✓ Handle thinking tokens | Optional | Strip or preserve based on configuration |

### BaseEnv Implementation

| Requirement | Method/Property | Purpose |
|-------------|----------------|---------|
| ✓ Initialize task | `reset(task)` | Load task data, return initial observation |
| ✓ Execute actions | `step(action)` | Apply action, compute reward, check termination |
| ✓ Clean up resources | `close()` | Release browser/container/file handles |
| ✓ Factory construction | `from_dict()` | Enable dynamic environment creation |
| ✓ Declare thread safety | `is_multithread_safe()` | Return True only if genuinely thread-safe |
| ✓ Optional final reward | `compute_final_reward()` | For delayed reward environments |

### Thread Safety Guidelines

- **Stateless operations**: Prefer stateless implementations where possible
- **Process isolation**: Use `multiprocessing` for inherently non-thread-safe dependencies (browsers, containers)
- **Avoid shared state**: Do not share mutable state between environment instances
- **Validate early**: Let `is_multithread_safe()` return `False` rather than risking race conditions

Sources: [rllm/agents/frozenlake_agent.py:1-236](), [rllm/environments/frozenlake/frozenlake.py:1-296](), [rllm/environments/browsergym/browsergym.py:1-91](), [rllm/engine/agent_execution_engine.py:26-128]()

---

# Page: SWE Domain

# SWE Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/swe/README.md](examples/swe/README.md)
- [rllm/agents/swe_agent.py](rllm/agents/swe_agent.py)
- [rllm/agents/system_prompts.py](rllm/agents/system_prompts.py)
- [rllm/environments/swe/swe.py](rllm/environments/swe/swe.py)
- [scripts/agent/swe/deepswe_32b.sh](scripts/agent/swe/deepswe_32b.sh)

</details>



This page documents the Software Engineering (SWE) domain implementation in rLLM, including the `SWEEnv` environment and `SWEAgent` agent classes for code editing tasks. These components integrate with the R2E-Gym framework to provide Docker-based environments for resolving GitHub issues through multi-step agent interactions. For general agent and environment interfaces, see [Agent and Environment Interfaces](#4.1). For reward evaluation of code solutions, see [Code Evaluation](#5.2).

## Overview and Architecture

The SWE domain enables reinforcement learning training on realistic software engineering tasks, particularly GitHub issue resolution. The system wraps R2E-Gym's containerized environments and provides two scaffold configurations (`r2egym` and `sweagent`) that define different toolsets and interaction patterns for agents.

### SWEEnv Environment Class

The `SWEEnv` class provides a standardized interface to R2E-Gym environments for integration with rLLM's training pipeline.

```mermaid
graph TB
    subgraph "SWEEnv Initialization"
        Entry["entry: dict<br/>GitHub issue data"]
        Dataset["dataset: Dataset<br/>R2E-Gym/R2E-Gym-Lite"]
        Idx["idx: int<br/>Task index"]
    end
    
    subgraph "SWEEnv [rllm/environments/swe/swe.py:47-189]"
        Init["__init__()<br/>Configure environment"]
        Reset["reset()<br/>Initialize Docker container"]
        Step["step(action)<br/>Execute command"]
        ComputeReward["compute_final_reward()<br/>Run test suite"]
        Close["close()<br/>Cleanup container"]
    end
    
    subgraph "R2E-Gym Integration"
        EnvArgs["EnvArgs<br/>r2egym.agenthub.environment.env"]
        RepoEnv["RepoEnv<br/>Dockerized repository"]
        AddCommands["add_commands()<br/>Load tool definitions"]
    end
    
    subgraph "Backend Options"
        Docker["backend='docker'<br/>Local Docker daemon"]
        K8s["backend='kubernetes'<br/>K8s cluster"]
    end
    
    subgraph "Scaffold Options"
        R2EGym["scaffold='r2egym'<br/>R2EGYM_COMMAND_FILES"]
        SWEAgent["scaffold='sweagent'<br/>SWEAGENT_COMMAND_FILES"]
    end
    
    Entry --> Init
    Dataset --> Init
    Idx --> Init
    
    Init --> EnvArgs
    EnvArgs --> RepoEnv
    Reset --> RepoEnv
    Reset --> AddCommands
    
    Init --> Docker
    Init --> K8s
    
    AddCommands --> R2EGym
    AddCommands --> SWEAgent
    
    Step --> RepoEnv
    ComputeReward --> RepoEnv
    Close --> RepoEnv
    
    style SWEEnv fill:#f9f9f9
    style R2EGym fill:#e8f4f8
    style SWEAgent fill:#e8f4f8
```

**Sources**: [rllm/environments/swe/swe.py:47-189]()

#### Key Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `entry` | dict | None | GitHub issue data with repository info |
| `dataset` | Dataset | R2E-Gym-Lite | HuggingFace dataset containing tasks |
| `idx` | int | Random | Index of task to use from dataset |
| `step_timeout` | int | 90 | Timeout in seconds for each action |
| `reward_timeout` | int | 300 | Timeout in seconds for reward computation |
| `backend` | str | "kubernetes" | Execution backend: "docker" or "kubernetes" |
| `delete_image` | bool | False | Whether to delete Docker image on close |
| `scaffold` | str | "r2egym" | Tool scaffold: "r2egym" or "sweagent" |

**Sources**: [rllm/environments/swe/swe.py:50-92]()

#### Scaffold Command Files

The scaffold selection determines which tool functions are available to the agent:

**R2E-Gym Scaffold** (`scaffold='r2egym'`):
- `file_editor.py` - Advanced file viewing and editing with str_replace, insert, undo
- `search.py` - Recursive directory and file search
- `execute_bash.py` - Bash command execution
- `finish.py` - Task submission

**SWE-Agent Scaffold** (`scaffold='sweagent'`):
- `str_replace_editor.py` - String replacement-based file editing
- `execute_bash.py` - Bash command execution  
- `submit.py` - Task completion

**Sources**: [rllm/environments/swe/swe.py:24-35]()

### Available Datasets

The SWE domain supports multiple R2E-Gym datasets:

```python
R2E_ENV_IDS = [
    "R2E-Gym/R2E-Gym-Subset",    # Training subset
    "R2E-Gym/R2E-Gym-V1",         # Full dataset v1
    "R2E-Gym/R2E-Gym-Lite",       # Lightweight version (default)
    "R2E-Gym/SWE-Bench-Verified", # Verified test cases
    "R2E-Gym/SWE-Bench-Lite",     # Lightweight test set
]
```

**Sources**: [rllm/environments/swe/swe.py:37-44]()

## SWEAgent Implementation

### Agent Architecture and Response Processing

The `SWEAgent` class manages agent state, message history, and parses model responses into executable actions.

```mermaid
graph TB
    subgraph "SWEAgent [rllm/agents/swe_agent.py:61-189]"
        Init["__init__()<br/>use_fn_calling, scaffold"]
        ProcessResponse["process_model_response()<br/>Extract thought + action"]
        UpdateEnv["update_from_env()<br/>Receive observation"]
        UpdateModel["update_from_model()<br/>Record action"]
        Reset["reset()<br/>Clear trajectory"]
    end
    
    subgraph "Response Parsing"
        FnCalling["use_fn_calling=True<br/>parse_oai_response()"]
        XMLParsing["use_fn_calling=False<br/>parse_xml_response()"]
    end
    
    subgraph "System Prompts"
        R2EPrompt["SWE_SYSTEM_PROMPT<br/>Detailed tool descriptions"]
        SWEAPrompt["SWEAGENT_SYSTEM_PROMPT<br/>Simplified tools"]
        FnCallPrompt["SWE_SYSTEM_PROMPT_FN_CALL<br/>Function calling format"]
    end
    
    subgraph "Action Format"
        XMLAction["<function=tool_name><br/><parameter=key>value</parameter><br/></function>"]
        SWEAction["r2egym.agenthub.action.Action"]
    end
    
    subgraph "Message Management"
        Messages["messages: list<br/>Chat completion format"]
        Trajectory["_trajectory: Trajectory<br/>Step history"]
    end
    
    Init --> R2EPrompt
    Init --> SWEAPrompt
    Init --> FnCallPrompt
    
    ProcessResponse --> FnCalling
    ProcessResponse --> XMLParsing
    
    FnCalling --> SWEAction
    XMLParsing --> XMLAction
    XMLAction --> SWEAction
    
    UpdateEnv --> Messages
    UpdateModel --> Messages
    UpdateModel --> Trajectory
    
    style SWEAgent fill:#f9f9f9
    style XMLAction fill:#e8f4f8
```

**Sources**: [rllm/agents/swe_agent.py:61-189](), [rllm/agents/swe_agent.py:16-56]()

### Response Parsing Modes

#### Function Calling Mode (`use_fn_calling=True`)

Uses OpenAI-style function calling format. The `parse_oai_response` function extracts:
- `thought`: Content from `response.choices[0].message.content`
- `action`: Parsed from `response.choices[0].message.tool_calls[0]`

**Sources**: [rllm/agents/swe_agent.py:16-26]()

#### XML Mode (`use_fn_calling=False`)

Parses XML-style function calls from text responses:

```xml
<function=file_editor>
<parameter=command>str_replace</parameter>
<parameter=path>/testbed/module.py</parameter>
<parameter=old_str>def old_function():</parameter>
<parameter=new_str>def new_function():</parameter>
</function>
```

The `parse_xml_response` function uses regex to extract the first `<function=...></function>` block, treating everything before it as the thought.

**Sources**: [rllm/agents/swe_agent.py:29-55]()

### Agent State Management

The agent maintains two parallel state representations:

| State Component | Purpose | Update Points |
|----------------|---------|---------------|
| `messages` | Chat completion format for model inference | `update_from_env()`, `update_from_model()` |
| `_trajectory` | Structured step history with rewards | `update_from_model()` |
| `step` | Current step counter | Incremented in `update_from_model()` |
| `cur_step` | Active Step object | Created in `update_from_env()` |

**Sources**: [rllm/agents/swe_agent.py:103-166]()

### Token and Step Management

The agent includes safeguards against exceeding context limits:

```python
TOKEN_WARNING_THRESHOLD = 28000

if cur_tokens is not None and cur_tokens >= TOKEN_WARNING_THRESHOLD:
    observation += "\nYou are running out of tokens. Please submit your answer NOW."

if remaining_steps > 0:
    observation += f"\nSteps Remaining: {remaining_steps}"
else:
    observation += "\nYou have reached the maximum number of steps. Please submit your answer NOW."
```

**Sources**: [rllm/agents/swe_agent.py:13](), [rllm/agents/swe_agent.py:111-121]()

## System Prompts and Tool Descriptions

### R2E-Gym System Prompt

The `SWE_SYSTEM_PROMPT` provides detailed descriptions of four tools:

```mermaid
graph LR
    subgraph "Tool #1: file_editor"
        FE1["view - Display file/directory"]
        FE2["create - Create new file"]
        FE3["str_replace - Replace string"]
        FE4["insert - Insert at line"]
        FE5["undo_edit - Revert last edit"]
    end
    
    subgraph "Tool #2: execute_bash"
        EB1["cmd - Execute bash command"]
        EB2["Background execution support"]
        EB3["STDIN interaction"]
        EB4["ctrl+c interrupt"]
    end
    
    subgraph "Tool #3: search"
        S1["search_term - Pattern to find"]
        S2["path - Directory or file"]
        S3["Recursive directory search"]
        S4["grep -n for files"]
    end
    
    subgraph "Tool #4: finish"
        F1["submit - Complete task"]
        F2["result - Final message"]
    end
    
    style file_editor fill:#f9f9f9
    style execute_bash fill:#f9f9f9
    style search fill:#f9f9f9
    style finish fill:#f9f9f9
```

The prompt emphasizes:
- Exact string matching for `str_replace` (whitespace matters)
- Including sufficient context in `old_str` for uniqueness
- State persistence across command calls
- Response clipping for long outputs

**Sources**: [rllm/agents/system_prompts.py:77-191]()

### SWE-Agent System Prompt

The `SWEAGENT_SYSTEM_PROMPT` provides a simplified tool interface:

- **execute_bash**: Standard bash command execution
- **submit**: Task completion without parameters
- **str_replace_editor**: Similar to file_editor but with different parameter conventions

**Sources**: [rllm/agents/system_prompts.py:193-250]()

### User Prompts and Task Instructions

Both scaffolds use structured user prompts that embed the GitHub issue:

```xml
<github_issue>
{problem_statement}
</github_issue>
```

The prompts guide agents through a systematic workflow:
1. Explore repository structure
2. Create reproduction script (`reproduce_issue.py`)
3. Edit source code to fix issue
4. Verify fix with reproduction script
5. Test edge cases

**R2E-Gym Version** includes additional instructions:
- Reproduction script must have 20-second timeout
- Must not modify test files
- View large files using specific line ranges (50-100 lines)
- Repository is at `/testbed`, current directory is `/testbed`

**SWE-Agent Version** provides more detailed workflow:
- Multiple rounds of edge case testing
- Unit test execution guidance
- Documentation requirements for assumptions/limitations

**Sources**: [rllm/agents/system_prompts.py:253-283]() (r2egym), [rllm/agents/system_prompts.py:305-384]() (sweagent)

## R2E-Gym Integration Details

### Environment Lifecycle

```mermaid
sequenceDiagram
    participant Trainer as "Training Backend"
    participant SWEEnv as "SWEEnv"
    participant R2E as "RepoEnv<br/>[R2E-Gym]"
    participant Docker as "Docker/K8s<br/>Container"
    
    Trainer->>SWEEnv: __init__(entry, backend, scaffold)
    Note over SWEEnv: env = None (lazy init)
    
    Trainer->>SWEEnv: reset()
    
    alt First reset
        SWEEnv->>R2E: EnvArgs(ds=entry)
        SWEEnv->>R2E: RepoEnv(env_args, backend, timeouts)
        R2E->>Docker: Create container
        Docker-->>R2E: Container ready
    else Subsequent reset
        SWEEnv->>R2E: reset()
    end
    
    alt scaffold == "r2egym"
        SWEEnv->>R2E: add_commands(R2EGYM_COMMAND_FILES)
    else scaffold == "sweagent"
        SWEEnv->>R2E: add_commands(SWEAGENT_COMMAND_FILES)
    end
    
    R2E->>R2E: get_task_instruction()
    R2E-->>SWEEnv: task_instruction, info
    SWEEnv-->>Trainer: observation, info
    
    loop Agent steps
        Trainer->>SWEEnv: step(action_str)
        SWEEnv->>SWEEnv: Action.from_string(action_str)
        SWEEnv->>R2E: step(action_obj)
        R2E->>Docker: Execute command
        Docker-->>R2E: output
        R2E-->>SWEEnv: obs, reward, done, info
        SWEEnv-->>Trainer: obs, reward, done, info
    end
    
    Trainer->>SWEEnv: compute_final_reward()
    SWEEnv->>R2E: compute_reward()
    R2E->>Docker: Run test suite
    Docker-->>R2E: Test results
    R2E-->>SWEEnv: final_reward
    SWEEnv-->>Trainer: final_reward
    
    Trainer->>SWEEnv: close()
    SWEEnv->>R2E: close()
    R2E->>Docker: Stop and remove container
    
    alt delete_image == True
        SWEEnv->>Docker: docker rmi {image}
    end
```

**Sources**: [rllm/environments/swe/swe.py:94-161]()

### Action Format and Parsing

Actions are represented using the `r2egym.agenthub.action.Action` class:

```python
class Action:
    function_name: str
    parameters: dict
    
    @classmethod
    def from_string(cls, action_str: str) -> Action:
        # Parses XML format: <function=name><parameter=key>value</parameter></function>
        ...
    
    def to_xml_string(self) -> str:
        # Converts back to XML format
        ...
```

The `SWEEnv.step()` method accepts either string or `Action` objects and normalizes to `Action` before passing to R2E-Gym.

**Sources**: [rllm/environments/swe/swe.py:128-151]()

### Dataset Entry Format

The `entry` dictionary (or `SWEEnv.from_dict()` parameter) typically contains:

| Field | Description |
|-------|-------------|
| `instance_id` | Unique identifier for the task |
| `repo` | Repository name (e.g., "django/django") |
| `base_commit` | Git commit hash to start from |
| `problem_statement` | GitHub issue description |
| `test_patch` | Test cases to validate the fix |
| `environment_setup_commit` | Commit for environment setup |

**Sources**: [rllm/environments/swe/swe.py:163-188]()

## DeepSWE Training Configuration

### Infrastructure Requirements

DeepSWE-Preview training requires:
- **Kubernetes cluster** on AWS/GCP/Azure
- **200 CPUs per node** for parallel container execution
- **6+ TB disk space per node** for Docker image storage
- **64+ GPUs** across 8 nodes (8 GPUs per node)
- **512 parallel Docker containers** during rollout phase

Local development is possible using `kind` (Kubernetes in Docker), though full-scale training is not supported.

**Sources**: [examples/swe/README.md:170-176]()

### Training Script Architecture

The DeepSWE training script configures multiple subsystems:

```mermaid
graph TB
    subgraph "Model Configuration"
        Model["Qwen/Qwen3-32B<br/>32B parameter base model"]
        HybridEngine["hybrid_engine=True<br/>Combine training + inference"]
        RemovePadding["use_remove_padding=True<br/>Memory efficiency"]
        GradientCP["enable_gradient_checkpointing=True"]
    end
    
    subgraph "Actor Training"
        LR["lr=1e-6<br/>Learning rate"]
        MiniBatch["ppo_mini_batch_size=8"]
        MicroBatch["ppo_micro_batch_size_per_gpu=1"]
        MaxTokens["ppo_max_token_len_per_gpu=32000"]
        ClipRatio["clip_ratio_high=0.28"]
        Ulysses["ulysses_sequence_parallel_size=8"]
    end
    
    subgraph "FSDP Configuration"
        ParamOffload["param_offload=True<br/>Offload to CPU"]
        OptimOffload["optimizer_offload=True"]
    end
    
    subgraph "Rollout Configuration"
        TensorParallel["tensor_model_parallel_size=8<br/>vLLM TP"]
        Temperature["temperature=1.0<br/>Sampling diversity"]
        NSamples["n=8<br/>8 responses per prompt"]
        ValN["val_kwargs.n=1<br/>Greedy for validation"]
        GPUMem["gpu_memory_utilization=0.6"]
    end
    
    subgraph "Data Configuration"
        TrainData["train_files=R2E_Gym_Subset.parquet"]
        ValData["val_files=SWE_Bench_Verified.parquet"]
        TrainBatch["train_batch_size=8"]
        ValBatch["val_batch_size=512"]
        MaxPrompt["max_prompt_length=4096"]
        MaxResponse["max_response_length=32768"]
    end
    
    subgraph "Environment Configuration"
        EnvName["env.name=swe"]
        AgentName["agent.name=sweagent"]
        MaxSteps["agent.max_steps=50"]
        Timeout["agent.trajectory_timeout=5400"]
        AsyncEngine["agent.async_engine=True"]
    end
    
    Model --> HybridEngine
    HybridEngine --> Actor
    HybridEngine --> Rollout
    
    Actor --> FSDP
    Actor --> MiniBatch
    Actor --> ClipRatio
    
    Rollout --> TensorParallel
    Rollout --> Temperature
    Rollout --> NSamples
    
    style Model fill:#f9f9f9
    style Actor fill:#e8f4f8
    style Rollout fill:#e8f4f8
```

**Sources**: [scripts/agent/swe/deepswe_32b.sh:1-73]()

### Key Training Parameters

| Category | Parameter | Value | Purpose |
|----------|-----------|-------|---------|
| **Optimization** | `actor.optim.lr` | 1e-6 | Small learning rate for stability |
| | `clip_ratio_high` | 0.28 | PPO clipping threshold |
| | `kl_loss_coef` | 0.001 | KL divergence penalty weight |
| **Parallelism** | `n_gpus_per_node` | 8 | GPUs per training node |
| | `nnodes` | 8 | Total number of nodes (64 GPUs) |
| | `tensor_model_parallel_size` | 8 | vLLM tensor parallelism |
| | `ulysses_sequence_parallel_size` | 8 | Sequence parallelism |
| **Memory** | `param_offload` | True | Offload parameters to CPU |
| | `optimizer_offload` | True | Offload optimizer states to CPU |
| | `gpu_memory_utilization` | 0.6 | Reserve GPU memory for rollout |
| **Sampling** | `temperature` | 1.0 | High diversity during training |
| | `n` | 8 | Multiple rollouts per prompt |
| | `val_kwargs.temperature` | 0 | Greedy decoding for validation |
| **Data** | `train_batch_size` | 8 | Tasks per training batch |
| | `max_prompt_length` | 4096 | Maximum input tokens |
| | `max_response_length` | 32768 | Maximum output tokens |
| **Environment** | `agent.max_steps` | 50 | Soft step limit |
| | `trajectory_timeout` | 5400 | 90 minutes per trajectory |

**Sources**: [scripts/agent/swe/deepswe_32b.sh:14-73]()

### Environment Variables

Critical environment variables for vLLM and memory management:

```bash
VLLM_ATTENTION_BACKEND=FLASH_ATTN           # Use Flash Attention
PYTORCH_CUDA_ALLOC_CONF="expandable_segments:False"  # Memory allocator
VLLM_USE_V1=1                                # vLLM v1 API
VLLM_ALLOW_LONG_MAX_MODEL_LEN=1             # Allow 32K+ context
VLLM_ENGINE_ITERATION_TIMEOUT_S=100000000000 # Disable iteration timeout
```

**Sources**: [scripts/agent/swe/deepswe_32b.sh:3-7]()

## Inference and Evaluation

### DeepSWE-Preview Inference Setup

For inference-only usage without training:

```bash
# Start vLLM server
export MAX_CONTEXT_LEN=65536
export TENSOR_PARALLEL_SIZE=8
VLLM_ALLOW_LONG_MAX_MODEL_LEN=1 vllm serve agentica-org/DeepSWE-Preview \
    --tensor-parallel-size $TENSOR_PARALLEL_SIZE \
    --max-model-len $MAX_CONTEXT_LEN \
    --hf-overrides '{"max_position_embeddings": '$MAX_CONTEXT_LEN'}' \
    --enable_prefix_caching
```

The server must be fully loaded before running evaluation scripts.

**Sources**: [examples/swe/README.md:109-122]()

### Evaluation Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--max_workers` | 48 | Parallel trajectory workers |
| `--k` | 500 | Number of test instances |
| `--dataset` | R2E-Gym/SWE-Bench-Verified | Evaluation dataset |
| `--scaffold` | r2egym | Tool configuration |
| `--max_steps_absolute` | 100 | Hard step limit |
| `--max_reward_calc_time` | 1200 | Timeout for reward computation |
| `--max_tokens` | 65536 | Maximum context length |
| `--backend` | docker | Execution backend |

**Sources**: [examples/swe/README.md:135-152]()

### Trajectory Visualization

Trajectories are saved in a structured format for analysis:

```bash
python app/app.py --traj_dir "./traj"
```

The visualization tool in R2E-Gym provides step-by-step inspection of agent actions, observations, and rewards.

**Sources**: [examples/swe/README.md:163-168]()

## Integration with rLLM Training Pipeline

### Workflow Engine Integration

The SWE domain integrates with the `AgentWorkflowEngine` (see [Workflow Engine](#2.4)) for training:

```python
from rllm.engine.agent_workflow_engine import AgentWorkflowEngine

engine = AgentWorkflowEngine(
    workflow_cls=None,  # Not used for SWE
    agent_cls=SWEAgent,
    env_cls=SWEEnv,
    rollout_engine=rollout_engine,
    env_kwargs={
        'backend': 'kubernetes',
        'scaffold': 'sweagent',
        'step_timeout': 90,
        'reward_timeout': 300,
    },
    agent_kwargs={
        'use_fn_calling': False,
        'scaffold': 'sweagent',
    }
)
```

**Sources**: [rllm/environments/swe/swe.py:47](), [rllm/agents/swe_agent.py:61]()

### Backend Selection

The system automatically selects the appropriate backend based on `env.name`:

```python
if config.env.name == "swe":
    from rllm.environments.swe.swe import SWEEnv as EnvCls
    from rllm.agents.swe_agent import SWEAgent as AgentCls
```

The agent and environment classes are then instantiated by the execution engine during trajectory generation.

**Sources**: Core training backend files reference SWE components

### Reward Computation

For SWE tasks, rewards are computed by running test suites inside the Docker container:

1. **During step**: `reward = 0` (intermediate steps don't provide reward)
2. **On completion**: `compute_final_reward()` executes test patch and returns binary success (0 or 1)
3. **Timeout handling**: If reward computation exceeds `reward_timeout`, the trajectory is marked as failed

**Sources**: [rllm/environments/swe/swe.py:125-151]()

---

This page documented the SWE domain implementation including `SWEEnv` for R2E-Gym integration, `SWEAgent` for action parsing and state management, scaffold configurations, system prompts, and DeepSWE training setup. For workflow-based execution patterns, see [Workflow Engine](#2.4). For distributed training infrastructure, see [Distributed Training with Ray](#8.1).

---

# Page: Web Navigation Domain

# Web Navigation Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)
- [scripts/agent/webarena/run_webarena_stepwise.sh](scripts/agent/webarena/run_webarena_stepwise.sh)

</details>



This document covers browser-based navigation environments in rLLM, specifically WebArena and BrowserGym. These environments enable training agents to perform complex web navigation tasks such as browsing websites, filling forms, clicking elements, and completing multi-step web-based objectives.

The web navigation domain uses browser automation through BrowserGym, which provides a gymnasium-compatible interface to Playwright-based browser control. Training can be performed locally or via cloud-based remote browser instances.

---

## Overview

The web navigation domain consists of:

1. **BrowserGymEnv** - Multiprocess-safe environment wrapper for BrowserGym tasks
2. **WebArena** - Benchmark suite for realistic web navigation tasks
3. **Cloud Browser Infrastructure** - Remote browser execution via WebSocket connections
4. **WebArenaAgent** - Agent implementation for multi-step web navigation

All environments inherit from `BaseEnv` and support the standard agent-environment interaction loop used throughout rLLM.

**Sources:** [rllm/environments/browsergym/browsergym.py:1-91](), [scripts/agent/webarena/run_webarena_stepwise.sh:1-77]()
</thinking>

---

## BrowserGymEnv Architecture

### Multiprocess Design

`BrowserGymEnv` uses a multiprocess architecture to isolate browser operations from the main training process. This design is necessary because browser automation libraries (Playwright) are not thread-safe and can cause conflicts in concurrent training scenarios.

**Diagram: BrowserGymEnv Multiprocess Architecture**

```mermaid
graph TB
    subgraph "Main Process"
        Trainer["AgentPPOTrainer"]
        ExecEngine["AgentExecutionEngine"]
        ParentConn["parent_conn<br/>Pipe endpoint"]
    end
    
    subgraph "Worker Process"
        ChildConn["child_conn<br/>Pipe endpoint"]
        Worker["_worker()<br/>Event loop"]
        GymEnv["gym.make()<br/>BrowserGym environment"]
        Playwright["Playwright Browser<br/>Chromium automation"]
    end
    
    subgraph "Commands"
        Reset["reset command"]
        Step["step command"]
        Close["close command"]
    end
    
    subgraph "BrowserGym Tasks"
        MiniWoB["browsergym.miniwob"]
        WebArena["WebArena tasks"]
        OpenEnded["browsergym/openended"]
    end
    
    Trainer --> ExecEngine
    ExecEngine --> ParentConn
    ParentConn -->|"send(cmd, data)"| ChildConn
    ChildConn --> Worker
    Worker --> GymEnv
    GymEnv --> Playwright
    
    Reset --> Worker
    Step --> Worker
    Close --> Worker
    
    MiniWoB --> GymEnv
    WebArena --> GymEnv
    OpenEnded --> GymEnv
    
    ChildConn -->|"recv() results"| ParentConn
```

**Sources:** [rllm/environments/browsergym/browsergym.py:1-91]()

### Implementation Details

The `BrowserGymEnv` class at [rllm/environments/browsergym/browsergym.py:8-91]() implements a process-based wrapper:

| Component | Purpose | Location |
|-----------|---------|----------|
| `__init__()` | Creates pipe and spawns worker process | [rllm/environments/browsergym/browsergym.py:9-13]() |
| `_worker()` | Worker event loop handling commands | [rllm/environments/browsergym/browsergym.py:15-59]() |
| `reset()` | Sends reset command, waits for observation | [rllm/environments/browsergym/browsergym.py:60-65]() |
| `step()` | Sends action, waits for (obs, reward, done, info) | [rllm/environments/browsergym/browsergym.py:67-72]() |
| `close()` | Terminates worker process | [rllm/environments/browsergym/browsergym.py:74-80]() |

**Key Features:**
- **Process isolation**: Each environment instance runs in its own process
- **Pipe communication**: `multiprocessing.Pipe` for bidirectional message passing
- **Timeout support**: Optional timeout for environment operations
- **Graceful shutdown**: Attempts join before forcing termination
- **Multithread safety**: Declared as multithread-safe via `is_multithread_safe()` returning `True`

**Sources:** [rllm/environments/browsergym/browsergym.py:1-91]()

### Browser Configuration

The worker process configures Chromium with sandbox-disabled flags for containerized execution:

```python
browser_args=[
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-application-cache",
    "--disk-cache-size=1",
    "--media-cache-size=1",
    "--disable-cache",
    "--disable-gpu",
    "--disable-software-rasterizer",
    "--incognito",
]
```

These flags are necessary when running inside Docker containers or cloud environments without proper X11/display support. The incognito mode prevents browser state persistence across episodes.

**Sources:** [rllm/environments/browsergym/browsergym.py:27-37]()

---

## WebArena Integration

### Cloud-Based Execution

WebArena tasks run on remote browser instances accessed via WebSocket connections. This architecture separates the compute-intensive model training from browser execution infrastructure.

**Diagram: WebArena Cloud Architecture**

```mermaid
graph TB
    subgraph "Training Cluster"
        Ray["Ray Cluster"]
        Actor["Actor Workers<br/>Policy training"]
        Rollout["Rollout Workers<br/>vLLM inference"]
        Engine["AgentWorkflowEngine<br/>Task orchestration"]
    end
    
    subgraph "Environment Layer"
        BrowserGymCloud["browsergym_cloud<br/>env.name"]
        WebArenaSubtask["webarena subtask<br/>env.env_args.subtask"]
        WSClient["WebSocket Client"]
    end
    
    subgraph "Remote Browser Server"
        WSServer["WebSocket Server<br/>ws://host:port/send_and_wait"]
        BrowserPool["Browser Instance Pool"]
        ChromiumInstances["Chromium Browsers"]
        WebArenaEnv["WebArena Websites<br/>Shopping, Reddit, etc."]
    end
    
    Ray --> Actor
    Ray --> Rollout
    Actor --> Engine
    Engine --> BrowserGymCloud
    BrowserGymCloud --> WebArenaSubtask
    WebArenaSubtask --> WSClient
    
    WSClient -->|"WebSocket connection"| WSServer
    WSServer --> BrowserPool
    BrowserPool --> ChromiumInstances
    ChromiumInstances --> WebArenaEnv
```

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:10-70]()

### Environment Configuration

WebArena is configured via Hydra config overrides:

```bash
env.name=browsergym_cloud
+env.env_args.subtask=webarena
+env.env_args.url=${WEBARENA_URL}
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `env.name` | `str` | Environment class identifier (`browsergym_cloud`) |
| `env.env_args.subtask` | `str` | WebArena benchmark subset |
| `env.env_args.url` | `str` | WebSocket URL for remote browser (e.g., `ws://18.234.63.23:9999/send_and_wait`) |
| `env.env_args.headless` | `bool` | Whether to run browser in headless mode (default: `True`) |
| `env.env_args.timeout` | `int` | Timeout in milliseconds for browser operations (default: `5000`) |

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:68-70](), [rllm/environments/browsergym/browsergym.py:82-86]()

### Task Structure

WebArena tasks are loaded from parquet files with the following schema:

```python
{
    "env_id": "browsergym/openended",  # BrowserGym environment ID
    "task": {
        "goal": "Navigate to X and perform Y",  # Natural language objective
        "start_url": "https://...",  # Initial page URL
        # Additional task-specific fields
    },
    # Ground truth annotations for evaluation
}
```

The dataset is specified via:
```bash
data.train_files=${RLLM_DIR}/data/rllm-webarena/train.parquet
data.val_files=${RLLM_DIR}/data/rllm-webarena/test.parquet
```

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:17-18]()

---

## WebArenaAgent Configuration

### Agent Parameters

The `WebArenaAgent` is configured with parameters optimized for multi-step web navigation:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `agent.name` | `"webarenaagent"` | Agent class identifier |
| `agent.max_steps` | `3` | Maximum interaction steps per task |
| `agent.async_engine` | `False` | Disable async execution (browser not thread-safe) |
| `agent.use_stepwise_advantage` | `True` | Enable per-step advantage computation |
| `agent.stepwise_advantage_mode` | `"broadcast"` | Propagate final reward backward to all steps |
| `agent.engine_args.disable_thinking` | `False` | Enable thinking tokens in responses |

**Stepwise Advantage**: With `use_stepwise_advantage=True` and `mode="broadcast"`, the final task reward is propagated backward to credit all intermediate steps. This is crucial for multi-step web navigation where intermediate actions contribute to final success.

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:71-76]()

### Model Configuration

Training uses the Qwen-3-0.6B model with specific optimizations:

```bash
actor_rollout_ref.model.path=Qwen/Qwen3-0.6B
actor_rollout_ref.hybrid_engine=True
actor_rollout_ref.rollout.tensor_model_parallel_size=1
actor_rollout_ref.rollout.temperature=0.7
actor_rollout_ref.rollout.n=4  # 4 samples per task for training
actor_rollout_ref.rollout.val_kwargs.n=1  # 1 sample for validation
```

**Hybrid Engine**: Combines FSDP for parameter-efficient training with vLLM for high-throughput inference during rollout generation.

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:23-48]()

### Training Parameters

Key training hyperparameters for web navigation:

| Category | Parameter | Value | Purpose |
|----------|-----------|-------|---------|
| **Data** | `train_batch_size` | `4` | Episodes per training batch |
| | `max_prompt_length` | `20480` | Maximum context tokens |
| | `max_response_length` | `10000` | Maximum generation tokens |
| **Optimization** | `lr` | `1e-6` | Learning rate for policy updates |
| | `ppo_mini_batch_size` | `1` | Gradient accumulation steps |
| | `clip_ratio_high` | `0.28` | PPO clipping range upper bound |
| | `entropy_coeff` | `0` | No entropy regularization |
| **Algorithm** | `adv_estimator` | `"loop"` | Loop-based advantage estimator |
| | `kl_coef` | `0.001` | KL divergence penalty weight |
| | `use_kl_loss` | `False` | Disable explicit KL loss term |
| **Efficiency** | `use_dynamic_bsz` | `True` | Dynamic batch size based on token count |
| | `ppo_max_token_len_per_gpu` | `48000` | Maximum tokens per GPU in batch |
| | `use_remove_padding` | `True` | Remove padding for efficient packing |

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:19-57]()

---

## Execution Flow

### Agent-Environment Interaction Loop

WebArena tasks execute through the `AgentExecutionEngine` with the following flow:

**Diagram: WebArena Execution Flow**

```mermaid
sequenceDiagram
    participant Trainer as AgentPPOTrainer
    participant Engine as AgentWorkflowEngine
    participant Agent as WebArenaAgent
    participant Env as BrowserGymEnv
    participant Browser as Remote Browser
    participant Rollout as VerlEngine
    
    Trainer->>Engine: Generate trajectories
    Engine->>Env: reset()
    Env->>Browser: WebSocket: reset task
    Browser-->>Env: Initial observation (DOM)
    Env-->>Agent: obs, info
    
    loop max_steps = 3
        Agent->>Rollout: get_model_response(obs)
        Rollout-->>Agent: Action (click, type, etc.)
        Agent->>Env: step(action)
        Env->>Browser: WebSocket: execute action
        Browser-->>Env: New observation, reward, done
        
        alt done or max_steps reached
            Env->>Env: compute_final_reward()
            Env-->>Agent: final reward
            Agent-->>Engine: Trajectory with steps
        end
    end
    
    Engine->>Engine: Compute stepwise advantages
    Engine-->>Trainer: Episodes with advantages
    Trainer->>Trainer: Update policy (PPO)
```

**Sources:** [rllm/engine/agent_execution_engine.py:180-429](), [scripts/agent/webarena/run_webarena_stepwise.sh:1-77]()

### Observation Format

Browser observations contain rich structured information:

```python
observation = {
    "dom_object": {...},  # DOM tree representation
    "axtree_object": {...},  # Accessibility tree
    "screenshot": np.ndarray,  # Visual screenshot
    "goal": str,  # Task goal description
    "url": str,  # Current page URL
    # Additional metadata
}
```

The agent processes this observation to generate browser actions like `click("element_id")`, `type("input_id", "text")`, or `goto("url")`.

**Sources:** [rllm/environments/browsergym/browsergym.py:47-52]()

### Termination Handling

Episodes can terminate for multiple reasons:

| Reason | Trigger | Reward Handling |
|--------|---------|-----------------|
| `ENV_DONE` | Environment signals completion | Use reward from `compute_final_reward()` |
| `MAX_STEPS` | Reached `agent.max_steps=3` | Final reward, may be 0 if unsuccessful |
| `TIMEOUT` | Exceeded trajectory timeout | Zero reward if filtered |
| `TRUNCATION` | Token limit exceeded | Zero reward if `overlong_filter=True` |

With `algorithm.mask_truncated_samples=False`, truncated samples are not filtered but may have masked response tokens.

**Sources:** [rllm/engine/agent_execution_engine.py:349-365](), [scripts/agent/webarena/run_webarena_stepwise.sh:56]()

---

## Memory and Resource Optimization

### GPU Memory Configuration

WebArena training optimizes memory usage through several techniques:

**FSDP Offloading:**
```bash
actor_rollout_ref.actor.fsdp_config.param_offload=True
actor_rollout_ref.actor.fsdp_config.optimizer_offload=True
actor_rollout_ref.ref.fsdp_config.param_offload=True
```

Parameters and optimizer states are offloaded to CPU memory during training, reducing GPU memory requirements.

**Gradient Checkpointing:**
```bash
actor_rollout_ref.model.enable_gradient_checkpointing=True
```

Trades computation for memory by not storing all activations during forward pass.

**Dynamic Batching:**
```bash
actor_rollout_ref.actor.use_dynamic_bsz=True
actor_rollout_ref.actor.ppo_max_token_len_per_gpu=48000
```

Batch size adapts based on sequence lengths to maintain consistent token count per GPU, maximizing throughput while preventing OOM.

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:28-38]()

### vLLM Rollout Configuration

Inference during rollout generation uses vLLM with optimized settings:

```bash
actor_rollout_ref.rollout.gpu_memory_utilization=0.65
actor_rollout_ref.rollout.enforce_eager=False
actor_rollout_ref.rollout.chat_scheduler=verl.schedulers.completions_scheduler.CompletionsScheduler
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gpu_memory_utilization` | `0.65` | Reserve 65% of GPU memory for KV cache |
| `enforce_eager` | `False` | Allow CUDA graph optimization |
| `chat_scheduler` | `CompletionsScheduler` | Batched completions scheduling |
| `mode` | `"sync"` | Synchronous rollout execution |

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:40-45]()

---

## Distributed Training Setup

### Multi-Node Configuration

WebArena training can scale across multiple nodes:

```bash
trainer.n_gpus_per_node=2
trainer.nnodes=1
```

For larger models or batch sizes, increase `nnodes` and configure Ray cluster:

```bash
ray.init(
    address="auto",  # Connect to existing cluster
    runtime_env=get_ppo_ray_runtime_env()
)
```

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:63-64](), [rllm/trainer/agent_trainer.py:133-139]()

### Worker Group Allocation

With `n_gpus_per_node=2`:
- **Actor workers**: 1 GPU for FSDP training
- **Rollout workers**: 1 GPU for vLLM inference
- **Ref workers**: Share GPU with actor (offloaded to CPU)

This 1:1 ratio balances training throughput with rollout generation.

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:63]()

---

## Logging and Checkpointing

### Experiment Tracking

Training progress is logged to both console and W&B:

```bash
trainer.logger=['console','wandb']
trainer.project_name='rllm-agent'
trainer.experiment_name='4b-webarena_stepwise'
```

**Logged Metrics:**
- Episode rewards and success rates
- Policy loss and value loss
- KL divergence from reference policy
- Advantage statistics (mean, std, min, max)
- Token-level metrics (prompt length, response length)
- Environment timing (env_time, llm_time, reward_time)

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:59-61]()

### Checkpoint Management

Checkpoints are saved periodically:

```bash
trainer.save_freq=400  # Save every 400 training steps
trainer.test_freq=5    # Validate every 5 epochs
```

Checkpoints include:
- Actor model state dict
- Optimizer state
- Training step counter
- Config snapshot

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:65-66]()

---

## Example Training Script

Complete training command for WebArena:

```bash
export VLLM_ATTENTION_BACKEND=FLASH_ATTN
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:False"
export VLLM_USE_V1=1
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7

WEBARENA_URL="ws://18.234.63.23:9999/send_and_wait"
RLLM_DIR=$(python3 -c "import rllm; import os; print(os.path.dirname(os.path.dirname(rllm.__file__)))")

python3 -m rllm.trainer.verl.train_agent_ppo \
    algorithm.adv_estimator=loop \
    data.train_files=${RLLM_DIR}/data/rllm-webarena/train.parquet \
    data.val_files=${RLLM_DIR}/data/rllm-webarena/test.parquet \
    actor_rollout_ref.model.path=Qwen/Qwen3-0.6B \
    env.name=browsergym_cloud \
    +env.env_args.subtask=webarena \
    +env.env_args.url=${WEBARENA_URL} \
    agent.name=webarenaagent \
    agent.max_steps=3 \
    agent.use_stepwise_advantage=True \
    agent.stepwise_advantage_mode="broadcast"
```

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:1-77]()

---

## Environment Requirements

### System Dependencies

- **Python 3.11+**: Required for Tinker backend (optional for Verl)
- **CUDA 11.8+**: For GPU acceleration
- **Ray**: Distributed computing framework
- **Playwright**: Browser automation (installed in worker process)

### Remote Browser Server

WebArena requires a separate browser server instance:

1. Deploy WebArena server with WebSocket endpoint
2. Configure browser pool with sufficient capacity
3. Set `WEBARENA_URL` environment variable
4. Ensure network connectivity between training cluster and browser server

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:10]()

---

## Related Pages

- **Section 2.2 (Agent Execution Engine)**: Async trajectory generation with `AgentExecutionEngine`
- **Section 2.4 (Workflow Engine)**: Workflow-based training orchestration
- **Section 3.1 (Verl Backend)**: Distributed training infrastructure
- **Section 4.1 (Agent and Environment Interfaces)**: `BaseAgent` and `BaseEnv` abstractions
- **Section 7.3 (Stepwise Advantage)**: Advantage computation modes for multi-step tasks
- **Section 8.1 (Distributed Training with Ray)**: Ray cluster setup and resource management

**Sources:** [rllm/engine/agent_execution_engine.py:1-622](), [rllm/trainer/agent_trainer.py:1-179](), [scripts/agent/webarena/run_webarena_stepwise.sh:1-77]()

---

## StrandsAgent Architecture

### Integration Model

`StrandsAgent` implements a hybrid architecture that maintains Strands SDK compliance while enabling complete RL trajectory tracking.

```mermaid
graph TB
    subgraph "rLLM Core"
        RolloutEngine["RolloutEngine<br/>(OpenAIEngine/VerlEngine)"]
        Trajectory["Trajectory<br/>Step objects"]
    end
    
    subgraph "Integration Layer"
        RLLMModel["RLLMModel<br/>Strands Model adapter"]
        StrandsAgent["StrandsAgent<br/>Strands Agent + trajectory"]
    end
    
    subgraph "Strands SDK"
        BaseModel["Model<br/>(abstract)"]
        BaseAgent["Agent<br/>(base class)"]
        EventLoop["Event Loop<br/>Tool execution"]
    end
    
    subgraph "Tools"
        Calculator["calculator"]
        HTTPRequest["http_request"]
        FileRead["file_read"]
        PythonREPL["python_repl"]
        GoogleSearch["google_search"]
        Browser["browser"]
    end
    
    RolloutEngine --> RLLMModel
    RLLMModel --> BaseModel
    BaseModel --> BaseAgent
    StrandsAgent --> BaseAgent
    RLLMModel --> StrandsAgent
    StrandsAgent --> Trajectory
    
    EventLoop --> Calculator
    EventLoop --> HTTPRequest
    EventLoop --> FileRead
    EventLoop --> PythonREPL
    EventLoop --> GoogleSearch
    EventLoop --> Browser
    
    StrandsAgent --> EventLoop
```

**Sources:** [rllm/integrations/strands.py:315-513](), [examples/strands/README.md:14-60]()

### Design Principles

The integration follows clear separation of concerns:

| Layer | Responsibilities | Does NOT Handle |
|-------|-----------------|-----------------|
| **RLLMModel** | RolloutEngine interaction, StreamEvent generation, tool spec conversion | Tool execution, trajectory tracking |
| **StrandsAgent** | Tool execution via event loop, trajectory tracking, chat completion conversion | Direct model calls, inference logic |
| **EventLoop** | Tool invocation, result processing, message handling | Model inference, trajectory recording |

This design ensures:
- Same model used for sampling and training (eliminates off-policy issues)
- Strands SDK compliance maintained
- Complete RL-ready trajectories captured
- Clear maintainability boundaries

**Sources:** [examples/strands/README.md:14-60](), [rllm/integrations/strands.py:18-313]()

---

## RLLMModel Implementation

### Core Adapter Class

`RLLMModel` adapts rLLM's `RolloutEngine` to Strands' `Model` interface.

```mermaid
graph LR
    subgraph "RLLMModel Methods"
        stream["stream()<br/>Generate StreamEvents"]
        convert["_convert_messages_to_chat_format()<br/>Strands → OpenAI"]
        convertTools["_convert_tool_specs_to_openai_format()<br/>Tool spec conversion"]
        extractTC["_extract_tool_call_info()<br/>Tool call metadata"]
    end
    
    subgraph "Message Flow"
        StrandsMsg["Strands Messages<br/>{role, content[{text/toolUse}]}"]
        OpenAIMsg["OpenAI Format<br/>{role, content, tool_calls}"]
        ModelOut["ModelOutput<br/>text, tool_calls, finish_reason"]
    end
    
    subgraph "Stream Events"
        MsgStart["messageStart<br/>{role: assistant}"]
        ContentBlock["contentBlockStart/Delta/Stop<br/>toolUse or text"]
        MsgStop["messageStop<br/>{stopReason}"]
    end
    
    StrandsMsg --> convert
    convert --> OpenAIMsg
    OpenAIMsg --> RolloutEngine
    RolloutEngine --> ModelOut
    ModelOut --> stream
    
    stream --> MsgStart
    stream --> ContentBlock
    stream --> MsgStop
```

**Sources:** [rllm/integrations/strands.py:18-313]()

### Tool Specification Conversion

`RLLMModel` supports multiple tool specification formats and converts them to OpenAI-compatible format.

**Tool Format Support:**

| Format | Detection | Conversion Path |
|--------|-----------|-----------------|
| Decorated functions | `hasattr(spec, 'tool_spec')` | Extract from `tool_spec.inputSchema.json` |
| Native Strands | `hasattr(spec, 'TOOL_SPEC')` | Extract from `TOOL_SPEC.inputSchema.json` |
| SDK helpers | `hasattr(spec, 'to_openai_tool')` | Call `to_openai_tool()` directly |
| Dict format | `isinstance(spec, dict)` | Extract `name` and `parameters`/`input_schema` |
| Object attributes | Fallback | Extract `name` and `input_schema` attributes |

The conversion happens in `_convert_tool_specs_to_openai_format()` at [rllm/integrations/strands.py:151-242]().

**Sources:** [rllm/integrations/strands.py:151-242](), [examples/strands/gsearch_tool_wrapped.py:1-63]()

### Stream Event Generation

When the model generates responses with tool calls, `RLLMModel` produces standard Strands `StreamEvent` objects:

```python
# For tool calls (from ModelOutput.tool_calls)
yield {"contentBlockStart": {"start": {"toolUse": {"toolUseId": tool_id, "name": tool_name}}}}
yield {"contentBlockDelta": {"delta": {"toolUse": {"input": json_input}}}}
yield {"contentBlockStop": {}}
yield {"messageStop": {"stopReason": "tool_use"}}

# For text responses
yield {"contentBlockStart": {"start": {}}}
yield {"contentBlockDelta": {"delta": {"text": response_text}}}
yield {"contentBlockStop": {}}
yield {"messageStop": {"stopReason": finish_reason}}
```

The agent's event loop processes these events and executes tools accordingly.

**Sources:** [rllm/integrations/strands.py:88-150]()

---

## StrandsAgent Trajectory Tracking

### Trajectory Structure

`StrandsAgent` extends Strands' base `Agent` class with RL trajectory tracking capabilities.

```mermaid
graph TB
    subgraph "StrandsAgent State"
        Trajectory["_trajectory: Trajectory<br/>Complete episode history"]
        CurrentStep["_current_step: Step<br/>In-progress step"]
        PendingCalls["_pending_tool_calls: list<br/>Tool calls for current step"]
        Messages["messages: Messages<br/>Strands conversation history"]
    end
    
    subgraph "Step Lifecycle"
        Start["_start_new_step(observation)<br/>Create Step with chat_completions"]
        Record["_record_tool_call_info(info)<br/>Accumulate pending calls"]
        Finish["_finish_current_step()<br/>Set action, append to trajectory"]
    end
    
    subgraph "Step Data"
        StepData["Step object"]
        ChatComp["chat_completions<br/>OpenAI message format"]
        Obs["observation<br/>User prompt/input"]
        ModelResp["model_response<br/>Assistant text"]
        Action["action<br/>tool_calls or final_response"]
        Reward["reward: float"]
        Done["done: bool"]
    end
    
    Start --> CurrentStep
    CurrentStep --> Record
    PendingCalls --> Record
    Record --> Finish
    Finish --> StepData
    StepData --> Trajectory
    
    StepData --> ChatComp
    StepData --> Obs
    StepData --> ModelResp
    StepData --> Action
    StepData --> Reward
    StepData --> Done
```

**Sources:** [rllm/integrations/strands.py:315-513]()

### Action Format

Actions in trajectory steps support two formats:

**Tool Calls Format:**
```python
{
    "type": "tool_calls",
    "tool_calls": [
        {"id": "call_123", "name": "calculator", "input": {"expression": "15 * 23"}},
        {"id": "call_124", "name": "google_search", "input": {"query": "..."}}
    ],
    "final_response": {...}  # Original response object
}
```

**Conversation Format:**
```python
{
    "type": "conversation",
    # or direct response value
}
```

The format is determined at step finalization based on whether `_pending_tool_calls` is populated.

**Sources:** [rllm/integrations/strands.py:414-433](), [examples/strands/run_strands.py:36-94]()

### Chat Completions Export

The `chat_completions` property converts Strands messages to OpenAI chat completion format for training:

```mermaid
graph LR
    subgraph "Strands Message Format"
        SM["message<br/>{role, content: [blocks]}"]
        Text["text block<br/>{text: str}"]
        ToolUse["toolUse block<br/>{name, input}"]
        ToolResult["toolResult block<br/>{content: [...]}"]
    end
    
    subgraph "Chat Completion Format"
        CC["chat completion<br/>{role, content: str}"]
        Merged["Merged text content"]
        ToolRep["[Using tool: name]"]
        ResultRep["tool result text"]
    end
    
    SM --> Text
    SM --> ToolUse
    SM --> ToolResult
    
    Text --> Merged
    ToolUse --> ToolRep
    ToolResult --> ResultRep
    
    Merged --> CC
    ToolRep --> CC
    ResultRep --> CC
```

Implementation at [rllm/integrations/strands.py:337-371]().

**Sources:** [rllm/integrations/strands.py:337-371]()

---

## Tool Integration

### Supported Tools

The Strands integration supports multiple tool implementations:

| Tool | Purpose | Source | Format |
|------|---------|--------|--------|
| `calculator` | Mathematical calculations | `strands_tools` | Native decorator |
| `http_request` | HTTP API calls | `strands_tools` | TOOL_SPEC format |
| `file_read` | File reading and analysis | `strands_tools` | TOOL_SPEC format |
| `python_repl` | Python code execution | `strands_tools` | TOOL_SPEC format |
| `google_search` | Web search | Custom wrapper | `@tool` decorator |
| `browser` | Browser automation | `LocalChromiumBrowser` | Strands browser tool |

**Sources:** [examples/strands/run_strands.py:97-123](), [examples/strands/gsearch_tool_wrapped.py:1-63]()

### Custom Tool Implementation

Custom tools can be implemented by wrapping existing functionality with the `@tool` decorator:

```python
from strands import tool
from rllm.tools.web_tools.gsearch_tool import GoogleSearchTool

gsearch_instance = GoogleSearchTool()

@tool
def google_search(query: str) -> str:
    """
    Search a query using the Google search engine.
    
    Args:
        query: Query to be submitted to Google search engine.
        
    Returns:
        Search results as a formatted string.
    """
    result = gsearch_instance.forward(query)
    # Format and return results
    return formatted_results
```

The `@tool` decorator automatically generates the tool specification that `RLLMModel` can convert to OpenAI format.

**Sources:** [examples/strands/gsearch_tool_wrapped.py:1-63]()

---

## WebArenaAgent

### Training Configuration

`WebArenaAgent` is configured for browser-based tasks using the BrowserGym environment. Training uses stepwise advantage computation for multi-turn web interactions.

**Key Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `env.name` | `browsergym_cloud` | Cloud-based BrowserGym environment |
| `env.env_args.subtask` | `webarena` | WebArena benchmark tasks |
| `env.env_args.url` | WebSocket URL | Remote browser connection |
| `agent.name` | `webarenaagent` | Agent implementation class |
| `agent.max_steps` | `3` | Maximum interaction steps per task |
| `agent.use_stepwise_advantage` | `True` | Enable stepwise advantage calculation |
| `agent.stepwise_advantage_mode` | `"broadcast"` | Advantage propagation mode |

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:1-77]()

### Environment Integration

```mermaid
graph TB
    subgraph "Training System"
        Trainer["AgentPPOTrainer"]
        WorkflowEngine["AgentWorkflowEngine"]
        RolloutEngine["VerlEngine<br/>vLLM backend"]
    end
    
    subgraph "Agent"
        WebArenaAgent["WebArenaAgent<br/>max_steps=3"]
        Thinking["Thinking enabled<br/>disable_thinking=False"]
    end
    
    subgraph "Environment"
        BrowserGym["browsergym_cloud"]
        WebArena["WebArena subtask"]
        RemoteBrowser["Remote Browser<br/>WebSocket connection"]
    end
    
    subgraph "Advantage System"
        StepwiseAdv["use_stepwise_advantage=True"]
        Broadcast["mode=broadcast"]
        LoopEstimator["adv_estimator=loop"]
    end
    
    Trainer --> WorkflowEngine
    WorkflowEngine --> WebArenaAgent
    WorkflowEngine --> RolloutEngine
    WebArenaAgent --> BrowserGym
    BrowserGym --> WebArena
    WebArena --> RemoteBrowser
    
    WebArenaAgent --> StepwiseAdv
    StepwiseAdv --> Broadcast
    Trainer --> LoopEstimator
```

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:1-77]()

### Model and Training Parameters

**Model Configuration:**
- Base model: `Qwen/Qwen3-0.6B`
- Tensor parallelism: 1 (single GPU inference)
- Temperature: 0.7
- Rollout samples (n): 4 for training, 1 for validation
- Hybrid engine: True (combines FSDP training with vLLM inference)

**Training Optimization:**
- Gradient checkpointing enabled
- Parameter offloading to CPU
- Optimizer offloading to CPU
- Dynamic batch sizing based on token count
- Remove padding enabled for efficiency

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:23-53]()

---

## Workflow Integration

### StrandsWorkflow Implementation

`StrandsWorkflow` integrates `StrandsAgent` with rLLM's workflow system for parallel execution and episode management.

```mermaid
graph TB
    subgraph "Workflow Pool"
        Engine["AgentWorkflowEngine<br/>n_parallel_tasks=8"]
        Pool["Workflow Pool<br/>initialize_pool()"]
    end
    
    subgraph "StrandsWorkflow"
        Init["__init__()<br/>Create agent_cls, agent_args"]
        Run["run(task, uid)<br/>Execute single task"]
        Reset["reset()<br/>Create fresh agent"]
    end
    
    subgraph "Agent Lifecycle"
        FreshAgent["Fresh StrandsAgent<br/>Zero contamination"]
        ResetTraj["reset_trajectory(task)<br/>New trajectory"]
        Invoke["agent(task_text)<br/>Execute task"]
        Commit["commit(agent, reset=False)<br/>Capture trajectory"]
    end
    
    subgraph "Episode Output"
        Episode["Episode object"]
        Trajectories["trajectories: [Trajectory]"]
        Steps["steps: [Step]<br/>Tool calls recorded"]
    end
    
    Engine --> Pool
    Pool --> Init
    Init --> Reset
    Reset --> FreshAgent
    Run --> ResetTraj
    ResetTraj --> Invoke
    Invoke --> Commit
    Commit --> Episode
    Episode --> Trajectories
    Trajectories --> Steps
```

**Sources:** [examples/strands/strands_workflow.py:1-45]()

### Pooling and Reset Strategy

`StrandsWorkflow` implements `is_multithread_safe() -> True` and creates a fresh agent instance on each reset to ensure zero state contamination:

```python
def reset(self, task: dict | None = None, uid: str | None = None):
    """Override reset to recreate fresh agent for zero contamination."""
    self.uid = uid
    self.task = task
    self._completed_trajectories = []
    
    # Create completely fresh agent instance
    self.agent = self.agent_cls(**self.agent_args)
    
    return None  # No environment to return
```

This design enables:
- Parallel task execution with `n_parallel_tasks=8`
- No cross-task state leakage
- Reusable workflow pool
- Efficient batch processing

**Sources:** [examples/strands/strands_workflow.py:31-44](), [examples/strands/run_strands.py:141-169]()

---

## GAIA Benchmark Evaluation

### Evaluator Architecture

`GaiaEvaluator` provides evaluation capabilities for the GAIA benchmark using `StrandsAgent`.

```mermaid
graph TB
    subgraph "Evaluation Setup"
        Evaluator["GaiaEvaluator"]
        RolloutEngine["OpenAIEngine"]
        Tools["Tool Set<br/>calculator, http_request,<br/>file_read, python_repl,<br/>google_search"]
        SystemPrompt["System Prompt<br/>Task-specific instructions"]
    end
    
    subgraph "Dataset"
        GAIAJson["gaia.json<br/>task_id, question, answer"]
        Samples["GaiaSample objects"]
    end
    
    subgraph "Evaluation Flow"
        SingleEval["evaluate_single_sample()"]
        FreshWorkflow["Fresh StrandsWorkflow<br/>Zero contamination"]
        Execution["run_with_termination_handling()"]
        Extract["Extract response from trajectory"]
    end
    
    subgraph "Metrics"
        CorrectCheck["is_correct calculation"]
        F1Score["F1 score (word overlap)"]
        ExactMatch["Exact match check"]
        ToolUsage["Tool usage statistics"]
    end
    
    subgraph "Results"
        EvalResult["EvaluationResult"]
        Report["Comprehensive report<br/>JSON + CSV"]
    end
    
    Evaluator --> RolloutEngine
    Evaluator --> Tools
    Evaluator --> SystemPrompt
    GAIAJson --> Samples
    Samples --> SingleEval
    SingleEval --> FreshWorkflow
    FreshWorkflow --> Execution
    Execution --> Extract
    Extract --> CorrectCheck
    Extract --> F1Score
    Extract --> ExactMatch
    Extract --> ToolUsage
    CorrectCheck --> EvalResult
    F1Score --> EvalResult
    ExactMatch --> EvalResult
    ToolUsage --> EvalResult
    EvalResult --> Report
```

**Sources:** [examples/strands/eval/gaia/gaia_evaluator.py:1-280]()

### Evaluation Process

For each GAIA sample, the evaluator:

1. **Creates fresh workflow** with dedicated `RLLMModel` instance to prevent contamination
2. **Executes task** through `StrandsWorkflow.run_with_termination_handling()`
3. **Extracts response** from final trajectory steps, filtering tool call markers
4. **Calculates metrics:**
   - Exact match (case-insensitive string comparison)
   - F1 score (word-level precision/recall)
   - Correctness (exact match OR F1 > 0.5)
5. **Records tool usage** by parsing action objects for `tool_calls` format

**Sources:** [examples/strands/eval/gaia/gaia_evaluator.py:94-122]()

### Response Extraction

The evaluator extracts final responses from trajectories using a multi-step approach:

```python
def _extract_response_from_trajectory(self, trajectory) -> str:
    final_response = ""
    for step in trajectory.steps:
        # Extract from model_response if not a tool marker
        if step.model_response and step.model_response.strip():
            if not (step.model_response.startswith("[Tool:") or 
                    step.model_response.startswith("[Using tool:")):
                final_response = step.model_response
        
        # Check for final_response in action dict
        if step.action and isinstance(step.action, dict):
            if "final_response" in step.action:
                # Extract text from content blocks
                ...
```

This handles both conversational responses and tool call actions with embedded final answers.

**Sources:** [examples/strands/eval/gaia/gaia_evaluator.py:167-194]()

### Metrics and Reporting

**Metrics Calculated:**

| Metric | Type | Calculation |
|--------|------|-------------|
| `is_correct` | Boolean | `exact_match OR f1_score > 0.5` |
| `f1_score` | Float [0, 1] | Word-level F1 between response and ground truth |
| `exact_match` | Boolean | Case-insensitive string equality |
| `execution_time` | Float (seconds) | Time to complete single sample |
| `tool_usage` | Dict[str, int] | Count of each tool invocation |

**Report Structure:**
```python
{
    "summary": {
        "total_samples": int,
        "correct_samples": int,
        "accuracy": float,
        "exact_match_rate": float,
        "average_f1_score": float,
        "average_execution_time": float
    },
    "tool_usage": {"tool_name": count, ...},
    "error_count": int,
    "results": [EvaluationResult, ...]
}
```

**Sources:** [examples/strands/eval/gaia/gaia_evaluator.py:235-280]()

---

## SmolAgents Integration

While not in the provided files for detailed analysis, the codebase also includes integration with SmolAgents framework at [rllm/integrations/smolagents.py:1-922](). This integration provides:

- `RLLMOpenAIModel` - Adapter for SmolAgents' Model interface
- `AsyncCodeAgent` - Async code execution agent with trajectory tracking
- `AsyncToolCallingAgent` - Async tool calling agent with trajectory tracking
- Message format conversion between SmolAgents and OpenAI formats
- Support for both sync and async execution patterns

This provides an alternative to Strands for code-centric and tool-calling tasks.

**Sources:** [rllm/integrations/smolagents.py:1-922]()

---

## Configuration Reference

### StrandsAgent Configuration

**Initialization Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `RLLMModel` | Model adapter wrapping RolloutEngine |
| `tools` | `list[Tool]` | List of tool implementations |
| `system_prompt` | `str` | Task-specific instructions |
| `callback_handler` | `CallbackHandler` | Event handler (use `null_callback_handler` for silent mode) |

**Environment Variables:**

| Variable | Purpose | Required |
|----------|---------|----------|
| `OPENAI_API_KEY` or `TOGETHER_AI_API_KEY` | API authentication | Yes |
| `OPENAI_BASE_URL` | Custom API endpoint | No |
| `MODEL_NAME` or `TOGETHER_AI_MODEL_NAME` | Model identifier | Yes |
| `GOOGLE_SEARCH_SECRET_KEY` | Google Search API key | For google_search tool |
| `GOOGLE_SEARCH_ENGINE_ID` | Google Search Engine ID | For google_search tool |
| `OTEL_SDK_DISABLED` | Disable OpenTelemetry | Recommended (set to "true") |

**Sources:** [examples/strands/run_strands.py:190-216](), [examples/strands/eval/gaia/run_gaia_eval.py:29-56]()

### WebArenaAgent Configuration

**Training Script Parameters:**

```bash
python3 -m rllm.trainer.verl.train_agent_ppo \
    env.name=browsergym_cloud \
    +env.env_args.subtask=webarena \
    +env.env_args.url=${WEBARENA_URL} \
    agent.name=webarenaagent \
    agent.max_steps=3 \
    agent.async_engine=False \
    agent.use_stepwise_advantage=True \
    agent.stepwise_advantage_mode="broadcast" \
    +agent.engine_args.disable_thinking=False
```

**Environment Requirements:**
- WebSocket URL to remote WebArena browser instance
- BrowserGym cloud environment setup
- CUDA-capable GPUs for training

**Sources:** [scripts/agent/webarena/run_webarena_stepwise.sh:10-77]()

---

## Trajectory Output Format

### Episode Structure

Both `StrandsAgent` and `WebArenaAgent` produce episodes with consistent trajectory structure:

```python
Episode(
    id="episode_id",
    trajectories=[
        Trajectory(
            task="Task description",
            agent_name="StrandsAgent",
            reward=1.0,
            steps=[
                Step(
                    observation="User prompt",
                    model_response="Assistant text",
                    action={
                        "type": "tool_calls",
                        "tool_calls": [
                            {"id": "call_123", "name": "calculator", "input": {...}}
                        ],
                        "final_response": {...}
                    },
                    reward=0.0,
                    done=False,
                    chat_completions=[...],
                    info={}
                ),
                ...
            ]
        )
    ]
)
```

**Sources:** [examples/strands/run_strands.py:25-94](), [rllm/integrations/strands.py:327-433]()

### JSON Serialization

Example saved trajectory JSON:

```json
{
  "task": "What is 303 * 12314?",
  "reward": 1.0,
  "steps": [
    {
      "step_index": 0,
      "observation": "What is 303 * 12314?",
      "model_response": "I'll calculate this for you.",
      "action": {
        "type": "tool_calls",
        "tool_calls": [
          {
            "id": "call_001",
            "name": "calculator",
            "input": {"expression": "303 * 12314"}
          }
        ]
      },
      "reward": 0.0,
      "done": false,
      "step_type": "tool_calls"
    },
    {
      "step_index": 1,
      "observation": "Tool result: 3731142",
      "model_response": "The result is 3,731,142",
      "action": null,
      "reward": 1.0,
      "done": true,
      "step_type": "conversation"
    }
  ],
  "metadata": {
    "total_steps": 2,
    "total_tool_calls": 1,
    "agent_type": "StrandsAgent"
  }
}
```

**Sources:** [examples/strands/run_strands.py:25-94]()

---

## Best Practices

### Fresh Agent Instances

Always create fresh agent instances per task to prevent state contamination:

```python
# ✅ Correct: Fresh agent per evaluation
fresh_model = RLLMModel(rollout_engine=rollout_engine, model_id=f"eval-{task_id}")
workflow_args = {
    "agent_cls": StrandsAgent,
    "agent_args": {"model": fresh_model, "tools": tools, ...}
}
fresh_workflow = StrandsWorkflow(rollout_engine=rollout_engine, **workflow_args)
episode = await fresh_workflow.run_with_termination_handling(task_dict, task_id)

# ❌ Incorrect: Reusing agent across tasks
agent = StrandsAgent(...)  # Created once
for task in tasks:
    agent(task)  # Message history accumulates!
```

**Sources:** [examples/strands/eval/gaia/gaia_evaluator.py:94-122]()

### Tool Specification

Ensure tools follow consistent specification format:

```python
# Option 1: @tool decorator
@tool
def custom_tool(arg: str) -> str:
    """Description of the tool."""
    return result

# Option 2: TOOL_SPEC constant
TOOL_SPEC = {
    "name": "tool_name",
    "inputSchema": {
        "json": {
            "type": "object",
            "properties": {...}
        }
    }
}
```

**Sources:** [rllm/integrations/strands.py:151-242](), [examples/strands/gsearch_tool_wrapped.py:19-57]()

### Error Handling

Check for errors in tool execution and API calls:

```python
try:
    result = tool.forward(input)
    if hasattr(result, "error") and result.error:
        return f"Error: {result.error}"
    if not hasattr(result, "output") or not result.output:
        return "Tool execution failed: no output"
    return format_output(result.output)
except Exception as e:
    return f"Error: {type(e).__name__} - {str(e)}"
```

**Sources:** [examples/strands/gsearch_tool_wrapped.py:30-56]()

---

## Related Pages

- [Code Agents](#3.1) - Agents for code generation and debugging
- [SWE Agents](#3.2) - Repository-based software engineering agents
- [Agent Execution Engine](#2.1) - Core agent execution infrastructure
- [Agent Workflow Engine](#2.3) - Workflow orchestration system
- [Strands Integration](#8.2) - Detailed integration architecture
- [Reward System](#5) - Reward computation for web task evaluation

---

# Page: Math and Code Domains

# Math and Code Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



This page documents the math reasoning and code generation domain implementations in rLLM. These domains differ from interactive environments (SWE, Web) by following a direct problem-to-solution pattern without intermediate environment interactions. For interactive code editing in repository environments, see [SWE Domain](#4.2). For general reward system architecture, see [Reward System](#5).

## Overview

Both math and code domains share a **non-interactive execution pattern**: the agent receives a problem, generates a complete solution, and evaluation occurs after generation completes. This contrasts with interactive domains where agents take multiple environment steps with intermediate observations.

| Domain | Interaction Type | Evaluation Method | Example Tasks |
|--------|------------------|-------------------|---------------|
| Math | Direct reasoning | Symbolic/numeric verification | AIME, AMC, Geometry problems |
| Code | Direct generation | Unit test execution | LeetCode, Codeforces, TACO |
| SWE (comparison) | Interactive | Test suite execution | SWE-Bench repository tasks |

**Sources:** [rllm/rewards/reward_fn.py:47-103](), [examples/geo3k/geo3k_workflow.py:1-72]()

## Mathematical Reasoning Domain

### Interaction Pattern

Mathematical reasoning follows a single-step or multi-step thought process that produces a final answer without environment interaction:

```mermaid
graph LR
    Problem["Problem<br/>(Text/Image)"] --> Agent["Agent<br/>(SimpleAgent or<br/>Workflow)"]
    Agent --> Reasoning["Reasoning Process<br/>(Optional thinking)"]
    Reasoning --> Answer["Final Answer<br/>(LaTeX/boxed)"]
    Answer --> Evaluation["Math Evaluation<br/>(ORM/Symbolic)"]
    Evaluation --> Reward["RewardOutput"]
    
    style Problem fill:#f9f9f9
    style Agent fill:#e1f5ff
    style Evaluation fill:#fff4e1
```

The agent generates a complete solution in one forward pass, with optional internal reasoning tokens enclosed in `` tags. The final answer must be formatted in `\boxed{}` notation or other structured formats.

**Sources:** [examples/geo3k/geo3k_workflow.py:20-71](), [rllm/system_prompts.py:1]()

### Dataset Format

Math datasets follow the standardized parquet schema with domain-specific fields:

```python
# Standard fields
{
    "data_source": str,        # e.g., "geo3k", "aime", "amc"
    "question": str,           # Problem statement
    "ground_truth": str,       # Expected answer
    "image": Image | None,     # Optional image for geometry/visual problems
    "idx": int                 # Unique identifier
}
```

The `question` field typically includes instruction following text that specifies output format requirements (e.g., "output the final answer within \\boxed{}").

**Sources:** [examples/geo3k/preprocess_geo3k.py:6-43](), [rllm/data/dataset.py]()

### Answer Extraction and Formats

Math problems support multiple answer formats that must be parsed differently:

```mermaid
graph TB
    Response["Model Response"] --> Extract["Answer Extraction"]
    Extract --> Format{Answer Type}
    
    Format -->|"Boxed Format"| Boxed["Extract from<br/>\\boxed{...}"]
    Format -->|"Tagged Format"| Tagged["Extract from<br/><answer>...</answer>"]
    Format -->|"Multiple Choice"| MC["Match to<br/>A/B/C/D/E"]
    
    Boxed --> Compare["Comparison Logic"]
    Tagged --> Compare
    MC --> Compare
    
    Compare --> Type{Value Type}
    Type -->|Numeric| Numeric["Numeric Comparison<br/>(with tolerance)"]
    Type -->|Symbolic| Symbolic["Sympy Verification<br/>(algebraic equivalence)"]
    Type -->|String| String["Normalized String<br/>Matching"]
    
    Numeric --> Result["Equivalence Result"]
    Symbolic --> Result
    String --> Result
    
    style Response fill:#f9f9f9
    style Compare fill:#e1f5ff
    style Result fill:#fff4e1
```

**Sources:** [rllm/rewards/math_reward.py](), [rllm/system_prompts.py:4-55]()

### Reward Evaluation

The `math_reward_fn` implements the `RewardFunction` protocol and delegates to `RewardMathFn`:

```mermaid
graph LR
    TaskInfo["task_info: dict"] --> RewardFn["math_reward_fn"]
    Action["action: str | Action"] --> RewardFn
    
    RewardFn --> Config["RewardConfig<br/>correct_reward: 1.0<br/>incorrect_reward: 0.0<br/>format_error_reward: 0.0"]
    Config --> MathFn["RewardMathFn"]
    
    MathFn --> Extract["Extract Answer<br/>(boxed, tagged, etc.)"]
    Extract --> Verify["ORM Verification<br/>(symbolic/numeric)"]
    Verify --> Output["RewardOutput<br/>(reward, metadata,<br/>is_correct)"]
    
    style RewardFn fill:#e1f5ff
    style MathFn fill:#fff4e1
```

The ORM (Output Response Model) system uses a verification prompt to check mathematical equivalence, handling cases like:
- Different forms of the same number (0.5 = 1/2 = 50%)
- Algebraically equivalent expressions (x² + 2x + 1 = (x+1)²)
- Solutions with different units or formats

**Sources:** [rllm/rewards/reward_fn.py:47-63](), [rllm/system_prompts.py:4-55]()

### Vision-Language Math Tasks

The Geo3K workflow demonstrates vision-language math reasoning:

```mermaid
graph TB
    Task["task: dict<br/>question: str<br/>image: PIL.Image"] --> Workflow["Geo3KWorkflow"]
    Workflow --> Encode{encode_as_base64}
    
    Encode -->|True| Base64["Base64 Encoding<br/>(OpenAI format)"]
    Encode -->|False| Native["Native Image Format<br/>(Qwen VL format)"]
    
    Base64 --> Messages["messages list<br/>with image_url"]
    Native --> Messages2["messages list<br/>with images field"]
    
    Messages --> Engine["RolloutEngine"]
    Messages2 --> Engine
    
    Engine --> Output["ModelOutput<br/>(content, reasoning)"]
    Output --> Reward["math_reward_fn"]
    Reward --> Step["Step with reward"]
    
    style Workflow fill:#e1f5ff
    style Engine fill:#ffe1e1
```

The workflow supports two image encoding strategies:
1. **Base64 encoding**: Compatible with OpenAI-style APIs
2. **Native format**: Direct PIL.Image objects for vision-language models like Qwen-VL

**Sources:** [examples/geo3k/geo3k_workflow.py:13-72](), [rllm/parser/chat_template_parser.py:420-429]()

### System Prompts

Math domain uses specialized system prompts to guide reasoning:

| Prompt Type | Purpose | Location |
|-------------|---------|----------|
| `DEEPSEEK_MATH_SYSTEM_PROMPT` | Step-by-step thinking with boxed answer | [rllm/system_prompts.py:1]() |
| `ORM_PROMPT` | Verification of answer equivalence | [rllm/system_prompts.py:4-55]() |
| `MATH_DIFFICULTY_PROMPT` | Problem difficulty classification | [rllm/system_prompts.py:59-288]() |

The ORM prompt is particularly important for handling mathematical equivalence checking, providing examples and guidelines for determining when two answers are mathematically identical despite different representations.

**Sources:** [rllm/system_prompts.py:1-288]()

## Code Generation Domain

### Interaction Pattern

Code generation follows a problem → solution → test execution flow:

```mermaid
graph LR
    Problem["Coding Problem<br/>(description, tests)"] --> Agent["Code Agent"]
    Agent --> Solution["Generated Code<br/>(function or<br/>stdin/stdout)"]
    Solution --> Extract["Extract Code<br/>(from markdown/XML)"]
    Extract --> Sandbox["Sandboxed Execution<br/>(firejail/docker)"]
    Sandbox --> Tests["Unit Test Evaluation"]
    Tests --> Result["Pass/Fail Result"]
    Result --> Reward["code_reward_fn"]
    
    style Agent fill:#e1f5ff
    style Sandbox fill:#ffe1e1
    style Reward fill:#fff4e1
```

Unlike SWE domain tasks which involve interactive code editing in repositories, code generation tasks are **stateless**: each problem is solved independently without persistent environment state.

**Sources:** [rllm/rewards/reward_fn.py:87-103](), [rllm/rewards/code_reward.py]()

### Dataset-Specific Test Runners

The code reward system supports multiple dataset formats, each with specialized test execution:

```mermaid
graph TB
    CodeReward["RewardCodeFn"] --> Route{data_source}
    
    Route -->|"taco/apps"| Taco["taco_run_test<br/>(call-based or stdin)"]
    Route -->|"livecode"| LCB["lcb_check_correctness<br/>(multiprocessing timeout)"]
    Route -->|"leetcode"| LC["leetcode_check_correctness<br/>(firejail sandbox)"]
    Route -->|"codeforces"| CF["codeforces_check_correctness"]
    Route -->|"humanevalplus"| HEP["humanevalplus_check_correctness"]
    
    Taco --> Sandbox["Sandboxed Execution"]
    LCB --> Sandbox
    LC --> Sandbox
    CF --> Sandbox
    HEP --> Sandbox
    
    Sandbox --> Security["Security Measures:<br/>- Resource limits<br/>- Timeout enforcement<br/>- File handle limits<br/>- Memory constraints"]
    Security --> Compare["Test Result Comparison:<br/>- Exact match<br/>- Float tolerance<br/>- Set equality<br/>- Line-by-line"]
    
    style CodeReward fill:#e1f5ff
    style Sandbox fill:#ffe1e1
    style Compare fill:#fff4e1
```

**Sources:** [rllm/rewards/code_utils/](), [rllm/rewards/code_reward.py]()

### Code Extraction

Generated code must be extracted from model output, which may include explanations:

```python
# Common extraction patterns:
# 1. Markdown code blocks
"""
```python
def solution():
    ...
```
"""

# 2. XML-style tags
"""
<code>
def solution():
    ...
</code>
"""

# 3. Function-based format (LeetCode style)
"""
class Solution:
    def twoSum(self, nums, target):
        ...
"""

# 4. stdin/stdout format (Codeforces style)
"""
n = int(input())
print(n * 2)
"""
```

The extraction logic handles multiple formats and removes extraneous text, focusing on executable code.

**Sources:** [rllm/rewards/code_utils/]()

### Sandboxed Execution

Code execution uses strict sandboxing to prevent malicious code:

| Security Feature | Implementation | Purpose |
|------------------|----------------|---------|
| Container isolation | `firejail` or `docker` | Process-level isolation |
| Memory limits | Resource constraints | Prevent memory exhaustion |
| CPU limits | Execution timeouts | Prevent infinite loops |
| File handle limits | `ulimit` settings | Prevent file descriptor exhaustion |
| Network isolation | Disabled network access | Prevent external communication |

The sandbox configuration varies by dataset but always enforces:
- **Timeout**: Typically 5-30 seconds per test case
- **Memory**: 512MB-2GB maximum
- **CPU**: Single core with time limits

**Sources:** [rllm/rewards/code_utils/]()

### Reward Configuration

The `code_reward_fn` uses binary rewards by default:

```python
# RewardConfig default values
correct_reward = 1.0          # All tests pass
incorrect_reward = 0.0        # Any test fails
format_error_reward = 0.0     # Code extraction/parsing error
```

The reward function returns `RewardOutput` with:
- `reward`: Float value (typically 0.0 or 1.0)
- `metadata`: Dict containing test results, error messages
- `is_correct`: Boolean flag for binary correctness

**Sources:** [rllm/rewards/reward_fn.py:87-103](), [rllm/rewards/reward_types.py]()

## Comparison: Code Generation vs SWE Domain

| Aspect | Code Generation | SWE Domain |
|--------|----------------|------------|
| Environment | None (stateless) | Docker container with git repo |
| Interaction | Single-turn | Multi-turn with commands |
| Commands | N/A | `file_editor`, `search`, `execute_bash` |
| Scaffolding | None | R2EGYM or SWEAGENT command files |
| Test Execution | Isolated unit tests | Full repository test suite |
| Session State | None | Persistent across steps |
| Typical Steps | 1 | 10-50+ |

Code generation is suitable for **algorithmic problems** where the solution is a standalone function or program. SWE domain is designed for **software engineering tasks** requiring code navigation, debugging, and iterative modification within a repository context.

**Sources:** [rllm/rewards/code_reward.py](), [rllm/agents/swe_agent.py]()

## Common Patterns Across Domains

### Single-Step Workflows

Both math and code domains typically use single-step workflows:

```mermaid
graph LR
    Start["Task"] --> Init["reset(task, uid)"]
    Init --> Messages["Construct messages"]
    Messages --> Rollout["rollout_engine.get_model_response()"]
    Rollout --> Parse["Parse output<br/>(extract answer/code)"]
    Parse --> Reward["reward_fn(task, action)"]
    Reward --> Step["Create Step with reward"]
    Step --> Episode["Return Episode"]
    
    style Init fill:#f9f9f9
    style Rollout fill:#e1f5ff
    style Reward fill:#fff4e1
```

The workflow completes in a single forward pass through the model, with no environment stepping or iteration.

**Sources:** [examples/geo3k/geo3k_workflow.py:20-71]()

### Rollout Engine Integration

Both domains interact with `RolloutEngine` implementations:

```python
# Common pattern
output: ModelOutput = await rollout_engine.get_model_response(
    messages,
    application_id=uid,
    **sampling_params
)

# ModelOutput fields used:
# - content: Main response text
# - reasoning: Optional thinking process
# - completion_ids: Token IDs for training
# - finish_reason: Termination status
```

The `ModelOutput` structure is consistent across domains, enabling the same training infrastructure to work for both math and code tasks.

**Sources:** [rllm/engine/rollout/rollout_engine.py:6-50](), [examples/geo3k/geo3k_workflow.py:51]()

### Training Configuration

Both domains use similar training configurations with domain-specific adjustments:

```yaml
# Common settings
data.max_prompt_length: 1024-4096      # Varies by task complexity
data.max_response_length: 1024-8192    # Math may use more for reasoning
actor_rollout_ref.rollout.temperature: 0.6-1.0
actor_rollout_ref.rollout.n: 1-8       # Number of samples per problem

# Domain-specific differences
# Math: May enable longer thinking with higher response length
# Code: May use lower temperature for more deterministic output
```

**Sources:** [examples/geo3k/train_geo3k.sh:1-57]()

## Implementation Examples

### Math Workflow (Geo3K)

The Geo3K workflow demonstrates vision-language math reasoning:

```python
class Geo3KWorkflow(Workflow):
    async def run(self, task: dict, uid: str, **kwargs) -> Episode:
        # 1. Setup
        self.reset(task, uid)
        question = task.get("question")
        image = task.get("image")
        
        # 2. Format messages (with image if present)
        if image:
            messages = [{"role": "user", "content": question, "images": [image]}]
        else:
            messages = [{"role": "user", "content": question}]
        
        # 3. Get model response
        output = await self.rollout_engine.get_model_response(messages, **kwargs)
        
        # 4. Evaluate answer
        reward_result = self.reward_fn(task, output.content)
        
        # 5. Create trajectory
        trajectory = self.agent.trajectory
        trajectory.steps.append(
            Step(
                chat_completions=messages + [{"role": "assistant", ...}],
                thought=output.reasoning,
                action=Action(output.content),
                reward=reward_result.reward,
                model_output=output,
            )
        )
        
        return self.create_episode()
```

**Sources:** [examples/geo3k/geo3k_workflow.py:13-72]()

### Training Entry Point

Training scripts follow a standard pattern:

```python
@hydra.main(config_path="...", config_name="agent_ppo_trainer")
def main(config):
    # 1. Load datasets
    train_dataset = DatasetRegistry.load_dataset("geo3k", "train")
    test_dataset = DatasetRegistry.load_dataset("geo3k", "test")
    
    # 2. Create trainer
    trainer = AgentTrainer(
        workflow_class=Geo3KWorkflow,
        workflow_args={"reward_function": math_reward_fn},
        config=config,
        train_dataset=train_dataset,
        val_dataset=test_dataset,
    )
    
    # 3. Train
    trainer.train()
```

This pattern works for both math and code domains by swapping the workflow class and reward function.

**Sources:** [examples/geo3k/train_geo3k.py:1-28](), [examples/ocr/train_ocr.py:1-28]()

### Dataset Preparation

Dataset preparation transforms raw data into the standardized format:

```python
def prepare_geo3k_data():
    # 1. Load from HuggingFace
    dataset = load_dataset("hiyouga/geometry3k")
    
    # 2. Transform to standard format
    def process_fn(example, idx):
        return {
            "idx": idx,
            "data_source": "geo3k",
            "question": example["problem"] + instruction,
            "ground_truth": example["answer"],
            "image": example["images"],
        }
    
    # 3. Register with DatasetRegistry
    train_dataset = DatasetRegistry.register_dataset(
        "geo3k", processed_train, "train"
    )
    
    return train_dataset
```

**Sources:** [examples/geo3k/preprocess_geo3k.py:6-43]()

## Key Classes and Interfaces

| Component | Location | Purpose |
|-----------|----------|---------|
| `math_reward_fn` | [rllm/rewards/reward_fn.py:47-63]() | Math evaluation wrapper |
| `code_reward_fn` | [rllm/rewards/reward_fn.py:87-103]() | Code evaluation wrapper |
| `RewardMathFn` | [rllm/rewards/math_reward.py]() | Math-specific reward logic |
| `RewardCodeFn` | [rllm/rewards/code_reward.py]() | Code-specific reward logic |
| `Geo3KWorkflow` | [examples/geo3k/geo3k_workflow.py:13-72]() | Vision-language math workflow |
| `DatasetRegistry` | [rllm/data/dataset.py]() | Dataset registration and loading |
| `RewardFunction` | [rllm/rewards/reward_fn.py:13-28]() | Protocol for reward functions |
| `ModelOutput` | [rllm/engine/rollout/rollout_engine.py:6-50]() | Standardized model response |

**Sources:** All files cited in table above

---

# Page: Classic RL Environments

# Classic RL Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)

</details>



## Purpose and Scope

This page documents simple, classic reinforcement learning environments used in RLLM for testing, demonstration, and validating the agent-environment interaction framework. These environments provide straightforward tasks with clear objectives, making them ideal for rapid prototyping and understanding the core mechanics of the system.

The primary classic RL environment in RLLM is **FrozenLake**, a grid-world navigation task. For more complex domain-specific environments, see [SWE Domain](#4.2), [Web Navigation Domain](#4.3), or [Math and Code Domains](#4.4). For the abstract base interfaces that all environments must implement, see [Agent and Environment Interfaces](#4.1).

---

## FrozenLake Environment Overview

FrozenLake is a grid-based navigation environment where an agent must reach a goal position while avoiding holes. The environment is based on Gymnasium's FrozenLake but has been adapted for use with language model agents through natural language observations.

### Environment Characteristics

```mermaid
graph TB
    subgraph "FrozenLake Task Structure"
        Task["Task Definition<br/>size, seed, p, is_slippery"]
        
        Task --> Init["FrozenLakeEnv.__init__<br/>generate_random_map()"]
        Init --> GridGen["Grid Generation<br/>Random S, G placement<br/>DFS validation"]
        
        GridGen --> Valid{"is_valid()<br/>Path exists?"}
        Valid -->|No| GridGen
        Valid -->|Yes| Grid["Valid Grid<br/>Start (S), Goal (G)<br/>Frozen (F), Hole (H)"]
    end
    
    subgraph "State Representation"
        Grid --> InternalState["Internal State<br/>self.s (position)<br/>self.desc (grid)"]
        InternalState --> Render["render('tiny_rgb_array')"]
        Render --> TextObs["Text Observation<br/>'P _ _ _\nO _ _ O\n...'"]
    end
    
    subgraph "Action Processing"
        Action["Action<br/>1: Left, 2: Down<br/>3: Right, 4: Up"]
        Action --> Map["action_map<br/>{1:0, 2:1, 3:2, 4:3}"]
        Map --> GymStep["GymFrozenLakeEnv.step()"]
        GymStep --> Slippery{"is_slippery?"}
        Slippery -->|Yes| Stochastic["Stochastic transition<br/>P(intended)=1/3 each"]
        Slippery -->|No| Deterministic["Deterministic<br/>move as intended"]
    end
    
    subgraph "Episode Termination"
        GymStep --> Check{"Position on G or H?"}
        Check -->|Goal G| Win["done=True<br/>reward=1"]
        Check -->|Hole H| Lose["done=True<br/>reward=0"]
        Check -->|Frozen F| Continue["done=False<br/>reward=0"]
    end
```

**Sources:** [rllm/environments/frozenlake/frozenlake.py:1-296]()

---

## Environment Implementation Details

### Grid Generation and Validation

The `FrozenLakeEnv` class extends Gymnasium's `FrozenLakeEnv` and implements RLLM's `BaseEnv` interface. The environment generates random valid maps using `generate_random_map()`:

```mermaid
graph LR
    subgraph "Map Generation Pipeline"
        Input["size, p, seed"] --> Random["np_random.choice<br/>['F', 'H'] with prob p"]
        Random --> PlaceStartGoal["Place S and G<br/>at random positions"]
        PlaceStartGoal --> DFS["is_valid()<br/>DFS check MAX_STEPS"]
        DFS -->|Invalid| Random
        DFS -->|Valid| Output["Valid map<br/>['SFFH...', ...]"]
    end
```

The validation uses depth-first search (DFS) to ensure a path exists from start to goal within `MAX_STEPS` (default: 5 steps). This prevents generating unsolvable tasks.

**Key Methods:**
- `generate_random_map(size, p, seed)` - [rllm/environments/frozenlake/frozenlake.py:48-84]() - Generates random valid map
- `is_valid(board, max_size)` - [rllm/environments/frozenlake/frozenlake.py:22-45]() - DFS validation ensuring reachability
- `from_dict(env_info)` - [rllm/environments/frozenlake/frozenlake.py:293-295]() - Factory method for environment creation

**Sources:** [rllm/environments/frozenlake/frozenlake.py:22-84](), [rllm/environments/frozenlake/frozenlake.py:164-203]()

---

### Action Space

FrozenLake uses a custom action space that differs from the standard Gymnasium implementation:

| Action Code | Direction | Gymnasium Equivalent |
|-------------|-----------|---------------------|
| 0 | Invalid/None | N/A |
| 1 | Left | 0 |
| 2 | Down | 1 |
| 3 | Right | 2 |
| 4 | Up | 3 |

The `action_map` dictionary at [rllm/environments/frozenlake/frozenlake.py:197-202]() translates custom actions to Gymnasium's action space. Invalid actions (action=0) return zero reward without terminating the episode.

**Sources:** [rllm/environments/frozenlake/frozenlake.py:105-111](), [rllm/environments/frozenlake/frozenlake.py:153-162](), [rllm/environments/frozenlake/frozenlake.py:197-202]()

---

### Observation Rendering

FrozenLake provides multiple rendering modes for different use cases:

```mermaid
graph TB
    RenderCall["render(mode)"] --> ModeSwitch{mode}
    
    ModeSwitch -->|"tiny_rgb_array"| TinyRGB["Text Grid<br/>'P _ _ _\nO _ _ O\n...'<br/>Default for LLM agents"]
    
    ModeSwitch -->|"state"| StateMode["Numpy Integer Array<br/>MAP_LOOKUP mapping<br/>P:0, F:1, H:2, G:3"]
    
    ModeSwitch -->|"list"| ListMode["List of Strings<br/>['P _ _ _', 'O _ _ O', ...]<br/>GRID_LOOKUP mapping"]
    
    ModeSwitch -->|"rgb_array"<br/>"ansi"| GymRender["GymFrozenLakeEnv.render()<br/>Gymnasium native rendering"]
    
    subgraph "Symbol Mappings"
        Lookup["GRID_LOOKUP<br/>0: ' P \t' (player)<br/>1: ' _ \t' (frozen)<br/>2: ' O \t' (hole)<br/>3: ' G \t' (goal)"]
    end
```

The `tiny_rgb_array` mode (default) produces tab-separated text grids that are easily parsed by language models. The environment updates the player position (`P`) on each step while preserving the underlying grid structure.

**Sources:** [rllm/environments/frozenlake/frozenlake.py:253-291](), [rllm/environments/frozenlake/frozenlake.py:136-151]()

---

### Step Function and Reward Logic

The `step()` method implements the core environment dynamics:

```mermaid
graph TB
    StepInput["step(action)"] --> CheckSuccess{"success()?<br/>Already at goal?"}
    CheckSuccess -->|Yes| ReturnEarly["return obs, 1, True<br/>action_is_effective=False"]
    
    CheckSuccess -->|No| ValidateAction{"action == INVALID_ACTION?"}
    ValidateAction -->|Yes| InvalidReturn["return obs, 0, False<br/>action_is_effective=False"]
    
    ValidateAction -->|No| RecordPos["prev_player_position = self.s"]
    RecordPos --> GymStep["GymFrozenLakeEnv.step()<br/>self.action_map[action]"]
    
    GymStep --> UpdatePos["new_player_position = self.s"]
    UpdatePos --> CheckTerm{"Position on G or H?"}
    
    CheckTerm -->|Goal G| RewardGoal["reward=1, done=True"]
    CheckTerm -->|Hole H| RewardHole["reward=0, done=True"]
    CheckTerm -->|Frozen F| RewardContinue["reward=0, done=False"]
    
    RewardGoal --> CheckEffective{"prev != new position?"}
    RewardHole --> CheckEffective
    RewardContinue --> CheckEffective
    
    CheckEffective --> Return["return obs, reward, done<br/>action_is_effective"]
```

The `action_is_effective` flag in the info dictionary indicates whether the action caused a position change, which is useful for detecting when the agent gets stuck or issues invalid actions.

**Sources:** [rllm/environments/frozenlake/frozenlake.py:227-251](), [rllm/environments/frozenlake/frozenlake.py:220-225](), [rllm/environments/frozenlake/frozenlake.py:216-218]()

---

## FrozenLakeAgent Implementation

The `FrozenLakeAgent` class demonstrates how to build a language model agent for a classic RL environment. It implements the `BaseAgent` interface with domain-specific prompting and response parsing.

### Agent Architecture

```mermaid
graph TB
    subgraph "Agent State"
        Trajectory["_trajectory: Trajectory<br/>List of Steps"]
        Messages["messages: list[dict]<br/>Chat completion history"]
        CurrentObs["current_observation: str<br/>Latest grid observation"]
        StepCount["step: int<br/>Current step number"]
    end
    
    subgraph "Core Methods"
        Reset["reset()<br/>Clear trajectory and messages<br/>Initialize with SYSTEM_PROMPT"]
        
        UpdateEnv["update_from_env()<br/>observation, reward, done, info"]
        UpdateEnv --> AddUserMsg["Append user message<br/>'Current Observation: ...'"]
        AddUserMsg --> CheckStuck["Check if position unchanged<br/>Add warning if stuck"]
        
        UpdateModel["update_from_model()<br/>response: str"]
        UpdateModel --> Parse["_parse_model_response()<br/>Extract action from ```code```"]
        Parse --> AddAssistantMsg["Append assistant message"]
        AddAssistantMsg --> RecordStep["Create Step object<br/>Add to trajectory"]
    end
    
    subgraph "Response Parsing"
        Parse --> Regex["re.findall(r'```(.*?)```')"]
        Regex --> ExtractLast["Get last match"]
        ExtractLast --> MapDirection["DIRECTION_MAP<br/>left:1, down:2, right:3, up:4"]
        MapDirection --> ValidAction["Valid action string"]
        MapDirection --> Invalid["INVALID_ACTION (0)"]
    end
    
    Reset --> Trajectory
    Reset --> Messages
    UpdateEnv --> Trajectory
    UpdateModel --> Trajectory
```

**Sources:** [rllm/agents/frozenlake_agent.py:13-236]()

---

### Prompting Strategy

FrozenLakeAgent uses two system prompt variants:

#### Basic System Prompt

The `SYSTEM_PROMPT` at [rllm/agents/frozenlake_agent.py:15-41]() provides:
- Task description and objective
- Symbol legend (frozen `_`, hole `O`, goal `G`, player `P`)
- Rules (avoid holes, tiles are slippery)
- Valid actions (Up, Down, Left, Right)
- Reward structure
- Format instructions (show thinking, action in code blocks)

#### Multi-Shot System Prompt

The `MULTI_SHOT_SYSTEM_PROMPT` at [rllm/agents/frozenlake_agent.py:43-123]() extends the basic prompt with 5 example interactions demonstrating:
- Basic navigation decisions
- Handling adjacent goals
- Avoiding holes
- Understanding goal overlap requirement
- Path planning around obstacles

**Usage:** The agent selects the prompt based on the `use_multistep_prompt` parameter.

**Sources:** [rllm/agents/frozenlake_agent.py:15-41](), [rllm/agents/frozenlake_agent.py:43-123](), [rllm/agents/frozenlake_agent.py:229-235]()

---

### Response Parsing and Action Extraction

The agent extracts actions from model responses using regex matching:

```mermaid
graph LR
    Response["Model Response<br/>'I should move right...<br/>Action: ```Right```'"]
    
    Response --> Regex["re.findall(r'```(.*?)```', response)<br/>Extract all code blocks"]
    
    Regex --> LastMatch["Get last match<br/>'Right'"]
    
    LastMatch --> Normalize["Convert to lowercase<br/>'right'"]
    
    Normalize --> Lookup["DIRECTION_MAP lookup"]
    
    Lookup -->|Found| ValidAction["action_str = '3'<br/>(for right)"]
    Lookup -->|Not found| CheckNumeric{"Is numeric<br/>and valid?"}
    
    CheckNumeric -->|Yes| NumericAction["action_str = str(int(value))"]
    CheckNumeric -->|No| InvalidAction["action_str = '0'<br/>INVALID_ACTION"]
    
    ValidAction --> Return["Return (thought, action_str)"]
    NumericAction --> Return
    InvalidAction --> Return
```

The parser extracts the last code block (triple backticks) from the response, allowing the model to show reasoning before the action. It handles both text directions ("left", "right") and numeric actions ("1", "2").

**Sources:** [rllm/agents/frozenlake_agent.py:186-207]()

---

### State Management and History Accumulation

The agent maintains conversation history through the `chat_completions` property:

| Configuration | Behavior | Use Case |
|---------------|----------|----------|
| `accumulate_history=True` | Returns full message history | Long context models, full state tracking |
| `accumulate_history=False` | Returns only system + latest user message | Limited context, stateless inference |
| `accumulate_thinking=True` | Includes `` tags in history | Training reasoning capabilities |
| `accumulate_thinking=False` | Strips thinking tags from history | Reduce token usage, focus on actions |

**Implementation:**
- [rllm/agents/frozenlake_agent.py:214-221]() - `chat_completions` property with conditional history
- [rllm/agents/frozenlake_agent.py:167-174]() - `update_from_model` with thinking tag removal

**Sources:** [rllm/agents/frozenlake_agent.py:125-135](), [rllm/agents/frozenlake_agent.py:167-184](), [rllm/agents/frozenlake_agent.py:214-221]()

---

### Detecting and Handling Stuck States

FrozenLakeAgent implements feedback for when the agent gets stuck:

```mermaid
graph TB
    UpdateEnv["update_from_env(observation, ...)"]
    
    UpdateEnv --> CheckSteps{"trajectory.steps exists<br/>AND has action?"}
    CheckSteps -->|No| AddBaseMsg["Add base user message"]
    
    CheckSteps -->|Yes| CompareObs{"last_step.observation<br/>== current_observation?"}
    
    CompareObs -->|Same| AddWarning["Append warning:<br/>'Your last response is invalid.<br/>Your position didn't change...'"]
    CompareObs -->|Different| AddBaseMsg
    
    AddWarning --> AddRemainingSteps
    AddBaseMsg --> AddRemainingSteps
    
    AddRemainingSteps["Add max_steps info:<br/>'Maximum number of steps<br/>remaining is N'"]
    
    AddRemainingSteps --> AppendMsg["Append to messages list"]
```

This feedback mechanism helps the agent recognize when:
- It outputs an invalid action format
- The environment is slippery and it didn't move as intended
- It needs to reconsider its strategy

**Sources:** [rllm/agents/frozenlake_agent.py:136-165]()

---

## Integration with Training System

Classic RL environments like FrozenLake integrate with RLLM's training infrastructure through the `AgentTrainer` interface:

```mermaid
graph TB
    subgraph "Training Setup"
        User["User Code"]
        User --> CreateTrainer["AgentTrainer(<br/>agent_class=FrozenLakeAgent,<br/>env_class=FrozenLakeEnv,<br/>config=config<br/>)"]
        
        CreateTrainer --> SelectBackend{"backend"}
        
        SelectBackend -->|"verl"| VerlPath["VERL Backend<br/>Distributed training"]
        SelectBackend -->|"tinker"| TinkerPath["Tinker Backend<br/>Local/service training"]
        SelectBackend -->|"fireworks"| FireworksPath["Fireworks Backend<br/>API-based (not supported<br/>for agent/env)"]
    end
    
    subgraph "Execution Engine Setup"
        VerlPath --> CreateEngine["AgentExecutionEngine(<br/>agent_class=FrozenLakeAgent,<br/>env_class=FrozenLakeEnv,<br/>agent_args={},<br/>env_args={}<br/>)"]
        
        TinkerPath --> CreateEngine
        
        CreateEngine --> CheckMultithread{"env_class.is_multithread_safe()"}
        CheckMultithread -->|False| Error["AssertionError:<br/>'Environment must be<br/>multithread safe'"]
        CheckMultithread -->|True| InitEngine["Initialize engine<br/>Create agent/env pools"]
    end
    
    subgraph "Trajectory Generation"
        InitEngine --> LoadTasks["Load tasks from dataset<br/>each task: {size, seed, p}"]
        LoadTasks --> CreateInstances["For each task:<br/>env = FrozenLakeEnv.from_dict(task)<br/>agent = FrozenLakeAgent(**agent_args)"]
        CreateInstances --> RunTrajectory["run_agent_trajectory_async()"]
        
        RunTrajectory --> Loop["Agent-Env Loop<br/>max_steps iterations"]
        Loop --> CollectRewards["Compute trajectory reward<br/>compute_mc_return()"]
    end
```

### Multithread Safety

FrozenLake implements the `is_multithread_safe()` method (inherited from `GymFrozenLakeEnv`) to support async execution. The environment maintains state through instance variables (`self.s`, `self.desc`) without shared global state, making it safe for concurrent use across multiple threads.

**Key Validation:** The `AgentExecutionEngine` checks multithread safety at [rllm/engine/agent_execution_engine.py:87-88]() and [rllm/engine/agent_execution_engine.py:508-509]().

**Sources:** [rllm/trainer/agent_trainer.py:19-91](), [rllm/engine/agent_execution_engine.py:26-128](), [rllm/engine/agent_execution_engine.py:87-88]()

---

## Task Configuration

FrozenLake tasks are configured through dictionary parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `size` | int | 8 | Grid dimensions (size × size) |
| `seed` | int | 42 | Random seed for reproducibility |
| `p` | float | 0.8 | Probability that a tile is frozen (vs hole) |
| `is_slippery` | bool | False | Whether transitions are stochastic |
| `max_steps` | int | 5 | Maximum steps before truncation |
| `desc` | list[str] | None | Optional pre-defined grid layout |

### Example Task Dictionary

```python
task = {
    "size": 5,
    "seed": 123,
    "p": 0.85,
    "is_slippery": False,
    "max_steps": 10
}

env = FrozenLakeEnv.from_dict(task)
```

The `from_dict()` factory method at [rllm/environments/frozenlake/frozenlake.py:293-295]() creates environment instances from task dictionaries, enabling dataset-driven training.

**Sources:** [rllm/environments/frozenlake/frozenlake.py:164-203](), [rllm/environments/frozenlake/frozenlake.py:293-295](), [rllm/environments/frozenlake/frozenlake.py:210-214]()

---

## Trajectory Processing

After generating trajectories, FrozenLake follows the standard RLLM trajectory processing pipeline:

```mermaid
graph LR
    subgraph "Generation Phase"
        Trajectory["Trajectory<br/>Steps with observations,<br/>actions, rewards"]
        Trajectory --> Aggregate["compute_trajectory_reward()<br/>Sum of step rewards"]
        Aggregate --> MCReturn["compute_mc_return()<br/>Discounted returns<br/>gamma=0.2 default"]
    end
    
    subgraph "Transformation Phase"
        MCReturn --> Mode{Return Mode}
        Mode -->|"Text"| TextMode["Return Trajectory object<br/>With mc_return per step"]
        Mode -->|"Token"| TokenMode["assemble_steps()<br/>prompt_tokens, response_tokens<br/>response_masks"]
        Mode -->|"Conversation"| ConvMode["Return chat_completions<br/>Message history"]
        Mode -->|"Step"| StepMode["Return steps list<br/>With mc_returns"]
    end
    
    subgraph "Training Data"
        TokenMode --> DataProto["DataProto<br/>input_ids, masks<br/>advantages, rewards"]
    end
```

**Key Methods:**
- `compute_trajectory_reward()` - [rllm/environments/env_utils.py]() (imported at line 17-18)
- `compute_mc_return()` - [rllm/environments/env_utils.py]() (imported at line 17-18)
- `assemble_steps()` - [rllm/engine/agent_execution_engine.py:431-492]()

The `gamma=0.2` discount factor (set at [rllm/engine/agent_execution_engine.py:35]()) is relatively low, encouraging the agent to prioritize immediate progress toward the goal rather than long-term planning.

**Sources:** [rllm/engine/agent_execution_engine.py:388-429](), [rllm/engine/agent_execution_engine.py:431-492]()

---

## Complete Usage Example

A complete training setup for FrozenLake:

```python
from rllm.trainer.agent_trainer import AgentTrainer
from rllm.agents.frozenlake_agent import FrozenLakeAgent
from rllm.environments.frozenlake.frozenlake import FrozenLakeEnv
from rllm.data import Dataset

# Create dataset with FrozenLake tasks
train_tasks = [
    {"size": 5, "seed": i, "p": 0.8} 
    for i in range(100)
]
train_dataset = Dataset.from_list(train_tasks)

# Initialize trainer
trainer = AgentTrainer(
    agent_class=FrozenLakeAgent,
    env_class=FrozenLakeEnv,
    agent_args={
        "use_multistep_prompt": True,
        "use_accumulate_thinking": True,
        "max_steps": 10
    },
    env_args={},
    config=config,  # Hydra config with model, PPO params
    train_dataset=train_dataset,
    backend="verl"
)

# Train
trainer.train()
```

**Sources:** [rllm/trainer/agent_trainer.py:9-178](), [rllm/agents/frozenlake_agent.py:125-135](), [rllm/environments/frozenlake/frozenlake.py:293-295]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/dataset_types.py](rllm/data/dataset_types.py)
- [rllm/rewards/__init__.py](rllm/rewards/__init__.py)
- [rllm/rewards/code_reward.py](rllm/rewards/code_reward.py)
- [rllm/rewards/math_reward.py](rllm/rewards/math_reward.py)
- [rllm/rewards/reward_types.py](rllm/rewards/reward_types.py)
- [scripts/data/code_dataset.py](scripts/data/code_dataset.py)

</details>



The reward system evaluates agent responses and assigns numerical rewards based on correctness across different problem domains. It provides the feedback signal for reinforcement learning training by determining which agent actions should be reinforced. The system supports evaluation for mathematical reasoning (page 5.3), code generation (page 5.2), and web-based tasks.

The reward system integrates with the training backends through the `RewardFunction` protocol (page 5.1) and uses domain-specific evaluation utilities. Dataset preparation is handled by preprocessing scripts that standardize problem formats and embed reward metadata (page 6.1).

## System Architecture

The reward system is organized around domain-specific reward functions that implement the `RewardFunction` protocol, consuming `task_info` dictionaries and agent responses to produce `RewardOutput` objects with reward values and metadata.

### Reward System Component Map

```mermaid
graph TB
    subgraph "Core Data Types [rllm/rewards/reward_types.py]"
        RewardConfig["RewardConfig<br/>correct_reward: 1.0<br/>incorrect_reward: 0.0<br/>format_error_reward: 0.0<br/>toolcall_bonus: 0.5"]
        RewardType["RewardType enum<br/>MATH | CODE | WEB | UNK"]
        RewardInput["RewardInput<br/>task_info: dict<br/>action: str"]
        RewardOutput["RewardOutput<br/>reward: float<br/>is_correct: bool<br/>metadata: dict"]
    end
    
    subgraph "Entry Points [rllm/rewards/__init__.py]"
        rllm_reward_fn_math["rllm_reward_fn_math()"]
        rllm_reward_fn_code["rllm_reward_fn_code()"]
    end
    
    subgraph "Domain Implementations"
        RewardMathFn["RewardMathFn<br/>[rllm/rewards/math_reward.py:18-95]"]
        RewardCodeFn["RewardCodeFn<br/>[rllm/rewards/code_reward.py:397-471]"]
    end
    
    subgraph "Evaluation Utilities"
        extract_answer["extract_answer()<br/>grade_answer_mathd()<br/>grade_answer_sympy()"]
        taco_run_test["taco_run_test()<br/>lcb_check_correctness_v2()<br/>leetcode_check_correctness()"]
        firejail["code_exec_firejail()<br/>reliability_guard()"]
    end
    
    RewardConfig --> RewardMathFn
    RewardConfig --> RewardCodeFn
    
    rllm_reward_fn_math --> RewardMathFn
    rllm_reward_fn_code --> RewardCodeFn
    
    RewardMathFn --> extract_answer
    RewardCodeFn --> taco_run_test
    taco_run_test --> firejail
    
    RewardMathFn --> RewardOutput
    RewardCodeFn --> RewardOutput
```

**Component Responsibilities:**

| Component | File | Role |
|-----------|------|------|
| `RewardConfig` | [rllm/rewards/reward_types.py:10-36]() | Configures reward values and evaluation options |
| `RewardType` | [rllm/rewards/reward_types.py:37-51]() | Enumerates problem domains |
| `RewardOutput` | [rllm/rewards/reward_types.py:77-90]() | Returns reward value with correctness and metadata |
| `RewardMathFn` | [rllm/rewards/math_reward.py:18-95]() | Evaluates mathematical solutions |
| `RewardCodeFn` | [rllm/rewards/code_reward.py:397-471]() | Executes and validates code solutions |
| `rllm_reward_fn_*` | [rllm/rewards/code_reward.py:473-520](), [rllm/rewards/math_reward.py:97-127]() | Public entry points for reward evaluation |

Sources: [rllm/rewards/reward_types.py:1-90](), [rllm/rewards/code_reward.py:1-520](), [rllm/rewards/math_reward.py:1-142](), [rllm/rewards/__init__.py:1-7]()

## Dataset-Reward Integration

Reward functions are invoked based on dataset metadata embedded during preprocessing. The data pipeline standardizes different dataset formats into a common structure that includes reward configuration.

### Dataset Preparation to Reward Evaluation Flow

```mermaid
graph LR
    subgraph "Dataset Preparation [scripts/data/code_dataset.py]"
        raw_data["Raw Dataset<br/>TACO, LeetCode, etc."]
        make_map_fn["make_map_fn(split)<br/>process_fn()"]
        parquet["Parquet Files<br/>train/*.parquet<br/>test/*.parquet"]
    end
    
    subgraph "Data Structure [rllm/data/dataset_types.py]"
        TrainDataset["TrainDataset.Code<br/>TACO, LIVECODEBENCH<br/>PRIMEINTELLECT, etc."]
        TestDataset["TestDataset.Code<br/>LIVECODEBENCH<br/>HUMANEVALPLUS"]
    end
    
    subgraph "Training Runtime"
        task_info["task_info dict<br/>data_source: 'taco'<br/>ground_truth: tests<br/>problem: question"]
        agent_response["agent response<br/>code solution"]
    end
    
    subgraph "Reward Evaluation"
        dataset_routing["Dataset routing<br/>based on data_source"]
        checker["Dataset-specific checker<br/>taco_run_test()<br/>lcb_check_correctness_v2()"]
        reward_output["RewardOutput<br/>reward + test details"]
    end
    
    raw_data --> make_map_fn
    make_map_fn --> parquet
    
    TrainDataset --> parquet
    TestDataset --> parquet
    
    parquet --> task_info
    task_info --> dataset_routing
    agent_response --> dataset_routing
    
    dataset_routing --> checker
    checker --> reward_output
```

**Dataset Standardization Format:**

The preprocessing scripts ([scripts/data/code_dataset.py:35-68]()) transform raw datasets into a standardized format:

```python
{
    "data_source": "taco",  # Dataset identifier for reward routing
    "prompt": [{"role": "user", "content": question}],
    "ability": "code",
    "reward_model": {
        "style": "rule",  # Rule-based evaluation
        "ground_truth": tests  # Serialized test cases
    },
    "extra_info": {
        "split": "train",
        "index": idx,
        "task": {
            "data_source": "taco",
            "question": question,
            "ground_truth": tests
        }
    }
}
```

The `data_source` field determines which checker function is invoked at reward evaluation time ([rllm/rewards/code_reward.py:442-462]()):

| Dataset | Checker Function | Test Format |
|---------|-----------------|-------------|
| `taco`, `apps`, `code_contests` | `taco_run_test()` or `lcb_check_correctness_v2()` | Input/output pairs |
| `leetcode` | `leetcode_check_correctness()` | Functional test code |
| `livecodebench`, `codeforces`, `primeintellect` | `lcb_check_correctness_v2()` | JSON test cases |
| `kodcode` | `kodcode_check_correctness()` | Unit test file |
| `humanevalplus` | `humanevalplus_check_correctness()` | Test function code |

Sources: [scripts/data/code_dataset.py:25-69](), [rllm/data/dataset_types.py:6-57](), [rllm/rewards/code_reward.py:442-462]()

## Training Pipeline Integration

Reward functions are invoked during trajectory generation within the training loop. The reward values become the training signal for policy optimization.

### Training Loop to Reward Function Flow

```mermaid
sequenceDiagram
    participant Backend as Training Backend<br/>(Verl/Tinker)
    participant ExecEngine as Execution Engine<br/>AgentExecutionEngine
    participant Agent as Agent/LLM
    participant Env as Environment
    participant RewardFn as Reward Function<br/>RewardCodeFn/RewardMathFn
    
    Backend->>ExecEngine: Generate trajectories
    
    loop For each task
        ExecEngine->>Env: reset()
        Env-->>ExecEngine: task_info dict
        
        loop Until done
            ExecEngine->>Agent: Get response
            Agent-->>ExecEngine: action (code/solution)
            ExecEngine->>Env: step(action)
            Env-->>ExecEngine: obs, done
        end
        
        ExecEngine->>RewardFn: __call__(task_info, action)
        
        alt Code Task
            RewardFn->>RewardFn: extract_code_from_model()
            RewardFn->>RewardFn: Route to dataset checker
            RewardFn->>RewardFn: Execute code in sandbox
            RewardFn->>RewardFn: Compare outputs
        else Math Task
            RewardFn->>RewardFn: extract_answer()
            RewardFn->>RewardFn: grade_answer_mathd()
            RewardFn->>RewardFn: grade_answer_sympy()
        end
        
        RewardFn-->>ExecEngine: RewardOutput
        ExecEngine-->>Backend: Trajectory with rewards
    end
    
    Backend->>Backend: Compute advantages
    Backend->>Backend: Update policy (PPO/GRPO)
```

**Key Integration Points:**

1. **Task Info Construction**: The execution engine extracts `task_info` from the environment or workflow state, containing `data_source`, `ground_truth`, and `problem` fields.

2. **Action Capture**: Agent responses (code solutions, mathematical answers) are passed as the `action` parameter to reward functions.

3. **Reward Assignment**: The returned `RewardOutput.reward` value is attached to the trajectory and used in advantage computation (page 8.2).

4. **Metadata Logging**: The `RewardOutput.metadata` field contains detailed test results and execution information for analysis and debugging.

Sources: [rllm/rewards/code_reward.py:408-471](), [rllm/rewards/math_reward.py:29-95]()

## Reward Evaluation Process

Both code and math reward functions follow a similar evaluation pattern with domain-specific validation logic.

### Common Evaluation Pattern

```mermaid
graph TB
    subgraph "Input Processing"
        task_info["task_info dict<br/>data_source<br/>ground_truth<br/>problem"]
        action["action: str<br/>Agent response"]
    end
    
    subgraph "Response Parsing"
        extract["Domain-specific extraction"]
        code_extract["extract_code_from_model()<br/>[code_reward.py:28-42]"]
        math_extract["extract_answer()<br/>[math_utils/utils.py]"]
        
        extract --> code_extract
        extract --> math_extract
    end
    
    subgraph "Validation"
        validate["Domain-specific validation"]
        code_validate["Execute code<br/>Compare outputs<br/>Return test results"]
        math_validate["grade_answer_mathd()<br/>grade_answer_sympy()<br/>Check equivalence"]
        
        validate --> code_validate
        validate --> math_validate
    end
    
    subgraph "Reward Assignment"
        check_correct{"is_correct?"}
        correct_reward["RewardConfig.correct_reward<br/>Default: 1.0"]
        incorrect_reward["RewardConfig.incorrect_reward<br/>Default: 0.0"]
        format_error["RewardConfig.format_error_reward<br/>Default: 0.0"]
    end
    
    subgraph "Output"
        reward_output["RewardOutput<br/>reward: float<br/>is_correct: bool<br/>metadata: dict"]
    end
    
    task_info --> extract
    action --> extract
    
    code_extract --> code_validate
    math_extract --> math_validate
    
    code_validate --> check_correct
    math_validate --> check_correct
    
    check_correct -->|True| correct_reward
    check_correct -->|False| incorrect_reward
    extract -->|Parse error| format_error
    
    correct_reward --> reward_output
    incorrect_reward --> reward_output
    format_error --> reward_output
```

**Code Evaluation Steps** (details in page 5.2):

1. **Code Extraction**: Parse markdown code blocks using regex ([rllm/rewards/code_reward.py:28-42]())
2. **Dataset Routing**: Route to appropriate checker based on `data_source` ([rllm/rewards/code_reward.py:442-462]())
3. **Execution**: Run code against test cases in sandboxed environment
4. **Comparison**: Validate outputs against expected results
5. **Result**: Return pass/fail with detailed test metadata

**Math Evaluation Steps** (details in page 5.3):

1. **Answer Extraction**: Parse `\boxed{}` LaTeX format ([rllm/rewards/math_reward.py:57]())
2. **Ground Truth Processing**: Handle multiple acceptable answers ([rllm/rewards/math_reward.py:66-79]())
3. **Comparison**: Use heuristic and symbolic methods ([rllm/rewards/math_reward.py:86]())
4. **Result**: Return correctness with optional tool call bonus

Sources: [rllm/rewards/code_reward.py:397-471](), [rllm/rewards/math_reward.py:18-95](), [rllm/rewards/reward_types.py:10-90]()

## Configuration and Customization

Reward behavior is controlled through the `RewardConfig` dataclass, which provides parameters for reward values, error handling, and evaluation options.

### RewardConfig Parameters

The `RewardConfig` class ([rllm/rewards/reward_types.py:10-36]()) centralizes reward configuration:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `correct_reward` | float | 1.0 | Reward for correct solutions |
| `incorrect_reward` | float | 0.0 | Reward for incorrect solutions |
| `format_error_reward` | float | 0.0 | Penalty for format errors (unparseable responses) |
| `unk_error_reward` | float | 0.0 | Penalty for unknown errors |
| `apply_format_reward` | bool | False | Whether to apply format penalties |
| `toolcall_bonus` | float | 0.5 | Bonus reward for successful tool usage |
| `math_reward_weight` | float | 1.0 | Weight multiplier for math rewards |
| `code_reward_weight` | float | 1.0 | Weight multiplier for code rewards |
| `cot_reward_weight` | float | 0.0 | Weight for chain-of-thought rewards |
| `use_math_orm` | bool | False | Enable LLM-based math verification |
| `use_together_code_interpreter` | bool | False | Use Together API for code execution |

### RewardOutput Structure

The `RewardOutput` dataclass ([rllm/rewards/reward_types.py:77-90]()) provides evaluation results:

- `reward`: Numerical reward value (typically 0.0 or 1.0)
- `is_correct`: Boolean correctness flag
- `metadata`: Dictionary with domain-specific details
  - Code: `all_passed`, `test_results`, `total_tests`, `passed_tests`, `error`, `output`
  - Math: Answer extraction details, comparison method used

### Entry Point Functions

Public entry points provide simplified access to reward evaluation:

**`rllm_reward_fn_code()`** ([rllm/rewards/code_reward.py:473-520]()):
```python
def rllm_reward_fn_code(
    data_source: str,          # Dataset identifier (taco, leetcode, etc.)
    llm_solution: str,          # Agent's code solution
    ground_truth: dict,         # Test cases
    **kwargs
) -> RewardOutput
```

**`rllm_reward_fn_math()`** ([rllm/rewards/math_reward.py:97-127]()):
```python
def rllm_reward_fn_math(
    data_source: str,                  # Dataset identifier
    llm_solution: str,                 # Agent's solution
    ground_truth: str | list[str],     # Acceptable answers
    extra_info: dict = None,           # Additional task info
    **kwargs
) -> RewardOutput
```

These functions instantiate the appropriate reward class with a default `RewardConfig` and evaluate the solution.

Sources: [rllm/rewards/reward_types.py:10-90](), [rllm/rewards/code_reward.py:473-520](), [rllm/rewards/math_reward.py:97-127]()

## Error Handling and Robustness

The reward system implements comprehensive error handling across multiple levels:

### Code Execution Safety
- **Sandboxing**: `reliability_guard()` disables system calls, file operations, and network access
- **Resource Limits**: Memory and CPU time constraints per execution
- **Timeout Management**: Per-test and global timeouts with process termination
- **Multiprocess Isolation**: Separate processes for code execution to prevent interference

### Evaluation Robustness
- **Multiple Test Selection**: Prioritizes longer/complex test cases when limiting test count
- **Fallback Mechanisms**: Multiple comparison methods for output validation
- **Format Error Recovery**: Graceful handling of malformed responses
- **Alternative Execution Paths**: Multiple code execution strategies per dataset

Sources: [rllm/rewards/code_utils/taco.py:635-713](), [rllm/rewards/code_utils/livecodebench.py:461-539](), [rllm/rewards/code_reward.py:73-148]()

---

# Page: Reward Function Architecture

# Reward Function Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/dataset_types.py](rllm/data/dataset_types.py)
- [rllm/rewards/__init__.py](rllm/rewards/__init__.py)
- [rllm/rewards/code_reward.py](rllm/rewards/code_reward.py)
- [rllm/rewards/math_reward.py](rllm/rewards/math_reward.py)
- [rllm/rewards/reward_types.py](rllm/rewards/reward_types.py)
- [scripts/data/code_dataset.py](scripts/data/code_dataset.py)

</details>



This page documents the core reward function architecture in rLLM, including the `RewardFunction` protocol, `RewardOutput` data structure, configuration system, and how reward functions integrate with the training pipeline. For specific evaluation implementations, see [Code Evaluation](#5.2) and [Math Evaluation](#5.3).

---

## Overview

The reward function architecture provides a unified abstraction layer for evaluating agent actions across different task domains. All reward functions implement the same protocol interface, allowing the training system to remain agnostic to domain-specific evaluation logic while supporting diverse reward computation strategies.

The architecture consists of three core components:

1. **RewardFunction Protocol** - Abstract interface that all reward functions implement
2. **RewardOutput Structure** - Standardized return format containing reward value and metadata
3. **RewardConfig** - Configurable parameters for reward computation

**Sources:** [rllm/rewards/reward_types.py](), [rllm/rewards/reward_fn.py]()

---

## The RewardFunction Protocol

The `RewardFunction` protocol defines the interface that all reward functions must implement. It is a runtime-checkable protocol using Python's `typing.Protocol`.

### Protocol Definition

```python
@runtime_checkable
class RewardFunction(Protocol):
    def __call__(self, task_info: dict, action: str) -> RewardOutput:
        """
        Calculate the reward for an agent's action.
        
        Args:
            task_info: The task dictionary containing question, answer, and other metadata
            action: The agent's response/solution
            
        Returns:
            RewardOutput: The calculated reward value, either as a float or RewardOutput object
        """
        ...
```

The protocol requires a callable that accepts:
- `task_info` (dict): Task metadata including problem statement, ground truth, data source, etc.
- `action` (str): The agent's generated response or solution

And returns a `RewardOutput` object containing the computed reward and additional metadata.

### Design Rationale

The protocol-based design provides several benefits:

| Benefit | Description |
|---------|-------------|
| **Abstraction** | Training code doesn't need to know domain-specific evaluation details |
| **Composability** | Easy to swap reward functions without modifying training logic |
| **Extensibility** | New reward functions can be added by implementing the protocol |
| **Type Safety** | Runtime checking ensures implementations conform to the interface |

**Sources:** [rllm/rewards/reward_fn.py:13-28]()

---

## RewardOutput Structure

The `RewardOutput` dataclass is the standardized return format for all reward functions. It encapsulates the computed reward value along with metadata for debugging and analysis.

### Structure Definition

```python
@dataclass(slots=True, kw_only=True)
class RewardOutput:
    reward: float                          # The computed reward value
    metadata: dict = field(default_factory=dict)  # Additional evaluation details
    is_correct: bool | None = None         # Binary correctness flag
```

### Field Descriptions

| Field | Type | Purpose |
|-------|------|---------|
| `reward` | `float` | The numerical reward value used for policy optimization |
| `metadata` | `dict` | Domain-specific evaluation details (test results, error messages, etc.) |
| `is_correct` | `bool \| None` | Binary correctness indicator for filtering and metrics |

### Metadata Contents

The `metadata` field contains domain-specific evaluation details:

**Code Evaluation:**
```python
{
    "all_passed": bool,
    "test_results": [{"input": str, "expected": str, "passed": bool}],
    "total_tests": int,
    "passed_tests": int
}
```

**Math Evaluation:**
```python
{
    "model_answer": str,
    "ground_truth": str,
    "comparison_method": str
}
```

**Sources:** [rllm/rewards/reward_types.py:77-89]()

---

## RewardConfig System

The `RewardConfig` dataclass centralizes all configurable reward parameters, providing consistent reward scaling across domains.

### Configuration Parameters

```python
@dataclass
class RewardConfig:
    # Format control
    apply_format_reward: bool = False
    
    # Domain weights
    math_reward_weight: float = 1.0
    code_reward_weight: float = 1.0
    cot_reward_weight: float = 0.0
    
    # Reward values
    correct_reward: float = 1.0
    incorrect_reward: float = 0.0
    format_error_reward: float = 0.0
    unk_error_reward: float = 0.0
    
    # Bonuses
    toolcall_bonus: float = 0.5
    
    # Execution settings
    use_math_orm: bool = False
    use_together_code_interpreter: bool = False
```

### Reward Value Semantics

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `correct_reward` | 1.0 | Reward for correct solutions |
| `incorrect_reward` | 0.0 | Reward for incorrect solutions |
| `format_error_reward` | 0.0 | Penalty for malformed outputs (missing delimiters, invalid code blocks) |
| `unk_error_reward` | 0.0 | Penalty for unknown evaluation errors |
| `toolcall_bonus` | 0.5 | Bonus reward for using tool calls in reasoning |

### Format Reward Application

When `apply_format_reward=True`, the reward function returns `format_error_reward` if the model's output doesn't follow the expected format (e.g., missing `` delimiters or `\boxed{}` tags). This encourages the model to learn proper output formatting.

**Sources:** [rllm/rewards/reward_types.py:10-35]()

---

## Reward Function Implementations

The system provides several built-in reward function implementations for different task types.

### Built-in Implementations

```mermaid
graph TB
    RewardFunction["RewardFunction Protocol<br/>(Abstract Interface)"]
    
    Math["RewardMathFn<br/>math_reward_fn()"]
    Code["RewardCodeFn<br/>code_reward_fn()"]
    Search["RewardSearchFn<br/>search_reward_fn()"]
    F1["f1_reward_fn()"]
    Zero["zero_reward()"]
    
    RewardFunction --> Math
    RewardFunction --> Code
    RewardFunction --> Search
    RewardFunction --> F1
    RewardFunction --> Zero
    
    Math --> SymbolicVerif["Symbolic Verification<br/>grade_answer_sympy()"]
    Math --> NumericComp["Numeric Comparison<br/>grade_answer_mathd()"]
    
    Code --> UnitTests["Unit Test Execution<br/>Sandboxed Runners"]
    
    Search --> TokenOverlap["Token Overlap<br/>F1 Score"]
```

### Implementation Overview

| Function | Domain | Evaluation Method | Class/Module |
|----------|--------|-------------------|--------------|
| `math_reward_fn` | Mathematics | Symbolic/numeric answer verification | `RewardMathFn` [rllm/rewards/math_reward.py]() |
| `code_reward_fn` | Code Generation | Unit test execution in sandbox | `RewardCodeFn` [rllm/rewards/code_reward.py]() |
| `search_reward_fn` | Information Retrieval | Relevance scoring | `RewardSearchFn` [rllm/rewards/search_reward.py]() |
| `f1_reward_fn` | Text Matching | F1 score on token overlap | Standalone function [rllm/rewards/reward_fn.py:105-176]() |
| `zero_reward` | Placeholder | Always returns 0.0 | Standalone function [rllm/rewards/reward_fn.py:32-44]() |

### Function Factory Pattern

Each implementation follows a two-layer pattern:

1. **Class Layer**: Implements the full `RewardFunction` protocol with configurable behavior
2. **Function Layer**: Convenience wrapper that instantiates the class with default config

Example structure:
```python
# Class implementation
class RewardMathFn:
    def __init__(self, config: RewardConfig):
        self.config = config
    
    def __call__(self, task_info: dict, action: str) -> RewardOutput:
        # Implementation...
        pass

# Function wrapper
def math_reward_fn(task_info: dict, action: str) -> RewardOutput:
    reward_config = RewardConfig()
    reward_fn = RewardMathFn(reward_config)
    return reward_fn(task_info, action)
```

**Sources:** [rllm/rewards/reward_fn.py:1-176](), [rllm/rewards/math_reward.py:1-142](), [rllm/rewards/code_reward.py:1-520]()

---

## Reward Computation Data Flow

### Task to Reward Pipeline

```mermaid
flowchart TD
    Task["Task Dict<br/>{data_source, problem,<br/>ground_truth, ...}"]
    Agent["Agent/Workflow<br/>Execution"]
    Action["Action/Response<br/>(string)"]
    RewardFn["RewardFunction<br/>__call__(task_info, action)"]
    
    Extract["Extract Relevant Info<br/>from Task"]
    Validate["Validate Format<br/>(delimiters, tags)"]
    Evaluate["Domain-Specific<br/>Evaluation"]
    Compute["Compute Reward<br/>Apply Config"]
    
    Output["RewardOutput<br/>{reward, metadata,<br/>is_correct}"]
    Step["Trajectory Step<br/>Step.reward"]
    
    Task --> Agent
    Agent --> Action
    
    Task --> Extract
    Action --> RewardFn
    Extract --> RewardFn
    
    RewardFn --> Validate
    Validate -->|Valid| Evaluate
    Validate -->|Invalid| FormatError["Return<br/>format_error_reward"]
    
    Evaluate -->|Success| Compute
    Evaluate -->|Error| ErrorReward["Return<br/>unk_error_reward"]
    
    Compute --> Output
    FormatError --> Output
    ErrorReward --> Output
    
    Output --> Step
```

### Step-by-Step Process

1. **Task Extraction**: Reward function extracts relevant information from `task_info`:
   - Problem statement
   - Ground truth answer(s)
   - Data source (for dataset-specific handling)
   - Additional metadata (test cases, problem type, etc.)

2. **Action Processing**: The agent's generated `action` string is processed:
   - Extract answer from delimiters (``, `\boxed{}`)
   - Parse code from markdown blocks
   - Handle format validation

3. **Evaluation**: Domain-specific evaluation logic:
   - Math: Symbolic/numeric comparison with ground truth
   - Code: Execute unit tests in sandboxed environment
   - Text: Token overlap and F1 scoring

4. **Reward Computation**: Apply `RewardConfig` parameters:
   - Map correctness to reward value
   - Add bonuses (e.g., tool use)
   - Apply penalties (format errors)

5. **Output Construction**: Create `RewardOutput` with:
   - Final reward value
   - Evaluation metadata
   - Correctness flag

**Sources:** [rllm/rewards/reward_fn.py](), [rllm/rewards/math_reward.py:29-94](), [rllm/rewards/code_reward.py:408-471]()

---

## Integration with Training

### Usage in Workflows

Reward functions are typically passed to workflow classes and called after each agent action.

```mermaid
graph TB
    subgraph "Workflow Class"
        Workflow["Workflow<br/>(e.g., Geo3KWorkflow)"]
        Init["__init__()<br/>reward_function parameter"]
        Run["async run(task, uid)"]
        GetResponse["rollout_engine.get_model_response()"]
        CallReward["reward_fn(task, action)"]
        BuildStep["Step(action, reward, ...)"]
    end
    
    subgraph "External Components"
        RolloutEngine["RolloutEngine"]
        RewardFn["RewardFunction Implementation"]
        Trajectory["Trajectory<br/>List of Steps"]
    end
    
    Init --> Workflow
    RewardFn --> Init
    
    Run --> GetResponse
    GetResponse --> RolloutEngine
    RolloutEngine --> ModelOutput["ModelOutput"]
    
    ModelOutput --> CallReward
    RewardFn --> CallReward
    CallReward --> RewardOutput["RewardOutput"]
    
    RewardOutput --> BuildStep
    BuildStep --> Trajectory
```

### Example: Geo3K Workflow

The `Geo3KWorkflow` demonstrates typical reward function integration:

```python
class Geo3KWorkflow(Workflow):
    def __init__(self, rollout_engine: RolloutEngine, 
                 reward_function: RewardFunction = None, **kwargs):
        super().__init__(rollout_engine, **kwargs)
        self.reward_fn: RewardFunction = reward_function or math_reward_fn
    
    async def run(self, task: dict, uid: str, **kwargs) -> Episode:
        # Get model response
        output: ModelOutput = await self.rollout_engine.get_model_response(
            messages, application_id=uid, **kwargs
        )
        
        # Compute reward
        action = Action(output.content)
        reward_result = self.reward_fn(task, action)
        
        # Build trajectory step
        trajectory.steps.append(
            Step(
                action=action,
                reward=reward_result.reward,
                model_output=output,
                ...
            )
        )
```

**Sources:** [examples/geo3k/geo3k_workflow.py:1-72]()

---

## Task Info Structure

The `task_info` dictionary passed to reward functions follows a standardized structure:

### Standard Fields

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `data_source` | `str` | Dataset name (e.g., "taco", "aime", "webarena") | Yes |
| `problem` | `str` | Problem statement or question | Yes |
| `ground_truth` | `Any` | Expected answer(s) or test cases | Yes |
| `problem_type` | `RewardType` | Enum: MATH, CODE, WEB, UNK | No |
| `has_toolcall` | `bool` | Whether solution used tool calls | No |

### Domain-Specific Fields

**Math Problems:**
```python
task_info = {
    "data_source": "aime",
    "problem": "Find the value of x...",
    "ground_truth": ["42", "42.0"],  # Multiple valid answers
    "has_toolcall": True  # Bonus if sympy was used
}
```

**Code Problems:**
```python
task_info = {
    "data_source": "leetcode",
    "problem": "Implement two_sum...",
    "ground_truth": {
        "functional": "assert two_sum([2,7], 9) == [0,1]"
    }  # Test code
}
```

**Sources:** [rllm/data/dataset_types.py:60-67](), [scripts/data/code_dataset.py:35-68]()

---

## Reward Function Selection

### By Dataset Type

The system uses the `data_source` field in `task_info` to determine which reward function to use:

```mermaid
graph TD
    TaskInfo["task_info<br/>{data_source: str}"]
    
    Router{data_source<br/>value?}
    
    MathDatasets["Math Datasets<br/>aime, amc, gsm8k,<br/>math, olympiad"]
    CodeDatasets["Code Datasets<br/>taco, leetcode,<br/>livecodebench, apps"]
    WebDatasets["Web Datasets<br/>webarena, gaia"]
    
    MathReward["math_reward_fn"]
    CodeReward["code_reward_fn"]
    WebReward["task-specific<br/>reward_fn"]
    
    TaskInfo --> Router
    Router --> MathDatasets
    Router --> CodeDatasets
    Router --> WebDatasets
    
    MathDatasets --> MathReward
    CodeDatasets --> CodeReward
    WebDatasets --> WebReward
```

### Manual Specification

Workflows can also explicitly specify the reward function:

```python
# Default math reward
trainer = AgentTrainer(
    workflow_class=Geo3KWorkflow,
    workflow_args={
        "reward_function": math_reward_fn,
    },
    ...
)

# Custom F1 reward for OCR task
trainer = AgentTrainer(
    workflow_class=Geo3KWorkflow,
    workflow_args={
        "reward_function": f1_reward_fn,
    },
    ...
)
```

**Sources:** [examples/geo3k/train_geo3k.py:1-27](), [examples/ocr/train_ocr.py:1-27]()

---

## Reward Types Enumeration

The `RewardType` enum categorizes different problem domains:

```python
class RewardType(Enum):
    MATH = "MATH"
    CODE = "CODE"
    WEB = "WEB"
    UNK = "UNK"
```

This enum is used for:
- Type hints in reward function implementations
- Dataset categorization in preprocessing
- Metadata tracking in trajectories

**Sources:** [rllm/rewards/reward_types.py:37-50]()

---

## Error Handling

Reward functions handle various error conditions gracefully:

### Error Categories

| Error Type | Scenario | Reward Value | Example |
|------------|----------|--------------|---------|
| Format Error | Missing delimiters, invalid code blocks | `format_error_reward` (0.0) | No `\boxed{}` in math answer |
| Execution Error | Code crashes, timeout | `incorrect_reward` (0.0) | Infinite loop in code |
| Unknown Error | Unexpected evaluation failure | `unk_error_reward` (0.0) | Missing ground truth |

### Format Validation

Math reward function example:
```python
# Extract answer from response
if THOUGHT_DELIMITER_END in model_response:
    model_solution = model_response.split(THOUGHT_DELIMITER_END)[1]
else:
    if self.config.apply_format_reward:
        return RewardOutput(
            reward=self.config.format_error_reward, 
            is_correct=False
        )
    model_solution = model_response

model_answer = extract_answer(model_solution)  # Extract from \boxed{}
if model_answer is None:
    return RewardOutput(
        reward=self.config.format_error_reward, 
        is_correct=False
    )
```

Code reward function example:
```python
model_code = extract_code_from_model(model_response)
if model_code is None:
    return RewardOutput(
        reward=self.config.format_error_reward,
        is_correct=False,
        metadata={"error": "No code found in model response"}
    )
```

**Sources:** [rllm/rewards/math_reward.py:44-59](), [rllm/rewards/code_reward.py:429-432]()

---

## Metadata Usage

The `metadata` field in `RewardOutput` serves multiple purposes downstream:

### Logging and Debugging

Training systems log metadata for analysis:
```python
{
    "reward": 0.0,
    "is_correct": False,
    "metadata": {
        "error": "No code found in model response",
        "all_passed": False,
        "test_results": [...]
    }
}
```

### Filtering and Rejection Sampling

Metadata enables sophisticated data filtering:
- Keep only trajectories where `is_correct=True`
- Filter by specific test pass rates
- Reject trajectories with format errors

### Metric Computation

Evaluation metrics are computed from accumulated metadata:
- Pass@k: Proportion of trajectories with `is_correct=True`
- Average test pass rate: Mean of `metadata["passed_tests"] / metadata["total_tests"]`
- Format error rate: Proportion with format error messages

**Sources:** [rllm/rewards/code_reward.py:126-148](), [rllm/rewards/math_reward.py:29-94]()

---

## Summary

The reward function architecture provides a clean abstraction layer that:

1. **Unifies diverse evaluation methods** through the `RewardFunction` protocol
2. **Standardizes output format** with `RewardOutput` structure
3. **Centralizes configuration** via `RewardConfig` dataclass
4. **Enables extensibility** by allowing custom reward functions
5. **Integrates seamlessly** with workflows and training pipelines

For details on specific evaluation implementations:
- Code evaluation: see [Code Evaluation](#5.2)
- Math evaluation: see [Math Evaluation](#5.3)
- System prompts: see [System Prompts](#5.4)

**Sources:** [rllm/rewards/reward_fn.py](), [rllm/rewards/reward_types.py](), [rllm/rewards/code_reward.py](), [rllm/rewards/math_reward.py]()

---

# Page: Code Evaluation

# Code Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/dataset_types.py](rllm/data/dataset_types.py)
- [rllm/data/preprocess/code/leetcode.ipynb](rllm/data/preprocess/code/leetcode.ipynb)
- [rllm/rewards/__init__.py](rllm/rewards/__init__.py)
- [rllm/rewards/code_reward.py](rllm/rewards/code_reward.py)
- [rllm/rewards/code_utils/codeforces.py](rllm/rewards/code_utils/codeforces.py)
- [rllm/rewards/code_utils/firejail_exec.py](rllm/rewards/code_utils/firejail_exec.py)
- [rllm/rewards/code_utils/livecodebench.py](rllm/rewards/code_utils/livecodebench.py)
- [rllm/rewards/code_utils/taco.py](rllm/rewards/code_utils/taco.py)
- [rllm/rewards/code_utils/utils.py](rllm/rewards/code_utils/utils.py)
- [rllm/rewards/math_reward.py](rllm/rewards/math_reward.py)
- [rllm/rewards/reward_types.py](rllm/rewards/reward_types.py)
- [scripts/data/code_dataset.py](scripts/data/code_dataset.py)
- [tests/rewards/test_code_reward.py](tests/rewards/test_code_reward.py)
- [tests/rewards/test_math_reward.py](tests/rewards/test_math_reward.py)

</details>



This page documents the code evaluation subsystem in RLLM that executes generated code against unit tests to compute rewards. The system supports multiple coding platforms (TACO, LiveCodeBench, LeetCode, CodeForces, HumanEval+, KodCode) with sandboxed execution to safely run untrusted code.

For the overall reward system architecture and dispatch logic, see page 5.1. For math problem evaluation, see page 5.3.

## Overview

The code evaluation pipeline consists of five stages:

1. **Code Extraction**: Parse LLM response to extract code blocks from markdown/XML using `extract_code_from_model`
2. **Test Format Routing**: Select appropriate test runner based on `task_info["data_source"]` field
3. **Sandboxed Execution**: Run code with resource limits using firejail, multiprocessing, or subprocess
4. **Output Comparison**: Compare actual vs expected outputs using multi-strategy comparison logic
5. **Reward Computation**: Return `RewardOutput` with binary reward (1.0 if all tests pass, 0.0 otherwise)

The entry point is `RewardCodeFn.__call__` which implements the `RewardFunction` protocol defined in [rllm/rewards/reward_fn.py](). The class accepts `task_info` containing the dataset identifier and test cases, along with the LLM-generated code action.

**Sources:** [rllm/rewards/code_reward.py:397-471](), [rllm/rewards/reward_types.py:53-90]()

## System Architecture

```mermaid
flowchart TD
    TaskInfo["task_info: dict<br/>{data_source, ground_truth, problem}"]
    Action["action: str<br/>LLM-generated code response"]
    
    RewardCodeFn["RewardCodeFn.__call__()"]
    
    ExtractCode["extract_code_from_model()<br/>re.findall(r'```(?:\\w+)?\\n(.*?)```')"]
    
    RouteDataset{"dataset_name<br/>if-elif chain"}
    
    TacoPath["check_correctness()<br/>+ taco_run_test()"]
    LCBPath["lcb_check_correctness_v2()<br/>+ postprocess_lcb_sample()"]
    LeetCodePath["leetcode_check_correctness()<br/>+ lc_code_exec()"]
    KodCodePath["kodcode_check_correctness()<br/>+ kod_code_exec()"]
    HEPPath["humanevalplus_check_correctness()<br/>+ humanevalplus_run_test()"]
    PrimeIntellectPath["primeintellect_check_correctness()<br/>+ taco_run_test()"]
    
    SandboxLayer["Sandbox Layer"]
    Firejail["code_exec_firejail()<br/>firejail --private --seccomp"]
    Multiprocess["multiprocessing.Process<br/>reliability_guard()"]
    Subprocess["subprocess.run()<br/>ulimit -v 10485760"]
    
    CompareLayer["Comparison Layer"]
    StrippedCompare["stripped_string_compare()"]
    FloatCompare["np.allclose() / Decimal"]
    SetCompare["set-based comparison"]
    
    RewardOutput["RewardOutput<br/>{reward, is_correct, metadata}"]
    
    TaskInfo --> RewardCodeFn
    Action --> RewardCodeFn
    RewardCodeFn --> ExtractCode
    ExtractCode --> RouteDataset
    
    RouteDataset -->|"taco, apps, code_contests"| TacoPath
    RouteDataset -->|"livecodebench, codeforces, primeintellect"| LCBPath
    RouteDataset -->|"leetcode"| LeetCodePath
    RouteDataset -->|"kodcode"| KodCodePath
    RouteDataset -->|"humanevalplus"| HEPPath
    
    TacoPath --> SandboxLayer
    LCBPath --> SandboxLayer
    LeetCodePath --> SandboxLayer
    KodCodePath --> SandboxLayer
    HEPPath --> SandboxLayer
    
    SandboxLayer --> Firejail
    SandboxLayer --> Multiprocess
    SandboxLayer --> Subprocess
    
    Firejail --> CompareLayer
    Multiprocess --> CompareLayer
    Subprocess --> CompareLayer
    
    CompareLayer --> StrippedCompare
    CompareLayer --> FloatCompare
    CompareLayer --> SetCompare
    
    StrippedCompare --> RewardOutput
    FloatCompare --> RewardOutput
    SetCompare --> RewardOutput
```

**Diagram: Code Evaluation Architecture**

This diagram maps the complete evaluation pipeline from input to output. The `RewardCodeFn.__call__()` method at [rllm/rewards/code_reward.py:408-471]() orchestrates the flow. Code extraction uses regex pattern matching at [rllm/rewards/code_reward.py:28-41](). Dataset routing occurs at [rllm/rewards/code_reward.py:442-462]() with if-elif checks on `dataset_name`. Each dataset path leads to a specialized sandbox mechanism, followed by multi-strategy output comparison.

**Sources:** [rllm/rewards/code_reward.py:408-471](), [rllm/rewards/code_reward.py:28-41](), [rllm/rewards/code_reward.py:442-462]()

## Code Extraction and Preprocessing

### Extracting Code from Model Responses

The `extract_code_from_model` function extracts code from markdown-style code blocks using regex:

```python
code_blocks = re.findall(r"```(?:\w+)?\n(.*?)```", model_response, re.DOTALL)
```

This pattern matches code blocks with optional language identifiers (e.g., ` ```python`) and returns the last code block found in the response.

**Sources:** [rllm/rewards/code_reward.py:28-41]()

### Cleaning Main Blocks

For certain datasets (KodCode, HumanEval+), the `clean_code_main_block` function removes `if __name__ == "__main__"` blocks to prevent execution conflicts when the code is imported as a module:

```python
if line.strip().startswith('if __name__ == "__main__"'):
    skip_block = True
```

This is necessary because test harnesses need to import the code without triggering main execution logic.

**Sources:** [rllm/rewards/code_reward.py:44-71]()

## Dataset-Specific Test Execution

```mermaid
graph TB
    subgraph "TACO/APPS Format"
        TacoTests["tests: dict<br/>inputs: list[str]<br/>outputs: list[str]<br/>fn_name: Optional[str]"]
        TacoType{"Test Type"}
        TacoType -->|"fn_name present"| CallBased["Call-based<br/>execute_cb_code<br/>method(*inputs)"]
        TacoType -->|"fn_name absent"| StdInput["Standard input<br/>execute_std_code<br/>subprocess with stdin"]
        TacoRunTest["taco_run_test<br/>process_input_output<br/>synthesize_code"]
    end
    
    subgraph "LiveCodeBench Format"
        LCBTests["tests: list[dict]<br/>input: str<br/>output: str<br/>metadata: dict<br/>testtype: str"]
        LCBProcess["postprocess_lcb_sample<br/>Convert to dict format"]
        LCBType{"Test Type"}
        LCBType -->|"functional"| LCBCallBased["grade_call_based<br/>compile_code<br/>get_function"]
        LCBType -->|"standard_input"| LCBStdio["grade_stdio<br/>clean_if_name<br/>make_function"]
        LCBRunTest["lcb_run_test<br/>Global timeout wrapper"]
    end
    
    subgraph "LeetCode Format"
        LeetCodeTests["tests: dict<br/>functional: str<br/>Test code + check call"]
        LeetCodeExec["lc_code_exec<br/>code_exec_firejail<br/>Direct execution"]
    end
    
    subgraph "KodCode/HumanEval+ Format"
        KodTests["test: str<br/>Full test file content"]
        KodClean["clean_code_main_block<br/>Remove main block"]
        KodExec["kod_code_exec / humanevalplus_run_test<br/>Sandboxed execution"]
    end
    
    TacoTests --> TacoRunTest
    TacoRunTest --> TacoType
    
    LCBTests --> LCBProcess
    LCBProcess --> LCBType
    
    LeetCodeTests --> LeetCodeExec
    
    KodTests --> KodClean
    KodClean --> KodExec
```

**Diagram: Dataset-Specific Test Formats and Execution Paths**

Each dataset has a unique test format and execution strategy. The system normalizes these differences through dataset-specific runners.

**Sources:** [rllm/rewards/code_reward.py:442-462](), [rllm/rewards/code_utils/taco.py:75-144](), [rllm/rewards/code_utils/livecodebench.py:382-459]()

### TACO/APPS Test Execution

The `taco_run_test` function handles two test types:

| Test Type | Detection | Execution Method | Source |
|-----------|-----------|------------------|--------|
| Call-based | `fn_name` present in tests | Direct method call: `method(*inputs)` | [rllm/rewards/code_utils/taco.py:111-122]() |
| Standard input | `fn_name` absent | Subprocess with stdin redirect | [rllm/rewards/code_utils/taco.py:114-129]() |

**Call-based execution** compiles the code and retrieves the function by name:
- Synthesizes code with imports using `synthesize_cb_code`
- Compiles with `RuntimeModule.from_string`
- Retrieves method with `getattr(tmp, method_name)`
- Executes with `method(*inputs)` for each test case

**Standard input execution** wraps code in a function and runs as subprocess:
- Uses `synthesize_std_code` to wrap code in `def code():`
- Creates temporary file with wrapped code
- Executes via subprocess with `ulimit` for resource limits
- Captures stdout and compares with expected output

**Sources:** [rllm/rewards/code_utils/taco.py:75-144](), [rllm/rewards/code_utils/taco.py:288-343](), [rllm/rewards/code_utils/taco.py:357-440]()

### LiveCodeBench Test Execution

LiveCodeBench uses a similar call-based/stdio distinction but with additional preprocessing:

1. **Preprocessing**: `postprocess_lcb_sample` converts list-of-dicts format to dict-of-lists format and extracts function names from metadata
2. **Compilation**: Uses `compile_code` to create a `ModuleType` with `exec(code, module.__dict__)`
3. **Execution**: 
   - Call-based: `grade_call_based` with direct method invocation
   - Standard input: `grade_stdio` with captured stdout using `Capturing()` context manager
4. **Global timeout**: Wrapped in multiprocessing with global timeout to catch edge cases

**Sources:** [rllm/rewards/code_utils/livecodebench.py:382-459](), [rllm/rewards/code_utils/livecodebench.py:151-174](), [rllm/rewards/code_reward.py:208-250]()

### LeetCode Test Execution

LeetCode tests use firejail-based sandboxed execution:

1. Code is concatenated with test code: `code + "\n" + tests["functional"]`
2. Executed via `code_exec_firejail` with strict resource limits
3. Returns binary success/failure with stdout/stderr output

The functional test typically includes a `check()` function call that validates the solution.

**Sources:** [rllm/rewards/code_reward.py:253-273](), [rllm/rewards/code_utils/firejail_exec.py:18-72]()

### KodCode and HumanEval+ Test Execution

These datasets provide test files that must be executed against the generated code:

**KodCode** (`kodcode_check_correctness`):
- Counts test functions: `num_tests = test.count("def test")`
- Cleans main blocks from generated code
- Executes via `kod_code_exec` with timeout proportional to test count
- Uses firejail for sandboxing

**HumanEval+** (`humanevalplus_check_correctness`):
- Gets test case count via `get_num_test_cases(test)`
- Cleans main blocks
- Executes via `humanevalplus_run_test` with per-test timeout
- Also uses firejail for sandboxing

**Sources:** [rllm/rewards/code_reward.py:276-303](), [rllm/rewards/code_reward.py:305-329]()

## Sandboxed Execution

### Resource Limits and Security

The system uses multiple layers of sandboxing to prevent malicious code from harming the system:

```mermaid
graph TB
    subgraph "Firejail Sandbox (LeetCode, KodCode, HumanEval+)"
        FirejailCmd["firejail command with flags"]
        PrivateFS["--private: Private filesystem"]
        Seccomp["--seccomp=socket: Block network"]
        CPULimit["--rlimit-nproc=32: Process limit"]
        FileLimit["--rlimit-nofile=32: File descriptor limit"]
        SizeLimit["--rlimit-fsize=2097152: File size limit"]
        MemLimit["--rlimit-as=4294967296: Memory limit (4GB)"]
        TimeLimit["--timeout=00:00:N: Hard timeout"]
    end
    
    subgraph "Reliability Guard (TACO, LiveCodeBench)"
        ResourceLimit["resource.setrlimit: Memory limits"]
        DisableExit["builtins.exit = None"]
        DisableOS["os.kill, os.system, os.remove = None"]
        DisableShutil["shutil.rmtree, shutil.move = None"]
        DisableSubprocess["subprocess.Popen = None"]
        DisableModules["sys.modules blacklist"]
    end
    
    subgraph "Signal-based Timeouts"
        SignalAlarm["signal.alarm(timeout)"]
        TimeoutHandler["timeout_handler raises TimeoutException"]
        FaultHandler["faulthandler.enable() for crashes"]
    end
    
    FirejailCmd --> PrivateFS
    FirejailCmd --> Seccomp
    FirejailCmd --> CPULimit
    FirejailCmd --> FileLimit
    FirejailCmd --> SizeLimit
    FirejailCmd --> MemLimit
    FirejailCmd --> TimeLimit
    
    ResourceLimit --> DisableExit
    ResourceLimit --> DisableOS
    ResourceLimit --> DisableShutil
    ResourceLimit --> DisableSubprocess
    ResourceLimit --> DisableModules
    
    SignalAlarm --> TimeoutHandler
    SignalAlarm --> FaultHandler
```

**Diagram: Sandboxing and Security Mechanisms**

**Sources:** [rllm/rewards/code_utils/firejail_exec.py:18-72](), [rllm/rewards/code_utils/taco.py:635-713](), [rllm/rewards/code_utils/livecodebench.py:461-539]()

### Firejail Execution

The `code_exec_firejail` function at [rllm/rewards/code_utils/firejail_exec.py:18-72]() provides the strongest sandboxing for LeetCode, KodCode, and HumanEval+ datasets. It constructs a firejail command with the following parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--private` | (flag) | Creates private /root and /home directories, isolating from host filesystem |
| `--quiet` | (flag) | Suppresses firejail banner output |
| `--seccomp=socket` | socket | Blocks socket system calls, preventing network access |
| `--profile=pip` | pip | Loads pip profile allowing Python package imports |
| `--rlimit-nproc` | 32 | Limits maximum number of processes |
| `--rlimit-nofile` | 32 | Limits open file descriptors |
| `--rlimit-fsize` | 2097152 | Limits file size to 2MB (2^21 bytes) |
| `--rlimit-as` | 4294967296 | Limits address space to 4GB (2^32 bytes) |
| `--timeout` | 00:00:N | Hard kill timeout in HH:MM:SS format |

**Execution Strategy:**

The function uses two approaches based on code size, determined by `CLI_ARG_SIZE_LIMIT = 1024 * 3` (3KB):

```python
if len(code) < CLI_ARG_SIZE_LIMIT:
    command.extend(["python3", "-c", code])
else:
    with NamedTemporaryFile(dir="/tmp", suffix=".py") as tmp:
        tmp.write(code.encode())
        command.insert(4, f"--whitelist={tmp.name}")
        command.extend(["python3", tmp.name])
```

Small code is passed via the `-c` flag to avoid filesystem operations. Large code is written to a temporary file in `/tmp` which is then whitelisted for firejail access. The imports `BASE_IMPORTS` and `BASE_LEETCODE_IMPORTS` from [rllm/rewards/code_utils/utils.py:1-97]() are prepended to provide standard library access.

**Sources:** [rllm/rewards/code_utils/firejail_exec.py:18-72](), [rllm/rewards/code_utils/utils.py:1-97]()

### Reliability Guard

For TACO and LiveCodeBench execution, the `reliability_guard` function at [rllm/rewards/code_utils/taco.py:635-713]() and [rllm/rewards/code_utils/livecodebench.py:461-539]() disables destructive operations without requiring firejail. This approach is used when executing code in multiprocessing contexts.

**Memory Limits:**

The function sets three resource limits using the `resource` module:

```python
resource.setrlimit(resource.RLIMIT_AS, (maximum_memory_bytes, maximum_memory_bytes))
resource.setrlimit(resource.RLIMIT_DATA, (maximum_memory_bytes, maximum_memory_bytes))
if not platform.uname().system == "Darwin":
    resource.setrlimit(resource.RLIMIT_STACK, (maximum_memory_bytes, maximum_memory_bytes))
```

The default `maximum_memory_bytes` is `4 * 1024 * 1024 * 1024` (4GB). The stack limit is skipped on Darwin (macOS) due to platform limitations.

**Neutered Built-ins and Modules:**

| Category | Affected Symbols | Implementation |
|----------|------------------|----------------|
| Builtins | `exit`, `quit`, `help` | `builtins.exit = None` |
| File operations | `remove`, `removedirs`, `rmdir`, `unlink`, `truncate`, `replace` | `os.remove = None` |
| Permissions | `chmod`, `chown`, `fchmod`, `fchown`, `lchmod`, `lchown`, `lchflags`, `setuid` | `os.chmod = None` |
| Process control | `fork`, `forkpty`, `kill`, `killpg`, `system`, `putenv` | `os.fork = None` |
| Directory ops | `chdir`, `fchdir`, `chroot`, `getcwd`, `rename`, `renames` | `os.chdir = None` |
| Shutil ops | `rmtree`, `move`, `chown` | `shutil.rmtree = None` |
| Subprocess | `Popen` | `subprocess.Popen = None` |
| Module blacklist | `ipdb`, `joblib`, `resource`, `psutil`, `tkinter` | `sys.modules["ipdb"] = None` |

The function also sets `os.environ["OMP_NUM_THREADS"] = "1"` to prevent OpenMP from spawning threads, and disables `faulthandler` to prevent crash reports.

**Sources:** [rllm/rewards/code_utils/taco.py:635-713](), [rllm/rewards/code_utils/livecodebench.py:461-539]()

### Timeout Mechanisms

The system uses signal-based timeouts for granular control:

1. **Per-test timeout**: `signal.alarm(timeout)` before each test execution
2. **Global timeout**: Multiprocessing wrapper for entire test suite
3. **Timeout handler**: Raises `TimeoutException` when alarm fires
4. **Fault handler**: `faulthandler.enable()` catches segmentation faults

For LiveCodeBench, a global timeout prevents rare cases where internal timeouts fail:
```python
p.join(timeout=(timeout + 1) * len(tests["inputs"]) + 5)
```

**Sources:** [rllm/rewards/code_utils/taco.py:58-69](), [rllm/rewards/code_reward.py:219-238]()

## Test Comparison Strategies

### Multi-Strategy Output Comparison

The system uses multiple comparison strategies to handle different output formats:

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| Exact string match | Direct equality after stripping whitespace | `stripped_string_compare` |
| Float tolerance | Numeric comparison with `np.isclose` | Element-wise decimal comparison |
| List/tuple equivalence | Handle tuple vs list differences | Convert tuples to lists |
| Line-by-line comparison | Compare each output line separately | Split by `\n`, strip, compare |
| Set comparison | Order-independent comparison | Convert to sets of tokens |
| Float array comparison | Array of floats with tolerance | `np.allclose(output_float, gt_float)` |

**Sources:** [rllm/rewards/code_utils/taco.py:458-633](), [rllm/rewards/code_utils/livecodebench.py:176-189](), [rllm/rewards/code_utils/livecodebench.py:268-379]()

### TACO/APPS Comparison Logic

The `compare_std_results` function in TACO implements a cascading comparison strategy:

1. **Stripped string comparison**: Basic equality with whitespace normalization
2. **List output handling**: Join list elements with newlines and compare
3. **Strip and split**: Split by newlines, filter empty lines, strip each line
4. **Float comparison**: Convert to floats and use `np.allclose` with default tolerance
5. **Set comparison**: Convert to sets of whitespace-separated tokens
6. **Rounded float comparison**: Round floats to 3 decimal places before comparison

Each strategy is tried in sequence until a match is found or all strategies fail.

**Sources:** [rllm/rewards/code_utils/taco.py:458-584]()

### LiveCodeBench Comparison Logic

LiveCodeBench uses two distinct comparison approaches based on test type:

**Call-based comparison**:
- Direct equality check: `prediction == gt_out`
- Tuple-to-list conversion for ground truth sequences
- Special handling for nested tuples

**Standard input comparison**:
- Line count validation first
- Element-wise line comparison with decimal conversion
- Falls back to exact string match if decimal conversion fails

The `convert_line_to_decimals` function attempts to parse each line as a space-separated list of decimals for more robust numeric comparison.

**Sources:** [rllm/rewards/code_utils/livecodebench.py:176-189](), [rllm/rewards/code_utils/livecodebench.py:268-379]()

## Detailed Test Result Metadata

The evaluation functions return detailed metadata for debugging and analysis:

```mermaid
graph LR
    TestDetails["Detailed Results Dict"]
    
    AllPassed["all_passed: bool"]
    TotalTests["total_tests: int"]
    PassedTests["passed_tests: int"]
    TestResults["test_results: list[dict]"]
    
    TestCase["Individual Test Case"]
    Input["input: str"]
    Expected["expected: str"]
    Passed["passed: bool"]
    Error["error: Optional[str]"]
    Output["output: Optional[str]"]
    
    TestDetails --> AllPassed
    TestDetails --> TotalTests
    TestDetails --> PassedTests
    TestDetails --> TestResults
    
    TestResults --> TestCase
    TestCase --> Input
    TestCase --> Expected
    TestCase --> Passed
    TestCase --> Error
    TestCase --> Output
```

**Diagram: Test Result Metadata Structure**

The `check_correctness` function constructs detailed results with per-test information:

```python
detailed_results = {
    "all_passed": False,
    "test_results": [],
    "total_tests": num_tests,
    "passed_tests": 0
}
```

Each test case includes:
- `input`: The test input
- `expected`: Expected output
- `passed`: Boolean indicating pass/fail
- `error`: Optional error message
- `output`: Optional actual output

This metadata is stored in `RewardOutput.metadata` for downstream analysis.

**Sources:** [rllm/rewards/code_reward.py:126-148](), [rllm/rewards/code_reward.py:226-248](), [rllm/rewards/code_reward.py:268-273]()

## Configuration and Usage

### RewardConfig Parameters

The `RewardCodeFn` accepts a `RewardConfig` object with the following code-specific parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `code_reward_weight` | float | 1.0 | Weight multiplier for code rewards |
| `correct_reward` | float | 1.0 | Reward for all tests passing |
| `incorrect_reward` | float | 0.0 | Reward for any test failing |
| `format_error_reward` | float | 0.0 | Reward when no code is extracted |
| `use_together_code_interpreter` | bool | False | Use Together API for code execution |

**Sources:** [rllm/rewards/reward_types.py:10-35]()

### Calling the Reward Function

The `RewardCodeFn` follows the `RewardFunction` protocol:

```python
reward_fn = RewardCodeFn(config=RewardConfig())

task_info = {
    "data_source": "livecodebench",  # Dataset identifier
    "ground_truth": [...],            # Test cases
    "problem": "..."                  # Problem description (optional)
}

action = "```python\ndef solution():\n    return 42\n```"

result = reward_fn(task_info, action)
# Returns: RewardOutput(reward=1.0, is_correct=True, metadata={...})
```

**Sources:** [rllm/rewards/code_reward.py:408-471]()

### Dataset Format Requirements

Each dataset requires tests in a specific format:

**TACO/APPS/CODE_CONTESTS:**
```python
tests = {
    "inputs": ["input1", "input2"],
    "outputs": ["output1", "output2"],
    "fn_name": "solution"  # Optional, indicates call-based
}
```

**LiveCodeBench/CodeForces:**
```python
tests = [
    {"input": "...", "output": "...", "testtype": "standard_input"},
    {"input": "...", "output": "...", "testtype": "functional", 
     "metadata": {"func_name": "solution"}}
]
```

**LeetCode:**
```python
tests = {
    "functional": "def check(solution):\n    assert solution() == expected"
}
```

**KodCode/HumanEval+:**
```python
tests = "def test_solution():\n    assert solution() == expected\n..."
```

**Sources:** [rllm/rewards/code_reward.py:442-462](), [scripts/data/code_dataset.py:35-69]()

### Alternate API: rllm_reward_fn_code

A convenience function `rllm_reward_fn_code` provides a simpler interface:

```python
from rllm.rewards.code_reward import rllm_reward_fn_code

reward_output = rllm_reward_fn_code(
    data_source="taco",
    llm_solution="```python\ndef solve():\n    return 42\n```",
    ground_truth={"inputs": [""], "outputs": ["42"], "fn_name": "solve"}
)
```

This function internally creates a `RewardCodeFn` instance and formats the inputs appropriately.

**Sources:** [rllm/rewards/code_reward.py:473-519]()

### Import Requirements

The code execution environments include standard Python libraries via import strings defined in [rllm/rewards/code_utils/utils.py:1-36](). This includes:

- Collections: `defaultdict`, `deque`, `Counter`, `OrderedDict`
- Itertools: `accumulate`, `permutations`, `combinations`, `product`, `groupby`
- Math: `sqrt`, `gcd`, `ceil`, `floor`, `log`, `factorial`
- Heapq: `heappush`, `heappop`, `heapify`
- Functools: `lru_cache`, `reduce`, `cmp_to_key`
- Typing: `List`, `Tuple`, `Dict`, `Set`, `Optional`
- NumPy and Pandas

For LeetCode, additional data structures are provided:
- `ListNode`: Linked list node with `val` and `next`
- `TreeNode`: Binary tree node with `val`, `left`, `right`
- Helper functions: `list_node()`, `tree_node()`, `is_same_list()`, `is_same_tree()`

**Sources:** [rllm/rewards/code_utils/utils.py:1-134]()

## Error Handling and Edge Cases

### Error Categories

The system distinguishes between different types of failures:

| Error Type | Reward | Detection | Metadata |
|------------|--------|-----------|----------|
| Format error | `format_error_reward` (0.0) | No code block extracted | `{"error": "No code found..."}` |
| Compilation error | `incorrect_reward` (0.0) | Code fails to compile | `{"error_code": -4}` |
| Runtime error | `incorrect_reward` (0.0) | Exception during execution | `{"error_code": -2}` |
| Timeout | `incorrect_reward` (0.0) | Exceeds time limit | `{"error_code": -3}` |
| Wrong answer | `incorrect_reward` (0.0) | Output doesn't match | `{"error_code": -2, "output": ...}` |
| All tests passed | `correct_reward` (1.0) | All outputs match | `{"all_passed": true}` |

**Sources:** [rllm/rewards/code_reward.py:427-470]()

### Test Selection Strategy

The `check_correctness` function at [rllm/rewards/code_reward.py:73-149]() implements intelligent test case selection when `total_tests > max_tests`. The strategy prioritizes test cases with longer inputs under the assumption that longer inputs correspond to more complex test cases that are more likely to reveal bugs.

**Selection Algorithm:**

For list-based test format:
```python
if total_tests > max_tests:
    selected_indices = sorted(
        range(total_tests), 
        key=lambda i: len(list_tests[i]["input"]), 
        reverse=True
    )[:max_tests]
    tests = [list_tests[i] for i in selected_indices]
```

For dict-based test format:
```python
if total_tests > max_tests:
    selected_indices = sorted(
        range(total_tests), 
        key=lambda i: len(dict_tests["inputs"][i]), 
        reverse=True
    )[:max_tests]
    selected_tests = {
        "inputs": [dict_tests["inputs"][i] for i in selected_indices], 
        "outputs": [dict_tests["outputs"][i] for i in selected_indices]
    }
```

**Parameters:**

- `max_tests`: Default 15 (hardcoded at call sites)
- `timeout_per_test`: Default 12 seconds per test case

The function signature at [rllm/rewards/code_reward.py:73]() is:
```python
def check_correctness(tests, code, test_fn, timeout_per_test=12, max_tests=15)
```

**Sources:** [rllm/rewards/code_reward.py:73-149]()

### Together Code Interpreter Alternative

For cloud-based deployments, the system supports using Together AI's code interpreter instead of local sandboxed execution:

```python
if self.config.use_together_code_interpreter:
    codetool = TogetherCodeTool()
    is_correct, test_details = codetool_check_correctness(
        tests, model_code, codetool, is_taco_format=True
    )
```

This routes code execution to an external API, avoiding the need for local sandboxing infrastructure. The `TogetherCodeTool` wraps test code with appropriate harnesses and sends it to the Together API.

**Sources:** [rllm/rewards/code_reward.py:434-447](), [rllm/rewards/code_reward.py:365-394]()

---

# Page: Math Evaluation

# Math Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/dataset_types.py](rllm/data/dataset_types.py)
- [rllm/rewards/__init__.py](rllm/rewards/__init__.py)
- [rllm/rewards/code_reward.py](rllm/rewards/code_reward.py)
- [rllm/rewards/math_reward.py](rllm/rewards/math_reward.py)
- [rllm/rewards/reward_types.py](rllm/rewards/reward_types.py)
- [scripts/data/code_dataset.py](scripts/data/code_dataset.py)

</details>



## Purpose and Scope

This document describes the mathematical answer evaluation system in rLLM, which assigns rewards to agent responses on math problems by verifying correctness against ground truth answers. The system handles diverse answer formats including numeric values, symbolic expressions, and multiple-choice responses.

For code evaluation, see [Code Evaluation](#5.2). For the general reward system architecture, see [Reward Function Architecture](#5.1).

---

## Overview

The math evaluation system processes agent-generated solutions to mathematical problems and determines correctness by comparing extracted answers against ground truth values. The system supports:

- **Answer extraction** from LaTeX-formatted solutions (e.g., `\boxed{...}` notation)
- **Multiple verification methods** including numeric comparison, symbolic verification, and multiple-choice matching
- **Format validation** with configurable penalties for malformed responses
- **Tool-use bonuses** to incentivize structured reasoning patterns
- **Multiple ground truths** to handle problems with equivalent correct answers

**Sources:** [rllm/rewards/math_reward.py:1-142](), [rllm/rewards/reward_types.py:10-35]()

---

## Architecture

### Evaluation Flow

```mermaid
flowchart TD
    TaskInfo["task_info dict<br/>problem, ground_truth, data_source"]
    Action["action: str<br/>Agent's response"]
    
    RewardMathFn["RewardMathFn.__call__()<br/>Main evaluation entry point"]
    
    ThoughtCheck{"Contains<br/>THOUGHT_DELIMITER_END?"}
    ExtractSolution["Extract solution<br/>after delimiter"]
    UseFull["Use full response"]
    
    ExtractAnswer["extract_answer()<br/>Parse \\boxed{} or tagged answer"]
    
    AnswerCheck{"Answer<br/>extracted?"}
    FormatError["Return format_error_reward"]
    
    GTProcess["Process ground_truth<br/>Handle list/string/numeric"]
    GTExtract["Extract from \\boxed{}<br/>if present in GT"]
    
    VerifyLoop["For each ground truth"]
    
    NumericGrade["grade_answer_mathd()<br/>Numerical comparison<br/>with tolerance"]
    SymbolicGrade["grade_answer_sympy()<br/>Symbolic verification<br/>algebraic equivalence"]
    
    Correct{"Either<br/>method<br/>correct?"}
    
    ToolBonus{"has_toolcall<br/>flag set?"}
    AddBonus["Add toolcall_bonus<br/>to correct_reward"]
    
    ReturnCorrect["Return RewardOutput<br/>reward=correct_reward<br/>is_correct=True"]
    ReturnIncorrect["Return RewardOutput<br/>reward=incorrect_reward<br/>is_correct=False"]
    
    TaskInfo --> RewardMathFn
    Action --> RewardMathFn
    
    RewardMathFn --> ThoughtCheck
    ThoughtCheck -->|Yes| ExtractSolution
    ThoughtCheck -->|No| UseFull
    
    ExtractSolution --> ExtractAnswer
    UseFull --> ExtractAnswer
    
    ExtractAnswer --> AnswerCheck
    AnswerCheck -->|No| FormatError
    AnswerCheck -->|Yes| GTProcess
    
    GTProcess --> GTExtract
    GTExtract --> VerifyLoop
    
    VerifyLoop --> NumericGrade
    VerifyLoop --> SymbolicGrade
    
    NumericGrade --> Correct
    SymbolicGrade --> Correct
    
    Correct -->|Yes| ToolBonus
    ToolBonus -->|Yes| AddBonus
    ToolBonus -->|No| ReturnCorrect
    AddBonus --> ReturnCorrect
    
    Correct -->|No| VerifyLoop
    VerifyLoop -->|All exhausted| ReturnIncorrect
```

**Sources:** [rllm/rewards/math_reward.py:18-95]()

---

## RewardMathFn Class

### Class Definition

The `RewardMathFn` class implements the math reward function protocol. It is initialized with a `RewardConfig` and provides a callable interface for evaluation.

**Class signature:**
```python
class RewardMathFn:
    def __init__(self, config: RewardConfig)
    def __call__(self, task_info: dict, action: str) -> RewardOutput
```

**Sources:** [rllm/rewards/math_reward.py:18-27]()

### Input Structure

The `__call__` method expects:

| Parameter | Type | Description |
|-----------|------|-------------|
| `task_info` | `dict` | Contains `problem`, `data_source`, `problem_type`, `ground_truth`, optional `has_toolcall` |
| `action` | `str` | Agent's response text, potentially containing thought delimiters and LaTeX answer |

**Sources:** [rllm/rewards/math_reward.py:29-39]()

### Output Structure

Returns a `RewardOutput` dataclass with:

| Field | Type | Description |
|-------|------|-------------|
| `reward` | `float` | Numeric reward value from `RewardConfig` |
| `is_correct` | `bool` | Whether answer matches ground truth |
| `metadata` | `dict` | Additional information (default: empty) |

**Sources:** [rllm/rewards/reward_types.py:78-90]()

---

## Answer Extraction

### Thought Delimiter Processing

If the agent's response contains structured reasoning (delimited by `THOUGHT_DELIMITER_END` = `"</think>"`), only the content after the delimiter is considered as the solution:

```python
if THOUGHT_DELIMITER_END in model_response:
    model_solution = model_response.split(THOUGHT_DELIMITER_END)[1]
else:
    if self.config.apply_format_reward:
        return RewardOutput(reward=self.config.format_error_reward, is_correct=False)
    model_solution = model_response
```

**Sources:** [rllm/rewards/math_reward.py:50-56](), [rllm/globals.py:6-7]()

### LaTeX Answer Extraction

The `extract_answer()` function (from `rllm.rewards.math_utils.utils`) parses LaTeX-formatted answers, typically enclosed in `\boxed{...}` notation or tagged regions. If extraction fails, a format error reward is returned.

**Sources:** [rllm/rewards/math_reward.py:57-59](), [rllm/rewards/math_reward.py:8]()

### Ground Truth Processing

Ground truth values can be provided as:

- **Single value**: `str`, `float`, or `int` → converted to list
- **List**: Multiple acceptable answers → each checked sequentially
- **With `\boxed{}`**: Answer extracted before comparison

```python
if isinstance(ground_truths, str | float | int):
    ground_truths = [ground_truths]

for truth in ground_truths:
    truth = str(truth)
    if "\\boxed" in truth:
        processed_truth = extract_answer(truth)
```

**Sources:** [rllm/rewards/math_reward.py:61-80]()

---

## Answer Verification Methods

### Verification Strategy Diagram

```mermaid
graph TB
    ModelAnswer["model_answer<br/>(extracted)"]
    GroundTruth["ground_truth<br/>(processed)"]
    
    subgraph "Parallel Verification"
        MathD["grade_answer_mathd()<br/>Numeric comparison"]
        Sympy["grade_answer_sympy()<br/>Symbolic verification"]
    end
    
    MathDResult{"Numeric<br/>match?"}
    SympyResult{"Symbolic<br/>match?"}
    
    OR{"Either<br/>True?"}
    
    Correct["is_correct = True"]
    Continue["Try next ground truth"]
    
    ModelAnswer --> MathD
    GroundTruth --> MathD
    
    ModelAnswer --> Sympy
    GroundTruth --> Sympy
    
    MathD --> MathDResult
    Sympy --> SympyResult
    
    MathDResult --> OR
    SympyResult --> OR
    
    OR -->|Yes| Correct
    OR -->|No| Continue
```

**Sources:** [rllm/rewards/math_reward.py:85-93]()

### Numeric Comparison (grade_answer_mathd)

The `grade_answer_mathd()` function performs numerical comparison with tolerance for floating-point values. This handles cases like:

- Different numeric representations: `0.5` ≡ `1/2` ≡ `50%`
- Floating-point precision errors
- Multiple-choice letter matching (see below)

**Sources:** [rllm/rewards/math_reward.py:8]()

### Symbolic Verification (grade_answer_sympy)

The `grade_answer_sympy()` function uses SymPy for algebraic equivalence checking. This verifies:

- Algebraically equivalent expressions: `(x+1)^2` ≡ `x^2 + 2x + 1`
- Trigonometric identities: `sin^2(θ) + cos^2(θ)` ≡ `1`
- Simplified vs unsimplified forms
- Different variable orderings

**Sources:** [rllm/rewards/math_reward.py:8]()

### Multiple-Choice Handling

For problems with multiple-choice options (A, B, C, D, E), the system:

1. Extracts the letter from the model's answer
2. Looks up the corresponding value from the problem specification
3. Compares the value against ground truth

This is handled transparently by the `grade_answer_mathd()` function.

**Sources:** [rllm/system_prompts.py:238-270]()

---

## Reward Configuration

### RewardConfig Fields for Math

The `RewardConfig` dataclass defines configurable reward values:

| Field | Default | Description |
|-------|---------|-------------|
| `correct_reward` | `1.0` | Reward for correct answers |
| `incorrect_reward` | `0.0` | Reward for incorrect answers |
| `format_error_reward` | `0.0` | Penalty for unparseable responses |
| `unk_error_reward` | `0.0` | Penalty for missing ground truth |
| `toolcall_bonus` | `0.5` | Bonus reward for using tools (added to `correct_reward`) |
| `apply_format_reward` | `False` | Whether to enforce thought delimiter presence |
| `math_reward_weight` | `1.0` | Global multiplier for math rewards |
| `use_math_orm` | `False` | Enable ORM-based verification (future feature) |

**Sources:** [rllm/rewards/reward_types.py:10-35]()

### Example Configuration

```python
# Default configuration
config = RewardConfig()

# Custom configuration
config = RewardConfig(
    correct_reward=2.0,
    format_error_reward=-0.5,
    toolcall_bonus=1.0,
    apply_format_reward=True
)

reward_fn = RewardMathFn(config)
```

**Sources:** [rllm/rewards/math_reward.py:26-27](), [rllm/rewards/math_reward.py:119-120]()

---

## Format and Error Handling

### Error Case Matrix

```mermaid
graph TD
    Start["RewardMathFn.__call__()"]
    
    EmptyCheck{"Response<br/>empty/None?"}
    EmptyError["format_error_reward"]
    
    ThoughtCheck{"Thought delimiter<br/>required & missing?"}
    ThoughtError["format_error_reward"]
    
    ExtractCheck{"Answer<br/>extracted?"}
    ExtractError["format_error_reward"]
    
    GTCheck{"Ground truth<br/>exists?"}
    GTError["unk_error_reward"]
    
    ProcessGT["Process GT"]
    GTEmptyCheck{"Processed GT<br/>empty?"}
    GTEmptyError["unk_error_reward"]
    
    Verify["Verification"]
    
    Start --> EmptyCheck
    EmptyCheck -->|Yes| EmptyError
    EmptyCheck -->|No| ThoughtCheck
    
    ThoughtCheck -->|Yes| ThoughtError
    ThoughtCheck -->|No| ExtractCheck
    
    ExtractCheck -->|No| ExtractError
    ExtractCheck -->|Yes| GTCheck
    
    GTCheck -->|No| GTError
    GTCheck -->|Yes| ProcessGT
    
    ProcessGT --> GTEmptyCheck
    GTEmptyCheck -->|Yes| GTEmptyError
    GTEmptyCheck -->|No| Verify
```

**Sources:** [rllm/rewards/math_reward.py:44-82]()

### Error Types

| Error Type | Condition | Reward Value | `is_correct` |
|------------|-----------|--------------|--------------|
| Empty Response | `action` is `None` or `""` | `format_error_reward` | `False` |
| Missing Delimiter | `apply_format_reward=True` and no `THOUGHT_DELIMITER_END` | `format_error_reward` | `False` |
| Extraction Failure | `extract_answer()` returns `None` | `format_error_reward` | `False` |
| Missing Ground Truth | `task_info["ground_truth"]` is `None` | `unk_error_reward` | `False` |
| Empty Processed GT | All ground truths fail extraction | `unk_error_reward` | `False` |
| Incorrect Answer | No ground truth matches | `incorrect_reward` | `False` |

**Sources:** [rllm/rewards/math_reward.py:44-94]()

---

## Tool Use Integration

### Tool Call Bonus Mechanism

When agents use structured tools during problem-solving (e.g., calling a calculator or symbolic math API), the `has_toolcall` flag in `task_info` can be set to `True`. If the answer is also correct, the `toolcall_bonus` is added to the base `correct_reward`:

```python
reward = self.config.correct_reward
if task_info.get("has_toolcall", False):
    reward += self.config.toolcall_bonus
return RewardOutput(reward=reward, is_correct=True)
```

This incentivizes agents to use available tools for verification and computation.

**Sources:** [rllm/rewards/math_reward.py:88-92](), [rllm/rewards/reward_types.py:31]()

---

## Output Response Model (ORM) Verification

### ORM System Prompt

The system includes a sophisticated prompt (`ORM_PROMPT`) for using a language model to verify equivalence between two answers. This is designed for cases where symbolic and numeric verification may be insufficient:

**ORM capabilities:**
- Semantic equivalence detection (e.g., "impossible" ≡ "no solution")
- Different solution formats (e.g., `(1,1,1,3)` ≡ `a=1,b=1,c=1,p=3`)
- Unit handling (e.g., `100` ≡ `100 degrees`)
- Contextual mathematical reasoning

The ORM responds with `[[YES]]` or `[[NO]]` after explaining its reasoning.

**Sources:** [rllm/system_prompts.py:3-55](), [rllm/rewards/math_reward.py:11-15]()

### ORM Integration Status

The `RewardConfig.use_math_orm` flag exists but ORM integration is not currently active in the `RewardMathFn.__call__` method. This is a planned feature for handling edge cases beyond symbolic verification.

**Sources:** [rllm/rewards/reward_types.py:16]()

---

## Integration with Training System

### Usage in Training Pipeline

The `RewardMathFn` is instantiated during training and called for each agent trajectory step on math problems:

```python
# Instantiation
reward_config = RewardConfig(correct_reward=1.0, incorrect_reward=0.0)
reward_fn = RewardMathFn(reward_config)

# Evaluation
task_info = {
    "problem": "...",
    "problem_type": RewardType.MATH,
    "data_source": "AIME",
    "ground_truth": ["42", "6*7"],
    "has_toolcall": True
}
action = "\nThe answer is \\boxed{42}."

reward_output = reward_fn(task_info, action)
# reward_output.reward = 1.5 (correct_reward + toolcall_bonus)
# reward_output.is_correct = True
```

**Sources:** [rllm/rewards/math_reward.py:129-141]()

### Standalone API

The `rllm_reward_fn_math()` function provides a simplified interface for standalone evaluation:

```python
def rllm_reward_fn_math(
    data_source: str,
    llm_solution: str,
    ground_truth: str | list[str],
    extra_info=None,
    **kwargs
) -> RewardOutput
```

This wraps `RewardMathFn` with default configuration for quick testing and evaluation.

**Sources:** [rllm/rewards/math_reward.py:97-127]()

---

## Dataset Integration

### Supported Math Datasets

The math evaluation system works with datasets enumerated in `TrainDataset.Math` and `TestDataset.Math`:

**Training datasets:**
- `AIME` - American Invitational Mathematics Examination
- `AMC` - American Mathematics Competitions
- `OMNI_MATH` - Omni Math dataset
- `NUMINA_OLYMPIAD` - Olympiad problems from NUMINA
- `MATH` - Dan Hendrycks MATH dataset
- `GSM8K` - Grade School Math 8K
- `STILL` - STILL dataset
- `DEEPSCALER` - DeepScaler dataset

**Test datasets:**
- `AIME`, `AMC`, `MATH`, `GSM8K` - Same as training
- `MINERVA` - MINERVA benchmark
- `OLYMPIAD_BENCH` - Olympiad benchmark

**Sources:** [rllm/data/dataset_types.py:6-44]()

### Dataset-Specific Handling

While the evaluation logic is dataset-agnostic, the `data_source` field in `task_info` can be used for dataset-specific adjustments if needed (currently not implemented in the base `RewardMathFn`).

**Sources:** [rllm/rewards/math_reward.py:42]()

---

## Supporting Utilities

### System Prompts

Additional system prompts in [rllm/system_prompts.py]() support the math evaluation ecosystem:

| Prompt | Purpose |
|--------|---------|
| `DEEPSEEK_MATH_SYSTEM_PROMPT` | Instructs agents to use step-by-step reasoning with `\boxed{}` answers |
| `MATH_DIFFICULTY_PROMPT` | Grades problem difficulty from 1-10 on AoPS scale |
| `FILTER_PROOF_PROMPT` | Classifies problems as having direct answers vs requiring proofs |
| `EXTRACT_SOLUTION_PROMPT` | Extracts final answers from solution text |
| `REFINE_AMC_PROMPT` | Reformats LaTeX and extracts multiple-choice options |
| `FETCH_MC_PROMPT` | Matches solutions to multiple-choice answers |

**Sources:** [rllm/system_prompts.py:1-270]()

### Global Constants

The thought delimiters are defined globally:

```python
THOUGHT_DELIMITER_START = ""
```

These are used consistently across the codebase for structured reasoning.

**Sources:** [rllm/globals.py:5-7]()

---

## Code Entity Reference

### Key Classes and Functions

```mermaid
classDiagram
    class RewardMathFn {
        +RewardConfig config
        +__call__(task_info: dict, action: str) RewardOutput
    }
    
    class RewardConfig {
        +float correct_reward
        +float incorrect_reward
        +float format_error_reward
        +float unk_error_reward
        +float toolcall_bonus
        +bool apply_format_reward
        +float math_reward_weight
        +bool use_math_orm
    }
    
    class RewardOutput {
        +float reward
        +dict metadata
        +bool is_correct
    }
    
    class RewardType {
        <<enumeration>>
        MATH
        CODE
        WEB
        UNK
    }
    
    RewardMathFn --> RewardConfig : uses
    RewardMathFn --> RewardOutput : returns
    RewardMathFn ..> extract_answer : calls
    RewardMathFn ..> grade_answer_mathd : calls
    RewardMathFn ..> grade_answer_sympy : calls
```

| Entity | Location | Type |
|--------|----------|------|
| `RewardMathFn` | [rllm/rewards/math_reward.py:18-95]() | Class |
| `RewardConfig` | [rllm/rewards/reward_types.py:10-35]() | Dataclass |
| `RewardOutput` | [rllm/rewards/reward_types.py:77-90]() | Dataclass |
| `RewardType` | [rllm/rewards/reward_types.py:37-51]() | Enum |
| `rllm_reward_fn_math` | [rllm/rewards/math_reward.py:97-127]() | Function |
| `extract_answer` | [rllm/rewards/math_utils/utils.py]() | Function |
| `grade_answer_mathd` | [rllm/rewards/math_utils/utils.py]() | Function |
| `grade_answer_sympy` | [rllm/rewards/math_utils/utils.py]() | Function |
| `THOUGHT_DELIMITER_END` | [rllm/globals.py:7]() | Constant |
| `ORM_PROMPT` | [rllm/system_prompts.py:4-55]() | Constant |

**Sources:** [rllm/rewards/math_reward.py:1-142](), [rllm/rewards/reward_types.py:1-90](), [rllm/globals.py:1-24](), [rllm/system_prompts.py:1-270]()

---

# Page: System Prompts

# System Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/globals.py](rllm/globals.py)
- [rllm/system_prompts.py](rllm/system_prompts.py)

</details>



## Overview

System prompts are predefined instruction templates stored in `rllm/system_prompts.py` and `rllm/agents/system_prompts.py` that guide language model behavior during task execution. These prompts define output formats, reasoning strategies, and interaction protocols for specific domains including mathematics, code generation, software engineering, and web navigation.

Key characteristics:
- **Domain-specific**: Different task types (math, code, SWE) use different prompts
- **Format enforcement**: Prompts specify exact output formats (e.g., `\boxed{}`, XML tags)
- **Static templates**: Defined at module level, selected at agent initialization
- **Variable substitution**: User prompts contain placeholders for runtime data

Related pages: Agent execution (page 2.2), Chat template parsers (page 2.7), Reward functions (page 5.1).

## Prompt Storage Architecture

**System Prompt Modules**

```mermaid
graph TB
    subgraph "rllm/system_prompts.py"
        CoreModule["Core Module"]
        
        subgraph "Math Prompts"
            DEEPSEEK["DEEPSEEK_MATH_SYSTEM_PROMPT"]
            ORM["ORM_PROMPT"]
            DIFFICULTY["MATH_DIFFICULTY_PROMPT"]
        end
        
        subgraph "Data Processing Prompts"
            FILTER["FILTER_PROOF_PROMPT"]
            EXTRACT["EXTRACT_SOLUTION_PROMPT"]
            REFINE["REFINE_AMC_PROMPT"]
            FETCH["FETCH_MC_PROMPT"]
        end
        
        subgraph "Code Generation Prompts"
            LCB_GENERIC["LCB_SYSTEM_MESSAGE_GENERIC"]
            LCB_WITH["LCB_FORMATTING_MESSAGE_WITH_STARTER_CODE"]
            LCB_WITHOUT["LCB_FORMATTING_WITHOUT_STARTER_CODE"]
            CODEFORCES["CODEFORCES_SYSTEM_MESSAGE"]
        end
    end
    
    subgraph "rllm/agents/system_prompts.py"
        AgentModule["Agent-Specific Module"]
        
        subgraph "SWE Prompts"
            SWE_SYS["SWE_SYSTEM_PROMPT"]
            SWE_SYS_FN["SWE_SYSTEM_PROMPT_FN_CALL"]
            SWE_USER["SWE_USER_PROMPT"]
            SWE_USER_FN["SWE_USER_PROMPT_FN_CALL"]
            SWEAGENT_SYS["SWEAGENT_SYSTEM_PROMPT"]
            SWEAGENT_USER["SWEAGENT_USER_PROMPT"]
        end
        
        subgraph "Web Prompts"
            MINIWOB["SYSTEM_MINIWOB_PROMPT"]
            WEBARENA["SYSTEM_WEBARENA_PROMPT"]
        end
    end
    
    CoreModule --> DEEPSEEK
    CoreModule --> ORM
    CoreModule --> DIFFICULTY
    CoreModule --> FILTER
    CoreModule --> EXTRACT
    CoreModule --> REFINE
    CoreModule --> FETCH
    CoreModule --> LCB_GENERIC
    CoreModule --> LCB_WITH
    CoreModule --> LCB_WITHOUT
    CoreModule --> CODEFORCES
    
    AgentModule --> SWE_SYS
    AgentModule --> SWE_SYS_FN
    AgentModule --> SWE_USER
    AgentModule --> SWE_USER_FN
    AgentModule --> SWEAGENT_SYS
    AgentModule --> SWEAGENT_USER
    AgentModule --> MINIWOB
    AgentModule --> WEBARENA
```

**Prompt Catalog**

| Prompt Constant | Location | Purpose | Output Format |
|----------------|----------|---------|---------------|
| `DEEPSEEK_MATH_SYSTEM_PROMPT` | [rllm/system_prompts.py:1]() | Step-by-step math reasoning | `\boxed{}` |
| `ORM_PROMPT` | [rllm/system_prompts.py:4-55]() | Math answer equivalence verification | `[[YES]]` or `[[NO]]` |
| `MATH_DIFFICULTY_PROMPT` | [rllm/system_prompts.py:59-182]() | Problem difficulty grading (1-10) | Single integer |
| `FILTER_PROOF_PROMPT` | [rllm/system_prompts.py:187-214]() | Classify problems as direct/proof/non-math | `[[1]]`, `[[2]]`, or `[[3]]` |
| `EXTRACT_SOLUTION_PROMPT` | [rllm/system_prompts.py:217-236]() | Extract final answer from solution | LaTeX string |
| `REFINE_AMC_PROMPT` | [rllm/system_prompts.py:240-262]() | Fix AMC problem LaTeX and extract choices | JSON dict |
| `FETCH_MC_PROMPT` | [rllm/system_prompts.py:264-269]() | Match solution to multiple choice | A/B/C/D/E |
| `LCB_SYSTEM_MESSAGE_GENERIC` | [rllm/system_prompts.py:272]() | Generic Python programming instruction | Code block |
| `LCB_FORMATTING_MESSAGE_WITH_STARTER_CODE` | [rllm/system_prompts.py:274]() | Python with starter code | Code block |
| `LCB_FORMATTING_WITHOUT_STARTER_CODE` | [rllm/system_prompts.py:276]() | Python reading from stdin | Code block |
| `CODEFORCES_SYSTEM_MESSAGE` | [rllm/system_prompts.py:279-318]() | Competitive programming guidance | Python code |

**Sources:** [rllm/system_prompts.py:1-318]()

## Mathematics Domain Prompts

### DEEPSEEK_MATH_SYSTEM_PROMPT

**Purpose**: Guide step-by-step mathematical reasoning with standardized answer format.

**Content** (line 1):
```
Let's think step by step and output the final answer within \boxed{}.
```

**Usage**: System message for math problem solving agents. The minimal design allows models to use inherent reasoning while enforcing `\boxed{}` format for automated answer extraction by reward functions.

**Sources:** [rllm/system_prompts.py:1]()

### ORM_PROMPT

**Purpose**: Verify mathematical equivalence between two answers (Outcome Reward Model).

**Structure** (lines 4-55):
- **Guidelines section**: Defines 7 equivalence categories
  - Numerical forms: `0.5 = 1/2 = 50%`
  - Algebraic: `(x+1)^2 = x^2 + 2x + 1`
  - Geometric: `r²π = πr²`
  - Trigonometric: `sin²θ + cos²θ = 1`
  - Semantic: `"impossible" ≡ "no possible solution"`
  - Format: `(1,1,1,3) ≡ a=1,b=1,c=1,p=3`
  - Units: `100 ≡ 100 degrees`

- **Output format**: Two-part response
  1. Explanation of reasoning
  2. Verdict: `[[YES]]` or `[[NO]]`

- **Examples section**: 7 worked examples (4 YES, 3 NO cases)

**Usage**: Used by math reward functions to compare model outputs against ground truth answers, handling algebraic and semantic equivalence beyond exact string matching.

**Sources:** [rllm/system_prompts.py:4-55]()

### MATH_DIFFICULTY_PROMPT

**Purpose**: Grade problem difficulty on 1-10 scale following AoPS standards.

**Scale Definition** (lines 59-182):
- **Level 1**: AMC 8 (1-20), AMC 10 (1-10), elementary problems
- **Level 2**: AMC 10 (11-20), harder MATHCOUNTS, AIME (1-3)
- **Level 3**: AMC 10 (21-25), AMC 12 (15-20), AIME (4-6)
- **Level 4**: AMC 12 (21-25), AIME (7-9)
- **Level 5**: AIME (10-12), simple proof problems, easy USAJMO
- **Level 6**: Hard AIME (13-15), USAMO/IMO (1/4)
- **Level 7**: USAMO/IMO (2/5)
- **Level 8**: USAMO/IMO (3/6) easy-medium
- **Level 9**: Average USAMO/IMO (3/6)
- **Level 10**: Historically hard problems (unsuitable for competition)

**Examples**: 80+ concrete problems with difficulty labels from major contests.

**Output format**: Single integer (1-10).

**Usage**: Dataset preprocessing to filter or stratify problems by difficulty. Output used for curriculum learning or difficulty-aware training.

**Sources:** [rllm/system_prompts.py:59-182]()

## Code Generation Prompts

### LiveCodeBench Prompts

**LCB_SYSTEM_MESSAGE_GENERIC** (line 272):
```
You are an expert Python programmer. You will be given a question 
(problem specification) and will generate a correct Python program 
that matches the specification and passes all tests.
```

**LCB_FORMATTING_MESSAGE_WITH_STARTER_CODE** (line 274):
```
You will use the following starter code to write the solution to 
the problem and enclose your code within delimiters.
```

**LCB_FORMATTING_WITHOUT_STARTER_CODE** (line 276):
```
Read the inputs from stdin solve the problem and write the answer 
to stdout (do not directly test on the sample inputs). Enclose your 
code within delimiters as follows. Ensure that when the python program 
runs, it reads the inputs, runs the algorithm and writes output to STDOUT.
```

**Usage Pattern**:
```
messages = [
    {"role": "system", "content": LCB_SYSTEM_MESSAGE_GENERIC},
    {"role": "user", "content": problem_text},
    {"role": "user", "content": LCB_FORMATTING_MESSAGE_WITH_STARTER_CODE 
                                 if has_starter else 
                                 LCB_FORMATTING_WITHOUT_STARTER_CODE}
]
```

**Sources:** [rllm/system_prompts.py:272-277]()

### CODEFORCES_SYSTEM_MESSAGE

**Purpose**: Specialized prompt for competitive programming on Codeforces platform.

**Structure** (lines 279-318):

1. **Core Principles**:
   - Precision: Analyze constraints rigorously
   - Optimality: Select best complexity (O(n log n) > O(n²))
   - Edge cases: Handle boundaries, overflow
   - Code quality: Production-grade with meaningful names

2. **Problem-Solving Workflow**:
   - Problem Analysis: Identify type (greedy, DP, graph)
   - Algorithm Design: Compare 2-3 approaches with Big O
   - Implementation: Competition shortcuts (`sys.stdin`)

3. **Prohibited Actions**:
   - Brute-force for n > 1e4
   - Unhandled edge cases
   - Non-standard libraries

**Output**: Direct Python code with stdin/stdout handling.

**Usage**: System message for Codeforces-specific training datasets, emphasizes competitive programming conventions.

**Sources:** [rllm/system_prompts.py:279-318]()

## Data Processing Prompts

### FILTER_PROOF_PROMPT

**Purpose**: Classify math problems into three categories for dataset filtering.

**Categories** (lines 187-214):
- **Case 1**: Problems with direct answers (numbers, expressions, functions)
- **Case 2**: Problems requiring proofs (Yes/No, conjecture verification)
- **Case 3**: Non-problems or statements

**Output format**: 
```
Explanation: [reasoning]
[[1]], [[2]], or [[3]]
```

**Key rule**: If problem asks for proof BUT has clear answer, classify as Case 1.

**Examples**: 10+ examples (7 Case 1, 3 Case 2) covering edge cases.

**Usage**: Preprocessing step to separate direct-answer problems (suitable for standard reward functions) from proof-based problems (requiring specialized evaluation).

**Sources:** [rllm/system_prompts.py:187-214]()

### EXTRACT_SOLUTION_PROMPT

**Purpose**: Extract final answer from solution text as LaTeX string.

**Rules** (lines 217-236):
1. Identify answer in `\bbox{}` or `\boxed{}` tags
2. For multiple choice: Match option letter (A/B/C) to actual value
3. Output pure LaTeX (no markdown wrappers)
4. Validate syntax for sympy compilation
5. Error handling: Return `\text{Error: Solution not found.}` if missing

**Example transformation**:
```
Input: "Solution: B"
Choices: A) 3, B) 4, C) 5
Output: "4"  (NOT "B")
```

**Usage**: Automated answer extraction during dataset preparation or reward computation.

**Sources:** [rllm/system_prompts.py:217-236]()

### Multiple Choice Processing Prompts

**REFINE_AMC_PROMPT** (lines 240-262):
- **Purpose**: Fix LaTeX formatting in AMC problems and extract multiple choice answers
- **Decision logic**: Keep choices if problem is "Which of the following..." or answer requires them
- **Output**: JSON dict `{"problem": str, "A": str, "B": str, ...}`

**FETCH_MC_PROMPT** (lines 264-269):
- **Purpose**: Match solution answer to multiple choice letter
- **Output**: Single token (A/B/C/D/E) or "NO MULTIPLE CHOICE"

**Sources:** [rllm/system_prompts.py:240-269]()

## Software Engineering Domain Prompts

Software Engineering prompts support two distinct scaffolds: **r2egym** and **sweagent**, each with different tool sets and interaction patterns.

### SWE_SYSTEM_PROMPT (R2EGYM Scaffold)

**Purpose**: Define tool interface for R2E-Gym environment using XML function calls.

**Tool Set** (from `rllm/agents/system_prompts.py`):

```mermaid
graph TB
    SWEAgent["SWEAgent instance"]
    
    subgraph "Function Calls"
        file_editor["file_editor"]
        execute_bash["execute_bash"]
        search["search"]
        finish["finish"]
    end
    
    subgraph "file_editor commands"
        view["view: path"]
        create["create: path, file_text"]
        str_replace["str_replace: path, old_str, new_str"]
        insert["insert: path, insert_line, new_str"]
        undo_edit["undo_edit: path"]
    end
    
    SWEAgent -->|"XML format"| file_editor
    SWEAgent -->|"XML format"| execute_bash
    SWEAgent -->|"XML format"| search
    SWEAgent -->|"XML format"| finish
    
    file_editor --> view
    file_editor --> create
    file_editor --> str_replace
    file_editor --> insert
    file_editor --> undo_edit
```

**Function Specifications**:

| Function | Parameters | Description |
|----------|-----------|-------------|
| `file_editor` | `command`, `path`, `file_text`, `old_str`, `new_str`, `insert_line` | Stateful file editing with 5 commands |
| `execute_bash` | `command` | Run bash commands, supports long-running processes |
| `search` | `search_term`, `path` | Recursive directory search |
| `finish` | `result` (optional) | Complete task with optional message |

**XML Format Example**:
```xml
<function=file_editor>
<parameter=command>str_replace</parameter>
<parameter=path>src/main.py</parameter>
<parameter=old_str>def foo():
    pass</parameter>
<parameter=new_str>def foo():
    return 42</parameter>
</function>
```

**Key Constraints**:
- Line numbers are VIEW ONLY (not used in edit operations)
- Relative paths exclude `testbed/` prefix
- `finish()` must be called to complete task

**Sources:** [rllm/agents/system_prompts.py:80-191]()

### SWEAGENT_SYSTEM_PROMPT

**Purpose**: Simplified SWE interface with three-function tool set.

**Tool Set** (from `rllm/agents/system_prompts.py`):

| Function | Parameters | Purpose |
|----------|-----------|---------|
| `execute_bash` | `command` | Run shell commands |
| `submit` | None | Complete task |
| `str_replace_editor` | `command`, `path`, `file_text`, `old_str`, `new_str`, `insert_line`, `view_range` | File editing |

**Differences from R2EGYM**:
- Simplified editor (one function vs. five commands)
- No separate search function
- Emphasis on reasoning before action
- Uses `submit()` instead of `finish()`

**Sources:** [rllm/agents/system_prompts.py:193-250]()

### SWE User Prompt Templates

**Template Variables and Workflow Structure**:

```mermaid
graph TB
    GH["GitHub Issue<br/>(problem_statement)"]
    
    subgraph "Template Selection"
        UseFunc{"use_fn_calling?"}
        ScaffoldType{"scaffold type?"}
        
        SWE_USER["SWE_USER_PROMPT"]
        SWE_USER_FN["SWE_USER_PROMPT_FN_CALL"]
        SWEAGENT_USER["SWEAGENT_USER_PROMPT"]
    end
    
    subgraph "Embedded Workflow"
        Step1["1. Explore repo structure"]
        Step2["2. Create reproduce_issue.py<br/>(with 90s timeout)"]
        Step3["3. Locate bug in source"]
        Step4["4. Apply minimal fix"]
        Step5["5. Verify with reproduce script"]
        Step6["6. Test edge cases"]
    end
    
    GH --> UseFunc
    UseFunc -->|"True"| SWE_USER_FN
    UseFunc -->|"False"| ScaffoldType
    ScaffoldType -->|"r2egym"| SWE_USER
    ScaffoldType -->|"sweagent"| SWEAGENT_USER
    
    SWE_USER --> Step1
    SWE_USER_FN --> Step1
    SWEAGENT_USER --> Step1
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
```

**SWE_USER_PROMPT** (lines 253-342):
- **Variable**: `{problem_statement}` - GitHub issue description
- **Workflow**: 9-step process from exploration to verification
- **Key instructions**:
  - Create reproduce script with timeout logic
  - Avoid repetitive failed edits
  - Don't include `testbed/` in paths
  - Line numbers are view-only

**SWE_USER_PROMPT_FN_CALL** (lines 344-354):
- Same as `SWE_USER_PROMPT` but adds reminder: "Every response must include a function call"

**SWEAGENT_USER_PROMPT** (lines 356-384):
- Shorter workflow (5 steps)
- Uses `submit()` terminology
- Different tool references

**Usage Pattern**:
```python
# In SWEAgent.__init__
self.user_prompt_template = SWE_USER_PROMPT_FN_CALL if use_fn_calling else SWE_USER_PROMPT
if scaffold == "sweagent":
    self.user_prompt_template = SWEAGENT_USER_PROMPT

# In update_from_env (first step only)
formatted = self.user_prompt_template.format(problem_statement=observation)
```

**Sources:** [rllm/agents/system_prompts.py:253-384]()

## Web Navigation Prompts

### SYSTEM_MINIWOB_PROMPT

**Purpose**: Guide agent through simplified MiniWoB web tasks.

**Structure** (from `rllm/agents/system_prompts.py`):

**Action format**:
```
Thought: {Brief analysis}
Action: ```{JSON action}```
```

**Key instructions**:
- Elements have numerical labels in corners
- One action per iteration, no repetition
- Handle pop-ups with GoBack
- Date filtering strategies provided

**Variant**: `SYSTEM_MINIWOB_PROMPT_WITHOUT_THOUGHT` omits Thought field for faster inference.

**Sources:** [rllm/agents/system_prompts.py:1-34]()

### SYSTEM_WEBARENA_PROMPT

**Purpose**: Complex web interaction on WebArena benchmark.

**Action Space** (lines 37-74):

| Action | Format | Description |
|--------|--------|-------------|
| `Click` | `Click [Numerical_Label]` | Click labeled element |
| `Type` | `Type [Numerical_Label]; [Content]` | Type and auto-submit (ENTER) |
| `Scroll` | `Scroll [Numerical_Label or WINDOW]; [up/down]` | Scroll element or window |
| `Wait` | `Wait` | Pause 5 seconds |
| `GoBack` | `GoBack` | Browser back button |
| `ANSWER` | `ANSWER; [content]` | Submit final answer |

**Guidelines**:
- Textbox vs. search button distinction
- Use simple search terms
- One action per step
- Report "N/A" if unsolvable
- OpenStreetMap: Click directions button before entering locations

**Output format**: Same as MiniWoB (Thought + Action).

**Sources:** [rllm/agents/system_prompts.py:37-74]()


## Prompt Lifecycle and Integration

**Flow from Storage to Execution**:

```mermaid
sequenceDiagram
    participant Prompts as "system_prompts.py<br/>(module-level constants)"
    participant Dataset as "Dataset Preprocessing<br/>(scripts/data/)"
    participant AgentInit as "SWEAgent.__init__()<br/>BrowserGymAgent.__init__()"
    participant AgentReset as "agent.reset()"
    participant Messages as "agent.messages: list"
    participant Update as "agent.update_from_env()"
    participant Inference as "RolloutEngine.generate()"
    
    Prompts->>Dataset: Import constants
    Dataset->>Dataset: Format user template with data
    Note over Dataset: user_prompt = SWE_USER_PROMPT.format(<br/>problem_statement=issue_text)
    
    Dataset->>AgentInit: Pass formatted prompts
    AgentInit->>AgentInit: Select prompts based on config
    Note over AgentInit: if use_fn_calling:<br/>    system_prompt = SWE_SYSTEM_PROMPT_FN_CALL<br/>else:<br/>    system_prompt = SWE_SYSTEM_PROMPT
    
    AgentReset->>Messages: Initialize with system message
    Note over Messages: [{"role": "system", "content": self.system_prompt}]
    
    Update->>Messages: Append user message (first step only)
    Note over Messages: Format template with problem_statement
    
    Update->>Messages: Append observations (subsequent steps)
    Note over Messages: Direct observation text
    
    Inference->>Messages: Read for LLM input
    Messages-->>Inference: Return messages list
```

**Key Code Entities**:

1. **Prompt Selection** in `SWEAgent.__init__()`:
```python
# Lines 62-73 in rllm/agents/swe_agent.py
self.system_prompt = SWE_SYSTEM_PROMPT_FN_CALL if use_fn_calling else SWE_SYSTEM_PROMPT
if scaffold == "sweagent":
    self.system_prompt = SWEAGENT_SYSTEM_PROMPT
```

2. **Message Initialization** in `agent.reset()`:
```python
self.messages = [{"role": "system", "content": self.system_prompt}]
```

3. **User Prompt Formatting** (first step only) in `update_from_env()`:
```python
# Only on first environment interaction
if len(self.messages) == 1:  # Only system message present
    observation = self.user_prompt_template.format(problem_statement=observation)
```

**Sources:** [rllm/agents/swe_agent.py:62-73](), [rllm/agents/swe_agent.py:103-131]()

## Prompt Selection Logic

**SWEAgent Prompt Selection by Configuration**:

```mermaid
graph TB
    Init["SWEAgent.__init__(<br/>use_fn_calling: bool,<br/>scaffold: str)"]
    
    subgraph "Decision Tree"
        Q1{"scaffold == 'sweagent'?"}
        Q2{"use_fn_calling?"}
    end
    
    subgraph "System Prompt Assignment"
        SWEAGENT_SYS["self.system_prompt =<br/>SWEAGENT_SYSTEM_PROMPT"]
        FN_SYS["self.system_prompt =<br/>SWE_SYSTEM_PROMPT_FN_CALL"]
        XML_SYS["self.system_prompt =<br/>SWE_SYSTEM_PROMPT"]
    end
    
    subgraph "User Template Assignment"
        SWEAGENT_USR["self.user_prompt_template =<br/>SWEAGENT_USER_PROMPT"]
        FN_USR["self.user_prompt_template =<br/>SWE_USER_PROMPT_FN_CALL"]
        XML_USR["self.user_prompt_template =<br/>SWE_USER_PROMPT"]
    end
    
    Init --> Q1
    Q1 -->|"Yes"| SWEAGENT_SYS
    Q1 -->|"No"| Q2
    Q2 -->|"True"| FN_SYS
    Q2 -->|"False"| XML_SYS
    
    SWEAGENT_SYS --> SWEAGENT_USR
    FN_SYS --> FN_USR
    XML_SYS --> XML_USR
```

**Code Implementation** (from `rllm/agents/swe_agent.py:62-73`):
```python
def __init__(self, ..., use_fn_calling: bool = False, scaffold: str = "r2egym"):
    # System prompt selection
    self.system_prompt = SWE_SYSTEM_PROMPT_FN_CALL if use_fn_calling else SWE_SYSTEM_PROMPT
    if scaffold == "sweagent":
        self.system_prompt = SWEAGENT_SYSTEM_PROMPT
    
    # User prompt template selection
    self.user_prompt_template = SWE_USER_PROMPT_FN_CALL if use_fn_calling else SWE_USER_PROMPT
    if scaffold == "sweagent":
        self.user_prompt_template = SWEAGENT_USER_PROMPT
```

**Configuration Matrix**:

| `use_fn_calling` | `scaffold` | System Prompt | User Template |
|------------------|------------|---------------|---------------|
| `True` | `"r2egym"` | `SWE_SYSTEM_PROMPT_FN_CALL` | `SWE_USER_PROMPT_FN_CALL` |
| `False` | `"r2egym"` | `SWE_SYSTEM_PROMPT` | `SWE_USER_PROMPT` |
| `True` | `"sweagent"` | `SWEAGENT_SYSTEM_PROMPT` | `SWEAGENT_USER_PROMPT` |
| `False` | `"sweagent"` | `SWEAGENT_SYSTEM_PROMPT` | `SWEAGENT_USER_PROMPT` |

**Note**: `scaffold` parameter overrides `use_fn_calling` for sweagent mode.

**Sources:** [rllm/agents/swe_agent.py:62-73]()

## Template Variable Substitution

**User Prompt Templates with Runtime Formatting**:

| Template Constant | Variable | Substitution Source | Timing |
|------------------|----------|---------------------|--------|
| `SWE_USER_PROMPT` | `{problem_statement}` | GitHub issue text | First `update_from_env()` |
| `SWE_USER_PROMPT_FN_CALL` | `{problem_statement}` | GitHub issue text | First `update_from_env()` |
| `SWEAGENT_USER_PROMPT` | `{problem_statement}` | GitHub issue text | First `update_from_env()` |

**Formatting Stages**:

1. **Dataset Preparation** (optional preprocessing):
```python
# In scripts/data/swe_dataset.py
formatted_prompt = SWE_USER_PROMPT.format(problem_statement=entry["problem_statement"])
```

2. **Agent Initialization** (template storage):
```python
# In rllm/agents/swe_agent.py:72-73
self.user_prompt_template = SWE_USER_PROMPT  # Unformatted template
```

3. **First Environment Interaction** (runtime formatting):
```python
# In rllm/agents/swe_agent.py:111-113
if len(self.messages) == 1:  # Only system message exists
    observation = self.user_prompt_template.format(problem_statement=observation)
```

**Dynamic Augmentations** (appended to observations):

| Condition | Appended Text | Purpose |
|-----------|--------------|---------|
| `max_steps - current_step < 5` | `"\nSteps Remaining: {n}"` | Warn approaching step limit |
| `total_tokens > 28000` | `"\nYou are running out of tokens..."` | Token limit warning |

**Implementation**:
```python
# In rllm/agents/swe_agent.py:103-122
if self.max_steps - self.cur_step < 5:
    observation += f"\nSteps Remaining: {self.max_steps - self.cur_step}"

if total_tokens > TOKEN_WARNING_THRESHOLD:  # 28000
    observation += "\nYou are running out of tokens. Please submit your answer NOW."
```

**Sources:** [rllm/agents/swe_agent.py:103-122](), [rllm/agents/swe_agent.py:62-73]()

## Response Parsing by Format

**Parsing Logic for Different Prompt Formats**:

```mermaid
graph TB
    Response["Model Response<br/>(completion object)"]
    
    subgraph "Function Calling Parser"
        parse_oai["parse_oai_response(response)"]
        ExtractToolCall["response.choices[0].message.tool_calls"]
        FnName["function_name = tool_calls[0].function.name"]
        FnArgs["arguments = json.loads(tool_calls[0].function.arguments)"]
        CreateFnAction["SWEAction(function_name, **arguments)"]
    end
    
    subgraph "XML Parser"
        parse_xml["parse_xml_response(text)"]
        RegexSearch["re.search(r'<function=.*?</function>', text, DOTALL)"]
        ExtractThought["thought = text before <function>"]
        ExtractXMLBlock["action_str = <function>...</function>"]
        ParseXMLAction["SWEAction.from_string(action_str)"]
    end
    
    Branch{"use_fn_calling?"}
    
    ThoughtActionTuple["Return (thought: str, action: SWEAction)"]
    
    Response --> Branch
    
    Branch -->|"True"| parse_oai
    parse_oai --> ExtractToolCall
    ExtractToolCall --> FnName
    ExtractToolCall --> FnArgs
    FnName --> CreateFnAction
    FnArgs --> CreateFnAction
    
    Branch -->|"False"| parse_xml
    parse_xml --> RegexSearch
    RegexSearch --> ExtractThought
    RegexSearch --> ExtractXMLBlock
    ExtractXMLBlock --> ParseXMLAction
    
    CreateFnAction --> ThoughtActionTuple
    ExtractThought --> ThoughtActionTuple
    ParseXMLAction --> ThoughtActionTuple
```

**Parser Functions** (from `rllm/agents/swe_agent.py`):

1. **parse_oai_response()** (lines 16-37):
```python
def parse_oai_response(response):
    tool_calls = response.choices[0].message.tool_calls
    if tool_calls:
        function_name = tool_calls[0].function.name
        arguments = json.loads(tool_calls[0].function.arguments)
        return "", SWEAction(function_name, **arguments)
```

2. **parse_xml_response()** (lines 40-55):
```python
def parse_xml_response(text):
    match = re.search(r"<function=.*?</function>", text, re.DOTALL)
    if match:
        thought = text[:match.start()].strip()
        action_str = match.group(0)
        return thought, SWEAction.from_string(action_str)
```

**Format Examples**:

**XML Format**:
```xml
Let me search for the bug.

<function=search>
<parameter=search_term>process_data</parameter>
<parameter=path>src/</parameter>
</function>
```

**Function Calling Format**:
```json
{
  "tool_calls": [{
    "function": {
      "name": "search",
      "arguments": "{\"search_term\": \"process_data\", \"path\": \"src/\"}"
    }
  }]
}
```

**Sources:** [rllm/agents/swe_agent.py:16-55]()

## First-Step vs. Subsequent-Step Behavior

**User Prompt Application Pattern**:

The user prompt template is formatted with `problem_statement` **only on the first interaction**. Subsequent steps append raw observations.

```mermaid
graph TB
    subgraph "Agent Initialization"
        Init["agent = SWEAgent(...)"]
        StoreTemplate["self.user_prompt_template = SWE_USER_PROMPT"]
    end
    
    subgraph "agent.reset()"
        InitMessages["self.messages = []"]
        AppendSystem["messages.append({'role': 'system', 'content': system_prompt})"]
    end
    
    subgraph "First update_from_env(obs)"
        CheckLen1{"len(messages) == 1?"}
        FormatTemplate["obs = template.format(problem_statement=obs)"]
        AppendUser1["messages.append({'role': 'user', 'content': obs})"]
    end
    
    subgraph "Subsequent update_from_env(obs)"
        CheckLen2{"len(messages) == 1?"}
        AppendDirect["messages.append({'role': 'user', 'content': obs})"]
    end
    
    Init --> StoreTemplate
    StoreTemplate --> InitMessages
    InitMessages --> AppendSystem
    
    AppendSystem --> CheckLen1
    CheckLen1 -->|"Yes (first step)"| FormatTemplate
    FormatTemplate --> AppendUser1
    
    AppendUser1 --> CheckLen2
    CheckLen2 -->|"No (subsequent)"| AppendDirect
    AppendDirect --> CheckLen2
```

**Code Implementation** (from `rllm/agents/swe_agent.py:103-131`):

```python
def update_from_env(self, observation: str, ...):
    # First step: format with template
    if len(self.messages) == 1:  # Only system message
        observation = self.user_prompt_template.format(problem_statement=observation)
    
    # All steps: append dynamic warnings
    if self.max_steps - self.cur_step < 5:
        observation += f"\nSteps Remaining: {self.max_steps - self.cur_step}"
    
    # Append to messages
    self.messages.append({"role": "user", "content": observation})
```

**Message Structure Evolution**:

| Step | Messages Length | Content |
|------|----------------|---------|
| After `reset()` | 1 | `[{"role": "system", "content": SWE_SYSTEM_PROMPT}]` |
| After first `update_from_env()` | 2 | System + formatted user prompt with workflow |
| After second `update_from_env()` | 3+ | System + formatted prompt + raw observation |
| After N steps | 2N+1 | System + formatted prompt + (obs + model response) pairs |

**Sources:** [rllm/agents/swe_agent.py:103-131]()

## Common Prompt Design Patterns

**1. Two-Stage Output Format**

Math verification and classification prompts require structured responses:

| Prompt | Stage 1 | Stage 2 |
|--------|---------|---------|
| `ORM_PROMPT` | Explanation of equivalence reasoning | `[[YES]]` or `[[NO]]` |
| `FILTER_PROOF_PROMPT` | Justification of category | `[[1]]`, `[[2]]`, or `[[3]]` |
| `DEEPSEEK_MATH_SYSTEM_PROMPT` | Step-by-step solution | `\boxed{answer}` |

**2. XML-Style Function Encoding**

SWE prompts use XML for structured tool calls (enables regex parsing without JSON ambiguity):

```xml
<function=function_name>
<parameter=param1>value1</parameter>
<parameter=param2>multi-line
value</parameter>
</function>
```

**3. Few-Shot Examples**

Complex prompts include extensive examples:
- `ORM_PROMPT`: 7 examples (4 YES, 3 NO cases)
- `MATH_DIFFICULTY_PROMPT`: 80+ problems with difficulty labels
- `FILTER_PROOF_PROMPT`: 10 examples across 3 categories

**4. Negative Instructions**

Prompts specify prohibited actions:
- "STRICTLY Avoid repeating the same action" (WebArena)
- "Do NOT include 'testbed/' in relative paths" (SWE)
- "Don't interact with useless web elements like Login" (WebArena)

**5. Runtime Augmentation**

Static prompts + dynamic content:
- Steps remaining: `f"\nSteps Remaining: {n}"`
- Token warnings: `"\nYou are running out of tokens..."`
- Context-specific hints based on agent state

**Sources:** [rllm/system_prompts.py:1-318](), [rllm/agents/system_prompts.py:1-404](), [rllm/agents/swe_agent.py:103-122]()

## Extensibility and Customization

The prompt system is designed for extension:

1. **New Domain Prompts**: Add new constants to `system_prompts.py` or `agents/system_prompts.py`
2. **Agent Integration**: Modify agent `__init__` to select new prompts based on config flags
3. **Template Variables**: Define new placeholder variables in prompt strings
4. **Response Parsing**: Add parsing functions for new output formats

The decoupling of prompt storage, agent logic, and response parsing enables independent evolution of each component.

**Sources:** [rllm/system_prompts.py:1-231](), [rllm/agents/system_prompts.py:1-404](), [rllm/agents/swe_agent.py:62-73]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/dataset_types.py](rllm/data/dataset_types.py)
- [rllm/data/utils.py](rllm/data/utils.py)
- [rllm/rewards/__init__.py](rllm/rewards/__init__.py)
- [rllm/rewards/code_reward.py](rllm/rewards/code_reward.py)
- [rllm/rewards/math_reward.py](rllm/rewards/math_reward.py)
- [rllm/rewards/reward_types.py](rllm/rewards/reward_types.py)
- [scripts/data/code_dataset.py](scripts/data/code_dataset.py)

</details>



## Purpose and Scope

This document provides an overview of RLLM's data management infrastructure, which handles the complete pipeline from raw problem datasets to training-ready data structures. The system supports multiple domains (code, math, web) and standardizes diverse data sources into a unified format for reinforcement learning training.

For details on specific preprocessing pipelines and dataset schemas, see [Dataset Preparation](#6.1). For information about dataset type enumerations and configuration classes, see [Dataset Types and Formats](#6.2). For details on how trajectories are assembled and transformed for training, see [Trajectory Processing](#6.3).

## Data Pipeline Architecture

The data management system consists of three main stages: raw data ingestion, standardization to parquet format, and runtime loading with transformation.

```mermaid
graph TB
    subgraph "Stage 1: Raw Data Sources"
        MathSources["Math Sources<br/>AIME, AMC, MATH<br/>GSM8K, OMNI_MATH"]
        CodeSources["Code Sources<br/>TACO, APPS, LeetCode<br/>LiveCodeBench, CodeForces"]
        WebSources["Web Sources<br/>GAIA"]
    end
    
    subgraph "Stage 2: Preprocessing & Standardization"
        PreprocessScript["Preprocessing Scripts<br/>scripts/data/code_dataset.py<br/>scripts/data/math_dataset.py"]
        
        MathSources --> PreprocessScript
        CodeSources --> PreprocessScript
        WebSources --> PreprocessScript
        
        PreprocessScript --> StandardSchema["Standard Schema<br/>data_source, prompt, ability<br/>reward_model, extra_info"]
    end
    
    subgraph "Stage 3: Parquet Storage"
        StandardSchema --> TrainParquet["Training Parquets<br/>train_taco.parquet<br/>train_livecodebench.parquet<br/>deepscaler_code.parquet"]
        StandardSchema --> TestParquet["Test Parquets<br/>test_livecodebench.parquet<br/>test_humanevalplus.parquet"]
    end
    
    subgraph "Stage 4: Runtime Loading"
        TrainParquet --> LoadDataset["load_dataset()<br/>rllm/data/utils.py"]
        TestParquet --> LoadDataset
        
        DatasetConfig["DatasetConfig<br/>datasets, weights<br/>batch_size"]
        
        LoadDataset --> DataLoader["DataLoader<br/>Batch sampling<br/>Weighted mixing"]
        DatasetConfig --> DataLoader
    end
    
    subgraph "Stage 5: Training Integration"
        DataLoader --> TaskInfo["task_info dict<br/>problem, data_source<br/>ground_truth"]
        
        TaskInfo --> AgentEnv["Agent/Environment<br/>Trajectory generation"]
        TaskInfo --> RewardFn["RewardFunction<br/>Evaluation"]
    end
    
    style StandardSchema fill:#f9f9f9
    style DataLoader fill:#f9f9f9
    style TaskInfo fill:#f9f9f9
```

**Sources:** [scripts/data/code_dataset.py](), [rllm/data/utils.py](), [rllm/data/dataset_types.py]()

## Dataset Organization

RLLM organizes datasets into a hierarchical structure based on training vs. testing split and problem domain.

### Directory Structure

```
rllm/data/
├── train/
│   ├── math/
│   │   ├── aime.json
│   │   ├── amc.json
│   │   ├── math.json
│   │   └── gsm8k.json
│   ├── code/
│   │   ├── taco.json
│   │   ├── apps.json
│   │   └── livecodebench.json
│   └── web/
│       └── gaia.json
└── test/
    ├── math/
    ├── code/
    └── web/
```

### Dataset Enumeration System

RLLM uses Python enums to define available datasets, organized by domain and split. The `TrainDataset` and `TestDataset` classes in [rllm/data/dataset_types.py:6-56]() define all supported datasets:

| Domain | Training Datasets | Test Datasets |
|--------|------------------|---------------|
| **Math** | AIME, AMC, MATH, GSM8K, OMNI_MATH, NUMINA_OLYMPIAD | AIME, AMC, MATH, GSM8K, MINERVA, OLYMPIAD_BENCH |
| **Code** | TACO, APPS, CODEFORCES, LIVECODEBENCH, LEETCODE, PRIMEINTELLECT, KODCODE | TACO, CODEFORCES, LIVECODEBENCH, LEETCODE, HUMANEVALPLUS |
| **Web** | GAIA | GAIA |

**Sources:** [rllm/data/dataset_types.py:6-56]()

## Standard Data Schema

All datasets are standardized to a common parquet schema during preprocessing. This enables uniform handling across different data sources and domains.

### Core Schema Fields

```mermaid
graph LR
    subgraph "Standard Record Schema"
        DataSource["data_source<br/>string<br/>e.g. 'taco', 'aime'"]
        Prompt["prompt<br/>list of messages<br/>[{role, content}]"]
        Ability["ability<br/>string<br/>'code' or 'math'"]
        RewardModel["reward_model<br/>dict<br/>{style, ground_truth}"]
        ExtraInfo["extra_info<br/>dict<br/>split, index, reference"]
    end
    
    DataSource --> RecordDict["Complete Record<br/>Dict[str, Any]"]
    Prompt --> RecordDict
    Ability --> RecordDict
    RewardModel --> RecordDict
    ExtraInfo --> RecordDict
    
    RecordDict --> ParquetFile["Parquet File<br/>train_*.parquet<br/>test_*.parquet"]
    
    style RecordDict fill:#f9f9f9
```

**Sources:** [scripts/data/code_dataset.py:55-67]()

### Schema Field Specifications

The preprocessing pipeline in [scripts/data/code_dataset.py:35-67]() creates records with the following structure:

- **`data_source`** (str): Identifier for the original dataset (e.g., "taco", "livecodebench", "aime")
- **`prompt`** (list): List of message dictionaries with `role` and `content` keys, formatted for LLM consumption
- **`ability`** (str): Problem domain ("code" or "math")
- **`reward_model`** (dict): Contains:
  - `style`: Always "rule" (rule-based evaluation)
  - `ground_truth`: JSON-encoded test cases or expected answers
- **`extra_info`** (dict): Metadata including:
  - `split`: "train" or "test"
  - `index`: Position in original dataset
  - `reference`: Optional reference solution
  - `task`: Complete task dictionary for reward computation

**Sources:** [scripts/data/code_dataset.py:55-67]()

## Data Loading Infrastructure

### Dataset Configuration

The `DatasetConfig` class in [rllm/data/dataset_types.py:69-125]() manages dataset selection and mixing during training.

```python
@dataclass
class DatasetConfig:
    datasets: list[Dataset] | list[str] | str
    dataset_weights: list[float]
    dataloader_batch_size: int = 8
```

**Key Features:**
- Accepts dataset names as strings or enum values
- Automatically converts string names to corresponding `TrainDataset` or `TestDataset` enums
- Supports weighted sampling for multi-dataset training
- Validates weights match number of datasets

**Sources:** [rllm/data/dataset_types.py:69-125]()

### Dataset Loading Function

The `load_dataset()` function in [rllm/data/utils.py:11-64]() provides the primary interface for loading preprocessed datasets:

```mermaid
graph TB
    EnumInput["Dataset Enum<br/>TrainDataset.Code.TACO<br/>TestDataset.Math.AIME"]
    
    EnumInput --> ExtractInfo["Extract Metadata<br/>dataset_name = enum.value.lower()<br/>category = enum.__class__.__name__<br/>data_dir = 'train' or 'test'"]
    
    ExtractInfo --> BuildPath["Construct Path<br/>rllm/data/{data_dir}/{category}/{name}.json"]
    
    BuildPath --> LoadJSON["Load JSON File<br/>json.load(f)"]
    
    LoadJSON --> ReturnList["Return List[Dict[str, Any]]<br/>Each dict is one problem"]
    
    style BuildPath fill:#f9f9f9
```

**Usage Example:**
```python
from rllm.data.dataset_types import TrainDataset
from rllm.data.utils import load_dataset

# Load TACO training dataset
taco_data = load_dataset(TrainDataset.Code.TACO)
# Returns: List[Dict] with standardized schema
```

**Sources:** [rllm/data/utils.py:11-64]()

## Reward System Integration

The data management system integrates closely with the reward evaluation infrastructure. Each dataset record contains the information needed for reward computation.

### Task Information Flow

```mermaid
graph LR
    ParquetRecord["Parquet Record<br/>data_source, prompt<br/>reward_model.ground_truth"]
    
    ParquetRecord --> ExtractTask["Extract task_info<br/>from extra_info.task"]
    
    ExtractTask --> TaskInfoDict["task_info dict<br/>{problem, data_source,<br/>problem_type, ground_truth}"]
    
    TaskInfoDict --> RewardInput["RewardInput<br/>task_info + action"]
    
    RewardInput --> DispatchReward{Reward Type<br/>Dispatch}
    
    DispatchReward -->|CODE| RewardCodeFn["RewardCodeFn<br/>rllm/rewards/code_reward.py"]
    DispatchReward -->|MATH| RewardMathFn["RewardMathFn<br/>rllm/rewards/math_reward.py"]
    
    RewardCodeFn --> RewardOutput["RewardOutput<br/>{reward, is_correct, metadata}"]
    RewardMathFn --> RewardOutput
    
    style TaskInfoDict fill:#f9f9f9
    style RewardOutput fill:#f9f9f9
```

**Sources:** [rllm/rewards/code_reward.py:408-471](), [rllm/rewards/math_reward.py:29-94](), [rllm/rewards/reward_types.py]()

### Reward Configuration

The `RewardConfig` class in [rllm/rewards/reward_types.py:10-35]() defines parameters for reward computation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `correct_reward` | float | 1.0 | Reward for correct answers |
| `incorrect_reward` | float | 0.0 | Reward for incorrect answers |
| `format_error_reward` | float | 0.0 | Reward for format violations |
| `unk_error_reward` | float | 0.0 | Reward for unknown errors |
| `toolcall_bonus` | float | 0.5 | Bonus for using tools correctly |
| `use_together_code_interpreter` | bool | False | Use external code execution service |

**Sources:** [rllm/rewards/reward_types.py:10-35]()

## Domain-Specific Data Handling

### Code Domain

Code datasets require special handling for test case formatting and execution. The preprocessing pipeline in [scripts/data/code_dataset.py]() handles multiple test case formats:

**Test Case Format Variations:**

1. **TACO/APPS Format** (dict with lists):
   ```json
   {
     "inputs": ["1 2\n3 4", "5 6\n7 8"],
     "outputs": ["7", "13"]
   }
   ```

2. **LiveCodeBench/CodeForces Format** (list of dicts):
   ```json
   [
     {"input": "1 2\n3 4", "output": "7"},
     {"input": "5 6\n7 8", "output": "13"}
   ]
   ```

3. **LeetCode Format** (functional tests):
   ```json
   {
     "functional": "assert solution.func(input) == expected"
   }
   ```

The `postprocess_lcb_sample()` function in [rllm/rewards/code_reward.py:151-170]() normalizes these formats. For function-based tests, metadata includes the `func_name` field extracted during preprocessing [scripts/data/code_dataset.py:39-46]().

**Sources:** [scripts/data/code_dataset.py:35-67](), [rllm/rewards/code_reward.py:151-170]()

### Math Domain

Math datasets store ground truth answers in various formats (strings, numbers, lists). The `RewardMathFn` in [rllm/rewards/math_reward.py:29-94]() handles:

- Single answers: `"42"` or `42`
- Multiple valid answers: `["10", "x^4 - 2*x^3 + 24"]`
- LaTeX-formatted answers: `"\\boxed{42}"`

The preprocessing pipeline stores these directly in the `ground_truth` field, and the reward function normalizes them at evaluation time using `extract_answer()` for LaTeX expressions.

**Sources:** [rllm/rewards/math_reward.py:29-94]()

## Data Flow Through Training

The complete data flow from parquet files to model updates follows this sequence:

```mermaid
graph TB
    subgraph "Data Loading"
        Parquet["Parquet Files<br/>train_*.parquet"]
        Parquet --> DataLoader["DataLoader<br/>Weighted sampling<br/>Batch creation"]
    end
    
    subgraph "Episode Generation"
        DataLoader --> BatchTasks["Batch of Tasks<br/>List[task_info]"]
        BatchTasks --> EnvInit["Environment<br/>Initialization"]
        EnvInit --> AgentRollout["Agent Rollout<br/>Generate trajectories"]
    end
    
    subgraph "Reward Computation"
        AgentRollout --> Trajectories["Trajectories<br/>Actions + observations"]
        Trajectories --> RewardEval["RewardFunction<br/>Evaluate actions"]
        BatchTasks --> RewardEval
        RewardEval --> RewardedTrajectories["Trajectories + Rewards"]
    end
    
    subgraph "Training Data"
        RewardedTrajectories --> TrajectoryProcess["Trajectory Processing<br/>Tokenization, masking<br/>See page 6.3"]
        TrajectoryProcess --> DataProto["DataProto<br/>Training-ready tensors"]
        DataProto --> PPOUpdate["PPO Update<br/>Actor/Critic"]
    end
    
    style DataLoader fill:#f9f9f9
    style RewardEval fill:#f9f9f9
    style DataProto fill:#f9f9f9
```

**Key Steps:**

1. **Data Loading**: Parquet files are loaded and batched according to `DatasetConfig` weights
2. **Episode Generation**: Tasks initialize environments, agents generate trajectories (see [Agent Execution Engine](#2.2))
3. **Reward Computation**: `RewardFunction` evaluates agent actions against `ground_truth` from task_info
4. **Training Data**: Trajectories are transformed into `DataProto` objects (see [Trajectory Processing](#6.3))
5. **Model Updates**: PPO algorithm uses DataProto for actor/critic updates (see [Training Backends](#3))

**Sources:** Based on overall system architecture from diagrams and [scripts/data/code_dataset.py](), [rllm/data/utils.py](), [rllm/rewards/code_reward.py](), [rllm/rewards/math_reward.py]()

## LiveCodeBench Special Handling

LiveCodeBench requires special prompt formatting to ensure proper code generation. The `fetch_live_code_bench_system_prompt()` function in [rllm/data/utils.py:66-76]() adds:

- Generic system message from `LCB_SYSTEM_MESSAGE_GENERIC`
- Format instructions (`LCB_FORMATTING_MESSAGE_WITH_STARTER_CODE` or `LCB_FORMATTING_WITHOUT_STARTER_CODE`)
- Starter code template when provided
- Code block delimiters for output parsing

This preprocessing happens during dataset preparation [scripts/data/code_dataset.py:50-52]() and ensures the model generates code in the expected format.

**Sources:** [rllm/data/utils.py:66-76](), [scripts/data/code_dataset.py:50-52]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/dataset_types.py](rllm/data/dataset_types.py)
- [rllm/data/preprocess/code/leetcode.ipynb](rllm/data/preprocess/code/leetcode.ipynb)
- [rllm/rewards/__init__.py](rllm/rewards/__init__.py)
- [rllm/rewards/code_reward.py](rllm/rewards/code_reward.py)
- [rllm/rewards/code_utils/firejail_exec.py](rllm/rewards/code_utils/firejail_exec.py)
- [rllm/rewards/code_utils/utils.py](rllm/rewards/code_utils/utils.py)
- [rllm/rewards/math_reward.py](rllm/rewards/math_reward.py)
- [rllm/rewards/reward_types.py](rllm/rewards/reward_types.py)
- [scripts/data/code_dataset.py](scripts/data/code_dataset.py)

</details>



## Purpose and Scope

This page documents the dataset preparation pipeline that converts raw datasets from various sources (HuggingFace, local files, environment specifications) into the standardized parquet format used by rLLM's training system. The preparation scripts perform domain-specific preprocessing, apply instruction templates, and output datasets with a consistent schema that can be consumed by the training backends.

For information about the dataset type enumerations and configuration, see [Dataset Types and Formats](#6.2). For information about how trajectory data is processed during training, see [Trajectory Processing](#6.3).

---

## Dataset Preparation Pipeline

The dataset preparation pipeline follows a consistent pattern across all domains: load raw data, apply domain-specific transformations, standardize to a common schema, and save as parquet files.

### High-Level Pipeline Flow

```mermaid
flowchart LR
    subgraph "Raw Data Sources"
        HF["HuggingFace Datasets"]
        Local["Local JSON/Files"]
        EnvSpec["Environment Specifications"]
    end
    
    subgraph "Domain-Specific Scripts"
        MathScript["deepscaler_dataset.py"]
        CodeScript["gaia_dataset.py<br/>leetcode preprocessing"]
        WebScript["miniwob_dataset.py<br/>webarena_dataset.py"]
        RLScript["frozenlake_dataset.py"]
    end
    
    subgraph "Processing Steps"
        Extract["Extract Problem/Task"]
        Transform["Apply Domain Logic"]
        Standardize["Map to Standard Schema"]
    end
    
    subgraph "Output"
        Parquet["train.parquet<br/>test_{dataset}.parquet"]
        HDFS["Optional HDFS Copy"]
    end
    
    HF --> MathScript
    HF --> CodeScript
    Local --> CodeScript
    EnvSpec --> WebScript
    EnvSpec --> RLScript
    
    MathScript --> Extract
    CodeScript --> Extract
    WebScript --> Extract
    RLScript --> Extract
    
    Extract --> Transform
    Transform --> Standardize
    
    Standardize --> Parquet
    Parquet --> HDFS
```

**Sources:** [scripts/data/deepscaler_dataset.py:1-121](), [scripts/data/gaia_dataset.py:1-91](), [scripts/data/miniwob_dataset.py:1-85](), [scripts/data/webarena_dataset.py:1-87](), [scripts/data/frozenlake_dataset.py:1-66]()

---

## Standardized Dataset Schema

All prepared datasets follow a common schema with the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `data_source` | string | Dataset identifier (e.g., "deepscaler", "miniwob", "leetcode") |
| `prompt` | list[dict] | List of message dictionaries with "role" and "content" keys |
| `ability` | string | Task type: "math", "code", "web", "bfs" |
| `reward_model` | dict | Reward configuration with "style" and "ground_truth" fields |
| `extra_info` | dict | Additional metadata including "split", "index", domain-specific fields |
| `task` | dict | Task-specific information (question, ground truth, etc.) |
| `uid` | int/string | Unique identifier for the example |

### Schema Mapping by Domain

```mermaid
graph TB
    subgraph "Common Schema Fields"
        Schema["data_source<br/>prompt<br/>ability<br/>reward_model<br/>extra_info<br/>task<br/>uid"]
    end
    
    subgraph "Math Domain Mapping"
        MathRaw["problem<br/>answer"]
        MathPrompt["prompt: user message with instruction"]
        MathReward["reward_model.ground_truth: answer"]
        MathTask["task.question<br/>task.ground_truth"]
    end
    
    subgraph "Code Domain Mapping"
        CodeRaw["problem<br/>tests<br/>metadata"]
        CodePrompt["prompt: user message with problem"]
        CodeReward["reward_model.ground_truth: JSON tests"]
        CodeTask["task.question"]
    end
    
    subgraph "Web Domain Mapping"
        WebRaw["env_id"]
        WebPrompt["prompt: empty placeholder"]
        WebReward["reward_model.ground_truth: empty"]
        WebExtra["extra_info.env_id"]
    end
    
    subgraph "RL Domain Mapping"
        RLRaw["seed<br/>size<br/>p"]
        RLPrompt["prompt: empty"]
        RLReward["reward_model.ground_truth: target/numbers"]
        RLExtra["extra_info: seed, size, p"]
    end
    
    MathRaw --> MathPrompt
    MathPrompt --> Schema
    MathReward --> Schema
    MathTask --> Schema
    
    CodeRaw --> CodePrompt
    CodePrompt --> Schema
    CodeReward --> Schema
    CodeTask --> Schema
    
    WebRaw --> WebPrompt
    WebPrompt --> Schema
    WebReward --> Schema
    WebExtra --> Schema
    
    RLRaw --> RLPrompt
    RLPrompt --> Schema
    RLReward --> Schema
    RLExtra --> Schema
```

**Sources:** [scripts/data/deepscaler_dataset.py:53-66](), [scripts/data/gaia_dataset.py:46](), [scripts/data/miniwob_dataset.py:40-57](), [scripts/data/frozenlake_dataset.py:38-45]()

---

## Domain-Specific Preparation Scripts

### Math Domain: `deepscaler_dataset.py`

The math dataset preparation script processes mathematical reasoning problems from HuggingFace datasets into the standardized format.

**Key Functions:**

- **`extract_solution(solution_str: str) -> str`** [scripts/data/deepscaler_dataset.py:23-32](): Extracts the final boxed answer from a solution string using `last_boxed_only_string()` and `remove_boxed()` utilities.

- **`make_map_fn(split: str)`** [scripts/data/deepscaler_dataset.py:35-68](): Creates a processing function that:
  - Extracts the `problem` and `answer` fields from raw data
  - Adds instruction prompt: "Let's think step by step and output the final answer within \\boxed{}."
  - Constructs the standardized schema with `ability="math"` and `reward_model.style="rule"`
  - Stores ground truth in `reward_model.ground_truth` and `task.ground_truth`

**Processing Flow:**

```mermaid
flowchart TD
    Load["load_dataset(TrainDataset.Math.DEEPSCALER)"]
    ProcessTrain["Process Training Data"]
    ProcessTest["Process Test Datasets"]
    
    subgraph "Train Processing"
        ExtractTrain["Extract problem, answer"]
        AddInstruction["Add instruction prompt"]
        BuildSchema["Build standardized schema"]
    end
    
    subgraph "Test Processing"
        MultiTest["Multiple test datasets:<br/>AIME, AMC, MATH,<br/>MINERVA, OLYMPIAD_BENCH"]
        ExtractTest["Extract for each dataset"]
        SaveSeparate["Save as separate parquet files"]
    end
    
    Load --> ProcessTrain
    ProcessTrain --> ExtractTrain
    ExtractTrain --> AddInstruction
    AddInstruction --> BuildSchema
    BuildSchema --> SaveTrainParquet["train.parquet"]
    
    Load --> ProcessTest
    ProcessTest --> MultiTest
    MultiTest --> ExtractTest
    ExtractTest --> SaveSeparate
    SaveSeparate --> TestParquets["aime.parquet<br/>amc.parquet<br/>math.parquet<br/>minerva.parquet<br/>olympiad_bench.parquet"]
    
    SaveTrainParquet --> OptionalHDFS["Optional HDFS Copy"]
    TestParquets --> OptionalHDFS
```

**Command-Line Usage:**

```bash
python scripts/data/deepscaler_dataset.py \
    --local_dir ~/rllm/data \
    --hdfs_dir hdfs://path/to/data  # optional
```

**Sources:** [scripts/data/deepscaler_dataset.py:1-121]()

---

### Code Domain: `gaia_dataset.py` and LeetCode Preprocessing

Code dataset preparation handles programming problems with associated test cases.

**GAIA Dataset Script (`gaia_dataset.py`):**

- **`make_map_fn(split: str)`** [scripts/data/gaia_dataset.py:20-49](): Processing function that:
  - Extracts `problem` and `tests` fields
  - Handles metadata for LiveCodeBench problems (requires `func_name` in metadata)
  - Serializes tests as JSON in `reward_model.ground_truth`
  - Sets `ability="code"` and `reward_model.style="rule"`

**Test Structure:**

The tests field can be either:
- A single dictionary with test cases
- A list of test dictionaries

If metadata is present, it's attached to each test for dataset-specific execution strategies [scripts/data/gaia_dataset.py:34-41]().

**LeetCode Preprocessing (Jupyter Notebook):**

The LeetCode preprocessing is done in a Jupyter notebook [rllm/data/preprocess/code/leetcode.ipynb:1-111]() that:

1. Loads LeetCode datasets from HuggingFace
2. Filters bad data points [rllm/data/preprocess/code/leetcode.ipynb:28]()
3. Constructs test cases in functional format:
   ```python
   tests = {"functional": f"{entry['test']}\n\ncheck({entry['entry_point'].strip()})"}
   ```
4. Adds problem prompt with instruction
5. Saves to JSON format for further processing

**Sources:** [scripts/data/gaia_dataset.py:1-91](), [rllm/data/preprocess/code/leetcode.ipynb:1-111]()

---

### Web Navigation Domain: MiniWoB and WebArena

Web navigation datasets are environment-based, where tasks are defined by Gymnasium environment IDs rather than explicit problem statements.

**MiniWoB Dataset Script (`miniwob_dataset.py`):**

```mermaid
flowchart LR
    subgraph "Environment Discovery"
        GetEnvs["gym.envs.registry.keys()"]
        Filter["Filter: starts with 'browsergym/miniwob'"]
        Shuffle["Random shuffle (seed=42)"]
    end
    
    subgraph "Train/Test Split"
        Split["Split by train_ratio (default: 76.8%)"]
        TrainEnvs["train_envs"]
        TestEnvs["test_envs"]
    end
    
    subgraph "Data Generation"
        MapFn["make_map_fn(split)"]
        CreateRecords["Create record per env_id:<br/>- Empty prompt<br/>- ability='web'<br/>- env_id in extra_info"]
    end
    
    GetEnvs --> Filter
    Filter --> Shuffle
    Shuffle --> Split
    Split --> TrainEnvs
    Split --> TestEnvs
    TrainEnvs --> MapFn
    TestEnvs --> MapFn
    MapFn --> CreateRecords
    CreateRecords --> Parquet["train.parquet<br/>test.parquet"]
```

**Key Characteristics:**

- **Empty prompts:** [scripts/data/miniwob_dataset.py:45](). Environment-based tasks don't require explicit prompts; the goal is embedded in the environment.
- **Environment ID storage:** Each record contains `extra_info.env_id` to identify which Gymnasium environment to load [scripts/data/miniwob_dataset.py:53]().
- **Ability field:** Set to `"web"` for web navigation tasks [scripts/data/miniwob_dataset.py:48]().
- **Empty ground truth:** Reward evaluation is handled by the environment itself [scripts/data/miniwob_dataset.py:49]().

**WebArena Dataset Script (`webarena_dataset.py`):**

Follows the same pattern as MiniWoB but filters for WebArena environments:
- Filters for `"browsergym_async/webarena"` prefix [scripts/data/webarena_dataset.py:35]()
- Default train ratio of 80% [scripts/data/webarena_dataset.py:25]()
- Same schema structure with environment IDs

**Sources:** [scripts/data/miniwob_dataset.py:1-85](), [scripts/data/webarena_dataset.py:1-87]()

---

### RL Environments: FrozenLake

Classic RL environment datasets use synthetic parameters to define environment configurations.

**FrozenLake Dataset Script (`frozenlake_dataset.py`):**

```mermaid
flowchart TD
    subgraph "Parameter Generation"
        Seed["Random seed (seed=42)"]
        GenSeeds["Generate random seeds"]
        GenSizes["Generate grid sizes (2-10)"]
        GenPs["Generate success probabilities (0.6-0.85)"]
    end
    
    subgraph "Data Creation"
        Combine["Combine parameters"]
        MapFn["make_map_fn(split)"]
        CreateRecord["Create record with:<br/>- Empty prompt<br/>- ability='bfs'<br/>- env params in extra_info"]
    end
    
    Seed --> GenSeeds
    Seed --> GenSizes
    Seed --> GenPs
    GenSeeds --> Combine
    GenSizes --> Combine
    GenPs --> Combine
    Combine --> MapFn
    MapFn --> CreateRecord
    CreateRecord --> Output["train.parquet (10k examples)<br/>test.parquet (100 examples)"]
```

**Parameter Ranges:**

- **Seeds:** Random integers in [0, 100000) [scripts/data/frozenlake_dataset.py:29-30]()
- **Sizes:** Grid dimensions in [2, 10) [scripts/data/frozenlake_dataset.py:31-32]()
- **Success probabilities (p):** Float in [0.6, 0.85) [scripts/data/frozenlake_dataset.py:33-34]()

**Schema Details:**

Each record includes [scripts/data/frozenlake_dataset.py:38-45]():
- `data_source="frozenlake"`
- `ability="bfs"` (breadth-first search)
- `extra_info` contains `seed`, `size`, `p` parameters
- `uid` combines all parameters: `f"{seed}_{size}_{p}"`

**Sources:** [scripts/data/frozenlake_dataset.py:1-66]()

---

## Preprocessing Workflow Steps

### Step 1: Load Raw Data

Raw data is loaded using the `load_dataset()` utility from `rllm.data.utils`, which supports:
- HuggingFace dataset loading
- Local file loading
- Dataset type enum resolution

Example for math datasets [scripts/data/deepscaler_dataset.py:84-88]():
```python
train_datasets = [TrainDataset.Math.DEEPSCALER]
train_dataset = load_dataset(train_datasets[0])
test_datasets = [TestDataset.Math.AIME, TestDataset.Math.AMC, ...]
test_datasets_data = [load_dataset(d) for d in test_datasets]
```

### Step 2: Apply Domain-Specific Transformations

Each domain applies specific transformations:

| Domain | Transformation |
|--------|---------------|
| Math | Extract boxed answers, add step-by-step instructions |
| Code | Extract code and tests, format with markdown instructions |
| Web | Map environment IDs to records, set empty prompts |
| RL | Generate synthetic parameters, encode in extra_info |

### Step 3: Map to Standard Schema

The `make_map_fn(split)` pattern is used consistently across scripts [scripts/data/deepscaler_dataset.py:35](), [scripts/data/gaia_dataset.py:20](), [scripts/data/miniwob_dataset.py:38](), [scripts/data/frozenlake_dataset.py:36]() to create a closure that captures the split name and returns a processing function.

**Common Schema Construction:**

```python
data = {
    "data_source": "<dataset_name>",
    "prompt": [{"role": "user", "content": "<question_text>"}],
    "ability": "<task_type>",
    "reward_model": {"style": "rule", "ground_truth": "<answer>"},
    "extra_info": {"split": split, "index": idx, ...},
    "task": {"question": "<question>", ...},
    "uid": idx,
}
```

### Step 4: Save as Parquet Files

All scripts use pandas DataFrame conversion and parquet serialization [scripts/data/deepscaler_dataset.py:114-115]():

```python
train_df = pd.DataFrame(train_data)
train_df.to_parquet(os.path.join(local_dir, "train.parquet"))
```

Test datasets are often saved with descriptive names [scripts/data/deepscaler_dataset.py:109]():
```python
test_df.to_parquet(os.path.join(local_dir, f"{dataset_name}.parquet"))
```

### Step 5: Optional HDFS Distribution

For distributed training setups, datasets can be copied to HDFS [scripts/data/deepscaler_dataset.py:118-120]():

```python
if hdfs_dir is not None:
    makedirs(hdfs_dir)
    copy(src=local_dir, dst=hdfs_dir)
```

**Sources:** [scripts/data/deepscaler_dataset.py:71-121](), [scripts/data/gaia_dataset.py:52-91]()

---

## Code Execution and Sandboxing Utilities

Code datasets require special handling for test execution during reward evaluation. The preprocessing scripts prepare test cases that will be executed in sandboxed environments.

### Import Definitions

The code utilities define standard import sets for different execution contexts [rllm/rewards/code_utils/utils.py:1-134]():

- **`BASE_IMPORTS`** [rllm/rewards/code_utils/utils.py:1-36](): Core Python libraries (itertools, collections, math, etc.)
- **`BASE_LEETCODE_IMPORTS`** [rllm/rewards/code_utils/utils.py:39-97](): LeetCode-specific classes (`ListNode`, `TreeNode`) and helper functions
- **`TOGETHER_IMPORTS`** [rllm/rewards/code_utils/utils.py:99-133](): Similar to base imports but without certain dependencies

### Firejail Execution

The `code_exec_firejail()` function [rllm/rewards/code_utils/firejail_exec.py:18-72]() provides sandboxed code execution with:

**Resource Limits:**
- Maximum 32 processes [rllm/rewards/code_utils/firejail_exec.py:29]()
- Maximum 32 file handles [rllm/rewards/code_utils/firejail_exec.py:30]()
- 2MB file size limit [rllm/rewards/code_utils/firejail_exec.py:31]()
- 4GB address space limit [rllm/rewards/code_utils/firejail_exec.py:32]()
- Configurable timeout (default 30s) [rllm/rewards/code_utils/firejail_exec.py:33]()

**Execution Modes:**
1. **Inline code** (for small programs) [rllm/rewards/code_utils/firejail_exec.py:57-59]()
2. **Temporary file** (for large programs) [rllm/rewards/code_utils/firejail_exec.py:61-66]()
3. **Pytest mode** (for structured tests) [rllm/rewards/code_utils/firejail_exec.py:36-54]()

These utilities are used during reward evaluation to safely execute generated code against test cases prepared by the preprocessing scripts.

**Sources:** [rllm/rewards/code_utils/utils.py:1-134](), [rllm/rewards/code_utils/firejail_exec.py:1-73]()

---

## Directory Structure and Output Files

### Standard Directory Layout

```
data/
├── train.parquet               # Main training dataset
├── test_{dataset1}.parquet     # Test dataset 1
├── test_{dataset2}.parquet     # Test dataset 2
└── ...
```

### Domain-Specific Examples

**Math Domain:**
```
data/
├── train.parquet               # DeepScaler training data
├── aime.parquet               # AIME test problems
├── amc.parquet                # AMC test problems
├── math.parquet               # MATH dataset
├── minerva.parquet            # Minerva Math problems
└── olympiad_bench.parquet     # Olympiad problems
```

**Web Navigation:**
```
data/rllm-miniwob/
├── train.parquet              # Training environment IDs
└── test.parquet               # Test environment IDs
```

**RL Environments:**
```
data/rllm-frozenlake/
├── train.parquet              # 10,000 environment configurations
└── test.parquet               # 100 environment configurations
```

**Sources:** [scripts/data/deepscaler_dataset.py:109-115](), [scripts/data/miniwob_dataset.py:76-79](), [scripts/data/frozenlake_dataset.py:53-56]()

---

## Common Command-Line Interface

All preparation scripts follow a consistent command-line interface pattern:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--local_dir` | string | `~/rllm/data` or domain-specific | Local directory for output files |
| `--hdfs_dir` | string | `None` | Optional HDFS directory for distributed storage |
| `--train_size` | int | Domain-specific | Number of training examples (RL only) |
| `--test_size` | int | Domain-specific | Number of test examples (RL only) |
| `--train_ratio` | float | 0.8 or 0.768 | Train/test split ratio (web only) |

### Example Usage

**Math dataset:**
```bash
python scripts/data/deepscaler_dataset.py \
    --local_dir ~/rllm/data \
    --hdfs_dir hdfs://cluster/datasets/math
```

**FrozenLake dataset:**
```bash
python scripts/data/frozenlake_dataset.py \
    --local_dir ~/rllm/data/rllm-frozenlake \
    --train_size 10000 \
    --test_size 100
```

**MiniWoB dataset:**
```bash
python scripts/data/miniwob_dataset.py \
    --local_dir ~/rllm/data/rllm-miniwob \
    --train_ratio 0.768
```

**Sources:** [scripts/data/deepscaler_dataset.py:71-78](), [scripts/data/frozenlake_dataset.py:14-21](), [scripts/data/miniwob_dataset.py:21-25]()

---

## Integration with Training System

The prepared parquet files are consumed by the training system through the data loading pipeline:

```mermaid
flowchart LR
    subgraph "Dataset Preparation"
        PrepScripts["Preparation Scripts<br/>deepscaler_dataset.py<br/>gaia_dataset.py<br/>etc."]
        ParquetFiles["Parquet Files<br/>train.parquet<br/>test_*.parquet"]
    end
    
    subgraph "Data Loading"
        DataLoader["DataLoader<br/>Batch Sampling"]
        TaskConfig["Task Configuration<br/>dataset_type enum"]
    end
    
    subgraph "Training System"
        AgentTrainer["AgentTrainer"]
        ExecutionEngine["AgentExecutionEngine<br/>AgentWorkflowEngine"]
    end
    
    PrepScripts --> ParquetFiles
    ParquetFiles --> DataLoader
    TaskConfig --> DataLoader
    DataLoader --> AgentTrainer
    AgentTrainer --> ExecutionEngine
```

The standardized schema ensures that:
- The `prompt` field is used to initialize agent conversations
- The `ability` field determines which agent/environment to instantiate
- The `reward_model.ground_truth` provides evaluation criteria
- The `extra_info` contains domain-specific metadata for specialized processing

**Sources:** [scripts/data/deepscaler_dataset.py:53-66](), [scripts/data/gaia_dataset.py:46]()

---

# Page: Dataset Types and Formats

# Dataset Types and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/dataset_types.py](rllm/data/dataset_types.py)
- [rllm/data/utils.py](rllm/data/utils.py)
- [rllm/rewards/__init__.py](rllm/rewards/__init__.py)
- [rllm/rewards/code_reward.py](rllm/rewards/code_reward.py)
- [rllm/rewards/math_reward.py](rllm/rewards/math_reward.py)
- [rllm/rewards/reward_types.py](rllm/rewards/reward_types.py)
- [scripts/data/code_dataset.py](scripts/data/code_dataset.py)

</details>



## Purpose and Scope

This document describes the dataset type enumerations, standardized data formats, and configuration systems used throughout rLLM. All datasets in rLLM, regardless of domain (math, code, web, or classic RL), are converted into a uniform Parquet format with a consistent schema. This standardization allows the training pipeline to handle diverse problem types through a common interface.

For information about how datasets are loaded and used during training, see [Dataset Preparation](#6.1). For details on how reward functions evaluate dataset samples, see [Reward Function Architecture](#5.1).

---

## Dataset Type Enumerations

rLLM organizes datasets using a hierarchical enumeration system defined in [rllm/data/dataset_types.py:1-125](). The system distinguishes between training and testing datasets, with each category subdivided by domain.

### Hierarchy Structure

```mermaid
graph TB
    subgraph "TrainDataset Class"
        TrainMath["TrainDataset.Math<br/>(Enum)"]
        TrainCode["TrainDataset.Code<br/>(Enum)"]
        TrainWeb["TrainDataset.Web<br/>(Enum)"]
    end
    
    subgraph "TestDataset Class"
        TestMath["TestDataset.Math<br/>(Enum)"]
        TestCode["TestDataset.Code<br/>(Enum)"]
        TestWeb["TestDataset.Web<br/>(Enum)"]
    end
    
    subgraph "Math Datasets"
        TrainMath --> AIME["AIME"]
        TrainMath --> AMC["AMC"]
        TrainMath --> OMNI_MATH["OMNI_MATH"]
        TrainMath --> OLYMPIAD["OLYMPIAD"]
        TrainMath --> MATH["MATH"]
        TrainMath --> GSM8K["GSM8K"]
        TrainMath --> STILL["STILL"]
        TrainMath --> DEEPSCALER["DEEPSCALER"]
        
        TestMath --> TestAIME["AIME"]
        TestMath --> TestAMC["AMC"]
        TestMath --> TestMATH["MATH"]
        TestMath --> TestGSM8K["GSM8k"]
        TestMath --> MINERVA["MINERVA"]
        TestMath --> OLYMPIAD_BENCH["OLYMPIAD_BENCH"]
    end
    
    subgraph "Code Datasets"
        TrainCode --> TACO["TACO"]
        TrainCode --> APPS["APPS"]
        TrainCode --> CODEFORCES["CODEFORCES"]
        TrainCode --> LIVECODEBENCH["LIVECODEBENCH"]
        TrainCode --> PRIMEINTELLECT["PRIMEINTELLECT"]
        TrainCode --> KODCODE["KODCODE"]
        
        TestCode --> TestTACO["TACO"]
        TestCode --> TestCODEFORCES["CODEFORCES"]
        TestCode --> TestLIVECODEBENCH["LIVECODEBENCH"]
        TestCode --> HUMANEVALPLUS["HUMANEVALPLUS"]
    end
    
    subgraph "Web Datasets"
        TrainWeb --> TrainGAIA["GAIA"]
        TestWeb --> TestGAIA["GAIA"]
    end
    
    Dataset["Dataset Type Alias"] -.->|Union of| TrainMath
    Dataset -.->|Union of| TrainCode
    Dataset -.->|Union of| TrainWeb
    Dataset -.->|Union of| TestMath
    Dataset -.->|Union of| TestCode
    Dataset -.->|Union of| TestWeb
```

**Sources**: [rllm/data/dataset_types.py:6-57]()

### Dataset Type Usage

The `TrainDataset` and `TestDataset` classes contain nested enum classes for each domain:

| Class | Domain | Enum Values |
|-------|--------|-------------|
| `TrainDataset.Math` | Mathematical reasoning | AIME, AMC, OMNI_MATH, OLYMPIAD, MATH, GSM8K, STILL, DEEPSCALER |
| `TrainDataset.Code` | Code generation | TACO, APPS, CODEFORCES, LIVECODEBENCH, PRIMEINTELLECT, KODCODE |
| `TrainDataset.Web` | Web interaction | GAIA |
| `TestDataset.Math` | Math evaluation | AIME, AMC, MATH, GSM8k, MINERVA, OLYMPIAD_BENCH |
| `TestDataset.Code` | Code evaluation | TACO, CODEFORCES, LIVECODEBENCH, HUMANEVALPLUS |
| `TestDataset.Web` | Web evaluation | GAIA |

The `Dataset` type alias [rllm/data/dataset_types.py:57]() is a union of all train and test dataset types, allowing flexible type hints throughout the codebase.

**Sources**: [rllm/data/dataset_types.py:6-57]()

---

## Standardized Parquet Format

All datasets in rLLM are converted to Parquet files with a consistent schema. This standardization enables the training pipeline to handle diverse problem types uniformly.

### Schema Structure

```mermaid
graph LR
    subgraph "Parquet Record Schema"
        Record["Dataset Record"]
        
        DataSource["data_source: str<br/>(Dataset identifier)"]
        Prompt["prompt: List[Dict]<br/>(Chat messages)"]
        Ability["ability: str<br/>(Domain type)"]
        RewardModel["reward_model: Dict<br/>(Evaluation config)"]
        ExtraInfo["extra_info: Dict<br/>(Metadata)"]
        
        Record --> DataSource
        Record --> Prompt
        Record --> Ability
        Record --> RewardModel
        Record --> ExtraInfo
    end
    
    subgraph "Prompt Structure"
        Prompt --> PromptList["[<br/>  {'role': 'user',<br/>   'content': '...'},<br/>  ...<br/>]"]
    end
    
    subgraph "Reward Model Structure"
        RewardModel --> Style["style: 'rule'"]
        RewardModel --> GroundTruth["ground_truth: Any<br/>(Answer/Tests)"]
    end
    
    subgraph "Extra Info Structure"
        ExtraInfo --> Split["split: str"]
        ExtraInfo --> Index["index: int"]
        ExtraInfo --> Task["task: Dict"]
        ExtraInfo --> Other["... (domain-specific)"]
    end
```

**Sources**: [scripts/data/code_dataset.py:55-66](), [scripts/data/deepscaler_dataset.py:45-66]()

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `data_source` | string | Dataset identifier (matches enum value, e.g., "livecodebench", "aime") |
| `prompt` | list of dicts | Chat-formatted messages with `role` and `content` keys |
| `ability` | string | Domain category: "math", "code", "web", or "bfs" (for RL) |
| `reward_model` | dict | Contains `style` ("rule") and `ground_truth` (answers or test cases) |
| `extra_info` | dict | Metadata including `split`, `index`, and `task` information |
| `uid` | string/int (optional) | Unique identifier for the example |

**Sources**: [scripts/data/code_dataset.py:55-66](), [scripts/data/deepscaler_dataset.py:53-65](), [scripts/data/frozenlake_dataset.py:38-45]()

### Domain-Specific Schema Examples

#### Math Dataset Format

```json
{
  "data_source": "aime",
  "prompt": [
    {
      "role": "user",
      "content": "Solve the following problem: ... Let's think step by step and output the final answer within \\boxed{}."
    }
  ],
  "ability": "math",
  "reward_model": {
    "style": "rule",
    "ground_truth": "42"
  },
  "extra_info": {
    "split": "train",
    "index": 0,
    "task": {
      "question": "...",
      "ground_truth": "42"
    }
  },
  "uid": 0
}
```

**Sources**: [scripts/data/deepscaler_dataset.py:53-65]()

#### Code Dataset Format

```json
{
  "data_source": "livecodebench",
  "prompt": [
    {
      "role": "user",
      "content": "Write a function that ..."
    }
  ],
  "ability": "code",
  "reward_model": {
    "style": "rule",
    "ground_truth": "[{\"input\": \"...\", \"output\": \"...\", \"testtype\": \"functional\", \"metadata\": {\"func_name\": \"solve\"}}]"
  },
  "extra_info": {
    "split": "test",
    "index": 5,
    "reference": "def solve(n): ...",
    "task": {
      "data_source": "livecodebench",
      "question": "...",
      "ground_truth": "[...]"
    }
  }
}
```

**Sources**: [scripts/data/code_dataset.py:36-66]()

#### Web Navigation Dataset Format

```json
{
  "data_source": "miniwob",
  "prompt": [
    {
      "role": "user",
      "content": ""
    }
  ],
  "ability": "web",
  "reward_model": {
    "style": "rule",
    "ground_truth": ""
  },
  "extra_info": {
    "split": "train",
    "index": 12,
    "env_id": "browsergym/miniwob.click-button"
  }
}
```

**Note**: Web navigation datasets often have empty prompts and ground truths because the task specification comes from the environment itself, not from a text prompt.

**Sources**: [scripts/data/miniwob_dataset.py:38-57](), [scripts/data/webarena_dataset.py:37-57]()

#### Classic RL Environment Format

```json
{
  "data_source": "frozenlake",
  "prompt": [
    {
      "role": "user",
      "content": ""
    }
  ],
  "ability": "bfs",
  "reward_model": {
    "style": "rule",
    "ground_truth": {
      "target": 0,
      "numbers": [0, 0]
    }
  },
  "extra_info": {
    "split": "train",
    "index": 0,
    "seed": 42,
    "size": 5,
    "p": 0.75
  },
  "uid": "42_5_0.75"
}
```

**Sources**: [scripts/data/frozenlake_dataset.py:37-45]()

---

## Dataset Preparation Pipeline

Dataset preparation follows a consistent pattern across all domains, converting raw datasets into the standardized Parquet format.

### Preparation Flow

```mermaid
flowchart TD
    RawData["Raw Dataset<br/>(HuggingFace/Local)"]
    LoadDataset["load_dataset()<br/>rllm/data/utils.py"]
    ProcessFn["process_fn()<br/>(Domain-specific mapper)"]
    
    subgraph "Processing Steps"
        Extract["Extract Fields<br/>(problem, tests, answer)"]
        Transform["Transform to Schema<br/>(data_source, prompt, etc.)"]
        Enrich["Add Domain Metadata<br/>(extra_info, task)"]
    end
    
    DataFrame["pandas.DataFrame"]
    Parquet["Parquet File<br/>(train.parquet / test.parquet)"]
    
    RawData --> LoadDataset
    LoadDataset --> ProcessFn
    ProcessFn --> Extract
    Extract --> Transform
    Transform --> Enrich
    Enrich --> DataFrame
    DataFrame --> Parquet
    
    subgraph "Output Files"
        TrainFile["train.parquet<br/>train_{dataset}.parquet"]
        TestFile["test.parquet<br/>test_{dataset}.parquet"]
    end
    
    Parquet --> TrainFile
    Parquet --> TestFile
```

**Sources**: [scripts/data/code_dataset.py:25-132](), [scripts/data/deepscaler_dataset.py:35-120]()

### Preparation Script Pattern

All dataset preparation scripts follow this common pattern:

1. **Load raw datasets** using `load_dataset()` from [rllm/data/utils.py]()
2. **Define processing function** with `make_map_fn(split)` that returns a function to map each example
3. **Process examples** by iterating through raw data and applying the processing function
4. **Save to Parquet** using pandas DataFrame's `to_parquet()` method

Example pattern from [scripts/data/code_dataset.py:25-69]():

```python
def make_map_fn(split: str):
    def process_fn(example: dict[str, Any], idx: int, dataset_name=None) -> dict[str, Any] | None:
        question = example.pop("problem")
        tests = example.pop("tests")
        
        # Domain-specific transformations...
        
        data = {
            "data_source": dataset_name,
            "prompt": [{"role": "user", "content": question}],
            "ability": "code",
            "reward_model": {"style": "rule", "ground_truth": tests},
            "extra_info": {
                "split": split,
                "index": idx,
                # ...
            },
        }
        return data
    return process_fn
```

**Sources**: [scripts/data/code_dataset.py:25-69](), [scripts/data/deepscaler_dataset.py:35-68]()

### Ground Truth Format Variations

The `ground_truth` field in `reward_model` varies by domain:

| Domain | Ground Truth Format | Example |
|--------|---------------------|---------|
| Math | String or list of strings | `"42"` or `["42", "6*7"]` |
| Code (TACO/APPS) | Dictionary with inputs/outputs | `{"inputs": [...], "outputs": [...]}` |
| Code (LiveCodeBench) | List of test dictionaries | `[{"input": "...", "output": "...", "testtype": "functional"}]` |
| Code (LeetCode) | Dictionary with functional tests | `{"functional": "assert solve(...) == ..."}` |
| Web | Empty string or goal specification | `""` (task defined by environment) |
| FrozenLake | Dictionary with target/numbers | `{"target": 0, "numbers": [0, 0]}` |

**Sources**: [scripts/data/code_dataset.py:48](), [scripts/data/deepscaler_dataset.py:51](), [scripts/data/miniwob_dataset.py:49](), [scripts/data/frozenlake_dataset.py:42]()

---

## Dataset Configuration System

The `DatasetConfig` class [rllm/data/dataset_types.py:69-125]() provides a flexible system for configuring which datasets to use during training and how to weight them.

### DatasetConfig Structure

```mermaid
graph TB
    DatasetConfig["DatasetConfig"]
    
    subgraph "Configuration Fields"
        Datasets["datasets: List[Dataset] | List[str] | str"]
        Weights["dataset_weights: List[float]"]
        BatchSize["dataloader_batch_size: int"]
    end
    
    DatasetConfig --> Datasets
    DatasetConfig --> Weights
    DatasetConfig --> BatchSize
    
    subgraph "Initialization Logic"
        PostInit["__post_init__()"]
        StringToEnum["Convert strings to enum values"]
        UniformWeights["Set uniform weights if not specified"]
        Validation["Validate weights match datasets"]
    end
    
    DatasetConfig --> PostInit
    PostInit --> StringToEnum
    PostInit --> UniformWeights
    PostInit --> Validation
    
    subgraph "Example Inputs"
        SingleString["'AIME'"]
        StringList["['AIME', 'AMC']"]
        EnumList["[TrainDataset.Math.AIME]"]
    end
    
    SingleString --> Datasets
    StringList --> Datasets
    EnumList --> Datasets
```

**Sources**: [rllm/data/dataset_types.py:69-125]()

### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `datasets` | `list[Dataset]` or `list[str]` or `str` | `["AMC", "AIME"]` | Dataset(s) to use for training |
| `dataset_weights` | `list[float]` | `[0.5, 0.5]` | Sampling probability for each dataset |
| `dataloader_batch_size` | `int` | `8` | Batch size for data loading |

**Sources**: [rllm/data/dataset_types.py:72-76]()

### String to Enum Conversion

The `DatasetConfig` automatically converts string dataset names to enum values during initialization [rllm/data/dataset_types.py:78-113]():

1. **String input handling**: Accepts single strings, lists of strings, or enum values directly
2. **Enum resolution**: Searches `TrainDataset` and `TestDataset` classes to find matching enum
3. **Domain search**: Checks Math, Code, and Web sub-enums in each category
4. **Error handling**: Raises `ValueError` if dataset name not found

Example usage:

```python
# These are equivalent:
config1 = DatasetConfig(datasets="AIME")
config2 = DatasetConfig(datasets=["AIME"])
config3 = DatasetConfig(datasets=[TrainDataset.Math.AIME])

# Multiple datasets with custom weights:
config4 = DatasetConfig(
    datasets=["AIME", "AMC", "MATH"],
    dataset_weights=[0.5, 0.3, 0.2]
)
```

**Sources**: [rllm/data/dataset_types.py:78-113]()

### Weight Normalization

If `dataset_weights` is not specified or is empty, the configuration automatically assigns uniform weights [rllm/data/dataset_types.py:116-117]():

```python
if not self.dataset_weights:
    self.dataset_weights = [1.0 / len(self.datasets)] * len(self.datasets)
```

This ensures all datasets are sampled with equal probability by default.

**Sources**: [rllm/data/dataset_types.py:116-117]()

---

## Problem Dataclass

The `Problem` dataclass [rllm/data/dataset_types.py:60-66]() provides a structured representation for individual problems:

```python
@dataclass
class Problem:
    problem: str         # Question text
    solution: str        # Reference solution
    answer: str          # Ground truth answer
    difficulty: float    # Difficulty rating
    dataset: Dataset     # Source dataset enum
```

This dataclass is used internally for structured problem representation but is not the primary format for Parquet files.

**Sources**: [rllm/data/dataset_types.py:60-66]()

---

## Relationship to Reward Functions

The standardized dataset format directly supports the reward evaluation system. The `reward_model` field in each Parquet record contains the information needed by domain-specific reward functions:

```mermaid
graph LR
    ParquetRecord["Parquet Record"]
    RewardModelField["reward_model: Dict"]
    GroundTruth["ground_truth: Any"]
    
    subgraph "Reward Functions"
        CodeReward["RewardCodeFn"]
        MathReward["RewardMathFn"]
        WebReward["(Task-specific)"]
    end
    
    ParquetRecord --> RewardModelField
    RewardModelField --> GroundTruth
    
    GroundTruth -->|"Tests (JSON)"| CodeReward
    GroundTruth -->|"Answer (str)"| MathReward
    GroundTruth -->|"Goal spec"| WebReward
    
    subgraph "Evaluation"
        CodeReward --> TestExecution["Execute unit tests"]
        MathReward --> SymbolicCheck["Symbolic verification"]
        WebReward --> TaskCompletion["Task completion check"]
    end
```

The `data_source` field determines which reward function and evaluation strategy to use:

- **Math datasets** (AIME, AMC, MATH, etc.): Use `RewardMathFn` [rllm/rewards/math_reward.py:18-95]()
- **Code datasets** (TACO, LiveCodeBench, etc.): Use `RewardCodeFn` [rllm/rewards/code_reward.py:397-471]()
- **Web datasets**: Use task-specific completion checks

The `ground_truth` format matches what each reward function expects:
- Code reward expects test cases in dataset-specific formats
- Math reward expects answers as strings or lists of valid answers
- Web reward uses environment-based evaluation

**Sources**: [rllm/rewards/code_reward.py:422-462](), [rllm/rewards/math_reward.py:41-93](), [scripts/data/code_dataset.py:55-66]()

---

# Page: Trajectory Processing

# Trajectory Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/env_utils.py](rllm/environments/env_utils.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)

</details>



## Purpose and Scope

This document explains how agent-environment interactions are transformed into training-ready data structures in RLLM. Trajectory processing encompasses the data structures used to represent agent behavior (Episode, Trajectory, Step), the assembly of raw interactions into coherent sequences, tokenization strategies for converting conversations to tokens, and the final transformation into `DataProto` format for PPO training.

For information about how trajectories are initially generated through agent-environment interaction, see [Agent Execution Engine](#2.2) and [Workflow Engine](#2.3). For details on the actual training loop that consumes these processed trajectories, see [VERL Backend](#3.1).

## Core Data Structures

### Hierarchy Overview

```mermaid
graph TB
    Episode["Episode"]
    Trajectory1["Trajectory<br/>(e.g., 'solver')"]
    Trajectory2["Trajectory<br/>(e.g., 'judge')"]
    Step1["Step 0"]
    Step2["Step 1"]
    Step3["Step N"]
    
    Episode -->|"contains multiple"| Trajectory1
    Episode -->|"contains multiple"| Trajectory2
    Trajectory1 -->|"contains ordered"| Step1
    Trajectory1 -->|"contains ordered"| Step2
    Trajectory1 -->|"contains ordered"| Step3
    
    Step1 -.->|"chat_completions<br/>action<br/>reward<br/>model_output"| StepData["Step Data"]
    
    Episode -.->|"id<br/>is_correct<br/>termination_reason<br/>metrics"| EpisodeData["Episode Metadata"]
    
    Trajectory1 -.->|"name<br/>reward<br/>task"| TrajData["Trajectory Metadata"]
```

**Figure 1: Trajectory Data Structure Hierarchy**

The trajectory data model consists of three nested levels:

| Level | Purpose | Key Fields |
|-------|---------|------------|
| **Episode** | Represents a complete rollout for a single task, may contain multiple trajectories (e.g., in multi-agent workflows) | `id`, `trajectories`, `is_correct`, `termination_reason`, `metrics` |
| **Trajectory** | Represents a single agent's interaction sequence within an episode | `name`, `steps`, `reward`, `task` |
| **Step** | Represents a single agent action and environment response | `chat_completions`, `action`, `reward`, `done`, `model_output`, `mc_return` |

Sources: [rllm/agents/agent.py:10]() (referenced in imports), [rllm/engine/agent_execution_engine.py:10]()

### Step Data Structure

Each `Step` object captures a single interaction turn:

- **`chat_completions`**: List of message dictionaries representing the conversation state at this step
- **`model_output`**: Either a string response or a `ModelOutput` object containing tokenized data
- **`action`**: The action taken by the agent
- **`reward`**: The immediate reward received
- **`done`**: Boolean indicating if the trajectory terminated
- **`mc_return`**: Monte Carlo return computed for this step (filled during post-processing)
- **`info`**: Additional metadata

For workflows using the `ModelOutput` structure, steps also contain:
- **`prompt_ids`**: Tokenized prompt
- **`completion_ids`**: Tokenized model response
- **`logprobs`**: Log probabilities of generated tokens

Sources: [rllm/engine/agent_execution_engine.py:199-257](), [rllm/engine/agent_workflow_engine.py:287-346]()

### Trajectory Data Structure

A `Trajectory` aggregates multiple steps for a single agent:

- **`steps`**: Ordered list of `Step` objects
- **`reward`**: Total trajectory reward (sum of step rewards)
- **`name`**: Identifier for the trajectory (useful in multi-agent workflows, e.g., "solver" or "judge")
- **`task`**: Reference to the task specification

The trajectory reward is computed using `compute_trajectory_reward()` which sums individual step rewards. Monte Carlo returns are computed using `compute_mc_return()` with a discount factor gamma.

Sources: [rllm/environments/env_utils.py:11-47](), [rllm/engine/agent_execution_engine.py:386-389]()

### Episode Data Structure

An `Episode` represents a complete rollout, potentially containing multiple trajectories:

- **`id`**: Unique episode identifier
- **`trajectories`**: List of `Trajectory` objects (one per agent in multi-agent settings)
- **`is_correct`**: Boolean indicating task success
- **`termination_reason`**: Enum value explaining why the episode ended (e.g., `ENV_DONE`, `MAX_TURNS_EXCEEDED`, `ERROR`)
- **`metrics`**: Dictionary of workflow-specific metrics
- **`info`**: Additional metadata including error information if applicable

Sources: [rllm/engine/agent_workflow_engine.py:218-474](), [rllm/workflows/workflow.py]() (referenced for TerminationReason)

## Trajectory Assembly Modes

RLLM supports two distinct modes for trajectory generation and assembly, depending on whether stepwise advantage is enabled:

### Mode 1: Text/Conversation Format (Default)

In this mode, used when `config.rllm.stepwise_advantage.enable=False`, the entire trajectory is maintained as a conversation history. The agent's `chat_completions` property accumulates all messages throughout the episode.

```mermaid
graph LR
    subgraph "Episode Execution"
        S1["Step 1<br/>Prompt+Response"]
        S2["Step 2<br/>Prompt+Response"]
        S3["Step N<br/>Prompt+Response"]
    end
    
    subgraph "Final State"
        FinalChat["chat_completions:<br/>All messages concatenated"]
    end
    
    S1 --> S2
    S2 --> S3
    S3 --> FinalChat
    
    subgraph "Training Format"
        FinalChat --> Tokenize["tokenize_and_mask_cumulative()"]
        Tokenize --> Tokens["prompt_ids + response_ids<br/>+ response_mask"]
    end
```

**Figure 2: Text/Conversation Assembly Mode**

The final step's `chat_completions` contains the complete conversation. During transformation to `DataProto`, this is tokenized once using either `tokenize_and_mask()` (for single-turn) or `tokenize_and_mask_cumulative()` (for multi-turn).

Sources: [rllm/engine/agent_workflow_engine.py:279-312](), [rllm/parser/chat_template_parser.py:119-169]()

### Mode 2: Token Format (Stepwise)

When `config.rllm.stepwise_advantage.enable=True`, trajectories are assembled incrementally as token sequences. This mode is required for computing per-step advantages.

```mermaid
graph TB
    subgraph "Step-by-Step Collection"
        Step1["Step 1<br/>prompt_ids: [1,2,3]<br/>completion_ids: [4,5]"]
        Step2["Step 2<br/>prompt_ids: [1,2,3,4,5,6]<br/>completion_ids: [7,8]"]
        Step3["Step 3<br/>prompt_ids: [1,2,3,4,5,6,7,8,9]<br/>completion_ids: [10,11]"]
    end
    
    subgraph "Assembly Process"
        Validate["Validate cumulative<br/>consistency"]
        Assemble["assemble_steps()"]
    end
    
    subgraph "Output"
        PromptTok["prompt_tokens: [1,2,3]"]
        RespTok["response_tokens: [4,5,6,7,8,9,10,11]"]
        RespMask["response_mask: [1,1,0,1,1,0,1,1]"]
    end
    
    Step1 --> Validate
    Step2 --> Validate
    Step3 --> Validate
    Validate --> Assemble
    Assemble --> PromptTok
    Assemble --> RespTok
    Assemble --> RespMask
```

**Figure 3: Token Assembly Mode with Cumulative Validation**

The `assemble_steps()` method validates that each step's prompt is a cumulative extension of the previous step. If validation fails (due to retokenization issues), the trajectory is marked as invalid.

Sources: [rllm/engine/agent_execution_engine.py:431-492](), [rllm/trainer/verl/agent_ppo_trainer.py:176-188]()

## Tokenization Strategies

### Single-Turn Tokenization

The `tokenize_and_mask()` method handles trajectories where only the final assistant response needs to be tokenized:

```python
# From chat_template_parser.py:119-137
def tokenize_and_mask(self, messages):
    # Find last assistant message
    last_assistant_idx = max(i for i, msg in enumerate(messages) if msg["role"] == "assistant")
    
    # Tokenize everything before as prompt
    prompt = self.parse(messages[:last_assistant_idx], is_first_msg=True, add_generation_prompt=True)
    prompt_ids = self.tokenizer.encode(prompt, add_special_tokens=False)
    
    # Tokenize final assistant response
    response = self.parse([messages[last_assistant_idx]], is_first_msg=False)
    response_ids = self.tokenizer.encode(response, add_special_tokens=False)
    response_mask = [1] * len(response_ids)  # All response tokens contribute to loss
```

The response mask indicates which tokens contribute to the training loss:
- **1**: Token contributes to loss (assistant-generated content)
- **0**: Token does not contribute to loss (prompt or environment messages)

Sources: [rllm/parser/chat_template_parser.py:119-137]()

### Cumulative Multi-Turn Tokenization

The `tokenize_and_mask_cumulative()` method handles multi-step trajectories where each step's tokens must be extracted:

```python
# From chat_template_parser.py:139-169
def tokenize_and_mask_cumulative(self, messages):
    # Find first assistant message
    first_assistant_idx = next(i for i, msg in enumerate(messages) if msg["role"] == "assistant")
    
    # Initial prompt
    prompt = self.parse(messages[:first_assistant_idx], is_first_msg=True, add_generation_prompt=True)
    prompt_ids = self.tokenizer.encode(prompt, add_special_tokens=False)
    
    # Process each subsequent message
    for i in range(first_assistant_idx, len(messages)):
        is_asst = messages[i]["role"] == "assistant"
        
        if is_asst:
            response = self.parse([messages[i]], is_first_msg=False)
            ids = self.tokenizer.encode(response, add_special_tokens=False)
            response_ids.extend(ids)
            response_mask.extend([1] * len(ids))  # Assistant tokens contribute
        else:
            response = self.parse([messages[i]], is_first_msg=False, add_generation_prompt=True)
            ids = self.tokenizer.encode(response, add_special_tokens=False)
            response_ids.extend(ids)
            response_mask.extend([0] * len(ids))  # Environment tokens don't contribute
```

This approach ensures proper masking for alternating assistant and environment messages in multi-step trajectories.

Sources: [rllm/parser/chat_template_parser.py:139-169]()

### Step-by-Step Token Assembly

The `assemble_steps()` method in `AgentExecutionEngine` handles the most complex case: assembling tokens from individual steps where each step provides its own `prompt_ids` and `completion_ids`:

| Step | Prompt IDs | Completion IDs | Assembly Logic |
|------|-----------|----------------|----------------|
| 0 | [1,2,3] | [4,5] | Initial prompt: [1,2,3]<br/>Response: [4,5] (mask: [1,1]) |
| 1 | [1,2,3,4,5,6] | [7,8] | Validate: [1,2,3,4,5] matches accumulation<br/>Add [6] (mask: [0])<br/>Add [7,8] (mask: [1,1]) |
| 2 | [1,2,3,4,5,6,7,8,9] | [10,11] | Validate: [1,2,3,4,5,6,7,8] matches<br/>Add [9] (mask: [0])<br/>Add [10,11] (mask: [1,1]) |

The key validation check:
```python
# From agent_execution_engine.py:462-477
if current_prompt_ids[:len(accumulated_sequence)] != accumulated_sequence:
    # Token mismatch detected - likely retokenization issue
    logger.warning("Trajectory not cumulative, setting response_masks to all 0s")
    is_valid_trajectory = False
    break
```

If `config.rllm.filter_token_mismatch=True`, invalid trajectories have all mask values set to 0, effectively removing them from training.

Sources: [rllm/engine/agent_execution_engine.py:431-492]()

## DataProto Transformation

The final step in trajectory processing is transforming episodes into the `DataProto` format required by VERL's training infrastructure.

### Transformation Pipeline

```mermaid
graph TB
    subgraph "Input: Episodes"
        E1["Episode 1<br/>2 trajectories"]
        E2["Episode 2<br/>2 trajectories"]
        E3["Episode N<br/>2 trajectories"]
    end
    
    subgraph "Per-Episode Processing"
        ExtractSteps["Extract steps from<br/>each trajectory"]
        TokenizeSteps["Tokenize each step<br/>(if needed)"]
        ComputeRewards["Assign trajectory<br/>rewards to steps"]
    end
    
    subgraph "Batch Assembly"
        PadPrompts["Pad prompts<br/>(left pad)"]
        PadResponses["Pad responses<br/>(right pad)"]
        CreateMasks["Create attention<br/>and position masks"]
    end
    
    subgraph "Output: DataProto"
        Tensors["Tensors:<br/>input_ids<br/>attention_mask<br/>position_ids<br/>response_mask<br/>rewards"]
        NonTensors["Non-tensors:<br/>episode_ids<br/>trajectory_ids<br/>step_ids<br/>is_correct<br/>termination_reasons"]
        MetaInfo["Meta info:<br/>repeat_counts"]
    end
    
    E1 --> ExtractSteps
    E2 --> ExtractSteps
    E3 --> ExtractSteps
    
    ExtractSteps --> TokenizeSteps
    TokenizeSteps --> ComputeRewards
    
    ComputeRewards --> PadPrompts
    PadPrompts --> PadResponses
    PadResponses --> CreateMasks
    
    CreateMasks --> Tensors
    CreateMasks --> NonTensors
    ComputeRewards --> MetaInfo
```

**Figure 4: Episode to DataProto Transformation Pipeline**

Sources: [rllm/engine/agent_workflow_engine.py:218-474]()

### Key Transformation Steps

#### Step 1: Extract and Flatten

Episodes are flattened into individual training samples. Each sample represents either:
- A complete trajectory (when `stepwise_advantage.enable=False`)
- A single step within a trajectory (when `stepwise_advantage.enable=True`)

```python
# From agent_workflow_engine.py:250-361
for episode in episodes:
    for trajectory in episode.trajectories:
        if not config.rllm.stepwise_advantage.enable:
            # One sample per trajectory
            # Use last step's chat_completions or step 0's ModelOutput
            if len(trajectory.steps) > 1:
                chat_completions = trajectory.steps[-1].chat_completions
                prompt, response, mask = tokenize_and_mask_cumulative(chat_completions)
            else:
                # Single step: use ModelOutput directly
                prompt_ids = trajectory.steps[0].model_output.prompt_ids
                response_ids = trajectory.steps[0].model_output.completion_ids
        else:
            # One sample per step
            for step in trajectory.steps:
                prompt_ids = step.model_output.prompt_ids
                response_ids = step.model_output.completion_ids
```

Sources: [rllm/engine/agent_workflow_engine.py:250-361]()

#### Step 2: Padding and Masking

Prompts are left-padded to `max_prompt_length`, responses are right-padded to `max_response_length`:

```python
# From agent_workflow_engine.py:363-405
# Left-pad prompts (so recent tokens are at the end)
prompts_batch = torch.nn.utils.rnn.pad_sequence(
    [torch.flip(i, dims=[0]) for i in prompts],
    batch_first=True,
    padding_value=tokenizer.pad_token_id,
).flip(dims=[1])

# Right-pad responses
response_batch = torch.nn.utils.rnn.pad_sequence(
    responses,
    batch_first=True,
    padding_value=tokenizer.pad_token_id,
)

# Create attention mask
prompt_mask = prompt_pos >= (max_prompt_length - prompt_lengths.unsqueeze(1))
response_mask = resp_pos < response_lengths.unsqueeze(1)
attention_mask = torch.cat([prompt_mask, response_mask], dim=1)
```

Position IDs are computed based on attention mask or using special multimodal handling for vision models.

Sources: [rllm/engine/agent_workflow_engine.py:363-405]()

#### Step 3: Reward Assignment

Rewards are placed at the last non-padding response token:

```python
# From agent_workflow_engine.py:407-416
traj_rewards_batch = torch.zeros_like(response_batch, dtype=torch.float32)
step_rewards_batch = torch.zeros_like(response_batch, dtype=torch.float32)

for i, (traj_reward, step_reward) in enumerate(zip(traj_rewards, step_rewards)):
    resp_len = response_lengths[i]
    if resp_len > 0 and resp_len <= traj_rewards_batch.shape[1]:
        traj_rewards_batch[i, resp_len - 1] = traj_reward
        step_rewards_batch[i, resp_len - 1] = step_reward
```

When stepwise advantage is enabled in "per_step" mode, `step_rewards` (Monte Carlo returns) are used. In "broadcast" mode or when disabled, `traj_rewards` are used.

Sources: [rllm/engine/agent_workflow_engine.py:407-416](), [rllm/trainer/verl/agent_workflow_trainer.py:337-341]()

#### Step 4: Identifier Assignment

Each sample receives multiple identifiers for tracking:

| Identifier | Purpose | Example |
|-----------|---------|---------|
| `episode_ids` | Unique per rollout | `"abc123"` |
| `trajectory_ids` | Unique per trajectory (shared across rollouts if same task) | `"task456_solver"` |
| `step_ids` | Unique per step | `"task456_solver_step0"` |
| `batch_ids` | Unique per batch | `"uuid789"` |

These identifiers enable:
- Grouping samples from the same trajectory for advantage computation
- Tracking which samples came from which episodes for debugging
- Associating rollout log probabilities with training samples

Sources: [rllm/engine/agent_workflow_engine.py:436-449]()

#### Step 5: Metadata and Repeat Counts

Non-tensor metadata is collected:

```python
# From agent_workflow_engine.py:436-473
non_tensors = {
    "episode_ids": np.array(episode_ids),
    "trajectory_ids": np.array(trajectory_ids),
    "step_ids": np.array(step_ids),
    "step_nums": np.array(step_nums),  # Total steps in trajectory
    "is_correct": np.array(is_correct),
    "termination_reasons": np.array([x.value for x in termination_reasons]),
    "metrics": np.array(metrics),
    "is_valid": np.array(is_valid),  # For compact filtering
    "is_last_step": np.array(is_last_step),
    "is_pad_step": np.array([False] * len(episode_ids)),
    "chat_completions": np.array(chat_completions_list, dtype=object),
}
```

The `repeat_counts` in `meta_info` indicates how many samples came from each episode (used for batch reshaping):

```python
repeat_counts.append(total_steps)  # Number of samples from this episode
```

If an episode has no valid trajectories, `repeat_counts.append(0)` effectively removes it from the batch.

Sources: [rllm/engine/agent_workflow_engine.py:436-473]()

## Filtering and Validation

### Token Mismatch Filtering

When trajectories are assembled step-by-step, token mismatches can occur due to retokenization (the same text tokenized twice may yield different token IDs). The system detects this:

```python
# From agent_execution_engine.py:462-477
if current_prompt_ids[:len(accumulated_sequence)] != accumulated_sequence:
    logger.warning("Trajectory not cumulative, setting response_masks to all 0s")
    is_valid_trajectory = False
    break

# Later, if filtering is enabled
if config.rllm.filter_token_mismatch:
    response_masks = response_masks * int(is_valid_trajectory)
```

When `config.rllm.filter_token_mismatch=True`, trajectories with token mismatches have all response masks set to 0, effectively excluding them from loss computation while retaining them in the batch for shape consistency.

Sources: [rllm/engine/agent_execution_engine.py:462-492](), [rllm/trainer/config/agent_ppo_trainer.yaml:48]()

### Compact Filtering

Compact filtering removes samples based on termination reasons. This is configured via `config.rllm.compact_filtering`:

| Termination Reason | Default Behavior | Purpose |
|-------------------|------------------|---------|
| `MAX_PROMPT_LENGTH_EXCEEDED` | Mask out | Prompt too long before first step |
| `MAX_RESPONSE_LENGTH_EXCEEDED` | Mask out | Response exceeded token limit |
| `MAX_TURNS_EXCEEDED` | Mask out | Agent took too many steps |
| `TIMEOUT` | Mask out | Trajectory execution timed out |
| `ERROR` | Mask out | Exception during execution |
| `ENV_DONE` | Keep | Normal environment termination |
| `UNKNOWN` | Keep | Unknown reason |

The filtering is applied by setting `is_valid=False` for samples matching the configured criteria:

```python
# From agent_workflow_engine.py:427-435
cf = self.config.rllm.compact_filtering
is_valid = [True] * len(episode_ids)
if cf.enable:
    for i in range(len(episode_ids)):
        if (cf.mask_max_prompt_length_exceeded and termination_reason == TerminationReason.MAX_PROMPT_LENGTH_EXCEEDED) or \
           (cf.mask_error and termination_reason == TerminationReason.ERROR):
            is_valid[i] = False
```

Later in training, these samples are removed before computing advantages:

```python
# From agent_workflow_trainer.py:383-385
is_valid = batch.non_tensor_batch["is_valid"]
valid_idxs = np.where(is_valid == True)[0]
batch = batch.select_idxs(valid_idxs)
```

Sources: [rllm/engine/agent_workflow_engine.py:427-435](), [rllm/trainer/verl/agent_workflow_trainer.py:383-385](), [rllm/trainer/config/agent_ppo_trainer.yaml:53-61]()

### Overlong Trajectory Filtering

The `overlong_filter` option in `AgentExecutionEngine` masks out entire trajectories that terminate due to truncation, max steps, or timeout:

```python
# From agent_execution_engine.py:359-364
if self.overlong_filter:
    if termination_reason in ["TRUNCATION", "MAX_STEPS", "TIMEOUT"]:
        response_masks = [0] * len(response_masks)  # Mask out entire response
        masked_out = True
```

This is particularly useful when training on tasks with varying difficulty—overlong trajectories likely didn't solve the task and their partial responses may not provide useful training signal.

Sources: [rllm/engine/agent_execution_engine.py:359-384](), [rllm/trainer/verl/agent_ppo_trainer.py:84]()

## Integration with Training Pipeline

The processed `DataProto` objects flow into the training pipeline where they undergo additional transformations:

```mermaid
graph LR
    subgraph "Trajectory Processing"
        Episodes["Episodes"]
        Transform["transform_results_for_verl()"]
        DataProto["DataProto"]
    end
    
    subgraph "Training Pipeline"
        LogProbs["Compute<br/>old_log_probs"]
        RefPolicy["Compute<br/>ref_log_probs"]
        Values["Compute<br/>values (critic)"]
        Advantages["Compute<br/>advantages"]
        UpdateActor["Update<br/>actor"]
    end
    
    Episodes --> Transform
    Transform --> DataProto
    DataProto --> LogProbs
    LogProbs --> RefPolicy
    RefPolicy --> Values
    Values --> Advantages
    Advantages --> UpdateActor
```

**Figure 5: DataProto Flow in Training Pipeline**

Key operations performed on the `DataProto`:

1. **Old Log Probabilities**: The actor model computes log probabilities for the current policy on the generated responses
2. **Reference Policy**: If using KL constraints, the reference policy computes log probabilities
3. **Values**: The critic network estimates state values
4. **Advantages**: Advantage estimates are computed using the selected algorithm (GRPO, REINFORCE, or GAE)
5. **Batch Balancing**: Valid tokens are balanced across data parallel ranks for efficient gradient computation

For stepwise advantage in "broadcast" mode, the batch is split into last steps and intermediate steps, advantages are computed on last steps, then broadcast to intermediate steps before recombining.

Sources: [rllm/trainer/verl/agent_workflow_trainer.py:298-381](), [rllm/trainer/verl/agent_ppo_trainer.py:308-399]()

## Example: Complete Workflow

Here's how a simple two-step trajectory flows through the entire processing pipeline:

```mermaid
graph TB
    subgraph "1. Execution"
        A1["Agent generates<br/>Step 0: 'Let me think...'"]
        A2["Env responds<br/>'Continue'"]
        A3["Agent generates<br/>Step 1: 'The answer is 42'"]
        A4["Env responds<br/>reward=1.0, done=True"]
    end
    
    subgraph "2. Trajectory Assembly"
        T1["Trajectory object<br/>steps=[Step0, Step1]<br/>reward=1.0"]
        T2["Episode object<br/>trajectories=[traj]<br/>is_correct=True"]
    end
    
    subgraph "3. Tokenization"
        Tok1["If stepwise_advantage=False:<br/>tokenize_and_mask_cumulative()"]
        Tok2["If stepwise_advantage=True:<br/>assemble_steps()"]
    end
    
    subgraph "4. DataProto Creation"
        DP1["Tensors:<br/>input_ids=[prompt + responses]<br/>attention_mask=..."]
        DP2["Non-tensors:<br/>episode_ids=['xyz']<br/>is_correct=[True]"]
    end
    
    subgraph "5. Training"
        Train1["Compute advantages"]
        Train2["Update actor model"]
    end
    
    A1 --> A2 --> A3 --> A4
    A4 --> T1 --> T2
    T2 --> Tok1
    T2 --> Tok2
    Tok1 --> DP1
    Tok2 --> DP1
    DP1 --> DP2
    DP2 --> Train1 --> Train2
```

**Figure 6: End-to-End Trajectory Processing Example**

Sources: [rllm/engine/agent_execution_engine.py:180-429](), [rllm/engine/agent_workflow_engine.py:218-474]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [scripts/agent/webarena/run_webarena_stepwise.sh](scripts/agent/webarena/run_webarena_stepwise.sh)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Purpose and Scope

This page documents the training configuration system in rLLM, covering how training parameters are specified, organized, and propagated through the training pipeline. The configuration system uses Hydra and OmegaConf to manage hierarchical YAML configurations with CLI overrides and environment variable forwarding.

For detailed information about specific training scripts and their usage patterns, see [Training Scripts](#7.1). For configuration of the stepwise advantage feature, see [Stepwise Advantage](#7.3). For backend-specific setup and initialization, see [Training Backends](#3).

---

## Configuration Architecture Overview

The rLLM configuration system implements a three-tier hierarchy:

1. **Base YAML Configurations**: Default configuration files stored in the codebase
2. **CLI Overrides**: Runtime parameter modifications using Hydra syntax
3. **Environment Variables**: Infrastructure settings forwarded to Ray workers

This architecture provides flexibility to define sensible defaults while allowing per-experiment customization without modifying code.

### Configuration System Components

```mermaid
graph TB
    subgraph "Configuration Sources"
        YAMLBase["Base YAML Config<br/>agent_ppo_trainer.yaml<br/>tinker_rl_trainer.yaml"]
        CLIArgs["CLI Arguments<br/>Hydra dot notation<br/>data.train_batch_size=32"]
        EnvVars["Environment Variables<br/>VLLM_*, CUDA_*, NCCL_*"]
    end
    
    subgraph "Configuration Processing"
        Hydra["Hydra Framework<br/>initialize_config_module()<br/>compose()"]
        OmegaConf["OmegaConf Object<br/>Hierarchical config dict<br/>merge() operations"]
    end
    
    subgraph "Configuration Consumers"
        AgentTrainer["AgentTrainer.__init__()<br/>Accepts config object"]
        VerlBackend["VerlBackend<br/>get_ppo_ray_runtime_env()"]
        TinkerBackend["TinkerBackend<br/>Config parsing"]
    end
    
    subgraph "Runtime Environment"
        RayWorkers["Ray Worker Groups<br/>Actor, Critic, Rollout, Ref"]
        ForwardedEnv["Forwarded Environment<br/>FORWARD_PREFIXES<br/>_get_forwarded_env_vars()"]
    end
    
    YAMLBase --> Hydra
    CLIArgs --> Hydra
    Hydra --> OmegaConf
    
    OmegaConf --> AgentTrainer
    AgentTrainer --> VerlBackend
    AgentTrainer --> TinkerBackend
    
    EnvVars --> ForwardedEnv
    ForwardedEnv --> RayWorkers
    VerlBackend --> RayWorkers
```

**Configuration Flow from Sources to Runtime**

The configuration flows through several stages: Hydra loads base YAML and applies CLI overrides to create an OmegaConf object, which is passed to `AgentTrainer` and then to backend-specific trainers. Environment variables are handled separately through the Ray runtime environment system.

Sources: [rllm/trainer/verl/ray_runtime_env.py:1-78](), [examples/solver_judge/solver_judge_flow_colab.ipynb:488-635]()

---

## Configuration Sources and Hierarchy

### Base YAML Configurations

Base configuration files are stored in `rllm/trainer/config/` and define default values for all training parameters. The primary configuration file is `agent_ppo_trainer.yaml`, which serves as the foundation for most training runs.

Sources: [pyproject.toml:177]()

### CLI Overrides with Hydra

Training scripts accept CLI arguments using Hydra's dot notation syntax. This allows overriding any nested configuration field:

```bash
python3 -m rllm.trainer.verl.train_agent_ppo \
    data.train_batch_size=32 \
    actor_rollout_ref.model.path=Qwen/Qwen3-0.6B \
    actor_rollout_ref.actor.optim.lr=1e-6 \
    algorithm.adv_estimator=grpo
```

The override syntax supports:
- **Simple values**: `data.train_batch_size=32`
- **Nested fields**: `actor_rollout_ref.actor.optim.lr=1e-6`
- **List fields**: `trainer.logger=['console','wandb']`
- **Boolean values**: `actor_rollout_ref.hybrid_engine=True`
- **Null values**: `trainer.default_hdfs_dir=null`

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:15-77](), [examples/geo3k/train_geo3k.sh:5-57]()

### Programmatic Configuration

Configuration can also be created and modified programmatically using OmegaConf:

```python
from hydra import compose, initialize_config_module
from omegaconf import OmegaConf

# Load base configuration
with initialize_config_module(version_base=None, config_module="rllm.trainer.config"):
    base_config = compose(config_name="agent_ppo_trainer")

# Create overrides
overrides = OmegaConf.create({
    "data": {
        "train_batch_size": 32,
        "max_prompt_length": 1024,
    },
    "actor_rollout_ref": {
        "model": {"path": "Qwen/Qwen3-0.6B"},
    }
})

# Merge configurations
final_config = OmegaConf.merge(base_config, overrides)
```

Sources: [examples/solver_judge/solver_judge_flow_colab.ipynb:514-616]()

---

## Main Configuration Sections

### Configuration Section Structure

```mermaid
graph TB
    subgraph "Top-Level Config"
        Config["OmegaConf Config Object"]
    end
    
    subgraph "Data Section"
        DataConfig["data.*"]
        DataFields["train_files: str<br/>val_files: str<br/>train_batch_size: int<br/>val_batch_size: int<br/>max_prompt_length: int<br/>max_response_length: int<br/>dataloader_num_workers: int"]
    end
    
    subgraph "Model Section"
        ModelConfig["actor_rollout_ref.*"]
        ModelSubsections["model.*<br/>actor.*<br/>rollout.*<br/>ref.*<br/>critic.*<br/>hybrid_engine: bool"]
    end
    
    subgraph "Algorithm Section"
        AlgoConfig["algorithm.*"]
        AlgoFields["adv_estimator: str<br/>kl_ctrl.kl_coef: float<br/>mask_truncated_samples: bool<br/>clip_advantages: bool"]
    end
    
    subgraph "Trainer Section"
        TrainerConfig["trainer.*"]
        TrainerFields["total_epochs: int<br/>n_gpus_per_node: int<br/>nnodes: int<br/>logger: list<br/>project_name: str<br/>experiment_name: str<br/>test_freq: int<br/>save_freq: int"]
    end
    
    subgraph "RLLM-Specific Section"
        RLLMConfig["rllm.*"]
        RLLMSubsections["workflow.*<br/>stepwise_advantage.*<br/>rejection_sample.*<br/>compact_filtering.*"]
    end
    
    Config --> DataConfig
    Config --> ModelConfig
    Config --> AlgoConfig
    Config --> TrainerConfig
    Config --> RLLMConfig
    
    DataConfig --> DataFields
    ModelConfig --> ModelSubsections
    AlgoConfig --> AlgoFields
    TrainerConfig --> TrainerFields
    RLLMConfig --> RLLMSubsections
```

**Configuration Section Hierarchy**

The configuration is organized into five main sections, each controlling different aspects of training.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:1-77](), [examples/geo3k/train_geo3k.sh:1-57]()

### Data Configuration Section

The `data` section controls dataset loading and batching parameters:

| Field | Type | Description |
|-------|------|-------------|
| `train_files` | `str` | Path to training data parquet file |
| `val_files` | `str` | Path to validation data parquet file |
| `train_batch_size` | `int` | Number of tasks per training batch |
| `val_batch_size` | `int` | Number of tasks per validation batch |
| `max_prompt_length` | `int` | Maximum number of tokens in prompt |
| `max_response_length` | `int` | Maximum number of tokens in response |
| `dataloader_num_workers` | `int` | Number of worker processes for data loading |

Example configuration:

```yaml
data:
  train_files: data/rllm-webarena/train.parquet
  val_files: data/rllm-webarena/test.parquet
  train_batch_size: 4
  val_batch_size: 8
  max_prompt_length: 20480
  max_response_length: 10000
  dataloader_num_workers: 0
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:17-23](), [examples/solver_judge/solver_judge_flow_colab.ipynb:519-524]()

### Actor-Rollout-Reference Configuration Section

The `actor_rollout_ref` section is the largest configuration section, containing four major subsections: `model`, `actor`, `rollout`, and `ref`. This section configures the model architecture, training strategy, inference engine, and reference policy.

#### Model Subsection

| Field | Type | Description |
|-------|------|-------------|
| `path` | `str` | HuggingFace model identifier or local path |
| `enable_gradient_checkpointing` | `bool` | Enable gradient checkpointing to save memory |
| `lora_rank` | `int` | LoRA rank (0 disables LoRA) |
| `lora_alpha` | `int` | LoRA alpha parameter |
| `use_remove_padding` | `bool` | Remove padding tokens during training |

#### Actor Subsection

Controls the policy network being trained:

| Field | Type | Description |
|-------|------|-------------|
| `optim.lr` | `float` | Learning rate for actor optimizer |
| `loss_agg_mode` | `str` | Loss aggregation mode (e.g., `"seq-mean-token-sum-norm"`) |
| `ppo_mini_batch_size` | `int` | Mini-batch size for PPO updates |
| `use_dynamic_bsz` | `bool` | Dynamically adjust batch size based on token count |
| `ppo_max_token_len_per_gpu` | `int` | Maximum tokens per GPU for PPO updates |
| `use_kl_loss` | `bool` | Include KL divergence loss in actor objective |
| `kl_loss_coef` | `float` | Coefficient for KL loss term |
| `kl_loss_type` | `str` | Type of KL loss (e.g., `"low_var_kl"`) |
| `entropy_coeff` | `float` | Entropy bonus coefficient |
| `clip_ratio_low` | `float` | Lower bound for PPO clipping |
| `clip_ratio_high` | `float` | Upper bound for PPO clipping |
| `ulysses_sequence_parallel_size` | `int` | Sequence parallelism degree |
| `fsdp_config.param_offload` | `bool` | Offload parameters to CPU |
| `fsdp_config.optimizer_offload` | `bool` | Offload optimizer states to CPU |

#### Rollout Subsection

Configures the inference engine for trajectory generation:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Rollout engine type (`"vllm"` or `"sglang"`) |
| `mode` | `str` | Execution mode (`"sync"` or `"async"`) |
| `tensor_model_parallel_size` | `int` | Tensor parallelism degree |
| `enforce_eager` | `bool` | Disable CUDA graphs for debugging |
| `temperature` | `float` | Sampling temperature |
| `gpu_memory_utilization` | `float` | Fraction of GPU memory to use (0.0-1.0) |
| `n` | `int` | Number of samples per prompt |
| `val_kwargs` | `dict` | Override parameters for validation |

#### Reference Subsection

Configures the reference policy used for KL penalty computation:

| Field | Type | Description |
|-------|------|-------------|
| `fsdp_config.param_offload` | `bool` | Offload reference model parameters to CPU |
| `log_prob_micro_batch_size_per_gpu` | `int` | Micro-batch size for log-probability computation |

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:24-53](), [examples/geo3k/train_geo3k.sh:11-40](), [examples/solver_judge/solver_judge_flow_colab.ipynb:525-571]()

### Algorithm Configuration Section

The `algorithm` section specifies RL algorithm parameters:

| Field | Type | Description |
|-------|------|-------------|
| `adv_estimator` | `str` | Advantage estimation method (`"grpo"`, `"loop"`, `"gae"`) |
| `kl_ctrl.kl_coef` | `float` | KL penalty coefficient |
| `mask_truncated_samples` | `bool` | Mask samples that exceeded maximum length |
| `clip_advantages` | `bool` | Clip advantage values to reduce variance |

Example configuration:

```yaml
algorithm:
  adv_estimator: grpo
  kl_ctrl:
    kl_coef: 0.001
  mask_truncated_samples: false
  clip_advantages: false
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:16](), [scripts/agent/webarena/run_webarena_stepwise.sh:55-57](), [examples/geo3k/train_geo3k.sh:6]()

### Trainer Configuration Section

The `trainer` section controls training loop parameters and logging:

| Field | Type | Description |
|-------|------|-------------|
| `total_epochs` | `int` | Number of training epochs |
| `n_gpus_per_node` | `int` | GPUs per node for distributed training |
| `nnodes` | `int` | Number of nodes for distributed training |
| `critic_warmup` | `int` | Warmup steps for critic before actor training |
| `logger` | `list[str]` | List of loggers (`"console"`, `"wandb"`, `"tensorboard"`) |
| `project_name` | `str` | Project name for experiment tracking |
| `experiment_name` | `str` | Experiment name for this run |
| `val_before_train` | `bool` | Run validation before training starts |
| `test_freq` | `int` | Run validation every N epochs |
| `save_freq` | `int` | Save checkpoint every N steps |
| `default_hdfs_dir` | `str` | HDFS directory for checkpoints (use `null` for local) |

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:58-68](), [examples/geo3k/train_geo3k.sh:44-53](), [examples/solver_judge/solver_judge_flow_colab.ipynb:598-610]()

### RLLM-Specific Configuration Section

The `rllm` section contains rLLM-specific features:

#### Workflow Subsection

| Field | Type | Description |
|-------|------|-------------|
| `workflow.use_workflow` | `bool` | Use workflow engine instead of agent-environment loop |
| `workflow.n_parallel_tasks` | `int` | Number of parallel workflow executions |
| `workflow.retry_limit` | `int` | Maximum retries for failed workflow executions |

#### Stepwise Advantage Subsection

| Field | Type | Description |
|-------|------|-------------|
| `stepwise_advantage.enable` | `bool` | Enable stepwise advantage computation |
| `stepwise_advantage.mode` | `str` | Mode (`"broadcast"` or `"per_step"`) |

For detailed documentation on stepwise advantage, see [Stepwise Advantage](#7.3).

#### Rejection Sampling Subsection

| Field | Type | Description |
|-------|------|-------------|
| `rejection_sample.enable` | `bool` | Enable rejection sampling |
| `rejection_sample.multiplier` | `float` | Oversampling multiplier |

For detailed documentation on rejection sampling, see [Rejection Sampling and Filtering](#8.2).

#### Compact Filtering Subsection

| Field | Type | Description |
|-------|------|-------------|
| `compact_filtering.enable` | `bool` | Enable compact filtering |
| `compact_filtering.mask_max_prompt_length_exceeded` | `bool` | Mask prompts exceeding max length |
| `compact_filtering.mask_max_response_length_exceeded` | `bool` | Mask responses exceeding max length |
| `compact_filtering.mask_max_turns_exceeded` | `bool` | Mask episodes exceeding max turns |
| `compact_filtering.mask_timeout` | `bool` | Mask episodes that timed out |

Sources: [examples/solver_judge/solver_judge_flow_colab.ipynb:576-597]()

### Agent and Environment Configuration Sections

Additional configuration sections control agent and environment initialization:

```yaml
env:
  name: browsergym_cloud
  env_args:
    subtask: webarena
    url: "ws://18.234.63.23:9999/send_and_wait"

agent:
  name: webarenaagent
  max_steps: 3
  async_engine: false
  use_stepwise_advantage: true
  stepwise_advantage_mode: "broadcast"
  engine_args:
    disable_thinking: false
```

These sections are passed directly to agent and environment constructors.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:68-76](), [examples/geo3k/train_geo3k.sh:54-56]()

---

## Environment Variable Management

### Ray Runtime Environment System

When using the VERL backend with Ray, environment variables are forwarded to Ray worker processes through the `get_ppo_ray_runtime_env()` function. This system ensures that infrastructure settings (CUDA, NCCL, vLLM) are available in all worker processes.

```mermaid
graph TB
    subgraph "Environment Variable Sources"
        HostEnv["Host Environment<br/>os.environ"]
        RLLMExclude["RLLM_EXCLUDE<br/>Exclusion patterns"]
    end
    
    subgraph "Forwarding System"
        ForwardPrefixes["FORWARD_PREFIXES<br/>List of prefix patterns"]
        GetForwarded["_get_forwarded_env_vars()<br/>Filter and collect"]
        DefaultEnv["PPO_RAY_RUNTIME_ENV<br/>Default env vars"]
        MergeEnv["get_ppo_ray_runtime_env()<br/>Merge defaults + forwarded"]
    end
    
    subgraph "Ray Runtime"
        RayInit["ray.init()<br/>runtime_env parameter"]
        WorkerProcesses["Ray Worker Groups<br/>Actor, Critic, Rollout"]
    end
    
    subgraph "Exclusion Logic"
        CheckExclude["Check RLLM_EXCLUDE"]
        PrefixMatch["Prefix exclusion<br/>VLLM*, CUDA*"]
        NameMatch["Name exclusion<br/>NCCL_IB_DISABLE"]
    end
    
    HostEnv --> GetForwarded
    RLLMExclude --> CheckExclude
    ForwardPrefixes --> GetForwarded
    CheckExclude --> PrefixMatch
    CheckExclude --> NameMatch
    PrefixMatch --> GetForwarded
    NameMatch --> GetForwarded
    
    GetForwarded --> MergeEnv
    DefaultEnv --> MergeEnv
    MergeEnv --> RayInit
    RayInit --> WorkerProcesses
```

**Environment Variable Forwarding System**

Environment variables matching defined prefixes are automatically forwarded to Ray workers, with support for selective exclusion through `RLLM_EXCLUDE`.

Sources: [rllm/trainer/verl/ray_runtime_env.py:1-78]()

### Default Environment Variables

The `PPO_RAY_RUNTIME_ENV` dictionary defines default environment variables set in all Ray workers:

| Variable | Value | Purpose |
|----------|-------|---------|
| `TOKENIZERS_PARALLELISM` | `"true"` | Enable parallel tokenization |
| `NCCL_DEBUG` | `"WARN"` | Set NCCL logging level |
| `VLLM_LOGGING_LEVEL` | `"WARN"` | Set vLLM logging level |
| `VLLM_ALLOW_RUNTIME_LORA_UPDATING` | `"true"` | Enable runtime LoRA updates |
| `CUDA_DEVICE_MAX_CONNECTIONS` | `"1"` | Limit CUDA device connections |
| `VLLM_USE_V1` | `"1"` | Use vLLM v1 API |
| `NCCL_CUMEM_ENABLE` | `"0"` | Disable NCCL CUDA memory management |

Sources: [rllm/trainer/verl/ray_runtime_env.py:3-16]()

### Forwarded Environment Variable Prefixes

The `FORWARD_PREFIXES` list defines which environment variable prefixes are automatically forwarded from the host to Ray workers:

```python
FORWARD_PREFIXES = [
    "VLLM_",
    "SGL_",
    "SGLANG_",
    "HF_",
    "TOKENIZERS_",
    "DATASETS_",
    "TORCH_",
    "PYTORCH_",
    "DEEPSPEED_",
    "MEGATRON_",
    "NCCL_",
    "CUDA_",
    "CUBLAS_",
    "CUDNN_",
    "NV_",
    "NVIDIA_",
]
```

Any environment variable in the host environment that starts with one of these prefixes will be automatically available in Ray worker processes.

Sources: [rllm/trainer/verl/ray_runtime_env.py:20-37]()

### Selective Environment Variable Exclusion

The `RLLM_EXCLUDE` environment variable allows selective exclusion of environment variables from forwarding:

**Exclude specific variable names:**
```bash
export RLLM_EXCLUDE="VLLM_DEBUG,CUDA_VISIBLE_DEVICES,NCCL_IB_DISABLE"
```

**Exclude all variables with a prefix (wildcard pattern):**
```bash
export RLLM_EXCLUDE="VLLM*,CUDA*"
```

**Combine prefix and name exclusions:**
```bash
export RLLM_EXCLUDE="VLLM*,CUDA*,NCCL_IB_DISABLE"
```

The exclusion logic is implemented in `_get_forwarded_env_vars()`:
- Wildcard patterns (`VLLM*`) remove entire prefixes from `FORWARD_PREFIXES`
- Specific names (`NCCL_IB_DISABLE`) are checked individually
- Space handling: `"VAR1, VAR2"` may not work correctly due to leading spaces

Sources: [rllm/trainer/verl/ray_runtime_env.py:40-68](), [tests/trainer/verl/test_ray_runtime_env.py:74-206]()

### Common Environment Variable Settings

Training scripts often set environment variables before launching training:

```bash
# vLLM configuration
export VLLM_ATTENTION_BACKEND=FLASH_ATTN
export VLLM_USE_V1=1
export VLLM_ALLOW_LONG_MAX_MODEL_LEN=1
export VLLM_ENGINE_ITERATION_TIMEOUT_S=100000000000

# CUDA configuration
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:False"
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7

# Optional: Disable peer-to-peer communication
# export NCCL_P2P_DISABLE=1
```

These variables control inference engine behavior, memory management, and hardware utilization.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:3-11](), [examples/geo3k/train_geo3k.sh:3]()

---

## Configuration Usage Patterns

### Backend Selection via Configuration

While configuration does not directly specify the training backend (this is determined by which entry point is used), backend-specific configuration fields exist:

**VERL Backend Entry Point:**
```bash
python3 -m rllm.trainer.verl.train_agent_ppo \
    data.train_batch_size=32 \
    actor_rollout_ref.rollout.name=vllm
```

**Tinker Backend Entry Point:**
```bash
python3 -m rllm.trainer.tinker.train_agent \
    data.train_batch_size=32
```

**AgentTrainer API:**
```python
from rllm.trainer.agent_trainer import AgentTrainer

trainer = AgentTrainer(
    workflow_class=MyWorkflow,
    config=config,
    train_dataset=train_data,
    backend="verl"  # or "tinker" or "fireworks"
)
```

For detailed backend comparison, see [Backend Comparison and Selection](#3.4).

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:15](), [examples/solver_judge/solver_judge_flow_colab.ipynb:623-632]()

### Single-GPU vs Multi-GPU Configuration

Configuration parameters often need adjustment based on hardware availability:

**Single-GPU Configuration:**
```yaml
actor_rollout_ref:
  actor:
    fsdp_config:
      param_offload: true        # Offload to CPU due to limited memory
      optimizer_offload: true
  rollout:
    gpu_memory_utilization: 0.5  # Leave memory for actor
  ref:
    fsdp_config:
      param_offload: true

trainer:
  n_gpus_per_node: 1
  nnodes: 1
```

**Multi-GPU Configuration:**
```yaml
actor_rollout_ref:
  actor:
    fsdp_config:
      param_offload: false       # Keep parameters on GPU
      optimizer_offload: false
  rollout:
    gpu_memory_utilization: 0.8  # Can use more memory
  ref:
    fsdp_config:
      param_offload: false

trainer:
  n_gpus_per_node: 8
  nnodes: 1
```

Sources: [examples/solver_judge/solver_judge_flow_colab.ipynb:546-549](), [examples/solver_judge/solver_judge_flow_colab.ipynb:567-569]()

### Validation Configuration

Validation can use different sampling parameters than training:

```yaml
actor_rollout_ref:
  rollout:
    # Training sampling
    n: 4                          # Sample 4 responses per prompt
    temperature: 0.7
    
    # Validation sampling
    val_kwargs:
      n: 1                        # Sample 1 response per prompt
      temperature: 0.7
      top_p: 0.8
      top_k: 20
```

This allows training with diverse exploration (higher `n`) while validating with more conservative sampling.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:46-50](), [examples/solver_judge/solver_judge_flow_colab.ipynb:559-563]()

### Logging Configuration

Multiple logging backends can be enabled simultaneously:

```yaml
trainer:
  logger: ["console", "wandb"]     # or ["console", "tensorboard"]
  project_name: "rllm-agent"
  experiment_name: "webarena-stepwise"
```

To use Weights & Biases, set the `WANDB_API_KEY` environment variable:
```bash
export WANDB_API_KEY="your_api_key"
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:59-61](), [examples/solver_judge/solver_judge_flow_colab.ipynb:491](), [examples/solver_judge/solver_judge_flow_colab.ipynb:605]()

---

## Configuration Best Practices

### Memory Management Configuration

For training on limited GPU memory:

1. **Enable gradient checkpointing**: `actor_rollout_ref.model.enable_gradient_checkpointing=True`
2. **Enable parameter offloading**: `actor_rollout_ref.actor.fsdp_config.param_offload=True`
3. **Enable optimizer offloading**: `actor_rollout_ref.actor.fsdp_config.optimizer_offload=True`
4. **Lower GPU memory utilization**: `actor_rollout_ref.rollout.gpu_memory_utilization=0.5`
5. **Use dynamic batch sizing**: `actor_rollout_ref.actor.use_dynamic_bsz=True`
6. **Set maximum tokens per GPU**: `actor_rollout_ref.actor.ppo_max_token_len_per_gpu=32768`

Sources: [examples/solver_judge/solver_judge_flow_colab.ipynb:528](), [examples/solver_judge/solver_judge_flow_colab.ipynb:537](), [examples/solver_judge/solver_judge_flow_colab.ipynb:546-549]()

### Development vs Production Configuration

**Development configuration** (fast iteration, debugging):
```yaml
data:
  train_batch_size: 1
  val_batch_size: 2

actor_rollout_ref:
  rollout:
    enforce_eager: true          # Disable CUDA graphs for debugging
    mode: "sync"                 # Synchronous mode for easier debugging

trainer:
  val_before_train: true         # Validate before training
  test_freq: 1                   # Validate every epoch
  logger: ["console"]            # Console-only logging
```

**Production configuration** (optimized training):
```yaml
data:
  train_batch_size: 64
  val_batch_size: 512

actor_rollout_ref:
  rollout:
    enforce_eager: false         # Enable CUDA graphs for speed
    mode: "async"                # Async mode for throughput

trainer:
  val_before_train: false        # Skip initial validation
  test_freq: 10                  # Validate every 10 epochs
  logger: ["console", "wandb"]   # Full logging
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:19-20](), [scripts/agent/webarena/run_webarena_stepwise.sh:41-43](), [scripts/agent/webarena/run_webarena_stepwise.sh:62]()

### Algorithm Configuration Guidelines

**For stable training** (conservative updates):
```yaml
algorithm:
  adv_estimator: grpo             # GRPO is more stable than REINFORCE
  kl_ctrl:
    kl_coef: 0.01                 # Higher KL penalty

actor_rollout_ref:
  actor:
    clip_ratio_low: 0.2           # Narrower clip range
    clip_ratio_high: 0.28
    use_kl_loss: true             # Enable KL loss
    kl_loss_coef: 0.001
```

**For faster convergence** (aggressive updates):
```yaml
algorithm:
  adv_estimator: loop             # Loop advantage can be less stable but faster
  kl_ctrl:
    kl_coef: 0.001                # Lower KL penalty

actor_rollout_ref:
  actor:
    clip_ratio_high: 0.4          # Wider clip range
    use_kl_loss: false            # Disable KL loss
```

For details on advantage estimation methods, see [Stepwise Advantage](#7.3).

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:16](), [scripts/agent/webarena/run_webarena_stepwise.sh:31-34](), [scripts/agent/webarena/run_webarena_stepwise.sh:55]()

---

# Page: Training Scripts

# Training Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/agent/webarena/run_webarena_stepwise.sh](scripts/agent/webarena/run_webarena_stepwise.sh)

</details>



This section documents the training scripts and entry points for launching agent training jobs. Training scripts are shell scripts that configure environment variables and invoke Python training modules (`train_agent_ppo`, `train_workflow_pipeline`) with Hydra configuration overrides.

## Overview

rLLM provides two primary training entry points:

| Entry Point | Module Path | Purpose | Backend Support |
|-------------|-------------|---------|-----------------|
| `train_agent_ppo` | `rllm.trainer.verl.train_agent_ppo` | PPO training for agent-environment or workflow setups | VERL (distributed) |
| `train_workflow_pipeline` | `rllm.trainer.fireworks.train_workflow_pipeline` | Workflow training via external APIs | Fireworks |

Training scripts configure:
- **Environment variables**: vLLM/SGLang inference engine settings, CUDA memory configuration
- **Hydra overrides**: Data paths, model configuration, algorithm hyperparameters, trainer settings
- **Backend selection**: Implicitly selected by module path (`verl` vs `fireworks`)
- **Distributed resources**: Ray cluster configuration, GPU allocation, FSDP parameters

Scripts are located in `scripts/agent/` (agent-environment setups) and `examples/` (workflow examples).

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:15-77]()

## Script Architecture

Training scripts follow a consistent structure across domains. Scripts are shell wrappers that set environment variables and invoke Python training modules with configuration overrides.

**Diagram: Shell Script to Training Module Flow**
```mermaid
graph TB
    ShellScript["Shell Script<br/>(run_webarena_stepwise.sh)"]
    
    ShellScript --> EnvVars["Environment Variables"]
    ShellScript --> PythonModule["Python Module Invocation"]
    
    EnvVars --> VLLM_USE_V1["VLLM_USE_V1=1"]
    EnvVars --> VLLM_ATTENTION_BACKEND["VLLM_ATTENTION_BACKEND=FLASH_ATTN"]
    EnvVars --> PYTORCH_CUDA_ALLOC_CONF["PYTORCH_CUDA_ALLOC_CONF"]
    EnvVars --> CUDA_VISIBLE_DEVICES["CUDA_VISIBLE_DEVICES"]
    
    PythonModule --> ModulePath["python3 -m rllm.trainer.verl.train_agent_ppo"]
    PythonModule --> HydraOverrides["Hydra Configuration Overrides"]
    
    HydraOverrides --> DataOverrides["data.train_files=...<br/>data.train_batch_size=..."]
    HydraOverrides --> ModelOverrides["actor_rollout_ref.model.path=...<br/>actor_rollout_ref.rollout.n=..."]
    HydraOverrides --> AlgoOverrides["algorithm.adv_estimator=...<br/>algorithm.kl_ctrl.kl_coef=..."]
    HydraOverrides --> TrainerOverrides["trainer.logger=...<br/>trainer.n_gpus_per_node=..."]
    HydraOverrides --> EnvAgentOverrides["env.name=...<br/>agent.name=...<br/>agent.max_steps=..."]
    
    ModulePath --> TrainAgentPPO["train_agent_ppo.py<br/>main() function"]
    HydraOverrides --> HydraInit["initialize_config_module()<br/>OmegaConf hydra_main"]
    
    TrainAgentPPO --> ConfigLoad["Load agent_ppo_trainer.yaml"]
    HydraInit --> ConfigLoad
    ConfigLoad --> MergedConfig["Merged Configuration Object"]
    
    MergedConfig --> BackendDispatch["Backend Detection"]
    BackendDispatch --> VerlBackend["VerlEngine/AgentPPOTrainer"]
    BackendDispatch --> TinkerBackend["TinkerEngine/TinkerAgentTrainer"]
```

**Script Structure**:
1. **Environment variable setup**: Configure inference engines (vLLM, SGLang) and CUDA
2. **Module invocation**: `python3 -m rllm.trainer.verl.train_agent_ppo` or `train_workflow_pipeline`
3. **Hydra overrides**: Command-line overrides for data, model, algorithm, trainer, environment, agent
4. **Configuration loading**: Hydra loads base YAML config (`agent_ppo_trainer.yaml`) and merges with overrides
5. **Backend dispatch**: Training module creates appropriate backend trainer (VERL, Tinker, Fireworks)

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:1-77]()

## Environment Variable Configuration

Training scripts configure environment variables that control inference engine behavior and CUDA memory management. These variables are read by vLLM/SGLang workers during Ray initialization via `get_ppo_ray_runtime_env()`.

| Environment Variable | Purpose | Common Values | Effect |
|---------------------|---------|---------------|--------|
| `VLLM_USE_V1` | Enable vLLM v1 engine | `1` | Uses new vLLM architecture |
| `VLLM_ATTENTION_BACKEND` | Attention kernel selection | `FLASH_ATTN` | Flash Attention 2 for efficiency |
| `VLLM_ALLOW_LONG_MAX_MODEL_LEN` | Bypass model context limit | `1` | Allows longer contexts than model default |
| `VLLM_ENGINE_ITERATION_TIMEOUT_S` | Engine iteration timeout | `100000000000` | Prevents timeout for long tasks |
| `PYTORCH_CUDA_ALLOC_CONF` | CUDA allocator configuration | `expandable_segments:False` | Disables expandable memory segments |
| `CUDA_VISIBLE_DEVICES` | GPU visibility | `0,1,2,3,4,5,6,7` | Restricts to specific GPUs |

**Example from WebArena script**:
```bash
export VLLM_ATTENTION_BACKEND=FLASH_ATTN
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:False"
export VLLM_USE_V1=1
export VLLM_ALLOW_LONG_MAX_MODEL_LEN=1
export VLLM_ENGINE_ITERATION_TIMEOUT_S=100000000000
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7
```

These variables are forwarded to Ray workers through `get_ppo_ray_runtime_env()` which uses `FORWARD_PREFIXES` to identify environment variables that should propagate to worker processes.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:3-8]()

## Hydra Configuration System

Training configurations use Hydra with OmegaConf for hierarchical configuration management. The base configuration is loaded from YAML files, then merged with command-line overrides.

**Diagram: Hydra Configuration Hierarchy and Override Mechanism**
```mermaid
graph TB
    HydraDecorator["@hydra.main decorator<br/>on main() function"]
    
    HydraDecorator --> LoadBase["Load Base Config"]
    LoadBase --> BaseYAML["conf/agent_ppo_trainer.yaml"]
    
    HydraDecorator --> ParseCLI["Parse CLI Arguments"]
    ParseCLI --> CLIOverrides["key=value overrides"]
    
    BaseYAML --> OmegaConfObject["OmegaConf DictConfig"]
    CLIOverrides --> OmegaConfObject
    
    OmegaConfObject --> DataSection["data.*"]
    OmegaConfObject --> ActorRolloutRefSection["actor_rollout_ref.*"]
    OmegaConfObject --> AlgorithmSection["algorithm.*"]
    OmegaConfObject --> TrainerSection["trainer.*"]
    OmegaConfObject --> EnvSection["env.*"]
    OmegaConfObject --> AgentSection["agent.*"]
    
    DataSection --> DataFields["train_files: str<br/>val_files: str<br/>train_batch_size: int<br/>val_batch_size: int<br/>max_prompt_length: int<br/>max_response_length: int"]
    
    ActorRolloutRefSection --> ModelSubsection["model.path: str<br/>model.use_remove_padding: bool<br/>hybrid_engine: bool"]
    ActorRolloutRefSection --> ActorSubsection["actor.optim.lr: float<br/>actor.ppo_mini_batch_size: int<br/>actor.fsdp_config.*"]
    ActorRolloutRefSection --> RolloutSubsection["rollout.name: vllm/sglang<br/>rollout.mode: sync/async<br/>rollout.temperature: float<br/>rollout.n: int"]
    ActorRolloutRefSection --> RefSubsection["ref.fsdp_config.*<br/>ref.log_prob_micro_batch_size_per_gpu: int"]
    
    AlgorithmSection --> AlgoFields["adv_estimator: grpo/loop/gae<br/>kl_ctrl.kl_coef: float<br/>mask_truncated_samples: bool<br/>clip_advantages: bool"]
    
    TrainerSection --> TrainerFields["logger: list<br/>project_name: str<br/>experiment_name: str<br/>n_gpus_per_node: int<br/>nnodes: int<br/>total_epochs: int<br/>save_freq: int<br/>test_freq: int"]
    
    EnvSection --> EnvFields["name: str<br/>env_args.*"]
    
    AgentSection --> AgentFields["name: str<br/>max_steps: int<br/>async_engine: bool<br/>use_stepwise_advantage: bool<br/>stepwise_advantage_mode: str<br/>engine_args.*"]
```

**Configuration Sections**:

| Section | Purpose | Key Fields |
|---------|---------|------------|
| `data` | Dataset paths and batch configuration | `train_files`, `val_files`, `train_batch_size`, `max_prompt_length` |
| `actor_rollout_ref` | Model and worker configuration | `model.path`, `actor.optim.lr`, `rollout.name`, `rollout.n` |
| `algorithm` | PPO algorithm parameters | `adv_estimator`, `kl_ctrl.kl_coef`, `mask_truncated_samples` |
| `trainer` | Training loop and logging | `logger`, `n_gpus_per_node`, `total_epochs`, `save_freq` |
| `env` | Environment configuration | `name`, `env_args.*` (e.g., `subtask`, `url`) |
| `agent` | Agent configuration | `name`, `max_steps`, `use_stepwise_advantage` |

**Override Syntax**:
```bash
# Nested key override
algorithm.adv_estimator=loop

# List override
trainer.logger=['console','wandb']

# Adding new key with +
+env.env_args.url=${WEBARENA_URL}

# Dictionary merge
actor_rollout_ref.actor.fsdp_config.param_offload=True
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:15-77]()

## Example Training Script: WebArena

The WebArena training script demonstrates agent-environment training for multi-step web navigation tasks.

**Script**: [scripts/agent/webarena/run_webarena_stepwise.sh:1-77]()

**Diagram: WebArena Training Configuration Flow**
```mermaid
graph TB
    Script["run_webarena_stepwise.sh"]
    
    Script --> EnvVars["Environment Variables"]
    Script --> PythonCmd["python3 -m rllm.trainer.verl.train_agent_ppo"]
    
    EnvVars --> VLLM_USE_V1["VLLM_USE_V1=1"]
    EnvVars --> CUDA_VISIBLE_DEVICES["CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7"]
    EnvVars --> WEBARENA_URL["WEBARENA_URL=ws://..."]
    
    PythonCmd --> DataConfig["data.train_files=.../train.parquet<br/>data.train_batch_size=4<br/>data.max_prompt_length=20480"]
    PythonCmd --> ModelConfig["actor_rollout_ref.model.path=Qwen/Qwen3-0.6B<br/>actor_rollout_ref.hybrid_engine=True<br/>actor_rollout_ref.rollout.n=4"]
    PythonCmd --> AlgoConfig["algorithm.adv_estimator=loop<br/>algorithm.kl_ctrl.kl_coef=0.001"]
    PythonCmd --> TrainerConfig["trainer.logger=['console','wandb']<br/>trainer.n_gpus_per_node=2<br/>trainer.total_epochs=100"]
    PythonCmd --> EnvAgentConfig["env.name=browsergym_cloud<br/>+env.env_args.subtask=webarena<br/>+env.env_args.url=${WEBARENA_URL}<br/>agent.name=webarenaagent<br/>agent.max_steps=3<br/>agent.use_stepwise_advantage=True<br/>agent.stepwise_advantage_mode=broadcast"]
    
    DataConfig --> VerlTrainer["AgentPPOTrainer (VERL)"]
    ModelConfig --> VerlTrainer
    AlgoConfig --> VerlTrainer
    TrainerConfig --> VerlTrainer
    EnvAgentConfig --> VerlTrainer
    
    VerlTrainer --> RayInit["Ray initialization<br/>get_ppo_ray_runtime_env()"]
    VerlTrainer --> WorkerGroups["ActorRollout, Critic, RefPolicy<br/>worker groups"]
    VerlTrainer --> ExecutionEngine["AgentExecutionEngine<br/>WebArenaAgent + BrowserGymEnv"]
```

**Key Parameters**:

| Category | Parameter | Value | Purpose |
|----------|-----------|-------|---------|
| **Data** | `data.train_files` | `${RLLM_DIR}/data/rllm-webarena/train.parquet` | Training dataset path |
| | `data.train_batch_size` | `4` | Episodes per training batch |
| | `data.max_prompt_length` | `20480` | Max tokens for web page context |
| **Model** | `actor_rollout_ref.model.path` | `Qwen/Qwen3-0.6B` | Base model identifier |
| | `actor_rollout_ref.hybrid_engine` | `True` | Co-locate actor and rollout workers |
| | `actor_rollout_ref.rollout.n` | `4` | Sample 4 trajectories per episode |
| **Algorithm** | `algorithm.adv_estimator` | `loop` | Step-wise advantage estimation |
| | `algorithm.kl_ctrl.kl_coef` | `0.001` | KL divergence coefficient |
| **Trainer** | `trainer.n_gpus_per_node` | `2` | GPUs per node |
| | `trainer.total_epochs` | `100` | Total training epochs |
| **Environment** | `env.name` | `browsergym_cloud` | BrowserGymEnv implementation |
| | `env.env_args.subtask` | `webarena` | WebArena task subset |
| | `env.env_args.url` | `ws://...` | WebSocket URL for remote browser |
| **Agent** | `agent.name` | `webarenaagent` | WebArenaAgent class |
| | `agent.max_steps` | `3` | Max interaction steps per episode |
| | `agent.use_stepwise_advantage` | `True` | Enable stepwise advantage |
| | `agent.stepwise_advantage_mode` | `broadcast` | Broadcast terminal reward to steps |

**Execution**:
```bash
export WEBARENA_URL="ws://18.234.63.23:9999/send_and_wait"
bash scripts/agent/webarena/run_webarena_stepwise.sh
```

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:1-77]()

## Common Configuration Patterns

### Actor-Rollout-Ref Configuration

The `actor_rollout_ref` configuration section controls model loading, training (actor), inference (rollout), and reference policy (ref) settings.

**Diagram: actor_rollout_ref Configuration Structure**
```mermaid
graph TB
    ActorRolloutRef["actor_rollout_ref.*"]
    
    ActorRolloutRef --> ModelConfig["model.*"]
    ActorRolloutRef --> ActorConfig["actor.*"]
    ActorRolloutRef --> RolloutConfig["rollout.*"]
    ActorRolloutRef --> RefConfig["ref.*"]
    ActorRolloutRef --> HybridEngine["hybrid_engine: bool"]
    
    ModelConfig --> ModelPath["path: Qwen/Qwen3-0.6B"]
    ModelConfig --> ModelOpts["use_remove_padding: bool<br/>enable_gradient_checkpointing: bool<br/>lora_rank: int<br/>lora_alpha: int"]
    
    ActorConfig --> ActorOptim["optim.lr: 1e-6<br/>optim.eps: 1e-5"]
    ActorConfig --> ActorPPO["ppo_mini_batch_size: int<br/>ppo_max_token_len_per_gpu: int<br/>use_dynamic_bsz: bool<br/>loss_agg_mode: str"]
    ActorConfig --> ActorKL["use_kl_loss: bool<br/>kl_loss_coef: float<br/>kl_loss_type: str"]
    ActorConfig --> ActorClip["clip_ratio_low: float<br/>clip_ratio_high: float"]
    ActorConfig --> ActorFSDP["fsdp_config.param_offload: bool<br/>fsdp_config.optimizer_offload: bool<br/>fsdp_config.wrap_policy: str"]
    ActorConfig --> ActorEntropy["entropy_coeff: float"]
    
    RolloutConfig --> RolloutEngine["name: vllm/sglang"]
    RolloutConfig --> RolloutMode["mode: sync/async"]
    RolloutConfig --> RolloutParams["temperature: float<br/>top_p: float<br/>top_k: int<br/>n: int"]
    RolloutConfig --> RolloutParallel["tensor_model_parallel_size: int<br/>gpu_memory_utilization: float"]
    RolloutConfig --> RolloutScheduler["chat_scheduler: str<br/>enforce_eager: bool"]
    RolloutConfig --> RolloutBatch["log_prob_micro_batch_size_per_gpu: int"]
    RolloutConfig --> ValKwargs["val_kwargs.n: int<br/>val_kwargs.temperature: float"]
    
    RefConfig --> RefFSDP["fsdp_config.param_offload: bool"]
    RefConfig --> RefBatch["log_prob_micro_batch_size_per_gpu: int"]
```

**Key Parameters**:

| Subsection | Parameter | Purpose | Typical Values |
|------------|-----------|---------|----------------|
| **model** | `path` | HuggingFace model identifier or local path | `Qwen/Qwen3-0.6B`, `DeepSeek-Coder-V2-Instruct` |
| | `use_remove_padding` | Remove padding tokens for efficiency | `True` |
| | `enable_gradient_checkpointing` | Trade compute for memory | `True` |
| **actor** | `optim.lr` | Learning rate for policy optimizer | `1e-6` to `5e-6` |
| | `ppo_mini_batch_size` | Minibatch size for PPO updates | `1` to `16` |
| | `ppo_max_token_len_per_gpu` | Max tokens per GPU for batching | `24000` to `48000` |
| | `use_dynamic_bsz` | Dynamically adjust batch size | `True` |
| | `loss_agg_mode` | Loss aggregation method | `seq-mean-token-sum-norm` |
| | `clip_ratio_high` | PPO clipping threshold | `0.2` to `0.3` |
| | `fsdp_config.param_offload` | Offload parameters to CPU | `True/False` |
| | `fsdp_config.optimizer_offload` | Offload optimizer states to CPU | `True/False` |
| **rollout** | `name` | Inference engine | `vllm`, `sglang` |
| | `mode` | Synchronous or asynchronous sampling | `sync`, `async` |
| | `temperature` | Sampling temperature | `0.6` to `1.0` |
| | `n` | Number of samples per prompt | `1` to `8` |
| | `tensor_model_parallel_size` | Tensor parallelism degree | `1`, `2`, `4` |
| | `gpu_memory_utilization` | GPU memory fraction for KV cache | `0.5` to `0.8` |
| | `chat_scheduler` | Chat completion scheduler class | `CompletionsScheduler` |
| **ref** | `fsdp_config.param_offload` | Offload reference model to CPU | `True` (typical) |
| | `log_prob_micro_batch_size_per_gpu` | Batch size for reference log probs | `1` to `4` |

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:23-53]()

### Algorithm Configuration

The `algorithm` section controls PPO-specific hyperparameters and advantage computation.

| Parameter | Values | Description | When to Use |
|-----------|--------|-------------|-------------|
| `algorithm.adv_estimator` | `grpo`, `loop`, `gae` | Advantage estimation method | `grpo` for workflows, `loop` for multi-step agents, `gae` for standard RL |
| `algorithm.kl_ctrl.kl_coef` | `0.001` (typical) | KL divergence penalty coefficient | Higher for more conservative updates |
| `algorithm.mask_truncated_samples` | `True/False` | Mask episodes that hit max steps | `False` for web tasks (truncation is terminal) |
| `algorithm.clip_advantages` | `True/False` | Clip advantage values to [-10, 10] | `False` (not commonly used) |
| `actor.use_kl_loss` | `True/False` | Add KL penalty directly to actor loss | Alternative to KL control |
| `actor.kl_loss_coef` | `0.001` | KL loss coefficient when `use_kl_loss=True` | Similar to `kl_ctrl.kl_coef` |
| `actor.kl_loss_type` | `low_var_kl`, `full_kl` | KL loss computation method | `low_var_kl` for efficiency |
| `actor.entropy_coeff` | `0` to `0.01` | Entropy regularization coefficient | Higher for more exploration |

**Advantage Estimator Selection**:
- **`grpo`** (Group Relative Policy Optimization): Episode-level advantage using group statistics. Use for workflow-based training where entire episodes are atomic units.
- **`loop`**: Step-wise advantage computation for multi-step agents. Use when intermediate rewards or stepwise advantage broadcasting is needed.
- **`gae`** (Generalized Advantage Estimation): Traditional RL advantage estimation with value bootstrapping. Use for environments with dense rewards.

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:16,55-58]()

### Environment and Agent Configuration

Environment and agent configurations specify the task domain and interaction behavior.

**Environment Configuration (`env.*`)**:

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `env.name` | Environment class name | `browsergym_cloud`, `swe_env`, `frozenlake` |
| `env.env_args.*` | Environment-specific arguments | `subtask=webarena`, `url=ws://...`, `scaffold_type=r2egym` |

**Agent Configuration (`agent.*`)**:

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `agent.name` | Agent class name | `webarenaagent`, `sweagent`, `frozenlakeagent` |
| `agent.max_steps` | Maximum interaction steps per episode | `1` (single-shot), `3` (web tasks), `10` (SWE tasks) |
| `agent.async_engine` | Use asynchronous trajectory generation | `True/False` |
| `agent.use_stepwise_advantage` | Enable stepwise advantage computation | `True` for multi-step agents |
| `agent.stepwise_advantage_mode` | Stepwise advantage mode | `broadcast` (terminal to all steps), `per_step` (compute per step) |
| `agent.engine_args.*` | Agent-specific engine arguments | `disable_thinking=False` (for DeepSeek models) |

**Domain-Specific Configuration Examples**:

| Domain | `env.name` | `agent.name` | `agent.max_steps` | Additional Config |
|--------|------------|--------------|-------------------|-------------------|
| **WebArena** | `browsergym_cloud` | `webarenaagent` | `3` | `+env.env_args.subtask=webarena`<br/>`+env.env_args.url=${WEBARENA_URL}` |
| **SWE-Bench** | `swe_env` | `sweagent` | `10` | `+env.env_args.scaffold_type=r2egym`<br/>`+env.env_args.timeout=300` |
| **FrozenLake** | `frozenlake` | `frozenlakeagent` | `1` | `+env.env_args.map_size=4` |

**Stepwise Advantage Configuration**:
- **`agent.use_stepwise_advantage=True`**: Enables stepwise advantage computation for multi-step agents
- **`agent.stepwise_advantage_mode="broadcast"`**: Terminal reward/advantage is broadcast to all intermediate steps
- **`agent.stepwise_advantage_mode="per_step"`**: Each step receives its own computed advantage

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:68-76]()

### Trainer Configuration

The `trainer` section controls training loop behavior, resource allocation, and logging.

| Parameter | Purpose | Typical Values | Notes |
|-----------|---------|----------------|-------|
| `trainer.n_gpus_per_node` | GPUs per compute node | `1` to `8` | Must match `CUDA_VISIBLE_DEVICES` count |
| `trainer.nnodes` | Number of compute nodes | `1` to `4` | Multi-node requires Ray cluster setup |
| `trainer.total_epochs` | Total training epochs | `3` to `100` | Higher for complex tasks |
| `trainer.save_freq` | Checkpoint save frequency | `400` to `1000` steps | Lower for unstable training |
| `trainer.test_freq` | Validation frequency | `5` to `10` steps | Validation on `val_files` dataset |
| `trainer.logger` | Logging backends | `['console']`, `['console','wandb']` | Console always recommended |
| `trainer.project_name` | WandB project name | `'rllm-agent'` | For WandB organization |
| `trainer.experiment_name` | Experiment identifier | `'4b-webarena_stepwise'` | Checkpoint directory name |
| `trainer.val_before_train` | Validate before training starts | `True/False` | `True` for baseline metrics |
| `trainer.critic_warmup` | Critic warmup epochs | `0` to `2` | Train critic before actor (rarely used) |
| `trainer.default_hdfs_dir` | HDFS checkpoint directory | `null` or HDFS path | For distributed filesystems |

**Logging Configuration**:
- **`console`**: Prints metrics to stdout (always recommended for debugging)
- **`wandb`**: Logs to Weights & Biases (requires `wandb login`)
- **`tensorboard`**: Logs to TensorBoard (rarely used)

**Checkpoint Configuration**:
- Checkpoints saved to `checkpoints/{experiment_name}/epoch_{N}/`
- Frequency controlled by `trainer.save_freq` (in training steps)
- HDFS support via `trainer.default_hdfs_dir` for distributed storage

Sources: [scripts/agent/webarena/run_webarena_stepwise.sh:58-67]()

## Usage Patterns

### Basic Execution

```bash
# Use default model
./scripts/train/simple_math.sh

# Specify custom model
./scripts/train/simple_math.sh --model /path/to/model
```

### Multi-Node Training

For large-scale training, scripts configure distributed settings:

```bash
# 4-node training for 14B model
./scripts/train/deepcoder/deepcoder_14b_coding_16k.sh --model custom_model
```

The scripts automatically handle Ray cluster coordination and FSDP configuration for multi-node setups.

Sources: [scripts/train/simple_math.sh:8-20](), [scripts/train/deepcoder/deepcoder_14b_coding_16k.sh:8-19]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Purpose and Scope

This document describes the Hydra-based configuration system used throughout rLLM for training agents. The configuration system provides a hierarchical structure for managing training parameters, model settings, and backend-specific options. It enables easy parameter overrides via command-line arguments and supports composition of configuration files.

For information about specific training parameters like stepwise advantage computation, see [Stepwise Advantage](#7.3). For details about training scripts and example usage, see [Training Scripts](#7.1).

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:1-92](), [rllm/trainer/config/tinker_rl_trainer.yaml:1-94]()

## Configuration Architecture

The rLLM configuration system is built on [Hydra](https://hydra.cc/), a framework for composable configurations. The system uses YAML files with a hierarchical structure, allowing inheritance and overrides.

### Configuration File Hierarchy

```mermaid
graph TB
    subgraph "Hydra Base Configs"
        VerlBase["verl.trainer.config/ppo_trainer.yaml"]
        MegatronBase["verl.trainer.config/ppo_megatron_trainer.yaml"]
    end
    
    subgraph "rLLM Config Files"
        AgentPPO["agent_ppo_trainer.yaml<br/>Verl Backend"]
        AgentMegatron["agent_ppo_trainer_megatron.yaml<br/>Megatron Backend"]
        TinkerRL["tinker_rl_trainer.yaml<br/>Tinker Backend"]
    end
    
    subgraph "Application Configs"
        MathTinker["examples/math_tinker/train_math_tinker.py"]
        SolverJudge["examples/solver_judge_tinker/train_solver_judge_flow_tinker.py"]
    end
    
    VerlBase --> AgentPPO
    MegatronBase --> AgentMegatron
    
    AgentPPO --> MathTinker
    TinkerRL --> SolverJudge
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:1-8](), [rllm/trainer/config/tinker_rl_trainer.yaml:1-94](), [rllm/trainer/config/agent_ppo_trainer_megatron.yaml:1-11]()

### Configuration Loading

Configuration files are loaded via Hydra's `@hydra.main` decorator, which automatically parses YAML files and command-line overrides:

```python
@hydra.main(config_path="../config", config_name="agent_ppo_trainer", version_base=None)
def main(config):
    run_ppo_agent(config)
```

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:24-26](), [examples/math_tinker/train_math_tinker.py:19]()

## Configuration Sections

The configuration is organized into multiple top-level sections, each controlling different aspects of the training system.

### Model Configuration

| Parameter | Description | Default (Verl) | Default (Tinker) |
|-----------|-------------|----------------|------------------|
| `model.name` | Model path or identifier | From verl base | `Qwen/Qwen3-8B` |
| `model.lora_rank` | LoRA rank for efficient fine-tuning | N/A | `32` |
| `model.train_unembed` | Train output embedding layer | N/A | `true` |
| `model.train_attn` | Train attention layers | N/A | `true` |
| `model.train_mlp` | Train MLP layers | N/A | `true` |

**Sources:** [rllm/trainer/config/tinker_rl_trainer.yaml:9-15](), [rllm/trainer/tinker/tinker_policy_trainer.py:135-145]()

### Training Configuration

```yaml
training:
  group_size: 16              # Rollouts per prompt (for GRPO)
  learning_rate: 2e-5         # Base learning rate
  beta1: 0.9                  # Adam beta1
  beta2: 0.95                 # Adam beta2
  eps: 1e-8                   # Adam epsilon
  num_minibatches: 1          # Minibatches per batch
```

The `group_size` parameter is critical for GRPO (Group Relative Policy Optimization), determining how many rollouts are generated per task for advantage computation.

**Sources:** [rllm/trainer/config/tinker_rl_trainer.yaml:18-25](), [rllm/trainer/tinker/tinker_agent_trainer.py:196-198]()

### Data Configuration

```yaml
data:
  max_prompt_length: 2048       # Maximum tokens in prompt
  max_response_length: 2048     # Maximum tokens in response
  train_batch_size: 64          # Training batch size
  val_batch_size: 32            # Validation batch size
  gen_batch_size: ${mul:${data.train_batch_size},${rllm.rejection_sample.multiplier}}
```

The `gen_batch_size` uses Hydra's interpolation syntax to automatically scale based on rejection sampling multiplier.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:17-19](), [rllm/engine/agent_workflow_engine.py:368-379]()

### Algorithm Configuration

The algorithm section controls the reinforcement learning algorithm and advantage computation:

| Parameter | Description | Options | Default |
|-----------|-------------|---------|---------|
| `algorithm.adv_estimator` | Advantage estimator | `reinforce`, `grpo`, `distill` | `grpo` |
| `algorithm.gamma` | Discount factor | `[0.0, 1.0]` | `1.0` |
| `algorithm.lam` | GAE lambda | `[0.0, 1.0]` | `0.95` |
| `algorithm.norm_adv_by_std_in_grpo` | Normalize advantages by std | `true`/`false` | `false` |
| `algorithm.grouping_level` | Grouping for advantage computation | `trajectory`/`step` | `trajectory` |
| `algorithm.remove_constant_reward_groups` | Filter uniform reward groups | `true`/`false` | `false` |

**Sources:** [rllm/trainer/config/tinker_rl_trainer.yaml:33-45](), [rllm/trainer/tinker/tinker_data_processor.py:38-110]()

### RLLM-Specific Configuration

The `rllm` section contains rLLM-specific settings for agent execution, workflows, and advanced features:

```mermaid
graph LR
    subgraph "rllm Configuration"
        Agent["agent:<br/>max_steps, args"]
        Env["env:<br/>name, args"]
        Workflow["workflow:<br/>use_workflow,<br/>n_parallel_tasks"]
        Stepwise["stepwise_advantage:<br/>enable, mode"]
        Rejection["rejection_sample:<br/>enable, multiplier"]
        Compact["compact_filtering:<br/>enable, masks"]
        Distill["distill:<br/>enable, teacher_args"]
    end
```

#### Agent Configuration

```yaml
rllm:
  agent:
    name: math_agent               # Agent class identifier
    max_steps: 20                  # Maximum steps per episode
    trajectory_timeout: null       # Timeout in seconds
    agent_args: {}                 # Agent-specific arguments
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:22-28]()

#### Workflow Configuration

```yaml
rllm:
  workflow:
    use_workflow: False            # Use workflow vs direct agent-env
    name: single_turn_workflow     # Workflow class identifier
    workflow_args:
      timeout: 1e6
      gamma: 0.0
    n_parallel_tasks: 256          # Parallel workflow instances
    retry_limit: 3                 # Max retry attempts
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:32-44](), [rllm/engine/agent_workflow_engine.py:24-57]()

#### Stepwise Advantage Configuration

```yaml
rllm:
  stepwise_advantage:
    enable: False                  # Enable per-step advantages
    mode: broadcast                # 'broadcast' or 'per_step'
    normalize_by_steps: False      # Normalize by step count
```

See [Stepwise Advantage](#7.3) for detailed explanation of these modes.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:49-52]()

#### Compact Filtering Configuration

```yaml
rllm:
  compact_filtering:
    enable: False
    mask_max_prompt_length_exceeded: True
    mask_max_response_length_exceeded: True
    mask_env_done: False
    mask_max_turns_exceeded: True
    mask_timeout: True
    mask_unknown: False
    mask_error: True
```

Compact filtering removes episodes with specific termination reasons before computing advantages, improving training efficiency by excluding uninformative samples.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:53-62](), [rllm/engine/agent_workflow_engine.py:427-434]()

#### Rejection Sampling Configuration

```yaml
rllm:
  rejection_sample:
    enable: False                  # Enable rejection sampling
    multiplier: 1                  # Rollouts per task
```

When enabled, rejection sampling generates multiple rollouts per task and filters out episodes where all samples succeed or all fail (solve-all/solve-none), keeping only tasks with variance.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:62-64](), [rllm/trainer/verl/agent_workflow_trainer.py:199-263]()

#### Distillation Configuration

```yaml
rllm:
  distill:
    enable: False
    shared_tokenizer: False        # Student/teacher share tokenizer
    teacher_rollout_args:
      model: "default"
      base_url: "http://localhost:8000/v1"
      api_key: "EMPTY"
      max_prompt_length: 32768
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:65-72](), [rllm/trainer/verl/agent_workflow_trainer.py:61-80]()

### Trainer Configuration

```yaml
trainer:
  total_epochs: 10
  logger: ['console']             # 'console', 'wandb', 'tensorboard', etc.
  project_name: 'rllm-tinker'
  experiment_name: 'default'
  test_freq: 5                    # Validate every N batches
  save_freq: 20                   # Save checkpoint every N batches
  val_before_train: true          # Validate before training
  default_local_dir: '/tmp/...'   # Checkpoint directory
  log_episodes: false             # Log episode details
  episode_log_dir: logs/...       # Episode log directory
```

**Sources:** [rllm/trainer/config/tinker_rl_trainer.yaml:78-92](), [rllm/trainer/config/agent_ppo_trainer.yaml:90-92]()

### Sampling Configuration

```yaml
sampling:
  temperature: 0.6               # Sampling temperature
  top_p: 0.95                   # Nucleus sampling
```

**Sources:** [rllm/trainer/config/tinker_rl_trainer.yaml:28-30](), [rllm/engine/rollout/verl_engine.py:29-41]()

## Command-Line Overrides

Hydra allows overriding any configuration parameter via command-line arguments using dot notation:

```bash
python -m examples.math_tinker.train_math_tinker \
    model.name=Qwen/Qwen3-30B-A3B \
    model.lora_rank=32 \
    training.group_size=16 \
    training.learning_rate=4e-5 \
    algorithm.adv_estimator=grpo \
    data.train_batch_size=128 \
    trainer.logger=['wandb'] \
    trainer.experiment_name='my-experiment'
```

### Override Syntax

| Syntax | Description | Example |
|--------|-------------|---------|
| `key=value` | Simple override | `model.lora_rank=32` |
| `key.subkey=value` | Nested override | `algorithm.gamma=0.95` |
| `key=[v1,v2]` | List override | `trainer.logger=['wandb','tensorboard']` |
| `key=null` | Set to null | `agent.trajectory_timeout=null` |
| `key='string'` | String with quotes | `trainer.experiment_name='test-run'` |

**Sources:** [examples/math_tinker/train_math_tinker.sh:23-44](), [examples/solver_judge_tinker/train_solver_judge_flow_tinker.sh:5-26]()

## Configuration Flow Through System

The following diagram shows how configuration flows from initialization through the training pipeline:

```mermaid
graph TB
    HydraMain["@hydra.main decorator<br/>train_agent_ppo.py"]
    Config["OmegaConf config object"]
    
    subgraph "Initialization"
        TaskRunner["TaskRunner.run()<br/>train_agent_ppo.py:63"]
        ResolveConfig["OmegaConf.resolve(config)<br/>train_agent_ppo.py:82"]
        LoadTokenizer["hf_tokenizer(local_path)<br/>train_agent_ppo.py:93"]
    end
    
    subgraph "Trainer Creation"
        TrainerInit["AgentWorkflowPPOTrainer.__init__<br/>agent_workflow_trainer.py:41"]
        EngineInit["AgentWorkflowEngine.__init__<br/>agent_workflow_engine.py:24"]
        RolloutInit["VerlEngine.__init__<br/>verl_engine.py:13"]
    end
    
    subgraph "Runtime Access"
        FitAgent["trainer.fit_agent()<br/>agent_workflow_trainer.py:128"]
        GenerateTraj["generate_trajectories()<br/>agent_workflow_trainer.py:191"]
        Transform["transform_results_for_verl()<br/>agent_workflow_engine.py:218"]
        ConfigAccess["config.data.max_prompt_length<br/>agent_workflow_engine.py:368"]
    end
    
    HydraMain --> Config
    Config --> TaskRunner
    TaskRunner --> ResolveConfig
    ResolveConfig --> LoadTokenizer
    ResolveConfig --> TrainerInit
    TrainerInit --> EngineInit
    EngineInit --> RolloutInit
    TrainerInit --> FitAgent
    FitAgent --> GenerateTraj
    GenerateTraj --> Transform
    Transform --> ConfigAccess
```

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:24-83](), [rllm/trainer/verl/agent_workflow_trainer.py:41-123](), [rllm/engine/agent_workflow_engine.py:24-57]()

### Configuration Access Patterns

Components access configuration through the `self.config` attribute:

```python
# Accessing data configuration
max_prompt_length = self.config.data.max_prompt_length
max_response_length = self.config.data.max_response_length

# Accessing algorithm configuration
adv_estimator = self.config.algorithm.adv_estimator
gamma = self.config.algorithm.gamma

# Accessing rllm-specific configuration
stepwise_enabled = self.config.rllm.stepwise_advantage.enable
n_parallel = self.config.rllm.workflow.n_parallel_tasks

# Using OmegaConf.select for optional values
train_unembed = OmegaConf.select(self.config, "model.train_unembed", default=True)
```

**Sources:** [rllm/engine/agent_workflow_engine.py:274-379](), [rllm/trainer/tinker/tinker_policy_trainer.py:136-138]()

## Backend-Specific Configurations

### Verl Backend Configuration

The Verl backend inherits from `verl.trainer.config/ppo_trainer.yaml` and adds rLLM-specific sections:

```yaml
defaults:
  - ppo_trainer
  - _self_

actor_rollout_ref:
  rollout:
    mode: async                    # Async rollout required
    agent:
      num_workers: 0               # Bypass agent loop
    val_kwargs:
      do_sample: True

# Ray initialization settings
ray_init:
  address: null                    # Ray cluster address
  runtime_env: ...
```

The `actor_rollout_ref` section contains settings for the distributed actor-rollout architecture, including FSDP parameters, vLLM settings, and resource allocation.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:1-19](), [rllm/trainer/verl/train_agent_ppo.py:29-53]()

### Tinker Backend Configuration

The Tinker backend uses a simplified configuration structure:

```yaml
tinker_base_url: null              # Tinker service URL

model:
  name: "Qwen/Qwen3-8B"
  lora_rank: 32
  train_unembed: true
  train_attn: true
  train_mlp: true

training:
  group_size: 16
  learning_rate: 2e-5
  num_minibatches: 1

algorithm:
  adv_estimator: grpo
  grouping_level: 'trajectory'
  remove_constant_reward_groups: false
```

**Sources:** [rllm/trainer/config/tinker_rl_trainer.yaml:6-45](), [rllm/trainer/tinker/tinker_agent_trainer.py:48-94]()

### Fireworks Backend Configuration

The Fireworks backend adds cloud-specific settings:

```yaml
fireworks:
  deployment_id: null              # Fireworks deployment ID
  model_id_prefix: test-model      # Model identifier prefix
  concurrency: 32                  # Concurrent requests
```

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:85-88]()

## Configuration Resolution and Interpolation

Hydra supports variable interpolation and resolution:

```yaml
# Simple interpolation
data:
  train_batch_size: 64
  gen_batch_size: ${data.train_batch_size}

# Function interpolation (requires resolver registration)
data:
  train_batch_size: 64
  gen_batch_size: ${mul:${data.train_batch_size},${rllm.rejection_sample.multiplier}}

# Resolution in code
OmegaConf.register_new_resolver("mul", lambda x, y: int(x) * int(y))
OmegaConf.resolve(config)
```

**Sources:** [rllm/trainer/verl/train_agent_ppo.py:81-82](), [rllm/trainer/config/agent_ppo_trainer.yaml:18]()

## Configuration Validation

Configuration is validated at multiple stages:

### Compile-Time Validation

Hydra validates YAML syntax and structure:
- Required fields are present
- Types match expected values
- References resolve correctly

### Runtime Validation

Trainers perform additional validation:

```python
def _validate_config(self):
    assert self.workflow_class is not None, "workflow_class is required"
    assert self.config.actor_rollout_ref.hybrid_engine is True
    assert self.config.actor_rollout_ref.rollout.mode == "async"
    assert self.use_rm is False
    
    if self.config.rllm.rejection_sample.multiplier != 1:
        assert self.config.rllm.rejection_sample.enable is True
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:86-93]()

## Logging Configuration

The `trainer.logger` field accepts a list of logging backends:

```yaml
trainer:
  logger: ['console', 'wandb', 'tensorboard']
  project_name: 'my-project'
  experiment_name: 'my-experiment'
```

The `Tracking` class initializes requested loggers and provides a unified interface:

```python
tracking_logger = Tracking(
    project_name=self.config.trainer.project_name,
    experiment_name=self.config.trainer.experiment_name,
    default_backend=logger_backend,
    config=OmegaConf.to_container(self.config, resolve=True),
)

tracking_logger.log(data=metrics, step=batch_idx)
```

**Sources:** [rllm/utils/tracking.py:82-184](), [rllm/trainer/tinker/tinker_agent_trainer.py:139-144]()

## Resume from Checkpoint

The configuration system supports resuming training from checkpoints:

### Tinker Backend Resume

```yaml
trainer:
  resume_from_tinker_id: 'tinker://7af7f6f0-e8f9-4124-ab93-e7f08eb54a9d/weights/000060'
```

The Tinker trainer parses the model ID and loads the checkpoint:

```python
tinker_model_id = OmegaConf.select(self.config, "trainer.resume_from_tinker_id", default=None)
if tinker_model_id:
    checkpoint_name = tinker_model_id.split("/weights/")[-1]
    batch = int(checkpoint_name)
    sampler_path = tinker_model_id.replace("/weights/", "/sampler_weights/")
    resume_info = {
        "state_path": tinker_model_id,
        "sampler_path": sampler_path,
        "batch": batch,
    }
```

**Sources:** [rllm/trainer/tinker/tinker_policy_trainer.py:75-100](), [examples/math_tinker/train_math_tinker.sh:5-8]()

---

# Page: Stepwise Advantage

# Stepwise Advantage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)
- [scripts/agent/webarena/run_webarena_stepwise.sh](scripts/agent/webarena/run_webarena_stepwise.sh)

</details>



## Overview

Stepwise Advantage is a training technique that enables fine-grained credit assignment in multi-step agent trajectories by computing advantages at the individual step level rather than the trajectory level. This approach allows the model to learn from each intermediate reasoning step during multi-turn interactions, rather than only from the final outcome.

This feature is particularly useful for:
- **Multi-step reasoning tasks** where intermediate steps are valuable (e.g., mathematical problem solving, code debugging)
- **Interactive environments** where agents take multiple actions before receiving a reward
- **Long trajectories** where delayed reward attribution can be challenging

For information about trajectory processing and reward computation, see [Trajectory Processing](#6.3). For details on advantage estimation algorithms (GRPO, PPO, REINFORCE), see the Verl documentation on advantage computation.

**Sources**: [rllm/trainer/config/agent_ppo_trainer.yaml:49-52](), [rllm/trainer/verl/agent_ppo_trainer.py:57-60]()

## Configuration

Stepwise Advantage is configured through the `rllm.stepwise_advantage` section in training configuration files:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable` | bool | `False` | Whether to enable stepwise advantage computation |
| `mode` | str | `"broadcast"` | Advantage computation mode: `"broadcast"` or `"per_step"` |
| `normalize_by_steps` | bool | `False` | Whether to normalize advantages by the number of steps in a trajectory |

Example configuration:
```yaml
rllm:
  stepwise_advantage:
    enable: True
    mode: broadcast  # or per_step
    normalize_by_steps: False
```

When `enable: False`, trajectories are processed as single samples with advantages computed only on the final output. When `enable: True`, each step in a trajectory becomes a training sample with its own advantage calculation.

**Sources**: [rllm/trainer/config/agent_ppo_trainer.yaml:49-52](), [rllm/trainer/verl/agent_ppo_trainer.py:57-60]()

## Modes of Operation

### Per-Step Mode

In `per_step` mode, each step receives an independent advantage calculation based on its Monte Carlo return. This mode treats each step as a distinct training sample where the reward assignment comes from the trajectory's return-to-go from that step onward.

**Key Characteristics**:
- Each step's `mc_returns` (Monte Carlo returns) is used as the reward signal
- Step IDs are used as the unique identifier for grouping in advantage computation
- All non-padded steps are included in training
- Advantages are computed independently for each step

**When to Use**:
- Tasks where intermediate steps should be optimized independently
- Environments with step-level rewards or dense reward signals
- When you want maximum granularity in credit assignment

**Implementation**: The system sets `batch.batch["token_level_rewards"] = batch.batch["mc_returns"]` and uses `step_ids` as the UID for advantage grouping.

**Sources**: [rllm/trainer/verl/agent_ppo_trainer.py:366-369](), [rllm/trainer/verl/agent_workflow_trainer.py:333-334]()

### Broadcast Mode

In `broadcast` mode, advantages are computed only on the last step of each trajectory, then "broadcast" (copied) to all intermediate steps of the same trajectory. This approach maintains trajectory-level credit assignment while still enabling step-level training.

**Key Characteristics**:
- Only last steps of trajectories are used for advantage computation
- Computed advantages are then applied to all steps in the trajectory
- Intermediate steps receive the same advantage as their trajectory's final step
- More memory-efficient than per_step mode

**When to Use**:
- Tasks with sparse rewards only at trajectory completion
- When intermediate steps are means to an end (e.g., solving math problems)
- When you want step-level training samples but trajectory-level credit
- Memory-constrained environments (fewer samples for advantage computation)

**Implementation**: The system separates last steps and intermediate steps, computes advantages on last steps using `trajectory_ids`, then broadcasts advantages back to intermediate steps via `_stepwise_advantage_broadcast`.

**Sources**: [rllm/trainer/verl/agent_ppo_trainer.py:373-399](), [rllm/trainer/verl/agent_workflow_trainer.py:345-369]()

## Implementation Architecture

### Data Flow Pipeline

```mermaid
flowchart TD
    Start["AgentWorkflowEngine.execute_tasks_verl<br/>receives batch: DataProto"]
    CheckMode{"config.rllm.stepwise_advantage.enable?"}
    
    Start --> Transform["transform_results_for_verl()<br/>episodes: list[Episode]"]
    Transform --> CheckMode
    
    CheckMode -->|False| TrajectoryMode["Trajectory-Level Mode"]
    CheckMode -->|True| StepMode["Step-Level Mode"]
    
    TrajectoryMode --> CheckSteps{"len(trajectory.steps) > 1?"}
    CheckSteps -->|Yes| CumulativeToken["chat_parser.tokenize_and_mask_cumulative()<br/>entire chat_completions"]
    CheckSteps -->|No| DirectToken["Use ModelOutput.prompt_ids<br/>and completion_ids directly"]
    CumulativeToken --> SingleSample["prompts.append(prompt)<br/>responses.append(response)<br/>traj_mask.append(mask)"]
    DirectToken --> SingleSample
    SingleSample --> TrajectoryReward["traj_rewards_batch[i, resp_len-1] = trajectory.reward"]
    
    StepMode --> StepIteration["for step in trajectory.steps"]
    StepIteration --> StepToken["chat_parser.tokenize_and_mask()<br/>step.chat_completions"]
    StepToken --> MultipleSamples["prompts.append(prompt)<br/>responses.append(response)<br/>traj_mask.append(mask)"]
    MultipleSamples --> StepReward["step_rewards_batch[i, resp_len-1] = step.reward"]
    
    TrajectoryReward --> BuildTensors["Build tensors dict:<br/>input_ids, attention_mask<br/>position_ids, response_mask<br/>traj_rewards, step_rewards"]
    StepReward --> BuildTensors
    
    BuildTensors --> BuildNonTensors["Build non_tensors dict:<br/>episode_ids, trajectory_ids<br/>step_ids, step_nums<br/>is_last_step, is_pad_step"]
    BuildNonTensors --> CreateProto["DataProto.from_dict()<br/>with repeat_counts"]
    CreateProto --> End["Return DataProto"]
```

**Diagram: Episode to DataProto Transformation in AgentWorkflowEngine**

The transformation occurs in `AgentWorkflowEngine.transform_results_for_verl` which converts `Episode` objects into `DataProto` format for training:

**Without Stepwise Advantage** ([agent_workflow_engine.py:274-312]()):
- Multi-step trajectories: `tokenize_and_mask_cumulative` creates single sample from full conversation
- Single-step trajectories: Direct use of `step.model_output.prompt_ids` and `completion_ids`
- One training sample per trajectory
- `traj_rewards_batch[i, resp_len-1] = traj_reward` assigns reward to final token

**With Stepwise Advantage** ([agent_workflow_engine.py:319-348]()):
- Each `step` in `trajectory.steps` is processed independently
- `tokenize_and_mask` creates separate prompt/response for each step
- `step_ids.append(f"{trajectory_id}_step{step_idx}")` creates unique identifier
- `step_rewards_batch[i, resp_len-1] = step.reward` assigns per-step rewards
- `step_nums` stores total steps per trajectory for tracking

**Sources**: [rllm/engine/agent_workflow_engine.py:218-473]()

### Advantage Computation Flow

```mermaid
flowchart TD
    BatchInput["fit_agent() training loop<br/>batch: DataProto"]
    
    CheckStepwise{"config.rllm.stepwise_advantage.enable?"}
    BatchInput --> CheckStepwise
    
    CheckStepwise -->|False| TrajectoryUID["batch.non_tensor_batch['uid'] =<br/>batch.non_tensor_batch['step_ids']"]
    CheckStepwise -->|True| CheckMode{"config.rllm.stepwise_advantage.mode?"}
    
    CheckMode -->|per_step| PerStepSetup["Per-Step Mode Setup"]
    CheckMode -->|broadcast| BroadcastSetup["Broadcast Mode Setup"]
    
    PerStepSetup --> UseStepReturns["batch.batch['token_level_scores'] =<br/>batch.batch['step_rewards']"]
    UseStepReturns --> UseStepIDs["batch.non_tensor_batch['uid'] =<br/>batch.non_tensor_batch['step_ids']"]
    UseStepIDs --> ComputeAdvPerStep["compute_advantage(batch)<br/>from verl.trainer.ppo.ray_trainer"]
    
    BroadcastSetup --> UseTrajectoryRewards["batch.batch['token_level_scores'] =<br/>batch.batch['traj_rewards']"]
    UseTrajectoryRewards --> SplitBatch["is_last_step = batch.non_tensor_batch['is_last_step']<br/>last_step_indices = np.where(is_last_step == True)<br/>not_last_step_indices = np.where(is_last_step == False)"]
    SplitBatch --> SelectLast["batch = batch.select_idxs(last_step_indices)"]
    SelectLast --> ComputeAdvLast["compute_advantage(batch)<br/>on last_steps only"]
    ComputeAdvLast --> BroadcastAdv["_stepwise_advantage_broadcast(batch, non_last_step_batch)<br/>copy advantages to intermediate steps"]
    BroadcastAdv --> MergeBatch["batch = DataProto.concat([batch, non_last_step_batch])"]
    
    TrajectoryUID --> SetScores["batch.batch['token_level_scores'] =<br/>batch.batch['traj_rewards']"]
    SetScores --> ComputeAdvTraj["compute_advantage(batch)"]
    
    ComputeAdvPerStep --> RemoveInvalid["is_valid = batch.non_tensor_batch['is_valid']<br/>batch = batch.select_idxs(valid_idxs)"]
    MergeBatch --> RemoveInvalid
    ComputeAdvTraj --> RemoveInvalid
    
    RemoveInvalid --> PadWorld["_pad_dataproto_to_world_size(batch)<br/>for distributed training"]
    PadWorld --> Output["batch with 'advantages' and 'returns'<br/>ready for actor.update_actor()"]
```

**Diagram: Advantage Computation in AgentWorkflowPPOTrainer.fit_agent**

The advantage computation in the training loop varies by mode:

**Per-Step Mode Flow** ([agent_workflow_trainer.py:337-338]()):
1. `batch.batch["token_level_scores"] = batch.batch["step_rewards"]` uses per-step rewards
2. `batch.non_tensor_batch["uid"] = batch.non_tensor_batch["step_ids"]` for independent grouping
3. `compute_advantage()` called on all steps
4. Each step receives its own advantage based on `step_rewards`

**Broadcast Mode Flow** ([agent_workflow_trainer.py:356-380]()):
1. `batch.batch["token_level_scores"] = batch.batch["traj_rewards"]` uses trajectory rewards
2. `is_last_step = batch.non_tensor_batch["is_last_step"]` identifies last steps
3. `batch.select_idxs(last_step_indices)` extracts only last steps
4. `compute_advantage(batch)` called only on last steps
5. `_stepwise_advantage_broadcast()` propagates advantages to `non_last_step_batch`
6. `DataProto.concat()` merges last and non-last steps back together

**Trajectory Mode Flow** (stepwise disabled):
1. `batch.non_tensor_batch["uid"] = batch.non_tensor_batch["step_ids"]` (equals `trajectory_ids` when not stepwise)
2. `batch.batch["token_level_scores"] = batch.batch["traj_rewards"]`
3. Standard `compute_advantage()` on complete trajectories

**Sources**: [rllm/trainer/verl/agent_workflow_trainer.py:332-380](), [rllm/trainer/verl/agent_ppo_trainer.py:365-399]()

### Broadcast Advantage Propagation

The `_stepwise_advantage_broadcast` method implements the core logic for copying advantages from last steps to intermediate steps:

```mermaid
flowchart TD
    Input["_stepwise_advantage_broadcast(last_step_batch, other_step_batch)"]
    
    ExtractLast["last_advantages = last_step_batch.batch['advantages']<br/>last_returns = last_step_batch.batch['returns']<br/>last_trajectory_ids = last_step_batch.non_tensor_batch['trajectory_ids']"]
    
    Input --> ExtractLast
    
    ExtractLast --> CreateMap["Build mapping:<br/>adv_map = {trajectory_id: advantage}<br/>ret_map = {trajectory_id: return}"]
    
    CreateMap --> GetOther["other_trajectory_ids =<br/>other_step_batch.non_tensor_batch['trajectory_ids']"]
    
    GetOther --> Lookup["For each step in other_step_batch:<br/>advantage = adv_map[trajectory_id]<br/>return = ret_map[trajectory_id]"]
    
    Lookup --> Assign["other_step_batch.batch['advantages'] = looked_up_advantages<br/>other_step_batch.batch['returns'] = looked_up_returns"]
    
    Assign --> Output["Return: other_step_batch updated with<br/>advantages and returns from last steps"]
```

**Diagram: _stepwise_advantage_broadcast in RayPPOTrainer**

The broadcasting mechanism in `RayPPOTrainer._stepwise_advantage_broadcast` ensures all steps in a trajectory share the same advantage:

1. **Extract from last steps**: Advantages and returns computed on `last_step_batch` using `compute_advantage()`
2. **Build mapping**: Create `dict` mapping `trajectory_id` → `advantage` and `trajectory_id` → `return`
3. **Lookup for other steps**: Each step in `other_step_batch` looks up its `trajectory_id` in the mapping
4. **Assign**: `other_step_batch.batch["advantages"]` and `returns` are populated with looked-up values

This maintains trajectory-level credit assignment (reward from trajectory completion) while enabling step-level policy updates (gradients through each intermediate step). The method is called after `compute_advantage()` on last steps, and before concatenating batches back together.

**Sources**: [rllm/trainer/verl/agent_workflow_trainer.py:379](), [rllm/trainer/verl/agent_ppo_trainer.py:397]()

## Training Loop Integration

### Batch Processing Differences

Stepwise advantage significantly affects how batches are constructed and processed during training:

| Aspect | Without Stepwise | With Stepwise (per_step) | With Stepwise (broadcast) |
|--------|------------------|--------------------------|---------------------------|
| **Samples per episode** | 1 | N (number of steps) | N (number of steps) |
| **UID for grouping** | `trajectory_ids` | `step_ids` | `step_ids` (data), `trajectory_ids` (advantage) |
| **Reward signal** | `traj_rewards` | `step_rewards` (mc_returns) | `traj_rewards` |
| **Advantage computation** | All trajectories | All non-padded steps | Last steps only |
| **Batch reshaping** | Direct repeat counts | Sample-level repeat | Filter + pad logic |

**Sources**: [rllm/trainer/verl/agent_workflow_trainer.py:327-369]()

### World Size Padding and Filtering

When stepwise advantage is enabled with broadcast mode, the training loop requires careful batch manipulation to ensure proper distributed training:

```mermaid
flowchart TD
    Start["fit_agent() receives new_batch<br/>from execute_tasks_verl()"]
    
    CheckRejection{"config.rllm.rejection_sample.enable?"}
    Start --> CheckRejection
    
    CheckRejection -->|True| RejectFilter["Filter by task_ids:<br/>drop all-correct and all-incorrect episodes"]
    CheckRejection -->|False| CheckBroadcast
    RejectFilter --> AccumBatch["Accumulate in batch variable<br/>until solve_partial >= train_batch_size"]
    AccumBatch --> CheckBroadcast
    
    CheckBroadcast{"stepwise_advantage.mode == 'broadcast'?"}
    
    CheckBroadcast -->|Yes| SplitSteps["is_last_step = batch.non_tensor_batch['is_last_step']<br/>last_step_batch = batch.select_idxs(last_step_indices)<br/>non_last_step_batch = batch.select_idxs(not_last_step_indices)"]
    CheckBroadcast -->|No| DirectPad["_pad_dataproto_to_world_size(batch)"]
    
    SplitSteps --> RoundDown["max_batch_size = (last_step_batch.shape[0] // world_size) * world_size<br/>last_step_batch = last_step_batch[:max_batch_size]"]
    RoundDown --> FilterNonLast["valid_trajectory_ids = last_step_batch.non_tensor_batch['trajectory_ids']<br/>mask = np.isin(non_last_step_trajectory_ids, valid_trajectory_ids)<br/>non_last_step_batch = non_last_step_batch[mask]"]
    FilterNonLast --> ConcatPad["batch = DataProto.concat([last_step_batch, non_last_step_batch])<br/>batch = _pad_dataproto_to_world_size(batch)"]
    
    ConcatPad --> ComputeAdv["compute_advantage(batch)"]
    DirectPad --> ComputeAdv
    
    ComputeAdv --> BroadcastCheck{"stepwise_advantage.mode == 'broadcast'?"}
    BroadcastCheck -->|Yes| SplitAgain["Split batch again into last_steps and non_last_steps"]
    BroadcastCheck -->|No| RemoveInvalid
    
    SplitAgain --> BroadcastAdv["_stepwise_advantage_broadcast(batch, non_last_step_batch)"]
    BroadcastAdv --> ConcatFinal["batch = DataProto.concat([batch, non_last_step_batch])"]
    
    ConcatFinal --> RemoveInvalid["is_valid = batch.non_tensor_batch['is_valid']<br/>valid_idxs = np.where(is_valid == True)[0]<br/>batch = batch.select_idxs(valid_idxs)"]
    
    RemoveInvalid --> PadFinal["_pad_dataproto_to_world_size(batch)"]
    PadFinal --> Balance["_balance_batch(batch)<br/>distribute tokens across DP ranks"]
    Balance --> UpdateActor["actor_rollout_wg.update_actor(batch)"]
```

**Diagram: Batch Processing Pipeline in AgentWorkflowPPOTrainer.fit_agent**

The filtering and padding pipeline ensures proper distributed training:

1. **Rejection Sampling** ([agent_workflow_trainer.py:202-263]()): Filters episodes by `task_ids`, dropping all-correct and all-incorrect, accumulates until `solve_partial >= train_batch_size`

2. **Broadcast Mode Splitting** ([agent_workflow_trainer.py:265-292]()): 
   - `batch.select_idxs()` splits into `last_step_batch` and `non_last_step_batch`
   - Rounds down `last_step_batch` to `world_size` multiple
   - Filters `non_last_step_batch` to match valid `trajectory_ids`
   - `DataProto.concat()` and `_pad_dataproto_to_world_size()` for advantage computation

3. **Advantage Computation** ([agent_workflow_trainer.py:331-380]()): Different paths based on mode

4. **Invalid Removal** ([agent_workflow_trainer.py:383-385]()): Removes steps where `is_valid == False` (from compact filtering)

5. **Final Padding** ([agent_workflow_trainer.py:393-401]()): `_pad_dataproto_to_world_size()` and `_balance_batch()` prepare for gradient update

**Sources**: [rllm/trainer/verl/agent_workflow_trainer.py:189-419]()

### Enforcement of Max Lengths

Stepwise advantage affects how prompt and response length limits are enforced in `AgentExecutionEngine`:

**Without Stepwise Advantage** ([agent_ppo_trainer.py:82]()):
- `enforce_max_prompt_length=False` passed to `AsyncAgentExecutionEngine`
- `max_prompt_length` and `max_response_length` apply to entire cumulative trajectory
- Length check at agent initialization, not per-step
- Allows long conversations to accumulate

**With Stepwise Advantage** ([agent_ppo_trainer.py:82]()):
- `enforce_max_prompt_length=True` passed to `AsyncAgentExecutionEngine`
- In `run_agent_trajectory_async`, at each step:
  ```python
  if enforce_max_prompt_length:
      prompt_str = self.chat_parser.parse(prompt_messages, add_generation_prompt=True, is_first_msg=True)
      prompt_len = len(self.tokenizer.encode(prompt_str, add_special_tokens=False))
      if prompt_len > self.max_prompt_length:
          termination_reason = "PROMPT_TRUNCATION"
          break
  ```
- Each step's prompt checked independently against `max_prompt_length`
- Prevents individual steps from creating oversized training samples
- Trajectories terminate with `TerminationReason.MAX_PROMPT_LENGTH_EXCEEDED` if any step exceeds limit

This per-step enforcement ensures memory stability when training on individual steps, as each sample's size is bounded.

**Sources**: [rllm/trainer/verl/agent_ppo_trainer.py:82](), [rllm/engine/agent_execution_engine.py:228-238](), [rllm/engine/rollout/verl_engine.py:77-78]()

## Metadata and Tracking

### DataProto Metadata Fields

When stepwise advantage is enabled, additional metadata fields are populated in the `DataProto.non_tensor_batch`:

| Field | Type | Description | Created In |
|-------|------|-------------|------------|
| `episode_ids` | `np.ndarray` | Unique identifier for each episode/rollout | `transform_results_for_verl` |
| `trajectory_ids` | `np.ndarray` | Unique identifier per trajectory (e.g., `"task_123_solver"`) | `transform_results_for_verl` |
| `step_ids` | `np.ndarray` | Unique identifier per step (e.g., `"task_123_solver_step0"`) | `transform_results_for_verl` |
| `step_nums` | `np.ndarray` | Total number of steps in trajectory (repeated for each step) | `transform_results_for_verl` |
| `is_last_step` | `np.ndarray` | `True` if this is the last step of a trajectory | `transform_results_for_verl` |
| `is_pad_step` | `np.ndarray` | `True` if this is a padding step (added to reach `world_size` multiple) | `_pad_dataproto_to_world_size` |
| `is_valid` | `np.ndarray` | `True` if step passed compact filtering (based on `termination_reasons`) | `transform_results_for_verl` |
| `termination_reasons` | `np.ndarray` | `TerminationReason.value` for each step | `transform_results_for_verl` |
| `is_correct` | `np.ndarray` | Boolean indicating if episode achieved goal | `transform_results_for_verl` |

These fields enable:
- **Grouping**: `trajectory_ids` groups steps for broadcast mode advantage computation
- **Filtering**: `is_last_step` identifies final steps for advantage computation in broadcast mode
- **Padding Tracking**: `is_pad_step` marks artificially added samples for later removal
- **Compact Filtering**: `is_valid` masks steps with unwanted `termination_reasons` (timeout, error, etc.)

Fields are set in `AgentWorkflowEngine.transform_results_for_verl`:
```python
non_tensors = {
    "episode_ids": np.array(episode_ids),
    "trajectory_ids": np.array(trajectory_ids),
    "step_ids": np.array(step_ids),
    "step_nums": np.array(step_nums),
    "is_correct": np.array(is_correct),
    "termination_reasons": np.array([x.value for x in termination_reasons]),
    "is_valid": np.array(is_valid),
    "is_last_step": np.array(is_last_step),
    "is_pad_step": np.array([False] * len(episode_ids)),
}
```

**Sources**: [rllm/engine/agent_workflow_engine.py:436-448](), [rllm/engine/agent_workflow_engine.py:357-361]()

### Compact Filtering Integration

The `compact_filtering` configuration works with stepwise advantage to mask out steps with specific termination reasons:

```yaml
rllm:
  compact_filtering:
    enable: True
    mask_max_prompt_length_exceeded: True
    mask_max_response_length_exceeded: True
    mask_env_done: False
    mask_max_turns_exceeded: True
    mask_timeout: True
    mask_unknown: False
    mask_error: True
```

When compact filtering is enabled, the `is_valid` flag is set to `False` for steps matching filtered termination reasons. These steps are:
1. Included in the batch during advantage computation (for proper grouping)
2. Removed before model updates ([agent_workflow_trainer.py:372-374]())

This allows trajectories to be partially trained on (e.g., valid steps before timeout) while excluding invalid steps from gradient computation.

**Sources**: [rllm/engine/agent_workflow_engine.py:402-409](), [rllm/trainer/verl/agent_workflow_trainer.py:372-374]()

## Technical Considerations

### Memory and Compute Implications

**Increased Batch Size**: Stepwise advantage multiplies the effective batch size by the average number of steps per trajectory. If trajectories have an average of 5 steps, the batch processed by `compute_advantage()` will be 5× larger.

**Memory Usage**:
- **per_step mode**: Maximum memory usage, as all steps are processed through advantage computation
- **broadcast mode**: Reduced memory usage, only last steps processed through advantage computation (typically 20-50% of total steps)
- **Padding overhead**: Multiple padding stages can temporarily increase memory usage

**Compute Cost**:
- Additional tokenization overhead (each step tokenized separately)
- More forward passes for `compute_log_prob` (one per step vs. one per trajectory)
- Advantage computation scales with number of steps

**Mitigation Strategies**:
1. Use broadcast mode instead of per_step when possible
2. Enable compact filtering to remove invalid steps early
3. Adjust `ppo_mini_batch_size` and `ppo_max_token_len_per_gpu` based on average steps
4. Use rejection sampling to filter out fully correct/incorrect episodes

**Sources**: [rllm/trainer/verl/agent_workflow_trainer.py:243-270]()

### Best Practices

**When to Enable Stepwise Advantage**:
- Multi-step reasoning tasks (math, code, planning)
- Interactive environments with multiple turns
- Tasks where intermediate steps have pedagogical value
- When SFT data shows multi-step reasoning patterns

**When to Use per_step vs broadcast**:
- **per_step**: Dense reward environments, step-level rewards, maximum granularity
- **broadcast**: Sparse reward environments, trajectory completion rewards, memory constraints

**Configuration Recommendations**:

For multi-step math problems (sparse reward):
```yaml
rllm:
  stepwise_advantage:
    enable: True
    mode: broadcast
    normalize_by_steps: False
  compact_filtering:
    enable: True
    mask_max_prompt_length_exceeded: True
    mask_timeout: True
```

For interactive environments (dense rewards):
```yaml
rllm:
  stepwise_advantage:
    enable: True
    mode: per_step
    normalize_by_steps: True
  compact_filtering:
    enable: False
```

**Debugging Tips**:
1. Check `step_nums` distribution to understand trajectory length variance
2. Monitor `is_pad_step` percentage to assess padding overhead
3. Track `is_valid` percentage to measure compact filtering impact
4. Compare `last_step_batch.batch["input_ids"].shape[0]` before and after world_size rounding

**Sources**: [rllm/trainer/config/agent_ppo_trainer.yaml:49-61](), [rllm/trainer/verl/agent_workflow_trainer.py:243-274]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/engine/agent_sdk_engine.py](rllm/engine/agent_sdk_engine.py)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/agent_sft_trainer.py](rllm/trainer/agent_sft_trainer.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_ppo_trainer_pipeline.py](rllm/trainer/verl/agent_ppo_trainer_pipeline.py)
- [rllm/trainer/verl/agent_sdk_trainer.py](rllm/trainer/verl/agent_sdk_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer_fireworks.py](rllm/trainer/verl/agent_workflow_trainer_fireworks.py)
- [rllm/trainer/verl/sft_dataset.py](rllm/trainer/verl/sft_dataset.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)
- [rllm/trainer/verl/train_agent_ppo_pipeline.py](rllm/trainer/verl/train_agent_ppo_pipeline.py)
- [rllm/trainer/verl/train_workflow_pipeline.py](rllm/trainer/verl/train_workflow_pipeline.py)

</details>



## Purpose and Scope

This page documents advanced features and optimization techniques in RLLM for improving training efficiency, data quality, and debugging capabilities. These features are typically used when scaling to production workloads or addressing specific training challenges.

Topics covered include:
- **Rejection Sampling and Filtering**: Improving training data quality by filtering low-information episodes ([8.2](#8.2))
- **Stepwise Advantage Computation**: Computing advantages for multi-step agent trajectories ([7.3](#7.3))
- **Distillation**: Training student models from teacher model outputs ([8.3](#8.3))
- **Trace Collection**: Debugging and monitoring LLM calls during training ([8.4](#8.4))
- **Distributed Training**: Ray-based distributed execution and memory optimization ([8.1](#8.1))

For basic training configuration, see [Training Configuration](#7). For core agent-environment interaction, see [Core Architecture](#2).

---

## Rejection Sampling and Data Quality Control

RLLM implements two complementary filtering mechanisms to improve training data quality: **rejection sampling** filters entire tasks based on reward distribution, while **compact filtering** removes individual episodes based on termination reasons.

### Rejection Sampling

Rejection sampling filters out tasks where all rollouts either completely succeed or completely fail, as these provide minimal learning signal for GRPO-style advantage estimation. The system groups rollouts by task UID and checks reward distributions.

**Configuration** ([rllm/trainer/config/agent_ppo_trainer.yaml:62-64]()):
```yaml
rllm:
  rejection_sample:
    enable: False
    multiplier: 1  # Generate multiplier × train_batch_size tasks
```

**Implementation Logic** ([rllm/trainer/verl/agent_workflow_trainer.py:199-218]()):
- Groups episodes by `task_ids` 
- Marks tasks as `solve_none` if all rewards ≤ 0
- Marks tasks as `solve_all` if all rewards ≥ 1
- Only tasks with mixed success/failure (solve_partial) are retained

When `rejection_sample.enable=True`, the trainer accumulates batches until `train_batch_size` tasks with partial success are collected, then randomly samples from these filtered tasks.

### Compact Filtering

Compact filtering removes individual episodes based on specific termination conditions, useful for eliminating malformed or failed episodes without discarding entire tasks.

**Configuration** ([rllm/trainer/config/agent_ppo_trainer.yaml:53-61]()):
```yaml
rllm:
  compact_filtering:
    enable: False
    mask_max_prompt_length_exceeded: True
    mask_max_response_length_exceeded: True
    mask_env_done: False
    mask_max_turns_exceeded: True
    mask_timeout: True
    mask_unknown: False
    mask_error: True
```

**Implementation** ([rllm/engine/agent_workflow_engine.py:427-434]()):
Episodes are marked as invalid based on their `termination_reason` field, then filtered after advantage computation using the `is_valid` non-tensor field ([rllm/trainer/verl/agent_workflow_trainer.py:383-385]()).

#### Rejection Sampling and Filtering Pipeline

```mermaid
graph TB
    subgraph "Episode Generation"
        GenEpisodes["generate_trajectories()<br/>(N × train_batch_size episodes)"]
        EpisodeBatch["DataProto<br/>episode_ids, task_ids<br/>is_correct, termination_reasons"]
    end
    
    subgraph "Rejection Sampling"
        GroupByTask["Group by task_ids"]
        CheckRewards["Check reward distribution<br/>per task"]
        
        SolveNone["solve_none:<br/>all rewards ≤ 0"]
        SolveAll["solve_all:<br/>all rewards ≥ 1"]
        SolvePartial["solve_partial:<br/>mixed rewards"]
        
        DropTask["Drop task<br/>(all episodes)"]
        AccumulateBatch["Accumulate until<br/>train_batch_size partial tasks"]
    end
    
    subgraph "Compact Filtering"
        CheckTermination["Check termination_reason<br/>per episode"]
        
        MaxPrompt["MAX_PROMPT_LENGTH_EXCEEDED"]
        MaxResponse["MAX_RESPONSE_LENGTH_EXCEEDED"]
        MaxTurns["MAX_TURNS_EXCEEDED"]
        Timeout["TIMEOUT"]
        Error["ERROR"]
        
        MarkInvalid["Mark is_valid=False<br/>(single episode)"]
        ComputeAdv["Compute advantages<br/>(all episodes)"]
        FilterInvalid["Filter where is_valid=True"]
    end
    
    subgraph "Final Batch"
        PadWorldSize["Pad to world_size multiple"]
        UpdateModel["update_actor()"]
    end
    
    GenEpisodes --> EpisodeBatch
    EpisodeBatch --> GroupByTask
    GroupByTask --> CheckRewards
    
    CheckRewards --> SolveNone
    CheckRewards --> SolveAll
    CheckRewards --> SolvePartial
    
    SolveNone --> DropTask
    SolveAll --> DropTask
    SolvePartial --> AccumulateBatch
    
    AccumulateBatch --> CheckTermination
    CheckTermination --> MaxPrompt
    CheckTermination --> MaxResponse
    CheckTermination --> MaxTurns
    CheckTermination --> Timeout
    CheckTermination --> Error
    
    MaxPrompt --> MarkInvalid
    MaxResponse --> MarkInvalid
    MaxTurns --> MarkInvalid
    Timeout --> MarkInvalid
    Error --> MarkInvalid
    
    MarkInvalid --> ComputeAdv
    ComputeAdv --> FilterInvalid
    FilterInvalid --> PadWorldSize
    PadWorldSize --> UpdateModel
```

**Sources**: [rllm/trainer/verl/agent_workflow_trainer.py:199-256](), [rllm/engine/agent_workflow_engine.py:427-434](), [rllm/trainer/config/agent_ppo_trainer.yaml:53-64]()

---

## Stepwise Advantage Computation

For multi-step agents (e.g., WebArena, SWE tasks), RLLM supports computing advantages at each intermediate step rather than only at episode termination. This is critical for learning credit assignment in long trajectories.

### Modes

Two modes are supported via `rllm.stepwise_advantage.mode`:

| Mode | Description | Use Case |
|------|-------------|----------|
| `broadcast` | Compute advantage at last step, broadcast to intermediate steps | Default for most multi-step workflows |
| `per_step` | Compute advantage independently at each step using step rewards | Fine-grained credit assignment |

**Configuration** ([rllm/trainer/config/agent_ppo_trainer.yaml:49-52]()):
```yaml
rllm:
  stepwise_advantage:
    enable: False  # Set to True for multi-step agents
    mode: broadcast  # or per_step
    normalize_by_steps: False
```

### Broadcast Mode Implementation

When `mode: broadcast`, the system:

1. **Splits batch** into last steps and intermediate steps ([rllm/trainer/verl/agent_workflow_trainer.py:357-361]())
2. **Computes advantages** only on last steps using terminal rewards
3. **Broadcasts advantages** to intermediate steps via `_stepwise_advantage_broadcast()` ([rllm/trainer/verl/agent_workflow_trainer.py:377-380]())

The broadcast logic ([rllm/trainer/verl/agent_ppo_trainer.py:394-399]()) copies advantage values from the last step to all intermediate steps in each trajectory, enabling gradient flow through the entire multi-step chain.

### Per-Step Mode Implementation

When `mode: per_step`, each step receives its own advantage computed from `step_rewards` instead of `traj_rewards` ([rllm/trainer/verl/agent_workflow_trainer.py:337-338]()). This requires the workflow to assign meaningful rewards at each step.

#### Stepwise Advantage Flow

```mermaid
graph TB
    subgraph "Trajectory Structure"
        Episode["Episode<br/>task_id: abc123"]
        Traj1["Trajectory: solver<br/>steps: [step0, step1, step2]"]
        Traj2["Trajectory: judge<br/>steps: [step0]"]
        
        Episode --> Traj1
        Episode --> Traj2
    end
    
    subgraph "DataProto Transformation"
        TransformEpisodes["transform_results_for_verl()"]
        
        Step0Solver["step_id: abc123_solver_step0<br/>traj_rewards: 1.0<br/>step_rewards: 0.0<br/>is_last_step: False"]
        Step1Solver["step_id: abc123_solver_step1<br/>traj_rewards: 1.0<br/>step_rewards: 0.0<br/>is_last_step: False"]
        Step2Solver["step_id: abc123_solver_step2<br/>traj_rewards: 1.0<br/>step_rewards: 1.0<br/>is_last_step: True"]
        Step0Judge["step_id: abc123_judge_step0<br/>traj_rewards: 0.0<br/>step_rewards: 0.0<br/>is_last_step: True"]
        
        TransformEpisodes --> Step0Solver
        TransformEpisodes --> Step1Solver
        TransformEpisodes --> Step2Solver
        TransformEpisodes --> Step0Judge
    end
    
    subgraph "Broadcast Mode"
        SplitBatch["Split by is_last_step"]
        LastSteps["Last steps only:<br/>step2_solver, step0_judge"]
        IntermediateSteps["Intermediate steps:<br/>step0_solver, step1_solver"]
        
        ComputeAdvLast["compute_advantage()<br/>on last steps"]
        BroadcastAdv["_stepwise_advantage_broadcast()<br/>Copy advantages to intermediates"]
        
        MergedBatch["Merged DataProto<br/>All steps with advantages"]
    end
    
    subgraph "Per-Step Mode"
        UseStepRewards["batch.token_level_scores =<br/>batch.step_rewards"]
        ComputeAdvAll["compute_advantage()<br/>on all steps independently"]
    end
    
    Step0Solver --> SplitBatch
    Step1Solver --> SplitBatch
    Step2Solver --> SplitBatch
    Step0Judge --> SplitBatch
    
    SplitBatch --> LastSteps
    SplitBatch --> IntermediateSteps
    
    LastSteps --> ComputeAdvLast
    ComputeAdvLast --> BroadcastAdv
    IntermediateSteps --> BroadcastAdv
    BroadcastAdv --> MergedBatch
    
    Step0Solver --> UseStepRewards
    UseStepRewards --> ComputeAdvAll
```

**Sources**: [rllm/trainer/verl/agent_workflow_trainer.py:337-380](), [rllm/trainer/verl/agent_ppo_trainer.py:365-399](), [rllm/engine/agent_workflow_engine.py:218-474]()

---

## Distillation Mode

RLLM supports training student models to match teacher model outputs using per-token KL divergence as the reward signal, enabling knowledge distillation from larger or proprietary models.

### Configuration

**Enable distillation** ([rllm/trainer/config/agent_ppo_trainer.yaml:65-72]()):
```yaml
rllm:
  distill:
    enable: False
    shared_tokenizer: False  # True if teacher/student use same tokenizer
    teacher_rollout_args:
      model: "gpt-4o"
      base_url: "https://api.openai.com/v1"
      api_key: "EMPTY"
      max_prompt_length: 32768
```

### Architecture

When `distill.enable=True`, the trainer ([rllm/trainer/verl/agent_workflow_trainer.py:60-80]()):

1. **Initializes teacher engine**: Creates `OpenAIEngine` with teacher model ([rllm/trainer/verl/agent_workflow_trainer.py:69-80]())
2. **Generates teacher outputs**: Runs workflows with teacher model during validation ([rllm/trainer/verl/agent_workflow_trainer.py:568-587]())
3. **Computes per-token advantages**: Uses KL divergence between student and teacher logprobs ([rllm/trainer/verl/agent_workflow_trainer.py:343-346]())

### Per-Token Advantage Computation

The `_compute_distill_advantages()` method ([rllm/trainer/verl/agent_workflow_trainer.py:594-687]()):

1. **Tokenizes teacher outputs** using teacher tokenizer if different
2. **Aligns tokens** between teacher and student outputs
3. **Computes per-token KL**: For each token position, KL divergence is used as the advantage signal
4. **Returns advantages**: Same shape as student logprobs, enabling per-token gradient updates

This allows the student model to learn the teacher's token-level distribution, not just final answers.

#### Distillation System Flow

```mermaid
graph TB
    subgraph "Teacher Model Setup"
        DistillConfig["rllm.distill.enable=True"]
        TeacherArgs["teacher_rollout_args:<br/>model, base_url, api_key"]
        InitTeacher["teacher_engine =<br/>OpenAIEngine(...)"]
        TeacherTokenizer["teacher_tokenizer =<br/>AutoTokenizer.from_pretrained()"]
    end
    
    subgraph "Rollout Generation"
        Task["Task from DataProto"]
        StudentRollout["Student rollout<br/>VerlEngine.get_model_response()"]
        StudentLogprobs["student_log_probs<br/>(from actor model)"]
        
        TeacherRollout["Teacher rollout<br/>OpenAIEngine.get_model_response()"]
        TeacherLogprobs["teacher_log_probs<br/>(from chat completion)"]
    end
    
    subgraph "Token Alignment"
        StudentTokens["Student tokens<br/>(student tokenizer)"]
        TeacherTokens["Teacher tokens<br/>(teacher tokenizer)"]
        
        SharedTokenizer{shared_tokenizer?}
        
        DirectAlign["Direct alignment<br/>(same tokenizer)"]
        CrossAlign["Cross-tokenizer alignment<br/>Retokenize with opposite"]
        
        AlignedPairs["Aligned token pairs<br/>(position-wise)"]
    end
    
    subgraph "Advantage Computation"
        ComputeKL["Per-token KL divergence:<br/>KL(teacher || student)"]
        NegateKL["advantages = -KL<br/>(reward for matching teacher)"]
        MaskPadding["Apply response_mask"]
        AdvantagesTensor["advantages: Tensor<br/>(batch_size, seq_len)"]
    end
    
    subgraph "Training Update"
        SetAdvantages["batch.advantages =<br/>distill_advantages"]
        SkipRewardFn["Ignore episode.reward<br/>(not used in distillation)"]
        UpdateActor["update_actor()<br/>(PPO with KL advantages)"]
    end
    
    DistillConfig --> InitTeacher
    TeacherArgs --> InitTeacher
    InitTeacher --> TeacherTokenizer
    
    Task --> StudentRollout
    Task --> TeacherRollout
    
    StudentRollout --> StudentLogprobs
    StudentRollout --> StudentTokens
    TeacherRollout --> TeacherLogprobs
    TeacherRollout --> TeacherTokens
    
    StudentTokens --> SharedTokenizer
    TeacherTokens --> SharedTokenizer
    SharedTokenizer -->|Yes| DirectAlign
    SharedTokenizer -->|No| CrossAlign
    DirectAlign --> AlignedPairs
    CrossAlign --> AlignedPairs
    
    StudentLogprobs --> ComputeKL
    TeacherLogprobs --> ComputeKL
    AlignedPairs --> ComputeKL
    
    ComputeKL --> NegateKL
    NegateKL --> MaskPadding
    MaskPadding --> AdvantagesTensor
    
    AdvantagesTensor --> SetAdvantages
    SetAdvantages --> UpdateActor
    SkipRewardFn --> UpdateActor
```

**Sources**: [rllm/trainer/verl/agent_workflow_trainer.py:60-80](), [rllm/trainer/verl/agent_workflow_trainer.py:343-346](), [rllm/trainer/verl/agent_workflow_trainer.py:594-687]()

---

## Trace Collection and Debugging

For SDK-based workflows ([2.4](#2.4)), RLLM provides comprehensive trace collection infrastructure to capture all LLM calls made during rollouts, enabling debugging, analysis, and training transparency.

### Architecture Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `VerlProxyManager` | Manages LiteLLM proxy for intercepting vLLM calls | [rllm/sdk/proxy/proxy_manager.py]() |
| `SqliteTraceStore` | Persists traces to SQLite database | [rllm/sdk/store/sqlite_store.py]() |
| `InstrumentedvLLMHttpServer` | Patches vLLM servers to add logprobs | [rllm/trainer/verl/agent_sdk_trainer.py:86-114]() |
| Session tracking | Groups traces by rollout attempt | [rllm/sdk/session/]() |

### Trace Collection Flow

The trace collection system intercepts LLM calls at the proxy layer ([rllm/engine/agent_sdk_engine.py:87-152]()):

1. **vLLM instrumentation**: Ray workers run `InstrumentedvLLMHttpServer` which patches vLLM to add `logprobs` to responses
2. **Proxy setup**: `VerlProxyManager` starts LiteLLM proxy pointing to vLLM servers, with custom routes for trace flushing
3. **Session context**: Each rollout runs in a session context with unique `session_uid` ([rllm/engine/agent_sdk_engine.py:169-184]())
4. **Trace persistence**: Traces are written to `SqliteTraceStore` asynchronously during execution
5. **Flush on completion**: After rollouts complete, `flush_traces()` ensures all traces are persisted ([rllm/engine/agent_sdk_engine.py:401-425]())
6. **Retrieval**: Traces are fetched by `session_uid` and converted to `Trajectory` objects ([rllm/engine/agent_sdk_engine.py:292-306]())

### Configuration

**Proxy and storage settings** ([rllm/trainer/config/agent_ppo_trainer.yaml:74-83]()):
```yaml
rllm:
  sdk:
    store:
      path: ~/.rllm/traces.db  # SQLite database location
    proxy:
      host: 127.0.0.1
      port: 4000
      mode: subprocess  # external | subprocess
      admin_token: my-shared-secret
```

**Proxy modes**:
- `subprocess`: Auto-starts LiteLLM proxy as child process (recommended)
- `external`: Expects manually-started proxy at `host:port`

### Synchronous vs Asynchronous Storage

When using OpenTelemetry-based sessions (`SESSION_BACKEND="opentelemetry"`), synchronous storage mode is required to ensure traces are persisted before retrieval ([rllm/engine/agent_sdk_engine.py:107-110]()). The proxy is started with `--sync-tracer` flag to flush traces immediately.

#### Trace Collection System Architecture

```mermaid
graph TB
    subgraph "VERL Distributed Setup"
        RayWorker1["Ray Worker 1<br/>(vLLM replica 1)"]
        RayWorker2["Ray Worker 2<br/>(vLLM replica 2)"]
        RayWorkerN["Ray Worker N<br/>(vLLM replica N)"]
        
        Instrument["InstrumentedvLLMHttpServer<br/>instrument_vllm(add_response_logprobs=True)"]
        
        RayWorker1 --> Instrument
        RayWorker2 --> Instrument
        RayWorkerN --> Instrument
    end
    
    subgraph "VerlProxyManager"
        BuildConfig["build_proxy_config()<br/>Get vLLM server addresses"]
        StartProxy["start_proxy_subprocess()<br/>litellm --config proxy_config.yaml"]
        ReloadConfig["reload_proxy_config()<br/>POST /config/reload"]
        
        ProxyProcess["LiteLLM Proxy Process<br/>http://127.0.0.1:4000"]
    end
    
    subgraph "Agent SDK Execution"
        AgentRunFunc["agent_run_func()<br/>User-defined workflow"]
        SessionContext["wrap_with_session_context()<br/>session_uid = uuid4()"]
        
        LLMCall["LLM call via proxy<br/>POST http://127.0.0.1:4000/chat/completions"]
        
        ProxyIntercept["Proxy intercepts call"]
        ForwardToVLLM["Forward to vLLM server"]
        ReceiveResponse["Response with logprobs"]
        WriteTrace["Write Trace to SqliteTraceStore<br/>(session_uid, prompt, completion, logprobs)"]
    end
    
    subgraph "Trace Retrieval"
        FlushTraces["flush_traces(timeout=60.0)<br/>POST /tracer/flush"]
        WaitFlush["Async wait for flush completion"]
        
        FetchTraces["store.get_by_session_uid(session_uid)<br/>Query SqliteTraceStore"]
        ConvertToSteps["trace_to_step(trace)<br/>Build Step objects"]
        GroupTrajectories["group_steps(steps)<br/>Group by trajectory_id"]
        
        Episode["Episode with Trajectory objects"]
    end
    
    BuildConfig --> StartProxy
    StartProxy --> ProxyProcess
    
    AgentRunFunc --> SessionContext
    SessionContext --> LLMCall
    
    LLMCall --> ProxyProcess
    ProxyProcess --> ProxyIntercept
    ProxyIntercept --> ForwardToVLLM
    ForwardToVLLM --> Instrument
    Instrument --> ReceiveResponse
    ReceiveResponse --> WriteTrace
    
    WriteTrace --> FlushTraces
    FlushTraces --> WaitFlush
    WaitFlush --> FetchTraces
    FetchTraces --> ConvertToSteps
    ConvertToSteps --> GroupTrajectories
    GroupTrajectories --> Episode
```

**Sources**: [rllm/engine/agent_sdk_engine.py:87-152](), [rllm/engine/agent_sdk_engine.py:401-425](), [rllm/trainer/verl/agent_sdk_trainer.py:86-131](), [rllm/sdk/proxy/proxy_manager.py](), [rllm/sdk/store/sqlite_store.py]()

---

## Distributed Training Optimization

RLLM leverages Ray for distributed training with several optimizations for memory efficiency and throughput.

### Ray Runtime Environment

The runtime environment forwards critical environment variables to all Ray workers ([rllm/trainer/verl/ray_runtime_env.py]()):

```python
FORWARD_PREFIXES = [
    "VLLM_", "CUDA_", "TORCH_", "NCCL_", "RAY_",
    "WANDB_", "HF_", "TOKENIZERS_", "TRANSFORMERS_"
]
```

This ensures consistent configuration across distributed workers, particularly for NCCL communication, vLLM settings, and HuggingFace authentication.

### FSDP Configuration

Fully Sharded Data Parallel (FSDP) distributes model parameters and optimizer states across GPUs, enabling training of models larger than single-GPU memory. Key settings in `actor_rollout_ref.actor.fsdp_config`:

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `param_offload` | Offload parameters to CPU | `False` (GPU) or `True` (CPU) |
| `grad_offload` | Offload gradients to CPU | `False` |
| `optimizer_offload` | Offload optimizer states to CPU | `False` or `True` |
| `overlap_grad_reduce` | Overlap gradient reduction with backward | `True` |
| `use_orig_params` | Use original parameter names | `True` |

**Memory optimization strategy**: For 70B+ models, enable `param_offload=True` and `optimizer_offload=True` to reduce GPU memory at the cost of CPU-GPU transfer overhead.

### Worker Group Management

The `ResourcePoolManager` ([rllm/trainer/verl/train_agent_ppo.py:127-154]()) maps roles to GPU pools:

```python
resource_pool_spec = {
    "global_pool": [n_gpus_per_node] * nnodes
}
mapping = {
    Role.ActorRollout: "global_pool",
    Role.Critic: "global_pool",
    Role.RefPolicy: "global_pool"  # if KL loss enabled
}
```

Each `RayWorkerGroup` manages a pool of Ray actors ([verl.single_controller.ray.RayWorkerGroup]()), with methods like:
- `init_model()`: Initializes model on all workers
- `update_actor(batch)`: Distributed parameter update
- `compute_log_prob(batch)`: Parallel logprob computation

### Batch Balancing

To prevent GPU imbalance from variable-length sequences, `_balance_batch()` redistributes samples across data-parallel ranks to equalize valid token counts ([rllm/trainer/verl/agent_workflow_trainer.py:400-401]()). This is particularly important for GRPO where advantages are computed per-group.

**Sources**: [rllm/trainer/verl/train_agent_ppo.py:80-154](), [rllm/trainer/verl/ray_runtime_env.py](), [verl.trainer.ppo.ray_trainer.RayPPOTrainer]()

---

## Configuration System Integration

The following table maps advanced configuration sections to their corresponding code implementations:

| Config Section | Code Entity | Purpose | File Reference |
|----------------|-------------|---------|----------------|
| `rllm.rejection_sample` | Rejection sampling logic | Filter solve-all/solve-none tasks | [agent_workflow_trainer.py:199-256]() |
| `rllm.compact_filtering` | Compact filtering logic | Remove episodes by termination reason | [agent_workflow_engine.py:427-434]() |
| `rllm.stepwise_advantage` | Stepwise advantage computation | Multi-step credit assignment | [agent_workflow_trainer.py:337-380]() |
| `rllm.distill` | Distillation system | Teacher-student training | [agent_workflow_trainer.py:60-80]() |
| `rllm.sdk.proxy` | `VerlProxyManager` | Trace collection proxy | [agent_sdk_engine.py:87-152]() |
| `rllm.sdk.store` | `SqliteTraceStore` | Trace persistence | [agent_sdk_engine.py:85]() |
| `actor_rollout_ref.actor.fsdp_config` | FSDP parameters | Memory optimization | [verl config system]() |
| `ray_init` | Ray cluster setup | Distributed execution | [train_agent_ppo.py:32-37]() |

### Example Advanced Configuration

```yaml
rllm:
  # Multi-step agent with stepwise advantages
  stepwise_advantage:
    enable: True
    mode: broadcast
    normalize_by_steps: False
  
  # Quality filtering
  rejection_sample:
    enable: True
    multiplier: 2  # Generate 2× more tasks to filter
  
  compact_filtering:
    enable: True
    mask_error: True
    mask_timeout: True
    mask_max_turns_exceeded: True
  
  # Distillation from GPT-4
  distill:
    enable: False  # Enable for distillation
    teacher_rollout_args:
      model: "gpt-4o"
      base_url: "https://api.openai.com/v1"
  
  # SDK trace collection
  sdk:
    store:
      path: ~/.rllm/traces.db
    proxy:
      mode: subprocess
      port: 4000

actor_rollout_ref:
  actor:
    fsdp_config:
      param_offload: False
      optimizer_offload: True  # Offload optimizer for 70B models
      overlap_grad_reduce: True

trainer:
  n_gpus_per_node: 8
  nnodes: 2
  balance_batch: True
```

**Sources**: [rllm/trainer/config/agent_ppo_trainer.yaml:1-94]()

---

## Performance Considerations

### When to Enable Rejection Sampling

| Scenario | Recommendation |
|----------|----------------|
| Easy tasks (>80% solve rate) | Enable with `multiplier: 3-4` |
| Hard tasks (<20% solve rate) | Enable with `multiplier: 2-3` |
| Balanced difficulty | Disable or `multiplier: 1` |

Rejection sampling adds overhead from generating extra rollouts but significantly improves GRPO advantage quality when task difficulty is skewed.

### Stepwise Advantage Trade-offs

- **Broadcast mode**: Lower computational cost, assumes terminal reward propagates appropriately
- **Per-step mode**: Higher fidelity for fine-grained rewards, requires meaningful `step_rewards`

For most workflows, broadcast mode is sufficient. Use per-step mode only when step-level rewards are explicitly designed (e.g., chess moves with intermediate board evaluations).

### Trace Collection Overhead

Trace collection adds 5-15% latency per LLM call due to:
1. Proxy network hop (LiteLLM)
2. SQLite write operations
3. Logprob computation in vLLM

For production training without debugging needs, disable SDK mode and use standard workflow engines to avoid this overhead.

**Sources**: Analysis based on [agent_workflow_trainer.py](), [agent_sdk_engine.py]()

---

# Page: Distributed Training with Ray

# Distributed Training with Ray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



This document covers the Ray-based distributed training infrastructure used by the Verl backend in rLLM. It explains how Ray actors, worker groups, and resource pools enable scalable multi-GPU training for PPO and other RL algorithms.

For information about the overall training backend architecture, see [Training Backends](#3). For details on specific training implementations (PPO for agents, workflows, etc.), see [Verl Backend](#3.1).

## Overview

The rLLM framework leverages Ray for distributed training through the Verl backend. Ray provides the foundation for:

- **Remote execution**: Training logic runs as Ray actors, enabling distributed coordination
- **Worker groups**: Collections of GPU workers for different roles (actor, critic, rollout)
- **Resource management**: Dynamic GPU allocation and scheduling across nodes
- **Fault tolerance**: Automatic recovery from worker failures
- **Scalability**: Training across multiple nodes with efficient communication

The Ray integration is primarily used when `backend="verl"` is specified in `AgentTrainer`.

**Sources**: [rllm/trainer/agent_trainer.py:1-179](), [rllm/trainer/verl/train_agent_ppo.py:1-228]()

## Ray Architecture Components

```mermaid
graph TB
    subgraph "Driver Process"
        AgentTrainer["AgentTrainer"]
        TaskRunner["TaskRunner<br/>(Ray Remote Actor)"]
    end
    
    subgraph "Ray Cluster"
        subgraph "Resource Pools"
            GlobalPool["global_pool<br/>All GPUs"]
            ActorPool["actor_pool<br/>Training GPUs"]
            RolloutPool["rollout_pool<br/>Inference GPUs"]
        end
        
        subgraph "Worker Groups"
            ActorWG["actor_rollout_wg<br/>RayWorkerGroup"]
            CriticWG["critic_wg<br/>RayWorkerGroup"]
            RefPolicyWG["ref_policy_wg<br/>RayWorkerGroup"]
        end
        
        subgraph "Worker Actors"
            ActorWorkers["ActorRolloutRefWorker<br/>(N replicas)"]
            CriticWorkers["CriticWorker<br/>(N replicas)"]
            RolloutWorkers["vLLMReplica<br/>(M servers)"]
        end
    end
    
    AgentTrainer -->|"ray.init()"| TaskRunner
    TaskRunner -->|"Creates"| GlobalPool
    TaskRunner -->|"Creates"| ActorPool
    TaskRunner -->|"Creates"| RolloutPool
    
    GlobalPool -->|"Assigns GPUs"| ActorWG
    GlobalPool -->|"Assigns GPUs"| CriticWG
    ActorPool -->|"Assigns GPUs"| ActorWG
    RolloutPool -->|"Assigns GPUs"| RolloutWorkers
    
    ActorWG -->|"Manages"| ActorWorkers
    CriticWG -->|"Manages"| CriticWorkers
    ActorWG -->|"Manages"| RolloutWorkers
```

**Diagram: Ray Architecture with Worker Groups and Resource Pools**

The architecture consists of three layers:

1. **Driver Process**: User-facing entry points (`AgentTrainer`) that initialize Ray and submit remote execution
2. **Resource Pools**: Logical groupings of GPUs allocated to different training roles
3. **Worker Groups**: Collections of Ray actors that perform training computations

**Sources**: [rllm/trainer/agent_trainer.py:124-154](), [rllm/trainer/verl/train_agent_ppo.py:55-223]()

## Ray Initialization

Ray initialization occurs in `AgentTrainer._train_verl()` before any training begins:

```python
# Check if Ray is not initialized
if not ray.is_initialized():
    # read off all the `ray_init` settings from the config
    if self.config is not None and hasattr(self.config, 'ray_init'):
        ray_init_settings = {k: v for k, v in self.config.ray_init.items() if v is not None}
    else:
        ray_init_settings = {}
    ray.init(runtime_env=get_ppo_ray_runtime_env(), **ray_init_settings)
```

**Key initialization parameters** (from config):

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `address` | Ray cluster address | `"auto"` or `"ray://head:10001"` |
| `num_cpus` | CPU resources | `64` |
| `num_gpus` | GPU resources | `8` |
| `runtime_env` | Environment variables | `{"env_vars": {"TOKENIZERS_PARALLELISM": "true"}}` |
| `_temp_dir` | Temporary directory | `"/tmp/ray"` |

**Sources**: [rllm/trainer/agent_trainer.py:124-154](), [rllm/trainer/verl/train_agent_ppo.py:24-53]()

## Runtime Environment Configuration

The `get_ppo_ray_runtime_env()` function [rllm/trainer/verl/ray_runtime_env.py:71-78]() configures the Ray runtime environment with critical settings for distributed training:

### Default Environment Variables

The base runtime environment [rllm/trainer/verl/ray_runtime_env.py:3-18]() includes:

| Variable | Value | Purpose |
|----------|-------|---------|
| `TOKENIZERS_PARALLELISM` | `"true"` | Enable parallel tokenization |
| `NCCL_DEBUG` | `"WARN"` | NCCL communication debugging level |
| `VLLM_LOGGING_LEVEL` | `"WARN"` | vLLM server logging level |
| `VLLM_ALLOW_RUNTIME_LORA_UPDATING` | `"true"` | Enable dynamic LoRA updates |
| `CUDA_DEVICE_MAX_CONNECTIONS` | `"1"` | CUDA device connection limit |
| `VLLM_USE_V1` | `"1"` | Use vLLM v1 architecture |
| `NCCL_CUMEM_ENABLE` | `"0"` | Disable NCCL CUDA memory pool |

### Environment Variable Forwarding

The system automatically forwards environment variables from the driver process to Ray workers based on prefixes [rllm/trainer/verl/ray_runtime_env.py:20-37]():

**Forwarded prefixes**:
- `VLLM_*` - vLLM configuration
- `SGL_*`, `SGLANG_*` - SGLang configuration
- `HF_*` - Hugging Face settings
- `TOKENIZERS_*`, `DATASETS_*` - Data processing
- `TORCH_*`, `PYTORCH_*` - PyTorch settings
- `DEEPSPEED_*`, `MEGATRON_*` - Training frameworks
- `NCCL_*` - NCCL communication
- `CUDA_*`, `CUBLAS_*`, `CUDNN_*` - CUDA settings
- `NV_*`, `NVIDIA_*` - NVIDIA driver settings

### Excluding Environment Variables

Use the `RLLM_EXCLUDE` environment variable to prevent specific variables from being forwarded to workers [rllm/trainer/verl/ray_runtime_env.py:40-68]():

**Exclude specific variables**:
```bash
export RLLM_EXCLUDE="VLLM_DEBUG,CUDA_VISIBLE_DEVICES"
```

**Exclude by prefix (wildcard)**:
```bash
export RLLM_EXCLUDE="VLLM*,CUDA*"
```

**Multiple exclusions**:
```bash
export RLLM_EXCLUDE="VLLM*,CUDA*,NCCL_IB_DISABLE"
```

This mechanism is useful when:
- Different workers need different GPU visibility settings
- Debugging variables should not propagate to all workers
- Specific NCCL or CUDA settings need per-worker customization

### Worker Process Setup Hook

The runtime environment also specifies a setup hook [rllm/trainer/verl/ray_runtime_env.py:17]():

```python
"worker_process_setup_hook": "rllm.patches.verl_patch_hook.setup"
```

This hook is executed when each Ray worker process starts, allowing for:
- Additional environment configuration
- Library monkey-patching
- Custom initialization logic

**Sources**: [rllm/trainer/verl/ray_runtime_env.py:1-78](), [tests/trainer/verl/test_ray_runtime_env.py:1-240]()

## TaskRunner Remote Actor

Training executes inside a Ray remote actor called `TaskRunner`, defined with `@ray.remote(num_cpus=1)`:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AT as "AgentTrainer"
    participant Ray as "Ray Cluster"
    participant TR as "TaskRunner Actor"
    participant WG as "Worker Groups"
    
    User->>AT: AgentTrainer.train()
    AT->>Ray: ray.init()
    AT->>Ray: TaskRunner.remote()
    Ray->>TR: Spawn actor on worker node
    AT->>TR: runner.run.remote(config, ...)
    TR->>TR: Initialize tokenizer, models
    TR->>WG: Create worker groups
    TR->>TR: Initialize trainer (AgentPPOTrainer)
    TR->>TR: trainer.fit_agent()
    TR->>WG: Distributed training loop
    WG-->>TR: Training metrics
    TR-->>AT: ray.get() returns
    AT-->>User: Training complete
```

**Diagram: TaskRunner Execution Flow**

The remote actor pattern provides:

- **Isolation**: Training runs in a dedicated Ray actor, separate from driver
- **Resource control**: TaskRunner scheduled with specific CPU/GPU constraints
- **Fault tolerance**: Ray can restart failed actors
- **Distribution**: TaskRunner can run on any node in the cluster

**TaskRunner responsibilities** [rllm/trainer/verl/train_agent_ppo.py:56-223]():

1. **Model loading**: Download checkpoints from HDFS/S3 to local storage
2. **Tokenizer setup**: Initialize tokenizer and processor for the model
3. **Worker class definition**: Define worker classes based on strategy (FSDP, Megatron)
4. **Resource mapping**: Map roles to resource pools
5. **Trainer initialization**: Create `AgentPPOTrainer` or `AgentWorkflowPPOTrainer`
6. **Training execution**: Call `trainer.fit_agent()` to run the training loop

**Sources**: [rllm/trainer/agent_trainer.py:124-154](), [rllm/trainer/verl/train_agent_ppo.py:55-224]()

## Worker Groups and Roles

Worker groups manage collections of Ray actors that perform specific training functions. The system defines four primary roles:

| Role | Purpose | Worker Class | Resource Pool |
|------|---------|--------------|---------------|
| `ActorRollout` | Policy inference + training | `ActorRolloutRefWorker` | `global_pool` (hybrid) |
| `Critic` | Value function estimation | `CriticWorker` | `global_pool` |
| `Rollout` | Inference only (separated) | `AsyncActorRolloutRefWorker` | `rollout_pool` |
| `RefPolicy` | Reference policy (KL penalty) | `ActorRolloutRefWorker` | `global_pool` |

**Role configuration** [rllm/trainer/verl/train_agent_ppo.py:130-149]():

```python
role_worker_mapping = {
    Role.ActorRollout: ray.remote(actor_rollout_cls),
    Role.Critic: ray.remote(CriticWorker),
}

# Add reference policy if using KL loss/reward
if config.algorithm.use_kl_in_reward or config.actor_rollout_ref.actor.use_kl_loss:
    role_worker_mapping[Role.RefPolicy] = ray.remote(ActorRolloutRefWorker)
    mapping[Role.RefPolicy] = global_pool_id
```

### RayWorkerGroup

Each worker group wraps a collection of Ray actors and provides a uniform interface:

**Key methods**:

- `init_model()`: Initialize model on all workers
- `compute_log_prob(batch)`: Compute log probabilities across workers
- `update_actor(batch)`: Perform gradient updates
- `compute_values(batch)`: Compute value estimates (critic)

**Worker group properties**:

- `world_size`: Total number of workers
- `data_parallel_size`: Number of data parallel replicas
- `tensor_model_parallel_size`: Tensor parallelism degree

**Sources**: [rllm/trainer/verl/agent_ppo_trainer.py:62-88](), [rllm/trainer/verl/train_agent_ppo.py:99-133]()

## Resource Pool Management

The `ResourcePoolManager` allocates GPU resources to worker groups based on configuration:

```mermaid
graph LR
    subgraph "Configuration"
        Config["trainer.nnodes = 2<br/>trainer.n_gpus_per_node = 8"]
    end
    
    subgraph "Resource Pool Spec"
        GlobalPoolSpec["global_pool: [8, 8]<br/>(16 GPUs total)"]
        ActorPoolSpec["actor_pool: [4, 4]<br/>(8 GPUs for training)"]
        RolloutPoolSpec["rollout_pool: [4, 4]<br/>(8 GPUs for inference)"]
    end
    
    subgraph "Role Mapping"
        ActorRole["Role.Actor → actor_pool"]
        RolloutRole["Role.Rollout → rollout_pool"]
        CriticRole["Role.Critic → global_pool"]
    end
    
    Config --> GlobalPoolSpec
    Config --> ActorPoolSpec
    Config --> RolloutPoolSpec
    
    GlobalPoolSpec --> CriticRole
    ActorPoolSpec --> ActorRole
    RolloutPoolSpec --> RolloutRole
```

**Diagram: Resource Pool Allocation**

### Pool Specifications

**Hybrid engine configuration** (actor and rollout co-located):

```python
global_pool_id = 'global_pool'
resource_pool_spec = {
    global_pool_id: [config.trainer.n_gpus_per_node] * config.trainer.nnodes,
}
mapping = {
    Role.ActorRollout: global_pool_id,
    Role.Critic: global_pool_id,
}
```

**Separated engine configuration** (actor and rollout on different GPUs):

```python
actor_pool_id = 'actor_pool'
rollout_pool_id = 'rollout_pool'
num_training_gpus = config.trainer.n_training_gpus_per_node
resource_pool_spec = {
    actor_pool_id: [num_training_gpus] * config.trainer.nnodes,
    rollout_pool_id: [config.trainer.n_gpus_per_node - num_training_gpus] * config.trainer.nnodes,
}
mapping = {
    Role.Actor: actor_pool_id,
    Role.Rollout: rollout_pool_id,
}
```

**Sources**: [rllm/trainer/verl/train_agent_ppo.py:138-154]()

## Hybrid vs Separated Engine Modes

The system supports two deployment patterns for actor (training) and rollout (inference) workers:

### Hybrid Engine Mode

**Configuration**: `config.actor_rollout_ref.hybrid_engine = True`

- Actor and rollout share the same worker group
- Single `ActorRolloutRefWorker` handles both training and inference
- More memory efficient (single model copy)
- Used for agent-environment training

**Worker structure**:

```
ActorRolloutWorker (GPU 0)
├── Actor model (trainable)
├── Rollout engine (same model)
└── Async rollout manager

ActorRolloutWorker (GPU 1)
├── Actor model (trainable)
├── Rollout engine (same model)
└── Async rollout manager
```

**Configuration assertion** [rllm/trainer/verl/agent_ppo_trainer.py:54]():

```python
assert self.config.actor_rollout_ref.hybrid_engine, "Only hybrid engine is supported"
```

### Separated Engine Mode

**Configuration**: `config.actor_rollout_ref.hybrid_engine = False`

- Actor and rollout use separate worker groups
- Dedicated inference GPUs for rollout
- Higher throughput for inference-heavy workloads
- Used for workflow training (Fireworks backend)

**Worker structure**:

```
ActorWorker (GPU 0-3)       RolloutWorker (GPU 4-7)
├── Actor model             ├── Rollout model (frozen)
└── Training only           ├── vLLM server
                            └── Async inference
```

**Configuration example** [rllm/trainer/verl/train_workflow_pipeline.py:146-151]():

```python
num_training_gpus = config.trainer.n_training_gpus_per_node
resource_pool_spec = {
    actor_pool_id: [num_training_gpus] * config.trainer.nnodes,
    rollout_pool_id: [config.trainer.n_gpus_per_node - num_training_gpus] * config.trainer.nnodes,
}
```

**Sources**: [rllm/trainer/verl/agent_ppo_trainer.py:54-61](), [rllm/trainer/verl/train_workflow_pipeline.py:143-156]()

## FSDP Parameter Sharding

Fully Sharded Data Parallel (FSDP) is the primary strategy for distributed model training in the Verl backend. FSDP shards model parameters, gradients, and optimizer states across multiple GPUs to enable training of large models that don't fit in single GPU memory.

### FSDP Architecture

```mermaid
graph TB
    subgraph "GPU 0"
        Model0["ActorRolloutRefWorker"]
        Shard0["Parameter Shard 0"]
        Opt0["Optimizer State 0"]
        Grad0["Gradient Shard 0"]
        Model0 --> Shard0
        Model0 --> Opt0
        Model0 --> Grad0
    end
    
    subgraph "GPU 1"
        Model1["ActorRolloutRefWorker"]
        Shard1["Parameter Shard 1"]
        Opt1["Optimizer State 1"]
        Grad1["Gradient Shard 1"]
        Model1 --> Shard1
        Model1 --> Opt1
        Model1 --> Grad1
    end
    
    subgraph "GPU N"
        ModelN["ActorRolloutRefWorker"]
        ShardN["Parameter Shard N"]
        OptN["Optimizer State N"]
        GradN["Gradient Shard N"]
        ModelN --> ShardN
        ModelN --> OptN
        ModelN --> GradN
    end
    
    subgraph "All-Gather Phase"
        Model0 -.->|"Gather params"| FullModel["Full Model<br/>(Forward/Backward)"]
        Model1 -.->|"Gather params"| FullModel
        ModelN -.->|"Gather params"| FullModel
    end
    
    subgraph "Reduce-Scatter Phase"
        FullModel -.->|"Scatter gradients"| Grad0
        FullModel -.->|"Scatter gradients"| Grad1
        FullModel -.->|"Scatter gradients"| GradN
    end
```

**Diagram: FSDP Parameter Sharding and Communication Pattern**

### FSDP Configuration

FSDP behavior is controlled via `actor_rollout_ref.actor.fsdp_config`:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `param_offload` | bool | Offload params to CPU | `False` |
| `optimizer_offload` | bool | Offload optimizer to CPU | `False` |
| `grad_offload` | bool | Offload gradients to CPU | `False` |

**Configuration examples**:

**Single GPU training** (high offloading for memory efficiency):
```yaml
actor_rollout_ref:
  actor:
    strategy: fsdp
    fsdp_config:
      param_offload: True
      optimizer_offload: True
```

**Multi-GPU training** (no offloading for speed):
```yaml
actor_rollout_ref:
  actor:
    strategy: fsdp
    fsdp_config:
      param_offload: False
      optimizer_offload: False
```

### FSDP Training Flow

The FSDP training cycle follows these phases:

1. **Forward Pass**:
   - All-gather parameters from all GPUs
   - Compute forward pass with full model
   - Discard non-local parameters

2. **Backward Pass**:
   - All-gather parameters again for backward
   - Compute gradients
   - Reduce-scatter gradients to owning GPUs

3. **Optimizer Step**:
   - Each GPU updates its parameter shard
   - Optional: Offload to CPU between iterations

4. **State Synchronization**:
   - Periodic all-reduce for batch normalization
   - Gradient clipping across all shards

**Memory savings calculation**:
- Without FSDP: Each GPU stores full model (M parameters)
- With FSDP: Each GPU stores M/N parameters (N = number of GPUs)
- Optimizer state: Also sharded by N
- Peak memory: Temporary full model during forward/backward

### FSDP Worker Initialization

The `ActorRolloutRefWorker` wraps models with FSDP during initialization:

**Worker strategy selection** [rllm/trainer/verl/train_agent_ppo.py:98-125]():

```python
if config.actor_rollout_ref.actor.strategy in {'fsdp', 'fsdp2'}:
    from verl.workers.fsdp_workers import ActorRolloutRefWorker, AsyncActorRolloutRefWorker
    
    rollout_worker_cls = AsyncActorRolloutRefWorker if config.actor_rollout_ref.rollout.mode == 'async' \
                         else ActorRolloutRefWorker
```

**FSDP setup process**:

1. Load model weights on each worker
2. Apply FSDP wrapper with sharding strategy
3. Configure offloading based on `fsdp_config`
4. Initialize optimizer with sharded parameters
5. Setup gradient accumulation and checkpointing

### CPU Offloading

When `param_offload=True` or `optimizer_offload=True`, FSDP moves data to CPU memory to reduce GPU memory usage:

**Offloading trade-offs**:

| Offload Type | Memory Saved | Speed Impact | Use Case |
|--------------|--------------|--------------|----------|
| `param_offload` | ~40-50% | Moderate (PCIe transfer) | Single GPU, large models |
| `optimizer_offload` | ~30-40% | Low (async transfer) | Memory-constrained training |
| Both | ~70-80% | High (double transfer) | Cannot fit without offloading |

**Performance impact** [examples/geo3k/train_geo3k.sh:46-49]():
- Single GPU: Enable both offloading options
- Multi-GPU (8+): Disable all offloading for maximum speed
- Reference policy: Always offload (`ref.fsdp_config.param_offload: True`)

### Gradient Checkpointing

Used in conjunction with FSDP to further reduce memory:

```yaml
actor_rollout_ref:
  model:
    enable_gradient_checkpointing: True
```

**How it works**:
- Discard intermediate activations during forward
- Recompute them during backward pass
- ~50% memory reduction for 30% speed cost
- Essential for fine-tuning large models (7B+)

**Configuration example** [examples/geo3k/train_geo3k.sh:16-25]():

```bash
actor_rollout_ref.model.enable_gradient_checkpointing=True \
actor_rollout_ref.actor.fsdp_config.param_offload=False \
actor_rollout_ref.actor.fsdp_config.optimizer_offload=False
```

### FSDP vs Megatron

The system also supports Megatron-style tensor parallelism as an alternative to FSDP:

| Strategy | Sharding Granularity | Communication | Best For |
|----------|---------------------|---------------|----------|
| `fsdp` | Layer-wise | All-gather/Reduce-scatter | Most use cases, <70B models |
| `fsdp2` | Improved FSDP | Optimized collectives | PyTorch 2.x+, better performance |
| `megatron` | Tensor-level | Point-to-point | Very large models (>70B) |

**Megatron configuration** [rllm/trainer/verl/train_agent_ppo.py:119-124]():

```python
elif config.actor_rollout_ref.actor.strategy == 'megatron':
    from verl.single_controller.ray.megatron import NVMegatronRayWorkerGroup
    from verl.workers.megatron_workers import ActorRolloutRefWorker
    
    ray_worker_group_cls = NVMegatronRayWorkerGroup
```

**Sources**: [rllm/trainer/verl/train_agent_ppo.py:99-125](), [examples/geo3k/train_geo3k.sh:13-57]()

## Distributed Training Data Flow

```mermaid
sequenceDiagram
    participant DL as "DataLoader<br/>(Driver)"
    participant TR as "TaskRunner<br/>(Controller)"
    participant AEE as "AgentExecutionEngine<br/>(Async)"
    participant Rollout as "Rollout Workers<br/>(vLLM)"
    participant Actor as "Actor Workers<br/>(FSDP/Megatron)"
    participant Critic as "Critic Workers<br/>(FSDP)"
    
    DL->>TR: Batch of tasks
    TR->>AEE: execute_tasks(tasks)
    
    par Parallel Trajectory Generation
        AEE->>Rollout: generate(prompt_1)
        AEE->>Rollout: generate(prompt_2)
        AEE->>Rollout: generate(prompt_N)
    end
    
    Rollout-->>AEE: Trajectories
    AEE->>AEE: transform_results_for_verl()
    AEE-->>TR: DataProto batch
    
    TR->>TR: compute_advantage()
    TR->>TR: pad_to_world_size()
    
    par Distributed Training
        TR->>Actor: compute_log_prob(batch_shard_0)
        TR->>Actor: compute_log_prob(batch_shard_1)
        TR->>Critic: compute_values(batch_shard_0)
        TR->>Critic: compute_values(batch_shard_1)
    end
    
    Actor-->>TR: log_probs
    Critic-->>TR: values
    
    TR->>TR: compute_advantage(log_probs, values)
    
    par Model Updates
        TR->>Actor: update_actor(batch_with_advantages)
        TR->>Critic: update_critic(batch_with_advantages)
    end
    
    Actor-->>TR: Actor metrics
    Critic-->>TR: Critic metrics
    TR->>TR: Log metrics to WandB
```

**Diagram: Distributed Training Data Flow for One Training Step**

### Key Stages

1. **Trajectory Generation** [rllm/trainer/verl/agent_workflow_trainer.py:168-175]():
   - Driver sends tasks to `AgentWorkflowEngine`
   - Async rollout workers generate trajectories in parallel
   - Results transformed to `DataProto` format

2. **Advantage Computation** [rllm/trainer/verl/agent_workflow_trainer.py:327-364]():
   - Driver computes advantages (GRPO/PPO/REINFORCE)
   - Batch padded to multiple of world_size
   - Optional batch balancing across DP ranks

3. **Log Probability Computation** [rllm/trainer/verl/agent_workflow_trainer.py:277-286]():
   - Actor workers compute old_log_probs and entropy
   - RefPolicy workers compute reference log_probs (if using KL)
   - Results gathered back to driver

4. **Value Estimation** [rllm/trainer/verl/agent_workflow_trainer.py:322-325]():
   - Critic workers compute value estimates
   - Used for advantage computation (PPO/A2C)

5. **Model Updates** [rllm/trainer/verl/agent_workflow_trainer.py:396-408]():
   - Actor workers perform gradient updates (FSDP/Megatron)
   - Critic workers update value function
   - Metrics reduced and logged

**Sources**: [rllm/trainer/verl/agent_workflow_trainer.py:98-500](), [rllm/trainer/verl/agent_ppo_trainer.py:126-531]()

## Worker Initialization

Worker initialization occurs in `TaskRunner.run()` and `trainer.init_workers()`:

```mermaid
graph TB
    Start["TaskRunner.run()"]
    Start --> LoadModel["copy_to_local(model.path)"]
    LoadModel --> InitTokenizer["hf_tokenizer(local_path)"]
    InitTokenizer --> DefineWorkers["Define worker classes<br/>(FSDP or Megatron)"]
    DefineWorkers --> CreateResourcePool["ResourcePoolManager.create_resource_pool()"]
    CreateResourcePool --> CreateWorkerGroups["Create RayWorkerGroup for each role"]
    
    CreateWorkerGroups --> InitActorWG["actor_rollout_wg.init_model()"]
    CreateWorkerGroups --> InitCriticWG["critic_wg.init_model()"]
    CreateWorkerGroups --> InitRefWG["ref_policy_wg.init_model()"]
    
    InitActorWG --> SpawnActorWorkers["Spawn ActorRolloutRefWorker<br/>on assigned GPUs"]
    InitCriticWG --> SpawnCriticWorkers["Spawn CriticWorker<br/>on assigned GPUs"]
    InitRefWG --> SpawnRefWorkers["Spawn ActorRolloutRefWorker<br/>on assigned GPUs"]
    
    SpawnActorWorkers --> LoadActorModel["Load model weights (FSDP)"]
    SpawnCriticWorkers --> LoadCriticModel["Load critic weights"]
    SpawnRefWorkers --> LoadRefModel["Load frozen reference model"]
    
    LoadActorModel --> Ready["Workers ready for training"]
    LoadCriticModel --> Ready
    LoadRefModel --> Ready
```

**Diagram: Worker Initialization Sequence**

### Initialization Steps

1. **Model Download** [rllm/trainer/verl/train_agent_ppo.py:86-87]():
   ```python
   local_path = copy_to_local(config.actor_rollout_ref.model.path, 
                              use_shm=config.actor_rollout_ref.model.get('use_shm', False))
   ```

2. **Tokenizer Setup** [rllm/trainer/verl/train_agent_ppo.py:92-95]():
   ```python
   tokenizer = hf_tokenizer(local_path, trust_remote_code=trust_remote_code)
   processor = hf_processor(local_path, trust_remote_code=trust_remote_code, use_fast=True)
   ```

3. **Worker Class Definition** [rllm/trainer/verl/train_agent_ppo.py:100-125]():
   - Select worker class based on strategy (FSDP vs Megatron)
   - Choose async vs sync rollout worker
   - Configure tensor parallelism settings

4. **Worker Group Creation** [rllm/trainer/verl/train_agent_ppo.py:127-149]():
   - Map roles to worker classes
   - Create resource pools from spec
   - Instantiate RayWorkerGroup for each role

5. **Model Initialization** [rllm/trainer/verl/agent_ppo_trainer.py:62-88]():
   - Call `init_model()` on each worker group
   - Load model weights on workers
   - Setup optimizer and FSDP/Megatron wrappers

**Sources**: [rllm/trainer/verl/train_agent_ppo.py:63-224](), [rllm/trainer/verl/agent_ppo_trainer.py:62-88]()

## Async Rollout Management

For trajectory generation, the system uses `AsyncRolloutManager` with vLLM or SGLang:

**Rollout configuration** [rllm/trainer/verl/agent_ppo_trainer.py:54-56]():

```python
assert self.config.actor_rollout_ref.hybrid_engine, "Only hybrid engine is supported"
assert self.config.actor_rollout_ref.rollout.mode == 'async', "Only async rollout mode is supported"
```

### Async Rollout Architecture

- **vLLM replicas**: Multiple vLLM server instances on different GPUs
- **Request routing**: Round-robin or load-balanced request distribution
- **Parallel generation**: Multiple trajectories generated concurrently
- **Batching**: vLLM performs continuous batching internally

**Agent execution engine configuration** [rllm/trainer/verl/agent_ppo_trainer.py:69-88]():

```python
self.agent_execution_engine = AsyncAgentExecutionEngine(
    rollout_engine=self.async_rollout_manager,
    config=self.config,
    engine_name='verl',
    tokenizer=self.tokenizer,
    n_parallel_agents=n_parallel_agents,  # Controls concurrency
    ...
)
```

**Parallel trajectory generation** [rllm/engine/agent_execution_engine.py:504-551]():

- Semaphore controls max concurrent trajectories
- `asyncio.as_completed()` yields results as they finish
- ThreadPoolExecutor for environment interactions
- Wake up/sleep rollout workers between batches

**Sources**: [rllm/trainer/verl/agent_ppo_trainer.py:54-88](), [rllm/engine/agent_execution_engine.py:504-551]()

## Configuration Reference

Key Ray-related configuration parameters:

### Ray Initialization (`ray_init`)

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `address` | str | Ray cluster address | `"auto"`, `None` |
| `num_cpus` | int | CPU resources | `64` |
| `num_gpus` | int | GPU resources | `8` |
| `_temp_dir` | str | Temp directory | `"/tmp/ray"` |

### Trainer Configuration (`trainer`)

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `nnodes` | int | Number of nodes | `2` |
| `n_gpus_per_node` | int | GPUs per node | `8` |
| `n_training_gpus_per_node` | int | GPUs for training (separated mode) | `4` |

### Actor Rollout Configuration (`actor_rollout_ref`)

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `hybrid_engine` | bool | Co-locate actor/rollout | `True` |
| `rollout.mode` | str | Rollout mode | `"async"` |
| `rollout.tensor_model_parallel_size` | int | Tensor parallelism | `1` |
| `actor.strategy` | str | Training strategy | `"fsdp"`, `"megatron"` |

### Agent Engine Configuration (`rllm.agent.engine_args`)

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `n_parallel_agents` | int | Max concurrent trajectories | `128` |
| `max_workers` | int | Environment thread pool size | `64` |

**Configuration file**: [rllm/trainer/config/agent_ppo_trainer.yaml:1-94]()

**Sources**: [rllm/trainer/config/agent_ppo_trainer.yaml:1-94](), [rllm/trainer/verl/train_agent_ppo.py:24-53]()

## Best Practices

### Resource Allocation

1. **GPU memory**: Ensure each worker has sufficient memory for model + batch
2. **CPU cores**: Allocate ~4-8 CPU cores per GPU for data loading
3. **Network bandwidth**: Use high-speed interconnect (InfiniBand) for multi-node

### Performance Tuning

1. **Batch size**: Scale batch size with number of GPUs (data parallelism)
2. **Rollout workers**: More replicas = higher throughput but more memory
3. **Tensor parallelism**: Use for models that don't fit on single GPU
4. **Async rollout**: Always use `mode="async"` for trajectory generation

### Debugging

1. **Ray dashboard**: Access at `http://head-node:8265` for monitoring
2. **Worker logs**: Check Ray logs in `/tmp/ray/session_*/logs/`
3. **Resource monitoring**: Use `ray status` to check resource utilization
4. **Profiling**: Enable `trainer.profile_steps` for nsight profiling

**Sources**: [rllm/trainer/verl/agent_ppo_trainer.py:1-622](), [rllm/trainer/verl/agent_workflow_trainer.py:1-587]()

---

# Page: Rejection Sampling and Filtering

# Rejection Sampling and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/engine/agent_sdk_engine.py](rllm/engine/agent_sdk_engine.py)
- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/agent_sft_trainer.py](rllm/trainer/agent_sft_trainer.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_ppo_trainer_pipeline.py](rllm/trainer/verl/agent_ppo_trainer_pipeline.py)
- [rllm/trainer/verl/agent_sdk_trainer.py](rllm/trainer/verl/agent_sdk_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer_fireworks.py](rllm/trainer/verl/agent_workflow_trainer_fireworks.py)
- [rllm/trainer/verl/sft_dataset.py](rllm/trainer/verl/sft_dataset.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)
- [rllm/trainer/verl/train_agent_ppo_pipeline.py](rllm/trainer/verl/train_agent_ppo_pipeline.py)
- [rllm/trainer/verl/train_workflow_pipeline.py](rllm/trainer/verl/train_workflow_pipeline.py)

</details>



## Purpose and Scope

This document describes the rejection sampling and trajectory filtering mechanisms used during reinforcement learning training in rLLM. These techniques improve training efficiency by removing trajectories that provide little or no gradient signal, such as tasks where all rollouts succeed or all fail. 

For information about advantage computation that processes the filtered trajectories, see [Stepwise Advantage](#7.3). For details on the training backends that implement these filtering strategies, see [Training Backends](#3).

---

## Overview

Rejection sampling and filtering are data quality control mechanisms applied after trajectory generation but before policy updates. They serve two primary purposes:

1. **Rejection Sampling**: Removes tasks where all rollouts have identical outcomes (all correct or all incorrect), which provide zero gradient for group-based advantage estimators like GRPO
2. **Compact Filtering**: Removes trajectories that terminated abnormally (e.g., timeouts, length limits exceeded) to focus training on valid interactions

These mechanisms are configurable and differ slightly across training backends (Verl, Tinker, Fireworks).

---

## Rejection Sampling

### Concept

Rejection sampling filters out tasks based on the correctness distribution of their rollouts. For each unique task, the system generates N rollouts (configured by `rollout.n`). The filtering logic examines whether:

- **All rollouts failed** (`solve_none`): All rewards ≤ 0
- **All rollouts succeeded** (`solve_all`): All rewards ≥ 1
- **Mixed outcomes** (`solve_partial`): Some succeeded, some failed

Only tasks with mixed outcomes are retained for training, as these provide meaningful gradient signals for advantage-based algorithms.

### Configuration

Rejection sampling is controlled by the `rllm.rejection_sample` configuration block:

```yaml
rllm:
  rejection_sample:
    enable: false          # Enable/disable rejection sampling
    multiplier: 1          # Generate N×multiplier rollouts per task
```

When enabled, the system may generate multiple batches until enough tasks with partial solutions are collected to fill a training batch.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:62-64]()

---

## Compact Filtering

### Concept

Compact filtering removes individual trajectories or steps based on their termination reason. This prevents training on incomplete or invalid data that resulted from infrastructure constraints rather than model behavior.

The filtering logic checks `TerminationReason` values and masks out trajectories that match configured criteria. Common termination reasons include:

- `MAX_PROMPT_LENGTH_EXCEEDED`: Initial prompt too long
- `MAX_RESPONSE_LENGTH_EXCEEDED`: Generated response hit length limit
- `ENV_DONE`: Environment terminated naturally (may be kept)
- `MAX_TURNS_EXCEEDED`: Multi-turn conversation exceeded turn limit
- `TIMEOUT`: Execution exceeded time budget
- `ERROR`: Unhandled exception during execution
- `UNKNOWN`: Unclear termination cause

### Configuration

Compact filtering is controlled by `rllm.compact_filtering`:

```yaml
rllm:
  compact_filtering:
    enable: false
    mask_max_prompt_length_exceeded: true
    mask_max_response_length_exceeded: true
    mask_env_done: false                      # Usually keep natural completions
    mask_max_turns_exceeded: true
    mask_timeout: true
    mask_unknown: false
    mask_error: true
```

When enabled, trajectories matching the masked termination reasons have their `is_valid` flag set to `False` in the `DataProto`, and they are filtered out before advantage computation.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:53-62](), [rllm/engine/agent_workflow_engine.py:402-423]()

---

## Filtering Pipeline

### High-Level Data Flow

```mermaid
graph TB
    GenTraj["Generate Trajectories<br/>(N rollouts per task)"]
    GroupByTask["Group by task_id/uid"]
    
    subgraph "Rejection Sampling (Task-level)"
        CheckOutcomes["Check outcome distribution<br/>per task"]
        ClassifyTask{"Task Classification"}
        ClassifyTask -->|"All rewards ≤ 0"| SolveNone["solve_none<br/>(drop task)"]
        ClassifyTask -->|"All rewards ≥ 1"| SolveAll["solve_all<br/>(drop task)"]
        ClassifyTask -->|"Mixed outcomes"| SolvePartial["solve_partial<br/>(keep task)"]
    end
    
    subgraph "Compact Filtering (Trajectory-level)"
        CheckTermination["Check TerminationReason<br/>for each trajectory"]
        ApplyMask["Set is_valid=False<br/>for masked reasons"]
        FilterInvalid["Filter out is_valid=False"]
    end
    
    AdvCompute["Advantage Computation"]
    PolicyUpdate["Policy Update"]
    
    GenTraj --> GroupByTask
    GroupByTask --> CheckOutcomes
    CheckOutcomes --> ClassifyTask
    SolvePartial --> CheckTermination
    CheckTermination --> ApplyMask
    ApplyMask --> FilterInvalid
    FilterInvalid --> AdvCompute
    AdvCompute --> PolicyUpdate
    
    SolveNone -.->|"Metrics only"| Stats["Log solve_none/<br/>solve_all/<br/>solve_partial"]
    SolveAll -.->|"Metrics only"| Stats
```

**Diagram: Filtering Pipeline in Training Loop**

The pipeline operates in two stages:
1. **Task-level rejection sampling**: Groups trajectories by task ID and drops entire tasks based on outcome uniformity
2. **Trajectory-level compact filtering**: Examines individual trajectories and masks those with problematic termination reasons

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:209-307](), [rllm/trainer/verl/agent_workflow_trainer.py:177-275]()

---

## Implementation by Backend

### Verl Backend (Agent Training)

The Verl agent trainer implements rejection sampling in `fit_agent()` after trajectory generation:

```mermaid
graph LR
    subgraph "AgentPPOTrainer.fit_agent()"
        GenStep["generate_agent_trajectory()"]
        GroupUID["Group by batch.non_tensor_batch['uid']"]
        FilterUID["Filter valid_mask"]
        Balance["_balance_batch()"]
        Pad["_pad_dataproto_to_world_size()"]
    end
    
    GenStep --> GroupUID
    GroupUID --> FilterUID
    FilterUID --> Balance
    Balance --> Pad
```

**Diagram: Verl Agent Rejection Sampling Code Flow**

Key implementation details:

| Code Location | Functionality |
|---------------|---------------|
| [rllm/trainer/verl/agent_ppo_trainer.py:209-232]() | Group rewards by `uid`, classify as solve_none/all/partial |
| [rllm/trainer/verl/agent_ppo_trainer.py:233-257]() | Build `valid_mask` and filter batch with `batch[valid_mask]` |
| [rllm/trainer/verl/agent_ppo_trainer.py:258-306]() | For stepwise advantage broadcast mode, additional filtering on last/non-last steps |

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:209-307]()

---

### Verl Backend (Workflow Training)

The workflow trainer implements both rejection sampling and compact filtering:

```mermaid
graph TB
    subgraph "AgentWorkflowPPOTrainer.fit_agent()"
        GenTraj["execute_tasks_verl()"]
        CompactFilter["Compact Filtering<br/>(agent_workflow_engine.py:402-423)"]
        CheckCorrect["Check is_correct<br/>per task_id"]
        RejSample["Rejection Sampling<br/>(workflow_trainer.py:184-242)"]
        SelectUIDs["Randomly select<br/>train_batch_size UIDs"]
        RemoveInvalid["Remove is_valid=False<br/>(workflow_trainer.py:372-374)"]
    end
    
    GenTraj --> CompactFilter
    CompactFilter --> CheckCorrect
    CheckCorrect --> RejSample
    RejSample --> SelectUIDs
    SelectUIDs --> RemoveInvalid
```

**Diagram: Verl Workflow Filtering Code Flow**

The workflow trainer applies filtering at two levels:

1. **Compact filtering** sets `is_valid=False` flags in `transform_results_for_verl()`:

```
# In AgentWorkflowEngine.transform_results_for_verl()
is_valid = [True] * len(episode_ids)
if cf.enable:
    for i in range(len(episode_ids)):
        termination_reason = termination_reasons[i]
        if (cf.mask_max_prompt_length_exceeded and termination_reason == TerminationReason.MAX_PROMPT_LENGTH_EXCEEDED) or ...:
            is_valid[i] = False
```

2. **Rejection sampling** groups episodes by `task_ids` and filters based on `is_correct`:

```
# In AgentWorkflowPPOTrainer.fit_agent()
for uid in unique_uids:
    candidate_rows = uids == uid
    candidate_is_correct = is_correct[candidate_rows]
    
    if not candidate_is_correct.any():
        drop_uids.add(uid)
        solve_none += 1
    elif candidate_is_correct.all():
        drop_uids.add(uid)
        solve_all += 1
    else:
        solve_partial += 1
```

**Sources:** [rllm/engine/agent_workflow_engine.py:402-423](), [rllm/trainer/verl/agent_workflow_trainer.py:177-275](), [rllm/trainer/verl/agent_workflow_trainer.py:372-374]()

---

### Tinker Backend

The Tinker backend implements trajectory filtering in the data processing layer:

```mermaid
graph TB
    subgraph "TinkerPolicyTrainer.step()"
        Episodes["List[Episode]"]
        ProcessEps["process_episodes()"]
        FilterGroups["TinkerTrajectoryFilter.filter_groups()"]
        AdvCompute["TinkerAdvantageComputer.compute()"]
        BuildDatum["TinkerDatumBuilder.build_datum()"]
    end
    
    Episodes --> ProcessEps
    ProcessEps --> FilterGroups
    FilterGroups --> AdvCompute
    AdvCompute --> BuildDatum
```

**Diagram: Tinker Filtering Code Flow**

The Tinker backend uses `TinkerTrajectoryFilter` to remove constant-reward groups:

| Component | Purpose |
|-----------|---------|
| `TinkerTrajectoryFilter` | Filters trajectory groups where all rewards are identical |
| `remove_constant_reward_groups` | Configuration flag (default: `false`) |
| `TrajectoryGroup` | Groups trajectories for advantage comparison (e.g., by task ID) |

Implementation in [rllm/trainer/tinker/tinker_data_processor.py:107-164]():

```
class TinkerTrajectoryFilter:
    def filter_groups(self, groups: list[TrajectoryGroup]) -> list[TrajectoryGroup]:
        if not self.remove_constant_reward_groups:
            return groups
        
        filtered_groups = []
        for group in groups:
            group_rewards = [traj.reward for traj in group.trajectories]
            if not self._all_same(group_rewards):
                filtered_groups.append(group)
        
        # Safety: Never return empty list
        if not filtered_groups:
            logger.warning("All groups have uniform rewards. Keeping one group.")
            return groups[:1]
        
        return filtered_groups
```

This is equivalent to rejection sampling but operates on `TrajectoryGroup` objects instead of `DataProto`.

**Sources:** [rllm/trainer/tinker/tinker_data_processor.py:107-164](), [rllm/trainer/tinker/tinker_policy_trainer.py:188-198]()

---

### Fireworks Backend

The Fireworks backend workflow trainer inherits rejection sampling from `AgentWorkflowPPOTrainer` but does not use compact filtering (as it relies on external API calls that don't provide detailed termination reasons).

**Sources:** [rllm/trainer/verl/agent_workflow_trainer_fireworks.py:42-282]()

---

## Metrics and Logging

All backends log filtering metrics during training:

| Metric | Description |
|--------|-------------|
| `batch/solve_none` | Count/ratio of tasks where all rollouts failed |
| `batch/solve_all` | Count/ratio of tasks where all rollouts succeeded |
| `batch/solve_partial` | Count/ratio of tasks with mixed outcomes (kept) |
| `batch/<TerminationReason>` | (Workflows only) Distribution of termination reasons |

For Verl backends, these are logged in the training loop:

```
metrics["batch/solve_none"] = solve_none
metrics["batch/solve_all"] = solve_all
metrics["batch/solve_partial"] = solve_partial
```

For workflows, termination reason distributions are also logged per unique episode:

```
for r in TerminationReason:
    metrics[f"batch/{r.value}"] = termination_counts[r.value] / len(set(episode_ids))
```

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:229-231](), [rllm/trainer/verl/agent_workflow_trainer.py:448-459]()

---

## Configuration Examples

### Enabling Rejection Sampling Only

```yaml
rllm:
  rejection_sample:
    enable: true
    multiplier: 2  # Generate 2x rollouts to ensure enough partial solutions
  compact_filtering:
    enable: false
```

This configuration keeps trajectories with any termination reason but filters tasks with uniform outcomes.

### Enabling Both Rejection and Compact Filtering

```yaml
rllm:
  rejection_sample:
    enable: true
    multiplier: 1
  compact_filtering:
    enable: true
    mask_max_prompt_length_exceeded: true
    mask_max_response_length_exceeded: true
    mask_timeout: true
    mask_error: true
    mask_env_done: false  # Keep natural environment completions
```

This configuration applies both filtering strategies sequentially.

### Tinker Backend Configuration

```yaml
algorithm:
  remove_constant_reward_groups: true  # Equivalent to rejection sampling
```

The Tinker backend uses a simpler configuration that maps to the same filtering behavior.

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:53-64](), [rllm/trainer/config/tinker_rl_trainer.yaml:33-38]()

---

## Data Structure Mapping

### Verl DataProto Fields

The filtering logic operates on these `DataProto` fields:

| Field | Type | Purpose |
|-------|------|---------|
| `non_tensor_batch["uid"]` | `np.ndarray[str]` | Groups rollouts by task (for rejection sampling) |
| `non_tensor_batch["task_ids"]` | `np.ndarray[str]` | Workflow-specific task identifiers |
| `non_tensor_batch["is_correct"]` | `np.ndarray[bool]` | Per-trajectory correctness flag |
| `non_tensor_batch["is_valid"]` | `np.ndarray[bool]` | Compact filtering mask (workflows only) |
| `non_tensor_batch["termination_reasons"]` | `np.ndarray[int]` | `TerminationReason` enum values |
| `batch["token_level_scores"]` | `torch.Tensor` | Per-token rewards for filtering decisions |

**Sources:** [rllm/engine/agent_workflow_engine.py:411-423](), [rllm/trainer/verl/agent_ppo_trainer.py:209-232]()

---

## Advanced: Stepwise Advantage Interaction

When stepwise advantage is enabled (`rllm.stepwise_advantage.enable=true`), filtering becomes more complex because:

1. Each trajectory is decomposed into multiple steps
2. Filtering must preserve step-to-trajectory relationships
3. Padding and world-size alignment must account for variable step counts

The broadcast mode requires additional filtering logic:

```
# Filter last steps to world size
last_step_batch = batch.select_idxs(valid_last_step_indices)
max_batch_size = (last_step_batch.batch["input_ids"].shape[0] // num_trainer_replicas) * num_trainer_replicas
size_mask[:max_batch_size] = True
last_step_batch = last_step_batch[size_mask]

# Filter non-last steps to match filtered last steps
valid_last_step_trajectory_ids = last_step_batch.non_tensor_batch["trajectory_ids"]
non_last_step_mask = np.isin(non_last_step_trajectory_ids, valid_last_step_trajectory_ids)
non_last_step_batch = non_last_step_batch[non_last_step_mask]
```

This ensures that after filtering, all steps from a trajectory are either kept or removed together, and the batch size remains a multiple of the distributed training world size.

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:243-270](), [rllm/trainer/verl/agent_ppo_trainer.py:258-295]()

---

## Summary

Rejection sampling and compact filtering are critical mechanisms for training efficiency in rLLM:

- **Rejection sampling** removes tasks with no gradient signal (all rollouts identical)
- **Compact filtering** removes trajectories that terminated abnormally
- Both are configurable and optional
- Implementations vary slightly by backend but achieve the same goal
- Metrics are logged for monitoring filtering behavior

These mechanisms work in conjunction with advantage computation and policy updates to ensure high-quality training signals.

**Sources:** [rllm/trainer/verl/agent_ppo_trainer.py:209-307](), [rllm/engine/agent_workflow_engine.py:402-423](), [rllm/trainer/tinker/tinker_data_processor.py:107-164]()

---

# Page: Distillation System

# Distillation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/engine/agent_workflow_engine.py](rllm/engine/agent_workflow_engine.py)
- [rllm/engine/rollout/openai_engine.py](rllm/engine/rollout/openai_engine.py)
- [rllm/engine/rollout/rollout_engine.py](rllm/engine/rollout/rollout_engine.py)
- [rllm/engine/rollout/verl_engine.py](rllm/engine/rollout/verl_engine.py)
- [rllm/parser/chat_template_parser.py](rllm/parser/chat_template_parser.py)
- [rllm/trainer/config/agent_ppo_trainer.yaml](rllm/trainer/config/agent_ppo_trainer.yaml)
- [rllm/trainer/verl/agent_ppo_trainer.py](rllm/trainer/verl/agent_ppo_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer.py](rllm/trainer/verl/agent_workflow_trainer.py)
- [rllm/trainer/verl/train_agent_ppo.py](rllm/trainer/verl/train_agent_ppo.py)

</details>



## Overview

The distillation system enables training a student model to mimic a teacher model's output distribution by using per-token Kullback-Leibler (KL) divergence as the training signal instead of task-based rewards. This approach is particularly useful for transferring knowledge from a larger, more capable model (teacher) to a smaller, more efficient model (student).

**Purpose**: Train student models to match teacher model behavior through supervised learning on token-level probabilities rather than reinforcement learning from environment rewards.

**Scope**: This page covers distillation-specific configuration, teacher engine setup, per-token advantage computation, and integration with the workflow-based training pipeline. For general training configuration, see [7.2 Configuration System](#7.2). For standard RL advantage computation, see [7.3 Stepwise Advantage](#7.3).

## Key Characteristics

| Aspect | Standard RL Training | Distillation Training |
|--------|---------------------|----------------------|
| **Training Signal** | Task rewards from environments | Per-token KL divergence from teacher |
| **Advantage Source** | GAE/GRPO/REINFORCE from rewards | Token-level log probability differences |
| **Teacher Model** | Not required | External API or local model |
| **Reward Function** | Task-specific evaluation | Ignored during distillation |
| **Use Case** | Learning task completion | Model compression/knowledge transfer |

## Configuration

Distillation is controlled through the `rllm.distill` configuration section:

```yaml
rllm:
  distill:
    enable: False
    shared_tokenizer: False
    teacher_rollout_args:
      model: "default"
      base_url: "http://localhost:8000/v1"
      api_key: "EMPTY"
      max_prompt_length: 32768
```

**Configuration Parameters:**

- **`enable`**: Boolean flag to activate distillation mode. When `True`, task rewards are ignored.
- **`shared_tokenizer`**: Whether teacher and student use the same tokenizer. If `False`, tokenization mismatches are handled.
- **`teacher_rollout_args`**: Parameters passed to initialize the teacher engine:
  - **`model`**: Teacher model identifier (required)
  - **`base_url`**: API endpoint for teacher inference
  - **`api_key`**: Authentication key for API access
  - **`max_prompt_length`**: Maximum context length for teacher

**Sources:** [rllm/trainer/config/agent_ppo_trainer.yaml:65-72](), [rllm/trainer/verl/agent_workflow_trainer.py:60-80]()

## Architecture and Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["Config<br/>(rllm.distill)"]
    end
    
    subgraph "Teacher Model Infrastructure"
        TeacherTokenizer["teacher_tokenizer<br/>(AutoTokenizer)"]
        TeacherEngine["teacher_engine<br/>(OpenAIEngine)"]
        TeacherAPI["Teacher API<br/>(base_url endpoint)"]
    end
    
    subgraph "Student Model Infrastructure"
        StudentTokenizer["tokenizer<br/>(Student tokenizer)"]
        StudentEngine["VerlEngine<br/>(rollout_engine)"]
        ActorRollout["actor_rollout_wg<br/>(Student policy)"]
    end
    
    subgraph "Training Pipeline"
        WorkflowEngine["AgentWorkflowEngine<br/>(execute_tasks_verl)"]
        DataProto["DataProto<br/>(chat_completions stored)"]
        DistillAdvantage["_compute_distill_advantages"]
        UpdateActor["update_actor<br/>(PPO update)"]
    end
    
    Config -->|"enable=True"| TeacherTokenizer
    Config -->|"teacher_rollout_args"| TeacherEngine
    
    TeacherEngine --> TeacherAPI
    TeacherTokenizer --> TeacherEngine
    
    WorkflowEngine -->|"generates"| DataProto
    DataProto -->|"chat_completions"| DistillAdvantage
    DataProto -->|"student log_probs"| DistillAdvantage
    
    TeacherEngine -->|"recompute teacher log_probs"| DistillAdvantage
    TeacherTokenizer -->|"tokenize messages"| DistillAdvantage
    
    DistillAdvantage -->|"per-token advantages"| DataProto
    DataProto --> UpdateActor
    ActorRollout --> UpdateActor
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:60-80](), [rllm/trainer/verl/agent_workflow_trainer.py:342-346]()

### Component Roles

**AgentWorkflowPPOTrainer**
- Initializes distillation components when `distill.enable=True`
- Coordinates teacher and student model interactions
- Routes advantage computation to distillation-specific logic

**OpenAIEngine (Teacher)**
- Serves as the teacher model inference backend
- Supports any OpenAI-compatible API endpoint
- Returns log probabilities for distillation targets

**ChatTemplateParser**
- Ensures message formatting consistency between teacher and student
- Handles tokenization differences when `shared_tokenizer=False`
- Preserves `chat_completions` structure for teacher recomputation

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:60-80](), [rllm/engine/rollout/openai_engine.py:17-40]()

## Distillation Advantage Computation

```mermaid
graph TB
    subgraph "Input Data"
        Batch["DataProto batch"]
        ChatCompletions["chat_completions<br/>(stored messages)"]
        StudentLogProbs["old_log_probs<br/>(student)"]
    end
    
    subgraph "Teacher Inference"
        ParseMessages["Parse chat_completions<br/>(ChatTemplateParser)"]
        TeacherRollout["teacher_engine.get_model_response"]
        TeacherTokenize["Tokenize teacher output"]
        ComputeTeacherProbs["Compute teacher log_probs<br/>(prompt_logprobs + logprobs)"]
    end
    
    subgraph "Alignment"
        TokenizeStudent["Tokenize student responses"]
        AlignTokens["Align teacher & student tokens<br/>(handle tokenizer differences)"]
    end
    
    subgraph "Advantage Calculation"
        ComputeKL["Per-token KL divergence<br/>(teacher_probs - student_probs)"]
        CreateAdvantages["advantages = KL values<br/>returns = KL values"]
    end
    
    Batch --> ChatCompletions
    Batch --> StudentLogProbs
    
    ChatCompletions --> ParseMessages
    ParseMessages --> TeacherRollout
    TeacherRollout --> TeacherTokenize
    TeacherTokenize --> ComputeTeacherProbs
    
    StudentLogProbs --> TokenizeStudent
    ComputeTeacherProbs --> AlignTokens
    TokenizeStudent --> AlignTokens
    
    AlignTokens --> ComputeKL
    ComputeKL --> CreateAdvantages
    CreateAdvantages --> Batch
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:342-346]()

### Per-Token Advantage Formula

The distillation advantage for each token position is computed as:

```
advantage[i] = teacher_log_prob[i] - student_log_prob[i]
```

This represents the KL divergence contribution at each token position. Positive values indicate the teacher assigns higher probability to the token than the student, encouraging the student to increase its probability for that token.

### Key Implementation Details

1. **Message Reconstruction**: The system stores `chat_completions` in the DataProto non-tensor batch to enable exact reconstruction of input messages for the teacher.

2. **Tokenization Handling**: When `shared_tokenizer=False`, the system handles potential token misalignment between teacher and student vocabularies.

3. **Advantage Assignment**: Unlike standard RL where advantages are computed at trajectory or step level, distillation computes advantages at every token position.

4. **Reward Bypass**: When `distill_enabled=True`, the message "Distillation is enabled, will ignore rewards returned in episodes" is printed, and all task-based rewards are ignored.

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:60-64](), [rllm/engine/agent_workflow_engine.py:448]()

## Data Flow in Distillation Mode

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Trainer as AgentWorkflowPPOTrainer
    participant Engine as AgentWorkflowEngine
    participant Student as VerlEngine (Student)
    participant Teacher as OpenAIEngine (Teacher)
    participant DataProto as DataProto
    
    Config->>Trainer: distill.enable=True
    Trainer->>Teacher: Initialize teacher_engine
    Trainer->>Engine: execute_tasks_verl(batch)
    
    Engine->>Student: Generate student responses
    Student-->>Engine: ModelOutput + log_probs
    
    Engine->>DataProto: Store chat_completions
    DataProto-->>Engine: Return batch
    Engine-->>Trainer: DataProto with chat_completions
    
    Trainer->>Trainer: _remove_padding(batch)
    Trainer->>Trainer: _compute_distill_advantages(batch)
    
    Trainer->>DataProto: Extract chat_completions
    Trainer->>Teacher: Recompute with teacher
    Teacher-->>Trainer: Teacher log_probs
    
    Trainer->>Trainer: Align & compute KL
    Trainer->>DataProto: Store advantages
    
    Trainer->>Trainer: update_actor(batch)
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:189-193](), [rllm/trainer/verl/agent_workflow_trainer.py:342-346](), [rllm/engine/agent_workflow_engine.py:190-217]()

### Critical Data Structures

**DataProto Non-Tensor Fields:**
- **`chat_completions`**: Array of message lists preserving exact conversation structure
- **`old_log_probs`**: Student model log probabilities for each token
- **`response_mask`**: Mask indicating which tokens contribute to loss

**DataProto Tensor Fields:**
- **`advantages`**: Per-token KL divergence values (replaces GAE/GRPO advantages)
- **`returns`**: Same as advantages in distillation mode
- **`token_level_rewards`**: Set to `token_level_scores` but not used in advantage computation

**Sources:** [rllm/engine/agent_workflow_engine.py:436-449](), [rllm/trainer/verl/agent_workflow_trainer.py:343-347]()

## Integration with Training Pipeline

### Workflow-Based Training Only

Distillation mode is exclusively supported with workflow-based training (via `AgentWorkflowPPOTrainer`). Direct agent-environment training via `AgentPPOTrainer` does not support distillation.

**Validation Check:**
```python
assert self.workflow_class is not None, "workflow_class is required for agent workflow trainer"
```

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:87]()

### Training Loop Modifications

When distillation is enabled, the training loop diverges from standard RL at the advantage computation stage:

| Stage | Standard RL | Distillation Mode |
|-------|-------------|-------------------|
| Episode Generation | Uses workflow rewards | Uses workflow rewards (logged but unused) |
| Advantage Computation | GAE/GRPO from rewards | Per-token KL from teacher |
| Update Critic | Value function update | Same (if critic enabled) |
| Update Actor | PPO with reward-based advantages | PPO with KL-based advantages |

### Configuration Validation

The system performs validation at initialization:

```python
if self.distill_enabled:
    print("Distillation is enabled, will ignore rewards returned in episodes.")
```

This warning ensures users understand that task rewards will not influence training.

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:60-64](), [rllm/trainer/verl/agent_workflow_trainer.py:342-356]()

## Validation in Distillation Mode

During validation, distillation mode optionally collects batches for distillation analysis:

```python
if self.distill_enabled:
    batches_for_distill.append(test_batch)
```

This enables:
- Computing teacher-student agreement metrics
- Analyzing distillation quality on held-out data
- Debugging tokenization alignment issues

The validation loop still evaluates task performance (pass@k metrics) alongside distillation metrics.

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:525-526](), [rllm/trainer/verl/agent_workflow_trainer.py:501-568]()

## Typical Use Cases

1. **Model Compression**: Distill a large teacher model (e.g., GPT-4) into a smaller student model for efficient deployment.

2. **Domain Adaptation**: Transfer capabilities from a general-purpose teacher to a specialized student model.

3. **Reasoning Transfer**: Train student models to internalize the reasoning patterns of teacher models with strong chain-of-thought capabilities.

4. **Multi-Task Knowledge Transfer**: Use a single teacher model trained on diverse tasks to bootstrap student training across multiple domains.

## Limitations and Considerations

- **Tokenizer Alignment**: Vocabulary mismatches between teacher and student can complicate token-level alignment.
- **API Costs**: Teacher inference via external APIs incurs per-token costs.
- **Workflow Requirement**: Only supported with `AgentWorkflowPPOTrainer`, not direct agent-environment training.
- **Reward Signals Ignored**: Task-based rewards are completely disregarded, which may limit grounding in task objectives.

**Sources:** [rllm/trainer/verl/agent_workflow_trainer.py:60-64](), [rllm/trainer/config/agent_ppo_trainer.yaml:65-72]()

---

# Page: Trace Collection and Debugging

# Trace Collection and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/engine/agent_sdk_engine.py](rllm/engine/agent_sdk_engine.py)
- [rllm/trainer/agent_sft_trainer.py](rllm/trainer/agent_sft_trainer.py)
- [rllm/trainer/verl/agent_ppo_trainer_pipeline.py](rllm/trainer/verl/agent_ppo_trainer_pipeline.py)
- [rllm/trainer/verl/agent_sdk_trainer.py](rllm/trainer/verl/agent_sdk_trainer.py)
- [rllm/trainer/verl/agent_workflow_trainer_fireworks.py](rllm/trainer/verl/agent_workflow_trainer_fireworks.py)
- [rllm/trainer/verl/sft_dataset.py](rllm/trainer/verl/sft_dataset.py)
- [rllm/trainer/verl/train_agent_ppo_pipeline.py](rllm/trainer/verl/train_agent_ppo_pipeline.py)
- [rllm/trainer/verl/train_workflow_pipeline.py](rllm/trainer/verl/train_workflow_pipeline.py)

</details>



This document describes the trace collection and debugging infrastructure for SDK-based agent workflows in RLLM. The system captures detailed execution traces of LLM inference calls, enabling inspection, debugging, and persistence of agent behavior during training and evaluation.

**Scope**: This page focuses specifically on the trace collection mechanism used in SDK workflows (see [2.4](#2.4) for SDK Engine architecture). For trajectory data structures and processing, see [6.3](#6.3). For general debugging of agent-environment interactions, see the respective engine documentation in [2.2](#2.2) and [2.3](#2.3).

## Purpose

The trace collection system serves three primary functions:

1. **Persistent logging** of all LLM inference calls during workflow execution
2. **Session-based organization** of traces for multi-rollout scenarios with retry logic
3. **Post-execution reconstruction** of agent trajectories from stored traces

This infrastructure is critical for SDK-based workflows where the agent logic is defined in arbitrary Python functions rather than structured agent-environment loops, making traditional trajectory logging mechanisms insufficient.

## System Architecture

The trace collection system operates at the intersection of the rollout engine, proxy layer, and storage backend:

```mermaid
graph TB
    subgraph "User Code"
        AgentRunFunc["agent_run_func<br/>(user-defined)"]
    end
    
    subgraph "SDK Engine Layer"
        SdkEngine["AgentSdkEngine"]
        SessionContext["wrap_with_session_context"]
        SessionManager["Session Backend<br/>(OpenTelemetry/Memory)"]
    end
    
    subgraph "Rollout Infrastructure"
        VerlEngine["VerlEngine"]
        AsyncRolloutManager["AsyncRolloutManager<br/>(from VERL)"]
        vLLMServers["InstrumentedvLLMHttpServer<br/>(Ray actors)"]
    end
    
    subgraph "Proxy and Trace Collection"
        ProxyManager["VerlProxyManager"]
        LiteLLMProxy["LiteLLM Proxy<br/>(subprocess or external)"]
        TraceBuffer["In-memory trace buffer"]
    end
    
    subgraph "Storage Backend"
        SqliteStore["SqliteTraceStore"]
        SqliteDB[("traces.db<br/>(SQLite)")]
    end
    
    AgentRunFunc -->|"wrapped by"| SessionContext
    SessionContext -->|"creates session"| SessionManager
    SessionContext -->|"calls LLM via"| VerlEngine
    
    SdkEngine -->|"initializes"| ProxyManager
    SdkEngine -->|"executes"| SessionContext
    SdkEngine -->|"retrieves traces"| SqliteStore
    
    VerlEngine -->|"forwards to"| AsyncRolloutManager
    AsyncRolloutManager -->|"HTTP requests"| vLLMServers
    
    vLLMServers -->|"instrumented calls"| LiteLLMProxy
    ProxyManager -->|"manages"| LiteLLMProxy
    LiteLLMProxy -->|"persists traces"| TraceBuffer
    TraceBuffer -->|"flush_tracer()"| SqliteDB
    
    SqliteStore -->|"queries"| SqliteDB
    
    style SdkEngine fill:#f9f9f9
    style ProxyManager fill:#f9f9f9
    style SqliteStore fill:#f9f9f9
```

**Sources**: [rllm/engine/agent_sdk_engine.py:37-86](), [rllm/trainer/verl/agent_sdk_trainer.py:80-165]()

## Key Components

### AgentSdkEngine

The `AgentSdkEngine` class orchestrates trace collection during workflow execution. It integrates the proxy manager, storage backend, and session tracking.

**Key responsibilities**:
- Initialize and configure `VerlProxyManager` with proxy settings
- Execute agent functions with session context wrapping
- Collect traces from storage after workflow completion
- Transform traces into `Episode` objects for training

**Initialization parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `agent_run_func` | Callable | User-defined workflow function |
| `rollout_engine` | RolloutEngine | LLM inference engine (VerlEngine) |
| `proxy_config` | dict | LiteLLM proxy configuration |
| `config` | OmegaConf | Training configuration |
| `n_parallel_tasks` | int | Maximum concurrent workflow executions |
| `retry_limit` | int | Retry attempts per failed task |

**Sources**: [rllm/engine/agent_sdk_engine.py:37-86]()

### VerlProxyManager

The `VerlProxyManager` manages a LiteLLM proxy that intercepts inference calls from vLLM servers. It handles proxy lifecycle (start/stop/reload) and trace persistence configuration.

**Proxy modes**:

| Mode | Description | Use Case |
|------|-------------|----------|
| `subprocess` | Auto-starts proxy as child process | Local development, single-node training |
| `external` | Connects to pre-existing proxy | Multi-node distributed training |

**Configuration payload** built by `build_proxy_config()`:
- Routes vLLM HTTP endpoints to proxy
- Configures trace persistence to SQLite
- Enables logprob collection if needed for importance sampling

**Sources**: [rllm/engine/agent_sdk_engine.py:87-153]()

### SqliteTraceStore

The `SqliteTraceStore` provides a persistent storage backend for traces with session-based querying.

**Key methods**:

```python
# Query traces by session UID since a specific timestamp
async def get_by_session_uid(session_uid: str, since: float) -> list[Trace]
```

Traces are stored in a SQLite database with the schema defined by the LiteLLM proxy. Each trace contains:
- `session_name`: Format `"{task_id}:{rollout_idx}:{retry_attempt}"`
- `session_uid`: Unique identifier for the OpenTelemetry session
- LLM call metadata (prompt, completion, logprobs, etc.)

**Sources**: [rllm/engine/agent_sdk_engine.py:24](), [rllm/engine/agent_sdk_engine.py:85]()

### Session Management

Sessions tie individual traces to specific workflow executions. The session identifier format enables precise correlation:

```
session_name: "{task_id}:{rollout_idx}:{retry_attempt}"
```

Example: `"abc123:0:1"` represents:
- `task_id`: `abc123` (unique task identifier)
- `rollout_idx`: `0` (first rollout for this task)
- `retry_attempt`: `1` (first attempt, no retries yet)

Sessions are created by `wrap_with_session_context()`, which injects metadata into the agent function execution:

**Sources**: [rllm/engine/agent_sdk_engine.py:82](), [rllm/engine/agent_sdk_engine.py:166-184]()

### vLLM Instrumentation

vLLM servers are instrumented to emit trace data compatible with the LiteLLM proxy. This happens through monkey-patching in Ray worker initialization:

```mermaid
graph LR
    subgraph "Ray Actor Initialization"
        RayWorkerInit["Ray Worker Process"]
        InstrumentedServer["InstrumentedvLLMHttpServer"]
        InstrumentCall["instrument_vllm()<br/>(from patches/vllm_instrumentation.py)"]
    end
    
    subgraph "Runtime Behavior"
        vLLMEngine["vLLM AsyncLLMEngine"]
        TraceEmission["Trace emission to proxy"]
    end
    
    RayWorkerInit -->|"creates"| InstrumentedServer
    InstrumentedServer -->|"__init__ calls"| InstrumentCall
    InstrumentCall -->|"patches"| vLLMEngine
    vLLMEngine -->|"emits"| TraceEmission
    
    style InstrumentedServer fill:#f9f9f9
    style InstrumentCall fill:#f9f9f9
```

The instrumentation is applied in `AgentSdkTrainer.init_workers()` through a patched `vLLMReplica` class:

**Sources**: [rllm/trainer/verl/agent_sdk_trainer.py:86-131]()

## Trace Collection Flow

The complete flow from workflow execution to trajectory reconstruction:

```mermaid
sequenceDiagram
    participant User as agent_run_func
    participant SDK as AgentSdkEngine
    participant Session as SessionContext
    participant vLLM as vLLM Server
    participant Proxy as LiteLLM Proxy
    participant Store as SqliteTraceStore
    
    Note over SDK: Start workflow execution
    SDK->>SDK: Capture rollout_start_time
    SDK->>User: process_task_with_retry(task, task_id, rollout_idx)
    User->>Session: execute with metadata
    Session->>Session: Create session_uid
    
    loop LLM Calls
        User->>vLLM: HTTP inference request
        vLLM->>Proxy: Instrumented request with session metadata
        Proxy->>Proxy: Buffer trace with session_name
    end
    
    User->>Session: Return output and session_uid
    Session->>SDK: (success, output, session_uid)
    
    Note over SDK: All tasks complete
    SDK->>Proxy: flush_traces(timeout=60.0)
    Proxy->>Store: Persist buffered traces to SQLite
    
    SDK->>Store: get_by_session_uid(session_uid, since=rollout_start_time)
    Store->>SDK: List of Trace objects
    
    SDK->>SDK: traces_by_session_name[session_name] = traces
    SDK->>SDK: group_steps(traces, by=groupby_key)
    SDK->>SDK: Build Episode with trajectories
```

**Key timing considerations**:

1. **`rollout_start_time` capture** ([rllm/engine/agent_sdk_engine.py:256]()): Recorded before launching any tasks to ensure all traces are included in the query window.

2. **`flush_traces()` call** ([rllm/engine/agent_sdk_engine.py:287]()): Blocks until all buffered traces are persisted to SQLite (timeout: 60 seconds).

3. **Synchronous storage mode** ([rllm/engine/agent_sdk_engine.py:106-111]()): Required when using OpenTelemetry session backend to ensure synchronization between tracer persistence and session reads.

**Sources**: [rllm/engine/agent_sdk_engine.py:233-377]()

## Trace to Trajectory Transformation

After traces are collected, they must be transformed into the standard trajectory format for training:

```mermaid
graph TB
    subgraph "Trace Collection"
        RawTraces["List of Trace objects<br/>from SqliteTraceStore"]
        GroupBySession["Group by session_name"]
        TracesBySession["Dict[session_name, List[Trace]]"]
    end
    
    subgraph "Step Conversion"
        TraceToStep["trace_to_step(trace)"]
        StepObjects["List of Step objects"]
        StepIdMapping["step_id -> Step mapping"]
    end
    
    subgraph "Trajectory Assembly"
        GroupSteps["group_steps(steps, by=groupby_key)"]
        Trajectories["List of Trajectory objects"]
        AssignRewards["Assign rewards to trajectories"]
    end
    
    subgraph "Episode Creation"
        EpisodeObj["Episode object"]
        Metrics["Collect metrics<br/>(retry_attempt, num_steps, etc.)"]
    end
    
    RawTraces --> GroupBySession
    GroupBySession --> TracesBySession
    TracesBySession --> TraceToStep
    TraceToStep --> StepObjects
    StepObjects --> StepIdMapping
    
    StepObjects --> GroupSteps
    GroupSteps --> Trajectories
    Trajectories --> AssignRewards
    AssignRewards --> EpisodeObj
    
    EpisodeObj --> Metrics
    
    style TraceToStep fill:#f9f9f9
    style GroupSteps fill:#f9f9f9
```

**Key functions**:

| Function | Module | Purpose |
|----------|--------|---------|
| `trace_to_step()` | `rllm.sdk.data_process` | Converts `Trace` to `Step` with model outputs |
| `group_steps()` | `rllm.sdk.data_process` | Groups steps into trajectories by key |

**Reward assignment**:
- If `agent_run_func` returns a float, the reward is broadcast to all trajectories
- If it returns a list of `TrajectoryView`, each trajectory gets its specified reward

**Sources**: [rllm/engine/agent_sdk_engine.py:308-371]()

## Configuration

### Proxy Configuration

The proxy is configured via the `proxy_config` dict passed to `AgentSdkEngine`:

```python
proxy_config = {
    "model_name": "Qwen/Qwen2.5-7B-Instruct",  # Required
    "proxy_host": "127.0.0.1",  # Default
    "proxy_port": 4000,  # Default
    "mode": "subprocess",  # or "external"
    "admin_token": "my-shared-secret",  # Default
    "db_path": "/path/to/traces.db",  # Subprocess mode only
    "project": "rllm-agent-sdk",  # Subprocess mode only
    "add_logprobs": False,  # Enable for importance sampling
}
```

**Important notes**:
- `model_name` must match the model path used by vLLM servers
- When using `mode="external"`, start the proxy manually with `--sync-tracer` flag if using OpenTelemetry sessions
- `add_logprobs=True` is required when using rollout correction with importance sampling

**Sources**: [rllm/engine/agent_sdk_engine.py:48-56](), [rllm/trainer/verl/agent_sdk_trainer.py:142-152]()

### Training Configuration

SDK engine configuration in Hydra YAML:

```yaml
rllm:
  sdk:
    proxy:
      host: "127.0.0.1"
      port: 4000
      mode: "subprocess"  # or "external"
      admin_token: "my-shared-secret"
    
    store:
      path: "${trainer.default_local_dir}/traces.db"
    
    processing:
      groupby_key: "trajectory_name"  # or other metadata key
      traj_name_key: "trajectory_name"
  
  workflow:
    n_parallel_tasks: 128  # Concurrent workflow executions
    retry_limit: 3  # Max retry attempts
```

**Sources**: [rllm/engine/agent_sdk_engine.py:83-85](), [rllm/trainer/verl/agent_sdk_trainer.py:142-161]()

## Integration with Training

### Trainer Initialization

The `AgentSdkTrainer` sets up the trace collection infrastructure during `init_workers()`:

1. **Instrument vLLM servers**: Monkey-patch `vLLMReplica` to use `InstrumentedvLLMHttpServer`
2. **Initialize base workers**: Call `super().init_workers()` to create Ray actor pool
3. **Create VerlEngine**: Wrap `AsyncRolloutManager` with tokenizer-aware interface
4. **Initialize AgentSdkEngine**: Pass proxy config and storage paths
5. **Initialize workflow pool**: Create asyncio semaphore for concurrency control

**Sources**: [rllm/trainer/verl/agent_sdk_trainer.py:80-165]()

### Trajectory Generation in Training Loop

The trace collection integrates seamlessly with the PPO training loop:

```python
# Generate trajectories (traces collected automatically)
final_gen_batch_output = self.generate_trajectories(batch=new_batch, timing_raw=timing_raw)

# Traces are already in SqliteTraceStore at this point
# Episodes are created with trajectories assembled from traces
```

The `generate_trajectories()` method delegates to `agent_execution_engine.execute_tasks_verl()`, which:
1. Executes workflows with session tracking
2. Collects traces from SQLite
3. Transforms traces to DataProto format
4. Returns training-ready batch

**Sources**: [rllm/trainer/verl/agent_sdk_trainer.py:217](), [rllm/trainer/verl/agent_sdk_trainer.py:613-628]()

## Debugging Utilities

### Trace Inspection

Traces can be inspected directly from the SQLite database:

```python
from rllm.sdk.store.sqlite_store import SqliteTraceStore

store = SqliteTraceStore(db_path="path/to/traces.db")

# Get all traces for a specific session
traces = await store.get_by_session_uid(
    session_uid="abc-123-def-456",
    since=1234567890.0  # Unix timestamp
)

for trace in traces:
    print(f"Session: {trace.data['session_name']}")
    print(f"Prompt: {trace.data['prompt']}")
    print(f"Completion: {trace.data['completion']}")
```

**Sources**: [rllm/engine/agent_sdk_engine.py:292-295]()

### Metrics Collection

The SDK engine automatically collects debugging metrics for each episode:

| Metric | Description |
|--------|-------------|
| `retry_attempt` | Retry attempt number (1-based) |
| `empty` | Whether trace collection returned empty results |
| `flush_success` | Whether trace flush completed successfully |
| `num_trajectories` | Number of trajectories assembled |
| `steps_collected` | Total steps retrieved from storage |
| `steps_used` | Steps actually used (after filtering) |
| `mean_response_len` | Average response length in tokens |
| `max_response_len` | Maximum response length |
| `collect_sqlite_time` | Time to query SQLite (seconds) |
| `flush_time` | Time to flush traces to storage (seconds) |

These metrics are logged via the tracking system and available in WandB/TensorBoard.

**Sources**: [rllm/engine/agent_sdk_engine.py:353-369]()

### Trajectory Visualization

The trainer includes a visualization method for inspecting sample trajectories:

```python
# Automatically called during training
self.visualize_trajectory_last_step(batch, sample_idx=idx, max_samples=1)
```

This prints the last step of randomly selected trajectories, showing:
- Decoded prompt and response
- Reward and advantage values
- Trajectory metadata

**Sources**: [rllm/trainer/verl/agent_sdk_trainer.py:478-486]()

### Common Issues and Troubleshooting

**Issue**: Empty trace collection (`steps_collected=0`)

**Possible causes**:
1. Proxy not properly configured or not running
2. vLLM instrumentation failed (check Ray worker logs)
3. `rollout_start_time` captured after workflow execution
4. Traces not flushed before querying

**Solution**: Check `flush_success` metric and proxy logs. Ensure synchronous storage mode when using OpenTelemetry.

---

**Issue**: Session UID not found in storage

**Possible causes**:
1. Session creation failed in `wrap_with_session_context()`
2. Trace persistence failed silently
3. Query timestamp (`since`) too restrictive

**Solution**: Verify session backend is properly initialized. Increase flush timeout if experiencing latency.

---

**Issue**: Trace count mismatch between episodes

**Possible causes**:
1. Concurrent rollouts with same session name
2. Incomplete trace persistence during flush
3. Filtering logic removing valid traces

**Solution**: Ensure unique session names via proper retry indexing. Monitor `steps_collected` vs `steps_used` metrics.

**Sources**: [rllm/engine/agent_sdk_engine.py:287-295](), [rllm/engine/agent_sdk_engine.py:401-425]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllm/data/preprocess/code/leetcode.ipynb](rllm/data/preprocess/code/leetcode.ipynb)
- [rllm/rewards/code_utils/firejail_exec.py](rllm/rewards/code_utils/firejail_exec.py)
- [rllm/rewards/code_utils/utils.py](rllm/rewards/code_utils/utils.py)

</details>



## Purpose and Scope

This page documents the testing infrastructure used in rLLM for evaluating code solutions and agent trajectories. The system provides sandboxed code execution using firejail, standardized test data formats, pre-defined import libraries, and utility functions for trajectory processing.

For information about how these testing utilities are used in reward computation, see [Code Evaluation](#5.2). For information about dataset preparation and preprocessing, see [Dataset Preparation](#6.1).

---

## Code Execution Sandbox

The rLLM framework uses **firejail** to provide secure, resource-limited code execution. This infrastructure is critical for safely evaluating code solutions during training without risking the host system.

### Firejail Configuration

The `code_exec_firejail` function [rllm/rewards/code_utils/firejail_exec.py:18-72]() provides the core execution sandbox with the following security and resource constraints:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--private` | N/A | Isolates filesystem access |
| `--quiet` | N/A | Suppresses firejail output |
| `--seccomp=socket` | N/A | Blocks network socket creation |
| `--profile=pip` | N/A | Uses pip security profile |
| `--rlimit-nproc` | 32 | Limits number of processes |
| `--rlimit-nofile` | 32 | Limits open file descriptors |
| `--rlimit-fsize` | 2097152 | Limits file size to ~2MB |
| `--rlimit-as` | 4294967296 | Limits address space to 4GB |
| `--timeout` | 30 seconds (default) | Execution time limit |

The environment also sets `OPENBLAS_NUM_THREADS=1` to prevent thread spawning in numerical libraries.

**Sources**: [rllm/rewards/code_utils/firejail_exec.py:18-72]()

---

### Execution Diagram

```mermaid
flowchart TB
    Input["code_exec_firejail()"]
    CheckMode{"Execution Mode?"}
    
    subgraph "Pytest Mode"
        CreateTmpDir["Create TemporaryDirectory"]
        WriteSolution["Write code to solution.py"]
        WriteTest["Write pytest to test_solution.py"]
        WhitelistDir["Add --whitelist={tmpdir}"]
        RunPytest["python3 -m pytest tmpdir"]
    end
    
    subgraph "Direct Execution Mode"
        PrependImports["Prepend BASE_IMPORTS + BASE_LEETCODE_IMPORTS"]
        CheckSize{"Code size < 3KB?"}
        InlineCLI["python3 -c code"]
        TempFile["Write to NamedTemporaryFile"]
        WhitelistFile["Add --whitelist={tmp.name}"]
        RunFile["python3 tmp.name"]
    end
    
    subgraph "Firejail Sandbox"
        BuildCommand["Build firejail command with resource limits"]
        Execute["subprocess.run()"]
        Capture["Capture stdout/stderr"]
        CheckReturn{"returncode == 0?"}
    end
    
    ReturnSuccess["Return (True, stdout)"]
    ReturnError["Return (False, error_msg)"]
    
    Input --> CheckMode
    CheckMode -->|pytest provided| CreateTmpDir
    CreateTmpDir --> WriteSolution
    WriteSolution --> WriteTest
    WriteTest --> WhitelistDir
    WhitelistDir --> RunPytest
    
    CheckMode -->|pytest is None| PrependImports
    PrependImports --> CheckSize
    CheckSize -->|Yes| InlineCLI
    CheckSize -->|No| TempFile
    TempFile --> WhitelistFile
    WhitelistFile --> RunFile
    
    RunPytest --> BuildCommand
    InlineCLI --> BuildCommand
    RunFile --> BuildCommand
    
    BuildCommand --> Execute
    Execute --> Capture
    Capture --> CheckReturn
    CheckReturn -->|Success| ReturnSuccess
    CheckCheck -->|Failure| ReturnError
```

**Sources**: [rllm/rewards/code_utils/firejail_exec.py:18-72]()

---

### Execution Modes

The sandbox supports two execution modes:

#### 1. Direct Execution Mode (Default)
Used for inline code evaluation with functional tests. The code is prepended with `BASE_IMPORTS` and `BASE_LEETCODE_IMPORTS` [rllm/rewards/code_utils/firejail_exec.py:56]().

```python
# Small code (< 3KB): executed via CLI argument
code_exec_firejail("print('hello')")

# Large code: written to temporary file
code_exec_firejail(large_code_string)
```

#### 2. Pytest Mode
Used for structured test cases. The solution is written to `solution.py` and tests to `test_solution.py` within a temporary directory [rllm/rewards/code_utils/firejail_exec.py:38-54]().

```python
code_exec_firejail(
    code=solution_code,
    pytest=pytest_test_code,
    timeout=30
)
```

**Sources**: [rllm/rewards/code_utils/firejail_exec.py:18-72]()

---

## Test Data Formats

The rLLM framework standardizes test data into a consistent JSON format across different code problem datasets.

### Standard Test Data Structure

Test datasets follow this schema:

```json
{
    "problem": "Problem description with task requirements",
    "solutions": ["reference solution 1", "reference solution 2"],
    "tests": {
        "functional": "test_code\n\ncheck(entry_point)"
    }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `problem` | string | Natural language problem description |
| `solutions` | list[string] | Reference solutions for comparison |
| `tests` | dict[string, string] | Test cases keyed by test type |
| `tests.functional` | string | Executable Python code that calls the solution |

**Sources**: [rllm/data/preprocess/code/leetcode.ipynb:37-57]()

---

### LeetCode Dataset Processing

The preprocessing pipeline for LeetCode data demonstrates the test format creation:

```mermaid
flowchart LR
    Raw["Raw LeetCode Dataset<br/>(HuggingFace)"]
    Filter["Filter bad data<br/>(word-ladder-ii)"]
    Extract["Extract test and entry_point"]
    Format["Format functional test:<br/>test + check(entry_point)"]
    Combine["Combine with problem query"]
    Output["Output JSON<br/>(train/code/leetcode.json)"]
    
    Raw --> Filter
    Filter --> Extract
    Extract --> Format
    Format --> Combine
    Combine --> Output
```

The functional test format concatenates the test code with a call to the entry point:

```python
tests = {
    "functional": f"{entry['test']}\n\ncheck({entry['entry_point'].strip()})"
}
```

This creates an executable test that defines test cases and invokes the solution's entry point function.

**Sources**: [rllm/data/preprocess/code/leetcode.ipynb:37-57](), [rllm/data/preprocess/code/leetcode.ipynb:66-86]()

---

## Standard Import Libraries

The testing infrastructure provides pre-defined import statements that are automatically prepended to code during execution. This ensures that common libraries and utilities are available without requiring explicit imports in solution code.

### Import Library Types

```mermaid
graph TB
    subgraph "BASE_IMPORTS"
        BI_iter["itertools: accumulate, chain, combinations, etc."]
        BI_math["math: floor, log2, sqrt, gcd, ceil, factorial, etc."]
        BI_coll["collections: defaultdict, deque, Counter"]
        BI_bisect["bisect: bisect, bisect_left, bisect_right"]
        BI_heapq["heapq: heappush, heappop, heapify, etc."]
        BI_func["functools: reduce, cache, lru_cache"]
        BI_numpy["numpy as np"]
        BI_pandas["pandas as pd"]
    end
    
    subgraph "BASE_LEETCODE_IMPORTS"
        LC_ListNode["ListNode class"]
        LC_list_helpers["is_same_list(), list_node()"]
        LC_TreeNode["TreeNode class"]
        LC_tree_helpers["tree_node(), is_same_tree()"]
    end
    
    subgraph "TOGETHER_IMPORTS"
        TI_similar["Similar to BASE_IMPORTS<br/>but excludes numpy/pandas"]
    end
    
    Execution["code_exec_firejail()"]
    
    BASE_IMPORTS --> Execution
    BASE_LEETCODE_IMPORTS --> Execution
```

**Sources**: [rllm/rewards/code_utils/utils.py:1-134]()

---

### BASE_IMPORTS

Provides comprehensive standard library imports [rllm/rewards/code_utils/utils.py:1-36]():

- **Itertools**: `accumulate`, `chain`, `combinations`, `permutations`, `product`, `groupby`, `islice`, `repeat`
- **Math**: `floor`, `log2`, `log10`, `sqrt`, `comb`, `gcd`, `ceil`, `inf`, `isqrt`, `factorial`, `pi`
- **Collections**: `defaultdict`, `deque`, `Counter`, `OrderedDict`
- **Heapq**: `heappush`, `heappop`, `heapify`, `merge`, `nlargest`, `nsmallest`
- **Functools**: `reduce`, `cache`, `lru_cache`, `cmp_to_key`, `partial`
- **Third-party**: `numpy as np`, `pandas as pd`

### BASE_LEETCODE_IMPORTS

Provides LeetCode-specific data structures and helper functions [rllm/rewards/code_utils/utils.py:39-97]():

#### ListNode Implementation

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next
```

Helper functions:
- `is_same_list(l1, l2)`: Compares two linked lists for equality
- `list_node(values)`: Constructs a linked list from a list of values

#### TreeNode Implementation

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
```

Helper functions:
- `tree_node(values)`: Constructs a binary tree from a level-order list (supports `None` for missing nodes)
- `is_same_tree(p, q)`: Recursively compares two trees for structural and value equality

### TOGETHER_IMPORTS

A variant of `BASE_IMPORTS` that excludes numpy and pandas [rllm/rewards/code_utils/utils.py:99-133](). Used in contexts where these dependencies are not available or not needed.

**Sources**: [rllm/rewards/code_utils/utils.py:1-134]()

---

## Trajectory Processing Utilities

The `env_utils` module provides utilities for processing agent trajectories after execution, computing rewards and returns.

### Utility Functions Overview

```mermaid
graph TB
    Trajectory["Trajectory Object<br/>(list of Step objects)"]
    
    subgraph "Reward Computation"
        compute_traj["compute_trajectory_reward()"]
        sum_rewards["Sum step.reward values"]
        set_traj_reward["Set trajectory.reward"]
    end
    
    subgraph "Return Computation"
        compute_mc["compute_mc_return()"]
        walk_backward["Walk backward through steps"]
        accumulate["G_t = R_{t+1} + γ * G_{t+1}"]
        set_mc_return["Set step.mc_return"]
    end
    
    subgraph "Parallel Execution"
        parallel_mgr["parallel_task_manager()"]
        thread_pool["ThreadPoolExecutor"]
        execute_func["Execute func for each item"]
        collect_results["Collect (idx, result) tuples"]
    end
    
    Trajectory --> compute_traj
    sum_rewards --> set_traj_reward
    
    Trajectory --> compute_mc
    walk_backward --> accumulate
    accumulate --> set_mc_return
    
    parallel_mgr --> thread_pool
    thread_pool --> execute_func
    execute_func --> collect_results
```

**Sources**: [rllm/environments/env_utils.py:11-71]()

---

### compute_trajectory_reward

Computes the total reward for a trajectory by summing step-level rewards [rllm/environments/env_utils.py:11-25]().

```python
def compute_trajectory_reward(trajectory: Trajectory) -> Trajectory:
    """Add trajectory reward to the dict of each interaction."""
    if not trajectory:
        return trajectory
    trajectory_reward = np.sum([d.reward for d in trajectory.steps])
    trajectory.reward = trajectory_reward
    return trajectory
```

**Usage**: Called after trajectory collection to compute the cumulative reward.

---

### compute_mc_return

Computes Monte Carlo returns using the recursive formula: **G_t = R_{t+1} + γ * G_{t+1}** [rllm/environments/env_utils.py:28-47]().

```python
def compute_mc_return(trajectory: Trajectory, gamma: float = 0.95) -> Trajectory:
    """In-place Monte Carlo returns for a Trajectory dataclass."""
    G = 0.0
    for step in reversed(trajectory.steps):
        G = step.reward + gamma * G
        step.mc_return = G
    return trajectory
```

**Parameters**:
- `trajectory`: Trajectory object with list of Step objects
- `gamma`: Discount factor (default: 0.95)

**Output**: Updates `step.mc_return` in-place for each step, walking backward from the final step.

---

### parallel_task_manager

A context manager for executing functions in parallel across multiple items using a thread pool [rllm/environments/env_utils.py:50-71]().

```python
@contextmanager
def parallel_task_manager(
    func: Callable, 
    items: list[Any], 
    max_workers: int = 32
) -> Iterator[list[tuple[int, Any]]]:
    """Execute a function in parallel for all items and collect results."""
```

**Parameters**:
- `func`: Function to execute (called with `func(*item)`)
- `items`: List of argument tuples to pass to func
- `max_workers`: Maximum number of concurrent threads (default: 32)

**Yields**: List of `(idx, result)` tuples where `idx` is the original item index and `result` is the function output.

**Usage**: Used in environment execution for concurrent trajectory generation when environments can be safely executed in parallel threads.

**Sources**: [rllm/environments/env_utils.py:50-71]()

---

## Integration with Reward System

The testing infrastructure integrates with the reward system through the following flow:

```mermaid
sequenceDiagram
    participant RewardFn as Reward Function
    participant Firejail as code_exec_firejail
    participant Sandbox as Firejail Sandbox
    participant Utils as env_utils
    
    RewardFn->>RewardFn: Extract code from response
    RewardFn->>RewardFn: Prepend BASE_IMPORTS
    RewardFn->>Firejail: code_exec_firejail(code, tests)
    
    Firejail->>Firejail: Build firejail command
    Firejail->>Sandbox: Execute with resource limits
    Sandbox-->>Firejail: (success, output)
    
    Firejail-->>RewardFn: Execution result
    RewardFn->>RewardFn: Compare output with expected
    RewardFn->>RewardFn: Compute reward score
    
    RewardFn->>Utils: compute_trajectory_reward()
    Utils->>Utils: Sum step rewards
    Utils-->>RewardFn: Total trajectory reward
    
    alt Monte Carlo Returns Needed
        RewardFn->>Utils: compute_mc_return(gamma)
        Utils->>Utils: Walk backward, accumulate
        Utils-->>RewardFn: MC returns per step
    end
```

This infrastructure ensures that code execution is safe, consistent, and properly evaluated across all training scenarios.

**Sources**: [rllm/rewards/code_utils/firejail_exec.py:18-72](), [rllm/environments/env_utils.py:11-71]()