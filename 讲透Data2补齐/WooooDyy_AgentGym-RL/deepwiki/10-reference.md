<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 10 Reference · fetched 2026-11-22 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/faq/faq.rst](AgentGym-RL/docs/faq/faq.rst)

</details>



This page provides comprehensive reference material for the verl framework within AgentGym-RL, including key components, APIs, configuration options, and project structure. It serves as a quick lookup guide for developers working with the codebase.

For detailed troubleshooting and common questions, see [FAQ](#10.1). For information about the repository organization and development infrastructure, see [Project Structure](#10.2).

## Core Components Reference

The following diagram maps the main system concepts to their concrete implementations in the codebase:

### verl Framework Core Components

```mermaid
graph TB
    subgraph "Main Entry Points"
        MainPPO["main_ppo.py<br/>RayPPOTrainer"]
        MainDPO["main_dpo.py<br/>RayDPOTrainer"] 
        MainGRPO["main_grpo.py<br/>RayGRPOTrainer"]
    end
    
    subgraph "Core Framework Classes"
        RayPPOTrainer["RayPPOTrainer<br/>verl/trainer/ppo/ray_ppo_trainer.py"]
        RayResourcePool["RayResourcePool<br/>verl/utils/ray_utils.py"]
        DatasetRegistry["DatasetRegistry<br/>verl/trainer/ppo/rollout/rollout_ref.py"]
    end
    
    subgraph "Worker Implementations"
        ActorRolloutRef["ActorRolloutRef<br/>verl/trainer/ppo/workers/actor_rollout_ref.py"]
        CriticRef["CriticRef<br/>verl/trainer/ppo/workers/critic_ref.py"]
        RewardModelRef["RewardModelRef<br/>verl/trainer/ppo/workers/reward_model_ref.py"]
    end
    
    subgraph "Backend Integration"
        FSDPActor["FSDPActor<br/>verl/trainer/ppo/workers/fsdp_workers.py"]
        MegatronActor["MegatronActor<br/>verl/trainer/ppo/workers/megatron_workers.py"]
        VLLMRollout["VLLMRollout<br/>verl/trainer/ppo/rollout/vllm_rollout.py"]
    end
    
    MainPPO --> RayPPOTrainer
    MainDPO --> RayPPOTrainer
    MainGRPO --> RayPPOTrainer
    
    RayPPOTrainer --> RayResourcePool
    RayPPOTrainer --> DatasetRegistry
    RayPPOTrainer --> ActorRolloutRef
    RayPPOTrainer --> CriticRef
    RayPPOTrainer --> RewardModelRef
    
    ActorRolloutRef --> FSDPActor
    ActorRolloutRef --> MegatronActor
    ActorRolloutRef --> VLLMRollout
```

Sources: [verl/single_controller/base/trainer.py](), [verl/trainer/ppo/ray_ppo_trainer.py](), [verl/utils/ray_utils.py]()

### Configuration and Data Pipeline

```mermaid
graph LR
    subgraph "Configuration System"
        ConfigYAML["ppo_trainer.yaml<br/>examples/ppo_trainer/*.yaml"]
        HydraCfg["HydraConfig<br/>@dataclass configurations"]
        DataCfg["DataConfig<br/>dataset specifications"]
    end
    
    subgraph "Data Loading Components"
        RLHFDataset["RLHFDataset<br/>verl/trainer/ppo/dataset/rlhf_dataset.py"]
        DataLoader["make_map_fn<br/>data preprocessing functions"]
        RewardManager["RewardManager<br/>verl/trainer/ppo/reward/reward_manager.py"]
    end
    
    subgraph "Model Management"
        ModelRegistry["ModelRegistry<br/>backend-specific model loading"]
        WeightLoader["dtensor_weight_loader<br/>verl/utils/dtensor_weight_loader.py"]
        HybridEngine["HybridEngine<br/>model synchronization"]
    end
    
    ConfigYAML --> HydraCfg
    HydraCfg --> DataCfg
    DataCfg --> RLHFDataset
    RLHFDataset --> DataLoader
    DataLoader --> RewardManager
    
    HydraCfg --> ModelRegistry
    ModelRegistry --> WeightLoader
    WeightLoader --> HybridEngine
```

Sources: [verl/trainer/ppo/dataset/rlhf_dataset.py](), [verl/trainer/ppo/reward/reward_manager.py](), [verl/utils/dtensor_weight_loader.py]()

## Key APIs and Interfaces

### Training API Reference

| Component | Class/Function | Purpose | Location |
|-----------|----------------|---------|----------|
| PPO Trainer | `RayPPOTrainer.fit()` | Main training loop | [verl/trainer/ppo/ray_ppo_trainer.py]() |
| Worker Registration | `@register` decorator | Register custom workers | [verl/utils/registry.py]() |
| Data Processing | `make_map_fn()` | Create data transformation functions | [verl/trainer/ppo/dataset/]() |
| Reward Computation | `compute_score_fn()` | Define reward calculation logic | [verl/trainer/ppo/reward/]() |
| Model Loading | `dtensor_weight_loader()` | Load model weights for FSDP | [verl/utils/dtensor_weight_loader.py]() |

### Backend Extension APIs

| Backend Type | Extension Point | Registration Method | Example |
|--------------|-----------------|---------------------|---------|
| Training Backend | Worker Classes | `@register` decorator | `FSDPActor`, `MegatronActor` |
| Inference Backend | Rollout Classes | Import and configure | `VLLMRollout`, `TGIRollout` |
| RL Algorithm | Trainer Classes | Inherit base trainer | `RayPPOTrainer`, `RayDPOTrainer` |
| Reward Function | Score Functions | `compute_score_fn` interface | Rule-based, model-based rewards |

Sources: [verl/utils/registry.py](), [verl/trainer/ppo/workers/](), [verl/trainer/ppo/rollout/]()

## Configuration Reference

### Core Configuration Structure

```yaml
# Main configuration sections
algorithm:
  n_training_epochs: 4
  n_rollout_rounds: 16
  
data:
  train_files: ["/path/to/data.parquet"]
  val_files: ["/path/to/val.parquet"]
  
model:
  actor:
    model_path: "microsoft/DialoGPT-medium"
  critic:
    model_path: "microsoft/DialoGPT-medium"
    
trainer:
  default_hdfs_cache_dir: "/tmp/verl_cache"
  project_name: "verl_experiment"
```

### Backend Configuration Options

| Backend | Configuration Key | Required Parameters | Optional Parameters |
|---------|-------------------|---------------------|---------------------|
| FSDP | `actor.strategy: fsdp` | `model_path` | `torch_dtype`, `attn_implementation` |
| Megatron | `actor.strategy: megatron` | `model_path`, `megatron_config` | `tensor_model_parallel_size` |
| vLLM | `rollout.name: vllm` | `model_path` | `max_model_len`, `gpu_memory_utilization` |
| TGI | `rollout.name: tgi` | `model_path` | `max_input_length`, `max_total_tokens` |

Sources: [examples/ppo_trainer/](), [verl/trainer/ppo/ray_ppo_trainer.py]()

## Command Line Interface

### Main Training Commands

```bash
# PPO Training
python examples/train_ppo.py config=ppo_trainer/gsm8k

# DPO Training  
python examples/train_dpo.py config=dpo_trainer/gsm8k

# Custom configuration override
python examples/train_ppo.py config=ppo_trainer/gsm8k \
  algorithm.n_training_epochs=8 \
  data.train_files=["/custom/path.parquet"]
```

### Data Preprocessing Commands

```bash
# GSM8K preprocessing
python examples/data_preprocess/gsm8k_preprocess.py \
  --input_file /path/to/gsm8k.jsonl \
  --output_file /path/to/gsm8k.parquet

# MATH dataset preprocessing  
python examples/data_preprocess/math_preprocess.py \
  --input_dir /path/to/math_dataset \
  --output_file /path/to/math.parquet
```

Sources: [examples/train_ppo.py](), [examples/train_dpo.py](), [examples/data_preprocess/]()

## Ray Cluster Management

### Ray Debugging and Observability

For distributed debugging with Ray workers, use the Ray distributed debugger:

```bash
# Enable Ray debugging
export RAY_DEBUG=1
python examples/train_ppo.py config=ppo_trainer/gsm8k
```

Ray provides comprehensive debugging tools at: https://docs.ray.io/en/latest/ray-observability/ray-distributed-debugger.html

### Multi-Node Setup

For multi-node training, start a Ray cluster and submit jobs:

```bash
# Start Ray cluster
ray start --head --port=6379

# On worker nodes
ray start --address='head-node-ip:6379'

# Submit training job
ray job submit --working-dir . -- python examples/train_ppo.py config=ppo_trainer/gsm8k
```

For Slurm-managed clusters, refer to Ray's Slurm deployment guide: https://docs.ray.io/en/latest/cluster/vms/user-guides/community/slurm.html

Sources: [docs/faq/faq.rst:4-22]()

## Error Handling and Debugging

### Common Issues and Solutions

| Issue | Symptoms | Solution | Reference |
|-------|----------|----------|-----------|
| Ray initialization failure | `ConnectionError` on worker start | Check Ray cluster status with `ray status` | [Ray debugging guide](https://docs.ray.io/en/latest/ray-observability/) |
| CUDA OOM errors | `torch.cuda.OutOfMemoryError` | Reduce batch size or model parallel size | [Performance Optimization](#9) |
| Model loading failures | Import errors for custom models | Verify model registration and backend compatibility | [Training Backends](#4) |
| Data format issues | `KeyError` in dataset loading | Check parquet file schema and column names | [Data Pipeline](#6) |

### Logging and Monitoring

The framework uses structured logging through multiple channels:

- **Ray Dashboard**: Monitor worker status and resource usage
- **Weights & Biases**: Track training metrics and model performance  
- **Console Output**: Real-time training progress and error messages
- **File Logging**: Detailed logs saved to experiment directories

Sources: [verl/utils/log_utils.py](), [verl/trainer/ppo/ray_ppo_trainer.py]()

For detailed troubleshooting guides and frequently asked questions, see [FAQ](#10.1). For information about the repository structure and development setup, see [Project Structure](#10.2).

---

