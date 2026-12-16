<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 10 Usage Examples and Baselines · fetched 2026-11-13 -->

# Usage Examples and Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/baselines.md](assets/baselines.md)
- [examples/config.yaml](examples/config.yaml)
- [examples/qwen2_5_vl_7b_geo3k_cispo.sh](examples/qwen2_5_vl_7b_geo3k_cispo.sh)
- [examples/qwen2_5_vl_7b_geo3k_gspo.sh](examples/qwen2_5_vl_7b_geo3k_gspo.sh)
- [examples/qwen2_5_vl_7b_geo3k_sapo.sh](examples/qwen2_5_vl_7b_geo3k_sapo.sh)
- [scripts/model_merger.py](scripts/model_merger.py)

</details>



This document provides practical guides for training models with EasyR1, including step-by-step tutorials, configuration examples, and reference baseline results. It covers both vision-language model (VLM) training and text-only model training scenarios, with specific examples for different algorithms and datasets.

For detailed information about the configuration system structure and parameters, see [Configuration System](#4). For distributed training setup and infrastructure details, see [Distributed Training Details](#7). For checkpoint management and model export internals, see [Model Management](#8).

## Quick Start Tutorial

This section walks through a complete training workflow from environment setup to trained model export.

### Step 1: Environment Setup

EasyR1 provides pre-built Docker images for easy setup:

```bash
docker pull hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
docker run -it --ipc=host --gpus=all hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
```

For environments without Docker support, use Apptainer:

```bash
apptainer pull easyr1.sif docker://hiyouga/verl:ngc-th2.8.0-cu12.9-vllm0.11.0
apptainer shell --nv --cleanenv --bind /mnt/your_dir:/mnt/your_dir easyr1.sif
```

Install EasyR1 from source:

```bash
git clone https://github.com/hiyouga/EasyR1.git
cd EasyR1
pip install -e .
```

**Environment Variables:**
- `USE_MODELSCOPE_HUB=1`: Download models from ModelScope instead of Hugging Face
- `HF_ENDPOINT=https://hf-mirror.com`: Use mirror for Hugging Face connectivity issues

Sources: [README.md:52-64](), [README.md:84-88](), [README.md:109]()

### Step 2: Understanding the Training Workflow

```mermaid
flowchart TB
    User["User"] --> Script["Shell Script<br/>(examples/*.sh)"]
    Script --> Main["verl.trainer.main<br/>CLI Entry Point"]
    Main --> Config["Load PPOConfig<br/>(config.yaml)"]
    
    Config --> Resources["Initialize Ray Cluster<br/>ResourcePoolManager"]
    Resources --> Workers["Create Worker Groups<br/>Actor/Rollout/Critic/Ref"]
    
    Workers --> Training["Training Loop<br/>RayPPOTrainer"]
    
    Training --> Rollout["Rollout Phase<br/>vLLMRollout.generate_sequences()"]
    Rollout --> Reward["Compute Rewards<br/>reward_function()"]
    Reward --> LogProb["Compute Log Probs<br/>Actor.forward_step()"]
    LogProb --> Advantage["Compute Advantages<br/>GRPO/GAE/RLOO Estimator"]
    Advantage --> Update["Update Models<br/>Actor.update_step()<br/>Critic.update_step()"]
    
    Update --> Checkpoint{{"Save Checkpoint?"}}
    Checkpoint -->|Yes| Save["FSDPCheckpointManager<br/>Save to global_step_N/"]
    Checkpoint -->|No| Training
    Save --> Training
    
    Training -->|Complete| Merge["model_merger.py<br/>Merge FSDP Shards"]
    Merge --> HF["Hugging Face Format<br/>huggingface/"]
    
    style Script fill:#f9f9f9
    style Main fill:#f9f9f9
    style Training fill:#f0f0f0
    style Merge fill:#f9f9f9
```

Sources: [README.md:78-111](), High-level architecture diagrams

### Step 3: Running Your First Training

**Example: Qwen2.5-VL-7B GRPO on Geometry3K**

Create a training script or use the provided example:

```bash
bash examples/qwen2_5_vl_7b_geo3k_grpo.sh
```

This script internally calls:

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=Qwen/Qwen2.5-VL-7B-Instruct \
    trainer.experiment_name=qwen2_5_vl_7b_geo_grpo \
    trainer.n_gpus_per_node=8
```

**Key Parameters:**
- `config`: Base configuration file path
- `data.train_files` / `data.val_files`: Dataset specifications (format: `dataset_name@split`)
- `worker.actor.model.model_path`: Model identifier or local path
- `trainer.experiment_name`: Name for logging and checkpoint directories
- `trainer.n_gpus_per_node`: Number of GPUs per node

Sources: [README.md:92-94](), [examples/config.yaml:1-111]()

### Step 4: Monitor Training Progress

Training outputs include:
- **Console logs**: Real-time training metrics
- **Wandb/TensorBoard**: Visual metrics tracking (configured via `trainer.logger`)
- **Checkpoint directory**: `checkpoints/easy_r1/{experiment_name}/`

Key metrics to monitor:
- `reward/overall`: Average reward across samples
- `actor/loss`: Policy loss value
- `actor/lr`: Learning rate schedule
- `rollout/tokens_per_second`: Generation throughput
- `val/accuracy`: Validation accuracy (if reward function provides accuracy)

Sources: [examples/config.yaml:97](), [README.md:36]()

### Step 5: Export Trained Model

After training completes, merge FSDP shards into Hugging Face format:

```bash
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/experiment_name/global_step_N/actor
```

This produces a unified model in `checkpoints/easy_r1/experiment_name/global_step_N/actor/huggingface/` directory, which can be loaded with standard Transformers APIs.

Optionally upload to Hugging Face Hub:

```bash
python3 scripts/model_merger.py \
    --local_dir checkpoints/easy_r1/experiment_name/global_step_N/actor \
    --hf_upload_path your_username/model_name
```

Sources: [README.md:104-106](), [scripts/model_merger.py:53-187]()

## Configuration File Structure

```mermaid
graph TB
    ConfigYAML["config.yaml<br/>Root Configuration"]
    
    ConfigYAML --> DataConfig["data:<br/>Dataset/Batching"]
    ConfigYAML --> AlgoConfig["algorithm:<br/>RL Algorithm"]
    ConfigYAML --> WorkerConfig["worker:<br/>Worker Roles"]
    ConfigYAML --> TrainerConfig["trainer:<br/>Training Loop"]
    
    DataConfig --> DataFields["train_files<br/>val_files<br/>prompt_key<br/>answer_key<br/>image_key<br/>rollout_batch_size<br/>max_prompt_length<br/>max_response_length"]
    
    AlgoConfig --> AlgoFields["adv_estimator<br/>disable_kl<br/>use_kl_loss<br/>kl_penalty<br/>kl_coef<br/>online_filtering"]
    
    WorkerConfig --> ActorConfig["actor:<br/>Model/Optimizer/FSDP"]
    WorkerConfig --> RolloutConfig["rollout:<br/>vLLM Generation"]
    WorkerConfig --> CriticConfig["critic:<br/>Value Function"]
    WorkerConfig --> RefConfig["ref:<br/>Reference Policy"]
    WorkerConfig --> RewardConfig["reward:<br/>Reward Function"]
    
    ActorConfig --> ActorFields["model.model_path<br/>global_batch_size<br/>micro_batch_size_per_device<br/>optim.lr<br/>fsdp.enable_full_shard<br/>offload.offload_params<br/>lora.rank"]
    
    RolloutConfig --> RolloutFields["n (samples)<br/>temperature<br/>top_p<br/>tensor_parallel_size<br/>gpu_memory_utilization"]
    
    TrainerConfig --> TrainerFields["total_epochs<br/>project_name<br/>experiment_name<br/>logger<br/>val_freq<br/>save_freq"]
    
    style ConfigYAML fill:#f9f9f9
    style DataConfig fill:#f0f0f0
    style AlgoConfig fill:#f0f0f0
    style WorkerConfig fill:#f0f0f0
    style TrainerConfig fill:#f0f0f0
```

Sources: [examples/config.yaml:1-111]()

## Vision-Language Model Training Examples

### Example 1: Qwen2.5-VL-7B GRPO on Geometry3K

This is the most common training scenario for visual reasoning tasks.

**Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Model | Qwen/Qwen2.5-VL-7B-Instruct | Base VLM model |
| Dataset | hiyouga/geometry3k | Geometry problem solving |
| Algorithm | GRPO | Group Relative Policy Optimization |
| Batch Size | 512 rollout, 128 update | Rollout and training batch sizes |
| Samples per prompt | 5 | Number of responses generated per prompt |
| Learning Rate | 1e-6 | Actor learning rate |
| KL Coefficient | 1e-2 | KL penalty weight |
| GPUs | 8 × H100 80GB | Hardware configuration |

**Shell Script:**

```bash
MODEL_PATH=Qwen/Qwen2.5-VL-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    trainer.experiment_name=qwen2_5_vl_7b_geo_grpo \
    trainer.n_gpus_per_node=8
```

**Results:** Test accuracy improves from 0.37 to 0.48 (+0.11) after 15 epochs.

Sources: [README.md:78-94](), [assets/baselines.md:17-22]()

### Example 2: Qwen2.5-VL-7B DAPO on Geometry3K

DAPO adds online filtering to remove low-quality response groups.

**Key Configuration Changes:**

```yaml
algorithm:
  adv_estimator: grpo  # DAPO uses GRPO estimator
  online_filtering: true  # Enable group filtering
  filter_key: overall  # Filter by overall reward
  filter_low: 0.01  # Remove bottom 1% groups
  filter_high: 0.99  # Remove top 1% groups
```

**Shell Script Reference:**

The configuration uses the same base structure but enables online filtering. DAPO typically achieves better results by filtering outlier response groups.

**Results:** Test accuracy improves from 0.37 to 0.50 (+0.13) after 15 epochs.

Sources: [assets/baselines.md:23](), [examples/config.yaml:29-32]()

### Example 3: Qwen2.5-VL-7B GSPO on Geometry3K

GSPO uses token-level loss instead of sequence-level loss.

**Key Configuration Changes:**

```yaml
worker:
  actor:
    loss_type: gspo_token  # Token-level loss
    loss_avg_mode: seq  # Average across sequence
    clip_ratio_low: 3e-4
    clip_ratio_high: 4e-4

algorithm:
  disable_kl: true  # GSPO does not use KL penalty
```

**Shell Script:**

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.loss_type=gspo_token \
    worker.actor.loss_avg_mode=seq \
    worker.actor.clip_ratio_low=3e-4 \
    worker.actor.clip_ratio_high=4e-4 \
    algorithm.disable_kl=True \
    trainer.experiment_name=qwen2_5_vl_7b_geo_gspo
```

**Results:** Test accuracy improves from 0.37 to 0.48 (+0.11) after 15 epochs.

Sources: [examples/qwen2_5_vl_7b_geo3k_gspo.sh:1-19](), [assets/baselines.md:24]()

### Example 4: Qwen2.5-VL-7B CISPO on Geometry3K

CISPO uses detached clipping for advantages.

**Key Configuration Changes:**

```yaml
worker:
  actor:
    loss_type: cispo
    clip_ratio_low: 0
    clip_ratio_high: 4
```

**Shell Script:**

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.loss_type=cispo \
    worker.actor.clip_ratio_low=0 \
    worker.actor.clip_ratio_high=4 \
    trainer.experiment_name=qwen2_5_vl_7b_geo_cispo
```

**Results:** Test accuracy improves from 0.37 to 0.50 (+0.13) after 15 epochs.

Sources: [examples/qwen2_5_vl_7b_geo3k_cispo.sh:1-17](), [assets/baselines.md:25]()

### Example 5: Qwen2.5-VL-7B SAPO on Geometry3K

SAPO uses temperature gates for adaptive policy optimization.

**Key Configuration Changes:**

```yaml
worker:
  actor:
    loss_type: sapo

algorithm:
  disable_kl: true  # SAPO does not use KL penalty
```

**Shell Script:**

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/geometry3k@train \
    data.val_files=hiyouga/geometry3k@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.actor.loss_type=sapo \
    algorithm.disable_kl=True \
    trainer.experiment_name=qwen2_5_vl_7b_geo_sapo
```

**Results:** Test accuracy improves from 0.37 to 0.54 (+0.17) after 15 epochs. SAPO achieves the best performance among tested algorithms.

Sources: [examples/qwen2_5_vl_7b_geo3k_sapo.sh:1-17](), [assets/baselines.md:26]()

### Example 6: Qwen3-VL-4B LoRA Training on Geometry3K

For resource-constrained scenarios, LoRA training significantly reduces memory requirements.

**Key Configuration Changes:**

```yaml
worker:
  actor:
    model:
      lora:
        rank: 64  # Enable LoRA with rank 64
        alpha: 64  # LoRA scaling factor
        target_modules: all-linear  # Apply to all linear layers
        exclude_modules: .*visual.*  # Exclude vision tower
```

**Memory Requirements:**

| Training Method | Memory | VRAM |
|----------------|---------|------|
| Full Fine-tuning | 120GB | 54GB |
| LoRA Fine-tuning | ~60GB | ~30GB |

**Shell Script Reference:**

```bash
bash examples/qwen3_vl_4b_geo3k_grpo_lora.sh
```

Sources: [README.md:97-100](), [examples/config.yaml:48-52]()

## Text-Only Model Training Examples

### Example 1: Qwen2.5-7B GRPO on Math12k

Training text-only models follows a similar workflow but without multi-modal components.

**Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Model | Qwen/Qwen2.5-7B-Instruct | Text-only LLM |
| Dataset | hiyouga/math12k | Math problem solving |
| Algorithm | GRPO | Standard GRPO |
| Batch Size | 512 rollout, 128 update | Standard batch sizes |
| Learning Rate | 1e-6 | Actor learning rate |

**Dataset Format:**

Text-only datasets require these fields:
- `problem`: Problem description (string)
- `answer`: Ground truth answer (string)

**Shell Script:**

```bash
MODEL_PATH=Qwen/Qwen2.5-7B-Instruct

python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=hiyouga/math12k@train \
    data.val_files=hiyouga/math12k@test \
    data.format_prompt=./examples/format_prompt/math.jinja \
    worker.actor.model.model_path=${MODEL_PATH} \
    worker.rollout.tensor_parallel_size=1 \
    trainer.experiment_name=qwen2_5_7b_math_grpo
```

**Key Differences from VLM Training:**
- No `image_key` or `video_key` in data config
- Lower `tensor_parallel_size` for rollout (1 vs 2)
- Different prompt template via `format_prompt`

**Results:** Test accuracy improves from 0.75 to 0.77 (+0.02) after 15 epochs.

Sources: [assets/baselines.md:11-15](), [examples/config.yaml:1-21](), [README.md:117]()

## Algorithm Comparison and Selection

```mermaid
graph TB
    Task["Training Task"]
    
    Task --> UseKL{"Need KL<br/>Regularization?"}
    
    UseKL -->|Yes| KLALGO["GRPO / DAPO / CISPO"]
    UseKL -->|No| NOKLALGO["GSPO / SAPO"]
    
    KLALGO --> Filtering{"Need Online<br/>Filtering?"}
    Filtering -->|Yes| DAPO["DAPO<br/>algorithm.online_filtering=true"]
    Filtering -->|No| Clipping{"Token vs<br/>Sequence Loss?"}
    
    Clipping -->|Sequence| GRPO["GRPO<br/>(Default)<br/>Best for most tasks"]
    Clipping -->|Token| CISPO["CISPO<br/>worker.actor.loss_type=cispo"]
    
    NOKLALGO --> TokenLevel{"Token-level<br/>or Sequence?"}
    
    TokenLevel -->|Token| GSPO["GSPO<br/>worker.actor.loss_type=gspo_token<br/>algorithm.disable_kl=true"]
    TokenLevel -->|Sequence| SAPO["SAPO<br/>worker.actor.loss_type=sapo<br/>algorithm.disable_kl=true<br/>Best results on Geo3K"]
    
    style GRPO fill:#f0f0f0
    style DAPO fill:#f0f0f0
    style GSPO fill:#f0f0f0
    style CISPO fill:#f0f0f0
    style SAPO fill:#f0f0f0
```

**Algorithm Characteristics:**

| Algorithm | KL Penalty | Loss Level | Online Filter | Best For |
|-----------|-----------|------------|---------------|----------|
| GRPO | Yes | Sequence | No | General purpose, stable |
| DAPO | Yes | Sequence | Yes | High variance datasets |
| GSPO | No | Token | No | Fine-grained control |
| CISPO | Yes | Sequence | No | Detached advantage clipping |
| SAPO | No | Sequence | No | Adaptive temperature gating |
| ReMax | Implicit | Sequence | No | Maximum entropy RL |
| RLOO | Yes | Sequence | No | Leave-one-out baseline |
| Reinforce++ | Yes | Sequence | No | Enhanced REINFORCE |

Sources: [README.md:20-27](), [assets/baselines.md:9-41]()

## Performance Baselines

### Algorithm Performance on Geometry3K

**Model: Qwen2.5-VL-7B-Instruct**

| Algorithm | Bits | LR | KL Coef | Initial Acc | Final Acc | Improvement |
|-----------|------|-----|---------|-------------|-----------|-------------|
| GRPO | AMP | 1e-6 | 1e-2 | 0.37 | 0.48 | +0.11 |
| GRPO | BF16 | 1e-6 | 1e-2 | 0.37 | 0.48 | +0.11 |
| DAPO | AMP | 1e-6 | 1e-2 | 0.37 | 0.50 | +0.13 |
| GSPO | AMP | 1e-6 | 0 | 0.37 | 0.48 | +0.11 |
| CISPO | AMP | 1e-6 | 1e-2 | 0.37 | 0.50 | +0.13 |
| SAPO | AMP | 1e-6 | 0 | 0.37 | 0.54 | +0.17 |

**Model: Qwen2.5-VL-3B-Instruct**

| Algorithm | Bits | LR | KL Coef | Initial Acc | Final Acc | Improvement |
|-----------|------|-----|---------|-------------|-----------|-------------|
| GRPO | AMP | 1e-6 | 1e-2 | 0.24 | 0.38 | +0.14 |

**Model: Qwen2.5-VL-32B-Instruct**

| Algorithm | Bits | LR | KL Coef | Initial Acc | Final Acc | Improvement |
|-----------|------|-----|---------|-------------|-----------|-------------|
| GRPO | BF16 | 1e-6 | 1e-2 | 0.50 | 0.56 | +0.06 |

Sources: [assets/baselines.md:17-28]()

### Algorithm Performance on Math12k

**Model: Qwen2.5-7B-Instruct**

| Algorithm | Bits | LR | KL Coef | Initial Acc | Final Acc | Improvement |
|-----------|------|-----|---------|-------------|-----------|-------------|
| GRPO | AMP | 1e-6 | 1e-2 | 0.75 | 0.77 | +0.02 |

Sources: [assets/baselines.md:11-15]()

### Computational Performance Metrics

**Qwen2.5-VL-7B-Instruct on Geometry3K (8 × H100 80GB)**

| Precision | Batch Size* | vLLM TP | Peak Mem | Peak VRAM | Throughput | Sec/Step | Actor MFU |
|-----------|-------------|---------|----------|-----------|------------|----------|-----------|
| AMP | 1 / 2 | 2 | 120GB | 68GB | 1600 tok/s/gpu | 145s | 16.0% |
| AMP | 4 / 8 | 2 | 200GB | 72GB | 2000 tok/s/gpu | 120s | 23.2% |
| BF16 | 1 / 2 | 2 | 120GB | 58GB | 1600 tok/s/gpu | 145s | 16.0% |

*Batch Size format: `micro_batch_size_per_device_for_update / micro_batch_size_per_device_for_experience`

**Qwen2.5-VL-3B-Instruct on Geometry3K (8 × H100 80GB)**

| Precision | Batch Size | vLLM TP | Peak Mem | Peak VRAM | Throughput | Sec/Step | Actor MFU |
|-----------|------------|---------|----------|-----------|------------|----------|-----------|
| AMP | 1 / 2 | 2 | 120GB | 54GB | 1800 tok/s/gpu | 120s | 8.1% |

**Qwen2.5-VL-32B-Instruct on Geometry3K (8 × H100 80GB)**

| Precision | Batch Size | vLLM TP | Peak Mem | Peak VRAM | Throughput | Sec/Step | Actor MFU |
|-----------|------------|---------|----------|-----------|------------|----------|-----------|
| BF16 | 1 / 2 | 8 | 260GB | 72GB | 620 tok/s/gpu | 530s | 25.8% |

**Qwen3-VL-30B-A3B-Instruct on Geometry3K (8 × H800 80GB)**

| Precision | Batch Size | vLLM TP | Peak Mem | Peak VRAM | Throughput | Sec/Step | Actor MFU |
|-----------|------------|---------|----------|-----------|------------|----------|-----------|
| BF16 | 1 / 2 | 8 | 170GB | 50GB | 80 tok/s/gpu | 4600s | 1.8% |

**Metric Definitions:**
- **Peak Mem**: Maximum CPU memory usage during training
- **Peak VRAM**: Maximum GPU memory usage per device
- **Throughput**: Total tokens processed per second per GPU during one training step
- **Sec/Step**: Average wall-clock time per training step
- **Actor MFU**: Model FLOPs Utilization for the actor update phase

Sources: [assets/baselines.md:45-76]()

### Hardware Requirements Reference

**Estimated GPU Memory Requirements:**

| Method | Bits | 1.5B | 3B | 7B | 32B | 72B |
|--------|------|------|-----|-----|------|------|
| GRPO Full | AMP | 2×24GB | 4×40GB | 8×40GB | 16×80GB | 32×80GB |
| GRPO Full | BF16 | 1×24GB | 1×40GB | 4×40GB | 8×80GB | 16×80GB |
| GRPO LoRA | AMP | 1×12GB | 1×24GB | 2×32GB | 2×80GB | 4×80GB |

**Enabling BF16 Training:**

To reduce memory usage with BF16 precision:

```yaml
worker:
  actor:
    fsdp:
      torch_dtype: bf16
    optim:
      strategy: adamw_bf16
```

Sources: [README.md:66-76]()

## Multi-Node Training Setup

For models larger than 70B parameters, multi-node training is required.

```mermaid
flowchart TB
    HeadNode["Ray Head Node<br/>Orchestrator"]
    Worker1["Ray Worker Node 1<br/>8 GPUs"]
    Worker2["Ray Worker Node 2<br/>8 GPUs"]
    WorkerN["Ray Worker Node N<br/>8 GPUs"]
    
    HeadNode -->|"ray start --address"| Worker1
    HeadNode -->|"ray start --address"| Worker2
    HeadNode -->|"ray start --address"| WorkerN
    
    User["User"] -->|"bash training_script.sh"| HeadNode
    
    HeadNode -->|"Distribute Tasks"| Worker1
    HeadNode -->|"Distribute Tasks"| Worker2
    HeadNode -->|"Distribute Tasks"| WorkerN
    
    Worker1 -->|"Return Results"| HeadNode
    Worker2 -->|"Return Results"| HeadNode
    WorkerN -->|"Return Results"| HeadNode
```

**Step-by-Step Setup:**

1. **Start Ray head node:**

```bash
ray start --head --port=6379 --dashboard-host=0.0.0.0
```

2. **Start Ray worker nodes (on each worker machine):**

```bash
ray start --address=<head_node_ip>:6379
```

3. **Verify Ray cluster status:**

```bash
ray status
```

4. **Run training script (only on head node):**

```bash
bash examples/qwen2_5_vl_7b_geo3k_grpo.sh
```

The training will automatically distribute across all available nodes in the Ray cluster.

Sources: [README.md:128-154]()

## Custom Dataset Preparation

### Dataset Format Requirements

EasyR1 supports multiple dataset formats with specific field requirements:

**Text-Only Dataset:**
- `problem`: Text prompt (string)
- `answer`: Ground truth answer (string)

**Image-Text Dataset:**
- `problem`: Text prompt (string)
- `answer`: Ground truth answer (string)
- `images`: List of image URLs or paths (list[string])

**Multi-Image-Text Dataset:**
- `problem`: Text prompt with `<image>` placeholders (string)
- `answer`: Ground truth answer (string)
- `images`: List of multiple image URLs or paths (list[string])

**Video-Text Dataset:**
- `problem`: Text prompt (string)
- `answer`: Ground truth answer (string)
- `videos`: List of video URLs or paths (list[string])

**Configuration Mapping:**

```yaml
data:
  prompt_key: problem  # Field name for prompts
  answer_key: answer   # Field name for answers
  image_key: images    # Field name for images (optional)
  video_key: videos    # Field name for videos (optional)
```

**Example Dataset References:**
- Text: https://huggingface.co/datasets/hiyouga/math12k
- Image-text: https://huggingface.co/datasets/hiyouga/geometry3k
- Multi-image-text: https://huggingface.co/datasets/hiyouga/journeybench-multi-image-vqa
- Mixed: https://huggingface.co/datasets/hiyouga/rl-mixed-dataset

Sources: [README.md:113-121](), [examples/config.yaml:4-7]()

### Custom Reward Function

Reward functions evaluate generated responses and must follow this interface:

```python
def compute_score(
    data: List[Dict[str, Any]], 
    model_outputs: List[str]
) -> List[Dict[str, float]]:
    """
    Args:
        data: List of data samples with 'answer' field
        model_outputs: List of model-generated responses
    
    Returns:
        List of score dictionaries with keys:
            - 'overall': Main reward signal (required)
            - Other custom metrics (optional)
    """
    scores = []
    for sample, output in zip(data, model_outputs):
        ground_truth = sample['answer']
        is_correct = evaluate_correctness(output, ground_truth)
        scores.append({'overall': float(is_correct)})
    return scores
```

**Configuration:**

```yaml
worker:
  reward:
    reward_function: ./examples/reward_function/math.py:compute_score
```

Format: `path/to/file.py:function_name`

Sources: [examples/config.yaml:89-90]()

## Common Issues and Solutions

### Issue 1: Image Features and Tokens Mismatch

**Error:**
```
ValueError: Image features and image tokens do not match: tokens: 8192, features 9800
```

**Solution:**
Increase `data.max_prompt_length` or reduce `data.max_pixels`:

```yaml
data:
  max_prompt_length: 4096  # Increase from 2048
  max_pixels: 2097152      # Reduce from 4194304
```

Sources: [README.md:213-215]()

### Issue 2: CUDA Out of Memory

**Error:**
```
RuntimeError: CUDA Error: out of memory at /workspace/csrc/cumem_allocator.cpp:62
```

**Solution:**
Reduce vLLM memory utilization and enable parameter offloading:

```yaml
worker:
  rollout:
    gpu_memory_utilization: 0.4  # Reduce from 0.6
  actor:
    offload:
      offload_params: true
      offload_optimizer: true
```

Sources: [README.md:217-219]()

### Issue 3: Multiple Active Drivers Error

**Error:**
```
RuntimeError: 0 active drivers ([]). There should only be one.
```

**Solution:**
Uninstall DeepSpeed from the environment:

```bash
pip uninstall deepspeed
```

This conflict occurs because EasyR1 uses Ray for distributed training instead of DeepSpeed.

Sources: [README.md:221-223]()

## Additional Baseline Examples

### CLEVR-70k-Counting (Qwen2.5-VL-3B)

Training on counting problems:

```bash
bash examples/baselines/qwen2_5_vl_3b_clevr.sh
```

This baseline trains Qwen2.5-VL-3B-Instruct on the CLEVR counting dataset.

### GeoQA-8k (Qwen2.5-VL-3B)

Training on GeoQA geometry questions:

```bash
bash examples/baselines/qwen2_5_vl_3b_geoqa8k.sh
```

This baseline trains Qwen2.5-VL-3B-Instruct on the GeoQA-8k dataset.

Both baselines are reproduced from the R1-V project.

Sources: [README.md:156-161]()

## Logging and Tracking Options

EasyR1 supports multiple logging backends:

**Available Loggers:**
- `console`: Standard output logging
- `file`: File-based logging
- `wandb`: Weights & Biases integration
- `tensorboard`: TensorBoard integration
- `swanlab`: SwanLab integration
- `mlflow`: MLflow integration

**Configuration:**

```yaml
trainer:
  logger: ["file", "wandb"]  # Use multiple loggers
  project_name: easy_r1
  experiment_name: qwen2_5_7b_math_grpo
```

**SwanLab Example:**

```bash
bash examples/qwen2_5_vl_7b_geo3k_swanlab.sh
```

Each logger records:
- Training metrics (loss, reward, KL divergence)
- Validation metrics (accuracy, perplexity)
- Generated samples (configurable via `val_generations_to_log`)
- System metrics (throughput, memory usage)

Sources: [README.md:36](), [README.md:111](), [examples/config.yaml:97]()

---

