<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepSeek-Prover-V1.5 · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of DeepSeek-Prover-V1.5, an open-source language model specialized for automated theorem proving in Lean 4. It covers the system architecture, key components, algorithms, and workflow for generating and verifying mathematical proofs.

For detailed installation instructions, see [Installation and Setup](#1.1).
For licensing information, see [Licensing Information](#1.2).
For in-depth explanation of proof search algorithms, see [Proof Search Algorithms](#2.2).

## System Architecture

DeepSeek-Prover-V1.5 consists of several interconnected components organized to facilitate theorem proving. The system employs a modular architecture enabling different configurations and experimental setups.

### High-Level System Architecture

```mermaid
graph TD
    subgraph "CoreComponents"
        LM["LanguageModels"]
        PS["ProofSearchAlgorithms"]
        LI["Lean4Interface"]
    end
    
    subgraph "ModelVariants"
        Base["DeepSeek-Prover-V1.5-Base"]
        SFT["DeepSeek-Prover-V1.5-SFT"]
        RL["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "SearchAlgorithms"
        RMaxTS["RMaxTS"]
        Sampling["Sampling"]
        FewShot["FewShotSampling"]
    end
    
    subgraph "Datasets"
        MiniF2F["miniF2F"]
        ProofNet["ProofNet"]
        FewShotExamples["FewShotExamples"]
    end
    
    subgraph "ExternalDependencies"
        Lean4["Lean4ProofAssistant"]
        Mathlib4["mathlib4Library"]
    end
    
    Base --> LM
    SFT --> LM
    RL --> LM
    
    LM --> PS
    PS --> LI
    LI --> Lean4
    Lean4 --> Mathlib4
    
    RMaxTS --> PS
    Sampling --> PS
    FewShot --> PS
    
    MiniF2F --> PS
    ProofNet --> PS
    FewShotExamples --> FewShot
```

Sources: [README.md:57-61]()

### Model Progression

DeepSeek-Prover-V1.5 is available in three variants, representing different stages in the training pipeline:

```mermaid
flowchart LR
    A["DeepSeekMath-Base"] --> B["DeepSeek-Prover-V1.5-Base"]
    B --> |"SupervisedFineTuning"| C["DeepSeek-Prover-V1.5-SFT"]
    C --> |"ReinforcementLearning\nfromProofAssistantFeedback"| D["DeepSeek-Prover-V1.5-RL"]
```

Sources: [README.md:61](), [README.md:87-97]()

## Core Algorithms

DeepSeek-Prover-V1.5 implements several algorithms for proof search, with RMaxTS being the most advanced:

### RMaxTS Algorithm

RMaxTS (Reward-Maximizing Tree Search) is a variant of Monte-Carlo tree search that uses intrinsic rewards to explore diverse proof paths. This represents a significant advancement over the single-pass proof generation approach of previous systems.

Key parameters in `configs/RMaxTS.py`:
- `gamma`: 0.99 (discount factor)
- `sample_num`: 6400 (number of samples)
- `concurrent_num`: 32 (concurrent processing)
- `tactic_state_comment`: True (include state in proof)
- `n_search_procs`: 256 (search processes)

For detailed explanation of RMaxTS, see [RMaxTS Algorithm](#3).

Sources: [README.md:61](), [README.md:138-139]()

### Sampling Algorithms

The system supports simpler sampling-based approaches:

1. **Basic Sampling** (`configs/sampling.py`):
   - `sample_num`: 128
   - `log_interval`: 32
   - `n_search_procs`: 64

2. **Few-shot Sampling** (`configs/sampling_few_shot.py`):
   - Uses example proofs to guide generation
   - `datasets/minif2f_valid_few_shot.jsonl` provides examples
   - `few_shot_num`: 3 (number of examples used)

For more details, see [Sampling Algorithm](#3.1) and [Few-Shot Sampling](#3.2).

Sources: [README.md:140-145]()

## Proof Generation Workflow

The workflow combines language models with proof search algorithms and verification through Lean 4:

```mermaid
sequenceDiagram
    participant User
    participant Config as "ConfigurationLoader"
    participant Model as "DeepSeekProverModel"
    participant Search as "ProofSearchEngine"
    participant Lean as "Lean4Verifier"
    
    User->>Config: Load configuration (RMaxTS.py/sampling.py)
    Config->>Search: Initialize search parameters
    
    loop For each theorem in dataset
        Search->>Model: Request proof candidates
        Model->>Search: Generate proof candidates
        
        loop ProofExploration
            Search->>Lean: Verify proof via mathlib4
            Lean-->>Search: Verification feedback
            alt When using RMaxTS
                Search->>Search: Update intrinsic rewards
                Search->>Model: Request refined proof
                Model->>Search: Generate refined proof
            end
        end
        
        Search-->>User: Return valid proof or failure
    end
```

Sources: [README.md:134-146]()

## Implementation Details

### Configuration System

The repository uses Python configuration files to define experiment parameters:

| Configuration File | Purpose | Key Parameters |
|-------------------|---------|----------------|
| `configs/RMaxTS.py` | RMaxTS algorithm | `gamma`, `sample_num`, `concurrent_num` |
| `configs/sampling.py` | Basic sampling | `sample_num`, `log_interval` |
| `configs/sampling_few_shot.py` | Few-shot sampling | `few_shot_num`, `few_shot_dataset` |

### Dataset Format

Theorem datasets are stored in JSONL format:
- `datasets/minif2f.jsonl`: High-school level mathematics problems
- `datasets/proofnet.jsonl`: Undergraduate-level mathematics problems
- `datasets/minif2f_valid_few_shot.jsonl`: Example proofs for few-shot learning

For more details on datasets, see [Datasets](#4).

Sources: [README.md:138-145]()

### External Dependencies

The system integrates with:
- **Lean 4**: Formal verification system
- **mathlib4**: Mathematical library for Lean 4 (included as a Git submodule)

Sources: [README.md:109-132]()

## Performance Benchmarks

DeepSeek-Prover-V1.5 achieves state-of-the-art results on theorem proving benchmarks:

| Model | miniF2F-test | ProofNet |
|-------|--------------|----------|
| DeepSeek-Prover-V1.5-Base | 42.2% | 13.2% |
| DeepSeek-Prover-V1.5-SFT | 57.4% | 22.9% |
| DeepSeek-Prover-V1.5-RL | 60.2% | 22.6% |
| DeepSeek-Prover-V1.5-RL + RMaxTS | **63.5%** | **25.3%** |

Sources: [README.md:68-84]()

## Quick Start

To run experiments with DeepSeek-Prover-V1.5, use the `prover.launch` module with appropriate configuration:

```
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

To summarize results:
```
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

A simple example of generating and verifying a proof is available in `quick_start.py`.

Sources: [README.md:134-146]()

## System Requirements

- **Supported Platform**: Linux
- **Python Version**: 3.10
- **Model Size**: 7B parameters

Sources: [README.md:102-107]()

---

