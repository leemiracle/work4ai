# Page: Autoresearch Overview

# Autoresearch Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [program.md](program.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the autoresearch system, an autonomous AI research framework for machine learning experimentation. Autoresearch enables AI agents to conduct overnight experiments on a small but real LLM training setup, autonomously modifying code, running experiments, and deciding which changes to keep based on performance improvements. [README.md:1-19]()

This page covers the fundamental architecture, core concepts, and design principles. For detailed setup instructions, see [Getting Started](#2). For component-level documentation, see [Core Components](#3). For information on how agents operate, see [Agent Operation](#4).

**Sources:** [README.md:1-19]()

## What is Autoresearch?

Autoresearch is a framework that inverts the traditional ML research workflow. Instead of humans writing code and running experiments, an AI agent autonomously: [README.md:7-17]()

1.  Reads research objectives from `program.md` [README.md:15]()
2.  Modifies `train.py` to implement experimental ideas [README.md:14]()
3.  Runs training for exactly 5 minutes [README.md:17]()
4.  Extracts the `val_bpb` metric from logs [program.md:58-61]()
5.  Decides whether to keep or discard the change [program.md:103-104]()
6.  Logs all attempts to `results.tsv` [program.md:66-78]()
7.  Repeats indefinitely (~12 experiments per hour) [README.md:64]()

The human's role shifts from writing code to writing the "research org code" in `program.md`—the instructions that guide the agent's research direction. [README.md:7]() Overnight runs produce approximately 100 experiments, with all results logged for post-hoc analysis. [README.md:64]()

**Sources:** [README.md:7-17](), [README.md:44-65](), [program.md:58-104]()

## System Architecture Overview

### Three-Layer Design

```mermaid
graph TB
    subgraph HumanLayer["Human Layer"]
        PM["program.md<br/>(Research Objectives)"]
    end
    
    subgraph AgentLayer["Agent Layer"]
        AGENT["AI Agent<br/>(Claude/Codex)"]
        DECISION{"val_bpb<br/>Improved?"}
    end
    
    subgraph InfrastructureLayer["Infrastructure Layer"]
        PREPARE["prepare.py<br/>(Immutable)"]
        TRAIN["train.py<br/>(Mutable)"]
        CACHE["~/.cache/autoresearch/<br/>(Data & Tokenizer)"]
    end
    
    subgraph Outputs["Results & Tracking"]
        GIT["Git Commits<br/>(Keep Frontier)"]
        RESULTS["results.tsv<br/>(All Attempts)"]
    end
    
    PM -->|"Guides"| AGENT
    AGENT -->|"Reads Constants"| PREPARE
    AGENT -->|"Modifies"| TRAIN
    
    PREPARE -->|"One-Time Setup"| CACHE
    CACHE -->|"Provides Data"| TRAIN
    PREPARE -->|"Provides evaluate_bpb()"| TRAIN
    
    TRAIN -->|"Runs 5 Minutes"| DECISION
    DECISION -->|"Yes: Keep"| GIT
    DECISION -->|"No: Discard"| AGENT
    DECISION -->|"Log All"| RESULTS
```

**Diagram: Three-Layer Architecture with Code Entities**

The system separates concerns across three immutable boundaries: [README.md:11-17]()

| Layer | Files | Modification Policy | Purpose |
| :--- | :--- | :--- | :--- |
| **Human** | `program.md` | Human edits | Define research objectives and agent instructions [README.md:15]() |
| **Agent** | AI executor | Autonomous operation | Read objectives, propose changes, make decisions [program.md:94-112]() |
| **Infrastructure** | `prepare.py` (immutable)<br/>`train.py` (mutable) | `prepare.py`: never modified<br/>`train.py`: agent modifies | Fixed evaluation harness and experimental sandbox [README.md:13-14]() |

**Sources:** [README.md:11-17](), [README.md:54-59](), [program.md:94-112]()

### File Roles and Responsibilities

```mermaid
graph LR
    subgraph FixedInfrastructure["Fixed Infrastructure (Immutable)"]
        PREP["prepare.py"]
        PREP_CONST["Constants:<br/>MAX_SEQ_LEN<br/>TIME_BUDGET<br/>EVAL_TOKENS"]
        PREP_DATA["make_dataloader()"]
        PREP_EVAL["evaluate_bpb()"]
        PREP_TOK["Tokenizer class"]
        
        PREP --> PREP_CONST
        PREP --> PREP_DATA
        PREP --> PREP_EVAL
        PREP --> PREP_TOK
    end
    
    subgraph MutableCode["Experimental Code (Agent Modifies)"]
        TRAIN["train.py"]
        TRAIN_MODEL["GPT class<br/>CausalSelfAttention<br/>MLP"]
        TRAIN_OPT["MuonAdamW optimizer"]
        TRAIN_LOOP["Training loop<br/>LR scheduling"]
        TRAIN_HYPER["Hyperparameters:<br/>DEPTH, WINDOW_PATTERN<br/>TOTAL_BATCH_SIZE, etc."]
        
        TRAIN --> TRAIN_MODEL
        TRAIN --> TRAIN_OPT
        TRAIN --> TRAIN_LOOP
        TRAIN --> TRAIN_HYPER
    end
    
    subgraph GuideLayer["Research Direction (Human Edits)"]
        PROG["program.md"]
        PROG_OBJ["Research objectives"]
        PROG_PROC["Agent procedures"]
        PROG_CTX["Context & examples"]
        
        PROG --> PROG_OBJ
        PROG --> PROG_PROC
        PROG --> PROG_CTX
    end
    
    PREP_CONST -.."Constrains".-> TRAIN
    PREP_DATA -.."Provides".-> TRAIN_LOOP
    PREP_EVAL -.."Evaluates".-> TRAIN
    PREP_TOK -.."Encodes".-> TRAIN_LOOP
    
    PROG -.."Guides".-> TRAIN
```

**Diagram: File Structure and Code Entity Mapping**

| File | Modification Policy | Key Entities | Purpose |
| :--- | :--- | :--- | :--- |
| `prepare.py` | **Never modified** | `MAX_SEQ_LEN`, `TIME_BUDGET`, `make_dataloader()`, `evaluate_bpb()`, `Tokenizer` | Ensures fair comparison across experiments [README.md:13]() |
| `train.py` | **Agent modifies** | `GPT`, `CausalSelfAttention`, `MLP`, `MuonAdamW`, training loop, `DEPTH`, `WINDOW_PATTERN` | The experimental sandbox where all changes happen [README.md:14]() |
| `program.md` | **Human edits** | Research objectives, agent instructions, context | The "research org code" that guides agent behavior [README.md:15]() |
| `pyproject.toml` | **Fixed** | Dependencies: `torch`, `tiktoken`, `rustbpe`, etc. | Minimal dependency set [README.md:58]() |

**Sources:** [README.md:11-17](), [README.md:54-59](), [README.md:63-66]()

## The Autonomous Research Loop

```mermaid
stateDiagram-v2
    [*] --> Setup: "Human creates<br/>autoresearch/&lt;tag&gt; branch"
    Setup --> Baseline: "uv run train.py<br/>(Initial baseline)"
    Baseline --> Loop: "Agent enters autonomous mode"
    
    Loop --> Idea: "Read program.md<br/>Generate experiment idea"
    Idea --> Edit: "Modify train.py"
    Edit --> Commit: "git commit -m '...'<br/>(Description of change)"
    Commit --> Run: "uv run train.py > run.log 2>&1<br/>(5-minute time budget)"
    Run --> Extract: "grep '^val_bpb:' run.log"
    
    Extract --> Compare: "Compare to previous best"
    Compare --> Keep: "val_bpb improved<br/>(Lower is better)"
    Compare --> Discard: "val_bpb not improved"
    Compare --> Crash: "Empty grep output<br/>(Training crashed)"
    
    Keep --> LogKeep: "Append to results.tsv<br/>status=keep"
    Discard --> LogDiscard: "Append to results.tsv<br/>status=discard<br/>git reset HEAD~1"
    Crash --> LogCrash: "Append to results.tsv<br/>status=crash, val_bpb=0.0<br/>git reset HEAD~1"
    
    LogKeep --> Loop: "~12 experiments/hour<br/>~100 experiments overnight"
    LogDiscard --> Loop
    LogCrash --> Loop
    
    Loop --> [*]: "Human stops agent"
```

**Diagram: Autonomous Research Loop State Machine**

The loop runs continuously without human intervention. [program.md:112]() Each iteration takes approximately 5 minutes of training plus overhead for compilation, logging, and git operations. [program.md:108]() This yields roughly 12 experiments per hour and 100 experiments during an 8-hour overnight run. [README.md:64]()

**Sources:** [README.md:7](), [README.md:64](), [program.md:94-112]()

## Key Design Principles

### 1. Fixed Time Budget

Training runs for exactly **5 minutes** (300 seconds) of wall-clock time, excluding startup and compilation. [README.md:17]() This is enforced in the training loop via the `TIME_BUDGET` constant from `prepare.py`. [README.md:13]()

**Rationale:**

*   **Fair comparison:** All experiments are directly comparable regardless of model size, batch size, or architecture changes [README.md:64]()
*   **Platform optimization:** Autoresearch finds the most optimal model for your specific hardware within the time budget [README.md:64]()
*   **Predictable throughput:** Enables reliable estimation of experiments per hour (~12) and overnight runs (~100) [README.md:64]()

**Trade-off:** Results are platform-specific and not directly comparable across different hardware (H100 vs RTX 4090, etc.) [README.md:64]()

**Sources:** [README.md:17](), [README.md:64]()

### 2. Single Metric: val\_bpb

The sole optimization target is `val_bpb` (validation bits per byte), extracted via `grep '^val_bpb:' run.log`. [program.md:61]() This metric is:

*   **Vocab-size independent:** Allows fair comparison when agent changes tokenizer or vocabulary [README.md:17]()
*   **Lower is better:** Measures compression quality of the model [README.md:17]()
*   **Fixed evaluation:** Computed by immutable `evaluate_bpb()` in `prepare.py` on a fixed set of validation tokens [program.md:31]()

**Secondary constraints:**

*   `peak_vram_mb`: Soft constraint to avoid OOM crashes [program.md:35]()
*   Code simplicity: Prefer simpler implementations when performance is similar [program.md:37]()

**Sources:** [README.md:17](), [program.md:31-37]()

### 3. Single File Modification

The agent modifies **only** `train.py`. [README.md:63]() This design:

*   **Keeps scope manageable:** Agent doesn't need to reason about complex multi-file changes [README.md:63]()
*   **Makes diffs reviewable:** Each experiment is one commit with changes to a single file [README.md:63]()
*   **Prevents infrastructure drift:** `prepare.py` remains fixed, ensuring `evaluate_bpb()` never changes [README.md:13]()

Everything in `train.py` is fair game:

*   Model architecture (`GPT`, `CausalSelfAttention`, `MLP`) [README.md:14]()
*   Optimizer (`MuonAdamW` or alternatives) [README.md:14]()
*   Hyperparameters (`DEPTH`, `WINDOW_PATTERN`, `TOTAL_BATCH_SIZE`, learning rates) [README.md:14]()
*   Training loop logic (gradient accumulation, LR scheduling) [README.md:14]()

**Sources:** [README.md:14](), [README.md:63]()

### 4. Minimal Dependencies

The system is self-contained with minimal external dependencies defined in `pyproject.toml`. [README.md:65-66]()

| Dependency | Purpose |
| :--- | :--- |
| `torch` (CUDA 12.8) | Model training and GPU acceleration [README.md:23]() |
| `tiktoken` | BPE tokenizer utilities [README.md:65]() |
| `rustbpe` | Fast BPE training [README.md:65]() |
| `uv` | Project and dependency management [README.md:23]() |

No distributed training frameworks, no complex configuration systems, no external experiment tracking. One GPU, one file, one metric. [README.md:65]()

**Sources:** [README.md:23](), [README.md:65-66]()

## System Workflow

The complete autoresearch workflow proceeds in phases:

### Phase 1: One-Time Setup

```bash
uv sync                # Install dependencies
uv run prepare.py      # Download data, train tokenizer (~2 minutes)
```

[README.md:31-34]()

Creates `~/.cache/autoresearch/` containing data shards and a tokenizer. [program.md:15]()

### Phase 2: Baseline Establishment

```bash
uv run train.py        # Manual baseline run (~5 minutes)
```

[README.md:37]()

Establishes the initial `val_bpb` to beat. [program.md:39]()

### Phase 3: Autonomous Operation

```
# Prompt the agent:
"Hi have a look at program.md and let's kick off a new experiment!"
```

[README.md:47]()

The agent runs the research loop indefinitely, logging to `results.tsv`. [program.md:94-112]()

### Phase 4: Analysis

Analysis of `results.tsv` and git history allows humans to interpret the research progress. [program.md:66-88]()

**Sources:** [README.md:23-51](), [program.md:15-112]()

## Intended Use Cases

Autoresearch is designed for: [README.md:7]()

1.  **Overnight experimentation:** Run ~100 experiments while you sleep [README.md:114]()
2.  **Architecture search:** Explore model design space (attention patterns, layer types, etc.) [program.md:33]()
3.  **Hyperparameter tuning:** Find optimal learning rates, batch sizes, depths [program.md:33]()
4.  **Optimizer comparison:** Test variants of MuonAdamW or alternative optimizers [program.md:33]()
5.  **Research org optimization:** Iterate on `program.md` to improve agent efficiency [README.md:7]()

Autoresearch is **not** designed for:

*   Multi-GPU distributed training (single GPU only) [README.md:65]()
*   Long training runs (fixed 5-minute budget) [README.md:64]()
*   Human-in-the-loop experiments (fully autonomous) [program.md:112]()
*   Cross-platform result comparison (platform-specific optimization) [README.md:64]()

**Sources:** [README.md:7](), [README.md:64-66](), [README.md:114](), [program.md:33-112]()

## Platform Requirements

| Requirement | Specification |
| :--- | :--- |
| **GPU** | Single NVIDIA GPU (tested on H100) [README.md:23]() |
| **Python** | 3.10+ [README.md:23]() |
| **Package Manager** | `uv` (Astral's package manager) [README.md:23]() |
| **CUDA** | 12.8 (PyTorch requirement) [README.md:23]() |

For platform adaptations (MacOS, Windows RTX, etc.), see [Platform Adaptation and Forks](#8.4). [README.md:69-81]()

**Sources:** [README.md:23](), [README.md:67-88]()

## Next Steps

*   **System Architecture:** Detailed breakdown of the three-layer architecture. See [System Architecture](#1.1).
*   **Key Design Principles:** Deep dive into the constraints and philosophies of the system. See [Key Design Principles](#1.2).
*   **New users:** Start with [Getting Started](#2) for installation and first experiment.
*   **Understanding components:** See [Core Components](#3) for detailed file documentation.
*   **Running experiments:** See [Agent Operation](#4) for autonomous loop details.

**Sources:** [README.md:21-51]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prepare.py](prepare.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the **autoresearch** system architecture. It covers the three-layer separation between human-driven strategy, agent-driven execution, and the underlying immutable infrastructure. The system is designed as a "closed-loop" research environment where an AI agent iteratively modifies a single file (`train.py`) to minimize a specific metric (`val_bpb`) within a fixed time budget.

## Component Overview

The architecture is divided into three distinct layers: the **Human Layer** (strategy), the **Agent Layer** (execution), and the **Infrastructure Layer** (fixed environment).

```mermaid
graph TB
    subgraph "Human Layer (Strategy)"
        Program["program.md<br/>'Research Org Code'"]
    end
    
    subgraph "Agent Layer (Autonomous Executor)"
        Agent["AI Agent<br/>(Claude/Codex/etc.)"]
        Results["results.tsv<br/>Experiment Log"]
        Git["Git Branch<br/>Optimization Frontier"]
    end
    
    subgraph "Infrastructure Layer (Immutable)"
        Prepare["prepare.py<br/>Data & Eval Harness"]
        PyProject["pyproject.toml<br/>Environment Lock"]
        Cache["~/.cache/autoresearch/<br/>Tokenized Data & BPE"]
    end
    
    subgraph "Research Code (Mutable)"
        Train["train.py<br/>Model, Optimizer,<br/>& Training Loop"]
    end

    Program -->|Guides| Agent
    Agent -->|Modifies| Train
    Agent -->|Executes| Train
    Train -->|Imports| Prepare
    Train -->|Reads| Cache
    Train -->|Outputs Metrics| Agent
    Agent -->|Logs| Results
    Agent -->|Commits/Resets| Git
```

**Component Responsibilities:**

| Component | Role | File Path | Modifiable By |
| :--- | :--- | :--- | :--- |
| **Strategy** | Instructions and experiment protocols | `program.md` | Human |
| **Infrastructure** | Data loading, tokenization, and `evaluate_bpb` | `prepare.py` | Fixed |
| **Research Core** | Model architecture, optimizer, and training loop | `train.py` | Agent |
| **Metric Log** | Tabular history of all attempts (success/fail) | `results.tsv` | Agent |
| **Frontier** | Version control tracking the current "best" code | Git | Agent |

**Sources:** [README.md:11-15](), [README.md:52-59](), [program.md:7-15]()

## The Three-Layer Architecture

### 1. Human Layer (`program.md`)
The human acts as the "Director of Research," writing the `program.md` file. This file does not contain model code; instead, it contains the **meta-code** for the research organization. It defines how the agent should think, how it should handle errors, and the specific protocol for logging results.

- **Role:** Sets the research direction and operational constraints [program.md:7-10]().
- **Key Entity:** The "Skill" or "Research Org Code" [README.md:50]().

### 2. Agent Layer (Autonomous Executor)
The agent (typically a Large Language Model with tool-use capabilities) follows the instructions in `program.md` to run an infinite loop of experimentation.

- **Research Loop:** Propose change -> Modify `train.py` -> Commit -> Run -> Evaluate -> Keep/Discard [program.md:90-114]().
- **Decision Logic:** If `val_bpb` improves, the commit is kept; otherwise, the agent performs `git reset --hard HEAD~1` to return to the previous known-best state [program.md:103-108]().

### 3. Infrastructure Layer (`prepare.py` & `train.py` constants)
The infrastructure provides the "physics" of the research world. It is strictly immutable to ensure that the agent cannot "cheat" by modifying the evaluation metric or the data.

- **Fixed Constraints:** `TIME_BUDGET` (300s), `MAX_SEQ_LEN` (2048), and `EVAL_TOKENS` [prepare.py:30-32]().
- **Evaluation:** The `evaluate_bpb` function calculates Bits Per Byte, a vocab-size independent metric [prepare.py:148-200]().

**Sources:** [README.md:63-65](), [prepare.py:27-32](), [program.md:25-31]()

## Code Entity Interaction Diagram

The following diagram bridges the natural language concepts of "Training" and "Evaluation" to the specific Python entities and file paths.

```mermaid
sequenceDiagram
    participant A["Agent (Claude/Codex)"]
    participant T["train.py (Mutable)"]
    participant P["prepare.py (Immutable)"]
    participant D["Data (~/.cache/...)"]

    Note over A,D: Start of Autonomous Iteration
    A->>T: Edits GPTConfig or MLP/Attention classes
    A->>T: Executes 'uv run train.py'
    
    activate T
    T->>P: from prepare import make_dataloader, evaluate_bpb
    T->>P: make_dataloader(split="train")
    P->>D: Reads .parquet shards
    D-->>T: Yields (x, y) tensors
    
    Note over T: Training Loop for TIME_BUDGET (300s)
    T->>T: optimizer.step() [Muon + AdamW]
    
    T->>P: evaluate_bpb(model, tokenizer)
    activate P
    P->>D: Reads VAL_SHARD (shard_06542)
    P->>P: Calculates CrossEntropy / log(2) / Bytes
    P-->>T: Returns val_bpb (float)
    deactivate P
    
    T-->>A: Prints "val_bpb: 0.XXXX" to stdout
    deactivate T
    
    Note over A: Decision Logic
    A->>A: Is val_bpb < previous_best?
    alt Improved
        A->>A: Keep Git Commit
    else Regressed/Crashed
        A->>A: git reset --hard HEAD~1
    end
```

**Key Code Entities:**
- `GPTConfig`: Dataclass defining the model width, depth, and heads [train.py:32-40]().
- `Muon`: The optimizer used for internal 2D parameters [train.py:357-428]().
- `evaluate_bpb`: The core evaluation function that must remain untouched [prepare.py:148-200]().
- `TIME_BUDGET`: The wall-clock limit (5 minutes) enforced in the training loop [train.py:604-605]().

**Sources:** [train.py:26-27](), [train.py:32-40](), [train.py:604-614](), [prepare.py:148-200]()

## Data Flow and Evaluation Logic

The primary metric, `val_bpb` (Validation Bits Per Byte), is the architectural anchor of the system. Unlike Loss or Perplexity, BPB is independent of the `VOCAB_SIZE` chosen by the agent, allowing for fair comparison of architectural changes that include tokenizer modifications.

### Data Preparation Flow

```mermaid
graph LR
    subgraph "One-Time Setup (prepare.py)"
        HF["HuggingFace (climbmix)"] -->|Download| Shards["6543 Parquet Shards"]
        Shards -->|Train BPE| Tokenizer["tokenizer.pkl (tiktoken)"]
        Shards -->|Byte Count| TokenBytes["token_bytes.pt"]
    end

    subgraph "Training Execution (train.py)"
        Shards -->|shards 0-6541| TrainLoader["make_dataloader('train')"]
        Shards -->|shard 6542| ValLoader["evaluate_bpb()"]
    end

    Tokenizer --> TrainLoader
    TokenBytes --> ValLoader
```

1.  **Tokenizer Training:** Uses `rustbpe` to train a BPE tokenizer on the training shards [prepare.py:161-163]().
2.  **Byte Mapping:** A tensor `token_bytes.pt` is created, mapping every token ID to its length in UTF-8 bytes [prepare.py:185-195]().
3.  **BPB Calculation:** Inside `evaluate_bpb`, the total cross-entropy loss is divided by the total number of bytes represented by the tokens, then converted to base-2 (bits) [prepare.py:148-200]().

### The Training Loop Invariant
The training loop in `train.py` is designed to be self-terminating based on time rather than steps:

```python
# From train.py
if step > 10 and total_training_time >= TIME_BUDGET:
    break
```
[train.py:604-605]()

This ensures that whether the agent implements a tiny, fast model or a massive, slow model, it only has 5 minutes to extract as much learning as possible from the data.

**Sources:** [prepare.py:45](), [prepare.py:161-163](), [prepare.py:185-200](), [train.py:604-605]()

## System Constraints and Protections

To maintain the integrity of the autonomous research, the following constraints are baked into the architecture:

- **Single-GPU Focus:** The code is optimized for a single NVIDIA GPU using `torch.compile` and Flash Attention 3 [train.py:21-25](), [train.py:534]().
- **Memory Management:** The system uses `expandable_segments` and aggressive `gc.collect()` to prevent fragmentation during the infinite loop [train.py:8-11](), [train.py:476]().
- **Mutable Scope:** The agent is explicitly instructed via `program.md` that it may only edit `train.py`. Any attempt to modify `prepare.py` is considered a protocol violation [program.md:25-31]().

**Sources:** [train.py:8-11](), [train.py:21-25](), [program.md:25-31]()

---

# Page: Key Design Principles

# Key Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [program.md](program.md)

</details>



This document explains the core design decisions that enable `autoresearch` to function as an autonomous research system. These principles define **what the agent can and cannot modify**, **how experiments are compared fairly**, and **why the system is architected with specific constraints**.

For the overall system architecture and component interaction, see [System Architecture](). For details on individual components, see [Core Components](). For how these principles affect agent operation, see [Agent Operation]().

---

## Purpose and Scope

The `autoresearch` system is built on a foundation of **hard constraints** and **soft guidelines** that together enable autonomous experimentation while ensuring meaningful, comparable results. The design philosophy prioritizes:

1.  **Fair comparison** across all experiments.
2.  **Autonomous operation** without human intervention.
3.  **Rapid iteration** (multiple experiments per hour).
4.  **Simplicity** in both architecture and experiment tracking.

These principles manifest as explicit constraints in the codebase, documented primarily in [README.md:61-66]() and [program.md:23-38]().

Sources: [README.md:61-66](), [program.md:23-38]()

---

## The Single Modifiable File Constraint

### Design Decision

The agent may **only modify** `train.py`. All other system files are **read-only**.

**Modifiable:**
*   `train.py` — model architecture, optimizer, hyperparameters, training loop [README.md:14-14]().

**Immutable:**
*   `prepare.py` — fixed constants, data pipeline, tokenizer, evaluation harness [README.md:13-13]().
*   `program.md` — agent instructions [README.md:15-15]().
*   `pyproject.toml` — dependency lock [README.md:58-58]().

Sources: [README.md:11-15](), [README.md:63-63](), [program.md:25-31]()

### Rationale

This constraint serves multiple purposes:

| Benefit | Explanation |
| :--- | :--- |
| **Manageable diffs** | Changes are confined to a single file, making Git diffs easy to review [README.md:63-63](). |
| **Clear scope** | Agent knows exactly what it can and cannot touch [program.md:25-31](). |
| **Stable evaluation** | Evaluation harness cannot be accidentally modified [program.md:31-31](). |
| **Simple recovery** | Failed experiments are trivially reverted with `git reset` [program.md:104-104](). |

The constraint is enforced by convention (documented in [program.md:25-31]()), not by technical restrictions. The agent is trusted to follow the rules.

### Mapping Natural Language Goals to Code Entities

```mermaid
graph TB
    subgraph "train.py - MUTABLE [Code Entity]"
        Model["GPT class<br/>(architecture)"]
        Optimizer["MuonAdamW<br/>(hybrid optimizer)"]
        HParams["Hyperparameters<br/>(lr, batch_size, etc)"]
        Loop["Training loop<br/>(schedule, accumulation)"]
    end
    
    subgraph "Immutable Infrastructure [Code Entity]"
        Constants["prepare.py<br/>MAX_SEQ_LEN=2048<br/>TIME_BUDGET=300"]
        Prepare["prepare.py<br/>evaluate_bpb()<br/>make_dataloader()"]
        PyProj["pyproject.toml<br/>torch, numpy, etc"]
    end
    
    Model -->|"Natural Language: Fair game"| Agent["AI Agent"]
    Optimizer -->|"Natural Language: Fair game"| Agent
    HParams -->|"Natural Language: Fair game"| Agent
    Loop -->|"Natural Language: Fair game"| Agent
    
    Constants -.->|"Natural Language: Read only"| Agent
    Prepare -.->|"Natural Language: Read only"| Agent
    PyProj -.->|"Natural Language: Read only"| Agent
    
    Agent -->|"Modifies"| TrainPy["train.py"]
    TrainPy -->|"Imports from"| Prepare
```

Sources: [README.md:13-15](), [program.md:25-31]()

---

## Fixed Time Budget

### Design Decision

All experiments train for exactly **5 minutes** (300 seconds) of wall-clock training time, excluding startup and compilation [README.md:17-17](). This is defined as a constant in the infrastructure layer.

The training loop in `train.py` checks elapsed time and terminates when the budget is exhausted [README.md:64-64]().

Sources: [README.md:17-17](), [README.md:64-64](), [program.md:23-23]()

### Why This Matters

Fixed time budgets enable **apples-to-apples comparison**:

| Variable | Without Fixed Time | With Fixed Time |
| :--- | :--- | :--- |
| Model size | Larger models train slower → fewer steps | All models get same time → fair comparison |
| Batch size | Larger batches → fewer steps | All configurations get 300 seconds |
| Architecture | Complex architectures penalized | Complexity cost is explicit in time usage |

A model that achieves lower `val_bpb` in the same time budget is genuinely better, regardless of model size, batch size, or architectural complexity [README.md:64-64]().

Sources: [README.md:64-64](), [program.md:33-33]()

### Implementation Details

The time budget is measured as **wall-clock training time**:

```mermaid
sequenceDiagram
    participant Agent
    participant Train["train.py"]
    participant Timer["time.perf_counter()"]
    
    Agent->>Train: "uv run train.py"
    Train->>Train: "Startup: imports, compilation"
    Note over Train: "NOT counted in 5-min budget"
    
    Train->>Timer: "t0 = time.perf_counter()"
    loop "Training loop"
        Train->>Train: "Forward pass"
        Train->>Train: "Backward pass"
        Train->>Train: "Optimizer step"
        Train->>Timer: "elapsed = now() - t0"
        alt "elapsed < 300s"
            Train->>Train: "Continue"
        else "elapsed >= 300s"
            Train->>Train: "Break loop"
        end
    end
    
    Train->>Train: "Evaluation phase"
    Note over Train: "NOT counted in 5-min budget"
    Train->>Agent: "Report val_bpb"
```

Sources: [README.md:17-17](), [README.md:64-64]()

---

## Immutable Evaluation Harness

### Design Decision

The evaluation metric `val_bpb` (validation bits per byte) is calculated by the `evaluate_bpb` function in `prepare.py` [README.md:13-13](). This function **cannot be modified** by the agent [program.md:31-31]().

Key properties:
*   Uses fixed validation data [README.md:13-13]().
*   Vocabulary-size-independent metric [README.md:17-17]().
*   Consistent across all experiments [program.md:33-33]().

Sources: [README.md:13-13](), [README.md:17-17](), [program.md:31-31]()

### Why Vocabulary-Size Independence Matters

The BPB (bits per byte) metric is calculated to be independent of vocabulary size because it measures how well the model compresses the **original byte-level data**, not how well it predicts tokens [README.md:17-17](). This enables:

| Experiment Type | Why BPB Works |
| :--- | :--- |
| Change vocab size | Fair comparison — metric doesn't change with vocab [README.md:17-17]() |
| Byte-level model | Can compete directly with subword models |
| Character-level model | Same metric applies |
| Different tokenizers | All measured on same byte-level compression |

Sources: [README.md:17-17](), [program.md:33-33]()

### Evaluation Consistency

```mermaid
graph LR
    subgraph "Every Experiment [train.py]"
        Train1["Experiment 1<br/>GPT-2 style"]
        Train2["Experiment 2<br/>Wider model"]
        Train3["Experiment 3<br/>Different optimizer"]
    end
    
    subgraph "Shared Evaluation [prepare.py]"
        EvalFunc["evaluate_bpb()<br/>prepare.py"]
        ValData["Validation data shards"]
        EvalTokens["EVAL_TOKENS constant"]
    end
    
    Train1 -->|"Calls"| EvalFunc
    Train2 -->|"Calls"| EvalFunc
    Train3 -->|"Calls"| EvalFunc
    
    EvalFunc -->|"Reads"| ValData
    EvalFunc -->|"Processes"| EvalTokens
    
    EvalFunc -->|"Returns"| BPB["val_bpb<br/>Lower is better"]
```

Sources: [README.md:13-13](), [program.md:31-31]()

---

## The Simplicity Criterion

### Design Principle

From [program.md:37-37]():

> **Simplicity criterion**: All else being equal, simpler is better. A small improvement that adds ugly complexity is not worth it. Conversely, removing something and getting equal or better results is a great outcome — that's a simplification win.

This is a **soft constraint** that guides agent decision-making but is not technically enforced.

### Decision Matrix

```mermaid
graph TB
    Experiment["Proposed Change"]
    
    Experiment --> Evaluate{"Measure results"}
    
    Evaluate --> Case1["val_bpb improved<br/>+ code simplified"]
    Evaluate --> Case2["val_bpb improved<br/>+ added complexity"]
    Evaluate --> Case3["val_bpb ~same<br/>+ code simplified"]
    Evaluate --> Case4["val_bpb worse<br/>(any complexity)"]
    
    Case1 -->|"KEEP"| Keep1["Excellent outcome"]
    Case2 -->|"Decide"| Weigh["Weigh gain vs. complexity"]
    Case3 -->|"KEEP"| Keep3["Simplification win"]
    Case4 -->|"DISCARD"| Discard["Revert changes"]
    
    Weigh --> BigGain["Large val_bpb gain"]
    Weigh --> SmallGain["Small val_bpb gain"]
    
    BigGain -->|"KEEP"| Keep2["Worth the complexity"]
    SmallGain -->|"DISCARD"| Discard2["Not worth it"]
```

Sources: [program.md:37-37]()

---

## Dependency Lock

### Constraint

The agent **cannot install new packages** or modify `pyproject.toml` [program.md:30-30](). All experiments must use the existing dependency set.

Sources: [README.md:58-58](), [program.md:30-30]()

### Why This Matters

**Reproducibility:**
*   All experiments run in the same environment.
*   No dependency version drift.
*   Results are comparable across time.

**Simplicity:**
*   No dependency management overhead [README.md:65-65]().
*   Agent focuses on model improvements, not environment setup.

Sources: [README.md:65-65](), [program.md:30-30]()

---

## Soft Constraints

### VRAM Usage

From [program.md:35-35]():
> **VRAM** is a soft constraint. Some increase is acceptable for meaningful val_bpb gains, but it should not blow up dramatically.

This is monitored but not strictly enforced. The metric `peak_vram_mb` is logged in `results.tsv` to track memory usage [program.md:76-76]().

Sources: [program.md:35-35](), [program.md:76-76]()

### Crash Handling

From [program.md:110-110]():
> If a run crashes (OOM, or a bug, or etc.), use your judgment: If it's something dumb and easy to fix (e.g. a typo, a missing import), fix it and re-run. If the idea itself is fundamentally broken, just skip it, log "crash" as the status in the tsv, and move on.

Crashes are **soft failures**:
*   Simple bugs (typos, imports) → fix and retry.
*   Fundamental issues (OOM, architectural problems) → log and skip.
*   Logged as `status=crash` in `results.tsv` [program.md:77-77]().

Sources: [program.md:110-110](), [program.md:77-77]()

---

## Design Principles Summary

### The Core Tradeoff

The system trades **flexibility for validity**:

**What you sacrifice:**
*   Cannot modify evaluation [program.md:31-31]().
*   Cannot change time budget [program.md:23-23]().
*   Cannot install new packages [program.md:30-30]().
*   Cannot modify multiple files [program.md:26-26]().

**What you gain:**
*   All results are comparable [README.md:64-64]().
*   No evaluation hacking.
*   Clean experiment history [program.md:103-104]().
*   Fast iteration (~12 experiments/hour) [README.md:64-64]().
*   Reproducible research.

This design ensures that improvements in `val_bpb` represent **genuine model improvements**, not artifacts of evaluation inconsistency or unfair comparison.

Sources: [README.md:61-66](), [program.md:23-38]()

---

# Page: Getting Started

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

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page covers the initial environment setup required to run `autoresearch` on your system. It explains the `uv` package manager, the dependency configuration in `pyproject.toml`, and the specific PyTorch CUDA 12.8 installation requirement.

## Prerequisites

Autoresearch requires specific hardware and software to operate correctly. The system is designed for **single-GPU operation only**.

### Hardware Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| GPU | Single NVIDIA GPU | Tested on H100; other NVIDIA GPUs supported |
| CUDA | CUDA 12.8 compatible | Required for PyTorch installation |
| VRAM | Varies by configuration | Default config uses ~44GB on H100 |

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10 or higher | Runtime environment [pyproject.toml:6]() |
| uv | Latest stable | Package manager and dependency resolver |
| Git | Any recent version | Version control for experiment tracking |

Sources: [pyproject.toml:6](), [.python-version:1]()

## Package Manager: uv

Autoresearch uses `uv` as its package manager instead of traditional `pip` or `conda`. The `uv` tool provides fast dependency resolution and reproducible virtual environments through a lockfile system [uv.lock:1-19]().

### Installing uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

The project uses `uv` for several reasons:
- **Speed**: Significantly faster dependency resolution than pip.
- **Reproducibility**: The `uv.lock` file ensures exact dependency versions across all research nodes [uv.lock:1-3]().
- **Simplicity**: Single tool handles virtual environments and package installation.
- **PyTorch index support**: Clean handling of PyTorch's custom CUDA indexes via `tool.uv.sources` [pyproject.toml:19-22]().

## Dependency Configuration

The `pyproject.toml` file defines all project dependencies and configuration.

### Dependency Architecture

```mermaid
graph TB
    subgraph "pyproject.toml Configuration"
        TOML["pyproject.toml"]
        META["[project]<br/>name='autoresearch'<br/>requires-python='>=3.10'"]
        DEPS["[project.dependencies]<br/>torch==2.9.1<br/>rustbpe>=0.1.0<br/>kernels>=0.11.7"]
        SRC["[tool.uv.sources]<br/>torch index override"]
        IDX["[[tool.uv.index]]<br/>name='pytorch-cu128'<br/>url='.../whl/cu128'"]
    end
    
    subgraph "Code Entity Mapping"
        TORCH_PKG["torch==2.9.1"]
        BPE_PKG["rustbpe"]
        KERN_PKG["kernels"]
    end

    TOML --> META
    TOML --> DEPS
    TOML --> SRC
    TOML --> IDX
    
    DEPS --> TORCH_PKG
    DEPS --> BPE_PKG
    DEPS --> KERN_PKG
    SRC -.-> TORCH_PKG
    IDX -.-> TORCH_PKG
```
Sources: [pyproject.toml:1-28]()

### Core Dependencies

The project requires specific packages to support the autonomous research loop:

**Deep Learning & Optimization:**
- `torch==2.9.1`: PyTorch with CUDA 12.8 support [pyproject.toml:16]().
- `kernels>=0.11.7`: Optimized CUDA kernels for training [pyproject.toml:8]().

**Data Processing & Tokenization:**
- `rustbpe>=0.1.0`: Fast Rust-based BPE tokenizer training [pyproject.toml:14]().
- `tiktoken>=0.11.0`: Tokenizer utilities [pyproject.toml:15]().
- `pyarrow>=21.0.0`: Parquet file handling for dataset shards [pyproject.toml:12]().
- `numpy>=2.2.6`: Numerical operations [pyproject.toml:10]().

**Analysis & Infrastructure:**
- `pandas>=2.3.3`: Results tracking and `results.tsv` analysis [pyproject.toml:11]().
- `matplotlib>=3.10.8`: Progress visualization [pyproject.toml:9]().
- `requests>=2.32.0`: Dataset downloading [pyproject.toml:13]().

Sources: [pyproject.toml:7-17](), [uv.lock:45-60]()

## PyTorch CUDA 12.8 Requirement

PyTorch with CUDA 12.8 support is not available on the standard PyPI. The project configures `uv` to pull from the official PyTorch wheel index.

### Installation Flow

```mermaid
sequenceDiagram
    participant User
    participant UV as uv Package Manager
    participant PyPI as PyPI Registry
    participant PT as PyTorch CUDA Index
    
    User->>UV: uv sync
    UV->>UV: Parse pyproject.toml
    Note over UV: Resolve dependencies
    UV->>PyPI: Fetch numpy, pandas, rustbpe, etc.
    Note over UV: Identify torch override [tool.uv.sources]
    UV->>PT: Fetch torch==2.9.1 from cu128 index
    PT-->>UV: torch-2.9.1+cu128.whl
    UV->>UV: Create .venv and install
    UV->>User: Done
```
Sources: [pyproject.toml:19-28](), [uv.lock:72]()

The configuration uses three interconnected sections:
1. **Dependency Declaration**: Specifies `torch==2.9.1` [pyproject.toml:16]().
2. **Source Override**: Maps `torch` to the `pytorch-cu128` index [pyproject.toml:19-22]().
3. **Index Definition**: Defines the URL `https://download.pytorch.org/whl/cu128` [pyproject.toml:24-27]().

## Installing and Verifying

### Execution
To install all dependencies and create the virtual environment:
```bash
uv sync
```

### Verification
Verify the installation by checking PyTorch's CUDA status:
```bash
uv run python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}')"
```

Expected output:
- `PyTorch: 2.9.1+cu128`
- `CUDA available: True`
- `CUDA version: 12.8`

### Troubleshooting
- **CUDA False**: Ensure NVIDIA drivers supporting CUDA 12.8 are installed.
- **Python Version**: If your system Python is below 3.10, `uv` will attempt to manage a compatible version automatically based on the `.python-version` file [pyproject.toml:6](), [.python-version:1]().
- **Index Errors**: Ensure you have network access to `download.pytorch.org` as defined in the custom index [pyproject.toml:26]().

Sources: [pyproject.toml:6](), [pyproject.toml:16](), [pyproject.toml:26](), [.python-version:1]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)

</details>



## Purpose and Scope

This page documents the data preparation process in autoresearch, specifically how [`prepare.py`](prepare.py:1-374)() sets up the training environment. Data preparation is a **one-time setup step** that must be completed before running any training experiments.

The preparation process accomplishes three primary tasks:
1.  **Data Acquisition**: Downloads parquet shards from the `climbmix-400b-shuffle` dataset [prepare.py:41-44]().
2.  **Tokenizer Training**: Trains a custom Byte Pair Encoding (BPE) tokenizer using `rustbpe` and converts it to `tiktoken` format [prepare.py:141-182]().
3.  **Infrastructure Provisioning**: Generates the `token_bytes.pt` lookup table used for vocabulary-independent evaluation [prepare.py:184-196]().

**Sources:** [prepare.py:1-10](), [prepare.py:41-44](), [prepare.py:141-196]()

---

## Execution Overview

Running [`prepare.py`](prepare.py)() performs both initial setup and defines the runtime utilities used during the autonomous research loop. The script is considered **infrastructure** and is not modified by the agent.

```bash
# Standard one-time setup
python prepare.py

# Quick test with fewer shards
python prepare.py --num-shards 8
```

The script exports key classes and functions ([`Tokenizer`](prepare.py:198-235)(), [`make_dataloader`](prepare.py:260-321)(), [`evaluate_bpb`](prepare.py:327-349)()) that `train.py` imports to handle data flow and validation.

**Sources:** [prepare.py:5-10](), [prepare.py:198-349]()

---

## Execution Flow

The following diagram illustrates the data flow from remote Hugging Face shards to local serialized artifacts.

```mermaid
graph TB
    [Start] --> [CheckCache]
    [CheckCache] -- "Check CACHE_DIR<br/>'~/.cache/autoresearch/'" --> [CheckShards]
    
    subgraph "Data_Download_Phase"
        [CheckShards] -- "Check DATA_DIR<br/>for existing shards" --> [DownloadNeeded]
        [DownloadNeeded] -- "No" --> [ParallelDL]
        [ParallelDL] -- "download_data()<br/>Pool of 8 workers<br/>5 retries + backoff" --> [DownloadComplete]
        [DownloadComplete] -- "6543 shards ready" --> [CheckTok]
    end
    
    subgraph "Tokenizer_Training_Phase"
        [DownloadNeeded] -- "Yes" --> [CheckTok]
        [CheckTok] -- "Check TOKENIZER_DIR<br/>for tokenizer.pkl" --> [TokExists]
        [TokExists] -- "No" --> [IterateDocs]
        [IterateDocs] -- "text_iterator()<br/>1B chars limit" --> [TrainBPE]
        [TrainBPE] -- "rustbpe.Tokenizer.train()<br/>VOCAB_SIZE=8192" --> [BuildTiktoken]
        [BuildTiktoken] -- "tiktoken.Encoding<br/>+ SPECIAL_TOKENS" --> [SaveTok]
        [SaveTok] -- "Save tokenizer.pkl" --> [BuildBytes]
        [BuildBytes] -- "Build token_bytes.pt<br/>token_id -> byte length" --> [Complete]
    end
    
    [TokExists] -- "Yes" --> [Complete]
    [Complete] -- "Setup complete" --> [End]
```

**Execution Phases:**

| Phase | Primary Function | Logic |
|-------|------------------|-------|
| **Data Download** | [`download_data`](prepare.py:91-113)() | Downloads up to 6543 shards in parallel. Uses `.tmp` files to ensure atomic writes [prepare.py:70-75](). |
| **Tokenizer Training** | [`train_tokenizer`](prepare.py:141-196)() | Learns 8176 merges from the training shards and adds 16 special/reserved tokens [prepare.py:162-169](). |

**Sources:** [prepare.py:57-88](), [prepare.py:119-139](), [prepare.py:141-196]()

---

## Cache Directory Structure

All artifacts are stored in a centralized cache to persist across different experiment branches.

| Path Component | Code Constant | Purpose |
|----------------|---------------|---------|
| `~/.cache/autoresearch/` | [`CACHE_DIR`](prepare.py:38)() | Root for all system-generated data. |
| `.../data/` | [`DATA_DIR`](prepare.py:39)() | Stores `.parquet` shards from Hugging Face. |
| `.../tokenizer/` | [`TOKENIZER_DIR`](prepare.py:40)() | Stores `tokenizer.pkl` and `token_bytes.pt`. |

The validation set is pinned to the very last shard ([`VAL_SHARD = 6542`](prepare.py:43)()) to ensure that no training data leaks into the evaluation metric across different runs [prepare.py:127]().

**Sources:** [prepare.py:38-44](), [prepare.py:127]()

---

## Tokenizer Implementation

The system uses a Byte Pair Encoding (BPE) scheme. It bridges the "Natural Language Space" (raw text) to the "Code Entity Space" (integer tokens used by the GPT model).

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        [RawText] -- "Raw Parquet Text" --> [SplitRegex]
        [SplitRegex] -- "SPLIT_PATTERN<br/>GPT-4 Style Regex" --> [RustBPE]
    end

    subgraph "Code_Entity_Space"
        [RustBPE] -- "rustbpe.Tokenizer" --> [TiktokenEnc]
        [TiktokenEnc] -- "tiktoken.Encoding" --> [TokenBytes]
        [TokenBytes] -- "token_bytes.pt<br/>(torch.Tensor)" --> [GPT_Model]
    end
```

### Configuration
- **Vocabulary Size**: 8192 tokens [prepare.py:45]().
- **Special Tokens**: Includes `<|reserved_0|>` (used as `BOS_TOKEN`) through `<|reserved_3|>` [prepare.py:50-51]().
- **Split Pattern**: A complex regex `SPLIT_PATTERN` that handles contractions, numbers, and whitespace to prevent sub-optimal merges [prepare.py:48]().

### Token Bytes Lookup
A critical component for the `val_bpb` metric is the `token_bytes.pt` file. It maps every token ID back to the number of UTF-8 bytes it represents [prepare.py:184-192](). Special tokens are assigned a length of 0 so they do not contribute to the "byte count" in the denominator of the BPB calculation [prepare.py:190]().

**Sources:** [prepare.py:45-51](), [prepare.py:184-196]()

---

## Data Loading and Evaluation Utilities

The `prepare.py` file provides the infrastructure that `train.py` uses to feed the model.

### Best-Fit Packing Dataloader
The [`make_dataloader`](prepare.py:260-321)() function implements a "best-fit packing" strategy. Instead of simple truncation or padding, it attempts to pack multiple documents into a single sequence length (`MAX_SEQ_LEN = 2048`) to maximize efficiency [prepare.py:30-31]().

```mermaid
graph TD
    subgraph "Data_Loading_Logic"
        [DocIter] -- "_document_batches()" --> [Buffer]
        [Buffer] -- "doc_buffer<br/>(1000 docs)" --> [Packer]
        [Packer] -- "Best-Fit Packing Loop" --> [RowBuf]
        [RowBuf] -- "row_buffer<br/>(B, T+1)" --> [DataLoader]
    end

    subgraph "GPU_Training_Space"
        [DataLoader] -- "non_blocking copy" --> [Inputs_x]
        [DataLoader] -- "non_blocking copy" --> [Targets_y]
    end
```

### Evaluation Harness (`evaluate_bpb`)
The [`evaluate_bpb`](prepare.py:327-349)() function is the "gold standard" for the system. It:
1.  Loads the validation shard (`shard_06542.parquet`) [prepare.py:43-44]().
2.  Calculates cross-entropy loss for a fixed number of tokens (`EVAL_TOKENS = 40 * 524288`) [prepare.py:32]().
3.  Converts the result from "nats" to "bits per byte" using the `token_bytes` lookup [prepare.py:345-348]().

**Sources:** [prepare.py:30-32](), [prepare.py:43-44](), [prepare.py:260-321](), [prepare.py:327-349]()

---

## Artifact Summary

| File | Type | Description |
|------|------|-------------|
| `shard_*.parquet` | Data | Raw text data in Apache Parquet format [prepare.py:59](). |
| `tokenizer.pkl` | Model | Serialized `tiktoken.Encoding` object [prepare.py:178-179](). |
| `token_bytes.pt` | Tensor | `torch.int32` tensor of size 8192 [prepare.py:195-196](). |

**Sources:** [prepare.py:59](), [prepare.py:143-144](), [prepare.py:178-196]()

---

# Page: Running Your First Experiment

# Running Your First Experiment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [program.md](program.md)

</details>



This page guides you through initializing an autoresearch session and running your first training experiment. It covers creating a research branch, understanding the `program.md` instructions, verifying setup prerequisites, and executing the baseline training run.

**Prerequisites:** Before following this guide, ensure you have completed [Installation and Dependencies]() and [Data Preparation](). The data shards and tokenizer must be present in `~/.cache/autoresearch/` before proceeding [[program.md:15]]().

For information about how the agent conducts autonomous research after initialization, see [The Research Loop](). For details on interpreting experiment results, see [Interpreting Results]().

---

## Overview of program.md

The `program.md` file serves as the instruction manual for the AI agent. It defines three distinct phases:

1. **Setup** - Initialize the research branch and results tracking (one-time) [[program.md:5-17]]().
2. **Experimentation** - The autonomous research loop (runs indefinitely) [[program.md:21-40, 94-115]]().
3. **Output format** - How to parse and log results [[program.md:41-89]]().

[[program.md:1-19]]() contains the setup instructions that you and the agent will follow together to initialize a new research session.

**Sources:** [[program.md:1-19]]()

---

## Setup Phase Workflow

The setup phase establishes the experimental environment. This is a collaborative process between you (the human) and the agent, typically done through an interactive conversation.

```mermaid
graph TB
    Start["Start Setup Phase"]
    ProposeTag["Agent proposes run tag<br/>(e.g. 'mar5')"]
    CreateBranch["Create Git branch<br/>autoresearch/{tag}"]
    ReadFiles["Agent reads in-scope files:<br/>README.md<br/>prepare.py<br/>train.py"]
    VerifyData["Verify ~/.cache/autoresearch/<br/>contains data + tokenizer"]
    InitTSV["Initialize results.tsv<br/>with header row"]
    Confirm["Confirm setup complete"]
    Ready["Ready for autonomous<br/>experimentation"]
    
    Start --> ProposeTag
    ProposeTag --> CreateBranch
    CreateBranch --> ReadFiles
    ReadFiles --> VerifyData
    VerifyData --> InitTSV
    InitTSV --> Confirm
    Confirm --> Ready
    
    VerifyData -->|"Data missing"| RunPrepare["Human runs:<br/>uv run prepare.py"]
    RunPrepare --> VerifyData
```

**Diagram: Setup Phase State Machine**

**Sources:** [[program.md:5-18]]()

---

## Step 1: Agree on a Run Tag

The agent will propose a run tag based on the current date. This tag identifies the research session and becomes part of the branch name [[program.md:9]]().

**Example interaction:**
```
Agent: "Let's set up a new experiment. I propose the tag 'mar5' for today. 
        The branch autoresearch/mar5 doesn't exist yet, so we can use it."
You: "Sounds good, let's proceed."
```

The tag should be:
- **Short and memorable** (e.g., `mar5`, `jan23a`)
- **Unique** - the branch `autoresearch/<tag>` must not already exist [[program.md:9]]().
- **Date-based** for easy organization.

**Sources:** [[program.md:9]]()

---

## Step 2: Create the Research Branch

The agent will create a new Git branch from the current `master` state [[program.md:10]]():

```bash
git checkout -b autoresearch/mar5
```

This branch will contain:
- **All successful experiments** (commits with `status=keep`) [[program.md:103]]().
- **Linear history** of improvements.

The branch serves as a ratcheting mechanism - only improvements are kept, failures are discarded via `git reset` [[program.md:104]]().

**Sources:** [[program.md:10, 103-104]]()

---

## Step 3: Read In-Scope Files

The agent systematically reads the repository files to understand the system [[program.md:11-14]]():

| File | Purpose | Modifiable? |
|------|---------|-------------|
| `README.md` | Repository context and design philosophy [[README.md:1-7]]() | ❌ No |
| `prepare.py` | Constants, data pipeline, `evaluate_bpb()`, `Tokenizer` [[prepare.py:13-13]]() | ❌ No |
| `train.py` | `GPT` model, `MuonAdamW` optimizer, training loop [[README.md:14-14]]() | ✅ Yes |

The agent must understand:
- **What can be changed** - all contents of `train.py` [[program.md:26]]().
- **What is fixed** - `prepare.py` constants, `evaluate_bpb()` function, data infrastructure [[program.md:29-31]]().
- **Current baseline** - existing architecture in `train.py`.

```mermaid
graph LR
    Agent["AI Agent"]
    
    subgraph ReadOnly["Read-Only Infrastructure"]
        README["README.md<br/>Design philosophy"]
        Prepare["prepare.py<br/>MAX_SEQ_LEN<br/>TIME_BUDGET<br/>EVAL_TOKENS<br/>make_dataloader()<br/>evaluate_bpb()<br/>Tokenizer class"]
    end
    
    subgraph Mutable["Mutable Experiment Code"]
        Train["train.py<br/>GPT model<br/>MuonAdamW optimizer<br/>DEPTH=8<br/>WINDOW_PATTERN='SSSL'<br/>training loop"]
    end
    
    Agent -->|"Reads for context"| README
    Agent -->|"Reads utilities + constraints"| Prepare
    Agent -->|"Reads + will modify"| Train
```

**Diagram: In-Scope File Responsibilities**

**Sources:** [[program.md:11-14, 26-31]](), [[README.md:11-15]](), [[prepare.py:13-13]]()

---

## Step 4: Verify Data Preparation

The agent checks that data preparation was completed successfully [[program.md:15]]():

```bash
ls ~/.cache/autoresearch/data/*.parquet | wc -l    # Check shards
ls ~/.cache/autoresearch/tokenizer/                # Check tokenizer
```

**If data is missing**, the agent will prompt you to run [[program.md:15]]():

```bash
uv run prepare.py
```

This one-time step takes approximately 2 minutes and downloads training data plus trains the BPE tokenizer [[README.md:33-34]]().

**Cache directory structure:**
```
~/.cache/autoresearch/
├── data/
│   ├── shard_00000.parquet  # Training data
│   └── ...
└── tokenizer/
    ├── tokenizer.pkl         # Trained BPE tokenizer
    └── token_bytes.pt        # Byte representation tensor
```

**Sources:** [[program.md:15]](), [[README.md:32-34]]()

---

## Step 5: Initialize results.tsv

The agent creates `results.tsv` to track all experiments. This file has a specific tab-separated format [[program.md:66]]().

```
commit	val_bpb	memory_gb	status	description
```

**Column definitions [[program.md:71-78]]():**

| Column | Type | Description |
|--------|------|-------------|
| `commit` | 7-char hash | Git commit identifier (short hash) |
| `val_bpb` | Float (6 decimals) | Validation bits per byte (0.000000 for crashes) |
| `memory_gb` | Float (1 decimal) | Peak VRAM in GB (`peak_vram_mb / 1024`, 0.0 for crashes) |
| `status` | `keep`\|`discard`\|`crash` | Experiment outcome |
| `description` | String | What the experiment tried |

**Initial state:**

At setup time, `results.tsv` contains only the header row [[program.md:16]]():

```tsv
commit	val_bpb	memory_gb	status	description
```

**The baseline entry will be added AFTER the first run** [[program.md:39]]().

**Sources:** [[program.md:16, 39, 66-78]]()

---

## Step 6: Confirm and Begin

The agent confirms that setup is complete [[program.md:17]]():

```
Agent: "Setup complete. Branch autoresearch/mar5 created, in-scope files read, 
        data verified, and results.tsv initialized with header row. Ready to run 
        the baseline and begin autonomous experimentation."
```

At this point, the agent will proceed to run the baseline `train.py` as-is to establish the performance baseline [[program.md:39]]().

**Sources:** [[program.md:17-19, 39]]()

---

## Running the Baseline Experiment

The first run executes `train.py` without any modifications [[program.md:39]]().

### Command Execution

```bash
uv run train.py > run.log 2>&1
```

**Command breakdown [[program.md:99]]():**
- `uv run` - Execute using the uv-managed environment.
- `train.py` - The training script.
- `> run.log` - Redirect stdout to file.
- `2>&1` - Redirect stderr to stdout.

**Sources:** [[program.md:99]](), [[README.md:36-37]]()

---

## Training Execution Pipeline

```mermaid
sequenceDiagram
    participant Shell
    participant TrainPy["train.py"]
    participant PreparePy["prepare.py"]
    participant Cache["~/.cache/autoresearch/"]
    participant RunLog["run.log"]
    
    Shell->>TrainPy: "uv run train.py"
    
    Note over TrainPy: "Startup & Compilation Phase"
    
    TrainPy->>PreparePy: "import make_dataloader, evaluate_bpb"
    TrainPy->>Cache: "Load tokenizer.pkl"
    TrainPy->>Cache: "Load token_bytes.pt"
    TrainPy->>TrainPy: "Initialize GPT model"
    TrainPy->>TrainPy: "torch.compile(model)"
    
    Note over TrainPy: "Training Loop (5 min)"
    
    loop "Until wall clock >= TIME_BUDGET"
        TrainPy->>Cache: "make_dataloader() yields batch"
        TrainPy->>TrainPy: "Forward & Backward Pass"
        TrainPy->>TrainPy: "Optimizer step"
        TrainPy->>RunLog: "Print step metrics"
    end
    
    Note over TrainPy: "Evaluation Phase"
    
    TrainPy->>PreparePy: "evaluate_bpb(model, tokenizer, ...)"
    PreparePy-->>TrainPy: "Return val_bpb"
    
    Note over TrainPy: "Summary Output"
    
    TrainPy->>RunLog: "Print '---' separator"
    TrainPy->>RunLog: "Print val_bpb, peak_vram_mb, etc."
    
    TrainPy-->>Shell: "Exit 0"
```

**Diagram: Execution Flow from Command to Metrics**

**Sources:** [[README.md:17, 64]](), [[program.md:23, 43-56]](), [[prepare.py:13-13]]()

---

## Understanding the Output

### Final Summary Output

After training and evaluation complete, the script prints a summary section [[program.md:43-56]]():

```
---
val_bpb:          0.997900
training_seconds: 300.1
total_seconds:    325.9
peak_vram_mb:     45060.2
mfu_percent:      39.80
total_tokens_M:   499.6
num_steps:        953
num_params_M:     50.3
depth:            8
```

**Summary metrics:**

| Metric | Description | Purpose |
|--------|-------------|---------|
| `val_bpb` | Validation bits per byte | **Primary objective** [[program.md:33]]() |
| `training_seconds` | Time in training loop | Should be ≈ 300s [[README.md:64]]() |
| `peak_vram_mb` | Max GPU memory used | Soft constraint [[program.md:35]]() |
| `mfu_percent` | Model FLOPs Utilization | Efficiency metric [[program.md:51]]() |

**Sources:** [[program.md:33-35, 43-56]](), [[README.md:17, 64]]()

---

## Extracting Metrics from run.log

The agent uses `grep` to extract decision metrics [[program.md:100]]():

```bash
grep "^val_bpb:\|^peak_vram_mb:" run.log
```

**Conversion rules [[program.md:76]]():**
- `val_bpb`: Use as-is with 6 decimal places.
- `memory_gb`: Divide `peak_vram_mb` by 1024, round to 1 decimal.

**Crash handling:** If `grep` returns empty, the run crashed. The agent sets `val_bpb=0.000000`, `memory_gb=0.0`, `status=crash` and uses `tail -n 50 run.log` to diagnose [[program.md:101, 110]]().

**Sources:** [[program.md:76, 100-101, 110]]()

---

## Logging the Baseline to results.tsv

After the first run completes, the agent commits the baseline and logs it [[program.md:39, 103]]():

```bash
# Commit unmodified train.py
git add train.py
git commit -m "baseline"

# Append baseline entry to results.tsv
```

**results.tsv after baseline [[program.md:84]]():**
```tsv
commit	val_bpb	memory_gb	status	description
a1b2c3d	0.997900	44.0	keep	baseline
```

**Sources:** [[program.md:39, 84, 103]]()

---

## Entering the Autonomous Research Loop

The agent now enters the infinite experimentation loop [[program.md:94-106]]():

```mermaid
stateDiagram-v2
    [*] --> BaselineLogged
    
    BaselineLogged --> LoopForever
    
    state LoopForever {
        [*] --> GenerateIdea: "Read current code"
        GenerateIdea --> ModifyTrainPy: "Edit train.py"
        ModifyTrainPy --> GitCommit: "git commit"
        GitCommit --> RunExperiment: "uv run train.py"
        RunExperiment --> GrepMetrics: "Extract results"
        
        GrepMetrics --> CompareValbpb: "Success"
        GrepMetrics --> TailLog: "Crash"
        
        CompareValbpb --> Keep: "Improved"
        CompareValbpb --> Discard: "No improvement"
        
        Keep --> LogTSV: "status=keep"
        Discard --> GitReset: "git reset --hard HEAD~1"
        GitReset --> LogTSV: "status=discard"
        
        TailLog --> LogTSV: "status=crash"
        LogTSV --> GenerateIdea
    }
```

**Diagram: Autonomous Experimentation State Machine**

**Loop characteristics:**
- **Infinite** - Agent does not pause to ask the human [[program.md:112]]().
- **~12 experiments/hour** - Based on 5-minute budget [[README.md:64]]().
- **~100 experiments overnight** [[README.md:64]]().

**Sources:** [[program.md:94-115]](), [[README.md:64]]()

---

## Common First-Run Issues

### Issue: Data shards not found
**Cause:** `uv run prepare.py` was not completed [[program.md:15]]().
**Solution:** Run `uv run prepare.py` [[README.md:34]]().

### Issue: CUDA Out of Memory (OOM)
**Cause:** GPU has insufficient VRAM (Baseline needs ~44GB) [[program.md:50]]().
**Solution:** Use an H100 or follow tuning guide for smaller GPUs [[README.md:71-79]]().

### Issue: Training exceeds time budget
**Rule:** If a run exceeds 10 minutes, kill it and treat as failure [[program.md:108]]().

**Sources:** [[program.md:15, 50, 108]](), [[README.md:34, 71-79]]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)
- [program.md](program.md)
- [train.py](train.py)

</details>



This page provides an overview of the main system files in the autoresearch architecture and their respective roles. The system is designed with a strict separation between **mutable** research code and **immutable** evaluation infrastructure.

For detailed documentation of individual components, see:
- [train.py - The Mutable Core](#3.1)
- [prepare.py - Data and Evaluation](#3.2)
- [System Parameters](#3.3)
- [program.md - Agent Instructions](#3.4)

---

## Component Overview

The autoresearch system consists of three primary Python files and one instructional Markdown file. The **critical architectural constraint** is that only `train.py` can be modified by the autonomous agent.

| File | Modification Status | Primary Responsibility | Key Entities |
|------|-------------------|----------------------|-------------|
| `train.py` | **MUTABLE** | Model architecture, optimizer, training loop | `GPT`, `Block`, `MuonAdamW`, `GPTConfig` |
| `prepare.py` | **IMMUTABLE** | Data pipeline, tokenization, evaluation harness | `Tokenizer`, `make_dataloader`, `evaluate_bpb` |
| `program.md` | **IMMUTABLE** | Agent instructions and research protocols | Research loop logic, logging format |

**Sources:** [program.md:11-14](), [train.py:1-5]()

---

## System Architecture Diagram

The following diagram illustrates how the autonomous agent interacts with the codebase and how the core components depend on each other during an experiment.

### System Dependency and Data Flow

```mermaid
graph TB
    subgraph "Autonomous_Agent_Space"
        ["Agent (LLM)"]
        ["program.md (Instructions)"]
    end
    
    subgraph "Code_Entity_Space_Mutable"
        ["train.py (Research Logic)"]
    end
    
    subgraph "Code_Entity_Space_Immutable"
        ["prepare.py (Infrastructure)"]
        ["~/.cache/autoresearch/ (Data & Tokenizer)"]
    end

    ["Agent (LLM)"] -->|"Reads instructions"| ["program.md (Instructions)"]
    ["Agent (LLM)"] -->|"Modifies & Executes"| ["train.py (Research Logic)"]
    ["train.py (Research Logic)"] -->|"Imports utilities"| ["prepare.py (Infrastructure)"]
    ["prepare.py (Infrastructure)"] -->|"Manages"| ["~/.cache/autoresearch/ (Data & Tokenizer)"]
    ["train.py (Research Logic)"] -.->|"Reads tokens"| ["~/.cache/autoresearch/ (Data & Tokenizer)"]
    
    ["train.py (Research Logic)"] -->|"Outputs"| ["run.log"]
    ["Agent (LLM)"] -->|"Parses metrics"| ["run.log"]
    ["Agent (LLM)"] -->|"Records"| ["results.tsv"]
```

**Sources:** [program.md:94-105](), [train.py:26-27](), [prepare.py:38-40]()

---

## Component Roles

### train.py - The Mutable Core
`train.py` is the sole file the agent is permitted to modify [program.md:26](). It contains the complete definition of the model architecture, the optimization strategy, and the time-bounded training loop. The agent is encouraged to "hack" this file to find improvements in `val_bpb` [program.md:33]().

Key modifiable sections include:
- **Model Architecture**: The `GPT` class [train.py:124-148]() and its sub-modules like `CausalSelfAttention` [train.py:61-96]() and `MLP` [train.py:99-109]().
- **Optimizer**: The `MuonAdamW` hybrid optimizer implementation [train.py:357-427]().
- **Hyperparameters**: Configuration via `GPTConfig` [train.py:32-40]() and training constants like learning rates [train.py:434-452]().

For details, see [train.py - The Mutable Core](#3.1).

**Sources:** [program.md:25-27](), [train.py:1-5]()

---

### prepare.py - Data and Evaluation
`prepare.py` serves as the immutable infrastructure layer [program.md:28-31](). It handles one-time setup tasks like downloading data shards [prepare.py:91-113]() and training the BPE tokenizer [prepare.py:141-182](). At runtime, it provides the `evaluate_bpb` function, which is the ground-truth metric for all experiments [prepare.py:327-349]().

Crucially, `prepare.py` defines the global constraints:
- `MAX_SEQ_LEN`: Fixed at 2048 [prepare.py:30]().
- `TIME_BUDGET`: Fixed at 300 seconds (5 minutes) [prepare.py:31]().
- `EVAL_TOKENS`: Fixed at ~21M tokens for validation [prepare.py:32]().

For details, see [prepare.py - Data and Evaluation](#3.2).

**Sources:** [program.md:28-31](), [prepare.py:26-33]()

---

### program.md - Agent Instructions
`program.md` is the "research org code" that guides the autonomous agent [program.md:1-4](). It defines the experimental loop [program.md:94-106](), the success criteria including the **Simplicity Criterion** [program.md:37](), and the logging format for `results.tsv` [program.md:66-89](). It instructs the agent to treat `train.py` as a sandbox while respecting the boundaries of `prepare.py`.

For details, see [program.md - Agent Instructions](#3.4).

**Sources:** [program.md:1-4](), [program.md:90-115]()

---

## Code Entity Mapping

The following diagram bridges the gap between high-level system roles and the specific code entities defined in the files.

### Entity Interaction Map

```mermaid
graph LR
    subgraph "train.py_Mutable_Entities"
        ["class GPT"]
        ["class MuonAdamW"]
        ["dataclass GPTConfig"]
        ["while_True_Training_Loop"]
    end

    subgraph "prepare.py_Immutable_Entities"
        ["fn evaluate_bpb"]
        ["fn make_dataloader"]
        ["class Tokenizer"]
        ["MAX_SEQ_LEN_TIME_BUDGET"]
    end

    ["while_True_Training_Loop"] -->|"Calls"| ["fn evaluate_bpb"]
    ["while_True_Training_Loop"] -->|"Uses"| ["fn make_dataloader"]
    ["class GPT"] -->|"Uses"| ["dataclass GPTConfig"]
    ["while_True_Training_Loop"] -->|"Uses"| ["class MuonAdamW"]
    ["while_True_Training_Loop"] -->|"Respects"| ["MAX_SEQ_LEN_TIME_BUDGET"]
    ["fn make_dataloader"] -->|"Uses"| ["class Tokenizer"]
```

**Sources:** [train.py:26-27](), [train.py:124-133](), [train.py:544-605](), [prepare.py:327-349]()

---

## Component Interaction Flow

The lifecycle of an experiment follows a strict sequence of interactions between these components:

1.  **Agent Modification**: The agent reads `program.md` for goals and modifies `train.py` with a new hypothesis [program.md:97-98]().
2.  **Environment Setup**: `train.py` imports `MAX_SEQ_LEN` and `TIME_BUDGET` to configure the run [train.py:26]().
3.  **Data Loading**: `train.py` calls `make_dataloader` from `prepare.py` to stream tokens from the local cache [train.py:465-467]().
4.  **Training**: The loop in `train.py` executes for exactly `TIME_BUDGET` seconds [train.py:544-546]().
5.  **Evaluation**: `train.py` calls `evaluate_bpb` to get the final validation score [train.py:614]().
6.  **Reporting**: The agent parses the output and updates `results.tsv` [program.md:100-102]().

**Sources:** [program.md:94-105](), [train.py:26-27](), [prepare.py:31]()

---

# Page: train.py - The Mutable Core

# train.py - The Mutable Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



## Purpose and Scope

This document provides a technical reference for `train.py`, the **sole modifiable file** in the autoresearch system. It contains the complete definition of the GPT model architecture, the MuonAdamW optimizer, and the time-based training loop. While infrastructure files like `prepare.py` are immutable to ensure evaluation integrity, `train.py` is the canvas where the AI agent performs architectural and algorithmic experimentation [train.py:1-5]().

For deep dives into specific sub-components, see the following child pages:
- [GPT Model Architecture](#3.1.1) — Details on multi-scale residuals, value embeddings, and sliding windows.
- [MuonAdamW Optimizer](#3.1.2) — Explanation of the hybrid Muon/AdamW approach and dimension-aware scaling.
- [Training Loop and Scheduling](#3.1.3) — Documentation of the time-budgeted loop and three-phase LR schedules.

## System Overview

`train.py` is a self-contained script that executes a full pretraining run within a fixed time budget. It imports only essential constants and evaluation utilities from the infrastructure layer [train.py:26]().

### Code Entity Map: Natural Language to Code Space

The following diagram maps high-level research concepts to their specific implementations within `train.py`.

```mermaid
graph TD
    subgraph "Natural Language Research Concepts"
        Arch["Model Architecture"]
        Opt["Optimization Strategy"]
        Sched["Training Schedule"]
        Constraints["Resource Constraints"]
    end

    subgraph "Code Entity Space (train.py)"
        GPT_Class["class GPT (line 124)"]
        GPT_Config["class GPTConfig (line 33)"]
        Muon_Class["class MuonAdamW (line 357)"]
        LR_Func["def get_lr_multiplier (line 519)"]
        Loop["while True loop (line 544)"]
        Budget["TIME_BUDGET check (line 604)"]
    end

    Arch --> GPT_Class
    Arch --> GPT_Config
    Opt --> Muon_Class
    Sched --> LR_Func
    Constraints --> Loop
    Constraints --> Budget
```
**Sources:** [train.py:33-124](), [train.py:357](), [train.py:519-604]()

### File Structure and Logic Flow

The script follows a linear execution path from model definition to final metric reporting.

```mermaid
graph TB
    subgraph "Initialization Phase"
        Cfg["GPTConfig (line 33)"]
        Init_M["GPT.init_weights (line 150)"]
        Opt_S["GPT.setup_optimizer (line 237)"]
    end

    subgraph "Execution Phase (The Loop)"
        Fwd["GPT.forward (line 269)"]
        Step["MuonAdamW.step (line 408)"]
        Time["Time Tracking (line 579)"]
    end

    subgraph "Evaluation Phase"
        Eval["evaluate_bpb (line 614)"]
        Log["Print Metrics (line 622)"]
    end

    Cfg --> Init_M --> Opt_S
    Opt_S --> Fwd --> Step --> Time
    Time -- "Repeat until TIME_BUDGET" --> Fwd
    Time -- "Budget Exhausted" --> Eval --> Log
```
**Sources:** [train.py:33-631]()

## GPT Model Architecture

The model is a decoder-only Transformer optimized for short-budget training. Key features include:
*   **Value Embeddings (ResFormer)**: Alternating layers use input-dependent gates to mix token-specific value residuals [train.py:74-88]().
*   **Multi-Scale Residuals**: Each layer learns to weight the current stream against the initial embedding $x_0$ via `resid_lambdas` and `x0_lambdas` [train.py:134-135]().
*   **Attention Variants**: Uses FlashAttention 3 [train.py:24]() with a configurable `window_pattern` (e.g., "SSSL" for Short/Long sliding windows) [train.py:40]().
*   **QK Norm**: RMS normalization is applied to queries and keys before the attention dot-product [train.py:91-92]().

For a detailed breakdown of these components, see [GPT Model Architecture](#3.1.1).

**Sources:** [train.py:24-135](), [train.py:40-92]()

## MuonAdamW Optimizer

The optimizer is a hybrid design that treats different parameter types with specialized algorithms:
*   **Muon**: Applied to 2D internal matrix parameters (e.g., QKV projections). It uses Newton-Schulz iterations to maintain orthogonality [train.py:324-337]().
*   **AdamW**: Applied to embeddings, scalars, and vectors [train.py:306-315]().
*   **Dimension-Aware Scaling**: Learning rates are automatically adjusted based on the model's `n_embd` and matrix aspect ratios [train.py:249-250]().

For the mathematical implementation of the Muon update, see [MuonAdamW Optimizer](#3.1.2).

**Sources:** [train.py:249-337]()

## Training Loop and Scheduling

The training loop is governed by a wall-clock timer rather than a fixed step count.
*   **Time Budget**: The loop breaks exactly when `total_training_time >= TIME_BUDGET` [train.py:604-605]().
*   **Three-Phase LR**: Supports linear warmup, a plateau, and a linear warmdown (cooldown) to a `FINAL_LR_FRAC` [train.py:519-526]().
*   **Gradient Accumulation**: Automatically calculated to match the `TOTAL_BATCH_SIZE` regardless of hardware `DEVICE_BATCH_SIZE` [train.py:496-498]().

For details on the scheduling logic and MFU calculation, see [Training Loop and Scheduling](#3.1.3).

**Sources:** [train.py:496-605]()

## Mutable Hyperparameters

The following constants at the top of the execution block in `train.py` are the primary levers used by the agent to tune performance.

| Parameter | Location | Description |
| :--- | :--- | :--- |
| `ASPECT_RATIO` | [train.py:434]() | Multiplier for `DEPTH` to determine `n_embd`. |
| `DEPTH` | [train.py:451]() | Total number of transformer layers (`n_layer`). |
| `MATRIX_LR` | [train.py:442]() | Base learning rate for Muon-optimized parameters. |
| `WINDOW_PATTERN` | [train.py:436]() | String defining sliding window sequence (e.g., "SSSL"). |
| `WARMDOWN_RATIO` | [train.py:447]() | Fraction of the 5-minute budget spent in LR decay. |

**Sources:** [train.py:434-451]()

---

# Page: GPT Model Architecture

# GPT Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



## Purpose and Scope

This page documents the GPT model architecture implemented in `train.py`, which is the **mutable core** of the autoresearch system. The model is a decoder-only transformer with several architectural innovations including multi-scale residuals, value embeddings, sliding window attention, and QK normalization. This page focuses on the model structure and forward pass; for training loop mechanics, see [3.1.3 Training Loop and Scheduling](), and for the optimizer used to train this model, see [3.1.2 MuonAdamW Optimizer]().

**Sources:** [train.py:1-29]()

---

## High-Level Architecture Overview

The GPT model follows a standard transformer decoder architecture with several key innovations:

```mermaid
graph TB
    Input["Token IDs<br/>(B, T)"]
    
    subgraph "Embedding Layer"
        WTE["wte: nn.Embedding<br/>[train.py:130]"]
        Norm1["norm(x): RMS Norm<br/>[train.py:43]"]
    end
    
    subgraph "Transformer Blocks (n_layer)"
        direction TB
        ResidScale["Residual Scaling:<br/>resid_lambdas * x + x0_lambdas * x0<br/>[train.py:277]"]
        
        subgraph "Block i [train.py:112]"
            direction LR
            AttnNorm["norm(x)"]
            Attn["CausalSelfAttention<br/>- Value Embeddings (VE)<br/>- RoPE + QK Norm<br/>- FA3 + Sliding Window<br/>[train.py:61]"]
            MLPNorm["norm(x)"]
            MLP["MLP<br/>- ReSquared activation<br/>[train.py:99]"]
        end
        
        ResidAdd["Residual Addition"]
    end
    
    subgraph "Output Layer"
        FinalNorm["norm(x)"]
        LMHead["lm_head: nn.Linear<br/>[train.py:133]"]
        Softcap["Softcap(15):<br/>15 * tanh(logits / 15)<br/>[train.py:286]"]
    end
    
    Output["Logits (B, T, vocab_size)"]
    
    Input --> WTE
    WTE --> Norm1
    Norm1 --> ResidScale
    
    ResidScale --> AttnNorm
    AttnNorm --> Attn
    Attn --> ResidAdd
    ResidScale --> MLPNorm
    MLPNorm --> MLP
    MLP --> ResidAdd
    
    ResidAdd -.-> ResidScale
    
    ResidAdd --> FinalNorm
    FinalNorm --> LMHead
    LMHead --> Softcap
    Softcap --> Output
```

**Diagram: Complete GPT Model Architecture**

Key architectural features:
- **Value Embeddings**: Alternating layers include learnable value embeddings mixed with standard value projections [train.py:47-49]().
- **Sliding Window Attention**: Configurable attention window patterns (e.g., "SSSL" = Short, Short, Short, Long) [train.py:40-41]().
- **QK Normalization**: RMS normalization is applied to both Queries and Keys before attention [train.py:91-92]().
- **Multi-scale Residuals**: Per-layer learnable scalars control residual contribution and $x_0$ skip connections [train.py:134-135]().
- **Softcapped Logits**: Output logits are softcapped to $\pm15$ to stabilize training [train.py:286]().

**Sources:** [train.py:32-148](), [train.py:274-286]()

---

## Model Configuration

The model is configured via the `GPTConfig` dataclass:

```mermaid
classDiagram
    class GPTConfig {
        +int sequence_len = 2048
        +int vocab_size = 32768
        +int n_layer = 12
        +int n_head = 6
        +int n_kv_head = 6
        +int n_embd = 768
        +str window_pattern = "SSSL"
    }
    
    class GPT {
        +GPTConfig config
        +ModuleDict transformer
        +Linear lm_head
        +Parameter resid_lambdas
        +Parameter x0_lambdas
        +ModuleDict value_embeds
        +Tensor cos
        +Tensor sin
        +forward(idx, targets)
        +init_weights()
    }
    
    GPT --> GPTConfig : uses
```

**Diagram: Model Configuration Structure**

| Parameter | Purpose | Typical Range |
|-----------|---------|---------------|
| `sequence_len` | Maximum sequence length (context window) | Fixed at 2048 (from `MAX_SEQ_LEN`) [train.py:34]() |
| `vocab_size` | Tokenizer vocabulary size | ~32K (determined by BPE tokenizer) [train.py:35]() |
| `n_layer` | Number of transformer blocks | 12 (default) [train.py:36]() |
| `n_head` | Number of attention heads | 6 (default) [train.py:37]() |
| `n_kv_head` | Number of key/value heads (GQA) | 6 (default) [train.py:38]() |
| `n_embd` | Model dimensionality | 768 (default) [train.py:39]() |
| `window_pattern` | Sliding window pattern string | "SSSL" (Short/Long pattern) [train.py:40]() |

**Sources:** [train.py:32-41]()

---

## Token Embeddings and Positional Encoding

### Token Embedding Layer

The model uses standard learned token embeddings stored in `transformer.wte`. The embedding is normalized immediately via RMS normalization and stored as `x0` for use in skip connections throughout the model [train.py:274-276]().

**Sources:** [train.py:130](), [train.py:274-276]()

---

### Rotary Positional Embeddings (RoPE)

The model uses **Rotary Position Embeddings (RoPE)** instead of absolute positional encodings. These are precomputed and cached in buffers [train.py:144-147]().

```mermaid
graph TB
    subgraph "Precomputation [train.py:183]"
        SeqLen["rotary_seq_len<br/>=sequence_len * 10"]
        Freqs["Compute frequencies<br/>inv_freq = 1.0 / (10000 ** (i/head_dim))"]
        CosSin["cos(freqs), sin(freqs)<br/>→ (1, seq_len, 1, head_dim//2)"]
    end
    
    subgraph "Runtime Application [train.py:52]"
        Q["Query (B, T, n_head, head_dim)"]
        K["Key (B, T, n_kv_head, head_dim)"]
        Apply["apply_rotary_emb(x, cos, sin)"]
        QRot["Q with rotary encoding"]
        KRot["K with rotary encoding"]
    end
    
    SeqLen --> Freqs
    Freqs --> CosSin
    
    Q --> Apply
    K --> Apply
    CosSin -.->|slice [:T]| Apply
    Apply --> QRot
    Apply --> KRot
```

**Diagram: Rotary Embeddings Computation and Application**

The `apply_rotary_emb` function splits each head dimension in half and applies the rotation using:
- $y_1 = x_1 \cdot \cos + x_2 \cdot \sin$
- $y_2 = x_1 \cdot (-\sin) + x_2 \cdot \cos$ [train.py:56-57]()

**Sources:** [train.py:52-59](), [train.py:144-148](), [train.py:183-194]()

---

## Causal Self-Attention with Value Embeddings

The `CausalSelfAttention` module implements multi-head attention with several key enhancements:

### Value Residual (ResFormer)
Value embeddings (VE) are an architectural innovation where:
1. **Alternating layers** include value embeddings (determined by `has_ve(layer_idx, n_layer)`) [train.py:47-49]().
2. The last layer always has VE.
3. VE provides a learnable value residual, mixed with an input-dependent gate [train.py:84-87]().

The gating mechanism computes:
- `gate = 2 * sigmoid(ve_gate(x[..., :32]))` [train.py:86]()
- `v = v + gate.unsqueeze(-1) * ve` [train.py:87]()

### Attention Forward Pass
The attention mechanism utilizes **Flash Attention 3** (FA3) for high-performance computation [train.py:93]().

```mermaid
graph TB
    X["x (B, T, n_embd)"]
    VE["ve: value embeddings<br/>(B, T, n_kv_head, head_dim)"]
    
    subgraph "Projection [train.py:79]"
        QProj["c_q(x)"]
        KProj["c_k(x)"]
        VProj["c_v(x)"]
    end
    
    subgraph "Value Residual [train.py:84]"
        Gate["gate = 2*sigmoid(ve_gate(x[:,:,:32]))"]
        Mix["v = v + gate * ve"]
    end
    
    subgraph "Positional Encoding [train.py:90]"
        RoPE["apply_rotary_emb"]
        QKNorm["norm(q), norm(k)"]
    end
    
    subgraph "Attention [train.py:93]"
        FA3["flash_attn_func(q, k, v,<br/>causal=True,<br/>window_size=window_size)"]
    end
    
    Output["y = c_proj(attn_out)"]
    
    X --> QProj
    X --> KProj
    X --> VProj
    X --> Gate
    
    VProj --> Mix
    VE --> Mix
    Gate --> Mix
    
    QProj --> RoPE
    KProj --> RoPE
    RoPE --> QKNorm
    
    QKNorm --> FA3
    Mix --> FA3
    FA3 --> Output
```

**Diagram: Attention Forward Pass with Value Embeddings**

**Sources:** [train.py:61-97](), [train.py:139-142]()

---

## Sliding Window Attention

The model supports configurable sliding window patterns specified by `window_pattern` [train.py:40]().

| Pattern Character | Window Size | Description |
|-------------------|-------------|-------------|
| `L` | `sequence_len` | Full attention (long window) |
| `S` | `sequence_len // 2` | Half context (short window) |

The window sizes are computed once during initialization and stored in `self.window_sizes`. The last layer is always forced to a long window for global context [train.py:196-207]().

**Sources:** [train.py:128](), [train.py:196-207]()

---

## MLP with ReSquared Activation

The MLP uses a simple architecture with **ReSquared** activation (ReLU squared) [train.py:107]():

```python
def forward(self, x):
    x = self.c_fc(x)
    x = F.relu(x).square()
    x = self.c_proj(x)
    return x
```

**Sources:** [train.py:99-109]()

---

## Multi-scale Residual Connections

The model uses two types of learnable residual mechanisms:

### Per-Layer Residual Scaling
Before each block, the input is transformed:
`x = resid_lambdas[i] * x + x0_lambdas[i] * x0` [train.py:277]()

Where:
- `resid_lambdas[i]`: Scales the current residual stream (initialized to 1.0) [train.py:165]().
- `x0_lambdas[i]`: Scales the skip connection from initial embeddings (initialized to 0.1) [train.py:166]().
- `x0`: The normalized token embeddings saved at the start [train.py:276]().

This provides per-layer control over residual vs skip-connection strength, optimized via specialized learning rates in Muon.

**Sources:** [train.py:134-135](), [train.py:165-166](), [train.py:276-278]()

---

## Output Layer and Logit Softcapping

The final transformation converts hidden states to logits with softcapping [train.py:286]():

1. **RMS Norm**: `norm(x)` [train.py:281]()
2. **Linear Head**: `lm_head(x)` [train.py:283]()
3. **Softcap**: `logits = 15 * torch.tanh(logits / 15)` [train.py:286]()

This prevents extremely large logit values that can destabilize training while preserving the relative ordering of predictions.

**Sources:** [train.py:281-286]()

---

## Weight Initialization

The model uses custom initialization strategies [train.py:150-182]():

| Parameter Type | Initialization | Rationale |
|----------------|----------------|-----------|
| Token embeddings (`wte`) | `N(0, 1.0)` | Standard embedding init |
| Unembedding (`lm_head`) | `N(0, 0.001)` | Small values for stable early training |
| Matrix weights (`c_q`, `c_fc`, etc.) | `Uniform(-s, s)` | $s = \sqrt{3} \cdot n\_embd^{-0.5}$ |
| Projection weights (`c_proj`) | Zeros | Residual branches start at identity |
| VE gate weights | Zeros | Gate starts at neutral (1.0) |
| Residual lambdas | 1.0 | Start with standard residual |
| $x_0$ lambdas | 0.1 | Small skip connection contribution |

**Sources:** [train.py:150-182]()

---

# Page: MuonAdamW Optimizer

# MuonAdamW Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



## Purpose and Scope

This page documents the `MuonAdamW` optimizer class and its setup, which implements a hybrid optimization strategy combining **AdamW** for scalar and embedding parameters with **Muon** for 2D matrix parameters. The optimizer is instantiated via `model.setup_optimizer()` and used throughout the training loop to update model weights.

For details on how the optimizer is invoked during training, see [3.1.3 Training Loop and Scheduling]().

**Sources:** [train.py:295-428]()

---

## Overview

The `MuonAdamW` class implements a **hybrid optimization strategy** that applies different algorithms based on parameter dimensionality:

- **AdamW**: Applied to embeddings (`wte`, `value_embeds`), unembedding (`lm_head`), and per-layer scalars (`resid_lambdas`, `x0_lambdas`).
- **Muon**: Applied to all 2D matrix parameters (attention projections and MLP layers in `transformer.h`).

This hybrid approach exploits the complementary strengths of both algorithms:
- **AdamW** provides adaptive learning rates with bias correction for 1D/0D parameters.
- **Muon** uses orthogonalization and variance normalization for stable updates to high-dimensional weight matrices.

**Sources:** [train.py:357-361](), [train.py:237-267]()

---

## Architecture: Parameter Groups and Algorithm Assignment

The following diagram maps the relationship between model components and the optimizer's dispatch logic.

### Optimizer Dispatch Logic
```mermaid
graph TB
    subgraph "GPT Model Parameters"
        LMHead["lm_head<br/>(vocab_size × n_embd)"]
        WTE["wte<br/>(vocab_size × n_embd)"]
        ValueEmbeds["value_embeds<br/>(vocab_size × kv_dim)"]
        ResidLambdas["resid_lambdas<br/>(n_layer,)"]
        X0Lambdas["x0_lambdas<br/>(n_layer,)"]
        
        subgraph "transformer.h Matrix Params"
            CQ["c_q weights"]
            CK["c_k weights"]
            CV["c_v weights"]
            CProj["c_proj weights"]
            CFC["c_fc weights"]
            MLPProj["mlp.c_proj weights"]
        end
    end
    
    subgraph "MuonAdamW.step() Dispatch"
        AdamWGroups["'kind': 'adamw' Groups"]
        MuonGroups["'kind': 'muon' Groups<br/>(Grouped by shape)"]
    end
    
    LMHead --> AdamWGroups
    WTE --> AdamWGroups
    ValueEmbeds --> AdamWGroups
    ResidLambdas --> AdamWGroups
    X0Lambdas --> AdamWGroups
    
    CQ --> MuonGroups
    CK --> MuonGroups
    CV --> MuonGroups
    CProj --> MuonGroups
    CFC --> MuonGroups
    MLPProj --> MuonGroups
    
    AdamWGroups --> StepAdamW["_step_adamw()"]
    MuonGroups --> StepMuon["_step_muon()"]
    
    StepAdamW --> AdamWFused["adamw_step_fused()"]
    StepMuon --> MuonFused["muon_step_fused()"]
```

The optimizer's `step()` method iterates through parameter groups and dispatches to the appropriate algorithm based on the `kind` field.

**Sources:** [train.py:422-427](), [train.py:251-263]()

---

## Parameter Group Configuration

The `setup_optimizer()` method creates parameter groups with algorithm-specific hyperparameters:

| Parameter Type | Algorithm | Learning Rate | Betas | Weight Decay | Special Config |
|----------------|-----------|---------------|-------|--------------|----------------|
| `lm_head` | AdamW | `0.004 * dmodel_scale` | `(0.8, 0.95)` | `0.0` | `eps=1e-10` |
| `wte` | AdamW | `0.2 * dmodel_scale` | `(0.8, 0.95)` | `0.0` | `eps=1e-10` |
| `value_embeds` | AdamW | `0.2 * dmodel_scale` | `(0.8, 0.95)` | `0.0` | `eps=1e-10` |
| `resid_lambdas` | AdamW | `0.5 * 0.01` | `(0.8, 0.95)` | `0.0` | `eps=1e-10` |
| `x0_lambdas` | AdamW | `0.5` | `(0.96, 0.95)` | `0.0` | `eps=1e-10`, different β₁ |
| Matrix params | Muon | `0.02` | N/A | `0.2` | `momentum=0.95, ns_steps=5, beta2=0.95` |

**Key observations:**
- **LR scaling by model dimension**: All AdamW learning rates are scaled by `(model_dim / 768)^(-0.5)` [train.py:249-250](), allowing the same hyperparameters to work across different model sizes.
- **Shape-based grouping for Muon**: Matrix parameters are grouped by shape, enabling efficient batched processing via stacking [train.py:258-263]().
- **Different β₁ for x0_lambdas**: The skip connection scalars use `β₁=0.96` instead of `0.8` [train.py:246]().
- **Muon LR boost**: Muon learning rate is multiplied by `max(1.0, rows/cols)^0.5` for non-square matrices [train.py:413]().

**Sources:** [train.py:237-267](), [train.py:249-250](), [train.py:413]()

---

## AdamW Component

### Algorithm Flow

```mermaid
graph TD
    Start["AdamW Step"] --> GetGrad["grad = p.grad"]
    GetGrad --> CheckState{"State<br/>initialized?"}
    CheckState -->|No| InitState["state['step'] = 0<br/>state['exp_avg'] = zeros<br/>state['exp_avg_sq'] = zeros"]
    CheckState -->|Yes| IncrStep
    InitState --> IncrStep["state['step'] += 1"]
    IncrStep --> SetTensors["Set CPU tensors:<br/>_adamw_step_t<br/>_adamw_lr_t<br/>..."]
    SetTensors --> CallFused["adamw_step_fused()"]
    CallFused --> WD["p *= (1 - lr * wd)"]
    WD --> UpdateM1["exp_avg.lerp_(grad, 1-β₁)"]
    UpdateM1 --> UpdateM2["exp_avg_sq.lerp_(grad², 1-β₂)"]
    UpdateM2 --> BiasCorr["bias1 = 1 - β₁^step<br/>bias2 = 1 - β₂^step"]
    BiasCorr --> CalcDenom["denom = sqrt(exp_avg_sq / bias2) + ε"]
    CalcDenom --> Update["p -= (lr / bias1) * (exp_avg / denom)"]
```

### Implementation Details

The AdamW implementation follows the decoupled weight decay formulation:

1. **Weight decay** is applied directly to parameters: `p *= (1 - lr * wd)` [train.py:308]().
2. **First moment** (momentum): `exp_avg.lerp_(grad, 1 - beta1)` [train.py:309]().
3. **Second moment** (variance): `exp_avg_sq.lerp_(grad.square(), 1 - beta2)` [train.py:310]().
4. **Bias correction**: Both moments are divided by their bias correction factors [train.py:311-312]().
5. **Parameter update**: `p -= step_size * (exp_avg / denom)` where `denom = sqrt(exp_avg_sq / bias2) + eps` [train.py:313-315]().

The function `adamw_step_fused()` is **torch.compiled** with `dynamic=False` and `fullgraph=True`, generating optimized CUDA kernels that fuse all operations into a single GPU kernel launch.

**Sources:** [train.py:306-315](), [train.py:374-393]()

---

## Muon Component

The Muon algorithm implements **orthogonalized gradient descent with variance normalization** for 2D matrix parameters.

### Algorithm Stages

```mermaid
graph TD
    Start["Muon Step"] --> Stack["Stack params by shape<br/>stacked_grads = stack([p.grad])<br/>stacked_params = stack(params)"]
    Stack --> Nesterov["Nesterov Momentum<br/>momentum_buffer.lerp_(grads, 1-μ)<br/>g = grads.lerp_(momentum_buffer, μ)"]
    Nesterov --> Polar["Polar Express Orthogonalization<br/>Newton-Schulz iterations (ns_steps=5)"]
    Polar --> NorMuon["NorMuon Variance Reduction<br/>Per-row or per-col normalization<br/>using second_momentum_buffer"]
    NorMuon --> CWD["Cautious Weight Decay<br/>mask = (g * params) >= 0"]
    CWD --> UpdateParams["params -= lr * g + lr * wd * params * mask"]
    UpdateParams --> Unstack["Copy back:<br/>_foreach_copy_(params, unbind())"]
```

### 1. Nesterov Momentum
```python
# [train.py:320-323]()
momentum_buffer.lerp_(stacked_grads, 1 - momentum)
g = stacked_grads.lerp_(momentum_buffer, momentum)
```
Nesterov momentum with coefficient `μ` (scheduled from 0.85 → 0.95 over first 300 steps).

### 2. Polar Express Orthogonalization
The "Polar Express" is a Newton-Schulz algorithm for computing the orthogonal polar factor of a matrix.
```python
# [train.py:324-336]()
X = g.bfloat16()
X = X / (X.norm(dim=(-2, -1), keepdim=True) * 1.02 + 1e-6)

if g.size(-2) > g.size(-1):  # Tall matrices
    for a, b, c in polar_express_coeffs[:ns_steps]:
        A = X.mT @ X
        B = b * A + c * (A @ A)
        X = a * X + X @ B
else:  # Wide matrices
    # ... symmetric logic for wide matrices ...
```
The algorithm uses **5 Newton-Schulz iterations** (`ns_steps=5`) with precomputed coefficients stored in `polar_express_coeffs` [train.py:298-304]().

### 3. NorMuon Variance Reduction
Gradient norms are normalized using an adaptive second moment per-row or per-column:
```python
# [train.py:338-348]()
v_mean = g.float().square().mean(dim=red_dim, keepdim=True)
second_momentum_buffer.lerp_(v_mean, 1 - beta2)
step_size = second_momentum_buffer.clamp_min(1e-10).rsqrt()
# ... normalization and rescaling ...
g = g * final_scale
```

### 4. Cautious Weight Decay
Weight decay is applied only when the gradient and parameter have the same sign:
```python
# [train.py:350-354]()
mask = (g * stacked_params) >= 0
stacked_params.sub_(lr * g + lr * wd * stacked_params * mask)
```

**Sources:** [train.py:298-354](), [train.py:409-419]()

---

## Implementation: Compiled Kernels and CPU Tensors

### Torch.compile Usage
Both step functions are decorated with `@torch.compile(dynamic=False, fullgraph=True)` to generate specialized CUDA kernels:
- `adamw_step_fused` [train.py:306]()
- `muon_step_fused` [train.py:317]()

### CPU Tensors to Avoid Recompilation
The optimizer stores hyperparameters as 0-D CPU tensors to prevent `torch.compile` from recompiling when scalar values change [train.py:363-372](). These are updated each step and passed to the compiled functions.

```python
# [train.py:363-365]()
self._adamw_step_t = torch.tensor(0.0, dtype=torch.float32, device="cpu")
self._adamw_lr_t = torch.tensor(0.0, dtype=torch.float32, device="cpu")
```

**Sources:** [train.py:306-317](), [train.py:363-372](), [train.py:385-390](), [train.py:411-414]()

---

## Runtime Parameter Updates

During training, hyperparameters are adjusted each step in the main loop:

### Learning Rate and Momentum Schedules
- **LR Schedule**: `group["lr"] = group["initial_lr"] * lrm` [train.py:560-561]().
- **Muon Momentum**: `muon_momentum` increases from 0.85 → 0.95 over 300 steps [train.py:528-530]().
- **Muon Weight Decay**: `muon_weight_decay` decays linearly to 0 over the training duration [train.py:532-533]().

**Sources:** [train.py:519-534](), [train.py:556-564]()

---

# Page: Training Loop and Scheduling

# Training Loop and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



This page documents the training loop implementation in `train.py`, focusing on the time-based training philosophy, gradient accumulation mechanics, and the three-phase learning rate scheduling system. The training loop is designed to execute experiments within a fixed time budget while maximizing token throughput and enabling fair comparison across different architectural configurations.

For details on the model architecture being trained, see [GPT Model Architecture](#3.1.1). For the optimizer implementation, see [MuonAdamW Optimizer](#3.1.2). For the evaluation metrics produced by the training loop, see [Validation Bits Per Byte (val_bpb)](#5.1).

---

## Time-Based Training Philosophy

The autoresearch system enforces a **fixed wall-clock time budget** rather than a fixed number of training steps. This design choice ensures fair comparison across experiments that modify model size, batch size, or other hyperparameters that affect training throughput.

The training loop runs for exactly `TIME_BUDGET` seconds (300s from [prepare.py:27]()) of actual training time, excluding compilation and warmup overhead. The time budget is enforced by tracking accumulated training time and terminating when the budget is exhausted [train.py:603-604]().

### Training Execution Flow

The following diagram illustrates the lifecycle of a training run, mapping logical stages to the `train.py` implementation.

```mermaid
graph TB
    START["Start Training"] --> WARMUP["Warmup Steps (0-10)<br/>Exclude from time budget"]
    WARMUP --> LOOP["Training Loop<br/>while True"]
    
    subgraph "Main Loop (train.py:538-604)"
        LOOP --> SYNC1["torch.cuda.synchronize()<br/>t0 = time.time()"]
        SYNC1 --> GRADACCUM["Gradient Accumulation<br/>for micro_step in range(grad_accum_steps)"]
        GRADACCUM --> PROGRESS["Calculate progress<br/>total_training_time / TIME_BUDGET"]
        PROGRESS --> SCHEDULE["Apply Schedules<br/>get_lr_multiplier(progress)"]
        SCHEDULE --> OPTIM["optimizer.step()"]
        OPTIM --> ZERO["model.zero_grad(set_to_none=True)"]
        ZERO --> FASTFAIL{"NaN or loss > 100?"}
        FASTFAIL -->|Yes| ABORT["exit(1)"]
        FASTFAIL -->|No| SYNC2["torch.cuda.synchronize()<br/>t1 = time.time()"]
        SYNC2 --> UPDATETIME["if step > 10:<br/>total_training_time += (t1 - t0)"]
        UPDATETIME --> LOG["Print metrics via sys.stdout.write"]
        LOG --> TIMECHECK{"total_training_time >= TIME_BUDGET<br/>and step > 10?"}
        TIMECHECK -->|No| LOOP
        TIMECHECK -->|Yes| EVAL["Final Evaluation<br/>evaluate_bpb()"]
    end
    
    EVAL --> OUTPUT["Output val_bpb, peak_vram_mb, etc."]
    OUTPUT --> END["Exit"]
```

**Sources**: [train.py:538-604](), [prepare.py:27]()

---

## Gradient Accumulation

Gradient accumulation enables training with large effective batch sizes (`TOTAL_BATCH_SIZE`) despite GPU memory constraints. The system splits each optimizer step into multiple microbatch forward-backward passes.

### Calculation

The number of gradient accumulation steps is computed as:

```
grad_accum_steps = TOTAL_BATCH_SIZE / (DEVICE_BATCH_SIZE * MAX_SEQ_LEN)
```

Where:
- `TOTAL_BATCH_SIZE = 2^19` (524,288 tokens) - effective batch size [train.py:438]()
- `DEVICE_BATCH_SIZE = 128` - per-device microbatch size [train.py:451]()
- `MAX_SEQ_LEN = 2048` - sequence length from [prepare.py:24]()

### Implementation

The gradient accumulation loop [train.py:546-552]() handles the microbatching:

```mermaid
graph LR
    START["Optimizer Step"] --> LOOP["for micro_step in range(grad_accum_steps)"]
    LOOP --> FWD["Forward: loss = model(x, y)"]
    FWD --> SCALE["Scale: loss = loss / grad_accum_steps"]
    SCALE --> BWD["Backward: loss.backward()"]
    BWD --> PREFETCH["Prefetch next batch<br/>x, y, epoch = next(train_loader)"]
    PREFETCH --> LOOP
    LOOP --> DONE["Gradients accumulated"]
```

Each microbatch computes gradients that are accumulated in parameter `.grad` buffers. The loss is scaled by `1 / grad_accum_steps` to maintain correct gradient magnitudes [train.py:548](). After all microbatches complete, `optimizer.step()` applies the accumulated gradients and `model.zero_grad(set_to_none=True)` resets the buffers [train.py:564-565]().

**Sources**: [train.py:438-451](), [train.py:495-497](), [train.py:546-552](), [train.py:564-565]()

---

## Three-Phase Learning Rate Schedule

The learning rate schedule has three phases controlled by `progress = total_training_time / TIME_BUDGET` [train.py:555]():

| Phase | Progress Range | Multiplier | Purpose |
|-------|---------------|------------|---------|
| **Warmup** | `[0, WARMUP_RATIO)` | `progress / WARMUP_RATIO` | Linear ramp-up from 0 to 1 |
| **Plateau** | `[WARMUP_RATIO, 1 - WARMDOWN_RATIO)` | `1.0` | Full learning rate |
| **Warmdown** | `[1 - WARMDOWN_RATIO, 1.0]` | Linear decay | `1.0 → FINAL_LR_FRAC` |

### Schedule Function

The `get_lr_multiplier(progress)` function [train.py:518-525]() implements this logic:

```python
def get_lr_multiplier(progress):
    if progress < WARMUP_RATIO:
        return progress / WARMUP_RATIO if WARMUP_RATIO > 0 else 1.0
    elif progress < 1.0 - WARMDOWN_RATIO:
        return 1.0
    else:
        cooldown = (1.0 - progress) / WARMDOWN_RATIO
        return cooldown * 1.0 + (1 - cooldown) * FINAL_LR_FRAC
```

### Default Hyperparameters

[train.py:445-447]():
- `WARMUP_RATIO = 0.0` - no warmup by default.
- `WARMDOWN_RATIO = 0.5` - second half of training is the decay phase.
- `FINAL_LR_FRAC = 0.0` - decay to zero.

### Application to Parameter Groups

The LR multiplier is applied to each parameter group's `initial_lr` [train.py:559-560]():

```python
for group in optimizer.param_groups:
    group["lr"] = group["initial_lr"] * lrm
```

The `initial_lr` for each group is captured during optimizer initialization in [train.py:264-265]().

**Sources**: [train.py:445-447](), [train.py:518-525](), [train.py:554-563]()

---

## Optimizer-Specific Schedules

In addition to the shared LR schedule, Muon parameter groups have their own schedules for momentum and weight decay.

### Muon Momentum Warmup

The `get_muon_momentum(step)` function [train.py:527-529]() implements a step-based momentum warmup:

```python
def get_muon_momentum(step):
    frac = min(step / 300, 1)
    return (1 - frac) * 0.85 + frac * 0.95
```

This linearly interpolates from `0.85` to `0.95` over the first 300 steps. Unlike the LR schedule, this is **step-based** rather than time-based [train.py:528]().

### Weight Decay Schedule

The `get_weight_decay(progress)` function [train.py:531-532]() decays weight decay to zero:

```python
def get_weight_decay(progress):
    return WEIGHT_DECAY * (1 - progress)
```

Starting from `WEIGHT_DECAY = 0.2` [train.py:443](), this linearly decays to `0.0` by the end of the time budget.

### Schedule Application Logic

The following diagram maps the scheduling functions to the `optimizer.param_groups` structure.

```mermaid
graph TB
    subgraph "Scheduling Logic (train.py:554-563)"
        CALC["Calculate Schedules"] --> LRM["lrm = get_lr_multiplier(progress)"]
        CALC --> MOM["muon_momentum = get_muon_momentum(step)"]
        CALC --> WD["muon_weight_decay = get_weight_decay(progress)"]
        
        LRM --> LOOP["for group in optimizer.param_groups"]
        MOM --> LOOP
        WD --> LOOP
        
        LOOP --> SETLR["group['lr'] = group['initial_lr'] * lrm"]
        SETLR --> CHECK{"group['kind'] == 'muon'?"}
        CHECK -->|Yes| SETMOM["group['momentum'] = muon_momentum"]
        SETMOM --> SETWD["group['weight_decay'] = muon_weight_decay"]
        CHECK -->|No| SKIP["Skip momentum/WD update"]
        SETWD --> NEXT["Next group"]
        SKIP --> NEXT
    end
```

**Sources**: [train.py:443](), [train.py:527-532](), [train.py:554-563]()

---

## Progress Tracking and Time Budget Enforcement

### Progress Calculation

The `progress` variable represents fractional completion of the time budget [train.py:555]():

```python
progress = min(total_training_time / TIME_BUDGET, 1.0)
```

### Warmup Exclusion

The first 10 steps are excluded from `total_training_time` to avoid counting PyTorch compilation and initialization overhead [train.py:578-579]():

```python
if step > 10:
    total_training_time += dt
```

### Time Budget Enforcement

Training terminates when both conditions are met [train.py:603-604]():

1. `step > 10` - past warmup.
2. `total_training_time >= TIME_BUDGET` - budget exhausted.

This ensures at least 11 steps execute before time-based termination, allowing throughput metrics to stabilize.

**Sources**: [train.py:540](), [train.py:555](), [train.py:574-579](), [train.py:603-604]()

---

## Fast-Fail Detection

To prevent wasting time on diverged runs, the training loop aborts immediately if the loss becomes NaN or explodes [train.py:569-572]():

```python
if math.isnan(train_loss_f) or train_loss_f > 100:
    print("FAIL")
    exit(1)
```

This fast-fail mechanism:
- **Detects NaN**: Catches numerical instability.
- **Detects Explosion**: A loss threshold of 100 indicates severe divergence.
- **Immediate Exit**: `exit(1)` terminates the process, allowing the agent to detect failure via exit codes.

**Sources**: [train.py:567-572]()

---

## Garbage Collection Management

Python's garbage collector can cause non-deterministic stalls. The loop manages GC explicitly to minimize interruptions [train.py:592-599]():

- **Step 0** [train.py:593-596](): `gc.collect()` cleans up initialization; `gc.freeze()` marks objects as permanent; `gc.disable()` turns off automatic collection.
- **Every 5000 steps** [train.py:597-598](): `gc.collect()` is called manually to prevent unbounded memory growth.

**Sources**: [train.py:592-599]()

---

## Final Evaluation and Metrics Output

After the training loop terminates, the model switches to `eval()` mode [train.py:611]() and outputs standardized metrics.

### Evaluation

The validation metric is computed using the fixed harness [train.py:613]():

```python
val_bpb = evaluate_bpb(model, tokenizer, DEVICE_BATCH_SIZE)
```

### Output Summary

The final summary is printed with labeled metrics for agent parsing [train.py:621-630]():

| Metric | Code Entity | Description |
|--------|-------------|-------------|
| `val_bpb` | `val_bpb` | Primary optimization target |
| `peak_vram_mb` | `torch.cuda.max_memory_allocated() / 1e6` | Soft constraint for hardware limits |
| `mfu_percent` | `mfu` | Training efficiency metric |
| `total_tokens_M` | `total_tokens / 1e6` | Throughput summary |
| `num_params_M` | `sum(p.numel() for p in model.parameters()) / 1e6` | Model scale |

**Sources**: [train.py:611-631](), [prepare.py:26]()

---

# Page: prepare.py - Data and Evaluation

# prepare.py - Data and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)

</details>



`prepare.py` is the **immutable infrastructure layer** of autoresearch. It provides fixed constants, one-time data preparation, and runtime utilities that establish the rules for all experiments. The agent never modifies this file—it defines the platform on which experiments run.

This page covers the data pipeline, tokenizer training, dataloader implementation, and evaluation harness. For the mutable experimental layer that uses these utilities, see [train.py - The Mutable Core](#3.1). For the specific evaluation metric calculation, see [Validation Bits Per Byte (val_bpb)](#5.1).

**Sources**: [prepare.py:1-10](), [README.md:13-14]()

---

## Role in the System Architecture

The `prepare.py` file serves three distinct functions across the autoresearch lifecycle:

| Phase | Function | Output |
|-------|----------|--------|
| **One-time setup** | Download data shards, train BPE tokenizer | `~/.cache/autoresearch/` artifacts |
| **Build-time exports** | Define constants (MAX_SEQ_LEN, TIME_BUDGET, EVAL_TOKENS) | Platform parameters imported by `train.py` |
| **Runtime exports** | Provide utilities (Tokenizer, make_dataloader, evaluate_bpb) | Functions called during training |

The key architectural principle: **prepare.py is never modified by the agent**. This ensures all experiments are evaluated on the same data, with the same tokenizer, using the same metric calculation. Changes to model architecture, hyperparameters, or training loop in `train.py` remain fairly comparable because the evaluation infrastructure is frozen.

**Sources**: [prepare.py:1-10](), [README.md:13-14, 63-65]()

---

## Fixed Constants

The following constants define the experimental platform and are imported by `train.py`:

```python
MAX_SEQ_LEN = 2048       # Context length for all experiments
TIME_BUDGET = 300        # Training duration in seconds (5 minutes wall clock)
EVAL_TOKENS = 40 * 524288  # Validation tokens (~21M tokens)
```

**Sources**: [prepare.py:30-32]()

### Platform Configuration

Additional constants configure data sources and tokenizer training:

| Constant | Value | Purpose |
|----------|-------|---------|
| `CACHE_DIR` | `~/.cache/autoresearch` | Root directory for all artifacts |
| `DATA_DIR` | `{CACHE_DIR}/data` | Parquet shard storage |
| `TOKENIZER_DIR` | `{CACHE_DIR}/tokenizer` | Tokenizer artifacts |
| `BASE_URL` | HuggingFace dataset URL | Source for climbmix-400b-shuffle |
| `MAX_SHARD` | 6542 | Total available shards |
| `VAL_SHARD` | 6542 | Pinned validation shard (`shard_06542.parquet`) |
| `VOCAB_SIZE` | 8192 | BPE vocabulary size |

The pinned validation shard ensures all experiments evaluate on identical data. The training set comprises shards 0-6541 (or a subset if `--num-shards` is specified).

**Sources**: [prepare.py:38-52]()

---

## One-Time Setup Phase

### Setup Command Flow

```mermaid
graph TB
    CLI["uv run prepare.py<br/>[--num-shards N]<br/>[--download-workers W]"]
    
    CLI --> PARSE["argparse:<br/>num_shards=10<br/>download_workers=8"]
    
    PARSE --> DL_CHECK{"All shards<br/>downloaded?"}
    DL_CHECK -->|No| DOWNLOAD["download_data()"]
    DL_CHECK -->|Yes| DL_SKIP["Skip download"]
    
    DOWNLOAD --> POOL["Pool(workers)"]
    POOL --> SHARD1["download_single_shard(0)"]
    POOL --> SHARD2["download_single_shard(1)"]
    POOL --> SHARD3["download_single_shard(...)"]
    POOL --> VALSH["download_single_shard(6542)"]
    
    SHARD1 --> RETRY1["Retry loop:<br/>max 5 attempts<br/>exponential backoff"]
    SHARD2 --> RETRY2["Retry loop"]
    SHARD3 --> RETRY3["Retry loop"]
    VALSH --> RETRYV["Retry loop"]
    
    RETRY1 --> DATA_DONE["All shards in<br/>~/.cache/autoresearch/data/"]
    RETRY2 --> DATA_DONE
    RETRY3 --> DATA_DONE
    RETRYV --> DATA_DONE
    
    DL_SKIP --> TOK_CHECK
    DATA_DONE --> TOK_CHECK{"Tokenizer<br/>exists?"}
    
    TOK_CHECK -->|No| TRAIN_TOK["train_tokenizer()"]
    TOK_CHECK -->|Yes| TOK_SKIP["Skip training"]
    
    TRAIN_TOK --> ITER["text_iterator():<br/>Yield docs from<br/>training shards"]
    ITER --> RUSTBPE["rustbpe.train_from_iterator<br/>vocab_size=8188<br/>SPLIT_PATTERN"]
    RUSTBPE --> CONVERT["Convert to tiktoken.Encoding"]
    CONVERT --> SAVE_TOK["Save tokenizer.pkl"]
    SAVE_TOK --> BUILD_LUT["Build token_bytes<br/>lookup table"]
    BUILD_LUT --> SAVE_LUT["Save token_bytes.pt"]
    
    SAVE_LUT --> DONE["Ready to train"]
    TOK_SKIP --> DONE
```

**Diagram: One-time setup execution flow**

**Sources**: [prepare.py:371-389](), [prepare.py:91-114](), [prepare.py:141-203]()

---

## Data Download Pipeline

### Download Functions

The download pipeline uses parallel workers with retry logic:

```mermaid
graph LR
    subgraph "download_data()"
        INPUT["num_shards, download_workers"]
        IDS["Build shard ID list:<br/>range(num_shards) + [VAL_SHARD]"]
        CHECK["Count existing files"]
        POOL["multiprocessing.Pool(workers)"]
        MAP["pool.map(download_single_shard, ids)"]
    end
    
    subgraph "download_single_shard(index)"
        EXISTS{"File<br/>exists?"}
        URL["Build URL:<br/>BASE_URL/shard_{index:05d}.parquet"]
        ATTEMPT["attempt = 1..5"]
        GET["requests.get(url, stream=True)"]
        WRITE["Write to .tmp file"]
        RENAME["Rename .tmp → .parquet"]
        BACKOFF["Exponential backoff:<br/>sleep(2^attempt)"]
        
        EXISTS -->|Yes| RETURN_TRUE["Return True"]
        EXISTS -->|No| URL
        URL --> ATTEMPT
        ATTEMPT --> GET
        GET -->|Success| WRITE
        GET -->|Failure| BACKOFF
        WRITE --> RENAME
        RENAME --> RETURN_TRUE
        BACKOFF -->|Retry| ATTEMPT
        BACKOFF -->|Max attempts| RETURN_FALSE["Return False"]
    end
    
    INPUT --> IDS
    IDS --> CHECK
    CHECK --> POOL
    POOL --> MAP
    MAP --> EXISTS
```

**Diagram: Parallel download with retry logic**

The validation shard (6542) is always downloaded even if `--num-shards` is smaller, ensuring evaluation consistency. For details, see [Data Pipeline](#3.2.1).

**Sources**: [prepare.py:57-114]()

---

## Tokenizer Training Pipeline

### BPE Training Architecture

```mermaid
graph TB
    subgraph "Input: Parquet Shards"
        TRAIN_SHARDS["shard_00000.parquet<br/>...<br/>shard_06541.parquet"]
        VAL_SHARD["shard_06542.parquet<br/>(excluded from training)"]
    end
    
    subgraph "text_iterator()"
        LIST["list_parquet_files():<br/>All .parquet files"]
        FILTER["Filter out VAL_FILENAME"]
        ITERATE["Iterate row groups"]
        YIELD["Yield text[:10000]<br/>up to 1B chars"]
    end
    
    subgraph "rustbpe Training"
        RUSTBPE["rustbpe.Tokenizer()"]
        TRAIN["train_from_iterator(<br/>text_iterator(),<br/>vocab_size=8188,<br/>pattern=SPLIT_PATTERN)"]
        MERGES["Get mergeable_ranks"]
        PATTERN["Get pattern"]
    end
    
    subgraph "tiktoken Conversion"
        SPECIAL["Add special tokens:<br/>&lt;|reserved_0|&gt;..&lt;|reserved_3|&gt;"]
        ENC["tiktoken.Encoding(<br/>mergeable_ranks,<br/>special_tokens,<br/>pat_str)"]
        PICKLE["Save tokenizer.pkl"]
    end
    
    subgraph "token_bytes Lookup"
        LOOP["For each token_id in vocab"]
        DECODE["enc.decode([token_id])"]
        CHECK{"Special<br/>token?"}
        UTF8["len(token_str.encode('utf-8'))"]
        ZERO["Byte length = 0"]
        TENSOR["torch.tensor(token_bytes_list)"]
        SAVE["Save token_bytes.pt"]
    end
    
    TRAIN_SHARDS --> LIST
    LIST --> FILTER
    FILTER --> ITERATE
    ITERATE --> YIELD
    YIELD --> RUSTBPE
    RUSTBPE --> TRAIN
    TRAIN --> MERGES
    TRAIN --> PATTERN
    
    MERGES --> SPECIAL
    PATTERN --> SPECIAL
    SPECIAL --> ENC
    ENC --> PICKLE
    
    ENC --> LOOP
    LOOP --> DECODE
    DECODE --> CHECK
    CHECK -->|Yes| ZERO
    CHECK -->|No| UTF8
    ZERO --> TENSOR
    UTF8 --> TENSOR
    TENSOR --> SAVE
```

**Diagram: Tokenizer training and artifact generation**

The training process uses the `rustbpe` library and converts the results to a `tiktoken.Encoding`. It also builds a `token_bytes` lookup table for BPB metric calculation. For details, see [Tokenizer Training](#3.2.2).

**Sources**: [prepare.py:119-203]()

### Special Tokens and BOS Alignment

```python
SPECIAL_TOKENS = [f"<|reserved_{i}|>" for i in range(4)]
BOS_TOKEN = "<|reserved_0|>"
```

The tokenizer reserves 4 special tokens. `<|reserved_0|>` serves as the BOS (beginning of sequence) token, used by the dataloader to mark document boundaries. Special tokens have byte length 0 in the `token_bytes` lookup, excluding them from BPB calculation.

**Sources**: [prepare.py:50-51](), [prepare.py:186-193]()

---

## Runtime Exports

### Tokenizer Class

The `Tokenizer` class wraps `tiktoken.Encoding` for use in `train.py`:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `from_directory()` | `cls, tokenizer_dir` → `Tokenizer` | Load from `tokenizer.pkl` |
| `get_vocab_size()` | `self` → `int` | Return vocabulary size (8192) |
| `get_bos_token_id()` | `self` → `int` | Return BOS token ID |
| `encode()` | `self, text, prepend, num_threads` → `list[int]` or `list[list[int]]` | Encode text with optional BOS prepend |
| `decode()` | `self, ids` → `str` | Decode token IDs to text |

**Sources**: [prepare.py:209-245]()

---

## BOS-Aligned Best-Fit Packing Dataloader

### Dataloader Architecture

```mermaid
graph TB
    subgraph "make_dataloader(tokenizer, B, T, split, buffer_size)"
        PARAMS["Parameters:<br/>B = batch size<br/>T = sequence length<br/>split = 'train' or 'val'<br/>buffer_size = 1000"]
        
        INIT["Initialize:<br/>row_capacity = T + 1<br/>doc_buffer = []<br/>epoch = 1"]
        
        ALLOC["Preallocate buffers:<br/>row_buffer[B, T+1]<br/>cpu_buffer[2*B*T] (pinned)<br/>gpu_buffer[2*B*T] (CUDA)"]
    end
    
    subgraph "Infinite Loop"
        ROW_LOOP["for row_idx in range(B)"]
        POS["pos = 0"]
        
        FILL_CHECK{"pos < T+1?"}
        BUF_CHECK{"doc_buffer<br/>< buffer_size?"}
        REFILL["refill_buffer():<br/>- next(_document_batches)<br/>- tokenizer.encode(batch, prepend=BOS)<br/>- extend doc_buffer"]
        
        REMAIN["remaining = T+1 - pos"]
        BEST_FIT["Find largest doc where<br/>len(doc) <= remaining"]
        
        FOUND{"Doc<br/>found?"}
        USE_BEST["doc = doc_buffer.pop(best_idx)<br/>row_buffer[row_idx, pos:pos+len(doc)] = doc<br/>pos += len(doc)"]
        
        CROP["Find shortest doc<br/>doc = doc_buffer.pop(shortest_idx)<br/>row_buffer[row_idx, pos:pos+remaining] = doc[:remaining]<br/>pos += remaining"]
    end
    
    subgraph "Yield Batch"
        COPY_CPU["cpu_inputs = row_buffer[:, :-1]<br/>cpu_targets = row_buffer[:, 1:]"]
        COPY_GPU["gpu_buffer.copy_(cpu_buffer, non_blocking=True)"]
        YIELD["yield inputs, targets, epoch"]
    end
    
    PARAMS --> INIT
    INIT --> ALLOC
    ALLOC --> ROW_LOOP
    ROW_LOOP --> POS
    POS --> FILL_CHECK
    
    FILL_CHECK -->|Yes| BUF_CHECK
    FILL_CHECK -->|No| COPY_CPU
    
    BUF_CHECK -->|Yes| REFILL
    BUF_CHECK -->|No| REMAIN
    REFILL --> REMAIN
    
    REMAIN --> BEST_FIT
    BEST_FIT --> FOUND
    
    FOUND -->|Yes| USE_BEST
    FOUND -->|No| CROP
    
    USE_BEST --> FILL_CHECK
    CROP --> FILL_CHECK
    
    COPY_CPU --> COPY_GPU
    COPY_GPU --> YIELD
    YIELD --> ROW_LOOP
```

**Diagram: BOS-aligned best-fit packing algorithm**

The dataloader implements **BOS-aligned best-fit packing**, ensuring 100% token utilization with no padding. For details, see [Data Pipeline](#3.2.1).

**Sources**: [prepare.py:276-337]()

---

## Evaluation Harness

### evaluate_bpb Function

The `evaluate_bpb()` function is the **fixed ground truth metric** for all experiments. It must never be modified to ensure fair comparison.

```mermaid
graph TB
    CALL["evaluate_bpb(model, tokenizer, batch_size)"]
    
    LOAD_LUT["token_bytes = get_token_bytes(device='cuda')"]
    LOADER["val_loader = make_dataloader(<br/>tokenizer, batch_size, MAX_SEQ_LEN, 'val')"]
    STEPS["steps = EVAL_TOKENS // (batch_size * MAX_SEQ_LEN)"]
    
    INIT["total_nats = 0.0<br/>total_bytes = 0"]
    
    LOOP["for _ in range(steps)"]
    BATCH["x, y, _ = next(val_loader)"]
    FORWARD["loss_flat = model(x, y, reduction='none').view(-1)"]
    TARGETS["y_flat = y.view(-1)"]
    
    LUT["nbytes = token_bytes[y_flat]"]
    MASK["mask = (nbytes > 0)"]
    
    SUM_NATS["total_nats += (loss_flat * mask).sum()"]
    SUM_BYTES["total_bytes += nbytes.sum()"]
    
    CONVERT["return total_nats / (log(2) * total_bytes)"]
    
    CALL --> LOAD_LUT
    CALL --> LOADER
    CALL --> STEPS
    LOADER --> INIT
    STEPS --> INIT
    LOAD_LUT --> INIT
    
    INIT --> LOOP
    LOOP --> BATCH
    BATCH --> FORWARD
    BATCH --> TARGETS
    FORWARD --> LUT
    TARGETS --> LUT
    LUT --> MASK
    MASK --> SUM_NATS
    MASK --> SUM_BYTES
    SUM_NATS --> LOOP
    SUM_BYTES --> LOOP
    LOOP --> CONVERT
```

**Diagram: Bits per byte evaluation computation**

The BPB metric is **vocab-size independent**, allowing fair comparison across different tokenization strategies. For details, see [Evaluation Harness](#3.2.3).

**Sources**: [prepare.py:343-365](), [README.md:17]()

---

## Artifact Storage

All artifacts are stored in `~/.cache/autoresearch/`:

```
~/.cache/autoresearch/
├── data/
│   ├── shard_00000.parquet
│   ├── ...
│   └── shard_06542.parquet  (validation shard)
└── tokenizer/
    ├── tokenizer.pkl         (tiktoken.Encoding)
    └── token_bytes.pt        (torch.Tensor[vocab_size])
```

**Sources**: [prepare.py:38-40](), [README.md:33-34]()

---

## Immutability Rationale

The design philosophy requires `prepare.py` to be **immutable** for several reasons:

| Reason | Consequence if Modified |
|--------|-------------------------|
| **Fair comparison** | Changing `MAX_SEQ_LEN` or `EVAL_TOKENS` would make `val_bpb` incomparable |
| **Reproducibility** | Different tokenizers would produce different token streams |
| **Platform definition** | `TIME_BUDGET` defines the fixed 5-minute training window |
| **Metric consistency** | Modifying `evaluate_bpb` could artificially improve scores |

**Sources**: [README.md:13-14, 63-65](), [prepare.py:1-10]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)

</details>



## Purpose and Scope

This page documents the data pipeline in `prepare.py`, covering how the autoresearch system downloads, organizes, and loads training data at runtime. Specifically, this includes: dataset structure and storage, download mechanisms, train/validation split, and the BOS-aligned best-fit packing dataloader implementation.

The pipeline is designed to be immutable; while the agent modifies `train.py`, `prepare.py` remains a fixed infrastructure layer to ensure that all experiments are evaluated on the same data distribution and sequence length [prepare.py:27-32]().

## Dataset Overview

The autoresearch system uses the `climbmix-400b-shuffle` dataset from Hugging Face, a large-scale pretraining corpus stored as parquet shards.

### Dataset Configuration

| Parameter | Value | Location |
|-----------|-------|----------|
| Dataset Name | `climbmix-400b-shuffle` | [prepare.py:41]() |
| Base URL | `https://huggingface.co/datasets/karpathy/climbmix-400b-shuffle/resolve/main` | [prepare.py:41]() |
| Total Shards | 6543 (indices 0-6542) | [prepare.py:42]() |
| Shard Format | Parquet (`.parquet`) | [prepare.py:59]() |
| Cache Location | `~/.cache/autoresearch/data/` | [prepare.py:38-39]() |
| Training Shards | 0-6541 (all except last) | [prepare.py:94-95]() |
| Validation Shard | 6542 (pinned last shard) | [prepare.py:43-44]() |

The train/validation split is deterministic: the last shard (`shard_06542.parquet`) is reserved for validation [prepare.py:43-44](). This ensures consistent evaluation across all experiments.

**Sources:** [prepare.py:38-44](), [prepare.py:91-98]()

---

## Cache Directory Structure

All downloaded data and generated tokenizer artifacts are stored in a persistent cache directory to avoid redundant downloads and compute across experiments.

### Directory Layout

```
~/.cache/autoresearch/
├── data/
│   ├── shard_00000.parquet
│   ├── shard_00001.parquet
│   ├── ...
│   ├── shard_06541.parquet
│   └── shard_06542.parquet    # VAL_SHARD
└── tokenizer/
    ├── tokenizer.pkl          # tiktoken Encoding
    └── token_bytes.pt         # torch.Tensor for BPB calc
```

The `CACHE_DIR` constant defines the root cache location [prepare.py:38](). The `DATA_DIR` contains the raw parquet shards [prepare.py:39](), while `TOKENIZER_DIR` holds the BPE model and the token byte-length lookup table [prepare.py:40]().

**Diagram: Cache Directory Structure**

```mermaid
graph TB
    CACHE["~/.cache/autoresearch/<br/>(CACHE_DIR)"]
    DATA["data/<br/>(DATA_DIR)"]
    TOK["tokenizer/<br/>(TOKENIZER_DIR)"]
    
    CACHE --> DATA
    CACHE --> TOK
    
    DATA --> S0["shard_00000.parquet"]
    DATA --> S1["shard_00001.parquet"]
    DATA --> SDOTS["..."]
    DATA --> S6541["shard_06541.parquet<br/>(Train)"]
    DATA --> S6542["shard_06542.parquet<br/>(VAL_SHARD)"]
    
    TOK --> TPKL["tokenizer.pkl"]
    TOK --> TBYTES["token_bytes.pt"]
    
    subgraph "Training Shards"
        S0
        S1
        SDOTS
        S6541
    end
    
    subgraph "Pinned Validation"
        S6542
    end
```

**Sources:** [prepare.py:38-44](), [prepare.py:143-144]()

---

## Download Mechanism

The data pipeline downloads parquet shards with parallel execution and automatic retry logic via `download_data`.

### Download Functions

#### `download_single_shard(index)`
Downloads a single parquet shard with retry logic [prepare.py:57-88]().
- **Idempotent**: Skips download if file already exists [prepare.py:61-62]().
- **Retry logic**: Up to 5 attempts with exponential backoff (`2 ** attempt`) [prepare.py:65-87]().
- **Atomic writes**: Streams to a `.tmp` file and renames on success to prevent corrupted partial files [prepare.py:70-75]().

#### `download_data(num_shards, download_workers=8)`
Orchestrates parallel downloads of multiple shards using `multiprocessing.Pool` [prepare.py:91-113](). It ensures the pinned `VAL_SHARD` is always included in the download list [prepare.py:96-97]().

**Diagram: Download Process Flow**

```mermaid
sequenceDiagram
    participant Main as "prepare.py main"
    participant DD as "download_data()"
    participant Pool as "multiprocessing.Pool"
    participant DSS as "download_single_shard()"
    participant HF as "Hugging Face"
    participant FS as "File System"
    
    Main->>DD: "download_data(num_shards)"
    
    DD->>FS: "Check existing shards"
    FS-->>DD: "N existing"
    
    alt All shards exist
        DD-->>Main: "Return"
    else Need downloads
        DD->>Pool: "Spawn workers (default 8)"
        
        par Parallel Downloads
            Pool->>DSS: "download_single_shard(idx)"
        end
        
        DSS->>FS: "Check if shard exists"
        alt Shard exists
            DSS-->>Pool: "True"
        else Need download
            loop Retry up to 5 times
                DSS->>HF: "GET parquet stream"
                HF-->>DSS: "Chunks"
                DSS->>FS: "Write to .tmp"
                alt Success
                    DSS->>FS: "Rename .tmp to .parquet"
                    DSS-->>Pool: "True"
                else Failure
                    DSS->>FS: "Cleanup .tmp"
                    DSS->>DSS: "Backoff sleep"
                end
            end
        end
        
        Pool-->>DD: "Results list"
        DD-->>Main: "Report ok/total"
    end
```

**Sources:** [prepare.py:57-113]()

---

## Data Loading at Runtime

During training and evaluation, `prepare.py` provides an infinite iterator over document batches.

### `_document_batches(split, tokenizer_batch_size=128)`
This is an infinite generator that yields batches of raw text strings [prepare.py:243-258]().
- **Split Logic**: If `split="train"`, it excludes the `VAL_FILENAME` [prepare.py:246](). If `split="val"`, it uses *only* the `VAL_FILENAME` [prepare.py:247]().
- **Iteration**: It reads shards sequentially using `pyarrow.parquet.ParquetFile`, then row groups within shards [prepare.py:249-253]().
- **Epoch Tracking**: Increments an `epoch` counter every time it finishes iterating through the assigned shard list [prepare.py:248, 258]().

**Sources:** [prepare.py:243-258]()

---

## BOS-Aligned Best-Fit Packing Dataloader

The `make_dataloader()` function implements a packing algorithm that achieves 100% token utilization (no padding) while ensuring every sequence starts with a BOS token.

### Design Philosophy
The dataloader enforces three invariants:
1. **BOS-aligned**: Every row in the batch starts with the `<|reserved_0|>` (BOS) token [prepare.py:51, 278]().
2. **Best-fit packing**: To minimize document cropping, the loader tries to fit whole documents into the remaining space of a sequence [prepare.py:302-308]().
3. **100% utilization**: If no document fits, it crops the shortest available document to fill the sequence exactly [prepare.py:310-316]().

### Packing Algorithm Implementation
The loader maintains a `doc_buffer` of tokenized documents [prepare.py:269]().

1. **Refill**: When the buffer drops below `buffer_size` (default 1000), it fetches more text batches via `_document_batches`, tokenizes them using the `tiktoken` encoding, and prepends the `BOS_TOKEN` [prepare.py:271-278]().
2. **Packing Loop**: For each row in the batch:
   - It calculates `remaining` space [prepare.py:300]().
   - It performs a linear search for the largest document in the buffer that fits in `remaining` [prepare.py:302-305]().
   - If found, that document is popped and appended to the row [prepare.py:306-308]().
   - If no document fits, it pops the shortest document and crops it to fit exactly [prepare.py:310-316]().
3. **Target Generation**: Targets are simply the inputs shifted by one [prepare.py:320]().

**Diagram: Best-Fit Packing Logic**

```mermaid
flowchart TD
    Start["make_dataloader loop"]
    CheckBuf{"doc_buffer < buffer_size?"}
    Refill["Fetch text batch<br/>Tokenize<br/>Prepend BOS"]
    
    SubRow["For each row in B"]
    CalcRem["remaining = T + 1 - pos"]
    Search["Search doc_buffer for<br/>max(len) <= remaining"]
    
    Found{"Found?"}
    Pack["Append whole doc<br/>pos += len(doc)"]
    Crop["Pop shortest doc<br/>Append first 'remaining' tokens<br/>pos += remaining"]
    
    NextRow{"pos == T + 1?"}
    Yield["Copy to pinned memory<br/>Transfer to GPU<br/>Yield (X, Y, epoch)"]

    Start --> CheckBuf
    CheckBuf -- "Yes" --> Refill
    CheckBuf -- "No" --> SubRow
    Refill --> SubRow
    SubRow --> CalcRem
    CalcRem --> Search
    Search --> Found
    Found -- "Yes" --> Pack
    Found -- "No" --> Crop
    Pack --> NextRow
    Crop --> NextRow
    NextRow -- "No" --> CalcRem
    NextRow -- "Yes" --> Yield
    Yield --> Start
```

**Sources:** [prepare.py:260-321]()

---

## Memory Layout and Pinned Transfers

To maximize training throughput, the dataloader uses pre-allocated pinned memory buffers for asynchronous CPU-to-GPU transfers.

- **`cpu_buffer`**: A pinned `torch.Tensor` of size `2 * B * T` created with `pin_memory=True` [prepare.py:281]().
- **`gpu_buffer`**: A CUDA `torch.Tensor` of the same size [prepare.py:282]().
- **Views**: `cpu_inputs` and `cpu_targets` are views into the pinned buffer [prepare.py:284-285]().

When a batch is ready, it is copied into the pinned CPU buffer and then transferred to the GPU using `non_blocking=True` [prepare.py:319-321](). This allows the CPU to begin packing the next batch while the GPU processes the current one.

**Sources:** [prepare.py:280-321]()

---

## Summary of Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `MAX_SEQ_LEN` | 2048 | The context length `T` used by the dataloader [prepare.py:30](). |
| `BOS_TOKEN` | `<|reserved_0|>` | Prepended to every document in the packing buffer [prepare.py:51, 278](). |
| `VOCAB_SIZE` | 8192 | Total size of the vocabulary including special tokens [prepare.py:45](). |
| `EVAL_TOKENS` | 20,971,520 | Fixed number of tokens used for `val_bpb` calculation [prepare.py:32](). |

**Sources:** [prepare.py:30-51]()

---

# Page: Tokenizer Training

# Tokenizer Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)

</details>



This page documents the one-time BPE tokenizer training process in autoresearch. The tokenizer is trained during the initial `prepare.py` execution and saved as immutable infrastructure for all subsequent experiments.

For runtime tokenizer usage in `train.py`, see [Data Pipeline](#3.2.1). For evaluation metrics that depend on the tokenizer, see [Evaluation Harness](#3.2.3).

## Overview

The tokenizer training process occurs in the `train_tokenizer()` function [prepare.py:141-196]() and consists of three phases:

1.  **BPE Training**: Train a byte-pair encoding tokenizer using `rustbpe` on training data shards.
2.  **Tiktoken Conversion**: Convert the trained merges to a `tiktoken.Encoding` object for runtime efficiency.
3.  **Byte Lookup Generation**: Build a `token_bytes.pt` tensor mapping token IDs to their UTF-8 byte lengths for BPB evaluation.

All outputs are saved to `~/.cache/autoresearch/tokenizer/` [prepare.py:40]() and reused across all experiments. The tokenizer is trained only once and never modified by the autonomous agent.

**Sources**: [prepare.py:38-40](), [prepare.py:141-203]()

## Training Workflow

The following diagram shows the complete tokenizer training pipeline from data shards to runtime artifacts, mapping system functions to their generated entities:

```mermaid
graph TB
    subgraph "Input Data Space"
        SHARDS["Training Parquet Shards<br/>(exclude VAL_FILENAME)"]
        CONFIG["Configuration Constants<br/>VOCAB_SIZE=8192<br/>SPLIT_PATTERN<br/>SPECIAL_TOKENS"]
    end
    
    subgraph "Code Execution Space (prepare.py)"
        TEXT_ITER["text_iterator()<br/>Yield documents<br/>max_chars=1B"]
        RUSTBPE["rustbpe.Tokenizer()<br/>train_from_iterator()"]
        MERGES["mergeable_ranks dict<br/>bytes → rank"]
        SPECIAL_MAP["special_tokens dict<br/>name → token_id"]
    end
    
    subgraph "Tiktoken Conversion"
        TK_ENC["tiktoken.Encoding<br/>name='rustbpe'<br/>pat_str=pattern<br/>mergeable_ranks<br/>special_tokens"]
        PICKLE["tokenizer.pkl<br/>Pickled Encoding object"]
    end
    
    subgraph "Byte Lookup Generation"
        DECODE_LOOP["For each token_id<br/>in range(enc.n_vocab)"]
        GET_BYTES["enc.decode([token_id])<br/>.encode('utf-8')<br/>len()"]
        TENSOR["token_bytes_list<br/>dtype=int32"]
        SAVE_PT["token_bytes.pt<br/>torch.save()"]
    end
    
    subgraph "Filesystem Artifacts (CACHE_DIR)"
        PKL_OUT["tokenizer.pkl<br/>~164 KB"]
        PT_OUT["token_bytes.pt<br/>~32 KB"]
    end
    
    SHARDS --> TEXT_ITER
    CONFIG --> RUSTBPE
    TEXT_ITER --> RUSTBPE
    RUSTBPE --> MERGES
    CONFIG --> SPECIAL_MAP
    MERGES --> TK_ENC
    SPECIAL_MAP --> TK_ENC
    TK_ENC --> PICKLE
    PICKLE --> PKL_OUT
    
    TK_ENC --> DECODE_LOOP
    DECODE_LOOP --> GET_BYTES
    GET_BYTES --> TENSOR
    TENSOR --> SAVE_PT
    SAVE_PT --> PT_OUT
```

**Sources**: [prepare.py:119-203]()

## Phase 1: BPE Training with rustbpe

The first phase trains the BPE tokenizer using the `rustbpe` library [prepare.py:22](), which provides a fast Rust implementation of byte-pair encoding.

### Text Iteration

The `text_iterator()` function [prepare.py:125-139]() streams documents from training parquet shards, excluding the pinned validation shard:

```python
# prepare.py:125-138
def text_iterator(max_chars=1_000_000_000, doc_cap=10_000):
    """Yield documents from training split (all shards except pinned val shard)."""
    parquet_paths = [p for p in list_parquet_files() if not p.endswith(VAL_FILENAME)]
    # ... yields up to 1 billion characters
```

Documents are capped at 10,000 characters each to prevent extremely long documents from dominating the training data [prepare.py:134](). The iterator terminates after processing 1 billion characters total [prepare.py:137-138]().

**Sources**: [prepare.py:125-139]()

### rustbpe Training Call

The core training operation uses `rustbpe.Tokenizer.train_from_iterator()` [prepare.py:163]():

```python
# prepare.py:161-163
tokenizer = rustbpe.Tokenizer()
vocab_size_no_special = VOCAB_SIZE - len(SPECIAL_TOKENS)
tokenizer.train_from_iterator(text_iterator(), vocab_size_no_special, pattern=SPLIT_PATTERN)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `vocab_size` | 8188 | `VOCAB_SIZE` (8192) minus 4 special tokens [prepare.py:45, 50, 162]() |
| `pattern` | GPT-4 style regex | Defines token boundaries [prepare.py:48]() |
| Training data | ~1B characters | Subset of training shards [prepare.py:125]() |

**Sources**: [prepare.py:45-51](), [prepare.py:161-163]()

### Split Pattern

The split pattern [prepare.py:48]() defines how text is segmented before BPE merging:

```python
# prepare.py:48
SPLIT_PATTERN = r"""'(?i:[sdmt]|ll|ve|re)|[^\r\n\p{L}\p{N}]?+\p{L}+|\p{N}{1,2}| ?[^\s\p{L}\p{N}]++[\r\n]*|\s*[\r\n]|\s+(?!\S)|\s+"""
```

This GPT-4 style pattern handles contractions, letter sequences, and whitespace. Notably, it uses `\p{N}{1,2}` for numbers (1-2 digit chunks) instead of GPT-4's 1-3 [prepare.py:47-48]().

**Sources**: [prepare.py:47-48]()

### Special Tokens

Four reserved special tokens are defined [prepare.py:50-51]():

| Token | ID | Purpose |
|-------|-----|---------|
| `<|reserved_0|>` | 8188 | `BOS_TOKEN` (beginning of sequence) |
| `<|reserved_1|>` | 8189 | Reserved for future use |
| `<|reserved_2|>` | 8190 | Reserved for future use |
| `<|reserved_3|>` | 8191 | Reserved for future use |

These tokens are assigned IDs after all BPE merges, occupying the final indices to reach the target `VOCAB_SIZE` of 8192 [prepare.py:168-169]().

**Sources**: [prepare.py:50-51](), [prepare.py:168-169]()

## Phase 2: Tiktoken Conversion

After `rustbpe` training completes, the learned merges are converted to a `tiktoken.Encoding` object [prepare.py:170-175]() for runtime efficiency.

```python
# prepare.py:166-179
pattern = tokenizer.get_pattern()
mergeable_ranks = {bytes(k): v for k, v in tokenizer.get_mergeable_ranks()}
tokens_offset = len(mergeable_ranks)
special_tokens = {name: tokens_offset + i for i, name in enumerate(SPECIAL_TOKENS)}
enc = tiktoken.Encoding(
    name="rustbpe",
    pat_str=pattern,
    mergeable_ranks=mergeable_ranks,
    special_tokens=special_tokens,
)
with open(tokenizer_pkl, "wb") as f:
    pickle.dump(enc, f)
```

The `tiktoken.Encoding` object provides fast C++ implementations for encoding and decoding, making it significantly more efficient than pure Python at runtime.

**Sources**: [prepare.py:166-179]()

## Phase 3: Token Bytes Lookup Generation

The final phase builds a lookup table mapping each token ID to its UTF-8 byte length [prepare.py:185-196](). This is critical for the vocabulary-size-independent BPB evaluation metric.

### Byte Counting Process

For each token in the vocabulary, the system decodes the token ID to a string, then encodes it as UTF-8 to count the byte length [prepare.py:189-193](). Special tokens map to 0 bytes to ensure they do not affect the BPB denominator [prepare.py:191-192]().

```python
# prepare.py:186-194
special_set = set(SPECIAL_TOKENS)
token_bytes_list = []
for token_id in range(enc.n_vocab):
    token_str = enc.decode([token_id])
    if token_str in special_set:
        token_bytes_list.append(0)
    else:
        token_bytes_list.append(len(token_str.encode("utf-8")))
token_bytes_tensor = torch.tensor(token_bytes_list, dtype=torch.int32)
```

**Sources**: [prepare.py:186-194]()

### Output Artifact

The tensor is saved as `token_bytes.pt` [prepare.py:196](). At runtime, this is loaded via `get_token_bytes()` [prepare.py:248-251]():

```python
# prepare.py:248-251
def get_token_bytes(device="cpu"):
    path = os.path.join(TOKENIZER_DIR, "token_bytes.pt")
    with open(path, "rb") as f:
        return torch.load(f, map_location=device)
```

**Sources**: [prepare.py:195-196](), [prepare.py:248-251]()

## Runtime Integration

The trained tokenizer artifacts are consumed at runtime via the `Tokenizer` class wrapper [prepare.py:209-245]().

```mermaid
graph TB
    subgraph "Infrastructure Layer (prepare.py)"
        TOK_CLASS["class Tokenizer"]
        FROM_DIR["Tokenizer.from_directory()"]
        GET_BYTES["get_token_bytes()"]
    end
    
    subgraph "Model Training (train.py)"
        INIT_TOK["tokenizer = Tokenizer.from_directory()"]
        INIT_BYTES["token_bytes = get_token_bytes()"]
    end
    
    subgraph "Functionality"
        ENCODE["tokenizer.encode()"]
        DECODE["tokenizer.decode()"]
        EVAL["evaluate_bpb()"]
    end
    
    FROM_DIR --> INIT_TOK
    GET_BYTES --> INIT_BYTES
    INIT_TOK --> ENCODE
    INIT_TOK --> DECODE
    INIT_BYTES --> EVAL
```

### Tokenizer Class

The `Tokenizer` class provides a minimal wrapper around the `tiktoken.Encoding` object:

| Method | Purpose | Code Reference |
|--------|---------|----------------|
| `from_directory()` | Load pickled encoding from `TOKENIZER_DIR` | [prepare.py:214-220]() |
| `get_vocab_size()` | Return total vocabulary size (8192) | [prepare.py:222-223]() |
| `get_bos_token_id()` | Return ID of `<|reserved_0|>` | [prepare.py:225-226]() |
| `encode()` | Tokenize text (with optional BOS prepending) | [prepare.py:228-241]() |
| `decode()` | Detokenize IDs back to string | [prepare.py:243-245]() |

**Sources**: [prepare.py:209-245]()

### BPB Evaluation Dependency

The `token_bytes.pt` file is critical for the `evaluate_bpb()` function [prepare.py:343-365](), which computes the vocabulary-size-independent evaluation metric. By using actual byte counts for each target token [prepare.py:361](), the metric remains comparable even if the agent were to modify architectural parameters.

**Sources**: [prepare.py:352](), [prepare.py:361-362]()

## Sanity Check

After training and conversion, a roundtrip sanity check verifies correctness [prepare.py:199-203]():

```python
# prepare.py:199-203
test = "Hello world! Numbers: 123. Unicode: 你好"
encoded = enc.encode_ordinary(test)
decoded = enc.decode(encoded)
assert decoded == test, f"Tokenizer roundtrip failed: {test!r} -> {decoded!r}"
```

This ensures that the final `tiktoken.Encoding` object accurately reconstructs original text, including Unicode characters and numbers.

**Sources**: [prepare.py:198-203]()

---

# Page: Evaluation Harness

# Evaluation Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)

</details>



## Purpose and Scope

The evaluation harness is the fixed, immutable evaluation system that measures model performance using the `evaluate_bpb` function in [prepare.py:327-349](). This function calculates the **bits per byte (BPB)** metric, which is vocabulary-size-independent and enables fair comparison across experiments that modify model architecture, tokenizer vocabulary size, or any other aspect of `train.py`.

This page documents the evaluation harness implementation and metric calculation. For information about the BPB metric's mathematical properties and why lower is better, see [Validation Bits Per Byte (val_bpb)](#5.1). For the broader data pipeline that includes tokenizer training and dataloaders, see [prepare.py - Data and Evaluation](#3.2).

**Sources:** [prepare.py:1-374]()

---

## The evaluate_bpb Function

The evaluation harness is implemented as a single function that serves as the immutable performance metric for all experiments:

```python
@torch.no_grad()
def evaluate_bpb(model, tokenizer, batch_size):
```

**Location:** [prepare.py:327-349]()

**Parameters:**
- `model`: The GPT model instance to evaluate (defined in `train.py`).
- `tokenizer`: Tokenizer instance (used to create the validation dataloader).
- `batch_size`: Number of sequences to process in parallel.

**Returns:** `float` — bits per byte on the validation set (lower is better).

**Sources:** [prepare.py:327-349]()

---

## Evaluation Flow

The evaluation process follows a deterministic sequence to ensure results are comparable across all agent-generated iterations.

**Diagram: Evaluation Logic Flow**
```mermaid
graph TD
    Start["evaluate_bpb called"] --> LoadBytes["Load token_bytes tensor"]
    LoadBytes --> CreateLoader["Create validation dataloader<br/>make_dataloader(tokenizer, batch_size, MAX_SEQ_LEN, 'val')"]
    CreateLoader --> CalcSteps["Calculate steps = EVAL_TOKENS / (batch_size * MAX_SEQ_LEN)"]
    CalcSteps --> InitAccum["Initialize accumulators:<br/>total_nats = 0.0<br/>total_bytes = 0"]
    InitAccum --> LoopStart{"Loop for 'steps' iterations"}
    
    LoopStart -->|For each step| GetBatch["x, y, _ = next(val_loader)"]
    GetBatch --> Forward["loss_flat = model(x, y, reduction='none').view(-1)"]
    Forward --> Flatten["y_flat = y.view(-1)"]
    Flatten --> GetBytes["nbytes = token_bytes[y_flat]"]
    GetBytes --> Mask["mask = nbytes > 0<br/>(exclude special tokens)"]
    Mask --> Accumulate["total_nats += (loss_flat * mask).sum().item()<br/>total_bytes += nbytes.sum().item()"]
    Accumulate --> LoopStart
    
    LoopStart -->|After all steps| Convert["Convert nats/byte to bits/byte:<br/>total_nats / (math.log(2) * total_bytes)"]
    Convert --> Return["Return val_bpb"]
```

**Sources:** [prepare.py:327-349]()

---

## BPB Metric Calculation

### Why Bits Per Byte

The BPB metric measures model performance in a way that is **independent of vocabulary size**. This is critical because:

1. The agent can modify tokenizer vocabulary size in `train.py`.
2. Different architectures may benefit from different vocab sizes.
3. Standard metrics like perplexity or cross-entropy loss scale with vocabulary size.
4. BPB normalizes by the actual byte content being predicted, providing a "universal" compression metric.

### Calculation Formula

The BPB calculation follows these steps:

| Step | Operation | Units |
|------|-----------|-------|
| 1. Forward pass | `model(x, y, reduction='none')` | nats per token |
| 2. Lookup bytes | `token_bytes[y_flat]` | bytes per token |
| 3. Mask special tokens | `nbytes > 0` | boolean mask |
| 4. Sum nats | `(loss_flat * mask).sum()` | total nats |
| 5. Sum bytes | `nbytes.sum()` | total bytes |
| 6. Convert to bits/byte | `nats / (log(2) * bytes)` | bits per byte |

The conversion from nats (natural log units) to bits uses the factor `1 / math.log(2)` ≈ 1.4427.

**Sources:** [prepare.py:336-349]()

### Special Token Handling

Special tokens (defined in [prepare.py:50]() as `<|reserved_0|>` through `<|reserved_3|>`) are assigned zero bytes during the token byte mapping process [prepare.py:186-214](). The evaluation harness explicitly excludes these tokens from the denominator to avoid metric distortion:

```python
mask = nbytes > 0  # Exclude special tokens (byte length 0)
total_nats += (loss_flat * mask).sum().item()
total_bytes += nbytes.sum().item()
```

This ensures that BOS tokens and other non-content tokens do not artificially inflate or deflate the model's performance score.

**Sources:** [prepare.py:346-348](), [prepare.py:186-214]()

---

## Token Bytes Lookup

### The token_bytes.pt Tensor

The `token_bytes` tensor is a crucial component created during tokenizer training. It maps every `token_id` in the vocabulary to its length in bytes.

**Diagram: Token Bytes Generation and Consumption**
```mermaid
graph LR
    subgraph "Tokenizer Training (one-time)"
        Train["train_tokenizer()"] --> Build["Build token_bytes lookup<br/>[prepare.py:185-214]"]
        Build --> Iterate["For token_id in range(VOCAB_SIZE)"]
        Iterate --> Decode["Decode token to bytes"]
        Decode --> Check{"Is special token?"}
        Check -->|Yes| Zero["Append 0"]
        Check -->|No| Count["Append len(bytes)"]
        Zero --> Tensor["torch.tensor(token_bytes_list, dtype=torch.int32)"]
        Count --> Tensor
        Tensor --> Save["torch.save(tensor, 'token_bytes.pt')"]
    end
    
    subgraph "Evaluation (every experiment)"
        Load["get_token_bytes(device='cuda')"] --> ReadFile["torch.load('token_bytes.pt')"]
        ReadFile --> UseEval["evaluate_bpb uses for<br/>byte count lookup"]
    end
    
    Save -.->|Cached for reuse| Load
```

**Creation:** [prepare.py:185-214]()  
**Loading:** [prepare.py:237-240]()  
**Usage:** [prepare.py:336]()

### Lookup Mechanism

The lookup process is optimized for GPU execution:

```python
token_bytes = get_token_bytes(device="cuda")  # Load once
# ... in evaluation loop:
y_flat = y.view(-1)           # Shape: [batch_size * seq_len]
nbytes = token_bytes[y_flat]  # Vectorized lookup, same shape
```

This single indexing operation converts all target token IDs to their corresponding byte counts simultaneously without CPU intervention.

**Sources:** [prepare.py:237-240](), [prepare.py:344-346]()

---

## Fixed Evaluation Parameters

The evaluation harness uses constants from [prepare.py:30-32]() to ensure consistency across the entire project lifecycle:

| Parameter | Value | Source | Purpose |
|-----------|-------|--------|---------|
| `MAX_SEQ_LEN` | 2048 | [prepare.py:30]() | Sequence length for validation batches |
| `EVAL_TOKENS` | 20,971,520 | [prepare.py:32]() | Total tokens to evaluate (40 * 524288) |
| `VAL_SHARD` | 6542 | [prepare.py:43]() | Pinned validation shard index |

### Number of Evaluation Steps

The number of batches processed is deterministic and calculated as follows:

```python
steps = EVAL_TOKENS // (batch_size * MAX_SEQ_LEN)
```

This ensures every experiment evaluates on **exactly the same amount of data**, regardless of the `batch_size` chosen in `train.py`.

**Sources:** [prepare.py:338](), [prepare.py:32]()

---

## Immutability and Fair Comparison

### Why the Harness Must Not Be Modified

The evaluation harness is explicitly **immutable**. Agents and researchers are forbidden from modifying `prepare.py`. This design choice is fundamental to the autoresearch system's integrity.

**Diagram: System Boundary and Metric Flow**
```mermaid
graph TB
    subgraph "Immutable Zone (prepare.py)"
        Harness["evaluate_bpb function<br/>[prepare.py:327-349]"]
        TokenBytes["token_bytes.pt<br/>Fixed lookup table"]
        Constants["MAX_SEQ_LEN, EVAL_TOKENS<br/>[prepare.py:30-32]"]
        ValData["Validation shard 6542<br/>Fixed data split"]
    end
    
    subgraph "Mutable Zone (train.py)"
        Model["GPT model architecture"]
        Optimizer["MuonAdamW optimizer"]
        Hyperparams["Batch size, learning rate, etc."]
    end
    
    subgraph "Agent Decision"
        Compare["Compare val_bpb to baseline"]
        Decision{"val_bpb improved?"}
        Keep["status=keep"]
        Discard["status=discard"]
    end
    
    Model -.->|"Passed as argument"| Harness
    Hyperparams -.->|"Batch size param"| Harness
    Harness -->|"Returns float"| Compare
    TokenBytes -->|"Used by"| Harness
    Constants -->|"Constrains"| Harness
    ValData -->|"Data source"| Harness
    
    Compare --> Decision
    Decision -->|Yes| Keep
    Decision -->|No| Discard
```

**Sources:** [prepare.py:324-325]()

### Fair Comparison Guarantees

By keeping the evaluation harness immutable, the system guarantees:

1. **Same metric definition** — All experiments use identical BPB calculation.
2. **Same data split** — All experiments evaluate on shard 6542.
3. **Same token count** — All experiments process exactly `EVAL_TOKENS`.
4. **Same sequence length** — All experiments use `MAX_SEQ_LEN` for validation.
5. **Vocab-size independence** — Architectural changes to vocabulary are fairly compared against the baseline.

**Sources:** [prepare.py:324-325]()

---

## Implementation Deep Dive

### Complete Code Walkthrough

The evaluation logic is structured to minimize GPU-CPU synchronization overhead:

1. **Setup Phase**: The `@torch.no_grad()` decorator disables gradient tracking [prepare.py:327](). The `token_bytes` tensor is loaded to the target device [prepare.py:336]().
2. **Accumulation Loop**: For each step, it fetches a batch from `make_dataloader` [prepare.py:341]().
3. **Forward Pass**: The model must support `reduction='none'` to return per-token losses [prepare.py:343]().
4. **Byte Lookup**: Target tokens `y` are flattened and used to index into the `token_bytes` tensor [prepare.py:344-345]().
5. **Masking**: A boolean mask `nbytes > 0` is created to exclude special tokens [prepare.py:346]().
6. **Reduction**: Losses and bytes are summed and moved to the CPU via `.item()` only at the end of each batch [prepare.py:347-348]().
7. **Final Calculation**: The ratio is converted from nats to bits using `math.log(2)` [prepare.py:349]().

**Sources:** [prepare.py:327-349]()

---

# Page: System Parameters

# System Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)
- [train.py](train.py)

</details>



This page documents the key constants and hyperparameters that control autoresearch behavior. Parameters are split into two categories based on system architecture: **infrastructure parameters** in `prepare.py` that establish fixed constraints for fair comparison, and **experiment parameters** in `train.py` that the agent modifies during autonomous research. For guidance on how the agent modifies these parameters, see [Modifying train.py Effectively](). For platform-specific tuning recommendations, see [Platform Adaptation and Forks]().

## Parameter Architecture

The system enforces a strict boundary between immutable infrastructure and mutable experimentation:

```mermaid
graph TB
    subgraph "prepare.py - Fixed Infrastructure"
        INFRA["Infrastructure Parameters<br/>(DO NOT MODIFY)"]
        MAX_SEQ["MAX_SEQ_LEN = 2048"]
        TIME_B["TIME_BUDGET = 300"]
        EVAL_T["EVAL_TOKENS = 40 * 524288"]
        VOCAB["VOCAB_SIZE = 8192"]
        
        INFRA --> MAX_SEQ
        INFRA --> TIME_B
        INFRA --> EVAL_T
        INFRA --> VOCAB
    end
    
    subgraph "train.py - Mutable Experiments"
        EXPER["Experiment Parameters<br/>(Agent Modifiable)"]
        DEPTH["DEPTH = 12"]
        MATRIX["MATRIX_LR = 0.04"]
        PATTERN["WINDOW_PATTERN = 'SSSL'"]
        BATCH["TOTAL_BATCH_SIZE = 2**19"]
        
        EXPER --> DEPTH
        EXPER --> MATRIX
        EXPER --> PATTERN
        EXPER --> BATCH
    end
    
    subgraph "Runtime Computation"
        CONFIG["GPTConfig dataclass"]
        MODEL["GPT model instance"]
        OPTIMIZER["MuonAdamW optimizer"]
        LOADER["make_dataloader"]
    end
    
    MAX_SEQ -.Used by.-> CONFIG
    MAX_SEQ -.Used by.-> LOADER
    TIME_B -.Enforces.-> LOOP["Training loop termination"]
    EVAL_T -.Controls.-> EVAL["evaluate_bpb function"]
    VOCAB -.Constrains.-> CONFIG
    
    DEPTH -.Drives.-> CONFIG
    PATTERN -.Drives.-> CONFIG
    BATCH -.Drives.-> ACCUM["grad_accum_steps"]
    MATRIX -.Drives.-> OPTIMIZER
    
    CONFIG --> MODEL
    MODEL --> OPTIMIZER
    
    style INFRA fill:#e1ffe1
    style EXPER fill:#ffe1e1
```

**Sources:** [prepare.py:27-32](), [train.py:432-451]()

## Infrastructure Parameters (prepare.py)

These constants are declared in `prepare.py` and must not be modified. They establish the fixed evaluation framework that ensures all experiments are fairly comparable.

### Core Constants

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `MAX_SEQ_LEN` | 2048 | [prepare.py:30]() | Context length for all models. Used by dataloader and evaluation. |
| `TIME_BUDGET` | 300 | [prepare.py:31]() | Wall clock training time in seconds (5 minutes). Excludes compilation/startup. |
| `EVAL_TOKENS` | 40 × 524288 = 20,971,520 | [prepare.py:32]() | Total tokens processed during validation to compute `val_bpb`. |

### Data and Tokenization

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `VOCAB_SIZE` | 8192 | [prepare.py:45]() | BPE tokenizer vocabulary size. |
| `SPLIT_PATTERN` | GPT-4 style regex | [prepare.py:48]() | BPE tokenization split pattern. |
| `SPECIAL_TOKENS` | 4 reserved tokens | [prepare.py:50]() | Special tokens including BOS. |
| `BOS_TOKEN` | `"<|reserved_0|>"` | [prepare.py:51]() | Beginning-of-sequence token for document alignment. |
| `VAL_SHARD` | 6542 | [prepare.py:43]() | Pinned validation shard (last shard in dataset). |
| `MAX_SHARD` | 6542 | [prepare.py:42]() | Maximum training shard index. |

### Storage Paths

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `CACHE_DIR` | `~/.cache/autoresearch` | [prepare.py:38]() | Root cache directory. |
| `DATA_DIR` | `~/.cache/autoresearch/data` | [prepare.py:39]() | Parquet shard storage. |
| `TOKENIZER_DIR` | `~/.cache/autoresearch/tokenizer` | [prepare.py:40]() | Tokenizer pickle and token_bytes storage. |

**Sources:** [prepare.py:26-51]()

### Why These Are Fixed

The infrastructure parameters establish three critical invariants:

1. **Time Budget Fairness**: `TIME_BUDGET = 300` ensures all experiments run for exactly 5 minutes (wall clock, after warmup), making `val_bpb` comparable across vastly different architectures (e.g., a 2-layer model vs. a 20-layer model). [prepare.py:31]()

2. **Metric Consistency**: `EVAL_TOKENS` and `MAX_SEQ_LEN` ensure the `evaluate_bpb()` function produces identical measurements regardless of model batch size or architecture changes. [prepare.py:30-32]()

3. **Data Reproducibility**: Pinned `VAL_SHARD` ensures all experiments evaluate on the same held-out data. [prepare.py:43]()

**Sources:** [prepare.py:27-32](), [prepare.py:343-365]()

## Experiment Parameters (train.py)

These hyperparameters are defined in `train.py` and are the primary targets for agent modification during autonomous research. The agent proposes changes to these values to improve `val_bpb`.

### Architecture Parameters

```mermaid
graph LR
    subgraph "Model Sizing"
        DEPTH["DEPTH = 12<br/>(line 450)"]
        ASPECT["ASPECT_RATIO = 64<br/>(line 433)"]
        HEAD["HEAD_DIM = 128<br/>(line 434)"]
        
        DEPTH --> CALC_DIM["model_dim = DEPTH × ASPECT_RATIO<br/>rounded to HEAD_DIM multiple"]
        ASPECT --> CALC_DIM
        HEAD --> CALC_DIM
        
        CALC_DIM --> NUM_HEADS["n_head = model_dim / HEAD_DIM"]
        
        NUM_HEADS --> CONFIG["GPTConfig instance<br/>(line 473-477)"]
        DEPTH --> CONFIG
    end
    
    subgraph "Attention Pattern"
        WINDOW["WINDOW_PATTERN = 'SSSL'<br/>(line 435)"]
        WINDOW --> SIZES["_compute_window_sizes()<br/>(line 195-206)"]
        SIZES --> ATTN["CausalSelfAttention.forward()<br/>window_size argument"]
    end
    
    subgraph "Batch Configuration"
        TOTAL["TOTAL_BATCH_SIZE = 2**19<br/>(line 438)"]
        DEVICE["DEVICE_BATCH_SIZE = 128<br/>(line 451)"]
        
        TOTAL --> ACCUM["grad_accum_steps =<br/>TOTAL / (DEVICE × MAX_SEQ_LEN)"]
        DEVICE --> ACCUM
        MAXSEQ["MAX_SEQ_LEN = 2048<br/>(from prepare.py)"] --> ACCUM
    end
```

**Sources:** [train.py:432-451](), [train.py:469-477](), [train.py:195-206]()

| Parameter | Default | Location | Purpose |
|-----------|---------|----------|---------|
| `DEPTH` | 12 | [train.py:450]() | Number of transformer layers. Primary model complexity knob. |
| `ASPECT_RATIO` | 64 | [train.py:433]() | Multiplier for model dimension: `model_dim = DEPTH × ASPECT_RATIO`. |
| `HEAD_DIM` | 128 | [train.py:434]() | Target dimension per attention head. Model dimension rounded to multiple of this. |
| `WINDOW_PATTERN` | `"SSSL"` | [train.py:435]() | Sliding window pattern: `S` = half context, `L` = full context. Repeats cyclically. |
| `DEVICE_BATCH_SIZE` | 128 | [train.py:451]() | Sequences per forward/backward pass. Reduce if OOM. |
| `TOTAL_BATCH_SIZE` | 524288 (2¹⁹) | [train.py:438]() | Total tokens per optimizer step. Must be power of 2. |

### Optimization Parameters

| Parameter | Default | Location | Purpose |
|-----------|---------|----------|---------|
| `MATRIX_LR` | 0.04 | [train.py:441]() | Base learning rate for matrix parameters (Muon optimizer). |
| `EMBEDDING_LR` | 0.6 | [train.py:439]() | Learning rate for token embeddings (`wte`) and value embeddings. |
| `UNEMBEDDING_LR` | 0.004 | [train.py:440]() | Learning rate for output projection (`lm_head`). |
| `SCALAR_LR` | 0.5 | [train.py:442]() | Learning rate for per-layer scalars (`resid_lambdas`, `x0_lambdas`). |
| `WEIGHT_DECAY` | 0.2 | [train.py:443]() | Cautious weight decay for Muon (applied to aligned gradients only). |
| `ADAM_BETAS` | (0.8, 0.95) | [train.py:444]() | Adam optimizer beta1 and beta2 for momentum and variance. |

### Learning Rate Schedule Parameters

| Parameter | Default | Location | Purpose |
|-----------|---------|----------|---------|
| `WARMUP_RATIO` | 0.0 | [train.py:445]() | Fraction of time budget for linear LR warmup. 0.0 = no warmup. |
| `WARMDOWN_RATIO` | 0.5 | [train.py:446]() | Fraction of time budget for cosine LR cooldown. 0.5 = last half of training. |
| `FINAL_LR_FRAC` | 0.0 | [train.py:447]() | Final LR as fraction of initial LR at end of cooldown. 0.0 = decay to zero. |

**Sources:** [train.py:432-447]()

### Learning Rate Schedule Implementation

The schedule is based on `progress = training_time / TIME_BUDGET` and implemented in `get_lr_multiplier()` [train.py:518-525]():

```mermaid
graph TB
    PROGRESS["progress =<br/>training_time / TIME_BUDGET"]
    
    PROGRESS --> CHECK1{progress < WARMUP_RATIO?}
    CHECK1 -->|Yes| WARMUP["return progress / WARMUP_RATIO"]
    CHECK1 -->|No| CHECK2{progress < 1.0 - WARMDOWN_RATIO?}
    
    CHECK2 -->|Yes| PLATEAU["return 1.0<br/>(steady state)"]
    CHECK2 -->|No| COOLDOWN["cooldown = (1.0 - progress) / WARMDOWN_RATIO<br/>return cooldown + (1-cooldown) × FINAL_LR_FRAC"]
    
    WARMUP --> APPLY["LR multiplier applied to all param groups"]
    PLATEAU --> APPLY
    COOLDOWN --> APPLY
    
    APPLY --> OPT["optimizer.param_groups[i]['lr'] =<br/>initial_lr × multiplier<br/>(line 560)"]
```

**Sources:** [train.py:518-563]()

## Parameter Dependencies and Derived Values

Several runtime values are computed from the base parameters:

```mermaid
graph TB
    subgraph "Model Dimension Computation"
        D["DEPTH = 12"]
        A["ASPECT_RATIO = 64"]
        H["HEAD_DIM = 128"]
        
        D --> BASE["base_dim = DEPTH × ASPECT_RATIO<br/>= 12 × 64 = 768"]
        A --> BASE
        
        BASE --> ROUND["model_dim = ceil(base_dim / HEAD_DIM) × HEAD_DIM<br/>= ceil(768 / 128) × 128 = 768"]
        H --> ROUND
        
        ROUND --> HEADS["n_head = model_dim / HEAD_DIM<br/>= 768 / 128 = 6"]
        H --> HEADS
    end
    
    subgraph "Batch Size Computation"
        T["TOTAL_BATCH_SIZE = 524288"]
        B["DEVICE_BATCH_SIZE = 128"]
        S["MAX_SEQ_LEN = 2048"]
        
        T --> TOKENS["tokens_per_fwdbwd =<br/>DEVICE_BATCH_SIZE × MAX_SEQ_LEN<br/>= 128 × 2048 = 262144"]
        B --> TOKENS
        S --> TOKENS
        
        TOKENS --> ACCUM_STEPS["grad_accum_steps =<br/>TOTAL_BATCH_SIZE / tokens_per_fwdbwd<br/>= 524288 / 262144 = 2"]
    end
    
    subgraph "Window Size Computation"
        W["WINDOW_PATTERN = 'SSSL'"]
        SEQ["MAX_SEQ_LEN = 2048"]
        
        W --> PARSE["Parse pattern:<br/>S = short, L = long"]
        SEQ --> LONG["long_window = MAX_SEQ_LEN = 2048"]
        SEQ --> SHORT["short_window = MAX_SEQ_LEN / 2 = 1024"]
        
        PARSE --> LAYER["For layer i:<br/>char = pattern[i % len(pattern)]"]
        LONG --> MAP["Map to window_sizes list"]
        SHORT --> MAP
        LAYER --> MAP
        
        MAP --> FORCE["Force last layer to long_window<br/>regardless of pattern"]
    end
    
    subgraph "Learning Rate Scaling"
        M["model_dim = 768<br/>(from above)"]
        
        M --> SCALE["dmodel_lr_scale =<br/>(model_dim / 768)**-0.5<br/>= (768 / 768)**-0.5 = 1.0"]
        
        SCALE --> SCALED["All AdamW LRs multiplied by scale<br/>(line 249-252)"]
    end
```

**Sources:** [train.py:469-477](), [train.py:495-497](), [train.py:195-206](), [train.py:248-252]()

### Key Derived Values (Default Configuration)

| Derived Value | Formula | Default Result |
|---------------|---------|----------------|
| `model_dim` | `((DEPTH × ASPECT_RATIO + HEAD_DIM - 1) // HEAD_DIM) × HEAD_DIM` | 768 |
| `n_head` | `model_dim // HEAD_DIM` | 6 |
| `tokens_per_fwdbwd` | `DEVICE_BATCH_SIZE × MAX_SEQ_LEN` | 262,144 |
| `grad_accum_steps` | `TOTAL_BATCH_SIZE // tokens_per_fwdbwd` | 2 |
| `dmodel_lr_scale` | `(model_dim / 768) ** -0.5` | 1.0 |
| `long_window` | `MAX_SEQ_LEN` | 2048 |
| `short_window` | `MAX_SEQ_LEN // 2` | 1024 |

**Sources:** [train.py:469-477](), [train.py:495-497](), [train.py:248]()

## Platform Adaptation Parameters

For running autoresearch on hardware smaller than an H100, the following parameters can be tuned. Parameters in `prepare.py` require modifying infrastructure code (creating a fork), while parameters in `train.py` can be modified by the agent.

### Recommended Tuning Sequence

```mermaid
graph TB
    START["Running on smaller platform?"]
    
    START --> DATASET{Use lower-entropy<br/>dataset?}
    DATASET -->|Yes| TINY["Switch to TinyStories<br/>(Recommended)"]
    DATASET -->|No| ORIG["Keep original dataset"]
    
    TINY --> VOCAB{Reduce<br/>VOCAB_SIZE?}
    ORIG --> VOCAB
    
    VOCAB -->|Yes| V256["vocab_size = 256<br/>(byte-level)"]
    VOCAB -->|No| V8192["vocab_size = 8192<br/>(default)"]
    
    V256 --> SEQ["Reduce MAX_SEQ_LEN<br/>(prepare.py:30)<br/>e.g., 2048 → 1024 → 512 → 256"]
    V8192 --> SEQ
    
    SEQ --> EVAL["Reduce EVAL_TOKENS<br/>(prepare.py:32)<br/>proportionally to MAX_SEQ_LEN"]
    
    EVAL --> DEPTH_P["Reduce DEPTH<br/>(train.py:450)<br/>e.g., 12 → 8 → 4"]
    
    DEPTH_P --> WINDOW["Simplify WINDOW_PATTERN<br/>(train.py:435)<br/>'SSSL' → 'L'"]
    
    WINDOW --> BATCH_T["Reduce TOTAL_BATCH_SIZE<br/>(train.py:438)<br/>Keep power of 2:<br/>2**19 → 2**16 → 2**14"]
    
    BATCH_T --> DEVICE_B["Adjust DEVICE_BATCH_SIZE<br/>(train.py:451)<br/>Compensate for small MAX_SEQ_LEN"]
```

**Sources:** [prepare.py:30-45](), [train.py:435-451]()

### Critical Constraints

1. **Power of 2 Batch Sizes**: `TOTAL_BATCH_SIZE` must be a power of 2 to ensure clean gradient accumulation. `train.py` asserts `TOTAL_BATCH_SIZE % tokens_per_fwdbwd == 0`. [train.py:496]()

2. **Window Pattern Efficiency**: The `"SSSL"` pattern uses alternating banded attention that may be inefficient on non-Hopper GPUs. Use `"L"` (full attention only) for broader compatibility. [train.py:435]()

3. **Token Budget**: `EVAL_TOKENS` should scale with `MAX_SEQ_LEN` to maintain evaluation consistency. If `MAX_SEQ_LEN` is reduced by 4×, reduce `EVAL_TOKENS` by approximately 4×. [prepare.py:32]()

4. **Vocab Size and Dataset**: For byte-level tokenization (`vocab_size = 256`), simpler datasets are recommended since compression is minimal. [prepare.py:45]()

**Sources:** [train.py:496](), [train.py:195-206]()

## Parameter Modification Policy

The table below summarizes which parameters can be modified by the agent versus which require creating a fork:

| Parameter | Location | Agent Can Modify? | Notes |
|-----------|----------|-------------------|-------|
| `MAX_SEQ_LEN` | `prepare.py:30` | ❌ No | Infrastructure constant. Fork required. |
| `TIME_BUDGET` | `prepare.py:31` | ❌ No | Infrastructure constant. Fork required. |
| `EVAL_TOKENS` | `prepare.py:32` | ❌ No | Infrastructure constant. Fork required. |
| `VOCAB_SIZE` | `prepare.py:45` | ❌ No | Requires retraining tokenizer. Fork required. |
| `DEPTH` | `train.py:450` | ✅ Yes | Primary complexity knob for agent. |
| `ASPECT_RATIO` | `train.py:433` | ✅ Yes | Model width parameter. |
| `HEAD_DIM` | `train.py:434` | ✅ Yes | Attention head dimension. |
| `WINDOW_PATTERN` | `train.py:435` | ✅ Yes | Sliding window attention pattern. |
| `DEVICE_BATCH_SIZE` | `train.py:451` | ✅ Yes | Adjust for memory constraints. |
| `TOTAL_BATCH_SIZE` | `train.py:438` | ✅ Yes | Total tokens per optimizer step. |
| `MATRIX_LR` | `train.py:441` | ✅ Yes | Learning rate for matrix parameters. |
| `EMBEDDING_LR` | `train.py:439` | ✅ Yes | Learning rate for embeddings. |
| `UNEMBEDDING_LR` | `train.py:440` | ✅ Yes | Learning rate for output head. |
| `SCALAR_LR` | `train.py:442` | ✅ Yes | Learning rate for scalars. |
| `WEIGHT_DECAY` | `train.py:443` | ✅ Yes | Regularization strength. |
| `ADAM_BETAS` | `train.py:444` | ✅ Yes | Adam momentum parameters. |
| `WARMUP_RATIO` | `train.py:445` | ✅ Yes | LR warmup schedule. |
| `WARMDOWN_RATIO` | `train.py:446` | ✅ Yes | LR cooldown schedule. |
| `FINAL_LR_FRAC` | `train.py:447` | ✅ Yes | Final LR fraction. |

**Sources:** [prepare.py:27-45](), [train.py:432-451]()

---

# Page: program.md - Agent Instructions

# program.md - Agent Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [program.md](program.md)

</details>



`program.md` is the human-editable instruction file that defines the research objectives and operational constraints for the autonomous AI agent. It serves as the "research org code" - a lightweight specification that guides agent behavior without requiring changes to the Python codebase. The human iterates on this file to steer research direction, while the agent uses it as its sole source of operational guidance.

For information about the agent's execution workflow, see [4.1 The Research Loop](). For details about the files the agent modifies, see [3.1 train.py - The Mutable Core](). For infrastructure constraints, see [3.2 prepare.py - Data and Evaluation]().

## Role in the System Architecture

`program.md` occupies the meta-level of the autoresearch hierarchy. It is the single point of human control over the autonomous research process. Unlike traditional research where humans directly modify code, autoresearch inverts this relationship: humans write instructions in natural language, and the agent translates these into code modifications.

Title: System Hierarchy and Instruction Flow
```mermaid
graph TB
    subgraph "Human_Control_Layer"
        HUMAN["Human Researcher"]
        PROGRAM["program.md"]
    end
    
    subgraph "Agent_Interpretation_Layer"
        AGENT["AI Agent<br/>(Claude/Codex)"]
        PARSER["Instruction Parser<br/>(Agent's internal understanding)"]
    end
    
    subgraph "Operational_Layer"
        SETUP["Setup Phase<br/>- Create branch<br/>- Initialize results.tsv<br/>- Run baseline"]
        LOOP["Experiment Loop<br/>- Modify train.py<br/>- Commit & run<br/>- Keep/discard decision"]
    end
    
    subgraph "Execution_Layer"
        TRAIN["train.py<br/>(agent edits)"]
        PREPARE["prepare.py<br/>(read-only)"]
        RESULTS["results.tsv<br/>(append-only log)"]
    end
    
    HUMAN -->|"Edits to steer<br/>research direction"| PROGRAM
    PROGRAM -->|"Read on startup"| AGENT
    AGENT -->|"Interprets instructions"| PARSER
    PARSER -->|"Executes"| SETUP
    PARSER -->|"Executes"| LOOP
    
    SETUP -->|"Creates branch<br/>autoresearch/<tag>"| GIT["Git Repository"]
    SETUP -->|"Initializes"| RESULTS
    SETUP -->|"Runs baseline from"| TRAIN
    
    LOOP -->|"Modifies"| TRAIN
    LOOP -->|"Reads constants from"| PREPARE
    LOOP -->|"Appends to"| RESULTS
    LOOP -->|"Commits to"| GIT
```
Sources: [program.md:1-115](), [README.md:7-17]()

## File Structure

`program.md` is organized into five main sections, each serving a distinct operational purpose:

| Section | Line Range | Purpose | Agent Interaction |
|---------|------------|---------|-------------------|
| **Header** | [program.md:1-3]() | Project title and context | One-time read for context |
| **Setup** | [program.md:5-19]() | Initialization procedures | Executed once per experiment run |
| **Experimentation** | [program.md:21-39]() | Rules, constraints, and goals | Referenced continuously during loop |
| **Output Format** | [program.md:41-62]() | Expected script output structure | Used for result extraction |
| **Logging Results** | [program.md:64-88]() | TSV format specification | Used after each experiment |
| **The Experiment Loop** | [program.md:90-115]() | Autonomous operation workflow | Executed indefinitely |

Sources: [program.md:1-115]()

## Setup Instructions Section

The setup section defines a six-step initialization protocol that establishes the foundation for an autonomous research run. Each step has specific verification requirements and failure modes.

Title: Agent Setup Protocol
```mermaid
stateDiagram-v2
    [*] --> AgreeTag: "Agent reads program.md<br/>Setup section"
    AgreeTag --> CreateBranch: "git checkout -b<br/>autoresearch/<tag>"
    CreateBranch --> ReadFiles: "Read README.md,<br/>prepare.py, train.py"
    ReadFiles --> VerifyCache: "Check ~/.cache/autoresearch/<br/>for data & tokenizer"
    VerifyCache --> InitTSV: "Create results.tsv<br/>with header row"
    InitTSV --> Confirm: "Confirm setup with human"
    Confirm --> BaselineRun: "uv run train.py<br/>(first experiment)"
    BaselineRun --> LogBaseline: "Append baseline to results.tsv"
    LogBaseline --> [*]: "Setup complete,<br/>enter experiment loop"
    
    VerifyCache --> ErrorMissingData: "Cache missing"
    ErrorMissingData --> WaitForHuman: "Tell human to run<br/>uv run prepare.py"
    WaitForHuman --> VerifyCache
```

### Key Setup Constraints

The setup protocol enforces several critical constraints:

1. **Branch uniqueness**: The branch `autoresearch/<tag>` must not exist. This prevents accidental overwrites of previous experiments [program.md:9-10]().
2. **Data verification**: The agent must confirm that `~ ~/.cache/autoresearch/` contains both data shards and a tokenizer before proceeding [program.md:15]().
3. **Results initialization**: `results.tsv` is created with only the header row initially [program.md:16]().
4. **Baseline establishment**: The very first run must always be the unmodified `train.py` to establish a fair comparison baseline [program.md:39]().

Sources: [program.md:5-19](), [README.md:25-38]()

## Experimentation Rules and Constraints

The experimentation section establishes a clear permission model that defines what the agent can and cannot modify. This section is referenced continuously during the autonomous loop.

Title: Permissions Matrix and File Scopes
```mermaid
graph TB
    subgraph "Permissions_Matrix"
        CAN["ALLOWED MODIFICATIONS"]
        CANNOT["FORBIDDEN MODIFICATIONS"]
    end
    
    subgraph "train.py_Scope_(Agent_Editable)"
        ARCH["Model Architecture<br/>- GPT class<br/>- CausalSelfAttention<br/>- MLP structure"]
        OPT["Optimizer<br/>- MuonAdamW<br/>- Learning rates<br/>- Betas, weight decay"]
        HYPER["Hyperparameters<br/>- DEPTH<br/>- WIDTH<br/>- TOTAL_BATCH_SIZE<br/>- DEVICE_BATCH_SIZE"]
        TRAIN_LOOP["Training Loop<br/>- LR schedule<br/>- Gradient accumulation<br/>- Logging frequency"]
    end
    
    subgraph "prepare.py_Scope_(Read-Only)"
        CONSTANTS["Constants<br/>- MAX_SEQ_LEN<br/>- TIME_BUDGET<br/>- EVAL_TOKENS"]
        DATA["Data Pipeline<br/>- make_dataloader<br/>- Token packing logic"]
        EVAL["Evaluation<br/>- evaluate_bpb<br/>- Ground truth metric"]
        TOK["Tokenizer<br/>- encode/decode<br/>- vocab_size"]
    end
    
    CAN --> ARCH
    CAN --> OPT
    CAN --> HYPER
    CAN --> TRAIN_LOOP
    
    CANNOT --> CONSTANTS
    CANNOT --> DATA
    CANNOT --> EVAL
    CANNOT --> TOK
    
    ARCH -.Imports from.-> TOK
    TRAIN_LOOP -.Calls.-> DATA
    TRAIN_LOOP -.Calls.-> EVAL
```

### Primary Goal and Constraints

*   **Primary metric**: Minimize `val_bpb` (validation bits per byte). This metric is vocab-size-independent, enabling fair comparison across architectural changes [program.md:33]().
*   **Fixed constraint**: The training script runs for a **fixed time budget of 5 minutes** (wall clock training time, excluding startup/compilation) [program.md:23]().
*   **Soft constraint**: `peak_vram_mb` should not increase dramatically. Some increase is acceptable for meaningful `val_bpb` gains, but memory explosion is grounds for discarding an experiment [program.md:35]().
*   **Simplicity criterion**: The agent must evaluate complexity vs. improvement trade-offs. A 0.001 improvement with 20 lines of hacky code is discarded, while a zero improvement with simpler code is kept [program.md:37]().

Sources: [program.md:21-39](), [README.md:61-66]()

## Output Format and Metric Extraction

The agent expects a specific output format from `train.py` to extract performance metrics. The output section serves as a contract between the training script and the agent's parsing logic [program.md:41-43]().

### Expected Output Structure

When `train.py` completes, it prints a summary block starting with `---` [program.md:43-56]():

```
---
val_bpb:          0.997900
training_seconds: 300.1
total_seconds:    325.9
peak_vram_mb:     45060.2
mfu_percent:      39.80
total_tokens_M:   499.6
num_steps:        953
num_params_M:     50.3
depth:            8
```

### Metric Extraction Commands

The agent uses shell commands to extract metrics from `run.log` [program.md:58-61]():

```bash
# Extract primary metric
grep "^val_bpb:" run.log

# Extract memory usage
grep "^peak_vram_mb:" run.log

# Combined extraction
grep "^val_bpb:\|^peak_vram_mb:" run.log
```

**Crash handling**: If `grep` produces empty output, the run crashed. The agent then executes `tail -n 50 run.log` to retrieve the Python stack trace for diagnostic purposes [program.md:101]().

Sources: [program.md:41-62](), [program.md:100-101]()

## Results Logging Format

All experiments are logged to `results.tsv`, a tab-separated values file that is **never committed to Git** [program.md:102](). This file provides a complete audit trail of all attempted experiments, including failures.

### TSV Schema

Title: results.tsv Column Specification
```mermaid
graph LR
    subgraph "results.tsv_Structure"
        HEADER["Header Row:<br/>commit | val_bpb | memory_gb | status | description"]
        
        subgraph "Column_Specifications"
            COL1["commit<br/>7-char Git hash<br/>(e.g., a1b2c3d)"]
            COL2["val_bpb<br/>6 decimal places<br/>(0.000000 for crash)"]
            COL3["memory_gb<br/>1 decimal place<br/>(peak_vram_mb/1024)<br/>(0.0 for crash)"]
            COL4["status<br/>keep | discard | crash"]
            COL5["description<br/>Short text summary<br/>(no tabs!)"]
        end
    end
    
    HEADER --> COL1
    HEADER --> COL2
    HEADER --> COL3
    HEADER --> COL4
    HEADER --> COL5
```

### Example Entries

| commit | val_bpb | memory_gb | status | description |
|--------|---------|-----------|--------|-------------|
| a1b2c3d | 0.997900 | 44.0 | keep | baseline |
| b2c3d4e | 0.993200 | 44.2 | keep | increase LR to 0.04 |
| c3d4e5f | 1.005000 | 44.0 | discard | switch to GeLU activation |
| d4e5f6g | 0.000000 | 0.0 | crash | double model width (OOM) |

Sources: [program.md:64-88]()

## The Autonomous Experiment Loop

The experiment loop is the core autonomous workflow that runs indefinitely until manually interrupted by the human [program.md:112]().

Title: Infinite Research Loop
```mermaid
stateDiagram-v2
    [*] --> Idea: "LOOP FOREVER"
    Idea --> Modify: "1. Generate idea<br/>2. Edit train.py"
    Modify --> Commit: "3. git commit -m 'description'"
    Commit --> Run: "4. uv run train.py > run.log 2>&1"
    Run --> Extract: "5. grep val_bpb & peak_vram_mb"
    
    Extract --> CheckOutput: "6. Check grep output"
    CheckOutput --> Diagnose: "Empty output (crash)"
    CheckOutput --> Compare: "Non-empty (success)"
    
    Diagnose --> TailLog: "tail -n 50 run.log<br/>(read stack trace)"
    TailLog --> FixDecision: "Fixable?"
    FixDecision --> SimpleRix: "Yes: typo, import, etc."
    FixDecision --> GiveUp: "No: OOM, fundamental bug"
    SimpleRix --> Modify: "Fix and retry"
    GiveUp --> LogCrash: "7. Append to results.tsv<br/>status=crash, val_bpb=0.0"
    
    Compare --> Decision: "val_bpb < previous_best?"
    Decision --> Keep: "Yes: Improved"
    Decision --> Discard: "No: Equal or worse"
    
    Keep --> LogKeep: "7. Append to results.tsv<br/>status=keep"
    Discard --> LogDiscard: "7. Append to results.tsv<br/>status=discard"
    
    LogKeep --> Advance: "8. Keep Git commit<br/>(advance branch)"
    LogDiscard --> Reset: "9. git reset --hard HEAD~1"
    LogCrash --> Reset
    
    Advance --> Idea
    Reset --> Idea
```

### Loop Invariants

1.  **Branch state**: The Git branch always points to the best-so-far configuration (lowest `val_bpb`). Discarded experiments are rolled back via `git reset --hard HEAD~1` [program.md:104]().
2.  **Time budget**: Each experiment runs for exactly 5 minutes (excluding compilation) [program.md:23]().
3.  **Append-only log**: `results.tsv` records all attempts, including crashes and discards.
4.  **Autonomy**: The agent **never stops** to ask the human for permission [program.md:112]().

Sources: [program.md:90-115]()

## Error Handling and Crash Recovery

The agent distinguishes between recoverable errors and fundamental failures [program.md:110]().

### Crash Detection
Crashes are detected when `grep` produces empty output. The agent then executes `tail -n 50 run.log` to read the stack trace [program.md:101]().

### Recovery Logic
*   **Simple fixes** (typos, missing imports): Fix and re-run the same idea [program.md:110]().
*   **Fundamental failures** (OOM, logic bugs): Log as "crash", reset the branch, and move to a new idea [program.md:110]().
*   **Timeout**: If a run exceeds 10 minutes, it is killed and treated as a failure [program.md:108]().

Sources: [program.md:100-110]()

## Relationship to Other System Components

`program.md` interfaces with several other system components:

Title: Instruction-to-Execution Mapping
```mermaid
graph TB
    PROGRAM["program.md"]
    
    subgraph "Input_Dependencies"
        README["README.md<br/>(context)"]
        PREPARE_FILE["prepare.py<br/>(constants reference)"]
        TRAIN_FILE["train.py<br/>(modification target)"]
    end
    
    subgraph "Output_Artifacts"
        GIT["Git branch<br/>autoresearch/<tag>"]
        TSV["results.tsv<br/>(experiment log)"]
        RUNLOG["run.log<br/>(execution output)"]
    end
    
    PROGRAM -->|"Agent reads for context"| README
    PROGRAM -->|"Agent reads constants"| PREPARE_FILE
    PROGRAM -->|"Agent modifies"| TRAIN_FILE
    
    PROGRAM -.Instructs creation of.-> GIT
    PROGRAM -.Defines format of.-> TSV
    PROGRAM -.Defines extraction from.-> RUNLOG
```

Sources: [program.md:11-14](), [program.md:64-88](), [README.md:55-57]()

---

# Page: Agent Operation

# Agent Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [program.md](program.md)

</details>



## Purpose and Scope

This page documents how the AI agent (Claude, GPT-4, or similar LLM) conducts autonomous research within the autoresearch system. It covers the agent's operational workflow from initialization through continuous experimentation, including code modification strategies, experiment execution, result evaluation, and decision-making processes.

For details on the research loop structure, see [The Research Loop](#4.1). For experiment lifecycle details, see [Experiment Lifecycle](#4.2). For decision-making logic, see [Decision Making and Branch Management](#4.3). For error handling, see [Error Handling and Recovery](#4.4).

---

## Agent Initialization

The agent begins operation by reading [program.md:1-18]() and working with the human to establish a research session. The initialization sequence involves:

### Setup Steps

| Step | Action | Purpose |
|------|--------|---------|
| 1 | Agree on run tag | Create unique branch identifier (e.g., `mar5`) [program.md:9]() |
| 2 | Create branch | `git checkout -b autoresearch/<tag>` from master [program.md:10]() |
| 3 | Read in-scope files | Load `README.md`, `prepare.py`, `train.py` into context [program.md:11-14]() |
| 4 | Verify data exists | Check `~/.cache/autoresearch/` for shards and tokenizer [program.md:15]() |
| 5 | Initialize `results.tsv` | Create log file with header row only [program.md:16]() |
| 6 | Confirm setup | Get human approval to proceed [program.md:17]() |

#### Baseline Run

Per [program.md:39](), the agent **must** execute a baseline run as the first experiment:

> Your very first run should always be to establish the baseline, so you will run the training script as is.

The baseline run:
1. Executes `train.py` without modifications.
2. Records actual measured metrics to `results.tsv`.
3. Establishes the starting point for comparison.

**Agent Initialization Flow**

```mermaid
graph TB
    Start["Agent Starts"]
    ReadProgram["Read program.md<br/>Lines 1-114"]
    ProposeTag["Propose run tag<br/>(e.g., 'mar5')"]
    CreateBranch["Execute:<br/>git checkout -b autoresearch/TAG"]
    
    ReadFiles["Load context:<br/>README.md<br/>prepare.py<br/>train.py"]
    
    CheckCache{"Verify:<br/>~/.cache/autoresearch/<br/>exists?"}
    
    TellHuman["Inform human:<br/>'Run uv run prepare.py'"]
    
    InitTSV["Create results.tsv<br/>Header row only"]
    
    RunBaseline["Execute baseline:<br/>uv run train.py<br/>Record to results.tsv"]
    
    InitTSV --> RunBaseline
    RunBaseline --> Confirm
    
    Confirm["Get confirmation<br/>from human"]
    
    BeginLoop["Start autonomous<br/>experiment loop"]
    
    Start --> ReadProgram
    ReadProgram --> ProposeTag
    ProposeTag --> CreateBranch
    CreateBranch --> ReadFiles
    ReadFiles --> CheckCache
    
    CheckCache -->|"No"| TellHuman
    CheckCache -->|"Yes"| InitTSV
    TellHuman --> InitTSV
    
    Confirm --> BeginLoop
```

**Sources:** [program.md:6-18](), [program.md:39]()

---

## The Autonomous Research Loop

Once initialized, the agent enters an infinite loop executing the protocol defined in [program.md:90-111](). The loop operates **continuously and autonomously** without human intervention until manually stopped.

### Loop Structure

The core loop follows eight steps, repeated indefinitely:

```mermaid
stateDiagram-v2
    [*] --> CheckGitState
    
    CheckGitState: "1. git log --oneline -1<br/>Check current commit"
    
    CheckGitState --> ModifyTrain
    
    ModifyTrain: "2. Edit train.py<br/>Implement experimental idea"
    
    ModifyTrain --> GitCommit
    
    GitCommit: "3. git commit -m 'description'"
    
    GitCommit --> RunExperiment
    
    RunExperiment: "4. uv run train.py > run.log 2>&1<br/>Execute training (5 min)"
    
    RunExperiment --> ExtractResults
    
    ExtractResults: "5. grep '^val_bpb:|^peak_vram_mb:' run.log<br/>Parse metrics"
    
    ExtractResults --> RecordTSV
    
    RecordTSV: "6. Append row to results.tsv<br/>commit | val_bpb | memory_gb | status | desc"
    
    RecordTSV --> EvaluateImprovement
    
    state decision <<choice>>
    EvaluateImprovement: "7. Compare val_bpb<br/>to previous best"
    EvaluateImprovement --> decision
    
    decision --> KeepCommit: "val_bpb < previous"
    decision --> DiscardCommit: "val_bpb >= previous"
    
    KeepCommit: "8a. Keep git commit<br/>Branch advances<br/>status='keep'"
    
    DiscardCommit: "8b. git reset HEAD~1<br/>Revert changes<br/>status='discard'"
    
    KeepCommit --> CheckGitState
    DiscardCommit --> CheckGitState
    
    CheckGitState --> [*]: "Human interrupt ONLY"
```

### Loop Invariants

The loop maintains these invariants:

1. **No human intervention required** - Agent never pauses to ask "should I continue?" [program.md:112]()
2. **Time budget fixed** - Every experiment runs for exactly 300 seconds training time [program.md:23]()
3. **Single branch advancement** - Git branch moves forward only on improvements [program.md:103]()
4. **Complete logging** - All experiments (keep/discard/crash) recorded in `results.tsv` [program.md:102]()

**Sources:** [program.md:90-111](), [program.md:23]()

---

## Code Modification Process

The agent modifies **only** `train.py`. All other files are read-only. The modification scope is defined in [program.md:25-31]().

### Permitted Modifications

| Component | Examples | Constraints |
|-----------|----------|-------------|
| **Model Architecture** | Layer count, hidden size, attention heads, MLP ratios | Must fit in VRAM [program.md:35]() |
| **Optimizer** | Algorithm, learning rate, weight decay, momentum | Must converge in 5 minutes [program.md:33]() |
| **Hyperparameters** | Batch size, gradient accumulation, dropout | Respect time budget [program.md:23]() |
| **Training Loop** | Learning rate schedules, warmup/warmdown, loss functions | Must complete evaluation [program.md:31]() |

### Prohibited Modifications

The agent **cannot**:
- Modify `prepare.py` - contains data loading and training constants [program.md:29]()
- Install new packages beyond `pyproject.toml` [program.md:30]()
- Change the evaluation harness - `evaluate_bpb` function in `prepare.py` is ground truth [program.md:31]()

### Modification Strategy

The agent proposes changes based on:
- Research ideas from code comments and referenced papers.
- Previous experiment outcomes in `results.tsv`.
- **Simplicity criterion**: All else being equal, simpler is better. A small improvement that adds ugly complexity is not worth it [program.md:37]().

**Code Modification Decision Tree**

```mermaid
graph TB
    AnalyzeTrain["Analyze train.py<br/>GPT class<br/>MuonAdamW class<br/>Training loop"]
    
    ReviewResults["Review results.tsv<br/>Identify patterns<br/>Best val_bpb so far"]
    
    GenerateIdea["Generate experiment idea"]
    
    CheckScope{"Modification<br/>within train.py?"}
    
    CheckDeps{"Requires new<br/>dependencies?"}
    
    CheckEval{"Modifies<br/>evaluate_bpb?"}
    
    EstimateComplexity["Estimate<br/>complexity vs.<br/>expected gain"]
    
    SimpleCriterion{"Complexity<br/>justified?"}
    
    ImplementChange["Edit train.py<br/>Implement change"]
    
    SkipIdea["Skip idea<br/>Try different approach"]
    
    AnalyzeTrain --> ReviewResults
    ReviewResults --> GenerateIdea
    GenerateIdea --> CheckScope
    
    CheckScope -->|"No"| SkipIdea
    CheckScope -->|"Yes"| CheckDeps
    
    CheckDeps -->|"Yes"| SkipIdea
    CheckDeps -->|"No"| CheckEval
    
    CheckEval -->|"Yes"| SkipIdea
    CheckEval -->|"No"| EstimateComplexity
    
    EstimateComplexity --> SimpleCriterion
    SimpleCriterion -->|"Too complex"| SkipIdea
    SimpleCriterion -->|"Justified"| ImplementChange
    
    SkipIdea --> GenerateIdea
```

**Sources:** [program.md:25-31](), [program.md:37]()

---

## Experiment Execution

The agent executes experiments using a fixed command pattern defined in [program.md:99]().

### Execution Command

```bash
uv run train.py > run.log 2>&1
```

Key aspects:
- **Output redirection:** All stdout/stderr captured in `run.log`.
- **No terminal output:** Prevents context flooding.
- **No `tee` usage:** Agent must read `run.log` after completion [program.md:99]().

### Execution Timeline

```mermaid
gantt
    title Experiment Execution Timeline
    dateFormat X
    axisFormat %M:%S
    
    section Startup
    "Python import<br/>torch.compile" :startup, 0, 90
    
    section Training
    "Model training<br/>TIME_BUDGET=300s" :training, 90, 300
    
    section Evaluation
    "evaluate_bpb()" :eval, 390, 30
    
    section Finalization
    "Print summary<br/>Write logs" :final, 420, 15
    
    section Total
    "Expected: ~7 min<br/>Timeout: 10 min" :milestone, 435, 0
```

### Output Parsing

The agent extracts metrics using [program.md:100]():

```bash
grep "^val_bpb:\|^peak_vram_mb:" run.log
```

Expected output format includes `val_bpb`, `training_seconds`, `peak_vram_mb`, and `mfu_percent` [program.md:46-56]().

**Metric Extraction and Logging**

```mermaid
sequenceDiagram
    participant Agent
    participant Shell
    participant train_py as "train.py"
    participant run_log as "run.log"
    participant results_tsv as "results.tsv"
    
    Agent->>Shell: "uv run train.py > run.log 2>&1"
    activate Shell
    
    Shell->>train_py: "Execute"
    activate train_py
    
    train_py->>run_log: "Write training logs"
    train_py->>run_log: "Write: val_bpb: X.XXXXXX"
    train_py->>run_log: "Write: peak_vram_mb: XXXXX.X"
    
    deactivate train_py
    Shell-->>Agent: "Exit code"
    deactivate Shell
    
    Agent->>run_log: "grep '^val_bpb:|^peak_vram_mb:'"
    run_log-->>Agent: "val_bpb: 0.993200<br/>peak_vram_mb: 45200.5"
    
    Agent->>Agent: "Parse metrics<br/>Convert MB to GB"
    
    Agent->>results_tsv: "Append row:<br/>b2c3d4e\\t0.993200\\t44.1\\tkeep\\tIncrease LR"
```

**Sources:** [program.md:99-100](), [program.md:46-56]()

---

## Result Evaluation and Decision Making

The agent evaluates experiment outcomes by comparing `val_bpb` against the previous best value. Lower is better.

### Decision Criteria

The decision logic from [program.md:103-104]():

```python
if new_val_bpb < previous_best_val_bpb:
    # KEEP: Advance branch, status='keep'
else:
    # DISCARD: Revert changes, status='discard'
    # git reset HEAD~1
```

### Results TSV Format

Each experiment is logged to `results.tsv` (tab-separated) with the format defined in [program.md:66-88]():

| Column | Type | Description |
|--------|------|-------------|
| `commit` | string | 7-character git hash [program.md:74]() |
| `val_bpb` | float | Validation bits per byte (0.000000 for crashes) [program.md:75]() |
| `memory_gb` | float | Peak VRAM in GB, round to .1f [program.md:76]() |
| `status` | enum | `keep`, `discard`, or `crash` [program.md:77]() |
| `description` | string | Short text description [program.md:78]() |

**Sources:** [program.md:66-88](), [program.md:103-104]()

---

## Git Operations and Branch Management

The agent uses Git to track experiments and maintain a clean history of improvements.

### Git Workflow per Experiment

```mermaid
graph LR
    subgraph "Before Experiment"
        CheckState["git log --oneline -1<br/>Record current commit"]
        ModifyCode["Edit train.py"]
        Commit["git commit -m 'description'<br/>Get commit hash"]
    end
    
    subgraph "After Experiment"
        ParseResults["Parse val_bpb from run.log"]
        Decision{"val_bpb<br/>improved?"}
        Keep["status='keep'<br/>Branch advances<br/>Commit preserved"]
        Discard["git reset HEAD~1<br/>status='discard'<br/>Revert to previous"]
    end
    
    CheckState --> ModifyCode
    ModifyCode --> Commit
    Commit --> ParseResults
    ParseResults --> Decision
    Decision -->|"Yes"| Keep
    Decision -->|"No"| Discard
```

### Git Commands

| Operation | Command | When Used |
|-----------|---------|-----------|
| Check state | `git log --oneline -1` | Step 1: Before each experiment [program.md:96]() |
| Commit changes | `git commit -m "description"` | Step 3: After modifying train.py [program.md:98]() |
| Revert on discard | `git reset HEAD~1` | Step 10: When val_bpb doesn't improve [program.md:104]() |

The `results.tsv` file is untracked by Git [program.md:102]().

**Sources:** [program.md:96-104]()

---

## Continuous Operation

The agent runs **indefinitely** until manually interrupted. This is critical for overnight research.

### Non-Stop Directive

From [program.md:112]():

> **NEVER STOP**: Once the experiment loop has begun (after the initial setup), do NOT pause to ask the human if you should continue. ... The human might be asleep, or gone from a computer and expects you to continue working *indefinitely* until you are manually stopped.

### Expected Throughput

From [program.md:114]():
- Each experiment: ~5 minutes training time.
- Experiments per hour: ~12.
- Overnight (8 hours): ~100 experiments.

### Timeout Handling

From [program.md:108]():
- Each experiment should take ~5 minutes total.
- Timeout threshold: 10 minutes.
- Action on timeout: Kill process, treat as failure (discard and revert).

**Sources:** [program.md:108-114]()

---

## Error Handling and Recovery

The agent must handle crashes, timeouts, and OOM errors without human intervention. See [Error Handling and Recovery](#4.4) for details.

### Crash Handling Logic

From [program.md:101, 110]():
1. If `grep` output is empty, the run crashed.
2. Run `tail -n 50 run.log` to read the stack trace.
3. If the bug is a simple typo/import error, fix it and re-run.
4. If the idea is fundamentally broken (e.g., OOM), skip it, log "crash", and move on.

**Crash Handling Logic**

```mermaid
graph TB
    CrashDetected["Experiment crashed<br/>or timeout"]
    
    AnalyzeCause["Analyze error:<br/>Read run.log<br/>Check error type"]
    
    IsDumb{"Simple fix?<br/>(typo, import)"}
    
    FixBug["Fix bug<br/>Same commit"]
    ReRun["Re-run:<br/>uv run train.py"]
    
    LogCrash["Log to results.tsv:<br/>status='crash'<br/>val_bpb=0.000000<br/>memory_gb=0.0"]
    
    Revert["git reset HEAD~1<br/>Revert changes"]
    
    NextIdea["Generate next<br/>experiment idea"]
    
    CrashDetected --> AnalyzeCause
    AnalyzeCause --> IsDumb
    
    IsDumb -->|"Yes"| FixBug
    IsDumb -->|"No"| LogCrash
    
    FixBug --> ReRun
    ReRun --> CrashDetected
    
    LogCrash --> Revert
    Revert --> NextIdea
```

**Sources:** [program.md:101](), [program.md:110]()

---

# Page: The Research Loop

# The Research Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [program.md](program.md)

</details>



This document describes the core autonomous research loop that drives the autoresearch system. The research loop is an infinite cycle where the agent continuously proposes modifications to `train.py`, executes experiments, evaluates results, and makes keep/discard decisions without human intervention.

For details on individual experiment execution mechanics, see **4.2 Experiment Lifecycle**. For the keep/discard decision logic and Git operations, see **4.3 Decision Making and Branch Management**. For crash handling, see **4.4 Error Handling and Recovery**.

**Sources**: [program.md:90-115](), [README.md:63-65]()

---

## Loop Initialization

Before entering the autonomous loop, the agent performs a one-time setup sequence in collaboration with the user:

| Step | Action | Command/File | Purpose |
|------|--------|--------------|---------|
| 1 | Agree on tag | e.g., `mar5` | Identifies this experimental run |
| 2 | Create branch | `git checkout -b autoresearch/<tag>` | Isolates experiments from master |
| 3 | Read context | `README.md`, `prepare.py`, `train.py` | Full understanding of system |
| 4 | Verify data | Check `~/.cache/autoresearch/` | Ensure data shards exist |
| 5 | Initialize log | Create `results.tsv` with header | Prepare experiment tracking |
| 6 | Baseline run | `uv run train.py` | Establish initial `val_bpb` |

After the baseline run establishes the initial metric (e.g., `val_bpb: 0.997900`), the agent enters the infinite autonomous loop.

**Sources**: [program.md:5-19](), [program.md:39-63]()

---

## The Infinite Loop Pattern

The research loop is explicitly designed as a non-terminating process defined by the `LOOP FOREVER` directive in [program.md:94]():

```mermaid
stateDiagram-v2
    [*] --> ReadGitState: "Enter autonomous mode"
    
    ReadGitState --> IdeaGeneration: "git log, git status"
    IdeaGeneration --> ModifyTrainPy: "Analyze context,<br/>propose change"
    ModifyTrainPy --> GitCommit: "Edit train.py"
    GitCommit --> Execute: "git commit -m 'description'"
    Execute --> ExtractMetrics: "uv run train.py > run.log 2>&1"
    ExtractMetrics --> CrashCheck: "grep '^val_bpb:' run.log"
    
    CrashCheck --> Diagnose: "Empty output"
    CrashCheck --> Compare: "val_bpb extracted"
    
    Diagnose --> AttemptFix: "tail -n 50 run.log"
    AttemptFix --> ModifyTrainPy: "Simple fix (typo, import)"
    AttemptFix --> LogCrash: "Fundamental issue"
    
    Compare --> KeepCommit: "val_bpb < previous_best"
    Compare --> DiscardCommit: "val_bpb >= previous_best"
    
    KeepCommit --> LogToTSV: "Append to results.tsv<br/>status=keep"
    DiscardCommit --> LogToTSV: "Append to results.tsv<br/>status=discard"
    LogCrash --> LogToTSV: "Append to results.tsv<br/>status=crash"
    
    LogToTSV --> GitReset: "status=discard or crash"
    LogToTSV --> ReadGitState: "status=keep"
    GitReset --> ReadGitState: "git reset --hard HEAD~1"
    
    note right of Execute
        Fixed 5-minute budget
        Total runtime ~5-6 minutes
    end note
    
    note right of Compare
        Primary: val_bpb (lower is better)
        Secondary: peak_vram_mb (soft limit)
    end note
```

The loop continues indefinitely until manually interrupted by the human. The agent does **not** pause to ask for permission to continue.

**Sources**: [program.md:94-112]()

---

## Loop Step Details

Each iteration of the research loop follows a precise nine-step sequence:

### Step 1: Read Git State

```bash
git log -1 --oneline
git status
```

The agent examines the current branch (e.g., `autoresearch/mar5`) and commit to understand what changes have been kept so far. This informs the next idea generation.

### Step 2: Tune train.py

The agent modifies [train.py]() directly. Changes can include:
- Model architecture (e.g., `DEPTH`, `WIDTH`, `N_HEAD`)
- Optimizer parameters (e.g., learning rates, weight decay)
- Training hyperparameters (e.g., `TOTAL_BATCH_SIZE`, `DEVICE_BATCH_SIZE`)
- Scheduling logic (e.g., `WARMUP_FRACTION`, `STABLE_FRACTION`)

The agent **cannot** modify [prepare.py]() or install new dependencies.

**Sources**: [program.md:25-31](), [train.py:10-50]()

### Step 3: Git Commit

```bash
git add train.py
git commit -m "increase DEPTH from 8 to 12"
```

Each experimental change is committed with a descriptive message. The commit hash will later be logged to `results.tsv`.

### Step 4: Run Experiment

```bash
uv run train.py > run.log 2>&1
```

The training script executes with all output redirected to `run.log`. The agent does **not** use `tee` or allow output to flood the context. The run terminates automatically after 5 minutes of training time (controlled by `TIME_BUDGET = 300` in [prepare.py:29]()).

**Sources**: [program.md:99](), [prepare.py:29]()

### Step 5: Extract Metrics

```bash
grep "^val_bpb:\|^peak_vram_mb:" run.log
```

The agent extracts the final metrics from the log file:
```
val_bpb:          0.993200
peak_vram_mb:     44250.5
```

If `grep` returns empty output, the run crashed (see **4.4 Error Handling and Recovery**).

**Sources**: [program.md:100-101]()

### Step 6: Crash Detection

If the metrics extraction fails, the agent runs:
```bash
tail -n 50 run.log
```

This reveals the Python stack trace. Simple fixes (typos, missing imports) are attempted immediately. Fundamental failures (OOM, architectural bugs) are logged and discarded.

**Sources**: [program.md:101]()

### Step 7: Record Results

The agent appends a line to `results.tsv`:

```tsv
commit	val_bpb	memory_gb	status	description
b2c3d4e	0.993200	43.2	keep	increase DEPTH from 8 to 12
```

Format specifications:
- **commit**: Short hash (7 characters) from `git rev-parse --short HEAD`
- **val_bpb**: Six decimal places (e.g., `0.993200`), or `0.000000` for crashes
- **memory_gb**: `peak_vram_mb / 1024` rounded to 1 decimal (e.g., `43.2`), or `0.0` for crashes
- **status**: One of `keep`, `discard`, or `crash`
- **description**: Brief explanation of the change

The TSV file is **not** committed to Git; it remains untracked.

**Sources**: [program.md:64-88](), [program.md:102]()

### Step 8: Keep Decision

If `val_bpb` improved (new value < previous best):
- The Git commit is **kept**
- The branch advances to this commit
- The agent continues from this new state

**Sources**: [program.md:103]()

### Step 9: Discard Decision

If `val_bpb` did not improve (new value ≥ previous best) or the run crashed:
```bash
git reset --hard HEAD~1
```

The commit is removed, returning `train.py` to the previous working state. The experiment is still logged in `results.tsv` for post-hoc analysis.

**Sources**: [program.md:104]()

---

## Code Entities in the Loop

The following diagram maps loop operations to specific code constructs and file locations:

```mermaid
graph TB
    subgraph "Loop Step 1: Read State"
        GIT_LOG["git log -1"]
        GIT_STATUS["git status"]
    end
    
    subgraph "Loop Step 2: Modify Code"
        TRAIN_PY["train.py"]
        DEPTH["train.py:DEPTH"]
        WIDTH["train.py:WIDTH"]
        TOTAL_BATCH_SIZE["train.py:TOTAL_BATCH_SIZE"]
        WARMUP_FRACTION["train.py:WARMUP_FRACTION"]
    end
    
    subgraph "Loop Step 3: Commit"
        GIT_ADD["git add train.py"]
        GIT_COMMIT["git commit -m '...'"]
    end
    
    subgraph "Loop Step 4: Execute"
        UV_RUN["uv run train.py"]
        RUN_LOG["run.log file"]
        TIME_BUDGET["prepare.py:TIME_BUDGET"]
    end
    
    subgraph "Loop Step 5: Extract"
        GREP_CMD["grep '^val_bpb:' run.log"]
        VAL_BPB["val_bpb metric"]
        PEAK_VRAM["peak_vram_mb metric"]
    end
    
    subgraph "Loop Step 7: Log"
        RESULTS_TSV["results.tsv"]
        TSV_COLS["commit | val_bpb | memory_gb | status | description"]
    end
    
    subgraph "Loop Step 8/9: Decision"
        KEEP["Git commit kept"]
        DISCARD["git reset --hard HEAD~1"]
    end
    
    GIT_LOG --> TRAIN_PY
    GIT_STATUS --> TRAIN_PY
    
    DEPTH --> GIT_ADD
    WIDTH --> GIT_ADD
    TOTAL_BATCH_SIZE --> GIT_ADD
    WARMUP_FRACTION --> GIT_ADD
    
    GIT_COMMIT --> UV_RUN
    UV_RUN --> RUN_LOG
    TIME_BUDGET -.Controls runtime.-> UV_RUN
    
    RUN_LOG --> GREP_CMD
    GREP_CMD --> VAL_BPB
    GREP_CMD --> PEAK_VRAM
    
    VAL_BPB --> RESULTS_TSV
    PEAK_VRAM --> RESULTS_TSV
    TSV_COLS -.Format.-> RESULTS_TSV
    
    VAL_BPB --> KEEP
    VAL_BPB --> DISCARD
    KEEP --> GIT_LOG
    DISCARD --> GIT_LOG
```

**Sources**: [program.md:94-104](), [train.py:10-50](), [prepare.py:29]()

---

## Autonomy and Non-Termination

The research loop is designed for **completely autonomous operation** without human checkpoints:

### The NEVER STOP Directive

From [program.md:112]():

> **NEVER STOP**: Once the experiment loop has begun (after the initial setup), do NOT pause to ask the human if you should continue. Do NOT ask "should I keep going?" or "is this a good stopping point?". The human might be asleep, or gone from a computer and expects you to continue working *indefinitely* until you are manually stopped.

This design enables overnight runs where the human initiates the loop and returns hours later to find ~100 completed experiments.

### Idea Exhaustion Handling

If the agent runs out of obvious ideas, it should:
- Re-read `train.py`, `README.md`, and `program.md` for new angles
- Review `results.tsv` to identify near-miss experiments worth revisiting
- Try more radical architectural changes
- Combine multiple previous modifications
- Reference papers cited in code comments

The loop runs until **manually interrupted** by the human.

**Sources**: [program.md:112](), [program.md:114]()

---

## Timing and Throughput

The fixed time budget drives the system's throughput characteristics:

| Metric | Value | Derivation |
|--------|-------|------------|
| Training time | 5 minutes | `TIME_BUDGET = 300` in [prepare.py:29]() |
| Startup/compilation overhead | ~30-60 seconds | PyTorch compilation, data loading |
| Evaluation time | ~20 seconds | Fixed by `EVAL_TOKENS = 40 * 524288` |
| Total per experiment | ~5-6 minutes | Training + overhead |
| Experiments per hour | ~12 | 60 / 5 |
| Experiments overnight (8 hours) | ~96-100 | 12 × 8 |

This throughput is independent of:
- Model size (controlled by `DEPTH`, `WIDTH`)
- Batch size (`TOTAL_BATCH_SIZE`, `DEVICE_BATCH_SIZE`)
- Architecture (e.g., switching from transformers to SSMs)

The time budget ensures all experiments are **fairly comparable** regardless of what the agent modifies.

**Sources**: [README.md:64](), [program.md:23](), [program.md:114](), [prepare.py:29]()

---

## Constraints and Boundaries

The research loop operates under strict constraints to maintain focus and reproducibility:

### Modifiable Scope

**Allowed**: The agent may modify any aspect of [train.py]():
- Model architecture (e.g., `class GPT`, `class Block`)
- Optimizer selection and parameters (e.g., `Muon`, `AdamW` configuration)
- Training loop logic (e.g., gradient accumulation, LR scheduling)
- Hyperparameters (e.g., `DEPTH`, `TOTAL_BATCH_SIZE`, learning rates)

### Immutable Scope

**Forbidden**: The agent **cannot** modify:
- [prepare.py]() — fixed infrastructure (data, tokenizer, evaluation)
- `pyproject.toml` — dependency specification
- The `evaluate_bpb` function in [prepare.py]() — ground truth metric

Attempting to modify these files breaks the comparability guarantee.

**Sources**: [program.md:25-31]()

### Timeout Handling

If an experiment exceeds 10 minutes total runtime:
1. Kill the process
2. Treat as a failure
3. Log with `status=crash`
4. Git reset and continue

This prevents runaway processes from blocking the loop.

**Sources**: [program.md:108]()

---

## Example Loop Execution

The following table shows a realistic sequence of 5 consecutive loop iterations:

| Iteration | Modification | Command | Result | Decision | Logged Status |
|-----------|-------------|---------|--------|----------|---------------|
| 1 (baseline) | None | `uv run train.py` | `val_bpb: 0.997900` | Keep | `keep` |
| 2 | Increase `DEPTH` from 8 to 12 | `uv run train.py` | `val_bpb: 0.993200` | Keep (improved) | `keep` |
| 3 | Change activation to GeLU | `uv run train.py` | `val_bpb: 1.005000` | Discard (worse) | `discard` |
| 4 | Double `WIDTH` (OOM) | `uv run train.py` | Crash (no output) | Discard | `crash` |
| 5 | Increase LR to 0.04 | `uv run train.py` | `val_bpb: 0.991500` | Keep (improved) | `keep` |

After these 5 iterations:
- Git history contains commits 1, 2, and 5 (the kept experiments)
- `results.tsv` contains all 5 rows, including discarded and crashed attempts
- The agent continues from iteration 5's state

**Sources**: [program.md:80-88](), [program.md:94-104]()

---

# Page: Experiment Lifecycle

# Experiment Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)
- [program.md](program.md)

</details>



This page provides a detailed walkthrough of a single experiment's lifecycle, from code modification through result logging. An experiment is one iteration of the autonomous research loop: the agent modifies `train.py`, commits the change, executes training, extracts metrics, and logs results. For the overall research loop structure, see [The Research Loop (4.1)](). For the decision-making process that follows metric extraction (keep vs. discard), see [Decision Making and Branch Management (4.3)]().

---

## Overview

Each experiment progresses through six distinct phases:

| Phase | Duration | Key Artifacts | Reversible |
|-------|----------|---------------|------------|
| Code Modification | Variable | Modified `train.py` | Yes (uncommitted) |
| Git Commit | < 1s | Git commit hash | Yes (via reset) |
| Execution | ~7 min | `run.log` | No |
| Metric Extraction | < 1s | Parsed values | N/A |
| Result Logging | < 1s | Updated `results.tsv` | No |
| Decision Making | < 1s | Git state change | Varies |

The experiment lifecycle is designed to be **atomic and reproducible**: each run produces a Git commit, execution log, and TSV entry that can be traced back to specific code changes.

Sources: [program.md:90-110](), [train.py:1-632]()

---

## Experiment Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> CodeModification: "Agent identifies idea"
    
    CodeModification: "Code Modification<br/>Edit train.py"
    CodeModification --> GitCommit: "Save changes"
    
    GitCommit: "Git Commit<br/>Create commit hash"
    GitCommit --> Execution: "Launch training"
    
    Execution: "Execution<br/>uv run train.py"
    
    state Execution {
        [*] --> Startup
        Startup --> TrainingLoop
        TrainingLoop --> FinalEval
        FinalEval --> [*]
    }
    
    Execution --> MetricExtraction: "Complete / Timeout / Crash"
    
    MetricExtraction: "Metric Extraction<br/>Parse run.log"
    MetricExtraction --> ResultLogging: "Extract val_bpb, peak_vram_mb"
    
    ResultLogging: "Result Logging<br/>Append to results.tsv"
    ResultLogging --> DecisionPoint: "Record commit + metrics"
    
    state DecisionPoint <<choice>>
    DecisionPoint --> KeepCommit: "val_bpb improved"
    DecisionPoint --> DiscardCommit: "val_bpb worse/equal"
    DecisionPoint --> LogCrash: "Timeout / Crash"
    
    KeepCommit: "Keep<br/>status=keep"
    DiscardCommit: "Discard<br/>git reset HEAD~1"
    LogCrash: "Log Crash<br/>status=crash"
    
    KeepCommit --> [*]: "Next iteration"
    DiscardCommit --> [*]: "Next iteration"
    LogCrash --> [*]: "Next iteration"
```

Sources: [program.md:90-110]()

---

## Phase 1: Code Modification

The agent modifies `train.py` based on an experimental hypothesis. This is the only file that can be changed during autonomous operation.

### Modifiable Code Entities

The following components in `train.py` are fair game for modification:

| Component | Code Location | Examples |
|-----------|---------------|----------|
| Model architecture | `GPTConfig` [train.py:33-42]() | `n_layer`, `n_head`, `n_embd`, `window_pattern` |
| Hyperparameters | Global Scope [train.py:430-453]() | `EMBEDDING_LR`, `MATRIX_LR`, `WEIGHT_DECAY`, `ADAM_BETAS` |
| Model size | Global Scope [train.py:434, 451-452]() | `ASPECT_RATIO`, `DEPTH`, `DEVICE_BATCH_SIZE` |
| Optimizer setup | `GPT.setup_optimizer()` [train.py:237-267]() | Learning rates, parameter grouping |
| Training loop | `main` block [train.py:544-606]() | Gradient accumulation, scheduling logic |
| Model components | `CausalSelfAttention`, `MLP`, `Block` | Attention mechanism, feedforward structure |

### Immutable Dependencies

The agent reads but cannot modify:

- `prepare.py`: `Tokenizer`, `make_dataloader()`, `evaluate_bpb()` [prepare.py:1-248]()
- `pyproject.toml`: Dependency specifications
- Data shards in `~/.cache/autoresearch/` [program.md:15]()

Sources: [train.py:1-632](), [program.md:25-31]()

---

## Phase 2: Git Commit

After modifying `train.py`, the agent creates a Git commit to checkpoint the experimental change.

```mermaid
sequenceDiagram
    participant Agent
    participant TrainPy as "train.py"
    participant Git
    
    Agent->>TrainPy: "Modify code"
    Note over TrainPy: "Changes staged in working directory"
    
    Agent->>Git: "git commit -m 'Experiment description'"
    Git-->>Agent: "Commit hash (e.g., a1b2c3d)"
    Note over Git: "Commit created on autoresearch/tag branch"
```

The commit message typically describes the experimental idea (e.g., "Increase MATRIX_LR to 0.04"). The 7-character commit hash becomes the primary identifier for this experiment in `results.tsv` [program.md:74]().

**Key Point**: At this stage, the commit exists but has not been tested. If the experiment fails or fails to improve the metric, the commit will be reverted via `git reset HEAD~1` [program.md:104]().

Sources: [program.md:98-104]()

---

## Phase 3: Execution

The agent launches training via `uv run train.py`, redirecting all output to `run.log` [program.md:99]():

```bash
uv run train.py > run.log 2>&1
```

This phase consists of three sub-stages: startup, training loop, and final evaluation.

### Execution Flow Diagram

```mermaid
graph TB
    Launch["Launch: uv run train.py"]
    
    subgraph Startup["Startup Phase (~25s)"]
        Import["Import modules<br/>kernels, prepare"]
        InitModel["Initialize model<br/>GPT(config)"]
        InitOpt["Setup optimizer<br/>MuonAdamW"]
        Compile["Compile model<br/>torch.compile()"]
        Prefetch["Prefetch first batch<br/>make_dataloader()"]
    end
    
    subgraph Training["Training Loop (300s)"]
        LoopStart["while total_training_time < 300"]
        Forward["Forward pass<br/>model(x, y)"]
        Backward["Backward pass<br/>loss.backward()"]
        OptimizerStep["Optimizer step<br/>optimizer.step()"]
        Schedule["Update LR schedules<br/>get_lr_multiplier(progress)"]
        CheckTime["Check progress<br/>total_training_time / 300"]
    end
    
    subgraph FinalEval["Final Evaluation (~2s)"]
        ModelEval["model.eval()"]
        EvalBPB["evaluate_bpb()<br/>from prepare.py"]
        PrintMetrics["Print summary<br/>val_bpb, peak_vram_mb, etc."]
    end
    
    Launch --> Import
    Import --> InitModel
    InitModel --> InitOpt
    InitOpt --> Compile
    Compile --> Prefetch
    
    Prefetch --> LoopStart
    LoopStart --> Forward
    Forward --> Backward
    Backward --> OptimizerStep
    OptimizerStep --> Schedule
    Schedule --> CheckTime
    CheckTime -->|"total_training_time < 300"| LoopStart
    CheckTime -->|"total_training_time >= 300"| ModelEval
    
    ModelEval --> EvalBPB
    EvalBPB --> PrintMetrics
    PrintMetrics --> Exit["Exit (code 0 or 1)"]
```

Sources: [train.py:1-632]()

### Startup Phase

**Key Operations** [train.py:458-516]():

1. **Environment setup** [train.py:7-9](): Configure PyTorch memory allocator and device.
2. **Tokenizer loading** [train.py:466](): Load pre-trained tokenizer from `~/.cache/autoresearch/tokenizer/`.
3. **Model instantiation** [train.py:483-486](): Create `GPT` model and move to CUDA with `to_empty(device=device)`.
4. **Optimizer setup** [train.py:500-507](): Call `model.setup_optimizer()` to create `MuonAdamW` instance.
5. **Model compilation** [train.py:509](): Apply `torch.compile()` for performance.
6. **Dataloader creation** [train.py:511-512](): Initialize training dataloader and prefetch first batch.

Sources: [train.py:458-516]()

### Training Loop

**Core Loop Structure** [train.py:544-606]():

- **Time budget enforcement** [train.py:604-605](): Loop exits when `total_training_time >= 300` seconds.
- **Progress-based scheduling** [train.py:556](): `progress = total_training_time / 300` drives LR schedules.
- **Warmup/warmdown** [train.py:519-526](): `get_lr_multiplier(progress)` implements warmup and warmdown phases.
- **Fast fail detection** [train.py:571-573](): Exit with code 1 if `train_loss > 100` (prevents wasting time on exploded runs).

Sources: [train.py:544-606]()

### Final Evaluation

After the training loop completes, the model is evaluated:

```python
model.eval()
with autocast_ctx:
    val_bpb = evaluate_bpb(model, tokenizer, DEVICE_BATCH_SIZE)
```

The `evaluate_bpb()` function [prepare.py:220-248]() is the **immutable evaluation harness** that processes `EVAL_TOKENS` to return a single float value representing model perplexity in bits-per-byte.

Sources: [train.py:612-614](), [prepare.py:220-248]()

---

## Phase 4: Metric Extraction

The agent parses `run.log` to extract key metrics using `grep` [program.md:100]():

```bash
grep "^val_bpb:\|^peak_vram_mb:" run.log
```

**Extracted Metrics**:

| Metric | Format | Example | Source Line |
|--------|--------|---------|-------------|
| `val_bpb` | Float (6 decimals) | 0.997900 | [train.py:623]() |
| `peak_vram_mb` | Float (1 decimal) | 45060.2 | [train.py:626]() |

**Derived Value**: `memory_gb` is computed as `peak_vram_mb / 1024` [program.md:76]().

Sources: [program.md:100-101](), [train.py:622-631]()

---

## Phase 5: Result Logging

Every experiment is logged to `results.tsv`, a tab-separated file with five columns [program.md:71](). This file is untracked by Git [program.md:102]().

```
commit	val_bpb	memory_gb	status	description
```

### TSV Schema

| Column | Type | Format | Example | Notes |
|--------|------|--------|---------|-------|
| `commit` | String | 7-char hash | `a1b2c3d` | Git commit short hash |
| `val_bpb` | Float | 6 decimals | `0.997900` | Validation bits-per-byte; `0.000000` for crashes |
| `memory_gb` | Float | 1 decimal | `44.0` | Peak VRAM in GB; `0.0` for crashes |
| `status` | Enum | `keep`, `discard`, `crash` | `keep` | Outcome of decision-making phase |
| `description` | String | Free text | `increase LR to 0.04` | Short experiment description |

Sources: [program.md:64-88, 102]()

---

## Phase 6: Transition to Decision Making

After logging results, the agent evaluates the outcome and decides whether to keep or discard the commit [program.md:103-104]().

### Decision Criteria

```mermaid
graph TB
    LogResult["Result logged to results.tsv"]
    
    CheckStatus{"Check execution<br/>status"}
    
    CheckStatus -->|"Crashed / Timeout"| Crash["Determine if fixable"]
    CheckStatus -->|"Completed successfully"| CompareMetric["Compare val_bpb<br/>to previous best"]
    
    Crash -->|"Simple fix (typo)"| Fix["Fix and rerun<br/>(skip TSV entry)"]
    Crash -->|"Fundamental issue"| DiscardCrash["Log as crash<br/>git reset HEAD~1<br/>status=crash"]
    
    CompareMetric -->|"val_bpb improved (lower)"| Keep["Keep commit<br/>Update baseline<br/>status=keep"]
    CompareMetric -->|"val_bpb worse/equal"| Discard["Revert commit<br/>git reset HEAD~1<br/>status=discard"]
    
    Fix --> Rerun["Rerun experiment"]
    Keep --> Next["Next iteration"]
    Discard --> Next
    DiscardCrash --> Next
    
    LogResult --> CheckStatus
```

Sources: [program.md:102-110]()

---

## Timing and Performance

Typical experiment durations [program.md:107-108]():

| Phase | Time | Variance | Bottleneck |
|-------|------|----------|------------|
| Code Modification | 30-120s | High | Agent reasoning time |
| Git Commit | < 1s | Low | Disk I/O |
| Execution - Startup | 20-30s | Medium | Torch compilation, model init |
| Execution - Training | 300s | Low | Fixed 5-minute budget |
| Execution - Eval | 1-3s | Low | Validation data size |
| Metric Extraction | < 1s | Low | Grep operation |
| Result Logging | < 1s | Low | File append |
| **Total** | **~7 min** | Medium | Dominated by training time |

Sources: [program.md:107-108](), [train.py:544-606]()

---

## Error Scenarios

### Timeout
If execution exceeds 10 minutes, the agent kills the process and treats it as a failure (`status=crash` or `discard`) [program.md:108]().

### Fast Fail (Loss Explosion)
If `train_loss > 100`, the script exits with code 1 [train.py:571-573](). The agent logs this as a crash.

### Out of Memory (OOM)
If CUDA runs out of memory, the script crashes. The agent may attempt a fix (e.g., reducing `DEVICE_BATCH_SIZE`) or log as a crash and move on [program.md:110]().

Sources: [program.md:107-110](), [train.py:571-573]()

---

# Page: Decision Making and Branch Management

# Decision Making and Branch Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [program.md](program.md)

</details>



## Purpose and Scope

This page documents the decision logic that governs whether experimental changes to `train.py` are kept or discarded, and how Git branch operations implement the optimization frontier. After each experiment completes ([4.2]()), the agent must decide whether the modification improved performance. This decision determines whether the Git commit is kept (advancing the branch) or reverted (returning to the previous state).

For information about the experiment lifecycle leading to the decision point, see [4.2 Experiment Lifecycle](). For details on the `val_bpb` metric used in decision making, see [5.1 Validation Bits Per Byte](). For the complete logging of all decisions, see [6.1 results.tsv Structure]().

**Sources:** [program.md:90-110]()

---

## The Binary Decision Model

Each experiment results in one of three outcomes based on the agent's evaluation of the `run.log` and the resulting `val_bpb` metric [program.md:41-62]().

| Outcome | Condition | Git Action | `results.tsv` Status |
|---------|-----------|------------|---------------------|
| **Keep** | `val_bpb < previous_best` | Commit is retained | `keep` |
| **Discard** | `val_bpb >= previous_best` | `git reset` to previous commit | `discard` |
| **Crash** | Empty grep output or timeout | `git reset` to previous commit | `crash` |

The decision is strictly binary based on performance comparison. There is no manual intervention or human review during the autonomous loop—the agent evaluates metrics and immediately executes the corresponding Git operation [program.md:103-105]().

**Sources:** [program.md:41-62](), [program.md:103-105]()

---

## Decision Criteria

### Primary Metric: val_bpb

The sole determinant for keep vs. discard is `val_bpb` (validation bits per byte). A change is kept if and only if:

```
current_val_bpb < best_val_bpb_so_far
```

The comparison is strict inequality—equal performance results in discard unless it satisfies the simplicity criterion. The goal is continuous improvement: "get the lowest val_bpb" [program.md:33](). Since `val_bpb` is vocabulary-size independent and measured on a fixed evaluation set, this comparison remains fair across all architectural modifications [program.md:29-31]().

**Sources:** [program.md:29-31](), [program.md:33](), [program.md:103-104]()

### Secondary Constraint: peak_vram_mb

`peak_vram_mb` is extracted alongside `val_bpb` using the grep command [program.md:100]():

```bash
grep "^val_bpb:\|^peak_vram_mb:" run.log
```

However, VRAM is a **soft constraint**: "Some increase is acceptable for meaningful val_bpb gains, but it should not blow up dramatically" [program.md:35](). The agent uses judgment—a significant reduction in `val_bpb` might justify 10-20% more VRAM, but a marginal improvement should not blow up the memory budget.

Out-of-memory (OOM) errors result in crash status and automatic discard [program.md:110]().

**Sources:** [program.md:35](), [program.md:100](), [program.md:110]()

### Simplicity Criterion

When `val_bpb` improvements are marginal, code simplicity becomes the tiebreaker [program.md:37]():

| Scenario | Decision |
|----------|----------|
| 0.001 improvement + 20 lines of complexity | Discard ("Probably not worth it") |
| 0.001 improvement from deleting code | Keep ("Definitely keep") |
| ~0 change + much simpler code | Keep |
| Equal performance + removed feature | Keep ("simplification win") |

This criterion prevents the codebase from accumulating hacky optimizations that add minimal value. The agent weighs "complexity cost against the improvement magnitude" [program.md:37]().

**Sources:** [program.md:37]()

---

## Git Branch as Optimization Frontier

The experiment runs on a dedicated branch (e.g., `autoresearch/mar5`) created during setup [program.md:9-10](). This branch serves as the **optimization frontier**—its HEAD always represents the best-known configuration.

**Diagram: Optimization Frontier Progression**
```mermaid
graph LR
    subgraph "Git_Branch: autoresearch/tag"
        C0["Initial_Commit<br/>(Baseline)<br/>val_bpb: 0.9979"]
        C1["Commit_1<br/>(LR increase)<br/>val_bpb: 0.9932"]
        C2["Commit_2<br/>(Depth change)<br/>val_bpb: 0.9910"]
        C3["Commit_3<br/>(Window pattern)<br/>val_bpb: 0.9895"]
    end
    
    C0 --> C1
    C1 --> C2
    C2 --> C3
    
    C3 -.->|"Current_HEAD<br/>(best so far)"| HEAD["HEAD"]
    
    style C0 stroke-dasharray: 5 5
```

**Key Properties:**

- Each commit on the branch improved `val_bpb` over its parent [program.md:103]().
- Discarded experiments are never committed to the permanent history—they are reset [program.md:104]().
- The branch forms a monotonically improving sequence in terms of validation performance.
- `git log` on the branch shows only successful experiments that advanced the state of the art.

**Sources:** [program.md:9-10](), [program.md:92](), [program.md:103-105]()

---

## Keep Decision: Advancing the Branch

When `val_bpb` improves, the experiment "advances" the branch by retaining the Git commit [program.md:103]().

**Diagram: Keep Logic Flow**
```mermaid
stateDiagram-v2
    [*] --> "Edit train.py"
    "Edit train.py" --> "git commit -m 'desc'"
    "git commit -m 'desc'" --> "uv run train.py"
    "uv run train.py" --> "grep val_bpb run.log"
    "grep val_bpb run.log" --> Compare: "Parse value"
    Compare --> Keep: "val_bpb < best"
    Keep --> "Log status: keep"
    "Log status: keep" --> Next: "Branch HEAD advanced"
    Next --> [*]
```

**Example Command Flow:**

```bash
# Modify train.py (e.g., increase DEPTH from 8 to 10)
git add train.py
git commit -m "increase depth to 10"
# Commit hash: a1b2c3d

uv run train.py > run.log 2>&1
grep "^val_bpb:" run.log
# Output: val_bpb:          0.989500

# Decision: 0.9895 < 0.9910 (previous best) -> KEEP
# Append to results.tsv:
# a1b2c3d	0.989500	46.2	keep	increase depth to 10
```

The commit message briefly describes the modification, as this becomes part of the permanent experiment history [program.md:78]().

**Sources:** [program.md:78](), [program.md:98](), [program.md:103]()

---

## Discard Decision: Reverting State

When `val_bpb` fails to improve, the agent performs `git reset` to return to the previous commit [program.md:104]().

**Diagram: Discard/Revert Logic Flow**
```mermaid
stateDiagram-v2
    [*] --> "Edit train.py"
    "Edit train.py" --> "git commit -m 'desc'"
    "git commit -m 'desc'" --> "uv run train.py"
    "uv run train.py" --> "grep val_bpb run.log"
    "grep val_bpb run.log" --> Compare: "Parse value"
    Compare --> Discard: "val_bpb >= best"
    Discard --> "Log status: discard"
    "Log status: discard" --> "git reset --hard HEAD~1"
    "git reset --hard HEAD~1" --> Next: "Branch HEAD reverted"
    Next --> [*]
```

**Example Command Flow:**

```bash
# Modify train.py (e.g., switch to GeLU activation)
git add train.py
git commit -m "switch to GeLU activation"
# Commit hash: b2c3d4e

uv run train.py > run.log 2>&1
grep "^val_bpb:" run.log
# Output: val_bpb:          0.992100

# Decision: 0.9921 >= 0.9895 (previous best) -> DISCARD
# Append to results.tsv:
# b2c3d4e	0.992100	45.8	discard	switch to GeLU activation

git reset --hard HEAD~1
# HEAD now back at a1b2c3d (previous commit)
```

The discarded commit hash is still logged in `results.tsv` for analysis, but it no longer exists in Git history [program.md:102]().

**Sources:** [program.md:102](), [program.md:104]()

---

## Decision State Machine

The complete decision flow integrates metrics extraction, comparison logic, and Git operations:

**Diagram: Complete Autonomous Loop State Machine**
```mermaid
stateDiagram-v2
    [*] --> "Read Git State": "Check current branch"
    "Read Git State" --> "Modify train.py": "Apply experimental idea"
    "Modify train.py" --> "git commit": "Snapshot changes"
    "git commit" --> "uv run train.py": "Execute 5min budget"
    
    "uv run train.py" --> "grep val_bpb": "Extract metrics"
    "grep val_bpb" --> "Check Output": "Did it crash?"
    
    "Check Output" --> "Parse Metrics": "Output found"
    "Check Output" --> "Crashed": "Output empty"
    
    "Parse Metrics" --> "Compare val_bpb": "Is current < best?"
    
    "Compare val_bpb" --> "Keep Commit": "Yes (Improvement)"
    "Compare val_bpb" --> "Discard Commit": "No (Regression)"
    
    "Keep Commit" --> "Log keep": "Update results.tsv"
    "Log keep" --> "Next Loop": "Branch advanced"
    
    "Discard Commit" --> "Log discard": "Update results.tsv"
    "Log discard" --> "git reset": "Revert train.py"
    "git reset" --> "Next Loop": "Branch restored"
    
    "Crashed" --> "Log crash": "Update results.tsv"
    "Log crash" --> "git reset": "Cleanup state"
    
    "Next Loop" --> "Read Git State": "Repeat indefinitely"
```

**Decision Points:**

1. **Grep output check** [program.md:101](): Empty output indicates a crash.
2. **val_bpb comparison** [program.md:103-104](): Determines keep vs. discard.
3. **Logging** [program.md:102](): All outcomes recorded in `results.tsv`.
4. **Git action** [program.md:103-104](): Keep commits, discard resets.

**Sources:** [program.md:94-110](), [program.md:101-104]()

---

## Branch Management Best Practices

### Never Stop Condition

The experiment loop runs **indefinitely** until manually interrupted [program.md:112](). The agent does not pause to ask whether to continue. This enables autonomous overnight operation where the agent can complete approx 100 experiments over the duration of an average human sleep [program.md:114]().

### Timeout Handling

Experiments should take ~5 minutes. If a run exceeds 10 minutes, the agent is instructed to kill it and treat it as a failure (discard and revert) [program.md:108]().

### Sparse Rewinding

The agent is instructed that rewinding to an earlier commit (beyond the immediate previous one) should be done "very very sparingly (if ever)" [program.md:106](). The branch moves forward monotonically—backward jumps would discard the entire improvement frontier.

**Sources:** [program.md:106](), [program.md:108](), [program.md:112-114]()

---

## Relationship to Complete Log

The Git branch and `results.tsv` serve complementary purposes:

| Aspect | Git Branch (`autoresearch/<tag>`) | `results.tsv` |
|--------|----------------------------------|---------------|
| **Content** | Only successful experiments (keep) | All experiments (keep, discard, crash) |
| **Purpose** | Track optimization frontier | Complete audit trail |
| **Commits** | Retained for improvements | Hash logged for all attempts |
| **Persistence** | Permanent Git history | Untracked file [program.md:102]() |

The Git history represents the "best path" through the optimization landscape, while `results.tsv` captures the complete search process including failed attempts. Note that `results.tsv` is explicitly excluded from Git tracking to avoid merge conflicts and pollution of the research branch [program.md:102](), [.gitignore:23]().

**Sources:** [.gitignore:23](), [program.md:102](), [program.md:103-105]()

---

## Code References

The decision logic is primarily specified in the agent instructions:

- **Decision criteria:** [program.md:33]() (val_bpb goal), [program.md:35]() (VRAM constraint), [program.md:37]() (simplicity)
- **Keep logic:** [program.md:103]() ("advance the branch")
- **Discard logic:** [program.md:104]() ("git reset back")
- **Crash detection:** [program.md:101]() (empty grep output)
- **Logging requirement:** [program.md:102]() (record in results.tsv)
- **Autonomous operation:** [program.md:112]() (never stop)

The actual Git operations (`git commit`, `git reset --hard HEAD~1`) are executed by the agent as shell commands based on these instructions.

**Sources:** [program.md:33-37](), [program.md:94-110]()

---

# Page: Error Handling and Recovery

# Error Handling and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [program.md](program.md)

</details>



## Purpose and Scope

This document describes how the autoresearch system detects, categorizes, and recovers from errors during autonomous experimentation. It covers crash detection, diagnostic procedures, simple fix attempts, and the logging of failures to maintain a robust optimization frontier.

The system is designed for complete autonomy, allowing the agent to handle common issues like Out-of-Memory (OOM) errors, syntax mistakes, or execution timeouts without human intervention [program.md:107-112]().

---

## Error Categories

The autoresearch system encounters three primary error categories during autonomous operation:

| Error Type | Cause | Detection Method | Recovery Strategy |
|------------|-------|------------------|-------------------|
| **Timeout** | Experiment exceeds 10-minute wall clock limit | Wall clock timer monitoring | Kill process, discard changes, log as crash [program.md:108-108]() |
| **Crash (OOM)** | GPU VRAM exhaustion | Non-zero exit code / Empty grep | Discard changes, log as crash, try different approach [program.md:110-110]() |
| **Crash (Code Error)** | Syntax errors, runtime exceptions, missing imports | Non-zero exit code / Empty grep | Fix if trivial, otherwise discard and log as crash [program.md:101-110]() |

The system distinguishes between **trivial fixable errors** (typos, missing imports) and **fundamental problems** (architectural issues, OOM from excessive model size) using agent judgment [program.md:110-110]().

Sources: [program.md:107-110]()

---

## Timeout Detection and Handling

### Expected Runtime

Each experiment has an expected total runtime of approximately **7 minutes**:
- 5 minutes: Fixed training budget [program.md:23]().
- ~1-2 minutes: Startup, compilation, and data loading.
- ~30 seconds: Final evaluation via `evaluate_bpb` in `prepare.py` [prepare.py:321-334]().

### Timeout Threshold

If an experiment exceeds **10 minutes** total wall clock time, it is considered a timeout failure [program.md:108-108](). This threshold accounts for normal variance in startup and `torch.compile` time while preventing runaway processes.

### Timeout Recovery Procedure

The following diagram illustrates the process of managing a runaway `train.py` execution.

**Title: Timeout Management Logic**
```mermaid
stateDiagram-v2
    [*] --> LaunchExperiment: "uv run train.py"
    
    LaunchExperiment --> MonitorProcess: "Start 10-min timer"
    
    state timeout_check <<choice>>
    MonitorProcess --> timeout_check: "Check elapsed time"
    
    timeout_check --> NormalCompletion: "< 10 minutes"
    timeout_check --> TimeoutDetected: ">= 10 minutes"
    
    TimeoutDetected --> KillProcess: "Terminate train.py"
    KillProcess --> LogCrash: "status=crash in results.tsv"
    LogCrash --> GitReset: "git reset --hard"
    GitReset --> NextExperiment: "Discard changes"
    
    NormalCompletion --> ParseMetrics: "grep run.log"
    ParseMetrics --> [*]: "Continue normal flow"
    
    NextExperiment --> [*]: "Try different idea"
```

Sources: [program.md:107-108](), [prepare.py:321-334]()

---

## Crash Detection and Diagnostics

### Exit Code and Log Monitoring

The agent executes experiments using shell redirection to capture all output for later diagnosis [program.md:99-99]():

```bash
uv run train.py > run.log 2>&1
```

After execution, the agent checks for the existence of metrics. If `grep "^val_bpb:\|^peak_vram_mb:" run.log` returns nothing, the run is treated as a crash [program.md:100-101]().

### Diagnostic Procedure

When a crash is detected, the agent follows these steps:
1. **Log Inspection**: Run `tail -n 50 run.log` to read the Python stack trace [program.md:101-101]().
2. **Error Categorization**: Identify if the error is a "dumb and easy to fix" typo or a fundamental flaw [program.md:110-110]().
3. **Metric Verification**: Use `grep` to confirm no metrics were produced [program.md:100-101]().

### Common Crash Causes

| Crash Type | Typical Error Message | Root Cause | Fixable? |
|------------|-------|-------|-------|
| **OOM (CUDA)** | `RuntimeError: CUDA out of memory` | Model too large for GPU VRAM | No - requires scaling down [program.md:87-88]() |
| **Syntax Error** | `SyntaxError: invalid syntax` | Typo in `train.py` modification | Yes - simple fix [program.md:110-110]() |
| **Import Error** | `ImportError: cannot import name` | Missing import in `train.py` | Yes - add import [program.md:110-110]() |
| **Shape Mismatch** | `RuntimeError: mat1 and mat2 shapes` | Tensor dimension error in model | Maybe - check logic [program.md:110-110]() |

Sources: [program.md:87-88](), [program.md:100-101](), [program.md:109-110]()

---

## Recovery Decision Tree

The agent must decide whether to **fix and retry** or **discard and move on**. This bridges the gap between the natural language reasoning and the code execution state.

**Title: Crash Diagnostic and Recovery Flow**
```mermaid
graph TB
    Crash["Crash Detected<br/>(Empty grep run.log)"]
    
    Crash --> ReadLog["Read run.log<br/>tail -n 50"]
    
    ReadLog --> Categorize{"Categorize Error<br/>(Agent Logic)"}
    
    Categorize -->|"Syntax/Import"| Trivial["Trivial Fix?"]
    Categorize -->|"OOM"| Fundamental["Fundamental<br/>Problem"]
    Categorize -->|"Logic Error"| Analyze["Analyze<br/>Complexity"]
    
    Trivial -->|"Yes"| QuickFix["Edit train.py<br/>git commit --amend"]
    Trivial -->|"No"| Fundamental
    
    Analyze -->|"Simple fix"| QuickFix
    Analyze -->|"Deep flaw"| Fundamental
    
    QuickFix --> Retry["Retry Execution<br/>uv run train.py"]
    
    Retry --> Success{"Success?"}
    Success -->|"Exit 0"| NormalFlow["Update results.tsv"]
    Success -->|"Still crashes"| Fundamental
    
    Fundamental --> LogCrash["Log to results.tsv<br/>status=crash"]
    
    LogCrash --> GitReset["git reset --hard"]
    
    GitReset --> NextIdea["Think harder<br/>New Experiment"]
    
    NormalFlow --> [*]
    NextIdea --> [*]
```

Sources: [program.md:101-101](), [program.md:109-110](), [program.md:112-112]()

---

## Logging Failed Experiments

### results.tsv Entry Format

Failed experiments are logged to `results.tsv` (tab-separated) with sentinel values to ensure the log remains parseable [program.md:66-72]().

| Field | Value for Crash | Reason |
|-------|-------|-------|
| `commit` | 7-char hash | Identifies the failed attempt [program.md:74-74]() |
| `val_bpb` | `0.000000` | Sentinel for failure [program.md:75-75]() |
| `memory_gb` | `0.0` | Sentinel for failure [program.md:76-76]() |
| `status` | `crash` | Categorizes the run [program.md:77-77]() |
| `description` | Error text | Explains why it failed [program.md:78-78]() |

### Logging and Reset Sequence

The interaction between the agent and the system state during a crash is detailed below.

**Title: Crash Recovery Sequence**
```mermaid
sequenceDiagram
    participant Agent as "Agent (LLM)"
    participant Git as "Git Repository"
    participant Train as "train.py"
    participant Results as "results.tsv"
    
    Agent->>Git: "git commit -m 'Experimental Change'"
    Agent->>Train: "uv run train.py > run.log 2>&1"
    Note over Train: Crash: OOM or Syntax Error
    Train-->>Agent: "Process Ends"
    
    Agent->>Agent: "Diagnose via run.log"
    
    alt Fundamental Error
        Agent->>Results: "Append crash row (val_bpb=0.0)"
        Agent->>Git: "git reset --hard HEAD~1"
        Note over Git: Revert to last known good state
    else Trivial Error
        Agent->>Agent: "Fix typo in train.py"
        Agent->>Git: "git commit --amend"
        Agent->>Train: "Retry uv run train.py"
    end
```

Sources: [program.md:71-88](), [program.md:98-104]()

---

## Git State Management for Recovery

### Commit-Before-Execution Pattern

The agent uses a **commit-before-execution** strategy to enable clean rollback. This ensures that even if a crash occurs, the state of the code that caused the crash is preserved in the Git history (until reset) and can be referenced in `results.tsv` [program.md:96-104]().

1. **Modify**: The agent hacks `train.py` [program.md:97-97]().
2. **Commit**: Changes are committed to the local branch [program.md:98-98]().
3. **Execute**: `uv run train.py` is launched [program.md:99-99]().
4. **Evaluate/Recover**: If the run is worse or crashes, the agent performs `git reset` to return to the last successful "frontier" commit [program.md:104-104]().

### Branch History

The Git branch (e.g., `autoresearch/mar5`) maintains a **clean linear history** containing only successful improvements [program.md:106-106](). Failed experiments (crashes or regressions) are logged in `results.tsv` but their code changes are purged from the Git branch via reset to prevent pollution of the research path [program.md:102-104]().

Sources: [program.md:91-106]()

---

## Agent Autonomy and Resilience

### No Human Intervention

The agent is instructed to **never stop** the experiment loop [program.md:112-112](). This implies:
- **Self-Correction**: If a crash happens, the agent must diagnose it independently using `run.log` [program.md:101-101]().
- **Persistence**: If one idea fails (crash), the agent must "think harder" and try a different architectural change [program.md:112-112]().
- **Judgment**: The agent uses its own judgment to decide when a fix is too complex and the idea should be abandoned [program.md:110-110]().

### Handling Stuck States

If the agent gets stuck (e.g., multiple consecutive crashes), it is permitted to rewind or try radical architectural changes to find a viable path forward [program.md:106-106](). The primary goal is to minimize `val_bpb` while staying within the constraints of the `train.py` environment [program.md:33-33]().

Sources: [program.md:33-33](), [program.md:101-106](), [program.md:110-114]()

---

# Page: Metrics and Evaluation

# Metrics and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)
- [program.md](program.md)

</details>



This page documents the evaluation strategy used in autoresearch, focusing on the `val_bpb` (validation bits per byte) metric and how the system's constraints enable fair comparison across diverse experiments. The evaluation harness is implemented in `prepare.py` and is immutable—the agent cannot modify it—ensuring that all performance improvements reflect genuine model advances rather than evaluation inconsistencies.

For detailed information about:
- The mathematical definition and calculation of `val_bpb`, see [Validation Bits Per Byte (val_bpb)](#5.1)
- Hard and soft constraints enforced during evaluation, see [System Constraints](#5.2)
- The design philosophy behind evaluation consistency, see [Fair Comparison Philosophy](#5.3)

---

## Evaluation Strategy

The autoresearch system uses a **fixed evaluation protocol** to ensure meaningful comparisons between experiments. All evaluations are performed by the `evaluate_bpb` function in [prepare.py:327-349](), which is immutable and imported by `train.py`. This separation guarantees that architectural changes, hyperparameter adjustments, and optimizer modifications are measured on identical ground truth.

**Core evaluation principles:**

1. **Single metric**: `val_bpb` (bits per byte) is the sole optimization target [program.md:33-33]().
2. **Fixed budget**: Every experiment trains for exactly 5 minutes (300 seconds) [prepare.py:31-31]().
3. **Consistent data**: Validation always uses the pinned last shard `shard_06542.parquet` [prepare.py:43-44]().
4. **Fixed tokens**: Evaluation processes exactly `EVAL_TOKENS` (approx 20.9M) tokens [prepare.py:32-32]().
5. **Immutable harness**: The `evaluate_bpb` function must not be modified by the agent [program.md:31-31]().

Sources: [prepare.py:31-44](), [prepare.py:327-349](), [program.md:31-33]()

---

## The val_bpb Metric

**Definition**: Validation bits per byte (val_bpb) measures how many bits are needed to encode each byte of text under the model's predicted distribution. Lower values indicate better compression and thus better language modeling.

**Key properties:**

| Property | Value | Significance |
|----------|-------|--------------|
| **Vocabulary independence** | Yes | Model can change `VOCAB_SIZE` freely |
| **Unit** | bits/byte | Directly interpretable information theory metric |
| **Direction** | Lower is better | Target is to minimize `val_bpb` |
| **Special tokens** | Excluded | Tokens with 0 byte length (like `<|reserved_0|>`) don't count |

The metric is calculated by:
1. Computing per-token cross-entropy loss (in nats).
2. Mapping each token to its UTF-8 byte length via a `token_bytes` lookup tensor [prepare.py:185-200]().
3. Summing total nats and total bytes (excluding special tokens where `nbytes == 0`).
4. Converting to bits per byte: `total_nats / (math.log(2) * total_bytes)` [prepare.py:348-348]().

Sources: [prepare.py:185-200](), [prepare.py:327-349](), [program.md:33-33]()

---

## Evaluation Process Flow

```mermaid
graph TB
    subgraph "Training Phase (5 minutes)"
        Train["train.py Training Loop"]
        TIME_BUDGET["TIME_BUDGET=300s (prepare.py)"]
        Train -->|"Constrained by"| TIME_BUDGET
    end
    
    subgraph "Evaluation Phase"
        EvalCall["evaluate_bpb(model, tokenizer, batch_size)"]
        LoadTokenBytes["get_token_bytes() Maps token_id → UTF-8 byte count"]
        CreateValLoader["make_dataloader(split='val') Uses shard_06542.parquet"]
        FixedSeqLen["MAX_SEQ_LEN=2048 Fixed context length"]
        FixedEvalTokens["EVAL_TOKENS=20.9M Fixed evaluation budget"]
        
        EvalCall --> LoadTokenBytes
        EvalCall --> CreateValLoader
        CreateValLoader --> FixedSeqLen
        CreateValLoader --> FixedEvalTokens
    end
    
    subgraph "Calculation Loop"
        CalcSteps["steps = EVAL_TOKENS ÷ (batch_size × MAX_SEQ_LEN)"]
        ForwardPass["model(x, y) Get per-token losses (nats)"]
        MapBytes["nbytes = token_bytes[y] Get byte count per token"]
        MaskSpecial["mask = nbytes > 0 Exclude special tokens"]
        Accumulate["total_nats += (loss × mask).sum() total_bytes += nbytes.sum()"]
        
        CalcSteps --> ForwardPass
        ForwardPass --> MapBytes
        MapBytes --> MaskSpecial
        MaskSpecial --> Accumulate
        Accumulate -->|"Repeat steps times"| ForwardPass
    end
    
    subgraph "Final Result"
        Convert["val_bpb = total_nats ÷ (log(2) × total_bytes)"]
        LogResult["Print to stdout val_bpb: 0.9950"]
        AgentParse["Agent parses run.log via grep"]
    end
    
    Train --> EvalCall
    CreateValLoader --> CalcSteps
    LoadTokenBytes --> MapBytes
    Accumulate --> Convert
    Convert --> LogResult
    LogResult --> AgentParse
```

**Process description:**

1. After the 5-minute training budget expires, `train.py` calls `evaluate_bpb(model, tokenizer, batch_size)` [prepare.py:327-327]().
2. The function uses `get_token_bytes()` to retrieve a tensor mapping each token ID to its UTF-8 byte length [prepare.py:237-240]().
3. A validation dataloader is created using `split="val"`, which exclusively reads the pinned `VAL_SHARD` [prepare.py:246-247]().
4. The number of evaluation steps is calculated based on `EVAL_TOKENS` [prepare.py:338-338]().
5. For each step, the model computes per-token losses.
6. Each token is mapped to its byte count, and special tokens (0 bytes) are masked out [prepare.py:344-345]().
7. Losses and byte counts are accumulated across all steps.
8. The final metric is computed as bits per byte [prepare.py:348-348]().

Sources: [prepare.py:237-247](), [prepare.py:327-349](), [program.md:58-62]()

---

## Vocabulary-Size Independence

The `val_bpb` metric's most critical property is **vocabulary-size independence**, which allows the agent to experiment with different tokenizer configurations (e.g., changing `VOCAB_SIZE` in `prepare.py` or architecture in `train.py`) while maintaining comparable results.

```mermaid
graph LR
    subgraph "Traditional Loss"
        TradLoss["Cross-entropy per token loss = -log P(token)"]
        VocabSize1["Vocab=8192 Higher probability per token"]
        VocabSize2["Vocab=16384 Lower probability per token"]
        
        TradLoss --> VocabSize1
        TradLoss --> VocabSize2
        VocabSize1 -.->|"Not comparable"| VocabSize2
    end
    
    subgraph "BPB Metric"
        BPB["Bits per byte loss × token_bytes[token_id]"]
        Bytes1["Vocab=8192 More tokens needed Fewer bytes per token"]
        Bytes2["Vocab=16384 Fewer tokens needed More bytes per token"]
        Normalized["Normalizes to bytes Directly comparable"]
        
        BPB --> Bytes1
        BPB --> Bytes2
        Bytes1 --> Normalized
        Bytes2 --> Normalized
    end
    
    TradLoss -.->|"Problem"| BPB
```

**Example comparison:**
Even if the per-token loss is higher with a larger vocabulary (because the probability mass is spread thinner), the `val_bpb` remains stable because the denominator (total bytes) is fixed by the text itself, not the number of tokens the model chose to use to represent it [prepare.py:348-348]().

Sources: [prepare.py:327-349](), [prepare.py:185-200]()

---

## Evaluation Consistency Guarantees

The system enforces multiple constraints to ensure every experiment is evaluated identically:

```mermaid
graph TB
    subgraph "Immutable Components (prepare.py)"
        EvalFunc["evaluate_bpb()"]
        TokenBytes["token_bytes.pt Lookup table"]
        ValShard["shard_06542.parquet Reserved data"]
        Constants["MAX_SEQ_LEN=2048 EVAL_TOKENS=20.9M"]
    end
    
    subgraph "Variable Components (train.py)"
        Model["Model Architecture"]
        BatchSize["Batch Size"]
        Optimizer["Optimizer Logic"]
    end
    
    subgraph "Fixed Evaluation"
        SameData["Same validation data"]
        SameTokens["Same number of tokens evaluated"]
        SameSeqLen["Same sequence length"]
        SameByteLookup["Same token-to-byte mapping"]
        SameMetric["Same metric calculation"]
    end
    
    EvalFunc --> SameMetric
    TokenBytes --> SameByteLookup
    ValShard --> SameData
    Constants --> SameTokens
    Constants --> SameSeqLen
    
    Model -.->|"Cannot modify"| EvalFunc
    BatchSize -.->|"Cannot modify"| TokenBytes
    
    SameData --> Result["Comparable val_bpb"]
    SameTokens --> Result
    SameSeqLen --> Result
    SameByteLookup --> Result
    SameMetric --> Result
```

**Constraint enforcement:**

1. **Data split**: Validation always uses `shard_06542.parquet`, reserved during preparation [prepare.py:43-44]().
2. **Sequence length**: Evaluation uses `MAX_SEQ_LEN=2048` regardless of training configuration [prepare.py:30-30]().
3. **Token budget**: Evaluation processes exactly `EVAL_TOKENS` tokens, independent of batch size [prepare.py:32-32]().
4. **Byte mapping**: The `token_bytes` tensor is computed once during tokenizer training [prepare.py:185-185]().
5. **Function immutability**: The agent cannot modify `prepare.py`, so evaluation logic is fixed [program.md:29-29]().

Sources: [prepare.py:30-44](), [prepare.py:185-200](), [prepare.py:327-349](), [program.md:29-31]()

---

## Code Entity Reference

The following code entities implement the evaluation system:

| Entity | Location | Role |
|--------|----------|------|
| `evaluate_bpb()` | [prepare.py:327-349]() | Main evaluation function (immutable) |
| `get_token_bytes()` | [prepare.py:237-240]() | Loads token→byte lookup tensor |
| `token_bytes.pt` | `TOKENIZER_DIR` | Pre-computed UTF-8 byte counts per token [prepare.py:144-144]() |
| `make_dataloader()` | [prepare.py:260-321]() | Creates validation data iterator |
| `EVAL_TOKENS` | [prepare.py:32-32]() | Fixed token budget (approx 20.9M tokens) |
| `MAX_SEQ_LEN` | [prepare.py:30-30]() | Fixed sequence length (2048 tokens) |
| `TIME_BUDGET` | [prepare.py:31-31]() | Fixed training duration (300 seconds) |
| `VAL_SHARD` | [prepare.py:43-43]() | Reserved validation shard index (6542) |

**Evaluation workflow in `train.py`:**
The training script is expected to call `evaluate_bpb` at the end of its loop and print the result. The agent then uses `grep "^val_bpb:" run.log` to extract this value [program.md:61-61]().

Sources: [prepare.py:30-44](), [prepare.py:144-144](), [prepare.py:327-349](), [program.md:61-61]()

---

## Metrics vs. Constraints

The system distinguishes between the **metric** (what we measure) and **constraints** (what we fix):

- **Objective**: Minimize `val_bpb` [program.md:33-33]().
- **Hard Constraints**: `TIME_BUDGET` (5 mins), `MAX_SEQ_LEN`, `EVAL_TOKENS`, and the immutable `evaluate_bpb` function [program.md:23-31]().
- **Soft Constraints**: `peak_vram_mb` (VRAM should not blow up dramatically) [program.md:35-35]() and the **Simplicity Criterion** (simpler code is preferred all else being equal) [program.md:37-37]().

**Key insight**: The agent can modify anything in `train.py` (architecture, optimizer, LR), but all experiments are evaluated identically. This design ensures that improvements in `val_bpb` reflect genuine advances rather than evaluation artifacts.

Sources: [prepare.py:30-32](), [program.md:23-37]()

---

## Integration with Results Tracking

After evaluation completes, the agent extracts `val_bpb` and `peak_vram_mb` from `run.log` and logs it to `results.tsv` [program.md:100-102]().

The **decision logic** is as follows:
- If `val_bpb` **improved** (lower): `status=keep`, the git commit is preserved and the branch advances [program.md:103-103]().
- If `val_bpb` is **equal or worse**: `status=discard`, the agent performs `git reset` to the previous state [program.md:104-104]().
- If training **crashed**: `status=crash`, the agent attempts a fix or moves on [program.md:110-110]().

For details on results tracking and visualization, see [Results and Analysis](#6).

Sources: [program.md:100-110]()

---

# Page: Validation Bits Per Byte (val_bpb)

# Validation Bits Per Byte (val_bpb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)
- [prepare.py](prepare.py)

</details>



## Purpose and Scope

This page provides a detailed technical explanation of the `val_bpb` (validation bits per byte) metric used in the `autoresearch` system to evaluate model performance. It defines the metric's calculation, explains its vocabulary-size independence, and documents the implementation within the evaluation harness.

For information about other system constraints, see [System Constraints](). For details about the broader evaluation philosophy, see [Fair Comparison Philosophy]().

---

## Overview

The `val_bpb` metric measures a language model's **compression efficiency** in bits per byte of raw UTF-8 text. Unlike traditional perplexity-based metrics that depend on tokenizer vocabulary size, `val_bpb` normalizes by the byte content of the text being predicted. This property is critical for `autoresearch`: the agent can modify `VOCAB_SIZE`, model architecture, or any other aspect of `train.py`, and the resulting `val_bpb` values remain directly comparable.

**Key properties:**
- **Lower is better**: Fewer bits per byte indicates better compression/prediction.
- **Vocabulary-size-independent**: Enables fair comparison across different tokenizers.
- **Fixed evaluation harness**: Uses a fixed validation shard and token budget.
- **Byte-level normalization**: Measures information content in the original text, not token count.

Sources: [prepare.py:327-349](), [prepare.py:45-45]()

---

## The evaluate_bpb Function

The core evaluation logic resides in the `evaluate_bpb` function in `prepare.py`. This function is part of the immutable infrastructure layer; the agent is instructed not to modify it to ensure consistent evaluation across all experiments.

### Fixed Evaluation Parameters

The evaluation environment is strictly controlled by constants defined in `prepare.py` to prevent "gaming" the metric.

| Parameter | Value | File Reference | Purpose |
|-----------|-------|----------------|---------|
| `MAX_SEQ_LEN` | 2048 | [prepare.py:30-30]() | Context length for evaluation batches |
| `EVAL_TOKENS` | 20,971,520 | [prepare.py:32-32]() | Total tokens to evaluate (40 * 524288) |
| `VAL_SHARD` | 6542 | [prepare.py:43-43]() | Pinned validation shard (`shard_06542.parquet`) |
| `VOCAB_SIZE` | 8192 | [prepare.py:45-45]() | Default vocabulary size for the BPE tokenizer |

Sources: [prepare.py:30-45]()

---

## Calculation Process

The `val_bpb` calculation bridges the gap between the model's token-level cross-entropy loss and the byte-level information content.

### High-Level Data Flow

The following diagram illustrates how the `evaluate_bpb` function transforms model outputs into the final metric using the `token_bytes` lookup table.

**Title: val_bpb Calculation Data Flow**
```mermaid
graph TB
    subgraph Data_Inputs["Data Inputs"]
        BatchX["val_loader (x)"]
        BatchY["val_loader (y)"]
    end

    subgraph Model_Space["Model Entity Space"]
        Model["GPT Model (train.py)"]
        Loss["Cross-Entropy Loss (nats)"]
    end

    subgraph Byte_Space["Byte Normalization Space"]
        TokenBytes["token_bytes.pt (prepare.py)"]
        ByteLookup["Lookup Byte Lengths"]
        Mask["Mask (nbytes > 0)"]
    end

    BatchX --> Model
    BatchY --> Model
    Model --> Loss
    BatchY --> ByteLookup
    TokenBytes --> ByteLookup
    ByteLookup --> Mask
    
    Loss --> Accumulate["Accumulate (Loss * Mask)"]
    ByteLookup --> AccumulateBytes["Accumulate (nbytes * Mask)"]
    
    Accumulate --> Final["val_bpb = total_nats / (log(2) * total_bytes)"]
    AccumulateBytes --> Final
```
Sources: [prepare.py:327-349]()

### Implementation Details

The function iterates through the validation dataloader for a number of steps determined by `EVAL_TOKENS`.

1. **Model Forward Pass**: The model computes cross-entropy loss with `reduction='none'` to get per-token nats [prepare.py:341-341]().
2. **Byte Lookup**: The target tokens `y` are used as indices into the `token_bytes` tensor [prepare.py:344-344]().
3. **Special Token Masking**: Tokens with 0 bytes (special tokens like `<|reserved_0|>`) are masked out [prepare.py:345-345]().
4. **Aggregation**: Total nats and total bytes are accumulated across all evaluation steps [prepare.py:346-347]().
5. **Conversion**: The final ratio is divided by `math.log(2)` to convert from nats/byte to bits/byte [prepare.py:349-349]().

Sources: [prepare.py:327-349]()

---

## The token_bytes Tensor

The `token_bytes` tensor is a critical component created during the one-time setup in `prepare.py`. It maps every token ID in the vocabulary to its actual length in UTF-8 bytes.

### Generation Logic

During `train_tokenizer`, the system iterates through the entire vocabulary of the `tiktoken` encoding.

**Title: Token to Byte Mapping Process**
```mermaid
graph LR
    subgraph Tokenizer_Entities["Tokenizer Entities"]
        Enc["tiktoken.Encoding (prepare.py)"]
        Vocab["VOCAB_SIZE (8192)"]
    end

    subgraph Processing["Processing Logic"]
        Decode["enc.decode_single_token_bytes(i)"]
        CheckSpecial["Is Special Token?"]
        Count["len(bytes)"]
    end

    subgraph Output["Artifacts"]
        PT["token_bytes.pt"]
    end

    Vocab --> Decode
    Enc --> Decode
    Decode --> CheckSpecial
    CheckSpecial -- "Yes" --> Zero["Set 0 bytes"]
    CheckSpecial -- "No" --> Count
    Zero --> PT
    Count --> PT
```
Sources: [prepare.py:184-205]()

### Why Special Tokens Have Zero Bytes

Special tokens (e.g., `BOS_TOKEN`) are control signals rather than actual text content. By assigning them a byte length of 0, the `evaluate_bpb` function effectively ignores the model's performance on these tokens, ensuring the metric reflects only the compression of the underlying natural language or code data.

Sources: [prepare.py:186-189](), [prepare.py:345-345]()

---

## Mathematical Formulation

The `val_bpb` metric is defined as:

$$ \text{val\_bpb} = \frac{\sum \text{CrossEntropyLoss (nats)}}{\log(2) \cdot \sum \text{UTF-8 Byte Lengths}} $$

This formulation ensures that:
1. **Model A** with a small vocabulary and **Model B** with a large vocabulary can be compared directly.
2. Improvements in tokenization (packing more information into fewer tokens) are captured because the denominator (total bytes) remains constant for the same validation text, while the numerator (total nats) decreases if the model predicts the denser tokens more accurately.

Sources: [prepare.py:328-332](), [prepare.py:349-349]()

---

## Usage in Results and Analysis

The `val_bpb` is the primary value recorded in `results.tsv` [analysis.ipynb:24-26](). The `analysis.ipynb` notebook uses this metric to:
- Identify the **Running Minimum** (the "frontier" of research progress) [analysis.ipynb:112-114]().
- Calculate the **Delta** (improvement) between successive "KEPT" experiments [analysis.ipynb:196-200]().
- Generate the `progress.png` visualization, which plots `val_bpb` over the experiment sequence [analysis.ipynb:130-141]().

Sources: [analysis.ipynb:24-32](), [analysis.ipynb:108-115](), [analysis.ipynb:196-200]()

---

# Page: System Constraints

# System Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [program.md](program.md)
- [train.py](train.py)

</details>



This page documents the fixed constraints that all autoresearch experiments must operate under. These constraints ensure fair comparison across experiments and enable the autonomous research loop to function reliably. For information about the primary optimization metric, see [Validation Bits Per Byte (val_bpb)](5.1). For the rationale behind these constraints, see [Fair Comparison Philosophy](5.3).

## Overview of Constraint Hierarchy

The autoresearch system enforces two types of constraints: **hard constraints** that must never be violated, and **soft constraints** that provide guidance but allow flexibility when justified by results.

### Constraint Classification

```mermaid
graph TB
    subgraph "Hard Constraints (Enforced)"
        HC1["TIME_BUDGET = 300 seconds<br/>(wall clock, excludes startup)"]
        HC2["prepare.py immutable<br/>(data, tokenizer, evaluation)"]
        HC3["No new dependencies<br/>(pyproject.toml fixed)"]
        HC4["evaluate_bpb() immutable<br/>(ground truth metric)"]
    end
    
    subgraph "Soft Constraints (Guidance)"
        SC1["peak_vram_mb<br/>(logged, not enforced)"]
        SC2["Simplicity criterion<br/>(simpler code preferred)"]
    end
    
    EXPERIMENT["Experiment Execution<br/>uv run train.py"]
    
    HC1 --> EXPERIMENT
    HC2 --> EXPERIMENT
    HC3 --> EXPERIMENT
    HC4 --> EXPERIMENT
    SC1 -.guides.-> EXPERIMENT
    SC2 -.guides.-> EXPERIMENT
    
    EXPERIMENT --> DECISION["Keep/Discard Decision"]
    
    HC1 --> |"Enforced by<br/>time.perf_counter()"|CODE1["train.py:410-415"]
    HC2 --> |"Read-only<br/>import only"|CODE2["train.py:26-26"]
    HC4 --> |"Never modified"|CODE3["prepare.py:273-302"]
    SC1 --> |"Logged to<br/>results.tsv"|CODE4["program.md:70-77"]
```

**Sources**: [program.md:23-23](), [program.md:28-32](), [program.md:35-35](), [train.py:26-26](), [train.py:410-415](), [prepare.py:273-302]()

## Hard Constraints

### Fixed Time Budget: TIME_BUDGET = 300 Seconds

The most fundamental constraint is the **fixed 5-minute (300-second) time budget** for all training runs. This is a wall clock measurement that excludes compilation and startup overhead. [program.md:23-23]()

#### Time Budget Specification

| Parameter | Value | Measurement Type | Exclusions |
|-----------|-------|------------------|------------|
| `TIME_BUDGET` | 300 seconds | Wall clock | Compilation, startup, final evaluation |
| Expected total runtime | ~325 seconds | Wall clock | Includes startup (~20s) + evaluation (~5s) |
| Timeout threshold | 600 seconds (10 min) | Wall clock | If exceeded, kill and treat as crash |

**Sources**: [prepare.py:25-25](), [program.md:48-49](), [program.md:108-108]()

#### Implementation in Code

The time budget is enforced through wall clock measurement in the training loop within `train.py`:

```mermaid
graph LR
    START["Training Loop Start"] --> INIT["t0 = time.perf_counter()"]
    INIT --> STEP["Forward/Backward Pass<br/>(train.py step logic)"]
    STEP --> CHECK{"(time.perf_counter() - t0)<br/>< TIME_BUDGET?"}
    CHECK -->|"Yes"| STEP
    CHECK -->|"No"| STOP["Break Loop<br/>Proceed to Evaluation"]
    STOP --> EVAL["evaluate_bpb()<br/>(not counted in budget)"]
    EVAL --> SUMMARY["Print Summary<br/>including training_seconds"]
```

The actual timing code structure in `train.py` follows this pattern:
- Import `TIME_BUDGET` from `prepare.py` [train.py:26-26]()
- Initialize `t0 = time.perf_counter()` before the loop starts [train.py:410-410]()
- Check elapsed time `time.perf_counter() - t0 < TIME_BUDGET` after each training step [train.py:415-415]()
- Break the training loop when budget is exhausted.
- Log `training_seconds` in the final summary output [program.md:48-48]().

**Sources**: [prepare.py:25-25](), [train.py:26-26](), [train.py:410-415](), [program.md:23-23](), [program.md:48-48]()

#### Rationale and Implications

The fixed time budget has several critical implications:

1. **Platform-Specific Optimization**: With a fixed time budget, the agent optimizes for the best model *for your specific hardware* within that time window. An H100 will achieve different results than a 4090, but each will find its optimal architecture. [program.md:58-58]()
2. **Throughput vs. Efficiency Trade-off**: Experiments naturally balance model size, batch size, and complexity. A larger model that processes fewer tokens may outperform a smaller model that processes more tokens, if it learns more efficiently. [program.md:33-33]()
3. **Approximately 12 Experiments Per Hour**: With 5 minutes of training + ~25 seconds overhead, each experiment takes ~5.5 minutes. This yields **~12 experiments/hour** or **~100 experiments during an 8-hour overnight run**. [program.md:114-114]()
4. **No Step-Based Comparison**: Unlike traditional training where models are compared at fixed step counts, autoresearch allows any architectural change as long as it completes within the time budget. [program.md:33-33]()

**Sources**: [program.md:33-33](), [program.md:58-58](), [program.md:114-114]()

### Immutable Infrastructure Files

The second hard constraint is that `prepare.py` and its provided utilities **cannot be modified** by the agent. This file is read-only and establishes the fixed experimental infrastructure. [program.md:28-29]()

#### What Cannot Be Modified

```mermaid
graph TB
    subgraph "prepare.py (Immutable)"
        CONST["Constants<br/>MAX_SEQ_LEN=2048<br/>TIME_BUDGET=300<br/>EVAL_TOKENS=40×524288<br/>vocab_size=32768"]
        
        DATA["Data Pipeline<br/>- download_data()<br/>- Parquet processing<br/>- BOS-aligned packing"]
        
        TOK["Tokenizer<br/>- BPE training<br/>- tokenizer.pkl<br/>- token_bytes.pt"]
        
        EVAL["Evaluation<br/>- evaluate_bpb()<br/>- Fixed eval set<br/>- Consistent metric"]
        
        UTILS["Runtime Utilities<br/>- make_dataloader()<br/>- Tokenizer class<br/>- get_token_bytes()"]
    end
    
    TRAINPY["train.py<br/>(Agent-Modifiable)"]
    
    CONST -.imported.-> TRAINPY
    UTILS -.imported.-> TRAINPY
    TOK -.used by.-> TRAINPY
    EVAL -.called by.-> TRAINPY
    
    AGENT["AI Agent"] -->|"Can only import,<br/>never modify"| TRAINPY
    AGENT -.X.-> CONST
    AGENT -.X.-> DATA
    AGENT -.X.-> TOK
    AGENT -.X.-> EVAL
    AGENT -.X.-> UTILS
```

**Key immutable components**:

1. **`MAX_SEQ_LEN = 2048`**: Maximum sequence length for training and evaluation. [prepare.py:24-24]()
2. **`TIME_BUDGET = 300`**: The 5-minute time constraint. [prepare.py:25-25]()
3. **`EVAL_TOKENS`**: Exactly 40 validation batches evaluated, ensuring consistent evaluation cost across all experiments. [prepare.py:26-26]()
4. **`evaluate_bpb()` function**: The ground truth evaluation function. [prepare.py:273-302]()
5. **Tokenizer training**: The BPE tokenizer is trained once during `prepare.py` execution and cached. [prepare.py:100-167]()
6. **Data preparation**: Data downloading, processing, and packing algorithms are fixed. [prepare.py:46-98]()

**Sources**: [prepare.py:24-26](), [prepare.py:46-98](), [prepare.py:100-167](), [prepare.py:273-302](), [program.md:28-29]()

### No New Dependencies

The third hard constraint is that no packages can be added beyond what is specified in `pyproject.toml`. The agent can only use existing dependencies. [program.md:30-30]()

## Soft Constraints

### Memory Usage: peak_vram_mb

Unlike the hard time budget, **VRAM usage is a soft constraint**. The `peak_vram_mb` metric is logged to `results.tsv` but not enforced as a hard limit. [program.md:35-35]()

#### Memory Tracking and Logging

```mermaid
graph LR
    TRAIN["Training Loop"] --> TRACK["torch.cuda.max_memory_allocated()"]
    TRACK --> CONVERT["peak_vram_mb = bytes / 1024²"]
    CONVERT --> LOG["Log to results.tsv<br/>(column: memory_gb)"]
    
    LOG --> DECISION{"Decision Criteria"}
    DECISION -->|"val_bpb improved<br/>+ memory reasonable"| KEEP["status=keep"]
    DECISION -->|"val_bpb improved<br/>but memory exploded"| JUDGE["Human judgment<br/>or simplicity criterion"]
    DECISION -->|"val_bpb worse"| DISCARD["status=discard"]
```

**Sources**: [program.md:35-35](), [program.md:70-77]()

#### Guidelines for Memory Increases

From `program.md`:
> **VRAM** is a soft constraint. Some increase is acceptable for meaningful val_bpb gains, but it should not blow up dramatically. [program.md:35-35]()

Practical interpretation involves weighing memory increases against `val_bpb` improvements. Out-of-Memory (OOM) crashes are treated as failures. [program.md:110-110]()

### Simplicity Criterion

The second soft constraint is a preference for **simpler code** when performance is equal or similar.

From `program.md`:
> **Simplicity criterion**: All else being equal, simpler is better. A small improvement that adds ugly complexity is not worth it. Conversely, removing something and getting equal or better results is a great outcome — that's a simplification win. [program.md:37-37]()

This criterion encourages the agent to explore code deletions and simplifications, not just additions. [program.md:37-37]()

**Sources**: [program.md:37-37]()

## Constraint Enforcement Mechanisms

### Enforcement Summary Table

| Constraint | Enforcement Mechanism | Violation Consequence |
|------------|----------------------|----------------------|
| `TIME_BUDGET = 300s` | `time.perf_counter()` check in `train.py` [train.py:415-415]() | Loop breaks automatically, experiment completes normally |
| `prepare.py` immutable | Agent instructions in `program.md` [program.md:28-29]() | Agent should refuse; if violated, system may break |
| No new dependencies | `uv` only installs from fixed `pyproject.toml` [program.md:30-30]() | Import errors, experiment crashes |
| `evaluate_bpb()` immutable | Function lives in `prepare.py` (immutable) [prepare.py:273-302]() | Cannot be modified without violating infrastructure constraint |
| `peak_vram_mb` soft limit | Logged but not enforced [program.md:35-35]() | Experiment completes; decision made during keep/discard |
| Simplicity criterion | Agent judgment during keep/discard [program.md:37-37]() | Not automatically enforced; relies on agent reasoning |
| Timeout (10 min) | Manual kill by agent or timeout wrapper [program.md:108-108]() | Logged as crash, commit discarded |

**Sources**: [program.md:23-37](), [program.md:108-108](), [train.py:415-415](), [prepare.py:273-302]()

## Timeout Handling

While the training loop is designed to complete in 5 minutes, the agent must handle pathological cases where execution hangs or takes excessively long. [program.md:108-108]()

### Timeout Policy

From `program.md`:
> **Timeout**: Each experiment should take ~5 minutes total (+ a few seconds for startup and eval overhead). If a run exceeds 10 minutes, kill it and treat it as a failure (discard and revert). [program.md:108-108]()

#### Expected Runtime Breakdown

For a typical successful experiment:

| Phase | Duration | Counted in TIME_BUDGET? |
|-------|----------|------------------------|
| Environment startup | ~5-10s | ❌ No |
| **Training loop** | **~300s** | ✅ **Yes** [train.py:415-415]() |
| Final evaluation | ~5s | ❌ No |
| **Total** | **~325-335s** | - |

**Sources**: [program.md:48-49](), [program.md:108-108](), [train.py:415-415]()

---

The constraints documented on this page establish the **fair playing field** for all experiments. By fixing the time budget, infrastructure, and evaluation mechanism, autoresearch ensures that `val_bpb` improvements reflect genuine model advancements. For details on how these constraints enable fair comparison, see [Fair Comparison Philosophy](5.3).

---

# Page: Fair Comparison Philosophy

# Fair Comparison Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prepare.py](prepare.py)

</details>



This page explains why autoresearch experiments are directly comparable despite radical changes to model architecture, batch size, optimizer, and hyperparameters. The fair comparison philosophy is central to autonomous operation: the agent can safely modify any aspect of `train.py` while maintaining a meaningful common metric across all experiments.

---

## Core Fair Comparison Mechanisms

Autoresearch ensures fair comparison through three immutable design decisions that separate experiment variables from evaluation infrastructure.

### Fixed Time Budget Enforcement

All experiments run for exactly **300 seconds of training time** (wall clock), excluding startup and compilation overhead. This constraint is enforced by the training loop in `train.py`, which checks elapsed time against `TIME_BUDGET` imported from `prepare.py`.

**Training Time Flow**

```mermaid
graph TB
    subgraph "Experiment A: Small Model"
        A_START["Train Start<br/>t=0s"]
        A_STEPS["953 training steps<br/>DEVICE_BATCH_SIZE=8"]
        A_END["Train End<br/>t=300s"]
        A_METRIC["val_bpb: 0.9979<br/>tokens_M: 499.6"]
    end
    
    subgraph "Experiment B: Large Model"
        B_START["Train Start<br/>t=0s"]
        B_STEPS["412 training steps<br/>DEVICE_BATCH_SIZE=4"]
        B_END["Train End<br/>t=300s"]
        B_METRIC["val_bpb: 0.9850<br/>tokens_M: 215.8"]
    end
    
    subgraph "Fair Comparison"
        COMPARE["Both ran 300s<br/>Same TIME_BUDGET<br/>Same EVAL_TOKENS<br/>Direct val_bpb comparison"]
    end
    
    A_START --> A_STEPS
    A_STEPS --> A_END
    A_END --> A_METRIC
    
    B_START --> B_STEPS
    B_STEPS --> B_END
    B_END --> B_METRIC
    
    A_METRIC --> COMPARE
    B_METRIC --> COMPARE
```

**Time Budget in Training Loop**

The training loop measures elapsed time and terminates when `TIME_BUDGET` is reached:

[train.py:385-506]()

Key implementation details:
- `TIME_BUDGET` is defined as 300 seconds in `prepare.py` [prepare.py:31]() and imported into `train.py` [train.py:4]().
- Time measurement excludes model compilation and initial evaluation [train.py:408-410]().
- Step count varies based on model size, batch size, and GPU speed [README.md:64]().
- The agent is instructed not to change constants imported from `prepare.py` [README.md:13]().

**Sources**: [README.md:17](), [README.md:64-65](), [prepare.py:31](), [train.py:4](), [train.py:408-410]()

---

### Immutable Evaluation Harness

The evaluation logic in `prepare.py` serves as the ground truth metric. This ensures all experiments are measured identically regardless of architectural changes.

**Evaluation Logic Separation**

```mermaid
graph LR
    subgraph "prepare.py (Read-Only)"
        EVAL_TOKENS["EVAL_TOKENS<br/>40 × 524288 = 20,971,520"]
        TOKEN_BYTES["token_bytes tensor<br/>Byte count per token"]
        EVAL_FUNC["Evaluation Logic<br/>Ground truth in prepare.py"]
    end
    
    subgraph "train.py (Agent-Modifiable)"
        MODEL_A["GPT Model A<br/>vocab_size=8192<br/>DEPTH=8"]
        MODEL_B["GPT Model B<br/>vocab_size=4096<br/>DEPTH=12"]
        MODEL_C["GPT Model C<br/>Custom architecture"]
    end
    
    EVAL_TOKENS --> EVAL_FUNC
    TOKEN_BYTES --> EVAL_FUNC
    
    MODEL_A --> EVAL_FUNC
    MODEL_B --> EVAL_FUNC
    MODEL_C --> EVAL_FUNC
    
    EVAL_FUNC --> METRIC_A["val_bpb: 0.9979"]
    EVAL_FUNC --> METRIC_B["val_bpb: 0.9850"]
    EVAL_FUNC --> METRIC_C["val_bpb: 0.9912"]
```

**Evaluation Function Characteristics**

| Property | Value | Rationale |
|----------|-------|-----------|
| Evaluation Tokens | `EVAL_TOKENS` | Fixed sample size (approx 21M tokens) for consistent variance [prepare.py:32]() |
| Metric Output | Bits per byte (val_bpb) | Vocab-size independent [README.md:17]() |
| Modification Policy | **Immutable** | Agent only modifies `train.py` [README.md:63]() |
| Token Mapping | `token_bytes.pt` | Pre-calculated byte counts for all tokens in vocab [prepare.py:144]() |

**Sources**: [README.md:13](), [README.md:17](), [README.md:63](), [prepare.py:32](), [prepare.py:144]()

---

### Vocab-Size Independent Metric

The `val_bpb` (validation bits per byte) metric is the primary success criterion. Unlike perplexity or cross-entropy per token, it is invariant to changes in the vocabulary size or tokenization strategy.

**Why Bits Per Byte?**

Traditional metrics like perplexity depend on vocabulary size:
- **Perplexity**: `exp(cross_entropy_per_token)` — changes when vocab size changes.
- **Cross-entropy per token**: Higher vocab size = more classes = typically higher entropy.
- **Bits per byte**: Measures information content of the actual data bytes, invariant to tokenization [README.md:17]().

**Metric Calculation Flow**

```mermaid
graph TB
    subgraph "Tokenization Variants"
        VOCAB_A["vocab_size=8192<br/>BPE tokenizer"]
        VOCAB_B["vocab_size=4096<br/>Smaller vocab"]
        VOCAB_C["vocab_size=256<br/>Byte-level"]
    end
    
    subgraph "Model Predictions"
        PRED_A["Token probabilities<br/>8192 classes"]
        PRED_B["Token probabilities<br/>4096 classes"]
        PRED_C["Token probabilities<br/>256 classes"]
    end
    
    subgraph "Byte-Level Metric"
        TOKEN_BYTES_LOOKUP["token_bytes lookup<br/>Maps token index → byte length"]
        BPB_CALC["Bits per byte calculation<br/>Total bits / Total bytes"]
    end
    
    VOCAB_A --> PRED_A
    VOCAB_B --> PRED_B
    VOCAB_C --> PRED_C
    
    PRED_A --> TOKEN_BYTES_LOOKUP
    PRED_B --> TOKEN_BYTES_LOOKUP
    PRED_C --> TOKEN_BYTES_LOOKUP
    
    TOKEN_BYTES_LOOKUP --> BPB_CALC
    
    BPB_CALC --> RESULT["val_bpb<br/>Directly comparable"]
```

**Calculation Overview**

The system uses a pre-calculated `token_bytes` tensor [prepare.py:185-195]() which stores the exact number of UTF-8 bytes represented by each token in the vocabulary. During evaluation, the cross-entropy loss (which is in nats) is converted to bits (divided by `log(2)`) and then normalized by the total number of bytes processed, rather than the number of tokens [README.md:17]().

**Sources**: [README.md:17](), [prepare.py:185-195]()

---

## Mutable vs Immutable Components

The fair comparison philosophy relies on a strict boundary between what the agent can modify and what remains fixed.

### Component Modification Matrix

| Component | File | Agent Can Modify? | Rationale |
|-----------|------|-------------------|-----------|
| `GPT` model architecture | `train.py` | ✅ Yes | Core experimental variable [README.md:14]() |
| `MuonAdamW` optimizer | `train.py` | ✅ Yes | Experimental variable [README.md:14]() |
| Training loop | `train.py` | ✅ Yes | Tunable for throughput/efficiency [README.md:14]() |
| Hyperparameters | `train.py` | ✅ Yes | Tunable (LR, weight decay, etc.) [README.md:14]() |
| `DEVICE_BATCH_SIZE` | `train.py` | ✅ Yes | Tunable for memory/throughput [README.md:75]() |
| `TOTAL_BATCH_SIZE` | `train.py` | ✅ Yes | Tunable for optimization [README.md:79]() |
| `TIME_BUDGET` | `prepare.py` | ❌ No | Fair comparison constraint [README.md:13]() |
| `MAX_SEQ_LEN` | `prepare.py` | ❌ No | Data preparation parameter [README.md:13]() |
| `EVAL_TOKENS` | `prepare.py` | ❌ No | Evaluation consistency [README.md:13]() |
| `VOCAB_SIZE` | `prepare.py` | ❌ No | Fixed during data prep [prepare.py:45]() |
| Dataloader logic | `prepare.py` | ❌ No | Consistent data sampling [README.md:13]() |

**Code Entity Mapping**

```mermaid
graph TB
    subgraph "prepare.py (Immutable Infrastructure)"
        TIME_BUDGET_CONST["TIME_BUDGET = 300"]
        MAX_SEQ_CONST["MAX_SEQ_LEN = 2048"]
        EVAL_TOKENS_CONST["EVAL_TOKENS = 40 × 524288"]
        DATALOADER_FUNC["class DataLoader"]
        TOKEN_BYTES_CONST["token_bytes.pt"]
    end
    
    subgraph "train.py (Mutable Agent Workspace)"
        GPT_CLASS["class GPT(nn.Module)"]
        MUON_CLASS["class MuonAdamW"]
        DEPTH_VAR["DEPTH = 8"]
        BATCH_VAR["DEVICE_BATCH_SIZE = 8"]
        TRAIN_LOOP["Training loop logic"]
    end
    
    TIME_BUDGET_CONST --> TRAIN_LOOP
    DATALOADER_FUNC --> TRAIN_LOOP
    
    DEPTH_VAR --> GPT_CLASS
    BATCH_VAR --> TRAIN_LOOP
    GPT_CLASS --> TRAIN_LOOP
    MUON_CLASS --> TRAIN_LOOP
```

**Enforcement Mechanism**

The boundary is enforced by the system design: the agent is typically provided with `train.py` as the only editable file in its context window [README.md:63](). `prepare.py` is treated as a library/utility file that provides the fixed environment [README.md:13]().

**Sources**: [README.md:13-15](), [README.md:63](), [README.md:75](), [README.md:79](), [prepare.py:31-45]()

---

## Platform-Specific Optimization

The fixed time budget means autoresearch optimizes for the specific hardware it runs on, rather than seeking universally optimal architectures.

### Platform Optimization Philosophy

```mermaid
graph TB
    subgraph "Platform A: H100 GPU"
        H100_BUDGET["TIME_BUDGET = 300s"]
        H100_OPT["Agent optimizes for H100<br/>Large models viable<br/>High throughput"]
        H100_RESULT["Best: DEPTH=12, wide model<br/>val_bpb: 0.9750"]
    end
    
    subgraph "Platform B: MacBook M1"
        M1_BUDGET["TIME_BUDGET = 300s"]
        M1_OPT["Agent optimizes for M1<br/>Small models preferred<br/>Lower throughput"]
        M1_RESULT["Best: DEPTH=4, narrow model<br/>val_bpb: 1.0200"]
    end
    
    subgraph "Implication"
        NO_COMPARE["Results NOT comparable<br/>across platforms"]
        YES_COMPARE["Results ARE comparable<br/>within platform"]
    end
    
    H100_BUDGET --> H100_OPT
    H100_OPT --> H100_RESULT
    
    M1_BUDGET --> M1_OPT
    M1_OPT --> M1_RESULT
    
    H100_RESULT --> NO_COMPARE
    M1_RESULT --> NO_COMPARE
    
    H100_RESULT -.Multiple H100 experiments.-> YES_COMPARE
    M1_RESULT -.Multiple M1 experiments.-> YES_COMPARE
```

**Trade-off: Fairness vs Universality**

| Aspect | Fixed Time Budget | Fixed Step Budget |
|--------|-------------------|-------------------|
| **Cross-experiment fairness** | ✅ Perfect (same time) | ❌ Unfair (larger models penalized) |
| **Cross-platform comparison** | ❌ Invalid (different hardware) | ✅ Valid (same computation) |
| **Agent optimization target** | Platform-specific efficiency | Universal architecture |

The fixed time budget design prioritizes **within-platform fairness** over **across-platform comparability** [README.md:64](). It ensures that the system finds the most optimal model for *your* specific compute in the given time [README.md:64]().

**Platform Adaptation Parameters**

For running on smaller platforms, these parameters should be tuned (manually by the human in `prepare.py` or by the agent in `train.py`):

| Parameter | H100 Default | Small Platform Example | Rationale |
|-----------|--------------|------------------------|-----------|
| `MAX_SEQ_LEN` | 2048 | 256-512 | Reduce memory footprint [README.md:75] |
| `VOCAB_SIZE` | 8192 | 256-1024 | Smaller tokenizer for simple data [README.md:74] |
| `EVAL_TOKENS` | 20,971,520 | Lower | Faster validation [README.md:76] |
| `DEPTH` | 8 | 4 | Primary complexity knob [README.md:77] |
| `WINDOW_PATTERN`| "SSSL" | "L" | Avoid inefficient patterns [README.md:78] |

**Sources**: [README.md:64-65](), [README.md:71-80](), [prepare.py:30-45]()

---

## Comparison Validity Guarantees

### Valid Comparisons

Experiments are **directly comparable** when:

1. ✅ Run on the same platform (same GPU, same machine).
2. ✅ Use the same `prepare.py` (same `TIME_BUDGET`, `EVAL_TOKENS`).
3. ✅ Use the same data cache (`~/.cache/autoresearch/` unchanged).

Under these conditions, `val_bpb` is a valid metric for ranking experiments regardless of model size, batch size, or architecture [README.md:64]().

### Invalid Comparisons

Experiments are **NOT comparable** when:

1. ❌ Run on different hardware (H100 vs A100 vs MacBook).
2. ❌ Different `TIME_BUDGET` values (300s vs 600s).
3. ❌ Different `EVAL_TOKENS` (different validation set sizes).
4. ❌ Different datasets or tokenizers.

**Sources**: [README.md:64-65](), [prepare.py:31-32]()

---

# Page: Results and Analysis

# Results and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)
- [program.md](program.md)

</details>



This page documents the results tracking and analysis infrastructure in `autoresearch`. The system maintains two parallel logs of experimental outcomes: `results.tsv` (a complete chronological record of all attempts) and the Git commit history (tracking only successful improvements). Post-experiment analysis is performed using `analysis.ipynb`, which generates visualizations and statistics.

For information about the evaluation metrics that populate these results, see [Metrics and Evaluation](#5). For details on the autonomous research loop that generates these results, see [Agent Operation](#4).

## Overview: Dual Logging Architecture

The autoresearch system maintains comprehensive experiment tracking through two complementary mechanisms:

**Diagram 1: Data Flow from Experiment to Analysis**
```mermaid
graph TB
    subgraph "Experiment Execution [program.md]"
        EXP["uv run train.py"]
        GREP["grep '^val_bpb:' run.log"]
        DECISION{"val_bpb<br/>improved?"}
    end
    
    subgraph "Git Version Control (Frontier Tracking)"
        COMMIT["git commit<br/>train.py"]
        KEEP["Keep commit<br/>status=KEEP"]
        RESET["git reset --hard<br/>status=DISCARD/CRASH"]
    end
    
    subgraph "Complete Experiment Log [results.tsv]"
        TSV["results.tsv<br/>5 columns, tab-separated"]
        APPEND["Append row<br/>ALL outcomes logged"]
    end
    
    subgraph "Analysis Tools [analysis.ipynb]"
        NOTEBOOK["analysis.ipynb"]
        PROGRESS["progress.png<br/>Visualization"]
        STATS["Terminal output<br/>Statistics"]
    end
    
    EXP --> GREP
    GREP --> DECISION
    DECISION -->|"val_bpb < prev_best"| KEEP
    DECISION -->|"val_bpb >= prev_best"| RESET
    DECISION -->|"All cases"| APPEND
    
    COMMIT --> DECISION
    KEEP --> TSV
    RESET --> TSV
    
    TSV --> NOTEBOOK
    NOTEBOOK --> PROGRESS
    NOTEBOOK --> STATS
```

**Dual Logging Philosophy**: Git commits represent the "optimization frontier" (only improvements), while `results.tsv` records the complete experimental history including failures and discarded attempts. This separation enables both efficient branch management (Git stays clean) and comprehensive post-hoc analysis (TSV contains full context).

**Sources**: [program.md:94-106](), [analysis.ipynb:24-33](), [analysis.ipynb:61-69]()

---

## results.tsv Structure

The `results.tsv` file is a tab-separated values file containing exactly five columns with a header row [program.md:68-72](). This file is **not committed to Git** but remains in the working directory for continuous append operations [program.md:102-102]().

### Column Specification

| Column Index | Name | Type | Description | Example Values |
|--------------|------|------|-------------|----------------|
| 1 | `commit` | string | Git commit hash (short, 7 chars) | `a1b2c3d` |
| 2 | `val_bpb` | float | Validation bits per byte | `0.997900`, `0.000000` (crash) |
| 3 | `memory_gb` | float | Peak VRAM in GB (1 decimal) | `44.0`, `0.0` (crash) |
| 4 | `status` | enum | Outcome category | `keep`, `discard`, `crash` |
| 5 | `description` | string | Brief experiment description | `baseline`, `increase LR to 0.04` |

**Sources**: [program.md:70-80](), [analysis.ipynb:24-32]()

### Status Value Semantics

**Diagram 2: Decision Logic and TSV Logging**
```mermaid
graph LR
    RUN["uv run train.py"] --> OUTCOME{"val_bpb < baseline?"}
    
    OUTCOME -->|"Yes"| KEEP["status='keep'<br/>git commit preserved"]
    OUTCOME -->|"No"| DISCARD["status='discard'<br/>git reset --hard"]
    OUTCOME -->|"Exception/OOM"| CRASH["status='crash'<br/>val_bpb=0.0"]
    
    KEEP --> TSV["Append to results.tsv"]
    DISCARD --> TSV
    CRASH --> TSV
```

The `analysis.ipynb` notebook loads the TSV using `pandas.read_csv` with `sep="\t"` [analysis.ipynb:25-25](). It performs the following sanitization steps:
1. **Numeric Conversion**: Coerces `val_bpb` and `memory_gb` to numeric types, handling errors as `NaN` [analysis.ipynb:26-27]().
2. **Status Normalization**: Strips whitespace and converts to uppercase (e.g., `KEEP`, `DISCARD`, `CRASH`) [analysis.ipynb:28-28]().

For more details on the file format, see [results.tsv Structure](#6.1).

---

## Analysis Notebook

The `analysis.ipynb` Jupyter notebook provides post-experiment visualization and statistical analysis of the complete experiment log.

### Primary Visualizations

The notebook generates a comprehensive visualization saved as `progress.png` [analysis.ipynb:141-144]().

**Visualization Components**:
- **Discarded Layer**: Faint gray dots (`#cccccc`) representing unsuccessful attempts [analysis.ipynb:98-101]().
- **Kept Layer**: Prominent green dots (`#2ecc71`) representing improvements that were merged [analysis.ipynb:103-106]().
- **Frontier Line**: A green step line (`#27ae60`) showing the `cummin()` (cumulative minimum) of `val_bpb` over time [analysis.ipynb:108-114]().
- **Annotations**: Each kept experiment is labeled with its description, rotated 30 degrees for readability [analysis.ipynb:116-127]().

For a guide on interpreting these plots, see [Analysis Notebook](#6.2).

### Statistical Outputs

The notebook computes several key performance indicators:
- **Keep Rate**: Calculated as `n_keep / (n_keep + n_discard)` [analysis.ipynb:46-52]().
- **Total Improvement**: Measures the delta between the first row (baseline) and the best `val_bpb` achieved [analysis.ipynb:163-170]().
- **Top Hits**: Ranks experiments by the improvement delta relative to the previous `KEEP` state [analysis.ipynb:196-200]().

For more on these statistics, see [Interpreting Results](#6.3).

---

## Interpreting Results

### Research Signals

- **Keep Rate**: A high keep rate suggests the agent is in a "low-hanging fruit" phase. A very low keep rate may indicate the search space is exhausted or the agent's ideas are too radical [analysis.ipynb:51-52]().
- **Frontier Slope**: Steep drops in the `running_min` step line indicate architectural breakthroughs, while gradual declines suggest hyperparameter tuning [analysis.ipynb:112-114]().
- **Delta Ranking**: By shifting the `val_bpb` column and calculating the difference, the notebook identifies which specific ideas provided the most significant performance gains [analysis.ipynb:197-200]().

For detailed interpretation strategies, see [Interpreting Results](#6.3).

---

## Git History vs. Complete Log

The system maintains a clean separation between version control and experimental history:

1. **Git Commit History**: Acts as the "winning" branch. Every commit in the history is a functional improvement over its parent [program.md:103-106](). This is the source of truth for the current best `train.py`.
2. **results.tsv**: Acts as the "lab notebook." It records the short commit hash [program.md:74-74](), the metric achieved, and the description for **every** attempt, including those that were discarded [program.md:90-106]().

This allows a researcher to use `git log` to see the evolution of the code, while using `analysis.ipynb` to see the total effort (including the many failed attempts) required to reach that state.

For more details on this relationship, see [Git History vs. Complete Log](#6.4).

**Sources**: [program.md:94-106](), [analysis.ipynb:24-32](), [analysis.ipynb:61-67](), [analysis.ipynb:175-179]()

---

# Page: results.tsv Structure

# results.tsv Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)
- [program.md](program.md)

</details>



## Purpose and Scope

The `results.tsv` file is the complete append-only log of all experiments conducted during an autonomous research session. It records every experiment attempt—successful, failed, or crashed—with its validation metric, memory usage, and outcome decision. This file serves as the source of truth for post-experiment analysis and provides a full historical record independent of git branch state.

For information about analyzing this data, see **6.2 Analysis Notebook**. For understanding the metrics logged, see **5.1 Validation Bits Per Byte (val_bpb)**. For the relationship between this log and git commits, see **6.4 Git History vs. Complete Log**.

**Sources:** [program.md:64-103](), [analysis.ipynb:1-26]()

---

## File Format Specification

`results.tsv` is a **tab-separated values** file with exactly 5 columns and a header row. The file uses tab characters (`\t`) as delimiters, not commas, because experiment descriptions often contain natural language commas which would break standard CSV parsing [program.md:66-68]().

**Key Properties:**
- **Format:** Tab-separated values (TSV) [program.md:66-66]()
- **Header row:** Required: `commit	val_bpb	memory_gb	status	description` [program.md:71-72]()
- **Delimiter:** Tab character (`\t`) [program.md:66-66]()
- **Encoding:** UTF-8
- **Git status:** Untracked (intentionally excluded from commits) [program.md:102-102]()
- **Append-only:** New experiments are appended as new rows during the loop [program.md:94-102]()
- **Initialization:** Created with the header row during the initial setup phase [program.md:16-16]()

**Sources:** [program.md:16-102]()

---

## Column Definitions

The TSV contains exactly 5 columns in this order:

| Column | Type | Format | Description |
|--------|------|--------|-------------|
| `commit` | String | 7 characters | Short git commit hash identifying the experiment code state |
| `val_bpb` | Float | 6 decimal places | Validation bits-per-byte metric (e.g., `0.997900`) |
| `memory_gb` | Float | 1 decimal place | Peak VRAM usage in gigabytes (e.g., `44.0`) |
| `status` | Enum | Text | Outcome: `keep`, `discard`, or `crash` |
| `description` | String | Freeform | Human-readable description of the experimental change |

### Column 1: commit
The 7-character short git commit hash. This hash links the logged result to the exact code state in git history [program.md:74-74](). Even if a commit is later discarded (reverted) in the git branch, its hash remains in `results.tsv` for traceability.

### Column 2: val_bpb
The primary optimization metric: validation bits-per-byte. Lower values indicate better compression and model quality [program.md:33-33]().
- **Format:** 6 decimal places (e.g., `0.997900`) [program.md:75-75]()
- **Extraction:** Parsed from `run.log` via `grep "^val_bpb:"` [program.md:61-61]()
- **Crashes:** Logged as `0.000000` to indicate an invalid run [program.md:75-75]()

### Column 3: memory_gb
Peak VRAM usage during training, measured in gigabytes.
- **Format:** 1 decimal place (e.g., `44.0`) [program.md:76-76]()
- **Calculation:** `peak_vram_mb / 1024` [program.md:76-76]()
- **Crashes:** Logged as `0.0` [program.md:76-76]()

### Column 4: status
The decision outcome for the experiment [program.md:77-77]().
- `keep`: The experiment improved `val_bpb` (or was a simplification win); the commit is retained on the branch [program.md:103-103]().
- `discard`: The experiment failed to improve the metric; the branch is reset to the previous state [program.md:104-104]().
- `crash`: The script failed to finish (OOM, syntax error, etc.); the branch is reset [program.md:101-101]().

### Column 5: description
A short text description of the modification [program.md:78-78](). This is generated by the agent to explain its hypothesis (e.g., "increase LR to 0.04") [program.md:85-85]().

**Sources:** [program.md:33-104](), [analysis.ipynb:24-32]()

---

## Experiment Lifecycle and Logging Flow

The following diagram illustrates how the autonomous agent (defined in `program.md`) interacts with the code (`train.py`) and logs results.

### Logging Decision Flow
```mermaid
graph TB
    START["Agent modifies train.py<br/>(Experiment Idea)"]
    COMMIT["git commit -m '...'"]
    RUN["uv run train.py > run.log"]
    
    subgraph "Metric Extraction"
        GREP_BPB["grep '^val_bpb:' run.log"]
        GREP_MEM["grep '^peak_vram_mb:' run.log"]
    end

    RUN --> GREP_BPB
    RUN --> GREP_MEM
    
    CHECK_CRASH{Is grep output empty?}
    GREP_BPB --> CHECK_CRASH
    
    CHECK_CRASH -->|Yes| LOG_CRASH["results.tsv: [hash] | 0.0 | 0.0 | crash | [desc]"]
    CHECK_CRASH -->|No| EVALUATE{"val_bpb < previous_best?"}
    
    EVALUATE -->|Yes| LOG_KEEP["results.tsv: [hash] | val | mem | keep | [desc]"]
    EVALUATE -->|No| LOG_DISCARD["results.tsv: [hash] | val | mem | discard | [desc]"]
    
    LOG_KEEP --> ADVANCE["Keep commit<br/>(Branch moves forward)"]
    LOG_DISCARD --> RESET["git reset --hard HEAD~1<br/>(Revert changes)"]
    LOG_CRASH --> RESET
    
    ADVANCE --> LOOP["LOOP FOREVER"]
    RESET --> LOOP
    
    style LOG_KEEP fill:#ffffff,stroke:#000000,stroke-width:2px
    style LOG_DISCARD fill:#ffffff,stroke:#000000,stroke-dasharray: 5 5
    style LOG_CRASH fill:#ffffff,stroke:#000000,stroke-width:4px
```
**Diagram: Logging decision flow from experiment completion to results.tsv entry.**

**Sources:** [program.md:94-112]()

---

## Data Extraction and Parsing

The agent uses standard shell tools to extract data from the `run.log` generated by `train.py`.

### Training Output Summary
The `train.py` script is designed to print a structured block at the end of a 5-minute run [program.md:43-56]():
```text
---
val_bpb:          0.997900
training_seconds: 300.1
peak_vram_mb:     45060.2
...
```

### Extraction Logic
The agent executes the following to populate the TSV [program.md:61-61, 100-100]():
```bash
# Extract BPB
grep "^val_bpb:" run.log
# Extract VRAM
grep "^peak_vram_mb:" run.log
```

### Pandas Loading in analysis.ipynb
The analysis notebook parses this TSV using `pd.read_csv` with specific handling for numeric conversion to manage "crash" entries [analysis.ipynb:20-29]():
```python
df = pd.read_csv("results.tsv", sep="\t")
df["val_bpb"] = pd.to_numeric(df["val_bpb"], errors="coerce")
df["memory_gb"] = pd.to_numeric(df["memory_gb"], errors="coerce")
df["status"] = df["status"].str.strip().str.upper()
```

**Sources:** [program.md:43-100](), [analysis.ipynb:20-29]()

---

## Relationship to Git History

There is a fundamental divergence between the Git log and `results.tsv`. Git represents the **Optimization Frontier**, while `results.tsv` represents the **Search Trajectory**.

### Code Entity Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        TRAIN_PY["train.py<br/>(The Mutable Core)"]
        RESULTS_TSV["results.tsv<br/>(The Experiment Log)"]
        GIT_HEAD["Git HEAD<br/>(Current Best State)"]
    end

    subgraph "Natural Language Space"
        IDEA["Research Hypothesis<br/>(from program.md)"]
        DECISION["Keep/Discard Decision"]
        FRONTIER["Optimization Frontier"]
    end

    IDEA -->|Agent edits| TRAIN_PY
    TRAIN_PY -->|Execution| RESULTS_TSV
    RESULTS_TSV -->|Improved?| DECISION
    DECISION -->|'keep'| GIT_HEAD
    GIT_HEAD -->|Defines| FRONTIER
```
**Diagram: Mapping of Research Hypotheses to Code Entities and Version Control.**

### Comparison Table
| Feature | Git History | `results.tsv` |
| :--- | :--- | :--- |
| **Persistence** | Permanent (Committed) | Local (Untracked) |
| **Contents** | Only `keep` commits | `keep`, `discard`, and `crash` |
| **Structure** | Tree/Lineage | Linear Append-only Log |
| **Metric Data** | In commit messages (optional) | Structured Columns (Mandatory) |

**Sources:** [program.md:94-106](), [analysis.ipynb:61-78]()

---

## Special Cases

### The Baseline Entry
The very first row of `results.tsv` must be the baseline. This is established by running the unmodified `train.py` [program.md:39-39]().
- **Status:** `keep` [program.md:84-84]()
- **Description:** `baseline` [program.md:84-84]()

### Crash Handling
If `grep` returns nothing, the run is considered a crash. The agent is instructed to log `0.000000` for `val_bpb` and `0.0` for `memory_gb` [program.md:75-76](). It then reads the last 50 lines of `run.log` to attempt a fix or move on [program.md:101-101]().

### Simplification Wins
If an experiment results in a `val_bpb` that is equal to or slightly worse than the baseline but significantly simplifies the code, the agent may mark it as `keep` based on the **Simplicity Criterion** [program.md:37-37]().

**Sources:** [program.md:37-101]()

---

# Page: Analysis Notebook

# Analysis Notebook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)
- [progress.png](progress.png)

</details>



The `analysis.ipynb` notebook provides post-experiment analysis and visualization of autonomous research results. It processes the `results.tsv` file to generate summary statistics, visualizations, and rankings that enable human researchers to quickly review overnight experiment progress and identify successful optimization strategies.

For information about the `results.tsv` file format, see [6.1 Results.tsv Structure](). For guidance on interpreting experiment outcomes, see [6.3 Interpreting Results]().

---

## Overview

The analysis notebook serves as the primary interface for human review of agent-driven experiments. After the autonomous agent executes multiple experiments overnight, a human researcher can run this notebook to:

1.  **Load experiment data** from `results.tsv` [[analysis.ipynb:24-32]]()
2.  **Calculate summary statistics** (total experiments, keep rate, improvement magnitude) [[analysis.ipynb:42-52]]()
3.  **Visualize progress** with a time-series plot showing `val_bpb` evolution [[analysis.ipynb:87-142]]()
4.  **Generate rankings** of experiments by improvement delta [[analysis.ipynb:198-218]]()
5.  **Export visualizations** to `progress.png` for easy sharing [[analysis.ipynb:141]]()

The notebook is read-only with respect to experimental state—it does not modify `results.tsv`, Git branches, or `train.py`. Its sole purpose is analysis and reporting.

Sources: [analysis.ipynb:1-253]()

---

## Notebook Structure

The notebook consists of executable cells organized into functional sections:

**Data Flow Diagram**
```mermaid
graph TD
    subgraph "Data_Loading"
        Cell1["Cell 1<br/>Load results.tsv<br/>Parse columns<br/>Type conversion"]
    end
    
    subgraph "Status_Summary"
        Cell2["Cell 2<br/>Count KEEP/DISCARD/CRASH<br/>Calculate keep rate"]
        Cell3["Cell 3<br/>List all KEPT experiments<br/>Show bpb + description"]
    end
    
    subgraph "Visualization"
        Cell4["Cell 4<br/>Plot val_bpb over time<br/>Running minimum<br/>Annotate KEEP points<br/>Save progress.png"]
    end
    
    subgraph "Statistical_Analysis"
        Cell5["Cell 5<br/>Baseline vs best<br/>Total improvement %<br/>Cumulative effort"]
        Cell6["Cell 6<br/>Top Hits ranking<br/>Sort by delta<br/>Identify best changes"]
    end
    
    TSV["results.tsv"]
    PNG["progress.png"]
    
    TSV --> Cell1
    Cell1 --> Cell2
    Cell2 --> Cell3
    Cell3 --> Cell4
    Cell4 --> PNG
    Cell4 --> Cell5
    Cell5 --> Cell6
```

Sources: [analysis.ipynb:1-253]()

---

## Data Loading and Preprocessing

The first cell loads `results.tsv` and performs essential data cleaning using `pandas` [[analysis.ipynb:20-28]]():

**Preprocessing Pipeline**
```mermaid
graph LR
    subgraph "Input_Filesystem"
        TSV["results.tsv<br/>Tab-separated<br/>5 columns"]
    end
    
    subgraph "Pandas_Processing"
        Read["pd.read_csv()<br/>sep='\\t'"]
        NumConvert["pd.to_numeric()<br/>val_bpb, memory_gb<br/>errors='coerce'"]
        StrNorm["str.strip().str.upper()<br/>status column"]
    end
    
    subgraph "Data_Entities"
        DF["DataFrame (df)<br/>commit: str<br/>val_bpb: float64<br/>memory_gb: float64<br/>status: str<br/>description: str"]
    end
    
    TSV --> Read
    Read --> NumConvert
    NumConvert --> StrNorm
    StrNorm --> DF
```

Key preprocessing steps:
*   **Numeric Conversion**: `val_bpb` and `memory_gb` are converted to floats [[analysis.ipynb:26-27]](). The `errors="coerce"` flag ensures that malformed entries (common in `CRASH` status rows) are turned into `NaN` rather than breaking the notebook.
*   **Status Normalization**: The `status` column is stripped of whitespace and converted to uppercase to ensure consistent filtering for `KEEP`, `DISCARD`, and `CRASH` labels [[analysis.ipynb:28]]().

Sources: [analysis.ipynb:14-33]()

---

## Status Summary Statistics

The second cell computes the distribution of experiment outcomes [[analysis.ipynb:42-52]]():

*   **Experiment Outcomes**: Uses `df["status"].value_counts()` to tally outcomes [[analysis.ipynb:42-44]]().
*   **Keep Rate Calculation**: Defined as `n_keep / (n_keep + n_discard)` [[analysis.ipynb:49-51]](). This metric excludes `CRASH` outcomes from the denominator to measure the agent's "success rate" on valid experiments.

The third cell provides a detailed listing of all `KEEP` experiments, printing the experiment index, `val_bpb`, memory usage, and the agent's description [[analysis.ipynb:61-68]]().

Sources: [analysis.ipynb:36-52](), [analysis.ipynb:55-69]()

---

## Progress Visualization

The fourth cell generates `progress.png`, the primary visual artifact of the research process [[analysis.ipynb:87-143]]().

**Visualization Implementation Logic**
```mermaid
graph TB
    subgraph "Data_Filtering"
        FilterCrash["Filter status != 'CRASH'"]
        Baseline["baseline_bpb = valid.loc[0, 'val_bpb']"]
        FilterRange["Filter val_bpb <= baseline + 0.0005"]
    end
    
    subgraph "Matplotlib_Entities"
        ScatterDisc["ax.scatter (Discarded)<br/>Color: #cccccc<br/>Size: 12"]
        ScatterKeep["ax.scatter (Kept)<br/>Color: #2ecc71<br/>Size: 50"]
        StepLine["ax.step (Running Best)<br/>kept_bpb.cummin()"]
        Annotate["ax.annotate<br/>Description labels"]
    end
    
    FilterCrash --> Baseline
    Baseline --> FilterRange
    FilterRange --> ScatterDisc
    FilterRange --> ScatterKeep
    ScatterKeep --> StepLine
    StepLine --> Annotate
```

### Visualization Design
*   **Discarded Points**: Rendered as faint background dots (`#cccccc`) to show the breadth of exploration without cluttering the view [[analysis.ipynb:100-101]]().
*   **Kept Points**: Rendered as prominent green dots (`#2ecc71`) with black edges [[analysis.ipynb:104-106]]().
*   **Running Best**: A step line using `cummin()` (cumulative minimum) of kept results [[analysis.ipynb:112-114]](). This represents the "optimization frontier."
*   **Annotations**: Each kept point is labeled with its description (truncated to 45 characters) rotated at 30 degrees [[analysis.ipynb:116-126]]().
*   **Dynamic Scaling**: The Y-axis limits are automatically set based on the `baseline_bpb` and the current `best` result with a 15% margin [[analysis.ipynb:137-138]]().

Sources: [analysis.ipynb:81-145]()

---

## Statistical Analysis and Rankings

The final sections of the notebook compute aggregate performance metrics and rank the impact of individual changes.

### Summary Statistics
The notebook calculates the following [[analysis.ipynb:162-171]]():
*   **Baseline val_bpb**: Taken from the first row of the log [[analysis.ipynb:164]]().
*   **Best val_bpb**: The minimum value found among kept experiments [[analysis.ipynb:165]]().
*   **Total Improvement**: Calculated as `baseline_bpb - best_bpb` and expressed as a percentage of the baseline [[analysis.ipynb:170]]().

### Top Hits Ranking
The notebook identifies which specific modifications yielded the largest gains by calculating a "delta" for each kept experiment [[analysis.ipynb:198-201]]():

$$ \text{delta}_n = \text{val\_bpb}_{n-1} - \text{val\_bpb}_n $$

Where $n$ and $n-1$ are consecutive experiments in the `KEEP` sequence. The results are sorted by delta to highlight the most effective architectural or hyperparameter changes [[analysis.ipynb:206-218]]().

Sources: [analysis.ipynb:155-180](), [analysis.ipynb:190-221]()

---

## Integration with System Entities

The analysis notebook acts as the observer for the `Research Loop` executed by the agent.

**System Entity Relationship**
```mermaid
graph LR
    subgraph "Code_Space"
        Agent["Agent Loop"]
        TSV["results.tsv"]
        Log["run.log"]
    end
    
    subgraph "Analysis_Space"
        Notebook["analysis.ipynb"]
        PNG["progress.png"]
    end
    
    Agent -- "Appends" --> TSV
    Agent -- "Writes" --> Log
    TSV -- "Source for" --> Notebook
    Notebook -- "Generates" --> PNG
```

| Entity | Role in Analysis |
| :--- | :--- |
| `results.tsv` | The primary data source; contains the history of all `KEEP`, `DISCARD`, and `CRASH` events [[analysis.ipynb:25]](). |
| `val_bpb` | The target metric for all plots and delta calculations [[analysis.ipynb:26]](). |
| `description` | Textual metadata provided by the agent, used for plot annotations and ranking tables [[analysis.ipynb:118]](). |
| `progress.png` | The final exported visualization summarizing the research session [[analysis.ipynb:141]](). |

Sources: [analysis.ipynb:1-253]()

---

# Page: Interpreting Results

# Interpreting Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)

</details>



This page provides a technical guide to interpreting the experimental data generated by the autonomous research loop. It focuses on the logic within `analysis.ipynb` for processing `results.tsv`, calculating metrics like keep rates and deltas, and visualizing the optimization frontier.

---

## Understanding Status Values

Each experiment entry in `results.tsv` is categorized by a status that dictates how the system handles the code modification and how the analysis notebook processes the data point. The file is loaded as a tab-separated values (TSV) file with five columns: `commit`, `val_bpb`, `memory_gb`, `status`, and `description`.

| Status | Code Entity Meaning | `val_bpb` Value | `memory_gb` | Git Lifecycle |
|:---|:---|:---|:---|:---|
| `KEEP` | Improvement found | `< current_best` | Peak VRAM | Commit preserved on branch |
| `DISCARD` | No improvement | `≥ current_best` | Peak VRAM | `git reset --hard` to previous |
| `CRASH` | Runtime failure | `NaN` or `0.0` | `NaN` or `0.0` | `git reset --hard` to previous |

The decision logic in the research loop is binary: a modification is only "Kept" if it strictly improves the validation metric. This creates a strictly monotonic "frontier" of improvements.

**Sources**: [analysis.ipynb:24-32](), [analysis.ipynb:42-48]()

---

## Keep Rate and Efficiency

The **keep rate** is the primary metric for measuring the efficiency of the research program defined in `program.md`. It represents the ratio of successful improvements to total valid attempts.

### Calculation Logic
The `analysis.ipynb` notebook calculates this by filtering out `CRASH` statuses to focus on research quality rather than implementation stability.

```python
n_keep = counts.get("KEEP", 0)
n_discard = counts.get("DISCARD", 0)
n_decided = n_keep + n_discard
if n_decided > 0:
    print(f"Keep rate: {n_keep}/{n_decided} = {n_keep / n_decided:.1%}")
```

**Sources**: [analysis.ipynb:42-52]()

### Keep Rate Interpretation Matrix

| Rate | Technical Implication | System State |
|:---|:---|:---|
| **> 25%** | Low-hanging fruit | The model is far from optimal; simple changes (LR, width) are still yielding wins. |
| **10-25%** | Steady progress | The agent is successfully navigating the trade-off space. Typical for mature `program.md`. |
| **< 10%** | Diminishing returns | The architecture is stabilizing. Agent may need more "creative" instructions to break plateaus. |

---

## The Optimization Frontier

The system tracks progress through a "Running Minimum" or "Frontier." Because the agent always branches from the last `KEEP` commit, the sequence of successful experiments forms a cumulative chain of improvements.

### Visualizing the Frontier
The `analysis.ipynb` generates a step-plot (`progress.png`) that maps the `val_bpb` over the experiment index. It filters out crashes and focuses on points at or below the baseline.

**Frontier Mapping Logic**
```mermaid
graph TD
    subgraph "Data Space (results.tsv)"
        R0["Exp 0: Baseline (KEEP)"]
        R1["Exp 1: DISCARD"]
        R2["Exp 2: KEEP"]
        R3["Exp 3: CRASH"]
    end

    subgraph "Code Space (analysis.ipynb)"
        DF["pd.read_csv('results.tsv')"]
        FILT["valid = df[df['status'] != 'CRASH']"]
        CUM["running_min = kept_bpb.cummin()"]
        PLOT["ax.step(kept_idx, running_min, where='post')"]
    end

    R0 & R1 & R2 & R3 --> DF
    DF --> FILT
    FILT --> CUM
    CUM --> PLOT
```

**Sources**: [analysis.ipynb:25-28](), [analysis.ipynb:89-114]()

The `ax.step` function with `where="post"` is used to show that a specific `val_bpb` remains the "best known" until a subsequent `KEEP` experiment surpasses it. Discarded experiments are plotted as faint background dots to show the search density.

**Sources**: [analysis.ipynb:98-114]()

---

## Delta Calculations and Top Hits

To identify which specific ideas were most impactful, the analysis notebook computes a **Delta** for every `KEEP` experiment.

### Cumulative Delta Logic
Since each `KEEP` builds on the one before it, the improvement of experiment $N$ is measured against the result of experiment $N-1$ in the filtered "Kept" list.

```python
kept = df[df["status"] == "KEEP"].copy()
kept["prev_bpb"] = kept["val_bpb"].shift(1)
kept["delta"] = kept["prev_bpb"] - kept["val_bpb"]
```

**Sources**: [analysis.ipynb:198-200]()

### Top Hits Ranking
The "Top Hits" section highlights the most significant architectural or hyperparameter breakthroughs by calculating the improvement relative to the previous state.

**Delta Distribution Flow**
```mermaid
graph LR
    subgraph "Metric Calculation"
        S1["val_bpb_0 (Baseline)"]
        S2["val_bpb_5 (Kept)"]
        S3["val_bpb_12 (Kept)"]
        
        D1["Delta 1: S1 - S2"]
        D2["Delta 2: S2 - S3"]
    end

    subgraph "Ranking (analysis.ipynb)"
        HITS["hits = kept.dropna(subset=['delta'])"]
        SORT["hits.sort_values('delta', ascending=False)"]
        PRINT["Print Top Kept Experiments"]
    end

    D1 & D2 --> HITS
    HITS --> SORT
    SORT --> PRINT
```

**Sources**: [analysis.ipynb:198-205]()

---

## Baseline vs. Best Comparison

The first row of `results.tsv` (index 0) is always the baseline—the result of running the initial `train.py` before any modifications. The notebook uses this to calculate the **Total Improvement**.

### Key Statistics Summary
The notebook outputs a summary block providing a high-level view of the autonomous run's success:

*   **Baseline val_bpb**: `df.iloc[0]["val_bpb"]`
*   **Best val_bpb**: `kept["val_bpb"].min()`
*   **Total Improvement**: `baseline_bpb - best_bpb`
*   **Percentage Gain**: `(Total Improvement / Baseline) * 100`

**Sources**: [analysis.ipynb:163-170]()

---

## Interpreting Memory Usage

While `val_bpb` is the primary optimization target, `memory_gb` serves as a critical constraint. The agent is instructed to keep peak VRAM within the limits of the hardware.

*   **OOM Crashes**: If `memory_gb` is recorded as 0.0 or `NaN` and the status is `CRASH`, the experiment likely hit an Out-Of-Memory error during execution.
*   **Memory Efficiency**: The notebook displays memory usage for all kept experiments. If a `KEEP` experiment reduces `val_bpb` while also reducing `memory_gb`, it is considered a high-quality architectural improvement (e.g., more efficient attention patterns).

**Sources**: [analysis.ipynb:27-28](), [analysis.ipynb:62-67]()

---

# Page: Git History vs. Complete Log

# Git History vs. Complete Log

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [program.md](program.md)

</details>



**Purpose**: This page explains the dual tracking system used in `autoresearch`: the Git branch contains only the "frontier" of successful improvements, while `results.tsv` contains a complete log of every experiment, including discards and crashes. Understanding this separation is critical for interpreting research progress and reviewing code changes.

---

## Overview: Two Complementary Systems

Autoresearch maintains two parallel records of experimental work to balance code cleanliness with research transparency.

| System | Contents | Purpose | Implementation |
|--------|----------|---------|----------------|
| **Git Branch** (`autoresearch/<tag>`) | Only `keep` commits | Clean code history of improvements | Managed via `git reset` [program.md:104]() |
| **results.tsv** | All experiments (`keep`, `discard`, `crash`) | Complete research log | Appended after every run [program.md:66]() |

This separation serves a critical purpose: **Git history is optimized for code clarity, while `results.tsv` is optimized for research insight**. The Git branch shows a linear sequence of successful changes, making it easy to review what actually improved the model. The TSV file preserves the complete experimental record, which is essential for understanding the research process and avoiding re-trying failed ideas.

**Sources**: [program.md:90-109](), [.gitignore:23]()

---

## Git Branch: The Optimization Frontier

### Commit Structure and Decision Logic

The Git branch (e.g., `autoresearch/mar5`) represents the current "best" version of the code. It follows a strict "advance or revert" logic based on the `val_bpb` metric [program.md:103-104]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Train["train.py modification"]
        Commit["git commit"]
        Run["uv run train.py"]
        Log["run.log"]
        Decision{"val_bpb < baseline?"}
        Keep["Branch Advances"]
        Reset["git reset --hard HEAD~1"]
    end

    Train --> Commit
    Commit --> Run
    Run --> Log
    Log --> Decision
    Decision -- "Yes" --> Keep
    Decision -- "No/Crash" --> Reset
```
**Diagram: The Git Branch Decision Loop**

The agent performs this logic as part of the `LOOP FOREVER` sequence [program.md:94-106]():
- If `val_bpb` improved (lower value), the commit is kept, and the branch "advances" [program.md:103]().
- If `val_bpb` is equal or worse, the agent performs a `git reset` back to the last known good state [program.md:104]().

**Sources**: [program.md:94-108]()

### What Git History Preserves

The Git branch maintains only the commits with `status=keep`. Each commit in the history represents:
- **Functional Improvements**: The exact modifications to `train.py` that produced a lower `val_bpb` [program.md:103]().
- **Monotonic Progress**: Each subsequent commit is guaranteed to be better than or equal to its parent in terms of the primary metric [program.md:106]().
- **Reviewable Diffs**: Changes are isolated, allowing humans to use `git show` or `git diff` to see exactly what the agent changed (e.g., hyperparameter tweaks or architectural shifts).

**Sources**: [program.md:103-106]()

---

## results.tsv: The Complete Research Log

### TSV File Structure

The `results.tsv` file is the "lab notebook." It is explicitly excluded from Git tracking in [.gitignore:23]() to allow it to persist across `git reset` operations. It uses a tab-separated format to prevent commas in descriptions from breaking the parser [program.md:66]().

**Column Definitions** [program.md:70-78]():

| Column | Type | Description |
|--------|------|-------------|
| `commit` | string | Short 7-char git commit hash |
| `val_bpb` | float | Validation bits per byte (0.000000 for crashes) |
| `memory_gb` | float | Peak VRAM in GB (rounded to .1f) |
| `status` | string | `keep`, `discard`, or `crash` |
| `description` | string | Short text description of the experiment |

**Sources**: [program.md:70-88](), [.gitignore:23]()

### Status Assignment Logic

The `status` column categorizes the outcome of the experiment loop described in [program.md:94-110]():

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Agent Idea"]
        B["Execution"]
        C["Evaluation"]
    end

    subgraph "Code Entity Space"
        T["train.py"]
        RL["run.log"]
        TSV["results.tsv"]
        
        T -- "Modify" --> RL
        RL -- "grep val_bpb" --> TSV
    end

    A --> T
    B --> RL
    C -- "Success & Improved" --> S1["status: keep"]
    C -- "Success & Worse" --> S2["status: discard"]
    C -- "Exception/OOM" --> S3["status: crash"]
    
    S1 & S2 & S3 --> TSV
```
**Diagram: Mapping Research Outcomes to results.tsv**

- **`keep`**: Experiment improved the metric; commit stays in Git [program.md:103]().
- **`discard`**: Experiment ran but didn't improve; Git state is reset [program.md:104]().
- **`crash`**: Script failed (OOM, syntax error, etc.); logged as 0.0 metrics [program.md:110]().

**Sources**: [program.md:74-88](), [program.md:100-104]()

---

## Information Distribution

The two systems capture different aspects of the research process:

| Information Type | Found in Git History? | Found in results.tsv? |
|------------------|-----------------------|-----------------------|
| Successful Code Diffs | ✅ Yes | ❌ No (Hash only) |
| Failed Ideas/Descriptions | ❌ No (Reset) | ✅ Yes |
| Peak VRAM Usage | ❌ No | ✅ Yes |
| Precise `val_bpb` | ❌ No (unless in msg) | ✅ Yes |
| Temporal Order of All Tries | ❌ No | ✅ Yes |

### Synchronization

Because `results.tsv` is not tracked by Git, it acts as a persistent memory for the agent. Even when the agent executes `git reset back to where you started` [program.md:104](), the record of that failed attempt remains in the TSV. This prevents the agent from entering infinite loops of re-trying the same failed idea, as it can "look at the git state" and its own log [program.md:96, 102]().

**Sources**: [program.md:94-106](), [.gitignore:23]()

---

## Using Both Systems for Analysis

The analysis workflow (typically handled via `analysis.ipynb`) leverages this dual-system approach to provide a comprehensive view of the research run.

1. **Progress Visualization**: By loading `results.tsv`, tools can plot `val_bpb` over time, marking `keep` points as a "frontier" line while showing `discard` points as noise around it [program.md:114]().
2. **Efficiency Metrics**: By comparing the number of `keep` vs. `discard` rows in `results.tsv`, the system calculates the "Keep Rate" (agent's research efficiency).
3. **Delta Analysis**: It calculates the improvement magnitude between successive `keep` commits to identify which ideas were most impactful.

**Sources**: [program.md:114](), [program.md:66-88]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The autoresearch development environment is designed for reproducibility and simplicity. It uses `uv` for dependency management, enforces Python 3.10+, and maintains a clear separation between tracked source code and generated artifacts. The environment ensures that all experiments run in identical conditions, making results comparable across machines and over time.

This page provides an overview of the development setup. For detailed dependency information, see [Python and Dependencies](#7.1). For file organization and version control patterns, see [Version Control and Artifacts](#7.2).

## Core Environment Components

The development environment consists of three key components that work together to ensure reproducible experiments:

**Component Overview**

```mermaid
graph TB
    subgraph "Source Control"
        Git["Git Repository<br/>(autoresearch/)"]
        Tracked["Tracked Files<br/>train.py, prepare.py<br/>pyproject.toml, program.md"]
        Ignored["Generated Files<br/>__pycache__/, .venv/<br/>results.tsv, dev/"]
    end
    
    subgraph "Package Management"
        PyProject["pyproject.toml"]
        UV["uv package manager"]
        Venv[".venv/<br/>Virtual Environment"]
        Deps["Dependencies<br/>torch, numpy, rustbpe..."]
    end
    
    subgraph "Runtime Artifacts"
        Cache["~/.cache/autoresearch/"]
        DataShards["data/<br/>6543 parquet shards"]
        Tokenizer["tokenizer/<br/>tokenizer.pkl, token_bytes.pt"]
    end
    
    Git --> Tracked
    Git --> Ignored
    PyProject --> UV
    UV --> Venv
    UV --> Deps
    Venv --> Deps
    
    Tracked -.->|"Defines"| PyProject
    UV -.->|"Reads"| PyProject
    
    Venv -.->|"Accesses"| Cache
    Cache --> DataShards
    Cache --> Tokenizer
```

**Sources**: [pyproject.toml:1-28](), [.gitignore:1-24]()

### Python Version and uv

The system requires **Python 3.10 or higher** ([pyproject.toml:6](), [uv.lock:3]()) and uses **`uv`** as the package manager. `uv` provides:
- Fast dependency resolution via `uv.lock` ([uv.lock:1-19]())
- Isolated virtual environments in `.venv/` ([.gitignore:10]())
- Custom PyPI index support for PyTorch CUDA 12.8 ([pyproject.toml:19-27]())
- Automatic environment activation via `uv run`

**Sources**: [pyproject.toml:6](), [uv.lock:3](), [.gitignore:10](), [pyproject.toml:19-27]()

## Dependency Management

The system maintains a minimal dependency set defined in [pyproject.toml:7-17](). Key dependency categories:

| Category | Packages | Used By |
|----------|----------|---------|
| **Computation** | `torch==2.9.1`, `numpy>=2.2.6`, `kernels>=0.11.7` | `train.py` training loop |
| **Data** | `pyarrow>=21.0.0`, `pandas>=2.3.3`, `requests>=2.32.0` | `prepare.py` data pipeline |
| **Tokenization** | `rustbpe>=0.1.0`, `tiktoken>=0.11.0` | `prepare.py` tokenizer training |
| **Analysis** | `matplotlib>=3.10.8` | `analysis.ipynb` visualization |

The critical dependency is **PyTorch 2.9.1 with CUDA 12.8**, installed via a custom index defined in [pyproject.toml:19-27](). This ensures GPU acceleration is available rather than CPU-only PyTorch. The `uv.lock` file ensures exact versions (e.g., `torch==2.9.1`) are pinned across all development environments ([uv.lock:72]()).

For complete dependency details, see [Python and Dependencies](#7.1).

**Sources**: [pyproject.toml:7-17](), [pyproject.toml:19-27](), [uv.lock:72]()

## File Organization

The system maintains three categories of files with distinct lifecycles:

**File Categories and Locations**

```mermaid
graph TB
    subgraph "Git Repository (autoresearch/)"
        TrackedFiles["Tracked Files"]
        TrainPy["train.py"]
        PreparePy["prepare.py"]
        PyProject["pyproject.toml"]
        ProgramMd["program.md"]
        
        GeneratedFiles["Generated (Ignored)"]
        Pycache["__pycache__/"]
        Venv[".venv/"]
        Dev["dev/"]
        ResultsTsv["results.tsv"]
        ClaudeMd["CLAUDE.md / AGENTS.md"]
    end
    
    subgraph "User Home (~/.cache/autoresearch/)"
        CacheDir["Cache Directory"]
        DataDir["data/<br/>6543 parquet shards"]
        TokenizerDir["tokenizer/<br/>tokenizer.pkl<br/>token_bytes.pt"]
    end
    
    TrackedFiles --> TrainPy
    TrackedFiles --> PreparePy
    TrackedFiles --> PyProject
    TrackedFiles --> ProgramMd
    
    GeneratedFiles --> Pycache
    GeneratedFiles --> Venv
    GeneratedFiles --> Dev
    GeneratedFiles --> ResultsTsv
    GeneratedFiles --> ClaudeMd
    
    CacheDir --> DataDir
    CacheDir --> TokenizerDir
    
    PreparePy -.->|"Creates once"| DataDir
    PreparePy -.->|"Creates once"| TokenizerDir
    TrainPy -.->|"Reads"| DataDir
    TrainPy -.->|"Reads"| TokenizerDir
```

**Sources**: [.gitignore:1-24]()

### Tracked vs. Generated Files

| Category | Files | Lifecycle |
|----------|-------|-----------|
| **Tracked** | `train.py`, `prepare.py`, `pyproject.toml`, `program.md` | Modified by human/agent, committed to Git |
| **Generated** | `__pycache__/`, `.venv/`, `dev/`, `results.tsv`, `CLAUDE.md` | Created during execution, ignored by Git ([.gitignore:1-24]()) |
| **Cached** | `~/.cache/autoresearch/data/`, `~/.cache/autoresearch/tokenizer/` | Created once by `prepare.py`, persists across branches |

The `.gitignore` patterns ([.gitignore:1-24]()) ensure that only source code and configuration are tracked, while build artifacts, agent session files like `CLAUDE.md` ([.gitignore:16]()), and experiment outputs like `results.tsv` ([.gitignore:23]()) are ignored. This prevents repository bloat and ensures clean Git history showing only intentional code changes.

For detailed version control patterns, see [Version Control and Artifacts](#7.2).

**Sources**: [.gitignore:1-24]()

## Setup Workflow

The complete environment setup follows a one-time initialization process, after which experiments can be run repeatedly:

**Initial Setup Sequence**

```mermaid
sequenceDiagram
    participant User
    participant uv
    participant Venv as ".venv/"
    participant prepare as "prepare.py"
    participant Cache as "~/.cache/autoresearch/"
    
    User->>uv: uv sync
    uv->>Venv: Create virtual environment
    uv->>Venv: Install dependencies from pyproject.toml
    Note over uv,Venv: torch, numpy, rustbpe, etc.
    
    User->>uv: uv run prepare.py
    uv->>Venv: Activate environment
    uv->>prepare: Execute
    prepare->>Cache: Download 6543 parquet shards
    prepare->>Cache: Train BPE tokenizer (vocab_size=8192)
    prepare->>Cache: Save tokenizer.pkl, token_bytes.pt
    prepare-->>User: Setup complete
    
    Note over User,Cache: Setup complete - ready for experiments
```

**Sources**: [pyproject.toml:1-28]()

**Commands**

| Command | Purpose | Frequency |
|---------|---------|-----------|
| `uv sync` | Install dependencies into `.venv/` | Once per clone (or after updating `pyproject.toml`) |
| `uv run prepare.py` | Download data, train tokenizer | Once per machine (or to reset cache) |
| `uv run train.py` | Execute training experiment | Each experiment (hundreds of times) |

After initial setup, the `.venv/` and `~/.cache/autoresearch/` directories persist. All subsequent experiments reuse these artifacts, ensuring consistent evaluation conditions. All commands automatically activate the virtual environment, so manual activation is not required.

**Sources**: [pyproject.toml:1-28]()

---

# Page: Python and Dependencies

# Python and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the Python environment requirements and dependency management for `autoresearch`. It details the Python 3.10+ constraint, the structure of `pyproject.toml`, dependency categories, and how the `uv` package manager handles deterministic resolution and locking, including the specialized PyTorch CUDA 12.8 requirement.

---

## Python Version Requirement

Autoresearch requires **Python 3.10 or higher**. This constraint is enforced through both project metadata and local environment pinning.

**pyproject.toml specification:**
The project metadata explicitly defines the supported Python range to ensure compatibility with modern features like structural pattern matching and improved type hinting [pyproject.toml:6]().

**Local development version pin:**
The [.python-version:1]() file pins the local development environment to Python 3.10. This file is utilized by tools like `uv` or `pyenv` to automatically select the correct interpreter.

The 3.10+ requirement is necessitated by:
- Modern PyTorch 2.9.1 compatibility [pyproject.toml:16]().
- Advanced typing features (e.g., union types with `|`).
- High-performance data processing libraries like `numpy` 2.2+ and `pandas` 2.3+ [pyproject.toml:10-11]().

Sources: [pyproject.toml:6](), [.python-version:1](), [uv.lock:3](), [pyproject.toml:10-11]()

---

## Project Configuration Structure

The [pyproject.toml]() file follows the PEP 518/621 standard. It defines the research environment as a fixed infrastructure that the autonomous agent cannot modify.

### Dependency Flow and Resolution

The following diagram illustrates how `pyproject.toml` directs `uv` to resolve dependencies from standard and specialized indexes.

**Diagram: Dependency Resolution Flow**
```mermaid
graph TD
    subgraph "Configuration_Space"
        ["pyproject.toml"]
        ["uv.lock"]
    end

    subgraph "Package_Sources"
        ["PyPI_Standard"]
        ["pytorch-cu128_Specialized"]
    end

    ["pyproject.toml"] -- "defines" --> ["Direct_Dependencies"]
    ["pyproject.toml"] -- "configures" --> ["tool.uv.index"]
    
    ["Direct_Dependencies"] -- "Standard_resolution" --> ["PyPI_Standard"]
    ["Direct_Dependencies"] -- "Explicit_resolution" --> ["pytorch-cu128_Specialized"]
    
    ["pytorch-cu128_Specialized"] -- "provides" --> ["torch_2.9.1"]
    ["PyPI_Standard"] -- "provides" --> ["kernels_0.11.7"]
    ["PyPI_Standard"] -- "provides" --> ["Data_Stack_pyarrow_pandas_numpy"]
    
    ["PyPI_Standard"] & ["pytorch-cu128_Specialized"] -- "resolved_into" --> ["uv.lock"]
```
Sources: [pyproject.toml:1-28](), [uv.lock:1-19]()

---

## Dependency Categories

### Machine Learning Core (Fixed Infrastructure)

| Package | Version | Role |
| :--- | :--- | :--- |
| `torch` | `2.9.1` | Primary DL framework. Pinned to `cu128` for CUDA 12.8 support [pyproject.toml:16](). |
| `kernels` | `>=0.11.7` | Highly optimized CUDA kernels used by `train.py` [pyproject.toml:8](). |
| `numpy` | `>=2.2.6` | Fundamental numerical operations [pyproject.toml:10](). |

**PyTorch CUDA Configuration:**
To ensure the agent has access to the latest performance optimizations, PyTorch is pulled from a dedicated index [pyproject.toml:19-27]():
- **Index Name:** `pytorch-cu128`
- **URL:** `https://download.pytorch.org/whl/cu128`
- **Constraint:** `explicit = true` (Prevents other packages from accidentally using this index).

Sources: [pyproject.toml:8-27](), [uv.lock:72-73]()

### Tokenization and Data Pipeline

| Package | Version | Role |
| :--- | :--- | :--- |
| `rustbpe` | `>=0.1.0` | Rust-based tokenizer trainer used in `prepare.py` [pyproject.toml:14](). |
| `tiktoken` | `>=0.11.0` | High-speed inference-time tokenization [pyproject.toml:15](). |
| `pyarrow` | `>=21.0.0` | Handles the Parquet shards for the dataset [pyproject.toml:12](). |
| `requests` | `>=2.32.0` | Downloads raw data shards [pyproject.toml:13](). |

Sources: [pyproject.toml:12-15]()

### Analysis and Tracking

| Package | Version | Role |
| :--- | :--- | :--- |
| `pandas` | `>=2.3.3` | Processes `results.tsv` for experiment tracking [pyproject.toml:11](). |
| `matplotlib` | `>=3.10.8` | Generates `progress.png` via `analysis.ipynb` [pyproject.toml:9](). |

Sources: [pyproject.toml:9-11]()

---

## The `uv` Package Manager and Lock File

Autoresearch uses `uv` for deterministic environment management. The [uv.lock]() file ensures that every research agent and human developer operates in an identical environment.

### Lock File Implementation Details

The lock file includes `resolution-markers` that handle multi-platform support and Python version variances (e.g., selecting different `numpy` or `pandas` versions for Python 3.11 vs 3.10) [uv.lock:4-19](), [uv.lock:51-54]().

**Diagram: Code Entity to Dependency Mapping**
```mermaid
graph LR
    subgraph "Code_Entities"
        ["train.py"]
        ["prepare.py"]
        ["analysis.ipynb"]
    end

    subgraph "System_Packages_uv.lock"
        ["torch_Package"]
        ["rustbpe_Package"]
        ["pyarrow_Package"]
        ["pandas_Package"]
    end

    ["train.py"] -- "imports" --> ["torch_Package"]
    ["prepare.py"] -- "calls" --> ["rustbpe_Package"]
    ["prepare.py"] -- "reads_via" --> ["pyarrow_Package"]
    ["analysis.ipynb"] -- "aggregates_via" --> ["pandas_Package"]
```
Sources: [uv.lock:45-60](), [pyproject.toml:7-17]()

### Key uv Operations

The system relies on `uv` to maintain the boundary between the mutable research code (`train.py`) and the immutable environment.

| Operation | Command | Effect |
| :--- | :--- | :--- |
| **Sync** | `uv sync` | Installs exact versions from `uv.lock`. |
| **Execution** | `uv run <script>` | Runs scripts within the isolated, locked environment. |
| **Verification** | `uv lock --check` | Ensures `pyproject.toml` and `uv.lock` are in sync. |

The `autoresearch` package itself is treated as a "virtual" package within the lock file, allowing it to manage its own local source code as a dependency [uv.lock:45-47]().

Sources: [uv.lock:45-73]()

---

## Dependency Resolution Logic

The resolution process handles complex transitive dependencies. For example, `requests` pulls in `certifi` and `charset-normalizer` [uv.lock:34-38](), [uv.lock:76-95]().

### Platform Specifics

The lock file contains hashes and URLs for various architectures, ensuring the system can be deployed on:
- `manylinux2014_x86_64` (Standard GPU servers) [uv.lock:95]()
- `macosx_10_9_universal2` (Local development) [uv.lock:90]()
- `win32` (Windows environments) [uv.lock:7]()

This cross-platform compatibility is crucial for the "research swarm" concept where different agents might run on diverse hardware.

Sources: [uv.lock:4-19](), [uv.lock:85-95]()

---

# Page: Version Control and Artifacts

# Version Control and Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page documents the version control strategy and artifact management in the `autoresearch` system. It explains the `.gitignore` patterns that separate tracked source code from generated research data, and details the rationale for each exclusion. The system uses a dual-tracking approach: Git history maintains a clean, linear path of successful architectural improvements, while `results.tsv` provides a comprehensive log of every experiment attempted, including failures and crashes.

---

## Git-Tracked Files

The repository tracks a minimal set of files to maintain a clean, reproducible codebase. The version control strategy enforces a core design principle: **only `train.py` is modifiable during autonomous research**.

### Core System Files

All system files are tracked and remain immutable during experiments, with the sole exception of the model definition file:

| File | Purpose | Modifiable by Agent |
|------|---------|---------------------|
| `train.py` | Model, optimizer, and training loop | **Yes** - The only file the agent modifies [program.md:12-14]() |
| `prepare.py` | Data pipeline, tokenizer, and evaluation harness | No - Immutable infrastructure [program.md:26-30]() |
| `program.md` | Agent instructions and research protocol | No - Immutable [program.md:1-5]() |
| `pyproject.toml` | Dependency specification and project metadata | No - Immutable |
| `uv.lock` | Locked dependency versions for reproducibility | No - Immutable |

The **single modifiable file constraint** ensures that all experiments use identical evaluation infrastructure. When the agent commits changes, only `train.py` differs between commits, making diffs easy to review and understand [program.md:91-94]().

---

## Git-Ignored Artifacts

The `.gitignore` file defines what artifacts are excluded from version control. This separation ensures the repository contains only essential code while allowing the generation of large data artifacts and experiment outputs.

### Artifact Classification

**Diagram: Artifact Classification and Storage**

```mermaid
graph TB
    subgraph "Git Repository (Tracked)"
        train["train.py"]
        prepare["prepare.py"]
        program["program.md"]
    end
    
    subgraph "Git-Ignored (Generated)"
        subgraph "Python Build"
            pycache["__pycache__/"]
            pyoc["*.py[oc]"]
            build["build/"]
            dist["dist/"]
            wheels["wheels/"]
            egg["*.egg-info"]
        end
        
        subgraph "Environment & Workspace"
            venv[".venv"]
            worktrees["worktrees/"]
            results_dir["results/"]
            queue["queue/"]
        end
        
        subgraph "Per-Session Artifacts"
            claude["CLAUDE.md"]
            agents["AGENTS.md"]
        end
        
        subgraph "Experiment Outputs"
            resultstsv["results.tsv"]
            dev["dev/"]
        end
    end
    
    train -.->|"modified by agent"| train
    venv -.->|"managed by uv"| venv
    resultstsv -.->|"appended by agent"| resultstsv
```
Sources: [.gitignore:1-24](), [program.md:95-103]()

### Python Build Artifacts
Standard Python-generated files are excluded to prevent build system pollution [.gitignore:1-7]():
*   `__pycache__/`, `*.py[oc]`: Compiled bytecode.
*   `build/`, `dist/`, `wheels/`, `*.egg-info`: Distribution and build metadata.

### Virtual Environments and Workspaces
Environment directories are excluded to prevent committing large dependency installations or temporary work areas [.gitignore:9-13]():
*   `.venv`: The local Python environment managed by `uv`.
*   `worktrees/`: Git worktrees used for parallel research runs.
*   `results/`: Output directory for logs from parallel agents.
*   `queue/`: Coordination directory for experiment queuing.

### Agent Session Files
Launcher scripts generate per-session prompt files that are excluded to keep the repository clean [.gitignore:15-17]():
*   `CLAUDE.md`: Context for the Claude-based agent.
*   `AGENTS.md`: Multi-agent coordination instructions.

### Experiment Results
The `results.tsv` file is explicitly excluded from Git tracking [.gitignore:23]().

**Rationale for Exclusions:**
1.  **results.tsv**: This file is branch-specific and grows continuously. While critical, tracking it in Git creates merge conflicts if multiple agents run. It is treated as a local database of results [program.md:66-70]().
2.  **dev/**: A directory for experimental code and temporary artifacts not intended for the main research loop [.gitignore:20]().
3.  **Data Shards**: While not explicitly in the `.gitignore` provided, the data shards and tokenizer artifacts are typically stored in external caches or specific subdirectories (like `data/` or `~/.cache/`) because they are large and deterministicly regenerable via `prepare.py`.

---

## The Dual Tracking System

The system maintains two parallel records of research progress: the Git history (The "Frontier") and the TSV log (The "Complete History").

### 1. Git History: The Optimization Frontier
The research branch maintains a **linear history containing only successful experiments** [program.md:9-10]().
*   **Keep**: When an experiment improves `val_bpb`, the commit is kept.
*   **Discard**: When results are equal or worse, the commit is reverted via `git reset HEAD~1` [program.md:102-103]().

This creates a clean Git history where each commit represents a genuine architectural improvement.

### 2. results.tsv: The Complete Attempt Log
Unlike the Git history, `results.tsv` records every single attempt, including discarded ideas and crashes [program.md:101]().

**File Structure [program.md:66-88]():**
| Column | Description |
|--------|-------------|
| `commit` | 7-character short hash of the experiment code |
| `val_bpb` | Primary metric (0.000000 if crashed) |
| `memory_gb` | Peak VRAM usage |
| `status` | One of: `keep`, `discard`, or `crash` |
| `description` | Agent's natural language summary of the change |

---

## Data Flow and Artifact Generation

The following diagram illustrates how artifacts are generated and accessed by code entities during the research loop.

**Diagram: Code Entity to Artifact Mapping**

```mermaid
graph TD
    subgraph "Infrastructure"
        prep["prepare.py"]
    end

    subgraph "Training Logic"
        train["train.py"]
        eval_bpb["evaluate_bpb()"]
    end

    subgraph "Artifacts (Ignored)"
        run_log[("run.log")]
        results_tsv[("results.tsv")]
        work_trees[("worktrees/")]
    end

    subgraph "Version Control"
        git_hist[("Git History (Frontier)")]
    end

    train -.->|"redirects stdout to"| run_log
    eval_bpb -.->|"writes metric to"| run_log
    run_log -.->|"parsed by agent for"| results_tsv
    results_tsv -.->|"logs every attempt"| results_tsv
    train -.->|"if keep, commit to"| git_hist
    work_trees -.->|"isolates runs in"| work_trees
```
Sources: [.gitignore:1-24](), [program.md:66-103]()

### Key Code References
*   **Metric Extraction**: The agent uses shell commands to parse `run.log` and extract `val_bpb` and `peak_vram_mb` [program.md:99-100]().
*   **Logging Logic**: The agent appends to `results.tsv` using a tab-separated format to avoid comma-parsing errors in descriptions [program.md:66-70]().
*   **Git Management**: The agent executes `git reset HEAD~1` to prune the code history when an experiment fails to improve the baseline [program.md:102-103]().

Sources: [.gitignore:1-24](), [program.md:66-103]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [program.md](program.md)
- [train.py](train.py)

</details>



This page covers advanced usage patterns, customization strategies, and system extension techniques for the `autoresearch` framework. It serves as a high-level entry point for users looking to push the system beyond its default configuration.

---

## 8.1. Modifying train.py Effectively

The `autoresearch` system maintains a strict boundary between **mutable** and **immutable** components. The agent is permitted to modify only `train.py`, while `prepare.py` and the core system constants remain fixed to ensure fair evaluation.

### Code Modification Boundaries

The following diagram illustrates the relationship between the mutable agent space and the immutable infrastructure.

**Diagram: System Mutability and Code Entity Relationships**
```mermaid
graph TB
    subgraph "Mutable: train.py"
        ["Model Architecture<br/>train.py:32-293"] -- "Defines" --> GPTConfig["GPTConfig dataclass<br/>train.py:32-40"]
        GPTClass["GPT class<br/>train.py:124-293"] -- "Uses" --> Attn["CausalSelfAttention<br/>train.py:61-96"]
        
        ["Optimizer Setup<br/>train.py:357-428"] -- "Uses" --> MuonAdamW["MuonAdamW class<br/>train.py:357"]
        
        TrainLoop["Training Loop<br/>train.py:544-606"] -- "Controls" --> Hyperparams["Hyperparameters<br/>train.py:430-452"]
    end
    
    subgraph "Immutable: prepare.py & Environment"
        Constants["Fixed Constants<br/>MAX_SEQ_LEN, TIME_BUDGET<br/>prepare.py:24-29"]
        EvalHarness["evaluate_bpb()<br/>prepare.py:330-358"]
        Deps["pyproject.toml<br/>Locked Dependencies"]
    end
    
    TrainLoop -.->|"imports"| Constants
    TrainLoop -.->|"calls"| EvalHarness
    GPTClass -.->|"constrained by"| Constants
    MuonAdamW -.->|"limited by"| Deps
```
**Sources:** [README.md:13-15](), [train.py:32-40](), [train.py:544-606](), [prepare.py:24-29]()

For a deep dive into modification strategies, see [Modifying train.py Effectively](#8.1).

---

## 8.2. Simplicity Criterion

The simplicity criterion is a core philosophical constraint that prevents the agent from introducing "spaghetti code" for marginal gains. It forces a trade-off between raw performance (`val_bpb`) and code maintainability.

**Decision Matrix: Complexity vs. Performance**

| Performance Change | Complexity Change | Decision | Rationale |
| :--- | :--- | :--- | :--- |
| Significant Improvement | Added Complexity | **Keep** | Large gains justify architectural cost |
| Minor Improvement | Significant Complexity | **Discard** | "Hacky" code is not worth 0.001 BPB |
| Neutral / Minor Loss | Significant Simplification | **Keep** | Deleting code is a "simplification win" |

For detailed examples of how the agent weighs these factors, see [Simplicity Criterion](#8.2).
**Sources:** [program.md:37]()

---

## 8.3. Custom Research Programs

The `program.md` file acts as the "Research Org Code." By modifying this file, humans can redirect the autonomous swarm toward different research objectives, such as memory efficiency, throughput optimization, or alternative architectural paradigms.

**Diagram: Mapping Program Instructions to Code Execution**
```mermaid
graph LR
    subgraph "Natural Language Space (program.md)"
        Instruction["'Modify train.py'<br/>program.md:26"]
        MetricGoal["'Lowest val_bpb'<br/>program.md:33"]
        LoopLogic["'LOOP FOREVER'<br/>program.md:94"]
    end

    subgraph "Code Entity Space"
        TargetFile["train.py<br/>train.py:1-632"]
        EvalFunc["evaluate_bpb()<br/>prepare.py:330"]
        GitCmd["git commit / reset<br/>program.md:98-104"]
    end

    Instruction --> TargetFile
    MetricGoal --> EvalFunc
    LoopLogic --> GitCmd
```
**Sources:** [program.md:26-33](), [program.md:94-104](), [prepare.py:330-358]()

For guides on writing effective research instructions, see [Custom Research Programs](#8.3).

---

## 8.4. Platform Adaptation and Forks

While the core repository is optimized for NVIDIA H100 GPUs, the system can be adapted for MacOS (MLX/MPS) and consumer hardware. Adapting the system requires tuning specific "knobs" in both `prepare.py` and `train.py`.

**Key Tuning Knobs for Small Hardware:**
*   **`MAX_SEQ_LEN`**: Lowering this in [prepare.py:26]() significantly reduces VRAM.
*   **`DEPTH`**: The primary complexity controller in [train.py:451]().
*   **`WINDOW_PATTERN`**: Switching from `"SSSL"` to `"L"` in [train.py:436]() can improve efficiency on non-Hopper GPUs.
*   **`TOTAL_BATCH_SIZE`**: Reducing this to `2**14` (~16K) for smaller memory footprints [README.md:79]().

For platform-specific recommendations and a list of notable forks, see [Platform Adaptation and Forks](#8.4).
**Sources:** [README.md:71-80](), [train.py:430-452](), [prepare.py:26]()

---

## 8.5. System Limitations and Future Work

The current iteration of `autoresearch` has several architectural constraints:
*   **Single-GPU**: No native support for multi-node or multi-GPU distribution in the default `train.py` [README.md:65]().
*   **Fixed Time**: The 5-minute budget [prepare.py:27]() favors models that converge quickly over those that scale better with long-term compute.
*   **Single-File**: The agent cannot refactor the project structure into multiple modules [README.md:63]().

For a discussion on scaling constraints and planned enhancements, see [System Limitations and Future Work](#8.5).
**Sources:** [README.md:61-65](), [prepare.py:27]()

---

# Page: Modifying train.py Effectively

# Modifying train.py Effectively

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [program.md](program.md)
- [train.py](train.py)

</details>



## Purpose and Scope

This page provides technical best practices and strategies for modifying `train.py`, the only mutable file in the autoresearch system [program.md:25-26](). It details the implementation of the model architecture, the hybrid optimizer, and the time-constrained training loop. This guide is intended for developers or agents aiming to optimize the `val_bpb` metric within the fixed 5-minute training budget [program.md:23-33]().

**Sources:** [program.md:1-114](), [train.py:1-632]()

---

## Understanding train.py Structure

The `train.py` file is structured into functional blocks. Modifications to one block often require corresponding adjustments in others (e.g., adding a layer type in the Model section requires updating the Optimizer's parameter grouping).

| Section | Line Range | Purpose | Key Code Entities |
|---------|------------|---------|-------------------|
| **GPT Model** | [train.py:32-293]() | Architecture definition | `GPTConfig`, `CausalSelfAttention`, `MLP`, `Block`, `GPT` |
| **Optimizer** | [train.py:294-428]() | Hybrid Muon/AdamW logic | `adamw_step_fused`, `muon_step_fused`, `MuonAdamW` |
| **Hyperparameters** | [train.py:429-453]() | Global configuration | `ASPECT_RATIO`, `TOTAL_BATCH_SIZE`, `MATRIX_LR`, `DEPTH` |
| **Training Loop** | [train.py:454-632]() | Execution & Scheduling | `get_lr_multiplier`, `get_muon_momentum`, `train_loader` |

### System Data Flow Diagram

The following diagram maps the relationship between the natural language concepts of "training" and the specific code entities in `train.py`.

```mermaid
graph TD
    subgraph "Natural Language Concept: Training Process"
        Data["1. Load Data"]
        Model["2. Forward Pass"]
        Loss["3. Calculate Loss"]
        Back["4. Backward Pass"]
        Step["5. Update Weights"]
    end

    subgraph "Code Entity Space (train.py / prepare.py)"
        Loader["make_dataloader()<br/>(prepare.py)"]
        GPT_Fwd["GPT.forward()<br/>(train.py:270)"]
        CE_Loss["F.cross_entropy()<br/>(train.py:288)"]
        Grads["loss.backward()<br/>(train.py:568)"]
        Opt_Step["MuonAdamW.step()<br/>(train.py:374)"]
    end

    Data --> Loader
    Model --> GPT_Fwd
    Loss --> CE_Loss
    Back --> Grads
    Step --> Opt_Step

    Loader -.->|"provides x, y"| GPT_Fwd
    GPT_Fwd -.->|"returns logits"| CE_Loss
    CE_Loss -.->|"triggers"| Grads
    Grads -.->|"updates params via"| Opt_Step
```

**Sources:** [train.py:270-293](), [train.py:374-428](), [train.py:568](), [prepare.py:126-149]()

---

## Architecture Modifications

Architecture changes modify the `GPT` class and its sub-modules. These are high-leverage changes but must respect the constraints of Flash Attention 3 and `torch.compile`.

### Core Model Components

1.  **Attention Mechanism**: Implemented in `CausalSelfAttention` [train.py:61-97](). It uses `fa3.flash_attn_func` [train.py:93](), which requires 4D tensors of shape `(B, T, n_head, head_dim)`.
2.  **MLP Block**: A standard feed-forward network using `F.relu(x).square()` [train.py:107]().
3.  **Residual Stream**: Employs multi-scale residuals using `resid_lambdas` and `x0_lambdas` [train.py:278-280]().
4.  **Value Embeddings**: Implemented via `value_embeds` [train.py:139-142]() and mixed into the attention values (`v`) using an input-dependent `ve_gate` [train.py:84-87]().

### Model Logic Flow

This diagram illustrates how data flows through the specific architectural entities defined in `train.py`.

```mermaid
graph LR
    subgraph "GPT.forward() [train.py:270]"
        WTE["transformer.wte<br/>(Embedding)"]
        Blocks["transformer.h<br/>(ModuleList of Blocks)"]
        Norm["norm(x)<br/>(RMSNorm)"]
        Head["lm_head<br/>(Linear)"]
    end

    subgraph "Block.forward() [train.py:118]"
        Attn["CausalSelfAttention"]
        MLP_Mod["MLP"]
    end

    idx["Input: idx"] --> WTE
    WTE --> Blocks
    Blocks --> Norm
    Norm --> Head
    Head --> Out["Logits / Loss"]

    Blocks --"Iterates"--> Attn
    Attn --> MLP_Mod
```

**Sources:** [train.py:32-293](), [train.py:112-121](), [train.py:124-293]()

---

## Optimizer and Hyperparameter Tuning

The system uses `MuonAdamW` [train.py:357](), a hybrid optimizer. Tuning this effectively requires understanding how parameters are grouped.

### Parameter Grouping Logic
The `setup_optimizer` function [train.py:237-267]() splits parameters into three distinct categories:
1.  **Muon Group**: 2D matrices in `transformer.h` (hidden layers) [train.py:252-254]().
2.  **AdamW Group (Embeddings)**: `wte` and `value_embeds` [train.py:255-257]().
3.  **AdamW Group (Small/1D)**: `lm_head`, `resid_lambdas`, `x0_lambdas`, and all biases/norms [train.py:258-260]().

### Effective Tuning Ranges

| Hyperparameter | Code Symbol | Baseline Value | Suggested Tuning |
|----------------|-------------|----------------|------------------|
| Matrix LR | `MATRIX_LR` | 0.04 [train.py:442]() | 0.01 - 0.08 |
| Embedding LR | `EMBEDDING_LR` | 0.6 [train.py:440]() | 0.1 - 1.0 |
| Model Depth | `DEPTH` | 8 [train.py:451]() | 6 - 12 |
| Batch Size | `TOTAL_BATCH_SIZE` | 2**19 [train.py:448]() | 2**18 - 2**20 |
| Warmdown Ratio | `WARMDOWN_RATIO` | 0.5 [train.py:431]() | 0.3 - 0.7 |

**Sources:** [train.py:237-267](), [train.py:429-453]()

---

## Training Loop and Scheduling

The training loop [train.py:544-606]() is governed by a `TIME_BUDGET` (300 seconds) [prepare.py:13]().

### Learning Rate Schedule
The `get_lr_multiplier` function [train.py:519-526]() implements a three-phase schedule:
1.  **Warmup**: Linear increase (default `WARMUP_RATIO` is 0.0 [train.py:430]()).
2.  **Constant**: Max LR maintained.
3.  **Warmdown**: Linear decay to `FINAL_LR_FRAC` [train.py:524-526]().

### Timing and Compilation
To ensure fair comparison, the script handles `torch.compile` overhead by:
-   Running 10 warmup steps [train.py:579]().
-   Resetting the `start_time` after step 10 [train.py:580]().
-   Exiting the loop once `total_training_time >= TIME_BUDGET` [train.py:604]().

**Sources:** [train.py:519-533](), [train.py:544-606](), [prepare.py:13]()

---

## Best Practices for Modification

1.  **VRAM Management**: If increasing `DEPTH` or `ASPECT_RATIO`, decrease `DEVICE_BATCH_SIZE` [train.py:452]() to avoid `OutOfMemoryError`. The script uses `expandable_segments` [train.py:8]() to help mitigate fragmentation.
2.  **Simplicity Criterion**: Weigh the `val_bpb` gain against code complexity. A gain of < 0.001 is rarely worth adding > 20 lines of code [program.md:37-38]().
3.  **Initialization**: If adding new layers, ensure they are initialized in `init_weights()` [train.py:150-182](). Note that `c_proj` weights are initialized to zero [train.py:161, 163]() to start as identity residuals.
4.  **Softcapping**: The model uses a `softcap` of 50.0 on logits [train.py:283-286](). Modifying this can significantly impact training stability.
5.  **Rotary Embeddings**: RoPE is precomputed for a length of `sequence_len * 10` [train.py:144](). If you significantly increase sequence length, ensure `rotary_seq_len` is updated.

**Sources:** [train.py:8](), [train.py:150-182](), [train.py:283-286](), [program.md:37-38]()

---

# Page: Simplicity Criterion

# Simplicity Criterion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [program.md](program.md)

</details>



This page documents the **simplicity criterion**, a qualitative heuristic in the `autoresearch` system that guides agent decision-making when evaluating experimental changes. Unlike hard constraints such as the fixed time budget or immutable evaluation, the simplicity criterion helps the agent balance code complexity against performance improvements.

## Overview

The simplicity criterion is a design principle stating that **all else being equal, simpler is better**. This principle affects how the agent evaluates whether to keep or discard experimental changes to `train.py`. While `val_bpb` improvement is the primary success metric, the simplicity criterion acts as a secondary filter that prevents the codebase from accumulating unnecessary complexity or "hacky" implementations.

Sources: [program.md:37-37]()

## Definition and Scope

The simplicity criterion is formally defined in the agent's instructions within `program.md`. It specifically targets the trade-off between the magnitude of improvement and the "cost" of the code added to achieve it.

> **Simplicity criterion**: All else being equal, simpler is better. A small improvement that adds ugly complexity is not worth it. Conversely, removing something and getting equal or better results is a great outcome — that's a simplification win. When evaluating whether to keep a change, weigh the complexity cost against the improvement magnitude.

This criterion applies exclusively to `train.py`, as it is the only file the agent is permitted to modify.

Sources: [program.md:25-31](), [program.md:37-37]()

### Complexity vs. Performance Mapping

The system categorizes changes based on their impact on both the metric (`val_bpb`) and the code structure.

| Result Category | Metric Impact | Code Impact | Decision |
|:---|:---|:---|:---|
| **Significant Gain** | Large `val_bpb` drop | Moderate complexity | **KEEP** |
| **Simplification Win** | No change or slight drop | Code deletion/refactor | **KEEP** |
| **Complexity Creep** | Tiny `val_bpb` drop | "Hacky" or large addition | **DISCARD** |
| **Refactor Win** | No change | Significant simplification | **KEEP** |
| **Regression** | `val_bpb` increase | Any | **DISCARD** |

Sources: [program.md:37-37](), [program.md:103-104]()

## Implementation in the Research Loop

The simplicity criterion is integrated into the autonomous `LOOP FOREVER` logic. While the primary branch advancement condition is a lower `val_bpb`, the agent is instructed to use judgment before committing to that advancement.

### Logic Flow for Decision Making

The following diagram illustrates how the `program.md` instructions translate into the decision-making process for the `train.py` modification loop.

**Decision Flow: Simplicity vs. Performance**
```mermaid
graph TD
    subgraph "Execution Phase"
        Start["Modify train.py"] --> Commit["git commit"]
        Commit --> Run["uv run train.py"]
        Run --> Extract["grep val_bpb run.log"]
    end

    subgraph "Decision Phase (program.md:37-38)"
        Extract --> CheckMetric{"val_bpb <br/>Improved?"}
        
        CheckMetric -- "No (Equal/Worse)" --> CheckSimp{"Is code <br/>much simpler?"}
        CheckSimp -- "Yes" --> Advance["KEEP: Advance Branch"]
        CheckSimp -- "No" --> Reset["DISCARD: git reset --hard"]
        
        CheckMetric -- "Yes" --> AssessCost{"Is improvement <br/>worth the complexity?"}
        AssessCost -- "Yes (Significant)" --> Advance
        AssessCost -- "No (Hacky/Tiny)" --> Reset
    end

    subgraph "Logging (program.md:64-88)"
        Advance --> LogKeep["Log 'keep' to results.tsv"]
        Reset --> LogDiscard["Log 'discard' to results.tsv"]
    end
```
Sources: [program.md:37-38](), [program.md:94-106]()

## Concrete Examples and Heuristics

The `program.md` provides specific scenarios to calibrate the agent's judgment:

*   **The 0.001 Rule**: A `0.001 val_bpb` improvement that adds 20 lines of "hacky" code is explicitly labeled as "probably not worth it".
*   **Deletion as a Feature**: A `0.001 val_bpb` improvement resulting from deleting code is a "definite keep".
*   **Neutral Performance**: An improvement of approximately `0` that results in much simpler code is a "keep".

Sources: [program.md:37-37]()

### Relationship to System Constraints

The simplicity criterion works alongside other constraints defined in the environment:

| Constraint | Type | File Reference |
|:---|:---|:---|
| **Fixed Time Budget** | Hard (5 min) | [program.md:23-23]() |
| **VRAM Usage** | Soft | [program.md:35-35]() |
| **Single File Edit** | Hard (`train.py` only) | [program.md:26-26]() |
| **Metric (val_bpb)** | Primary Objective | [program.md:33-33]() |

Sources: [program.md:21-40]()

## Rationale for the Criterion

The `autoresearch` project is designed to find the most optimal model for a specific platform within a fixed time budget. Without a simplicity criterion, the agent might:
1.  **Overfit the Architecture**: Accumulate dozens of micro-optimizations that only work on the specific 5-minute slice but don't generalize.
2.  **Create Unmaintainable Diffs**: Generate thousands of lines of code that make it impossible for a human to understand the "frontier" of the research in the morning.
3.  **Introduce Fragility**: Complex code is more likely to cause "crashes" (OOM, typos, logic errors) which stall the autonomous loop.

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        S["Simplicity"]
        P["Performance"]
        M["Memory Constraint"]
    end

    subgraph "Code Entities"
        Train["train.py (Mutable)"]
        Res["results.tsv (Log)"]
        BPB["val_bpb (Metric)"]
        VRAM["peak_vram_mb (Soft Limit)"]
    end

    S -- "Applies to" --> Train
    P -- "Measured by" --> BPB
    M -- "Tracked via" --> VRAM
    BPB -- "Recorded in" --> Res
    VRAM -- "Recorded in" --> Res
```
Sources: [program.md:25-26](), [program.md:33-35](), [program.md:64-88]()

## Results Logging and Status

The simplicity decision is reflected in the `status` column of `results.tsv`.

*   **keep**: The change improved performance sufficiently or simplified the code.
*   **discard**: The change regressed performance or added unjustified complexity.
*   **crash**: The change caused a runtime error (e.g., OOM or syntax error).

The `description` column in `results.tsv` is the agent's opportunity to justify why a change was kept despite complexity, or why a simplification was performed.

Sources: [program.md:71-88](), [program.md:102-106]()

---

# Page: Custom Research Programs

# Custom Research Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [program.md](program.md)

</details>



This page documents how to write and customize `program.md` files to guide autonomous agent research toward different objectives. The `program.md` file serves as the "research org code" — the human-editable instructions that define what the agent should optimize for, which constraints it must respect, and how it should operate autonomously.

For information about how the agent executes these instructions in the autonomous loop, see [4.1 The Research Loop](). For details on what the agent can modify in `train.py`, see [3.1 train.py - The Mutable Core]().

**Sources:** [README.md:7](), [README.md:15](), [README.md:50](), [program.md:1-115]()

## Purpose of program.md

The `program.md` file is the primary human-agent interface in `autoresearch`. While the human never directly edits `train.py` during autonomous operation, they control research direction by iterating on `program.md`. This file defines:

- **Research objectives**: What metric to optimize and secondary goals [program.md:33]().
- **Operational constraints**: What files can be modified, time budgets, and resource limits [program.md:25-31]().
- **Decision criteria**: When to `keep` vs. `discard` experiments [program.md:103-104]().
- **Loop behavior**: Initialization procedures, experiment lifecycle, and error handling [program.md:90-115]().

The default `program.md` is intentionally bare bones [README.md:7](). The meta-research objective is to iterate on this file to discover the "research org code" that achieves the fastest research progress.

**Sources:** [README.md:7](), [README.md:15](), [README.md:50](), [program.md:33](), [program.md:25-31](), [program.md:103-104](), [program.md:90-115]()

## Anatomy of the Default program.md

The default `program.md` [program.md:1-115]() contains five major sections that structure agent behavior:

**Default program.md structure**
```mermaid
graph TB
    subgraph "program.md Structure"
        HEADER["# autoresearch<br/>(Context header)"]
        SETUP["## Setup<br/>Lines 5-19"]
        EXPERIMENT["## Experimentation<br/>Lines 21-39"]
        OUTPUT["## Output format<br/>Lines 41-56"]
        LOGGING["## Logging results<br/>Lines 64-88"]
        LOOP["## The experiment loop<br/>Lines 90-115"]
    end
    
    subgraph "Agent Actions (Code Entities)"
        CREATE_BRANCH["git checkout -b autoresearch/tag"]
        READ_FILES["Read README.md, prepare.py, train.py"]
        VERIFY_DATA["Check ~/.cache/autoresearch/"]
        INIT_TSV["Initialize results.tsv"]
        
        MODIFY_TRAIN["Edit train.py"]
        RUN_EXP["uv run train.py"]
        EXTRACT_METRIC["grep val_bpb run.log"]
        
        APPEND_TSV["Append to results.tsv"]
        GIT_COMMIT["git commit"]
        GIT_RESET["git reset --hard"]
        
        LOOP_FOREVER["Infinite autonomous loop"]
        CRASH_HANDLE["tail -n 50 run.log"]
        NEVER_STOP["Continue indefinitely"]
    end
    
    HEADER --> SETUP
    SETUP --> CREATE_BRANCH
    SETUP --> READ_FILES
    SETUP --> VERIFY_DATA
    SETUP --> INIT_TSV
    
    EXPERIMENT --> MODIFY_TRAIN
    EXPERIMENT --> RUN_EXP
    
    OUTPUT --> EXTRACT_METRIC
    
    LOGGING --> APPEND_TSV
    
    LOOP --> LOOP_FOREVER
    LOOP --> GIT_COMMIT
    LOOP --> GIT_RESET
    LOOP --> CRASH_HANDLE
    LOOP --> NEVER_STOP
```

**Sources:** [program.md:1-115]()

### Section Breakdown

| Section | Lines | Purpose | Key Instructions |
| :--- | :--- | :--- | :--- |
| **Setup** | [program.md:5-19]() | One-time initialization | Create branch, read context files, verify data, initialize `results.tsv`. |
| **Experimentation** | [program.md:21-39]() | Define scope and goals | Can modify `train.py`, cannot modify `prepare.py`, goal is lowest `val_bpb`. |
| **Output format** | [program.md:41-56]() | Specify script output | Shows example summary with `val_bpb`, `peak_vram_mb`, `mfu_percent`, etc. |
| **Logging results** | [program.md:64-88]() | Define `results.tsv` format | 5-column TSV: commit, val_bpb, memory_gb, status, description. |
| **The experiment loop** | [program.md:90-115]() | Autonomous directives | LOOP FOREVER, commit on improvement, reset on failure, NEVER STOP. |

**Sources:** [program.md:5-19](), [program.md:21-39](), [program.md:41-56](), [program.md:64-88](), [program.md:90-115]()

## Key Instruction Categories

### Constraints and Boundaries

The `program.md` file establishes clear boundaries on what the agent can and cannot modify:

**Allowed modifications** [program.md:25-26]():
- Modify `train.py` — this is the only file the agent edits. Everything inside is fair game: architecture, optimizer, hyperparameters, training loop, batch size, etc.

**Prohibited modifications** [program.md:28-31]():
- Modify `prepare.py`. It is read-only and contains the fixed evaluation harness.
- Install new packages or add dependencies to `pyproject.toml`.
- Modify the `evaluate_bpb` function in `prepare.py`.

These constraints ensure fair comparison across experiments by fixing the evaluation infrastructure [program.md:31]().

**Sources:** [program.md:25-31](), [prepare.py:1-255]()

### Optimization Objective

The default program defines a primary metric and secondary considerations:

- **Primary metric**: The goal is to get the lowest `val_bpb` [program.md:33](). Since the time budget is fixed at 5 minutes, the agent does not need to worry about training time.
- **VRAM**: Soft constraint. Increases are acceptable for meaningful `val_bpb` gains [program.md:35]().
- **Simplicity criterion**: All else being equal, simpler is better [program.md:37](). A 0.001 improvement that adds 20 lines of hacky code is not worth it, but removing code while maintaining performance is a win.

**Sources:** [program.md:33-37]()

### Loop Control Directives

The experiment loop section [program.md:90-115]() contains critical directives that control autonomous behavior:

**Autonomous Loop State Machine**
```mermaid
stateDiagram-v2
    [*] --> GitState: "1. Look at git state"
    GitState --> TuneTrain: "2. Tune train.py"
    TuneTrain --> Commit: "3. git commit"
    Commit --> Run: "4. uv run train.py > run.log 2>&1"
    Run --> GrepResults: "5. grep val_bpb run.log"
    
    GrepResults --> CheckCrash: "Check if grep empty"
    CheckCrash --> DiagnoseCrash: "6. tail -n 50 run.log"
    CheckCrash --> RecordTSV: "7. Record in results.tsv"
    
    DiagnoseCrash --> AttemptFix: "Simple fix?"
    AttemptFix --> Run: "Yes: retry"
    AttemptFix --> RecordTSV: "No: give up (status: crash)"
    
    RecordTSV --> CheckImproved: "8. val_bpb < previous?"
    CheckImproved --> KeepCommit: "9. Yes: advance branch"
    CheckImproved --> GitReset: "9. No: git reset"
    
    KeepCommit --> GitState: "LOOP FOREVER"
    GitReset --> GitState: "LOOP FOREVER"
    
    note right of Run
        NEVER STOP directive:
        Do NOT ask human to continue.
        Run indefinitely until interrupted.
        ~12 experiments/hour.
    end note
```

The **NEVER STOP** directive [program.md:112]() is critical for autonomous operation, ensuring the agent continues working while the human is away.

**Sources:** [program.md:90-115](), [program.md:112]()

## Customization Strategies

### Modifying Research Objectives

The primary customization point is changing what the agent optimizes for.

| Objective | Example Instruction |
| :--- | :--- |
| **Maximize throughput** | "Keep if `mfu_percent` increases OR `val_bpb` decreases." |
| **Minimize VRAM** | "Goal: achieve `val_bpb` < 1.0 with lowest possible `peak_vram_mb`." |
| **Simplify architecture** | "Keep if `num_params_M` decreases while `val_bpb` stays within 0.5% of baseline." |
| **Explore architectures** | "Keep if `val_bpb` is within 1% of best AND introduces a novel architectural pattern." |

**Example: Multi-objective optimization**
Replace [program.md:33]() with:
> "The goal: Pareto-optimize val_bpb and peak_vram_mb. Keep an experiment if it improves either metric without significantly regressing the other (>5% worse)."

**Sources:** [program.md:33](), [program.md:35](), [program.md:37]()

### Adjusting Decision Criteria

The keep/discard logic [program.md:103-104]() can be customized to change exploration behavior.

**Exploration Strategies**
```mermaid
graph LR
    subgraph "Conservative (Default)"
        D1["Keep ONLY if<br/>val_bpb < best"]
        D1 --> R1["Exploitation-heavy<br/>Reliable improvement"]
    end
    
    subgraph "Moderate"
        D2["Keep if val_bpb within<br/>0.1% of best"]
        D2 --> R2["Balanced<br/>Build on near-misses"]
    end
    
    subgraph "Aggressive"
        D3["Keep if novel pattern<br/>OR within 1% of best"]
        D3 --> R3["Exploration-heavy<br/>Architectural diversity"]
    end
```

**Sources:** [program.md:103-104]()

### Crash Handling Strategies

The default crash handling [program.md:110]() attempts simple fixes. Users can specify more aggressive recovery:

> **Crashes**: If a run crashes, parse the stack trace with `tail -n 100 run.log`. If it is an OOM, attempt to reduce `DEPTH` or `DEVICE_BATCH_SIZE` once before giving up.

**Sources:** [program.md:110](), [program.md:101]()

### Timeout and Budget Modifications

The default 5-minute budget [program.md:23]() can be adjusted for different platforms. On slower hardware (Macbooks, etc.), users might want to adjust the budget or follow the platform-specific recommendations in [README.md:71-80]().

**Sources:** [program.md:23](), [README.md:71-80]()

## Writing Effective Agent Instructions

### Clarity and Specificity

Effective instructions are unambiguous. Compare:

- ❌ **Vague**: "Try to improve the model somehow."
- ✅ **Specific**: "Modify the GPT model architecture in `train.py`. Valid changes include adjusting `DEPTH` (lines 20-21), changing `n_head` (line 27), or modifying `WINDOW_PATTERN` (line 29)."

### Constraining the Search Space

When targeting specific research areas, narrow the scope to prevent the agent from wandering:

**Example: Optimizer-focused research**
> "For this experiment run, focus ONLY on modifications to the optimizer in `train.py` (lines 290-350). Do NOT modify model architecture or batch sizes."

**Sources:** [program.md:25-31](), [train.py:290-350]()

## Relationship to System Architecture

The `program.md` file sits at the meta-level of the `autoresearch` hierarchy:

**Meta-Optimization Loop**
```mermaid
graph TB
    HUMAN["Human Researcher"]
    PROGRAM["program.md<br/>'Research Org Code'"]
    AGENT["AI Agent<br/>(Claude/Codex/etc)"]
    TRAIN["train.py<br/>Mutable experiment code"]
    RESULTS["results.tsv<br/>Experiment log"]
    
    HUMAN -->|"Edits and iterates"| PROGRAM
    PROGRAM -->|"Guides behavior"| AGENT
    AGENT -->|"Reads instructions from"| PROGRAM
    AGENT -->|"Modifies"| TRAIN
    AGENT -->|"Appends to"| RESULTS
    
    RESULTS -.->|"Informs next iteration"| HUMAN
```

The human operates exclusively through `program.md`, never directly touching `train.py` during autonomous operation [README.md:7](). This creates a meta-optimization loop where the human iterates on the "research org code" to maximize research velocity.

**Sources:** [README.md:7](), [README.md:15](), [program.md:1-115]()

---

# Page: Platform Adaptation and Forks

# Platform Adaptation and Forks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the strategy for adapting autoresearch to different hardware platforms through forking and parameter tuning. The core repository targets high-end NVIDIA H100 GPUs, but community forks enable operation on consumer hardware including MacOS and Windows RTX systems.

For general system parameters and their roles, see **3.3 System Parameters**. For modifying `train.py` during agent operation, see **8.1 Modifying train.py Effectively**.

## Fork Philosophy

The autoresearch core repository intentionally maintains a narrow platform focus to avoid code bloat and complexity. Rather than incorporating multi-platform abstractions, conditional logic, and fallback implementations, the project encourages forking for platform-specific adaptations. This design decision prioritizes:

1.  **Code clarity** - The reference implementation remains simple and readable.
2.  **H100 optimization** - Defaults are tuned for frontier hardware without compromise.
3.  **Community ownership** - Fork maintainers optimize for their target platforms.
4.  **Focused scope** - Core development concentrates on research methodology, not platform support.

The full-featured [nanochat](https://github.com/karpathy/nanochat) repository demonstrates multi-platform patterns (Flash Attention 3 fallbacks, generic device support, autodetection) that fork maintainers can reference when adapting autoresearch [README.md:68-70]().

**Sources:** [README.md:68-70]()

## Existing Platform Forks

Notable forks provide platform-specific adaptations:

| Fork | Platform | Repository | Key Adaptations |
| :--- | :--- | :--- | :--- |
| autoresearch-macos | MacOS | [miolini/autoresearch-macos](https://github.com/miolini/autoresearch-macos) | MacOS compatibility layer |
| autoresearch-mlx | MacOS MLX | [trevin-creator/autoresearch-mlx](https://github.com/trevin-creator/autoresearch-mlx) | Apple MLX backend |
| autoresearch-win-rtx | Windows RTX | [jsegov/autoresearch-win-rtx](https://github.com/jsegov/autoresearch-win-rtx) | Windows + consumer NVIDIA GPUs |

Each fork maintains the core autoresearch architecture (immutable `prepare.py`, mutable `train.py`, agent-driven experimentation) while adapting infrastructure and default parameters for their target platform [README.md:83-87]().

**Sources:** [README.md:83-87]()

## Parameter Tuning Strategy

Adapting autoresearch to smaller compute platforms requires systematic parameter reduction across both infrastructure (`prepare.py`) and model configuration (`train.py`).

### Parameter Location Mapping

```mermaid
graph TB
    subgraph "prepare.py - Infrastructure Parameters"
        P1["MAX_SEQ_LEN"]
        P2["vocab_size"]
        P3["EVAL_TOKENS"]
    end
    
    subgraph "train.py - Model Parameters"
        T1["DEPTH"]
        T2["WINDOW_PATTERN"]
        T3["TOTAL_BATCH_SIZE"]
        T4["DEVICE_BATCH_SIZE"]
    end
    
    subgraph "Dataset Selection - Data Source"
        D1["HuggingFace dataset"]
        D2["Data entropy level"]
    end
    
    P1 -->|"Controls sequence length"| MEM1["Memory footprint"]
    P2 -->|"Controls vocabulary"| MEM1
    P3 -->|"Controls validation time"| TIME1["Evaluation duration"]
    
    T1 -->|"Primary complexity knob"| MEM2["Model size"]
    T2 -->|"Attention efficiency"| PERF["Compute efficiency"]
    T3 -->|"Gradient accumulation steps"| MEM2
    T4 -->|"GPU batch size"| MEM2
    
    D1 -->|"Lower entropy → easier task"| CONV["Convergence speed"]
    D2 -->|"Affects model requirements"| CONV
    
    MEM1 --> TARGET["Target Platform Capability"]
    MEM2 --> TARGET
    TIME1 --> TARGET
    PERF --> TARGET
    CONV --> TARGET
```

**Sources:** [README.md:71-80]()

## Infrastructure Parameters (prepare.py)

These parameters are set during one-time data preparation and affect the fixed evaluation infrastructure.

### MAX_SEQ_LEN
**Location:** [prepare.py:17-17]()  
**Default:** 2048  
**Recommended range for small platforms:** 256-512  
Controls the maximum sequence length for training and evaluation. Reducing this parameter linearly decreases memory consumption and compute per forward/backward pass [README.md:75-75]().

### vocab_size
**Location:** [train.py:35-35]() (and tokenizer training configuration)  
**Default:** 32768 (Note: README mentions 8192 as a baseline for smaller runs)  
**Recommended range for small platforms:** 256-4096  
Controls BPE tokenizer vocabulary size. Reducing this parameter decreases embedding table size (`vocab_size × n_embd`). One can even use a byte-level tokenizer with 256 bytes [README.md:74-74]().

### EVAL_TOKENS
**Location:** [prepare.py:20-20]()  
**Default:** 40 * 524288  
**Tuning guidance:** Decrease proportionally with model size reduction.  
Controls total tokens evaluated during `evaluate_bpb()` calls. Reducing this parameter speeds up validation measurement but increases variance [README.md:76-76]().

**Sources:** [README.md:73-77](), [prepare.py:17-20]()

## Model Parameters (train.py)

These parameters control model architecture and training dynamics.

### DEPTH
**Location:** [train.py:348-348]()  
**Default:** 8  
**Recommended range for small platforms:** 2-4  
The primary single knob controlling model complexity. Many derived variables are functions of this [README.md:77-77]().

### WINDOW_PATTERN
**Location:** [train.py:40-40]()  
**Default:** "SSSL"  
**Recommended for small platforms:** "L"  
Controls alternating attention patterns. "SSSL" uses alternating Sliding window (banded) and Local (full) attention. On platforms without efficient banded kernels, "L" (all local) may be more efficient [README.md:78-78]().

### TOTAL_BATCH_SIZE
**Location:** [train.py:349-349]()  
**Default:** 524288 (2^19)  
**Recommended range for small platforms:** 16384-65536 (2^14 to 2^16)  
Controls total tokens per gradient update. Reducing this parameter increases update frequency but may require LR schedule adjustment [README.md:79-79]().

### DEVICE_BATCH_SIZE
**Location:** [train.py:352-352]()  
**Default:** Derived from `DEPTH` and `MAX_SEQ_LEN`  
Controls the actual GPU batch size. When reducing `MAX_SEQ_LEN`, increasing `DEVICE_BATCH_SIZE` helps maintain tokens per forward/backward pass [README.md:75-75]().

**Sources:** [README.md:75-79](), [train.py:40-40](), [train.py:348-352]()

## Dataset Selection

For small compute platforms, dataset choice critically affects convergence speed and model quality.

### Recommended Dataset: TinyStories

```mermaid
graph LR
    ORIG["Original Dataset<br/>Higher entropy<br/>Diverse topics"]
    TINY["TinyStories Dataset<br/>HuggingFace:<br/>karpathy/tinystories-gpt4-clean"]
    
    ORIG -->|"Requires larger models"| H100["H100 Platform<br/>DEPTH=8<br/>MAX_SEQ_LEN=2048"]
    
    TINY -->|"Lower entropy<br/>Narrow scope"| SMALL["Small Platform<br/>DEPTH=4<br/>MAX_SEQ_LEN=256"]
    
    H100 --> RES1["Coherent sampling<br/>across diverse topics"]
    SMALL --> RES2["Coherent sampling<br/>on short stories"]
```

The [TinyStories dataset](https://huggingface.co/datasets/karpathy/tinystories-gpt4-clean) contains GPT-4 generated short stories with significantly lower entropy. This allows small models to produce coherent results and visible progress [README.md:73-73]().

**Sources:** [README.md:73-74]()

## Scaling Strategy Decision Tree

The following diagram illustrates the decision process for parameter tuning:

```mermaid
graph TB
    START["Start: H100 defaults<br/>DEPTH=8, MAX_SEQ_LEN=2048"]
    
    CHECK_MEM["Does training fit<br/>in GPU memory?"]
    START --> CHECK_MEM
    
    CHECK_MEM -->|Yes| CHECK_TIME["Does experiment<br/>complete in ~5 minutes?"]
    CHECK_MEM -->|No: OOM| REDUCE_SEQ["Reduce MAX_SEQ_LEN<br/>2048→1024→512→256"]
    
    REDUCE_SEQ --> CHECK_STILL_OOM["Still OOM?"]
    CHECK_STILL_OOM -->|Yes| REDUCE_DEPTH["Reduce DEPTH<br/>8→6→4→2"]
    CHECK_STILL_OOM -->|No| COMPENSATE_BATCH["Increase DEVICE_BATCH_SIZE"]
    
    REDUCE_DEPTH --> CHECK_STILL_OOM2["Still OOM?"]
    CHECK_STILL_OOM2 -->|Yes| REDUCE_VOCAB["Reduce vocab_size"]
    CHECK_STILL_OOM2 -->|No| CHECK_TIME
    
    REDUCE_VOCAB --> CHECK_TIME
    COMPENSATE_BATCH --> CHECK_TIME
    
    CHECK_TIME -->|No: Too slow| SIMPLIFY_ATTN["Change WINDOW_PATTERN<br/>SSSL→L"]
    CHECK_TIME -->|Yes| CHECK_EVAL["Is evaluation<br/>too slow?"]
    
    SIMPLIFY_ATTN --> REDUCE_BATCH["Reduce TOTAL_BATCH_SIZE"]
    REDUCE_BATCH --> CHECK_EVAL
    
    CHECK_EVAL -->|Yes| REDUCE_EVAL["Reduce EVAL_TOKENS"]
    CHECK_EVAL -->|No| CONSIDER_DATA["Are val_bpb values<br/>improving slowly?"]
    
    REDUCE_EVAL --> CONSIDER_DATA
    
    CONSIDER_DATA -->|Yes| SWITCH_DATA["Switch to TinyStories"]
    CONSIDER_DATA -->|No| DONE["Configuration complete"]
```

**Sources:** [README.md:71-80]()

## Platform-Specific Considerations

### MacOS Platforms
*   **Challenges:** No CUDA support (requires MPS or MLX), integrated VRAM constraints.
*   **Recommendations:** Start with `DEPTH=2-4`, `MAX_SEQ_LEN=256-512`, and `WINDOW_PATTERN="L"`. Use TinyStories dataset [README.md:71-80]().

### Windows RTX Consumer GPUs
*   **Challenges:** VRAM constraints (8-16GB), different kernel performance vs. datacenter GPUs.
*   **Recommendations:** Start with `DEPTH=4-6`, monitor `peak_vram_mb` in `results.tsv`, and adjust `DEVICE_BATCH_SIZE` accordingly [README.md:71-80]().

**Sources:** [README.md:68-80]()

## Fork Adaptation Workflow

```mermaid
graph TB
    FORK["Fork autoresearch repository"]
    FORK --> MINIMAL["Run with H100 defaults"]
    MINIMAL --> OOM_CHECK{OOM or<br/>too slow?}
    OOM_CHECK -->|Yes| ITER_PARAMS["Iteratively reduce parameters"]
    OOM_CHECK -->|No| BASELINE["Establish baseline val_bpb"]
    ITER_PARAMS --> TEST_RUN["Test run: uv run train.py"]
    TEST_RUN --> SUCCESS{Completes?}
    SUCCESS -->|No| ITER_PARAMS
    SUCCESS -->|Yes| BASELINE
    BASELINE --> DOC_PARAMS["Document changes in README"]
    DOC_PARAMS --> UPDATE_PROGRAM["Update program.md"]
    UPDATE_PROGRAM --> AGENT_TEST["Test agent loop"]
```

**Sources:** [README.md:68-87]()

## Maintaining Comparability

Results are **not comparable across platforms**. The fixed 5-minute time budget means:
1.  Different platforms train different numbers of steps.
2.  Different model sizes achieve different `val_bpb` values.
3.  Optimal hyperparameters vary by platform.

Each fork establishes its own baseline. The process optimizes for the specific platform's constraints [README.md:64-65]().

**Sources:** [README.md:64-65]()

## Summary Table: Parameter Tuning Reference

| Parameter | File | H100 Default | Small Platform Range | Primary Effect |
| :--- | :--- | :--- | :--- | :--- |
| `MAX_SEQ_LEN` | `prepare.py` | 2048 | 256-512 | Memory, compute/pass |
| `vocab_size` | `train.py` | 32768 | 256-4096 | Embedding table size |
| `EVAL_TOKENS` | `prepare.py` | 40*524288 | 10*524288 | Validation time |
| `DEPTH` | `train.py` | 8 | 2-4 | Model size |
| `WINDOW_PATTERN` | `train.py` | "SSSL" | "L" | Attention efficiency |
| `TOTAL_BATCH_SIZE` | `train.py` | 524288 | 16384-65536 | Gradient accumulation |
| `DEVICE_BATCH_SIZE` | `train.py` | Derived | Adjust for memory | GPU memory usage |

**Sources:** [README.md:71-80](), [prepare.py:17-20](), [train.py:40-40](), [train.py:348-352]()

---

# Page: System Limitations and Future Work

# System Limitations and Future Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page documents the known limitations of the autoresearch system's current design, the tradeoffs made to achieve its goals, and potential extensions or improvements for future versions. The system is designed as a "bare bones baseline" [README.md:7-7]() to demonstrate autonomous research, prioritizing simplicity and reproducibility over feature completeness.

---

## Design Constraints and Their Impact

The autoresearch system deliberately enforces several hard constraints to enable autonomous operation and fair comparison. While these constraints simplify the system and ensure experimental validity, they also impose fundamental limitations on what kinds of research can be conducted.

### Single-File Modification Constraint

The most significant architectural limitation is that only `train.py` can be modified by the agent. All other components—`prepare.py` and `pyproject.toml`—are immutable.

**System Architecture Constraints:**

```mermaid
graph TB
    subgraph "Agent_Workspace"
        Agent["AI Agent (Claude/Codex)"]
    end
    
    subgraph "Immutable_Infrastructure"
        Prepare["prepare.py<br/>evaluate_bpb()<br/>make_dataloader()<br/>MAX_SEQ_LEN<br/>EVAL_TOKENS"]
        PyProject["pyproject.toml<br/>torch<br/>numpy<br/>tiktoken"]
    end
    
    subgraph "Mutable_Research_Code"
        Train["train.py<br/>GPT class<br/>MuonAdamW class<br/>TIME_BUDGET<br/>TOTAL_BATCH_SIZE"]
    end
    
    Agent -->|"CANNOT modify"| Prepare
    Agent -->|"CANNOT modify"| PyProject
    Agent -->|"CAN modify"| Train
    
    Train -->|"imports from"| Prepare
    
    Prepare -.->|"constrains"| Train
    Prepare -.->|"evaluates"| Train
```

**Sources:** [README.md:13-15](), [README.md:63-63](), [README.md:55-59]()

**Impact:**
- **Fixed Context:** The agent cannot experiment with different sequence lengths because `MAX_SEQ_LEN` is defined as a constant in `prepare.py` [prepare.py:10-10]().
- **Static Evaluation:** The agent cannot modify the evaluation metric `val_bpb` or the amount of data used for validation (`EVAL_TOKENS`) [prepare.py:12-12]().
- **Dependency Lock:** The agent cannot add new libraries (e.g., custom kernels or logging tools) because `pyproject.toml` is off-limits.
- **Data Pipeline:** The agent cannot modify the dataloader implementation or the BOS-aligned packing strategy [prepare.py:157-195]().

---

### Fixed Time Budget Limitation

All experiments run for a **fixed 5-minute time budget** (wall clock) [README.md:17-17](). This is enforced in `train.py` by checking the elapsed time against the budget.

**Current Implementation Constraints:**

| Constraint | Value | Location | Modifiable |
|------------|-------|----------|------------|
| Training time | 5 minutes | `train.py:TIME_BUDGET` | Yes (by Agent) |
| Sequence length | 2048 | `prepare.py:MAX_SEQ_LEN` | No |
| Eval tokens | ~20.9M | `prepare.py:EVAL_TOKENS` | No |
| GPU count | 1 | System Design | No |

**Sources:** [README.md:17-18](), [README.md:64-64](), [prepare.py:10-12]()

**Limitations:**
1. **No Scaling Law Exploration:** Research on scaling laws requires varying both model size and training duration; a fixed budget prevents exploring long-term convergence [README.md:64-64]().
2. **Platform Dependency:** Because the budget is wall-clock time, results on an H100 are not directly comparable to results on a consumer GPU, as the H100 will process significantly more tokens in 5 minutes [README.md:64-64]().
3. **Startup Overhead:** The 5-minute timer typically excludes startup/compilation [README.md:17-17](), but high-complexity models may suffer from long compilation times that aren't captured in the training efficiency metric.

---

### Evaluation Harness Immutability

The `evaluate_bpb()` function in `prepare.py` is the ground truth and cannot be changed by the agent [README.md:13-13]().

**Data and Evaluation Flow:**

```mermaid
graph LR
    subgraph "Execution_Environment"
        Train["train.py<br/>main loop"]
        EvalFunc["prepare.py:evaluate_bpb()"]
    end

    subgraph "Data_Artifacts"
        ValData["~/.cache/autoresearch/data/<br/>shard_06542.parquet"]
        Tokenizer["~/.cache/autoresearch/tokenizer/<br/>token_bytes.pt"]
    end
    
    Train -->|"calls after 5 min"| EvalFunc
    EvalFunc -->|"loads"| ValData
    EvalFunc -->|"uses"| Tokenizer
    EvalFunc -->|"returns"| BPB["val_bpb<br/>(bits per byte)"]
    
    Agent["AI Agent"] -.->|"CANNOT modify"| EvalFunc
    Agent -->|"reads"| BPB
    Agent -->|"decides keep/discard"| BPB
```

**Sources:** [prepare.py:210-243](), [README.md:17-18](), [README.md:55-55]()

**Limitations:**
1. **Single Objective:** The agent only optimizes for `val_bpb`. It does not explicitly optimize for inference latency or parameter count unless they indirectly affect training throughput within the 5-minute window.
2. **Static Validation Set:** The system always evaluates on a fixed shard (`shard_06542.parquet`), which may lead to overfitting the validation set over hundreds of generations [prepare.py:211-215]().

---

## Resource and Scalability Limitations

### Single GPU and VRAM Constraints

The system is strictly designed for a single NVIDIA GPU [README.md:23-23]().

**Current Resource Management:**
- **VRAM Soft Constraint:** The agent is generally instructed to respect hardware limits. Peak VRAM is tracked via `torch.cuda.max_memory_allocated()`.
- **Platform Specificity:** The current implementation requires NVIDIA GPUs and does not natively support CPU or MPS to avoid "code bloat" [README.md:68-70]().

**Limitations:**
1. **Model Size Ceiling:** Models are limited by the memory of a single GPU (e.g., ~80GB on H100). There is no support for DeepSpeed, FSDP, or model sharding.
2. **No Multi-GPU Parallelism:** The agent cannot run data-parallel training to increase the effective batch size or throughput.

---

### Sequential Experimentation

The research loop is inherently sequential. The agent performs one experiment, evaluates it, and then decides on the next step.

```mermaid
stateDiagram-v2
    [*] --> Experiment_1: "t=0"
    Experiment_1 --> Experiment_2: "t=7 min"
    Experiment_2 --> Experiment_3: "t=14 min"
    Experiment_3 --> Experiment_4: "t=21 min"
    
    note right of Experiment_1
        Sequential bottleneck:
        - Setup/Compile
        - 5 min train.py execution
        - evaluate_bpb() run
    end note
```

**Sources:** [README.md:64-64](), [README.md:17-17]()

**Limitations:**
1. **Low Throughput:** At ~12 experiments per hour [README.md:64-64](), the search space exploration is slow compared to parallel hyperparameter sweeps.
2. **Greedy Search:** The standard workflow implements a greedy hill-climbing search. It cannot easily explore "valleys" (temporary performance drops) to reach higher peaks later without human intervention in the branching logic.

---

## Future Work and Potential Enhancements

Based on the current limitations, several areas for future development are identified:

### 1. Compute-Optimal Scaling
Transitioning from a **Time Budget** to a **Compute Budget** (total FLOPs). This would allow the agent to choose between training a small model for many tokens or a large model for fewer tokens within the same "energy" envelope, making results comparable across different hardware.

### 2. Multi-Agent Collaboration
Implementing a "Research Org" where multiple agents work on different branches of the code simultaneously, occasionally merging successful architectural changes or performing tournament-style selections.

### 3. Automated Meta-Analysis
Currently, analysis is often performed by a human using tools like `analysis.ipynb`. Future work could involve the agent running its own analysis on `results.tsv` [README.md:23-23]() to identify scaling trends or hyperparameter correlations before proposing the next batch of experiments.

### 4. Dynamic Data and Evaluation
Allowing the agent to modify the data curriculum or the tokenizer vocabulary size. To maintain the validity of the `val_bpb` metric, this would require a more sophisticated normalization layer in `prepare.py`.

### 5. Advanced Hardware Support
Expanding the system to support Apple Silicon (MPS) or multi-GPU setups. While currently avoided to prevent "code bloat" [README.md:68-70](), forks are encouraged to explore these platforms by adjusting parameters like `MAX_SEQ_LEN`, `DEPTH`, and `WINDOW_PATTERN` [README.md:71-80]().

**Sources:** [README.md:7-18](), [README.md:68-80](), [prepare.py:10-12]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prepare.py](prepare.py)
- [train.py](train.py)

</details>



This page provides quick-reference documentation for files, commands, and parameters in the autoresearch system. Use this page for fast lookup of code entities, command syntax, and configuration values.

---

## 9.1. File Reference

### Repository Files

**File System Organization**

```mermaid
graph TB
    subgraph repo["Repository Root"]
        prepare["prepare.py<br/>IMMUTABLE<br/>download_data(), train_tokenizer(),<br/>make_dataloader(), evaluate_bpb()"]
        train["train.py<br/>MUTABLE<br/>GPT, MuonAdamW, training_loop()"]
        program["program.md<br/>HUMAN-EDITABLE<br/>Agent instructions"]
        pyproject["pyproject.toml<br/>CONFIG<br/>Dependencies"]
        results["results.tsv<br/>GENERATED<br/>commit|val_bpb|memory_gb|status|desc"]
        analysis["analysis.ipynb<br/>TOOL<br/>Visualization"]
        runlog["run.log<br/>GENERATED<br/>Per-run output"]
        gitignore[".gitignore<br/>CONFIG<br/>Excludes cache/artifacts"]
    end
    
    subgraph cache["~/.cache/autoresearch/"]
        datadir["data/<br/>shard_*.parquet<br/>6543 shards"]
        tokpkl["tokenizer.pkl<br/>tiktoken.Encoding"]
        tokbytes["token_bytes.pt<br/>torch.Tensor"]
    end
    
    prepare -.->|"creates"| datadir
    prepare -.->|"creates"| tokpkl
    prepare -.->|"creates"| tokbytes
    train -->|"imports from"| prepare
    train -->|"reads"| datadir
    train -->|"reads"| tokpkl
    train -->|"reads"| tokbytes
    train -->|"writes"| runlog
    runlog -.->|"parsed into"| results
    results -.->|"read by"| analysis
```

Sources: [README.md:11-15](), [README.md:52-59]()

### Core Files

| File | Modification Policy | Purpose | Key Code Entities |
|------|---------------------|---------|-------------------|
| `prepare.py` | **IMMUTABLE** (never modify) | Data preparation and evaluation infrastructure | `download_data()`, `train_tokenizer()`, `make_dataloader()`, `evaluate_bpb()`, `Tokenizer` |
| `train.py` | **MUTABLE** (agent modifies) | Model architecture, optimizer, training loop | `GPT`, `CausalSelfAttention`, `MLP`, `MuonAdamW`, `GPTConfig` |
| `program.md` | **HUMAN-EDITABLE** | Research objectives and agent instructions | Agent protocol, decision rules |
| `pyproject.toml` | **CONFIG** | Python dependencies | `torch`, `tiktoken`, `rustbpe`, `pyarrow` |
| `results.tsv` | **GENERATED** | Tab-separated experiment log | Columns: `commit`, `val_bpb`, `memory_gb`, `status`, `description` |
| `analysis.ipynb` | **TOOL** | Post-experiment visualization | Plotting code, statistics computation |
| `run.log` | **GENERATED** | Per-experiment console output | Training logs, metrics, errors |

Sources: [README.md:11-16](), [README.md:52-59]()

### Cache Directory Structure

**Cache Directory Layout**

```mermaid
graph TB
    cache["~/.cache/autoresearch/<br/>CACHE_DIR"]
    
    cache --> data["data/<br/>DATA_DIR"]
    cache --> tokenizer["tokenizer/<br/>TOKENIZER_DIR"]
    
    data --> shard0["shard_00000.parquet"]
    data --> shardN["..."]
    data --> shard6542["shard_06542.parquet<br/>VAL_SHARD"]
    
    tokenizer --> tokpkl["tokenizer.pkl<br/>tiktoken.Encoding object"]
    tokenizer --> tokbytes["token_bytes.pt<br/>torch.Tensor"]
```

| Path | Variable Name | Content | Created By |
|------|---------------|---------|------------|
| `~/.cache/autoresearch/` | `CACHE_DIR` | Cache root directory | [prepare.py:38]() |
| `~/.cache/autoresearch/data/` | `DATA_DIR` | Parquet data shards | [prepare.py:39]() |
| `~/.cache/autoresearch/tokenizer/` | `TOKENIZER_DIR` | Tokenizer artifacts | [prepare.py:40]() |
| `.../data/shard_06542.parquet` | `VAL_SHARD` | Validation data (last shard) | [prepare.py:43-44]() |
| `.../tokenizer/tokenizer.pkl` | — | Trained BPE tokenizer | [prepare.py:143]() |
| `.../tokenizer/token_bytes.pt` | — | UTF-8 byte length lookup table | [prepare.py:144]() |

Sources: [prepare.py:38-45](), [prepare.py:141-188]()

---

## 9.2. Command Reference

### Setup Commands (One-Time)

| Command | Purpose | Duration | Output |
|---------|---------|----------|--------|
| `curl -LsSf https://astral.sh/uv/install.sh \| sh` | Install `uv` manager | ~10 sec | `uv` binary |
| `uv sync` | Install dependencies | ~1-2 min | `.venv/` populated |
| `uv run prepare.py` | Full data/tokenizer prep | ~2-5 min | Cache populated |
| `uv run prepare.py --num-shards 8` | Partial data download | ~1 min | Testing cache |

Sources: [README.md:25-34](), [prepare.py:5-10]()

### Experiment Commands

| Command | Purpose | Duration | Output |
|---------|---------|----------|--------|
| `uv run train.py` | Run single experiment | ~5-6 min | `run.log` |
| `git commit -m "desc"` | Log experiment change | Instant | New Git commit |
| `git reset HEAD~1` | Discard failed experiment | Instant | Reverts `train.py` |

Sources: [README.md:36-37](), [README.md:63-64]()

---

## 9.3. Constants and Parameters

### Infrastructure Constants (prepare.py)

**Fixed System Parameters**

```mermaid
graph TB
    subgraph prepare["prepare.py Constants"]
        MAX_SEQ_LEN["MAX_SEQ_LEN = 2048"]
        TIME_BUDGET["TIME_BUDGET = 300"]
        EVAL_TOKENS["EVAL_TOKENS = 40 * 524288"]
        VOCAB_SIZE["VOCAB_SIZE = 8192"]
    end
    
    subgraph functions["prepare.py Functions"]
        dataloader["make_dataloader()"]
        evaluate["evaluate_bpb()"]
    end
    
    MAX_SEQ_LEN --> dataloader
    MAX_SEQ_LEN --> evaluate
    EVAL_TOKENS --> evaluate
    VOCAB_SIZE --> evaluate
```

| Constant | Value | Purpose | Location |
|----------|-------|---------|----------|
| `MAX_SEQ_LEN` | 2048 | Context length | [prepare.py:30]() |
| `TIME_BUDGET` | 300 | 5-minute limit (seconds) | [prepare.py:31]() |
| `EVAL_TOKENS` | 20,971,520 | Validation token count | [prepare.py:32]() |
| `VOCAB_SIZE` | 8192 | BPE vocabulary size | [prepare.py:45]() |
| `SPLIT_PATTERN`| GPT-4 style | BPE regex pattern | [prepare.py:48]() |

Sources: [prepare.py:30-51]()

### Model Hyperparameters (train.py)

**Agent-Modifiable Parameters**

```mermaid
graph TB
    subgraph config["GPTConfig (train.py)"]
        n_layer["n_layer = 12"]
        n_head["n_head = 6"]
        n_embd["n_embd = 768"]
        window["window_pattern = 'SSSL'"]
    end
    
    subgraph loop["Training Loop"]
        TOTAL_BATCH["TOTAL_BATCH_SIZE = 2**19"]
        DEVICE_BATCH["DEVICE_BATCH_SIZE = 16"]
    end
```

| Parameter | Default | Purpose | Location |
|-----------|---------|---------|----------|
| `n_layer` | 12 | Number of transformer blocks | [train.py:36]() |
| `n_head` | 6 | Number of attention heads | [train.py:37]() |
| `n_embd` | 768 | Embedding dimension | [train.py:39]() |
| `window_pattern`| `"SSSL"` | Sliding window attention pattern | [train.py:40]() |
| `TOTAL_BATCH_SIZE` | 524,288 | Target tokens per update | [train.py:270]() |
| `DEVICE_BATCH_SIZE`| 16 | Per-step batch size | [train.py:271]() |

Sources: [train.py:32-41](), [train.py:270-271]()

---

## Key Function Signatures

### prepare.py Exports

| Function | Signature | Purpose |
|----------|-----------|---------|
| `make_dataloader` | `(tokenizer, B, T, split)` | Yields (x, y, epoch) |
| `evaluate_bpb` | `(model, tokenizer, batch_size)` | Computes validation BPB |
| `Tokenizer` | `class` | BPE encoding/decoding |

Sources: [prepare.py:260-349]()

### train.py Components

| Class/Function | Purpose | Location |
|----------------|---------|----------|
| `GPT` | Core transformer model | [train.py:124]() |
| `CausalSelfAttention` | Attention with optional Value Embedding | [train.py:61]() |
| `MuonAdamW` | Hybrid matrix/vector optimizer | [train.py:214]() |
| `has_ve` | Value Embedding layer logic | [train.py:47]() |

Sources: [train.py:47-214]()

---

# Page: File Reference

# File Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [prepare.py](prepare.py)
- [program.md](program.md)
- [train.py](train.py)

</details>



This page provides a complete reference of all files in the `autoresearch` system, their locations, purposes, and modification policies. The system is designed around a clear separation between immutable infrastructure and the mutable training code that the AI agent optimizes.

---

## File Categories Overview

The system architecture is divided into three functional layers: the **Human Layer** (strategic instructions), the **Agent Layer** (autonomous execution and code modification), and the **Infrastructure Layer** (data, evaluation, and environment).

### System Data Flow and Modification Roles

The following diagram illustrates how the AI agent interacts with the codebase, distinguishing between what it reads, what it modifies, and what it generates as output.

**System Entity Relationship Diagram**
```mermaid
graph TB
    subgraph "InfrastructureLayer(Immutable)"
        prepare_py["prepare.py<br/>(Data/Eval)"]
        pyproject_toml["pyproject.toml<br/>(Dependencies)"]
        readme_md["README.md<br/>(Docs)"]
    end
    
    subgraph "HumanLayer(Strategic)"
        program_md["program.md<br/>(Research Org Code)"]
    end
    
    subgraph "AgentLayer(Mutable)"
        train_py["train.py<br/>(Model/Opt/Loop)"]
    end
    
    subgraph "ArtifactLayer(Generated)"
        results_tsv["results.tsv<br/>(Experiment Log)"]
        run_log["run.log<br/>(Console Output)"]
        progress_png["progress.png<br/>(Visualization)"]
    end
    
    Agent["AIAgent<br/>(Claude/Codex)"]
    
    Agent -->|Reads Instructions| program_md
    Agent -->|Modifies| train_py
    Agent -->|Executes| train_py
    Agent -->|Parses| run_log
    Agent -->|Appends| results_tsv
    
    train_py -->|Imports Utilities| prepare_py
    train_py -->|Writes Output| run_log
```
**Sources:** [README.md:11-18](), [README.md:54-59](), [program.md:12-31]()

---

## Core System Files

### 1. train.py (The Mutable Core)
**Modification Policy:** **FULLY MUTABLE**. This is the only file the agent is permitted to edit.

`train.py` contains the entire training pipeline. It is a self-contained script that defines the model architecture, the optimization strategy, and the training loop.

*   **Key Components:**
    *   `GPT` Class: The main model implementation [train.py:124-210]().
    *   `MuonAdamW` Class: The hybrid optimizer combining Muon for internal 2D parameters and AdamW for others [train.py:357-428]().
    *   **Architecture Details:** Includes Multi-scale residuals, Value Embeddings (ResFormer), and Rotary Embeddings (RoPE) [train.py:134-145]().
    *   **Training Loop:** A time-aware loop that executes for exactly `TIME_BUDGET` seconds, using gradient accumulation to hit `TOTAL_BATCH_SIZE` [train.py:544-606]().

**Sources:** [README.md:14](), [train.py:1-632]()

### 2. prepare.py (Data and Evaluation)
**Modification Policy:** **IMMUTABLE**. This file provides the "ground truth" for experiments.

`prepare.py` handles the one-time setup and provides runtime utilities that must remain constant to ensure fair comparisons between different versions of `train.py`.

*   **Key Functions:**
    *   `train_tokenizer()`: Trains a BPE tokenizer using `rustbpe` and converts it to a `tiktoken` encoding [prepare.py:141-182]().
    *   `make_dataloader()`: Implements a BOS-aligned, best-fit packing dataloader for 100% token utilization [prepare.py:260-322]().
    *   `evaluate_bpb()`: The critical evaluation harness that calculates bits-per-byte based on the fixed validation shard [prepare.py:328-350]().

**Sources:** [README.md:13](), [prepare.py:1-374]()

### 3. program.md (Agent Instructions)
**Modification Policy:** **HUMAN-EDITABLE**. This file represents the "Research Org Code."

`program.md` provides the prompt and operational constraints for the AI agent. It defines the research loop, the decision logic for keeping/discarding experiments, and the formatting for `results.tsv`.

*   **Key Protocols:**
    *   **Research Loop:** An 8-step autonomous cycle involving hacking `train.py`, committing, and verifying results [program.md:94-106]().
    *   **Simplicity Criterion:** Rejection of complex changes that yield only marginal gains; preference for code deletions that maintain performance [program.md:37]().
    *   **Git Strategy:** Instructions for branch management (e.g., `autoresearch/<tag>`) and `git reset` on failed experiments [program.md:9-10](), [program.md:104]().

**Sources:** [README.md:15](), [program.md:1-115]()

---

## Technical File Reference Table

| File Path | Type | Modification Rule | Role in System |
| :--- | :--- | :--- | :--- |
| `train.py` | Python Script | **Agent-Mutable** | Defines model, optimizer, and training loop. |
| `prepare.py` | Python Script | **Immutable** | Data downloading, tokenizer training, and `evaluate_bpb`. |
| `program.md` | Markdown | **Human-Mutable** | Instructions, goals, and protocol for the AI agent. |
| `pyproject.toml` | TOML | **Immutable** | Dependency management via `uv`. |
| `results.tsv` | TSV Data | **Agent-Append** | 5-column log of every experiment attempt (untracked). |
| `progress.png` | Image | **Generated** | Visualization of `val_bpb` progress over time. |
| `analysis.ipynb` | Notebook | **Human-Tool** | Post-hoc analysis of the `results.tsv` log. |
| `.gitignore` | Config | **Immutable** | Prevents tracking of caches, local logs, and results. |

**Sources:** [README.md:54-59](), [.gitignore:1-23](), [program.md:66-88]()

---

## Data and Cache Structure

The system uses a local cache to store heavy artifacts, ensuring that `train.py` can start instantly without re-processing data.

**File System and Code Entity Mapping**
```mermaid
graph TD
    subgraph "LocalWorkspace(GitTracked)"
        root["/"]
        root --- train_py_file["train.py"]
        root --- prepare_py_file["prepare.py"]
        root --- results_tsv_file["results.tsv (Ignored)"]
    end

    subgraph "SystemCache(~/.cache/autoresearch/)"
        cache_dir["CacheRoot"]
        
        subgraph "DataShards(Parquet)"
            data_dir["data/"]
            data_dir --- shard_train["shard_00000.parquet ... shard_06541.parquet"]
            data_dir --- shard_val["shard_06542.parquet (VAL_SHARD)"]
        end
        
        subgraph "TokenizerArtifacts"
            tok_dir["tokenizer/"]
            tok_dir --- tok_pkl["tokenizer.pkl (tiktoken.Encoding)"]
            tok_dir --- tok_bytes["token_bytes.pt (Length Map)"]
        end
    end

    prepare_py_file -->|DownloadsTo| data_dir
    prepare_py_file -->|SavesTo| tok_dir
    train_py_file -->|LoadsFrom| cache_dir
```
**Sources:** [prepare.py:38-45](), [prepare.py:91-113](), [prepare.py:184-210]()

### Artifact Details

*   **results.tsv:** Contains five columns: `commit`, `val_bpb`, `memory_gb`, `status`, and `description` [program.md:70-78](). It is explicitly excluded from Git tracking [.gitignore:23]().
*   **token_bytes.pt:** A PyTorch tensor mapping `token_id` to its UTF-8 byte length, essential for calculating bits-per-byte independently of vocabulary size [prepare.py:184-210]().
*   **run.log:** A transient file used by the agent to capture the output of `uv run train.py` and extract metrics via `grep` [program.md:99-100]().

---

## Configuration and Environment

### pyproject.toml
This file defines the technical environment. It specifies requirements and manages dependencies including `torch`, `tiktoken`, `rustbpe`, and `pyarrow` [README.md:23-31]().

### .gitignore
The system explicitly ignores large data caches and session-specific agent files to keep the repository clean.
*   **Ignored:** `__pycache__`, `.venv`, `worktrees/`, `results/`, `queue/`, `results.tsv`, and agent-specific prompt files like `CLAUDE.md` or `AGENTS.md`.

**Sources:** [.gitignore:1-23]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [program.md](program.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive reference of all command-line operations used in the autoresearch workflow. Commands are organized by phase: initial setup, agent operation, and version control.

## Initial Setup Commands

These commands are executed once to prepare the autoresearch environment. They establish dependencies, data, and tokenizer artifacts.

| Command | Purpose | Execution Context | Notes |
|---------|---------|-------------------|-------|
| `curl -LsSf https://astral.sh/uv/install.sh \| sh` | Install uv package manager | Shell (one-time) | Required if `uv` is not already installed [README.md:28-28]() |
| `uv sync` | Install Python dependencies | Project root | Installs PyTorch and other packages defined in `pyproject.toml` [README.md:31-31]() |
| `uv run prepare.py` | Prepare data and tokenizer | Project root | Downloads shards and trains BPE tokenizer (~2 min) [README.md:34-34]() |

**Sources:** [README.md:25-38](), [program.md:15-15]()

### Setup Command Flow

The following diagram illustrates the transition from a fresh clone to a state ready for autonomous research, mapping natural language setup steps to specific CLI commands.

**Diagram: Setup Workflow to Code Execution**
```mermaid
graph TB
    START["User: fresh clone"] --> CHECK_UV{"uv installed?"}
    CHECK_UV -->|No| INSTALL["curl -LsSf https://astral.sh/uv/install.sh | sh"]
    CHECK_UV -->|Yes| SYNC
    INSTALL --> SYNC["uv sync<br/>(install dependencies)"]
    SYNC --> CHECK_CACHE{"~/.cache/autoresearch/<br/>exists?"}
    CHECK_CACHE -->|No| PREPARE["uv run prepare.py<br/>(download data, train tokenizer)"]
    CHECK_CACHE -->|Yes| READY
    PREPARE --> READY["Setup Complete"]
    READY --> BASELINE["uv run train.py<br/>(verify setup)"]
    BASELINE --> AGENT["Ready for agent operation"]
```

**Sources:** [README.md:25-40](), [program.md:15-15]()

## Agent Operation Commands

These commands are executed repeatedly by the autonomous agent during the experiment loop. The agent operates these commands without human intervention.

### Core Experiment Commands

| Command | Purpose | Frequency | Expected Output |
|---------|---------|-----------|-----------------|
| `uv run train.py` | Execute 5-minute training run | Per experiment | Prints metrics summary to stdout [README.md:37-37]() |
| `uv run train.py > run.log 2>&1` | Execute with full output capture | Per experiment (agent) | Redirects all output to `run.log` [program.md:99-99]() |

**Sources:** [README.md:36-37](), [program.md:23-23](), [program.md:99-99]()

### Metric Extraction Commands

The agent uses standard shell utilities to parse the training log and determine the success of an experiment.

| Command | Purpose | Output Format |
|---------|---------|---------------|
| `grep "^val_bpb:" run.log` | Extract primary metric | `val_bpb: 0.997900` [program.md:61-61]() |
| `grep "^val_bpb:\|^peak_vram_mb:" run.log` | Extract key metrics | Multi-line metrics [program.md:100-100]() |
| `tail -n 50 run.log` | Debug crashes | Python stack trace [program.md:101-101]() |

**Sources:** [program.md:60-62](), [program.md:100-101]()

### Experiment Loop Command Sequence

This diagram maps the high-level "Experiment Loop" logic described in `program.md` to the specific code-level commands used to execute it.

**Diagram: Autonomous Research Loop Logic**
```mermaid
graph TB
    LOOP_START["Enter Experiment Loop"] --> EDIT["Edit train.py<br/>(agent modifies code)"]
    EDIT --> COMMIT["git commit -m 'description'"]
    COMMIT --> RUN["uv run train.py > run.log 2>&1"]
    RUN --> EXTRACT["grep '^val_bpb:\|^peak_vram_mb:' run.log"]
    EXTRACT --> CHECK_OUTPUT{"Grep output<br/>empty?"}
    
    CHECK_OUTPUT -->|Yes: Crash| TAIL["tail -n 50 run.log<br/>(read traceback)"]
    TAIL --> FIX{"Simple fix<br/>possible?"}
    FIX -->|Yes| EDIT
    FIX -->|No| LOG_CRASH["Append to results.tsv<br/>status=crash, val_bpb=0.0"]
    LOG_CRASH --> RESET_CRASH["git reset --hard HEAD~1"]
    RESET_CRASH --> LOOP_START
    
    CHECK_OUTPUT -->|No: Success| PARSE["Parse val_bpb value"]
    PARSE --> COMPARE{"val_bpb <<br/>previous_best?"}
    
    COMPARE -->|Yes: Improvement| LOG_KEEP["Append to results.tsv<br/>status=keep"]
    LOG_KEEP --> LOOP_START
    
    COMPARE -->|No: No Improvement| LOG_DISCARD["Append to results.tsv<br/>status=discard"]
    LOG_DISCARD --> RESET_DISCARD["git reset --hard HEAD~1"]
    RESET_DISCARD --> LOOP_START
```

**Sources:** [program.md:94-110]()

## Version Control Commands

Git commands manage experiment branches and track the optimization frontier. The agent uses Git to create checkpoints and revert failed experiments.

### Branch Management

| Command | Purpose | Execution Phase | Example |
|---------|---------|-----------------|---------|
| `git checkout -b autoresearch/<tag>` | Create new experiment branch | Initial setup | `git checkout -b autoresearch/mar5` [program.md:10-10]() |

### Experiment Tracking

| Command | Purpose | When Executed | Effect |
|---------|---------|---------------|--------|
| `git commit -m "description"` | Save experiment state | After editing `train.py` | Creates commit with 7-char hash [program.md:98-98]() |
| `git reset --hard HEAD~1` | Discard failed experiment | After discard/crash decision | Reverts to previous commit [program.md:104-104]() |

**Sources:** [program.md:9-10](), [program.md:96-104]()

## File I/O and Redirection

### Output Redirection Rationale
The agent is instructed to use `uv run train.py > run.log 2>&1` [program.md:99-99](). This redirection is critical because:
1. It prevents the agent's context window from being flooded with thousands of lines of training logs [program.md:99-99]().
2. It allows for post-hoc analysis of the `run.log` using `grep` and `tail` [program.md:100-101]().

### Results File Handling
The `results.tsv` file is the primary record of the research progress. It is tab-separated to avoid breaking on commas within descriptions [program.md:66-66]().

| Operation | Command/Format |
|-----------|----------------|
| Header | `commit\tval_bpb\tmemory_gb\tstatus\tdescription` [program.md:71-71]() |
| Append Result | `<hash>\t<val>\t<mem>\t<status>\t<desc>` [program.md:83-88]() |

**Note:** `results.tsv` should remain untracked by Git to avoid merge conflicts or bloat in the experiment branch [program.md:102-102]().

**Sources:** [program.md:66-88](), [program.md:99-102]()

## Complete Command Reference Table

| Category | Command | Purpose |
|----------|---------|---------|
| **Setup** | `uv sync` | Install dependencies [README.md:31-31]() |
| **Setup** | `uv run prepare.py` | One-time data prep [README.md:34-34]() |
| **Execution** | `uv run train.py` | Run 5-min training [README.md:37-37]() |
| **Git** | `git checkout -b autoresearch/<tag>` | Initialize branch [program.md:10-10]() |
| **Git** | `git commit -m "..."` | Checkpoint experiment [program.md:98-98]() |
| **Git** | `git reset --hard HEAD~1` | Revert failed change [program.md:104-104]() |
| **Analysis** | `grep "^val_bpb:" run.log` | Extract primary metric [program.md:61-61]() |
| **Analysis** | `tail -n 50 run.log` | Diagnose crash [program.md:101-101]() |

**Sources:** [README.md:25-40](), [program.md:9-110]()

---

# Page: Constants and Parameters

# Constants and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)
- [train.py](train.py)

</details>



This page provides a comprehensive reference for all constants and parameters in the autoresearch codebase. These values fall into two critical categories:

1.  **Immutable Constants** (in `prepare.py`) — Fixed infrastructure constraints that ensure fair comparison across all experiments.
2.  **Mutable Parameters** (in `train.py`) — Hyperparameters and architectural settings the AI agent is encouraged to modify.

## Purpose and Scope

This reference documents:
- All immutable constants defined in [prepare.py:27-32]().
- All mutable hyperparameters defined in [train.py:432-451]().
- Data and Tokenizer configuration in [prepare.py:38-51]().
- The relationship between these values and the training loop in [train.py]().

## Immutable vs. Mutable: System Boundaries

The system enforces a strict boundary between infrastructure (immutable) and research (mutable). This ensures that any improvement in the primary metric (`val_bpb`) is due to architectural or algorithmic innovation rather than simply increasing the compute budget.

### Natural Language to Code Entity Mapping

The following diagram bridges the high-level research concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageResearchConcepts"["Natural Language Research Concepts"]
        TimeBudget["'5-Minute Training'"]
        ContextWindow["'2048 Token Context'"]
        FairEval["'Standardized Evaluation'"]
        ArchSearch["'Model Architecture'"]
        OptSearch["'Optimizer Tuning'"]
    end

    subgraph "CodeEntitySpacePrepare"["Code Entity Space (prepare.py)"]
        C_TB["TIME_BUDGET = 300"]
        C_MSL["MAX_SEQ_LEN = 2048"]
        C_ET["EVAL_TOKENS = 40 * 524288"]
        F_EVAL["evaluate_bpb()"]
    end

    subgraph "CodeEntitySpaceTrain"["Code Entity Space (train.py)"]
        P_DEPTH["DEPTH = 12"]
        P_LR["MATRIX_LR = 0.02"]
        P_WP["WINDOW_PATTERN = 'SSSL'"]
        C_GPT["class GPT(nn.Module)"]
    end

    TimeBudget --> C_TB
    ContextWindow --> C_MSL
    FairEval --> C_ET
    FairEval --> F_EVAL
    
    ArchSearch --> P_DEPTH
    ArchSearch --> P_WP
    ArchSearch --> C_GPT
    OptSearch --> P_LR
```

**Sources:** [prepare.py:26-32](), [train.py:429-451](), [train.py:124-148]()

---

## Immutable Constants (prepare.py)

These constants are defined at the top of `prepare.py` and are imported by `train.py`. They represent the "rules of the game."

| Constant | Value | Unit | Role |
| :--- | :--- | :--- | :--- |
| `MAX_SEQ_LEN` | `2048` | tokens | The fixed context window for training and evaluation. [prepare.py:30]() |
| `TIME_BUDGET` | `300` | seconds | The wall-clock limit for the training loop. [prepare.py:31]() |
| `EVAL_TOKENS` | `20,971,520` | tokens | The total volume of data processed during validation. [prepare.py:32]() |

### Data and Tokenizer Configuration

These values define the environment and dataset characteristics.

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `VOCAB_SIZE` | `8192` | The size of the BPE vocabulary trained by `rustbpe`. [prepare.py:45]() |
| `VAL_SHARD` | `6542` | The specific data shard reserved for validation. [prepare.py:43]() |
| `SPLIT_PATTERN` | `r"..."` | The GPT-4 style regex used for BPE tokenization. [prepare.py:48]() |
| `BOS_TOKEN` | `"<|reserved_0|>"` | The token used to signify the start of a sequence. [prepare.py:51]() |

**Sources:** [prepare.py:26-52]()

---

## Mutable Parameters (train.py)

These parameters are located in the "Hyperparameters" section of `train.py`. The AI agent modifies these values to find better performing models.

### Model Scaling and Architecture

The model dimensions are derived from `DEPTH` and `ASPECT_RATIO` to ensure compatibility with attention head requirements.

| Parameter | Default | Logic / Purpose |
| :--- | :--- | :--- |
| `DEPTH` | `12` | Number of transformer layers. [train.py:450]() |
| `ASPECT_RATIO` | `64` | Multiplier for width: `base_dim = DEPTH * ASPECT_RATIO`. [train.py:433]() |
| `HEAD_DIM` | `128` | Dimension per attention head. [train.py:434]() |
| `WINDOW_PATTERN` | `"SSSL"` | Pattern of Sliding (S) vs Long (L) attention layers. [train.py:435]() |

**Derived Width Calculation:**
The `model_dim` is calculated in `train.py` to be a multiple of `HEAD_DIM` for clean head splitting:
`model_dim = ((base_dim + HEAD_DIM - 1) // HEAD_DIM) * HEAD_DIM` [train.py:470-471]()

### Optimization and Learning Rates

The system uses a hybrid optimization strategy: **Muon** for internal 2D matrices and **AdamW** for vectors and embeddings.

| Parameter | Default | Optimizer | Target Parameters |
| :--- | :--- | :--- | :--- |
| `MATRIX_LR` | `0.02` | Muon | Linear layer weights (excluding embeddings). [train.py:441]() |
| `EMBEDDING_LR` | `0.6` | AdamW | `wte` and `value_embeds`. [train.py:439]() |
| `UNEMBEDDING_LR` | `0.004` | AdamW | `lm_head` weights. [train.py:440]() |
| `SCALAR_LR` | `0.1` | AdamW | `resid_lambdas`, `x0_lambdas`, etc. [train.py:442]() |
| `TOTAL_BATCH_SIZE` | `524288` | — | Global tokens per step ($2^{19}$). [train.py:438]() |

**Sources:** [train.py:432-451](), [train.py:469-477]()

---

## Parameter Data Flow

The following diagram illustrates how these constants and parameters interact during the initialization of a training run.

```mermaid
graph TD
    subgraph "InputSourcePrepare"["Input Source: prepare.py"]
        C_MSL["MAX_SEQ_LEN"]
        C_TB["TIME_BUDGET"]
    end

    subgraph "InputSourceTrain"["Input Source: train.py"]
        P_D["DEPTH"]
        P_AR["ASPECT_RATIO"]
        P_TBS["TOTAL_BATCH_SIZE"]
        P_DBS["DEVICE_BATCH_SIZE"]
    end

    subgraph "ModelSetupLogic"["Model Setup Logic"]
        M_DIM["model_dim = f(DEPTH, ASPECT_RATIO)"]
        M_CONF["GPTConfig(n_layer=DEPTH, n_embd=model_dim, ... )"]
    end

    subgraph "TrainingLoopLogic"["Training Loop Logic"]
        T_GA["grad_accum_steps = TOTAL_BATCH_SIZE / (DEVICE_BATCH_SIZE * MAX_SEQ_LEN)"]
        T_STOP["if elapsed > TIME_BUDGET: break"]
    end

    P_D --> M_DIM
    P_AR --> M_DIM
    M_DIM --> M_CONF
    
    P_TBS --> T_GA
    P_DBS --> T_GA
    C_MSL --> T_GA
    
    C_TB --> T_STOP
```

**Sources:** [train.py:469-477](), [train.py:495-497](), [train.py:603-604]()

### Batch Size and Gradient Accumulation

Because the `TOTAL_BATCH_SIZE` is fixed (typically $2^{19}$ tokens), the system automatically calculates the number of gradient accumulation steps based on the `DEVICE_BATCH_SIZE` and `MAX_SEQ_LEN`.

- **Calculation:** `grad_accum_steps = TOTAL_BATCH_SIZE // (DEVICE_BATCH_SIZE * MAX_SEQ_LEN)` [train.py:497]()
- **Validation:** The code asserts that `TOTAL_BATCH_SIZE` is exactly divisible by the local batch size to ensure consistent optimization dynamics. [train.py:496]()

### Learning Rate Scheduling

The learning rate is not static but follows a three-phase schedule controlled by `WARMUP_RATIO` and `WARMDOWN_RATIO`.

1.  **Warmup:** Linear increase from 0 to max LR. [train.py:521-522]()
2.  **Constant:** Max LR maintained. [train.py:523-524]()
3.  **Warmdown:** Linear decay (typically to 0) using a cosine-like or linear ramp. [train.py:525-528]()

The progress is measured as a fraction of the `TIME_BUDGET`:
`progress = training_time / TIME_BUDGET` [train.py:518-519]()

**Sources:** [train.py:444-447](), [train.py:518-532]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [analysis.ipynb](analysis.ipynb)
- [prepare.py](prepare.py)
- [program.md](program.md)
- [train.py](train.py)

</details>



This page provides a high-level overview of the specialized terminology, quantitative metrics, and architectural concepts used within the `autoresearch` codebase. It serves as a bridge between natural language research goals and the underlying Python implementation.

## Overview of the Research Environment

The `autoresearch` system operates as an autonomous loop where an AI agent modifies a training script, executes it, and decides whether to keep or discard the changes based on a fixed set of criteria.

### System Interaction Diagram

This diagram illustrates how high-level research concepts map to specific files and functions within the codebase.

**Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Research Goal"]
        B["Experiment Idea"]
        C["Success Metric"]
        D["Research History"]
    end

    subgraph "Code Entity Space"
        A --> E["program.md"]
        B --> F["train.py"]
        C --> G["prepare.py:evaluate_bpb()"]
        D --> H["results.tsv"]
        
        F -- "modifies" --> I["GPT class"]
        F -- "modifies" --> J["MuonAdamW optimizer"]
        G -- "outputs" --> K["val_bpb"]
    end
```
Sources: [README.md:11-17](), [program.md:21-33](), [prepare.py:280-310](), [train.py:381-420]()

---

## Metrics and Optimization Terms

Quantitative evaluation is the core of the autonomous decision-making process. The system relies on a single ground-truth metric and a set of performance indicators to determine if an architectural change is beneficial.

*   **val_bpb**: Validation Bits Per Byte. The primary success metric defined in `prepare.py` [prepare.py:280-310](). It measures how efficiently the model compresses validation data, independent of the vocabulary size.
*   **Frontier**: The "Running best" result achieved so far [analysis.ipynb:112-114](). In Git terms, this is the head of the active research branch [program.md:103-104]().
*   **Keep Rate**: The ratio of `KEEP` status experiments to total decided experiments (`KEEP` + `DISCARD`) [analysis.ipynb:46-51]().
*   **Time Budget**: A strictly enforced 5-minute wall-clock limit for training, ensuring that improvements are measured by their efficiency within a fixed compute window [prepare.py:31]().
*   **MFU**: Model Flops Utilization. A measure of hardware efficiency calculated during the training loop [train.py:560-575]().

For detailed definitions and the mathematical basis of these terms, see **[Metrics and Optimization Terms](#10.1)**.

### Performance Tracking Mapping

**Metric Space to Code Implementation**
```mermaid
graph LR
    subgraph "Metric Concepts"
        M1["val_bpb"]
        M2["Peak VRAM"]
        M3["MFU"]
        M4["Time Budget"]
    end

    subgraph "Code Implementation"
        M1 --- C1["prepare.py:evaluate_bpb"]
        M2 --- C2["train.py:torch.cuda.max_memory_allocated"]
        M3 --- C3["train.py:mfu_percent logic"]
        M4 --- C4["prepare.py:TIME_BUDGET"]
    end
```
Sources: [prepare.py:30-32](), [train.py:560-580](), [analysis.ipynb:75-78]()

---

## Architecture and System Terms

The `autoresearch` codebase utilizes a modern transformer architecture with several non-standard components designed for high-efficiency training on single GPUs.

*   **Muon**: A specialized optimizer used for internal matrix parameters, implemented within the `MuonAdamW` class [train.py:381-420]().
*   **ResFormer / Value Embedding**: An architectural feature where values are mixed with input-dependent gates, appearing in `CausalSelfAttention` [train.py:84-87]() and the `value_embeds` dictionary in the `GPT` class [train.py:139-142]().
*   **Window Pattern**: A configuration for attention masks (e.g., "SSSL" for Sliding/Sliding/Sliding/Long) defined in `GPTConfig` [train.py:40]() and computed via `_compute_window_sizes` [train.py:202-210]().
*   **Simplicity Criterion**: A human-provided heuristic in `program.md` [program.md:37-38]() that instructs the agent to favor cleaner code over marginal performance gains.
*   **Agent Lifecycle**: The state transitions an experiment undergoes: `commit` -> `run` -> `extract` -> `keep`/`discard`/`crash` [program.md:94-104]().

For a deep dive into the transformer implementation and the specific research jargon used in `program.md`, see **[Architecture and System Terms](#10.2)**.

### Architectural Component Reference

| Term | Code Pointer | Role |
| :--- | :--- | :--- |
| **MuonAdamW** | [train.py:381-420]() | Hybrid optimizer for matrices and other parameters |
| **RoPE** | [train.py:183-200]() | Rotary Positional Embeddings precomputation |
| **Window Pattern** | [train.py:40]() | Attention span configuration in `GPTConfig` |
| **Best-fit Packing** | [prepare.py:257-278]() | Dataloader logic to minimize padding tokens |
| **rustbpe** | [prepare.py:161-163]() | Fast BPE tokenizer training backend |
| **Q/K Norm** | [train.py:91]() | RMS normalization applied to Query and Key tensors |

Sources: [train.py:33-142](), [prepare.py:161-278](), [program.md:37-40]()

---

# Page: Metrics and Optimization Terms

# Metrics and Optimization Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)
- [prepare.py](prepare.py)
- [program.md](program.md)

</details>



This page defines the quantitative metrics and optimization terminology used throughout the `autoresearch` system. These terms govern how the autonomous agent evaluates architectural changes, manages the experiment lifecycle, and tracks progress over time.

## Core Performance Metrics

The system relies on a single primary objective function (`val_bpb`) constrained by a strict temporal budget.

### Validation Bits Per Byte (val_bpb)
`val_bpb` is the primary metric for measuring model performance. Unlike standard Cross Entropy loss, which depends on the specific vocabulary size of the tokenizer, BPB provides a vocabulary-independent measure of compression quality.

*   **Implementation**: It is calculated by taking the total evaluation loss (sum of cross-entropy), converting it to base-2 (bits) using `1/log(2)`, and dividing by the total number of raw UTF-8 bytes in the evaluation set [prepare.py:228-232]().
*   **Significance**: A lower `val_bpb` indicates a more efficient model that predicts the data with higher certainty [program.md:33-33]().
*   **Data Flow**: The `evaluate_bpb` function in `prepare.py` uses a pre-computed `token_bytes` tensor (mapping token IDs to their UTF-8 byte lengths) to ensure the denominator is constant across different model runs [prepare.py:210-234]().

### Model Flops Utilization (MFU)
MFU measures the efficiency of the training implementation relative to the theoretical peak performance of the hardware.

*   **Calculation**: It estimates the number of floating-point operations performed per second (based on parameter count, sequence length, and batch size) and divides it by the GPU's peak theoretical bfloat16/float16 FLOPS [train.py:461-470]().
*   **Usage**: While not the optimization objective, high MFU suggests that architectural changes are hardware-efficient [program.md:51-51]().

### Memory Usage (peak_vram_mb)
The system tracks the maximum GPU memory allocated during a 5-minute run.

*   **Implementation**: Tracked via `torch.cuda.max_memory_allocated()` [train.py:476]().
*   **Constraint**: VRAM is a soft constraint; some increase is acceptable, but it should not blow up dramatically [program.md:35-35](). If an experiment exceeds the available VRAM, it results in a `CRASH` status [analysis.ipynb:48-48]().

---

## Optimization and Tracking Terms

The following terms describe how the system manages the "Research Loop" and logs results.

### The Frontier and Running Min
The **Frontier** represents the current state-of-the-art (SOTA) for the specific `program.md` objective.
*   **running_min**: In `analysis.ipynb`, this is the cumulative minimum of `val_bpb` across all `KEEP` experiments [analysis.ipynb:112-112]().
*   **Visual Representation**: In `progress.png`, the frontier is visualized as a step-line connecting the best-performing experiments found so far [analysis.ipynb:113-115]().

### Baseline BPB
The `baseline_bpb` is the performance of the initial `train.py` before any agent modifications. Every new experiment is evaluated against the current "best" `val_bpb` to decide if the change should be merged into the main research branch [program.md:39-40]().

### Delta
The improvement (or regression) of an experiment relative to the previous successful experiment.
*   **Calculation**: Each kept experiment's delta is measured vs the previous kept experiment's bpb because experiments are cumulative [analysis.ipynb:197-200]().
*   **Significance**: A positive delta indicates an improvement that justifies a `KEEP` decision.

### Keep Rate
The ratio of successful architectural improvements to the total number of valid (non-crashing) attempts.
*   **Formula**: `n_keep / (n_keep + n_discard)` [analysis.ipynb:51-51]().
*   **Context**: This metric reflects the "intelligence" or efficiency of the agent's proposal logic.

---

## Data Flow and Metric Extraction

The following diagram illustrates how raw training data is transformed into the metrics stored in `results.tsv`.

### Metric Generation Architecture
Title: "Metric Extraction and Logging Flow"
```mermaid
graph TD
    subgraph "Execution Layer (train.py)"
        T["Training Loop"] --> |"Cross Entropy"| L["Loss Computation"]
        T --> |"torch.cuda"| M["max_memory_allocated"]
        T --> |"time.time()"| B["TIME_BUDGET (300s)"]
    end

    subgraph "Evaluation Layer (prepare.py)"
        L --> EB["evaluate_bpb()"]
        TB["token_bytes.pt"] --> EB
        EB --> VBPB["val_bpb"]
    end

    subgraph "Persistence (results.tsv)"
        VBPB --> R["results.tsv"]
        M --> R
        STATUS["KEEP / DISCARD / CRASH"] --> R
    end

    subgraph "Analysis (analysis.ipynb)"
        R --> AN["Plotting & Stats"]
        AN --> PNG["progress.png"]
    end
```
**Sources:** [prepare.py:210-234](), [train.py:470-485](), [analysis.ipynb:25-32]()

---

## Summary of Quantitative Constraints

| Term | Value / Implementation | File Reference |
| :--- | :--- | :--- |
| **Time Budget** | 300 seconds (5 minutes) | [prepare.py:31-31]() |
| **Eval Tokens** | 20,971,520 tokens (40 * 524,288) | [prepare.py:32-32]() |
| **Sequence Len** | 2048 | [prepare.py:30-30]() |
| **Vocab Size** | 8192 (Default) | [prepare.py:45-45]() |
| **Status Types** | `KEEP`, `DISCARD`, `CRASH` | [analysis.ipynb:28-28]() |

### System Logic Diagram
Title: "Decision Logic for Experiment Retention"
```mermaid
graph TD
    START["Agent Modifies train.py"] --> RUN["Execute train.py"]
    RUN --> SUCCESS{"Exit Code 0?"}
    SUCCESS -- "No" --> CRASH["Status: CRASH"]
    SUCCESS -- "Yes" --> EVAL["Extract val_bpb"]
    
    EVAL --> COMPARE{"val_bpb < current_best?"}
    COMPARE -- "Yes" --> KEEP["Status: KEEP\nUpdate Frontier\nGit Commit"]
    COMPARE -- "No" --> DISCARD["Status: DISCARD\nRevert Changes"]
    
    KEEP --> LOG["Append to results.tsv"]
    DISCARD --> LOG
    CRASH --> LOG
    LOG --> START
```
**Sources:** [program.md:94-106](), [analysis.ipynb:42-51](), [analysis.ipynb:108-115](), [analysis.ipynb:198-200]()

---
**Sources:**
*   Metric definitions and evaluation logic: [prepare.py:26-52](), [prepare.py:210-234]()
*   Hardware metrics (MFU, VRAM): [train.py:461-478]()
*   Result processing and visualization: [analysis.ipynb:20-52](), [analysis.ipynb:87-143](), [analysis.ipynb:198-200]()
*   Experiment loop logic: [program.md:23-40](), [program.md:94-115]()

---

# Page: Architecture and System Terms

# Architecture and System Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)
- [program.md](program.md)
- [pyproject.toml](pyproject.toml)
- [train.py](train.py)

</details>



This page defines the specific architectural concepts, algorithms, and system-level terms used within the `autoresearch` codebase. It serves as a technical reference for understanding the model components in `train.py` and the infrastructure constraints in `prepare.py`.

## Model Architecture Terms

The `autoresearch` model is a specialized GPT variant optimized for rapid convergence within a fixed time budget.

### Muon / NorMuon
**Muon** (Momentum Update Orthogonalization) is the primary optimizer used for all 2D internal weight matrices. In the `MuonAdamW` class, it applies an orthogonalization step to updates, which has been shown to improve convergence speed in transformer models. **NorMuon** refers to the specific configuration where Muon is combined with `F.rms_norm` on Query and Key vectors (QK-Norm) to stabilize the high learning rates Muon enables.

*   **Implementation**: `MuonAdamW` handles the partitioning of parameters. It applies Muon to parameters with `ndim == 2` and AdamW to all others (vectors/scalars). [train.py:311-356]()
*   **Key Logic**: The optimizer uses a Newton-Schulz iteration to orthogonalize updates. [train.py:255-309]()

Sources: [train.py:255-309](), [train.py:311-356]()

### ResFormer and Value Embedding
The architecture utilizes a "Value Embedding" (VE) strategy, sometimes referred to in the codebase context as **ResFormer**-style residuals. Instead of the standard transformer where values ($V$) are derived solely from the hidden state, VE allows the model to look up values directly from an embedding table based on the current token, which are then mixed into the attention mechanism. [train.py:74-88]()

*   **Data Flow**: The `GPT` class initializes `value_embeds` as an `nn.ModuleDict`. [train.py:139-142]() In `CausalSelfAttention.forward`, if a layer has a value embedding, it is retrieved and mixed with the projection-derived $V$ using an input-dependent `ve_gate`. [train.py:84-87]()
*   **Alternating Layers**: VE is not applied to every layer. The function `has_ve` determines which layers receive it (typically alternating). [train.py:47-50]()

Sources: [train.py:47-50](), [train.py:74-88](), [train.py:139-142]()

### Window Pattern
The `window_pattern` defines the attention span for each layer. It is a string (e.g., `"SSSL"`) where 'S' stands for "Sliding" (local attention) and 'L' stands for "Long" (full context attention). [train.py:40-41]()

*   **Implementation**: `_compute_window_sizes` converts this string into an array of integers. [train.py:204-210]() `S` maps to a fixed window (e.g., 128), and `L` maps to -1 (infinite/full context).
*   **Execution**: These sizes are passed to the Flash Attention kernel (`fa3.flash_attn_func`). [train.py:93-93]()

Sources: [train.py:40-41](), [train.py:93-93](), [train.py:204-210]()

### RoPE (Rotary Positional Embeddings)
The model uses Rotary Positional Embeddings to encode sequence order.
*   **Precomputation**: The `GPT` class precomputes `cos` and `sin` buffers during initialization via `_precompute_rotary_embeddings`. [train.py:183-202]()
*   **Application**: The `apply_rotary_emb` function rotates the Query and Key representations before the attention score calculation. [train.py:52-58]()

Sources: [train.py:52-58](), [train.py:183-202]()

### Softcap
Softcapping is a technique to prevent logits or attention scores from exploding by passing them through a scaled `tanh` function. In the default `train.py`, it is applied to the final output logits.

*   **Implementation**: `(torch.tanh(logits / 30.0) * 30.0)` is applied before calculating the cross-entropy loss. [train.py:228-228]()

Sources: [train.py:228-228]()

## System and Infrastructure Terms

### ASPECT_RATIO
In the context of the `MuonAdamW` optimizer, `ASPECT_RATIO` refers to the ratio of the hidden dimension to the number of heads or other architectural dimensions. The optimizer uses this to scale learning rates for different parameter groups to ensure stable updates across varied layer shapes. [train.py:328-332]()

Sources: [train.py:328-332]()

### Best-fit Packing
To maximize efficiency and avoid wasting tokens on padding, the system uses a **best-fit packing** algorithm in the dataloader. [prepare.py:221-255]()
*   **Logic**: Multiple documents are packed into a single `MAX_SEQ_LEN` (2048) sequence. [prepare.py:30-30]()
*   **BOS Alignment**: Each new document within a pack is preceded by a `BOS_TOKEN` (`<|reserved_0|>`). [prepare.py:51-51]()

Sources: [prepare.py:30-30](), [prepare.py:51-51](), [prepare.py:221-255]()

### BPE and rustbpe
The system uses Byte Pair Encoding (BPE).
*   **rustbpe**: A high-performance library used to train the tokenizer on the `climbmix` dataset. [prepare.py:22-23]()
*   **tiktoken**: The trained merges are wrapped in a `tiktoken.Encoding` object for fast inference-time tokenization. [prepare.py:170-175]()

Sources: [prepare.py:22-23](), [prepare.py:161-175]()

### Time Budget
A core constraint of the `autoresearch` system. Every training run is hard-limited to **5 minutes** (300 seconds) of wall-clock training time. [program.md:23-23]() This ensures that all architectural changes are evaluated on their ability to learn quickly, not just their final convergence point. [prepare.py:31-31]()

Sources: [program.md:23-23](), [prepare.py:31-31]()

### Simplicity Criterion
A qualitative heuristic used by the agent to decide whether to `keep` a change. If an architectural change provides a negligible improvement but significantly increases code complexity, it is discarded. Conversely, code simplifications that maintain performance are highly valued. [program.md:37-38]()

Sources: [program.md:37-38]()

## Agent Lifecycle Terms

The agent manages experiments through a specific state machine reflected in the `results.tsv` file. [program.md:71-89]()

| Term | Definition | Code/System Association |
| :--- | :--- | :--- |
| **keep** | The experiment improved `val_bpb`. The changes are committed to the main research branch. | `status` column in `results.tsv` [program.md:103-103]() |
| **discard** | The experiment did not improve `val_bpb` or was too complex. The agent performs a `git reset --hard`. | `status` column in `results.tsv` [program.md:104-104]() |
| **crash** | The code failed to execute (e.g., OOM, SyntaxError). The agent attempts a fix or moves on. | `val_bpb: 0.000000` in `results.tsv` [program.md:110-110]() |

Sources: [program.md:71-89](), [program.md:102-110]()

## Architectural Mapping

### Natural Language to Code Entity Space: Training Loop
This diagram maps the high-level research loop concepts to the specific functions and files that implement them.

Title: Training Loop Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["'Research Loop'"]
        B["'Fixed Time Budget'"]
        C["'Metric Evaluation'"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (train.py / prepare.py)"]
        A1["LOOP FOREVER in program.md"]
        B1["TIME_BUDGET in prepare.py"]
        B2["time.time() check in train.py"]
        C1["evaluate_bpb() in prepare.py"]
    end

    A --> A1
    B --> B1
    B1 --> B2
    C --> C1
```
Sources: [program.md:94-106](), [prepare.py:31-31](), [train.py:440-445](), [prepare.py:257-285]()

### Natural Language to Code Entity Space: Model Components
This diagram maps architectural terms to their class and variable definitions in `train.py`.

Title: Model Component Mapping
```mermaid
graph LR
    subgraph "ArchitecturalTerm"["Architectural Term"]
        Muon["Muon Optimizer"]
        VE["Value Embedding"]
        WP["Window Pattern"]
        RoPE["Rotary Embeddings"]
    end

    subgraph "CodeEntity"["Code Entity (train.py)"]
        Muon_C["class MuonAdamW"]
        VE_M["GPT.value_embeds (nn.ModuleDict)"]
        VE_F["CausalSelfAttention.forward (ve_gate)"]
        WP_V["GPTConfig.window_pattern"]
        RoPE_F["apply_rotary_emb()"]
    end

    Muon --- Muon_C
    VE --- VE_M
    VE --- VE_F
    WP --- WP_V
    RoPE --- RoPE_F
```
Sources: [train.py:255-309](), [train.py:139-142](), [train.py:74-88](), [train.py:40-41](), [train.py:52-58]()