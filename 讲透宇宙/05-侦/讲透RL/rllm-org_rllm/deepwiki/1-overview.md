<!-- source: DeepWiki mcp.deepwiki.com · repo rllm-org/rllm · page 1 Overview · fetched 2026-11-13 -->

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

