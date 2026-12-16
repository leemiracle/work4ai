<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 3 Core Components · fetched 2026-11-19 -->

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

