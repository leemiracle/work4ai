<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This guide provides step-by-step instructions for setting up the autoresearch environment and running your first training experiment. It covers installing dependencies, preparing data and tokenizer, and executing an initial training run to verify the system is working correctly.

For information about the system architecture and design principles, see [Autoresearch Overview](#1). For detailed documentation of individual components, see [Core Components](#3). For information about how the AI agent operates autonomously, see [Agent Operation](#4).

---

## Prerequisites

Before starting, ensure you have the following:

| Requirement | Specification | Notes |
|------------|---------------|-------|
| **Hardware** | Single NVIDIA GPU | Tested on H100; other GPUs may work but require VRAM ≥40GB |
| **Operating System** | Linux | CUDA-enabled environment required |
| **Python** | 3.10 or higher | Specified in [pyproject.toml:6]() |
| **Package Manager** | [uv](https://docs.astral.sh/uv/) | Astral's fast Python package manager |
| **Git** | Any recent version | For version control and agent branch management |

The system is designed to be self-contained and does not require distributed training infrastructure or complex configuration files.

**Sources:** [README.md:23](), [pyproject.toml:6]()

---

## Setup Overview

The setup process consists of three main stages, each represented by a single command:

**Diagram: Complete Setup Flow**
```mermaid
graph LR
    Start["Start"] --> InstallDeps["1. Install Dependencies<br/>'uv sync'"]
    InstallDeps --> PrepareData["2. Prepare Data<br/>'uv run prepare.py'"]
    PrepareData --> FirstRun["3. First Training Run<br/>'uv run train.py'"]
    FirstRun --> Complete["Ready for<br/>Agent Operation"]
    
    InstallDeps --> PyProject["Reads:<br/>'pyproject.toml'"]
    InstallDeps --> Creates1["Creates:<br/>'uv.lock'<br/>virtual environment"]
    
    PrepareData --> Downloads["Downloads:<br/>HuggingFace dataset"]
    PrepareData --> Creates2["Creates:<br/>'~/.cache/autoresearch/data/'<br/>'~/.cache/autoresearch/tokenizer/'"]
    
    FirstRun --> Reads["Reads:<br/>'train.py'<br/>'prepare.py'"]
    FirstRun --> Creates3["Creates:<br/>'run.log'"]
```

Each stage must be completed in order. The first two stages (`uv sync` and `uv run prepare.py`) are one-time operations, while the third stage (`uv run train.py`) is executed for every experiment.

**Sources:** [README.md:27-38]()

---

## Stage 1: Installing Dependencies

### Step 1.1: Install uv Package Manager

If you don't already have `uv` installed, install it following the [official instructions](https://docs.astral.sh/uv/getting-started/installation/):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Step 1.2: Sync Dependencies

From the repository root directory, run:

```bash
uv sync
```

This command:
- Reads dependency specifications from [pyproject.toml]()
- Creates a virtual environment (typically `.venv/`)
- Installs all required packages with exact versions
- Generates `uv.lock` for reproducible builds

### Dependency Details

The [pyproject.toml:7-17]() file specifies the following key dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.9.1 | PyTorch deep learning framework |
| `rustbpe` | ≥0.1.0 | Fast BPE tokenizer training |
| `tiktoken` | ≥0.11.0 | Tokenizer encoding utilities |
| `numpy` | ≥2.2.6 | Numerical operations |
| `pandas` | ≥2.3.3 | Data manipulation (for results analysis) |
| `matplotlib` | ≥3.10.8 | Visualization (for analysis notebook) |
| `kernels` | ≥0.11.7 | Custom CUDA kernels |

PyTorch is specifically sourced from the `pytorch-cu128` index ([pyproject.toml:19-27]()), ensuring CUDA 12.8 compatibility.

### Verification

After `uv sync` completes, verify the installation:

```bash
uv run python -c "import torch; print(f'PyTorch {torch.__version__}, CUDA available: {torch.cuda.is_available()}')"
```

Expected output:
```
PyTorch 2.9.1, CUDA available: True
```

**Sources:** [README.md:27-31](), [pyproject.toml:1-28]()

---

## Stage 2: Data Preparation

### Step 2.1: Run prepare.py

Execute the data preparation script:

```bash
uv run prepare.py
```

This is a **one-time operation** that takes approximately 2 minutes ([README.md:33]()). It performs two critical tasks:

1. **Downloads training data** from HuggingFace.
2. **Trains a BPE tokenizer** on the downloaded data.

**Diagram: Data Preparation Pipeline**
```mermaid
graph TB
    PrepareScript["'prepare.py'"]
    
    PrepareScript --> Task1["Task 1:<br/>Download Data Shards"]
    PrepareScript --> Task2["Task 2:<br/>Train BPE Tokenizer"]
    
    Task1 --> HF["HuggingFace<br/>Dataset"]
    HF --> Shards["Parquet Files"]
    Shards --> DataCache["'~/.cache/autoresearch/data/'"]
    
    Task2 --> Uses["Uses:<br/>Training shards"]
    Uses --> BPE["BPE Training<br/>'rustbpe' library"]
    BPE --> TokFiles["'tokenizer.pkl'<br/>'token_bytes.pt'"]
    TokFiles --> TokCache["'~/.cache/autoresearch/tokenizer/'"]
```

### Why This Step is Critical

The data preparation step creates **immutable artifacts** that all experiments share:

- **Fixed data split**: Managed by `prepare.py` utilities ([README.md:13]()).
- **Fixed tokenizer**: All experiments use the same vocabulary and encoding.
- **Fixed evaluation**: The `evaluate_bpb()` function in `prepare.py` uses these artifacts.

This ensures that performance differences between experiments reflect genuine model improvements rather than evaluation inconsistencies. See [Fair Comparison Philosophy](#5.3) for more details.

**Sources:** [README.md:13](), [README.md:33-34]()

---

## Stage 3: Running Your First Experiment

### Step 3.1: Execute train.py

Run a single training experiment:

```bash
uv run train.py
```

This command will:
1. Load the trained tokenizer from cache.
2. Initialize the GPT model with default architecture.
3. Train for exactly **5 minutes** ([README.md:17]()).
4. Evaluate performance using `evaluate_bpb()` from `prepare.py`.
5. Write results to `run.log`.

**Diagram: First Training Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant TrainPy["'train.py'"]
    participant PreparePy["'prepare.py'"]
    participant Cache["'~/.cache/autoresearch/'"]
    
    User->>Shell: "uv run train.py"
    Shell->>TrainPy: Execute script
    
    TrainPy->>PreparePy: Import "evaluate_bpb()"
    TrainPy->>PreparePy: Import "make_dataloader()"
    
    TrainPy->>Cache: Load "tokenizer.pkl"
    TrainPy->>Cache: Load data shards
    
    TrainPy->>TrainPy: Initialize GPT model
    TrainPy->>TrainPy: Initialize MuonAdamW optimizer
    
    rect rgb(245, 245, 245)
        Note over TrainPy: Training Loop (5 minutes)
        loop Until 300 seconds elapsed
            TrainPy->>TrainPy: Forward pass
            TrainPy->>TrainPy: Backward pass
            TrainPy->>TrainPy: Optimizer step
        end
    end
    
    TrainPy->>PreparePy: Call "evaluate_bpb()"
    PreparePy-->>TrainPy: Return "val_bpb"
    
    TrainPy->>User: Output metrics to console & log
```

### Expected Behavior

- **Training Duration**: Fixed 5-minute time budget (wall clock), excluding startup/compilation ([README.md:17]()).
- **Metric**: **val_bpb** (validation bits per byte) — lower is better ([README.md:17]()).
- **VRAM**: Peak VRAM is tracked as a soft constraint ([README.md:64]()).

### Verification Checklist

After your first training run, verify:

- ✅ `run.log` exists and contains metrics.
- ✅ `val_bpb` is reported.
- ✅ Training completed in approximately 5 minutes (excluding startup).
- ✅ No CUDA out-of-memory errors.

**Sources:** [README.md:17](), [README.md:36-38](), [README.md:63-66]()

---

## System State After Setup

Once all three stages are complete, your system is ready for autonomous agent operation:

**Diagram: System State After Complete Setup**
```mermaid
graph TB
    subgraph "Repository Files"
        ReadOnly["<b>IMMUTABLE (read-only)</b><br/>'prepare.py'<br/>'pyproject.toml'<br/>'program.md'"]
        
        Mutable["<b>MUTABLE (agent modifies)</b><br/>'train.py'"]
    end
    
    subgraph "Python Environment"
        VirtualEnv["'.venv/'<br/>Python 3.10+<br/>PyTorch 2.9.1 + CUDA 12.8"]
    end
    
    ReadOnly -.->|"Agent reads"| AgentReady["<b>Ready for Agent</b>"]
    Mutable -.->|"Agent modifies"| AgentReady
    VirtualEnv -.->|"Python runtime"| AgentReady
```

**Sources:** [README.md:53-59]()

---

## Next Steps

With setup complete, you can proceed to:

1. **Review program.md**: Understand the baseline instructions provided to the agent ([README.md:15]()).
2. **Start the autonomous research loop**: Instruct an AI agent (Claude/Codex) to read `program.md` and begin experiments ([README.md:42-48]()).

For detailed guidance on these steps, see [Running Your First Experiment](#2.3).

**Sources:** [README.md:15](), [README.md:42-48]()

---

