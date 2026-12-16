<!-- source: DeepWiki mcp.deepwiki.com · repo rllm-org/rllm · page 3 Training Backends · fetched 2026-11-13 -->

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

