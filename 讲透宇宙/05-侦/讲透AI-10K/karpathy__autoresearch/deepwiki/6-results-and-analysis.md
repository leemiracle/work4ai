<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 6 Results and Analysis · fetched 2026-11-19 -->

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

