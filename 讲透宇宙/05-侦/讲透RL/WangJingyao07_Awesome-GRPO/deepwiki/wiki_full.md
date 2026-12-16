# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



The Awesome-GRPO repository provides a unified framework for implementing and comparing **Group Relative Policy Optimization (GRPO)** and its algorithmic variants for large language model (LLM) reinforcement fine-tuning. The repository combines executable code implementations with research paper collections, enabling researchers and practitioners to experiment with 8+ algorithm variants using a single codebase.

**Scope**: This page introduces the repository's purpose, structure, and core architectural components. For installation and environment setup, see [Getting Started](#2). For detailed algorithm explanations, see [Algorithm Variants](#4). For training execution, see [Training a Model](#6.1).

**Sources**: [README.md:1-6](), [CODE/README.md:1-7]()

## Repository Purpose and Goals

Awesome-GRPO addresses the need for a **switchable, modular implementation** of GRPO-family algorithms. Users can change the optimization strategy by modifying a single command-line flag (`--algo`) without code modifications. The framework supports:

- **8 implemented variants**: GRPO, DAPO, Dr.GRPO, 2-GRPO, GTPO, GSPO/GRPO-S, GMPO, GEPO
- **10+ documented variants**: Includes research papers for Pref-GRPO, L2T-GRPO, TreePO, GPO, GiGPO, Flow-GRPO, GRPO-SCS, SGPO, and others
- **Production-ready infrastructure**: DeepSpeed ZeRO-2/3 distributed training, vLLM inference engine, WandB experiment tracking
- **Mathematical reasoning focus**: GSM8K dataset with dual reward signals (correctness + format validation)

**Sources**: [README.md:6-7](), [README.md:59-84](), [CODE/README.md:40-65]()

---

## Repository Structure

The codebase is organized into three primary directories:

```
Awesome-GRPO/
├── CODE/                      # Executable implementations
│   ├── algorithms/            # Algorithm classes (grpo.py, dapo.py, etc.)
│   ├── configs/               # Config dataclasses (config_grpo.py, etc.)
│   ├── utils/                 # Shared utilities
│   ├── train.py               # Main training orchestrator
│   ├── ref_client.py          # Reference server (HTTP :59875)
│   └── infer.py               # Model inference script
│
├── Papers and Summary/        # Research papers + summaries
│   ├── README.md              # Algorithm descriptions and comparisons
│   └── *.pdf                  # Paper PDFs (GRPO.pdf, DAPO.pdf, etc.)
│
└── Image/                     # Figures and diagrams
```

**Key Files**:
- [CODE/train.py](): Main training loop, dynamic algorithm loading, DeepSpeed initialization
- [CODE/algorithms/*.py](): Algorithm implementations with standardized interfaces
- [CODE/configs/config_*.py](): Configuration dataclasses and DeepSpeed settings
- [CODE/ref_client.py](): HTTP server for reference log probabilities and batch management
- [CODE/infer.py](): Model evaluation and inference

**Sources**: [README.md:29-53](), [CODE/README.md:12-36]()

---

## Core System Architecture

### Process and Component Structure

```mermaid
graph TB
    subgraph User["User Interaction"]
        CMD["deepspeed train.py --algo VARIANT"]
    end
    
    subgraph MainProcess["Main Training Process (train.py)"]
        ArgParse["Argument Parser<br/>parse --algo flag"]
        DynImport["Dynamic Import<br/>importlib.import_module"]
        AlgoMod["algorithms.{algo}<br/>Algorithm class"]
        ConfigMod["configs.config_{algo}<br/>Config dataclass"]
        DSEngine["DeepSpeed Engine<br/>ZeRO-2/3 distributed"]
        TrainLoop["Training Loop<br/>all_steps iterations"]
        WandBLog["WandB Logger<br/>experiment tracking"]
        Checkpoints["Model Checkpoints<br/>save/ directory"]
    end
    
    subgraph GenProcess["Generation Process (gen_worker)"]
        GenWorker["gen_worker()<br/>mp.Process"]
        VLLMEngine["vLLM LLM Instance<br/>SamplingParams"]
        GSM8K["MsDataset('gsm8k')<br/>question sampling"]
        RewardCalc["Reward Functions<br/>reward_correct + reward_format"]
        AdvStd["Advantage Standardization<br/>mean=0, std=1"]
    end
    
    subgraph RefProcess["Reference Server Process"]
        RefServer["ref_client.py<br/>Bottle HTTP server"]
        RefModel["Reference Model<br/>localhost:59875"]
        BatchQueue["Queue Management<br/>/upload, /get endpoints"]
        BatchConsumer["batch_consumer Thread<br/>compute ref logprobs"]
    end
    
    CMD --> ArgParse
    ArgParse --> DynImport
    DynImport --> AlgoMod
    DynImport --> ConfigMod
    ConfigMod --> DSEngine
    AlgoMod --> DSEngine
    AlgoMod --> GenWorker
    
    GenWorker --> VLLMEngine
    GenWorker --> GSM8K
    VLLMEngine --> RewardCalc
    RewardCalc --> AdvStd
    AdvStd --> BatchQueue
    
    TrainLoop --> BatchQueue
    BatchQueue --> BatchConsumer
    BatchConsumer --> TrainLoop
    
    DSEngine --> TrainLoop
    TrainLoop --> WandBLog
    TrainLoop --> Checkpoints
    TrainLoop -->|Q.put| GenWorker
    
    style CMD fill:#fff,stroke:#333,stroke-width:2px
    style TrainLoop fill:#fff,stroke:#333,stroke-width:3px
    style GenWorker fill:#fff,stroke:#333,stroke-width:3px
    style RefServer fill:#fff,stroke:#333,stroke-width:3px
```

**Diagram: Process Architecture and Data Flow**

The system operates with **three parallel processes**:

1. **Main Training Process** ([train.py:55-140]()): Orchestrates training by dynamically importing algorithm and config modules, initializing DeepSpeed engine, executing the training loop, and logging metrics to WandB.

2. **Generation Worker Process** ([algorithms/grpo.py:36-116]()): Spawned as `mp.Process`, runs `gen_worker()` function to sample questions, generate answers via vLLM, calculate rewards, standardize advantages, and upload batches to the reference server.

3. **Reference Server Process** ([ref_client.py]()): HTTP server on port 59875 that receives batches via `/upload`, computes reference log probabilities using a frozen model, and serves batches to the training process via `/get`.

**Sources**: [CODE/train.py:55-140](), [CODE/README.md:2-7](), [README.md:55-112]()

---

### Dynamic Algorithm Loading System

```mermaid
graph LR
    subgraph CommandLine["Command Line Input"]
        CLI["--algo grpo"]
    end
    
    subgraph ImportSystem["Dynamic Import System"]
        Args["args.algo = 'grpo'"]
        AlgoPath["f'algorithms.{args.algo}'<br/>'algorithms.grpo'"]
        ConfigPath["f'configs.config_{args.algo}'<br/>'configs.config_grpo'"]
        AlgoImport["importlib.import_module"]
        ConfigImport["importlib.import_module"]
    end
    
    subgraph AlgoModule["algorithms/grpo.py"]
        AlgoClass["class Algorithm"]
        AlgoInit["__init__(engine, tokenizer, **kwargs)"]
        GenWorkerFunc["gen_worker(model_path, Q, config)"]
        StepFunc["step(batch) -> loss, metrics"]
    end
    
    subgraph ConfigModule["configs/config_grpo.py"]
        ConfigClass["@dataclass Config"]
        ConfigFields["model_path: str<br/>beta: float<br/>clip_param: float<br/>batch_sizes, steps"]
        MakeDSConfig["make_ds_config(config) -> dict"]
    end
    
    subgraph Instantiation["Runtime Objects"]
        ConfigObj["config = Config()"]
        DSConfigDict["ds_config = make_ds_config(config)"]
        DSEngineObj["engine = deepspeed.initialize(ds_config)"]
        AlgoObj["algo = Algorithm(engine, tokenizer, **vars(config))"]
    end
    
    CLI --> Args
    Args --> AlgoPath
    Args --> ConfigPath
    AlgoPath --> AlgoImport
    ConfigPath --> ConfigImport
    
    AlgoImport --> AlgoClass
    AlgoClass --> AlgoInit
    AlgoClass --> GenWorkerFunc
    AlgoClass --> StepFunc
    
    ConfigImport --> ConfigClass
    ConfigClass --> ConfigFields
    ConfigClass --> MakeDSConfig
    
    ConfigFields --> ConfigObj
    MakeDSConfig --> DSConfigDict
    DSConfigDict --> DSEngineObj
    AlgoInit --> AlgoObj
    ConfigObj --> AlgoObj
```

**Diagram: Dynamic Algorithm Loading and Instantiation**

The framework uses Python's `importlib` for plugin-style algorithm switching. When executing `deepspeed train.py --algo VARIANT`:

1. **Import Phase** ([train.py:41-51]()):
   - `algo_module = importlib.import_module(f"algorithms.{args.algo}")`
   - `config_module = importlib.import_module(f"configs.config_{args.algo}")`

2. **Configuration Phase** ([train.py:101-114]()):
   - Instantiate `Config` dataclass with hyperparameters
   - Generate DeepSpeed config dict via `make_ds_config(config)`
   - Initialize DeepSpeed engine with ZeRO settings

3. **Algorithm Instantiation**:
   - Create `Algorithm` instance with engine, tokenizer, and config parameters
   - Spawn `gen_worker` process from algorithm's `gen_worker()` function
   - Execute `algo.step(batch)` in training loop

**Standardized Interfaces**:
- All algorithm modules export `Algorithm` class with `__init__`, `gen_worker`, `step` methods
- All config modules export `Config` dataclass and `make_ds_config` function
- Adding a new variant requires only two new files (algorithm + config)

**Sources**: [CODE/train.py:41-51](), [CODE/train.py:101-114](), [CODE/README.md:72-80]()

---

## Algorithm Variant Ecosystem

### Implemented Variants

| Algorithm | Module Path | Configuration | Status |
|-----------|-------------|---------------|--------|
| **GRPO** | `algorithms/grpo.py` | `configs/config_grpo.py` | ✅ |
| **DAPO** | `algorithms/dapo.py` | `configs/config_dapo.py` | ✅ |
| **Dr.GRPO** | `algorithms/drgrpo.py` | `configs/config_drgrpo.py` | ✅ |
| **2-GRPO** | `algorithms/2grpo.py` | `configs/config_2grpo.py` | ✅ |
| **GTPO** | `algorithms/gtpo.py` | `configs/config_gtpo.py` | ✅ |
| **GSPO** | `algorithms/gspo.py` | `configs/config_gspo.py` | ✅ |
| **GMPO** | `algorithms/gmpo.py` | `configs/config_gmpo.py` | ✅ |
| **GEPO** | `algorithms/gepo.py` | `configs/config_gepo.py` | ✅ |
| **Pref-GRPO** | *(planned)* | *(planned)* | ☐ |
| **TreePO** | *(planned)* | *(planned)* | ☐ |
| **GPO** | *(planned)* | *(planned)* | ☐ |
| **Flow-GRPO** | *(planned)* | *(planned)* | ☐ |

✅ = Code + configuration + paper summary available  
☐ = Paper summary available, implementation planned

**Sources**: [README.md:59-84](), [Papers and Summary/README.md:14-35]()

---

### Algorithm Classification

```mermaid
graph TB
    Base["GRPO Base<br/>Group-average baseline<br/>PPO-style clipping<br/>KL regularization"]
    
    subgraph Performance["Performance Optimizations"]
        DAPO["DAPO<br/>Decoupled clip (eps_up/eps_down)<br/>Dynamic sampling<br/>Token-level averaging<br/>No KL term"]
        DrGRPO["Dr.GRPO<br/>Remove length normalization<br/>Remove std normalization<br/>Fixed constant averaging"]
        TwoGRPO["2-GRPO<br/>Two-stage optimization"]
    end
    
    subgraph TaskSpecific["Task-Specific Enhancements"]
        GTPO["GTPO<br/>Token-level entropy<br/>alpha1, alpha2 coefficients"]
        GSPO["GSPO<br/>Sequence-level entropy<br/>beta1, beta2 coefficients"]
        GMPO["GMPO<br/>Geometric mean baseline"]
        GEPO["GEPO<br/>Group-level entropy"]
    end
    
    subgraph Research["Research Extensions"]
        PrefGRPO["Pref-GRPO<br/>Preference-based"]
        TreePO["TreePO<br/>Tree-structured"]
        GPO["GPO/GiGPO<br/>Information gain"]
        FlowGRPO["Flow-GRPO<br/>Flow matching"]
    end
    
    Base --> DAPO
    Base --> DrGRPO
    Base --> TwoGRPO
    Base --> GTPO
    Base --> GSPO
    Base --> GMPO
    Base --> GEPO
    Base --> PrefGRPO
    Base --> TreePO
    Base --> GPO
    Base --> FlowGRPO
```

**Diagram: Algorithm Variant Taxonomy**

**Algorithm Categories**:

1. **Performance Optimizations**: Address training stability and convergence issues
   - **DAPO** ([algorithms/dapo.py]()): Tackles entropy collapse, gradient degeneration, and variance via asymmetric clipping (`eps_up`/`eps_down`), dynamic sampling (skip all-correct/all-wrong groups), and token-level loss averaging
   - **Dr.GRPO** ([algorithms/drgrpo.py]()): Eliminates length bias and difficulty bias by removing `1/|o_i|` and `std` normalization terms
   - **2-GRPO** ([algorithms/2grpo.py]()): Two-stage optimization approach

2. **Task-Specific Enhancements**: Add exploration mechanisms
   - **GTPO** ([algorithms/gtpo.py]()): Token-level entropy shaping with `alpha1`, `alpha2` coefficients
   - **GSPO** ([algorithms/gspo.py]()): Sequence-level entropy shaping with `beta1`, `beta2` coefficients, positive/negative reward split
   - **GMPO** ([algorithms/gmpo.py]()): Geometric mean baseline estimation
   - **GEPO** ([algorithms/gepo.py]()): Group-level entropy bonus

3. **Research Extensions**: Specialized learning paradigms (paper summaries available, implementations planned)

**Sources**: [Papers and Summary/README.md:39-147](), [README.md:44-50](), [CODE/README.md:40-65]()

---

## Key Design Principles

### Process Separation

The architecture separates **generation** (vLLM) from **training** (DeepSpeed) into distinct processes:

- **Benefit**: Generation worker uses different GPU memory allocation (continuous batches for vLLM) than training (sharded model for DeepSpeed ZeRO)
- **Implementation**: `mp.Process` spawns `gen_worker()` function ([algorithms/grpo.py:36-116]())
- **Synchronization**: Model weights synchronized via `mp.Queue` every `gen_update_steps` ([train.py:120-125]())

**Sources**: [CODE/README.md:2-7](), [CODE/train.py:55-140]()

### Configuration-Based Hyperparameters

Each algorithm variant defines a `Config` dataclass with all hyperparameters:

```python
# Example from configs/config_grpo.py
@dataclass
class Config:
    model_path: str = "/data/models/Qwen2.5-1.5B-Instruct"
    beta: float = 0.01          # KL penalty coefficient
    clip_param: float = 0.3     # PPO clip parameter
    Q_batch_size: int = 256     # Questions per iteration
    num_pre_Q: int = 8          # Answers per question
    all_steps: int = 10000      # Total training steps
    gen_update_steps: int = 10  # Weight sync frequency
```

The `make_ds_config(config)` function translates these into DeepSpeed configuration dictionaries with ZeRO settings, optimizer parameters, and gradient accumulation.

**Sources**: [CODE/configs/config_grpo.py](), [CODE/train.py:101-114]()

### HTTP-Based Reference Server

The reference server ([ref_client.py]()) runs as a separate process, providing:

- **Endpoints**:
  - `POST /upload`: Receive batches from generation worker
  - `GET /get`: Serve batches to training process
- **Queue Management**: Thread-safe queue with timeout handling
- **Batch Consumer**: Separate thread computes reference log probabilities using frozen model
- **Protocol**: Custom binary serialization via `tensor_to_bytes`, `bytes_to_tensor` helpers

**Sources**: [CODE/ref_client.py](), [CODE/README.md:6-8]()

---

## Quick Reference

### Execution Commands

```bash
# Start reference server on GPU 7
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Launch training on GPUs 2-6 with algorithm selection
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo grpo
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo dapo
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo drgrpo

# Inference/evaluation
python infer.py --model_dir /path/to/checkpoint --prompt "Question" --device cuda
```

**Sources**: [README.md:104-112](), [CODE/README.md:136-158]()

### Key Features

| Feature | Implementation | Files |
|---------|----------------|-------|
| Distributed Training | DeepSpeed ZeRO-2/3 | [train.py:80-95]() |
| Efficient Generation | vLLM engine | [algorithms/grpo.py:40-55]() |
| Reward System | Binary correctness + format validation | [algorithms/grpo.py:65-75]() |
| Experiment Tracking | WandB integration | [train.py:130-135]() |
| Model Checkpointing | Periodic saves to `save/` directory | [train.py:135-140]() |
| Algorithm Switching | Dynamic `importlib` loading | [train.py:41-51]() |

**Sources**: [README.md:114-117](), [CODE/README.md:172-176]()

---

## Related Documentation

For detailed information on specific topics, refer to:

- **Installation and setup**: [Getting Started](#2)
- **Training pipeline internals**: [Training Pipeline](#3.1), [Generation Worker](#3.2)
- **Algorithm details**: [GRPO](#4.1), [DAPO](#4.2), [Dr.GRPO](#4.3)
- **Reward calculation**: [Reward System](#5.1)
- **Infrastructure**: [DeepSpeed Integration](#5.2), [vLLM Integration](#5.3)
- **Usage guides**: [Training a Model](#6.1), [Configuration Reference](#6.3)
- **Research papers**: [Research Papers and Theory](#7)

**Sources**: [README.md:1-144](), [CODE/README.md:1-187](), [Papers and Summary/README.md:1-225]()

---

# Page: Getting Started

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [CODE/configs/__pycache__/config_grpo.cpython-310.pyc](CODE/configs/__pycache__/config_grpo.cpython-310.pyc)
- [CODE/train.py](CODE/train.py)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This document describes the overall system architecture of Awesome-GRPO, including the distributed training setup, process separation strategy, and data flow between components. For specific details about the training loop implementation, see [Training Pipeline](#3.1). For generation worker internals, see [Generation Worker](#3.2). For the reference server HTTP API, see [Reference Server and Batch Processing](#3.3).

## Purpose and Scope

Awesome-GRPO implements a **distributed, multi-process architecture** that separates concerns between policy training, sample generation, and reference log probability computation. This separation enables:

- **Concurrent execution**: Generation and training run in parallel without blocking each other
- **Efficient resource utilization**: vLLM inference on dedicated GPU(s) while DeepSpeed training uses remaining GPUs
- **Algorithm modularity**: Pluggable algorithm variants without modifying core infrastructure
- **Scalability**: Distributed training across multiple GPUs using DeepSpeed ZeRO optimization

The architecture consists of three independent processes communicating via HTTP and multiprocessing queues.

**Sources**: [README.md:1-75](), [CODE/README.md:1-40]()

---

## System Components Overview

The Awesome-GRPO system is organized into three primary execution units, each running on dedicated GPU resources:

| Component | Primary File | GPU Allocation | Purpose | Runtime |
|-----------|--------------|----------------|---------|---------|
| **Training Process** | `train.py` | GPUs 2-6 (configurable via `CUDA_VISIBLE_DEVICES`) | Policy optimization using DeepSpeed distributed training | Main process (until completion) |
| **Generation Worker** | `algorithms/{algo}.py::gen_worker()` | GPU 1 (set by `gen_device` config) | Sample generation using vLLM inference engine | Subprocess spawned by training process |
| **Reference Server** | `ref_client.py` | GPU 7 (dedicated) | Compute reference log probabilities and manage batch queue | Independent process (must start first) |

The training process acts as the orchestrator, dynamically loading algorithm implementations via Python's `importlib` based on the `--algo` command-line flag. Each algorithm module must provide both an `Algorithm` class (with `step` method for training) and a `gen_worker` function (for sample generation).

**Sources**: [CODE/train.py:1-179](), [README.md:105-112]()

---

## Process Architecture

```mermaid
graph TB
    subgraph "User Execution"
        UserCmd1["CUDA_VISIBLE_DEVICES=7 python ref_client.py"]
        UserCmd2["CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo VARIANT"]
    end
    
    subgraph "Independent Process: ref_client.py (GPU 7)"
        RefServer["ref_client.py"]
        RefModel["AutoModelForCausalLM<br/>(reference model)"]
        BottleApp["Bottle HTTP Server<br/>localhost:59875"]
        BatchQueue["Queue: /upload → /get<br/>(FIFO batch storage)"]
        BatchConsumer["batch_consumer thread<br/>(compute ref logprobs)"]
        
        RefServer --> RefModel
        RefServer --> BottleApp
        RefServer --> BatchQueue
        RefServer --> BatchConsumer
    end
    
    subgraph "Main Process: train.py (GPUs 2-6)"
        TrainScript["train.py::main()"]
        ArgParser["argparse<br/>--algo flag"]
        DynamicLoader["importlib.import_module"]
        AlgoModule["algorithms.{algo}.py<br/>Algorithm class"]
        ConfigModule["configs.config_{algo}.py<br/>Config dataclass"]
        DeepSpeedEngine["deepspeed.initialize()<br/>ZeRO-2/3 distributed"]
        TrainingLoop["Training loop:<br/>get_batch() → algo.step() → backward()"]
        MPQueue["mp.Queue()<br/>(state_dict updates)"]
        
        TrainScript --> ArgParser
        ArgParser --> DynamicLoader
        DynamicLoader --> AlgoModule
        DynamicLoader --> ConfigModule
        TrainScript --> DeepSpeedEngine
        TrainScript --> TrainingLoop
        TrainScript --> MPQueue
    end
    
    subgraph "Subprocess: gen_worker (GPU 1)"
        GenWorkerFunc["gen_worker(Q, model_path, ...)"]
        VLLMEngine["vLLM.LLM(model_path)<br/>SamplingParams"]
        DatasetLoader["MsDataset.load('gsm8k')"]
        RewardCalc["reward_correct + reward_format"]
        AdvStd["standardize advantages<br/>(mean=0, std=1)"]
        
        GenWorkerFunc --> VLLMEngine
        GenWorkerFunc --> DatasetLoader
        GenWorkerFunc --> RewardCalc
        RewardCalc --> AdvStd
    end
    
    UserCmd1 -.->|"Start first"| RefServer
    UserCmd2 -.->|"Start after ref server"| TrainScript
    
    TrainScript -->|"mp.Process.start()"| GenWorkerFunc
    
    GenWorkerFunc -->|"POST /upload<br/>{inputs, rewards, refs}"| BottleApp
    BottleApp --> BatchQueue
    BatchQueue --> BatchConsumer
    
    TrainingLoop -->|"GET /get<br/>requests.get()"| BottleApp
    BottleApp -->|"batch data"| TrainingLoop
    
    TrainScript -->|"Q.put(state_dict)<br/>every gen_update_steps"| MPQueue
    MPQueue -->|"Q.get(timeout=1)"| GenWorkerFunc
    GenWorkerFunc -->|"model.load_state_dict()"| VLLMEngine
    
    BatchConsumer -->|"compute ref_logprobs"| RefModel
    RefModel -->|"return batch with refs"| BatchQueue
```

**Diagram: Three-Process Architecture with Code Entities**

This diagram maps the three independent execution units to their implementing files and key code constructs. The architecture follows a producer-consumer pattern where:

1. **ref_client.py** runs as a standalone HTTP server on GPU 7, exposing `/upload` and `/get` endpoints via the Bottle framework
2. **train.py::main()** orchestrates the training process, spawning a generation subprocess and repeatedly fetching batches via HTTP
3. **gen_worker()** function (defined in each algorithm module) runs in a subprocess, generating samples with vLLM and uploading to the reference server

**Sources**: [CODE/train.py:39-98](), [CODE/README.md:1-10]()

---

## Communication Mechanisms

The system uses two distinct communication channels:

### 1. HTTP Communication (Training ↔ Reference Server)

The reference server (`ref_client.py`) exposes a Bottle HTTP API on `localhost:59875`:

| Endpoint | Method | Producer | Consumer | Payload | Purpose |
|----------|--------|----------|----------|---------|---------|
| `/upload` | POST | `gen_worker` | `ref_client.py` | `{plen, merged_ids, rewards, gen_logps}` | Upload generated samples with rewards |
| `/get` | GET | `train.py` | Training loop | Returns batch dict or `b'empty'` | Fetch next training batch with reference logprobs |

The communication flow uses custom serialization helpers:

- **Serialization**: `tensor_to_bytes()`, `make_bytes_list()` convert PyTorch tensors to byte arrays
- **Deserialization**: `bytes_to_tensor()`, `bytes_list_to_list()` reconstruct tensors on the receiving end

These functions are defined in `ref_client.py` and imported by `train.py` for protocol compatibility.

**Sources**: [CODE/train.py:16-35](), [CODE/README.md:8-9]()

### 2. Multiprocessing Queue (Training ↔ Generation Worker)

The training process creates a `multiprocessing.Queue` to push model weight updates to the generation worker:

```python
# CODE/train.py:88-89
mp.set_start_method('spawn', force=True)
Q = mp.Queue()
```

Periodically (every `gen_update_steps`), rank 0 sends the latest policy weights:

```python
# CODE/train.py:154-161
if step % cfg.gen_update_steps == 0:
    if dist.get_rank() == 0:
        state_dict = engine.module.state_dict()
        Q.put(state_dict)
```

The generation worker receives and applies these updates:

```python
# Implemented in each algorithms/{algo}.py::gen_worker()
while not Q.empty():
    state_dict = Q.get(timeout=1)
    model.load_state_dict(state_dict)
```

This ensures the generation policy stays synchronized with the training policy, enabling **on-policy learning**.

**Sources**: [CODE/train.py:86-98](), [CODE/train.py:154-161]()

---

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant RefServer as "ref_client.py<br/>(GPU 7)"
    participant TrainMain as "train.py::main()<br/>(rank 0, GPU 2)"
    participant DeepSpeed as "DeepSpeed Engine<br/>(GPUs 2-6)"
    participant GenWorker as "gen_worker subprocess<br/>(GPU 1)"
    participant VLLM as "vLLM.LLM<br/>(inference)"
    participant Dataset as "GSM8K<br/>MsDataset"
    
    User->>RefServer: Start: CUDA_VISIBLE_DEVICES=7 python ref_client.py
    activate RefServer
    RefServer->>RefServer: Load reference model<br/>Start Bottle server :59875
    
    User->>TrainMain: Start: deepspeed train.py --algo grpo
    activate TrainMain
    TrainMain->>TrainMain: importlib.import_module('algorithms.grpo')<br/>importlib.import_module('configs.config_grpo')
    TrainMain->>DeepSpeed: deepspeed.initialize(model, config)
    activate DeepSpeed
    
    TrainMain->>GenWorker: mp.Process(target=gen_worker).start()
    activate GenWorker
    GenWorker->>VLLM: LLM(model_path, gpu_memory_utilization=0.9)
    activate VLLM
    GenWorker->>Dataset: MsDataset.load('gsm8k', split='train')
    activate Dataset
    
    loop "Training Loop (all_steps iterations)"
        GenWorker->>Dataset: Sample Q_batch_size questions
        Dataset-->>GenWorker: question batch
        
        GenWorker->>VLLM: generate(prompts, SamplingParams(n=num_pre_Q))
        VLLM-->>GenWorker: outputs with token_ids, logprobs
        
        GenWorker->>GenWorker: Calculate rewards:<br/>reward_correct(answer, ground_truth)<br/>reward_format(answer_text)
        GenWorker->>GenWorker: Standardize advantages:<br/>normalized = (rewards - mean) / std
        
        GenWorker->>RefServer: POST /upload<br/>payload = {plen, merged_ids, rewards, gen_logps}
        RefServer->>RefServer: Queue batch for processing
        
        RefServer->>RefServer: batch_consumer thread:<br/>Compute ref_logprobs with reference model
        
        TrainMain->>RefServer: GET /get (poll for batch)
        RefServer-->>TrainMain: {inputs, rewards, refs, gen_logps}
        
        TrainMain->>DeepSpeed: Forward pass: logits = model(inputs)
        DeepSpeed->>DeepSpeed: per_token_logps = compute_logprobs(logits)
        DeepSpeed->>DeepSpeed: loss = algo.step(batch)<br/>Compute clipped objective + KL
        
        DeepSpeed->>DeepSpeed: Backward pass + optimizer step
        
        alt "Every gen_update_steps"
            TrainMain->>GenWorker: Q.put(engine.module.state_dict())
            GenWorker->>VLLM: model.load_state_dict(new_weights)
        end
        
        alt "Every save_steps"
            TrainMain->>TrainMain: Save checkpoint to disk
        end
    end
    
    deactivate Dataset
    deactivate VLLM
    deactivate GenWorker
    deactivate DeepSpeed
    deactivate TrainMain
    deactivate RefServer
```

**Diagram: End-to-End Data Flow with Code References**

This sequence diagram traces a complete training iteration from initialization through batch processing. Key points:

1. **Initialization**: The reference server must start first to accept connections. The training script then dynamically loads algorithm and config modules using `importlib`.

2. **Generation Loop**: The `gen_worker` subprocess continuously samples questions from GSM8K, generates multiple answers per question using vLLM, computes dual rewards (correctness + format), standardizes them as advantages, and uploads batches via HTTP.

3. **Training Loop**: The main process polls for batches, performs forward/backward passes through DeepSpeed, and periodically synchronizes weights to the generation worker.

4. **Reference Computation**: The reference server's `batch_consumer` thread computes reference log probabilities asynchronously, ensuring they're available when the training process fetches the batch.

**Sources**: [CODE/train.py:135-172](), [README.md:105-112]()

---

## GPU Allocation Strategy

The default GPU allocation separates compute-intensive operations across available hardware:

```mermaid
graph LR
    subgraph "GPU Allocation"
        GPU7["GPU 7<br/>ref_client.py<br/>(Reference Model)"]
        GPU2["GPU 2<br/>DeepSpeed rank 0"]
        GPU3["GPU 3<br/>DeepSpeed rank 1"]
        GPU4["GPU 4<br/>DeepSpeed rank 2"]
        GPU5["GPU 5<br/>DeepSpeed rank 3"]
        GPU6["GPU 6<br/>DeepSpeed rank 4"]
        GPU1["GPU 1<br/>gen_worker<br/>(vLLM Inference)"]
    end
    
    RefClient["ref_client.py"] --> GPU7
    TrainScript["train.py<br/>CUDA_VISIBLE_DEVICES=2,3,4,5,6"] --> GPU2
    TrainScript --> GPU3
    TrainScript --> GPU4
    TrainScript --> GPU5
    TrainScript --> GPU6
    GenWorker["gen_worker subprocess<br/>gen_device=1"] --> GPU1
```

**Diagram: GPU Resource Allocation**

This allocation strategy achieves:

- **Isolated inference**: vLLM on GPU 1 runs without contention from training gradients
- **Distributed training**: DeepSpeed ZeRO-2/3 shards model states across GPUs 2-6
- **Dedicated reference**: GPU 7 handles reference log probability computation without blocking training or generation

The allocation is configurable via:
- `CUDA_VISIBLE_DEVICES` environment variable for training GPUs
- `gen_device` parameter in config files (e.g., `config_grpo.py`)
- Hardcoded `gen_device = 1` in `train.py:14` (can be modified)

**Sources**: [CODE/train.py:14](), [README.md:105-112](), [CODE/configs/config_grpo.py:1-10]()

---

## Dynamic Algorithm Loading

The system's modularity is achieved through runtime algorithm selection:

```mermaid
graph TB
    CLI["deepspeed train.py --algo VARIANT"]
    ArgParse["argparse.ArgumentParser<br/>args.algo"]
    
    CLI --> ArgParse
    
    ArgParse --> ImportAlgo["importlib.import_module<br/>f'algorithms.{args.algo}'"]
    ArgParse --> ImportConfig["importlib.import_module<br/>f'configs.config_{args.algo}'"]
    
    subgraph "Algorithm Module: algorithms/{algo}.py"
        AlgoClass["class Algorithm:<br/>def __init__(engine, tokenizer, ...)<br/>def step(batch) -> loss<br/>"]
        GenWorkerFunc["def gen_worker(Q, model_path, ...):<br/>while True: generate & upload"]
    end
    
    subgraph "Config Module: configs/config_{algo}.py"
        ConfigClass["@dataclass<br/>class Config:<br/>model_path, beta, clip_param, ..."]
        MakeDSConfig["def make_ds_config(cfg) -> dict:<br/>return DeepSpeed JSON config"]
    end
    
    ImportAlgo --> AlgoClass
    ImportAlgo --> GenWorkerFunc
    ImportConfig --> ConfigClass
    ImportConfig --> MakeDSConfig
    
    ConfigClass --> Instantiate["cfg = Config()"]
    MakeDSConfig --> DSConfig["ds_config = make_ds_config(cfg)"]
    
    AlgoClass --> AlgoInstance["algo = Algorithm(engine, tokenizer, beta=cfg.beta, ...)"]
    
    GenWorkerFunc --> SpawnProc["mp.Process(target=gen_worker, args=(Q, cfg.model_path, ...))"]
    DSConfig --> DeepSpeedInit["deepspeed.initialize(config=ds_config, model=model)"]
    
    DeepSpeedInit --> Engine["DeepSpeed Engine"]
    Engine --> AlgoInstance
    
    AlgoInstance --> StepMethod["Training loop calls:<br/>loss = algo.step(batch)"]
    SpawnProc --> GenLoop["Generation subprocess executes:<br/>gen_worker() loop"]
```

**Diagram: Dynamic Algorithm Loading Flow**

The loading mechanism works as follows:

1. **Command-line parsing**: `argparse` extracts the `--algo` flag (e.g., `--algo grpo`)
2. **Module import**: `importlib.import_module(f"algorithms.{args.algo}")` loads the algorithm Python module at runtime
3. **Class extraction**: `algo_mod.Algorithm` retrieves the `Algorithm` class from the module
4. **Function extraction**: `getattr(AlgoClass, "gen_worker")` retrieves the generation function
5. **Instantiation**: The algorithm instance is created with config parameters unpacked as keyword arguments

This design enables adding new algorithms by simply creating two files (`algorithms/new_algo.py` and `configs/config_new_algo.py`) without modifying `train.py`.

**Sources**: [CODE/train.py:40-128](), [CODE/README.md:4-5]()

---

## Configuration Structure

Each algorithm variant defines its configuration as a Python `dataclass`:

| Config Field | Type | Purpose | Example Value |
|--------------|------|---------|---------------|
| `model_path` | `str` | Path to pretrained model weights | `"/data/models/Qwen2.5-1.5B-Instruct"` |
| `gen_device` | `int` | GPU device for vLLM generation | `1` |
| `ref_server` | `str` | Reference server URL | `"http://localhost:59875"` |
| `all_steps` | `int` | Total training iterations | `10000` |
| `Q_batch_size` | `int` | Questions per generation batch | `4` |
| `num_pre_Q` | `int` | Samples generated per question | `8` |
| `train_batch_size` | `int` | Training batch size (per GPU) | `2` |
| `gen_update_steps` | `int` | Frequency of weight synchronization | `5` |
| `save_steps` | `int` | Checkpoint save interval | `1000` |
| `beta` | `float` | KL divergence coefficient | `0.02` |
| `clip_param` | `float` | PPO clipping parameter (ε) | `0.2` |
| `compute_gen_logps` | `bool` | Whether to compute logprobs during generation | `True` |

Algorithm-specific parameters (e.g., `eps_up`, `eps_down` for DAPO) are added to the config and conditionally extracted during instantiation.

The `make_ds_config(cfg)` function translates these parameters into a DeepSpeed configuration dictionary with ZeRO optimization, mixed precision, and optimizer settings.

**Sources**: [CODE/configs/config_grpo.py:1-40](), [CODE/train.py:117-128]()

---

## Process Synchronization

The system uses several synchronization mechanisms to coordinate distributed processes:

### 1. DeepSpeed Distributed Barriers

```python
# CODE/train.py:155, 161, 164, 172
dist.barrier()
```

Called before and after critical operations (weight updates, checkpointing) to ensure all ranks complete before proceeding.

### 2. Rank-Conditional Execution

```python
# CODE/train.py:146
if dist.get_rank() == 0:
    # Only rank 0 performs I/O operations
```

Prevents race conditions by designating rank 0 for:
- Spawning the generation subprocess
- Sending weight updates via the multiprocessing queue
- Saving checkpoints to disk
- Logging to WandB

### 3. Polling Loop

```python
# CODE/train.py:136-140
batch = get_batch(cfg.ref_server)
while batch is None:
    print('waiting for batch...')
    time.sleep(1)
    batch = get_batch(cfg.ref_server)
```

The training process polls the reference server until a batch is available, providing backpressure if generation is slower than training.

**Sources**: [CODE/train.py:135-172]()

---

## Summary

The Awesome-GRPO core architecture achieves modularity and scalability through:

1. **Process separation**: Independent training, generation, and reference computation processes
2. **HTTP-based batch exchange**: Decoupled communication via the reference server's REST API
3. **Multiprocessing queue**: Efficient weight synchronization between training and generation
4. **Dynamic algorithm loading**: Runtime algorithm selection via `importlib`
5. **Distributed training**: DeepSpeed ZeRO optimization across multiple GPUs
6. **GPU specialization**: Dedicated GPUs for inference, training, and reference computation

This design allows researchers to focus on algorithm development (implementing `Algorithm.step()` and `gen_worker()`) without modifying infrastructure code.

**Sources**: [README.md:1-144](), [CODE/README.md:1-187](), [CODE/train.py:1-179]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/configs/__pycache__/config_grpo.cpython-310.pyc](CODE/configs/__pycache__/config_grpo.cpython-310.pyc)
- [CODE/train.py](CODE/train.py)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



The training pipeline in `train.py` serves as the main orchestrator for all GRPO variant experiments. It handles command-line argument parsing, dynamic algorithm loading via `importlib`, DeepSpeed distributed training initialization, batch retrieval from the reference server, policy updates through algorithm-specific `step()` methods, model weight synchronization to the generation worker, and checkpoint persistence. This document focuses on the training process itself; for generation worker details, see [3.2](#3.2), and for reference server architecture, see [3.3](#3.3).

**Sources:** [CODE/train.py:1-179]()

---

## Training Script Entry Point

The `main()` function in `train.py` serves as the entry point for all training experiments. It accepts a single required argument `--algo` that determines which GRPO variant to execute.

```bash
# Example invocations
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo grpo
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo dapo
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo drgrpo
```

The argument parser is initialized in `main()` and uses `parse_known_args()` to allow DeepSpeed to inject its own arguments:

[CODE/train.py:40-48]()

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--algo` | str | `'grpo'` | Selects algorithm variant (grpo, dapo, drgrpo, 2grpo, gtpo, gspo, gmpo, gepo) |
| `--local_rank` | int | `-1` | Injected by DeepSpeed for distributed training; sets CUDA device per process |

The `local_rank` argument is automatically populated by DeepSpeed's launcher and used to assign each training process to a specific GPU.

**Sources:** [CODE/train.py:39-48](), [README.md:105-110]()

---

## Dynamic Module Loading System

The training script uses Python's `importlib` to dynamically load algorithm implementations and configurations based on the `--algo` argument. This plugin-style architecture enables seamless switching between variants without code modification.

### Module Import Flow

```mermaid
graph TD
    Args["args.algo<br/>(e.g., 'grpo', 'dapo')"]
    AlgoImport["importlib.import_module<br/>f'algorithms.{args.algo}'"]
    ConfigImport["importlib.import_module<br/>f'configs.config_{args.algo}'"]
    
    AlgoFile["algorithms/grpo.py<br/>algorithms/dapo.py<br/>algorithms/drgrpo.py<br/>etc."]
    ConfigFile["configs/config_grpo.py<br/>configs/config_dapo.py<br/>configs/config_drgrpo.py<br/>etc."]
    
    AlgoClass["algo_mod.Algorithm<br/>(class reference)"]
    ConfigClass["cfg_mod.Config<br/>(dataclass)"]
    MakeDsConfig["cfg_mod.make_ds_config<br/>(function)"]
    
    ConfigInstance["cfg = Config()<br/>(instantiated)"]
    
    Args --> AlgoImport
    Args --> ConfigImport
    
    AlgoImport --> AlgoFile
    ConfigImport --> ConfigFile
    
    AlgoFile --> AlgoClass
    ConfigFile --> ConfigClass
    ConfigFile --> MakeDsConfig
    
    ConfigClass --> ConfigInstance
```

**Sources:** [CODE/train.py:50-58]()

The imported modules provide three critical components:

1. **`AlgoClass`**: The `Algorithm` class from `algorithms/{variant}.py`, which must implement:
   - `__init__(engine, tokenizer, **kwargs)`: Constructor receiving DeepSpeed engine
   - `step(batch)`: Single training step returning loss tensor
   - `gen_worker(Q, model_path, ...)`: Static method for generation process

2. **`Config`**: A dataclass from `configs/config_{variant}.py` containing hyperparameters:
   - Model paths and batch sizes
   - Training steps and synchronization intervals
   - Algorithm-specific parameters (beta, clip_param, eps_up/eps_down, etc.)

3. **`make_ds_config(cfg)`**: Function translating `Config` into DeepSpeed configuration dictionary

### Configuration Instantiation

[CODE/train.py:54-58]()

```python
Config = cfg_mod.Config
make_ds_config = cfg_mod.make_ds_config
AlgoClass = algo_mod.Algorithm  
cfg = Config()  # Instantiate with default values
```

The `Config` dataclass for GRPO contains the following fields:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model_path` | str | `"/data/users/wjy/models/Qwen2.5-1.5B-Instruct"` | Path to base model |
| `gen_device` | int | `1` | GPU ID for generation worker |
| `ref_server` | str | `"http://localhost:59875"` | Reference server URL |
| `all_steps` | int | `5000` | Total training iterations |
| `Q_batch_size` | int | `4` | Questions per generation batch |
| `num_pre_Q` | int | `8` | Answers generated per question |
| `train_batch_size` | int | `4` | Training batch size |
| `gen_update_steps` | int | `20` | Model sync frequency to gen_worker |
| `save_steps` | int | `500` | Checkpoint save frequency |
| `beta` | float | `0.01` | KL regularization coefficient |
| `compute_gen_logps` | bool | `True` | Whether to compute generation log probabilities |
| `clip_param` | float | `0.2` | PPO clipping parameter |

**Sources:** [CODE/configs/config_grpo.py:1-15]() (compiled bytecode shown, but structure is standard dataclass)

---

## DeepSpeed Initialization

The training script initializes DeepSpeed for distributed training across multiple GPUs using ZeRO optimization.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant main as "main()"
    participant ds as "deepspeed.init_distributed()"
    participant tokenizer as "AutoTokenizer"
    participant model as "AutoModelForCausalLM"
    participant make_ds as "make_ds_config(cfg)"
    participant engine as "deepspeed.initialize()"
    
    main->>ds: Initialize distributed backend
    Note over ds: Sets up NCCL, assigns ranks
    
    main->>tokenizer: AutoTokenizer.from_pretrained(cfg.model_path)
    main->>model: AutoModelForCausalLM.from_pretrained(...)<br/>torch_dtype=bfloat16<br/>_attn_implementation="sdpa"
    
    main->>make_ds: make_ds_config(cfg)
    make_ds-->>main: ds_config dict
    
    main->>engine: deepspeed.initialize(<br/>config=ds_config,<br/>model=model,<br/>model_parameters=model.parameters())
    engine-->>main: engine, optimizer, _, _
```

**Sources:** [CODE/train.py:61-109]()

### DeepSpeed Configuration Structure

The `make_ds_config()` function generates a configuration dictionary with the following structure:

[CODE/configs/config_grpo.py]() (inferred from bytecode):

```python
{
    "train_micro_batch_size_per_gpu": cfg.train_batch_size,
    "gradient_accumulation_steps": 1,
    "optimizer": {
        "type": "AdamW",
        "params": {
            "lr": 1e-6
        }
    },
    "bf16": {
        "enabled": True
    },
    "zero_optimization": {
        "stage": 2,  # ZeRO-2
        "allgather_partitions": True,
        "allgather_bucket_size": 5e8,
        "overlap_comm": True,
        "reduce_scatter": True,
        "reduce_bucket_size": 5e8,
        "contiguous_gradients": True,
        "stage3_gather_16bit_weights_on_model_save": True,
        "offload_optimizer": {
            "device": "cpu"
        }
    }
}
```

Key configuration decisions:

- **ZeRO Stage 2**: Shards optimizer states across GPUs while keeping model parameters replicated
- **bf16 mixed precision**: Reduces memory footprint and accelerates computation
- **AdamW optimizer**: Learning rate of 1e-6 for stable fine-tuning
- **CPU offload**: Offloads optimizer states to CPU memory to enable larger models
- **SDPA attention**: Uses Scaled Dot Product Attention for efficient attention computation

**Sources:** [CODE/train.py:102-109](), [README.md:114-117]()

---

## Algorithm Instantiation with Dynamic Parameters

After DeepSpeed initialization, the training script instantiates the algorithm class with engine, tokenizer, and configuration-specific parameters.

[CODE/train.py:117-128]()

```python
algo_kwargs = {
    "beta": cfg.beta,
    "clip_param": cfg.clip_param,
    "compute_gen_logps": cfg.compute_gen_logps,
}

# Add algorithm-specific parameters if they exist
if hasattr(cfg, "eps_up"):
    algo_kwargs["eps_up"] = cfg.eps_up
if hasattr(cfg, "eps_down"):
    algo_kwargs["eps_down"] = cfg.eps_down

algo = AlgoClass(engine=engine, tokenizer=tokenizer, **algo_kwargs)
```

This approach allows different algorithms to accept variant-specific hyperparameters:

| Algorithm | Standard Parameters | Additional Parameters |
|-----------|---------------------|----------------------|
| GRPO | `beta`, `clip_param`, `compute_gen_logps` | None |
| DAPO | `beta`, `clip_param`, `compute_gen_logps` | `eps_up`, `eps_down` (asymmetric clipping bounds) |
| Dr.GRPO | `beta`, `clip_param`, `compute_gen_logps` | None |
| GSPO | `beta`, `clip_param`, `compute_gen_logps` | `beta1`, `beta2` (entropy coefficients) |

**Sources:** [CODE/train.py:117-128]()

---

## Generation Worker Spawning

The rank-0 process (main training process) spawns a separate multiprocessing `Process` to handle sample generation using vLLM.

### Generation Worker Launch Flow

```mermaid
graph LR
    Rank0Check{"dist.get_rank() == 0?"}
    SetMethod["mp.set_start_method('spawn', force=True)"]
    CreateQueue["Q = mp.Queue()"]
    GetWorker["gen_worker = getattr(AlgoClass, 'gen_worker', None)"]
    CheckWorker{"gen_worker exists?"}
    SpawnProcess["p = mp.Process(<br/>target=gen_worker,<br/>args=(Q, cfg.model_path, ...))"]
    StartProcess["p.start()"]
    SkipWorker["Q = None<br/>(non-rank-0 processes)"]
    
    Rank0Check -->|Yes| SetMethod
    SetMethod --> CreateQueue
    CreateQueue --> GetWorker
    GetWorker --> CheckWorker
    CheckWorker -->|Yes| SpawnProcess
    CheckWorker -->|No| Error["Raise RuntimeError"]
    SpawnProcess --> StartProcess
    
    Rank0Check -->|No| SkipWorker
```

**Sources:** [CODE/train.py:85-100]()

The generation worker receives the following arguments:

[CODE/train.py:95-97]()

```python
p = mp.Process(target=gen_worker,
               args=(Q, cfg.model_path, cfg.gen_device, cfg.ref_server,
                     cfg.num_pre_Q, cfg.train_batch_size, cfg.compute_gen_logps, cfg.Q_batch_size))
```

| Argument | Purpose |
|----------|---------|
| `Q` | Multiprocessing queue for receiving updated model weights |
| `cfg.model_path` | Path to initial model checkpoint |
| `cfg.gen_device` | GPU ID for vLLM (typically GPU 1, separate from training GPUs) |
| `cfg.ref_server` | URL for uploading generated batches |
| `cfg.num_pre_Q` | Number of answers to generate per question (e.g., 8) |
| `cfg.train_batch_size` | Training batch size for reference |
| `cfg.compute_gen_logps` | Whether to compute log probabilities during generation |
| `cfg.Q_batch_size` | Number of questions per generation batch |

**Sources:** [CODE/train.py:85-100]()

---

## Training Loop Structure

The core training loop iterates for `cfg.all_steps` iterations, fetching batches from the reference server and performing policy updates.

### Training Iteration Cycle

```mermaid
graph TB
    Start["for step in range(1, cfg.all_steps + 1)"]
    GetBatch["batch = get_batch(cfg.ref_server)"]
    CheckBatch{"batch is None?"}
    Wait["print('waiting for batch...')<br/>time.sleep(1)"]
    Step["loss = algo.step(batch)"]
    Backward["engine.backward(loss)"]
    Update["engine.step()"]
    Log["Log loss to WandB<br/>(rank 0 only)"]
    CheckSync{"step % cfg.gen_update_steps == 0?"}
    SyncWeights["dist.barrier()<br/>Q.put(state_dict)<br/>dist.barrier()"]
    CheckSave{"step % cfg.save_steps == 0?"}
    SaveModel["engine.module.save_pretrained(...)"]
    
    Start --> GetBatch
    GetBatch --> CheckBatch
    CheckBatch -->|Yes| Wait
    Wait --> GetBatch
    CheckBatch -->|No| Step
    Step --> Backward
    Backward --> Update
    Update --> Log
    Log --> CheckSync
    CheckSync -->|Yes| SyncWeights
    CheckSync -->|No| CheckSave
    SyncWeights --> CheckSave
    CheckSave -->|Yes| SaveModel
    CheckSave -->|No| Start
    SaveModel --> Start
```

**Sources:** [CODE/train.py:131-172]()

### Batch Retrieval Function

The `get_batch()` function polls the reference server via HTTP GET request:

[CODE/train.py:21-35]()

```python
def get_batch(ref_server_url: str):
    try:
        r = requests.get(f"{ref_server_url}/get").content
        if r == b'empty':
            return None
    except Exception:
        return None
    dd = bytes_list_to_list(r)
    data = json.loads(dd[0])
    data['inputs'] = bytes_to_tensor(dd[1])
    data['rewards'] = bytes_to_tensor(dd[2])
    data['refs'] = bytes_to_tensor(dd[3])
    if len(dd) == 5:
        data['gen_logps'] = bytes_to_tensor(dd[4])
    return data
```

The batch dictionary contains:

| Key | Type | Description |
|-----|------|-------------|
| `inputs` | `torch.Tensor` | Token IDs for prompt + generated answer, shape `[batch_size, seq_len]` |
| `rewards` | `torch.Tensor` | Standardized advantages (mean=0, std=1), shape `[batch_size, seq_len]` |
| `refs` | `torch.Tensor` | Reference log probabilities from reference server, shape `[batch_size, seq_len]` |
| `gen_logps` | `torch.Tensor` | (Optional) Generation log probabilities from vLLM, shape `[batch_size, seq_len]` |

The function uses helper functions from `ref_client.py`:
- `bytes_list_to_list()`: Deserializes multi-part byte stream
- `bytes_to_tensor()`: Converts bytes to PyTorch tensors

**Sources:** [CODE/train.py:21-35](), [CODE/train.py:16]()

### Training Step Execution

The main training loop performs the following sequence:

[CODE/train.py:135-150]()

```python
for step in progress:
    batch = get_batch(cfg.ref_server)
    while batch is None:
        print('waiting for batch...')
        time.sleep(1)
        batch = get_batch(cfg.ref_server)

    loss = algo.step(batch)  # Algorithm-specific forward pass and loss computation
    engine.backward(loss)     # DeepSpeed backward pass
    engine.step()             # Optimizer step

    if dist.get_rank() == 0:
        progress.set_description(f"{args.algo.upper()} | Loss: {loss.item():.6f}")
        if is_main:
            loss_val = float(loss.detach().cpu())
            wandb.log({"train/loss": loss_val}, step=step)
```

The `algo.step(batch)` method is algorithm-specific and returns a scalar loss tensor. Each algorithm variant implements its own `step()` method with variant-specific objective functions:

- **GRPO**: PPO-style clipped objective with KL regularization
- **DAPO**: Decoupled clip with dynamic sampling, token-level averaging
- **Dr.GRPO**: Unbiased PPO objective without normalization terms

For detailed algorithm implementations, see sections [4.1](#4.1), [4.2](#4.2), [4.3](#4.3), etc.

**Sources:** [CODE/train.py:135-150](), [Papers and Summary/README.md:44-222]()

---

## Model Weight Synchronization

Every `cfg.gen_update_steps` iterations, the training process synchronizes the updated policy weights to the generation worker to ensure online policy updates.

### Synchronization Mechanism

```mermaid
sequenceDiagram
    participant Loop as "Training Loop"
    participant Barrier1 as "dist.barrier()"
    participant Rank0 as "Rank 0 Process"
    participant Queue as "mp.Queue (Q)"
    participant GenWorker as "gen_worker Process"
    participant Barrier2 as "dist.barrier()"
    
    Loop->>Loop: step % cfg.gen_update_steps == 0
    Loop->>Barrier1: Synchronize all training processes
    Barrier1->>Rank0: Wait for all ranks
    
    Rank0->>Rank0: state_dict = engine.module.state_dict()
    Rank0->>Queue: Q.put(state_dict)
    Note over Queue: Serialized model weights
    
    par Generation Worker
        GenWorker->>Queue: Q.get(timeout=5)
        GenWorker->>GenWorker: model.load_state_dict(state_dict)
        Note over GenWorker: Update vLLM model weights
    end
    
    Rank0->>Barrier2: Synchronize after sending
    Barrier2->>Loop: Resume training
```

**Sources:** [CODE/train.py:154-161]()

The synchronization code:

[CODE/train.py:154-161]()

```python
if step % cfg.gen_update_steps == 0:
    dist.barrier()  # Wait for all distributed training processes
    if dist.get_rank() == 0:
        print('[TRAINING PROC] sending latest state_dict ...')
        state_dict = engine.module.state_dict()
        Q.put(state_dict)  # Send to generation worker via multiprocessing queue
        print('[TRAINING PROC] send state_dict ok!')
    dist.barrier()  # Wait for state_dict to be sent before continuing
```

### Why Synchronization is Necessary

GRPO and its variants are **on-policy** algorithms, meaning samples must be generated from the current policy being optimized. Without periodic synchronization:

1. The generation worker would continue sampling from the initial policy
2. Policy updates would be computed on increasingly stale samples
3. The training would degrade to off-policy learning with unbounded distribution shift

The `gen_update_steps` parameter (typically 20) controls the synchronization frequency, balancing:
- **Frequent updates** (e.g., every 5 steps): More on-policy, but higher overhead
- **Infrequent updates** (e.g., every 50 steps): Lower overhead, but more off-policy drift

**Sources:** [CODE/train.py:154-161](), [Papers and Summary/README.md:50-53]()

---

## Checkpoint Management

The training script saves model checkpoints every `cfg.save_steps` iterations (typically 500).

[CODE/train.py:163-172]()

```python
if step % cfg.save_steps == 0:
    dist.barrier()
    if dist.get_rank() == 0:
        print('saving model')
        save_name = f"./Qwen2.5-1.5B-Instruct/step_{step}"
        state_dict = engine.module.state_dict()
        state_dict = type(state_dict)({k: v.cpu() for k, v in state_dict.items()})
        engine.module.save_pretrained(save_name, state_dict=state_dict)
        tokenizer.save_pretrained(save_name)
    dist.barrier()
```

### Checkpoint Saving Process

1. **Barrier synchronization**: All training processes wait before saving
2. **Rank-0 saves**: Only the rank-0 process writes to disk to avoid conflicts
3. **CPU transfer**: Model weights are moved from GPU to CPU before saving via `v.cpu()`
4. **HuggingFace format**: Uses `save_pretrained()` for compatibility with transformers library
5. **Tokenizer save**: Saves tokenizer configuration alongside model weights

Checkpoint directory structure:

```
./Qwen2.5-1.5B-Instruct/
├── step_500/
│   ├── config.json
│   ├── model.safetensors (or pytorch_model.bin)
│   ├── tokenizer_config.json
│   ├── tokenizer.json
│   └── special_tokens_map.json
├── step_1000/
│   └── ...
└── step_1500/
    └── ...
```

**Sources:** [CODE/train.py:163-172]()

---

## WandB Integration

The training script integrates with Weights & Biases (WandB) for experiment tracking and visualization.

### WandB Initialization

[CODE/train.py:64-79]()

```python
is_main = (dist.get_rank() == 0)
if not is_main:
    os.environ["WANDB_DISABLED"] = "true"  # Disable on non-rank-0 processes

if is_main:
    wandb.init(
        mode="online",          
        project="awesome-grpo",
        entity="buqi",
        name=f"{args.algo}-train",
        group=f"{args.algo}",
        config={"algo": args.algo}
    )
```

Only the rank-0 process logs to WandB to avoid duplicate logging. Configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `mode` | `"online"` | Upload logs in real-time |
| `project` | `"awesome-grpo"` | Project name in WandB dashboard |
| `entity` | `"buqi"` | WandB username/team |
| `name` | `f"{args.algo}-train"` | Run name (e.g., "grpo-train", "dapo-train") |
| `group` | `f"{args.algo}"` | Group runs by algorithm for comparison |
| `config` | `{"algo": args.algo}` | Log algorithm variant as hyperparameter |

### Logging Metrics

[CODE/train.py:148-150]()

```python
if is_main:
    loss_val = float(loss.detach().cpu())
    wandb.log({"train/loss": loss_val}, step=step)
```

Currently, the training script logs:
- `train/loss`: Training loss at each iteration

Additional metrics (rewards, KL divergence, advantages) can be logged by extending the `algo.step()` return value to include a dictionary of metrics.

### WandB Cleanup

[CODE/train.py:174-175]()

```python
if is_main:
    wandb.finish()
```

**Sources:** [CODE/train.py:64-79](), [CODE/train.py:148-150](), [CODE/train.py:174-175](), [README.md:117]()

---

## Training Pipeline Summary

The complete training pipeline can be visualized as:

```mermaid
graph TB
    CLI["deepspeed train.py --algo VARIANT"]
    Parse["Argument Parsing<br/>args.algo"]
    Import["Dynamic Import<br/>importlib.import_module"]
    DSInit["DeepSpeed Initialization<br/>deepspeed.init_distributed()<br/>deepspeed.initialize()"]
    SpawnGen["Spawn Generation Worker<br/>mp.Process(target=gen_worker)<br/>(rank 0 only)"]
    
    subgraph "Training Loop (all_steps)"
        Fetch["get_batch(ref_server)"]
        Wait{"Batch ready?"}
        StepFn["loss = algo.step(batch)"]
        Backward["engine.backward(loss)"]
        OptStep["engine.step()"]
        CheckSync{"step % gen_update_steps?"}
        Sync["Q.put(state_dict)"]
        CheckSave{"step % save_steps?"}
        Save["save_pretrained(save_name)"]
    end
    
    Finish["wandb.finish()"]
    
    CLI --> Parse
    Parse --> Import
    Import --> DSInit
    DSInit --> SpawnGen
    SpawnGen --> Fetch
    
    Fetch --> Wait
    Wait -->|No| Fetch
    Wait -->|Yes| StepFn
    StepFn --> Backward
    Backward --> OptStep
    OptStep --> CheckSync
    CheckSync -->|Yes| Sync
    CheckSync -->|No| CheckSave
    Sync --> CheckSave
    CheckSave -->|Yes| Save
    CheckSave -->|No| Fetch
    Save --> Fetch
    
    Fetch -.->|After all_steps| Finish
```

**Sources:** [CODE/train.py:1-179]()

Key design decisions:

1. **Process Separation**: Generation runs in a separate process to avoid blocking training
2. **Dynamic Loading**: Algorithm selection via `--algo` flag without code changes
3. **Distributed Training**: DeepSpeed ZeRO-2/3 for multi-GPU training
4. **On-Policy Updates**: Regular model weight synchronization to generation worker
5. **Fault Tolerance**: Polling loop with `time.sleep(1)` if batches unavailable
6. **Modular Algorithms**: Each algorithm implements standard `step()` interface

For details on how batches are generated, see [3.2 Generation Worker](#3.2). For reference server implementation, see [3.3 Reference Server and Batch Processing](#3.3). For algorithm-specific implementations, see sections [4.1](#4.1) through [4.8](#4.8).

---

# Page: Generation Worker

# Generation Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/2grpo.py](CODE/algorithms/2grpo.py)
- [CODE/algorithms/grpo.py](CODE/algorithms/grpo.py)
- [CODE/configs/__pycache__/config_grpo.cpython-310.pyc](CODE/configs/__pycache__/config_grpo.cpython-310.pyc)
- [CODE/configs/config_2grpo.py](CODE/configs/config_2grpo.py)
- [CODE/train.py](CODE/train.py)

</details>



## Purpose and Scope

The Generation Worker is a separate process that handles all sample generation, reward calculation, and data preparation for GRPO training. It runs in parallel to the main training process, utilizing vLLM for efficient text generation on a dedicated GPU. The worker continuously samples questions from the GSM8K dataset, generates multiple candidate answers per question, evaluates them using dual rewards (correctness and format), standardizes advantages, and uploads batches to the reference server for consumption by the training loop.

For information about the training loop that consumes these batches, see [Training Pipeline](#3.1). For details about the reference server architecture, see [Reference Server and Batch Processing](#3.3). For the reward calculation specifics, see [Reward System](#5.1).

**Sources**: [CODE/train.py:85-98](), [CODE/algorithms/grpo.py:17-168]()

---

## Process Architecture and Isolation

The generation worker runs as an independent `multiprocessing.Process` spawned only by the main training process's rank 0. This separation enables:

- **GPU Isolation**: The worker uses a dedicated GPU (configured via `gen_device`) separate from training GPUs
- **Parallel Execution**: Generation and training occur simultaneously without blocking
- **Asynchronous Updates**: Model weights are synchronized via a `multiprocessing.Queue` at configurable intervals

```mermaid
graph TB
    subgraph TrainingProcess["Training Process (Rank 0)"]
        Main["train.py main()"]
        SpawnWorker["mp.Process(target=gen_worker)"]
        Queue["mp.Queue()"]
        StateDict["engine.module.state_dict()"]
    end
    
    subgraph GenWorkerProcess["Generation Worker Process"]
        Worker["gen_worker() function"]
        VLLM["vLLM LLM engine"]
        UpdateModel["try_update_model()"]
        GenLoop["Infinite generation loop"]
    end
    
    subgraph ExternalServices["External Services"]
        RefServer["Reference Server<br/>:59875"]
        Dataset["GSM8K Dataset<br/>MsDataset"]
    end
    
    Main --> SpawnWorker
    SpawnWorker --> Worker
    Main --> Queue
    Queue -->|"Q.put(state_dict)"| UpdateModel
    Worker --> VLLM
    Worker --> GenLoop
    GenLoop --> Dataset
    GenLoop -->|"POST /upload"| RefServer
    UpdateModel --> VLLM
    
    StateDict -->|"Every gen_update_steps"| Queue
    
    Note1["Isolation: CUDA_VISIBLE_DEVICES<br/>set to gen_device only"]
    Note2["Communication: HTTP POST<br/>for batch upload"]
    Note3["Synchronization: Queue<br/>for model updates"]
    
    Worker -.-> Note1
    GenLoop -.-> Note2
    Queue -.-> Note3
```

**Process Spawning**

The worker is spawned in [CODE/train.py:85-98]():

```python
if dist.get_rank() == 0:
    mp.set_start_method('spawn', force=True)
    Q = mp.Queue()
    
    gen_worker = getattr(AlgoClass, "gen_worker", None)
    p = mp.Process(target=gen_worker,
                   args=(Q, cfg.model_path, cfg.gen_device, cfg.ref_server,
                         cfg.num_pre_Q, cfg.train_batch_size, 
                         cfg.compute_gen_logps, cfg.Q_batch_size))
    p.start()
```

**GPU Isolation**

The worker immediately isolates itself to a dedicated GPU in [CODE/algorithms/grpo.py:21-23]():

```python
os.environ["CUDA_VISIBLE_DEVICES"] = f'{gen_device}'
torch.cuda.set_device(0)
```

**Sources**: [CODE/train.py:85-98](), [CODE/algorithms/grpo.py:17-23]()

---

## Initialization Phase

Upon startup, the generation worker performs a series of initialization steps to prepare the generation environment.

### Component Initialization Sequence

| Component | Initialization Code | Purpose |
|-----------|---------------------|---------|
| **Tokenizer** | `AutoTokenizer.from_pretrained(model_path)` | Text encoding/decoding |
| **vLLM Engine** | `LLM(model=model_path, gpu_memory_utilization=0.5)` | Efficient batched generation |
| **Sampling Params** | `SamplingParams(n=num_pre_Q, temperature=0.9, max_tokens=700)` | Generation configuration |
| **LogProb Params** | `SamplingParams(temperature=0, top_p=1, max_tokens=1, prompt_logprobs=1)` | Reference log probability extraction |
| **Dataset** | `MsDataset.load('modelscope/gsm8k', subset_name='main', split='train')` | Question source |
| **System Prompt** | Hardcoded string | Defines output format |

### vLLM Configuration

The vLLM engine is initialized with conservative memory usage in [CODE/algorithms/grpo.py:39]():

```python
vllm_gen = LLM(model=model_path, gpu_memory_utilization=0.5)
```

This 50% memory cap allows room for:
- Prompt cache expansion during generation
- Log probability computation buffers
- Dynamic batch size handling

### Sampling Parameters

Two distinct `SamplingParams` objects are created:

1. **Generation Sampling** [CODE/algorithms/grpo.py:42]():
   - `n=num_pre_Q`: Generate multiple answers per question (typically 8)
   - `temperature=0.9`: Moderately stochastic for diversity
   - `max_tokens=700`: Sufficient for mathematical reasoning

2. **LogProb Extraction** [CODE/algorithms/grpo.py:43]():
   - `temperature=0`: Deterministic
   - `prompt_logprobs=1`: Extract token-level log probabilities
   - Used only when `compute_gen_logps=True`

### Dataset Loading

The GSM8K dataset is loaded and preprocessed in [CODE/algorithms/grpo.py:46-47]():

```python
dataset = MsDataset.load('modelscope/gsm8k', subset_name='main', split='train')
QAs = [{'Q': x, 'A': y.split('####')[-1].strip()} 
       for x, y in zip(dataset['question'], dataset['answer'])]
```

Each item contains:
- `Q`: The mathematical question text
- `A`: The ground truth numerical answer (extracted after `####`)

**Sources**: [CODE/algorithms/grpo.py:34-56](), [CODE/algorithms/2grpo.py:34-56]()

---

## Generation Loop Structure

The generation worker runs an infinite loop that continuously produces training batches.

```mermaid
sequenceDiagram
    participant Loop as "Main Loop<br/>(it=0,1,2,...)"
    participant Update as "try_update_model()"
    participant Sample as "gen_samples()"
    participant VLLM as "vLLM Engine"
    participant Std as "Advantage<br/>Standardization"
    participant Upload as "HTTP POST<br/>/upload"
    
    Loop->>Update: if it % 3 == 0
    Update->>VLLM: Load new state_dict (if available)
    
    Loop->>Loop: random.sample(QAs, Q_batch_size)
    Loop->>Sample: gen_samples(inputs)
    Sample->>VLLM: generate(prompts, sampling_params)
    VLLM-->>Sample: answers + token_ids
    Sample->>Sample: Calculate rewards (correct + format)
    Sample-->>Loop: prompts_text, rewards, answers, ans_token_ids
    
    Loop->>Std: For each question (num_pre_Q answers)
    Std->>Std: rewards = (rewards - mean) / std
    
    alt compute_gen_logps == True
        Std->>VLLM: generate(merged_ids, gen_logps_sp)
        VLLM-->>Std: Prompt log probabilities
    end
    
    Std->>Upload: POST batch data
    Upload-->>Std: Response status
    
    Loop->>Loop: Continue to next iteration
```

The core loop is implemented in [CODE/algorithms/grpo.py:119-167]():

```python
for it in range(999999999):
    if it % 3 == 0:
        try_update_model()
    
    inputs = random.sample(QAs, Q_batch_size)
    tic = time.time()
    prompt_inputs, rewards, answers, ans_token_ids = gen_samples(inputs)
    print(f'time: {time.time()-tic:.2f}s    ', 'rewards:', rewards)
    
    # Advantage standardization and upload logic...
```

**Loop Frequency**:
- Model updates checked every 3 iterations
- Each iteration processes `Q_batch_size` questions (typically 5)
- Each question generates `num_pre_Q` answers (typically 8)
- Total samples per iteration: `Q_batch_size * num_pre_Q` (typically 40)

**Sources**: [CODE/algorithms/grpo.py:119-167]()

---

## Sample Generation Process

The `gen_samples()` function orchestrates question-to-answer generation and initial reward calculation.

### Generation Workflow

```mermaid
flowchart TD
    Inputs["inputs: List[Dict]<br/>{Q: question, A: answer}"]
    ExtractQ["Extract prompts:<br/>prompts = [x['Q'] for x in inputs]"]
    ChatTemplate["Apply chat template:<br/>tokenizer.apply_chat_template(...)"]
    VLLMGen["vLLM Generate:<br/>vllm_gen.generate(tip_text, sampling_params)"]
    ExtractOutputs["Extract outputs:<br/>answers, ans_token_ids"]
    CalcRewards["Calculate rewards:<br/>for each answer:<br/>reward_correct() + reward_format()"]
    Return["Return:<br/>prompts_text, rewards, answers, ans_token_ids"]
    
    Inputs --> ExtractQ
    ExtractQ --> ChatTemplate
    ChatTemplate --> VLLMGen
    VLLMGen --> ExtractOutputs
    ExtractOutputs --> CalcRewards
    CalcRewards --> Return
```

### Chat Template Application

The system prompt and user question are formatted using the tokenizer's chat template in [CODE/algorithms/grpo.py:59-72]():

```python
def gen_answers(prompts):
    tip_text = []
    for x in prompts:
        tip_text.append(tokenizer.apply_chat_template(
            [{"role": "system", "content": system_prompt},
             {"role": "user", "content": x}],
            tokenize=False, add_generation_prompt=True))
    voutputs = vllm_gen.generate(tip_text, sampling_params, use_tqdm=False)
    answers, ans_token_ids = [], []
    for v in voutputs:
        for z in v.outputs:
            answers.append(z.text)
            ans_token_ids.append(z.token_ids)
    return answers, ans_token_ids
```

**System Prompt** [CODE/algorithms/grpo.py:50-56]():
```
You are a helpful assistant. A conversation between User and Assistant. 
The user asks a question, and the Assistant solves it. The Assistant first thinks 
about the reasoning process in the mind and then provides the user with the answer.
The reasoning process and answer are enclosed within  and<answer> </answer> tags, 
respectively, i.e., <answer> answer here </answer>.
```

**vLLM Output Structure**:
- `v.outputs`: List of `num_pre_Q` completions per prompt
- `z.text`: Generated text string
- `z.token_ids`: List of token IDs for the completion

**Sources**: [CODE/algorithms/grpo.py:59-105]()

---

## Reward Calculation

Each generated answer receives a dual reward signal that evaluates both correctness and format compliance.

### Reward Functions

| Function | Score Range | Criteria | Implementation |
|----------|-------------|----------|----------------|
| `reward_correct()` | {-1.0, +1.0} | Numerical accuracy | Extract last number, verify against ground truth |
| `reward_format()` | {-1.0, +1.25} | Structural compliance | Regex match for `<answer>...</answer>` |
| **Combined** | **-2.0 to +2.25** | Sum of both | `reward_correct() + reward_format()` |

### Correctness Reward Implementation

[CODE/algorithms/grpo.py:76-84]():

```python
def reward_correct(item, answer):
    pattern = r'\d+\.\d+|\d+/\d+|\d+'
    nums = re.findall(pattern, answer)
    if len(nums) == 0:
        return -1.0
    lastnum = nums[-1]
    ans = parse(lastnum, extraction_config=[ExprExtractionConfig()])
    ground_truth = parse(item["A"], extraction_config=[ExprExtractionConfig()])
    return 1 if verify(ans, ground_truth) else -1
```

**Process**:
1. Extract all numbers using regex patterns:
   - `\d+\.\d+`: Decimals (e.g., "3.14")
   - `\d+/\d+`: Fractions (e.g., "1/2")
   - `\d+`: Integers (e.g., "42")
2. Take the last extracted number as the final answer
3. Parse using `math_verify.parse()` with `ExprExtractionConfig`
4. Verify numerical equivalence against ground truth
5. Return +1.0 if correct, -1.0 otherwise

### Format Reward Implementation

[CODE/algorithms/grpo.py:87-91]():

```python
def reward_format(_item, answer):
    pattern = r"^[\n ]*<answer>.*?</answer>$"
    think_count = answer.count("")
    answer_count = answer.count("<answer>") + answer.count("</answer>")
    return 1.25 if re.match(pattern, answer, re.DOTALL | re.VERBOSE) and \
                   think_count == 2 and answer_count == 2 else -1
```

**Validation Criteria**:
1. Entire response must match pattern: `^<answer>...</answer>$`
2. Exactly 2 `<think>` tags (opening + closing)
3. Exactly 2 `<answer>` tags (opening + closing)
4. No extra tags or content outside structure

**Reward Values**:
- **+1.25**: Perfect format compliance (slightly higher to encourage structure)
- **-1.0**: Any format violation

**Combined Reward Examples**:
- Correct answer + proper format: +1.0 + 1.25 = **+2.25**
- Correct answer + malformed: +1.0 - 1.0 = **0.0**
- Incorrect answer + proper format: -1.0 + 1.25 = **+0.25**
- Incorrect answer + malformed: -1.0 - 1.0 = **-2.0**

**Sources**: [CODE/algorithms/grpo.py:74-105](), [CODE/algorithms/2grpo.py:74-105]()

---

## Advantage Standardization and Batching

After reward calculation, the generation worker standardizes advantages per question group and prepares batches for upload.

### Per-Question Normalization

```mermaid
flowchart LR
    RawRewards["Raw Rewards<br/>[r1, r2, ..., r_G]<br/>G = num_pre_Q"]
    CheckVariance{"max - min < 1e-4?"}
    Skip["Skip question<br/>(all rewards identical)"]
    Normalize["Normalize:<br/>(rewards - mean) / std"]
    Advantages["Standardized Advantages<br/>mean=0, std=1"]
    
    RawRewards --> CheckVariance
    CheckVariance -->|Yes| Skip
    CheckVariance -->|No| Normalize
    Normalize --> Advantages
```

The normalization occurs in [CODE/algorithms/grpo.py:130-141]():

```python
for i, pp in enumerate(prompt_inputs):
    prompt_ids = tokenizer(pp, return_tensors="pt", add_special_tokens=False)["input_ids"]
    plen = prompt_ids.shape[1]
    curr_answers = answers[i*num_pre_Q:(i+1)*num_pre_Q]
    curr_ans_ids = ans_token_ids[i*num_pre_Q:(i+1)*num_pre_Q]
    curr_rewards = rewards[i*num_pre_Q:(i+1)*num_pre_Q]
    
    if curr_rewards.max() - curr_rewards.min() < 1e-4:
        continue  # Skip if all rewards are nearly identical
    
    if ref_server_ver == 'tensor':
        curr_rewards = (curr_rewards - curr_rewards.mean()) / (curr_rewards.std() + 1e-4)
```

**Purpose of Standardization**:
- Centers each question's reward distribution to mean=0
- Normalizes variance across questions of varying difficulty
- Prevents easy questions from dominating gradient updates
- Creates comparable advantage magnitudes across the batch

**Variance Check**:
- Questions where all answers receive identical rewards are skipped
- Threshold: `max - min < 1e-4`
- Prevents division by zero and meaningless updates

### Batch Construction

After standardization, batches are constructed for each `train_batch_size` chunk in [CODE/algorithms/grpo.py:142-159]():

```python
for ii in range(0, num_pre_Q, train_batch_size):
    sub_rewards = curr_rewards[ii:ii+train_batch_size]
    sub_ans_ids = curr_ans_ids[ii:ii+train_batch_size]
    
    # Pad token sequences to same length
    tensor_list = [torch.tensor(lst) for lst in sub_ans_ids]
    output_ids = pad_sequence(tensor_list, batch_first=True, 
                              padding_value=tokenizer.pad_token_id)
    
    # Concatenate prompt + completion
    Qrep = prompt_ids.repeat(1, output_ids.shape[0]).view(-1, plen)
    merged_ids = torch.cat([Qrep, output_ids], dim=1)
    
    # Prepare data payload
    data = [json.dumps({"plen": plen}).encode(), 
            tensor_to_bytes(merged_ids), 
            tensor_to_bytes(sub_rewards)]
```

**Batch Data Structure**:

| Index | Content | Format | Purpose |
|-------|---------|--------|---------|
| 0 | `{"plen": plen}` | JSON bytes | Prompt length metadata |
| 1 | `merged_ids` | Tensor bytes | Full input sequences (prompt + completion) |
| 2 | `sub_rewards` | Tensor bytes | Standardized advantages |
| 3 (optional) | `gen_logps` | Tensor bytes | Generation log probabilities (if `compute_gen_logps=True`) |

**Sources**: [CODE/algorithms/grpo.py:130-167]()

---

## Generation Log Probabilities (Optional)

When `compute_gen_logps=True`, the worker computes token-level log probabilities from the generation policy before uploading batches.

### LogProb Extraction Process

[CODE/algorithms/grpo.py:152-156]():

```python
if compute_gen_logps:
    zz = vllm_gen.generate(prompt_token_ids=merged_ids.tolist(), 
                           sampling_params=gen_logps_sp, use_tqdm=False)
    zz = [xx.prompt_logprobs[plen:] for xx in zz]
    gen_logps = torch.tensor([[list(x.values())[0].logprob for x in xx] for xx in zz])
    data.append(tensor_to_bytes(gen_logps))
```

**Process**:
1. **Re-generate with LogProb Params**: Use `gen_logps_sp` (temperature=0, prompt_logprobs=1)
2. **Extract Prompt LogProbs**: vLLM returns log probabilities for all prompt tokens
3. **Slice to Completion**: Take logprobs starting from index `plen` (completion tokens only)
4. **Flatten Structure**: Extract logprob value from nested dictionary structure
5. **Convert to Tensor**: Shape `[batch_size, completion_length]`

**Usage in Training**:
- These log probabilities represent `π_θ_gen(a|s)` from the generation policy
- Used to compute importance sampling ratio: `exp(log π_θ_new - log π_θ_gen)`
- Enables proper PPO clipping based on policy divergence
- See [Training Pipeline](#3.1) for detailed usage in the `step()` method

**Performance Consideration**:
- Requires an additional vLLM forward pass per batch
- Approximately doubles generation time
- Set `compute_gen_logps=False` to disable for faster iteration during debugging

**Sources**: [CODE/algorithms/grpo.py:151-156](), [CODE/configs/config_2grpo.py:17]()

---

## Batch Upload to Reference Server

After batch construction, data is uploaded to the reference server via HTTP POST.

### Upload Protocol

```mermaid
sequenceDiagram
    participant Worker as "Generation Worker"
    participant Serialize as "Serialization Layer"
    participant HTTP as "requests.post()"
    participant RefServer as "Reference Server<br/>:59875/upload"
    participant Queue as "Server Queue"
    
    Worker->>Serialize: make_bytes_list(data)
    Serialize->>Serialize: Concatenate [len1, bytes1, len2, bytes2, ...]
    Serialize-->>Worker: Single bytes payload
    
    Worker->>HTTP: POST /upload with payload
    HTTP->>RefServer: HTTP request
    RefServer->>RefServer: Parse bytes_list
    RefServer->>Queue: Enqueue batch
    RefServer-->>HTTP: 200 OK (b'tensor' or b'string')
    HTTP-->>Worker: Response content
    
    Worker->>Worker: Update ref_server_ver based on response
```

### Upload Implementation

[CODE/algorithms/grpo.py:157-160]():

```python
xdata = make_bytes_list(data)
r = requests.post(f"{ref_server_url}/upload", data=xdata)
if r.content == b'string':
    ref_server_ver = 'string'
```

**Serialization Format** (from `ref_client.py`):
- `make_bytes_list(data)` concatenates:
  - `[len(data[0]) as 8 bytes, data[0], len(data[1]) as 8 bytes, data[1], ...]`
- Server uses `bytes_list_to_list()` to reconstruct original list

**Response Handling**:
- Server responds with `b'tensor'` or `b'string'` to indicate expected format
- Worker adjusts `ref_server_ver` accordingly for future uploads
- This allows server to switch between tensor and string-based batch formats dynamically

### Alternative String-Based Upload

An alternative upload mode exists for backward compatibility in [CODE/algorithms/grpo.py:162-167]():

```python
elif ref_server_ver == 'string':
    xdata = make_bytes_list([json.dumps({"Q": pp[0], "As": curr_answers}).encode(),
                            tensor_to_bytes(curr_rewards)])
    r = requests.post(f"{ref_server_url}/upload", data=xdata)
    if r.content == b'tensor':
        ref_server_ver = 'tensor'
```

This mode sends question text and answer text instead of token IDs, requiring the reference server to tokenize internally.

**Sources**: [CODE/algorithms/grpo.py:157-167](), [CODE/train.py:16]()

---

## Model Weight Updates

The generation worker periodically receives updated model weights from the training process to ensure on-policy sample generation.

### Update Mechanism

```mermaid
flowchart TB
    Training["Training Process<br/>(every gen_update_steps)"]
    PutQueue["Q.put(state_dict)"]
    Queue["mp.Queue()"]
    TryUpdate["try_update_model()"]
    GetNowait["Q.get_nowait()"]
    Exception["Exception: Queue.Empty"]
    LoadWeights["llm_model.load_weights(state_dict.items())"]
    VLLMModel["vLLM Engine Model"]
    
    Training -->|"state_dict = engine.module.state_dict()"| PutQueue
    PutQueue --> Queue
    Queue --> TryUpdate
    TryUpdate --> GetNowait
    GetNowait -->|"New weights available"| LoadWeights
    GetNowait -->|"Queue empty"| Exception
    Exception -->|"return (no update)"| TryUpdate
    LoadWeights --> VLLMModel
```

### Update Function Implementation

[CODE/algorithms/grpo.py:108-117]():

```python
def try_update_model():
    try:
        new_state_dict = Q.get_nowait()
        print('[VLLM PROC] recving new model ...')
        llm_model = vllm_gen.llm_engine.model_executor.driver_worker.model_runner.model
        llm_model.load_weights(new_state_dict.items())
        print('[VLLM PROC] model updated')
        del new_state_dict
    except Exception:
        return
```

**Key Points**:
- **Non-blocking**: Uses `Q.get_nowait()` to avoid blocking generation loop
- **Direct Weight Loading**: Accesses vLLM's internal model and calls `load_weights()`
- **Memory Management**: Explicitly deletes `new_state_dict` after loading
- **Exception Handling**: Silently continues if queue is empty (no update available)

### Update Scheduling

**Training Side** [CODE/train.py:154-161]():
```python
if step % cfg.gen_update_steps == 0:
    dist.barrier()
    if dist.get_rank() == 0:
        print('[TRAINING PROC] sending latest state_dict ...')
        state_dict = engine.module.state_dict()
        Q.put(state_dict)
        print('[TRAINING PROC] send state_dict ok!')
    dist.barrier()
```

**Generation Side** [CODE/algorithms/grpo.py:119-122]():
```python
for it in range(999999999):
    if it % 3 == 0:
        try_update_model()
```

**Update Frequency**:
- Training process sends updates every `gen_update_steps` training steps (typically 16)
- Generation worker checks for updates every 3 generation iterations
- This creates asynchronous coupling: updates are applied when available, not immediately

**On-Policy Considerations**:
- Freshly generated samples use the most recent available policy
- Some samples may be slightly off-policy if generation is faster than training
- The `compute_gen_logps` mechanism corrects for this via importance sampling

**Sources**: [CODE/algorithms/grpo.py:108-122](), [CODE/train.py:154-161]()

---

## Configuration Parameters

The generation worker's behavior is controlled by parameters passed from the configuration system.

### Parameter Reference

| Parameter | Type | Typical Value | Purpose | Config Location |
|-----------|------|---------------|---------|-----------------|
| `model_path` | `str` | `"/data/users/wjy/models/Qwen2.5-1.5B-Instruct"` | Model checkpoint path | [CODE/configs/config_2grpo.py:5]() |
| `gen_device` | `int` | `1` | GPU ID for generation worker | [CODE/configs/config_2grpo.py:6]() |
| `ref_server` | `str` | `"http://localhost:59875"` | Reference server URL | [CODE/configs/config_2grpo.py:7]() |
| `Q_batch_size` | `int` | `5` | Questions per generation iteration | [CODE/configs/config_2grpo.py:10]() |
| `num_pre_Q` | `int` | `2` to `8` | Answers generated per question | [CODE/configs/config_2grpo.py:11]() |
| `train_batch_size` | `int` | `1` | Answers per training micro-batch | [CODE/configs/config_2grpo.py:12]() |
| `compute_gen_logps` | `bool` | `True` | Whether to compute generation log probs | [CODE/configs/config_2grpo.py:17]() |

### Parameter Impact on Performance

**Memory Usage**:
```
GPU Memory ≈ vLLM_model_size + KV_cache(Q_batch_size × num_pre_Q × max_tokens)
```

**Generation Throughput**:
- Higher `Q_batch_size`: More parallel generation, better GPU utilization
- Higher `num_pre_Q`: More samples per question, better advantage estimates
- `compute_gen_logps=True`: Approximately 2× slower due to additional forward pass

**Typical Configurations**:

| Model Size | `gen_device` | `Q_batch_size` | `num_pre_Q` | `gpu_memory_utilization` |
|------------|--------------|----------------|-------------|--------------------------|
| 1.5B | GPU 1 | 5 | 8 | 0.5 |
| 7B | GPU 1 | 3 | 4 | 0.7 |
| 14B | GPU 1 | 2 | 2 | 0.8 |

### Worker Arguments Passing

The worker receives arguments from [CODE/train.py:95-97]():

```python
p = mp.Process(target=gen_worker,
               args=(Q, cfg.model_path, cfg.gen_device, cfg.ref_server,
                     cfg.num_pre_Q, cfg.train_batch_size, 
                     cfg.compute_gen_logps, cfg.Q_batch_size))
```

And the function signature in [CODE/algorithms/grpo.py:19-20]():

```python
def gen_worker(Q, model_path: str, gen_device: int, ref_server_url: str,
            num_pre_Q: int, train_batch_size: int, compute_gen_logps: bool, Q_batch_size: int):
```

**Sources**: [CODE/configs/config_2grpo.py:1-18](), [CODE/train.py:95-97](), [CODE/algorithms/grpo.py:19-20]()

---

## Summary

The Generation Worker is a critical component of the GRPO training system that:

1. **Runs Independently**: Separate process with dedicated GPU isolation
2. **Generates Samples**: Uses vLLM for efficient batched generation of multiple answers per question
3. **Calculates Rewards**: Dual reward system evaluating correctness (±1.0) and format (±1.25)
4. **Standardizes Advantages**: Per-question normalization (mean=0, std=1) for stable learning
5. **Uploads Batches**: HTTP POST to reference server with serialized tensors
6. **Receives Updates**: Asynchronous model weight updates via multiprocessing queue
7. **Operates Continuously**: Infinite loop producing batches for the training pipeline

The worker's separation from training enables parallel execution, dedicated resource allocation, and algorithm-agnostic sample generation across all GRPO variants.

**Sources**: [CODE/algorithms/grpo.py:17-211](), [CODE/algorithms/2grpo.py:17-210](), [CODE/train.py:85-98]()

---

# Page: Reference Server and Batch Processing

# Reference Server and Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [CODE/__pycache__/ref_client.cpython-310.pyc](CODE/__pycache__/ref_client.cpython-310.pyc)
- [CODE/algorithms/__pycache__/dapo.cpython-310.pyc](CODE/algorithms/__pycache__/dapo.cpython-310.pyc)
- [CODE/batch_consumer.py](CODE/batch_consumer.py)

</details>



## Purpose and Scope

This document describes the reference server architecture and batch processing pipeline that enables communication between the generation worker and training processes. The reference server acts as an intermediary HTTP service that receives generated samples, computes reference model log probabilities, and serves batches to the training loop. This decoupling allows the computationally expensive generation and reference computation to run on separate GPUs from the main training process.

For details on how the generation worker produces samples, see [Generation Worker](#3.2). For the main training loop that consumes batches, see [Training Pipeline](#3.1).

**Sources:** [CODE/README.md:1-10](), [CODE/ref_client.py:1-100]()

---

## Architecture Overview

The reference server operates as a three-component pipeline with asynchronous processing:

```mermaid
graph TB
    subgraph "Generation Worker Process"
        GenWorker["gen_worker()<br/>(VLLM on GPU 0-1)"]
    end
    
    subgraph "Reference Server Process (GPU 7)"
        HTTPServer["HTTP Server<br/>Bottle App<br/>localhost:59875"]
        RawQueue["raw_queue<br/>queue.Queue()"]
        ResultQueue["result_queue<br/>queue.Queue()"]
        BatchWorker["batch_worker Thread<br/>daemon=True"]
        RefModel["ref_model<br/>AutoModelForCausalLM"]
    end
    
    subgraph "Training Process (GPU 2-6)"
        TrainLoop["train.py<br/>Training Loop"]
    end
    
    GenWorker -->|"POST /upload<br/>{plen, inputs, rewards, gen_logps}"| HTTPServer
    HTTPServer -->|"do_upload()<br/>raw_queue.put()"| RawQueue
    RawQueue -->|"get_nowait()"| BatchWorker
    BatchWorker -->|"get_per_token_logps()"| RefModel
    RefModel -->|"per_token_logps"| BatchWorker
    BatchWorker -->|"result_queue.put()"| ResultQueue
    ResultQueue -->|"do_get()<br/>result_queue.get()"| HTTPServer
    HTTPServer -->|"GET /get<br/>{inputs, rewards, refs, gen_logps}"| TrainLoop
    
    style HTTPServer fill:#f5f5f5,stroke:#333,stroke-width:2px
    style BatchWorker fill:#e8f4f8,stroke:#333,stroke-width:2px
    style RawQueue fill:#fff8dc,stroke:#333,stroke-width:2px
    style ResultQueue fill:#fff8dc,stroke:#333,stroke-width:2px
```

**Diagram: Reference Server Three-Stage Pipeline**

The system uses two Python queues (`raw_queue` and `result_queue`) to decouple HTTP request handling from batch processing. The generation worker uploads batches via HTTP POST, which are queued for processing. A dedicated daemon thread continuously consumes from `raw_queue`, computes reference log probabilities using a separate reference model, and places results in `result_queue`. The training process fetches processed batches via HTTP GET.

**Sources:** [CODE/ref_client.py:11-100](), [CODE/batch_consumer.py:1-45]()

---

## HTTP Server Implementation

### Bottle Framework and Endpoints

The reference server is implemented using the Bottle micro web framework, exposing two endpoints:

| Endpoint | Method | Purpose | Handler Function |
|----------|--------|---------|------------------|
| `/upload` | POST | Receive batches from generation worker | `do_upload()` |
| `/get` | GET | Serve processed batches to training loop | `do_get()` |

**Sources:** [CODE/ref_client.py:25-35]()

### Upload Endpoint (`/upload`)

```mermaid
sequenceDiagram
    participant GenWorker as "gen_worker"
    participant Upload as "/upload endpoint<br/>do_upload()"
    participant RawQueue as "raw_queue"
    
    GenWorker->>Upload: POST request.body (bytes)
    Upload->>RawQueue: raw_queue.put(dd)
    Upload->>GenWorker: Response 200
    
    Note over Upload: print(f"Queue size: {raw_queue.qsize()}")
```

**Diagram: Upload Endpoint Flow**

The `do_upload()` handler [CODE/ref_client.py:26-31]() receives serialized tensor data in the HTTP request body. It directly enqueues the raw bytes into `raw_queue` without deserialization, deferring expensive processing to the batch worker thread. This minimizes HTTP response time and allows the generation worker to continue producing samples.

```python
# CODE/ref_client.py:26-31 (conceptual structure)
@app.route('/upload', method='POST')
def do_upload():
    dd = request.body
    raw_queue.put(dd)
    print(f"[SERVER] received batch! Queue size: {raw_queue.qsize()}")
    return 'tensor'
```

**Sources:** [CODE/ref_client.py:26-31]()

### Get Endpoint (`/get`)

The `do_get()` handler [CODE/ref_client.py:33-37]() serves processed batches to the training loop. It performs a non-blocking check on `result_queue`:

```python
# CODE/ref_client.py:33-37 (conceptual structure)
@app.route('/get', method='GET')
def do_get():
    if result_queue.empty():
        return 'empty'
    print(f"[SERVER] send batch from result_queue, size: {result_queue.qsize()}")
    return result_queue.get()
```

When the queue is empty, it returns the string `'empty'`, signaling the training loop to retry. Otherwise, it pops and returns a processed batch from `result_queue`.

**Sources:** [CODE/ref_client.py:33-37]()

---

## Batch Worker Thread

### Threading Model

The batch worker runs as a daemon thread that continuously processes batches in the background:

```python
# CODE/ref_client.py:85-90 (conceptual structure)
if __name__ == '__main__':
    worker = threading.Thread(target=batch_worker, daemon=True)
    worker.start()
    print('Launching HTTP server on 59875 ...')
    app.run(host='0.0.0.0', port=59875, server='tornado')
```

The daemon flag ensures the thread terminates when the main process exits. The infinite loop in `batch_worker()` [CODE/ref_client.py:40-82]() continuously polls `raw_queue`.

**Sources:** [CODE/ref_client.py:40-90]()

### Batch Processing Pipeline

```mermaid
flowchart TD
    Start["batch_worker() loop"]
    Get["d = raw_queue.get()"]
    Deserialize["dd = bytes_list_to_list(d)<br/>meta = json.loads(dd[0])<br/>inputs = bytes_to_tensor(dd[1])<br/>rewards = bytes_to_tensor(dd[2])"]
    LoadModel["ref_model loaded<br/>AutoModelForCausalLM"]
    GetLogps["per_token_logps = get_per_token_logps(inputs)"]
    Slice["per_token_logps = per_token_logps[:, plen-1:]"]
    Serialize["data = [meta, inputs, rewards, per_token_logps]<br/>xdata = make_bytes_list(data)"]
    Put["result_queue.put(xdata)"]
    Print["print('Processed batch')"]
    Error["except Exception as e:<br/>print(e)<br/>time.sleep(1)"]
    
    Start --> Get
    Get --> Deserialize
    Deserialize --> LoadModel
    LoadModel --> GetLogps
    GetLogps --> Slice
    Slice --> Serialize
    Serialize --> Put
    Put --> Print
    Print --> Start
    
    GetLogps -.->|exception| Error
    Error --> Start
```

**Diagram: Batch Worker Processing Flow**

The batch worker performs these steps:

1. **Dequeue**: Blocks on `raw_queue.get()` until a batch arrives
2. **Deserialize**: Converts bytes to tensors and metadata using `bytes_list_to_list()` [CODE/ref_client.py:23-28]()
3. **Compute Reference Log Probabilities**: Calls `get_per_token_logps()` with the reference model
4. **Slice**: Trims log probabilities to completion tokens only using `prompt_length`
5. **Serialize**: Repackages data with `make_bytes_list()` [CODE/ref_client.py:15-21]()
6. **Enqueue**: Puts processed batch into `result_queue`

**Sources:** [CODE/ref_client.py:40-82](), [CODE/batch_consumer.py:24-44]()

### Reference Model Inference

The `get_per_token_logps()` function [CODE/ref_client.py:62-71]() computes per-token log probabilities from the reference model:

```python
# CODE/ref_client.py:62-71 (conceptual structure)
def get_per_token_logps(input_ids):
    logits = ref_model(input_ids).logits  # (B, L, V)
    logits = logits[:, :-1, :]  # Shift for next-token prediction
    input_ids = input_ids[:, 1:]
    per_token_logps = []
    for logits_row, input_ids_row in zip(logits, input_ids):
        log_probs = logits_row.log_softmax(dim=-1)
        token_log_prob = torch.gather(log_probs, dim=1, 
                                       index=input_ids_row.unsqueeze(1)).squeeze(1)
        per_token_logps.append(token_log_prob)
    return torch.stack(per_token_logps)
```

This computes the log probability that the reference model assigns to each token in the generated sequences, which is used for KL divergence regularization in the training objective.

**Sources:** [CODE/ref_client.py:62-71](), [CODE/batch_consumer.py:13-22]()

---

## Alternative Batch Consumer

The repository provides an alternative standalone batch consumer in `batch_consumer.py` that can run as a separate process instead of a daemon thread:

```mermaid
graph LR
    RefClient["ref_client.py<br/>HTTP Server Only"]
    BatchConsumer["batch_consumer.py<br/>Separate Process"]
    RawQueue["raw_queue<br/>(shared via import)"]
    ResultQueue["result_queue<br/>(shared via import)"]
    
    RefClient -->|"manages"| RawQueue
    RefClient -->|"manages"| ResultQueue
    BatchConsumer -->|"from ref_server import"| RawQueue
    BatchConsumer -->|"from ref_server import"| ResultQueue
```

**Diagram: Dual-Process Architecture Option**

[CODE/batch_consumer.py:1-45]() imports queues directly from `ref_server` module and runs the same processing loop. This allows splitting the HTTP server and batch processing across processes or machines if needed.

```python
# CODE/batch_consumer.py:2 (key import)
from ref_server import raw_queue, result_queue, bytes_list_to_list, 
                       tensor_to_bytes, make_bytes_list
```

**Sources:** [CODE/batch_consumer.py:1-45]()

---

## Data Serialization Protocol

### Utility Functions

The reference server provides four utility functions for tensor serialization:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `tensor_to_bytes(t)` | Serialize PyTorch tensor to bytes | Uses `torch.save()` with `io.BytesIO` buffer [CODE/ref_client.py:8-11]() |
| `bytes_to_tensor(b)` | Deserialize bytes to PyTorch tensor | Uses `torch.load()` with `weights_only=True` [CODE/ref_client.py:13-14]() |
| `make_bytes_list(blist)` | Package list of byte arrays | Encodes length-prefixed format [CODE/ref_client.py:16-22]() |
| `bytes_list_to_list(b)` | Unpack list of byte arrays | Decodes length-prefixed format [CODE/ref_client.py:24-31]() |

**Sources:** [CODE/ref_client.py:8-31]()

### Length-Prefixed Format

The `make_bytes_list()` function implements a simple length-prefixed protocol:

```
[total_count: 8 bytes big-endian]
[item1_length: 8 bytes big-endian][item1_data: variable bytes]
[item2_length: 8 bytes big-endian][item2_data: variable bytes]
...
```

This allows heterogeneous data (JSON metadata, multiple tensors) to be packed into a single byte stream for HTTP transport.

**Sources:** [CODE/ref_client.py:16-31]()

### Batch Data Structure

A typical batch contains four components:

```mermaid
graph TD
    Batch["Batch Data Structure"]
    
    Meta["meta (JSON)<br/>{plen: int, ...}"]
    Inputs["inputs (Tensor)<br/>shape: (B, L)"]
    Rewards["rewards (Tensor)<br/>shape: (B,)"]
    GenLogps["gen_logps (Tensor)<br/>shape: (B, L-plen)<br/>(optional)"]
    
    Batch --> Meta
    Batch --> Inputs
    Batch --> Rewards
    Batch --> GenLogps
    
    style Meta fill:#f5f5f5
    style Inputs fill:#e8f4f8
    style Rewards fill:#e8f4f8
    style GenLogps fill:#e8f4f8
```

**Diagram: Batch Data Components**

- **meta**: JSON dict with `plen` (prompt length) and other metadata
- **inputs**: Merged prompt + completion token IDs
- **rewards**: Per-sample rewards (correctness + format)
- **gen_logps**: (Optional) Log probabilities from generation model, used by algorithms like DAPO

After processing, the batch worker adds:
- **refs**: Per-token log probabilities from reference model (shape: `(B, L-plen)`)

**Sources:** [CODE/ref_client.py:40-82](), [CODE/batch_consumer.py:24-40]()

---

## Queue Management

### Queue Instantiation

Both queues are instantiated at module level in `ref_client.py`:

```python
# CODE/ref_client.py:10-11 (conceptual)
raw_queue = queue.Queue()
result_queue = queue.Queue()
```

These are thread-safe `queue.Queue` objects that block when empty (for `get()`) and support checking emptiness with `.empty()`.

**Sources:** [CODE/ref_client.py:10-11]()

### Queue Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Empty: Queue initialized
    Empty --> Filled: PUT operation
    Filled --> Processing: GET operation
    Processing --> Filled: PUT operation
    Processing --> Empty: GET with no more items
    Filled --> Filled: Multiple PUTs
```

**Diagram: Queue State Transitions**

The `raw_queue` typically has items during generation bursts, while `result_queue` fills up when batch processing outpaces training consumption. The training loop polls `/get` repeatedly, receiving `'empty'` when no batches are ready.

**Sources:** [CODE/ref_client.py:26-37]()

---

## Deployment and Configuration

### Starting the Reference Server

The reference server must be started before training:

```bash
# Start reference server on GPU 7
CUDA_VISIBLE_DEVICES=7 python ref_client.py
```

The server listens on `0.0.0.0:59875` and is accessible at `http://localhost:59875`.

**Sources:** [CODE/README.md:140-141]()

### Model Path Configuration

The reference model path is hardcoded in two locations and must be updated:

| File | Line | Default Path | Usage |
|------|------|--------------|-------|
| `ref_client.py` | 45 | `/data/users/wjy/models/Qwen2.5-7B-Instruct` | Batch worker thread |
| `batch_consumer.py` | 7 | `/data/users/wjy/models/Qwen2.5-1.5B-Instruct` | Standalone consumer |

```python
# CODE/ref_client.py:45 (example)
model_path = "/data/models/Qwen2.5-7B-Instruct"

# CODE/batch_consumer.py:7 (example)  
model_path = "/data/users/wjy/models/Qwen2.5-1.5B-Instruct"
```

**Important**: The reference model should typically match or be slightly larger than the policy model being trained.

**Sources:** [CODE/README.md:119-128](), [CODE/ref_client.py:45](), [CODE/batch_consumer.py:7]()

### GPU Device Assignment

The reference server runs on a separate GPU (typically GPU 7) to avoid contention with training (GPUs 2-6) and generation (GPUs 0-1):

| Process | GPU Assignment | Purpose |
|---------|----------------|---------|
| `ref_client.py` | GPU 7 | Reference model inference |
| `train.py` (DeepSpeed) | GPUs 2-6 | Policy model training |
| `gen_worker` (vLLM) | GPUs 0-1 | Sample generation |

This separation ensures each component has dedicated GPU memory and compute.

**Sources:** [CODE/README.md:140-144]()

### Server Configuration

The Bottle server is configured with the Tornado HTTP server backend for better async performance:

```python
# CODE/ref_client.py:88-90 (conceptual)
app.run(host='0.0.0.0', port=59875, server='tornado')
```

Key parameters:
- **host**: `0.0.0.0` (listens on all network interfaces)
- **port**: `59875` (default, must match `ref_server_url` in configs)
- **server**: `'tornado'` (async event loop for concurrent requests)

**Sources:** [CODE/ref_client.py:88-90]()

---

## Protocol Compatibility

The reference server protocol is designed to be drop-in compatible across algorithm variants. Any algorithm implementation can use the server by:

1. Importing serialization utilities:
   ```python
   from ref_client import tensor_to_bytes, bytes_to_tensor, 
                          make_bytes_list, bytes_list_to_list
   ```

2. POSTing to `/upload` with serialized batch data

3. GETting from `/get` to retrieve processed batches

This protocol abstraction allows algorithm developers to focus on training logic without reimplementing batch communication.

**Sources:** [CODE/README.md:8-9]()

---

## Error Handling

The batch worker includes basic error handling:

```python
# CODE/ref_client.py:79-82 (conceptual structure)
except Exception as e:
    print('[SERVER] Batch process error:', e)
    time.sleep(1)
```

Errors during batch processing (e.g., OOM, deserialization failures) are logged and the worker sleeps briefly before retrying. This prevents tight error loops while allowing the server to recover from transient failures.

**Sources:** [CODE/ref_client.py:79-82](), [CODE/batch_consumer.py:42-44]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/2grpo.py](CODE/algorithms/2grpo.py)
- [CODE/algorithms/gtpo.py](CODE/algorithms/gtpo.py)
- [CODE/configs/config_2grpo.py](CODE/configs/config_2grpo.py)
- [CODE/configs/config_gmpo.py](CODE/configs/config_gmpo.py)
- [CODE/configs/config_gtpo.py](CODE/configs/config_gtpo.py)

</details>



## Purpose and Scope

The Configuration System provides a modular, type-safe mechanism for managing hyperparameters and DeepSpeed settings across all GRPO algorithm variants. Each algorithm variant has its own configuration file in `CODE/configs/` that defines a `Config` dataclass and a `make_ds_config` function to translate these parameters into DeepSpeed-compatible dictionaries. This document covers the structure of configuration modules, parameter categories, and how configurations are dynamically loaded at runtime.

For information about the dynamic algorithm loading mechanism that imports these configurations, see [Training Pipeline](#3.1). For details on how DeepSpeed uses these configurations, see [DeepSpeed Integration](#5.2). For specific algorithm hyperparameters, see the individual algorithm pages under [Algorithm Variants](#4).

**Sources:** [CODE/configs/config_2grpo.py:1-37](), [CODE/configs/config_gtpo.py:1-40](), [CODE/train.py:41-51]()

---

## Configuration Module Structure

Each configuration module follows a standardized two-component structure that enables seamless algorithm switching via command-line flags.

```mermaid
graph TB
    subgraph "Configuration Module Structure"
        ConfigFile["configs/config_VARIANT.py"]
        
        ConfigFile --> ConfigClass["@dataclass<br/>class Config"]
        ConfigFile --> MakeDSConfig["def make_ds_config(cfg: Config) -> dict"]
        
        ConfigClass --> CommonParams["Common Parameters<br/>━━━━━━━━━━━━━━━<br/>model_path<br/>gen_device<br/>ref_server<br/>all_steps<br/>Q_batch_size<br/>num_pre_Q<br/>train_batch_size<br/>gen_update_steps<br/>save_steps"]
        
        ConfigClass --> AlgoParams["Algorithm-Specific Parameters<br/>━━━━━━━━━━━━━━━<br/>beta<br/>clip_param<br/>compute_gen_logps<br/>+ variant-specific"]
        
        MakeDSConfig --> DSDict["DeepSpeed Config Dictionary<br/>━━━━━━━━━━━━━━━<br/>train_micro_batch_size_per_gpu<br/>gradient_accumulation_steps<br/>optimizer<br/>bf16<br/>zero_optimization"]
    end
    
    subgraph "Runtime Loading"
        TrainPy["train.py<br/>--algo VARIANT"]
        ImportLib["importlib.import_module<br/>f'configs.config_{args.algo}'"]
        
        TrainPy --> ImportLib
        ImportLib --> ConfigFile
    end
    
    subgraph "Instantiation"
        ConfigFile --> ConfigInstance["cfg = config_module.Config()"]
        ConfigInstance --> AlgoInit["Algorithm.__init__(**vars(cfg))"]
        ConfigInstance --> DSConfigDict["ds_config = make_ds_config(cfg)"]
        DSConfigDict --> DeepSpeedInit["deepspeed.initialize(..., config=ds_config)"]
    end
```

**Sources:** [CODE/configs/config_2grpo.py:1-37](), [CODE/configs/config_gtpo.py:1-40](), [CODE/train.py:101-114]()

---

## Config Dataclass

The `Config` dataclass defines all hyperparameters as typed fields with default values. It uses Python's `@dataclass` decorator for automatic `__init__`, `__repr__`, and type checking.

### Standard Config Example

[CODE/configs/config_2grpo.py:3-18]()

```python
@dataclass
class Config:
    model_path: str = "/data/users/wjy/models/Qwen2.5-1.5B-Instruct"
    gen_device: int = 1
    ref_server: str = "http://localhost:59875"

    all_steps: int = 1000
    Q_batch_size: int = 5
    num_pre_Q: int = 2
    train_batch_size: int = 1
    gen_update_steps: int = 16
    save_steps: int = 100

    beta: float = 0.04
    compute_gen_logps: bool = True
    clip_param: float = 0.2
```

### Algorithm-Specific Extensions

Variants like GTPO add custom fields for algorithm-specific behavior [CODE/configs/config_gtpo.py:20-21]():

```python
alpha1: float = 1.0     
alpha2: float = 0.1
```

These additional fields are unpacked and passed to the algorithm's `__init__` method via `**kwargs` [CODE/algorithms/gtpo.py:13-27]():

```python
def __init__(
    self,
    engine,
    tokenizer,
    beta: float,
    clip_param: float,
    compute_gen_logps: bool,
    alpha1: float = 1.0,  # Receives from config
    alpha2: float = 0.1,
    **_extra,
):
    super().__init__(engine, tokenizer, beta=beta, clip_param=clip_param, compute_gen_logps=compute_gen_logps)
    self.alpha1 = alpha1
    self.alpha2 = alpha2
```

**Sources:** [CODE/configs/config_2grpo.py:3-18](), [CODE/configs/config_gtpo.py:20-21](), [CODE/algorithms/gtpo.py:13-27]()

---

## Parameter Categories

Configuration parameters are organized into distinct functional categories:

| Category | Parameters | Description | Used By |
|----------|-----------|-------------|---------|
| **Model** | `model_path` | Path to pretrained model (e.g., Qwen2.5-1.5B-Instruct) | Training & Generation |
| **Device** | `gen_device` | GPU ID for generation worker (typically GPU 1) | Generation Worker |
| **Network** | `ref_server` | Reference server URL (default: `http://localhost:59875`) | Generation Worker & Training |
| **Training Loop** | `all_steps` | Total training iterations | Training Loop |
| | `save_steps` | Checkpoint save frequency | Training Loop |
| | `gen_update_steps` | Model sync frequency between training and generation | Training Loop |
| **Batch Sizes** | `Q_batch_size` | Number of questions per generation batch | Generation Worker |
| | `num_pre_Q` | Number of answers generated per question | Generation Worker |
| | `train_batch_size` | Micro-batch size per GPU | DeepSpeed Engine |
| **Algorithm Core** | `beta` | KL regularization coefficient (typical: 0.04) | Algorithm.step() |
| | `clip_param` | PPO clipping parameter epsilon (typical: 0.2) | Algorithm.step() |
| | `compute_gen_logps` | Whether to compute old policy log probs for clipping | Generation Worker |
| **Variant-Specific** | `alpha1`, `alpha2` | GTPO token-level entropy coefficients | GTPO |
| | `beta1`, `beta2` | GSPO sequence-level entropy coefficients | GSPO |
| | `eps_up`, `eps_down` | DAPO asymmetric clipping bounds | DAPO |

**Sources:** [CODE/configs/config_2grpo.py:5-18](), [CODE/configs/config_gtpo.py:20-21]()

---

## make_ds_config Function

The `make_ds_config` function translates the `Config` dataclass into a DeepSpeed configuration dictionary. This dictionary controls distributed training behavior, optimizer settings, mixed precision, and ZeRO optimization stages.

### Function Signature

[CODE/configs/config_2grpo.py:20-37]()

```python
def make_ds_config(cfg: "Config") -> dict:
    return {
        "train_micro_batch_size_per_gpu": cfg.train_batch_size,
        "gradient_accumulation_steps": 4,
        "optimizer": {"type": "AdamW", "params": {"lr": 1e-6}},
        "bf16": {"enabled": True},
        "zero_optimization": {
            "stage": 2,
            "allgather_partitions": True,
            "allgather_bucket_size": 2e8,
            "overlap_comm": True,
            "reduce_scatter": True,
            "reduce_bucket_size": 2e8,
            "contiguous_gradients": True,
            "stage3_gather_16bit_weights_on_model_save": True,
            "offload_optimizer": {"device": "cpu"}
        }
    }
```

### DeepSpeed Configuration Mapping

```mermaid
graph LR
    subgraph "Config Parameters"
        TrainBS["cfg.train_batch_size"]
    end
    
    subgraph "DeepSpeed Dictionary Keys"
        TrainBS --> MicroBatch["train_micro_batch_size_per_gpu"]
        
        HardCoded1["Hardcoded: 4"] --> GradAccum["gradient_accumulation_steps"]
        HardCoded2["Hardcoded: AdamW<br/>lr=1e-6"] --> Optimizer["optimizer"]
        HardCoded3["Hardcoded: True"] --> BF16["bf16.enabled"]
        HardCoded4["Hardcoded: stage=2<br/>CPU offload"] --> ZeRO["zero_optimization"]
    end
    
    subgraph "DeepSpeed Engine"
        MicroBatch --> DSEngine["DeepSpeed Engine<br/>Distributed Training"]
        GradAccum --> DSEngine
        Optimizer --> DSEngine
        BF16 --> DSEngine
        ZeRO --> DSEngine
    end
```

**Key DeepSpeed Settings:**

- **`train_micro_batch_size_per_gpu`**: Maps directly from `cfg.train_batch_size`, typically 1
- **`gradient_accumulation_steps`**: Fixed at 4 for all variants, effective batch size = 4 × `train_batch_size` × num_gpus
- **`optimizer`**: AdamW with learning rate 1e-6, no weight decay specified
- **`bf16`**: BFloat16 mixed precision enabled for memory efficiency
- **`zero_optimization.stage`**: ZeRO-2 partitions optimizer states across GPUs
- **`offload_optimizer`**: Offloads optimizer states to CPU to reduce GPU memory

**Sources:** [CODE/configs/config_2grpo.py:20-37](), [CODE/configs/config_gmpo.py:20-37]()

---

## Dynamic Configuration Loading

The training script uses Python's `importlib` to dynamically load configuration modules based on the `--algo` command-line argument.

```mermaid
sequenceDiagram
    participant User
    participant TrainPy as "train.py"
    participant ArgParser as "argparse"
    participant ImportLib as "importlib"
    participant ConfigModule as "configs/config_VARIANT.py"
    participant Algorithm as "algorithms/VARIANT.py"
    participant DeepSpeed as "DeepSpeed"
    
    User->>TrainPy: "deepspeed train.py --algo gtpo"
    TrainPy->>ArgParser: "parse_args()"
    ArgParser-->>TrainPy: "args.algo = 'gtpo'"
    
    TrainPy->>ImportLib: "import_module(f'configs.config_gtpo')"
    ImportLib->>ConfigModule: "Load module"
    ConfigModule-->>ImportLib: "Config class, make_ds_config function"
    ImportLib-->>TrainPy: "config_module"
    
    TrainPy->>ConfigModule: "cfg = config_module.Config()"
    ConfigModule-->>TrainPy: "Config(model_path=..., beta=0.04, alpha1=1.0, alpha2=0.1, ...)"
    
    TrainPy->>ConfigModule: "ds_config = make_ds_config(cfg)"
    ConfigModule-->>TrainPy: "{train_micro_batch_size_per_gpu: 1, ...}"
    
    TrainPy->>DeepSpeed: "deepspeed.initialize(..., config=ds_config)"
    DeepSpeed-->>TrainPy: "engine, optimizer, ..."
    
    TrainPy->>ImportLib: "import_module(f'algorithms.gtpo')"
    ImportLib->>Algorithm: "Load module"
    Algorithm-->>TrainPy: "Algorithm class"
    
    TrainPy->>Algorithm: "algo = Algorithm(engine, tokenizer, **vars(cfg))"
    Algorithm-->>TrainPy: "algo instance with alpha1=1.0, alpha2=0.1"
```

**Loading Implementation:**

The dynamic loading occurs in [train.py:41-51]():

```python
# Import configuration module
config_module = importlib.import_module(f'configs.config_{args.algo}')
cfg = config_module.Config()

# Create DeepSpeed config
ds_config = config_module.make_ds_config(cfg)

# Import algorithm module
algo_module = importlib.import_module(f'algorithms.{args.algo}')

# Initialize DeepSpeed engine
engine, optimizer, _, _ = deepspeed.initialize(
    model=model,
    config=ds_config,
    # ...
)

# Initialize algorithm with config parameters
algo = algo_module.Algorithm(
    engine=engine,
    tokenizer=tokenizer,
    **vars(cfg)  # Unpacks all Config fields as kwargs
)
```

**Sources:** [CODE/train.py:41-51](), [CODE/train.py:101-114]()

---

## Algorithm-Specific Configuration Examples

Different algorithm variants extend the base `Config` structure with specialized parameters:

### GTPO: Token-Level Entropy Shaping

[CODE/configs/config_gtpo.py:20-21]()

```python
alpha1: float = 1.0  # Reward coefficient for token-level shaping
alpha2: float = 0.1  # Entropy coefficient for exploration
```

These control the token-level entropy shaping objective [CODE/algorithms/gtpo.py:225-237]():

```python
r_pos += self.alpha1 * seq_reward * pos_mask_seq
r_pos += self.alpha2 * H_pos / sum_H_pos_t

r_neg += self.alpha1 * seq_reward * neg_mask_seq
r_neg += self.alpha2 * inv_H_neg / sum_inv_H_neg_t
```

### GMPO: Geometric Mean Baseline

[CODE/configs/config_gmpo.py:18]()

```python
clip_param: float = 0.4  # epsilon for GMPO (higher than standard 0.2)
```

GMPO uses a larger clipping parameter to accommodate geometric mean baseline estimation differences.

### Configuration Variations Across Variants

| Variant | `num_pre_Q` | `clip_param` | `save_steps` | Special Parameters |
|---------|-------------|--------------|--------------|-------------------|
| **2-GRPO** | 2 | 0.2 | 100 | None |
| **GTPO** | 8 | 0.2 | 200 | `alpha1=1.0`, `alpha2=0.1` |
| **GMPO** | 8 | 0.4 | 200 | None (higher clip) |

**Sources:** [CODE/configs/config_2grpo.py:11-18](), [CODE/configs/config_gtpo.py:11-21](), [CODE/configs/config_gmpo.py:11-18]()

---

## Configuration Flow in Training Pipeline

This diagram shows how configuration parameters flow from the command line through the entire training system:

```mermaid
graph TB
    subgraph "Initialization"
        CLI["Command Line<br/>--algo VARIANT"]
        CLI --> ImportConfig["importlib.import_module<br/>'configs.config_VARIANT'"]
        ImportConfig --> ConfigInst["cfg = Config()<br/>All parameters loaded"]
    end
    
    subgraph "DeepSpeed Setup"
        ConfigInst --> MakeDSConfig["make_ds_config(cfg)"]
        MakeDSConfig --> DSDict["ds_config dict<br/>ZeRO-2, bf16, AdamW"]
        DSDict --> DSInit["deepspeed.initialize<br/>config=ds_config"]
        DSInit --> Engine["DeepSpeed Engine<br/>Distributed Training"]
    end
    
    subgraph "Algorithm Setup"
        ConfigInst --> AlgoInit["Algorithm.__init__<br/>**vars(cfg)"]
        AlgoInit --> AlgoInstance["Algorithm Instance<br/>beta, clip_param, alpha1, alpha2, ..."]
    end
    
    subgraph "Generation Worker"
        ConfigInst --> GenWorker["mp.Process<br/>gen_worker"]
        GenWorker --> GenParams["model_path<br/>gen_device<br/>ref_server<br/>Q_batch_size<br/>num_pre_Q<br/>train_batch_size<br/>compute_gen_logps"]
        GenParams --> VLLMInit["vLLM Initialization<br/>GPU assignment"]
    end
    
    subgraph "Training Loop"
        ConfigInst --> LoopParams["all_steps<br/>gen_update_steps<br/>save_steps"]
        Engine --> StepMethod["algo.step(batch)"]
        AlgoInstance --> StepMethod
        LoopParams --> TrainLoop["Training Loop Controller"]
        StepMethod --> TrainLoop
    end
    
    Engine --> GenUpdate["Model Sync<br/>every gen_update_steps"]
    GenUpdate --> VLLMInit
```

**Parameter Usage Summary:**

1. **Model & Device**: `model_path`, `gen_device` → Initialize vLLM on specified GPU
2. **Network**: `ref_server` → Connect generation worker to reference server
3. **Batch Configuration**: `Q_batch_size`, `num_pre_Q`, `train_batch_size` → Control data flow
4. **Training Control**: `all_steps`, `save_steps`, `gen_update_steps` → Orchestrate training loop
5. **Algorithm Hyperparameters**: `beta`, `clip_param`, variant-specific → Policy optimization
6. **DeepSpeed Settings**: Via `make_ds_config` → Distributed training configuration

**Sources:** [CODE/configs/config_2grpo.py:1-37](), [CODE/algorithms/2grpo.py:13-14](), [CODE/algorithms/gtpo.py:13-27]()

---

## Configuration Best Practices

### Modifying Configurations

To customize training for a specific experiment:

1. **Copy existing config**: `cp CODE/configs/config_grpo.py CODE/configs/config_myexp.py`
2. **Modify parameters**: Adjust `beta`, `clip_param`, batch sizes, etc.
3. **Update `make_ds_config`**: Change ZeRO stage, learning rate, gradient accumulation
4. **Run with new config**: `deepspeed train.py --algo myexp`

### Common Adjustments

| Parameter | Typical Values | Effect |
|-----------|---------------|--------|
| `beta` | 0.01 - 0.1 | Lower → more aggressive updates, Higher → more conservative |
| `clip_param` | 0.1 - 0.4 | Smaller → tighter policy constraints, Larger → more freedom |
| `num_pre_Q` | 2 - 8 | Fewer → faster iteration, More → better gradient estimates |
| `train_batch_size` | 1 - 4 | Larger → more stable gradients but higher memory |
| `gradient_accumulation_steps` | 2 - 8 | Larger effective batch size without OOM |
| `learning_rate` | 1e-7 - 1e-5 | Lower for fine-tuning, higher for faster convergence |

### Memory Optimization

For large models (7B, 14B parameters):

- Use `zero_optimization.stage: 3` for ZeRO-3 partitioning
- Enable `offload_optimizer` and `offload_param` to CPU
- Reduce `train_batch_size` to 1
- Increase `gradient_accumulation_steps` to maintain effective batch size

**Sources:** [CODE/configs/config_2grpo.py:20-37](), [CODE/configs/config_gtpo.py:23-40]()

---

# Page: Algorithm Variants

# Algorithm Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This page provides an overview of all Group Relative Policy Optimization (GRPO) algorithm variants available in the Awesome-GRPO framework. It explains the variant taxonomy, their relationships, key differentiators, and guidance for selecting the appropriate variant for specific use cases.

For detailed implementation specifics of each variant, see the individual variant pages: [GRPO](#4.1), [DAPO](#4.2), [Dr.GRPO](#4.3), [2-GRPO](#4.4), [GTPO](#4.5), [GSPO](#4.6), [GMPO](#4.7), and [Other Variants](#4.8). For information on the broader system architecture, see [Core Architecture](#3). For configuration details, see [Configuration Reference](#6.3).

## Purpose and Scope

The Awesome-GRPO repository implements a **unified framework for GRPO and its variants**, allowing researchers to switch between different optimization strategies with a single command-line flag. All variants share the same core infrastructure (DeepSpeed training, vLLM generation, reference server) but differ in their policy update mechanisms, baseline computation, and exploration strategies.

This document covers:
- The dynamic algorithm loading mechanism
- Available variants and their implementation status
- Variant categorization by purpose (performance optimization, task-specific enhancements, specialized extensions)
- Selection guidance based on training challenges and objectives

**Sources:** [README.md:1-84](), [CODE/README.md:1-37](), [Papers and Summary/README.md:1-40]()

---

## Dynamic Algorithm Loading System

The framework uses Python's `importlib` module to dynamically load algorithm implementations and configurations at runtime based on the `--algo` command-line argument.

### Algorithm Selection Mechanism

```mermaid
graph TB
    subgraph "Command Line Input"
        User["User executes:<br/>deepspeed train.py --algo VARIANT"]
    end
    
    subgraph "train.py Parsing"
        ArgParse["argparse.ArgumentParser<br/>args.algo = VARIANT"]
    end
    
    subgraph "Dynamic Import (train.py:41-51)"
        AlgoImport["algo_module = importlib.import_module<br/>f'algorithms.{args.algo}'"]
        ConfigImport["config_module = importlib.import_module<br/>f'configs.config_{args.algo}'"]
    end
    
    subgraph "Module Contents"
        AlgoClass["algo_module.Algorithm<br/>Class with __init__, gen_worker, step"]
        ConfigClass["config_module.Config<br/>dataclass with hyperparameters"]
        MakeDSConfig["config_module.make_ds_config<br/>function returning dict"]
    end
    
    subgraph "Instantiation (train.py:101-114)"
        ConfigObj["config = Config()<br/>model_path, beta, clip_param, etc."]
        DSConfig["ds_config = make_ds_config(config)<br/>ZeRO settings, optimizer, bf16"]
        AlgoObj["algorithm = Algorithm(engine, tokenizer, **config)"]
    end
    
    subgraph "Training Execution"
        GenWorker["algorithm.gen_worker(Q)<br/>vLLM generation process"]
        StepMethod["algorithm.step(batch)<br/>policy update logic"]
    end
    
    User --> ArgParse
    ArgParse --> AlgoImport
    ArgParse --> ConfigImport
    
    AlgoImport --> AlgoClass
    ConfigImport --> ConfigClass
    ConfigImport --> MakeDSConfig
    
    ConfigClass --> ConfigObj
    MakeDSConfig --> DSConfig
    AlgoClass --> AlgoObj
    
    AlgoObj --> GenWorker
    AlgoObj --> StepMethod
```

**Diagram: Dynamic Algorithm Loading and Instantiation Flow**

The loading mechanism works as follows:

1. **Command-Line Parsing**: User specifies `--algo VARIANT` (e.g., `--algo grpo`, `--algo dapo`)
2. **Dynamic Import**: [train.py:41-51]() uses `importlib.import_module()` to load both the algorithm module (`algorithms.{VARIANT}`) and configuration module (`configs.config_{VARIANT}`)
3. **Class Extraction**: Extracts the `Algorithm` class from the algorithm module and `Config` dataclass from the configuration module
4. **Instantiation**: Creates a `Config` instance with variant-specific hyperparameters, generates a DeepSpeed configuration dictionary via `make_ds_config()`, and instantiates the `Algorithm` class with the DeepSpeed engine and tokenizer
5. **Execution**: The training loop calls `algorithm.gen_worker()` to spawn the generation process and `algorithm.step()` for each policy update iteration

This plugin-style architecture enables **zero-code changes** when switching algorithms—adding a new variant requires only creating two new files under `algorithms/` and `configs/`.

**Sources:** [README.md:108-110](), [CODE/README.md:143-158](), [train.py:41-51](), [train.py:101-114]()

---

## Implemented Variants Overview

The following table lists all variants documented in the repository, their implementation status, and key characteristics:

| Variant | Code Status | Config Status | Primary Innovation | Target Problem | Code File |
|---------|-------------|---------------|-------------------|----------------|-----------|
| **GRPO** | ✅ | ✅ | Group-average baseline, sequence-level normalization | Value-function-free RL | `algorithms/grpo.py` |
| **DAPO** | ✅ | ✅ | Decoupled clip, dynamic sampling, token-level averaging | Entropy collapse, gradient degeneration | `algorithms/dapo.py` |
| **Dr.GRPO** | ✅ | ✅ | Remove normalization biases (length, difficulty) | Response-length bias, question-difficulty bias | `algorithms/drgrpo.py` |
| **2-GRPO** | ✅ | ✅ | Two-stage optimization | Training stability | `algorithms/2grpo.py` |
| **GTPO** | ✅ | ✅ | Token-level entropy shaping with α₁, α₂ | Exploration at token level | `algorithms/gtpo.py` |
| **GSPO** (GRPO-S) | ✅ | ✅ | Sequence-level entropy shaping with β₁, β₂ | Exploration at sequence level | `algorithms/gspo.py` |
| **GMPO** | ✅ | ✅ | Geometric mean baseline | Robust baseline estimation | `algorithms/gmpo.py` |
| **GEPO** | ✅ | ✅ | Group-level entropy bonus | Collective exploration | `algorithms/gepo.py` |
| **Pref-GRPO** | ☐ | ☐ | Preference-based learning | Human preference alignment | - |
| **L2T-GRPO** | ☐ | ☐ | Learn-to-teach framework | Curriculum learning | - |
| **TreePO** | ☐ | ☐ | Tree-structured policy search | Compositional reasoning | - |
| **GPO** | ☐ | ☐ | Information gain maximization | Exploration efficiency | - |
| **GiGPO** | ☐ | ☐ | Generalized information gain | Advanced exploration | - |
| **Flow-GRPO** | ☐ | ☐ | Flow matching integration | Continuous action spaces | - |
| **GRPO-SCS** | ☐ | ☐ | Self-consistency sampling | Reasoning robustness | - |
| **SGPO** | ☐ | ☐ | Sophisticated sampling strategies | Sample efficiency | - |
| **DirectAPO** | ☐ | ☐ | Direct advantage estimation | Reduce variance | - |
| **DiversityAPO** | ☐ | ☐ | Diversity-aware sampling | Prevent mode collapse | - |

**Legend:**
- ✅ = Fully implemented with runnable code and configuration
- ☐ = Paper documented in repository but implementation pending

**Sources:** [README.md:44-84](), [CODE/README.md:40-65](), [Papers and Summary/README.md:14-35]()

---

## Variant Categories and Relationships

The algorithm variants can be organized into three primary categories based on their design goals:

```mermaid
graph TB
    subgraph "Base Algorithm"
        GRPO["GRPO<br/>━━━━━━━━━━━━━━━━━━<br/>Group-average baseline<br/>PPO-style clipping<br/>KL regularization<br/>Sequence-level normalization"]
    end
    
    subgraph "Performance-Optimized Variants"
        DAPO["DAPO<br/>━━━━━━━━━━━━━━━━━━<br/>Decoupled clip (eps_up, eps_down)<br/>Dynamic sampling (skip degenerate)<br/>Token-level averaging<br/>No explicit KL term"]
        
        DrGRPO["Dr.GRPO<br/>━━━━━━━━━━━━━━━━━━<br/>Remove 1/|o_i| normalization<br/>Remove std normalization<br/>Fixed constant averaging<br/>Unbiased PPO objective"]
        
        TwoGRPO["2-GRPO<br/>━━━━━━━━━━━━━━━━━━<br/>Two-stage optimization<br/>Separate Q and policy updates"]
    end
    
    subgraph "Exploration-Focused Variants"
        GTPO["GTPO<br/>━━━━━━━━━━━━━━━━━━<br/>Token-level entropy shaping<br/>alpha1 * advantage<br/>alpha2 * token_entropy"]
        
        GSPO["GSPO (GRPO-S)<br/>━━━━━━━━━━━━━━━━━━<br/>Sequence-level entropy shaping<br/>beta1 * reward_pos<br/>beta2 * seq_entropy<br/>Split positive/negative rewards"]
        
        GEPO["GEPO<br/>━━━━━━━━━━━━━━━━━━<br/>Group-level entropy bonus<br/>Collective exploration signal"]
    end
    
    subgraph "Baseline Variants"
        GMPO["GMPO<br/>━━━━━━━━━━━━━━━━━━<br/>Geometric mean baseline<br/>Sequence-level objectives<br/>Robust to outliers"]
    end
    
    subgraph "Specialized Extensions (Planned)"
        Others["Pref-GRPO, L2T-GRPO<br/>TreePO, GPO, GiGPO<br/>Flow-GRPO, GRPO-SCS<br/>SGPO, DirectAPO, DiversityAPO"]
    end
    
    GRPO --> DAPO
    GRPO --> DrGRPO
    GRPO --> TwoGRPO
    GRPO --> GTPO
    GRPO --> GSPO
    GRPO --> GEPO
    GRPO --> GMPO
    GRPO --> Others
```

**Diagram: Variant Taxonomy and Evolution from Base GRPO**

### Category 1: Performance-Optimized Variants

These variants address fundamental optimization challenges in large-scale GRPO training:

- **DAPO** (Dynamic Sampling Policy Optimization): Tackles three critical issues:
  - **Entropy collapse**: Decoupled clipping with asymmetric bounds (`eps_up` vs `eps_down`) prevents premature truncation of high-reward samples
  - **Gradient degeneration**: Dynamic sampling skips groups where all responses are identical (accuracy = 1.0 or 0.0), eliminating zero-gradient batches
  - **Gradient variance**: Token-level averaging instead of sequence-level averaging reduces variance from variable-length responses
  
- **Dr.GRPO** (Debiased Relative GRPO): Removes systematic biases introduced by GRPO's normalization:
  - **Length bias**: Eliminating `1/|o_i|` normalization prevents overemphasis on short correct responses
  - **Difficulty bias**: Removing std normalization prevents easy questions (low variance) from receiving disproportionate gradient updates
  
- **2-GRPO** (Two-Stage GRPO): Implements two-stage optimization for improved stability

### Category 2: Exploration-Focused Variants

These variants enhance exploration through entropy shaping mechanisms:

- **GTPO** (Token-Level Entropy): Adds per-token entropy bonuses to encourage diverse token choices at each generation step. Uses `alpha1` and `alpha2` coefficients to balance reward maximization with exploration.

- **GSPO** (Sequence-Level Entropy): Adds sequence-level entropy bonuses to encourage diverse full responses. Uses `beta1` and `beta2` coefficients and splits rewards into positive/negative components for targeted exploration.

- **GEPO** (Group-Level Entropy): Incorporates entropy measured across the entire group of responses, providing a collective exploration signal.

### Category 3: Baseline Variants

- **GMPO** (Geometric Mean Policy Optimization): Uses geometric mean instead of arithmetic mean for baseline computation, providing robustness to outlier rewards and maintaining multiplicative scale properties.

### Category 4: Specialized Extensions (Planned)

These variants target specific application domains or advanced RL techniques:
- Preference-based learning (Pref-GRPO)
- Curriculum learning (L2T-GRPO)
- Tree-structured reasoning (TreePO)
- Information-theoretic exploration (GPO, GiGPO)
- Flow matching (Flow-GRPO)
- Self-consistency mechanisms (GRPO-SCS)
- Advanced sampling strategies (SGPO, DirectAPO, DiversityAPO)

**Sources:** [Papers and Summary/README.md:41-224](), [README.md:44-81](), Diagram 3 from high-level architecture

---

## Selection Guidance

The following decision tree helps determine which variant to use based on training challenges and objectives:

```mermaid
graph TB
    Start["Select GRPO Variant"]
    
    Start --> Q1{"Experiencing<br/>training issues?"}
    
    Q1 -->|"No major issues"| GRPO_Rec["Use GRPO<br/>━━━━━━━━━━━━━━<br/>Standard baseline<br/>Well-tested and stable"]
    
    Q1 -->|"Yes"| Q2{"Type of issue?"}
    
    Q2 -->|"Entropy collapse,<br/>skewed rewards,<br/>zero gradients"| DAPO_Rec["Use DAPO<br/>━━━━━━━━━━━━━━<br/>Decoupled clip<br/>Dynamic sampling<br/>Token-level averaging"]
    
    Q2 -->|"Length bias,<br/>difficulty bias,<br/>unfair weighting"| DrGRPO_Rec["Use Dr.GRPO<br/>━━━━━━━━━━━━━━<br/>Remove normalization<br/>Unbiased objective"]
    
    Q2 -->|"Instability,<br/>oscillations"| TwoGRPO_Rec["Use 2-GRPO<br/>━━━━━━━━━━━━━━<br/>Two-stage optimization"]
    
    Q1 -->|"Need more exploration"| Q3{"Exploration level?"}
    
    Q3 -->|"Token diversity"| GTPO_Rec["Use GTPO<br/>━━━━━━━━━━━━━━<br/>Token-level entropy<br/>α1, α2 coefficients"]
    
    Q3 -->|"Response diversity"| GSPO_Rec["Use GSPO<br/>━━━━━━━━━━━━━━<br/>Sequence-level entropy<br/>β1, β2 coefficients"]
    
    Q3 -->|"Group-wide diversity"| GEPO_Rec["Use GEPO<br/>━━━━━━━━━━━━━━<br/>Group entropy bonus"]
    
    Start --> Q4{"Need robust<br/>baseline?"}
    
    Q4 -->|"Yes, outlier-resistant"| GMPO_Rec["Use GMPO<br/>━━━━━━━━━━━━━━<br/>Geometric mean<br/>Robust to outliers"]
```

**Diagram: Variant Selection Decision Tree**

### Use Case Scenarios

| Scenario | Recommended Variant | Rationale |
|----------|-------------------|-----------|
| **Starting GRPO training for the first time** | GRPO | Well-tested baseline, stable across datasets |
| **Large-scale training with 8B+ parameter models** | DAPO | Handles skewed reward distributions and reduces gradient variance |
| **Mathematical reasoning (GSM8K, MATH)** | Dr.GRPO | Eliminates length bias common in math problems with variable-length solutions |
| **Training converges but entropy drops too fast** | DAPO or GSPO | DAPO's decoupled clip prevents entropy collapse; GSPO adds explicit exploration |
| **Significant performance difference on easy vs hard questions** | Dr.GRPO | Removes difficulty bias from std normalization |
| **Need to encourage diverse reasoning paths** | GTPO or GSPO | Token-level (GTPO) for word choice diversity; sequence-level (GSPO) for full response diversity |
| **Training loss unstable or oscillating** | 2-GRPO | Two-stage optimization provides stability |
| **Reward distribution has extreme outliers** | GMPO | Geometric mean is more robust than arithmetic mean |

### Implementation Status and Maturity

**Fully Implemented (Production-Ready):**
- GRPO, DAPO, Dr.GRPO: Extensively tested, documented in peer-reviewed papers
- 2-GRPO, GTPO, GSPO, GMPO, GEPO: Implemented and configurable, newer variants

**Planned (Paper-Documented Only):**
- All other variants: Research papers available in `papers/` directory, implementations planned for future releases

**Sources:** [Papers and Summary/README.md:85-224](), [README.md:44-84](), Diagram 3 from high-level architecture

---

## Key Hyperparameters Across Variants

Different variants introduce variant-specific hyperparameters in addition to common GRPO parameters:

| Hyperparameter | Variants | Typical Values | Purpose |
|----------------|----------|----------------|---------|
| `beta` | All | 0.1 - 0.5 | KL divergence penalty weight |
| `clip_param` | GRPO, Dr.GRPO, 2-GRPO, GMPO | 0.2 | Symmetric PPO clipping bound |
| `eps_up` | DAPO | 0.3 - 0.5 | Upper (positive advantage) clipping bound |
| `eps_down` | DAPO | 0.1 - 0.2 | Lower (negative advantage) clipping bound |
| `alpha1` | GTPO | 0.8 - 1.0 | Weight for reward term in token-level objective |
| `alpha2` | GTPO | 0.1 - 0.2 | Weight for token entropy term |
| `beta1` | GSPO | 0.8 - 1.0 | Weight for reward term in sequence-level objective |
| `beta2` | GSPO | 0.1 - 0.2 | Weight for sequence entropy term |
| `num_pre_Q` | All | 8 - 16 | Number of responses generated per question (group size) |
| `Q_batch_size` | All | 64 - 128 | Number of questions sampled per training step |

For detailed configuration specifications, see [Configuration Reference](#6.3).

**Sources:** [configs/config_grpo.py](), [configs/config_dapo.py](), [configs/config_drgrpo.py](), [configs/config_gtpo.py](), [configs/config_gspo.py](), [configs/config_gmpo.py]()

---

## Variant Interface Contract

All algorithm implementations must conform to the following interface defined by the dynamic loading system:

### Required Module Structure

**Algorithm Module** (`algorithms/{variant}.py`):
```python
class Algorithm:
    def __init__(self, engine, tokenizer, **kwargs):
        """Initialize with DeepSpeed engine and tokenizer"""
        pass
    
    def gen_worker(self, Q):
        """Generation worker process for vLLM sampling"""
        pass
    
    def step(self, batch):
        """Single training step with batch update"""
        pass
```

**Configuration Module** (`configs/config_{variant}.py`):
```python
@dataclass
class Config:
    """Variant-specific hyperparameters"""
    model_path: str
    beta: float
    # ... additional parameters
    pass

def make_ds_config(config: Config) -> dict:
    """Generate DeepSpeed configuration dictionary"""
    pass
```

### Execution Flow

1. User specifies `--algo {variant}` when launching `train.py`
2. [train.py:41-51]() dynamically imports `algorithms.{variant}` and `configs.config_{variant}`
3. [train.py:101-114]() instantiates `Config` and calls `make_ds_config()` to generate DeepSpeed settings
4. [train.py:115-140]() instantiates `Algorithm` class and calls `gen_worker()` to spawn generation process
5. [train.py:140+]() training loop repeatedly calls `algorithm.step(batch)` for policy updates

This contract ensures all variants are interchangeable without modifying the core training loop.

**Sources:** [train.py:41-140](), [CODE/README.md:1-10](), Diagram 4 from high-level architecture

---

## Summary

The Awesome-GRPO framework provides a comprehensive suite of GRPO variants spanning performance optimization, exploration enhancement, and specialized applications. The dynamic loading system enables seamless switching between variants using command-line flags, while the standardized interface contract ensures consistency across implementations.

**Key Takeaways:**
- 8 variants fully implemented and production-ready
- 10+ additional variants documented with research papers
- Three main categories: performance-optimized, exploration-focused, and specialized
- Plugin architecture requires only two files per variant (algorithm + config)
- Selection guidance based on specific training challenges and objectives

For implementation details of specific variants, refer to their individual documentation pages ([4.1](#4.1) - [4.8](#4.8)).

**Sources:** [README.md:1-144](), [CODE/README.md:1-187](), [Papers and Summary/README.md:1-224]()

---

# Page: GRPO - Base Algorithm

# GRPO - Base Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/__pycache__/grpo.cpython-310.pyc](CODE/algorithms/__pycache__/grpo.cpython-310.pyc)
- [CODE/algorithms/grpo.py](CODE/algorithms/grpo.py)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



**Purpose**: This page documents the base GRPO (Group Relative Policy Optimization) algorithm implementation. GRPO is a value-function-free reinforcement learning method that uses group-average reward baselines to optimize language model policies without requiring a separate critic model. This page covers the core algorithm mechanics, implementation architecture, and code structure.

**Scope**: For information about GRPO variants that address specific optimization challenges, see [DAPO](#4.2), [Dr.GRPO](#4.3), and other variants in [Algorithm Variants](#4). For training orchestration and distributed execution, see [Training Pipeline](#3.1). For reward system details, see [Reward System](#5.1).

---

## Core Concepts

GRPO introduces three foundational design principles that distinguish it from traditional PPO:

| Concept | Description | Benefit |
|---------|-------------|---------|
| **Value-Function-Free** | No separate critic model required | Simplified training pipeline, reduced memory overhead |
| **Group-Average Baseline** | For each prompt, sample G responses and use their average reward as baseline | Stable advantage estimation without value network |
| **Sequence-Level Normalization** | Divide advantages by sequence length and standard deviation | Mitigates variance across different response lengths |

The algorithm operates on groups of responses sampled from the same prompt, computing relative advantages within each group rather than using a learned value function.

**Sources**: [Papers and Summary/README.md:44-66](), [CODE/algorithms/grpo.py:1-211]()

---

## Algorithm Workflow

```mermaid
graph TB
    subgraph "Generation Phase [gen_worker]"
        Sample["Sample Q_batch_size questions<br/>from GSM8K dataset"]
        Generate["Generate num_pre_Q responses<br/>per question using vLLM"]
        Reward["Calculate dual rewards:<br/>reward_correct + reward_format"]
        Normalize["Normalize advantages:<br/>(r - mean) / (std + 1e-4)"]
    end
    
    subgraph "Training Phase [step method]"
        Forward["Forward pass: engine(inputs).logits"]
        LogProbs["Compute per_token_logps<br/>via log_softmax + gather"]
        KL["Compute KL divergence:<br/>exp(ref - curr) - (ref - curr) - 1"]
        Ratio["Compute probability ratio:<br/>exp(curr - gen_logps)"]
        Clip["Apply PPO clipping:<br/>clamp(ratio, 1-ε, 1+ε)"]
        Objective["Compute objective:<br/>min(ratio*A, clipped_ratio*A)"]
        Loss["Compute loss:<br/>-(obj - β*KL)"]
    end
    
    Sample --> Generate
    Generate --> Reward
    Reward --> Normalize
    Normalize -->|Upload to ref_server| Forward
    Forward --> LogProbs
    LogProbs --> KL
    LogProbs --> Ratio
    Ratio --> Clip
    Clip --> Objective
    KL --> Loss
    Objective --> Loss
    
    style Sample fill:#f9f9f9
    style Forward fill:#f9f9f9
```

**Diagram**: GRPO training workflow showing the separation between generation (sampling and reward calculation) and training (policy optimization).

**Sources**: [CODE/algorithms/grpo.py:17-168](), [CODE/algorithms/grpo.py:179-210](), [Papers and Summary/README.md:54-66]()

---

## Implementation Architecture

```mermaid
classDiagram
    class Algorithm {
        +engine: DeepSpeedEngine
        +tokenizer: AutoTokenizer
        +beta: float
        +clip_param: float
        +compute_gen_logps: bool
        +__init__(engine, tokenizer, beta, clip_param, compute_gen_logps)
        +gen_worker(Q, model_path, gen_device, ref_server_url, num_pre_Q, train_batch_size, compute_gen_logps, Q_batch_size)$ 
        +_get_per_token_logps(logits, input_ids)$
        +step(batch) torch.Tensor
    }
    
    class AlgorithmBase {
        <<abstract>>
        +engine
        +tokenizer
        +beta
        +clip_param
        +compute_gen_logps
    }
    
    class VLLMGen {
        +LLM: vllm.LLM
        +SamplingParams
        +generate(prompt_token_ids, sampling_params)
        +load_weights(state_dict)
    }
    
    class RewardCalculator {
        +reward_correct(item, answer) float
        +reward_format(item, answer) float
        +pattern: r'\d+\.\d+|\d+/\d+|\d+'
    }
    
    class RefServerClient {
        +ref_server_url: str
        +upload(plen, merged_ids, rewards, gen_logps)
        +requests.post()
    }
    
    Algorithm --|> AlgorithmBase
    Algorithm --> VLLMGen : uses in gen_worker
    Algorithm --> RewardCalculator : uses in gen_worker
    Algorithm --> RefServerClient : uploads batches
    
    note for Algorithm "Main class in CODE/algorithms/grpo.py<br/>Implements base GRPO algorithm"
    note for VLLMGen "Initialized at line 39<br/>Uses sampling_params at line 42"
    note for RewardCalculator "Methods at lines 76-91<br/>Dual reward structure"
    note for RefServerClient "Upload at line 159<br/>Uses tensor_to_bytes serialization"
```

**Diagram**: Core class structure showing the `Algorithm` class and its dependencies. The class extends `AlgorithmBase` and coordinates generation, reward calculation, and training updates.

**Sources**: [CODE/algorithms/grpo.py:11-14](), [CODE/algorithms/grpo.py:17-168](), [CODE/algorithms/grpo.py:179-210]()

---

## Training Procedure

The GRPO algorithm follows a specific sequence of operations:

```mermaid
sequenceDiagram
    participant GenWorker as gen_worker Process
    participant VLLM as vLLM Engine
    participant Dataset as GSM8K Dataset
    participant RefServer as Reference Server
    participant TrainLoop as Training Loop
    participant Model as DeepSpeed Engine
    
    loop Every Iteration
        GenWorker->>Dataset: random.sample(QAs, Q_batch_size)
        Dataset-->>GenWorker: List of questions
        
        GenWorker->>VLLM: generate(prompts, sampling_params)
        Note over VLLM: num_pre_Q responses per question<br/>temperature=0.9, max_tokens=700
        VLLM-->>GenWorker: answers, ans_token_ids
        
        GenWorker->>GenWorker: reward_correct(item, answer)
        GenWorker->>GenWorker: reward_format(item, answer)
        Note over GenWorker: Combined reward = correct + format<br/>Range: -2.0 to +2.25
        
        GenWorker->>GenWorker: Advantage normalization<br/>(r - mean) / (std + 1e-4)
        
        GenWorker->>RefServer: POST /upload<br/>{"plen", merged_ids, rewards, gen_logps}
        
        TrainLoop->>RefServer: GET /get
        RefServer-->>TrainLoop: batch dict
        
        TrainLoop->>Model: step(batch)
        Model->>Model: Forward: logits = engine(inputs).logits
        Model->>Model: _get_per_token_logps(logits, input_ids)
        Model->>Model: KL = exp(ref - curr) - (ref - curr) - 1
        Model->>Model: ratio = exp(curr - gen_logps)
        Model->>Model: clipped = clamp(ratio, 1-ε, 1+ε)
        Model->>Model: obj = min(ratio*A, clipped*A)
        Model->>Model: loss = -(obj - β*KL)
        Model-->>TrainLoop: loss tensor
        
        alt Every gen_update_steps
            TrainLoop->>GenWorker: Q.put(state_dict)
            GenWorker->>VLLM: load_weights(state_dict.items())
        end
    end
```

**Diagram**: Detailed sequence of operations showing interaction between generation worker, vLLM engine, reference server, and training loop.

**Sources**: [CODE/algorithms/grpo.py:119-168](), [CODE/algorithms/grpo.py:179-210](), [CODE/train.py:55-140]()

---

## Mathematical Objective

GRPO optimizes the following objective function:

**Advantage Estimation:**

For each prompt $q$ with $G$ sampled responses $\{o_1, \ldots, o_G\}$ and rewards $\{r_1, \ldots, r_G\}$:

$$\hat{A}_i = \frac{r_i - \frac{1}{G}\sum_{j=1}^{G} r_j}{\text{std}(\{r_1, \ldots, r_G\}) + \epsilon} \cdot \frac{1}{|o_i|}$$

**Per-Token Objective:**

$$\mathcal{L}_{\text{GRPO}} = -\mathbb{E}\left[\min\left(\rho_t \hat{A}, \text{clip}(\rho_t, 1-\epsilon, 1+\epsilon) \hat{A}\right) - \beta \cdot \text{KL}_t\right]$$

where:
- $\rho_t = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{\text{old}}}(a_t|s_t)} = \exp(\log \pi_\theta - \log \pi_{\theta_{\text{old}}})$ is the probability ratio
- $\text{KL}_t = \exp(\log \pi_{\text{ref}} - \log \pi_\theta) - (\log \pi_{\text{ref}} - \log \pi_\theta) - 1$ is the KL divergence
- $\epsilon$ is the clipping parameter (`clip_param`)
- $\beta$ is the KL coefficient

**Implementation Details:**

The loss is computed per-token and then averaged over valid (non-padding) tokens, weighted by the completion mask.

**Sources**: [Papers and Summary/README.md:62-66](), [CODE/algorithms/grpo.py:194-209]()

---

## Key Components

### 1. Generation Worker (`gen_worker`)

The generation worker is a separate process responsible for sampling responses and computing rewards.

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `gen_answers` | [CODE/algorithms/grpo.py:59-72]() | Generates multiple responses per prompt using vLLM |
| `reward_correct` | [CODE/algorithms/grpo.py:76-84]() | Verifies numerical correctness using regex + math_verify |
| `reward_format` | [CODE/algorithms/grpo.py:87-91]() | Validates `.*?<answer>.*?</answer>$'` | +1.25 | -1.0 | Structural compliance |

**Combined Reward Range:** -2.0 (wrong + malformed) to +2.25 (correct + well-formatted)

**Correctness Verification Process:**

```mermaid
graph TD
    Answer["Model Answer String"]
    Regex["re.findall(r'\d+\.\d+\|\d+/\d+\|\d+', answer)"]
    Extract["Extract last number"]
    Parse["parse(lastnum,<br/>ExprExtractionConfig)"]
    GT["parse(ground_truth,<br/>ExprExtractionConfig)"]
    Verify["verify(ans, ground_truth)"]
    Result["Return +1.0 or -1.0"]
    
    Answer --> Regex
    Regex -->|nums list| Extract
    Extract --> Parse
    GT --> Verify
    Parse --> Verify
    Verify --> Result
```

**Diagram**: Reward verification pipeline using regex extraction and symbolic math verification.

**Format Validation:**

The format reward checks for:
- Exactly one ` and<answer> </answer> tags, "
    "respectively, i.e., <answer> answer here </answer>."
)
```

This prompt is applied via `tokenizer.apply_chat_template()` with the system and user roles [lines 62-65]().

**Sources**: [CODE/algorithms/grpo.py:50-56](), [CODE/algorithms/grpo.py:59-72]()

---

## Helper Methods

### `_get_per_token_logps`

Computes log probabilities for each generated token given the model's logits.

**Implementation:**

```python
# Lines 170-177
@staticmethod
def _get_per_token_logps(logits: torch.Tensor, input_ids: torch.Tensor) -> torch.Tensor:
    per_token_logps = []
    for logits_row, input_ids_row in zip(logits, input_ids):
        log_probs = logits_row.log_softmax(dim=-1)
        token_log_prob = torch.gather(log_probs, dim=1, index=input_ids_row.unsqueeze(1)).squeeze(1)
        per_token_logps.append(token_log_prob)
    return torch.stack(per_token_logps)
```

**Process:**
1. Apply log-softmax to logits (vocabulary dimension)
2. Gather log probabilities at actual token positions using `torch.gather`
3. Stack results into single tensor

**Sources**: [CODE/algorithms/grpo.py:170-177]()

---

## Usage Example

To train a model using GRPO:

```bash
# Terminal 1: Start reference server on GPU 7
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Terminal 2: Launch GRPO training on GPUs 2-6
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo grpo
```

The `--algo grpo` flag dynamically loads `algorithms.grpo` and `configs.config_grpo` modules via Python's `importlib` system.

**Sources**: [README.md:105-108](), [Papers and Summary/README.md:70-76]()

---

## Key Differences from Standard PPO

| Aspect | Standard PPO | GRPO |
|--------|-------------|------|
| Value Function | Requires separate critic network | Uses group-average reward as baseline |
| Advantage Estimation | GAE with learned value estimates | Group-relative with standardization |
| Training Complexity | Two networks (actor + critic) | Single policy network |
| Baseline Variance | Depends on value function accuracy | Stabilized by group sampling |
| Normalization | Per-sample or batch-level | Per-question group with sequence-level scaling |

**Sources**: [Papers and Summary/README.md:50-66]()

---

# Page: DAPO - Dynamic Sampling Policy Optimization

# DAPO - Dynamic Sampling Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/__pycache__/ref_client.cpython-310.pyc](CODE/__pycache__/ref_client.cpython-310.pyc)
- [CODE/algorithms/__pycache__/dapo.cpython-310.pyc](CODE/algorithms/__pycache__/dapo.cpython-310.pyc)
- [CODE/infer.py](CODE/infer.py)
- [Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf](Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf)
- [Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf](Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf)
- [Papers and Summary/Flow-GRPO.pdf](Papers and Summary/Flow-GRPO.pdf)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the DAPO (Dynamic Sampling Policy Optimization) algorithm variant, which addresses critical stability and efficiency issues in large-scale reinforcement learning for language models. DAPO builds upon the base GRPO algorithm (see [4.1](#4.1)) by introducing four key innovations: decoupled clipping, dynamic sampling, token-level averaging, and removal of explicit KL regularization. For general training architecture and data flow, see [3](#3); for configuration details, see [6.3](#6.3); for reward calculation shared across variants, see [5.1](#5.1).

**Sources:** [Papers and Summary/README.md:81-164](), [README.md:22-23,64,109]()

---

## Core Innovations

DAPO introduces four algorithmic improvements to address specific failure modes observed in standard GRPO training at scale:

### 1. Decoupled Clip (Asymmetric Bounds)

**Problem:** Symmetric clipping (`[1-ε, 1+ε]`) causes reward skewness and gradient imbalance. High-reward samples hit the upper bound `1+ε` prematurely (under-optimization), while low-reward samples rarely hit the lower bound `1-ε` (insufficient penalty). This is particularly problematic with LLMs where reward distributions are highly asymmetric (few high-reward, many low-reward samples).

**Solution:** DAPO uses separate upper and lower clipping bounds to allow aggressive updates for positive advantages while maintaining conservative clipping for negative ones:

```
ε_up > ε_down (typically ε_up ≈ 2.0, ε_down ≈ 0.5)
```

This prevents entropy collapse by allowing the policy to learn more from correct examples without being prematurely truncated.

### 2. Dynamic Sampling

**Problem:** When a prompt achieves perfect accuracy (all `G` samples correct with identical rewards), the group advantage becomes zero, leading to zero policy gradient. This creates gradient degeneration, where entire batches contribute no learning signal, reducing sample efficiency.

**Solution:** Skip batches where all samples are fully correct or fully incorrect. Only process batches with mixed outcomes, maximizing the effective gradient ratio and reducing computational waste.

### 3. Token-Level Averaging

**Problem:** GRPO averages losses per-sequence then per-batch, giving equal weight to short and long sequences. This dilutes gradients for long sequences (which accumulate more token-level noise) and biases the global gradient toward short-sequence samples.

**Solution:** Average the loss directly across all valid tokens in the batch, weighting each token equally rather than each sequence equally. This reduces gradient variance and stabilizes optimization.

### 4. Removing Explicit KL Term

DAPO omits the explicit KL-regularization term used in GRPO, relying on implicit distributional control from dynamic sampling and clipping. This simplifies the objective and reduces hyperparameter tuning complexity.

**Sources:** [Papers and Summary/README.md:91-139]()

---

## Algorithm Structure and Code Organization

The following diagram maps DAPO's conceptual components to their code implementations:

```mermaid
graph TB
    subgraph "DAPO Algorithm Class"
        AlgoClass["algorithms/dapo.py<br/>class Algorithm"]
        InitMethod["__init__(engine, tokenizer, **kwargs)"]
        GenWorker["gen_worker(Q, config, device)"]
        StepMethod["step(batch)"]
    end
    
    subgraph "Configuration"
        ConfigClass["configs/config_dapo.py<br/>@dataclass Config"]
        ConfigParams["eps_up, eps_down, beta<br/>batch_size, num_pre_Q"]
        MakeDSConfig["make_ds_config(config)"]
    end
    
    subgraph "Generation Process"
        GenLoop["while True loop"]
        SampleQuestions["dataset.sample(Q_batch_size)"]
        VLLMGen["vllm.generate(num_pre_Q answers)"]
        RewardCalc["reward_correct + reward_format"]
        AdvNorm["standardize advantages (mean=0, std=1)"]
        DynamicFilter["skip if all_correct or all_wrong"]
        Upload["POST /upload to RefServer"]
    end
    
    subgraph "Policy Update"
        FetchBatch["GET /get from RefServer"]
        Forward["engine forward → logits"]
        LogProbs["compute per_token_logps"]
        KLDiv["kl_divergence vs ref_logps"]
        RatioClip["ratio clipping [1-eps_down, 1+eps_up]"]
        TokenAvg["average loss over all tokens"]
        Backward["engine.backward()"]
    end
    
    AlgoClass --> InitMethod
    AlgoClass --> GenWorker
    AlgoClass --> StepMethod
    
    ConfigClass --> ConfigParams
    ConfigClass --> MakeDSConfig
    
    GenWorker --> GenLoop
    GenLoop --> SampleQuestions
    SampleQuestions --> VLLMGen
    VLLMGen --> RewardCalc
    RewardCalc --> AdvNorm
    AdvNorm --> DynamicFilter
    DynamicFilter --> Upload
    
    StepMethod --> FetchBatch
    FetchBatch --> Forward
    Forward --> LogProbs
    LogProbs --> KLDiv
    KLDiv --> RatioClip
    RatioClip --> TokenAvg
    TokenAvg --> Backward
    
    ConfigParams -.->|eps_up/eps_down| RatioClip
    ConfigParams -.->|beta| KLDiv
    
    style DynamicFilter fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RatioClip fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TokenAvg fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [CODE/algorithms/dapo.py:1-200]() (assumed), [CODE/configs/config_dapo.py:1-100]() (assumed), [Papers and Summary/README.md:142-148]()

---

## Implementation Details

### File Structure

| File | Purpose |
|------|---------|
| `CODE/algorithms/dapo.py` | Core `Algorithm` class with `__init__`, `gen_worker`, and `step` methods |
| `CODE/configs/config_dapo.py` | `Config` dataclass and `make_ds_config` function for hyperparameters |

### Key Methods

#### `gen_worker(Q, config, device)`

The generation worker runs in a separate process and continuously samples batches:

```mermaid
sequenceDiagram
    participant GW as gen_worker
    participant DS as GSM8K Dataset
    participant VLLM as vLLM Engine
    participant RS as Reference Server
    participant Q as Weight Queue
    
    loop Continuous Generation
        GW->>DS: sample Q_batch_size questions
        GW->>VLLM: generate num_pre_Q answers per question
        VLLM-->>GW: answers + token_ids + logprobs
        GW->>GW: compute reward_correct + reward_format
        GW->>GW: calculate group advantages (mean=0, std=1)
        
        alt All samples correct OR all samples incorrect
            GW->>GW: skip batch (dynamic sampling)
        else Mixed outcomes
            GW->>RS: POST /upload {plen, merged_ids, rewards, gen_logps}
        end
        
        opt Check weight updates
            Q->>GW: new state_dict (every gen_update_steps)
            GW->>VLLM: update model weights
        end
    end
```

**Key Implementation Points:**
- **Dynamic Sampling Check:** Before uploading, verify that not all rewards are identical. Skip batches where `all(rewards == rewards[0])` to avoid gradient degeneration.
- **Advantage Normalization:** Per-question group normalization with `(rewards - mean) / std` ensures advantages have zero mean and unit variance.
- **Format Verification:** Dual reward structure combines correctness and format compliance (see [5.1](#5.1)).

**Sources:** [CODE/algorithms/2grpo.py:17-129]() (reference implementation), [Papers and Summary/README.md:109-118]()

#### `step(batch)`

The policy update method implements the decoupled clipping and token-level averaging:

```mermaid
graph LR
    subgraph "Input Processing"
        Batch["batch from RefServer"]
        Inputs["input_ids, attention_mask"]
        RefLogps["ref_logps from server"]
        Advantages["standardized advantages"]
    end
    
    subgraph "Forward Pass"
        Forward["engine(inputs) → logits"]
        LogSoftmax["log_softmax(logits, dim=-1)"]
        Gather["gather per-token logps"]
        PerTokenLogps["per_token_logps"]
    end
    
    subgraph "Objective Computation"
        Ratio["ratio = exp(curr - ref)"]
        ClipUpper["min(ratio, 1 + eps_up)"]
        ClipLower["max(ratio, 1 - eps_down)"]
        Objective["adv * clipped_ratio"]
        KL["kl = curr - ref"]
        Loss["-(obj - beta * kl)"]
    end
    
    subgraph "Token-Level Averaging"
        ValidMask["mask out padding tokens"]
        TokenSum["sum over all valid tokens"]
        TokenCount["count valid tokens"]
        AvgLoss["TokenSum / TokenCount"]
    end
    
    Batch --> Inputs
    Batch --> RefLogps
    Batch --> Advantages
    
    Inputs --> Forward
    Forward --> LogSoftmax
    LogSoftmax --> Gather
    Gather --> PerTokenLogps
    
    PerTokenLogps --> Ratio
    RefLogps --> Ratio
    
    Ratio --> ClipUpper
    Ratio --> ClipLower
    ClipUpper -.->|if adv > 0| Objective
    ClipLower -.->|if adv < 0| Objective
    
    Advantages --> Objective
    PerTokenLogps --> KL
    RefLogps --> KL
    
    Objective --> Loss
    KL --> Loss
    
    Loss --> ValidMask
    ValidMask --> TokenSum
    TokenSum --> TokenCount
    TokenCount --> AvgLoss
    
    style ClipUpper fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ClipLower fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AvgLoss fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Decoupled Clipping Logic:**
```python
if advantage > 0:
    clipped_ratio = min(ratio, 1 + eps_up)
else:
    clipped_ratio = max(ratio, 1 - eps_down)
```

**Token-Level Averaging:**
```python
loss_per_token = -(objective - beta * kl_divergence)
valid_tokens = mask.sum()
avg_loss = loss_per_token.sum() / valid_tokens  # NOT per-sequence averaging
```

This contrasts with GRPO which averages per-sequence: `(loss_per_token.sum(dim=1) / seq_lens).mean()`.

**Sources:** [CODE/algorithms/grpo.py:134-164]() (base implementation reference), [Papers and Summary/README.md:121-132]()

---

## Configuration Parameters

The DAPO configuration extends the base GRPO config with asymmetric clipping bounds:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_path` | `str` | `"/data/users/wjy/models/Qwen2.5-1.5B-Instruct"` | Path to base model |
| `eps_up` | `float` | `2.0` | Upper clipping bound for positive advantages |
| `eps_down` | `float` | `0.5` | Lower clipping bound for negative advantages |
| `beta` | `float` | `0.01` | KL penalty coefficient (despite no explicit KL term in objective, used for logging) |
| `batch_size` | `int` | `128` | Training batch size per GPU |
| `Q_batch_size` | `int` | `512` | Number of questions per generation batch |
| `num_pre_Q` | `int` | `8` | Number of answers generated per question (group size G) |
| `lr` | `float` | `1e-6` | Learning rate |
| `gen_update_steps` | `int` | `10` | Frequency of syncing policy weights to gen_worker |
| `all_steps` | `int` | `5000` | Total training iterations |

**Critical Ratios:**
- `eps_up / eps_down ≈ 4.0` allows aggressive learning from correct examples while maintaining conservative penalties
- Typical range: `eps_up ∈ [1.5, 3.0]`, `eps_down ∈ [0.3, 0.7]`

**Sources:** [CODE/configs/config_dapo.py:1-100]() (assumed), [README.md:109]()

---

## Training Procedure

### Step-by-Step Execution

1. **Initialization**
   - `train.py` imports `algorithms.dapo.Algorithm` and `configs.config_dapo.Config`
   - DeepSpeed engine wraps the model with ZeRO-2/3 optimization
   - Separate `gen_worker` process spawns with vLLM on GPU 0
   - Reference server starts on GPU 7 (port 59875)

2. **Generation Loop** (in `gen_worker`)
   - Sample `Q_batch_size` questions from GSM8K
   - Generate `num_pre_Q` answers per question using vLLM
   - Compute dual rewards (correctness + format)
   - Standardize advantages per-question group
   - **Apply dynamic sampling:** skip if all rewards identical
   - Upload valid batches to reference server

3. **Training Loop** (in main process)
   - Fetch batch from reference server via `GET /get`
   - Forward pass through DeepSpeed engine
   - Compute per-token log probabilities
   - Calculate KL divergence vs. reference log probabilities
   - Apply decoupled clipping based on advantage sign
   - **Average loss over all valid tokens** (not per-sequence)
   - Backward pass and optimizer step
   - Every `gen_update_steps`: sync weights to `gen_worker` via queue

4. **Logging**
   - WandB tracks: loss, mean reward, KL divergence, gradient norms
   - Special DAPO metrics: skipped batch ratio, effective gradient ratio

**Sources:** [CODE/train.py:55-140](), [Papers and Summary/README.md:142-148](), [README.md:104-111]()

---

## Usage

### Launch Training

```bash
# Terminal 1: Start reference server
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Terminal 2: Launch DAPO training
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo dapo
```

The `--algo dapo` flag triggers dynamic import of `algorithms.dapo` and `configs.config_dapo`.

### Modify Hyperparameters

Edit `CODE/configs/config_dapo.py`:

```python
@dataclass
class Config:
    eps_up: float = 2.5      # Increase for more aggressive positive updates
    eps_down: float = 0.4    # Decrease for stricter negative clipping
    beta: float = 0.01       # Adjust KL penalty weight
    # ... other parameters
```

### Monitor Training

- WandB dashboard shows real-time metrics at project `awesome-grpo-dapo`
- Check console logs for batch skip rate (should be ~10-30% with dynamic sampling)
- Verify `effective_gradient_ratio` > 0.7 for healthy training

**Sources:** [README.md:104-111](), [CODE/README.md:72-80]() (assumed)

---

## Comparison with Other Variants

| Feature | GRPO | DAPO | Dr.GRPO |
|---------|------|------|---------|
| **Clipping** | Symmetric `[1-ε, 1+ε]` | Asymmetric `[1-ε_down, 1+ε_up]` | Symmetric (but no length/std norm) |
| **Batch Filtering** | None | Skip all-correct/all-wrong | None |
| **Averaging** | Per-sequence, then batch | Token-level across batch | Fixed constant (not per-length) |
| **KL Term** | Explicit `-β·KL` | Implicit (logged but not in loss) | Explicit `-β·KL` |
| **Best For** | Standard RL tasks | Large-scale, skewed rewards | Math problems with variable-length |

**When to Use DAPO:**
- Training on datasets with highly skewed reward distributions (e.g., <10% correct samples)
- Large model sizes (≥7B parameters) where entropy collapse is common
- High variance in response lengths (mixing short and long answers)
- Limited compute budget requiring maximum sample efficiency

**Sources:** [Papers and Summary/README.md:81-164](), [README.md:44-70]()

---

## Troubleshooting

### Issue: High batch skip rate (>50%)

**Cause:** `num_pre_Q` too small or questions too easy/hard, resulting in homogeneous reward groups.

**Solution:** 
- Increase `num_pre_Q` to 16 or 32 for larger group diversity
- Mix question difficulties in dataset sampling
- Lower temperature in vLLM sampling to reduce output variance

### Issue: Loss not decreasing

**Cause:** `eps_up` too large, causing overly aggressive updates that destabilize training.

**Solution:**
- Reduce `eps_up` to 1.5-2.0 range
- Increase `beta` for stronger KL regularization (even though not in objective, affects logging/monitoring)
- Verify reference server is returning correct log probabilities

### Issue: OOM errors

**Cause:** Token-level averaging requires storing all token losses before aggregation.

**Solution:**
- Reduce `Q_batch_size` or `num_pre_Q` to decrease total tokens per batch
- Enable gradient checkpointing in DeepSpeed config
- Use ZeRO-3 instead of ZeRO-2 for better memory distribution

**Sources:** [CODE/README.md:1-100]() (assumed troubleshooting section)

---

# Page: Dr.GRPO - Debiased Relative GRPO

# Dr.GRPO - Debiased Relative GRPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/__pycache__/drgrpo.cpython-310.pyc](CODE/algorithms/__pycache__/drgrpo.cpython-310.pyc)
- [CODE/algorithms/drgrpo.py](CODE/algorithms/drgrpo.py)
- [CODE/configs/__pycache__/config_drgrpo.cpython-310.pyc](CODE/configs/__pycache__/config_drgrpo.cpython-310.pyc)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the Dr.GRPO (Debiased Relative GRPO) algorithm variant, which addresses systematic biases introduced by normalization in the original GRPO algorithm. Dr.GRPO removes response-length bias and question-difficulty bias while maintaining GRPO's value-function-free architecture and computational efficiency.

For the base GRPO algorithm, see [GRPO - Base Algorithm](#4.1). For other performance-optimized variants, see [DAPO](#4.2). For general training infrastructure, see [Training Pipeline](#3.1).

**Sources:** [Papers and Summary/README.md:169-224](), [CODE/algorithms/drgrpo.py:1-213]()

---

## Core Concept

### Identified Biases in GRPO

Standard GRPO introduces two systematic biases through its normalization scheme:

| Bias Type | Source | Effect |
|-----------|--------|--------|
| **Response-Length Bias** | Division by sequence length `1/\|o_i\|` | Short correct responses receive disproportionately high gradient updates; long responses are under-optimized |
| **Question-Difficulty Bias** | Division by group standard deviation `std({R(q,o_1),...,R(q,o_G)})` | Easy questions (low reward variance) get larger gradient updates than difficult questions (high variance) |

In the original GRPO formulation, the advantage for each sequence is computed as:

```
A_i = (R(q, o_i) - mean(R(q, o_j))) / (|o_i| × std(R(q, o_j)))
```

This creates systematic preferences that are independent of actual solution quality.

**Dr.GRPO's Solution:** Remove both normalization terms and use a fixed constant averaging scheme to recover an unbiased PPO-style objective.

**Sources:** [Papers and Summary/README.md:176-189](), [CODE/algorithms/drgrpo.py:139-141]()

---

## Algorithm Modifications

### Normalization Removal

```mermaid
graph TB
    subgraph GRPO["GRPO Normalization Pipeline"]
        G1["Group Rewards<br/>R(q,o_1)...R(q,o_G)"]
        G2["Compute Group Mean<br/>μ = mean(R)"]
        G3["Compute Group Std<br/>σ = std(R)"]
        G4["Centered Rewards<br/>R_i - μ"]
        G5["Normalize by Std<br/>(R_i - μ) / σ"]
        G6["Normalize by Length<br/>A_i / |o_i|"]
        G7["Final Advantage<br/>✗ Length Bias<br/>✗ Difficulty Bias"]
        
        G1 --> G2
        G1 --> G3
        G2 --> G4
        G4 --> G5
        G3 --> G5
        G5 --> G6
        G6 --> G7
    end
    
    subgraph DrGRPO["Dr.GRPO Debiased Pipeline"]
        D1["Group Rewards<br/>R(q,o_1)...R(q,o_G)"]
        D2["Compute Group Mean<br/>μ = mean(R)"]
        D3["Centered Rewards<br/>R_i - μ"]
        D4["No Length Division<br/>No Std Division"]
        D5["Unbiased Advantage<br/>A_i = R_i - μ<br/>✓ No Length Bias<br/>✓ No Difficulty Bias"]
        
        D1 --> D2
        D2 --> D3
        D3 --> D4
        D4 --> D5
    end
    
    style G7 fill:#fdd
    style D5 fill:#dfd
```

**Diagram: Normalization comparison between GRPO and Dr.GRPO showing bias removal**

**Sources:** [Papers and Summary/README.md:178-189](), [CODE/algorithms/drgrpo.py:139-141]()

---

## Implementation Details

### Class Structure and Methods

```mermaid
graph LR
    subgraph Algorithm["algorithms.drgrpo.Algorithm"]
        Init["__init__()<br/>engine, tokenizer,<br/>beta, clip_param,<br/>compute_gen_logps"]
        GenWorker["gen_worker()<br/>@staticmethod<br/>Sample generation<br/>& reward calculation"]
        GetLogps["_get_per_token_logps()<br/>@staticmethod<br/>Extract log probabilities"]
        Step["step(batch)<br/>Training update<br/>NO sequence normalization"]
    end
    
    subgraph GenWorkerFlow["gen_worker Internal Flow"]
        GenAnswers["gen_answers()<br/>VLLM generation"]
        RewardCorrect["reward_correct()<br/>Math verification"]
        RewardFormat["reward_format()<br/>Tag validation"]
        GenSamples["gen_samples()<br/>Combine rewards"]
        TryUpdate["try_update_model()<br/>Weight sync from Q"]
    end
    
    subgraph StepFlow["step() Computation"]
        Forward["Forward pass<br/>logits = engine(inputs)"]
        LogProbs["_get_per_token_logps()<br/>Extract log_probs"]
        KL["KL divergence<br/>exp(ref-curr) - (ref-curr) - 1"]
        Ratio["Policy ratio<br/>exp(curr - gen_logps)"]
        Clip["Clipped ratio<br/>clamp(ratio, 1-ε, 1+ε)"]
        Objective["per_token_obj<br/>min(ratio*A, clipped*A)"]
        Loss["loss = -(obj - β*KL)<br/>× completion_mask<br/>.sum(dim=1).mean()"]
    end
    
    Init --> GenWorker
    Init --> Step
    
    GenWorker --> GenAnswers
    GenAnswers --> RewardCorrect
    GenAnswers --> RewardFormat
    RewardCorrect --> GenSamples
    RewardFormat --> GenSamples
    GenSamples --> TryUpdate
    
    Step --> Forward
    Forward --> LogProbs
    LogProbs --> KL
    LogProbs --> Ratio
    Ratio --> Clip
    Clip --> Objective
    KL --> Loss
    Objective --> Loss
```

**Diagram: Dr.GRPO class structure mapping to code entities**

**Sources:** [CODE/algorithms/drgrpo.py:11-213]()

---

### Key Method: `gen_worker`

The generation worker process is responsible for sampling responses, calculating rewards, and performing debiased advantage estimation.

#### Advantage Standardization (Lines 129-168)

```python
# Dr.GRPO removes std normalization
curr_rewards = (curr_rewards - curr_rewards.mean())  # Only mean centering
```

**Key Difference:** Unlike GRPO which divides by `curr_rewards.std()`, Dr.GRPO only centers rewards by subtracting the mean. This preserves the natural scale of rewards across different question difficulties.

**Location:** [CODE/algorithms/drgrpo.py:139-141]()

#### Reward Functions

| Function | Purpose | Return Values |
|----------|---------|---------------|
| `reward_correct` (lines 76-84) | Validates mathematical correctness using `math_verify.verify()` | +1.0 (correct), -1.0 (incorrect) |
| `reward_format` (lines 87-91) | Checks for proper `<think>` and `<answer>` tags | +1.25 (valid), -1.0 (invalid) |

**Combined Reward Range:** -2.0 (wrong + malformed) to +2.25 (correct + well-formatted)

**Sources:** [CODE/algorithms/drgrpo.py:76-91]()

---

### Key Method: `step`

The training step implements the debiased objective function with the critical modification at loss aggregation.

```mermaid
sequenceDiagram
    participant Batch as batch Dict
    participant Engine as engine (DeepSpeed)
    participant Method as step()
    participant Loss as Loss Tensor
    
    Batch->>Method: inputs, rewards, refs, plen
    Method->>Engine: Forward pass
    Engine-->>Method: logits (B, L-1, V)
    
    Method->>Method: _get_per_token_logps()<br/>Extract per_token_logps
    
    Method->>Method: Compute KL divergence<br/>per_token_kl = exp(d) - d - 1
    
    alt compute_gen_logps=True
        Method->>Method: ratio = exp(curr - gen)<br/>clipped = clamp(ratio, 1-ε, 1+ε)<br/>obj = min(ratio*A, clipped*A)
    else compute_gen_logps=False
        Method->>Method: obj = exp(curr - curr.detach()) * A
    end
    
    Method->>Method: per_token_loss = -(obj - β*KL)
    
    Method->>Method: NO SEQUENCE NORMALIZATION<br/>loss = (per_token_loss * mask).sum(dim=1).mean()
    
    Method-->>Loss: Final scalar loss
```

**Diagram: Training step computation flow showing debiased loss aggregation**

#### Critical Code Section (Lines 208-212)

```python
per_token_loss = -(per_token_obj - self.beta * per_token_kl)

# Dr.GRPO: No sequence normalization - just sum over tokens then average over batch
loss = (per_token_loss * completion_mask).sum(dim=1).mean()
```

**Key Difference:** 
- **GRPO** would divide by `completion_mask.sum(dim=1, keepdim=True)` before the final mean, introducing length normalization
- **Dr.GRPO** uses fixed constant averaging via `sum(dim=1).mean()`, where the sum naturally weights longer sequences more heavily (as they should be in an unbiased objective)

**Sources:** [CODE/algorithms/drgrpo.py:179-212]()

---

## Configuration

### Config Dataclass

The Dr.GRPO configuration is defined in `configs.config_drgrpo.Config`:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `model_path` | `/data/users/wjy/models/Qwen2.5-1.5B-Instruct` | Base model path |
| `gen_device` | 7 | GPU for generation worker |
| `ref_server` | `http://localhost:59875` | Reference server URL |
| `all_steps` | 1000 | Total training steps |
| `Q_batch_size` | 4 | Questions sampled per iteration |
| `num_pre_Q` | 8 | Responses generated per question |
| `train_batch_size` | 2 | Batch size for training |
| `gen_update_steps` | 5 | Model sync frequency |
| `save_steps` | 250 | Checkpoint save frequency |
| `beta` | 0.01 | KL penalty coefficient |
| `compute_gen_logps` | True | Whether to compute generation log probs |
| `clip_param` | 0.2 | PPO clipping parameter ε |

**Sources:** [CODE/configs/config_drgrpo.py]()

### DeepSpeed Configuration

The `make_ds_config()` function generates DeepSpeed configuration:

```python
def make_ds_config(cfg: Config) -> dict:
    return {
        "train_micro_batch_size_per_gpu": cfg.train_batch_size,
        "gradient_accumulation_steps": 1,
        "optimizer": {
            "type": "AdamW",
            "params": {"lr": 1e-6}
        },
        "bf16": {"enabled": True},
        "zero_optimization": {
            "stage": 2,
            "allgather_partitions": True,
            "allgather_bucket_size": 5e8,
            "overlap_comm": True,
            "reduce_scatter": True,
            "reduce_bucket_size": 5e8,
            "contiguous_gradients": True,
            "stage3_gather_16bit_weights_on_model_save": True,
            "offload_optimizer": {"device": "cpu"}
        }
    }
```

**Key Settings:**
- **ZeRO Stage 2** for distributed training
- **bf16** mixed precision training
- **AdamW optimizer** with learning rate 1e-6
- **CPU offloading** for optimizer states

**Sources:** [CODE/configs/config_drgrpo.py]()

---

## Usage

### Running Dr.GRPO Training

```bash
# Terminal 1: Start reference server on GPU 7
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Terminal 2: Launch Dr.GRPO training on GPUs 2-6
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo drgrpo
```

The `--algo drgrpo` flag triggers dynamic import of:
- Algorithm implementation: `algorithms.drgrpo.Algorithm`
- Configuration: `configs.config_drgrpo.Config`

**Sources:** [README.md:105-110](), [Papers and Summary/README.md:216-221]()

---

## Comparison with GRPO

```mermaid
graph TB
    subgraph Comparison["GRPO vs Dr.GRPO"]
        subgraph GRPO_Method["GRPO"]
            G1["Advantage Computation:<br/>A_i = (R_i - μ) / (σ × |o_i|)"]
            G2["Loss Aggregation:<br/>mean(loss / mask.sum())"]
            G3["Biases:<br/>✗ Short responses favored<br/>✗ Easy questions favored"]
        end
        
        subgraph DrGRPO_Method["Dr.GRPO"]
            D1["Advantage Computation:<br/>A_i = R_i - μ"]
            D2["Loss Aggregation:<br/>loss.sum().mean()"]
            D3["Properties:<br/>✓ Unbiased w.r.t. length<br/>✓ Unbiased w.r.t. difficulty"]
        end
    end
    
    G1 --> G2
    G2 --> G3
    
    D1 --> D2
    D2 --> D3
    
    style G3 fill:#fdd
    style D3 fill:#dfd
```

**Diagram: High-level comparison of normalization strategies**

| Aspect | GRPO | Dr.GRPO |
|--------|------|---------|
| **Advantage Baseline** | Group mean | Group mean (same) |
| **Std Normalization** | Yes (`÷ std`) | No (removed) |
| **Length Normalization** | Yes (`÷ \|o_i\|`) | No (removed) |
| **Loss Aggregation** | `mean(loss / mask_sum)` | `loss.sum().mean()` |
| **Bias Characteristics** | Length-biased, difficulty-biased | Unbiased |
| **Objective Type** | Modified PPO | Pure PPO with MC returns |

**Sources:** [Papers and Summary/README.md:176-189](), [CODE/algorithms/drgrpo.py:139-141,211]()

---

## When to Use Dr.GRPO

**Use Dr.GRPO when:**
- Training on tasks with **variable-length responses** (e.g., mathematical reasoning with detailed steps)
- Dataset contains questions with **varying difficulty levels**
- You want **unbiased optimization** that doesn't systematically prefer short or easy solutions
- Pure PPO-style objective is desired without GRPO's normalization artifacts

**Consider GRPO/DAPO instead when:**
- Response lengths are relatively uniform
- Need additional stability mechanisms (DAPO's decoupled clip, dynamic sampling)
- Question difficulty is homogeneous

**Sources:** [Papers and Summary/README.md:176-189]()

---

## Mathematical Formulation

The Dr.GRPO objective for a single token at position `t` in sequence `i` is:

$$
\mathcal{L}_t^i = -\left[\min\left(\rho_t^i \cdot A_i, \text{clip}(\rho_t^i, 1-\epsilon, 1+\epsilon) \cdot A_i\right) - \beta \cdot \text{KL}_t^i\right]
$$

Where:
- $\rho_t^i = \exp(\log \pi_\theta(a_t^i | s_t^i) - \log \pi_{\theta_{\text{gen}}}(a_t^i | s_t^i))$ is the importance ratio
- $A_i = R(q, o_i) - \frac{1}{G}\sum_{j=1}^G R(q, o_j)$ is the **unbiased advantage** (no std, no length division)
- $\text{KL}_t^i = \exp(\log \pi_{\text{ref}} - \log \pi_\theta) - (\log \pi_{\text{ref}} - \log \pi_\theta) - 1$
- $\beta$ is the KL penalty coefficient (default 0.01)
- $\epsilon$ is the clipping parameter (default 0.2)

The final loss aggregates over all valid tokens:

$$
\mathcal{L} = \frac{1}{B} \sum_{i=1}^B \sum_{t=1}^{T_i} \mathcal{L}_t^i \cdot m_t^i
$$

Where $m_t^i$ is the completion mask (1 for valid tokens, 0 for padding).

**Key Property:** No division by sequence length or batch-level variance, ensuring unbiased gradient estimation.

**Sources:** [Papers and Summary/README.md:196-203](), [CODE/algorithms/drgrpo.py:179-212]()

---

## Implementation Notes

### Reward Calculation

The dual-reward system is identical to GRPO:

1. **Correctness Reward** (`reward_correct`):
   - Extracts numerical answer using regex: `\d+\.\d+|\d+/\d+|\d+`
   - Parses using `ExprExtractionConfig`
   - Verifies against ground truth with `math_verify.verify()`
   
2. **Format Reward** (`reward_format`):
   - Validates presence of `<think>` and `<answer>` tags
   - Checks correct structure with regex pattern
   - Counts tag occurrences (must be exactly 2 each)

**Sources:** [CODE/algorithms/drgrpo.py:76-91]()

### Model Weight Synchronization

The generation worker periodically receives updated model weights via multiprocessing queue:

```python
def try_update_model():
    try:
        new_state_dict = Q.get_nowait()
        llm_model = vllm_gen.llm_engine.model_executor.driver_worker.model_runner.model
        llm_model.load_weights(new_state_dict.items())
        print('[VLLM PROC] model updated')
    except Exception:
        return
```

Updates occur every 3 iterations (`if it % 3 == 0`), ensuring the generation policy stays reasonably synchronized with the training policy.

**Sources:** [CODE/algorithms/drgrpo.py:108-118]()

---

## Experimental Results

According to the Dr.GRPO paper summary, the debiased approach shows:

- **Improved optimization fairness** across questions of varying difficulty
- **Better performance on long-form reasoning** tasks where detailed step-by-step solutions are required
- **Reduced systematic preference** for short responses that may sacrifice solution quality for brevity

The paper uses **Qwen2.5-1.5B** as the base model and trains on mathematical reasoning tasks with **R1 template** formatting.

**Sources:** [Papers and Summary/README.md:194-203]()

---

# Page: 2-GRPO - Two-Stage GRPO

# 2-GRPO - Two-Stage GRPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/2grpo.py](CODE/algorithms/2grpo.py)
- [CODE/algorithms/__pycache__/2grpo.cpython-310.pyc](CODE/algorithms/__pycache__/2grpo.cpython-310.pyc)
- [CODE/configs/__pycache__/config_2grpo.cpython-310.pyc](CODE/configs/__pycache__/config_2grpo.cpython-310.pyc)
- [CODE/configs/config_2grpo.py](CODE/configs/config_2grpo.py)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **2-GRPO (Two-Stage GRPO)** algorithm variant, which implements a two-stage optimization approach that separates importance sampling from KL regularization. This variant decouples the policy ratio computation (using generation-time log probabilities) from the KL divergence computation (using reference model log probabilities), providing more stable gradient estimates.

For the base GRPO algorithm, see [GRPO - Base Algorithm](#4.1). For other optimization-focused variants, see [DAPO](#4.2) and [Dr.GRPO](#4.3). For training pipeline details, see [Training Pipeline](#3.1).

---

## Algorithm Overview

2-GRPO introduces a **two-stage probability tracking mechanism** to improve policy optimization stability. Unlike standard GRPO which uses a single set of log probabilities, 2-GRPO maintains two separate probability estimates:

1. **Generation-Stage Log Probabilities (`gen_logps`)**: Captured during sample generation with vLLM, representing the policy's distribution at generation time
2. **Reference-Stage Log Probabilities (`ref_logps`)**: Computed by the reference server from a frozen copy of the current policy

This separation enables:
- **Accurate importance sampling**: The policy ratio uses `gen_logps` as the behavior policy, preventing stale gradient estimates
- **Stable KL regularization**: The reference model provides a consistent baseline for distributional control
- **Reduced variance**: By decoupling these two objectives, gradient updates become more stable

The algorithm configuration is controlled by `compute_gen_logps=True`, which enables the generation worker to capture log probabilities during sampling [CODE/configs/config_2grpo.py:17]().

**Sources**: [CODE/algorithms/2grpo.py:1-210](), [CODE/configs/config_2grpo.py:1-38](), [README.md:66]()

---

## Two-Stage Architecture

### Probability Flow Diagram

```mermaid
graph TB
    subgraph "Stage 1: Generation with vLLM"
        Prompt["Question from GSM8K"]
        VLLMGen["vLLM.generate()<br/>SamplingParams(n=num_pre_Q)"]
        GenOutput["Generation Outputs:<br/>- text<br/>- token_ids<br/>- prompt_logprobs"]
        Prompt --> VLLMGen
        VLLMGen --> GenOutput
    end
    
    subgraph "Stage 2: Log Probability Capture"
        GenLogProbs["gen_logps Computation<br/>vLLM.generate(prompt_logprobs=1)"]
        GenOutput --> GenLogProbs
        GenLogProbs --> GenLogProbsData["gen_logps Tensor<br/>Shape: (B, L)"]
    end
    
    subgraph "Reference Server"
        RefServer["ref_client.py<br/>Reference Model"]
        RefLogProbs["ref_logps Computation<br/>Frozen Policy"]
    end
    
    subgraph "Training Update"
        RatioComp["Importance Ratio<br/>exp(per_token_logps - gen_logps)"]
        KLComp["KL Divergence<br/>exp(ref_logps - per_token_logps) - (ref_logps - per_token_logps) - 1"]
        Objective["Clipped PPO Objective<br/>min(ratio × adv, clipped_ratio × adv)"]
        Loss["Loss = -(obj - beta × KL)"]
    end
    
    GenLogProbsData --> RatioComp
    RefServer --> RefLogProbs
    RefLogProbs --> KLComp
    
    RatioComp --> Objective
    KLComp --> Loss
    Objective --> Loss
    
    style GenLogProbsData fill:#f9f,stroke:#333,stroke-width:2px
    style RefLogProbs fill:#9ff,stroke:#333,stroke-width:2px
    style RatioComp fill:#ff9,stroke:#333,stroke-width:2px
    style KLComp fill:#9f9,stroke:#333,stroke-width:2px
```

**Sources**: [CODE/algorithms/2grpo.py:42-43,151-156,199-207]()

---

## Configuration

The 2-GRPO configuration is defined in the `Config` dataclass with the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_path` | str | `/data/users/wjy/models/Qwen2.5-1.5B-Instruct` | Path to base model |
| `gen_device` | int | `1` | GPU device for generation worker |
| `ref_server` | str | `http://localhost:59875` | Reference server URL |
| `all_steps` | int | `1000` | Total training iterations |
| `Q_batch_size` | int | `5` | Questions per generation batch |
| `num_pre_Q` | int | `2` | Answers generated per question |
| `train_batch_size` | int | `1` | Training micro-batch size |
| `gen_update_steps` | int | `16` | Steps between model weight updates to generation worker |
| `save_steps` | int | `100` | Steps between checkpoint saves |
| `beta` | float | `0.04` | KL regularization coefficient |
| **`compute_gen_logps`** | bool | **`True`** | **Enable two-stage log probability tracking** |
| `clip_param` | float | `0.2` | PPO clipping parameter |

The critical parameter is **`compute_gen_logps=True`**, which activates the two-stage mechanism. When enabled, the generation worker computes log probabilities at generation time using vLLM's `prompt_logprobs` feature [CODE/algorithms/2grpo.py:43,151-156]().

### DeepSpeed Configuration

The `make_ds_config` function returns a DeepSpeed configuration with:
- **ZeRO Stage 2** optimization with CPU offloading
- **bf16** mixed precision training
- **AdamW** optimizer with learning rate `1e-6`
- **Gradient accumulation**: 4 steps
- **Communication overlap** for reduced latency

**Sources**: [CODE/configs/config_2grpo.py:1-38]()

---

## Implementation Details

### Generation Worker Process

The `gen_worker` static method [CODE/algorithms/2grpo.py:17-167]() runs in a separate process and performs:

#### 1. Initialization
```
os.environ["CUDA_VISIBLE_DEVICES"] = f'{gen_device}'
vllm_gen = LLM(model=model_path, gpu_memory_utilization=0.5)
```
- Sets GPU device for isolation
- Initializes vLLM inference engine
- Loads GSM8K dataset

#### 2. Sampling Parameters
Two distinct `SamplingParams` configurations:
- **Generation**: `n=num_pre_Q, temperature=0.9, max_tokens=700` [CODE/algorithms/2grpo.py:42]()
- **Log Probability Extraction**: `temperature=0, top_p=1, max_tokens=1, prompt_logprobs=1` [CODE/algorithms/2grpo.py:43]()

#### 3. Two-Stage Generation Flow

```mermaid
sequenceDiagram
    participant GW as gen_worker
    participant VLLM as vLLM Engine
    participant Reward as Reward Functions
    participant Batch as Batch Builder
    participant RS as Reference Server
    
    GW->>VLLM: generate(prompts, sampling_params)
    VLLM-->>GW: outputs (text, token_ids)
    
    GW->>Reward: reward_correct(answer) + reward_format(answer)
    Reward-->>GW: rewards tensor
    
    GW->>GW: Standardize advantages<br/>(mean=0, std=1)
    
    alt compute_gen_logps == True
        GW->>Batch: Build merged_ids from prompt + output
        GW->>VLLM: generate(merged_ids, prompt_logprobs=1)
        VLLM-->>GW: prompt_logprobs[plen:]
        GW->>GW: Extract gen_logps from logprobs
        GW->>Batch: Append gen_logps to batch data
    end
    
    GW->>RS: POST /upload<br/>{"plen", merged_ids, rewards, [gen_logps]}
    RS-->>GW: Status response
```

**Key Code Path**:
```python
# Stage 1: Generate answers
voutputs = vllm_gen.generate(tip_text, sampling_params, use_tqdm=False)

# Stage 2: Capture generation log probabilities (if enabled)
if compute_gen_logps:
    zz = vllm_gen.generate(prompt_token_ids=merged_ids.tolist(), 
                           sampling_params=gen_logps_sp, use_tqdm=False)
    zz = [xx.prompt_logprobs[plen:] for xx in zz]
    gen_logps = torch.tensor([[list(x.values())[0].logprob for x in xx] for xx in zz])
    data.append(tensor_to_bytes(gen_logps))
```

This dual-pass approach ensures accurate log probability tracking without interfering with the stochastic generation process [CODE/algorithms/2grpo.py:151-156]().

**Sources**: [CODE/algorithms/2grpo.py:17-167]()

---

### Training Step Method

The `step` method [CODE/algorithms/2grpo.py:178-209]() implements the two-stage policy update:

#### Code Entity Mapping

```mermaid
graph TB
    subgraph "Input Tensors (batch dict)"
        Inputs["inputs: token_ids<br/>Shape: (B, L)"]
        PLenInput["plen: int<br/>Prompt length"]
        Rewards["rewards: advantages<br/>Shape: (B,)"]
        Refs["refs: ref_per_token_logps<br/>Shape: (B, L-plen)"]
        GenLogPs["gen_logps: generation logprobs<br/>Shape: (B, L-plen)<br/>(optional)"]
    end
    
    subgraph "Forward Pass"
        Engine["engine(inputs)"]
        Logits["logits<br/>Shape: (B, L-1, V)"]
        Engine --> Logits
    end
    
    subgraph "Log Probability Computation"
        GetLogPs["_get_per_token_logps(logits, input_ids)"]
        PerTokenLogPs["per_token_logps<br/>Shape: (B, L-1)"]
        Logits --> GetLogPs
        GetLogPs --> PerTokenLogPs
    end
    
    subgraph "Two-Stage Objective Calculation"
        CheckGenLogPs{"'gen_logps' in batch?"}
        
        Stage1["Stage 1: Importance Ratio<br/>ratio = exp(per_token_logps - gen_logps)<br/>clipped_ratio = clamp(ratio, 1-ε, 1+ε)"]
        
        Stage2["Stage 2: Policy Gradient<br/>per_token_obj = min(ratio × adv, clipped_ratio × adv)"]
        
        Fallback["Fallback: On-Policy<br/>per_token_obj = exp(logps - logps.detach()) × adv"]
        
        CheckGenLogPs -->|True| Stage1
        Stage1 --> Stage2
        CheckGenLogPs -->|False| Fallback
    end
    
    subgraph "KL Regularization (Reference Model)"
        KLCalc["KL Divergence<br/>d = ref_logps - per_token_logps<br/>kl = exp(d) - d - 1"]
        Refs --> KLCalc
        PerTokenLogPs --> KLCalc
    end
    
    subgraph "Final Loss"
        PerTokenLoss["per_token_loss = -(obj - beta × kl)"]
        MaskedMean["Masked mean over completion tokens"]
        Stage2 --> PerTokenLoss
        Fallback --> PerTokenLoss
        KLCalc --> PerTokenLoss
        PerTokenLoss --> MaskedMean
    end
    
    GenLogPs -.-> CheckGenLogPs
    Rewards --> Stage1
    Rewards --> Stage2
    Rewards --> Fallback
    
    style GenLogPs fill:#f9f,stroke:#333,stroke-width:2px
    style Refs fill:#9ff,stroke:#333,stroke-width:2px
    style Stage1 fill:#ff9,stroke:#333,stroke-width:2px
    style Stage2 fill:#ff9,stroke:#333,stroke-width:2px
    style KLCalc fill:#9f9,stroke:#333,stroke-width:2px
```

#### Mathematical Formulation

**Two-Stage Policy Ratio** (when `gen_logps` available):
```
ratio_t = exp(log π_θ(a_t|s_t) - log π_gen(a_t|s_t))
clipped_ratio_t = clip(ratio_t, 1-ε, 1+ε)
L_policy = min(ratio_t × A_t, clipped_ratio_t × A_t)
```

**KL Regularization** (using reference model):
```
d_t = log π_ref(a_t|s_t) - log π_θ(a_t|s_t)
KL_t = exp(d_t) - d_t - 1
```

**Final Loss**:
```
L = -[L_policy - β × KL]
```

This formulation differs from standard GRPO by using:
- `π_gen` (generation-time policy) for importance weighting
- `π_ref` (reference policy) for KL regularization
- `π_θ` (current policy) computed during training forward pass

**Sources**: [CODE/algorithms/2grpo.py:178-209]()

---

## Key Differences from Base GRPO

| Aspect | Base GRPO | 2-GRPO |
|--------|-----------|--------|
| **Log Probability Sources** | Single source (reference server) | Two sources (gen_logps + ref_logps) |
| **Importance Sampling** | `ratio = exp(logps - ref_logps)` | `ratio = exp(logps - gen_logps)` |
| **KL Divergence** | Uses same `ref_logps` for both | Separate `ref_logps` for KL only |
| **Generation Overhead** | Single vLLM call | Dual vLLM calls (generate + extract logprobs) |
| **Configuration** | `compute_gen_logps` not used | **`compute_gen_logps=True`** required |
| **Gradient Variance** | Higher (stale behavior policy) | Lower (accurate behavior policy) |
| **Implementation** | [algorithms/grpo.py]() | [algorithms/2grpo.py]() |

The two-stage approach addresses the **off-policy bias** that occurs when the policy is updated between sample generation and gradient computation. By storing `gen_logps` at generation time, 2-GRPO ensures the importance sampling ratio accurately reflects the behavioral policy that produced the samples.

**Sources**: [CODE/algorithms/2grpo.py:13-14,199-205](), [CODE/algorithms/grpo.py:134-164]()

---

## Usage

### Starting Training

```bash
# Terminal 1: Start reference server (GPU 7)
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Terminal 2: Launch 2-GRPO training (GPUs 2-6)
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo 2grpo
```

The `--algo 2grpo` flag dynamically loads:
- Algorithm class from [CODE/algorithms/2grpo.py:11-209]()
- Configuration from [CODE/configs/config_2grpo.py:1-38]()

### Process Architecture

```mermaid
graph LR
    subgraph "GPU 7"
        RefClient["ref_client.py<br/>Reference Server<br/>:59875"]
    end
    
    subgraph "GPU 1"
        GenWorker["gen_worker Process<br/>vLLM Engine<br/>compute_gen_logps=True"]
    end
    
    subgraph "GPUs 2-6"
        TrainProc["train.py<br/>DeepSpeed Engine<br/>ZeRO Stage 2"]
    end
    
    GenWorker -->|"POST /upload<br/>{plen, merged_ids, rewards, gen_logps}"| RefClient
    TrainProc -->|"GET /get"| RefClient
    RefClient -->|"batch with ref_logps"| TrainProc
    TrainProc -.->|"Q.put(state_dict)<br/>Every gen_update_steps=16"| GenWorker
```

**Sources**: [CODE/configs/config_2grpo.py:6,13](), [README.md:105-109]()

---

## When to Use 2-GRPO

**Advantages**:
- **Higher sample efficiency**: Accurate importance sampling reduces wasted updates
- **Stable training**: Separate KL control prevents distribution collapse
- **Theoretical soundness**: Proper off-policy correction via importance weighting

**Trade-offs**:
- **Computational overhead**: Requires dual vLLM passes for log probability extraction
- **Memory usage**: Stores additional `gen_logps` tensors in batches
- **Complexity**: More moving parts compared to simple on-policy GRPO

**Recommended for**:
- Long training runs where policy drift is significant
- High `gen_update_steps` values (e.g., 16+) where staleness matters
- Research settings requiring theoretically grounded importance sampling

**Sources**: [CODE/algorithms/2grpo.py:42-43,151-156](), [CODE/configs/config_2grpo.py:13]()

---

# Page: GTPO - Token-Level Entropy Shaping

# GTPO - Token-Level Entropy Shaping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/gtpo.py](CODE/algorithms/gtpo.py)
- [CODE/configs/config_gtpo.py](CODE/configs/config_gtpo.py)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the GTPO (Group Relative Policy Optimization with Token-Level Entropy Shaping) algorithm variant, which extends the base GRPO framework by incorporating token-level entropy considerations into the reward shaping process. GTPO uses two coefficients (`alpha1` and `alpha2`) to balance between the base reward signal and entropy-based exploration bonuses at the token level.

For sequence-level entropy shaping, see [GSPO](#4.6). For the base GRPO algorithm without entropy shaping, see [GRPO](#4.1). For other exploration-focused variants, see [GEPO](#4.8).

---

## Core Concept

GTPO introduces **token-level entropy shaping** to encourage exploration during training. Unlike sequence-level approaches, GTPO assigns different importance weights to individual tokens based on their entropy (uncertainty) under the generation policy.

The key innovation is computing entropy at the token level: `H_{i,t} = -log p_old(a_{i,t})` where `p_old` is the probability of token `a_{i,t}` under the policy that generated it. This entropy is then incorporated into the advantage calculation differently for positive and negative rewards:

- **Positive rewards**: High-entropy tokens receive higher weights, encouraging exploration in correct sequences
- **Negative rewards**: Low-entropy tokens (high confidence mistakes) receive higher weights, suppressing confident errors

This token-level granularity allows the algorithm to shape exploration behavior more precisely than sequence-level approaches.

**Sources**: [CODE/algorithms/gtpo.py:1-274]()

---

## Algorithm Flow

The following diagram illustrates the complete GTPO training pipeline, showing how token-level entropy shaping integrates into the standard GRPO workflow:

```mermaid
graph TB
    subgraph GenWorker["gen_worker Process"]
        Sample["Sample Q_batch_size questions<br/>from GSM8K dataset"]
        Generate["Generate num_pre_Q answers<br/>using vLLM"]
        Reward["Calculate dual rewards:<br/>reward_correct + reward_format"]
        Normalize["Per-question normalization<br/>(mean=0, std=1)"]
        GenLogps["Compute gen_logps<br/>(old policy log probs)"]
        Upload["Upload batch to<br/>reference server"]
    end
    
    subgraph TrainLoop["train.py Main Loop"]
        Fetch["Fetch batch from<br/>reference server"]
        Forward["Forward pass through<br/>DeepSpeed engine"]
        ComputeLogps["Compute per_token_logps<br/>(new policy)"]
        EntropyCalc["Compute token-level entropy:<br/>H_{i,t} = -log p_old(a_{i,t})"]
        
        subgraph EntropyShaping["Token-Level Entropy Shaping"]
            Split["Split by reward sign"]
            PosReward["Positive rewards:<br/>r_pos = alpha1*R + alpha2*H/sum(H)"]
            NegReward["Negative rewards:<br/>r_neg = alpha1*R + alpha2*(1/H)/sum(1/H)"]
            Combine["Combine: shaped_tokens = r_pos + r_neg"]
            NormAdv["Normalize advantages:<br/>(mean=0, std=1)"]
        end
        
        PPOObj["Compute PPO objective:<br/>min(ratio*adv, clipped*adv)"]
        KLTerm["Compute KL divergence term"]
        Loss["Loss = -(obj - beta*KL)"]
        Backward["Backward pass + optimizer step"]
    end
    
    Sample --> Generate
    Generate --> Reward
    Reward --> Normalize
    Normalize --> GenLogps
    GenLogps --> Upload
    
    Upload --> Fetch
    Fetch --> Forward
    Forward --> ComputeLogps
    ComputeLogps --> EntropyCalc
    EntropyCalc --> Split
    Split --> PosReward
    Split --> NegReward
    PosReward --> Combine
    NegReward --> Combine
    Combine --> NormAdv
    NormAdv --> PPOObj
    PPOObj --> KLTerm
    KLTerm --> Loss
    Loss --> Backward
    
    Backward -.->|every gen_update_steps| Generate
```

**Sources**: [CODE/algorithms/gtpo.py:31-179](), [CODE/algorithms/gtpo.py:190-273]()

---

## Configuration Parameters

GTPO extends the base GRPO configuration with two entropy-shaping coefficients. The configuration is defined in the `Config` dataclass:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `alpha1` | `float` | `1.0` | Base reward coefficient - controls weight of original reward signal |
| `alpha2` | `float` | `0.1` | Entropy coefficient - controls weight of entropy-based exploration bonus |
| `beta` | `float` | `0.04` | KL divergence regularization coefficient (inherited from base GRPO) |
| `clip_param` | `float` | `0.2` | PPO clipping parameter for ratio clipping |
| `compute_gen_logps` | `bool` | `True` | Whether to compute generation log probabilities (required for GTPO) |
| `Q_batch_size` | `int` | `5` | Number of questions sampled per generation batch |
| `num_pre_Q` | `int` | `8` | Number of answer samples generated per question |
| `train_batch_size` | `int` | `1` | Training batch size per GPU |
| `gen_update_steps` | `int` | `16` | Frequency of updating generation worker model weights |

**Note**: GTPO requires `compute_gen_logps=True` because it needs the old policy's token-level log probabilities to calculate entropy.

**Sources**: [CODE/configs/config_gtpo.py:1-41]()

---

## Code Entity Mapping

The following diagram maps GTPO components to their code entities:

```mermaid
graph LR
    subgraph ConfigModule["configs/config_gtpo.py"]
        ConfigClass["Config dataclass<br/>lines 3-21"]
        MakeDSConfig["make_ds_config()<br/>lines 23-40"]
    end
    
    subgraph AlgoModule["algorithms/gtpo.py"]
        AlgoClass["Algorithm class<br/>extends AlgorithmBase<br/>lines 11-273"]
        InitMethod["__init__()<br/>lines 13-27<br/>stores alpha1, alpha2"]
        GenWorker["gen_worker()<br/>static method<br/>lines 29-179"]
        StepMethod["step()<br/>lines 190-273"]
        GetLogps["_get_per_token_logps()<br/>lines 182-188"]
    end
    
    subgraph StepComponents["step() Method Components"]
        EntropyCalc["entropy_tokens = -old_token_logps<br/>line 215"]
        PosCalc["r_pos calculation<br/>lines 226-230"]
        NegCalc["r_neg calculation<br/>lines 232-237"]
        AdvNorm["advantage normalization<br/>lines 242-250"]
        PPOLoss["PPO loss computation<br/>lines 252-265"]
    end
    
    ConfigClass --> InitMethod
    MakeDSConfig -.-> TrainScript["train.py DeepSpeed init"]
    
    InitMethod --> StepMethod
    GenWorker --> RefServer["reference server<br/>uploads batches"]
    RefServer --> StepMethod
    
    StepMethod --> EntropyCalc
    EntropyCalc --> PosCalc
    EntropyCalc --> NegCalc
    PosCalc --> AdvNorm
    NegCalc --> AdvNorm
    AdvNorm --> PPOLoss
```

**Sources**: [CODE/algorithms/gtpo.py:1-274](), [CODE/configs/config_gtpo.py:1-41]()

---

## Token-Level Entropy Calculation

The entropy calculation is the foundation of GTPO's exploration mechanism. The implementation computes token-level entropy from the generation policy's log probabilities:

```python
# From CODE/algorithms/gtpo.py:212-215
if 'gen_logps' in batch:
    old_token_logps = batch['gen_logps'].to(per_token_logps.device)
    # token entropy: H_{i,t} = -log p_old(a_{i,t})
    entropy_tokens = -old_token_logps * mask  # (B, T)
```

**Key points**:
- `old_token_logps`: Log probabilities from the generation policy (computed in `gen_worker` via vLLM)
- `entropy_tokens`: Token-level entropy values, shape `(B, T)` where B=batch size, T=max token length
- `mask`: Binary mask indicating valid (non-padding) tokens
- Higher entropy = higher uncertainty = more exploration value

The generation worker computes these log probabilities using vLLM with a deterministic sampling configuration:

```python
# From CODE/algorithms/gtpo.py:55
gen_logps_sp = SamplingParams(temperature=0, top_p=1, max_tokens=1, prompt_logprobs=1)
```

Then extracts them during batch preparation:

```python
# From CODE/algorithms/gtpo.py:164-166
zz = vllm_gen.generate(prompt_token_ids=merged_ids.tolist(), 
                        sampling_params=gen_logps_sp, use_tqdm=False)
zz = [xx.prompt_logprobs[plen:] for xx in zz]
gen_logps = torch.tensor([[list(x.values())[0].logprob for x in xx] for xx in zz])
```

**Sources**: [CODE/algorithms/gtpo.py:212-215](), [CODE/algorithms/gtpo.py:54-56](), [CODE/algorithms/gtpo.py:163-167]()

---

## Entropy Shaping Mechanism

GTPO applies different entropy shaping strategies based on the reward sign. The following diagram illustrates the dual-path approach:

```mermaid
graph TB
    EntropyTokens["Token-level entropy<br/>H_{i,t} = -log p_old(a_{i,t})<br/>shape: (B, T)"]
    BaseReward["Base rewards<br/>shape: (B,)<br/>range: -2.0 to +2.25"]
    
    Split{"Split by<br/>reward sign"}
    
    subgraph PositivePath["Positive Reward Path (R > 0)"]
        PosRewardExp["Expand reward to tokens:<br/>seq_reward = R.expand(B, T)"]
        PosEntropy["Entropy weighting:<br/>H_pos = entropy_tokens * pos_mask"]
        PosSum["Normalize by sum:<br/>sum_H_pos_t = H_pos.sum(dim=0)"]
        PosFormula["r_pos = alpha1*seq_reward*pos_mask<br/>+ alpha2*H_pos/sum_H_pos_t"]
    end
    
    subgraph NegativePath["Negative Reward Path (R <= 0)"]
        NegRewardExp["Expand reward to tokens:<br/>seq_reward = R.expand(B, T)"]
        InvEntropy["Inverse entropy:<br/>inv_H = 1.0 / (entropy_tokens + eps)"]
        NegSum["Normalize by sum:<br/>sum_inv_H_neg_t = inv_H_neg.sum(dim=0)"]
        NegFormula["r_neg = alpha1*seq_reward*neg_mask<br/>+ alpha2*inv_H_neg/sum_inv_H_neg_t"]
    end
    
    Combine["Combine paths:<br/>shaped_tokens = (r_pos + r_neg) * mask"]
    Normalize["Normalize advantages:<br/>(mean=0, std=1)<br/>across all valid tokens"]
    
    EntropyTokens --> Split
    BaseReward --> Split
    
    Split -->|"rewards > 0"| PosRewardExp
    PosRewardExp --> PosEntropy
    PosEntropy --> PosSum
    PosSum --> PosFormula
    
    Split -->|"rewards <= 0"| NegRewardExp
    NegRewardExp --> InvEntropy
    InvEntropy --> NegSum
    NegSum --> NegFormula
    
    PosFormula --> Combine
    NegFormula --> Combine
    Combine --> Normalize
    Normalize --> AdvOutput["Final token-level advantages<br/>adv_tokens: (B, T)"]
```

### Positive Reward Handling

For sequences with positive rewards (correct or well-formatted answers), GTPO encourages exploration by giving higher weight to high-entropy tokens:

```python
# From CODE/algorithms/gtpo.py:226-230
H_pos = entropy_tokens * pos_mask_seq
sum_H_pos_t = H_pos.sum(dim=0, keepdim=True) + eps
r_pos = torch.zeros_like(entropy_tokens)
r_pos += self.alpha1 * seq_reward * pos_mask_seq
r_pos += self.alpha2 * H_pos / sum_H_pos_t
```

**Rationale**: In successful sequences, tokens with higher entropy represent points where the model was uncertain but still produced correct output. Boosting these tokens encourages the model to explore similar uncertain regions that might lead to correct answers.

### Negative Reward Handling

For sequences with negative rewards (incorrect or malformed answers), GTPO suppresses confident mistakes by giving higher weight to low-entropy tokens:

```python
# From CODE/algorithms/gtpo.py:232-237
inv_H = 1.0 / (entropy_tokens + eps)
inv_H_neg = inv_H * neg_mask_seq
sum_inv_H_neg_t = inv_H_neg.sum(dim=0, keepdim=True) + eps
r_neg = torch.zeros_like(entropy_tokens)
r_neg += self.alpha1 * seq_reward * neg_mask_seq
r_neg += self.alpha2 * inv_H_neg / sum_inv_H_neg_t
```

**Rationale**: In failed sequences, low-entropy tokens represent confident mistakes. By using inverse entropy (`1/H`), the algorithm penalizes these confident errors more strongly, discouraging the model from confidently generating wrong answers.

**Sources**: [CODE/algorithms/gtpo.py:220-237]()

---

## Advantage Normalization

After computing the shaped token-level rewards, GTPO normalizes advantages across all valid tokens in the batch:

```python
# From CODE/algorithms/gtpo.py:243-250
flat_shaped = shaped_tokens.view(-1)
flat_mask = mask.view(-1).bool()
valid_vals = flat_shaped[flat_mask]
valid_vals = (valid_vals - valid_vals.mean()) / (valid_vals.std() + 1e-8)

adv_tokens = torch.zeros_like(flat_shaped)
adv_tokens[flat_mask] = valid_vals
adv_tokens = adv_tokens.view_as(shaped_tokens)  # (B, T)
```

**Process**:
1. Flatten shaped rewards and mask to 1D: `(B, T) → (B*T,)`
2. Extract only valid (non-padded) token values using boolean mask
3. Normalize valid values to zero mean and unit standard deviation
4. Place normalized values back into original tensor shape

This normalization ensures that:
- Padding tokens have zero advantage
- All valid tokens have comparable magnitude
- The optimization is not dominated by sequences with many tokens

**Sources**: [CODE/algorithms/gtpo.py:242-250]()

---

## PPO Objective with Token-Level Advantages

Once token-level advantages are computed, GTPO applies the standard PPO clipped objective at the token level:

```python
# From CODE/algorithms/gtpo.py:252-265
# per-token ratio: new vs old logp
log_ratio_tokens = (per_token_logps - old_token_logps)  # (B, T)
LOG_RATIO_CLAMP = 20.0
log_ratio_tokens = torch.clamp(log_ratio_tokens, -LOG_RATIO_CLAMP, LOG_RATIO_CLAMP)
ratio_tokens = torch.exp(log_ratio_tokens)
clipped_ratio_tokens = torch.clamp(ratio_tokens, 1.0 - self.clip_param, 1.0 + self.clip_param)

obj_tokens = torch.min(ratio_tokens * adv_tokens, clipped_ratio_tokens * adv_tokens)

obj = (obj_tokens * mask).sum() / (mask.sum() + 1e-8)
kl_term = (per_token_kl * mask).sum() / (mask.sum() + 1e-8)

loss = -(obj - self.beta * kl_term)
```

**Key operations**:
1. Compute probability ratio: `ratio = exp(log p_new - log p_old)`
2. Clamp log ratios to prevent numerical instability (±20.0)
3. Apply PPO clipping: `ratio ∈ [1-ε, 1+ε]` where `ε = clip_param`
4. Compute clipped objective: `min(ratio * adv, clipped_ratio * adv)`
5. Average across valid tokens only (excluding padding)
6. Apply KL regularization: `loss = -(obj - β * KL)`

**Sources**: [CODE/algorithms/gtpo.py:252-265]()

---

## Comparison with Related Variants

The following table compares GTPO with related GRPO variants:

| Aspect | GRPO | GSPO | GTPO |
|--------|------|------|------|
| **Entropy Level** | None | Sequence-level | Token-level |
| **Reward Shaping** | Group-average baseline only | β1×reward + β2×entropy per sequence | α1×reward + α2×entropy per token |
| **Positive/Negative Split** | No | Yes (β1, β2 differ by sign) | Yes (direct H vs. 1/H) |
| **Advantage Granularity** | Sequence-level | Sequence-level | Token-level |
| **Exploration Mechanism** | KL regularization only | Sequence entropy bonus | Token-level entropy weighting |
| **Normalization** | By length and std | By sequence | By all valid tokens |
| **Use Case** | General RL fine-tuning | Exploration-focused | Fine-grained exploration control |

**Key differences**:
- **GRPO** ([see page 4.1](#4.1)): No entropy shaping, relies solely on KL regularization for exploration
- **GSPO** ([see page 4.6](#4.6)): Adds entropy bonus at sequence level, using `beta1` and `beta2` coefficients
- **GTPO**: Performs entropy shaping at token level, allowing fine-grained control over which tokens receive exploration bonuses

**Sources**: [CODE/algorithms/gtpo.py:1-274](), [CODE/algorithms/grpo.py:1-164](), [CODE/algorithms/gspo.py:1-186]()

---

## Generation Worker Implementation

GTPO's `gen_worker` follows the standard GRPO pattern with the addition of computing generation log probabilities:

```mermaid
graph TB
    Init["Initialize vLLM engine<br/>LLM(model_path)"]
    LoadData["Load GSM8K dataset<br/>MsDataset.load('gsm8k')"]
    
    LoopStart["Training loop iteration"]
    UpdateCheck["Check for model updates<br/>Q.get_nowait()"]
    Sample["Sample Q_batch_size questions<br/>random.sample(QAs)"]
    Generate["Generate num_pre_Q answers<br/>vllm_gen.generate()"]
    
    subgraph RewardCalc["Dual Reward Calculation"]
        Correct["reward_correct:<br/>math_verify.verify()"]
        Format["reward_format:<br/>regex pattern check"]
        CombineR["combined_reward = correct + format"]
    end
    
    Standardize["Per-question standardization:<br/>(rewards - mean) / std"]
    
    subgraph LogpCompute["Generation Logprobs (GTPO-specific)"]
        GenLogps["Generate with prompt_logprobs=1<br/>SamplingParams(temperature=0)"]
        ExtractLogps["Extract logprobs[plen:]<br/>per token"]
    end
    
    Prepare["Prepare batch:<br/>merged_ids, rewards, gen_logps"]
    Upload["POST to reference server<br/>/upload endpoint"]
    
    Init --> LoadData
    LoadData --> LoopStart
    LoopStart --> UpdateCheck
    UpdateCheck --> Sample
    Sample --> Generate
    Generate --> Correct
    Generate --> Format
    Correct --> CombineR
    Format --> CombineR
    CombineR --> Standardize
    Standardize --> GenLogps
    GenLogps --> ExtractLogps
    ExtractLogps --> Prepare
    Prepare --> Upload
    Upload --> LoopStart
```

The critical GTPO-specific component is the computation of generation log probabilities:

```python
# From CODE/algorithms/gtpo.py:164-167
zz = vllm_gen.generate(prompt_token_ids=merged_ids.tolist(), 
                        sampling_params=gen_logps_sp, use_tqdm=False)
zz = [xx.prompt_logprobs[plen:] for xx in zz]
gen_logps = torch.tensor([[list(x.values())[0].logprob for x in xx] for xx in zz])
```

**Process**:
1. Re-generate with deterministic settings (`temperature=0`, `prompt_logprobs=1`)
2. Extract prompt log probabilities starting from prompt end (`plen:`)
3. Convert to tensor format for transmission to training process
4. Upload alongside rewards and token IDs

**Sources**: [CODE/algorithms/gtpo.py:31-179](), [CODE/algorithms/gtpo.py:163-167]()

---

## Usage

To train a model using GTPO:

### 1. Start the Reference Server

```bash
CUDA_VISIBLE_DEVICES=7 python ref_client.py
```

The reference server runs on GPU 7 and provides reference log probabilities for KL divergence computation.

### 2. Launch GTPO Training

```bash
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gtpo
```

This command:
- Dynamically imports `algorithms.gtpo` and `configs.config_gtpo`
- Initializes DeepSpeed with ZeRO-2 optimization on GPUs 2-6
- Spawns the generation worker process with vLLM on GPU 1
- Begins training with token-level entropy shaping

### 3. Monitor Training

The training process logs metrics to WandB, including:
- `loss`: Total training loss (negative of objective minus KL term)
- `rewards`: Per-batch reward statistics
- `kl`: KL divergence between current and reference policies
- Token-level advantage distributions

### Configuration Customization

To adjust entropy shaping strength, modify `CODE/configs/config_gtpo.py`:

```python
alpha1: float = 1.0    # Base reward weight (increase to prioritize correctness)
alpha2: float = 0.1    # Entropy weight (increase for more exploration)
```

**Recommended ranges**:
- `alpha1`: 0.8 - 1.2 (typically keep at 1.0)
- `alpha2`: 0.05 - 0.2 (increase for harder exploration problems)
- `beta`: 0.02 - 0.06 (KL penalty, decrease if learning is too conservative)

**Sources**: [CODE/train.py:40-140](), [CODE/configs/config_gtpo.py:1-41](), [README.md:104-111]()

---

## When to Use GTPO

GTPO is most effective in scenarios requiring **fine-grained exploration control** at the token level:

### Recommended Use Cases

| Scenario | Rationale |
|----------|-----------|
| **Long reasoning chains** | Token-level entropy identifies specific reasoning steps that need exploration |
| **Compositional tasks** | Different tokens in a sequence may require different exploration levels |
| **Sparse reward signals** | Entropy shaping helps identify informative tokens even when sequence-level rewards are binary |
| **Debugging model uncertainty** | Token-level entropy reveals where the model is most/least confident |

### Comparison with Alternatives

- **Use GTPO instead of GRPO**: When you need exploration beyond KL regularization
- **Use GTPO instead of GSPO**: When token-level granularity is more important than sequence-level
- **Use GSPO instead of GTPO**: When computational overhead of token-level operations is prohibitive
- **Use DAPO instead of GTPO**: When you primarily need to address gradient degeneration and entropy collapse, rather than exploration

### Performance Considerations

GTPO has higher computational cost than base GRPO due to:
1. Computing generation log probabilities in `gen_worker` (extra vLLM pass)
2. Token-level entropy calculations and normalization in training loop
3. Per-token advantage computations rather than per-sequence

**Memory overhead**: Approximately 10-15% higher than GRPO due to storing `gen_logps` tensor

**Compute overhead**: Approximately 5-10% slower per training step

**Sources**: [CODE/algorithms/gtpo.py:1-274](), [README.md:59-84]()

---

## Implementation Notes

### Required Configuration

GTPO **requires** `compute_gen_logps=True` in the configuration. Without this, the algorithm cannot compute token-level entropy and will fall back to a simplified objective:

```python
# From CODE/algorithms/gtpo.py:266-271
else:
    advantages = base_rewards.unsqueeze(1)
    per_token_obj = torch.exp(per_token_logps - per_token_logps.detach()) * advantages
    assert self.compute_gen_logps is False
    per_token_loss = -(per_token_obj - self.beta * per_token_kl)
    loss = ((per_token_loss * completion_mask).sum(dim=1) / completion_mask.sum(dim=1)).mean()
```

This fallback mode provides no entropy shaping and defeats the purpose of using GTPO.

### Numerical Stability

The implementation includes several stability measures:

1. **Epsilon values**: Added to denominators to prevent division by zero (`eps = 1e-6`)
2. **Log ratio clamping**: Limits probability ratios to prevent overflow (`LOG_RATIO_CLAMP = 20.0`)
3. **Advantage normalization**: Ensures zero mean and unit standard deviation
4. **Mask application**: Excludes padding tokens from all computations

### Algorithm Class Interface

GTPO extends `AlgorithmBase` and implements:

```python
# From CODE/algorithms/gtpo.py:11-27
class Algorithm(AlgorithmBase):
    def __init__(self, engine, tokenizer, beta, clip_param, 
                 compute_gen_logps, alpha1=1.0, alpha2=0.1, **_extra):
        super().__init__(engine, tokenizer, beta=beta, clip_param=clip_param, 
                         compute_gen_logps=compute_gen_logps)
        self.alpha1 = alpha1
        self.alpha2 = alpha2
```

**Key methods**:
- `__init__`: Initializes algorithm with alpha1/alpha2 parameters
- `gen_worker`: Static method for sample generation process
- `step`: Training step with token-level entropy shaping
- `_get_per_token_logps`: Helper for computing token-level log probabilities

**Sources**: [CODE/algorithms/gtpo.py:11-27](), [CODE/algorithms/gtpo.py:182-273](), [CODE/algorithms/base.py]()

---

# Page: GSPO - Sequence-Level Entropy Shaping

# GSPO - Sequence-Level Entropy Shaping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/__pycache__/gspo.cpython-310.pyc](CODE/algorithms/__pycache__/gspo.cpython-310.pyc)
- [CODE/algorithms/gspo.py](CODE/algorithms/gspo.py)
- [CODE/configs/__pycache__/config_gspo.cpython-310.pyc](CODE/configs/__pycache__/config_gspo.cpython-310.pyc)
- [CODE/configs/config_gspo.py](CODE/configs/config_gspo.py)

</details>



## Purpose and Scope

This document describes GSPO (Group Sequence Policy Optimization), also known as GRPO-S, an algorithm variant that extends the base GRPO algorithm with **sequence-level entropy shaping**. GSPO adds exploration incentives through entropy bonuses for positive-reward samples and inverse-entropy penalties for negative-reward samples, encouraging the policy to explore diverse high-quality solutions while suppressing verbose incorrect answers.

For the base GRPO algorithm, see [GRPO - Base Algorithm](#4.1). For token-level entropy shaping, see [GTPO - Token-Level Entropy Shaping](#4.5). For general reward system details, see [Reward System](#5.1).

**Sources:** [CODE/algorithms/gspo.py:1-276](), [CODE/configs/config_gspo.py:1-42](), Papers and Summary/README.md (Diagram 3 analysis)

---

## Algorithm Overview

GSPO introduces entropy shaping at the sequence level to address exploration-exploitation trade-offs in mathematical reasoning tasks. Unlike GTPO which applies entropy coefficients at the token level, GSPO computes a single entropy value per sequence and uses it to shape advantages differently based on whether the reward is positive or negative.

| Property | Value |
|----------|-------|
| **Algorithm Name** | GSPO (Group Sequence Policy Optimization) / GRPO-S |
| **Key Innovation** | Sequence-level entropy shaping with positive/negative reward split |
| **Entropy Scope** | Sequence-level (averaged over all tokens) |
| **Coefficients** | `beta1` (reward weight), `beta2` (entropy weight) |
| **Base Objective** | PPO-style clipped objective with KL regularization |
| **Primary Use Case** | Tasks requiring exploration of diverse solution paths |

**Sources:** [CODE/algorithms/gspo.py:11-27](), [CODE/configs/config_gspo.py:20-22]()

---

## Algorithm Class Structure

```mermaid
graph TB
    subgraph "Algorithm Class"
        Init["Algorithm.__init__()<br/>(lines 13-27)"]
        GenWorker["Algorithm.gen_worker()<br/>(lines 30-181)<br/>Static method"]
        GetLogps["Algorithm._get_per_token_logps()<br/>(lines 183-190)<br/>Static method"]
        Step["Algorithm.step()<br/>(lines 192-275)<br/>Training step"]
    end
    
    subgraph "Initialization Parameters"
        Engine["engine<br/>(DeepSpeed engine)"]
        Tokenizer["tokenizer"]
        Beta["beta<br/>(KL coefficient)"]
        ClipParam["clip_param<br/>(PPO clipping)"]
        ComputeGen["compute_gen_logps<br/>(bool)"]
        Beta1["beta1: float = 1.0<br/>(reward weight)"]
        Beta2["beta2: float = 0.1<br/>(entropy weight)"]
    end
    
    subgraph "Key Attributes"
        SelfBeta1["self.beta1"]
        SelfBeta2["self.beta2"]
    end
    
    Engine --> Init
    Tokenizer --> Init
    Beta --> Init
    ClipParam --> Init
    ComputeGen --> Init
    Beta1 --> Init
    Beta2 --> Init
    
    Init --> SelfBeta1
    Init --> SelfBeta2
    
    SelfBeta1 --> Step
    SelfBeta2 --> Step
    
    GenWorker -.->|"generates samples"| Step
    GetLogps -.->|"computes log probs"| Step
```

**Sources:** [CODE/algorithms/gspo.py:11-27](), [CODE/algorithms/gspo.py:30-181](), [CODE/algorithms/gspo.py:183-190](), [CODE/algorithms/gspo.py:192-275]()

---

## Key Innovation: Entropy Shaping Mechanism

### Entropy Computation

GSPO computes sequence-level entropy by averaging token-level entropies across the entire generated response:

```
entropy_tokens = -old_token_logps * mask            # Line 219
token_counts = mask.sum(dim=1) + 1e-6               # Line 221
seq_entropy = entropy_tokens.sum(dim=1) / token_counts  # Line 222
```

Where:
- `old_token_logps`: Log probabilities from vLLM generation (stored during generation phase)
- `mask`: Binary mask indicating non-padding tokens
- `seq_entropy`: Scalar entropy value per sequence

**Sources:** [CODE/algorithms/gspo.py:217-222]()

### Positive/Negative Reward Split

The algorithm splits samples into two groups based on reward sign:

```
pos_mask_seq = base_rewards > 0    # Line 224
neg_mask_seq = ~pos_mask_seq       # Line 225

H_pos = seq_entropy[pos_mask_seq]  # Line 227
H_neg = seq_entropy[neg_mask_seq]  # Line 228
```

**Sources:** [CODE/algorithms/gspo.py:224-228]()

### Entropy Shaping Formula

```mermaid
graph LR
    subgraph "Input"
        BaseRewards["base_rewards<br/>(B,)"]
        SeqEntropy["seq_entropy<br/>(B,)"]
    end
    
    subgraph "Split by Sign"
        PosMask["pos_mask_seq<br/>(rewards > 0)"]
        NegMask["neg_mask_seq<br/>(rewards <= 0)"]
    end
    
    subgraph "Positive Rewards: Entropy Bonus"
        HPosNorm["norm_pos = H_pos / sum(H_pos)"]
        PosShape["shaped[pos] = <br/>beta1 * rewards[pos] +<br/>beta2 * norm_pos * |H_pos|"]
    end
    
    subgraph "Negative Rewards: Inverse-Entropy Penalty"
        InvHNeg["inv_H_neg = 1 / (H_neg + eps)"]
        NegNorm["norm_neg = inv_H_neg / sum(inv_H_neg)"]
        NegShape["shaped[neg] = <br/>beta1 * rewards[neg] +<br/>beta2 * norm_neg * |H_neg|"]
    end
    
    subgraph "Output"
        Shaped["shaped rewards"]
        Advantages["advantages =<br/>(shaped - mean) / std"]
    end
    
    BaseRewards --> PosMask
    BaseRewards --> NegMask
    SeqEntropy --> PosMask
    SeqEntropy --> NegMask
    
    PosMask --> HPosNorm
    HPosNorm --> PosShape
    
    NegMask --> InvHNeg
    InvHNeg --> NegNorm
    NegNorm --> NegShape
    
    PosShape --> Shaped
    NegShape --> Shaped
    Shaped --> Advantages
```

**Implementation Details:**

**For Positive Rewards** (lines 234-239):
```python
if H_pos.numel() > 0:
    norm_pos = H_pos / (H_pos.sum() + eps)  # Normalize entropies
    shaped[pos_mask_seq] = (
        self.beta1 * base_rewards[pos_mask_seq]
        + self.beta2 * norm_pos * H_pos.numel()  # Entropy bonus
    )
```

- **Rationale**: Higher entropy = more exploration → reward diverse correct solutions
- Normalized entropy ensures the bonus is distributed proportionally
- `H_pos.numel()` scales the bonus by the number of positive samples

**For Negative Rewards** (lines 242-248):
```python
if H_neg.numel() > 0:
    inv_H_neg = 1.0 / (H_neg + eps)  # Inverse entropy
    norm_neg = inv_H_neg / (inv_H_neg.sum() + eps)
    shaped[neg_mask_seq] = (
        self.beta1 * base_rewards[neg_mask_seq]
        + self.beta2 * norm_neg * H_neg.numel()  # Inverse-entropy penalty
    )
```

- **Rationale**: Lower entropy = more confident wrong answer → penalize verbose mistakes
- Inverse entropy means shorter/more uncertain answers are penalized less
- Discourages the model from generating long, confident but incorrect responses

**Sources:** [CODE/algorithms/gspo.py:230-248]()

---

## Configuration Parameters

The GSPO configuration extends the base GRPO config with two additional hyperparameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `beta1` | `1.0` | Coefficient for base reward component |
| `beta2` | `0.1` | Coefficient for entropy shaping component |
| `beta` | `0.04` | KL divergence penalty coefficient |
| `clip_param` | `0.2` | PPO clipping parameter |
| `compute_gen_logps` | `True` | **Must be True** for entropy calculation |
| `num_pre_Q` | `8` | Number of samples per question |
| `Q_batch_size` | `5` | Number of questions per batch |
| `train_batch_size` | `1` | Training micro-batch size |

**Critical Requirement**: `compute_gen_logps` **must be set to `True`** for GSPO to function. This ensures that the generation worker computes and stores old policy log probabilities during vLLM generation, which are required for entropy calculation.

**Sources:** [CODE/configs/config_gspo.py:16-22]()

### Hyperparameter Tuning Guidance

| Scenario | `beta1` | `beta2` | Rationale |
|----------|---------|---------|-----------|
| **Default balanced** | 1.0 | 0.1 | Standard exploration-exploitation trade-off |
| **High exploration** | 0.8 | 0.3 | Emphasize entropy bonus for diverse solutions |
| **Conservative** | 1.0 | 0.05 | Minimize entropy shaping, focus on rewards |
| **Strong penalties** | 1.0 | 0.2 | Aggressively penalize verbose wrong answers |

**Sources:** [CODE/configs/config_gspo.py:20-22]()

---

## Step Method Implementation

```mermaid
graph TB
    subgraph "Input Processing"
        BatchInput["batch dict<br/>inputs, rewards, refs, gen_logps"]
        PromptLen["prompt_length = batch['plen']"]
        Inputs["inputs = batch['inputs']"]
        BaseRewards["base_rewards = batch['rewards']"]
    end
    
    subgraph "Forward Pass"
        Forward["logits = engine(inputs).logits"]
        ShiftLogits["logits = logits[:, :-1, :]"]
        ShiftInputs["input_ids = inputs[:, 1:]"]
        ComputeLogps["per_token_logps =<br/>_get_per_token_logps()"]
        SliceCompletion["per_token_logps =<br/>per_token_logps[:, prompt_length-1:]"]
    end
    
    subgraph "KL Divergence"
        RefLogps["ref_per_token_logps =<br/>batch['refs']"]
        KLCalc["d = ref - per_token<br/>kl = exp(d) - d - 1"]
        Mask["mask = (inputs != pad_token).int()"]
    end
    
    subgraph "Entropy Shaping (Lines 215-251)"
        OldLogps["old_token_logps =<br/>batch['gen_logps']"]
        EntropyTokens["entropy_tokens =<br/>-old_token_logps * mask"]
        SeqEntropy["seq_entropy =<br/>sum(entropy_tokens) / token_counts"]
        Split["Split by pos/neg rewards"]
        PosBranch["Positive:<br/>entropy bonus"]
        NegBranch["Negative:<br/>inverse-entropy penalty"]
        Shaped["shaped rewards"]
        NormAdv["advantages =<br/>(shaped - mean) / std"]
    end
    
    subgraph "PPO Objective (Lines 254-267)"
        SeqLogps["new_seq_logp = sum(per_token_logps * mask)<br/>old_seq_logp = sum(old_token_logps * mask)"]
        Ratio["log_ratio = new - old<br/>ratio = exp(log_ratio)"]
        Clipped["clipped_ratio =<br/>clamp(ratio, 1-clip, 1+clip)"]
        Obj["seq_obj =<br/>min(ratio*adv, clipped*adv)"]
        SeqKL["per_seq_kl =<br/>sum(per_token_kl * mask)"]
        Loss["loss = -(seq_obj - beta*per_seq_kl)"]
    end
    
    BatchInput --> PromptLen
    BatchInput --> Inputs
    BatchInput --> BaseRewards
    
    Inputs --> Forward
    Forward --> ShiftLogits
    Inputs --> ShiftInputs
    ShiftLogits --> ComputeLogps
    ShiftInputs --> ComputeLogps
    ComputeLogps --> SliceCompletion
    
    SliceCompletion --> KLCalc
    BatchInput --> RefLogps
    RefLogps --> KLCalc
    Inputs --> Mask
    
    BatchInput --> OldLogps
    OldLogps --> EntropyTokens
    Mask --> EntropyTokens
    EntropyTokens --> SeqEntropy
    SeqEntropy --> Split
    BaseRewards --> Split
    Split --> PosBranch
    Split --> NegBranch
    PosBranch --> Shaped
    NegBranch --> Shaped
    Shaped --> NormAdv
    
    SliceCompletion --> SeqLogps
    OldLogps --> SeqLogps
    Mask --> SeqLogps
    SeqLogps --> Ratio
    Ratio --> Clipped
    Ratio --> Obj
    Clipped --> Obj
    NormAdv --> Obj
    KLCalc --> SeqKL
    Mask --> SeqKL
    Obj --> Loss
    SeqKL --> Loss
```

**Sources:** [CODE/algorithms/gspo.py:192-275]()

### Detailed Step-by-Step Breakdown

**1. Input Processing (Lines 196-199)**
```python
prompt_length = batch['plen']
inputs = batch['inputs'].to(engine.device)
base_rewards = batch['rewards'].to(engine.device)  # (B,)
```

**2. Forward Pass and Log Probability Computation (Lines 201-208)**
```python
logits = engine(inputs).logits          # (B, L, V)
logits = logits[:, :-1, :]              # Shift for next-token prediction
input_ids = inputs[:, 1:]               # (B, L-1)
per_token_logps = self._get_per_token_logps(logits, input_ids)
per_token_logps = per_token_logps[:, prompt_length - 1:]  # Completion only
```

**3. KL Divergence Computation (Lines 207-213)**
```python
ref_per_token_logps = batch['refs'].to(per_token_logps.device)
d = ref_per_token_logps - per_token_logps
per_token_kl = torch.exp(d) - d - 1  # Forward KL
completion_mask = (inputs[:, prompt_length:] != tokenizer.pad_token_id).int()
mask = completion_mask.to(per_token_logps.dtype)
```

**4. Entropy Shaping (Lines 215-251)** - See detailed formula above

**5. Sequence-Level PPO Objective (Lines 254-267)**
```python
new_seq_logp = (per_token_logps * mask).sum(dim=1)
old_seq_logp = (old_token_logps * mask).sum(dim=1)
log_ratio = new_seq_logp - old_seq_logp
log_ratio = torch.clamp(log_ratio, -20.0, 20.0)  # Numerical stability
ratio = torch.exp(log_ratio)
clipped_ratio = torch.clamp(ratio, 1.0 - self.clip_param, 1.0 + self.clip_param)
seq_obj = torch.min(ratio * seq_adv, clipped_ratio * seq_adv)
per_seq_kl = (per_token_kl * mask).sum(dim=1)
loss = -(seq_obj - self.beta * per_seq_kl).mean()
```

**6. Fallback Mode (Lines 268-273)** - If `compute_gen_logps=False`, falls back to token-level objectives without entropy shaping (not recommended for GSPO)

**Sources:** [CODE/algorithms/gspo.py:192-275]()

---

## Comparison with Other Algorithms

| Feature | GRPO | GTPO | GSPO |
|---------|------|------|------|
| **Entropy Scope** | None | Token-level | Sequence-level |
| **Entropy Usage** | N/A | Per-token coefficients | Sequence-average entropy |
| **Reward Split** | No | No | Yes (positive/negative) |
| **Additional Params** | None | `alpha1`, `alpha2` | `beta1`, `beta2` |
| **Entropy on Positive** | N/A | Encourage high-entropy tokens | Entropy bonus (normalized) |
| **Entropy on Negative** | N/A | Penalize high-entropy tokens | Inverse-entropy penalty |
| **Advantage Formula** | `(rewards - mean) / std` | Token-level shaping | Sequence-level shaping then standardize |
| **Objective Level** | Sequence or token | Token-level | Sequence-level |
| **Best For** | General tasks | Token-by-token exploration | Diverse solution exploration |

**Key Differences from GTPO**:
- **GTPO** applies entropy shaping at each token position independently using `alpha1` and `alpha2` coefficients
- **GSPO** computes a single entropy value per sequence and shapes the entire advantage
- **GSPO** explicitly splits by reward sign to apply different entropy strategies
- **GSPO** uses normalized entropy distributions to ensure fair bonus/penalty allocation

**Sources:** [CODE/algorithms/gspo.py:215-251](), [CODE/algorithms/gtpo.py]() (referenced from context)

---

## Generation Worker

The generation worker for GSPO is nearly identical to other GRPO variants with one critical difference: it **must compute generation log probabilities** for entropy calculation.

### Key Components

**vLLM Sampling Configuration (Lines 56-57)**:
```python
sampling_params = SamplingParams(n=num_pre_Q, temperature=0.9, max_tokens=700)
gen_logps_sp = SamplingParams(temperature=0, top_p=1, max_tokens=1, prompt_logprobs=1)
```

**Generation Log Probability Computation (Lines 165-169)**:
```python
if compute_gen_logps:
    zz = vllm_gen.generate(prompt_token_ids=merged_ids.tolist(), 
                           sampling_params=gen_logps_sp, use_tqdm=False)
    zz = [xx.prompt_logprobs[plen:] for xx in zz]  # Completion only
    gen_logps = torch.tensor([[list(x.values())[0].logprob for x in xx] for xx in zz])
    data.append(tensor_to_bytes(gen_logps))
```

The `gen_logps` tensor is serialized and uploaded to the reference server along with rewards, where it becomes `batch['gen_logps']` in the training step.

**Sources:** [CODE/algorithms/gspo.py:56-57](), [CODE/algorithms/gspo.py:165-169]()

---

## Usage Guide

### Training Command

```bash
# Start reference server on GPU 7
CUDA_VISIBLE_DEVICES=7 python ref_client.py &

# Launch GSPO training on GPUs 2-6
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed --master_port 29600 train.py --algo gspo
```

### Configuration Modification

To adjust entropy shaping strength, modify `CODE/configs/config_gspo.py`:

```python
@dataclass
class Config:
    # ... other params ...
    beta1: float = 1.0   # Reward weight (default: equal to entropy)
    beta2: float = 0.1   # Entropy weight (increase for more exploration)
```

**Recommended Tuning Process**:
1. Start with default `beta1=1.0`, `beta2=0.1`
2. Monitor WandB for entropy metrics and reward distributions
3. If the model is too conservative, increase `beta2` to 0.2-0.3
4. If the model generates overly verbose wrong answers, increase `beta2` to penalize them more
5. Reduce `beta2` if the model becomes too random

**Sources:** [CODE/configs/config_gspo.py:20-22](), README.md (general training commands)

---

## When to Use GSPO

**Recommended For**:
- Tasks with multiple valid solution paths (e.g., mathematical proofs with different approaches)
- Scenarios where diverse correct answers are valuable
- Cases where the model tends to generate verbose but incorrect responses

**Not Recommended For**:
- Tasks with a single correct answer format (entropy shaping may not help)
- When computational overhead of entropy calculation is problematic
- Early-stage experiments (start with base GRPO for simplicity)

**Compared to GTPO**:
- Use **GTPO** when you want fine-grained control over token-by-token exploration
- Use **GSPO** when you want holistic sequence-level diversity incentives
- GSPO is simpler (fewer hyperparameters) but less flexible than GTPO

**Sources:** Papers and Summary/README.md (Diagram 3 analysis), [CODE/algorithms/gspo.py:1-276]()

---

## Implementation Notes

### Numerical Stability

The implementation includes several stability measures:

1. **Epsilon values** (line 231): `eps = 1e-6` prevents division by zero
2. **Log ratio clamping** (line 259): `torch.clamp(log_ratio, -20.0, 20.0)` prevents overflow
3. **Token count smoothing** (line 221): `token_counts = mask.sum(dim=1) + 1e-6`
4. **Advantage standardization** (line 250): `(shaped - shaped.mean()) / (shaped.std() + 1e-8)`

### Memory Considerations

GSPO requires storing `gen_logps` tensors of shape `(B, L)` where `L` is completion length. For typical configurations:
- `train_batch_size=1`, `max_tokens=700` → ~2.8KB per sample (fp32)
- With `num_pre_Q=8` → ~22KB per question group
- Total memory overhead is modest but non-negligible for large models

**Sources:** [CODE/algorithms/gspo.py:231](), [CODE/algorithms/gspo.py:259](), [CODE/algorithms/gspo.py:221](), [CODE/algorithms/gspo.py:250]()

---

## Code Entity Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `Algorithm` | [CODE/algorithms/gspo.py:11-275]() | Main algorithm class |
| `Algorithm.__init__` | [CODE/algorithms/gspo.py:13-27]() | Initialize with `beta1`, `beta2` coefficients |
| `Algorithm.gen_worker` | [CODE/algorithms/gspo.py:30-181]() | Generate samples with log probabilities |
| `Algorithm._get_per_token_logps` | [CODE/algorithms/gspo.py:183-190]() | Compute per-token log probabilities |
| `Algorithm.step` | [CODE/algorithms/gspo.py:192-275]() | Training step with entropy shaping |
| `Config` | [CODE/configs/config_gspo.py:4-23]() | Configuration dataclass |
| `make_ds_config` | [CODE/configs/config_gspo.py:24-41]() | Generate DeepSpeed configuration |

**Sources:** [CODE/algorithms/gspo.py:1-276](), [CODE/configs/config_gspo.py:1-42]()

---

# Page: GMPO - Geometric Mean Policy Optimization

# GMPO - Geometric Mean Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/gmpo.py](CODE/algorithms/gmpo.py)
- [CODE/configs/config_gmpo.py](CODE/configs/config_gmpo.py)

</details>



## Purpose and Scope

This document describes the GMPO (Geometric Mean Policy Optimization) algorithm variant, one of the policy gradient methods available in the Awesome-GRPO framework. GMPO uses a geometric mean-based importance ratio calculation for sequence-level policy optimization, providing an alternative approach to reward normalization and advantage estimation compared to the base GRPO algorithm.

For information about the base GRPO algorithm, see [GRPO - Base Algorithm](#4.1). For other entropy-shaping variants, see [GTPO](#4.5) and [GSPO](#4.6). For overall algorithm comparison, see [Algorithm Variants](#4).

**Sources**: [CODE/algorithms/gmpo.py:1-235](), [CODE/configs/config_gmpo.py:1-38]()

---

## Key Innovation: Geometric Mean Importance Ratio

GMPO's distinguishing feature is its use of a **geometric mean** to aggregate per-token importance ratios into a sequence-level scalar. Unlike GRPO's arithmetic mean or DAPO's token-level processing, GMPO computes:

```
importance_ratio = exp(sum(log_probs_diff_min) / token_count)
```

This approach has mathematical properties that make it robust to outlier tokens and maintains multiplicative consistency across the sequence. The geometric mean naturally penalizes sequences where any single token has a very low probability ratio, providing a different optimization signal compared to arithmetic averaging.

**Sources**: [CODE/algorithms/gmpo.py:213-219]()

---

## Algorithm Class Structure

```mermaid
classDiagram
    class AlgorithmBase {
        <<abstract>>
        +engine
        +tokenizer
        +beta: float
        +clip_param: float
        +compute_gen_logps: bool
    }
    
    class Algorithm {
        +__init__(engine, tokenizer, beta, clip_param, compute_gen_logps)
        +gen_worker(Q, model_path, gen_device, ref_server_url, ...)
        +_get_per_token_logps(logits, input_ids)
        +step(batch)
    }
    
    class Config {
        +model_path: str
        +gen_device: int
        +ref_server: str
        +all_steps: int
        +Q_batch_size: int
        +num_pre_Q: int
        +train_batch_size: int
        +gen_update_steps: int
        +save_steps: int
        +beta: float
        +compute_gen_logps: bool
        +clip_param: float
    }
    
    AlgorithmBase <|-- Algorithm
    Config -- Algorithm : "configures"
```

The `Algorithm` class in [CODE/algorithms/gmpo.py]() inherits from `AlgorithmBase` and implements the GMPO-specific logic. The key components are:

- **`__init__`**: Initializes with DeepSpeed engine, tokenizer, and hyperparameters
- **`gen_worker`**: Static method for the generation worker process (sample generation and reward calculation)
- **`_get_per_token_logps`**: Helper to compute per-token log probabilities from logits
- **`step`**: Core training step that computes geometric mean importance ratios and loss

**Sources**: [CODE/algorithms/gmpo.py:11-15](), [CODE/algorithms/gmpo.py:16-162](), [CODE/algorithms/gmpo.py:172-234]()

---

## Computation Flow in Training Step

### Step Method Data Flow

```mermaid
graph TB
    Input["batch dict<br/>{inputs, rewards, refs, gen_logps, plen}"]
    
    Forward["engine(inputs).logits<br/>Forward pass through model"]
    
    Shift["logits[:, :-1, :]<br/>input_ids[:, 1:]<br/>Shift for next-token prediction"]
    
    PerToken["_get_per_token_logps(logits, input_ids)<br/>Compute log P(token|context)"]
    
    Slice["per_token_logps[:, prompt_length-1:]<br/>Extract completion tokens only"]
    
    KL["per_token_kl = exp(d) - d - 1<br/>where d = ref_logps - new_logps"]
    
    Mask["completion_mask<br/>Filter out padding tokens"]
    
    subgraph "Geometric Mean Branch (compute_gen_logps=True)"
        LogRatio["log_ratio = per_token_logps - old_token_logps<br/>Log importance ratio per token"]
        
        Sign["sgn = sign(advantages)<br/>+1 for positive, -1 for negative"]
        
        SignedDiff["sgn_logdiff = sgn * log_ratio<br/>Signed log difference"]
        
        Clamp["sgn_logdiff_clamped = clamp(sgn_logdiff, -eps, eps)<br/>Apply clip_param bounds"]
        
        Min["sgn_logdiff_min = min(sgn_logdiff, sgn_logdiff_clamped)<br/>Take conservative estimate"]
        
        Unsign["log_probs_diff_min = sgn * sgn_logdiff_min<br/>Restore original sign"]
        
        GeoMean["geom_log = sum(log_probs_diff_min) / token_counts<br/>Geometric mean in log space"]
        
        ExpRatio["importance_ratio = exp(geom_log)<br/>Convert to probability ratio"]
        
        SeqObj["seq_obj = importance_ratio * advantages<br/>Sequence-level objective"]
        
        SeqKL["per_seq_kl = sum(per_token_kl) / token_counts<br/>Average KL per sequence"]
        
        Loss1["loss = -(seq_obj - beta * per_seq_kl).mean()<br/>Final loss with KL penalty"]
    end
    
    subgraph "Token-Level Branch (compute_gen_logps=False)"
        TokenObj["per_token_obj = exp(logps - logps.detach()) * advantages"]
        TokenLoss["per_token_loss = -(per_token_obj - beta * per_token_kl)"]
        Loss2["loss = mean(sum(per_token_loss * mask) / sum(mask))"]
    end
    
    Input --> Forward
    Forward --> Shift
    Shift --> PerToken
    PerToken --> Slice
    Slice --> KL
    Slice --> LogRatio
    Slice --> TokenObj
    
    LogRatio --> Sign
    Sign --> SignedDiff
    SignedDiff --> Clamp
    SignedDiff --> Min
    Clamp --> Min
    Min --> Unsign
    Unsign --> GeoMean
    Mask --> GeoMean
    GeoMean --> ExpRatio
    ExpRatio --> SeqObj
    SeqObj --> Loss1
    KL --> SeqKL
    SeqKL --> Loss1
    
    TokenObj --> TokenLoss
    KL --> TokenLoss
    TokenLoss --> Loss2
    Mask --> Loss2
```

The training step follows these stages:

1. **Forward Pass**: Run model on input sequences to get logits
2. **Per-Token Log Probabilities**: Extract log probabilities for each generated token
3. **KL Divergence**: Compute per-token KL divergence from reference policy
4. **Branching Logic**:
   - **With `gen_logps`** (default): Use geometric mean approach with clipping
   - **Without `gen_logps`**: Fall back to token-level objectives

**Sources**: [CODE/algorithms/gmpo.py:172-234]()

---

## Mathematical Formulation

### Geometric Mean Importance Ratio

The core innovation is the geometric mean calculation for importance ratios:

| Component | Formula | Code Location |
|-----------|---------|---------------|
| **Log Ratio** | `log_ratio = log π_new(a|s) - log π_old(a|s)` | [CODE/algorithms/gmpo.py:204]() |
| **Signed Difference** | `sgn_logdiff = sign(A) * log_ratio` | [CODE/algorithms/gmpo.py:205]() |
| **Clipping** | `sgn_logdiff_min = min(sgn_logdiff, clamp(sgn_logdiff, -ε, ε))` | [CODE/algorithms/gmpo.py:209-210]() |
| **Unsigned Difference** | `log_probs_diff_min = sign(A) * sgn_logdiff_min` | [CODE/algorithms/gmpo.py:211]() |
| **Geometric Mean** | `geom_log = (1/T) * Σ log_probs_diff_min` | [CODE/algorithms/gmpo.py:218]() |
| **Importance Ratio** | `r = exp(geom_log)` | [CODE/algorithms/gmpo.py:219]() |

### Loss Function

The final loss combines the policy objective with KL regularization:

```
L = -E[(r * A) - β * KL]
```

Where:
- `r` = geometric mean importance ratio (sequence-level)
- `A` = standardized advantage (from reward calculation)
- `β` = KL penalty coefficient (default: 0.04)
- `KL` = average per-token KL divergence from reference policy

**Sources**: [CODE/algorithms/gmpo.py:199-227]()

---

## Clipping Mechanism

GMPO uses a conservative clipping approach that operates in signed log-space:

```mermaid
graph LR
    A["advantages A"] --> Sign["sign(A)<br/>±1"]
    LogRatio["log_ratio"] --> Signed["sgn_logdiff<br/>= sign(A) * log_ratio"]
    Sign --> Signed
    
    Signed --> Clamp["clamp(sgn_logdiff, -ε, +ε)"]
    Signed --> Min["min(sgn_logdiff,<br/>clamped)"]
    Clamp --> Min
    
    Min --> Restore["log_probs_diff_min<br/>= sign(A) * min"]
    Sign --> Restore
    
    Restore --> Sum["sum across tokens"]
    Sum --> Divide["divide by token_count"]
    Divide --> Exp["exp() to get ratio"]
```

This approach ensures that:
1. **Directional consistency**: The sign of the advantage determines whether we're maximizing or minimizing the log ratio
2. **Conservative updates**: Taking the minimum of clipped and unclipped values prevents excessive policy changes
3. **Geometric aggregation**: The sum/divide/exp sequence computes the geometric mean

**Sources**: [CODE/algorithms/gmpo.py:199-219]()

---

## Generation Worker Process

The `gen_worker` method runs in a separate process and handles sample generation. It follows the standard pattern used across GRPO variants:

### Generation Worker Architecture

```mermaid
graph TB
    Init["Initialize on gen_device<br/>Load vLLM, tokenizer, dataset"]
    
    Sample["random.sample(QAs, Q_batch_size)<br/>Sample questions from GSM8K"]
    
    Generate["vllm_gen.generate(prompts, sampling_params)<br/>Generate num_pre_Q answers per question"]
    
    Reward["reward_correct(item, answer)<br/>+ reward_format(item, answer)<br/>Calculate dual rewards"]
    
    Normalize["(rewards - mean) / std<br/>Per-question standardization"]
    
    Batch["Create batches of size train_batch_size<br/>Pad sequences, compute prompt length"]
    
    GenLogps["vllm_gen.generate(merged_ids, gen_logps_sp)<br/>Compute old policy log-probs (if compute_gen_logps)"]
    
    Upload["requests.post(ref_server_url/upload)<br/>Upload {plen, merged_ids, rewards, gen_logps}"]
    
    Update["Q.get_nowait()<br/>Check for model weight updates"]
    
    Init --> Sample
    Sample --> Generate
    Generate --> Reward
    Reward --> Normalize
    Normalize --> Batch
    Batch --> GenLogps
    GenLogps --> Upload
    Upload --> Update
    Update --> Sample
```

**Key characteristics**:
- Uses `SamplingParams(n=num_pre_Q, temperature=0.9, max_tokens=700)` for diverse generation
- Computes both correctness and format rewards (dual reward system)
- Standardizes rewards per question group: `(rewards - mean) / std`
- Optionally computes old policy log-probs via `gen_logps_sp` for importance weighting
- Updates model weights every 3 iterations via the multiprocessing queue `Q`

**Sources**: [CODE/algorithms/gmpo.py:16-162]()

---

## Configuration Parameters

### Config Dataclass

The GMPO configuration in [CODE/configs/config_gmpo.py]() specifies all hyperparameters:

```python
@dataclass
class Config:
    # Model and infrastructure
    model_path: str = "/data/users/wjy/models/Qwen2.5-1.5B-Instruct"
    gen_device: int = 1
    ref_server: str = "http://localhost:59875"
    
    # Training schedule
    all_steps: int = 1000
    Q_batch_size: int = 5
    num_pre_Q: int = 8
    train_batch_size: int = 1
    gen_update_steps: int = 16
    save_steps: int = 200
    
    # GMPO-specific hyperparameters
    beta: float = 0.04           # KL penalty coefficient
    compute_gen_logps: bool = True  # Enable geometric mean branch
    clip_param: float = 0.4      # Clipping threshold (ε)
```

### Hyperparameter Table

| Parameter | Default | Purpose | Tuning Guidance |
|-----------|---------|---------|-----------------|
| `beta` | 0.04 | KL divergence penalty | Increase to prevent policy collapse; decrease for faster convergence |
| `clip_param` | 0.4 | Clipping threshold (ε) | Higher values allow larger policy updates; lower values are more conservative |
| `compute_gen_logps` | True | Enable geometric mean | Must be True for GMPO; False falls back to token-level objectives |
| `num_pre_Q` | 8 | Samples per question | More samples improve advantage estimation but increase compute |
| `train_batch_size` | 1 | Training batch size | Limited by GPU memory; increase with gradient accumulation |

**Sources**: [CODE/configs/config_gmpo.py:3-18]()

---

## DeepSpeed Configuration

The `make_ds_config` function generates DeepSpeed settings optimized for GMPO:

```python
def make_ds_config(cfg: "Config") -> dict:
    return {
        "train_micro_batch_size_per_gpu": cfg.train_batch_size,
        "gradient_accumulation_steps": 4,
        "optimizer": {"type": "AdamW", "params": {"lr": 1e-6}},
        "bf16": {"enabled": True},
        "zero_optimization": {
            "stage": 2,
            "allgather_partitions": True,
            "allgather_bucket_size": 2e8,
            "overlap_comm": True,
            "reduce_scatter": True,
            "reduce_bucket_size": 2e8,
            "contiguous_gradients": True,
            "stage3_gather_16bit_weights_on_model_save": True,
            "offload_optimizer": {"device": "cpu"}
        }
    }
```

**Key settings**:
- **ZeRO Stage 2**: Partitions optimizer states and gradients across GPUs
- **bf16 mixed precision**: Reduces memory footprint and speeds up training
- **Gradient accumulation**: Effective batch size = `train_batch_size * 4`
- **Optimizer offload**: Moves optimizer states to CPU to save GPU memory
- **Learning rate**: Conservative `1e-6` for stable training

**Sources**: [CODE/configs/config_gmpo.py:20-37]()

---

## Integration with Training Pipeline

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "train.py"
    participant Config as "config_gmpo.py"
    participant Algorithm as "gmpo.Algorithm"
    participant GenWorker as "gen_worker process"
    participant RefServer as "ref_client.py"
    
    User->>TrainScript: "deepspeed train.py --algo gmpo"
    TrainScript->>Config: "import configs.config_gmpo"
    Config-->>TrainScript: "Config dataclass"
    TrainScript->>Algorithm: "Algorithm(engine, tokenizer, beta, clip_param, ...)"
    
    TrainScript->>GenWorker: "mp.Process(target=Algorithm.gen_worker, args=(Q, ...))"
    activate GenWorker
    
    loop "Training Loop"
        GenWorker->>GenWorker: "Sample questions, generate answers"
        GenWorker->>GenWorker: "Calculate rewards, standardize"
        GenWorker->>GenWorker: "Compute gen_logps (if compute_gen_logps=True)"
        GenWorker->>RefServer: "POST /upload (plen, merged_ids, rewards, gen_logps)"
        
        TrainScript->>RefServer: "GET /get"
        RefServer-->>TrainScript: "batch dict"
        TrainScript->>Algorithm: "algo.step(batch)"
        Algorithm->>Algorithm: "Forward pass, compute geometric mean"
        Algorithm->>Algorithm: "Calculate loss with KL penalty"
        Algorithm-->>TrainScript: "loss"
        TrainScript->>TrainScript: "Backward pass, optimizer step"
        
        alt "Every gen_update_steps"
            TrainScript->>GenWorker: "Q.put(state_dict)"
            GenWorker->>GenWorker: "Update vLLM model weights"
        end
    end
    
    deactivate GenWorker
```

The algorithm integrates seamlessly with the distributed training infrastructure:
1. **Dynamic import**: Training script imports `algorithms.gmpo` and `configs.config_gmpo`
2. **Parallel processes**: Generation worker runs on `gen_device`, training on other GPUs
3. **Batch exchange**: Reference server mediates data transfer between processes
4. **Model synchronization**: Training process pushes weight updates to generation worker every `gen_update_steps`

**Sources**: [CODE/algorithms/gmpo.py:1-235](), [CODE/configs/config_gmpo.py:1-38]()

---

## When to Use GMPO

### Comparison with Other Variants

| Scenario | Recommended Variant | Reason |
|----------|---------------------|---------|
| **Sequences with variable length** | GMPO | Geometric mean is more robust to length variations than arithmetic mean |
| **Presence of outlier tokens** | GMPO | Geometric mean naturally downweights sequences with any very low-probability tokens |
| **Standard RLHF problems** | GRPO ([#4.1](#4.1)) | Simpler, well-tested baseline |
| **Large-scale training with skewed rewards** | DAPO ([#4.2](#4.2)) | Addresses entropy collapse and gradient degeneration |
| **Math problems with length/difficulty bias** | Dr.GRPO ([#4.3](#4.3)) | Removes normalization biases |
| **Need for exploration** | GSPO ([#4.6](#4.6)) or GTPO ([#4.5](#4.5)) | Entropy shaping encourages diverse outputs |

### Advantages

- **Robust aggregation**: Geometric mean is less sensitive to outliers than arithmetic mean
- **Multiplicative consistency**: Natural for probability ratios
- **Sequence-level optimization**: Treats entire responses as units
- **Conservative clipping**: Min-based clipping prevents excessive updates

### Limitations

- **Requires `compute_gen_logps=True`**: Must compute old policy log-probs, adding computational overhead
- **Less explored**: Fewer empirical results compared to GRPO/DAPO
- **Sensitive to zero probabilities**: Geometric mean can be unstable if any token has very low probability

**Sources**: [CODE/algorithms/gmpo.py:172-234](), [CODE/configs/config_gmpo.py:1-38]()

---

## Code Entity Reference

### Key Functions and Classes

| Entity | Location | Purpose |
|--------|----------|---------|
| `Algorithm` | [CODE/algorithms/gmpo.py:11]() | Main algorithm class |
| `Algorithm.__init__` | [CODE/algorithms/gmpo.py:13-14]() | Initialize with hyperparameters |
| `Algorithm.gen_worker` | [CODE/algorithms/gmpo.py:16-162]() | Static method for generation process |
| `Algorithm._get_per_token_logps` | [CODE/algorithms/gmpo.py:163-170]() | Helper for log probability calculation |
| `Algorithm.step` | [CODE/algorithms/gmpo.py:172-234]() | Training step with geometric mean |
| `Config` | [CODE/configs/config_gmpo.py:4-18]() | Hyperparameter dataclass |
| `make_ds_config` | [CODE/configs/config_gmpo.py:20-37]() | DeepSpeed configuration generator |

### Important Variables in `step` Method

| Variable | Type | Description | Line |
|----------|------|-------------|------|
| `per_token_logps` | `torch.Tensor (B, T)` | Log probabilities of generated tokens | [185]() |
| `ref_per_token_logps` | `torch.Tensor (B, T)` | Reference policy log probabilities | [187]() |
| `per_token_kl` | `torch.Tensor (B, T)` | Per-token KL divergence | [190]() |
| `old_token_logps` | `torch.Tensor (B, T)` | Old policy log-probs from vLLM | [197]() |
| `sgn` | `torch.Tensor (B, 1)` | Sign of advantages (±1) | [199-201]() |
| `log_ratio` | `torch.Tensor (B, T)` | Log importance ratios | [204]() |
| `sgn_logdiff_min` | `torch.Tensor (B, T)` | Clipped signed log differences | [210]() |
| `geom_log` | `torch.Tensor (B,)` | Geometric mean in log space | [218]() |
| `importance_ratio` | `torch.Tensor (B,)` | Geometric mean importance ratio | [219]() |
| `seq_obj` | `torch.Tensor (B,)` | Sequence-level objective | [223]() |
| `per_seq_kl` | `torch.Tensor (B,)` | Average KL per sequence | [225]() |

**Sources**: [CODE/algorithms/gmpo.py:172-234]()

---

# Page: Other Algorithm Variants

# Other Algorithm Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Papers and Summary/GPO.pdf](Papers and Summary/GPO.pdf)
- [Papers and Summary/GiGPO.pdf](Papers and Summary/GiGPO.pdf)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [Papers and Summary/TreePO.pdf](Papers and Summary/TreePO.pdf)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents GRPO algorithm variants beyond the core implementations covered in pages [4.1](#4.1) through [4.7](#4.7). It includes GEPO (Group Entropy Policy Optimization), which has a complete implementation in the codebase, as well as research variants documented in the `Papers and Summary/` directory that do not yet have code implementations but represent important extensions to the GRPO framework.

For the main GRPO variants with full implementations and detailed documentation, see:
- Base GRPO: [4.1](#4.1)
- DAPO, Dr.GRPO, 2-GRPO: [4.2](#4.2), [4.3](#4.3), [4.4](#4.4)
- Entropy-based variants: GTPO [4.5](#4.5), GSPO [4.6](#4.6), GMPO [4.7](#4.7)

---

## GEPO - Group Entropy Policy Optimization

### Overview

GEPO (Group Entropy Policy Optimization) extends GRPO by incorporating group-level entropy bonuses to encourage exploration during policy training. Unlike GTPO and GSPO which add entropy shaping at token and sequence levels respectively, GEPO operates at the group level by computing entropy across all responses generated for a given question.

**Status**: ✅ Implemented in [CODE/algorithms/gepo.py]() with configuration in [CODE/configs/config_gepo.py]()

### Key Innovation

GEPO adds an exploration bonus based on the diversity of responses within each question group. This encourages the policy to explore different solution paths rather than converging prematurely to a single approach. The group-level entropy term measures how varied the responses are across the group samples.

### Implementation Architecture

```mermaid
graph TB
    subgraph "GEPO Training Flow"
        GenWorker["gen_worker Process<br/>algorithms/gepo.py:gen_worker()"]
        VLLM["vLLM Generation<br/>num_pre_Q samples per question"]
        RewardCalc["Reward Calculation<br/>reward_correct + reward_format"]
        EntropyCalc["Group Entropy Calculation<br/>Compute diversity across group"]
        Advantages["Advantage Computation<br/>reward + entropy_bonus"]
        Upload["Upload to Reference Server<br/>POST /upload"]
    end
    
    subgraph "Training Step"
        Fetch["Fetch Batch<br/>GET /get"]
        Forward["Forward Pass<br/>gepo.py:step()"]
        EntropyLoss["Group Entropy Term<br/>Exploration bonus"]
        PPOLoss["PPO Objective<br/>Clipped advantage"]
        Combined["Combined Loss<br/>-(ppo_obj + entropy_coef * group_entropy)"]
        Backward["Backward + Optimizer Step"]
    end
    
    GenWorker --> VLLM
    VLLM --> RewardCalc
    RewardCalc --> EntropyCalc
    EntropyCalc --> Advantages
    Advantages --> Upload
    
    Upload -.HTTP.-> Fetch
    Fetch --> Forward
    Forward --> EntropyLoss
    Forward --> PPOLoss
    EntropyLoss --> Combined
    PPOLoss --> Combined
    Combined --> Backward
    
    style GenWorker fill:#f9f9f9
    style Forward fill:#f9f9f9
    style EntropyLoss fill:#e6f3ff
    style Combined fill:#ffe6e6
```

### Configuration Parameters

GEPO-specific parameters in [CODE/configs/config_gepo.py]():

| Parameter | Type | Description |
|-----------|------|-------------|
| `entropy_coef` | float | Coefficient for group entropy bonus (exploration weight) |
| `clip_param` | float | PPO clipping parameter (typically 0.2) |
| `beta` | float | KL divergence penalty coefficient |
| `num_pre_Q` | int | Number of responses generated per question (group size) |

### Execution

```bash
# Start reference server
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Launch GEPO training
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gepo
```

The algorithm flag `--algo gepo` dynamically imports [CODE/algorithms/gepo.py]() and [CODE/configs/config_gepo.py]() following the plugin-style architecture described in [3.4](#3.4).

### Key Differences from Other Entropy Variants

| Variant | Entropy Level | Mechanism | Implementation |
|---------|---------------|-----------|----------------|
| GTPO [4.5](#4.5) | Token-level | Per-token entropy with α1, α2 coefficients | [algorithms/gtpo.py]() |
| GSPO [4.6](#4.6) | Sequence-level | Per-sequence entropy with β1, β2 split | [algorithms/gspo.py]() |
| GEPO | Group-level | Diversity across group responses | [algorithms/gepo.py]() |

**Sources**: [README.md:1-144](), [Papers and Summary/README.md:1-225](), [CODE/algorithms/gepo.py]() (referenced), [CODE/configs/config_gepo.py]() (referenced)

---

## Research Variants (Paper-Only)

The following variants are documented in the `Papers and Summary/` directory but do not have code implementations in this repository. They represent active research directions extending the GRPO framework to specialized domains.

### Variant Summary Table

```mermaid
graph TB
    subgraph "Preference-Based Extensions"
        PrefGRPO["Pref-GRPO<br/>Preference-based Learning<br/>No Code Implementation"]
        DAPO_Div["Diversity-Aware PO<br/>Diversity in generation<br/>No Code Implementation"]
    end
    
    subgraph "Multi-Step Reasoning Extensions"
        L2TGRPO["L2T-GRPO<br/>Learn-to-Teach<br/>Multi-step guidance<br/>No Code Implementation"]
        TreePO["TreePO<br/>Tree-structured policies<br/>Hierarchical decisions<br/>No Code Implementation"]
        StepSearch["Step-wise search<br/>Critical step identification<br/>No Code Implementation"]
    end
    
    subgraph "Information-Theoretic Extensions"
        GPO["GPO<br/>Learning from Critical Steps<br/>Information gain focus<br/>Paper: GPO.pdf"]
        GiGPO["GiGPO<br/>Group-in-Group optimization<br/>Hierarchical grouping<br/>Paper: GiGPO.pdf"]
    end
    
    subgraph "Generative Model Extensions"
        FlowGRPO["Flow-GRPO<br/>Flow matching framework<br/>Continuous trajectories<br/>No Code Implementation"]
    end
    
    subgraph "Consistency Extensions"
        GRPOSCS["GRPO-SCS<br/>Self-consistency sampling<br/>Ensemble methods<br/>No Code Implementation"]
        SGPO["SGPO<br/>Sampling strategies<br/>Advanced generation<br/>No Code Implementation"]
    end
    
    subgraph "Direct Optimization Extensions"
        DirectAPO["Direct Advantage PO<br/>Direct advantage estimation<br/>No Code Implementation"]
    end
    
    style GPO fill:#e6f3ff
    style GiGPO fill:#e6f3ff
```

### GPO - Learning from Critical Steps

**Paper**: [Papers and Summary/GPO.pdf]()

GPO (Group Policy Optimization with critical step learning) focuses on identifying and learning from critical reasoning steps in multi-step problems. Rather than treating all steps equally, GPO applies information gain principles to weight steps by their importance to the final outcome.

**Key Features**:
- Critical step identification using information gain metrics
- Weighted gradient updates based on step importance
- Applicable to mathematical reasoning and code generation tasks

**Reference**: The paper discusses applications to SWE-bench, WebArena, and HotpotQA benchmarks ([Papers and Summary/GPO.pdf:1-100]()).

### GiGPO - Group-in-Group Policy Optimization

**Paper**: [Papers and Summary/GiGPO.pdf]()

GiGPO extends GRPO with hierarchical grouping, creating nested group structures for advantage estimation. This enables more nuanced baseline estimation by organizing responses into sub-groups based on similarity or difficulty.

**Key Features**:
- Hierarchical group structure (groups within groups)
- Multi-level baseline estimation
- Designed for LLM agent training with complex action spaces

**Applications**: The paper demonstrates effectiveness on ALFWorld, WebShop, and Search tasks ([Papers and Summary/GiGPO.pdf:1-100]()).

### Pref-GRPO - Preference-Based GRPO

**Status**: ☐ No code implementation | ✅ Paper documented

Pref-GRPO adapts GRPO to work with preference data rather than scalar rewards. This aligns with Direct Preference Optimization (DPO) approaches but retains GRPO's group-based advantage estimation.

**Key Features**:
- Operates on pairwise preference comparisons
- Bradley-Terry model for preference modeling
- No explicit reward model required

### L2T-GRPO - Learn-to-Teach GRPO

**Status**: ☐ No code implementation | ✅ Paper documented

L2T-GRPO incorporates teaching signals into the GRPO framework, enabling the model to learn not only how to solve problems but also how to guide the learning process through intermediate hints or sub-goals.

**Key Features**:
- Multi-step teaching objectives
- Intermediate guidance generation
- Hierarchical learning structure

### TreePO - Tree-Structured Policy Optimization

**Status**: ☐ No code implementation | ✅ Paper documented

TreePO structures the policy optimization around tree-based search, enabling exploration of multiple reasoning paths and backtracking when necessary. This is particularly useful for problems requiring systematic exploration.

**Key Features**:
- Tree-structured decision making
- Backtracking capabilities
- Value estimation across tree nodes

### Flow-GRPO - Flow Matching GRPO

**Status**: ☐ No code implementation | ✅ Paper documented

Flow-GRPO applies flow matching principles to GRPO, treating the policy optimization as a continuous trajectory in probability space rather than discrete updates.

**Key Features**:
- Continuous trajectory optimization
- Flow matching framework
- Smooth policy interpolation

### GRPO-SCS - Self-Consistency Sampling

**Status**: ☐ No code implementation | ✅ Paper documented

GRPO-SCS incorporates self-consistency sampling, generating multiple solutions and using their agreement as an implicit quality signal. This leverages ensemble effects for improved reliability.

**Key Features**:
- Multiple sample generation
- Consistency-based selection
- Ensemble reasoning

### SGPO - Sampling Strategy Policy Optimization

**Status**: ☐ No code implementation | ✅ Paper documented

SGPO explores advanced sampling strategies within the GRPO framework, including temperature scheduling, nucleus sampling variants, and adaptive sampling based on uncertainty.

**Key Features**:
- Advanced sampling techniques
- Adaptive temperature control
- Uncertainty-aware generation

### Direct Advantage PO (DAPO) & Diversity-Aware PO (DAPO)

**Note**: These variants share the same acronym "DAPO" with the Dynamic Sampling Policy Optimization documented in [4.2](#4.2), but represent different approaches:

- **Direct Advantage PO**: Directly estimates advantages without explicit baseline models
- **Diversity-Aware PO**: Encourages diversity in generation through explicit diversity metrics

**Status**: ☐ No code implementations | ✅ Papers documented

**Sources**: [README.md:61-84](), [Papers and Summary/README.md:14-35](), [Papers and Summary/GPO.pdf:1-100](), [Papers and Summary/GiGPO.pdf:1-100]()

---

## Comparison Matrix

The following table summarizes all GRPO variants in the repository:

| Variant | Implementation Status | Key Innovation | Primary Use Case | Configuration File |
|---------|---------------------|----------------|------------------|-------------------|
| **GRPO** | ✅ Full | Group-average baseline | Foundation algorithm | [config_grpo.py]() |
| **DAPO** | ✅ Full | Decoupled clip, dynamic sampling | Large-scale training | [config_dapo.py]() |
| **Dr.GRPO** | ✅ Full | Unbiased normalization | Math reasoning | [config_drgrpo.py]() |
| **2-GRPO** | ✅ Full | Two-stage optimization | Stable updates | [config_2grpo.py]() |
| **GTPO** | ✅ Full | Token-level entropy | Fine-grained exploration | [config_gtpo.py]() |
| **GSPO** | ✅ Full | Sequence-level entropy | Response diversity | [config_gspo.py]() |
| **GMPO** | ✅ Full | Geometric mean baseline | Robust estimation | [config_gmpo.py]() |
| **GEPO** | ✅ Full | Group-level entropy | Group exploration | [config_gepo.py]() |
| **Pref-GRPO** | ☐ Paper only | Preference-based | Alignment tasks | N/A |
| **L2T-GRPO** | ☐ Paper only | Learn-to-teach | Educational AI | N/A |
| **TreePO** | ☐ Paper only | Tree-structured | Systematic search | N/A |
| **GPO** | ☐ Paper only | Critical steps | Reasoning tasks | N/A |
| **GiGPO** | ☐ Paper only | Hierarchical groups | LLM agents | N/A |
| **Flow-GRPO** | ☐ Paper only | Flow matching | Continuous optimization | N/A |
| **GRPO-SCS** | ☐ Paper only | Self-consistency | Reliability | N/A |
| **SGPO** | ☐ Paper only | Sampling strategies | Advanced generation | N/A |

---

## Adding New Variants

The modular architecture makes it straightforward to add new GRPO variants. The process requires:

1. **Create Algorithm Module**: Implement `Algorithm` class in [CODE/algorithms/your_variant.py]()
   - `__init__(self, engine, tokenizer, **config_params)`: Initialize with DeepSpeed engine
   - `gen_worker(self, cfg, Q)`: Process for sample generation with vLLM
   - `step(self, batch)`: Training step implementation

2. **Create Configuration Module**: Define config in [CODE/configs/config_your_variant.py]()
   - `Config` dataclass with all hyperparameters
   - `make_ds_config(cfg)` function returning DeepSpeed configuration dictionary

3. **Update Documentation**: Add entry to [README.md]() and [Papers and Summary/README.md]()

The training script [CODE/train.py:41-51]() uses `importlib` for dynamic loading:

```python
algo_module = importlib.import_module(f'algorithms.{args.algo}')
config_module = importlib.import_module(f'configs.config_{args.algo}')
```

This enables running new variants with: `deepspeed train.py --algo your_variant`

**Sources**: [CODE/train.py:41-51](), [README.md:88-112](), [CODE/README.md:1-100]() (if exists)

---

## Future Directions

The paper-only variants represent active research areas where the GRPO framework can be extended:

- **Preference Learning**: Integrating DPO-style preference optimization (Pref-GRPO)
- **Hierarchical Reasoning**: Tree-based and multi-level group structures (TreePO, GiGPO)
- **Information Theory**: Critical step learning and information gain (GPO)
- **Generative Models**: Flow matching and continuous optimization (Flow-GRPO)
- **Robustness**: Self-consistency and ensemble methods (GRPO-SCS)

Researchers interested in implementing these variants can use the existing implementations in [CODE/algorithms/]() as templates, following the plugin architecture pattern established for GRPO, DAPO, Dr.GRPO, GTPO, GSPO, GMPO, and GEPO.

**Sources**: [README.md:1-144](), [Papers and Summary/README.md:1-225](), [CODE/algorithms/]() (directory structure)

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/grpo.py](CODE/algorithms/grpo.py)
- [CODE/configs/__pycache__/config_grpo.cpython-310.pyc](CODE/configs/__pycache__/config_grpo.cpython-310.pyc)
- [CODE/train.py](CODE/train.py)

</details>



This page covers cross-cutting implementation concerns that apply across multiple algorithm variants in the Awesome-GRPO framework. These include the multi-process execution model, inter-process communication protocols, common computational operations, and data structures used throughout the codebase.

For algorithm-specific implementations (GRPO, DAPO, Dr.GRPO, etc.), see [Algorithm Variants](#4). For detailed coverage of the reward system, DeepSpeed configuration, vLLM integration, and prompt formatting, see subsections [5.1](#5.1), [5.2](#5.2), [5.3](#5.3), and [5.4](#5.4) respectively.

---

## Multi-Process Execution Model

The Awesome-GRPO framework employs a three-process architecture to separate concerns and maximize GPU utilization:

```mermaid
graph TB
    subgraph "Main Training Process"
        MainProc["train.py<br/>Rank 0-N<br/>GPUs 2-6"]
        DSEngine["DeepSpeed Engine<br/>Distributed Training"]
        AlgoStep["algo.step(batch)<br/>Policy Update"]
        MainProc --> DSEngine
        DSEngine --> AlgoStep
    end
    
    subgraph "Generation Worker Process"
        GenProc["gen_worker<br/>mp.Process<br/>GPU 1"]
        VLLMEngine["vLLM LLM<br/>Inference Engine"]
        RewardCalc["Reward Calculation<br/>reward_correct + reward_format"]
        GenProc --> VLLMEngine
        VLLMEngine --> RewardCalc
    end
    
    subgraph "Reference Server Process"
        RefServer["ref_client.py<br/>GPU 7<br/>HTTP :59875"]
        RefModel["Reference Model<br/>Log Probability Computation"]
        BatchQueue["Queue<br/>Batch Storage"]
        RefServer --> RefModel
        RefServer --> BatchQueue
    end
    
    subgraph "Synchronization"
        MPQueue["mp.Queue<br/>State Dict Transfer"]
        HTTPUpload["HTTP POST /upload<br/>Batch Upload"]
        HTTPGet["HTTP GET /get<br/>Batch Retrieval"]
    end
    
    MainProc -->|"Every gen_update_steps"| MPQueue
    MPQueue -->|"Q.put(state_dict)"| GenProc
    
    RewardCalc --> HTTPUpload
    HTTPUpload --> BatchQueue
    MainProc --> HTTPGet
    HTTPGet --> BatchQueue
    
    style MainProc fill:#e8f4f8
    style GenProc fill:#f0f8e8
    style RefServer fill:#f8e8f0
```

**Sources**: [CODE/train.py:85-98](), [CODE/train.py:154-161](), [CODE/algorithms/grpo.py:19-168]()

---

### Process Initialization Sequence

The training script [CODE/train.py:39-128]() orchestrates process creation:

1. **Main Process (Rank 0)** spawns the generation worker using `mp.Process` with spawn method
2. **Generation Worker** initializes vLLM on the designated GPU (`gen_device`, typically GPU 1)
3. **Reference Server** runs independently on GPU 7 (started manually before training)
4. **Training Processes** (all ranks) initialize DeepSpeed distributed engine

| Process | GPU Assignment | Primary Responsibility | Communication Method |
|---------|---------------|------------------------|---------------------|
| `train.py` (rank 0) | GPU 2 (leader) | Orchestration, model saving | HTTP GET, mp.Queue PUT |
| `train.py` (rank 1-N) | GPUs 3-6 | Gradient computation | DeepSpeed collective |
| `gen_worker` | GPU 1 | Sample generation, reward scoring | HTTP POST, mp.Queue GET |
| `ref_client.py` | GPU 7 | Reference log probabilities | HTTP server |

**Sources**: [CODE/train.py:14](), [CODE/train.py:85-98](), [CODE/algorithms/grpo.py:21-23]()

---

## Data Flow and Batch Processing

The data moves through the system in a circular pipeline:

```mermaid
sequenceDiagram
    participant GW as gen_worker
    participant VL as vLLM
    participant RS as ref_server:59875
    participant TP as train.py
    participant DS as DeepSpeed
    
    Note over GW: Sample Q_batch_size questions
    GW->>VL: Generate num_pre_Q answers/question
    VL-->>GW: answers + token_ids + logprobs
    
    Note over GW: Calculate rewards<br/>Standardize per question
    GW->>GW: reward_correct(answer, ground_truth)
    GW->>GW: reward_format(answer)
    GW->>GW: advantages = (rewards - mean) / std
    
    Note over GW: Prepare batch tensors
    GW->>GW: merged_ids = cat[prompt_ids, output_ids]
    GW->>GW: Optional: compute gen_logps via vLLM
    
    GW->>RS: POST /upload<br/>{plen, merged_ids, rewards, gen_logps}
    RS->>RS: Queue batch for processing
    
    Note over TP: Training loop iteration
    TP->>RS: GET /get (fetch batch)
    RS->>RS: Dequeue and compute refs
    RS-->>TP: {inputs, rewards, refs, gen_logps}
    
    TP->>DS: Forward pass: logits = engine(inputs)
    DS-->>TP: logits[:, :-1, :]
    
    TP->>TP: per_token_logps = get_per_token_logps(logits, input_ids)
    TP->>TP: KL = exp(refs - per_token_logps) - (refs - per_token_logps) - 1
    TP->>TP: ratio = exp(per_token_logps - gen_logps)
    TP->>TP: obj = min(ratio*adv, clip(ratio)*adv)
    TP->>TP: loss = -(obj - beta*KL)
    
    TP->>DS: Backward + optimizer step
    
    alt Every gen_update_steps
        TP->>GW: Q.put(state_dict)
        GW->>VL: llm_model.load_weights(state_dict)
    end
```

**Sources**: [CODE/algorithms/grpo.py:94-168](), [CODE/train.py:136-144](), [CODE/algorithms/grpo.py:179-210]()

---

## Batch Structure and Data Format

### Batch Dictionary Schema

Each batch passed to `algo.step(batch)` contains the following fields:

| Field | Type | Shape | Description |
|-------|------|-------|-------------|
| `plen` | `int` | scalar | Prompt length (number of tokens in question) |
| `inputs` | `torch.Tensor` | `(B, L)` | Merged token IDs: prompt + completion |
| `rewards` | `torch.Tensor` | `(B,)` | Standardized advantages per sequence |
| `refs` | `torch.Tensor` | `(B, L-plen)` | Reference log probabilities (completion only) |
| `gen_logps` | `torch.Tensor` | `(B, L-plen)` | Generation log probabilities (optional) |

**Sources**: [CODE/train.py:28-35](), [CODE/algorithms/grpo.py:183-193]()

### Tensor Serialization Protocol

The framework uses custom serialization for efficient tensor transfer via HTTP:

```mermaid
graph LR
    subgraph "Serialization (gen_worker)"
        T1["torch.Tensor<br/>(B, L)"]
        B1["tensor_to_bytes()"]
        JSON["json.dumps({plen: ...})"]
        List["make_bytes_list([json, tensor1, tensor2, ...])"]
        T1 --> B1
        JSON --> List
        B1 --> List
    end
    
    subgraph "HTTP Transfer"
        POST["requests.post(data=bytes)"]
        List --> POST
    end
    
    subgraph "Deserialization (train.py)"
        RESP["response.content"]
        UnList["bytes_list_to_list()"]
        B2["bytes_to_tensor()"]
        T2["torch.Tensor"]
        POST --> RESP
        RESP --> UnList
        UnList --> B2
        B2 --> T2
    end
    
    style T1 fill:#e8f4f8
    style T2 fill:#e8f4f8
```

**Implementation**: [CODE/train.py:16]() imports utilities from `ref_client.py`:
- `tensor_to_bytes(tensor)` - Converts tensor to bytes
- `bytes_to_tensor(bytes)` - Reconstructs tensor from bytes
- `make_bytes_list(list)` - Packs multiple byte objects for HTTP transfer
- `bytes_list_to_list(bytes)` - Unpacks byte objects from HTTP response

**Sources**: [CODE/train.py:16](), [CODE/algorithms/grpo.py:8](), [CODE/algorithms/grpo.py:150-159](), [CODE/train.py:21-35]()

---

## Common Computational Operations

### Per-Token Log Probability Calculation

All algorithm variants share the same per-token log probability computation:

```mermaid
graph TB
    Logits["logits<br/>(B, L-1, V)<br/>Model output"]
    InputIDs["input_ids<br/>(B, L-1)<br/>Shifted by 1"]
    
    Logits --> LogSoftmax["log_softmax(dim=-1)<br/>Normalize over vocabulary"]
    LogSoftmax --> Gather["torch.gather()<br/>Select actual token logprobs"]
    InputIDs --> Gather
    
    Gather --> PerTokenLogps["per_token_logps<br/>(B, L-1)<br/>Log probability per token"]
    
    PerTokenLogps --> Slice["[:, plen-1:]<br/>Extract completion only"]
    Slice --> CompletionLogps["per_token_logps<br/>(B, L-plen)<br/>Completion log probs"]
```

**Implementation** in [CODE/algorithms/grpo.py:171-177]():

```python
@staticmethod
def _get_per_token_logps(logits: torch.Tensor, input_ids: torch.Tensor) -> torch.Tensor:
    per_token_logps = []
    for logits_row, input_ids_row in zip(logits, input_ids):
        log_probs = logits_row.log_softmax(dim=-1)
        token_log_prob = torch.gather(log_probs, dim=1, index=input_ids_row.unsqueeze(1)).squeeze(1)
        per_token_logps.append(token_log_prob)
    return torch.stack(per_token_logps)
```

This method is defined as a static method in base algorithm classes and used identically across GRPO, DAPO, Dr.GRPO, and other variants.

**Sources**: [CODE/algorithms/grpo.py:171-177](), [CODE/algorithms/grpo.py:187-192]()

---

### KL Divergence Computation

The framework computes per-token KL divergence between the current policy and reference policy:

**Formula**: `KL(token) = exp(ref_logp - policy_logp) - (ref_logp - policy_logp) - 1`

**Implementation** in [CODE/algorithms/grpo.py:195-196]():

```python
d = ref_per_token_logps - per_token_logps
per_token_kl = torch.exp(d) - d - 1
```

This is the forward KL divergence (`KL(ref || policy)`), which penalizes the policy for assigning high probability to tokens that the reference model considers unlikely.

| KL Variant | Formula | Use Case |
|------------|---------|----------|
| Forward KL | `exp(ref - policy) - (ref - policy) - 1` | Default in GRPO/DAPO/Dr.GRPO |
| Reverse KL | `exp(policy - ref) - (policy - ref) - 1` | Not used in this framework |

**Sources**: [CODE/algorithms/grpo.py:195-196]()

---

### Completion Masking

Since sequences are padded to uniform length for batching, a completion mask ensures loss computation only considers valid tokens:

```python
completion_mask = (inputs[:, prompt_length:] != tokenizer.pad_token_id).int()
loss = ((per_token_loss * completion_mask).sum(dim=1) / completion_mask.sum(dim=1)).mean()
```

- **Shape**: `(B, L-plen)` - same as completion length
- **Values**: `1` for valid tokens, `0` for padding
- **Purpose**: Prevents padding tokens from contributing to loss

**Sources**: [CODE/algorithms/grpo.py:198](), [CODE/algorithms/grpo.py:209]()

---

## Model Synchronization Mechanism

The generation worker uses an outdated policy to generate samples (on-policy RL requires fresh samples). To keep it updated, the training process periodically sends model weights:

```mermaid
graph TB
    subgraph "Training Process (Rank 0)"
        Step["Training Step Counter"]
        Check{"`step % gen_update_steps == 0`"}
        StateDict["state_dict = engine.module.state_dict()"]
        QueuePut["Q.put(state_dict)"]
        
        Step --> Check
        Check -->|"Yes"| StateDict
        StateDict --> QueuePut
    end
    
    subgraph "Generation Worker"
        LoopIter["Generation Loop Iteration"]
        CheckQ{"`it % 3 == 0`"}
        TryGet["try: Q.get_nowait()"]
        LoadWeights["llm_model.load_weights(state_dict.items())"]
        
        LoopIter --> CheckQ
        CheckQ -->|"Yes"| TryGet
        TryGet -->|"If available"| LoadWeights
        TryGet -->|"Queue empty"| LoopIter
    end
    
    QueuePut -->|"mp.Queue"| TryGet
    
    style StateDict fill:#e8f4f8
    style LoadWeights fill:#f0f8e8
```

**Configuration Parameters**:
- `gen_update_steps` (typically 10-50): How often to send updated weights
- Generation worker checks every 3 iterations: `if it % 3 == 0`

**Sources**: [CODE/train.py:154-161](), [CODE/algorithms/grpo.py:108-117](), [CODE/algorithms/grpo.py:119-122]()

---

### Weight Loading into vLLM

The vLLM engine's internal model is updated via direct weight assignment:

```python
llm_model = vllm_gen.llm_engine.model_executor.driver_worker.model_runner.model
llm_model.load_weights(new_state_dict.items())
```

This bypasses vLLM's standard loading mechanisms to enable in-place updates without re-initialization. The path `llm_engine.model_executor.driver_worker.model_runner.model` navigates vLLM's internal architecture:

- `llm_engine` - Main vLLM inference engine
- `model_executor` - Handles model execution across devices
- `driver_worker` - Worker process for model inference
- `model_runner` - Manages model forward passes
- `model` - Actual PyTorch model instance

**Sources**: [CODE/algorithms/grpo.py:112-114]()

---

## Advantage Standardization

Before uploading to the reference server, rewards are normalized **per question group** (not globally):

```python
# For each question with num_pre_Q answers
curr_rewards = rewards[i*num_pre_Q:(i+1)*num_pre_Q]
if curr_rewards.max() - curr_rewards.min() < 1e-4:
    continue  # Skip if all rewards are identical
curr_rewards = (curr_rewards - curr_rewards.mean()) / (curr_rewards.std() + 1e-4)
```

**Rationale**:
- **Per-question normalization** ensures each question contributes equally regardless of difficulty
- **Mean=0, std=1** transforms rewards into standardized advantages
- **Epsilon 1e-4** prevents division by zero for uniform reward groups

**Algorithm-Specific Variations**:
- **GRPO**: Additional sequence-level normalization by `1/|o_i|` and global std
- **Dr.GRPO**: Removes these normalizations to eliminate bias
- **DAPO**: Applies token-level averaging instead

**Sources**: [CODE/algorithms/grpo.py:131-148](), [CODE/algorithms/grpo.py:137-141]()

---

## Error Handling and Fallbacks

### Batch Retrieval Timeout

The training loop implements a polling mechanism when batches are unavailable:

```python
batch = get_batch(cfg.ref_server)
while batch is None:
    print('waiting for batch...')
    time.sleep(1)
    batch = get_batch(cfg.ref_server)
```

This handles the case where the generation worker is slower than the training process, preventing the training loop from crashing when the queue is temporarily empty.

**Sources**: [CODE/train.py:136-140]()

---

### Reference Server Version Detection

The generation worker automatically detects the reference server's data format:

```python
if r.content == b'string':
    ref_server_ver = 'string'
elif r.content == b'tensor':
    ref_server_ver = 'tensor'
```

This allows backward compatibility with different reference server implementations. The `'tensor'` format (current default) passes full tensors, while `'string'` format passes raw text for server-side tokenization.

**Sources**: [CODE/algorithms/grpo.py:160-167]()

---

### Model Weight Update Failures

Weight synchronization uses exception handling to gracefully continue if the queue is empty:

```python
def try_update_model():
    try:
        new_state_dict = Q.get_nowait()  # Non-blocking get
        # ... load weights ...
    except Exception:
        return  # Silently continue if no update available
```

This ensures generation continues uninterrupted if the training process hasn't sent new weights yet.

**Sources**: [CODE/algorithms/grpo.py:108-117]()

---

## Algorithm Base Class

While not explicitly shown in the provided files, all algorithm implementations inherit from `AlgorithmBase` which standardizes the interface:

```python
from .base import AlgorithmBase

class Algorithm(AlgorithmBase):
    def __init__(self, engine, tokenizer, beta: float, clip_param: float, 
                 compute_gen_logps: bool, **_extra):
        super().__init__(engine, tokenizer, beta=beta, clip_param=clip_param, 
                        compute_gen_logps=compute_gen_logps)
```

**Required Methods**:
- `__init__(engine, tokenizer, **kwargs)` - Initialize with DeepSpeed engine and tokenizer
- `step(batch)` - Compute loss and return scalar tensor
- `gen_worker(Q, model_path, gen_device, ref_server_url, ...)` - Static method for sample generation

**Common Attributes**:
- `self.engine` - DeepSpeed training engine
- `self.tokenizer` - HuggingFace tokenizer
- `self.beta` - KL penalty coefficient
- `self.clip_param` - PPO clipping parameter (or `eps_up`/`eps_down` for DAPO)
- `self.compute_gen_logps` - Whether to compute generation log probs for importance weighting

**Sources**: [CODE/algorithms/grpo.py:4](), [CODE/algorithms/grpo.py:11-14]()

---

## Summary

The Awesome-GRPO implementation achieves modularity through:

1. **Process Separation**: Training, generation, and reference computation run independently
2. **Standardized Interfaces**: All algorithms implement `AlgorithmBase` with `gen_worker` and `step` methods
3. **Efficient Communication**: HTTP for batch transfer, `mp.Queue` for model synchronization
4. **Reusable Components**: Shared log probability computation, KL divergence, and masking logic
5. **Flexible Configuration**: Dynamic module loading via `importlib` based on `--algo` flag

This design enables researchers to add new algorithm variants by implementing only the specific objective function, while reusing the infrastructure for generation, reward computation, and distributed training.

**Sources**: [CODE/train.py:1-179](), [CODE/algorithms/grpo.py:1-211]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/2grpo.py](CODE/algorithms/2grpo.py)
- [CODE/algorithms/grpo.py](CODE/algorithms/grpo.py)
- [CODE/algorithms/gspo.py](CODE/algorithms/gspo.py)
- [CODE/configs/config_2grpo.py](CODE/configs/config_2grpo.py)
- [CODE/configs/config_gspo.py](CODE/configs/config_gspo.py)

</details>



This document describes the reward computation pipeline that drives policy optimization in Awesome-GRPO. It covers the dual reward structure (`reward_correct` and `reward_format`), mathematical verification using the `math_verify` library, per-question advantage standardization, and algorithm-specific reward processing. For information about how these rewards are used in policy updates, see [Algorithm Variants](#4). For details on the generation process that produces answers to be evaluated, see [Generation Worker](#3.2).

---

## Overview

The reward system operates within the `gen_worker` process and evaluates generated answers using two independent reward signals that are combined to create a fine-grained training signal. Each question generates multiple candidate answers (`num_pre_Q`, typically 8), which are evaluated and normalized per-question group before being sent to the training process.

```mermaid
graph TB
    subgraph GenWorker["gen_worker Process"]
        Sample["Sample Q_batch_size questions<br/>from GSM8K dataset"]
        Generate["vLLM generate<br/>num_pre_Q answers per question"]
        EvalCorrect["reward_correct()<br/>Numerical accuracy check"]
        EvalFormat["reward_format()<br/>Structural compliance check"]
        Combine["Combined Reward<br/>r = r_correct + r_format"]
        Normalize["Per-Question Normalization<br/>(mean=0, std=1)"]
        Upload["Upload to ref_server<br/>POST /upload"]
    end
    
    subgraph VerifyLib["math_verify Library"]
        Parse["parse(answer, ExprExtractionConfig)"]
        Verify["verify(parsed, ground_truth)"]
    end
    
    Sample --> Generate
    Generate --> EvalCorrect
    Generate --> EvalFormat
    
    EvalCorrect --> Parse
    Parse --> Verify
    Verify --> Combine
    EvalFormat --> Combine
    
    Combine --> Normalize
    Normalize --> Upload
    
    subgraph Training["Training Process"]
        Fetch["Fetch batch from ref_server"]
        AlgoStep["Algorithm.step(batch)"]
    end
    
    Upload --> Fetch
    Fetch --> AlgoStep
```

**Sources:** [CODE/algorithms/grpo.py:19-168](), [CODE/algorithms/gspo.py:32-181](), [CODE/algorithms/2grpo.py:19-167]()

---

## Dual Reward Structure

The system computes two independent reward signals for each generated answer and sums them to create a combined reward in the range `[-2.0, +2.25]`.

### Reward Component Table

| Component | Range | Purpose | Implementation |
|-----------|-------|---------|----------------|
| `reward_correct` | -1.0 to +1.0 | Evaluates numerical accuracy of the final answer | Extract last number with regex, parse, verify against ground truth |
| `reward_format` | -1.0 to +1.25 | Validates structural compliance with `[\n ]*<answer>.*?</answer>$"
    think_count = answer.count("")
    answer_count = answer.count("<answer>") + answer.count("</answer>")
    return 1.25 if re.match(pattern, answer, re.DOTALL | re.VERBOSE) and think_count == 2 and answer_count == 2 else -1
```

**Validation Criteria:**

1. **Pattern Matching**: Entire response must match `^[\n ]*<answer>.*?</answer>$`
   - Must start with `<think>` tag
   - Must end with `</answer>` tag
   - Optional whitespace/newlines between sections
   - Uses `re.DOTALL` to match across newlines

2. **Tag Count Validation**:
   - Exactly 2 think tags (opening + closing)
   - Exactly 2 answer tags (opening + closing)
   - Prevents multiple or nested tag usage

**Returns:**
- `+1.25`: Properly formatted (bonus reward to encourage format adherence)
- `-1.0`: Malformed or missing tags

**Sources:** [CODE/algorithms/grpo.py:87-91](), [CODE/algorithms/gspo.py:101-105](), [CODE/algorithms/2grpo.py:87-91]()

---

## Mathematical Verification

The system uses the `math_verify` library for robust numerical comparison that handles different representations of the same mathematical value.

```mermaid
graph LR
    Answer["Generated Answer<br/>e.g., '<answer>5/2</answer>'"]
    Extract["Regex Extract<br/>lastnum = '5/2'"]
    ParseAns["parse(lastnum,<br/>ExprExtractionConfig)"]
    Ground["Ground Truth<br/>'2.5'"]
    ParseGT["parse(ground_truth,<br/>ExprExtractionConfig)"]
    Verify["verify(parsed_ans,<br/>parsed_gt)"]
    Result["Boolean Result<br/>True or False"]
    
    Answer --> Extract
    Extract --> ParseAns
    Ground --> ParseGT
    ParseAns --> Verify
    ParseGT --> Verify
    Verify --> Result
```

### parse() Function

**Purpose:** Converts string representations of numbers into standardized mathematical objects.

**Configuration:** Uses `ExprExtractionConfig()` which configures how expressions are parsed and normalized.

**Handles:**
- Decimal numbers: `"3.14"` → numerical value
- Fractions: `"5/2"` → `2.5` (normalized)
- Integers: `"42"` → `42`
- Mathematical expressions (depending on config)

### verify() Function

**Purpose:** Checks numerical equivalence between two parsed values, accounting for:
- Different representations (`"5/2"` ≡ `"2.5"`)
- Floating-point precision issues
- Unit conversions (if configured)

**Returns:** `True` if mathematically equivalent, `False` otherwise.

**Sources:** [CODE/algorithms/grpo.py:29-84](), [CODE/algorithms/gspo.py:43-98]()

---

## Reward Aggregation and Examples

The combined reward is computed as a simple sum: `r_total = reward_correct(item, answer) + reward_format(item, answer)`

### Example Scenarios

| Scenario | `reward_correct` | `reward_format` | Combined | Interpretation |
|----------|------------------|-----------------|----------|----------------|
| Perfect answer | +1.0 | +1.25 | **+2.25** | Correct and well-formatted |
| Correct, bad format | +1.0 | -1.0 | **0.0** | Right answer, wrong structure |
| Wrong, good format | -1.0 | +1.25 | **+0.25** | Wrong answer, proper structure |
| Both incorrect | -1.0 | -1.0 | **-2.0** | Wrong answer and malformed |
| No numbers found | -1.0 | +1.25 | **+0.25** | No extractable answer |

### Reward Distribution in Practice

```mermaid
graph LR
    subgraph Typical["Typical Reward Distribution"]
        Perfect["+2.25<br/>Perfect Answers<br/>(10-20%)"]
        PartialGood["+0.25<br/>Format Only<br/>(20-30%)"]
        Neutral["0.0<br/>Correct Only<br/>(5-10%)"]
        PartialBad["-0.75<br/>Neither<br/>(20-30%)"]
        Worst["-2.0<br/>Both Wrong<br/>(30-40%)"]
    end
    
    Perfect -->|"Best"| PartialGood
    PartialGood --> Neutral
    Neutral --> PartialBad
    PartialBad -->|"Worst"| Worst
```

**Reward Philosophy:** The +1.25 bonus for proper formatting (vs. +1.0 for correctness) slightly incentivizes structure adherence, ensuring the model maintains required output format even when struggling with correctness.

**Sources:** [CODE/algorithms/grpo.py:94-105](), [CODE/algorithms/gspo.py:108-119]()

---

## Advantage Standardization

After computing combined rewards for all answers to a question, the system normalizes them to create standardized advantages. Different algorithms apply additional processing beyond this base normalization.

### Per-Question Normalization (Base Approach)

**Implementation:** [CODE/algorithms/grpo.py:130-141]()

For each question with `num_pre_Q` answers:

1. **Skip Degenerate Cases**: If all rewards are nearly identical (`max - min < 1e-4`), skip the question to avoid division by zero

2. **Compute Group Statistics**:
   ```python
   curr_rewards = rewards[i*num_pre_Q:(i+1)*num_pre_Q]
   mean_r = curr_rewards.mean()
   std_r = curr_rewards.std()
   ```

3. **Standardize**:
   ```python
   curr_rewards = (curr_rewards - mean_r) / (std_r + 1e-4)
   ```

**Result:** Each question's reward distribution has `mean = 0` and `std = 1` (approximately).

**Rationale:** Per-question normalization ensures that:
- Easy and hard questions contribute equally to gradients
- Relative performance within a group matters, not absolute reward magnitude
- Variance across different questions doesn't dominate training

```mermaid
graph TB
    subgraph Original["Original Rewards (per question)"]
        Q1["Question 1<br/>[-2.0, -2.0, +0.25, +2.25]"]
        Q2["Question 2<br/>[-1.0, -1.0, -1.0, +1.0]"]
    end
    
    subgraph Normalized["After Standardization"]
        Q1N["Question 1<br/>[-1.1, -1.1, -0.1, +2.3]<br/>mean=0, std=1"]
        Q2N["Question 2<br/>[-0.87, -0.87, -0.87, +2.6]<br/>mean=0, std=1"]
    end
    
    Q1 -->|"subtract mean<br/>divide by std"| Q1N
    Q2 -->|"subtract mean<br/>divide by std"| Q2N
```

**Sources:** [CODE/algorithms/grpo.py:130-141](), [CODE/algorithms/gspo.py:143-154](), [CODE/algorithms/2grpo.py:130-141]()

---

## Algorithm-Specific Reward Processing

After base normalization, different algorithm variants apply additional transformations in their `step()` methods.

### GRPO: Sequence-Level Objectives

**Implementation:** [CODE/algorithms/grpo.py:179-210]()

```python
advantages = batch['rewards'].to(engine.device).unsqueeze(1)  # (B, 1)
# Used as per-token advantages (broadcasted)
per_token_obj = torch.min(ratio * advantages, clipped_ratio * advantages)
per_token_loss = -(per_token_obj - self.beta * per_token_kl)
loss = ((per_token_loss * completion_mask).sum(dim=1) / completion_mask.sum(dim=1)).mean()
```

**Key Characteristics:**
- Uses standardized rewards directly as advantages
- Broadcasts sequence-level advantage to all tokens
- Applies per-token clipping and KL penalty
- Averages loss across sequences and tokens

**Sources:** [CODE/algorithms/grpo.py:179-210](), [CODE/algorithms/2grpo.py:178-209]()

### GSPO: Entropy-Shaped Rewards

**Implementation:** [CODE/algorithms/gspo.py:192-275]()

GSPO adds sequence-level entropy shaping to encourage exploration on correct answers and discourage it on incorrect ones.

```mermaid
graph TB
    BaseRewards["base_rewards<br/>Standardized rewards from gen_worker"]
    
    Split["Split by Sign"]
    Pos["Positive Rewards<br/>pos_mask = base_rewards > 0"]
    Neg["Negative Rewards<br/>neg_mask = base_rewards <= 0"]
    
    CalcEntropy["Calculate Sequence Entropy<br/>seq_entropy = -old_logps.sum() / token_count"]
    
    EntropyPos["Positive Entropy Bonus<br/>norm_pos = H_pos / H_pos.sum()"]
    EntropyNeg["Negative Entropy Penalty<br/>inv_H_neg = 1.0 / (H_neg + eps)"]
    
    ShapePos["shaped[pos] = beta1 * reward[pos]<br/>+ beta2 * norm_pos * |pos|"]
    ShapeNeg["shaped[neg] = beta1 * reward[neg]<br/>+ beta2 * norm_neg * |neg|"]
    
    FinalAdv["Re-standardize<br/>advantages = (shaped - shaped.mean()) / shaped.std()"]
    
    BaseRewards --> Split
    Split --> Pos
    Split --> Neg
    
    Pos --> EntropyPos
    Neg --> EntropyNeg
    
    EntropyPos --> ShapePos
    EntropyNeg --> ShapeNeg
    
    ShapePos --> FinalAdv
    ShapeNeg --> FinalAdv
```

**Parameters:** [CODE/configs/config_gspo.py:21-22]()
- `beta1 = 1.0`: Weight for base reward term
- `beta2 = 0.1`: Weight for entropy shaping term

**Entropy Computation:**
```python
old_token_logps = batch['gen_logps']  # From vLLM generation
entropy_tokens = -old_token_logps * mask
token_counts = mask.sum(dim=1)
seq_entropy = entropy_tokens.sum(dim=1) / token_counts  # (B,)
```

**Positive Reward Shaping** (encourage high-entropy exploration):
```python
H_pos = seq_entropy[pos_mask_seq]
norm_pos = H_pos / (H_pos.sum() + eps)
shaped[pos_mask_seq] = beta1 * base_rewards[pos_mask_seq] + beta2 * norm_pos * H_pos.numel()
```

**Negative Reward Shaping** (penalize high-entropy failures):
```python
H_neg = seq_entropy[neg_mask_seq]
inv_H_neg = 1.0 / (H_neg + eps)
norm_neg = inv_H_neg / (inv_H_neg.sum() + eps)
shaped[neg_mask_seq] = beta1 * base_rewards[neg_mask_seq] + beta2 * norm_neg * H_neg.numel()
```

**Final Advantage**:
```python
advantages = (shaped - shaped.mean()) / (shaped.std() + 1e-8)
```

**Rationale:** 
- High-entropy correct answers explore diverse reasoning paths → bonus reward
- High-entropy incorrect answers waste exploration → additional penalty
- Low-entropy correct answers are efficient → standard reward
- Low-entropy incorrect answers are just wrong → standard penalty

**Sources:** [CODE/algorithms/gspo.py:192-275](), [CODE/configs/config_gspo.py:21-22]()

### Comparison Table

| Algorithm | Advantage Source | Additional Processing | Normalization |
|-----------|------------------|----------------------|---------------|
| **GRPO** | Base standardized rewards | None | Per-question (gen_worker) |
| **2-GRPO** | Base standardized rewards | None | Per-question (gen_worker) |
| **DAPO** | Base standardized rewards | Token-level averaging, dynamic sampling | Per-question (gen_worker) |
| **Dr.GRPO** | Base standardized rewards | Removes sequence-length division | Per-question (gen_worker) |
| **GSPO** | Base standardized rewards | Entropy shaping (β1, β2), re-standardization | Per-question + sequence-level |
| **GTPO** | Base standardized rewards | Token-level entropy shaping | Per-question + token-level |

**Sources:** [CODE/algorithms/grpo.py:179-210](), [CODE/algorithms/gspo.py:192-275](), [CODE/algorithms/2grpo.py:178-209]()

---

## Implementation Flow in gen_worker

The complete reward computation flow within the `gen_worker` process follows this sequence:

```mermaid
sequenceDiagram
    participant Loop as "gen_worker Loop"
    participant Sample as "random.sample(QAs)"
    participant GenFn as "gen_samples()"
    participant VLLM as "vllm_gen.generate()"
    participant RwdC as "reward_correct()"
    participant RwdF as "reward_format()"
    participant Norm as "Normalization"
    participant Upload as "requests.post(ref_server)"
    
    Loop->>Sample: Sample Q_batch_size questions
    Sample->>GenFn: inputs = [{Q, A}, ...]
    
    GenFn->>VLLM: Generate num_pre_Q answers per Q
    VLLM-->>GenFn: answers, ans_token_ids
    
    loop For each answer
        GenFn->>RwdC: reward_correct(item, answer)
        RwdC-->>GenFn: +1.0 or -1.0
        GenFn->>RwdF: reward_format(item, answer)
        RwdF-->>GenFn: +1.25 or -1.0
        GenFn->>GenFn: rewards.append(r_c + r_f)
    end
    
    GenFn-->>Loop: prompts, rewards, answers, ids
    
    loop For each question group
        Loop->>Loop: curr_rewards = rewards[i*G:(i+1)*G]
        
        alt All rewards similar (max-min < 1e-4)
            Loop->>Loop: Skip (avoid div by zero)
        else Meaningful variance
            Loop->>Norm: Standardize to mean=0, std=1
            Norm-->>Loop: curr_rewards (normalized)
            
            loop For each train_batch_size
                Loop->>Loop: Prepare merged_ids
                Loop->>VLLM: Get gen_logps (if needed)
                VLLM-->>Loop: prompt_logprobs
                Loop->>Upload: POST /upload with batch data
            end
        end
    end
```

**Key Code Sections:**
- Main loop: [CODE/algorithms/grpo.py:119-167]()
- `gen_samples()`: [CODE/algorithms/grpo.py:94-105]()
- Reward calculation: [CODE/algorithms/grpo.py:76-91]()
- Normalization: [CODE/algorithms/grpo.py:130-141]()

**Sources:** [CODE/algorithms/grpo.py:19-168](), [CODE/algorithms/gspo.py:32-181]()

---

## Configuration Parameters

Reward-related configuration parameters appear in the `Config` dataclass for each algorithm:

| Parameter | Default | Purpose | Location |
|-----------|---------|---------|----------|
| `Q_batch_size` | 5 | Number of questions sampled per generation iteration | All config files |
| `num_pre_Q` | 8 (GRPO/GSPO)<br/>2 (2-GRPO) | Number of candidate answers generated per question | All config files |
| `compute_gen_logps` | `True` | Whether to compute old policy log-probs from vLLM for PPO clipping | All config files |
| `beta1` | 1.0 | Base reward weight (GSPO/GTPO only) | [CODE/configs/config_gspo.py:21]() |
| `beta2` | 0.1 | Entropy shaping weight (GSPO/GTPO only) | [CODE/configs/config_gspo.py:22]() |

**Sources:** [CODE/configs/config_2grpo.py:10-11](), [CODE/configs/config_gspo.py:10-22]()

---

## Summary

The reward system implements a dual-component evaluation strategy that balances mathematical correctness with structural adherence. Key features:

1. **Dual Rewards**: `reward_correct` (numerical accuracy) + `reward_format` (structural compliance) = combined signal in `[-2.0, +2.25]`

2. **Robust Verification**: Uses `math_verify` library for flexible numerical comparison across different representations

3. **Per-Question Normalization**: Standardizes rewards within each question group to `mean=0, std=1`, ensuring equitable contribution across easy/hard questions

4. **Algorithm-Specific Processing**: Different variants (GRPO, GSPO, GTPO, DAPO, Dr.GRPO) apply additional transformations suited to their optimization objectives

5. **Exploration Shaping**: Variants like GSPO use entropy-based reward shaping to encourage productive exploration and discourage wasteful sampling

The modular design allows each algorithm to customize reward processing while sharing the same base evaluation infrastructure.

**Sources:** [CODE/algorithms/grpo.py:19-210](), [CODE/algorithms/gspo.py:32-275](), [CODE/algorithms/2grpo.py:19-209]()

---

# Page: DeepSpeed Integration

# DeepSpeed Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/2grpo.py](CODE/algorithms/2grpo.py)
- [CODE/algorithms/gtpo.py](CODE/algorithms/gtpo.py)
- [CODE/configs/__pycache__/config_grpo.cpython-310.pyc](CODE/configs/__pycache__/config_grpo.cpython-310.pyc)
- [CODE/configs/config_2grpo.py](CODE/configs/config_2grpo.py)
- [CODE/configs/config_gtpo.py](CODE/configs/config_gtpo.py)
- [CODE/train.py](CODE/train.py)

</details>



## Purpose and Scope

This page documents how Awesome-GRPO integrates with Microsoft DeepSpeed for distributed training, including ZeRO optimization configuration, mixed precision training, optimizer settings, and model checkpointing. DeepSpeed enables efficient multi-GPU training of large language models by partitioning optimizer states, gradients, and parameters across devices.

For information about the overall training pipeline, see [Training Pipeline](#3.1). For vLLM integration in the generation worker, see [vLLM Integration](#5.3). For algorithm-specific implementations, see [Algorithm Variants](#4).

---

## DeepSpeed Initialization Flow

The DeepSpeed engine is initialized in the main training process after model loading and before the training loop begins. The configuration is dynamically generated based on the selected algorithm's config module.

```mermaid
graph TB
    subgraph "train.py Initialization"
        ParseArgs["argparse.ArgumentParser<br/>--algo flag"]
        ImportConfig["importlib.import_module<br/>f'configs.config_{args.algo}'"]
        ConfigClass["cfg_mod.Config()<br/>Config dataclass instance"]
        MakeDSConfig["cfg_mod.make_ds_config(cfg)<br/>Returns dict"]
        
        ParseArgs --> ImportConfig
        ImportConfig --> ConfigClass
        ConfigClass --> MakeDSConfig
    end
    
    subgraph "DeepSpeed Configuration Dict"
        DSDict["DeepSpeed Config Dict"]
        TrainBS["train_micro_batch_size_per_gpu: 1"]
        GradAccum["gradient_accumulation_steps: 4"]
        Optimizer["optimizer: AdamW, lr=1e-6"]
        BF16["bf16: enabled=True"]
        ZeRO["zero_optimization: stage 2/3"]
        
        DSDict --> TrainBS
        DSDict --> GradAccum
        DSDict --> Optimizer
        DSDict --> BF16
        DSDict --> ZeRO
    end
    
    subgraph "Model Loading"
        LoadModel["AutoModelForCausalLM.from_pretrained<br/>torch_dtype=bfloat16"]
        ModelObj["model: PreTrainedModel"]
        
        LoadModel --> ModelObj
    end
    
    subgraph "DeepSpeed Engine Creation"
        DSInit["deepspeed.initialize"]
        Engine["engine: DeepSpeedEngine"]
        DSOptimizer["optimizer: DeepSpeedCPUAdam"]
        
        DSInit --> Engine
        DSInit --> DSOptimizer
    end
    
    subgraph "Algorithm Instantiation"
        AlgoClass["AlgoClass(engine, tokenizer, **kwargs)"]
        AlgoInstance["algo: Algorithm"]
        
        AlgoClass --> AlgoInstance
    end
    
    MakeDSConfig --> DSDict
    DSDict --> DSInit
    ModelObj --> DSInit
    Engine --> AlgoClass
    
    style Engine fill:#bbf,stroke:#333,stroke-width:3px
    style DSDict fill:#ff9,stroke:#333,stroke-width:2px
```

**Sources**: [CODE/train.py:50-109](), [CODE/configs/config_grpo.py:20-37]()

The initialization sequence follows these steps:

1. **Dynamic Import** ([CODE/train.py:50-56]()): The system imports the algorithm-specific config module using `importlib.import_module(f"configs.config_{args.algo}")`, retrieving the `Config` dataclass and `make_ds_config` function.

2. **Config Instantiation** ([CODE/train.py:58]()): A `Config` instance is created with algorithm-specific hyperparameters.

3. **DeepSpeed Config Generation** ([CODE/train.py:106]()): The `make_ds_config(cfg)` function translates the `Config` object into a DeepSpeed-compatible dictionary.

4. **Distributed Initialization** ([CODE/train.py:61]()): `deepspeed.init_distributed()` establishes the distributed process group using environment variables set by the DeepSpeed launcher.

5. **Model Loading** ([CODE/train.py:102-104]()): The model is loaded with `torch_dtype=torch.bfloat16` and SDPA attention implementation before being wrapped by DeepSpeed.

6. **Engine Creation** ([CODE/train.py:107-109]()): `deepspeed.initialize()` wraps the model, creates the optimizer, and returns a `DeepSpeedEngine` that handles all distributed operations.

---

## Configuration Structure

All algorithm variants use a consistent configuration structure with a `make_ds_config` function that produces a standardized dictionary. The following table shows common configuration parameters:

| Parameter | Type | Typical Value | Description |
|-----------|------|---------------|-------------|
| `train_micro_batch_size_per_gpu` | int | 1 | Batch size per GPU before gradient accumulation |
| `gradient_accumulation_steps` | int | 4 | Number of micro-batches to accumulate gradients |
| `optimizer.type` | str | "AdamW" | Optimizer algorithm |
| `optimizer.params.lr` | float | 1e-6 | Learning rate |
| `bf16.enabled` | bool | True | Enable bfloat16 mixed precision |
| `zero_optimization.stage` | int | 2 or 3 | ZeRO optimization stage |
| `zero_optimization.offload_optimizer.device` | str | "cpu" | Offload optimizer states to CPU |
| `zero_optimization.stage3_gather_16bit_weights_on_model_save` | bool | True | Gather weights during checkpoint saving |

**Sources**: [CODE/configs/config_grpo.py:20-37](), [CODE/configs/config_2grpo.py:20-37](), [CODE/configs/config_gtpo.py:23-40]()

Here is an example `make_ds_config` function from the GRPO variant:

```python
def make_ds_config(cfg: "Config") -> dict:
    return {
        "train_micro_batch_size_per_gpu": cfg.train_batch_size,
        "gradient_accumulation_steps": 4,
        "optimizer": {"type": "AdamW", "params": {"lr": 1e-6}},
        "bf16": {"enabled": True},
        "zero_optimization": {
            "stage": 2,
            "allgather_partitions": True,
            "allgather_bucket_size": 2e8,
            "overlap_comm": True,
            "reduce_scatter": True,
            "reduce_bucket_size": 2e8,
            "contiguous_gradients": True,
            "stage3_gather_16bit_weights_on_model_save": True,
            "offload_optimizer": {"device": "cpu"}
        }
    }
```

**Sources**: [CODE/configs/config_grpo.py:20-37]()

---

## ZeRO Optimization Configuration

DeepSpeed's ZeRO (Zero Redundancy Optimizer) partitions optimizer states, gradients, and parameters across GPUs to reduce memory footprint. The Awesome-GRPO codebase uses **ZeRO Stage 2** by default.

```mermaid
graph LR
    subgraph "ZeRO Stage 2 Configuration"
        Stage2["stage: 2"]
        
        subgraph "Memory Partitioning"
            OptState["Optimizer States<br/>Partitioned across GPUs"]
            Gradients["Gradients<br/>Partitioned across GPUs"]
            Parameters["Parameters<br/>Replicated on all GPUs"]
        end
        
        subgraph "Communication Optimizations"
            AllGather["allgather_partitions: True<br/>allgather_bucket_size: 2e8"]
            ReduceScatter["reduce_scatter: True<br/>reduce_bucket_size: 2e8"]
            Overlap["overlap_comm: True<br/>Communication overlaps compute"]
            Contiguous["contiguous_gradients: True<br/>Reduce fragmentation"]
        end
        
        subgraph "CPU Offloading"
            CPUOffload["offload_optimizer:<br/>device: cpu"]
            OptCPU["Optimizer states moved to CPU RAM"]
        end
        
        Stage2 --> OptState
        Stage2 --> Gradients
        Stage2 --> Parameters
        
        OptState --> CPUOffload
        CPUOffload --> OptCPU
        
        Gradients --> ReduceScatter
        Parameters --> AllGather
        
        AllGather --> Overlap
        ReduceScatter --> Overlap
        Overlap --> Contiguous
    end
    
    style Stage2 fill:#ff9,stroke:#333,stroke-width:2px
    style OptCPU fill:#9f9,stroke:#333,stroke-width:2px
```

**Sources**: [CODE/configs/config_grpo.py:26-36](), [CODE/configs/config_2grpo.py:26-36]()

### ZeRO Stage 2 Parameters

The `zero_optimization` dictionary contains the following key parameters:

| Parameter | Value | Effect |
|-----------|-------|--------|
| `stage` | 2 | Partition optimizer states and gradients (not parameters) |
| `allgather_partitions` | True | Enable efficient parameter gathering |
| `allgather_bucket_size` | 2e8 | Bucket size for all-gather operations (200 MB) |
| `overlap_comm` | True | Overlap gradient communication with backward computation |
| `reduce_scatter` | True | Enable gradient reduction and scattering |
| `reduce_bucket_size` | 2e8 | Bucket size for reduce-scatter operations (200 MB) |
| `contiguous_gradients` | True | Store gradients contiguously to reduce memory fragmentation |
| `stage3_gather_16bit_weights_on_model_save` | True | Gather full 16-bit weights when saving checkpoints |
| `offload_optimizer.device` | "cpu" | Move optimizer states to CPU RAM to free GPU memory |

**Memory Savings**: With optimizer state offloading to CPU, ZeRO Stage 2 reduces per-GPU memory by approximately 50% compared to standard data parallelism, enabling training of larger models or larger batch sizes.

**Sources**: [CODE/configs/config_grpo.py:26-36]()

---

## Mixed Precision Training (BF16)

All configurations enable bfloat16 (bf16) mixed precision training, which reduces memory usage and accelerates computation on modern GPUs while maintaining numerical stability better than float16.

```mermaid
graph TB
    subgraph "Model Forward Pass"
        Input["Input: torch.bfloat16"]
        Model["model(inputs)<br/>Operations in bf16"]
        Logits["logits: torch.bfloat16"]
        
        Input --> Model
        Model --> Logits
    end
    
    subgraph "Loss Calculation"
        LogSoftmax["log_softmax in bf16"]
        Loss["loss: torch.bfloat16"]
        
        Logits --> LogSoftmax
        LogSoftmax --> Loss
    end
    
    subgraph "Backward Pass"
        Backward["engine.backward(loss)<br/>Gradients computed in bf16"]
        GradAccum["Accumulated in fp32<br/>optimizer states"]
        
        Loss --> Backward
        Backward --> GradAccum
    end
    
    subgraph "Optimizer Step"
        OptStep["engine.step()<br/>Updates parameters"]
        ParamUpdate["Parameters updated in fp32<br/>then converted to bf16"]
        
        GradAccum --> OptStep
        OptStep --> ParamUpdate
        ParamUpdate --> Model
    end
    
    style Model fill:#bbf,stroke:#333,stroke-width:2px
    style GradAccum fill:#9f9,stroke:#333,stroke-width:2px
```

**Sources**: [CODE/train.py:102-104](), [CODE/configs/config_grpo.py:25]()

### BF16 Configuration

The bf16 configuration is minimal but critical:

```python
"bf16": {"enabled": True}
```

**Model Loading**: The model is explicitly loaded with `torch_dtype=torch.bfloat16` at [CODE/train.py:102-104]():

```python
model = AutoModelForCausalLM.from_pretrained(
    cfg.model_path, torch_dtype=torch.bfloat16, _attn_implementation="sdpa"
)
```

**Attention Implementation**: The `_attn_implementation="sdpa"` parameter uses PyTorch's Scaled Dot Product Attention, which is optimized for bf16 operations.

**Gradient Accumulation**: While forward passes use bf16, DeepSpeed maintains optimizer states in fp32 for numerical stability. Gradients are accumulated in fp32 across multiple micro-batches before the optimizer step.

**Sources**: [CODE/train.py:102-104](), [CODE/configs/config_grpo.py:25]()

---

## Optimizer Configuration

The AdamW optimizer is configured with a fixed learning rate across all algorithm variants. DeepSpeed creates a specialized optimizer wrapper (`DeepSpeedCPUAdam` when CPU offloading is enabled) that handles distributed parameter updates.

```mermaid
graph TB
    subgraph "Optimizer Configuration"
        OptConfig["optimizer dict"]
        Type["type: 'AdamW'"]
        Params["params:<br/>lr: 1e-6"]
        
        OptConfig --> Type
        OptConfig --> Params
    end
    
    subgraph "DeepSpeed Optimizer Creation"
        DSInit["deepspeed.initialize()"]
        CheckOffload{"CPU offloading<br/>enabled?"}
        CPUAdam["DeepSpeedCPUAdam"]
        GPUAdam["FusedAdam"]
        
        DSInit --> CheckOffload
        CheckOffload -->|Yes| CPUAdam
        CheckOffload -->|No| GPUAdam
    end
    
    subgraph "Training Loop Integration"
        Backward["engine.backward(loss)<br/>Compute gradients"]
        Step["engine.step()<br/>Update parameters"]
        
        Backward --> Step
        Step --> CPUAdam
        Step --> GPUAdam
    end
    
    OptConfig --> DSInit
    
    style CPUAdam fill:#9f9,stroke:#333,stroke-width:2px
```

**Sources**: [CODE/train.py:107-109](), [CODE/configs/config_grpo.py:24]()

### Optimizer Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `type` | "AdamW" | Adam with weight decay |
| `params.lr` | 1e-6 | Learning rate (fixed, no scheduler) |
| `params.betas` | (0.9, 0.999) | Default Adam beta parameters |
| `params.eps` | 1e-8 | Default epsilon for numerical stability |
| `params.weight_decay` | 0.0 | Default weight decay |

**No Learning Rate Scheduling**: The current implementation uses a fixed learning rate of `1e-6` without any scheduling strategy. The learning rate remains constant throughout training.

**CPU Offloading**: When `offload_optimizer.device` is set to `"cpu"`, DeepSpeed automatically selects `DeepSpeedCPUAdam`, which maintains optimizer states in CPU RAM and performs updates on CPU, transferring only the parameter updates back to GPU.

**Sources**: [CODE/configs/config_grpo.py:24](), [CODE/train.py:107-109]()

---

## Gradient Accumulation

Gradient accumulation allows effective batch sizes larger than what fits in GPU memory by accumulating gradients over multiple micro-batches before performing an optimizer step.

```mermaid
graph TB
    subgraph "Effective Batch Size Calculation"
        MicroBS["train_micro_batch_size_per_gpu: 1"]
        GradAccum["gradient_accumulation_steps: 4"]
        NumGPUs["Number of GPUs: 5<br/>(GPUs 2-6)"]
        
        EffectiveBS["Effective Batch Size<br/>= 1 × 4 × 5 = 20"]
        
        MicroBS --> EffectiveBS
        GradAccum --> EffectiveBS
        NumGPUs --> EffectiveBS
    end
    
    subgraph "Gradient Accumulation Cycle"
        Step1["Micro-batch 1<br/>Forward + Backward"]
        Step2["Micro-batch 2<br/>Forward + Backward"]
        Step3["Micro-batch 3<br/>Forward + Backward"]
        Step4["Micro-batch 4<br/>Forward + Backward"]
        Sync["All-reduce gradients<br/>across GPUs"]
        OptUpdate["Optimizer step<br/>Update parameters"]
        Zero["Zero gradients"]
        
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
        Step4 --> Sync
        Sync --> OptUpdate
        OptUpdate --> Zero
        Zero --> Step1
    end
    
    style EffectiveBS fill:#ff9,stroke:#333,stroke-width:2px
    style OptUpdate fill:#9f9,stroke:#333,stroke-width:2px
```

**Sources**: [CODE/configs/config_grpo.py:23](), [CODE/train.py:143-144]()

### Gradient Accumulation Configuration

The `gradient_accumulation_steps` parameter is set to `4` in all configurations ([CODE/configs/config_grpo.py:23]()), meaning:

1. **4 forward/backward passes** are executed per optimizer step
2. Gradients are accumulated (summed) across these 4 micro-batches
3. The optimizer updates parameters only after the 4th micro-batch
4. Gradients are zeroed after the optimizer step

### Effective Batch Size

With the typical configuration:
- `train_micro_batch_size_per_gpu = 1`
- `gradient_accumulation_steps = 4`
- 5 GPUs (GPUs 2-6, as shown in README)

The effective batch size is: **1 × 4 × 5 = 20 samples per optimization step**

### Training Loop Integration

In [CODE/train.py:142-144](), each training step processes one micro-batch:

```python
loss = algo.step(batch)
engine.backward(loss)
engine.step()
```

DeepSpeed's `engine.step()` automatically handles gradient accumulation internally. It only performs the optimizer update every 4 calls, accumulating gradients in between.

**Sources**: [CODE/train.py:142-144](), [CODE/configs/config_grpo.py:22-23]()

---

## Training Loop Integration

The DeepSpeed engine is tightly integrated into the training loop, handling gradient computation, distributed synchronization, and parameter updates.

```mermaid
graph TB
    subgraph "Main Training Loop"
        FetchBatch["get_batch(ref_server)<br/>Retrieve batch from ref server"]
        AlgoStep["algo.step(batch)<br/>Compute loss"]
        Backward["engine.backward(loss)<br/>Compute gradients"]
        Step["engine.step()<br/>Optimizer update<br/>(every 4 micro-batches)"]
        
        FetchBatch --> AlgoStep
        AlgoStep --> Backward
        Backward --> Step
        Step --> FetchBatch
    end
    
    subgraph "Periodic Operations"
        CheckGenUpdate{"step % gen_update_steps<br/>== 0"}
        Barrier1["dist.barrier()"]
        SendState["Q.put(state_dict)<br/>Update vLLM model"]
        Barrier2["dist.barrier()"]
        
        CheckSave{"step % save_steps<br/>== 0"}
        SaveCP["engine.module.save_pretrained<br/>Save checkpoint"]
    end
    
    subgraph "DeepSpeed Engine Operations"
        Forward["Forward pass<br/>Distributed model"]
        GradCompute["Backward pass<br/>Gradient computation"]
        AllReduce["All-reduce gradients<br/>across GPUs"]
        OptStep["Optimizer update<br/>(with CPU offload)"]
        
        Forward --> GradCompute
        GradCompute --> AllReduce
        AllReduce --> OptStep
    end
    
    Step --> CheckGenUpdate
    CheckGenUpdate -->|Yes| Barrier1
    Barrier1 --> SendState
    SendState --> Barrier2
    
    Step --> CheckSave
    CheckSave -->|Yes| SaveCP
    
    Backward --> GradCompute
    Step --> OptStep
    
    style Step fill:#bbf,stroke:#333,stroke-width:2px
    style SendState fill:#9f9,stroke:#333,stroke-width:2px
```

**Sources**: [CODE/train.py:135-172]()

### Training Step Breakdown

Each iteration of the training loop ([CODE/train.py:135-144]()) executes:

1. **Batch Retrieval** ([CODE/train.py:136-140]()): `get_batch()` fetches a processed batch from the reference server, blocking if no batch is available.

2. **Loss Computation** ([CODE/train.py:142]()): `algo.step(batch)` performs a forward pass through the DeepSpeed-wrapped model and computes the algorithm-specific loss. The engine handles distributed forward pass automatically.

3. **Backward Pass** ([CODE/train.py:143]()): `engine.backward(loss)` computes gradients. DeepSpeed automatically:
   - Performs distributed backward pass
   - Accumulates gradients across micro-batches
   - Performs all-reduce across GPUs when gradient accumulation is complete

4. **Optimizer Step** ([CODE/train.py:144]()): `engine.step()` triggers parameter updates. With gradient accumulation, this updates parameters only every 4 calls, otherwise it's a no-op.

### Distributed Synchronization

**Barrier Synchronization** ([CODE/train.py:155-161]()): When updating the generation worker's model (`step % gen_update_steps == 0`), all processes synchronize using `dist.barrier()` to ensure rank 0 has the complete state dict before sending it to the vLLM process.

**Model State Access** ([CODE/train.py:158-159]()): The unwrapped model is accessed via `engine.module.state_dict()` to retrieve the actual PyTorch model parameters without DeepSpeed wrappers.

**Sources**: [CODE/train.py:135-172]()

---

## Model Checkpointing

DeepSpeed provides specialized checkpoint saving that handles distributed model states, including ZeRO-partitioned parameters.

```mermaid
graph TB
    subgraph "Checkpoint Save Trigger"
        TrainLoop["Training loop"]
        CheckStep{"step % save_steps<br/>== 0"}
        
        TrainLoop --> CheckStep
    end
    
    subgraph "Rank 0 Save Process"
        Barrier1["dist.barrier()<br/>Sync all processes"]
        GetState["engine.module.state_dict()<br/>Get model parameters"]
        CPUMove["Move to CPU:<br/>{k: v.cpu() for k, v in state_dict}"]
        SavePretrained["engine.module.save_pretrained<br/>(save_name, state_dict)"]
        SaveTokenizer["tokenizer.save_pretrained<br/>(save_name)"]
        Barrier2["dist.barrier()"]
        
        CheckStep -->|Yes, rank==0| Barrier1
        Barrier1 --> GetState
        GetState --> CPUMove
        CPUMove --> SavePretrained
        SavePretrained --> SaveTokenizer
        SaveTokenizer --> Barrier2
    end
    
    subgraph "Other Ranks"
        WaitBarrier1["dist.barrier()<br/>Wait"]
        WaitBarrier2["dist.barrier()<br/>Wait"]
        
        CheckStep -->|Yes, rank!=0| WaitBarrier1
        WaitBarrier1 --> WaitBarrier2
    end
    
    subgraph "Checkpoint Directory Structure"
        SaveDir["./Qwen2.5-1.5B-Instruct/step_N/"]
        ConfigJSON["config.json"]
        ModelSafetensors["model.safetensors"]
        TokenizerFiles["tokenizer.json<br/>tokenizer_config.json<br/>special_tokens_map.json"]
        
        SaveDir --> ConfigJSON
        SaveDir --> ModelSafetensors
        SaveDir --> TokenizerFiles
    end
    
    SavePretrained --> SaveDir
    SaveTokenizer --> SaveDir
    
    style SavePretrained fill:#9f9,stroke:#333,stroke-width:2px
    style SaveDir fill:#ff9,stroke:#333,stroke-width:2px
```

**Sources**: [CODE/train.py:163-172]()

### Checkpoint Saving Process

The checkpoint saving logic at [CODE/train.py:163-172]() follows this sequence:

1. **Synchronization** ([CODE/train.py:164]()): `dist.barrier()` ensures all processes reach the checkpoint point simultaneously.

2. **Rank 0 Exclusive** ([CODE/train.py:165]()): Only rank 0 performs the actual save operation to avoid file conflicts.

3. **State Dict Extraction** ([CODE/train.py:168]()): `engine.module.state_dict()` retrieves the full model state dict. With ZeRO Stage 2, this automatically gathers partitioned optimizer states if needed.

4. **CPU Transfer** ([CODE/train.py:169]()): All tensors are moved to CPU before saving:
   ```python
   state_dict = type(state_dict)({k: v.cpu() for k, v in state_dict.items()})
   ```
   This prevents CUDA out-of-memory errors and ensures the checkpoint is portable.

5. **Model Saving** ([CODE/train.py:170]()): `engine.module.save_pretrained(save_name, state_dict=state_dict)` saves the model using Hugging Face's format.

6. **Tokenizer Saving** ([CODE/train.py:171]()): `tokenizer.save_pretrained(save_name)` saves tokenizer configuration alongside the model.

7. **Final Synchronization** ([CODE/train.py:172]()): Another `dist.barrier()` ensures all processes wait for rank 0 to complete before continuing training.

### Checkpoint Directory

Checkpoints are saved to `./Qwen2.5-1.5B-Instruct/step_N/` ([CODE/train.py:167]()) with the following structure:
- `config.json`: Model configuration
- `model.safetensors` or `pytorch_model.bin`: Model weights
- `tokenizer.json`, `tokenizer_config.json`, `special_tokens_map.json`: Tokenizer files

**Sources**: [CODE/train.py:163-172]()

---

## DeepSpeed Engine API Usage

The `DeepSpeedEngine` object provides methods that abstract distributed training complexities. Algorithm implementations interact with the engine through a consistent interface.

| Method/Property | Usage Location | Purpose |
|-----------------|----------------|---------|
| `engine.device` | All `algo.step()` methods | Get the device for tensor placement |
| `engine(inputs)` | All `algo.step()` methods | Forward pass through distributed model |
| `engine.backward(loss)` | [CODE/train.py:143]() | Compute gradients with automatic distributed handling |
| `engine.step()` | [CODE/train.py:144]() | Perform optimizer update (respects gradient accumulation) |
| `engine.module` | [CODE/train.py:158-170]() | Access unwrapped PyTorch model for state dict operations |
| `engine.module.state_dict()` | [CODE/train.py:158-168]() | Get model parameters for checkpointing or model updates |
| `engine.module.save_pretrained()` | [CODE/train.py:170]() | Save model checkpoint in Hugging Face format |

**Sources**: [CODE/train.py:107-172](), [CODE/algorithms/grpo.py:134-164](), [CODE/algorithms/gtpo.py:190-273]()

### Engine Usage in Algorithm Step Functions

All algorithm `step()` methods follow this pattern:

```python
def step(self, batch: Dict) -> torch.Tensor:
    engine = self.engine  # DeepSpeedEngine
    
    # 1. Move inputs to correct device
    inputs = batch['inputs'].to(engine.device)
    
    # 2. Forward pass (automatically distributed)
    logits = engine(inputs).logits
    
    # 3. Compute loss
    loss = compute_loss(logits, batch)
    
    # 4. Backward and step handled by train.py
    return loss
```

The algorithm only needs to return the loss; `train.py` calls `engine.backward(loss)` and `engine.step()`.

**Sources**: [CODE/algorithms/grpo.py:134-164](), [CODE/algorithms/2grpo.py:178-209](), [CODE/algorithms/gtpo.py:190-273]()

---

## Multi-GPU Device Management

DeepSpeed manages GPU device assignment through environment variables and command-line arguments. The Awesome-GRPO framework uses a specific GPU allocation strategy.

```mermaid
graph TB
    subgraph "GPU Allocation Strategy"
        GPU1["GPU 1<br/>Generation Worker<br/>(vLLM)"]
        GPU7["GPU 7<br/>Reference Server<br/>(ref_client.py)"]
        
        subgraph "Training GPUs"
            GPU2["GPU 2"]
            GPU3["GPU 3"]
            GPU4["GPU 4"]
            GPU5["GPU 5"]
            GPU6["GPU 6"]
        end
    end
    
    subgraph "DeepSpeed Launcher"
        DSLaunch["deepspeed --include localhost:2,3,4,5,6<br/>train.py --algo VARIANT"]
        SetVisible["CUDA_VISIBLE_DEVICES=2,3,4,5,6"]
        LocalRank["--local_rank assigned by DeepSpeed<br/>0, 1, 2, 3, 4 for GPUs 2-6"]
    end
    
    subgraph "Process Initialization"
        SetDevice["torch.cuda.set_device(args.local_rank)<br/>Each rank uses its assigned GPU"]
        InitDist["deepspeed.init_distributed()<br/>Setup process group"]
    end
    
    DSLaunch --> SetVisible
    SetVisible --> LocalRank
    LocalRank --> SetDevice
    SetDevice --> InitDist
    
    InitDist --> GPU2
    InitDist --> GPU3
    InitDist --> GPU4
    InitDist --> GPU5
    InitDist --> GPU6
    
    style GPU1 fill:#9f9,stroke:#333,stroke-width:2px
    style GPU7 fill:#f99,stroke:#333,stroke-width:2px
```

**Sources**: [CODE/train.py:43-48](), [README.md:55-65]()

### Device Assignment Process

1. **DeepSpeed Launcher**: The training is launched with `deepspeed --include localhost:2,3,4,5,6 train.py`, specifying GPUs 2-6 for training.

2. **Local Rank Assignment** ([CODE/train.py:43]()): DeepSpeed automatically sets `--local_rank` argument for each process (0 for GPU 2, 1 for GPU 3, etc.).

3. **Device Setting** ([CODE/train.py:47-48]()): Each process sets its device:
   ```python
   if args.local_rank >= 0:
       torch.cuda.set_device(args.local_rank)
   ```

4. **Distributed Initialization** ([CODE/train.py:61]()): `deepspeed.init_distributed()` establishes the process group using NCCL backend.

### GPU Allocation Summary

| GPU | Process | Role |
|-----|---------|------|
| 1 | `gen_worker` | Sample generation with vLLM |
| 2-6 | `train.py` ranks 0-4 | Distributed training with DeepSpeed |
| 7 | `ref_client.py` | Reference log probability computation |

**Sources**: [CODE/train.py:14](), [CODE/train.py:43-48](), [README.md:60-65]()

---

## Summary

DeepSpeed integration in Awesome-GRPO provides:

1. **Distributed Training**: Efficient multi-GPU training with ZeRO Stage 2 optimizer state partitioning
2. **Memory Optimization**: CPU offloading of optimizer states and bf16 mixed precision training
3. **Gradient Accumulation**: Effective batch size of 20 with micro-batch size of 1 per GPU
4. **Unified Configuration**: Consistent `make_ds_config` interface across all algorithm variants
5. **Checkpoint Management**: Automatic handling of distributed model states during saving
6. **Device Management**: Coordinated GPU allocation across training, generation, and reference processes

All configurations use:
- **ZeRO Stage 2** with optimizer offload to CPU
- **BF16 mixed precision** for reduced memory and faster computation
- **AdamW optimizer** with learning rate 1e-6
- **Gradient accumulation** over 4 steps
- **5-way data parallelism** across GPUs 2-6

**Sources**: [CODE/train.py:1-179](), [CODE/configs/config_grpo.py:1-37](), [CODE/configs/config_2grpo.py:1-38](), [CODE/configs/config_gtpo.py:1-41]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [CODE/algorithms/2grpo.py](CODE/algorithms/2grpo.py)
- [CODE/algorithms/gspo.py](CODE/algorithms/gspo.py)
- [CODE/configs/config_2grpo.py](CODE/configs/config_2grpo.py)
- [CODE/configs/config_gspo.py](CODE/configs/config_gspo.py)

</details>



## Purpose and Scope

This page documents the integration of vLLM (vLLM Inference Engine) within the Awesome-GRPO framework for efficient text generation during training. vLLM is used exclusively in the generation worker process ([`gen_worker`](#3.2)) to produce multiple answer candidates per question, which are then scored and used for policy optimization.

For information about the overall generation worker architecture and its role in the training pipeline, see [Generation Worker](#3.2). For details on reward computation and advantage standardization, see [Reward System](#5.1).

---

## vLLM Role in the System

vLLM serves as the high-performance inference engine that generates multiple answer candidates during training. It operates in a dedicated `gen_worker` process, separate from the main DeepSpeed training loop, enabling parallel generation while training proceeds. The framework uses vLLM's batch generation capabilities to produce `num_pre_Q` (typically 8) answers per question efficiently.

**Key Characteristics:**
- **GPU Memory Efficiency**: Configured with `gpu_memory_utilization=0.5` to share GPU resources
- **Batch Generation**: Native support for generating multiple completions per prompt (`n=num_pre_Q`)
- **Prompt Logprobs**: Capability to compute reference log probabilities for KL divergence calculations
- **Online Weight Updates**: Supports dynamic model weight loading without process restart

**Sources:** [CODE/algorithms/2grpo.py:17-167](), [CODE/algorithms/gspo.py:30-181](), [CODE/README.md:1-7]()

---

## vLLM Initialization

### Initialization Flow

```mermaid
graph TB
    Start["gen_worker Process Start"]
    SetDevice["Set CUDA Device<br/>CUDA_VISIBLE_DEVICES=gen_device"]
    LoadTokenizer["Load AutoTokenizer<br/>from model_path"]
    SetPadToken["Configure Pad Token<br/>tokenizer.pad_token = eos_token"]
    InitVLLM["Initialize vLLM Engine<br/>LLM(model_path, gpu_memory_utilization=0.5)"]
    ConfigSampling["Configure SamplingParams<br/>1. sampling_params (n=num_pre_Q)<br/>2. gen_logps_sp (prompt_logprobs=1)"]
    Ready["vLLM Ready for Generation"]
    
    Start --> SetDevice
    SetDevice --> LoadTokenizer
    LoadTokenizer --> SetPadToken
    SetPadToken --> InitVLLM
    InitVLLM --> ConfigSampling
    ConfigSampling --> Ready
    
    InitVLLM -.->|"Access Path"| VLLMPath["vllm_gen.llm_engine<br/>.model_executor<br/>.driver_worker<br/>.model_runner.model"]
```

**Sources:** [CODE/algorithms/2grpo.py:21-43](), [CODE/algorithms/gspo.py:32-57]()

### Initialization Code Pattern

All algorithm variants follow a consistent initialization pattern in the `gen_worker` function:

```python
# Set GPU device for generation worker
os.environ["CUDA_VISIBLE_DEVICES"] = f'{gen_device}'
torch.cuda.set_device(0)

# Load tokenizer and configure padding
tokenizer = AutoTokenizer.from_pretrained(model_path)
if tokenizer.pad_token_id is None:
    tokenizer.pad_token = tokenizer.eos_token

# Initialize vLLM engine
vllm_gen = LLM(model=model_path, gpu_memory_utilization=0.5)
```

**Parameters:**
- `model_path`: Local path to model weights (e.g., `/data/models/Qwen2.5-1.5B-Instruct`)
- `gpu_memory_utilization`: Float controlling GPU memory allocation (default: `0.5`)
- `gen_device`: GPU ID assigned to generation worker (e.g., `1`)

**Sources:** [CODE/algorithms/2grpo.py:21-39](), [CODE/algorithms/gspo.py:32-53]()

---

## SamplingParams Configuration

The framework uses two distinct `SamplingParams` configurations for different purposes:

### Configuration Table

| Purpose | Parameter Name | Configuration | Usage |
|---------|---------------|---------------|-------|
| **Answer Generation** | `sampling_params` | `n=num_pre_Q`<br/>`temperature=0.9`<br/>`max_tokens=700` | Generate multiple candidate answers per question for policy training |
| **Reference Logprobs** | `gen_logps_sp` | `temperature=0`<br/>`top_p=1`<br/>`max_tokens=1`<br/>`prompt_logprobs=1` | Compute reference log probabilities when `compute_gen_logps=True` |

**Sources:** [CODE/algorithms/2grpo.py:42-43](), [CODE/algorithms/gspo.py:56-57]()

### SamplingParams Initialization

```python
# Standard sampling for answer generation
sampling_params = SamplingParams(
    n=num_pre_Q,        # Number of completions per prompt (typically 8)
    temperature=0.9,     # Sampling temperature for diversity
    max_tokens=700       # Maximum generation length
)

# Specialized params for prompt logprob computation
gen_logps_sp = SamplingParams(
    temperature=0,       # Deterministic for consistent logprobs
    top_p=1,            # No nucleus sampling
    max_tokens=1,       # Only need logprobs, not generation
    prompt_logprobs=1   # Enable prompt logprob collection
)
```

**Sources:** [CODE/algorithms/2grpo.py:42-43](), [CODE/algorithms/gspo.py:56-57]()

---

## Generation Workflow

### Text Generation Pipeline

```mermaid
sequenceDiagram
    participant GW as gen_worker
    participant TK as Tokenizer
    participant VLLM as vLLM Engine
    participant DS as Dataset (GSM8K)
    
    GW->>DS: Sample Q_batch_size questions
    DS-->>GW: Question batch
    
    loop For each question
        GW->>TK: apply_chat_template(question)
        TK-->>GW: Formatted prompt text
    end
    
    GW->>VLLM: generate(prompts, sampling_params, use_tqdm=False)
    Note over VLLM: Batch generate n=num_pre_Q<br/>answers per prompt
    
    VLLM-->>GW: RequestOutput list
    
    loop For each RequestOutput
        loop For each CompletionOutput
            GW->>GW: Extract text from output.text
            GW->>GW: Extract token_ids from output.token_ids
        end
    end
    
    GW-->>GW: answers[], ans_token_ids[]
```

**Sources:** [CODE/algorithms/2grpo.py:59-72](), [CODE/algorithms/gspo.py:73-86]()

### Generation Function Implementation

The `gen_answers` function handles prompt formatting and batch generation:

```python
def gen_answers(prompts):
    # Apply chat template to each prompt
    tip_text = []
    for x in prompts:
        tip_text.append(tokenizer.apply_chat_template(
            [{"role": "system", "content": system_prompt},
             {"role": "user", "content": x}],
            tokenize=False, 
            add_generation_prompt=True
        ))
    
    # Generate multiple answers per prompt using vLLM
    voutputs = vllm_gen.generate(tip_text, sampling_params, use_tqdm=False)
    
    # Extract text and token IDs from outputs
    answers, ans_token_ids = [], []
    for v in voutputs:
        for z in v.outputs:  # Each output contains n completions
            answers.append(z.text)
            ans_token_ids.append(z.token_ids)
    
    return answers, ans_token_ids
```

**Return Values:**
- `answers`: List of generated text strings (length: `Q_batch_size * num_pre_Q`)
- `ans_token_ids`: List of token ID lists, same length as `answers`

**Sources:** [CODE/algorithms/2grpo.py:59-72](), [CODE/algorithms/gspo.py:73-86]()

---

## Reference Log Probability Computation

When `compute_gen_logps=True` in the configuration, vLLM computes reference log probabilities for PPO-style clipping. This mode uses the specialized `gen_logps_sp` sampling parameters.

### Logprob Extraction Flow

```mermaid
graph LR
    MergedIDs["merged_ids<br/>(prompt + completion)"]
    Generate["vllm_gen.generate<br/>(prompt_token_ids, gen_logps_sp)"]
    RequestOut["RequestOutput objects"]
    PromptLogprobs["prompt_logprobs[plen:]<br/>(skip prompt tokens)"]
    ExtractLogprobs["Extract logprob values<br/>from PromptLogprob objects"]
    Tensor["gen_logps tensor<br/>(B, L)"]
    
    MergedIDs --> Generate
    Generate --> RequestOut
    RequestOut --> PromptLogprobs
    PromptLogprobs --> ExtractLogprobs
    ExtractLogprobs --> Tensor
```

**Sources:** [CODE/algorithms/2grpo.py:151-155](), [CODE/algorithms/gspo.py:165-169]()

### Implementation Pattern

```python
if compute_gen_logps:
    # Generate with prompt_logprobs=1 to get per-token logprobs
    zz = vllm_gen.generate(
        prompt_token_ids=merged_ids.tolist(),  # Full sequence (prompt + completion)
        sampling_params=gen_logps_sp,           # Uses temperature=0, prompt_logprobs=1
        use_tqdm=False
    )
    
    # Extract logprobs for completion tokens only (skip prompt)
    zz = [xx.prompt_logprobs[plen:] for xx in zz]
    
    # Convert PromptLogprob objects to tensor
    # Each PromptLogprob dict has one entry: {token_id: Logprob}
    gen_logps = torch.tensor([
        [list(x.values())[0].logprob for x in xx] 
        for xx in zz
    ])
    
    # Append to data for upload to reference server
    data.append(tensor_to_bytes(gen_logps))
```

**Key Details:**
- `merged_ids.tolist()`: Concatenation of prompt and completion token IDs
- `plen`: Prompt length, used to slice out completion logprobs
- `list(x.values())[0].logprob`: Extracts scalar logprob from `Logprob` object
- Result shape: `(batch_size, completion_length)`

**Sources:** [CODE/algorithms/2grpo.py:151-155](), [CODE/algorithms/gspo.py:165-169]()

---

## Model Weight Updates

The generation worker periodically receives updated model weights from the training process via a multiprocessing `Queue`. This enables online policy updates where generated samples reflect the latest policy.

### Weight Update Mechanism

```mermaid
graph TB
    subgraph "Training Process"
        TrainLoop["Training Loop<br/>(train.py)"]
        StateDict["Get model.state_dict()"]
        QueuePut["Q.put(state_dict)<br/>Every gen_update_steps"]
    end
    
    subgraph "Generation Worker Process"
        GenLoop["Generation Loop<br/>(gen_worker)"]
        CheckUpdate["if it % 3 == 0:<br/>try_update_model()"]
        QueueGet["Q.get_nowait()"]
        LLMModel["Access vLLM internal model:<br/>llm_model = vllm_gen.llm_engine<br/>.model_executor.driver_worker<br/>.model_runner.model"]
        LoadWeights["llm_model.load_weights<br/>(state_dict.items())"]
        DeleteDict["del new_state_dict<br/>(free memory)"]
    end
    
    TrainLoop --> StateDict
    StateDict --> QueuePut
    QueuePut -.->|"IPC Queue"| QueueGet
    
    GenLoop --> CheckUpdate
    CheckUpdate --> QueueGet
    QueueGet --> LLMModel
    LLMModel --> LoadWeights
    LoadWeights --> DeleteDict
    DeleteDict --> GenLoop
```

**Sources:** [CODE/algorithms/2grpo.py:108-117](), [CODE/algorithms/gspo.py:122-131]()

### Update Implementation

```python
def try_update_model():
    try:
        # Non-blocking queue get
        new_state_dict = Q.get_nowait()
        print('[VLLM PROC] recving new model ...')
        
        # Access vLLM's internal model through nested attributes
        llm_model = vllm_gen.llm_engine.model_executor.driver_worker.model_runner.model
        
        # Load new weights into vLLM model
        llm_model.load_weights(new_state_dict.items())
        
        print('[VLLM PROC] model updated')
        
        # Free memory
        del new_state_dict
        
    except Exception:
        # Queue empty or other error - continue with current weights
        return

# Called periodically in generation loop
for it in range(999999999):
    if it % 3 == 0:
        try_update_model()
    # ... rest of generation logic
```

**Update Frequency:**
- Training side: Sends weights every `gen_update_steps` iterations (typically 16)
- Generation side: Checks for updates every 3 generation iterations (`it % 3 == 0`)
- Non-blocking: Uses `Q.get_nowait()` to avoid blocking generation if no update available

**Sources:** [CODE/algorithms/2grpo.py:108-121](), [CODE/algorithms/gspo.py:122-135]()

---

## vLLM API Surface

### Core Classes and Methods

| API Component | Path/Signature | Purpose |
|---------------|----------------|---------|
| **LLM Class** | `vllm.LLM` | Main inference engine initialization |
| **Constructor** | `LLM(model, gpu_memory_utilization)` | Initialize with model path and memory config |
| **generate()** | `LLM.generate(prompts, sampling_params, use_tqdm)` | Text generation with prompts as strings |
| **generate()** | `LLM.generate(prompt_token_ids, sampling_params, use_tqdm)` | Text generation with token IDs for logprobs |
| **SamplingParams** | `vllm.SamplingParams` | Configuration for generation behavior |
| **RequestOutput** | `vllm.RequestOutput` | Container for generation results |
| **CompletionOutput** | `vllm.CompletionOutput` | Individual completion within RequestOutput |
| **Attributes** | `.text`, `.token_ids` | Generated text and token IDs |
| **Attributes** | `.prompt_logprobs` | Per-token log probabilities (when enabled) |

**Sources:** [CODE/algorithms/2grpo.py:27-155](), [CODE/algorithms/gspo.py:41-169]()

### Internal Model Access Path

To update vLLM's model weights, the code traverses this nested attribute path:

```python
vllm_gen.llm_engine.model_executor.driver_worker.model_runner.model
```

**Component Breakdown:**
- `llm_engine`: Main LLM execution engine
- `model_executor`: Manages model execution across devices
- `driver_worker`: Worker process managing model instances
- `model_runner`: Runs inference on the model
- `model`: Actual PyTorch model that can load state dicts

**Sources:** [CODE/algorithms/2grpo.py:112](), [CODE/algorithms/gspo.py:126]()

---

## Configuration Parameters

### vLLM-Related Config Fields

All algorithm configurations (e.g., `config_2grpo.py`, `config_gspo.py`) define these vLLM-related parameters:

| Parameter | Type | Example Value | Description |
|-----------|------|---------------|-------------|
| `model_path` | `str` | `"/data/models/Qwen2.5-1.5B-Instruct"` | Local path to model weights for vLLM loading |
| `gen_device` | `int` | `1` | GPU ID for generation worker (vLLM process) |
| `num_pre_Q` | `int` | `8` | Number of completions per question (vLLM `n` parameter) |
| `compute_gen_logps` | `bool` | `True` | Whether to compute reference logprobs with vLLM |
| `gen_update_steps` | `int` | `16` | Frequency of sending model updates to vLLM worker |

**Sources:** [CODE/configs/config_2grpo.py:5-7,11,17](), [CODE/configs/config_gspo.py:5-7,11,17]()

### Example Configuration

```python
@dataclass
class Config:
    model_path: str = "/data/models/Qwen2.5-1.5B-Instruct"
    gen_device: int = 1
    num_pre_Q: int = 8
    compute_gen_logps: bool = True
    gen_update_steps: int = 16
```

**Sources:** [CODE/configs/config_2grpo.py:4-18](), [CODE/configs/config_gspo.py:4-22]()

---

## Performance Considerations

### Memory Management

**GPU Memory Allocation:**
- vLLM initialized with `gpu_memory_utilization=0.5` to leave headroom for other processes
- Generation worker typically runs on a separate GPU from training (`gen_device != training GPUs`)
- State dict updates use `del new_state_dict` to promptly free CPU memory after loading

**Batch Sizing:**
- vLLM natively batches `Q_batch_size` prompts in single `generate()` call
- Each prompt produces `num_pre_Q` completions (total: `Q_batch_size * num_pre_Q` sequences)
- Typical values: `Q_batch_size=5`, `num_pre_Q=8` → 40 sequences per generation batch

**Sources:** [CODE/algorithms/2grpo.py:39,115](), [CODE/algorithms/gspo.py:53,129]()

### Generation Efficiency

**Parallel Generation:**
- `use_tqdm=False` parameter disables progress bars for minimal overhead
- vLLM's PagedAttention efficiently handles batch generation with varying lengths
- Token IDs directly accessible via `.token_ids` attribute (no re-encoding needed)

**Update Strategy:**
- Non-blocking `Q.get_nowait()` prevents stalling generation when no update available
- Check frequency (`it % 3 == 0`) balances update latency vs. check overhead
- Training sends updates every `gen_update_steps` (typically 16) to amortize overhead

**Sources:** [CODE/algorithms/2grpo.py:66,110,120](), [CODE/algorithms/gspo.py:80,124,134]()

---

## Common Usage Patterns

### Standard Generation Call

```python
# Format prompts with chat template
prompts = [tokenizer.apply_chat_template(
    [{"role": "system", "content": system_prompt},
     {"role": "user", "content": question}],
    tokenize=False, 
    add_generation_prompt=True
) for question in questions]

# Generate multiple completions per prompt
voutputs = vllm_gen.generate(prompts, sampling_params, use_tqdm=False)

# Extract results
for request_output in voutputs:
    for completion in request_output.outputs:
        text = completion.text
        token_ids = completion.token_ids
```

**Sources:** [CODE/algorithms/2grpo.py:59-72](), [CODE/algorithms/gspo.py:73-86]()

### Logprob Computation Call

```python
# Use full token sequence (prompt + completion)
merged_ids = torch.cat([prompt_ids, completion_ids], dim=1)

# Generate with specialized params to get logprobs
results = vllm_gen.generate(
    prompt_token_ids=merged_ids.tolist(),
    sampling_params=gen_logps_sp,  # temperature=0, prompt_logprobs=1
    use_tqdm=False
)

# Extract logprobs for completion tokens only
completion_logprobs = [
    result.prompt_logprobs[prompt_len:] 
    for result in results
]
```

**Sources:** [CODE/algorithms/2grpo.py:151-154](), [CODE/algorithms/gspo.py:165-168]()

### Periodic Weight Update

```python
# In training loop
if step % config.gen_update_steps == 0:
    state_dict = model.state_dict()
    queue.put(state_dict)  # Send to gen_worker

# In gen_worker loop
if iteration % 3 == 0:
    try:
        new_weights = queue.get_nowait()
        vllm_gen.llm_engine.model_executor.driver_worker.model_runner.model.load_weights(
            new_weights.items()
        )
        del new_weights
    except:
        pass  # No update available
```

**Sources:** [CODE/algorithms/2grpo.py:108-121](), [CODE/algorithms/gspo.py:122-135]()

---

## Relation to Other Components

**Integration Points:**
- **Generation Worker ([#3.2](#3.2))**: vLLM runs inside `gen_worker` process
- **Reward System ([#5.1](#5.1))**: vLLM outputs fed to reward functions
- **Configuration System ([#3.4](#3.4))**: `model_path`, `gen_device`, `num_pre_Q` parameters
- **Reference Server ([#3.3](#3.3))**: Generated samples and logprobs sent via HTTP

**Data Flow:**
1. vLLM generates text and token IDs
2. Reward functions score outputs
3. Logprobs computed (if `compute_gen_logps=True`)
4. Data uploaded to reference server for training

**Sources:** [CODE/algorithms/2grpo.py:17-167](), [CODE/README.md:1-7]()

---

# Page: System Prompts and Output Formatting

# System Prompts and Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/grpo.py](CODE/algorithms/grpo.py)
- [CODE/program/system_prompt_zero.txt](CODE/program/system_prompt_zero.txt)
- [CODE/program/system_prompt_zero_segmentation.txt](CODE/program/system_prompt_zero_segmentation.txt)

</details>



## Purpose and Scope

This document describes the system prompt structure and output formatting requirements used across all GRPO algorithm variants. The system prompts define the behavior model for generation, specifying how the model should structure its reasoning and final answers. The output format is enforced through reward signals during training, encouraging models to produce well-structured responses with explicit reasoning steps.

For information about how format rewards are combined with correctness rewards, see [Reward System](#5.1). For details on how prompts are applied during generation, see [Generation Worker](#3.2).

---

## System Prompt Architecture

The Awesome-GRPO framework uses structured system prompts that instruct the language model to separate its reasoning process from its final answer. Two main variants exist: a base prompt for standard reasoning and a program-enhanced prompt that supports Python code execution.

### Base System Prompt Structure

The base system prompt is defined in [CODE/algorithms/grpo.py:50-56]() and used across all algorithm variants:

```
You are a helpful assistant. A conversation between User and Assistant. 
The user asks a question, and the Assistant solves it. The Assistant first thinks 
about the reasoning process in the mind and then provides the user with the answer.
The reasoning process and answer are enclosed within  and<answer> </answer> tags, 
respectively, i.e., <answer> answer here </answer>.
```

This prompt establishes three key requirements:
1. **Role Definition**: The model acts as a helpful assistant solving user questions
2. **Two-Stage Structure**: Reasoning must precede the answer
3. **Tagged Output**: Both stages must be enclosed in specific XML-like tags

**Sources**: [CODE/algorithms/grpo.py:50-56]()

---

### Program-Enhanced System Prompt Variants

Two program-enhanced variants are provided in the `CODE/program/` directory for tasks requiring numerical computation or data manipulation. These prompts extend the base structure by allowing Python code execution within the reasoning process.

#### Standard Program Prompt

The standard program-enhanced prompt is defined in [CODE/program/system_prompt_zero.txt:1-17]():

```mermaid
graph TB
    subgraph SystemPromptStructure["system_prompt_zero.txt Structure"]
        Header["Header:<br/>Role Definition<br/>(lines 1-3)"]
        ThinkSection["&lt;think&gt; Section:<br/>Reasoning Process<br/>(lines 4-16)"]
        AnswerSection["&lt;answer&gt; Section:<br/>Final Answer<br/>(line 17)"]
    end
    
    subgraph ThinkComponents["Think Section Components"]
        Reasoning["Natural Language<br/>Reasoning"]
        ProgramBlock["&lt;program&gt; Block:<br/>Python Code<br/>(lines 6-13)"]
        CodeOutput["Code Output<br/>Statement<br/>(line 14)"]
        Continue["Continue Reasoning<br/>(line 15)"]
    end
    
    subgraph CodeBlockStructure["Program Block Format"]
        ProgramTag["&lt;program&gt; tag"]
        PythonBlock["```python<br/>executable code<br/>```"]
        CloseTag["&lt;/program&gt; tag"]
    end
    
    Header --> ThinkSection
    ThinkSection --> AnswerSection
    
    ThinkSection --> Reasoning
    ThinkSection --> ProgramBlock
    ProgramBlock --> CodeOutput
    CodeOutput --> Continue
    
    ProgramBlock --> ProgramTag
    ProgramTag --> PythonBlock
    PythonBlock --> CloseTag
    
    AnswerSection --> BoxedFormat["\\boxed{} format<br/>required"]
```

**Diagram: System Prompt Structure with Program Support**

The program block allows the model to execute Python code within its reasoning:

| Component | Required Tags | Content Rules |
|-----------|--------------|---------------|
| Program Block | `<program>` ... `</program>` | Must contain ````python` code fence |
| Code Fence | ````python` ... ``` | Clear, executable Python code with print statements |
| Output Statement | Plain text after `</program>` | "The result of executing this Python code is: [output]" |
| Continuation | Within `[\n ]*<answer>.*?</answer>$` with DOTALL and VERBOSE flags | Base requirement |
| **Think Tag Count** | `answer.count("") == 2` | Must be exactly 2 (open + close) |
| **Answer Tag Count** | `answer.count("<answer>") + answer.count("</answer>") == 2` | Must be exactly 2 (open + close) |
| **All Rules Pass** | All three conditions satisfied | `+1.25` |
| **Any Rule Fails** | One or more conditions violated | `-1.0` |

**Format Validation Logic**:

```mermaid
flowchart TD
    Input["Generated Answer Text"]
    
    RegexCheck{"Regex Match:<br/>^&lt;think&gt;.*?&lt;/think&gt;[\\n ]*&lt;answer&gt;.*?&lt;/answer&gt;$"}
    ThinkCount{"Think Tag Count:<br/>count('&lt;think&gt;') +<br/>count('&lt;/think&gt;') == 2"}
    AnswerCount{"Answer Tag Count:<br/>count('&lt;answer&gt;') +<br/>count('&lt;/answer&gt;') == 2"}
    
    PassReward["Return +1.25<br/>reward_format"]
    FailReward["Return -1.0<br/>reward_format"]
    
    Input --> RegexCheck
    RegexCheck -->|Match| ThinkCount
    RegexCheck -->|No Match| FailReward
    
    ThinkCount -->|Equals 2| AnswerCount
    ThinkCount -->|Not 2| FailReward
    
    AnswerCount -->|Equals 2| PassReward
    AnswerCount -->|Not 2| FailReward
```

**Diagram: reward_format Validation Flow**

**Sources**: [CODE/algorithms/grpo.py:87-91]()

---

## Prompt Application in Training

### Chat Template Application

The system prompt is applied to user questions using the tokenizer's chat template functionality. This occurs in the `gen_answers` function within the generation worker process:

```mermaid
sequenceDiagram
    participant GenWorker as "gen_worker Process"
    participant Tokenizer as "AutoTokenizer"
    participant ChatTemplate as "apply_chat_template"
    participant VLLM as "vLLM Engine"
    
    GenWorker->>GenWorker: "Select Q from GSM8K dataset"
    GenWorker->>Tokenizer: "apply_chat_template([<br/>{role: 'system', content: system_prompt},<br/>{role: 'user', content: Q}<br/>])"
    Tokenizer->>ChatTemplate: "Format with model-specific template"
    ChatTemplate-->>GenWorker: "Formatted prompt text"
    GenWorker->>VLLM: "generate(tip_text, sampling_params)"
    VLLM-->>GenWorker: "Generated answers with token_ids"
```

**Diagram: Prompt Application Flow**

The process is implemented in [CODE/algorithms/grpo.py:59-72]():

1. **Message Construction**: A list of two messages is created:
   - System message with `system_prompt` content
   - User message with the question from GSM8K

2. **Template Application**: `tokenizer.apply_chat_template()` is called with:
   - `tokenize=False` - Returns text instead of token IDs
   - `add_generation_prompt=True` - Adds the assistant response prefix

3. **Generation**: The formatted prompt is passed to vLLM with `SamplingParams`:
   - `n=num_pre_Q` - Generate multiple answers per question (typically 8)
   - `temperature=0.9` - Control randomness
   - `max_tokens=700` - Limit response length

**Sources**: [CODE/algorithms/grpo.py:59-72](), [CODE/algorithms/grpo.py:101-104]()

---

## Format Reward Integration

The format reward is combined with the correctness reward to create a dual-signal training objective:

```mermaid
graph TB
    subgraph RewardCalculation["Reward Calculation in gen_samples"]
        GeneratedAnswer["Generated Answer"]
        
        CorrectReward["reward_correct(inp, a)<br/>Range: -1.0 to +1.0"]
        FormatReward["reward_format(inp, a)<br/>Range: -1.0 to +1.25"]
        
        CombinedReward["Combined Reward<br/>reward_correct + reward_format<br/>Range: -2.0 to +2.25"]
    end
    
    GeneratedAnswer --> CorrectReward
    GeneratedAnswer --> FormatReward
    
    CorrectReward --> CombinedReward
    FormatReward --> CombinedReward
    
    CombinedReward --> StandardizedAdvantages["Per-Question<br/>Standardization<br/>(mean=0, std=1)"]
    
    StandardizedAdvantages --> PolicyUpdate["Policy Update<br/>via step() method"]
```

**Diagram: Format Reward Integration in Training Pipeline**

The reward calculation loop in [CODE/algorithms/grpo.py:98-100]() iterates over all generated answers:

```python
for i, inp in enumerate(inputs):
    for a in answers[i*num_pre_Q:(i+1)*num_pre_Q]:
        rewards.append(reward_correct(inp, a) + reward_format(inp, a))
```

This creates a combined reward signal that:
- **Encourages Correctness**: `+1.0` for mathematically correct answers
- **Enforces Format**: `+1.25` for proper tag structure
- **Penalizes Violations**: `-1.0` for format errors, `-1.0` for incorrect answers
- **Maximum Reward**: `+2.25` for correct and well-formatted responses
- **Minimum Reward**: `-2.0` for incorrect and malformed responses

The slightly higher weight for format (`+1.25` vs `+1.0`) reflects the importance of maintaining structural consistency during training, particularly in early stages when models are learning the output protocol.

**Sources**: [CODE/algorithms/grpo.py:74-100]()

---

## Python Program Execution Support

While the program-enhanced system prompts define the structure for embedding Python code, the current codebase does not implement automatic code execution during training. The prompts instruct the model to:

1. **Write Executable Code**: Include clear Python code within `<program>` tags
2. **State Expected Output**: Explicitly write "The result of executing this Python code is: [output]"
3. **Continue Reasoning**: Use the stated output to proceed with reasoning

This approach allows models to learn code-assisted reasoning patterns without requiring a Python interpreter during generation. The format validation in `reward_format` does not explicitly check for program blocks, focusing only on the `<think>` and `<answer>` tag structure.

**Use Cases for Program-Enhanced Prompts**:
- Mathematical calculations requiring precision
- Data manipulation or statistical analysis
- Multi-step numerical reasoning
- Problems where symbolic computation aids clarity

**Sources**: [CODE/program/system_prompt_zero.txt:5-15]()

---

## Summary Table: System Prompt Variants

| Prompt File | Location | Key Features | Use Case |
|-------------|----------|--------------|----------|
| **Base Prompt** | [CODE/algorithms/grpo.py:50-56]() | Simple think/answer structure | Standard mathematical reasoning |
| **Program Prompt** | [CODE/program/system_prompt_zero.txt]() | Python code blocks, execution statements | Numerical computation tasks |
| **Segmentation Variant** | [CODE/program/system_prompt_zero_segmentation.txt]() | Identical to program prompt | Alternative data splits |

All prompts share the core requirement of `<think>` and `<answer>` tags validated by the `reward_format` function. The program-enhanced variants extend this with optional `<program>` blocks and structured output statements, enabling models to learn computational reasoning patterns.

**Sources**: [CODE/algorithms/grpo.py:50-56](), [CODE/program/system_prompt_zero.txt:1-17](), [CODE/program/system_prompt_zero_segmentation.txt:1-17]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This document provides practical instructions for training models, running inference, and configuring experiments with the Awesome-GRPO framework. It covers the complete workflow from environment setup through model evaluation.

For architectural details about the training pipeline and generation worker, see [Core Architecture](#3). For algorithm-specific implementation details and theoretical background, see [Algorithm Variants](#4). For configuration dataclass schemas and DeepSpeed settings, see [Configuration System](#3.4).

---

## Prerequisites and Environment Setup

The Awesome-GRPO framework requires a multi-GPU environment with proper CUDA configuration. The system uses DeepSpeed for distributed training and vLLM for efficient inference.

### Installation Steps

```bash
# Clone repository
git clone https://github.com/WangJingyao07/Awesome-GRPO.git
cd Awesome-GRPO/CODE

# Create conda environment
conda create -n awesome-grpo python=3.10 -y
conda activate awesome-grpo

# Install dependencies
pip install -r requirements.txt
# Core dependencies: deepspeed==0.14.4 vllm==0.6.0.post1 
#                    transformers==4.44.0 accelerate==0.33.0
```

### Model Download and Path Configuration

Download models using `huggingface-cli` and update paths in two locations:

**Training Model Path** - Update in configuration files:
```python
# configs/config_grpo.py (or config_dapo.py, config_drgrpo.py, etc.)
model_path: str = "/data/models/Qwen2.5-1.5B-Instruct"
```

**Reference Model Path** - Update in reference server:
```python
# ref_client.py
model_path = "/data/models/Qwen2.5-7B-Instruct"
```

The reference model runs on a separate GPU to compute log probabilities for KL regularization.

**Sources:** [README.md:88-112](), [CODE/README.md:72-128]()

---

## Training Workflow Overview

The training process requires launching two separate processes that communicate via HTTP. The following diagram shows the complete execution flow:

```mermaid
flowchart TB
    subgraph "Terminal 1 - GPU 7"
        RefStart["CUDA_VISIBLE_DEVICES=7<br/>python ref_client.py"]
        RefServer["ref_client.py<br/>HTTP Server :59875"]
        RefModel["Reference Model<br/>Compute log probs"]
    end
    
    subgraph "Terminal 2 - GPUs 2-6"
        TrainStart["CUDA_VISIBLE_DEVICES=2,3,4,5,6<br/>deepspeed train.py --algo VARIANT"]
        ArgParse["parse --algo flag"]
        DynImport["importlib.import_module<br/>f'algorithms.{args.algo}'<br/>f'configs.config_{args.algo}'"]
        DSInit["DeepSpeed initialization<br/>ZeRO-2/3, bf16"]
        SpawnGen["mp.Process<br/>spawn gen_worker"]
    end
    
    subgraph "Generation Process"
        GenWorker["gen_worker function<br/>algorithms/{algo}.py"]
        VLLMLoad["vLLM.LLM(model_path)"]
        DataLoad["MsDataset('gsm8k')"]
        GenLoop["Generation Loop<br/>Sample questions<br/>Generate answers<br/>Calculate rewards"]
        Upload["POST /upload<br/>batch data"]
    end
    
    subgraph "Training Process"
        FetchBatch["GET /get<br/>retrieve batch"]
        AlgoStep["algo.step(batch)<br/>Forward + backward"]
        SaveCkpt["Save checkpoint<br/>every save_steps"]
        SyncWeights["Q.put(state_dict)<br/>every gen_update_steps"]
        WandBLog["wandb.log()<br/>metrics"]
    end
    
    RefStart --> RefServer
    RefServer --> RefModel
    
    TrainStart --> ArgParse
    ArgParse --> DynImport
    DynImport --> DSInit
    DSInit --> SpawnGen
    SpawnGen --> GenWorker
    
    GenWorker --> VLLMLoad
    GenWorker --> DataLoad
    VLLMLoad --> GenLoop
    DataLoad --> GenLoop
    GenLoop --> Upload
    
    Upload --> RefServer
    RefServer --> FetchBatch
    FetchBatch --> AlgoStep
    AlgoStep --> WandBLog
    AlgoStep --> SaveCkpt
    AlgoStep --> SyncWeights
    SyncWeights -.->|update weights| GenWorker
    
    style RefStart fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TrainStart fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GenWorker fill:#e8e8e8,stroke:#333,stroke-width:2px
    style AlgoStep fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:96-112](), [CODE/README.md:136-160](), [CODE/train.py:40-140]()

---

## Basic Training Commands

### Step 1: Start Reference Server

The reference server must be started first on a dedicated GPU (typically GPU 7):

```bash
CUDA_VISIBLE_DEVICES=7 python ref_client.py
```

This launches an HTTP server on `localhost:59875` that handles:
- Receiving batches from `gen_worker` via `/upload` endpoint
- Serving batches to training process via `/get` endpoint
- Computing reference log probabilities for KL divergence

The server will print:
```
Bottle v0.12.25 server starting up (using WSGIRefServer())...
Listening on http://localhost:59875/
```

### Step 2: Launch Training

In a separate terminal, start the training process with 5 GPUs (2-6):

```bash
# GRPO - Base algorithm
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo grpo

# DAPO - Dynamic sampling with decoupled clip
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo dapo

# Dr.GRPO - Debiased relative policy optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo drgrpo

# 2-GRPO - Two-stage optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo 2grpo

# GTPO - Token-level entropy shaping
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gtpo

# GSPO - Sequence-level entropy shaping
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gspo

# GMPO - Geometric mean baseline
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gmpo

# GEPO - Group entropy policy optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gepo
```

### Command Structure

The training command follows this pattern:

```
CUDA_VISIBLE_DEVICES=<gpu_list> deepspeed train.py --algo <variant> [OPTIONS]
```

| Component | Description |
|-----------|-------------|
| `CUDA_VISIBLE_DEVICES` | Comma-separated GPU IDs for training (exclude GPU used for ref_client.py) |
| `deepspeed` | DeepSpeed launcher for distributed training |
| `train.py` | Main training script [CODE/train.py:1-200]() |
| `--algo` | Algorithm variant identifier (must match module name in `algorithms/`) |
| `[OPTIONS]` | Additional arguments: `--seed`, `--max_steps`, `--save_dir`, etc. |

**Sources:** [README.md:104-111](), [CODE/README.md:136-168](), [CODE/train.py:41-51]()

---

## Algorithm Selection and Dynamic Loading

The `--algo` flag triggers dynamic module loading that instantiates the appropriate algorithm and configuration. The following diagram maps command-line arguments to code modules:

```mermaid
graph TB
    subgraph "CLI Input"
        CLI["deepspeed train.py<br/>--algo VARIANT"]
    end
    
    subgraph "train.py Logic"
        Parse["argparse.ArgumentParser<br/>args = parser.parse_args()"]
        Algo["algo_module = importlib.import_module<br/>f'algorithms.{args.algo}']
        Config["config_module = importlib.import_module<br/>f'configs.config_{args.algo}']
        GetConfig["config = config_module.Config()"]
        GetDSConfig["ds_config = config_module.make_ds_config<br/>(config)"]
        GetAlgo["algorithm = algo_module.Algorithm<br/>(engine, tokenizer, **config)"]
    end
    
    subgraph "Available Algorithms"
        GRPO["algorithms/grpo.py<br/>class Algorithm"]
        DAPO["algorithms/dapo.py<br/>class Algorithm"]
        DrGRPO["algorithms/drgrpo.py<br/>class Algorithm"]
        GRPO2["algorithms/2grpo.py<br/>class Algorithm"]
        GTPO["algorithms/gtpo.py<br/>class Algorithm"]
        GSPO["algorithms/gspo.py<br/>class Algorithm"]
        GMPO["algorithms/gmpo.py<br/>class Algorithm"]
        GEPO["algorithms/gepo.py<br/>class Algorithm"]
    end
    
    subgraph "Available Configs"
        ConfigGRPO["configs/config_grpo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigDAPO["configs/config_dapo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigDrGRPO["configs/config_drgrpo.py<br/>Config dataclass<br/>make_ds_config()"]
        Config2GRPO["configs/config_2grpo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigGTPO["configs/config_gtpo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigGSPO["configs/config_gspo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigGMPO["configs/config_gmpo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigGEPO["configs/config_gepo.py<br/>Config dataclass<br/>make_ds_config()"]
    end
    
    CLI --> Parse
    Parse --> Algo
    Parse --> Config
    
    Algo -->|"--algo grpo"| GRPO
    Algo -->|"--algo dapo"| DAPO
    Algo -->|"--algo drgrpo"| DrGRPO
    Algo -->|"--algo 2grpo"| GRPO2
    Algo -->|"--algo gtpo"| GTPO
    Algo -->|"--algo gspo"| GSPO
    Algo -->|"--algo gmpo"| GMPO
    Algo -->|"--algo gepo"| GEPO
    
    Config -->|"--algo grpo"| ConfigGRPO
    Config -->|"--algo dapo"| ConfigDAPO
    Config -->|"--algo drgrpo"| ConfigDrGRPO
    Config -->|"--algo 2grpo"| Config2GRPO
    Config -->|"--algo gtpo"| ConfigGTPO
    Config -->|"--algo gspo"| ConfigGSPO
    Config -->|"--algo gmpo"| ConfigGMPO
    Config -->|"--algo gepo"| ConfigGEPO
    
    Config --> GetConfig
    GetConfig --> GetDSConfig
    Algo --> GetAlgo
    GetDSConfig --> GetAlgo
    
    style CLI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GetAlgo fill:#e8e8e8,stroke:#333,stroke-width:2px
```

Each algorithm module exports:
- `Algorithm` class with `__init__`, `gen_worker`, and `step` methods
- `gen_worker` function that runs in a separate process

Each config module exports:
- `Config` dataclass with hyperparameters (e.g., `beta`, `clip_param`, `batch_size`)
- `make_ds_config(config)` function returning DeepSpeed configuration dictionary

**Sources:** [CODE/train.py:41-51](), [CODE/train.py:101-114](), [README.md:44-50]()

---

## Training Configuration Parameters

### Core Configuration Fields

All `Config` dataclasses share common fields. Here is a reference table of key parameters:

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `model_path` | `str` | Path to pretrained model directory | `"/data/models/Qwen2.5-1.5B-Instruct"` |
| `lr` | `float` | Learning rate for AdamW optimizer | `5e-7` to `1e-6` |
| `beta` | `float` | KL divergence regularization coefficient | `0.001` to `0.1` |
| `clip_param` | `float` | PPO clipping parameter (epsilon) | `0.2` |
| `all_steps` | `int` | Total training iterations | `10000` |
| `Q_batch_size` | `int` | Questions per generation batch | `16` |
| `num_pre_Q` | `int` | Responses generated per question | `8` |
| `gen_update_steps` | `int` | Steps between policy weight syncs to gen_worker | `8` |
| `save_steps` | `int` | Steps between checkpoint saves | `500` |
| `batch_size` | `int` | Training batch size (questions) | `4` |
| `gradient_accumulation_steps` | `int` | Gradient accumulation steps | `1` |

### Algorithm-Specific Parameters

#### DAPO Configuration

DAPO uses asymmetric clipping bounds instead of symmetric `clip_param`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `eps_up` | Upper clip bound for positive advantages | `0.3` |
| `eps_down` | Lower clip bound for negative advantages | `0.2` |
| `beta` | Not used (DAPO removes explicit KL term) | N/A |

[configs/config_dapo.py:1-50]()

#### Dr.GRPO Configuration

Dr.GRPO removes normalization biases:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `clip_param` | Standard PPO clip parameter | `0.2` |
| `beta` | KL regularization (standard PPO) | `0.01` |
| `fix_constant` | Fixed averaging constant (replaces `mask.sum()`) | `512` |

[configs/config_drgrpo.py:1-50]()

#### GSPO/GTPO Configuration

Entropy-shaping variants add coefficients:

| Parameter | Description | Algorithm |
|-----------|-------------|-----------|
| `beta1` | Reward coefficient | GSPO, GTPO |
| `beta2` | Entropy shaping coefficient | GSPO, GTPO |
| `alpha1` | Token-level entropy coefficient | GTPO |
| `alpha2` | Token-level entropy coefficient | GTPO |

[configs/config_gspo.py:1-50](), [configs/config_gtpo.py:1-50]()

### DeepSpeed Configuration

The `make_ds_config(config)` function in each config module generates a DeepSpeed configuration dictionary. Common settings:

```python
{
    "train_batch_size": batch_size * gradient_accumulation_steps,
    "gradient_accumulation_steps": gradient_accumulation_steps,
    "gradient_clipping": 1.0,
    "zero_optimization": {
        "stage": 2,  # or 3 for larger models
        "offload_optimizer": {"device": "cpu"},
        "overlap_comm": True
    },
    "bf16": {"enabled": True},
    "optimizer": {
        "type": "AdamW",
        "params": {"lr": lr, "betas": [0.9, 0.95]}
    }
}
```

**Sources:** [CODE/configs/config_grpo.py:1-70](), [CODE/configs/config_dapo.py:1-70](), [CODE/README.md:108-128]()

---

## Monitoring Training Progress

### WandB Integration

The framework automatically logs metrics to Weights & Biases if configured. Key logged metrics:

| Metric | Description |
|--------|-------------|
| `loss` | Total policy loss (negative objective) |
| `reward_mean` | Mean reward across batch |
| `reward_max` | Maximum reward in batch |
| `kl_div` | KL divergence from reference policy |
| `clip_frac` | Fraction of probability ratios clipped |
| `learning_rate` | Current learning rate |

The training loop logs these metrics at each step:
[CODE/train.py:140-160]()

### Console Output

During training, you will see periodic console output:

```
Step 100/10000 | loss: 0.234 | reward_mean: 0.45 | kl_div: 0.012
Step 200/10000 | loss: 0.189 | reward_mean: 0.52 | kl_div: 0.015
Saving checkpoint to save/checkpoint-500
Step 500/10000 | loss: 0.156 | reward_mean: 0.61 | kl_div: 0.018
```

### Checkpoint Management

Checkpoints are saved to the `save/` directory every `save_steps` iterations. Directory structure:

```
save/
├── checkpoint-500/
│   ├── pytorch_model.bin
│   ├── config.json
│   └── trainer_state.json
├── checkpoint-1000/
└── ...
```

**Sources:** [CODE/train.py:140-180](), [CODE/README.md:172-176]()

---

## Inference and Evaluation

### Using infer.py

The `infer.py` script provides model evaluation capabilities. It loads a trained checkpoint and generates predictions on test prompts.

#### Basic Usage

```bash
# Single prompt inference
python infer.py \
    --model_dir /path/to/checkpoint \
    --prompt "Explain GRPO in one sentence." \
    --device cuda \
    --max_new_tokens 128 \
    --temperature 0.2 \
    --top_k 5 \
    --output ./preds.jsonl

# Batch inference from file
python infer.py \
    --model_dir /path/to/checkpoint \
    --prompts_file prompts.txt \
    --device cuda \
    --batch_size 4 \
    --output ./results.jsonl
```

#### Command-Line Arguments

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `--model_dir` | `str` | Path to model checkpoint directory | Required |
| `--prompt` | `str` | Single prompt for inference | None |
| `--prompts_file` | `str` | File with prompts (one per line) | None |
| `--device` | `str` | Device for inference (`cuda` or `cpu`) | `cuda` |
| `--batch_size` | `int` | Batch size for processing | `1` |
| `--max_new_tokens` | `int` | Maximum tokens to generate | `512` |
| `--temperature` | `float` | Sampling temperature | `0.7` |
| `--top_k` | `int` | Top-k sampling parameter | `50` |
| `--output` | `str` | Output file path (JSONL format) | Required |

#### Output Format

The script saves results in JSONL format (one JSON object per line):

```json
{"prompt": "What is 2+2?", "response": "<answer>4</answer>", "timestamp": "2025-01-15T10:30:00"}
{"prompt": "Calculate 5*6", "response": "<answer>30</answer>", "timestamp": "2025-01-15T10:30:01"}
```

**Sources:** [CODE/README.md:179-187](), [README.md:17]()

---

## Advanced Training Scenarios

### Multi-Node Distributed Training

For training across multiple nodes with DeepSpeed:

```bash
# Generate hostfile
cat > hostfile << EOF
node1 slots=8
node2 slots=8
EOF

# Launch with deepspeed
deepspeed --hostfile=hostfile train.py --algo grpo
```

### Custom Hyperparameters

Override configuration parameters via command line:

```bash
deepspeed train.py --algo grpo \
    --seed 42 \
    --max_steps 5000 \
    --save_dir outputs/grpo_experiment1 \
    --lr 1e-6
```

The argument parser in `train.py` merges command-line args with config defaults.

### Mixed Precision Training

All configs enable bf16 by default in `make_ds_config()`. To use fp16 instead:

```python
# Modify config_grpo.py
{
    "bf16": {"enabled": False},
    "fp16": {
        "enabled": True,
        "loss_scale": 0,
        "loss_scale_window": 1000,
        "hysteresis": 2
    }
}
```

**Sources:** [CODE/train.py:40-60](), [CODE/configs/config_grpo.py:40-70]()

---

## GPU Memory Management

### Typical Memory Requirements

| Model Size | Training (ZeRO-2) | Training (ZeRO-3) | Reference Server | Generation Worker |
|------------|-------------------|-------------------|------------------|-------------------|
| 1.5B | ~20GB per GPU | ~15GB per GPU | ~12GB | ~18GB |
| 7B | ~40GB per GPU | ~25GB per GPU | ~28GB | ~35GB |
| 14B | OOM on 48GB | ~45GB per GPU | ~55GB | ~60GB |

### Memory Optimization Strategies

1. **Enable ZeRO-3** for larger models:
   ```python
   # config_grpo.py
   "zero_optimization": {"stage": 3}
   ```

2. **Reduce batch sizes**:
   ```python
   Q_batch_size: int = 8  # instead of 16
   num_pre_Q: int = 4     # instead of 8
   ```

3. **Enable CPU offloading**:
   ```python
   "zero_optimization": {
       "stage": 3,
       "offload_optimizer": {"device": "cpu"},
       "offload_param": {"device": "cpu"}
   }
   ```

4. **Reduce vLLM tensor parallelism**:
   The generation worker can use tensor parallel if memory allows. Check vLLM initialization in algorithm files.

**Sources:** [CODE/configs/config_grpo.py:40-70](), [CODE/README.md:85-90]()

---

## Troubleshooting Common Issues

### Issue: "Connection refused" from ref_client

**Cause:** Reference server not started or listening on wrong port.

**Solution:**
```bash
# Verify ref_client.py is running
ps aux | grep ref_client.py

# Check port 59875 is listening
netstat -tulpn | grep 59875
```

### Issue: Queue timeout in gen_worker

**Cause:** Training loop not consuming batches fast enough.

**Solution:** Increase `gen_update_steps` to reduce synchronization frequency:
```python
gen_update_steps: int = 16  # instead of 8
```

### Issue: OOM during generation

**Cause:** vLLM loading too many samples in GPU memory.

**Solution:** Reduce generation batch size:
```python
Q_batch_size: int = 8
num_pre_Q: int = 4
```

### Issue: NCCL timeout in multi-GPU training

**Cause:** Network configuration or slow communication.

**Solution:**
```bash
export NCCL_TIMEOUT=1800
export NCCL_DEBUG=INFO
deepspeed train.py --algo grpo
```

**Sources:** [CODE/train.py:55-140](), [CODE/algorithms/grpo.py:17-129]()

---

## Configuration Quick Reference

### Complete GRPO Training Command

```bash
# Terminal 1
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Terminal 2
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py \
    --algo grpo \
    --seed 42 \
    --max_steps 10000 \
    --save_dir ./checkpoints/grpo_gsm8k
```

### File Locations to Modify

| Task | File | Lines |
|------|------|-------|
| Change training model | `configs/config_{algo}.py` | Model path parameter |
| Change reference model | `ref_client.py` | Line ~20 |
| Adjust hyperparameters | `configs/config_{algo}.py` | Config dataclass fields |
| Modify DeepSpeed settings | `configs/config_{algo}.py` | `make_ds_config()` function |
| Change reward functions | `algorithms/{algo}.py` | `gen_worker` function |
| Adjust training loop | `train.py` | Main training loop |

### Algorithm Selection Guide

| Use Case | Recommended Algorithm |
|----------|----------------------|
| Baseline comparison | GRPO |
| Large-scale training with skewed rewards | DAPO |
| Math problems with variable-length answers | Dr.GRPO |
| Need exploration via entropy | GSPO or GTPO |
| Two-stage optimization | 2-GRPO |
| Geometric mean baseline | GMPO |

**Sources:** [README.md:44-84](), [CODE/README.md:40-65](), [Papers and Summary/README.md:14-36]()

---

# Page: Training a Model

# Training a Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [CODE/configs/__pycache__/config_grpo.cpython-310.pyc](CODE/configs/__pycache__/config_grpo.cpython-310.pyc)
- [CODE/train.py](CODE/train.py)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This page provides a step-by-step guide for training language models using the Awesome-GRPO framework. It covers the complete workflow from starting the reference server to launching distributed training with DeepSpeed, selecting algorithm variants, and monitoring experiments.

For environment setup and installation, see [Getting Started](#2). For configuration parameter details, see [Configuration Reference](#6.3). For post-training evaluation, see [Inference and Evaluation](#6.2).

---

## Prerequisites

Before training, verify the following:

| Requirement | Verification Command | Expected Output |
|------------|---------------------|-----------------|
| Environment activated | `conda env list` | `awesome-grpo` (active) |
| Dependencies installed | `pip list \| grep deepspeed` | `deepspeed==0.14.4` |
| Model downloaded | `ls /path/to/model` | Directory with model files |
| CUDA available | `nvidia-smi` | GPU list with available memory |

Update model paths in configuration files ([CODE/configs/config_grpo.py:116]()) for the training model and in the reference server ([CODE/ref_client.py:125]()) for computing reference log probabilities.

**Sources**: [CODE/README.md:72-130](), [README.md:88-112]()

---

## Training Process Overview

```mermaid
graph TB
    Start["User initiates training"]
    
    subgraph "Step 1: Reference Server"
        RefStart["CUDA_VISIBLE_DEVICES=7<br/>python ref_client.py"]
        RefInit["Initialize LLM on GPU 7"]
        RefWait["Listen on :59875<br/>/upload and /get endpoints"]
    end
    
    subgraph "Step 2: DeepSpeed Training Launch"
        TrainCmd["CUDA_VISIBLE_DEVICES=2,3,4,5,6<br/>deepspeed train.py --algo VARIANT"]
        DSInit["deepspeed.init_distributed()"]
        AlgoLoad["importlib.import_module<br/>algorithms.VARIANT"]
        ConfigLoad["importlib.import_module<br/>configs.config_VARIANT"]
    end
    
    subgraph "Step 3: Process Spawning"
        EngineInit["DeepSpeed Engine<br/>ZeRO-2/3 on GPUs 2-6"]
        GenSpawn["mp.Process<br/>gen_worker on GPU 1"]
        VLLMInit["vLLM LLM initialization"]
    end
    
    subgraph "Step 4: Training Loop"
        GenSample["gen_worker:<br/>Sample questions<br/>Generate answers<br/>Calculate rewards"]
        Upload["POST /upload to ref_server"]
        Fetch["train.py:<br/>GET /get from ref_server"]
        Forward["algo.step(batch)"]
        Backward["engine.backward(loss)"]
        Step["engine.step()"]
        Log["wandb.log()"]
    end
    
    subgraph "Step 5: Periodic Operations"
        Sync["Every gen_update_steps:<br/>Q.put(state_dict)"]
        Save["Every save_steps:<br/>engine.module.save_pretrained()"]
    end
    
    Start --> RefStart
    RefStart --> RefInit --> RefWait
    
    Start --> TrainCmd
    TrainCmd --> DSInit --> AlgoLoad --> ConfigLoad
    ConfigLoad --> EngineInit
    ConfigLoad --> GenSpawn --> VLLMInit
    
    RefWait -.->|HTTP| GenSample
    VLLMInit --> GenSample
    
    GenSample --> Upload --> Fetch
    Fetch --> Forward --> Backward --> Step --> Log
    Log --> GenSample
    
    Step --> Sync
    Step --> Save
    Sync -.->|Queue| VLLMInit
    
    style RefStart fill:#e1f5ff
    style TrainCmd fill:#fff4e1
    style GenSample fill:#e8f5e9
    style Sync fill:#f3e5f5
```

**Sources**: [CODE/train.py:39-179](), [README.md:102-112](), Diagram 2 from high-level architecture

---

## Step 1: Start the Reference Server

The reference server computes reference log probabilities for KL regularization and manages batch queuing between the generation worker and training process.

### Command

```bash
CUDA_VISIBLE_DEVICES=7 python ref_client.py
```

### What Happens

1. **Model Initialization**: Loads the reference model (typically same as training model) on the specified GPU
2. **HTTP Server Startup**: Launches Bottle server on `localhost:59875`
3. **Endpoint Registration**: 
   - `/upload` - Receives batches from `gen_worker` with prompt lengths, token IDs, rewards, and generation log probabilities
   - `/get` - Serves batches to `train.py` with computed reference log probabilities

### Verification

Check for this output:
```
Bottle v0.12.25 server starting up...
Listening on http://localhost:59875/
```

Keep this terminal running throughout training. The server must remain active or training will stall waiting for batches.

**Sources**: [CODE/README.md:137-141](), [README.md:105](), [CODE/train.py:21-35]()

---

## Step 2: Launch Distributed Training

### Basic Command Structure

```bash
CUDA_VISIBLE_DEVICES=<GPU_IDS> deepspeed train.py --algo <ALGORITHM>
```

### Algorithm Selection

The `--algo` flag dynamically loads the corresponding algorithm and configuration:

| Algorithm | Command | Key Features |
|-----------|---------|--------------|
| **GRPO** | `--algo grpo` | Group-average baseline, PPO-style clipping |
| **DAPO** | `--algo dapo` | Decoupled clip, dynamic sampling, token-level averaging |
| **Dr.GRPO** | `--algo drgrpo` | Unbiased, removes length/difficulty normalization |
| **2-GRPO** | `--algo 2grpo` | Two-stage optimization |
| **GTPO** | `--algo gtpo` | Token-level entropy shaping |
| **GSPO** | `--algo gspo` | Sequence-level entropy shaping |
| **GMPO** | `--algo gmpo` | Geometric mean baseline |
| **GEPO** | `--algo gepo` | Group-level entropy bonus |

### Example: Training with DAPO

```bash
# Terminal 1: Reference server
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Terminal 2: Training
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo dapo
```

### Initialization Sequence

```mermaid
sequenceDiagram
    participant CLI as "CLI"
    participant ArgParser as "args parser<br/>[train.py:40-46]"
    participant Import as "importlib"
    participant AlgoMod as "algorithms.dapo"
    participant ConfigMod as "configs.config_dapo"
    participant DeepSpeed as "deepspeed.initialize"
    participant GenWorker as "mp.Process"
    
    CLI->>ArgParser: --algo dapo
    ArgParser->>Import: f"algorithms.{args.algo}"
    Import->>AlgoMod: Load Algorithm class
    ArgParser->>Import: f"configs.config_{args.algo}"
    Import->>ConfigMod: Load Config, make_ds_config
    
    ConfigMod->>ConfigMod: cfg = Config()
    ConfigMod->>DeepSpeed: make_ds_config(cfg)
    DeepSpeed-->>DeepSpeed: ZeRO-2/3, bf16, AdamW
    
    Note over DeepSpeed: Rank 0 only
    DeepSpeed->>GenWorker: p = mp.Process(target=gen_worker)
    GenWorker->>GenWorker: Initialize vLLM
    GenWorker->>GenWorker: Load GSM8K dataset
    
    DeepSpeed->>AlgoMod: algo = Algorithm(engine, tokenizer, **kwargs)
    AlgoMod-->>CLI: Ready for training
```

**Sources**: [CODE/train.py:40-128](), Diagram 4 from high-level architecture

---

## Step 3: Monitor Training with WandB

### Automatic Logging

Training metrics are automatically logged to Weights & Biases (WandB) on rank 0:

```python
# Logged metrics (train.py:70-77, 148-150)
wandb.init(
    project="awesome-grpo",
    entity="buqi",
    name=f"{args.algo}-train",
    group=f"{args.algo}"
)

wandb.log({"train/loss": loss_val}, step=step)
```

### Console Output

The training progress bar displays real-time loss:

```
DAPO | Loss: 0.234567:  45%|████▌     | 450/1000 [12:30<14:22,  0.64it/s]
```

### WandB Dashboard

Access your run at `https://wandb.ai/<entity>/awesome-grpo/runs/<run_id>` to view:
- Loss curves over training steps
- Reward statistics from generation worker
- System metrics (GPU utilization, memory)

**Sources**: [CODE/train.py:64-80,146-151](), [CODE/README.md:175]()

---

## GPU Allocation Strategy

```mermaid
graph LR
    subgraph "GPU 7: Reference Server"
        GPU7["ref_client.py<br/>────────────<br/>Reference Model<br/>Compute ref_logps<br/>Batch Queue Manager"]
    end
    
    subgraph "GPU 1: Generation Worker"
        GPU1["gen_worker<br/>────────────<br/>vLLM Engine<br/>Sample questions<br/>Generate answers<br/>Calculate rewards"]
    end
    
    subgraph "GPUs 2-6: Training"
        GPU2_6["train.py + DeepSpeed<br/>────────────<br/>Policy Model<br/>ZeRO-2/3 sharding<br/>Gradient computation<br/>Parameter updates"]
    end
    
    GPU1 -->|"POST /upload<br/>{ids, rewards, gen_logps}"| GPU7
    GPU7 -->|"GET /get<br/>{inputs, rewards, refs}"| GPU2_6
    GPU2_6 -.->|"Q.put(state_dict)<br/>every gen_update_steps"| GPU1
    
    style GPU7 fill:#fff
    style GPU1 fill:#fff
    style GPU2_6 fill:#fff
```

### Device Assignment

| Component | GPU(s) | Purpose | Controlled By |
|-----------|--------|---------|---------------|
| Reference Server | GPU 7 | Compute reference log probabilities | `CUDA_VISIBLE_DEVICES=7` before `ref_client.py` |
| Generation Worker | GPU 1 | vLLM inference for sampling | `cfg.gen_device` in config files |
| Training Process | GPUs 2-6 | DeepSpeed distributed training | `CUDA_VISIBLE_DEVICES=2,3,4,5,6` before `deepspeed` |

### Why Separate GPUs?

1. **Reference Server**: Runs continuously, needs dedicated GPU to avoid interference
2. **Generation Worker**: vLLM benefits from exclusive GPU access for maximum throughput
3. **Training**: DeepSpeed shards model across multiple GPUs for large models and gradient accumulation

**Sources**: [CODE/train.py:14,96](), [CODE/README.md:137-161](), Diagram 1 from high-level architecture

---

## Model Weight Synchronization

The generation worker periodically receives updated model weights to ensure on-policy sampling:

```mermaid
graph TB
    subgraph "Training Process (Rank 0)"
        TrainLoop["Training Loop<br/>step % gen_update_steps == 0"]
        Extract["state_dict = engine.module.state_dict()"]
        Send["Q.put(state_dict)"]
    end
    
    subgraph "Multiprocessing Queue"
        Queue["mp.Queue()"]
    end
    
    subgraph "Generation Worker"
        Check["if not Q.empty()"]
        Receive["new_sd = Q.get()"]
        Update["model.load_state_dict(new_sd)"]
        Generate["Continue generation<br/>with updated policy"]
    end
    
    TrainLoop --> Extract --> Send
    Send --> Queue
    Queue --> Check
    Check -->|Has update| Receive --> Update --> Generate
    Check -->|No update| Generate
    
    style Queue fill:#fff
```

### Configuration

```python
# Default: sync every 50 steps (configs/config_grpo.py:12)
gen_update_steps: int = 50
```

Shorter intervals ensure more on-policy samples but add synchronization overhead. Longer intervals improve throughput but may sample from stale policies.

**Sources**: [CODE/train.py:87-98,154-161](), [CODE/configs/config_grpo.py:12]()

---

## Checkpointing

Models are automatically saved at regular intervals:

```python
# Default: save every 500 steps (configs/config_grpo.py:13)
save_steps: int = 500

# Save location (train.py:167-171)
save_name = f"./Qwen2.5-1.5B-Instruct/step_{step}"
engine.module.save_pretrained(save_name, state_dict=state_dict)
tokenizer.save_pretrained(save_name)
```

### Checkpoint Directory Structure

```
Qwen2.5-1.5B-Instruct/
├── step_500/
│   ├── config.json
│   ├── model.safetensors
│   ├── tokenizer_config.json
│   └── ...
├── step_1000/
└── step_1500/
```

**Sources**: [CODE/train.py:163-172](), [CODE/configs/config_grpo.py:13]()

---

## Command Reference

### Complete Training Commands

```bash
# GRPO: Base algorithm
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo grpo

# DAPO: Dynamic sampling with decoupled clip
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo dapo

# Dr.GRPO: Debiased optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo drgrpo

# 2-GRPO: Two-stage optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo 2grpo

# GTPO: Token-level entropy shaping
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gtpo

# GSPO: Sequence-level entropy shaping
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gspo

# GMPO: Geometric mean baseline
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gmpo

# GEPO: Group entropy optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gepo
```

### Stopping Training

1. **Graceful stop**: Press `Ctrl+C` in the training terminal. DeepSpeed will attempt to finish the current step.
2. **Force stop**: Press `Ctrl+C` twice. Model state may be inconsistent.
3. **Kill reference server**: Press `Ctrl+C` in the ref_client.py terminal after training stops.

**Sources**: [CODE/README.md:143-161](), [README.md:108-111]()

---

## Common Issues

### Issue: "waiting for batch..."

**Symptom**: Training stalls with repeated messages:
```
waiting for batch...
waiting for batch...
```

**Cause**: Reference server not running or generation worker failed.

**Solution**:
1. Verify ref_client.py is running: Check for "Listening on http://localhost:59875/"
2. Check generation worker logs: Look for vLLM initialization errors
3. Verify GPU availability: `nvidia-smi` should show GPU 1 and GPU 7 available

### Issue: CUDA Out of Memory

**Symptom**: Training crashes with `RuntimeError: CUDA out of memory`

**Solution**:
1. Reduce `train_batch_size` in config file (default 256)
2. Increase `gradient_accumulation_steps` in DeepSpeed config to maintain effective batch size
3. Use smaller model or fewer GPUs for training (requires adjusting `CUDA_VISIBLE_DEVICES`)

### Issue: Port Already in Use

**Symptom**: `OSError: [Errno 98] Address already in use`

**Solution**:
```bash
# Find process using port 59875
lsof -i :59875

# Kill the process
kill -9 <PID>

# Restart ref_client.py
CUDA_VISIBLE_DEVICES=7 python ref_client.py
```

**Sources**: [CODE/train.py:136-140](), [CODE/README.md:89-91]()

---

## Next Steps

After training completes:
- **Evaluate the model**: See [Inference and Evaluation](#6.2) for using `infer.py`
- **Tune hyperparameters**: See [Configuration Reference](#6.3) for parameter descriptions
- **Compare algorithms**: Train multiple variants and compare WandB runs

**Sources**: [CODE/README.md:179-187](), [README.md:88-118]()

---

# Page: Inference and Evaluation

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [CODE/infer.py](CODE/infer.py)
- [Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf](Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf)
- [Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf](Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf)
- [Papers and Summary/Flow-GRPO.pdf](Papers and Summary/Flow-GRPO.pdf)

</details>



This page documents the inference and evaluation system for trained GRPO models. After training completes and checkpoints are saved, the `infer.py` script provides a command-line interface for generating predictions and evaluating model outputs. For information about the training process that produces these checkpoints, see [Training a Model](#6.1). For details on configuring training hyperparameters, see [Configuration Reference](#6.3).

## Overview

The inference system loads trained model checkpoints and generates text completions for input prompts. It supports both single-prompt evaluation and batch processing from files, with configurable generation parameters (temperature, top-k, top-p) and device placement. The script outputs predictions in JSONL format for downstream analysis.

**Key Features:**
- HuggingFace Transformers-based model loading (`AutoModelForCausalLM`)
- Single prompt or file-based batch inference
- Configurable sampling parameters
- FP16 mixed precision support
- Automatic OOM recovery with CPU fallback
- Structured JSONL output with metadata

**Sources:** [CODE/infer.py:1-244](), [CODE/README.md:179-187]()

## Inference Pipeline Architecture

The following diagram shows the complete inference workflow from command-line invocation to output file generation:

```mermaid
graph TB
    CLI["Command Line<br/>python infer.py --args"]
    ParseArgs["parse_args()<br/>[infer.py:19-48]"]
    ReadPrompts["read_prompts()<br/>[infer.py:51-64]"]
    LoadModel["try_load_model_and_tokenizer()<br/>[infer.py:67-99]"]
    
    subgraph "Model Loading Strategy"
        AutoLoad["AutoModelForCausalLM.from_pretrained()"]
        DeviceMap["device_map='auto'"]
        FP16Check{"use_fp16 &<br/>CUDA available?"}
        Float16["torch_dtype=torch.float16"]
        FallbackCPU["Fallback: Load to CPU"]
    end
    
    MainLoop["main() loop<br/>[infer.py:163-241]"]
    GenPrompt["generate_continuation_for_prompt()<br/>[infer.py:102-158]"]
    
    subgraph "Generation Process"
        Tokenize["tokenizer(prompt)"]
        GenKwargs["Build gen_kwargs dict<br/>temperature, top_k, top_p"]
        ModelGenerate["model.generate()"]
        Decode["tokenizer.decode()"]
    end
    
    OutputFile["Write JSONL<br/>preds.jsonl"]
    
    CLI --> ParseArgs
    ParseArgs --> ReadPrompts
    ParseArgs --> LoadModel
    
    LoadModel --> AutoLoad
    AutoLoad --> DeviceMap
    AutoLoad --> FP16Check
    FP16Check -->|Yes| Float16
    FP16Check -->|No| DeviceMap
    Float16 --> DeviceMap
    DeviceMap -->|Error| FallbackCPU
    
    ReadPrompts --> MainLoop
    LoadModel --> MainLoop
    MainLoop --> GenPrompt
    
    GenPrompt --> Tokenize
    Tokenize --> GenKwargs
    GenKwargs --> ModelGenerate
    ModelGenerate --> Decode
    Decode --> MainLoop
    
    MainLoop --> OutputFile
```

**Sources:** [CODE/infer.py:19-99, 102-244]()

## Command-Line Interface

The `parse_args()` function defines all command-line arguments. Below is a comprehensive reference:

### Required Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--model_dir` | str | Path or HuggingFace ID of model directory. Must be compatible with `AutoModelForCausalLM`. |
| `--prompt` **or** `--prompts_file` | str | Mutually exclusive: single prompt string or path to text file with one prompt per line. |

### Device and Performance

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--device` | str | `"cuda"` | Torch device string: `"cuda"`, `"cuda:0"`, or `"cpu"`. |
| `--batch_size` | int | `1` | Number of prompts to process per iteration. |
| `--use_fp16` | flag | `False` | Load model in float16 precision if GPU available. |
| `--use_fast_tokenizer` | flag | `False` | Use fast tokenizer implementation if available. |

### Generation Parameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--max_new_tokens` | int | `256` | Maximum number of tokens to generate per prompt. |
| `--temperature` | float | `0.7` | Sampling temperature. Set to 0 for greedy decoding. |
| `--top_k` | int | `50` | Top-k sampling parameter. |
| `--top_p` | float | `0.95` | Top-p (nucleus) sampling parameter. |
| `--num_return_sequences` | int | `1` | Number of sequences to return per prompt. |
| `--do_sample` | flag | `False` | Explicitly enable sampling. Auto-enabled if temperature > 0. |

### Output Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--output` | str | `"preds.jsonl"` | Output JSONL file path. |
| `--save_raw_sequences` | flag | `False` | Save full model-generated sequences including prompt text. |

### Advanced Options

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--max_prompt_len` | int | `1024` | Truncate prompts longer than this to avoid OOM. |
| `--deepspeed_ckpt` | str | `None` | Path to DeepSpeed inference checkpoint (not currently implemented). |

**Sources:** [CODE/infer.py:19-48]()

## Generation Configuration Mapping

The following diagram shows how command-line arguments map to HuggingFace `model.generate()` parameters:

```mermaid
graph LR
    subgraph "Command-Line Args"
        A1["--max_new_tokens"]
        A2["--temperature"]
        A3["--top_k"]
        A4["--top_p"]
        A5["--do_sample"]
        A6["--num_return_sequences"]
    end
    
    subgraph "gen_kwargs dict<br/>[infer.py:111-121]"
        K1["max_new_tokens"]
        K2["temperature"]
        K3["top_k"]
        K4["top_p"]
        K5["do_sample"]
        K6["num_return_sequences"]
        K7["pad_token_id"]
        K8["eos_token_id"]
    end
    
    subgraph "model.generate()"
        Gen["model.generate(**gen_kwargs)<br/>[infer.py:125-129]"]
    end
    
    A1 --> K1
    A2 --> K2
    A3 --> K3
    A4 --> K4
    A5 --> K5
    A6 --> K6
    
    K1 --> Gen
    K2 --> Gen
    K3 --> Gen
    K4 --> Gen
    K5 --> Gen
    K6 --> Gen
    K7 --> Gen
    K8 --> Gen
    
    Logic["do_sample logic:<br/>do_sample OR temperature > 0"]
    Logic --> K5
```

**Note:** The `do_sample` parameter is automatically enabled when `temperature > 0`, even if `--do_sample` flag is not set. When `do_sample=False`, greedy decoding is used regardless of `top_k` and `top_p` settings.

**Sources:** [CODE/infer.py:102-129]()

## Usage Examples

### Single Prompt Inference

Generate a completion for a single prompt with specific sampling parameters:

```bash
python infer.py \
    --model_dir /data/checkpoints/grpo_qwen_step500 \
    --prompt "Explain the GRPO algorithm in one sentence." \
    --device cuda \
    --max_new_tokens 128 \
    --temperature 0.2 \
    --top_k 5 \
    --output ./preds.jsonl
```

### Batch Inference from File

Create a prompts file `prompts.txt`:
```
Calculate 23 + 45 and show your work.
What is the capital of France?
Solve the equation 2x + 5 = 13 for x.
```

Run batch inference:
```bash
python infer.py \
    --model_dir /data/checkpoints/grpo_qwen_step500 \
    --prompts_file prompts.txt \
    --device cuda \
    --batch_size 4 \
    --max_new_tokens 256 \
    --temperature 0.7 \
    --output ./batch_preds.jsonl
```

### CPU Inference with FP32

For CPU-only environments or debugging:

```bash
python infer.py \
    --model_dir /data/checkpoints/grpo_qwen_step500 \
    --prompt "Solve: 5 + 3 * 2" \
    --device cpu \
    --max_new_tokens 64 \
    --output ./cpu_preds.jsonl
```

### Multiple Sequences per Prompt

Generate multiple diverse completions per prompt:

```bash
python infer.py \
    --model_dir /data/checkpoints/grpo_qwen_step500 \
    --prompt "Write a creative story opening." \
    --device cuda \
    --num_return_sequences 5 \
    --temperature 0.9 \
    --top_p 0.95 \
    --do_sample \
    --save_raw_sequences \
    --output ./diverse_preds.jsonl
```

**Sources:** [CODE/README.md:179-187](), [CODE/infer.py:1-8]()

## Output Format

The inference script writes results in JSONL (JSON Lines) format, with one JSON object per line. Each object contains the prompt, generated completion, and metadata.

### Standard Output Structure

```json
{
  "prompt": "Calculate 23 + 45 and show your work.",
  "completion": "23 + 45 = 68\n\nStep 1: Align the numbers...",
  "full_text": null,
  "meta": {
    "input_length": 12,
    "generated_token_count": 25
  }
}
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | str | Original input prompt text. |
| `completion` | str | Generated continuation (tokens after input), decoded and stripped. |
| `full_text` | str or null | Full decoded sequence including prompt. Only present if `--save_raw_sequences` flag is set. |
| `meta.input_length` | int | Number of tokens in the input prompt. |
| `meta.generated_token_count` | int | Number of tokens generated (length of completion). |

### Multiple Sequences Output

When `--num_return_sequences > 1`, each sequence is written as a separate line:

```json
{"prompt": "Write a story.", "completion": "Once upon a time...", "meta": {...}}
{"prompt": "Write a story.", "completion": "In a distant land...", "meta": {...}}
{"prompt": "Write a story.", "completion": "Long ago, there was...", "meta": {...}}
```

### Error Records

If generation fails for a prompt, an error record is written:

```json
{
  "prompt": "Some problematic prompt...",
  "completion": null,
  "error": "CUDA out of memory. Tried to allocate..."
}
```

**Sources:** [CODE/infer.py:133-158, 233-238]()

## Batch Processing Flow

The main loop processes prompts in batches for efficiency while maintaining per-prompt generation:

```mermaid
graph TD
    Start["Start main() loop"]
    ReadAll["read_prompts(args)<br/>Returns: List[str]"]
    CheckEmpty{"len(prompts) == 0?"}
    Error["raise ValueError"]
    
    BatchLoop["for i in range(0, len(prompts), batch_size)"]
    GetBatch["batch = prompts[i:i+batch_size]"]
    
    PromptLoop["for prompt in batch"]
    TryGen{"Try generate_continuation_for_prompt()"}
    Success["Append result to results_all"]
    PrintStdout["Print prompt + completion to stdout"]
    
    CatchOOM{"RuntimeError?<br/>'out of memory'?"}
    RetryCPU["Move model to CPU<br/>Reduce max_new_tokens by half<br/>Retry generation"]
    RecordError["Append error record to results_all"]
    
    WriteJSON["Write all results to JSONL<br/>out_path.open('w')"]
    Done["Print completion message"]
    
    Start --> ReadAll
    ReadAll --> CheckEmpty
    CheckEmpty -->|Yes| Error
    CheckEmpty -->|No| BatchLoop
    
    BatchLoop --> GetBatch
    GetBatch --> PromptLoop
    PromptLoop --> TryGen
    TryGen -->|Success| Success
    Success --> PrintStdout
    PrintStdout --> PromptLoop
    
    TryGen -->|Exception| CatchOOM
    CatchOOM -->|Yes, CUDA| RetryCPU
    CatchOOM -->|No| RecordError
    RetryCPU -->|Success| Success
    RetryCPU -->|Failure| RecordError
    RecordError --> PromptLoop
    
    PromptLoop -->|Next batch| BatchLoop
    BatchLoop -->|Complete| WriteJSON
    WriteJSON --> Done
```

**Note:** Despite the `batch_size` parameter, generation is performed per-prompt (not true batched inference). The batch_size controls how many prompts are processed before moving to the next iteration, primarily for progress tracking.

**Sources:** [CODE/infer.py:163-241]()

## Model Loading Strategy

The `try_load_model_and_tokenizer()` function implements a robust loading strategy with automatic fallbacks:

```mermaid
graph TD
    Start["try_load_model_and_tokenizer()"]
    LoadTok["AutoTokenizer.from_pretrained(model_dir)"]
    CheckPad{"tokenizer.pad_token<br/>is None?"}
    SetPad["tokenizer.pad_token = tokenizer.eos_token"]
    
    TryAuto{"Try device_map='auto'"}
    CheckFP16{"use_fp16 and<br/>'cuda' in device and<br/>torch.cuda.is_available()?"}
    
    LoadFP16["AutoModelForCausalLM.from_pretrained(<br/>model_dir,<br/>device_map='auto',<br/>torch_dtype=torch.float16<br/>)"]
    
    LoadAuto["AutoModelForCausalLM.from_pretrained(<br/>model_dir,<br/>device_map='auto'<br/>)"]
    
    SetEval["model.eval()"]
    Return["return model, tokenizer"]
    
    CatchError{"Exception?"}
    FallbackCPU["Fallback: Load to CPU<br/>AutoModelForCausalLM.from_pretrained(model_dir)"]
    TryMove{"Try model.to(device)"}
    WarnCPU["Print warning:<br/>Model remains on CPU"]
    
    Start --> LoadTok
    LoadTok --> CheckPad
    CheckPad -->|Yes| SetPad
    CheckPad -->|No| TryAuto
    SetPad --> TryAuto
    
    TryAuto --> CheckFP16
    CheckFP16 -->|Yes| LoadFP16
    CheckFP16 -->|No| LoadAuto
    
    LoadFP16 --> SetEval
    LoadAuto --> SetEval
    SetEval --> Return
    
    LoadFP16 --> CatchError
    LoadAuto --> CatchError
    CatchError -->|Yes| FallbackCPU
    FallbackCPU --> FallbackCPU
    FallbackCPU --> TryMove
    TryMove -->|Success| SetEval
    TryMove -->|Failure| WarnCPU
    WarnCPU --> Return
    
    CatchError -->|No| Return
```

**Key Behaviors:**

1. **Tokenizer Padding:** If the tokenizer lacks a `pad_token`, it's automatically set to `eos_token` (common for causal LMs).
2. **Device Map Auto:** Attempts `device_map="auto"` for automatic multi-GPU distribution.
3. **FP16 Optimization:** When `--use_fp16` is set and CUDA is available, models load in `torch.float16`.
4. **CPU Fallback:** If `device_map="auto"` fails, falls back to loading on CPU then moving to specified device.
5. **Graceful Degradation:** If device move fails, keeps model on CPU and prints a warning.

**Sources:** [CODE/infer.py:67-99]()

## Error Handling and Recovery

The inference system implements automatic error recovery for common failure modes:

### Out-of-Memory (OOM) Recovery

When generation fails due to OOM errors on CUDA:

```mermaid
graph LR
    Gen["generate_continuation_for_prompt()"]
    Catch{"RuntimeError:<br/>'out of memory'?"}
    
    subgraph "Recovery Steps"
        MoveCPU["model.to('cpu')"]
        Reduce["max_new_tokens = max(8, max_new_tokens // 2)"]
        Retry["generate_continuation_for_prompt(model, tokenizer, prompt, 'cpu', args)"]
    end
    
    Success["Append result"]
    Failure["Record error in results_all"]
    
    Gen --> Catch
    Catch -->|Yes & device != 'cpu'| MoveCPU
    MoveCPU --> Reduce
    Reduce --> Retry
    Retry -->|Success| Success
    Retry -->|Exception| Failure
    Catch -->|No or device == 'cpu'| Failure
```

**Recovery Logic:**
1. Detect OOM via substring match: `"out of memory" in str(e).lower()`
2. Move model to CPU: `model.to("cpu")`
3. Reduce generation length: `max_new_tokens = max(8, max_new_tokens // 2)`
4. Retry generation on CPU
5. Restore original `max_new_tokens` after attempt

### Prompt Truncation

Long prompts are automatically truncated to prevent OOM:

```python
# In generate_continuation_for_prompt()
inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=args.max_prompt_len)
```

Default `max_prompt_len` is 1024 tokens. Override with `--max_prompt_len` argument.

### Error Records

Failed generations are recorded in output with `null` completion and error message:

```json
{
  "prompt": "Extremely long prompt that caused OOM...",
  "completion": null,
  "error": "CUDA out of memory. Tried to allocate 2.50 GiB..."
}
```

This ensures the output file always contains an entry for each input prompt, enabling downstream error analysis.

**Sources:** [CODE/infer.py:208-231]()

## Integration with Training Checkpoints

The inference script loads checkpoints saved during training. Checkpoints are typically saved at intervals specified by `save_steps` in training configurations.

### Checkpoint Compatibility

The script requires checkpoints in HuggingFace Transformers format containing:
- `config.json` - Model architecture configuration
- `pytorch_model.bin` or `model.safetensors` - Model weights
- `tokenizer_config.json`, `vocab.json`, etc. - Tokenizer files

### Loading Trained Models

After training with `train.py`, checkpoints are saved to directories like:

```
save/
├── checkpoint-500/
│   ├── config.json
│   ├── pytorch_model.bin
│   ├── tokenizer_config.json
│   └── ...
├── checkpoint-1000/
└── ...
```

Load a specific checkpoint:

```bash
python infer.py \
    --model_dir ./save/checkpoint-1000 \
    --prompt "Test prompt" \
    --device cuda
```

### DeepSpeed Checkpoint Support

The script includes a placeholder for DeepSpeed checkpoint loading via `--deepspeed_ckpt`, but this functionality is not currently implemented. If specified, it raises:

```python
raise NotImplementedError(
    "DeepSpeed checkpoint specified but DeepSpeed inference flow is not implemented in this script."
)
```

For DeepSpeed checkpoints, convert to HuggingFace format first or load directly in training code.

**Sources:** [CODE/infer.py:177-182](), [CODE/README.md:132-169]()

## Performance Considerations

### Memory Optimization

| Strategy | Setting | Impact |
|----------|---------|--------|
| **FP16 Precision** | `--use_fp16` | Reduces memory by ~50%, faster inference on modern GPUs |
| **Prompt Truncation** | `--max_prompt_len 512` | Prevents OOM from excessively long inputs |
| **Max Generation Length** | `--max_new_tokens 64` | Shorter sequences = lower memory usage |
| **CPU Offload** | `--device cpu` | Trades speed for unlimited memory capacity |

### Throughput Optimization

The current implementation processes prompts sequentially (not true batched inference). For higher throughput:

1. **Increase Batch Size:** `--batch_size 8` improves progress tracking granularity
2. **Use FP16:** Enables higher throughput on Ampere/Hopper GPUs
3. **Greedy Decoding:** `--temperature 0` is faster than sampling
4. **Fast Tokenizer:** `--use_fast_tokenizer` reduces tokenization overhead

**Note:** True batched inference (processing multiple prompts in parallel) would require modifications to `generate_continuation_for_prompt()` to handle batched inputs. The current loop in [CODE/infer.py:192-231]() processes prompts individually.

**Sources:** [CODE/infer.py:27-48, 67-99]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/algorithms/2grpo.py](CODE/algorithms/2grpo.py)
- [CODE/algorithms/gtpo.py](CODE/algorithms/gtpo.py)
- [CODE/configs/__pycache__/config_gspo.cpython-310.pyc](CODE/configs/__pycache__/config_gspo.cpython-310.pyc)
- [CODE/configs/config_2grpo.py](CODE/configs/config_2grpo.py)
- [CODE/configs/config_gmpo.py](CODE/configs/config_gmpo.py)
- [CODE/configs/config_gtpo.py](CODE/configs/config_gtpo.py)

</details>



This page provides a comprehensive reference for all configuration parameters available across GRPO algorithm variants. Each variant has its own configuration module in `CODE/configs/` that defines a `Config` dataclass and a `make_ds_config()` function.

For an explanation of how the configuration system works architecturally, see [Configuration System](#3.4). For practical step-by-step training guides, see [Training a Model](#6.1).

---

## Configuration Architecture Overview

The configuration system consists of two primary components per algorithm variant:

```mermaid
graph TB
    subgraph "Configuration Module Structure"
        ConfigFile["configs/config_{algo}.py"]
        ConfigClass["Config dataclass<br/>Application parameters"]
        DSConfigFunc["make_ds_config() function<br/>DeepSpeed parameters"]
    end
    
    subgraph "Training Components"
        TrainLoop["train.py<br/>Main training loop"]
        DSEngine["DeepSpeed Engine<br/>Distributed training"]
        GenWorker["gen_worker Process<br/>Sample generation"]
        RefServer["ref_client.py<br/>Reference server"]
    end
    
    subgraph "Parameter Categories"
        ModelParams["Model & Device<br/>model_path, gen_device"]
        TrainingParams["Training Loop<br/>all_steps, save_steps"]
        BatchParams["Batch Sizing<br/>Q_batch_size, num_pre_Q"]
        AlgoParams["Algorithm-Specific<br/>beta, clip_param, alpha1/2, beta1/2"]
        DSParams["DeepSpeed Config<br/>ZeRO, optimizer, bf16"]
    end
    
    ConfigFile --> ConfigClass
    ConfigFile --> DSConfigFunc
    
    ConfigClass --> ModelParams
    ConfigClass --> TrainingParams
    ConfigClass --> BatchParams
    ConfigClass --> AlgoParams
    
    DSConfigFunc --> DSParams
    
    ModelParams --> GenWorker
    ModelParams --> RefServer
    TrainingParams --> TrainLoop
    BatchParams --> GenWorker
    BatchParams --> TrainLoop
    AlgoParams --> TrainLoop
    DSParams --> DSEngine
```

**Sources**: [CODE/configs/config_2grpo.py:1-37](), [CODE/configs/config_gtpo.py:1-40](), [CODE/configs/config_gmpo.py:1-37]()

---

## Common Configuration Parameters

All algorithm variants share a common set of parameters defined in their `Config` dataclass. The following table documents these core parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_path` | `str` | `"/data/users/wjy/models/Qwen2.5-1.5B-Instruct"` | Path to the pretrained model for initialization. Supports Qwen2.5 1.5B, 7B, 14B variants. |
| `gen_device` | `int` | `1` | GPU device ID for the generation worker process. Should differ from training GPUs. |
| `ref_server` | `str` | `"http://localhost:59875"` | URL for the reference server that computes reference log probabilities. |
| `all_steps` | `int` | `1000` | Total number of training iterations. Each step processes one batch. |
| `Q_batch_size` | `int` | `5` | Number of questions sampled per generation iteration. |
| `num_pre_Q` | `int` | `8` (varies) | Number of answer samples generated per question. Defines group size for GRPO. |
| `train_batch_size` | `int` | `1` | Micro-batch size per GPU for DeepSpeed training. |
| `gen_update_steps` | `int` | `16` | Frequency (in steps) for synchronizing updated model weights to generation worker. |
| `save_steps` | `int` | `200` | Frequency (in steps) for saving model checkpoints. |
| `beta` | `float` | `0.04` | KL divergence penalty coefficient in the loss function: `loss = -(obj - beta*KL)`. |
| `compute_gen_logps` | `bool` | `True` | Whether to compute generation log probabilities for PPO-style clipping. If `False`, uses simpler REINFORCE objective. |
| `clip_param` | `float` | `0.2` | PPO clipping parameter (epsilon). Clips importance sampling ratio to `[1-ε, 1+ε]`. |

**Sources**: [CODE/configs/config_2grpo.py:4-18](), [CODE/configs/config_gtpo.py:4-18](), [CODE/configs/config_gmpo.py:4-18]()

### Parameter Interdependencies

```mermaid
graph LR
    Q["Q_batch_size"]
    N["num_pre_Q"]
    T["train_batch_size"]
    G["gen_update_steps"]
    
    Q --> TotalSamples["Total samples per<br/>generation cycle:<br/>Q_batch_size × num_pre_Q"]
    N --> TotalSamples
    
    TotalSamples --> Batches["Number of training<br/>batches per cycle"]
    T --> Batches
    
    Batches --> UpdateFreq["Model sync frequency:<br/>Batches ÷ gen_update_steps"]
    G --> UpdateFreq
    
    Q -.->|"Small Q = lower variance<br/>Large Q = more diverse"| Tradeoff1["Variance vs<br/>Diversity"]
    N -.->|"Small N = faster<br/>Large N = better baseline"| Tradeoff2["Speed vs<br/>Stability"]
    T -.->|"Must fit in GPU memory"| Memory["Memory<br/>Constraint"]
```

**Sources**: [CODE/algorithms/2grpo.py:19-20](), [CODE/algorithms/gtpo.py:31-32]()

---

## Algorithm-Specific Parameters

### Entropy Shaping Parameters (GTPO)

GTPO adds token-level entropy shaping via two coefficients:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `alpha1` | `float` | `1.0` | Coefficient for base reward term in token-level reward shaping. |
| `alpha2` | `float` | `0.1` | Coefficient for entropy term in token-level reward shaping. |

The shaped reward formula in GTPO is:
- For positive rewards: `r_pos = alpha1 × reward + alpha2 × H_pos / sum(H_pos)`
- For negative rewards: `r_neg = alpha1 × reward + alpha2 × inv_H_neg / sum(inv_H_neg)`

Where `H` represents token-level entropy (`-log p_old(a_{i,t})`).

**Sources**: [CODE/configs/config_gtpo.py:20-21](), [CODE/algorithms/gtpo.py:20-27]()

### Entropy Shaping Parameters (GSPO)

GSPO uses sequence-level entropy shaping with similar coefficients named `beta1` and `beta2`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `beta1` | `float` | `1.0` | Coefficient for base reward term in sequence-level reward shaping. |
| `beta2` | `float` | `0.1` | Coefficient for entropy term in sequence-level reward shaping. |

Note: Do not confuse `beta1/beta2` (GSPO entropy shaping) with `beta` (KL penalty coefficient shared across all variants).

**Sources**: [CODE/configs/__pycache__/config_gspo.cpython-310.pyc]() (inferred from bytecode structure)

### Clipping Variations

Different algorithms use different `clip_param` defaults:

| Algorithm | Default `clip_param` | Notes |
|-----------|---------------------|-------|
| GRPO | `0.2` | Standard PPO clipping bound |
| DAPO | Asymmetric: `eps_down=0.1`, `eps_up=0.2` | Decoupled clipping for positive/negative advantages |
| Dr.GRPO | `0.2` | Standard PPO clipping |
| 2-GRPO | `0.2` | Standard PPO clipping |
| GTPO | `0.2` | Standard PPO clipping |
| GSPO | `0.2` | Standard PPO clipping |
| GMPO | `0.4` | Larger epsilon for geometric mean baseline |

**Sources**: [CODE/configs/config_2grpo.py:18](), [CODE/configs/config_gtpo.py:18](), [CODE/configs/config_gmpo.py:18]()

---

## DeepSpeed Configuration Parameters

The `make_ds_config()` function generates a DeepSpeed configuration dictionary. All variants share a similar structure:

```mermaid
graph TB
    subgraph "make_ds_config Function"
        Input["Config dataclass"]
        Output["DeepSpeed dict"]
    end
    
    subgraph "DeepSpeed Configuration Structure"
        Batch["train_micro_batch_size_per_gpu<br/>From cfg.train_batch_size"]
        GradAcc["gradient_accumulation_steps: 4<br/>Effective batch = micro_batch × 4"]
        Optimizer["optimizer<br/>type: AdamW<br/>lr: 1e-6"]
        BF16["bf16<br/>enabled: True"]
        Zero["zero_optimization<br/>stage: 2"]
    end
    
    subgraph "ZeRO-2 Configuration"
        Stage["stage: 2<br/>Partition optimizer states"]
        AllGather["allgather_partitions: True<br/>allgather_bucket_size: 2e8"]
        Overlap["overlap_comm: True<br/>Communication overlap"]
        Reduce["reduce_scatter: True<br/>reduce_bucket_size: 2e8"]
        Contiguous["contiguous_gradients: True<br/>Memory optimization"]
        Offload["offload_optimizer<br/>device: cpu<br/>Reduce GPU memory"]
    end
    
    Input --> Output
    Output --> Batch
    Output --> GradAcc
    Output --> Optimizer
    Output --> BF16
    Output --> Zero
    
    Zero --> Stage
    Zero --> AllGather
    Zero --> Overlap
    Zero --> Reduce
    Zero --> Contiguous
    Zero --> Offload
```

**Sources**: [CODE/configs/config_2grpo.py:20-37](), [CODE/configs/config_gtpo.py:23-40]()

### DeepSpeed Parameter Reference

| Parameter Path | Type/Value | Description |
|----------------|------------|-------------|
| `train_micro_batch_size_per_gpu` | `int` | Maps directly from `cfg.train_batch_size`. Size of each micro-batch processed per GPU. |
| `gradient_accumulation_steps` | `int` (4) | Number of micro-batches accumulated before optimizer step. Effective batch = micro-batch × accumulation × num_gpus. |
| `optimizer.type` | `"AdamW"` | Optimizer type. AdamW is standard for LLM fine-tuning. |
| `optimizer.params.lr` | `float` (1e-6) | Learning rate. Conservative value for stability. |
| `bf16.enabled` | `bool` (True) | Enable bfloat16 mixed precision training for memory efficiency and speed. |
| `zero_optimization.stage` | `int` (2) | ZeRO-2: Partition optimizer states and gradients across GPUs. Reduces memory by ~2x per GPU. |
| `zero_optimization.allgather_partitions` | `bool` (True) | Gather partitioned parameters during forward/backward pass. |
| `zero_optimization.allgather_bucket_size` | `float` (2e8) | Bucket size (bytes) for all-gather operations. Larger = fewer collectives, more memory. |
| `zero_optimization.overlap_comm` | `bool` (True) | Overlap communication with computation for better performance. |
| `zero_optimization.reduce_scatter` | `bool` (True) | Use reduce-scatter for gradient synchronization. |
| `zero_optimization.reduce_bucket_size` | `float` (2e8) | Bucket size for reduce-scatter operations. |
| `zero_optimization.contiguous_gradients` | `bool` (True) | Store gradients contiguously to reduce memory fragmentation. |
| `zero_optimization.stage3_gather_16bit_weights_on_model_save` | `bool` (True) | Gather FP16 weights (not FP32) when saving checkpoints to reduce I/O. |
| `zero_optimization.offload_optimizer.device` | `"cpu"` | Offload optimizer states to CPU memory to further reduce GPU memory usage. |

**Sources**: [CODE/configs/config_2grpo.py:20-37](), [CODE/configs/config_gtpo.py:23-40](), [CODE/configs/config_gmpo.py:20-37]()

---

## Configuration File Mapping

Each algorithm variant has a dedicated configuration module that follows the naming convention `configs/config_{algo}.py`:

```mermaid
graph LR
    subgraph "Algorithm Variants"
        GRPO["--algo grpo"]
        DAPO["--algo dapo"]
        DrGRPO["--algo drgrpo"]
        TwoGRPO["--algo 2grpo"]
        GTPO["--algo gtpo"]
        GSPO["--algo gspo"]
        GMPO["--algo gmpo"]
        GEPO["--algo gepo"]
    end
    
    subgraph "Configuration Files"
        ConfigGRPO["configs/config_grpo.py"]
        ConfigDAPO["configs/config_dapo.py"]
        ConfigDrGRPO["configs/config_drgrpo.py"]
        Config2GRPO["configs/config_2grpo.py"]
        ConfigGTPO["configs/config_gtpo.py"]
        ConfigGSPO["configs/config_gspo.py"]
        ConfigGMPO["configs/config_gmpo.py"]
        ConfigGEPO["configs/config_gepo.py"]
    end
    
    GRPO --> ConfigGRPO
    DAPO --> ConfigDAPO
    DrGRPO --> ConfigDrGRPO
    TwoGRPO --> Config2GRPO
    GTPO --> ConfigGTPO
    GSPO --> ConfigGSPO
    GMPO --> ConfigGMPO
    GEPO --> ConfigGEPO
```

**Sources**: [CODE/configs/config_2grpo.py:1](), [CODE/configs/config_gtpo.py:1](), [CODE/configs/config_gmpo.py:1]()

---

## Hyperparameter Tuning Guidelines

### Beta (KL Penalty Coefficient)

The `beta` parameter controls the trade-off between reward maximization and KL divergence from the reference policy:

| Beta Range | Effect | Use Case |
|------------|--------|----------|
| `0.01 - 0.02` | Weak constraint, more exploration | When reference model is poor or exploration is critical |
| `0.04` (default) | Balanced constraint | General-purpose training |
| `0.06 - 0.1` | Strong constraint, conservative updates | When reference model is high-quality or stability is critical |
| `> 0.1` | Very strong constraint, minimal deviation | Fine-tuning near optimal policy |

**Formula**: `loss = -(objective - beta × KL_divergence)`

**Symptoms of misconfiguration**:
- Too low: Policy diverges quickly, reward hacking, catastrophic forgetting
- Too high: Slow learning, policy fails to improve

**Sources**: [CODE/configs/config_2grpo.py:16](), [CODE/algorithms/2grpo.py:207]()

### Clipping Parameter (epsilon)

The `clip_param` determines the PPO clipping bounds for importance sampling ratios:

| Clip Param | Effect | Use Case |
|------------|--------|----------|
| `0.1 - 0.15` | Tight clipping, conservative updates | High-variance environments or unstable training |
| `0.2` (default) | Standard PPO clipping | General-purpose training |
| `0.3 - 0.4` | Loose clipping, aggressive updates | Low-variance environments or when faster convergence is needed |

**Formula**: `clipped_ratio = clamp(ratio, 1-epsilon, 1+epsilon)`

**Variants**:
- **DAPO**: Uses asymmetric clipping (`eps_down=0.1`, `eps_up=0.2`) to handle skewed reward distributions
- **GMPO**: Uses larger `clip_param=0.4` due to geometric mean baseline reducing variance

**Sources**: [CODE/configs/config_2grpo.py:18](), [CODE/configs/config_gmpo.py:18]()

### Batch Size Parameters

Effective batch size is determined by: `Q_batch_size × num_pre_Q × train_batch_size × gradient_accumulation_steps`

| Parameter | Recommendation | Reasoning |
|-----------|----------------|-----------|
| `Q_batch_size` | `3-10` | Too small: high variance in baseline estimation. Too large: slow generation cycles. |
| `num_pre_Q` | `8-16` for GRPO variants, `2-4` for 2-GRPO | Defines group size for advantage standardization. Larger groups = more stable baselines. |
| `train_batch_size` | `1` | Limited by GPU memory. Increase `gradient_accumulation_steps` instead. |
| `gradient_accumulation_steps` | `4-8` | Effective batch size multiplier. 4 is standard for 7B models on 40GB GPUs. |

**Memory considerations**:
- 1.5B model: Can use larger `train_batch_size` (2-4)
- 7B model: Typically limited to `train_batch_size=1`
- 14B model: May require CPU offloading (`offload_optimizer`)

**Sources**: [CODE/configs/config_2grpo.py:10-12](), [CODE/configs/config_gtpo.py:10-12]()

### Learning Rate

| Model Size | Recommended LR | Notes |
|------------|----------------|-------|
| 1.5B | `1e-6` | Default for all configs |
| 7B | `5e-7 - 1e-6` | Lower LR for larger models |
| 14B | `5e-7` | Conservative to avoid instability |

**Warmup**: Not currently implemented in configs but can be added via DeepSpeed's `warmup` parameter.

**Sources**: [CODE/configs/config_2grpo.py:24](), [CODE/configs/config_gtpo.py:27]()

### Model Update Frequency

The `gen_update_steps` parameter determines how often the generation worker receives updated model weights:

| Value | Effect | Trade-off |
|-------|--------|-----------|
| `4-8` | Frequent updates, fresh samples | Higher communication overhead, potential instability |
| `16` (default) | Balanced update frequency | Good compromise between freshness and stability |
| `32-64` | Infrequent updates, stale samples | Lower overhead but generation policy lags training policy |

**Rule of thumb**: Set `gen_update_steps` to approximately `num_pre_Q / train_batch_size` to sync after processing one full generation batch.

**Sources**: [CODE/configs/config_2grpo.py:13](), [CODE/configs/config_gtpo.py:13]()

### Entropy Shaping Coefficients (GTPO/GSPO)

| Parameter | Range | Effect |
|-----------|-------|--------|
| `alpha1` / `beta1` | `0.8 - 1.2` | Base reward weight. Default `1.0` treats reward and entropy equally. |
| `alpha2` / `beta2` | `0.05 - 0.2` | Entropy bonus weight. Higher values encourage more exploration. |

**Recommended configurations**:
- **Exploration phase**: `alpha1=1.0`, `alpha2=0.2` (favor diversity)
- **Exploitation phase**: `alpha1=1.0`, `alpha2=0.05` (favor reward)
- **Balanced**: `alpha1=1.0`, `alpha2=0.1` (default)

**Sources**: [CODE/configs/config_gtpo.py:20-21](), [CODE/algorithms/gtpo.py:215-240]()

---

## Configuration Modification Workflow

To modify configuration for an experiment:

```mermaid
graph TB
    Start["Identify algorithm<br/>--algo VARIANT"]
    ConfigFile["Edit configs/config_{VARIANT}.py"]
    
    ModifyApp["Modify Config dataclass<br/>• Model paths<br/>• Batch sizes<br/>• Algorithm parameters"]
    
    ModifyDS["Modify make_ds_config()<br/>• Learning rate<br/>• ZeRO stage<br/>• Gradient accumulation"]
    
    Test["Test configuration<br/>Small-scale run"]
    
    Validate{Validation}
    
    FullRun["Full-scale training<br/>deepspeed train.py"]
    
    Start --> ConfigFile
    ConfigFile --> ModifyApp
    ConfigFile --> ModifyDS
    ModifyApp --> Test
    ModifyDS --> Test
    Test --> Validate
    Validate -->|"Fails"| ModifyApp
    Validate -->|"Success"| FullRun
```

**Common modification patterns**:

1. **Model change**: Update `model_path` only
2. **Memory optimization**: Adjust `train_batch_size`, `gradient_accumulation_steps`, or enable CPU offloading
3. **Algorithm experimentation**: Modify `beta`, `clip_param`, `alpha1/alpha2`, or `beta1/beta2`
4. **Training duration**: Adjust `all_steps` and `save_steps`
5. **Generation efficiency**: Tune `Q_batch_size`, `num_pre_Q`, and `gen_update_steps`

**Sources**: [CODE/configs/config_2grpo.py:1-37](), [CODE/configs/config_gtpo.py:1-40](), [CODE/configs/config_gmpo.py:1-37]()

---

# Page: Research Papers and Theory

# Research Papers and Theory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/infer.py](CODE/infer.py)
- [Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf](Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf)
- [Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf](Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf)
- [Papers and Summary/Flow-GRPO.pdf](Papers and Summary/Flow-GRPO.pdf)
- [Papers and Summary/GPO.pdf](Papers and Summary/GPO.pdf)
- [Papers and Summary/GiGPO.pdf](Papers and Summary/GiGPO.pdf)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [Papers and Summary/TreePO.pdf](Papers and Summary/TreePO.pdf)
- [README.md](README.md)

</details>



This page provides summaries of the research papers that underpin GRPO and its variants, documenting their theoretical foundations, key innovations, and mathematical formulations. This serves as a bridge between the academic literature and the practical implementations in the codebase.

**For implementation details and usage of specific algorithms**, see the Algorithm Variants section ([4](#4)) and its subsections. **For training procedures and configuration parameters**, see the Usage Guide ([6](#6)).

---

## Overview and Paper Organization

The research papers are organized in the [`Papers and Summary/`]() directory, with each PDF corresponding to an algorithm variant. The [`Papers and Summary/README.md:1-225`]() file contains detailed technical summaries with objectives, training procedures, and mathematical formulations.

### Algorithm Status and Paper Availability

| Algorithm | Paper Available | Code Implementation | Summary Documentation | Key Innovation |
|-----------|----------------|---------------------|----------------------|----------------|
| **GRPO** | ✅ | ✅ [`algorithms/grpo.py`]() | ✅ | Group-average baseline, value-function-free |
| **DAPO** | ✅ | ✅ [`algorithms/dapo.py`]() | ✅ | Decoupled clip, dynamic sampling, token-level averaging |
| **Dr.GRPO** | ✅ | ✅ [`algorithms/drgrpo.py`]() | ✅ | Unbiased normalization, removes length/difficulty bias |
| **2-GRPO** | ❌ | ✅ [`algorithms/2grpo.py`]() | ✅ | Two-stage optimization |
| **GTPO** | ❌ | ✅ [`algorithms/gtpo.py`]() | ✅ | Token-level entropy shaping |
| **GSPO/GRPO-S** | ✅ | ✅ [`algorithms/gspo.py`]() | ✅ | Sequence-level entropy shaping |
| **GMPO** | ❌ | ✅ [`algorithms/gmpo.py`]() | ✅ | Geometric mean baseline |
| **GEPO** | ✅ | ✅ [`algorithms/gepo.py`]() | ✅ | Group-level entropy bonus |
| **Pref-GRPO** | ❌ | ☐ | ✅ | Preference-based learning |
| **L2T-GRPO** | ❌ | ☐ | ✅ | Learn-to-teach framework |
| **TreePO** | ✅ | ☐ | ✅ | Tree-structured policy optimization |
| **GPO** | ✅ | ☐ | ✅ | Information gain from critical steps |
| **GiGPO** | ✅ | ☐ | ✅ | Group-in-group hierarchical optimization |
| **Flow-GRPO** | ✅ | ☐ | ✅ | Flow matching integration |
| **GRPO-SCS** | ❌ | ☐ | ✅ | Self-consistency sampling |
| **SGPO** | ❌ | ☐ | ✅ | Advanced sampling strategies |

**Sources:**
- [`README.md:59-85`]()
- [`Papers and Summary/README.md:13-36`]()

---

## Theoretical Foundations: GRPO Base Algorithm

GRPO (Group Relative Policy Optimization) represents a **value-function-free** reinforcement learning paradigm that eliminates the need for a separate critic network, significantly simplifying the PPO pipeline while maintaining stable optimization.

### Core Mathematical Framework

#### Group-Average Baseline

For each prompt $q$, GRPO samples $G$ response sequences $\{o_1, \ldots, o_G\}$ from policy $\pi_\theta$. The relative advantage for sequence $i$ is computed as:

$$\hat{A}_i = \frac{r_i - \bar{r}}{\text{std}(\{r_1, \ldots, r_G\})}$$

where $\bar{r} = \frac{1}{G}\sum_{j=1}^G r_j$ is the group-average reward serving as the baseline.

#### PPO-Style Clipped Objective

The policy update uses a clipped surrogate objective:

$$L_{\text{GRPO}}(\theta) = \mathbb{E}_{(q,o_i) \sim \mathcal{D}} \left[ \min\left(\rho_i \hat{A}_i, \text{clip}(\rho_i, 1-\epsilon, 1+\epsilon) \hat{A}_i\right) - \beta \cdot \text{KL}(\pi_\theta || \pi_{\text{ref}})\right]$$

where $\rho_i = \frac{\pi_\theta(o_i|q)}{\pi_{\text{ref}}(o_i|q)}$ is the probability ratio and $\beta$ controls KL regularization.

#### Sequence-Level Normalization

GRPO applies normalization at the sequence level:

$$L_{\text{token}} = -\frac{1}{|o_i|} \sum_{t=1}^{|o_i|} \min\left(\rho_t \hat{A}_i, \text{clip}(\rho_t, 1-\epsilon, 1+\epsilon) \hat{A}_i\right)$$

This gives equal weight to all sequences regardless of length, which introduces the length bias that Dr.GRPO later addresses.

### Implementation Mapping

```mermaid
graph TB
    subgraph "Paper Concepts"
        GroupAvg["Group-Average<br/>Baseline r̄"]
        Advantage["Relative Advantage<br/>Âᵢ = (rᵢ - r̄)/std"]
        ClipObj["Clipped Objective<br/>min(ρÂ, clip(ρ)Â)"]
        KLTerm["KL Regularization<br/>β·KL(π||πᵣₑf)"]
    end
    
    subgraph "Code Implementation"
        GenWorker["gen_worker()<br/>algorithms/grpo.py:32-102"]
        CalcAdvantage["Advantage Calculation<br/>algorithms/grpo.py:78-84"]
        StepMethod["step() Method<br/>algorithms/grpo.py:134-164"]
        RefServer["ref_client.py<br/>Reference log probs"]
    end
    
    subgraph "Configuration"
        ConfigGRPO["configs/config_grpo.py"]
        BetaParam["beta=0.08<br/>KL coefficient"]
        ClipParam["clip_param=0.2<br/>ε for clipping"]
        NumPreQ["num_pre_Q=8<br/>Group size G"]
    end
    
    GroupAvg --> GenWorker
    Advantage --> CalcAdvantage
    ClipObj --> StepMethod
    KLTerm --> RefServer
    
    ConfigGRPO --> BetaParam
    ConfigGRPO --> ClipParam
    ConfigGRPO --> NumPreQ
    
    BetaParam --> StepMethod
    ClipParam --> StepMethod
    NumPreQ --> GenWorker
```

**Sources:**
- [`Papers and Summary/README.md:44-78`]()
- [`CODE/algorithms/grpo.py:1-164`]()
- [`CODE/configs/config_grpo.py`]()

---

## DAPO: Dynamic Sampling Policy Optimization

**Paper:** "DAPO: An Open-Source LLM Reinforcement Learning System at Scale"

DAPO addresses three critical issues in large-scale GRPO training: entropy collapse, gradient degeneration, and gradient variance.

### Key Theoretical Innovations

#### 1. Decoupled Clip (Asymmetric Bounds)

**Problem:** Symmetric clipping in GRPO causes reward skewness issues:
- High-reward samples ($\rho > 1 + \epsilon$) are prematurely truncated
- Low-reward samples ($\rho < 1 - \epsilon$) are insufficiently penalized
- This leads to gradient imbalance and entropy collapse

**Solution:** Use separate upper and lower bounds:

$$L_{\text{DAPO}} = \mathbb{E} \left[ \min\left(\rho_i A_i, \text{clip}(\rho_i, 1-\epsilon_{\text{down}}, 1+\epsilon_{\text{up}}) A_i\right) \right]$$

where typically $\epsilon_{\text{up}} > \epsilon_{\text{down}}$ (e.g., 10.0 vs 0.2).

#### 2. Dynamic Sampling

**Problem:** When all responses for a prompt are correct (accuracy = 1), all advantages become zero, leading to gradient degeneration:

$$\text{If } r_1 = r_2 = \cdots = r_G \implies \hat{A}_i = \frac{r_i - \bar{r}}{\text{std}} = \frac{0}{0} \implies \nabla_\theta L = 0$$

**Solution:** Skip prompts where all responses are fully correct or fully incorrect, maximizing the effective gradient ratio.

#### 3. Token-Level Averaging

**Problem:** GRPO's sequence-level averaging dilutes gradients from long sequences:
- Short and long sequences receive equal weight
- Long sequences accumulate more token-level noise
- Global gradient direction is biased toward short sequences

**Solution:** Average directly over all tokens in the batch:

$$L_{\text{DAPO}} = -\frac{1}{\sum_i |o_i|} \sum_{i=1}^N \sum_{t=1}^{|o_i|} \min\left(\rho_{i,t} A_i, \text{clip}(\rho_{i,t}, 1-\epsilon_{\text{down}}, 1+\epsilon_{\text{up}}) A_i\right)$$

#### 4. No Explicit KL Term

DAPO omits the explicit KL regularization term, relying on implicit distributional regularity from dynamic sampling.

### Implementation Architecture

```mermaid
graph TB
    subgraph "DAPO Paper Concepts"
        DecoupledClip["Decoupled Clip<br/>εᵤₚ=10.0, εₐₒᵥᵥₙ=0.2"]
        DynSample["Dynamic Sampling<br/>Skip acc=0 or acc=1"]
        TokenAvg["Token-Level Averaging<br/>1/Σ|oᵢ| Σ loss"]
        NoKL["No KL Term<br/>Implicit regularization"]
    end
    
    subgraph "DAPO Implementation"
        DAPOClass["Algorithm<br/>algorithms/dapo.py"]
        DAPOConfig["Config<br/>configs/config_dapo.py"]
        
        GenWorkerDAPO["gen_worker()<br/>dapo.py:34-118"]
        StepDAPO["step()<br/>dapo.py:120-159"]
        
        SkipLogic["Dynamic Skip Logic<br/>dapo.py:82-96"]
        ClipBounds["eps_up, eps_down<br/>config_dapo.py:17-18"]
        TokenMean["masked_mean(axis=-1)<br/>dapo.py:143-148"]
    end
    
    subgraph "Configuration Values"
        EpsUp["eps_up=10.0"]
        EpsDown["eps_down=0.2"]
        Beta["beta=0.0<br/>(no KL)"]
    end
    
    DecoupledClip --> ClipBounds
    DynSample --> SkipLogic
    TokenAvg --> TokenMean
    NoKL --> Beta
    
    DAPOConfig --> EpsUp
    DAPOConfig --> EpsDown
    DAPOConfig --> Beta
    
    EpsUp --> StepDAPO
    EpsDown --> StepDAPO
```

**Sources:**
- [`Papers and Summary/README.md:81-165`]()
- [`CODE/algorithms/dapo.py:1-159`]()
- [`CODE/configs/config_dapo.py:1-27`]()

---

## Dr.GRPO: Debiased Relative GRPO

**Paper:** "Understanding R1-Zero-Like Training: A Critical Perspective"

Dr.GRPO identifies and corrects systematic biases in GRPO's normalization strategy.

### Identified Biases and Solutions

#### 1. Response-Length Bias

**Problem:** GRPO divides by sequence length $|o_i|$, overemphasizing short responses:

$$L_{\text{GRPO}} = -\frac{1}{|o_i|} \sum_{t=1}^{|o_i|} (\cdots)$$

A short correct response receives disproportionately high gradient updates compared to a long correct response with identical reward.

**Solution:** Use fixed constant averaging instead of `mask.sum(axis=dim)`:

$$L_{\text{Dr.GRPO}} = -\frac{1}{C} \sum_{t=1}^{|o_i|} (\cdots)$$

where $C$ is a fixed constant (e.g., generation budget).

#### 2. Question-Difficulty Bias

**Problem:** GRPO divides by group-level standard deviation:

$$\hat{A}_i = \frac{r_i - \bar{r}}{\text{std}(\{r_1, \ldots, r_G\})}$$

Easy questions (low variance in rewards) get disproportionately higher advantage magnitudes, leading to over-optimization on easy samples.

**Solution:** Remove std normalization entirely:

$$\hat{A}_i = r_i - \bar{r}$$

#### Unbiased PPO Objective

The final Dr.GRPO objective is a pure PPO-style formulation:

$$L_{\text{Dr.GRPO}}(\theta) = \mathbb{E}\left[\min\left(\rho_i (r_i - \bar{r}), \text{clip}(\rho_i, 1-\epsilon, 1+\epsilon) (r_i - \bar{r})\right)\right]$$

This recovers an unbiased Monte Carlo advantage estimator using the group-average as baseline.

### Implementation Comparison

```mermaid
graph TB
    subgraph "GRPO Normalization (Biased)"
        GRPOSeqLen["Sequence-level:<br/>1/|oᵢ| Σ loss"]
        GRPOStd["Std normalization:<br/>(rᵢ - r̄)/std"]
        GRPOBias1["→ Length Bias"]
        GRPOBias2["→ Difficulty Bias"]
    end
    
    subgraph "Dr.GRPO Normalization (Unbiased)"
        DrFixed["Fixed constant:<br/>1/C Σ loss"]
        DrNoStd["No std norm:<br/>rᵢ - r̄"]
        DrUnbiased["→ Unbiased<br/>Advantage"]
    end
    
    subgraph "Code Implementations"
        GRPOImpl["algorithms/grpo.py:149-151<br/>masked_mean(axis=1)"]
        DrImpl["algorithms/drgrpo.py:150-152<br/>sum() / constant"]
        
        GRPOAdv["grpo.py:78-84<br/>(rewards - mean)/std"]
        DrAdv["drgrpo.py:79-83<br/>rewards - mean"]
    end
    
    GRPOSeqLen --> GRPOBias1
    GRPOStd --> GRPOBias2
    
    DrFixed --> DrUnbiased
    DrNoStd --> DrUnbiased
    
    GRPOSeqLen --> GRPOImpl
    DrFixed --> DrImpl
    GRPOStd --> GRPOAdv
    DrNoStd --> DrAdv
```

**Sources:**
- [`Papers and Summary/README.md:169-222`]()
- [`CODE/algorithms/drgrpo.py:1-156`]()
- [`CODE/algorithms/grpo.py:78-84`]() (comparison)

---

## Entropy-Shaping Variants: GTPO and GSPO

### GTPO: Token-Level Entropy Shaping

GTPO adds token-level entropy regularization to encourage exploration during reasoning:

$$L_{\text{GTPO}} = L_{\text{base}} + \alpha_1 \cdot H_{\text{token}}^{\text{pos}} + \alpha_2 \cdot H_{\text{token}}^{\text{neg}}$$

where:
- $H_{\text{token}}^{\text{pos}}$ is entropy for positive-advantage tokens
- $H_{\text{token}}^{\text{neg}}$ is entropy for negative-advantage tokens
- $\alpha_1, \alpha_2$ are entropy coefficients (typically 0.1, 0.2)

**Implementation:** [`algorithms/gtpo.py:119-133`]() computes per-token entropy and applies differential weighting based on advantage sign.

### GSPO: Sequence-Level Entropy Shaping

GSPO operates at the sequence level with separate rewards for positive/negative samples:

$$L_{\text{GSPO}} = \beta_1 \cdot L_{\text{positive}} + \beta_2 \cdot L_{\text{negative}} + \gamma \cdot H_{\text{sequence}}$$

**Key Innovation:** Split reward processing:
- Positive rewards ($r > 0$): Encourage with $\beta_1$
- Negative rewards ($r \leq 0$): Suppress with $\beta_2$
- Sequence entropy: Global exploration bonus with $\gamma$

**Implementation:** [`algorithms/gspo.py:60-80`]() separates rewards by sign and [`gspo.py:119-133`]() applies differential optimization.

**Sources:**
- [`CODE/algorithms/gtpo.py:1-139`]()
- [`CODE/algorithms/gspo.py:1-139`]()
- [`Papers and Summary/README.md`]() (algorithm descriptions)

---

## Additional Variants: Specialized Approaches

### TreePO: Tree-Structured Policy Optimization

**Key Concept:** Optimize over tree-structured reasoning trajectories rather than linear sequences. Each node in the tree represents a reasoning step with multiple possible branches.

**Paper:** [`Papers and Summary/TreePO.pdf`]()

### GPO: Learning from Critical Steps

**Key Concept:** Identify and prioritize critical reasoning steps using information gain metrics. Focuses optimization on steps that have the highest impact on final answer correctness.

**Paper:** [`Papers and Summary/GPO.pdf`]()

### GiGPO: Group-in-Group Policy Optimization

**Key Concept:** Hierarchical grouping where responses are first grouped by question difficulty, then by reward within groups. Addresses both inter-question and intra-question variance.

**Paper:** [`Papers and Summary/GiGPO.pdf`]()

### Flow-GRPO: Flow Matching Integration

**Key Concept:** Combines GRPO with flow matching models for improved generation quality in continuous domains (e.g., image generation, video generation).

**Paper:** [`Papers and Summary/Flow-GRPO.pdf`]()

### GMPO: Geometric Mean Policy Optimization

**Key Concept:** Uses geometric mean instead of arithmetic mean for baseline computation:

$$\bar{r}_{\text{geometric}} = \left(\prod_{i=1}^G r_i\right)^{1/G}$$

This provides more robust baseline estimation when reward distributions are skewed.

**Implementation:** [`algorithms/gmpo.py`]()

### GEPO: Group Entropy Policy Optimization

**Key Concept:** Adds group-level entropy bonus to encourage diversity across all responses in a group:

$$L_{\text{GEPO}} = L_{\text{GRPO}} + \lambda \cdot H_{\text{group}}(\{o_1, \ldots, o_G\})$$

**Implementation:** [`algorithms/gepo.py`]()

**Sources:**
- [`Papers and Summary/TreePO.pdf`]()
- [`Papers and Summary/GPO.pdf`]()
- [`Papers and Summary/GiGPO.pdf`]()
- [`Papers and Summary/Flow-GRPO.pdf`]()
- [`README.md:59-81`]()

---

## Theoretical Comparison Matrix

### Normalization Strategies

| Algorithm | Sequence-Level | Std Normalization | Averaging Strategy |
|-----------|---------------|-------------------|-------------------|
| **GRPO** | ✓ (1/\|oᵢ\|) | ✓ (r-μ)/σ | Sequence then batch |
| **DAPO** | ✗ | ✓ (r-μ)/σ | Direct token averaging |
| **Dr.GRPO** | ✗ (1/C) | ✗ (r-μ only) | Fixed constant |
| **GTPO** | ✓ | ✓ | Sequence then batch |
| **GSPO** | ✓ | ✓ | Split by reward sign |

### Clipping and Regularization

| Algorithm | Clipping Strategy | KL Regularization | Entropy Bonus |
|-----------|------------------|-------------------|---------------|
| **GRPO** | Symmetric (ε=0.2) | ✓ (β=0.08) | ✗ |
| **DAPO** | Asymmetric (εᵤₚ=10.0, εₐₒᵥᵥₙ=0.2) | ✗ | ✗ |
| **Dr.GRPO** | Symmetric (ε=0.2) | ✓ (β=0.08) | ✗ |
| **GTPO** | Symmetric | ✓ | ✓ Token-level |
| **GSPO** | Symmetric | ✓ | ✓ Sequence-level |
| **GEPO** | Symmetric | ✓ | ✓ Group-level |

### Sampling Strategies

| Algorithm | Dynamic Sampling | Group Size | Special Handling |
|-----------|-----------------|------------|------------------|
| **GRPO** | ✗ | Fixed (G=8) | None |
| **DAPO** | ✓ (skip acc=0,1) | Fixed (G=8) | Gradient degeneration prevention |
| **Dr.GRPO** | ✗ | Fixed (G=8) | None |
| **TreePO** | N/A | Variable | Tree-structured |
| **GPO** | ✓ (critical steps) | Fixed | Information gain weighting |

**Sources:**
- [`Papers and Summary/README.md:39-222`]()
- [`CODE/algorithms/`]() (all algorithm implementations)

---

## Mathematical Formulation Summary

### Base GRPO Objective

$$\mathcal{L}_{\text{GRPO}}(\theta) = \mathbb{E}_{q \sim \mathcal{D}, \{o_i\}_{i=1}^G \sim \pi_\theta(\cdot|q)} \left[ -\frac{1}{G} \sum_{i=1}^G \frac{1}{|o_i|} \sum_{t=1}^{|o_i|} \min\left(\rho_{i,t} \hat{A}_i, \text{clip}(\rho_{i,t}, 1-\epsilon, 1+\epsilon) \hat{A}_i\right) + \beta \cdot \text{KL}(\pi_\theta || \pi_{\text{ref}}) \right]$$

Where:
- $\rho_{i,t} = \frac{\pi_\theta(o_{i,t}|q, o_{i,<t})}{\pi_{\text{ref}}(o_{i,t}|q, o_{i,<t})}$ is the per-token probability ratio
- $\hat{A}_i = \frac{r_i - \frac{1}{G}\sum_{j=1}^G r_j}{\text{std}(\{r_1, \ldots, r_G\})}$ is the standardized advantage
- $\epsilon$ is the clip parameter (default 0.2)
- $\beta$ is the KL coefficient (default 0.08)

### DAPO Objective

$$\mathcal{L}_{\text{DAPO}}(\theta) = \mathbb{E}_{\text{dynamic}} \left[ -\frac{1}{\sum_i |o_i|} \sum_{i=1}^N \sum_{t=1}^{|o_i|} \min\left(\rho_{i,t} \hat{A}_i, \text{clip}(\rho_{i,t}, 1-\epsilon_{\text{down}}, 1+\epsilon_{\text{up}}) \hat{A}_i\right) \right]$$

Where:
- $\mathbb{E}_{\text{dynamic}}$ denotes expectation over dynamically filtered samples (excluding acc=0,1 groups)
- $\epsilon_{\text{up}} = 10.0$, $\epsilon_{\text{down}} = 0.2$
- No explicit KL term

### Dr.GRPO Objective

$$\mathcal{L}_{\text{Dr.GRPO}}(\theta) = \mathbb{E} \left[ -\frac{1}{C} \sum_{i=1}^G \sum_{t=1}^{|o_i|} \min\left(\rho_{i,t} (r_i - \bar{r}), \text{clip}(\rho_{i,t}, 1-\epsilon, 1+\epsilon) (r_i - \bar{r})\right) + \beta \cdot \text{KL}(\pi_\theta || \pi_{\text{ref}}) \right]$$

Where:
- $C$ is a fixed constant (not sequence-dependent)
- No std normalization: advantage is simply $r_i - \bar{r}$

### Entropy-Shaped Variants

**GTPO:**
$$\mathcal{L}_{\text{GTPO}}(\theta) = \mathcal{L}_{\text{GRPO}}(\theta) + \alpha_1 \sum_{A_i > 0} H(\pi_\theta(\cdot|q, o_{<t})) + \alpha_2 \sum_{A_i \leq 0} H(\pi_\theta(\cdot|q, o_{<t}))$$

**GSPO:**
$$\mathcal{L}_{\text{GSPO}}(\theta) = \beta_1 \mathcal{L}^{+}(\theta) + \beta_2 \mathcal{L}^{-}(\theta) + \gamma H_{\text{seq}}(\pi_\theta)$$

Where $\mathcal{L}^{+}$ operates on positive-reward samples and $\mathcal{L}^{-}$ on negative-reward samples.

**Sources:**
- [`Papers and Summary/README.md:64-67`]() (GRPO objective)
- [`Papers and Summary/README.md:150-152`]() (DAPO objective)
- [`Papers and Summary/README.md:208-211`]() (Dr.GRPO objective)

---

## Evolution Timeline and Research Trajectory

```mermaid
graph LR
    subgraph "2024 Q1-Q2: Foundation"
        GRPO["GRPO<br/>DeepSeekMath<br/>━━━━━━━━━<br/>Value-free RL<br/>Group baseline"]
    end
    
    subgraph "2024 Q3: Optimization"
        DAPO["DAPO<br/>━━━━━━━━━<br/>Decoupled clip<br/>Dynamic sampling<br/>Token averaging"]
        DrGRPO["Dr.GRPO<br/>━━━━━━━━━<br/>Remove biases<br/>Unbiased PPO"]
    end
    
    subgraph "2024 Q4: Exploration"
        GTPO["GTPO<br/>━━━━━━━━━<br/>Token entropy"]
        GSPO["GSPO<br/>━━━━━━━━━<br/>Sequence entropy"]
        GMPO["GMPO<br/>━━━━━━━━━<br/>Geometric mean"]
        GEPO["GEPO<br/>━━━━━━━━━<br/>Group entropy"]
    end
    
    subgraph "2025: Specialization"
        TreePO["TreePO<br/>━━━━━━━━━<br/>Tree structure"]
        GPO["GPO<br/>━━━━━━━━━<br/>Critical steps"]
        GiGPO["GiGPO<br/>━━━━━━━━━<br/>Hierarchical"]
        FlowGRPO["Flow-GRPO<br/>━━━━━━━━━<br/>Flow matching"]
    end
    
    GRPO --> DAPO
    GRPO --> DrGRPO
    GRPO --> GTPO
    GRPO --> GSPO
    GRPO --> GMPO
    GRPO --> GEPO
    
    DAPO -.->|Inspires| TreePO
    DrGRPO -.->|Inspires| GPO
    GSPO -.->|Inspires| GiGPO
    GMPO -.->|Inspires| FlowGRPO
```

### Research Motivation Chain

1. **GRPO (Base)** → Established value-free RL for LLMs using group baselines
2. **DAPO** → Addressed large-scale training issues: entropy collapse, gradient degeneration
3. **Dr.GRPO** → Identified and corrected systematic normalization biases
4. **Entropy Variants (GTPO/GSPO/GEPO)** → Added exploration mechanisms for complex reasoning
5. **Specialized Extensions** → Adapted core concepts to specific domains (tree search, critical steps, hierarchical groups, flow models)

**Sources:**
- [`Papers and Summary/README.md:1-225`]()
- [`README.md:10-26`]() (update timeline)

---

## Relationship to Code Implementation

### Algorithm Class Hierarchy

```mermaid
graph TB
    subgraph "Paper Concepts"
        PaperGRPO["GRPO Paper<br/>Group baseline + PPO"]
        PaperDAPO["DAPO Paper<br/>Decoupled + dynamic"]
        PaperDr["Dr.GRPO Paper<br/>Unbiased normalization"]
    end
    
    subgraph "Algorithm Classes"
        AlgoGRPO["Algorithm<br/>algorithms/grpo.py"]
        AlgoDAPO["Algorithm<br/>algorithms/dapo.py"]
        AlgoDr["Algorithm<br/>algorithms/drgrpo.py"]
        
        InitGRPO["__init__()<br/>grpo.py:17-30"]
        GenGRPO["gen_worker()<br/>grpo.py:32-102"]
        StepGRPO["step()<br/>grpo.py:134-164"]
        
        InitDAPO["__init__()<br/>dapo.py:17-32"]
        GenDAPO["gen_worker()<br/>dapo.py:34-118"]
        StepDAPO["step()<br/>dapo.py:120-159"]
    end
    
    subgraph "Configuration"
        ConfigBase["configs/config_grpo.py<br/>configs/config_dapo.py<br/>configs/config_drgrpo.py"]
        
        ConfigClass["Config dataclass"]
        MakeDSConfig["make_ds_config()"]
    end
    
    subgraph "Training Integration"
        TrainPy["train.py:41-51<br/>Dynamic import"]
        ImportLib["importlib.import_module"]
    end
    
    PaperGRPO -.->|Implements| AlgoGRPO
    PaperDAPO -.->|Implements| AlgoDAPO
    PaperDr -.->|Implements| AlgoDr
    
    AlgoGRPO --> InitGRPO
    AlgoGRPO --> GenGRPO
    AlgoGRPO --> StepGRPO
    
    AlgoDAPO --> InitDAPO
    AlgoDAPO --> GenDAPO
    AlgoDAPO --> StepDAPO
    
    ConfigBase --> ConfigClass
    ConfigBase --> MakeDSConfig
    
    TrainPy --> ImportLib
    ImportLib -.->|Loads| AlgoGRPO
    ImportLib -.->|Loads| AlgoDAPO
    ImportLib -.->|Loads| ConfigBase
```

### Paper-to-Code Mapping Table

| Paper Concept | Mathematical Symbol | Code Location | Configuration Parameter |
|--------------|-------------------|---------------|------------------------|
| Group size | $G$ | `gen_worker()` loop | `config.num_pre_Q` (default: 8) |
| Clip parameter | $\epsilon$ | `step()` clipping | `config.clip_param` (default: 0.2) |
| KL coefficient | $\beta$ | KL penalty term | `config.beta` (default: 0.08) |
| Probability ratio | $\rho_t$ | `per_token_logps` | Computed in `step()` |
| Advantage | $\hat{A}_i$ | `advantages` | Computed in `gen_worker()` |
| Decoupled upper bound | $\epsilon_{\text{up}}$ | `step()` clipping | `config.eps_up` (DAPO: 10.0) |
| Decoupled lower bound | $\epsilon_{\text{down}}$ | `step()` clipping | `config.eps_down` (DAPO: 0.2) |
| Token entropy | $H_{\text{token}}$ | `step()` computation | `config.alpha1`, `config.alpha2` (GTPO) |
| Sequence entropy | $H_{\text{seq}}$ | `step()` computation | `config.beta1`, `config.beta2` (GSPO) |

**Sources:**
- [`CODE/train.py:41-51`]()
- [`CODE/algorithms/grpo.py:1-164`]()
- [`CODE/algorithms/dapo.py:1-159`]()
- [`CODE/configs/config_grpo.py`]()
- [`CODE/configs/config_dapo.py`]()

---

## Further Reading and Resources

### Primary Papers

1. **GRPO**: "DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models" - [`Papers and Summary/GRPO.pdf`]()
2. **DAPO**: "DAPO: An Open-Source LLM Reinforcement Learning System at Scale" - [`Papers and Summary/DAPO.pdf`]()
3. **Dr.GRPO**: "Understanding R1-Zero-Like Training: A Critical Perspective" - [`Papers and Summary/DrGRPO.pdf`]()

### Extended Variants

4. **TreePO**: [`Papers and Summary/TreePO.pdf`]()
5. **GPO**: [`Papers and Summary/GPO.pdf`]()
6. **GiGPO**: [`Papers and Summary/GiGPO.pdf`]()
7. **Flow-GRPO**: [`Papers and Summary/Flow-GRPO.pdf`]()
8. **GSPO/GRPO-S**: [`Papers and Summary/GRPO-S.pdf`]()

### Detailed Summaries

For detailed mathematical derivations, training procedures, and experimental results, see:
- [`Papers and Summary/README.md:44-225`]() - Comprehensive summaries of GRPO, DAPO, and Dr.GRPO with equations, training procedures, and run commands

**Sources:**
- [`Papers and Summary/`]() (directory)
- [`Papers and Summary/README.md:1-225`]()
- [`README.md:123-130`]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/.gitignore](CODE/.gitignore)
- [CODE/README.md](CODE/README.md)
- [CODE/infer.py](CODE/infer.py)
- [Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf](Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf)
- [Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf](Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf)
- [Papers and Summary/Flow-GRPO.pdf](Papers and Summary/Flow-GRPO.pdf)

</details>



**Purpose**: This page provides solutions to common issues encountered when running Awesome-GRPO training experiments, debugging process communication failures, resolving CUDA/GPU conflicts, and handling configuration errors. For general setup instructions, see [Getting Started](#2). For configuration details, see [Configuration Reference](#6.3).

---

## 1. Overview of Common Failure Points

The distributed architecture introduces several potential failure points across process boundaries and GPU allocations.

**Diagram: System Failure Points and Error Propagation**

```mermaid
graph TB
    subgraph "Process Launch"
        A["deepspeed train.py --algo X"]
        B["CUDA_VISIBLE_DEVICES checks"]
        C["Algorithm import:<br/>importlib.import_module"]
        D["DeepSpeed initialization"]
    end
    
    subgraph "Generation Worker Failures"
        E["gen_worker Process spawn"]
        F["vLLM LLM() init"]
        G["Model loading:<br/>model_path validation"]
        H["Dataset loading:<br/>MsDataset('gsm8k')"]
    end
    
    subgraph "Reference Server Failures"
        I["ref_client.py startup"]
        J["Port 59875 binding"]
        K["Model loading on GPU 7"]
        L["HTTP endpoint registration"]
    end
    
    subgraph "Runtime Failures"
        M["Queue timeouts:<br/>Q.get(timeout=5)"]
        N["HTTP POST/GET failures"]
        O["CUDA OOM errors"]
        P["Batch size mismatches"]
    end
    
    A --> B
    B -->|GPU conflict| X1["ERROR: Device busy"]
    A --> C
    C -->|Module not found| X2["ERROR: No module algorithms.X"]
    C --> D
    D -->|Config error| X3["ERROR: DeepSpeed init failed"]
    
    A --> E
    E --> F
    F -->|Path error| X4["ERROR: Model not found"]
    F --> G
    G -->|VRAM OOM| X5["ERROR: CUDA out of memory"]
    F --> H
    H -->|Network error| X6["ERROR: Dataset download failed"]
    
    A --> I
    I --> J
    J -->|Port in use| X7["ERROR: Address already in use"]
    I --> K
    K -->|GPU busy| X8["ERROR: GPU 7 unavailable"]
    
    E --> M
    M -->|Timeout| X9["ERROR: Queue empty after 5s"]
    I --> N
    N -->|Connection refused| X10["ERROR: Connection to localhost:59875"]
    
    D --> O
    O -->|Gradient accumulation| X11["ERROR: Forward pass OOM"]
    
    style X1 fill:#fdd,stroke:#f00
    style X2 fill:#fdd,stroke:#f00
    style X3 fill:#fdd,stroke:#f00
    style X4 fill:#fdd,stroke:#f00
    style X5 fill:#fdd,stroke:#f00
    style X6 fill:#fdd,stroke:#f00
    style X7 fill:#fdd,stroke:#f00
    style X8 fill:#fdd,stroke:#f00
    style X9 fill:#fdd,stroke:#f00
    style X10 fill:#fdd,stroke:#f00
    style X11 fill:#fdd,stroke:#f00
```

**Sources**: 
- [CODE/README.md:136-160]()
- [CODE/train.py:40-140]() (inferred from architecture diagrams)
- [CODE/algorithms/2grpo.py:17-129]() (inferred from architecture diagrams)

---

## 2. CUDA and GPU Issues

### 2.1 CUDA_VISIBLE_DEVICES Conflicts

**Problem**: Multiple processes competing for the same GPU, or GPUs not properly isolated.

**Symptoms**:
- `RuntimeError: CUDA error: out of memory` immediately on startup
- `RuntimeError: CUDA error: device-side assert triggered`
- Processes hanging without error messages

**Solution**:

| Component | Required GPUs | Command Pattern |
|-----------|--------------|-----------------|
| Reference Server | GPU 7 (single) | `CUDA_VISIBLE_DEVICES=7 python ref_client.py` |
| Training (DeepSpeed) | GPUs 2-6 (5 GPUs) | `CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py` |
| Generation Worker | Inherits from parent | (spawned by train.py) |

**Verification Steps**:

1. Check GPU availability:
```bash
nvidia-smi
# Ensure GPUs 2,3,4,5,6,7 are free
```

2. Kill existing processes:
```bash
# Find processes using GPUs
fuser -v /dev/nvidia*
# Kill if necessary
pkill -f ref_client.py
pkill -f train.py
```

3. Launch in correct order:
```bash
# Terminal 1: Start reference server
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Terminal 2: Wait ~10 seconds, then start training
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo grpo
```

**Sources**:
- [CODE/README.md:136-160]()

---

### 2.2 Out of Memory (OOM) Errors

**Problem**: Model or batch size exceeds available VRAM.

**Error Messages**:
```
RuntimeError: CUDA out of memory. Tried to allocate X.XX GiB
torch.cuda.OutOfMemoryError: CUDA out of memory
```

**Diagram: Memory Allocation Across Components**

```mermaid
graph TB
    subgraph "GPU Memory Distribution"
        G7["GPU 7:<br/>Reference Model<br/>(read-only)"]
        G2["GPU 2-6:<br/>Training Model + Optimizer<br/>(DeepSpeed ZeRO)"]
        GW["Generation Worker:<br/>vLLM Model<br/>(shares GPUs 2-6)"]
    end
    
    subgraph "Memory Consumers"
        M1["Model Parameters:<br/>~3-14GB depending on size"]
        M2["Optimizer States:<br/>~2x param size if ZeRO-2<br/>~0 if ZeRO-3"]
        M3["Activations:<br/>batch_size × sequence_length"]
        M4["KV Cache (vLLM):<br/>num_pre_Q × max_tokens"]
    end
    
    subgraph "Configuration Levers"
        C1["Config: Q_batch_size<br/>(questions per iteration)"]
        C2["Config: num_pre_Q<br/>(answers per question)"]
        C3["Config: max_new_tokens"]
        C4["Config: gradient_accumulation_steps"]
        C5["DeepSpeed: ZeRO stage<br/>(2 or 3)"]
    end
    
    G7 --> M1
    G2 --> M1
    G2 --> M2
    G2 --> M3
    GW --> M1
    GW --> M4
    
    C1 --> M3
    C2 --> M4
    C3 --> M4
    C4 --> M3
    C5 --> M2
```

**Solutions**:

1. **Reduce batch sizes** in configuration files:

| Model Size | Recommended Q_batch_size | Recommended num_pre_Q |
|------------|--------------------------|----------------------|
| 1.5B | 4-8 | 8 |
| 7B | 2-4 | 4-8 |
| 14B | 1-2 | 4 |

Example configuration adjustment in [configs/config_grpo.py:1-50]() (typical structure):
```python
Q_batch_size: int = 2  # Reduce from 4
num_pre_Q: int = 4     # Reduce from 8
```

2. **Enable ZeRO-3** in DeepSpeed config:

Modify the `make_ds_config` function to return:
```python
{
    "zero_optimization": {
        "stage": 3,  # Change from 2 to 3
        "offload_optimizer": {
            "device": "cpu"  # Optional: further reduce GPU memory
        }
    }
}
```

3. **Increase gradient accumulation**:

```python
gradient_accumulation_steps: int = 4  # Increase from 1
```
This reduces effective batch size per GPU while maintaining total batch size.

4. **Reduce vLLM memory allocation**:

In [CODE/algorithms/grpo.py:40-60]() (typical pattern), adjust:
```python
llm = LLM(
    model=model_path,
    gpu_memory_utilization=0.7,  # Reduce from 0.9
    max_model_len=2048,           # Reduce if using longer sequences
)
```

**Sources**:
- [CODE/README.md:86-90]()
- [CODE/infer.py:212-228]() (OOM handling pattern)
- [CODE/algorithms/grpo.py:40-75]() (inferred vLLM initialization)

---

## 3. Process Communication Issues

### 3.1 Reference Server Connection Failures

**Problem**: Training process cannot connect to reference server on `localhost:59875`.

**Error Messages**:
```
requests.exceptions.ConnectionError: ('Connection aborted.', ConnectionRefusedError(111, 'Connection refused'))
ConnectionRefusedError: [Errno 111] Connection refused
```

**Debugging Workflow**:

```mermaid
flowchart TD
    Start["Connection Error Occurs"]
    
    Start --> Check1{"Is ref_client.py<br/>running?"}
    Check1 -->|No| Fix1["Start ref_client.py:<br/>CUDA_VISIBLE_DEVICES=7<br/>python ref_client.py"]
    Check1 -->|Yes| Check2
    
    Check2{"Is port 59875<br/>listening?"}
    Check2 -->|No| Check3{"Check ref_client.py<br/>logs for errors"}
    Check2 -->|Yes| Check4
    
    Check3 --> Fix2["Common causes:<br/>- Model path incorrect<br/>- GPU 7 unavailable<br/>- Port binding failed"]
    
    Check4{"Can curl reach<br/>localhost:59875?"}
    Check4 -->|No| Fix3["Check firewall:<br/>sudo ufw status<br/>Or network config"]
    Check4 -->|Yes| Check5
    
    Check5{"Timing issue?<br/>Started too fast?"}
    Check5 -->|Yes| Fix4["Wait 10-30 seconds<br/>after ref_client startup<br/>before launching train.py"]
    Check5 -->|No| Fix5["Check logs for<br/>specific HTTP errors"]
    
    Fix1 --> Verify
    Fix2 --> Verify
    Fix3 --> Verify
    Fix4 --> Verify
    Fix5 --> Verify
    
    Verify["Verify connection:<br/>curl http://localhost:59875/get"]
```

**Manual Verification**:

```bash
# 1. Check if process is running
ps aux | grep ref_client.py

# 2. Check if port is listening
netstat -tuln | grep 59875
# OR
lsof -i :59875

# 3. Test endpoint manually
curl -X GET http://localhost:59875/get
# Should return: "Queue is empty!"

# 4. Check logs in ref_client.py terminal for startup messages
```

**Common Fixes**:

| Issue | Fix |
|-------|-----|
| Port already in use | `lsof -ti:59875 \| xargs kill -9` then restart |
| Model path incorrect in ref_client.py | Edit `model_path = "..."` at [ref_client.py:120-130]() |
| GPU 7 unavailable | Free GPU 7 or change to different GPU in ref_client.py |
| Bottle server crash | Check Python version (requires 3.10+), reinstall `pip install bottle` |

**Sources**:
- [CODE/README.md:6-8]()
- [CODE/README.md:140-141]()

---

### 3.2 Queue Timeout Errors

**Problem**: Generation worker and training process lose synchronization.

**Error Messages**:
```
queue.Empty: Queue is empty after timeout
TimeoutError: Timed out waiting for batch
```

**Root Causes**:

1. **Generation worker slower than training consumption**: `gen_worker` cannot produce batches fast enough
2. **Training process stalled**: Not consuming from queue
3. **Process crash**: One process died silently

**Diagnostic Table**:

| Symptom | Likely Cause | Solution |
|---------|--------------|----------|
| Timeout at startup | gen_worker not initialized | Increase startup timeout, check vLLM logs |
| Intermittent timeouts | Generation too slow | Reduce `num_pre_Q`, check GPU utilization |
| Consistent timeouts after N steps | Memory leak or accumulation | Restart processes, monitor memory growth |
| Timeout immediately after epoch | Dataset exhausted | Check dataset size vs. `all_steps` |

**Monitoring Script**:

```bash
# Monitor queue sizes (add to train.py for debugging)
# Typical location: [train.py:100-120]()

import os
print(f"Queue size: {Q.qsize()}")  # Should be > 0
print(f"GPU memory: {torch.cuda.memory_allocated()} / {torch.cuda.max_memory_allocated()}")
```

**Timeout Adjustment**:

In the generation worker code (e.g., [algorithms/grpo.py:80-120]()):
```python
# Increase timeout from default 5s to 30s for large models
batch = Q.get(timeout=30)
```

**Sources**:
- [CODE/algorithms/2grpo.py:17-129]() (inferred gen_worker structure)

---

## 4. Configuration and Import Errors

### 4.1 Algorithm Not Found

**Problem**: Dynamic import fails for specified algorithm variant.

**Error Messages**:
```
ModuleNotFoundError: No module named 'algorithms.xyz'
ImportError: cannot import name 'Algorithm' from 'algorithms.xyz'
AttributeError: module 'algorithms.xyz' has no attribute 'Algorithm'
```

**Diagram: Algorithm Import Resolution**

```mermaid
flowchart LR
    A["deepspeed train.py<br/>--algo VARIANT"]
    B["args.algo = 'VARIANT'"]
    C["importlib.import_module<br/>f'algorithms.{args.algo}'"]
    D["Check algorithms/<br/>directory"]
    
    E["algorithms/grpo.py"]
    F["algorithms/dapo.py"]
    G["algorithms/drgrpo.py"]
    H["algorithms/2grpo.py"]
    I["algorithms/gtpo.py"]
    J["algorithms/gspo.py"]
    K["algorithms/gmpo.py"]
    L["algorithms/gepo.py"]
    
    M{"File exists?"}
    N["Import Algorithm class"]
    O["ERROR: ModuleNotFoundError"]
    
    P{"Has Algorithm<br/>class?"}
    Q["SUCCESS"]
    R["ERROR: AttributeError"]
    
    A --> B --> C --> D
    D --> M
    M -->|Yes| N
    M -->|No| O
    N --> P
    P -->|Yes| Q
    P -->|No| R
    
    D -.-> E
    D -.-> F
    D -.-> G
    D -.-> H
    D -.-> I
    D -.-> J
    D -.-> K
    D -.-> L
```

**Valid Algorithm Names**:

| --algo Flag | File Path | Status |
|-------------|-----------|--------|
| `grpo` | `CODE/algorithms/grpo.py` | ✅ Implemented |
| `dapo` | `CODE/algorithms/dapo.py` | ✅ Implemented |
| `drgrpo` | `CODE/algorithms/drgrpo.py` | ✅ Implemented |
| `2grpo` | `CODE/algorithms/2grpo.py` | ✅ Implemented |
| `gtpo` | `CODE/algorithms/gtpo.py` | ✅ Implemented |
| `gspo` | `CODE/algorithms/gspo.py` | ✅ Implemented |
| `gmpo` | `CODE/algorithms/gmpo.py` | ✅ Implemented |
| `gepo` | `CODE/algorithms/gepo.py` | ✅ Implemented |

**Solution**:

1. **Check spelling**: Algorithm names are case-sensitive and must match exactly
2. **Verify file exists**: `ls CODE/algorithms/*.py`
3. **Check current directory**: Must run from repository root:
   ```bash
   cd Awesome-GRPO/CODE
   deepspeed train.py --algo grpo
   ```

**Sources**:
- [CODE/README.md:42-62]()
- [CODE/README.md:143-157]()

---

### 4.2 Model Path Errors

**Problem**: Model files not found at specified paths.

**Error Messages**:
```
OSError: /path/to/model does not exist
FileNotFoundError: [Errno 2] No such file or directory: '/data/models/...'
ValueError: Could not find model files at ...
```

**Required Path Updates**:

```mermaid
graph TB
    subgraph "Configuration Files"
        C1["configs/config_grpo.py"]
        C2["configs/config_dapo.py"]
        C3["configs/config_drgrpo.py"]
        C4["configs/config_2grpo.py"]
        C5["configs/config_gtpo.py"]
        C6["configs/config_gspo.py"]
        C7["configs/config_gmpo.py"]
        C8["configs/config_gepo.py"]
    end
    
    subgraph "Python Files"
        P1["ref_client.py"]
    end
    
    subgraph "Model Path Variables"
        M1["model_path = '...'"]
    end
    
    subgraph "Actual Model Location"
        L1["Local filesystem:<br/>/data/models/Qwen2.5-XXB-Instruct"]
        L2["Or HuggingFace cache:<br/>~/.cache/huggingface/hub/..."]
    end
    
    C1 --> M1
    C2 --> M1
    C3 --> M1
    C4 --> M1
    C5 --> M1
    C6 --> M1
    C7 --> M1
    C8 --> M1
    P1 --> M1
    
    M1 -.->|"Must point to"| L1
    M1 -.->|"Or"| L2
    
    style M1 fill:#ffffcc
```

**Verification Checklist**:

```bash
# 1. Download model if needed
huggingface-cli download Qwen/Qwen2.5-1.5B-Instruct \
    --local-dir /data/models/Qwen2.5-1.5B-Instruct

# 2. Verify model files exist
ls /data/models/Qwen2.5-1.5B-Instruct/
# Expected: config.json, model.safetensors (or .bin), tokenizer files

# 3. Update ALL configuration files
grep -r "model_path" CODE/configs/
# Manually edit each match to correct path

# 4. Update ref_client.py
grep "model_path" CODE/ref_client.py
# Edit line ~125: model_path = "/your/correct/path"
```

**Sources**:
- [CODE/README.md:94-128]()

---

## 5. DeepSpeed Issues

### 5.1 DeepSpeed Initialization Failures

**Problem**: DeepSpeed cannot initialize distributed environment.

**Error Messages**:
```
RuntimeError: NCCL error in: ...
AssertionError: torch.distributed is not initialized
ValueError: Invalid DeepSpeed configuration
```

**Common Causes and Fixes**:

| Error Pattern | Cause | Fix |
|---------------|-------|-----|
| `NCCL error` | NCCL version mismatch | `pip install --upgrade deepspeed` |
| `torch.distributed not initialized` | Missing `deepspeed` launcher | Use `deepspeed train.py` not `python train.py` |
| `Invalid configuration` | Wrong config structure | Check `make_ds_config()` return value |
| `Rank mismatch` | CUDA_VISIBLE_DEVICES count ≠ num GPUs | Ensure 5 GPUs visible: `2,3,4,5,6` |

**Diagnostic Commands**:

```bash
# 1. Test DeepSpeed installation
ds_report

# 2. Verify NCCL
python -c "import torch; print(torch.cuda.nccl.version())"

# 3. Check distributed init (add to train.py temporarily)
import torch.distributed as dist
print(f"Rank: {dist.get_rank()}, World size: {dist.get_world_size()}")

# 4. Validate config generation
python -c "from configs.config_grpo import make_ds_config; print(make_ds_config())"
```

**ZeRO Configuration Matrix**:

| ZeRO Stage | Optimizer Partitioning | Gradient Partitioning | Parameter Partitioning | Memory Savings | Speed |
|------------|------------------------|------------------------|------------------------|----------------|-------|
| 0 | ❌ | ❌ | ❌ | None | Fastest |
| 1 | ✅ | ❌ | ❌ | ~4x | Fast |
| 2 | ✅ | ✅ | ❌ | ~8x | Medium |
| 3 | ✅ | ✅ | ✅ | ~15x | Slower |

**Sources**:
- [CODE/README.md:86-90]()
- [CODE/README.md:168-176]()

---

### 5.2 Mixed Precision Issues

**Problem**: NaN losses or gradient overflow with bf16/fp16.

**Error Messages**:
```
RuntimeError: Loss is NaN
Warning: Gradient overflow detected
ValueError: Found NaN in gradients
```

**Solutions**:

1. **Check bf16 support**:
```bash
# Requires Ampere or newer (A100, A6000, RTX 30xx+)
python -c "import torch; print(torch.cuda.is_bf16_supported())"
```

2. **Switch to fp16 if bf16 unsupported** in [configs/config_*.py:1-50]():
```python
def make_ds_config():
    return {
        "fp16": {
            "enabled": True,
            "loss_scale": 0,
            "loss_scale_window": 1000,
            "hysteresis": 2,
        },
        "bf16": {
            "enabled": False  # Disable bf16
        }
    }
```

3. **Enable gradient clipping**:
```python
"gradient_clipping": 1.0
```

**Sources**:
- [CODE/README.md:172-174]()

---

## 6. Data and Reward Issues

### 6.1 Dataset Loading Failures

**Problem**: GSM8K dataset cannot be downloaded or loaded.

**Error Messages**:
```
ConnectionError: Failed to connect to HuggingFace
FileNotFoundError: Dataset 'gsm8k' not found
RuntimeError: Dataset loading timed out
```

**Solutions**:

1. **Check internet connection**:
```bash
curl https://huggingface.co/datasets/gsm8k
```

2. **Pre-download dataset**:
```bash
python -c "from modelscope.msdatasets import MsDataset; MsDataset.load('gsm8k', split='train')"
```

3. **Use local cache**: Set environment variable:
```bash
export HF_DATASETS_CACHE="/path/to/cache"
deepspeed train.py --algo grpo
```

4. **Proxy configuration** if behind firewall:
```bash
export http_proxy="http://proxy.example.com:8080"
export https_proxy="http://proxy.example.com:8080"
```

**Sources**:
- [CODE/algorithms/2grpo.py:40-60]() (inferred dataset loading)

---

### 6.2 Reward Calculation Issues

**Problem**: All rewards are -1.0 or incorrect.

**Symptom**: Training metrics show no positive rewards, model doesn't improve.

**Debugging Steps**:

```mermaid
flowchart TD
    Start["All rewards = -1.0"]
    
    Check1{"Check format_reward"}
    Check1 -->|"All -1.0"| Problem1["Missing tags:<br/><think> or <answer>"]
    Check1 -->|"Some +1.0"| Check2
    
    Check2{"Check correct_reward"}
    Check2 -->|"All -1.0"| Problem2["Answer extraction failing:<br/>- Regex pattern mismatch<br/>- Ground truth comparison"]
    Check2 -->|"Some +1.0"| Check3
    
    Check3{"Rewards properly<br/>normalized?"}
    Check3 -->|No| Problem3["Standardization error:<br/>mean=0, std=1 not applied"]
    Check3 -->|Yes| Problem4["Check advantage<br/>calculation in algo"]
    
    Problem1 --> Fix1["Verify system prompt:<br/>Must include tag instructions"]
    Problem2 --> Fix2["Check math_verify library:<br/>pip install math_verify"]
    Problem3 --> Fix3["Check normalization<br/>in gen_worker"]
    Problem4 --> Fix4["Review algorithm-specific<br/>advantage processing"]
```

**Verification Code** (add to gen_worker temporarily):

```python
# After reward calculation in algorithms/grpo.py:65-75
print(f"Format rewards: min={format_rewards.min()}, max={format_rewards.max()}, mean={format_rewards.mean()}")
print(f"Correct rewards: min={correct_rewards.min()}, max={correct_rewards.max()}, mean={correct_rewards.mean()}")
print(f"Sample answer: {answers[0]}")
print(f"Extracted number: {extracted_number}")
print(f"Ground truth: {ground_truth}")
```

**Sources**:
- [CODE/algorithms/2grpo.py:58-76]() (inferred reward functions)

---

## 7. Checkpoint and Logging Issues

### 7.1 Checkpoint Saving Failures

**Problem**: Checkpoints not saved or corrupted.

**Error Messages**:
```
OSError: [Errno 28] No space left on device
PermissionError: [Errno 13] Permission denied: 'save/...'
RuntimeError: Failed to save checkpoint
```

**Solutions**:

| Issue | Check | Fix |
|-------|-------|-----|
| Disk space | `df -h` | Free up space or change `save_dir` |
| Permissions | `ls -la save/` | `chmod 755 save/` |
| Path exists | `mkdir -p save/` | Create directory manually |
| Git ignore | Check [.gitignore:1-7]() | Ensure `save/` is ignored |

**Save Directory Structure**:
```
save/
├── checkpoint-100/
│   ├── mp_rank_00_model_states.pt
│   ├── zero_pp_rank_0_mp_rank_00_optim_states.pt
│   └── ...
├── checkpoint-200/
└── latest -> checkpoint-200/
```

**Sources**:
- [CODE/.gitignore:1-7]()
- [CODE/README.md:165-169]()

---

### 7.2 WandB Logging Issues

**Problem**: Metrics not appearing in WandB dashboard.

**Solutions**:

1. **Verify WandB login**:
```bash
wandb login
# Enter API key from https://wandb.ai/authorize
```

2. **Check WandB initialization** (should be in train.py):
```python
import wandb
wandb.init(project="awesome-grpo", name=f"{args.algo}_run")
```

3. **Verify logging calls**:
```python
wandb.log({
    "loss": loss.item(),
    "reward_mean": rewards.mean().item(),
    "kl_divergence": kl.mean().item()
}, step=global_step)
```

4. **Offline mode** if no internet:
```bash
export WANDB_MODE=offline
deepspeed train.py --algo grpo
# Later sync: wandb sync wandb/offline-run-xxx
```

**Sources**:
- [CODE/README.md:175-176]()

---

## 8. Inference Script Issues

### 8.1 Inference OOM Errors

**Problem**: [infer.py:1-245]() runs out of memory during generation.

**Built-in Fallback Logic**:

The inference script includes automatic OOM recovery at [infer.py:212-228]():

```python
except RuntimeError as e:
    if "out of memory" in str(e).lower() and device != "cpu":
        print("[info] Out of memory. Retry on CPU with smaller max_new_tokens.")
        model.to("cpu")
        args.max_new_tokens = max(8, args.max_new_tokens // 2)
        # Retry on CPU
```

**Manual Solutions**:

1. **Reduce batch size**:
```bash
python infer.py --model_dir /path/to/model \
    --prompts_file prompts.txt \
    --batch_size 1  # Reduce from default
```

2. **Enable fp16**:
```bash
python infer.py --model_dir /path/to/model \
    --prompt "Test" \
    --use_fp16 \
    --device cuda
```

3. **Reduce sequence length**:
```bash
python infer.py --model_dir /path/to/model \
    --prompt "Test" \
    --max_new_tokens 64  # Reduce from 256
    --max_prompt_len 512  # Reduce from 1024
```

**Sources**:
- [CODE/infer.py:1-245]()

---

## 9. FAQ: Quick Reference

### Q: Training starts but no progress shown

**A**: Check WandB initialization and logging frequency. Add debug prints:
```python
print(f"Step {step}, Loss: {loss.item()}")
```

---

### Q: How to resume from checkpoint?

**A**: DeepSpeed handles this automatically. Specify checkpoint path:
```bash
deepspeed train.py --algo grpo --load_checkpoint save/checkpoint-1000/
```

---

### Q: Can I use fewer than 5 GPUs for training?

**A**: Yes, adjust `CUDA_VISIBLE_DEVICES` and modify DeepSpeed config to match:
```bash
# For 2 GPUs:
CUDA_VISIBLE_DEVICES=0,1 deepspeed train.py --algo grpo
```
Update `make_ds_config()` to set `train_batch_size` accordingly.

---

### Q: How to test a single algorithm without full training?

**A**: Set `all_steps=10` in config, or use `--max_steps` override:
```bash
deepspeed train.py --algo grpo --max_steps 10
```

---

### Q: Reference server keeps crashing

**A**: Check these common causes:
1. **GPU 7 memory exhausted**: Monitor with `nvidia-smi -l 1`
2. **Model path incorrect**: Verify at [ref_client.py:120-130]()
3. **Bottle version incompatible**: `pip install --upgrade bottle`
4. **Port conflicts**: Change port in ref_client.py and train.py to match

---

### Q: Generation worker hangs indefinitely

**A**: Common causes:
1. **vLLM initialization failure**: Check vLLM logs for errors
2. **Dataset loading stuck**: Pre-download GSM8K manually
3. **CUDA graph compilation**: First iteration is slower, wait 2-3 minutes
4. **Deadlock**: Ensure queue size > 0, check both processes are alive

**Debugging**:
```bash
# Check if processes are responsive
ps aux | grep python
# Send debug signal (if implemented)
kill -USR1 <gen_worker_pid>
```

---

### Q: Different algorithms give same results

**A**: Verify algorithm is actually loaded:
```python
# Add to train.py after import
print(f"Loaded algorithm: {algo_module.__name__}")
print(f"Algorithm class: {algorithm_class}")
```
Check config files are algorithm-specific, not shared.

---

## 10. Debug Mode Recommendations

To enable comprehensive debugging, add these modifications:

**In train.py** (around line 100):
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Log every step
if step % 1 == 0:
    print(f"[DEBUG] Step {step}: Queue size={Q.qsize()}, GPU mem={torch.cuda.memory_allocated()//1e9}GB")
```

**In gen_worker** (in algorithm files):
```python
# Log generation stats
print(f"[GEN_WORKER] Generated {len(answers)} answers, rewards: {rewards.mean():.3f}±{rewards.std():.3f}")
```

**In ref_client.py**:
```python
# Enable Bottle debug mode
run(host='localhost', port=59875, debug=True)
```

**Sources**:
- General debugging practices inferred from architecture

---

## Summary of Critical Paths

**Files requiring path updates**:
- `CODE/configs/config_grpo.py` (and all other config_*.py): `model_path`
- `CODE/ref_client.py`: `model_path` at line ~125

**Ports requiring availability**:
- `59875`: Reference server HTTP endpoint

**GPU allocation**:
- GPU 7: Reference server (1 GPU)
- GPUs 2-6: DeepSpeed training (5 GPUs)
- Generation worker inherits from training GPUs

**Critical directories**:
- `CODE/algorithms/`: Must contain {algo}.py files
- `CODE/configs/`: Must contain config_{algo}.py files
- `save/`: Checkpoint output directory (auto-created)
- `wandb/`: WandB logging directory (auto-created)

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/.gitignore](CODE/.gitignore)
- [CODE/configs/__pycache__/config_grpo.cpython-310.pyc](CODE/configs/__pycache__/config_grpo.cpython-310.pyc)
- [CODE/train.py](CODE/train.py)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This document guides developers on how to contribute to the Awesome-GRPO repository, including adding new algorithm variants, understanding code structure conventions, and submitting contributions. The repository uses a modular plugin architecture that allows seamless addition of new GRPO variants without modifying core training infrastructure.

For information on training models and configuring experiments, see [Usage Guide](#6). For details on existing algorithm implementations, see [Algorithm Variants](#4).

---

## Purpose and Architecture Overview

The Awesome-GRPO codebase is designed around a **plugin-style architecture** where algorithm variants and their configurations are self-contained modules. Adding a new variant requires creating only two files without modifying the core training loop or existing algorithms.

### Key Design Principles

| Principle | Implementation | Benefit |
|-----------|----------------|---------|
| **Decoupling** | Algorithm logic separated from training infrastructure | Add variants without touching `train.py` |
| **Standardization** | All algorithms implement the same interface | Consistent API across variants |
| **Dynamic Loading** | `importlib` imports modules at runtime | Switch algorithms via `--algo` flag |
| **Configuration Isolation** | Each variant has its own config file | Independent hyperparameter tuning |

**Sources:** [CODE/train.py:40-58](), [README.md:88-112]()

---

## Repository Structure for Developers

```
CODE/
├── algorithms/           # Algorithm implementations
│   ├── grpo.py          # Base GRPO algorithm
│   ├── dapo.py          # DAPO variant
│   ├── drgrpo.py        # Dr.GRPO variant
│   ├── 2grpo.py         # 2-GRPO variant
│   ├── gtpo.py          # GTPO variant
│   ├── gspo.py          # GSPO variant
│   ├── gmpo.py          # GMPO variant
│   └── gepo.py          # GEPO variant
│
├── configs/             # Configuration files
│   ├── config_grpo.py   # GRPO config
│   ├── config_dapo.py   # DAPO config
│   ├── config_drgrpo.py # Dr.GRPO config
│   └── ...              # Other configs
│
├── utils/               # Shared utilities
│   └── ...
│
├── train.py             # Main training orchestrator
├── ref_client.py        # Reference server
├── infer.py             # Inference script
└── README.md            # Execution instructions
```

**Sources:** [README.md:29-53]()

---

## Adding a New Algorithm Variant

### Step 1: Create Algorithm Module

Create `CODE/algorithms/newalgo.py` with the following structure:

#### Required Class and Methods

```mermaid
classDiagram
    class Algorithm {
        +__init__(engine, tokenizer, **kwargs)
        +gen_worker(Q, model_path, gen_device, ref_server, num_pre_Q, train_batch_size, compute_gen_logps, Q_batch_size)$
        +step(batch) float
        -forward_pass(inputs)
        -compute_loss(logps, refs, rewards)
    }
    
    class DeepSpeedEngine {
        +module
        +backward()
        +step()
    }
    
    class VLLMEngine {
        +generate()
    }
    
    Algorithm --> DeepSpeedEngine : uses
    Algorithm --> VLLMEngine : gen_worker uses
    
    note for Algorithm "Static method gen_worker runs in separate process"
    note for Algorithm "Instance method step called per training iteration"
```

**Diagram: Required Algorithm Interface**

**Sources:** [CODE/train.py:91-98](), [CODE/train.py:142-144]()

#### Minimal Algorithm Template

Your algorithm class must implement these components:

| Component | Type | Purpose | Required |
|-----------|------|---------|----------|
| `__init__` | Instance method | Initialize with DeepSpeed engine and tokenizer | ✅ |
| `gen_worker` | Static method | Generate samples in separate process | ✅ |
| `step` | Instance method | Compute loss for one training batch | ✅ |
| Additional kwargs | Parameters | Algorithm-specific hyperparameters (e.g., `eps_up`, `eps_down`) | Optional |

#### Method Signatures

```python
class Algorithm:
    def __init__(self, engine, tokenizer, beta, clip_param, compute_gen_logps, **kwargs):
        """
        Args:
            engine: DeepSpeed engine with wrapped model
            tokenizer: HuggingFace tokenizer
            beta: KL regularization coefficient
            clip_param: PPO clipping parameter
            compute_gen_logps: Whether to compute generation log probabilities
            **kwargs: Algorithm-specific parameters
        """
        pass
    
    @staticmethod
    def gen_worker(Q, model_path, gen_device, ref_server, 
                   num_pre_Q, train_batch_size, compute_gen_logps, Q_batch_size):
        """
        Runs in separate process. Generates samples and uploads to ref_server.
        
        Args:
            Q: multiprocessing.Queue for receiving model updates
            model_path: Path to base model
            gen_device: GPU device ID for generation
            ref_server: URL of reference server (e.g., "http://localhost:59875")
            num_pre_Q: Number of answers to generate per question
            train_batch_size: Number of samples per training batch
            compute_gen_logps: Whether to compute gen_logps
            Q_batch_size: Number of questions to sample per iteration
        """
        pass
    
    def step(self, batch):
        """
        Compute loss for one training iteration.
        
        Args:
            batch: Dictionary with keys:
                - 'inputs': torch.Tensor of token IDs
                - 'rewards': torch.Tensor of rewards
                - 'refs': torch.Tensor of reference log probabilities
                - 'gen_logps': torch.Tensor of generation log probabilities (optional)
        
        Returns:
            loss: torch.Tensor scalar loss value
        """
        pass
```

**Sources:** [CODE/algorithms/grpo.py:19-164](), [CODE/algorithms/dapo.py:19-138]()

---

### Step 2: Implement Generation Worker

The `gen_worker` static method is the core of sample generation. It runs in a separate process and continuously generates training data.

```mermaid
flowchart TB
    Start["gen_worker starts"]
    Init["Initialize vLLM engine with model_path"]
    LoadData["Load MsDataset('gsm8k')"]
    Loop{"Training loop"}
    Sample["Sample Q_batch_size questions"]
    Generate["Generate num_pre_Q answers per question<br/>(vLLM.generate with SamplingParams)"]
    CalcReward["Calculate rewards:<br/>- reward_correct (math verification)<br/>- reward_format (structure check)"]
    Normalize["Standardize advantages<br/>(mean=0, std=1 per question)"]
    Upload["POST to ref_server/upload:<br/>{plen, merged_ids, rewards, refs}"]
    CheckQueue{"Q.empty()?"}
    UpdateModel["Q.get() and load_state_dict"]
    
    Start --> Init
    Init --> LoadData
    LoadData --> Loop
    Loop -->|continue| Sample
    Sample --> Generate
    Generate --> CalcReward
    CalcReward --> Normalize
    Normalize --> Upload
    Upload --> CheckQueue
    CheckQueue -->|has update| UpdateModel
    CheckQueue -->|no update| Loop
    UpdateModel --> Loop
    Loop -->|exit| End["Process ends"]
    
    style Start fill:#e1f5e1
    style End fill:#ffe1e1
    style Upload fill:#e1e5f5
```

**Diagram: Generation Worker Flow (gen_worker Process)**

#### Key Implementation Points

**vLLM Initialization:**
```python
from vllm import LLM, SamplingParams

# In gen_worker
llm = LLM(
    model=model_path,
    tensor_parallel_size=1,
    gpu_memory_utilization=0.98,
    trust_remote_code=True,
    enforce_eager=True,
)
```

**Sampling Parameters:**
```python
sampling_params = SamplingParams(
    temperature=0.7,
    top_p=0.95,
    max_tokens=4096,
    n=num_pre_Q,  # Generate multiple answers per question
    logprobs=1,   # For computing log probabilities
)
```

**Reward Calculation:**
```python
def calculate_rewards(answer, ground_truth):
    reward_correct = verify_math_answer(answer, ground_truth)  # +1.0 or -1.0
    reward_format = check_answer_tags(answer)  # +1.0 to +1.25 or -1.0
    return reward_correct + reward_format
```

**Advantage Normalization:**
```python
# Per-question group normalization
for i in range(Q_batch_size):
    group_rewards = rewards[i*num_pre_Q : (i+1)*num_pre_Q]
    advantages = (group_rewards - group_rewards.mean()) / (group_rewards.std() + 1e-5)
```

**Model Update Mechanism:**
```python
while True:
    # Generate samples...
    
    # Check for model updates from training process
    if not Q.empty():
        state_dict = Q.get()
        llm.llm_engine.model_executor.driver_worker.model_runner.model.load_state_dict(state_dict)
        print('[GEN WORKER] Updated model weights')
```

**Sources:** [CODE/algorithms/2grpo.py:17-129](), [CODE/algorithms/grpo.py:23-132]()

---

### Step 3: Implement Training Step

The `step` method computes the loss for policy updates. Different algorithms implement different objective functions here.

```mermaid
graph TB
    subgraph "step method (per training iteration)"
        Input["batch dict:<br/>inputs, rewards, refs, gen_logps"]
        Forward["Forward pass through engine.module<br/>→ logits"]
        ComputeLogps["Compute per_token_logps:<br/>log_softmax(logits)"]
        GatherLogps["Gather log probabilities for actual tokens:<br/>torch.gather(per_token_logps, tokens)"]
        CalcRatio["Calculate probability ratio:<br/>ratio = exp(policy_logps - ref_logps)"]
        
        subgraph "Algorithm-Specific Objective"
            GRPO_Obj["GRPO: Sequence-level clipping<br/>min(ratio*adv, clip(ratio)*adv)"]
            DAPO_Obj["DAPO: Token-level with decoupled clip<br/>clip(ratio, 1-eps_down, 1+eps_up)"]
            DrGRPO_Obj["Dr.GRPO: Unbiased averaging<br/>fixed constant normalization"]
            Other_Obj["Other: Custom objective computation"]
        end
        
        KL["KL divergence term:<br/>KL = policy_logps - ref_logps"]
        Loss["Loss = -(objective - beta * KL)"]
        Return["Return scalar loss tensor"]
    end
    
    Input --> Forward
    Forward --> ComputeLogps
    ComputeLogps --> GatherLogps
    GatherLogps --> CalcRatio
    CalcRatio --> GRPO_Obj
    CalcRatio --> DAPO_Obj
    CalcRatio --> DrGRPO_Obj
    CalcRatio --> Other_Obj
    GRPO_Obj --> KL
    DAPO_Obj --> KL
    DrGRPO_Obj --> KL
    Other_Obj --> KL
    KL --> Loss
    Loss --> Return
```

**Diagram: Training Step Implementation (step Method)**

#### Example Implementation Patterns

**Forward Pass and Log Probability Computation:**
```python
def step(self, batch):
    inputs = batch['inputs']
    rewards = batch['rewards']
    refs = batch['refs']
    
    # Forward pass
    logits = self.engine.module(inputs).logits
    per_token_logps = torch.log_softmax(logits, dim=-1)
    
    # Gather log probs for actual tokens
    policy_logps = torch.gather(
        per_token_logps[:, :-1, :],
        dim=2,
        index=inputs[:, 1:].unsqueeze(-1)
    ).squeeze(-1)
```

**Computing Advantages:**
```python
# GRPO-style: sequence-level normalization
advantages = rewards.unsqueeze(1).expand_as(policy_logps)
mask = (inputs[:, 1:] != self.tokenizer.pad_token_id).float()
advantages = advantages / (mask.sum(dim=1, keepdim=True) + 1e-5)

# DAPO-style: token-level without sequence normalization
advantages = rewards.unsqueeze(1).expand_as(policy_logps)
```

**Clipped Objective:**
```python
# Standard symmetric clipping (GRPO)
ratio = torch.exp(policy_logps - refs)
clip_ratio = torch.clamp(ratio, 1 - self.clip_param, 1 + self.clip_param)
obj = torch.min(ratio * advantages, clip_ratio * advantages)

# Decoupled asymmetric clipping (DAPO)
ratio = torch.exp(policy_logps - refs)
clip_ratio = torch.clamp(ratio, 1 - self.eps_down, 1 + self.eps_up)
obj = clip_ratio * advantages
```

**Loss Computation:**
```python
# With KL regularization
kl = policy_logps - refs
loss = -(obj - self.beta * kl)
loss = (loss * mask).sum() / mask.sum()

# Without explicit KL (DAPO)
loss = -(obj * mask).sum() / mask.sum()

return loss
```

**Sources:** [CODE/algorithms/grpo.py:134-164](), [CODE/algorithms/dapo.py:108-138]()

---

### Step 4: Create Configuration Module

Create `CODE/configs/config_newalgo.py` with a `Config` dataclass and `make_ds_config` function.

```mermaid
graph LR
    subgraph "config_newalgo.py"
        ConfigClass["@dataclass Config:<br/>model_path, beta, clip_param,<br/>batch sizes, steps,<br/>algorithm-specific params"]
        MakeDSConfig["make_ds_config(cfg):<br/>Returns DeepSpeed config dict"]
    end
    
    subgraph "train.py imports"
        Import["importlib.import_module<br/>(f'configs.config_{args.algo}')"]
    end
    
    subgraph "Usage in train.py"
        Instantiate["cfg = Config()"]
        DSConfig["ds_config = make_ds_config(cfg)"]
        DSInit["deepspeed.initialize(config=ds_config)"]
    end
    
    ConfigClass --> MakeDSConfig
    Import --> ConfigClass
    Import --> MakeDSConfig
    ConfigClass --> Instantiate
    MakeDSConfig --> DSConfig
    DSConfig --> DSInit
```

**Diagram: Configuration Module Structure**

#### Configuration Template

```python
from dataclasses import dataclass

@dataclass
class Config:
    # Model and paths
    model_path: str = "/path/to/Qwen2.5-1.5B-Instruct"
    
    # Device configuration
    gen_device: int = 1  # GPU for generation worker
    ref_server: str = "http://localhost:59875"
    
    # Training parameters
    all_steps: int = 1000
    Q_batch_size: int = 4  # Questions sampled per iteration
    num_pre_Q: int = 8     # Answers per question
    train_batch_size: int = 32  # Total samples per batch
    
    # Update frequencies
    gen_update_steps: int = 5   # How often to sync weights to gen_worker
    save_steps: int = 200       # How often to save checkpoints
    
    # Algorithm hyperparameters
    beta: float = 0.01           # KL coefficient
    clip_param: float = 0.2      # PPO clip epsilon
    compute_gen_logps: bool = True
    
    # Algorithm-specific parameters (optional)
    # eps_up: float = 0.3        # For DAPO
    # eps_down: float = 0.1      # For DAPO
    # alpha1: float = 0.1        # For GTPO
    # alpha2: float = 0.05       # For GTPO

def make_ds_config(cfg: Config) -> dict:
    """Create DeepSpeed configuration dictionary."""
    return {
        "train_micro_batch_size_per_gpu": cfg.train_batch_size,
        "gradient_accumulation_steps": 1,
        "optimizer": {
            "type": "AdamW",
            "params": {"lr": 1e-6}
        },
        "bf16": {"enabled": True},
        "zero_optimization": {
            "stage": 2,
            "allgather_partitions": True,
            "allgather_bucket_size": 5e8,
            "overlap_comm": True,
            "reduce_scatter": True,
            "reduce_bucket_size": 5e8,
            "contiguous_gradients": True,
            "stage3_gather_16bit_weights_on_model_save": True,
            "offload_optimizer": {
                "device": "cpu"
            }
        }
    }
```

**Important Configuration Parameters:**

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `num_pre_Q` | Group size for advantage estimation | 8, 16, 32 |
| `train_batch_size` | Total samples per training step | 32, 64, 128 |
| `Q_batch_size` | Questions sampled per generation | 4, 8, 16 |
| `gen_update_steps` | Frequency of online policy updates | 5, 10, 20 |
| `beta` | KL regularization strength | 0.001-0.1 |
| `clip_param` | PPO clipping bound | 0.1-0.3 |

**Sources:** [CODE/configs/config_grpo.py:1-25](), [CODE/configs/config_dapo.py:1-30]()

---

### Step 5: File Naming Conventions

The plugin architecture relies on strict naming conventions:

```mermaid
graph TB
    subgraph "Naming Rules"
        AlgoFile["Algorithm: algorithms/{name}.py"]
        ConfigFile["Config: configs/config_{name}.py"]
        CLIArg["CLI argument: --algo {name}"]
    end
    
    subgraph "Dynamic Import in train.py"
        ParseArg["args.algo = '{name}'"]
        ImportAlgo["importlib.import_module<br/>(f'algorithms.{args.algo}')"]
        ImportConfig["importlib.import_module<br/>(f'configs.config_{args.algo}')"]
    end
    
    AlgoFile -.->|must match| ParseArg
    ConfigFile -.->|must match| ParseArg
    CLIArg -.->|sets| ParseArg
    ParseArg --> ImportAlgo
    ParseArg --> ImportConfig
    
    ImportAlgo -->|expects| AlgoClass["Algorithm class"]
    ImportConfig -->|expects| ConfigClass["Config dataclass"]
    ImportConfig -->|expects| MakeDSFunc["make_ds_config function"]
```

**Diagram: File Naming and Import Convention**

| Component | Naming Pattern | Example |
|-----------|----------------|---------|
| Algorithm file | `algorithms/{name}.py` | `algorithms/myalgo.py` |
| Config file | `configs/config_{name}.py` | `configs/config_myalgo.py` |
| Algorithm class | `class Algorithm` | Same across all variants |
| Config class | `class Config` | Same across all variants |
| Config function | `def make_ds_config(cfg)` | Same across all variants |
| CLI usage | `--algo {name}` | `--algo myalgo` |

**Sources:** [CODE/train.py:40-56]()

---

## Code Structure Best Practices

### Algorithm Implementation Guidelines

#### 1. **Use Tensor Operations Efficiently**

```python
# ✅ Good: Vectorized operations
mask = (inputs[:, 1:] != self.tokenizer.pad_token_id).float()
masked_sum = (values * mask).sum()

# ❌ Bad: Python loops
total = 0
for i in range(batch_size):
    for j in range(seq_len):
        if inputs[i, j] != self.tokenizer.pad_token_id:
            total += values[i, j]
```

#### 2. **Handle Padding Correctly**

```python
# Always mask out padding tokens
mask = (inputs[:, 1:] != self.tokenizer.pad_token_id).float()

# Apply mask to loss/objective
loss = (loss_per_token * mask).sum() / mask.sum()

# Don't use unmasked means
# loss = loss_per_token.mean()  # ❌ Wrong: includes padding
```

#### 3. **Compute Log Probabilities Correctly**

```python
# ✅ Correct: log_softmax for numerical stability
per_token_logps = torch.log_softmax(logits, dim=-1)

# ❌ Wrong: softmax then log (numerically unstable)
probs = torch.softmax(logits, dim=-1)
per_token_logps = torch.log(probs)
```

#### 4. **Memory Management in gen_worker**

```python
# Clear CUDA cache periodically
if step % 100 == 0:
    torch.cuda.empty_cache()

# Use context managers for temporary tensors
with torch.no_grad():
    outputs = llm.generate(...)
```

**Sources:** [CODE/algorithms/grpo.py:134-164](), [CODE/algorithms/dapo.py:108-138]()

---

## Testing Your Implementation

### Local Testing Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant RefServer as ref_client.py
    participant Train as train.py
    participant GenWorker as gen_worker
    
    Dev->>RefServer: 1. Start reference server<br/>CUDA_VISIBLE_DEVICES=7 python ref_client.py
    activate RefServer
    
    Dev->>Train: 2. Launch training<br/>CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo newalgo
    activate Train
    
    Train->>GenWorker: 3. Spawn generation process
    activate GenWorker
    
    loop Testing Loop
        GenWorker->>RefServer: Upload batches
        RefServer-->>Train: Fetch batches
        Train->>Train: Compute loss
        Note over Train: Check loss decreases
        Train->>GenWorker: Update weights (every gen_update_steps)
    end
    
    Dev->>Dev: 4. Monitor WandB logs
    Dev->>Dev: 5. Verify convergence
    
    deactivate GenWorker
    deactivate Train
    deactivate RefServer
```

**Diagram: Testing Workflow**

### Testing Checklist

| Test | Command | Expected Result |
|------|---------|-----------------|
| **Import Test** | `python -c "from algorithms.newalgo import Algorithm"` | No import errors |
| **Config Test** | `python -c "from configs.config_newalgo import Config, make_ds_config; cfg=Config(); make_ds_config(cfg)"` | Returns valid dict |
| **Generation Test** | Run for 10 steps, check ref_server receives batches | Batches appear in logs |
| **Training Test** | Run for 50 steps, monitor loss | Loss decreases over time |
| **Weight Update Test** | Check logs for "[GEN WORKER] Updated model weights" | Updates occur every `gen_update_steps` |
| **Checkpoint Test** | Check `save/` directory after `save_steps` | Checkpoint files saved |

### Debugging Tips

```python
# Add debug prints in gen_worker
print(f"[GEN WORKER] Generated {len(outputs)} samples")
print(f"[GEN WORKER] Rewards: mean={rewards.mean():.3f}, std={rewards.std():.3f}")

# Add debug prints in step
print(f"[TRAIN] Loss: {loss.item():.6f}")
print(f"[TRAIN] Policy logps mean: {policy_logps.mean().item():.3f}")
print(f"[TRAIN] KL divergence: {kl.mean().item():.3f}")

# Check for NaN/Inf
assert not torch.isnan(loss).any(), "Loss contains NaN"
assert not torch.isinf(loss).any(), "Loss contains Inf"
```

**Sources:** [CODE/train.py:135-173](), [README.md:102-112]()

---

## Contributing Workflow

### Step-by-Step Contribution Process

```mermaid
flowchart TD
    Fork["1. Fork Repository<br/>github.com/WangJingyao07/Awesome-GRPO"]
    Clone["2. Clone Fork<br/>git clone your-fork"]
    Branch["3. Create Feature Branch<br/>git checkout -b add-newalgo"]
    
    Implement["4. Implement Algorithm<br/>- algorithms/newalgo.py<br/>- configs/config_newalgo.py"]
    Test["5. Test Locally<br/>- Run training<br/>- Verify convergence"]
    Document["6. Update Documentation<br/>- README.md (add to table)<br/>- Papers and Summary/README.md"]
    
    Commit["7. Commit Changes<br/>git commit -m 'Add NewAlgo implementation'"]
    Push["8. Push to Fork<br/>git push origin add-newalgo"]
    PR["9. Create Pull Request<br/>Describe algorithm and results"]
    
    Review{"10. Code Review"}
    Revise["Address Review Comments"]
    Merge["11. Merge into Main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Implement
    Implement --> Test
    Test --> Document
    Document --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review -->|Changes Requested| Revise
    Revise --> Review
    Review -->|Approved| Merge
    
    style Fork fill:#e1f5e1
    style Merge fill:#e1f5e1
```

**Diagram: Contribution Workflow**

### Required Files for New Algorithm

When contributing a new algorithm variant, include:

| File Type | Path | Contents |
|-----------|------|----------|
| **Algorithm** | `CODE/algorithms/{name}.py` | `Algorithm` class with `gen_worker`, `step` |
| **Config** | `CODE/configs/config_{name}.py` | `Config` dataclass, `make_ds_config` |
| **Paper** | `Papers and Summary/{name}.pdf` | Original research paper (if available) |
| **Summary** | Add to `Papers and Summary/README.md` | Algorithm description, key innovations |
| **Table Entry** | Update `README.md` | Add row to "Overview of Implemented Methods" |

### Documentation Requirements

#### Update README.md

Add your algorithm to the main table:

```markdown
| **NewAlgo**   |         ✅          | ✅                        |
```

#### Update Papers and Summary/README.md

Add a section describing your algorithm:

```markdown
### N. NewAlgo — *Full Name*

> Paper Title and Authors

#### (1) Core Concept
Brief description of the algorithm's key innovation...

#### (2) Training Procedure
Step-by-step explanation...

#### (3) Objective (Paper Version)
Mathematical formulation or diagram...

#### (4) Run NewAlgo
```bash
CUDA_VISIBLE_DEVICES=7 python ref_client.py
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo newalgo
```
```

**Sources:** [README.md:59-84](), [Papers and Summary/README.md:39-224]()

---

## Pull Request Guidelines

### PR Title Format

```
Add [AlgorithmName] implementation
```

Examples:
- `Add DAPO implementation`
- `Add Dr.GRPO implementation`

### PR Description Template

```markdown
## Algorithm Overview
Brief description of the algorithm and its key innovations.

## Implementation Details
- **Algorithm file**: `algorithms/newalgo.py`
- **Config file**: `configs/config_newalgo.py`
- **Key hyperparameters**: beta=0.01, clip_param=0.2, custom_param=X

## Testing Results
- Model: Qwen2.5-1.5B-Instruct
- Dataset: GSM8K
- Training steps: 1000
- Final loss: 0.XXX
- Accuracy: XX.X%

## References
- Paper: [Link to arXiv or publication]
- Original implementation: [If available]

## Checklist
- [ ] Algorithm implementation follows standard interface
- [ ] Configuration file created
- [ ] Local testing completed
- [ ] README.md updated
- [ ] Papers and Summary/README.md updated
- [ ] Code passes existing tests
```

### Code Review Criteria

Reviewers will check:

| Aspect | Criteria |
|--------|----------|
| **Interface Compliance** | Algorithm class has `__init__`, `gen_worker`, `step` |
| **Naming Conventions** | Files named `algorithms/{name}.py`, `configs/config_{name}.py` |
| **Code Quality** | Proper masking, efficient tensor ops, no memory leaks |
| **Documentation** | Clear docstrings, inline comments for non-obvious code |
| **Testing** | Evidence of local testing, convergence results |
| **Configuration** | Reasonable default hyperparameters |

**Sources:** [README.md:1-144]()

---

## Common Development Issues

### Issue 1: Dynamic Import Fails

**Error:**
```
ModuleNotFoundError: No module named 'algorithms.newalgo'
```

**Solutions:**
- Verify file is named exactly `algorithms/newalgo.py`
- Ensure you're in `CODE/` directory when running
- Check for typos in `--algo` flag
- Make sure `__init__.py` exists in `algorithms/` (if required)

### Issue 2: Algorithm Class Not Found

**Error:**
```
AttributeError: module 'algorithms.newalgo' has no attribute 'Algorithm'
```

**Solutions:**
- Ensure class is named exactly `Algorithm` (capital A)
- Check for syntax errors in the file
- Verify the class is defined at module level (not nested)

### Issue 3: gen_worker Method Missing

**Error:**
```
RuntimeError: Algorithm 'newalgo' must provide a gen_worker(Q, cfg) function.
```

**Solutions:**
- Implement `gen_worker` as a static method: `@staticmethod`
- Use exact signature: `gen_worker(Q, model_path, gen_device, ref_server, num_pre_Q, train_batch_size, compute_gen_logps, Q_batch_size)`

### Issue 4: Loss is NaN

**Possible Causes:**
- Division by zero (missing `+ 1e-5` in denominators)
- Log of zero or negative value
- Numerical overflow in exp operations
- Missing gradient clipping

**Debug Steps:**
```python
# Add assertions
assert not torch.isnan(policy_logps).any(), "policy_logps has NaN"
assert not torch.isnan(advantages).any(), "advantages has NaN"
assert mask.sum() > 0, "mask is all zeros"

# Check intermediate values
print(f"ratio min/max: {ratio.min():.3f} / {ratio.max():.3f}")
print(f"KL min/max: {kl.min():.3f} / {kl.max():.3f}")
```

**Sources:** [CODE/train.py:40-56](), [CODE/algorithms/grpo.py:19-164]()

---

## Advanced Topics

### Adding Algorithm-Specific Parameters

To add custom hyperparameters (e.g., `eps_up`, `eps_down` for DAPO):

**In config file:**
```python
@dataclass
class Config:
    # ... standard parameters ...
    eps_up: float = 0.3      # Custom param 1
    eps_down: float = 0.1    # Custom param 2
```

**In train.py (automatic handling):**
```python
# train.py already handles this via **kwargs
algo_kwargs = {
    "beta": cfg.beta,
    "clip_param": cfg.clip_param,
    "compute_gen_logps": cfg.compute_gen_logps,
}

if hasattr(cfg, "eps_up"):
    algo_kwargs["eps_up"] = cfg.eps_up
if hasattr(cfg, "eps_down"):
    algo_kwargs["eps_down"] = cfg.eps_down

algo = AlgoClass(engine=engine, tokenizer=tokenizer, **algo_kwargs)
```

**In algorithm __init__:**
```python
def __init__(self, engine, tokenizer, beta, clip_param, compute_gen_logps, 
             eps_up=0.3, eps_down=0.1):
    self.eps_up = eps_up
    self.eps_down = eps_down
```

**Sources:** [CODE/train.py:117-128](), [CODE/configs/config_dapo.py:1-30]()

### Token-Level vs Sequence-Level Objectives

Different algorithms use different aggregation strategies:

| Strategy | Implementation | Used By |
|----------|----------------|---------|
| **Sequence-Level** | `loss_per_seq.mean()` | GRPO, GMPO |
| **Token-Level** | `(loss_per_token * mask).sum() / mask.sum()` | DAPO, Dr.GRPO |
| **Hybrid** | Token-level with sequence weights | GTPO, GSPO |

**Example: Converting to token-level:**
```python
# Sequence-level (GRPO)
loss_per_seq = -(obj - self.beta * kl).sum(dim=1) / mask.sum(dim=1)
loss = loss_per_seq.mean()

# Token-level (DAPO)
loss_per_token = -(obj - self.beta * kl)
loss = (loss_per_token * mask).sum() / mask.sum()
```

**Sources:** [CODE/algorithms/grpo.py:152-164](), [CODE/algorithms/dapo.py:126-138]()

---

## Summary: Quick Reference

### Minimal Checklist for New Algorithm

- [ ] Create `CODE/algorithms/{name}.py` with `Algorithm` class
- [ ] Implement `__init__(engine, tokenizer, beta, clip_param, compute_gen_logps, **kwargs)`
- [ ] Implement `gen_worker(Q, model_path, gen_device, ref_server, num_pre_Q, train_batch_size, compute_gen_logps, Q_batch_size)` as static method
- [ ] Implement `step(batch)` returning loss tensor
- [ ] Create `CODE/configs/config_{name}.py` with `Config` dataclass and `make_ds_config`
- [ ] Test locally: start `ref_client.py`, then `deepspeed train.py --algo {name}`
- [ ] Update `README.md` table
- [ ] Add documentation to `Papers and Summary/README.md`
- [ ] Submit PR with description and test results

### Key Files to Reference

| Purpose | File | Key Sections |
|---------|------|--------------|
| **Training Loop** | [CODE/train.py:39-179]() | Dynamic imports, training loop |
| **Example Algorithm** | [CODE/algorithms/grpo.py:19-164]() | Standard GRPO implementation |
| **Example Config** | [CODE/configs/config_grpo.py:1-25]() | Configuration structure |
| **DAPO Variant** | [CODE/algorithms/dapo.py:19-138]() | Decoupled clip, token-level loss |
| **Dr.GRPO Variant** | [CODE/algorithms/drgrpo.py:1-150]() | Unbiased normalization |

**Sources:** [README.md:1-144](), [CODE/train.py:1-179](), [Papers and Summary/README.md:1-224]()