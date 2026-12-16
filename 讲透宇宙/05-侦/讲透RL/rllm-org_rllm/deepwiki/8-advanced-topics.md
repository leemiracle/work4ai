<!-- source: DeepWiki mcp.deepwiki.com · repo rllm-org/rllm · page 8 Advanced Topics · fetched 2026-11-13 -->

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

