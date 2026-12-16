<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 7 Configuration · fetched 2026-11-22 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/examples/config.rst](AgentGym-RL/docs/examples/config.rst)

</details>



This document provides a comprehensive guide to configuring verl training runs, covering all parameters and settings available in the framework. The configuration system uses YAML files to specify data processing, model backends, training algorithms, and runtime parameters.

For information about specific training backends, see [Training and Inference Backends](#4). For algorithm-specific details, see [RL Algorithms](#5).

## Configuration Structure

The verl framework uses a hierarchical YAML configuration system with six main sections that control different aspects of the training pipeline. The configuration follows a modular design where settings can reference other configuration values using YAML anchors and references.

```mermaid
graph TD
    CONFIG["ppo_trainer.yaml"] --> DATA["data"]
    CONFIG --> ACTOR_REF["actor_rollout_ref"]  
    CONFIG --> CRITIC["critic"]
    CONFIG --> REWARD["reward_model"]
    CONFIG --> ALGORITHM["algorithm"]
    CONFIG --> TRAINER["trainer"]
    
    DATA --> DATASET["RLHFDataset"]
    ACTOR_REF --> ACTOR["ActorRolloutRef workers"]
    CRITIC --> CRITIC_WORKER["Critic workers"] 
    REWARD --> REWARD_WORKER["Reward workers"]
    ALGORITHM --> PPO_TRAINER["RayPPOTrainer"]
    TRAINER --> RAY_CONTROLLER["Ray controller process"]
    
    ACTOR_REF --> HYBRID_ENGINE["3D-HybridEngine"]
    HYBRID_ENGINE --> FSDP_BACKEND["FSDP backend"]
    HYBRID_ENGINE --> VLLM_BACKEND["vLLM backend"]
```

**Configuration Flow in verl Framework**

Sources: [AgentGym-RL/docs/examples/config.rst:1-366]()

## Data Configuration

The `data` section configures dataset loading, tokenization, and batch processing parameters that control how training and validation data flows through the system.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `tokenizer` | str/null | Tokenizer path, defaults to model tokenizer | null |
| `train_files` | str/list | Training parquet files (local or HDFS) | Required |
| `val_files` | str/list | Validation parquet files | Required |
| `prompt_key` | str | Dataset field containing prompts | "prompt" |
| `max_prompt_length` | int | Maximum prompt length, left-padded | Required |
| `max_response_length` | int | Maximum response length for rollout | Required |
| `train_batch_size` | int | Global batch size for training iterations | Required |
| `val_batch_size` | int | Global batch size for validation | Required |
| `return_raw_input_ids` | bool | Return raw input_ids without chat template | false |
| `return_raw_chat` | bool | Return raw chat format | false |
| `truncation` | str | Handling of length exceeded prompts | "error" |

```yaml
data:
  tokenizer: null
  train_files: ~/data/rlhf/gsm8k/train.parquet
  val_files: ~/data/rlhf/gsm8k/test.parquet
  prompt_key: prompt
  max_prompt_length: 512
  max_response_length: 512
  train_batch_size: 1024
  val_batch_size: 1312
  return_raw_input_ids: False
```

The `return_raw_input_ids` parameter is critical when policy and reward models use different chat templates, requiring decoding and re-tokenization with the reward model's template.

Sources: [AgentGym-RL/docs/examples/config.rst:12-54]()

## Actor, Rollout, and Reference Model Configuration

The `actor_rollout_ref` section defines the core model configuration for the three primary model roles in PPO training. This section uses the HybridEngine pattern to coordinate between training and inference backends.

```mermaid
graph LR
    ACTOR_CONFIG["actor_rollout_ref config"] --> MODEL_SECTION["model"]
    ACTOR_CONFIG --> ACTOR_SECTION["actor"] 
    ACTOR_CONFIG --> REF_SECTION["ref"]
    ACTOR_CONFIG --> ROLLOUT_SECTION["rollout"]
    
    MODEL_SECTION --> MODEL_PATH["model.path"]
    MODEL_SECTION --> EXTERNAL_LIB["model.external_lib"]
    MODEL_SECTION --> OVERRIDE_CONFIG["model.override_config"]
    
    ACTOR_SECTION --> FSDP_CONFIG["fsdp_config"]
    ACTOR_SECTION --> PPO_PARAMS["PPO parameters"]
    ACTOR_SECTION --> OPTIM["optimizer config"]
    
    ROLLOUT_SECTION --> VLLM_ENGINE["vLLM engine"]
    ROLLOUT_SECTION --> SAMPLING_PARAMS["SamplingParams"]
    
    REF_SECTION --> REF_FSDP["ref FSDP config"]
    REF_SECTION --> LOG_PROB_CONFIG["log_prob config"]
```

**Actor-Rollout-Reference Configuration Structure**

### Model Section

Common model configuration shared across actor, rollout, and reference components:

```yaml
actor_rollout_ref:
  hybrid_engine: True
  model:
    path: ~/models/deepseek-llm-7b-chat
    external_lib: null
    override_config: {}
    enable_gradient_checkpointing: False
    use_remove_padding: False
```

- `hybrid_engine`: Must be `True` for current verl implementation
- `model.path`: HuggingFace model path (local or HDFS)
- `model.external_lib`: Additional Python packages for model registration
- `model.override_config`: Override model configuration parameters (e.g., dropout)

### Actor Configuration

The actor section configures the policy network for PPO training:

```yaml
actor:
  strategy: fsdp
  ppo_mini_batch_size: 256
  ppo_micro_batch_size_per_gpu: 8
  ppo_max_token_len_per_gpu: 16384
  grad_clip: 1.0
  clip_ratio: 0.2
  entropy_coeff: 0.001
  use_kl_loss: False
  ppo_epochs: 1
  ulysses_sequence_parallel_size: 1
```

Key parameters for PPO optimization:
- `ppo_mini_batch_size`: Global mini-batch size for PPO updates
- `ppo_micro_batch_size_per_gpu`: Local micro-batch size for gradient accumulation
- `clip_ratio`: PPO clipping parameter (typically 0.2)
- `entropy_coeff`: Entropy bonus coefficient for exploration

### Rollout Configuration

The rollout section configures inference backend for response generation:

```yaml
rollout:
  name: vllm
  temperature: 1.0
  top_k: -1
  top_p: 1
  dtype: bfloat16
  gpu_memory_utilization: 0.5
  tensor_model_parallel_size: 2
  load_format: dummy_dtensor
  enforce_eager: True
  free_cache_engine: True
```

Critical vLLM-specific parameters:
- `load_format`: Weight loader type (`dtensor`, `hf`, `megatron`, or dummy variants)
- `tensor_model_parallel_size`: Tensor parallelism for vLLM inference
- `free_cache_engine`: Offload KV cache after generation (requires `enforce_eager: True`)

Sources: [AgentGym-RL/docs/examples/config.rst:59-271]()

## Critic Model Configuration

The critic model configuration follows similar patterns to the actor but focuses on value function estimation. Most parameters mirror the actor configuration with critic-specific batch sizing.

```yaml
critic:
  model:
    path: ${actor_rollout_ref.model.path}
    external_lib: ${actor_rollout_ref.model.external_lib}
    override_config: ${actor_rollout_ref.model.override_config}
  strategy: fsdp
  ppo_micro_batch_size_per_gpu: 8
  optim:
    lr: 1e-5
  fsdp_config:
    param_offload: False
```

The critic typically uses the same model architecture as the actor but with a different learning rate and potentially different memory management settings.

Sources: [AgentGym-RL/docs/examples/config.rst:274-277]()

## Reward Model Configuration

The reward model section handles both model-based and rule-based reward computation through the `RewardManager` system:

```yaml
reward_model:
  enable: False
  model:
    input_tokenizer: ${actor_rollout_ref.model.path}
    path: ~/models/Anomy-RM-v0.1
    external_lib: ${actor_rollout_ref.model.external_lib}
    fsdp_config:
      min_num_params: 0
      param_offload: False
  micro_batch_size_per_gpu: 16
  max_length: null
  reward_manager: naive
```

Key reward model parameters:
- `enable`: When `False`, uses only rule-based rewards (common for math reasoning tasks)
- `input_tokenizer`: Separate tokenizer if reward model uses different chat template
- `reward_manager`: Reward computation strategy (`naive` for sequential, `prime` for parallel)

```mermaid
graph TD
    RM_CONFIG["reward_model config"] --> ENABLE{"enable: True/False"}
    ENABLE -->|True| MODEL_RM["Model-based rewards"]
    ENABLE -->|False| RULE_RM["Rule-based rewards only"]
    
    MODEL_RM --> RM_PATH["model.path"]
    MODEL_RM --> INPUT_TOK["input_tokenizer"]
    MODEL_RM --> RM_FSDP["FSDP config"]
    
    RULE_RM --> REWARD_MGR["RewardManager"]
    MODEL_RM --> REWARD_MGR
    
    REWARD_MGR --> NAIVE_MGR["naive: sequential"]
    REWARD_MGR --> PRIME_MGR["prime: parallel"]
```

**Reward Model Configuration Flow**

Sources: [AgentGym-RL/docs/examples/config.rst:282-315]()

## Algorithm Configuration

The algorithm section configures PPO-specific parameters for advantage estimation and policy optimization:

```yaml
algorithm:
  gamma: 1.0
  lam: 1.0
  adv_estimator: gae
  kl_penalty: kl
  kl_ctrl:
    type: fixed
    kl_coef: 0.005
```

Algorithm parameters:
- `gamma`: Discount factor for future rewards
- `lam`: GAE (Generalized Advantage Estimation) lambda parameter
- `adv_estimator`: Advantage estimation method (`gae`, `grpo`, `reinforce_plus_plus`)
- `kl_penalty`: KL divergence calculation method (`kl`, `abs`, `mse`, `full`)

The `kl_ctrl` section configures KL penalty scheduling between actor and reference policies.

Sources: [AgentGym-RL/docs/examples/config.rst:319-336]()

## Trainer Configuration

The trainer section configures experiment management, logging, and resource allocation:

```yaml
trainer:
  total_epochs: 30
  project_name: verl_examples
  experiment_name: gsm8k
  logger: ['console', 'wandb']
  nnodes: 1
  n_gpus_per_node: 8
  save_freq: -1
  test_freq: 2
  critic_warmup: 0
  default_hdfs_dir: ~/experiments/gsm8k/ppo/${trainer.experiment_name}
  default_local_dir: checkpoints/${trainer.project_name}/${trainer.experiment_name}
```

Trainer parameters control:
- **Experiment lifecycle**: `total_epochs`, `save_freq`, `test_freq`
- **Logging**: `project_name`, `experiment_name`, `logger` (console/wandb)
- **Resource allocation**: `nnodes`, `n_gpus_per_node`
- **Model management**: Checkpoint paths and critic warmup iterations

Sources: [AgentGym-RL/docs/examples/config.rst:340-366]()

## Configuration Inheritance and References

The verl configuration system supports YAML references and inheritance to reduce duplication and maintain consistency across related settings:

```mermaid
graph TD
    ROOT_CONFIG["Root configuration"] --> DATA_REF["${data.max_prompt_length}"]
    ROOT_CONFIG --> MODEL_REF["${actor_rollout_ref.model.path}"]
    ROOT_CONFIG --> ACTOR_REF["${actor_rollout_ref.actor.use_dynamic_bsz}"]
    
    DATA_REF --> ROLLOUT_PROMPT["rollout.prompt_length"]
    MODEL_REF --> CRITIC_PATH["critic.model.path"]
    MODEL_REF --> RM_TOKENIZER["reward_model.input_tokenizer"]
    ACTOR_REF --> REF_DYNAMIC["ref.log_prob_use_dynamic_bsz"]
    ACTOR_REF --> ROLLOUT_DYNAMIC["rollout.log_prob_use_dynamic_bsz"]
    
    SHARED_VALUES["Shared parameter values"] --> DATA_REF
    SHARED_VALUES --> MODEL_REF
    SHARED_VALUES --> ACTOR_REF
```

**Configuration Reference System**

Common reference patterns:
- Model paths shared between actor, critic, and reward model tokenizer
- Batch size and memory settings inherited across components  
- Dynamic batching flags synchronized between actor, reference, and rollout

This reference system ensures configuration consistency and simplifies maintenance of complex multi-backend setups.

Sources: [AgentGym-RL/docs/examples/config.rst:107-134]()

---

