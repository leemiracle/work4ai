<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/One-RL-to-See-Them-All · page 6 Training and Deployment · fetched 2026-12-14 -->

# Training and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/model_merger.py](scripts/model_merger.py)
- [scripts/model_merger.sh](scripts/model_merger.sh)
- [scripts/train.sh](scripts/train.sh)

</details>



This page covers the complete training and deployment pipeline for V-Triune models, including distributed training execution, model format conversion, and containerized deployment. For details on the underlying V-Triune framework architecture, see [V-Triune Framework](#3). For model infrastructure specifics, see [Model Infrastructure](#5).

## Training Pipeline Overview

The V-Triune training system uses a distributed reinforcement learning pipeline that coordinates multiple components through Ray clustering and remote reward computation.

### Training Execution Flow

```mermaid
graph TB
    Script["train.sh<br/>Environment Setup"] --> PPO["verl.trainer.main_ppo<br/>Main Training Loop"]
    PPO --> DataLoader["Data Loading<br/>Orsta-Data-47k"]
    PPO --> Actor["Actor Model<br/>Qwen2.5-VL-7B-Instruct"]
    PPO --> Rollout["vllm Rollout Engine<br/>Response Generation"]
    PPO --> Reward["Remote Reward Server<br/>FastAPI /judge endpoint"]
    
    Actor --> FSDP["FSDP Distributed Training<br/>param_offload, optimizer_offload"]
    Rollout --> TP["Tensor Parallelism<br/>ROLLOUT_TP_SIZE"]
    
    PPO --> Checkpoint["Checkpoint Saving<br/>global_step_xxx/actor"]
    PPO --> Wandb["Logging<br/>WandB Integration"]
    
    subgraph "Ray Cluster"
        Head["Ray Head Node<br/>Coordination"]
        Workers["Ray Worker Nodes<br/>Distributed Compute"]
    end
    
    PPO --> Head
    Head --> Workers
```

Sources: [scripts/train.sh:1-163](), [scripts/train.sh:90-162]()

### Training Configuration Parameters

The training system uses extensive environment variable configuration to control all aspects of the PPO training process:

| Parameter Category | Key Variables | Purpose |
|-------------------|---------------|---------|
| **Model Architecture** | `ACTOR_CLIP_RATIO`, `ACTOR_KL_LOSS_COEFF` | PPO loss computation |
| **Distributed Training** | `NUM_NODES`, `GPUS_PER_NODE`, `ROLLOUT_TP_SIZE` | Parallelization strategy |
| **Data Configuration** | `DATA_TRAIN_FILE`, `DATA_MAX_RES_LENGTH` | Dataset and sequence limits |
| **Optimization** | `ACTOR_LR`, `WARMUP_STYLE`, `LR_WARMUP_STEPS_RATIO` | Learning rate scheduling |
| **Memory Management** | `ROLLOUT_MAX_GPU_MEM`, `ROLLOUT_SWAP_SPACE` | GPU memory optimization |

Sources: [scripts/train.sh:16-89]()

## Training Execution

### Environment Setup and Launch

Training is initiated through the `train.sh` script which configures the distributed environment and launches the main PPO trainer:

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant Env as "train.sh<br/>Environment Setup"
    participant PPO as "verl.trainer.main_ppo<br/>Main Trainer"
    participant Ray as "Ray Cluster<br/>Distributed Backend"
    participant Reward as "Remote Reward Server<br/>reward_model.remote_reward_job_id"
    
    User->>Env: Execute train.sh
    Env->>Env: Set environment variables<br/>NUM_NODES, GPUS_PER_NODE
    Env->>PPO: Launch with Hydra config
    PPO->>Ray: Initialize cluster<br/>trainer.nnodes, trainer.n_gpus_per_node
    PPO->>Reward: Connect to remote server<br/>REMOTE_REWARD_JOB_ID
    
    loop "Training Loop"
        PPO->>PPO: Generate rollouts<br/>actor_rollout_ref.rollout
        PPO->>Reward: Request rewards<br/>/judge endpoint
        PPO->>PPO: Update policy<br/>actor_rollout_ref.actor.ppo_*
        PPO->>PPO: Save checkpoints<br/>trainer.save_freq
    end
```

Sources: [scripts/train.sh:1-15](), [scripts/train.sh:90-162]()

### Key Training Components

The training process involves several specialized components working together:

- **Actor Model**: Loaded from `ACTOR_LOAD_PATH` (typically `Qwen2.5-VL-7B-Instruct`)
- **Rollout Engine**: Uses vLLM for efficient batch inference with tensor parallelism
- **Reward Computation**: Remote FastAPI server specified by `REMOTE_REWARD_JOB_ID`
- **FSDP Configuration**: Fully Sharded Data Parallel with optional parameter/optimizer offloading

Sources: [scripts/train.sh:28-35](), [scripts/train.sh:103-146]()

## Model Merging and Conversion

After training, models need to be converted from distributed training formats (FSDP or Megatron) to standard HuggingFace format for deployment.

### Model Merger Architecture

```mermaid
graph TB
    Input["Distributed Checkpoint<br/>FSDP or Megatron format"] --> Merger["model_merger.py<br/>Conversion Logic"]
    
    Merger --> FSDP_Path["FSDP Conversion<br/>convert_fsdp_checkpoints_to_hfmodels()"]
    Merger --> Megatron_Path["Megatron Conversion<br/>convert_megatron_checkpoints_to_hfmodels()"]
    
    FSDP_Path --> FSDP_Merge["merge_by_placement()<br/>DTensor reconstruction"]
    Megatron_Path --> Megatron_Merge["merge_across_tp()<br/>Tensor parallel merging"]
    
    FSDP_Merge --> HF_Model["HuggingFace Model<br/>AutoModelForVision2Seq"]
    Megatron_Merge --> HF_Model
    
    HF_Model --> Local["Local Directory<br/>target_dir"]
    HF_Model --> Hub["HuggingFace Hub<br/>hf_upload_path"]
    
    subgraph "Supported Formats"
        CausalLM["AutoModelForCausalLM<br/>Causal language models"]
        TokenClass["AutoModelForTokenClassification<br/>Token classification"]
        Vision2Seq["AutoModelForVision2Seq<br/>Vision-to-sequence models"]
    end
    
    HF_Model --> CausalLM
    HF_Model --> TokenClass  
    HF_Model --> Vision2Seq
```

Sources: [scripts/model_merger.py:75-208](), [scripts/model_merger.py:234-417]()

### FSDP Checkpoint Conversion

The FSDP conversion process handles DTensor reconstruction and sharding:

```mermaid
graph LR
    Shards["FSDP Shards<br/>model_world_size_N_rank_*.pt"] --> DTensor["DTensor Processing<br/>device_mesh, placements"]
    DTensor --> Placement["merge_by_placement()<br/>placement.is_shard()"]
    Placement --> Concat["torch.cat()<br/>Concatenate across shards"]
    Concat --> StateDict["Unified state_dict<br/>Single model weights"]
    
    StateDict --> Config["AutoConfig.from_pretrained()<br/>hf_model_path"]
    Config --> Model["Model Instantiation<br/>torch.device('meta')"]
    Model --> Save["model.save_pretrained()<br/>target_dir"]
```

Sources: [scripts/model_merger.py:56-64](), [scripts/model_merger.py:88-126](), [scripts/model_merger.py:160-177]()

### Megatron Checkpoint Conversion

The Megatron conversion handles tensor parallelism (TP) and pipeline parallelism (PP):

```mermaid
graph TB
    MP_Ranks["Megatron Shards<br/>mp_rank_TP_PP/model.pt"] --> TP_Merge["merge_across_tp()<br/>Tensor parallel merging"]
    
    TP_Merge --> QKV["QKV Projection<br/>linear_qkv → q_proj, k_proj, v_proj"]
    TP_Merge --> GateUp["Gate/Up Projection<br/>linear_fc1 → gate_proj, up_proj"]
    TP_Merge --> Standard["Standard Layers<br/>Concatenation by dimension"]
    
    QKV --> Mapping["Parameter Mapping<br/>Megatron → HuggingFace names"]
    GateUp --> Mapping
    Standard --> Mapping
    
    Mapping --> HF_StateDict["HuggingFace state_dict<br/>Compatible parameter names"]
    HF_StateDict --> Validation["Optional Validation<br/>--test against reference"]
```

Sources: [scripts/model_merger.py:269-318](), [scripts/model_merger.py:357-375](), [scripts/model_merger.py:376-391]()

### Model Merger Usage

The model merger is invoked through command line arguments:

```bash
# FSDP to HuggingFace conversion
python scripts/model_merger.py \
  --backend fsdp \
  --hf_model_path /verl_model/Qwen2.5-VL-7B-Instruct \
  --local_dir /verl_exp/your_exp_name/global_step_xxx/actor \
  --target_dir /verl_exp/your_target_dir_name
```

Sources: [scripts/model_merger.sh:1-8](), [scripts/model_merger.py:31-50]()

## Containerized Deployment

The V-Triune system supports containerized deployment for both training and serving environments through Docker orchestration.

### Container Architecture

```mermaid
graph TB
    subgraph "v_triune Container"
        Training["Training Environment<br/>VERL, PyTorch, Ray"]
        Configs["Hydra Configurations<br/>PPO parameters"]
        Models["Model Loading<br/>HuggingFace format"]
    end
    
    subgraph "reward_server Container"
        FastAPI["FastAPI Server<br/>/judge endpoint"]
        Verifiers["Verification System<br/>Math, Detection verifiers"]
        Utils["CV Utilities<br/>IoU, COCO tools"]
    end
    
    subgraph "Shared Infrastructure"
        GPU["NVIDIA GPU Support<br/>CUDA runtime"]
        Storage["Shared Storage<br/>Model checkpoints, data"]
        Network["Container Networking<br/>Ray cluster communication"]
    end
    
    Training --> GPU
    FastAPI --> GPU
    Training --> Storage
    FastAPI --> Storage
    Training --> Network
    FastAPI --> Network
    
    Training --> FastAPI
```

Sources: Based on system architecture and container patterns referenced in training configuration

### Deployment Pipeline

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Merger as "model_merger.py<br/>Format Conversion"
    participant Container as "v_triune Container<br/>Deployment Environment"
    participant Hub as "HuggingFace Hub<br/>Model Repository"
    participant Reward as "reward_server Container<br/>Scoring Service"
    
    Dev->>Merger: Convert checkpoint<br/>--backend fsdp/megatron
    Merger->>Merger: Process distributed weights<br/>merge_by_placement()
    Merger->>Hub: Upload model<br/>upload_model_to_huggingface()
    
    Dev->>Container: Deploy training setup<br/>Docker orchestration
    Container->>Hub: Pull converted model<br/>AutoModelForVision2Seq
    Container->>Reward: Connect to reward service<br/>REMOTE_REWARD_JOB_ID
    
    Container->>Container: Initialize Ray cluster<br/>Multi-node coordination
    Container->>Container: Start training<br/>verl.trainer.main_ppo
```

Sources: [scripts/model_merger.py:67-73](), [scripts/model_merger.py:206-207](), [scripts/train.sh:11-12](), [scripts/train.sh:161-162]()

The deployment system enables scalable training and serving of V-Triune models through containerization, distributed computing, and standardized model formats, providing a complete pipeline from research experimentation to production deployment.

---

