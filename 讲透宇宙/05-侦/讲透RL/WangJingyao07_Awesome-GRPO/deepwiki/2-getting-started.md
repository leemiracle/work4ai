<!-- source: DeepWiki mcp.deepwiki.com · repo WangJingyao07/Awesome-GRPO · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/.gitignore](CODE/.gitignore)
- [CODE/README.md](CODE/README.md)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This guide walks through the complete setup process for Awesome-GRPO, from installation to running your first training experiment. By the end of this page, you will have a working environment capable of training LLMs using any of the implemented GRPO variants.

For detailed architectural information about how the system works, see [Core Architecture](#3). For advanced training configurations and hyperparameter tuning, see [Configuration Reference](#6.3).

---

## Prerequisites

Before beginning, ensure your system meets the following requirements:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Python** | 3.10+ | Tested with Python 3.10 |
| **CUDA** | 11.8+ or 12.1+ | Must match PyTorch version |
| **GPU Memory** | 24GB+ per GPU | 5 GPUs minimum for 1.5B model training |
| **Disk Space** | 50GB+ | For models, datasets, and checkpoints |
| **NCCL** | Configured | Required for multi-GPU DeepSpeed training |

**Sources:** [CODE/README.md:74-90]()

---

## Installation Steps

### Step 1: Clone Repository

```bash
git clone https://github.com/WangJingyao07/Awesome-GRPO.git
cd Awesome-GRPO/CODE
```

The repository structure contains three main directories:

```mermaid
graph TB
    Root["Awesome-GRPO/"]
    Code["CODE/<br/>(Training implementation)"]
    Papers["papers/<br/>(Research PDFs)"]
    Images["Image/<br/>(Diagrams)"]
    
    Root --> Code
    Root --> Papers
    Root --> Images
    
    Algos["algorithms/<br/>(grpo.py, dapo.py, etc.)"]
    Configs["configs/<br/>(config_grpo.py, etc.)"]
    Utils["utils/<br/>(Helper functions)"]
    Train["train.py"]
    RefClient["ref_client.py"]
    Infer["infer.py"]
    
    Code --> Algos
    Code --> Configs
    Code --> Utils
    Code --> Train
    Code --> RefClient
    Code --> Infer
```

**Sources:** [README.md:29-53](), [CODE/README.md:12-36]()

---

### Step 2: Create Conda Environment

```bash
# Create isolated environment
conda create -n awesome-grpo python=3.10 -y
conda activate awesome-grpo
```

Environment isolation prevents dependency conflicts with other projects.

**Sources:** [CODE/README.md:79-81]()

---

### Step 3: Install Dependencies

```bash
# Install from requirements file
pip install -r requirements.txt

# Or install specific versions manually
pip install deepspeed==0.14.4 vllm==0.6.0.post1 transformers==4.44.0 accelerate==0.33.0
```

**Critical Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `deepspeed` | 0.14.4 | Distributed training with ZeRO optimization |
| `vllm` | 0.6.0.post1 | Fast inference engine for generation worker |
| `transformers` | 4.44.0 | Model loading and tokenization |
| `accelerate` | 0.33.0 | Hardware acceleration utilities |
| `wandb` | Latest | Experiment tracking and logging |
| `bottle` | Latest | HTTP server for reference log probabilities |
| `modelscope` | Latest | Dataset loading (GSM8K) |

**Verification:**

```bash
# Check DeepSpeed installation
ds_report

# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"
```

**Sources:** [CODE/README.md:83-90]()

---

## Model Download and Configuration

### Step 4: Download Model Weights

The framework requires two model instances:
1. **Training model**: Updated during optimization
2. **Reference model**: Fixed, used for computing reference log probabilities

```bash
# Install Hugging Face CLI if not available
pip install -U "huggingface_hub[cli]"

# Download model (example: Qwen2.5-1.5B-Instruct)
huggingface-cli download Qwen/Qwen2.5-1.5B-Instruct --local-dir /data/models/Qwen2.5-1.5B-Instruct

# For larger models (optional)
huggingface-cli download Qwen/Qwen2.5-7B-Instruct --local-dir /data/models/Qwen2.5-7B-Instruct
huggingface-cli download Qwen/Qwen2.5-14B-Instruct --local-dir /data/models/Qwen2.5-14B-Instruct
```

**Supported Models:**

```mermaid
graph LR
    Qwen["Qwen2.5 Family"]
    M1["1.5B-Instruct<br/>(5 GPUs, 24GB each)"]
    M2["7B-Instruct<br/>(More GPUs required)"]
    M3["14B-Instruct<br/>(Advanced setup)"]
    
    Qwen --> M1
    Qwen --> M2
    Qwen --> M3
    
    M1 --> Tested["✅ Tested"]
    M2 --> Tested
    M3 --> Tested
```

**Sources:** [CODE/README.md:94-105](), [CODE/.gitignore:4-6]()

---

### Step 5: Update Configuration Files

The framework uses a modular configuration system where each algorithm has its own config file.

#### Configuration File Mapping

```mermaid
graph TB
    subgraph "Algorithm Selection"
        Flag["--algo VARIANT"]
    end
    
    subgraph "Dynamic Import"
        AlgoMod["algorithms/{VARIANT}.py"]
        ConfigMod["configs/config_{VARIANT}.py"]
    end
    
    subgraph "Config Files"
        CGRPO["config_grpo.py<br/>model_path, beta, clip_param"]
        CDAPO["config_dapo.py<br/>eps_up, eps_down, no KL"]
        CDrGRPO["config_drgrpo.py<br/>no normalization"]
        C2GRPO["config_2grpo.py<br/>two-stage setup"]
        CGTPO["config_gtpo.py<br/>alpha1, alpha2"]
        CGSPO["config_gspo.py<br/>beta1, beta2"]
        CGMPO["config_gmpo.py<br/>geometric mean"]
        CGEPO["config_gepo.py<br/>group entropy"]
    end
    
    Flag --> AlgoMod
    Flag --> ConfigMod
    
    ConfigMod -.-> CGRPO
    ConfigMod -.-> CDAPO
    ConfigMod -.-> CDrGRPO
    ConfigMod -.-> C2GRPO
    ConfigMod -.-> CGTPO
    ConfigMod -.-> CGSPO
    ConfigMod -.-> CGMPO
    ConfigMod -.-> CGEPO
```

**Sources:** [CODE/README.md:108-128]()

---

#### Update Training Model Path

For each algorithm config file you plan to use, update the `model_path` field:

**Example: `configs/config_grpo.py`**

```python
# Locate the Config dataclass definition
@dataclass
class Config:
    model_path: str = "/data/models/Qwen2.5-1.5B-Instruct"  # ← Update this path
    beta: float = 0.1
    clip_param: float = 0.2
    # ... other parameters
```

**Common config files to update:**
- [configs/config_grpo.py]()
- [configs/config_dapo.py]()
- [configs/config_drgrpo.py]()
- [configs/config_2grpo.py]()
- [configs/config_gtpo.py]()
- [configs/config_gspo.py]()
- [configs/config_gmpo.py]()
- [configs/config_gepo.py]()

**Sources:** [CODE/README.md:110-117]()

---

#### Update Reference Server Model Path

The reference server runs independently and needs its own model path configuration:

**File: `ref_client.py`**

```python
# Locate the model_path variable (typically near the top of the file)
model_path = "/data/models/Qwen2.5-7B-Instruct"  # ← Update this path
```

**Important:** The reference model can be the same size or larger than the training model. Using a larger reference model can provide more stable KL regularization.

**Sources:** [CODE/README.md:119-126]()

---

## Running Your First Training Experiment

### Step 6: Start the Reference Server

The reference server must be started **first** on a dedicated GPU (separate from training GPUs):

```bash
# Terminal 1: Start reference server on GPU 7
CUDA_VISIBLE_DEVICES=7 python ref_client.py
```

**What the reference server does:**
- Loads a fixed reference model for computing log probabilities
- Runs an HTTP server on `localhost:59875`
- Provides `/upload` endpoint for receiving generated batches
- Provides `/get` endpoint for serving batches to the training loop

**Expected output:**
```
Loading reference model from /data/models/Qwen2.5-7B-Instruct...
Model loaded successfully
Bottle v0.12.25 server starting up (using WSGIRefServer())...
Listening on http://localhost:59875/
Hit Ctrl-C to quit.
```

**Sources:** [README.md:105](), [CODE/README.md:140]()

---

### Step 7: Launch Training

In a **separate terminal**, launch the training process using DeepSpeed:

```bash
# Terminal 2: Start GRPO training on GPUs 2-6
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo grpo
```

**Training Launch Flow:**

```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "train.py"
    participant ConfigLoader as "importlib"
    participant AlgoModule as "algorithms/grpo.py"
    participant ConfigModule as "configs/config_grpo.py"
    participant DeepSpeed as "DeepSpeed Engine"
    participant GenWorker as "gen_worker<br/>(mp.Process)"
    participant RefServer as "ref_client.py<br/>:59875"
    
    User->>TrainScript: "deepspeed train.py --algo grpo"
    
    TrainScript->>ConfigLoader: "import algorithms.grpo"
    ConfigLoader->>AlgoModule: "Load Algorithm class"
    AlgoModule-->>TrainScript: "Algorithm"
    
    TrainScript->>ConfigLoader: "import configs.config_grpo"
    ConfigLoader->>ConfigModule: "Load Config, make_ds_config"
    ConfigModule-->>TrainScript: "Config instance"
    
    TrainScript->>DeepSpeed: "deepspeed.initialize(config)"
    DeepSpeed-->>TrainScript: "engine (distributed model)"
    
    TrainScript->>GenWorker: "mp.Process(target=gen_worker)"
    activate GenWorker
    GenWorker->>GenWorker: "Load vLLM(model_path)"
    GenWorker->>GenWorker: "Load GSM8K dataset"
    
    loop "Training Loop"
        GenWorker->>GenWorker: "Generate answers with vLLM"
        GenWorker->>GenWorker: "Calculate rewards"
        GenWorker->>RefServer: "POST /upload (batch)"
        TrainScript->>RefServer: "GET /get (fetch batch)"
        RefServer-->>TrainScript: "batch data"
        TrainScript->>DeepSpeed: "algo.step(batch)"
        DeepSpeed-->>TrainScript: "loss, metrics"
    end
    
    deactivate GenWorker
```

**Sources:** [README.md:108](), [CODE/README.md:143-144]()

---

### Step 8: Switching Algorithms

The beauty of the modular architecture is seamless algorithm switching. Simply change the `--algo` flag:

```bash
# DAPO: Dynamic sampling, decoupled clip
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo dapo

# Dr.GRPO: Unbiased, no normalization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo drgrpo

# 2-GRPO: Two-stage optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo 2grpo

# GTPO: Token-level entropy shaping
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gtpo

# GSPO: Sequence-level entropy shaping
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gspo

# GMPO: Geometric mean baseline
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gmpo

# GEPO: Group entropy exploration
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gepo
```

**Algorithm Selection Guide:**

| Use Case | Recommended Algorithm | Reason |
|----------|----------------------|--------|
| Baseline experiment | `grpo` | Original, well-tested |
| Large-scale training with skewed rewards | `dapo` | Handles entropy collapse, gradient degeneration |
| Math problems with variable-length answers | `drgrpo` | Removes length/difficulty bias |
| Need exploration in reasoning tasks | `gspo` or `gtpo` | Entropy shaping encourages diversity |
| Robust baseline estimation | `gmpo` | Geometric mean is outlier-resistant |

**Sources:** [README.md:109-111](), [CODE/README.md:143-159](), [README.md:62-70]()

---

## Verification and Monitoring

### Checking Training Progress

Once training starts, you should see console output indicating:

1. **DeepSpeed initialization:**
   ```
   [2025-01-15 10:30:15,123] [INFO] DeepSpeed info: ...
   [2025-01-15 10:30:16,234] [INFO] Using ZeRO stage 2
   ```

2. **Model loading:**
   ```
   Loading model from /data/models/Qwen2.5-1.5B-Instruct...
   ```

3. **Generation worker startup:**
   ```
   gen_worker process spawned with PID: 12345
   Loading vLLM engine...
   ```

4. **Training loop:**
   ```
   Step 1/10000 | Loss: 0.4523 | Reward: 0.3245 | KL: 0.0123
   Step 2/10000 | Loss: 0.4312 | Reward: 0.3567 | KL: 0.0115
   ```

### WandB Monitoring

If WandB is configured, metrics are automatically logged:

```mermaid
graph LR
    Train["train.py<br/>Training Loop"]
    WandB["WandB Dashboard"]
    
    Metrics["Metrics:<br/>• loss<br/>• reward_mean<br/>• reward_std<br/>• kl_divergence<br/>• learning_rate<br/>• grad_norm"]
    
    Train --> Metrics
    Metrics --> WandB
```

Access your experiments at `https://wandb.ai/{username}/awesome-grpo`

**Sources:** [README.md:117](), [CODE/README.md:175]()

---

### Directory Structure After First Run

After starting your first training run, the directory structure will look like:

```
CODE/
├── algorithms/
├── configs/
├── utils/
├── train.py
├── ref_client.py
├── infer.py
├── wandb/                    # ← WandB logs (created on first run)
│   └── run-20250115_103015/
└── save/                     # ← Model checkpoints (created during training)
    └── grpo_run/
        ├── step_1000/
        ├── step_2000/
        └── ...
```

**Sources:** [CODE/.gitignore:1-2]()

---

## GPU Memory Requirements

Actual memory usage varies by model size and batch configuration:

| Model Size | Training GPUs | Ref Server GPU | Total Memory | Notes |
|------------|---------------|----------------|--------------|-------|
| **1.5B** | 5× 24GB | 1× 24GB | 144GB | Recommended for starting |
| **7B** | 8× 40GB | 1× 40GB | 360GB | Production experiments |
| **14B** | 8× 80GB | 1× 80GB | 720GB | Large-scale research |

**Memory optimization tips:**
- Reduce `Q_batch_size` and `T_batch_size` in config files
- Enable ZeRO-3 instead of ZeRO-2 in DeepSpeed config
- Use gradient accumulation to reduce per-step batch size
- Reduce `num_pre_Q` (number of samples per question)

For detailed DeepSpeed configuration, see [DeepSpeed Integration](#5.2).

**Sources:** [CODE/README.md:89-90]()

---

## Command-Line Arguments

The `train.py` script supports additional arguments for customization:

```bash
deepspeed train.py --algo grpo \
    --seed 42 \                     # Random seed for reproducibility
    --max_steps 10000 \             # Override config max steps
    --save_dir outputs/grpo_run1    # Custom checkpoint directory
```

**Common arguments:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--algo` | str | **required** | Algorithm variant (grpo, dapo, etc.) |
| `--seed` | int | 42 | Random seed |
| `--max_steps` | int | From config | Training steps override |
| `--save_dir` | str | `save/` | Checkpoint directory |

For complete configuration options, see [Configuration Reference](#6.3).

**Sources:** [CODE/README.md:162-168]()

---

## Next Steps

After successfully running your first experiment:

1. **Understand the architecture**: Read [Core Architecture](#3) to learn how the distributed system works
2. **Explore algorithm variants**: See [Algorithm Variants](#4) for detailed comparisons
3. **Tune hyperparameters**: Consult [Configuration Reference](#6.3) for optimization
4. **Evaluate models**: Use [Inference and Evaluation](#6.2) to test checkpoints
5. **Monitor experiments**: Review [WandB logging](#5.2) for tracking

**Sources:** [README.md:88-118](), [CODE/README.md:69-187]()

---

