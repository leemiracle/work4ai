<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/math-lm · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides a technical overview of the math-lm repository, which hosts the Llemma language models for mathematics and their associated training infrastructure. For detailed system architecture information, refer to [System Architecture](#1.1), and for setup instructions, see [Getting Started](#1.2).

## Llemma Project Introduction

The math-lm repository implements Llemma, an open language model specialized for mathematical reasoning. Llemma encompasses:

1. Pre-trained language models optimized for mathematical tasks (7B and 34B parameter versions)
2. A mathematical training corpus (Proof-Pile-2)
3. Training, evaluation, and fine-tuning code

Llemma was developed to advance capabilities in mathematical reasoning and formal theorem proving through specialized language models.

Sources: [README.md:1-8]()

## Repository Structure

```mermaid
graph TD
    A["math-lm Repository"] --> B["Core Components"]
    A --> C["Submodules"]
    
    B --> B1["proof_pile_2/"]
    B1 --> B1a["download_arXiv.sh"]
    B1 --> B1b["process_github.py"]
    B1 --> B1c["process_stack.py"]
    B1 --> B1d["process_lean_proofsteps.py"]
    B1 --> B1e["process_isabelle_proofsteps.py"]
    
    C --> C1["gpt-neox/"]
    C --> C2["lm-evaluation-harness/"]
    C --> C3["llemma_formal2formal/"]
    C --> C4["overlap/"]
    C --> C5["finetunes/"]
    
    C1 --> C1a["Modified EleutherAI/gpt-neox"]
    C2 --> C2a["Evaluation Framework"]
    C3 --> C3a["Formal2Formal Experiments"]
    C4 --> C4a["Overlap Analysis"]
    C5 --> C5a["MetaMath Fine-tuning"]
```

The math-lm repository is organized into a core directory containing data processing scripts and five submodules for different functional areas. This architecture separates concerns while maintaining a cohesive system for mathematical language modeling.

Sources: [README.md:21-29]()

## Llemma System Architecture

```mermaid
graph TD
    A["Llemma System"] --> B["Models"]
    A --> C["Data"]
    A --> D["Code"]
    
    B --> B1["Llemma 7b Model"]
    B --> B2["Llemma 34b Model"]
    
    C --> C1["Proof-Pile-2 Dataset"]
    C1 --> C1a["AlgebraicStack"]
    C1 --> C1b["ArXiv"]
    C1 --> C1c["OpenWebMath"]
    
    D --> D1["Training (gpt-neox)"]
    D --> D2["Evaluation (lm-evaluation-harness)"]
    D --> D3["Fine-tuning (finetunes/MetaMath)"]
    D --> D4["Theorem Proving (llemma_formal2formal)"]
    D --> D5["Analysis (overlap)"]
```

This diagram illustrates the high-level architecture of the Llemma system, showing its three main components: Models, Data, and Code.

Sources: [README.md:9-19]()

## Llemma Models

The Llemma project provides two pre-trained model variants:

| Model | Parameters | HF Hub Link | Description |
|-------|------------|-------------|-------------|
| Llemma 7b | 7 billion | `EleutherAI/llemma_7b` | Base model for mathematical reasoning |
| Llemma 34b | 34 billion | `EleutherAI/llemma_34b` | Larger model with enhanced capabilities |

Both models are built on the GPT-NeoX architecture and trained on the Proof-Pile-2 dataset. The models are designed to excel at mathematical tasks, including:

- Understanding and generating mathematical notation
- Solving mathematical problems
- Assisting with formal theorem proving
- Working with mathematical concepts across different domains

Sources: [README.md:11-14]()

## Model Training and Evaluation Flow

```mermaid
graph TD
    A["Proof-Pile-2 Dataset"] --> B["Model Training (gpt-neox)"]
    B --> C["Llemma Models"]
    
    C --> C1["Llemma 7b"]
    C --> C2["Llemma 34b"]
    
    C --> D["Evaluation"]
    C --> E["Fine-tuning"]
    C --> F["Theorem Proving"]
    
    D --> D1["lm-evaluation-harness"]
    D1 --> D2["Mathematical Task Performance"]
    
    E --> E1["finetunes/MetaMath"]
    E1 --> E2["Specialized Math Models"]
    
    F --> F1["llemma_formal2formal"]
    F1 --> F2["Formal Math Capabilities"]
```

This diagram shows the flow from the Proof-Pile-2 dataset through model training to the creation of the Llemma models, followed by their evaluation, fine-tuning, and application to theorem proving tasks.

Sources: [README.md:19-29]()

## Data Flow: Proof-Pile-2 Dataset

```mermaid
graph TD
    A["Data Sources"] --> B["Preprocessing"]
    B --> C["Processed Data (JSONL)"]
    C --> D["Proof-Pile-2 Dataset"]
    D --> E["Model Training (gpt-neox)"]
    
    A --> A1["GitHub Mathematical Repositories"]
    A --> A2["The Stack Dataset"]
    A --> A3["ArXiv Papers"]
    A --> A4["Theorem Provers (Lean, Isabelle)"]
    
    B --> B1["proof_pile_2/process_github.py"]
    B --> B2["proof_pile_2/process_stack.py"]
    B --> B3["proof_pile_2/download_arXiv.sh"]
    B --> B4["proof_pile_2/process_lean_proofsteps.py"]
    B --> B5["proof_pile_2/process_isabelle_proofsteps.py"]
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A4 --> B5
    
    D --> D1["AlgebraicStack"]
    D --> D2["ArXiv Component"]
    D --> D3["OpenWebMath"]
```

The data flow diagram illustrates how various mathematical sources are processed to create the Proof-Pile-2 dataset. This dataset serves as the training corpus for the Llemma models and combines formal mathematics, code, and academic papers.

Sources: [README.md:15-16]()

## Key Components

### 1. Data Processing (`proof_pile_2/`)

The `proof_pile_2/` directory contains scripts for creating the Proof-Pile-2 dataset:

- `process_github.py`: Processes mathematical code from GitHub repositories
- `process_stack.py`: Extracts mathematical content from The Stack dataset
- `download_arXiv.sh`: Downloads and processes mathematical papers from ArXiv
- `process_lean_proofsteps.py` and `process_isabelle_proofsteps.py`: Process formal proof steps from theorem provers

These scripts transform raw data into a consistent JSONL format suitable for model training.

Sources: [README.md:23]()

### 2. Model Training (`gpt-neox/`)

The `gpt-neox/` submodule is a modified branch of EleutherAI's GPT-NeoX framework, customized for training mathematical language models. This component handles:

- Model architecture definition
- Training configuration
- Distributed training implementation
- Checkpointing and model saving

Sources: [README.md:24]()

### 3. Evaluation (`lm-evaluation-harness/`)

The `lm-evaluation-harness/` contains code for evaluating Llemma models on mathematical benchmarks and tasks. This framework assesses the models' performance on:

- Mathematical problem-solving
- Reasoning capabilities
- Formal mathematics understanding
- General language modeling tasks

Sources: [README.md:25]()

### 4. Formal Mathematics (`llemma_formal2formal/`)

The `llemma_formal2formal/` submodule focuses on the models' capabilities in formal theorem proving:

- Experiments with translating between formal mathematical systems
- Evaluation of proof generation capabilities
- Integration with theorem proving environments

Sources: [README.md:26]()

### 5. Data Analysis (`overlap/`)

The `overlap/` submodule contains tools for analyzing data quality and potential contamination:

- Detecting overlap between training and evaluation data
- Assessing memorization in the trained models
- Ensuring the integrity of evaluation results

Sources: [README.md:27]()

### 6. Fine-tuning (`finetunes/`)

The `finetunes/` submodule provides scripts for adapting the base Llemma models to specific mathematical tasks:

- Implementation of the MetaMath fine-tuning approach
- Configuration files for various fine-tuning scenarios
- Evaluation of fine-tuned models

Sources: [README.md:28]()

## Applications and Use Cases

The Llemma models are designed for various mathematical applications:

1. **Research Assistance**: Supporting mathematicians in exploring conjectures and developing proofs
2. **Formal Verification**: Assisting with formal theorem proving in systems like Lean and Isabelle
3. **Education**: Helping students understand mathematical concepts and solve problems
4. **Code Generation**: Creating mathematically-focused code in languages like Python, MATLAB, and R

## Getting Started

To start working with the math-lm repository:

1. Clone the repository with submodules: `git clone --recurse-submodules https://github.com/EleutherAI/math-lm`
2. Alternatively, after cloning, initialize submodules: `git submodule update --init --recursive`
3. After running `git pull`, update submodules: `git submodule update`

For detailed setup instructions, see [Getting Started](#1.2).

Sources: [README.md:30]()

## License

The math-lm repository is available under the MIT License, allowing for broad usage, modification, and distribution.

Sources: [LICENSE:1-21]()

---

