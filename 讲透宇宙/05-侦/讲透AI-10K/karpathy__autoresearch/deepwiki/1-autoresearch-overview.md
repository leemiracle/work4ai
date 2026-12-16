<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 1 Autoresearch Overview · fetched 2026-11-19 -->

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

