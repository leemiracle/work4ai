<!-- source: DeepWiki mcp.deepwiki.com · repo WangJingyao07/Awesome-GRPO · page 1 Overview · fetched 2026-12-07 -->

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

