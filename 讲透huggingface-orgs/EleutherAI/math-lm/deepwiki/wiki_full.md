# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document describes the high-level architecture of the Llemma system for mathematical language modeling. It outlines the major components, their interactions, and the repository structure that implements the system. For details on getting started with the repository, see [Getting Started](#1.2). For specifics about the models themselves, see [Llemma Models](#2).

## 1. Architecture Overview

The Llemma system is organized into three major components: Models, Data, and Code components. These form a cohesive framework for training, evaluating, and applying language models specialized for mathematical reasoning.

```mermaid
graph TD
    subgraph "Llemma System"
        A["Models"]
        B["Data"]
        C["Code Components"]
    end
    
    A --> A1["Llemma 7b"]
    A --> A2["Llemma 34b"]
    
    B --> B1["Proof-Pile-2"]
    B1 --> B1a["AlgebraicStack"]
    B1 --> B1b["ArXiv"]
    B1 --> B1c["OpenWebMath"]
    
    C --> C1["Training (gpt-neox)"]
    C --> C2["Evaluation (lm-evaluation-harness)"]
    C --> C3["Fine-tuning (finetunes/MetaMath)"]
    C --> C4["Theorem Proving (llemma_formal2formal)"]
    C --> C5["Overlap Analysis (overlap)"]
```

Sources: [README.md:9-19]()

## 2. Repository Structure

The math-lm repository is organized as a main repository with several git submodules that implement different components of the system.

```mermaid
graph TD
    A["math-lm Repository"] --> B["Core Components"]
    A --> C["Submodules"]
    
    B --> B1["proof_pile_2/"]
    
    C --> C1["gpt-neox/"]
    C --> C2["lm-evaluation-harness/"]
    C --> C3["llemma_formal2formal/"]
    C --> C4["overlap/"]
    C --> C5["finetunes/"]
    
    B1 -->|"Data Scripts"| B1a["algebraic_stack/"]
    B1 -->|"Data Scripts"| B1b["arXiv_redpajama/"]
    
    C1 -->|"Training Infrastructure"| D["Llemma Models"]
    C2 -->|"Evaluation"| D
    C3 -->|"Theorem Proving"| D
    C4 -->|"Data Analysis"| D
    C5 -->|"Fine-tuning"| D
```

Sources: [README.md:21-30](), [.gitmodules:1-15]()

The repository uses git submodules to organize related code. When cloning the repository, you must use the `--recurse-submodules` flag or run `git submodule update --init --recursive` after cloning to properly initialize all components.

## 3. Component Details

### 3.1 Models

The Llemma system includes two primary model variants:

| Model | Parameters | HuggingFace Hub Link |
|-------|------------|----------------------|
| Llemma 7b | 7 billion | [`EleutherAI/llemma_7b`](https://huggingface.co/EleutherAI/llemma_7b) |
| Llemma 34b | 34 billion | [`EleutherAI/llemma_34b`](https://huggingface.co/EleutherAI/llemma_34b) |

Sources: [README.md:11-14]()

### 3.2 Data Components

The Proof-Pile-2 dataset forms the foundation for training the Llemma models. It consists of several components:

```mermaid
graph TD
    A["Proof-Pile-2"] --> B["AlgebraicStack"]
    A --> C["ArXiv Data"]
    A --> D["OpenWebMath"]
    
    B --> B1["Formal Mathematics"]
    B --> B2["Source Code"]
    
    B1 --> B1a["Lean Proof Steps"]
    B1 --> B1b["Isabelle Proof Steps"]
    
    B2 --> B2a["The Stack (filtered)"]
    B2 --> B2b["GitHub Repositories"]
    
    C --> C1["Mathematical ArXiv papers"]
    C --> C2["RedPajama ArXiv subset"]
    
    D --> D1["High-quality mathematics web content"]
```

Sources: [README.md:15-16](), [README.md:43-65]()

### 3.3 Code Components

The Llemma system utilizes several code components implemented as git submodules:

#### 3.3.1 Training Infrastructure (gpt-neox)

The `gpt-neox` submodule contains a modified version of EleutherAI's GPT-NeoX framework used for training the Llemma models.

```mermaid
graph LR
    A["gpt-neox/"] --> B["Model Architecture"]
    A --> C["Training Scripts"]
    A --> D["Configuration Files"]
    
    B --> B1["Transformer-based LLM"]
    C --> C1["Distributed Training"]
    D --> D1["Model Hyperparameters"]
```

Sources: [README.md:24](), [.gitmodules:1-3]()

#### 3.3.2 Evaluation Framework (lm-evaluation-harness)

The `lm-evaluation-harness` submodule provides infrastructure for evaluating model performance on various mathematical tasks.

```mermaid
graph LR
    A["lm-evaluation-harness/"] --> B["Task Definitions"]
    A --> C["Evaluation Scripts"]
    A --> D["Metrics Collection"]
    
    B --> B1["Mathematical Tasks"]
    B --> B2["Reasoning Tasks"]
    C --> C1["Model Inference"]
    D --> D1["Performance Analysis"]
```

Sources: [README.md:25](), [.gitmodules:13-15]()

#### 3.3.3 Theorem Proving (llemma_formal2formal)

The `llemma_formal2formal` submodule contains scripts for formal mathematics experiments.

```mermaid
graph LR
    A["llemma_formal2formal/"] --> B["Formal Math Tasks"]
    A --> C["Proof Generation"]
    A --> D["Evaluation Methods"]
    
    B --> B1["Lean Theorem Proving"]
    B --> B2["Isabelle Tasks"]
    C --> C1["Step-by-Step Proofs"]
    D --> D1["Correctness Verification"]
```

Sources: [README.md:26](), [.gitmodules:7-9]()

#### 3.3.4 Data Analysis (overlap)

The `overlap` submodule provides tools for analyzing data contamination and memorization in the models.

```mermaid
graph LR
    A["overlap/"] --> B["Contamination Analysis"]
    A --> C["Memorization Tests"]
    A --> D["Test Set Overlap"]
    
    B --> B1["Train-Test Separation"]
    C --> C1["Token-level Analysis"]
    D --> D1["Data Deduplication"]
```

Sources: [README.md:27](), [.gitmodules:10-12]()

#### 3.3.5 Fine-tuning (finetunes/MetaMath)

The `finetunes` submodule contains scripts for fine-tuning experiments, based on the MetaMath approach.

```mermaid
graph LR
    A["finetunes/"] --> B["MetaMath Implementation"]
    A --> C["Fine-tuning Scripts"]
    A --> D["Task Adaptation"]
    
    B --> B1["Specialized Math Fine-tuning"]
    C --> C1["Training Procedures"]
    D --> D1["Task-specific Models"]
```

Sources: [README.md:28](), [.gitmodules:4-6]()

## 4. Data Processing Pipeline

The data processing pipeline transforms various mathematical sources into the Proof-Pile-2 dataset used for training Llemma models.

```mermaid
graph TD
    A["Data Sources"] --> B["Preprocessing Scripts"]
    
    A --> A1["GitHub Repositories"]
    A --> A2["The Stack Dataset"]
    A --> A3["ArXiv Papers"]
    A --> A4["Lean & Isabelle Proofs"]
    
    B --> B1["proof_pile_2/process_github.py"]
    B --> B2["proof_pile_2/process_stack.py"]
    B --> B3["proof_pile_2/download.sh"]
    B --> B4["proof_pile_2/process_lean_proofsteps.py"]
    B --> B5["proof_pile_2/process_isabelle_proofsteps.py"]
    
    B1 --> C["Processed Data"]
    B2 --> C
    B3 --> C
    B4 --> C
    B5 --> C
    
    C --> D["Proof-Pile-2 Dataset"]
    D --> E["Model Training"]
```

Sources: [README.md:23]()

## 5. Training and Evaluation Flow

The following diagram illustrates the flow from data preparation through model training, evaluation, and specialized applications.

```mermaid
graph TD
    A["Proof-Pile-2 Dataset"] --> B["gpt-neox Training"]
    B --> C["Llemma Models"]
    
    C --> C1["Llemma 7b"]
    C --> C2["Llemma 34b"]
    
    C --> D["Model Evaluation"]
    C --> E["Fine-tuning"]
    C --> F["Theorem Proving"]
    C --> G["Overlap Analysis"]
    
    D --> D1["lm-evaluation-harness"]
    D1 --> D2["Mathematical Task Performance"]
    
    E --> E1["finetunes/MetaMath"]
    E1 --> E2["Specialized Math Models"]
    
    F --> F1["llemma_formal2formal"]
    F1 --> F2["Formal Math Capabilities"]
    
    G --> G1["overlap"]
    G1 --> G2["Data Contamination Assessment"]
```

Sources: [README.md:9-19](), [README.md:21-30]()

## 6. Integration Points

The system components integrate at several key points:

1. **Data Preparation to Model Training**: The Proof-Pile-2 dataset feeds into the GPT-NeoX training infrastructure
2. **Model to Evaluation**: Trained models are assessed through the lm-evaluation-harness framework
3. **Model to Applications**: Models connect to specialized applications through the theorem proving and fine-tuning modules
4. **Data to Analysis**: The overlap module analyzes relationships between training data and test benchmarks

This modular architecture allows for independent development of components while maintaining a cohesive system for mathematical language modeling.

Sources: [README.md:9-30](), [.gitmodules:1-15]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide walks you through the process of setting up the math-lm repository, initializing its submodules, and installing necessary dependencies. For information about the high-level system architecture, see [System Architecture](#1.1). For details about the models themselves, see [Llemma Models](#2).

## Repository Overview

Before diving into setup instructions, let's understand what we're working with:

```mermaid
graph TD
    A["math-lm Repository"] --> B["Core Components"]
    A --> C["Submodules"]
    
    B --> B1["proof_pile_2/"]
    B --> B2["requirements.txt"]
    B --> B3["README.md"]
    
    C --> C1["gpt-neox/"]
    C --> C2["lm-evaluation-harness/"]
    C --> C3["llemma_formal2formal/"]
    C --> C4["overlap/"]
    C --> C5["finetunes/"]
    
    B1 --> D1["Data processing scripts"]
    C1 --> D2["Model training code"]
    C2 --> D3["Evaluation code"]
    C3 --> D4["Theorem proving experiments"]
    C4 --> D5["Overlap analysis tools"]
    C5 --> D6["Fine-tuning scripts"]
```

Sources: [README.md:21-28](), [.gitmodules:1-15]()

## Prerequisites

Before setting up the repository, ensure you have:

1. **Git** installed and configured
2. **Python 3.8+** installed
3. **pip** or another Python package manager
4. Sufficient disk space (at least 10GB for the repository and dependencies)
5. **PyTorch** compatible hardware (GPU recommended for model training/inference)

## Cloning the Repository

To get the repository with all its submodules:

```bash
# Clone the repository with all submodules
git clone --recurse-submodules https://github.com/EleutherAI/math-lm.git
cd math-lm
```

If you've already cloned the repository without the `--recurse-submodules` flag, initialize the submodules with:

```bash
git submodule update --init --recursive
```

After running `git pull` in the future, make sure to update the submodules:

```bash
git submodule update
```

Sources: [README.md:30]()

## Repository Structure

The math-lm repository contains the following main components:

```mermaid
graph LR
    A["math-lm/"] --> B["proof_pile_2/"]
    A --> C["gpt-neox/"]
    A --> D["lm-evaluation-harness/"]
    A --> E["llemma_formal2formal/"]
    A --> F["overlap/"]
    A --> G["finetunes/"]
    
    B --> B1["Data processing scripts"]
    C --> C1["Training framework (EleutherAI/gpt-neox)"]
    D --> D1["Evaluation framework (wellecks/lm-evaluation-harness)"]
    E --> E1["Formal mathematics scripts (wellecks/llemma_formal2formal)"]
    F --> F1["Overlap analysis (wellecks/overlap)"]
    G --> G1["Fine-tuning scripts (zhangir-azerbayev/MetaMath)"]
```

Sources: [README.md:21-28](), [.gitmodules:1-15]()

| Directory | Purpose | Repository URL |
|-----------|---------|----------------|
| `proof_pile_2/` | Data downloading and preprocessing | (part of main repository) |
| `gpt-neox/` | Modified training framework | https://github.com/EleutherAI/gpt-neox.git |
| `lm-evaluation-harness/` | Evaluation code | https://github.com/wellecks/lm-evaluation-harness |
| `llemma_formal2formal/` | Formal-to-formal theorem proving | https://github.com/wellecks/llemma_formal2formal.git |
| `overlap/` | Overlap and memorization analysis | https://github.com/wellecks/overlap.git |
| `finetunes/` | Fine-tuning experiments (MetaMath) | https://github.com/zhangir-azerbayev/MetaMath.git |

Sources: [README.md:21-28](), [.gitmodules:1-15]()

## Installing Dependencies

Install the required Python packages using:

```bash
pip install -r requirements.txt
```

This will install the core dependencies listed in the requirements.txt file, including:
- datasets, torch, transformers (for model handling)
- numpy, tqdm (for data processing)
- beautifulsoup4, PyGithub (for data collection)
- and other utility libraries

Sources: [requirements.txt:1-15]()

## Working with Submodules

Each submodule may have its own dependencies and setup requirements. After initializing the submodules, you'll need to:

1. **For each submodule**:
   - Check for a README or setup instructions
   - Install any additional requirements specific to that submodule
   - Follow any configuration steps required

For example, to set up the gpt-neox submodule for training:

```bash
cd gpt-neox
pip install -r requirements/requirements.txt
# Follow additional setup in gpt-neox documentation
```

## Accessing Models and Data

The Llemma models and Proof-Pile-2 dataset are hosted on Hugging Face:

| Resource | Hugging Face Link |
|----------|-------------------|
| Llemma 7b | [EleutherAI/llemma_7b](https://huggingface.co/EleutherAI/llemma_7b) |
| Llemma 34b | [EleutherAI/llemma_34b](https://huggingface.co/EleutherAI/llemma_34b) |
| Proof-Pile-2 | [EleutherAI/proof-pile-2](https://huggingface.co/datasets/EleutherAI/proof-pile-2) |
| AlgebraicStack | [EleutherAI/proof-pile-2/tree/main/algebraic-stack](https://huggingface.co/datasets/EleutherAI/proof-pile-2/tree/main/algebraic-stack) |

Sources: [README.md:11-16]()

You can load them using the Hugging Face Transformers and Datasets libraries:

```python
# Loading Llemma models
from transformers import AutoModelForCausalLM, AutoTokenizer

# For the 7B model
tokenizer = AutoTokenizer.from_pretrained("EleutherAI/llemma_7b")
model = AutoModelForCausalLM.from_pretrained("EleutherAI/llemma_7b")

# Loading Proof-Pile-2 dataset
from datasets import load_dataset
dataset = load_dataset("EleutherAI/proof-pile-2")
```

## Next Steps

Now that you've set up the repository, you can:

1. Explore the [Llemma Models](#2) to understand their architecture and capabilities
2. Learn about the [Proof-Pile-2 Dataset](#3) to understand the training data
3. Dive into [Repository Components](#4) for more details on the submodules
4. Follow the [Development Guide](#5) for contributing to the project

Each component of the repository has specific usage patterns and advanced features. Refer to the relevant wiki pages for detailed instructions.

---

# Page: Llemma Models

# Llemma Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides an overview of the Llemma language models for mathematics, their capabilities, and available versions. Llemma models are specialized language models designed specifically for mathematical reasoning and content generation. For information about the training process, see [Training Process](#2.2), and for details about the model architecture, see [Model Architecture](#2.1).

## Overview of Llemma Models

Llemma (Language Learning Models for Mathematics) is a family of open language models specifically designed for mathematical reasoning. These models were trained on the Proof-Pile-2 dataset, which contains a diverse collection of mathematical content from various sources.

Currently, there are two primary variants of Llemma models:

| Model | Parameters | HF Hub Link |
|-------|------------|-------------|
| Llemma 7b | 7 billion | [EleutherAI/llemma_7b](https://huggingface.co/EleutherAI/llemma_7b) |
| Llemma 34b | 34 billion | [EleutherAI/llemma_34b](https://huggingface.co/EleutherAI/llemma_34b) |

Sources: [README.md:11-14]()

## Model Capabilities and Focus

Llemma models specialize in:

1. Mathematical reasoning
2. Theorem proving
3. Understanding formal mathematics
4. Processing mathematical notation
5. Mathematical content generation

The models were designed to demonstrate strong performance on mathematical tasks while maintaining general language capabilities.

```mermaid
graph TD
    subgraph "Llemma_Model_Family"
        llemma["Llemma Models"]
        llemma7b["Llemma 7b"]
        llemma34b["Llemma 34b"]
        
        llemma --> llemma7b
        llemma --> llemma34b
    end
    
    subgraph "Key_Capabilities"
        cap1["Mathematical Reasoning"]
        cap2["Formal Theorem Proving"]
        cap3["Mathematical Content Generation"]
        cap4["Mathematical Notation Understanding"]
    end
    
    llemma7b --> cap1
    llemma7b --> cap2
    llemma7b --> cap3
    llemma7b --> cap4
    
    llemma34b --> cap1
    llemma34b --> cap2
    llemma34b --> cap3
    llemma34b --> cap4
```

Sources: [README.md:1-7]()

## Model Ecosystem and Integration

Llemma models operate within a broader ecosystem of tools and datasets focused on mathematical language modeling. The diagram below illustrates how the Llemma models connect with other components of the math-lm repository:

```mermaid
graph TD
    subgraph "Model_Components"
        llemma["Llemma Models"]
        llemma7b["llemma_7b"]
        llemma34b["llemma_34b"]
        
        llemma --> llemma7b
        llemma --> llemma34b
    end
    
    subgraph "Training_Infrastructure"
        gpt_neox["gpt-neox"]
        proof_pile["Proof-Pile-2 Dataset"]
    end
    
    subgraph "Evaluation_Components"
        eval_harness["lm-evaluation-harness"]
        formal2formal["llemma_formal2formal"]
        overlap["overlap"]
    end
    
    subgraph "Fine-tuning_Components"
        metamath["finetunes/MetaMath"]
    end
    
    gpt_neox --> llemma
    proof_pile --> gpt_neox
    
    llemma --> eval_harness
    llemma --> formal2formal
    llemma --> overlap
    llemma --> metamath
```

Sources: [README.md:20-30]()

## Model Access and Usage

The Llemma models are available on the Hugging Face Hub and can be accessed using standard Hugging Face Transformers interfaces. The models are distributed under open licenses, allowing for academic and commercial use.

### Basic Usage Example

To use the models with the Hugging Face Transformers library:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

# For the 7B parameter model
tokenizer = AutoTokenizer.from_pretrained("EleutherAI/llemma_7b")
model = AutoModelForCausalLM.from_pretrained("EleutherAI/llemma_7b")

# For the 34B parameter model
# tokenizer = AutoTokenizer.from_pretrained("EleutherAI/llemma_34b")
# model = AutoModelForCausalLM.from_pretrained("EleutherAI/llemma_34b")

# Example usage
input_text = "Prove that the sum of two even numbers is even."
inputs = tokenizer(input_text, return_tensors="pt")
outputs = model.generate(**inputs, max_length=200)
result = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(result)
```

## Applications

Llemma models can be applied to various mathematical tasks:

1. **Mathematical Problem Solving**: Generating solutions to mathematical problems across various domains.

2. **Theorem Proving**: Assisting with formal theorem proving, particularly through the llemma_formal2formal component.

3. **Educational Assistance**: Explaining mathematical concepts and providing step-by-step solutions.

4. **Research Aid**: Supporting mathematical research by generating conjectures, lemmas, or exploring proof ideas.

5. **Code Generation**: Creating mathematical code in various programming and theorem-proving languages.

```mermaid
graph LR
    subgraph "Llemma_Models"
        llemma7b["llemma_7b"]
        llemma34b["llemma_34b"]
    end
    
    subgraph "Applications"
        app1["Problem Solving"]
        app2["Theorem Proving"]
        app3["Educational Aid"]
        app4["Research Support"]
        app5["Code Generation"]
    end
    
    llemma7b --> app1
    llemma7b --> app2
    llemma7b --> app3
    llemma7b --> app4
    llemma7b --> app5
    
    llemma34b --> app1
    llemma34b --> app2
    llemma34b --> app3
    llemma34b --> app4
    llemma34b --> app5
```

Sources: [README.md:7-19]()

## Related Systems and Components

The Llemma models are closely related to several other components in the math-lm repository:

1. **Training Data**: The models are trained on the [Proof-Pile-2 Dataset](#3), which includes mathematical content from various sources.

2. **Model Architecture**: Based on the GPT-NeoX architecture with specific adaptations for mathematical content. See [Model Architecture](#2.1) for details.

3. **Evaluation**: Performance is measured using customized benchmarks in the lm-evaluation-harness.

4. **Fine-tuning**: The models can be further specialized using the MetaMath approach in the finetunes submodule.

5. **Theorem Proving**: Formal mathematics capabilities are extended through the llemma_formal2formal submodule.

Sources: [README.md:21-28]()

## Citation

When using Llemma models in research, please cite the original paper:

```
@article{azerbayev2023llemma,
  title={Llemma: An Open Language Model For Mathematics}, 
  author={Azerbayev, Zhangir and Schoelkopf, Hailey and Paster, Keiran and Dos Santos, Marco and McAleer, Stephen and Jiang, Albert Q. and Deng, Jia and Biderman, Stella and Welleck, Sean},
  journal={arXiv preprint arXiv:2310.06786},
  year={2023}
}
```

Sources: [README.md:32-41]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document describes the architecture of the Llemma language models for mathematics. It covers the design decisions, core components, and technical specifications of both Llemma 7b and Llemma 34b models. For information about the training process, see [Training Process](#2.2).

## Overview

Llemma models are built on the GPT-NeoX architecture, which is an open-source implementation of decoder-only transformer language models. The models come in two parameter sizes: 7 billion (7b) and 34 billion (34b), each designed with the specific purpose of mathematical reasoning and comprehension.

```mermaid
graph TD
    subgraph "Llemma Models"
        A["Llemma Base Architecture"]
        A --> B["Llemma 7b"]
        A --> C["Llemma 34b"]
    end
    
    A --> D["GPT-NeoX Framework"]
    D --> E["Transformer-based Architecture"]
    E --> F["Decoder-only Design"]
    
    B --> G["7B Parameters"]
    C --> H["34B Parameters"]
```

Sources: [README.md:11-14]()

## GPT-NeoX Foundation

Llemma models are implemented using a modified branch of the GPT-NeoX framework. GPT-NeoX provides a scalable framework for training large language models with capabilities for distributed training across multiple GPUs and nodes.

```mermaid
graph LR
    A["math-lm Repository"] --> B["gpt-neox Submodule"]
    B --> C["Modified EleutherAI/gpt-neox"]
    C --> D["Transformer Architecture"]
    D --> E["Multi-head Attention"]
    D --> F["Feed-forward Networks"]
    D --> G["Layer Normalization"]
    D --> H["Positional Encodings"]
```

Sources: [README.md:24](), [.gitmodules:1-3]()

## Architecture Specifications

Both Llemma models follow the standard transformer architecture with some specific configurations based on their parameter count. The general structure includes:

1. **Input Embedding Layer**: Converts tokens into continuous vector representations
2. **Multiple Transformer Layers**: Each containing:
   - Multi-head self-attention mechanism
   - Feed-forward neural networks
   - Layer normalization components
   - Residual connections
3. **Output Layer**: Projects the final hidden states to vocabulary logits

### Model Variants Comparison

| Feature | Llemma 7b | Llemma 34b |
|---------|-----------|------------|
| Parameters | 7 billion | 34 billion |
| Depth (layers) | Moderate | Deep |
| Width (dimensions) | Moderate | Large |
| Attention Heads | Multiple | More numerous |
| Context Length | Supports mathematical content | Supports mathematical content |
| Purpose | Mathematical reasoning | Advanced mathematical reasoning |

Sources: [README.md:11-14]()

## Architectural Components

The primary components of the Llemma models are inherited from the GPT-NeoX architecture, with specific adaptations for mathematical content processing.

```mermaid
graph TD
    subgraph "Llemma Model Architecture"
        A["Input"] --> B["Token Embeddings"]
        B --> C["Position Embeddings"]
        
        C --> D["Transformer Blocks"]
        
        subgraph "Transformer Block Structure"
            E["Layer Normalization"]
            F["Multi-head Self-attention"]
            G["Layer Normalization"]
            H["Feed-forward Network"]
        end
        
        D --> I["Final Layer Normalization"]
        I --> J["Output Layer"]
        J --> K["Vocabulary Logits"]
    end
    
    E --> F
    F --> G
    G --> H
    H --> |"Residual Connection"| E
```

### Self-Attention Mechanism

The self-attention mechanism in Llemma models follows the standard multi-head attention design:

```mermaid
graph TD
    A["Input Hidden States"] --> B["Query Transformation"]
    A --> C["Key Transformation"]
    A --> D["Value Transformation"]
    
    B --> E["Attention Scores Computation"]
    C --> E
    
    E --> F["Attention Weights"]
    F --> G["Weighted Sum of Values"]
    D --> G
    
    G --> H["Concatenate Multiple Heads"]
    H --> I["Linear Projection"]
    I --> J["Output Hidden States"]
```

Sources: [.gitmodules:1-3]()

## Tokenization and Vocabulary

Llemma models utilize a tokenization system adapted for mathematical content, allowing them to efficiently process and generate mathematical expressions, symbols, and proofs.

### Embeddings System

The embedding system is designed to handle mathematical notation efficiently:

```mermaid
graph LR
    A["Mathematical Input"] --> B["Tokenizer"]
    B --> C["Tokens"]
    C --> D["Token Embedding Lookup"]
    D --> E["Position Encoding Addition"]
    E --> F["Embedded Representation"]
    F --> G["Transformer Layers"]
```

Sources: [README.md:7-9]()

## Technical Implementation

Llemma models are implemented using the EleutherAI/gpt-neox framework, which provides efficient distributed training capabilities. The implementation allows for:

1. **Distributed Training**: Training across multiple GPUs and nodes
2. **Memory Optimization**: Techniques to manage memory during large model training
3. **Parallelism**: Supporting data, tensor, and pipeline parallelism

```mermaid
graph TD
    subgraph "Technical Implementation"
        A["Llemma Model"]
        A --> B["GPT-NeoX Framework"]
        
        B --> C["Model Parallelism"]
        C --> C1["Tensor Parallelism"]
        C --> C2["Pipeline Parallelism"]
        
        B --> D["Optimization Techniques"]
        D --> D1["Memory Management"]
        D --> D2["Gradient Accumulation"]
        
        B --> E["Distributed Training"]
        E --> E1["Multi-GPU Support"]
        E --> E2["Multi-Node Capability"]
    end
```

Sources: [README.md:24](), [.gitmodules:1-3]()

## Integration with the Broader System

The Llemma model architecture is a key component in the overall math-lm system, interacting with other components for training, evaluation, and application.

```mermaid
graph TD
    subgraph "Llemma System Integration"
        A["Llemma Model Architecture"]
        B["Training Pipeline"]
        C["Evaluation Framework"]
        D["Fine-tuning System"]
        E["Theorem Proving Application"]
        
        A <--> B
        A <--> C
        A <--> D
        A <--> E
        
        B --> F["Proof-Pile-2 Dataset"]
        C --> G["lm-evaluation-harness"]
        D --> H["MetaMath"]
        E --> I["llemma_formal2formal"]
    end
```

Sources: [README.md:21-28](), [.gitmodules:1-15]()

## Summary

The Llemma model architecture builds upon the GPT-NeoX framework, utilizing a decoder-only transformer design that has been optimized for mathematical content processing. Available in both 7B and 34B parameter sizes, these models maintain the core transformer components while incorporating specific adaptations to enhance their performance on mathematical reasoning tasks.

The architecture's integration with specialized training data (Proof-Pile-2) and evaluation frameworks enables Llemma to achieve state-of-the-art performance in mathematical domains, making it a powerful tool for mathematical reasoning, proof generation, and theorem proving.

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document describes the training process for the Llemma language models for mathematics, including the preparation, configuration, execution, and monitoring of training runs. For information about the model architecture itself, see [Model Architecture](#2.1). For details about the Proof-Pile-2 dataset used to train these models, see [Proof-Pile-2 Dataset](#3).

## Overview of the Training Process

Llemma models are trained using a modified version of the GPT-NeoX framework on the Proof-Pile-2 dataset, which contains a diverse collection of mathematical content. The training process involves several stages, from data preparation to final model evaluation.

```mermaid
flowchart TD
    A["Proof-Pile-2 Dataset"] --> B["Data Preprocessing"]
    B --> C["Training Configuration"]
    C --> D["Model Initialization"]
    D --> E["Training Loop"]
    E --> F["Checkpoint Saving"]
    E --> G["Evaluation"]
    F --> H["Final Model Selection"]
    G --> H
    H --> I["Model Conversion & Publishing"]

    subgraph "GPT-NeoX Framework"
        C
        D
        E
        F
        G
    end
```

Sources: README.md

## Training Infrastructure

The Llemma models are trained using the GPT-NeoX framework, a distributed training implementation designed for large language models. The system leverages a modified branch of GPT-NeoX that has been adapted for mathematical language model training.

```mermaid
flowchart LR
    A["math-lm Repository"] --> B["gpt-neox Submodule"]
    B --> C["Distributed Training"]
    B --> D["Model Configuration"]
    B --> E["Tokenization"]
    B --> F["Checkpointing"]
    B --> G["Evaluation"]
    
    subgraph "Training Infrastructure Components"
        C
        D
        E
        F
        G
    end
```

Sources: README.md

## Training Data Preparation

Before training, the Proof-Pile-2 dataset must be processed into a format suitable for the GPT-NeoX training framework. This involves tokenization, file formatting, and optionally, additional preprocessing specific to mathematical content.

```mermaid
flowchart TD
    A["Raw Data Sources"] --> B["proof_pile_2 Processing Scripts"]
    B --> C["Tokenized Data"]
    C --> D["GPT-NeoX Training Format"]
    
    A --> A1["AlgebraicStack"]
    A --> A2["ArXiv Data"]
    A --> A3["OpenWebMath"]
    
    B --> B1["Tokenization"]
    B --> B2["Data Cleaning"]
    B --> B3["Format Conversion"]
```

Sources: README.md

## Model Configuration

The GPT-NeoX framework requires a configuration file that specifies the model architecture, training hyperparameters, and other settings. For Llemma, these configurations define the model size (7B or 34B parameters), learning rates, batch sizes, and other training specifics.

### Model Variants

| Model | Parameters | Description |
|-------|------------|-------------|
| Llemma 7b | 7 billion | Smaller model with good performance/compute balance |
| Llemma 34b | 34 billion | Larger model with enhanced mathematical capabilities |

Sources: README.md

## Training Execution

The training process is executed using GPT-NeoX's distributed training framework, which allows for efficient training across multiple GPUs and nodes. The process includes the following stages:

```mermaid
sequenceDiagram
    participant "Data Loader" as DL
    participant "Trainer" as T
    participant "Model" as M
    participant "Optimizer" as O
    participant "Evaluator" as E
    
    DL->>T: Load batch
    T->>M: Forward pass
    M->>T: Loss calculation
    T->>O: Backward pass & optimization
    Note over T,O: Gradient accumulation steps
    T->>T: Log metrics
    T->>E: Periodic evaluation
    T->>T: Save checkpoints
```

Sources: README.md

## Distributed Training Architecture

Training large language models like Llemma requires significant computational resources and distributed training techniques. The GPT-NeoX framework used for Llemma implements several optimization strategies:

```mermaid
flowchart TD
    A["main.py"] --> B["Training Process"]
    B --> C["Data Parallel Training"]
    B --> D["Model Parallel Training"]
    B --> E["Mixed Precision Training"]
    B --> F["Gradient Accumulation"]
    B --> G["Checkpointing"]
    
    C --> C1["Multiple GPUs"]
    D --> D1["Tensor Parallelism"]
    D --> D2["Pipeline Parallelism"]
    E --> E1["FP16/BF16 Computation"]
```

Sources: README.md

## Training Monitoring and Evaluation

During training, various metrics are monitored to track the model's progress and ensure it's learning effectively. The training framework regularly evaluates the model on validation data and logs key metrics such as loss, perplexity, and learning rate.

```mermaid
flowchart LR
    A["Training Loop"] --> B["Metrics Collection"]
    B --> C["Validation Evaluation"]
    C --> D["Logging"]
    D --> E["Visualization"]
    
    B --> B1["Training Loss"]
    B --> B2["Learning Rate"]
    B --> B3["Gradient Norm"]
    
    C --> C1["Validation Loss"]
    C --> C2["Perplexity"]
```

Sources: README.md

## Post-Training Processing

After training, the models undergo additional processing steps before being published:

1. **Model conversion**: Converting from GPT-NeoX format to Hugging Face Transformers format
2. **Evaluation**: Comprehensive evaluation on mathematical tasks
3. **Publishing**: Uploading models to Hugging Face Hub

```mermaid
flowchart LR
    A["Trained NeoX Model"] --> B["Model Conversion Scripts"]
    B --> C["Hugging Face Format"]
    C --> D["Final Evaluation"]
    D --> E["Model Publishing"]
    
    E --> E1["HuggingFace Model Hub"]
    E1 --> E2["EleutherAI/llemma_7b"]
    E1 --> E3["EleutherAI/llemma_34b"]
```

Sources: README.md

## Fine-tuning Possibilities

The base Llemma models can be further fine-tuned for specific mathematical tasks using the finetunes/MetaMath submodule included in the repository.

```mermaid
flowchart LR
    A["Base Llemma Model"] --> B["finetunes/MetaMath"]
    B --> C["Task-specific Model"]
    
    B --> B1["Fine-tuning Configuration"]
    B --> B2["Dataset Selection"]
    B --> B3["Training Parameters"]
```

Sources: README.md

## Practical Considerations for Training

When training Llemma models or similar mathematical language models, several practical considerations should be kept in mind:

1. **Computational Requirements**: Training the 34B parameter model requires significant computational resources
2. **Data Quality**: Mathematical content requires high-quality, diverse training data
3. **Evaluation**: Specialized evaluation metrics for mathematical capabilities
4. **Tokenization**: Special consideration for mathematical notation and symbols

Sources: README.md

## Conclusion

The training process for Llemma models leverages the GPT-NeoX framework and the Proof-Pile-2 dataset to create language models specifically optimized for mathematical content. This process involves careful data preparation, model configuration, distributed training execution, and comprehensive evaluation to ensure the models perform well on mathematical tasks.

For more detailed information about the components of this training process, refer to the following pages:
- [Model Architecture](#2.1) for details about the model structure
- [Proof-Pile-2 Dataset](#3) for information about the training data
- [Model Evaluation](#4.1) for evaluation methodologies and results

---

# Page: Proof-Pile-2 Dataset

# Proof-Pile-2 Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [proof_pile_2/README.md](proof_pile_2/README.md)
- [proof_pile_2/algebraic_stack/README.md](proof_pile_2/algebraic_stack/README.md)
- [proof_pile_2/algebraic_stack/get_source.sh](proof_pile_2/algebraic_stack/get_source.sh)
- [proof_pile_2/arXiv_redpajama/README.md](proof_pile_2/arXiv_redpajama/README.md)

</details>



## Purpose and Scope

The Proof-Pile-2 Dataset is a specialized corpus of mathematical content designed for training the Llemma language models for mathematics. This document describes the composition, structure, and preparation of the dataset, as well as how to reproduce it from original sources. For information about how the dataset is used in model training, see [Training Process](#2.2).

## Dataset Overview

Proof-Pile-2 is a curated collection of mathematical content from multiple sources, specifically designed to enhance language models' mathematical reasoning capabilities. The dataset serves as the primary training corpus for the Llemma models.

```mermaid
graph TD
    A["Proof-Pile-2 Dataset"] --> B["AlgebraicStack"]
    A --> C["ArXiv Data"]
    A --> D["OpenWebMath"]
    
    B --> B1["Source Code"]
    B --> B2["Proof Steps"]
    
    B1 --> B1a["The Stack (filtered)"]
    B1 --> B1b["GitHub Repositories"]
    
    B1b --> B1b1["Isabelle Code"]
    B1b --> B1b2["MATLAB Code"]
    B1b --> B1b3["Coq Code"]
    B1b --> B1b4["Lean Code"]
    
    B2 --> B2a["Lean Proof Steps"]
    B2 --> B2b["Isabelle Proof Steps"]
    
    C --> C1["RedPajama ArXiv"]
```

Sources: [README.md:15-16](), [proof_pile_2/README.md:3-7]()

## Dataset Components

The Proof-Pile-2 dataset consists of three main components, each serving a specific purpose in providing diverse mathematical content:

| Component | Description | Source | Processing |
|-----------|-------------|--------|------------|
| AlgebraicStack | Collection of formal mathematics code and proof steps | The Stack, GitHub, custom datasets | Extensive filtering and preprocessing |
| ArXiv | Academic papers with mathematical content | RedPajama ArXiv subset | Train-validation-test split |
| OpenWebMath | High-quality mathematical web text | Original dataset | No additional processing |

Sources: [proof_pile_2/README.md:3-7](), [README.md:41-65]()

## AlgebraicStack Component

The AlgebraicStack is the largest source of tokens in the Proof-Pile-2 dataset. It combines source code from various programming languages specialized for mathematics and formal theorem proving, along with proof steps data.

### Source Code Collection

Source code in the AlgebraicStack comes from two primary sources:
1. Filtered subset of [The Stack](https://huggingface.co/datasets/bigcode/the-stack-dedup)
2. Directly downloaded repositories from GitHub

The data collection process is automated through scripts:

```mermaid
flowchart LR
    A["get_source.sh"] --> B["process_stack.py"]
    A --> C["process_github.py"]
    
    B --> D["Filtered Stack Data"]
    
    C --> E["GitHub Data"]
    E --> E1["Isabelle Code"]
    E --> E2["MATLAB Code"]
    E --> E3["Coq Code"]
    E --> E4["Lean Code"]
    
    D --> F["data_jsonl Directory"]
    E --> F
```

The collection script executes these steps:
1. Filter mathematics-related content from The Stack
2. Download Isabelle and MATLAB code from GitHub
3. Download limited Coq code (100,000 files) from GitHub with batch processing by week
4. Download limited Lean code (100,000 files) from GitHub with batch processing by week, starting from January 2017

Sources: [proof_pile_2/algebraic_stack/README.md:1-14](), [proof_pile_2/algebraic_stack/get_source.sh:1-5]()

### Proof Steps Data

In addition to source code, AlgebraicStack includes proof steps from formal theorem provers:

1. **Lean Proof Steps**: Created from the `lean-training-data` repository with preprocessing via `process_lean_proofsteps.py`

2. **Isabelle Proof Steps**: Processed from the PISA dataset using `process_isabelle_proofsteps.py`

These components contain step-by-step formal proofs that help language models learn mathematical reasoning patterns.

Sources: [proof_pile_2/algebraic_stack/README.md:15-27]()

## ArXiv Component

The ArXiv component incorporates mathematical content from academic papers. It utilizes the RedPajama ArXiv subset, a permissively licensed dataset of ArXiv papers.

### Data Preparation

The ArXiv component requires no additional preprocessing beyond what was done in the original RedPajama project. The main contribution is creating a standardized train-validation-test split to ensure consistent model evaluation. This split is implemented through the `download.sh` script in the `arXiv_redpajama` directory.

```mermaid
flowchart LR
    A["download.sh"] --> B["RedPajama ArXiv Data"]
    B --> C["Train Split"]
    B --> D["Validation Split"]
    B --> E["Test Split"]
```

Sources: [proof_pile_2/arXiv_redpajama/README.md:1-7](), [proof_pile_2/README.md:5]()

## OpenWebMath Component

OpenWebMath is a curated dataset of high-quality mathematical content from the web. As noted in the repository documentation, this component is used without additional filtering or preprocessing in the Proof-Pile-2 dataset.

The dataset is cited in the repository as:
```
@article{paster2023openwebmath,
  title={OpenWebMath: An Open Dataset of High-Quality Mathematical Web Text},
  author={Paster, Keiran and Santos, Marco Dos and Azerbayev, Zhangir and Ba, Jimmy},
  journal={arXiv preprint arXiv:2310.06786},
  year={2023}
}
```

Sources: [proof_pile_2/README.md:6-7](), [README.md:44-50]()

## Data Processing Pipeline

The overall pipeline for creating the Proof-Pile-2 dataset involves collecting and processing data from multiple sources, then combining them into a unified format suitable for model training.

```mermaid
flowchart TD
    subgraph "AlgebraicStack"
        A1["process_stack.py"] --> D1["Filtered Stack Data"]
        A2["process_github.py"] --> D2["GitHub Code"]
        A3["process_lean_proofsteps.py"] --> D3["Lean Proof Steps"]
        A4["process_isabelle_proofsteps.py"] --> D4["Isabelle Proof Steps"]
    end
    
    subgraph "ArXiv"
        B1["download.sh"] --> E1["RedPajama ArXiv Data"]
    end
    
    subgraph "OpenWebMath"
        C1["OpenWebMath Dataset"] --> F1["Raw OpenWebMath"]
    end
    
    D1 --> G["Proof-Pile-2 Dataset"]
    D2 --> G
    D3 --> G
    D4 --> G
    E1 --> G
    F1 --> G
    
    G --> H["Llemma Model Training"]
```

Each component has its own preprocessing pipeline, but they all converge into the unified Proof-Pile-2 dataset, which is then used to train the Llemma models.

Sources: [proof_pile_2/README.md:1-7](), [proof_pile_2/algebraic_stack/README.md:1-27](), [proof_pile_2/arXiv_redpajama/README.md:1-7]()

## Accessing the Dataset

The complete Proof-Pile-2 dataset is available on the Hugging Face Hub at:
- [`EleutherAI/proof-pile-2`](https://huggingface.co/datasets/EleutherAI/proof-pile-2)

The AlgebraicStack component specifically can be found at:
- [`EleutherAI/AlgebraicStack`](https://huggingface.co/datasets/EleutherAI/proof-pile-2/tree/main/algebraic-stack)

Sources: [README.md:11-16]()

## Reproducing the Dataset

To reproduce the dataset from original sources:

1. Clone the math-lm repository with submodules:
   ```bash
   git clone --recurse-submodules https://github.com/EleutherAI/math-lm.git
   ```

2. Navigate to the proof_pile_2 directory:
   ```bash
   cd math-lm/proof_pile_2
   ```

3. Follow the instructions in each component's README:
   - For AlgebraicStack: `algebraic_stack/README.md`
   - For ArXiv: `arXiv_redpajama/README.md`
   - OpenWebMath requires no additional processing

Note that reproducing the AlgebraicStack requires access tokens for Hugging Face (to access The Stack) and optionally GitHub (for faster downloads).

Sources: [README.md:30](), [proof_pile_2/algebraic_stack/README.md:8-14]()

---

# Page: AlgebraicStack

# AlgebraicStack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proof_pile_2/README.md](proof_pile_2/README.md)
- [proof_pile_2/algebraic_stack/README.md](proof_pile_2/algebraic_stack/README.md)
- [proof_pile_2/algebraic_stack/analysis/analysis.ipynb](proof_pile_2/algebraic_stack/analysis/analysis.ipynb)
- [proof_pile_2/algebraic_stack/get_source.sh](proof_pile_2/algebraic_stack/get_source.sh)
- [proof_pile_2/algebraic_stack/process_github.py](proof_pile_2/algebraic_stack/process_github.py)
- [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py](proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py)
- [proof_pile_2/arXiv_redpajama/README.md](proof_pile_2/arXiv_redpajama/README.md)

</details>



## Overview

AlgebraicStack is a key component of the Proof-Pile-2 dataset used for training the Llemma language models for mathematics. It consists of a carefully curated collection of mathematical code and formal proofs from various sources, with a focus on theorem-proving languages and mathematical software. This document details the structure, creation process, and components of AlgebraicStack. For information about the overall Proof-Pile-2 dataset, see [Proof-Pile-2 Dataset](#3).

Sources: [proof_pile_2/algebraic_stack/README.md:1-26](), [proof_pile_2/README.md:1-7]()

## Components of AlgebraicStack

AlgebraicStack consists of three main components:

1. **Source Code** - Mathematical code from The Stack dataset and GitHub repositories
2. **Lean Proofsteps** - Formal proof steps from the Lean theorem prover
3. **Isabelle Proofsteps** - Formal proof steps from the Isabelle theorem prover

These components together form a comprehensive collection of mathematical code and proofs that serve as training data for the Llemma models.

### Component Diagram

```mermaid
flowchart LR
    A["AlgebraicStack"] --> B["Source Code"]
    A --> C["Lean Proofsteps"]
    A --> D["Isabelle Proofsteps"]
    
    B --> B1["The Stack Filtered Code"]
    B --> B2["GitHub Repositories"]
    
    B2 --> B2a["Isabelle (.thy files)"]
    B2 --> B2b["MATLAB (.m files)"]
    B2 --> B2c["Coq (.v files)"]
    B2 --> B2d["Lean (.lean files)"]
    
    C --> C1["Lean Training Data"]
    D --> D1["PISA Dataset"]
```

Sources: [proof_pile_2/algebraic_stack/README.md:5-14](), [proof_pile_2/algebraic_stack/get_source.sh:1-5]()

## Source Code Collection

The source code component is the largest part of AlgebraicStack in terms of token count. It includes:

1. **Filtered Code from The Stack** - The Stack is a large dataset of code from various programming languages. AlgebraicStack filters this dataset to extract mathematically relevant code.
2. **GitHub Repositories** - Additional code is downloaded directly from GitHub repositories, focusing on four key languages:
   - **Isabelle** (.thy files) - A theorem proving environment
   - **MATLAB** (.m files) - A numerical computing environment
   - **Coq** (.v files) - A proof assistant for formal verification
   - **Lean** (.lean files) - A theorem prover and programming language

### Source Code Processing Pipeline

```mermaid
flowchart TD
    A["get_source.sh Script"] --> B["process_stack.py"]
    A --> C["process_github.py"]
    
    B --> B1["Filter The Stack Dataset"]
    B1 --> D["Filtered Code Files"]
    
    C --> C1["GitHub Repository Search"]
    C1 --> C2["Repository Download"]
    C2 --> C3["File Filtering"]
    C3 --> C4["Content Filtering"]
    C4 --> C5["Deduplication"]
    C5 --> E["GitHub Code Files"]
    
    D --> F["data_jsonl Directory"]
    E --> F
    
    subgraph "Language-Specific Filters"
        G1["filter_isabelle()"]
        G2["filter_matlab()"]
        G3["filter_coq()"]
        G4["filter_lean()"]
    end
    
    C4 -.-> G1
    C4 -.-> G2
    C4 -.-> G3
    C4 -.-> G4
```

Sources: [proof_pile_2/algebraic_stack/get_source.sh:1-5](), [proof_pile_2/algebraic_stack/process_github.py:1-793]()

### Source Code Collection Process

The source code collection involves several steps:

1. **Repository Selection**: Top repositories by stars are selected for each language (Isabelle, MATLAB, Coq, and Lean)
2. **File Download**: Files are downloaded from these repositories
3. **Content Filtering**: Each file is filtered based on language-specific criteria:
   - For **Isabelle**: Files containing theorem-proving keywords and not from banned repositories
   - For **MATLAB**: Files that don't contain Objective-C or C keywords
   - For **Coq**: Files containing Coq-specific keywords and not Verilog keywords
   - For **Lean**: Files containing theorem-proving keywords, excluding dependency files or banned repositories

4. **Data Quality Filters**: Common filters applied to all files include:
   - Maximum file size limit (1MB)
   - Maximum numerical density limit (0.5) - proportion of numeric characters
   - Deduplication using chunk-based hashing

Sources: [proof_pile_2/algebraic_stack/process_github.py:362-376](), [proof_pile_2/algebraic_stack/process_github.py:419-447](), [proof_pile_2/algebraic_stack/process_github.py:511-532](), [proof_pile_2/algebraic_stack/process_github.py:384-414](), [proof_pile_2/algebraic_stack/process_github.py:534-550]()

## Lean Proofsteps

The Lean proofsteps component consists of formal proof steps from the Lean theorem prover. This component focuses on capturing the step-by-step reasoning process used in formal mathematical proofs.

### Collection Process

1. Clone the Lean training data repository: `lean-training-data` from GitHub
2. Follow the setup instructions in the repository's README
3. Run the processing script `process_lean_proofsteps.py` with a path to the Llama tokenizer model
4. The processed data is saved in the `data_jsonl` directory

Sources: [proof_pile_2/algebraic_stack/README.md:16-21]()

## Isabelle Proofsteps

The Isabelle proofsteps component consists of formal proof steps from the Isabelle theorem prover, processed from the PISA dataset.

### Processing Pipeline

```mermaid
flowchart TD
    A["process_isabelle_proofsteps.py"] --> B["Load Test Set"]
    B --> C["Create Dataset"]
    C --> D["Process AFP Folder"]
    C --> E["Process STD Folder"]
    D --> F["Format Proof Steps"]
    E --> F
    F --> G["data_jsonl/isabelle Files"]
    
    subgraph "Proof Format"
        H1["[STATEMENT]\nTheorem text"]
        H2["[PROOF STATE]\nState"]
        H3["[PROOF STEP]\nStep"]
    end
    
    F -.-> H1
    F -.-> H2
    F -.-> H3
```

Sources: [proof_pile_2/algebraic_stack/README.md:23-26](), [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py:1-111]()

### Processing Steps

1. Download the PISA dataset from the Portal-to-ISAbelle repository
2. Extract theorem statements from the test set for decontamination
3. Process proof files from the AFP (Archive of Formal Proofs) and STD (Standard Library) folders
4. Format each proof with markers for statement, proof state, and proof step
5. Save the processed proofs to a JSONL file

The formatting structure for each proof is:
- `[STATEMENT]` - The theorem statement
- `[PROOF STATE]` - The current state of the proof
- `[PROOF STEP]` - The next step in the proof

Sources: [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py:21-37](), [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py:61-91]()

## Data Format and Structure

The processed data from all components of AlgebraicStack is stored in the `data_jsonl` directory, organized by language and split (train, validation, test). Each file is in JSONL (JSON Lines) format, with each line containing a JSON object representing a single document.

### File Structure

```mermaid
flowchart LR
    A["data_jsonl/"] --> B["train/"]
    A --> C["validation/"]
    A --> D["test/"]
    
    B --> B1["github-coq-train-*.jsonl"]
    B --> B2["github-isabelle-train-*.jsonl"]
    B --> B3["github-MATLAB-train-*.jsonl"]
    B --> B4["github-lean-train-*.jsonl"]
    B --> B5["pisa_dataset.jsonl"]
    B --> B6["lean_proofsteps.jsonl"]
```

Sources: [proof_pile_2/algebraic_stack/process_github.py:270-284]()

### Document Format

Source code files are stored with the following structure:
```json
{
  "text": "Source code content",
  "meta": {
    "author": "GitHub username",
    "repo": "Repository name",
    "path": "Path to file in repository",
    "sha": "Commit hash"
  }
}
```

Isabelle proofsteps are stored with this structure:
```json
{
  "proof": "Formatted proof content with [STATEMENT], [PROOF STATE], and [PROOF STEP] markers",
  "metadata": {
    "file": "Original theory file name",
    "length": "Number of proof steps"
  }
}
```

Sources: [proof_pile_2/algebraic_stack/process_github.py:208-214](), [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py:89-90]()

## Integration with Proof-Pile-2

AlgebraicStack is one of three major components of the Proof-Pile-2 dataset, alongside ArXiv data and OpenWebMath. The complete dataset structure is:

| Component | Content Type | Source |
|-----------|--------------|--------|
| AlgebraicStack | Source code and formal proofs | The Stack, GitHub, Lean and Isabelle provers |
| ArXiv | Mathematical papers | RedPajama ArXiv subset |
| OpenWebMath | Web mathematics | OpenWebMath dataset |

The three components together provide a diverse set of mathematical content for training the Llemma models, with AlgebraicStack specifically contributing code and formal proofs.

Sources: [proof_pile_2/README.md:3-6]()

## Reproduction and Usage

To reproduce the AlgebraicStack:

1. **Environment Setup**:
   - Set `HUGGING_FACE_TOKEN` environment variable with access to The Stack dataset
   - Set `GITHUB_ACCESS_TOKEN` environment variable for faster GitHub downloads

2. **Source Code Collection**:
   ```bash
   cd proof_pile_2/algebraic_stack
   ./get_source.sh $NUM_CPUS
   ```

3. **Lean Proofsteps** (requires additional setup):
   ```bash
   git clone https://github.com/semorrison/lean-training-data.git
   cd lean-training-data
   # Follow README.md setup instructions
   process_lean_proofsteps.py --vocab /path/to/llama/tokenizer.model
   ```

4. **Isabelle Proofsteps** (requires additional setup):
   - Extract/download the PISA dataset from Portal-to-ISAbelle repository
   - Run `process_isabelle_proofsteps.py` with correct paths to AFP and STD extractions

The resulting dataset will be in the `data_jsonl` directory and can be used for training language models.

Sources: [proof_pile_2/algebraic_stack/README.md:7-26]()

---

# Page: ArXiv Data

# ArXiv Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proof_pile_2/README.md](proof_pile_2/README.md)
- [proof_pile_2/algebraic_stack/README.md](proof_pile_2/algebraic_stack/README.md)
- [proof_pile_2/algebraic_stack/get_source.sh](proof_pile_2/algebraic_stack/get_source.sh)
- [proof_pile_2/algebraic_stack/process_stack.py](proof_pile_2/algebraic_stack/process_stack.py)
- [proof_pile_2/arXiv_redpajama/README.md](proof_pile_2/arXiv_redpajama/README.md)
- [proof_pile_2/arXiv_redpajama/download.sh](proof_pile_2/arXiv_redpajama/download.sh)
- [proof_pile_2/arXiv_redpajama/urls.txt](proof_pile_2/arXiv_redpajama/urls.txt)

</details>



## Purpose and Overview

The ArXiv Data component is responsible for acquiring and processing scientific papers from arXiv.org for inclusion in the Proof-Pile-2 dataset used to train the Llemma mathematical language models. Unlike the AlgebraicStack component which requires extensive filtering and preprocessing, the ArXiv component uses pre-processed data from the RedPajama dataset and only applies minimal processing to create train/validation/test splits. For information about other components of the Proof-Pile-2 dataset, see [AlgebraicStack](#3.1) and [Data Processing Pipeline](#3.3).

Sources: [proof_pile_2/README.md:1-7](), [proof_pile_2/arXiv_redpajama/README.md:1-7]()

## Data Source and Acquisition

The ArXiv data is sourced from the RedPajama dataset's ArXiv subset, which contains scientific papers from arXiv.org in JSONL format. The papers cover various fields including mathematics, computer science, physics, and other scientific disciplines, providing rich mathematical content for model training.

```mermaid
graph TD
    A["RedPajama ArXiv Dataset"] --> B["download.sh Script"]
    B --> C["urls.txt File"]
    C --> D["wget Download Process"]
    D --> E["Split Processing"]
    E --> F1["data_jsonl/train/ (99%)"]
    E --> F2["data_jsonl/validation/ (0.5%)"]
    E --> F3["data_jsonl/test/ (0.5%)"]
```

Sources: [proof_pile_2/arXiv_redpajama/README.md:3-6](), [proof_pile_2/arXiv_redpajama/download.sh:1-46]()

## Download and Processing Implementation

The ArXiv data acquisition and processing is implemented in the `download.sh` script. This script:

1. Reads a list of approximately 100 download URLs from `urls.txt`
2. Downloads each JSONL file using `wget`
3. Calculates the appropriate split sizes for train/validation/test sets
4. Splits each file using standard Unix text processing commands
5. Stores the resulting splits in the appropriate directories

```mermaid
graph TD
    A["download.sh Processing Flow"] --> B["Read URL from urls.txt"]
    B --> C["Download JSONL with wget"]
    C --> D["Calculate Split Sizes"]
    D --> E["Split using head/tail Commands"]
    E --> F1["Store in data_jsonl/train/"]
    E --> F2["Store in data_jsonl/validation/"]
    E --> F3["Store in data_jsonl/test/"]
    F1 --> G["Process Next URL"]
    F2 --> G
    F3 --> G
    G --"More URLs"--> B
    G --"No more URLs"--> H["Process Complete"]
```

Sources: [proof_pile_2/arXiv_redpajama/download.sh:1-46](), [proof_pile_2/arXiv_redpajama/urls.txt:1-101]()

### Key Implementation Details

The script performs these specific operations:

1. **Directory Setup**: Creates the necessary directories for storing splits [proof_pile_2/arXiv_redpajama/download.sh:7-12]()
2. **File Downloading**: Downloads each file with progress tracking [proof_pile_2/arXiv_redpajama/download.sh:26]()
3. **Split Calculation**: Determines the number of lines for each split [proof_pile_2/arXiv_redpajama/download.sh:30-34]()
   ```bash
   total_lines=$(wc -l < $tempfile)
   train_lines=$(($total_lines * 99 / 100))
   val_test_lines=$(($total_lines - $train_lines))
   val_lines=$(($val_test_lines / 2))
   test_lines=$(($val_test_lines - $val_lines))
   ```
4. **Data Splitting**: Uses head/tail commands to extract the appropriate portions [proof_pile_2/arXiv_redpajama/download.sh:37-39]()
   ```bash
   head -n $train_lines $tempfile > $dir_train/$filename
   tail -n $val_test_lines $tempfile | head -n $val_lines > $dir_val/$filename
   tail -n $test_lines $tempfile > $dir_test/$filename
   ```

Sources: [proof_pile_2/arXiv_redpajama/download.sh:1-46]()

## Dataset Structure

After processing, the ArXiv data is organized in the following directory structure:

```
proof_pile_2/arXiv_redpajama/data_jsonl/
├── train/
│   ├── arXiv_000.jsonl
│   ├── arXiv_001.jsonl
│   └── ... (approximately 100 files)
├── validation/
│   ├── arXiv_000.jsonl
│   ├── arXiv_001.jsonl
│   └── ... (approximately 100 files)
└── test/
    ├── arXiv_000.jsonl
    ├── arXiv_001.jsonl
    └── ... (approximately 100 files)
```

Each JSONL file contains multiple documents from arXiv with one document per line in JSON format. The original RedPajama format is preserved.

Sources: [proof_pile_2/arXiv_redpajama/download.sh:11-12](), [proof_pile_2/arXiv_redpajama/download.sh:37-39]()

## Split Ratio and Methodology

The ArXiv data uses a 99/0.5/0.5 split ratio for train/validation/test sets:

| Split | Percentage | Purpose |
|-------|------------|---------|
| Train | 99% | Used for model training |
| Validation | 0.5% | Used for validation during training |
| Test | 0.5% | Used for final model evaluation |

This split is applied to each individual JSONL file rather than to the entire dataset as a whole, ensuring that each file contributes proportionally to all three splits.

Sources: [proof_pile_2/arXiv_redpajama/download.sh:30-34]()

## Integration with Proof-Pile-2

The ArXiv component is one of three main data sources in the Proof-Pile-2 dataset:

```mermaid
graph TD
    A["Proof-Pile-2 Dataset"] --> B["AlgebraicStack"]
    A --> C["ArXiv Data"]
    A --> D["OpenWebMath"]
    
    B --> B1["Source Code\n(Lean, Isabelle, etc.)"]
    B --> B2["Proof Steps\n(Lean, Isabelle)"]
    
    C --> C1["download.sh"]
    C1 --> C2["urls.txt"]
    C2 --> C3["RedPajama ArXiv Files"]
    C3 --> C4["data_jsonl/ Directory"]
    
    A --> E["Model Training"]
    E --> F["Llemma Models"]
```

| Component | Content Type | Processing Level | Repository Location |
|-----------|--------------|------------------|---------------------|
| AlgebraicStack | Formal mathematics code, proof steps | Extensive filtering | `proof_pile_2/algebraic_stack/` |
| ArXiv | Scientific papers | Minimal (split only) | `proof_pile_2/arXiv_redpajama/` |
| OpenWebMath | Web mathematical content | None | Not specified in codebase |

Sources: [proof_pile_2/README.md:1-7]()

## Value in Model Training

The ArXiv component provides several specific types of mathematical content that are valuable for training the Llemma models:

1. Mathematical equations, theorems, and formulas in LaTeX format
2. Formal proofs and mathematical reasoning
3. Academic writing style with precise mathematical language
4. Domain-specific notation and terminology across various fields of mathematics
5. Complex mathematical concepts presented in natural language explanations

This complements the more structured formal mathematics in AlgebraicStack and provides the models with exposure to how mathematics is communicated in scientific literature.

Sources: [proof_pile_2/README.md:4-5]()

## Reproduction

To reproduce the ArXiv component of the Proof-Pile-2 dataset, simply run the download script from the repository:

```bash
cd proof_pile_2/arXiv_redpajama/
./download.sh
```

This will download all the necessary files and create the appropriate train/validation/test splits in the `data_jsonl/` directory.

Sources: [proof_pile_2/arXiv_redpajama/README.md:3-6]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proof_pile_2/algebraic_stack/analysis/analysis.ipynb](proof_pile_2/algebraic_stack/analysis/analysis.ipynb)
- [proof_pile_2/algebraic_stack/process_github.py](proof_pile_2/algebraic_stack/process_github.py)
- [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py](proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py)
- [proof_pile_2/algebraic_stack/process_stack.py](proof_pile_2/algebraic_stack/process_stack.py)
- [proof_pile_2/arXiv_redpajama/download.sh](proof_pile_2/arXiv_redpajama/download.sh)
- [proof_pile_2/arXiv_redpajama/urls.txt](proof_pile_2/arXiv_redpajama/urls.txt)

</details>



## Overview and Purpose

The Data Processing Pipeline is the foundation of the Proof-Pile-2 dataset, a specialized corpus designed for training mathematical language models like Llemma. This pipeline transforms raw data from diverse mathematical sources into a standardized format suitable for large language model training.

This page documents the key components, processes, and technical implementation details of the data processing pipeline. For information about the specific components of the Proof-Pile-2 dataset, see [AlgebraicStack](#3.1) and [ArXiv Data](#3.2).

```mermaid
flowchart TD
    A["Data Sources"] --> B["Processing Scripts"]
    B --> C["Proof-Pile-2 Dataset"]
    C --> D["Processed Output Format"]
    
    A --> A1["The Stack Dataset"]
    A --> A2["GitHub Repositories"]
    A --> A3["ArXiv Papers"]
    A --> A4["Theorem Provers"]
    
    A1 --> A1a["Mathematical Programming Languages"]
    A2 --> A2a["Formal Mathematics Repositories"]
    A3 --> A3a["RedPajama arXiv Subset"]
    A4 --> A4a["Isabelle Proofs"]
    A4 --> A4b["Lean Proofs"]
    
    B --> B1["process_stack.py"]
    B --> B2["process_github.py"]
    B --> B3["download.sh (arXiv)"]
    B --> B4["process_isabelle_proofsteps.py"]
    B --> B5["process_lean_proofsteps.py"]
    
    D --> D1["Train Split (99%)"]
    D --> D2["Validation Split (0.5%)"]
    D --> D3["Test Split (0.5%)"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [proof_pile_2/algebraic_stack/process_stack.py](), [proof_pile_2/algebraic_stack/process_github.py](), [proof_pile_2/arXiv_redpajama/download.sh](), [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py]()

## Pipeline Components

The data processing pipeline consists of four main components, each handling different data sources:

1. **The Stack Processing** - Filters and processes code from multiple languages from The Stack dataset
2. **GitHub Repository Processing** - Downloads and processes formal mathematics code from GitHub 
3. **ArXiv Processing** - Downloads and processes mathematical papers from ArXiv
4. **Proof Step Processing** - Extracts and processes formal mathematics proof steps

### Common Data Processing Patterns

All components of the pipeline follow these common processing patterns:

1. **Data acquisition** - Obtaining data from source (download, API, etc.)
2. **Filtering** - Removing irrelevant or low-quality content
3. **Transformation** - Converting to standardized format and decontamination
4. **Train/validation/test splitting** - Creating dataset splits (typically 99%, 0.5%, 0.5%)
5. **Output generation** - Saving to JSONL files with standardized structure

The output format consistently uses JSONL (JSON Lines) with each example containing:
- `text` - The actual content
- `meta` - Metadata about the source, processing details, etc.

## The Stack Processing

The Stack processing component handles mathematical programming language code from The Stack dataset.

```mermaid
flowchart TD
    A["The Stack Dataset"] --> B["process_stack.py"]
    B --> C["Language-Specific Filtering"]
    C --> D["Quality Filters"]
    D --> E["Processed Output"]
    
    C --> C1["Python with Math Libraries"]
    C --> C2["Julia with Math Functions"]
    C --> C3["R Statistical Code"]
    C --> C4["Formal Mathematics (Lean, Isabelle)"]
    C --> C5["TeX Documents"]
    C --> C6["Jupyter Notebooks"]
    
    D --> D1["Numerical Density Filter"]
    D --> D2["Text Size Filter"]
    D --> D3["Keyword-Based Filtering"]
    D --> D4["Language Detection"]
    
    E --> E1["Train/Val/Test Splits"]
    E --> E2["JSONL Output Files"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [proof_pile_2/algebraic_stack/process_stack.py:480-656]()

### Supported Languages

The Stack processing supports multiple programming languages with mathematical relevance:

| Language | Filter Type | Selection Criteria |
|----------|-------------|-------------------|
| Python | Whitelist | Includes files using mathematical libraries (numpy, scipy, sympy) |
| R | Standard + Custom | Excludes resource files, XML, notebooks |
| Julia | Standard + Custom | Includes files with mathematical functions/libraries |
| Lean | Standard | Includes files with theorem-proving keywords |
| Isabelle | Standard | Includes files with theorem-proving keywords |
| TeX | Custom | Includes structured documents with LaTeX sections/chapters |
| Jupyter Notebooks | Custom | Includes notebooks with mathematical content, removes outputs |

Sources: [proof_pile_2/algebraic_stack/process_stack.py:63-85](), [proof_pile_2/algebraic_stack/process_stack.py:112-391]()

### Quality Filtering

The Stack processor applies several quality filters to ensure valuable mathematical content:

1. **Numerical Density Filter**: Removes files with excessive numerical content (>50% numeric characters)
2. **Size Filter**: Removes files exceeding maximum size (default: 1MB)
3. **Language-specific Filters**: Custom rules for each supported language
4. **Special Case Handling**: Jupyter notebook output cleaning, language detection for TeX

The core filtering function is `standard_filter()`, which all language-specific filters use as a base:

```python
def standard_filter(example, max_numerical_density=MAX_NUMERICAL_DENSITY, text_max_size=TEXT_MAX_SIZE):
    if len(example["content"].encode("utf-8")) > text_max_size:
        return False
    elif numerical_density(example) > max_numerical_density: 
        return False
    else: 
        return True
```

Sources: [proof_pile_2/algebraic_stack/process_stack.py:89-110](), [proof_pile_2/algebraic_stack/process_stack.py:96-111]()

### Dataset Splitting and Tokenization

After filtering, the processor:

1. Calculates token counts using the cl100k_base tokenizer (tiktoken)
2. Splits data into train (99%), validation (0.5%), and test (0.5%) 
3. Outputs to JSONL files in the `data_jsonl` directory

Sources: [proof_pile_2/algebraic_stack/process_stack.py:455-562](), [proof_pile_2/algebraic_stack/process_stack.py:577-636]()

## GitHub Repository Processing

The GitHub processor downloads and processes repositories with formal mathematics content, focusing on theorem proving languages.

```mermaid
flowchart TD
    A["GitHub API"] --> B["Repository Download"]
    B --> C["Language-Specific Processing"]
    C --> D["Filtering & Transformation"]
    D --> E["Deduplication"]
    E --> F["Train/Val/Test Splits"]
    
    B --> B1["Download TOP Repositories<br>by Stars"]
    B --> B2["Download Chronologically<br>by Week"]
    
    C --> C1["Lean (.lean files)"]
    C --> C2["Isabelle (.thy files)"]
    C --> C3["Coq (.v files)"]
    C --> C4["MATLAB (.m files)"]
    
    D --> D1["Standard Filters<br>(size, numerical density)"]
    D --> D2["Keyword-Based Filtering"]
    D --> D3["Decontamination<br>(test set removal)"]
    
    F --> F1["JSONL Output Files"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [proof_pile_2/algebraic_stack/process_github.py:123-196](), [proof_pile_2/algebraic_stack/process_github.py:592-729]()

### Repository Selection and Download

The GitHub processor has two methods for selecting repositories:

1. **By Stars**: Downloads top repositories by star count for the given language
2. **By Time Period**: Downloads repositories chronologically in weekly batches

The processor uses the GitHub API to obtain repository metadata and then downloads them using tarball URLs, supporting rate limiting with exponential backoff.

Sources: [proof_pile_2/algebraic_stack/process_github.py:123-196](), [proof_pile_2/algebraic_stack/process_github.py:31-120]()

### Language-Specific Processing

Each supported language has custom filters and transformations:

| Language | File Extension | Key Filters |
|----------|---------------|-------------|
| Lean | .lean | Filters for theorem proving keywords, excludes dependency files |
| Isabelle | .thy | Filters for theorem proving keywords, excludes certain repositories |
| Coq | .v | Distinguishes from Verilog using keyword detection |
| MATLAB | .m | Filters out non-MATLAB files (Objective-C, C) |

Sources: [proof_pile_2/algebraic_stack/process_github.py:382-532]()

### Decontamination

A critical part of the GitHub processing is decontamination, which prevents data leakage between train and test sets:

1. For Lean: Removes theorems that match names in the LeanDojo benchmark test sets
2. For Isabelle: Removes theorems that match names in the PISA test set

This ensures that models aren't evaluated on examples they've seen during training.

Sources: [proof_pile_2/algebraic_stack/process_github.py:449-505](), [proof_pile_2/algebraic_stack/process_github.py:552-589]()

### Deduplication

The GitHub processor performs chunk-based deduplication to remove duplicate content:

1. Divides files into chunks of a fixed size (default: 2048 characters)
2. Computes SHA-256 hashes of chunks
3. If a chunk hash appears in multiple files, only the first occurrence is kept

Sources: [proof_pile_2/algebraic_stack/process_github.py:301-325]()

## ArXiv Processing

The ArXiv processor downloads and processes mathematical papers from the RedPajama arXiv subset.

```mermaid
flowchart TD
    A["RedPajama arXiv URLs"] --> B["download.sh"]
    B --> C["Download JSONL Files"]
    C --> D["Split Processing"]
    D --> E["Output JSONL Files"]
    
    A --> A1["~100 arXiv JSONL Files<br>from RedPajama Dataset"]
    
    C --> C1["Temporary Download"]
    
    D --> D1["Train Split (99%)"]
    D --> D2["Validation Split (0.5%)"]
    D --> D3["Test Split (0.5%)"]
    
    E --> E1["data_jsonl/train/"]
    E --> E2["data_jsonl/validation/"]
    E --> E3["data_jsonl/test/"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [proof_pile_2/arXiv_redpajama/download.sh:1-46](), [proof_pile_2/arXiv_redpajama/urls.txt:1-101]()

### ArXiv Data Processing Workflow

The ArXiv processor has a simpler workflow:

1. Reads a list of URLs from `urls.txt` pointing to RedPajama arXiv JSONL files
2. Downloads each file with progress tracking
3. Splits the data into train (99%), validation (0.5%), and test (0.5%)
4. Outputs to the standard JSONL directory structure

Unlike other processors, it doesn't apply additional filtering as the RedPajama dataset is already preprocessed.

Sources: [proof_pile_2/arXiv_redpajama/download.sh:17-45]()

## Proof Step Processing

The Proof Step processor extracts formal mathematics proof steps from theorem provers like Isabelle.

```mermaid
flowchart TD
    A["Isabelle Proof Data"] --> B["process_isabelle_proofsteps.py"]
    B --> C["Extract Statements & Proof Steps"]
    C --> D["Formatting & Structuring"]
    D --> E["Decontamination"]
    E --> F["JSONL Output"]
    
    A --> A1["AFP Folder"]
    A --> A2["STD Folder"]
    A --> A3["Test Set Folder"]
    
    C --> C1["Split Proofs"]
    C --> C2["Extract Statements"]
    
    D --> D1["[STATEMENT]<br>lemma/theorem"]
    D --> D2["[PROOF STATE]<br>current state"]
    D --> D3["[PROOF STEP]<br>tactic/command"]
    
    E --> E1["Filter Statements<br>in Test Set"]
    
    F --> F1["proof_step.jsonl"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py:1-111]()

### Proof Step Extraction

The proof step processor:

1. Processes JSON files containing Isabelle proof outputs
2. Extracts theorem statements and corresponding proof steps
3. Creates a structured representation with labeled sections:
   - `[STATEMENT]` - The theorem/lemma statement
   - `[PROOF STATE]` - The current state of the proof
   - `[PROOF STEP]` - The tactic or command applied

Sources: [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py:8-37](), [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py:61-91]()

### Decontamination

To prevent data leakage, the processor:

1. Extracts theorem statements from the test set
2. Filters out any proofs that contain the test set theorem statements
3. Ensures that test set theorems don't appear in the training data

Sources: [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py:47-59](), [proof_pile_2/algebraic_stack/process_isabelle_proofsteps.py:86-89]()

## Output Format and Directory Structure

The data processing pipeline produces a standardized output format and directory structure:

```
data_jsonl/
├── train/
│   ├── language1_0000.jsonl
│   ├── language1_0001.jsonl
│   ├── language2_0000.jsonl
│   └── ...
├── validation/
│   ├── language1-validation.jsonl
│   ├── language2-validation.jsonl
│   └── ...
└── test/
    ├── language1-test.jsonl
    ├── language2-test.jsonl
    └── ...

meta_json/
├── stack-stats.json
├── github-stats.json
├── language1_index
└── ...
```

Each JSONL file contains records with this structure:

```json
{
  "text": "The content of the document",
  "meta": {
    "repo": "repository name",
    "path": "file path",
    "tokens": 1234,
    "other metadata...": "..."
  }
}
```

Sources: [proof_pile_2/algebraic_stack/process_stack.py:577-642](), [proof_pile_2/algebraic_stack/process_github.py:268-285]()

## Conclusion

The Data Processing Pipeline is a critical component of the math-lm project, responsible for creating the high-quality mathematical dataset used to train the Llemma models. By combining diverse sources of mathematical content and applying rigorous filtering and processing, it produces a dataset specifically designed for mathematical language modeling.

The pipeline's modular design allows for processing different data sources independently, while maintaining a consistent output format. This design supports both maintenance and future extensions to incorporate additional mathematical data sources.

---

# Page: Repository Components

# Repository Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides an overview of the key components and submodules that make up the math-lm repository. It explains the purpose of each component, how they relate to each other, and their role in the overall Llemma system architecture. For information about the overall system architecture, see [System Architecture](#1.1).

## Repository Structure Overview

The math-lm repository consists of several key components, each handling a specific aspect of the Llemma system. These components are organized as directories in the main repository, with many implemented as Git submodules to leverage existing codebases and maintain modularity.

The main components can be categorized as follows:

1. **Data Processing**: Scripts for creating and preprocessing the Proof-Pile-2 dataset
2. **Model Training**: Framework for training the Llemma models
3. **Evaluation**: Tools for assessing model performance
4. **Fine-tuning**: Methods for specializing models on specific mathematical tasks
5. **Theorem Proving**: Components for formal mathematics applications
6. **Analysis**: Tools for examining data contamination and model memorization

### Component Organization

The following diagram illustrates the major components and their organization within the repository:

```mermaid
graph TD
    MathLM["math-lm Repository"] --> ProofPile2["proof_pile_2"]
    MathLM --> NeoX["gpt-neox"]
    MathLM --> EvalHarness["lm-evaluation-harness"]
    MathLM --> Finetunes["finetunes/MetaMath"]
    MathLM --> Formal2Formal["llemma_formal2formal"]
    MathLM --> Overlap["overlap"]
    
    ProofPile2 --> AlgebraicStack["algebraic_stack"]
    ProofPile2 --> ArXiv["arXiv_redpajama"]
    
    class MathLM,ProofPile2,NeoX,EvalHarness,Finetunes,Formal2Formal,Overlap,AlgebraicStack,ArXiv node;
```

Sources: [README.md:21-30](), [.gitmodules:1-15]()

## Component Details

### Data Processing (`proof_pile_2`)

The `proof_pile_2` directory contains scripts for downloading and preprocessing the mathematical data that comprises the Proof-Pile-2 dataset, which is used to train the Llemma models.

**Key functionality:**
- Scripts for downloading data from various sources
- Preprocessing pipelines for different data types
- Data formatting and splitting logic

**Data Processing Workflow:**

```mermaid
graph LR
    DataSources["Data Sources"] --> PreprocessingScripts["proof_pile_2 Scripts"]
    
    DataSources --> GitHub["GitHub Math Repositories"]
    DataSources --> Stack["The Stack Dataset"]
    DataSources --> ArXiv["ArXiv Papers"]
    DataSources --> FormalProofs["Lean & Isabelle Proofs"]
    
    PreprocessingScripts --> Preprocessing["Preprocessing"]
    Preprocessing --> Formatting["Tokenization & Formatting"]
    Formatting --> Splitting["Train/Val/Test Splitting"]
    Splitting --> ProofPile2["Proof-Pile-2 Dataset"]
    
    class DataSources,PreprocessingScripts,GitHub,Stack,ArXiv,FormalProofs,Preprocessing,Formatting,Splitting,ProofPile2 node;
```

Sources: [README.md:23]()

### Model Training (`gpt-neox`)

The `gpt-neox` submodule contains a modified version of the EleutherAI/gpt-neox framework, which is used for training the Llemma models. This component is responsible for the model architecture definition, training configuration, and execution.

**Key functionality:**
- Implementation of the Llemma model architecture
- Parallel training infrastructure
- Configuration files for 7B and 34B model variants

**Model Training Architecture:**

```mermaid
graph TD
    GPTNeoX["gpt-neox Submodule"] --> ModelArch["Model Architecture Definition"]
    GPTNeoX --> TrainingConfig["Training Configuration"]
    GPTNeoX --> TrainingInfra["Training Infrastructure"]
    
    ModelArch --> TransformerArch["Transformer Architecture"]
    ModelArch --> ParamConfig["Parameter Configuration"]
    
    TrainingConfig --> OptSettings["Optimization Settings"]
    TrainingConfig --> DataConfig["Data Pipeline Configuration"]
    
    TrainingInfra --> DistTraining["Distributed Training"]
    TrainingInfra --> Checkpointing["Checkpointing Logic"]
    
    ModelArch --> LlemmaModels["Llemma Models"]
    TrainingConfig --> LlemmaModels
    TrainingInfra --> LlemmaModels
    
    LlemmaModels --> Llemma7B["Llemma 7B"]
    LlemmaModels --> Llemma34B["Llemma 34B"]
    
    class GPTNeoX,ModelArch,TrainingConfig,TrainingInfra,TransformerArch,ParamConfig,OptSettings,DataConfig,DistTraining,Checkpointing,LlemmaModels,Llemma7B,Llemma34B node;
```

Sources: [README.md:24](), [.gitmodules:1-3]()

### Evaluation (`lm-evaluation-harness`)

The `lm-evaluation-harness` submodule contains code for evaluating the Llemma models on various mathematical tasks. This component is a fork of the EleutherAI LM Evaluation Harness, modified to include mathematical benchmarks relevant to Llemma.

**Key functionality:**
- Implementation of mathematical benchmarks
- Evaluation pipelines for Llemma models
- Result aggregation and analysis tools

**Evaluation Pipeline:**

```mermaid
graph TD
    EvalHarness["lm-evaluation-harness Submodule"] --> MathBenchmarks["Mathematical Benchmarks"]
    EvalHarness --> EvalPipeline["Evaluation Pipeline"]
    EvalHarness --> ResultAnalysis["Result Analysis"]
    
    MathBenchmarks --> MathTasks["Mathematical Tasks"]
    MathBenchmarks --> FormalTasks["Formal Reasoning Tasks"]
    
    EvalPipeline --> ModelLoading["Model Loading"]
    EvalPipeline --> TaskExecution["Task Execution"]
    EvalPipeline --> MetricCalc["Metric Calculation"]
    
    ResultAnalysis --> PerfAggregation["Performance Aggregation"]
    ResultAnalysis --> Comparison["Comparison with Baselines"]
    
    EvalPipeline --> EvalResults["Evaluation Results"]
    ResultAnalysis --> EvalResults
    
    class EvalHarness,MathBenchmarks,EvalPipeline,ResultAnalysis,MathTasks,FormalTasks,ModelLoading,TaskExecution,MetricCalc,PerfAggregation,Comparison,EvalResults node;
```

Sources: [README.md:25](), [.gitmodules:13-15]()

### Fine-tuning (`finetunes/MetaMath`)

The `finetunes` submodule contains scripts for fine-tuning the Llemma models on specific mathematical tasks, particularly using the MetaMath approach. This component enables adaptation of pre-trained Llemma models to specialized mathematical domains.

**Key functionality:**
- Implementation of the MetaMath fine-tuning methodology
- Training scripts for specialized mathematical tasks
- Configuration for efficient fine-tuning

**Fine-tuning Process:**

```mermaid
graph TD
    Finetunes["finetunes/MetaMath Submodule"] --> FineTuningMethod["Fine-tuning Methodology"]
    Finetunes --> SpecializedData["Specialized Datasets"]
    Finetunes --> TrainingScripts["Training Scripts"]
    
    FineTuningMethod --> MetaMathApproach["MetaMath Approach"]
    
    SpecializedData --> TaskSpecificData["Task-specific Data"]
    
    TrainingScripts --> FinetuningConfig["Fine-tuning Configuration"]
    TrainingScripts --> OptimizationSettings["Optimization Settings"]
    
    FineTuningMethod --> FineTunedModels["Fine-tuned Models"]
    SpecializedData --> FineTunedModels
    TrainingScripts --> FineTunedModels
    
    class Finetunes,FineTuningMethod,SpecializedData,TrainingScripts,MetaMathApproach,TaskSpecificData,FinetuningConfig,OptimizationSettings,FineTunedModels node;
```

Sources: [README.md:28](), [.gitmodules:4-6]()

### Theorem Proving (`llemma_formal2formal`)

The `llemma_formal2formal` submodule contains scripts for formal2formal theorem proving experiments. This component focuses on applying the Llemma models to formal mathematics tasks, such as proof generation and verification.

**Key functionality:**
- Implementation of formal mathematics tasks
- Integration with formal proof systems
- Evaluation methodologies for formal reasoning

**Theorem Proving Framework:**

```mermaid
graph TD
    Formal2Formal["llemma_formal2formal Submodule"] --> FormalMathTasks["Formal Mathematics Tasks"]
    Formal2Formal --> ProofGeneration["Proof Generation"]
    Formal2Formal --> ProofVerification["Proof Verification"]
    
    FormalMathTasks --> TaskDefinitions["Task Definitions"]
    
    ProofGeneration --> GenPipeline["Generation Pipeline"]
    
    ProofVerification --> VerificationMetrics["Verification Metrics"]
    
    FormalMathTasks --> FormalMathResults["Formal Mathematics Results"]
    ProofGeneration --> FormalMathResults
    ProofVerification --> FormalMathResults
    
    class Formal2Formal,FormalMathTasks,ProofGeneration,ProofVerification,TaskDefinitions,GenPipeline,VerificationMetrics,FormalMathResults node;
```

Sources: [README.md:26](), [.gitmodules:7-9]()

### Analysis (`overlap`)

The `overlap` submodule contains code for analyzing data contamination and model memorization. This component ensures the integrity of the Llemma models by verifying that they have not simply memorized training data.

**Key functionality:**
- Implementation of overlap detection methodologies
- Memorization analysis tools
- Contamination assessment pipelines

**Overlap Analysis Framework:**

```mermaid
graph TD
    OverlapModule["overlap Submodule"] --> ContaminationDetection["Data Contamination Detection"]
    OverlapModule --> MemorizationAnalysis["Model Memorization Analysis"]
    OverlapModule --> ResultInterpretation["Result Interpretation"]
    
    ContaminationDetection --> OverlapMethods["Overlap Detection Methods"]
    
    MemorizationAnalysis --> MemorizationMetrics["Memorization Metrics"]
    
    ResultInterpretation --> ContaminationAssessment["Contamination Assessment"]
    
    ContaminationDetection --> AnalysisResults["Overlap Analysis Results"]
    MemorizationAnalysis --> AnalysisResults
    ResultInterpretation --> AnalysisResults
    
    class OverlapModule,ContaminationDetection,MemorizationAnalysis,ResultInterpretation,OverlapMethods,MemorizationMetrics,ContaminationAssessment,AnalysisResults node;
```

Sources: [README.md:27](), [.gitmodules:10-12]()

## Component Integration

The repository components work together in a cohesive workflow to train, evaluate, and apply the Llemma models. The following table summarizes the interactions between components:

| Component | Input | Output | Interacts With |
|-----------|-------|--------|---------------|
| proof_pile_2 | Raw data from various sources | Proof-Pile-2 dataset | gpt-neox (for training) |
| gpt-neox | Proof-Pile-2 dataset | Llemma 7B and 34B models | All other components (as they use the models) |
| lm-evaluation-harness | Llemma models, benchmarks | Evaluation results | finetunes (for comparative evaluation) |
| finetunes/MetaMath | Llemma models, task-specific data | Fine-tuned models | lm-evaluation-harness (for evaluation) |
| llemma_formal2formal | Llemma models, formal math tasks | Formal reasoning results | lm-evaluation-harness (for evaluation) |
| overlap | Llemma models, training data | Contamination analysis | proof_pile_2 (analyzes training data) |

Sources: [README.md:21-30]()

## Data Flow Between Components

The following diagram illustrates the data flow and interdependencies between the repository components:

```mermaid
graph TD
    ProofPile["proof_pile_2"] --> Dataset["Proof-Pile-2 Dataset"]
    Dataset --> NeoX["gpt-neox"]
    NeoX --> Models["Llemma Models"]
    
    Models --> EvalHarness["lm-evaluation-harness"]
    Models --> Finetunes["finetunes/MetaMath"]
    Models --> Formal2Formal["llemma_formal2formal"]
    Models --> Overlap["overlap"]
    
    Finetunes --> FineTunedModels["Fine-tuned Models"]
    FineTunedModels --> EvalHarness
    
    ProofPile -.-> Overlap
    Overlap -.-> Dataset
    
    EvalHarness --> EvalResults["Evaluation Results"]
    Finetunes --> FinetuningResults["Fine-tuning Results"]
    Formal2Formal --> TheoremResults["Theorem Proving Results"]
    Overlap --> ContaminationResults["Contamination Analysis"]
    
    class ProofPile,Dataset,NeoX,Models,EvalHarness,Finetunes,Formal2Formal,Overlap,FineTunedModels,EvalResults,FinetuningResults,TheoremResults,ContaminationResults node;
```

Sources: [README.md:21-30](), [.gitmodules:1-15]()

## Working with Submodules

Most of the repository components are implemented as Git submodules, which requires specific considerations when working with the repository:

1. When cloning the repository, use the `--recurse-submodules` flag:
   ```
   git clone --recurse-submodules https://github.com/EleutherAI/math-lm.git
   ```

2. Alternatively, initialize submodules after cloning:
   ```
   git submodule update --init --recursive
   ```

3. After pulling new changes, update submodules:
   ```
   git submodule update
   ```

This ensures that all components are properly initialized and synchronized.

Sources: [README.md:30]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Introduction

This page documents the model evaluation framework used in the math-lm repository to assess the capabilities of Llemma language models on mathematical tasks. The evaluation system is implemented through the `lm-evaluation-harness` submodule, which is a specialized fork of the original Eleuther AI evaluation harness customized for mathematical benchmarks.

For information about fine-tuning these models, see [Fine-tuning](#4.2). For formal mathematics evaluation specifically, see [Formal Mathematics](#4.3).

Sources: [README.md:19-20](), [README.md:25]()

## Evaluation Framework Architecture

The evaluation framework is structured as a Git submodule pointing to a specialized fork maintained by Sean Welleck. This allows the math-lm project to leverage existing evaluation infrastructure while adding custom tasks and metrics specific to mathematical reasoning.

### Evaluation System Structure

```mermaid
graph TD
    LLEMMAModels["Llemma Models"] --> EvalHarness["lm-evaluation-harness"]
    
    EvalHarness --> TaskDefs["Task Definitions"]
    EvalHarness --> DataLoad["Data Loaders"]
    EvalHarness --> MetricCalc["Metric Calculators"]
    
    TaskDefs --> MathTasks["Mathematical Tasks"]
    TaskDefs --> NLPTasks["General NLP Tasks"]
    
    MathTasks --> FormalMath["Formal Mathematics"]
    MathTasks --> MathReason["Mathematical Reasoning"]
    MathTasks --> SymbComp["Symbolic Computation"]
    
    DataLoad --> BenchData["Benchmark Datasets"]
    
    BenchData --> MATHDataset["MATH Dataset"]
    BenchData --> GSM8K["GSM8K"]
    BenchData --> MMLUMath["MMLU-Mathematics"] 
    BenchData --> TheoremQA["TheoremQA"]
    
    MetricCalc --> PerfMetrics["Performance Metrics"]
    
    PerfMetrics --> Accuracy["Accuracy"]
    PerfMetrics --> PassK["Pass@k"]
    PerfMetrics --> ProbMetrics["Problem-specific Metrics"]
    
    EvalHarness --> EvalResults["Evaluation Results"]
    
    EvalResults --> Analysis["Analysis & Visualization"]
    EvalResults --> ModelComp["Model Comparison"]
```

Sources: [.gitmodules:13-15](), [README.md:19-20]()

### Evaluation Process Flow

The evaluation process follows these general steps:

```mermaid
graph LR
    ModelLoad["Load Llemma Model"] --> TaskSelect["Select Evaluation Tasks"]
    TaskSelect --> RunBenchmarks["Run on Benchmark Datasets"]
    RunBenchmarks --> CalcMetrics["Calculate Performance Metrics"] 
    CalcMetrics --> GenReports["Generate Reports"]
```

Sources: [README.md:19-20](), [README.md:25]()

## Mathematical Evaluation Tasks

The `lm-evaluation-harness` includes a variety of mathematical tasks to evaluate different aspects of mathematical reasoning and knowledge. These tasks are organized into several categories to assess different mathematical capabilities of the Llemma models.

### Task Taxonomy

| Category | Tasks | Description |
|----------|-------|-------------|
| Formal Mathematics | Lean, Isabelle, Coq | Tests ability to work with formal theorem provers |
| Mathematical Reasoning | MATH, GSM8K | Assesses problem-solving and multi-step reasoning |
| Symbolic Computation | Algebra, Calculus | Evaluates computation and symbolic manipulation |
| Mathematical Knowledge | MMLU-Math, TheoremQA | Tests factual knowledge and theorem understanding |

### Task Implementation Structure

```mermaid
graph TD
    MathEvalTasks["Mathematical Evaluation Tasks"] --> DataLoading["Data Loading"]
    MathEvalTasks --> PromptFormat["Prompt Formatting"]
    MathEvalTasks --> RespGen["Response Generation"]
    MathEvalTasks --> OutputEval["Output Evaluation"]
    
    DataLoading --> DatasetParsers["Dataset Parsers"]
    DataLoading --> DataPreproc["Data Preprocessing"]
    
    PromptFormat --> FewShot["Few-shot Examples"]
    PromptFormat --> TaskInstr["Task Instructions"]
    
    RespGen --> ModelInterface["Model Interface"]
    RespGen --> GenParams["Generation Parameters"]
    
    OutputEval --> AnswerExtract["Answer Extraction"]
    OutputEval --> CorrectCheck["Correctness Checking"]
    OutputEval --> MetricCalc["Metric Calculation"]
    
    TaskConfig["Task Configuration"] --> MathEvalTasks
    
    TaskConfig --> TaskRegistry["Task Registry"]
    TaskConfig --> ModelSettings["Model-specific Settings"]
    TaskConfig --> EvalParams["Evaluation Parameters"]
```

Sources: [README.md:19-20](), [README.md:25]()

## Running Evaluations

To evaluate Llemma models using the evaluation harness, users need to set up the environment correctly and execute the appropriate commands.

### Setup Process

```mermaid
graph LR
    Setup["Setup"] --> CloneRepo["Clone Repository"]
    Setup --> InstallDeps["Install Dependencies"]
    Setup --> DownloadModels["Download Models"]
    
    CloneRepo --> GitClone["git clone --recurse-submodules"]
    
    InstallDeps --> PyReqs["Python Requirements"]
    InstallDeps --> TaskDeps["Task-specific Dependencies"]
    
    DownloadModels --> Llemma7b["Llemma 7b"]
    DownloadModels --> Llemma34b["Llemma 34b"]
    
    Config["Configuration"] --> SelectTasks["Select Tasks"]
    Config --> SetParams["Set Parameters"]
    Config --> ChooseModel["Choose Model"]
    
    Execution["Execution"] --> RunScript["Run Evaluation Script"]
    Execution --> Monitor["Monitor Progress"]
    Execution --> CollectResults["Collect Results"]
    
    Setup --> Config
    Config --> Execution
```

### Repository Setup

To properly set up the repository with the evaluation harness:

1. Clone the repository with submodules:
   ```
   git clone --recurse-submodules https://github.com/EleutherAI/math-lm.git
   ```
   
2. If you already cloned without submodules:
   ```
   git submodule update --init --recursive
   ```

3. After pulling updates:
   ```
   git submodule update
   ```

Sources: [README.md:30]()

## Results Analysis

The evaluation results are critical for understanding model performance and guiding further development. The framework generates comprehensive reports that include task-specific metrics, comparisons with other models, and detailed analysis of model responses.

### Results Processing Flow

```mermaid
graph TD
    EvalResults["Evaluation Results"] --> PerfMetrics["Performance Metrics"]
    EvalResults --> RespAnalysis["Response Analysis"]
    EvalResults --> ErrorAnalysis["Error Analysis"]
    
    PerfMetrics --> OverallAcc["Overall Accuracy"]
    PerfMetrics --> TaskMetrics["Task-specific Metrics"]
    PerfMetrics --> CompAnalysis["Comparative Analysis"]
    
    RespAnalysis --> RespPatterns["Response Patterns"]
    RespAnalysis --> SolStrat["Solution Strategies"]
    RespAnalysis --> ReasonQual["Reasoning Quality"]
    
    ErrorAnalysis --> ErrorTypes["Error Types"]
    ErrorAnalysis --> FailModes["Failure Modes"]
    ErrorAnalysis --> ImprovOpp["Improvement Opportunities"]
    
    VisReport["Visualization & Reporting"] --> PerfCharts["Performance Charts"]
    VisReport --> DetailReports["Detailed Reports"]
    VisReport --> ModelCards["Model Cards"]
```

For mathematical tasks, specific metrics include:
- Percentage of correctly solved problems
- Accuracy of intermediate steps
- Ability to generate valid proofs
- Performance on different difficulty levels

Sources: [README.md:19-20](), [README.md:25]()

## Integration with Training

The evaluation framework is closely integrated with the training process, allowing for regular assessment during training to track progress and guide model development.

### Training-Evaluation Feedback Loop

```mermaid
graph LR
    TrainProcess["Training Process"] --> Checkpoints["Model Checkpoints"]
    
    Checkpoints --> EvalFramework["Evaluation Framework"]
    
    EvalFramework --> PerfMetrics["Performance Metrics"]
    
    PerfMetrics --> Analysis["Performance Analysis"]
    
    Analysis --> Feedback["Development Feedback"]
    
    Feedback --> TrainAdjust["Training Adjustments"]
    
    TrainAdjust --> TrainProcess
```

This integration creates a feedback loop that guides model development and helps optimize performance on mathematical tasks, ensuring the Llemma models continue to improve in their mathematical capabilities.

Sources: [README.md:19-20](), [README.md:25]()

## Available Models for Evaluation

The math-lm repository provides two main model variants that can be evaluated using the evaluation harness:

| Model | HuggingFace Hub Link |
|-------|----------------------|
| Llemma 7b | [`EleutherAI/llemma_7b`](https://huggingface.co/EleutherAI/llemma_7b) |
| Llemma 34b | [`EleutherAI/llemma_34b`](https://huggingface.co/EleutherAI/llemma_34b) |

Sources: [README.md:11-14]()

The evaluation harness allows for standardized comparison between these models, as well as benchmarking against other language models on mathematical tasks.

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the fine-tuning capabilities in the math-lm repository, specifically focusing on the finetunes/MetaMath submodule. It explains how the Llemma base models can be specialized for specific mathematical tasks through fine-tuning procedures. For information about model evaluation, see [Model Evaluation](#4.1), and for details about working with formal mathematics, see [Formal Mathematics](#4.3).

Sources: [README.md:18-19](), [.gitmodules:4-6]()

## MetaMath Framework Overview

The fine-tuning functionality in the math-lm repository is implemented via a submodule that points to the MetaMath framework. This framework provides specialized scripts and utilities for fine-tuning language models on mathematical content.

```mermaid
graph TD
    subgraph "Fine-tuning System Architecture"
        A["Llemma Base Models"]
        B["finetunes/MetaMath"]
        C["Specialized Math Models"]
        
        A --> |"Input to fine-tuning"| B
        B --> |"Output of fine-tuning"| C
        
        subgraph "MetaMath Framework"
            B1["Training Scripts"]
            B2["Data Processing"]
            B3["Evaluation Tools"]
        end
        
        B --> B1
        B --> B2
        B --> B3
    end
```

The MetaMath framework is included as a Git submodule in the math-lm repository. It provides the infrastructure needed to take the pre-trained Llemma models (7b and 34b variants) and fine-tune them on specific mathematical datasets or tasks.

Sources: [.gitmodules:4-6](), [README.md:11-14]()

## Integration with Math-LM Repository

The finetunes/MetaMath submodule is integrated into the broader math-lm repository architecture as one of several specialized components. This integration enables a workflow where base models trained on the Proof-Pile-2 dataset can be further specialized through targeted fine-tuning.

```mermaid
graph TD
    subgraph "math-lm Repository"
        A["Llemma Models"]
        B["proof_pile_2"]
        C["gpt-neox"]
        D["lm-evaluation-harness"]
        E["finetunes/MetaMath"]
        F["llemma_formal2formal"]
        G["overlap"]
        
        B --> |"Training Data"| C
        C --> |"Training Framework"| A
        A --> |"Base Models"| E
        E --> |"Fine-tuned Models"| D
        E --> |"Fine-tuned Models"| F
    end
    
    subgraph "MetaMath Implementation"
        E1["training_scripts"]
        E2["data_processing"]
        E3["model_adapters"]
        E4["configuration"]
        
        E --> E1
        E --> E2
        E --> E3
        E --> E4
    end
```

The diagram illustrates how the finetunes/MetaMath component fits into the broader repository structure, showing its relationship with the base models and other components.

Sources: [README.md:21-30](), [.gitmodules:1-15]()

## Fine-tuning Process

The fine-tuning process typically follows these steps:

1. Start with a pre-trained Llemma model (either 7b or 34b)
2. Prepare task-specific mathematical data using MetaMath's data processing utilities
3. Configure the fine-tuning parameters (learning rate, batch size, etc.)
4. Execute the fine-tuning process using the training scripts
5. Evaluate the fine-tuned model on relevant benchmarks

### Key Parameters and Options

The MetaMath framework allows customization of various fine-tuning parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| Learning Rate | Rate at which model weights are updated | 1e-5 to 5e-5 |
| Batch Size | Number of examples processed in each batch | 8-32 |
| Training Steps | Total number of update steps | 1000-10000 |
| Model Size | Base model to fine-tune | llemma_7b, llemma_34b |
| Task Type | Type of mathematical task | proof generation, theorem proving, equation solving |

Sources: [README.md:11-14]()

## Usage Guide

To use the fine-tuning capabilities in the math-lm repository, you need to:

1. Clone the repository with submodules:
```bash
git clone --recurse-submodules https://github.com/EleutherAI/math-lm.git
```

2. Initialize the finetunes submodule if not already done:
```bash
git submodule update --init --recursive finetunes
```

3. Navigate to the finetunes directory and follow the MetaMath-specific instructions for fine-tuning.

### Common Use Cases

The finetunes/MetaMath framework supports several common use cases:

1. Fine-tuning Llemma models on specialized mathematical datasets
2. Adapting Llemma models for specific mathematical reasoning tasks
3. Creating task-specific variants of Llemma for improved performance on targeted benchmarks

Sources: [README.md:30-31]()

## Relationship to Experiments in the Paper

The fine-tuning submodule contains the code used for the fine-tuning experiments described in the Llemma paper. These experiments demonstrate how the base Llemma models can be enhanced for specific mathematical tasks through targeted fine-tuning.

```mermaid
flowchart TD
    subgraph "Fine-tuning Experimental Workflow"
        A["Llemma Base Model"]
        B["Mathematical Tasks Dataset"]
        C["finetunes/MetaMath Framework"]
        D["Fine-tuned Specialized Model"]
        E["Performance Evaluation"]
        
        A --> C
        B --> C
        C --> D
        D --> E
        E --> |"Feedback Loop"| C
    end
```

This diagram illustrates the experimental workflow used in the Llemma paper for fine-tuning the base models on specific mathematical tasks and evaluating their performance.

Sources: [README.md:18-19]()

## Technical Implementation

The fine-tuning capabilities are implemented through the finetunes submodule, which points to the MetaMath repository. This repository contains specialized scripts for fine-tuning language models on mathematical content and was developed specifically to enhance models like Llemma for mathematical reasoning tasks.

The MetaMath framework leverages modern techniques for efficiently fine-tuning large language models, potentially including methods like:

- Parameter-efficient fine-tuning approaches
- Task-specific adaptations
- Mathematical prompt engineering

The integration with the math-lm repository enables a seamless workflow from pre-training to fine-tuning to evaluation, allowing researchers to experiment with different configurations and approaches for enhancing the mathematical capabilities of the Llemma models.

Sources: [.gitmodules:4-6](), [README.md:18-19]()

---

# Page: Formal Mathematics

# Formal Mathematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document describes the `llemma_formal2formal` submodule and its role in applying Llemma language models to formal mathematics applications. For information about related components, see [Model Evaluation](#4.1), [Fine-tuning](#4.2), and [Overlap Analysis](#4.4).

## Purpose and Scope

The `llemma_formal2formal` submodule is a specialized framework for evaluating and utilizing Llemma models in formal theorem proving tasks. It focuses on the "formal2formal" scenario, where both the input and expected output are in formal mathematical language, allowing the models to work within formalized mathematical systems like Lean and Isabelle.

Sources: [README.md:26-27](), [.gitmodules:7-9]()

## Integration with Math-LM Repository

The `llemma_formal2formal` component is integrated with the main math-lm repository as a git submodule, making it easy to maintain separately while still being part of the overall project architecture.

```mermaid
graph TD
    subgraph "Math-LM Repository"
        A["Main Repository"]
        B["Submodules"]
        A -->|Contains| B
        B -->|Includes| C["llemma_formal2formal"]
        C -->|URL| D["github.com/wellecks/llemma_formal2formal.git"]
    end
    
    subgraph "Related Components"
        E["Llemma Models"]
        F["Proof-Pile-2 Dataset"]
        G["AlgebraicStack Data"]
        E -.->|Used by| C
        F -.->|Trains| E
        G -->|Contains formal proofs| F
    end
```

Sources: [.gitmodules:7-9](), [README.md:18-19](), [README.md:26-27]()

## Formal Mathematics Context

Formal mathematics differs from informal mathematics by using precise, unambiguous language and rules that can be verified by computer systems. Theorem provers like Lean and Isabelle provide environments where mathematical theorems can be stated and proven with absolute rigor.

### Relationship Between Natural and Formal Mathematics

```mermaid
graph LR
    A["Natural Language Mathematics"] -->|"Formalization"| B["Formal Mathematics"]
    B -->|"Verification"| C["Computer-Verified Proofs"]
    
    subgraph "Example Systems"
        D["Lean"]
        E["Isabelle"]
        F["Coq"]
    end
    
    B -->|"Implemented in"| D
    B -->|"Implemented in"| E
    B -->|"Implemented in"| F
    
    G["Llemma Models"] -->|"Support via"| H["llemma_formal2formal"]
    H -->|"Enables"| I["Automated Formal2Formal Theorem Proving"]
```

Sources: [README.md:26-27]()

## Formal2Formal Architecture

The `llemma_formal2formal` submodule focuses on the scenario where both inputs and outputs are in formal mathematical language. This differs from informal-to-formal tasks where natural language is translated to formal notation.

### Workflow Architecture

```mermaid
graph TD
    A["Input Formal Statement"] -->|"Parse"| B["llemma_formal2formal"]
    B -->|"Generate with"| C["Llemma LLM"]
    C -->|"Return"| D["Formal Mathematical Proof"]
    
    subgraph "llemma_formal2formal Components"
        E["Proof Verification"]
        F["Formal Context Processing"]
        G["Proof Step Generation"]
    end
    
    B -->|"Contains"| E
    B -->|"Contains"| F
    B -->|"Contains"| G
    
    H["Formal Mathematical Libraries"] -->|"Provide context"| F
```

Sources: [README.md:26-27]()

## Use Cases

The primary use case for the `llemma_formal2formal` submodule is theorem proving in formal mathematical systems. The Llemma paper mentions formal2formal experiments, suggesting that this module was used to evaluate how well Llemma models can:

1. Generate valid proof steps in formal mathematics languages
2. Complete proofs given partial formal context
3. Assist in formal verification tasks

## Relationship to the Data Pipeline

The Llemma models are trained on the Proof-Pile-2 dataset, which includes formal mathematics content from the AlgebraicStack component, containing Lean and Isabelle proof steps. This training enables the models to understand and generate formal mathematical content, which the `llemma_formal2formal` module leverages.

```mermaid
graph TD
    subgraph "Data Sources"
        A["AlgebraicStack"]
        A1["Lean Proof Steps"]
        A2["Isabelle Proof Steps"]
        A -->|"Contains"| A1
        A -->|"Contains"| A2
    end
    
    subgraph "Model Training"
        B["Proof-Pile-2 Dataset"]
        C["Llemma Models"]
        A -->|"Forms part of"| B
        B -->|"Used to train"| C
    end
    
    subgraph "Formal Mathematics Application"
        D["llemma_formal2formal"]
        E["Formal Theorem Proving"]
        C -->|"Utilized by"| D
        D -->|"Enables"| E
    end
```

Sources: [README.md:15-16](), [README.md:26-27]()

## Conclusion

The `llemma_formal2formal` submodule represents a significant application of the Llemma language models to formal mathematics. By enabling formal2formal theorem proving, it demonstrates the capability of these models to work within strictly formalized mathematical systems and potentially assist mathematicians in proof development and verification.

While formal theorem proving remains challenging for AI systems, the incorporation of this module into the math-lm repository highlights the importance of this application area and the potential of language models like Llemma to make contributions to formal mathematics.

Sources: [README.md:18-19](), [README.md:26-27]()

---

# Page: Overlap Analysis

# Overlap Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

The Overlap Analysis component is a critical tool in the math-lm repository that analyzes potential data contamination between training and evaluation datasets. It helps ensure the integrity and validity of model evaluations by detecting when test examples may have appeared in training data. This page explains the overlap submodule, its architecture, and how it's used to maintain the rigor of the Llemma models' evaluation. For information about evaluating model performance metrics, see [Model Evaluation](#4.1).

Sources: [README.md:27](), [.gitmodules:10-12]()

## Overview of Data Contamination

Data contamination occurs when evaluation data unintentionally leaks into training data. In language model development, this poses significant challenges:

1. **Inflated Performance Metrics**: Models can achieve artificially high scores by memorizing test examples rather than demonstrating true generalization.
2. **False Confidence**: Contamination can lead to overestimation of model capabilities on unseen data.
3. **Reduced Scientific Validity**: Evaluations become less meaningful for comparing model architectures or training methods.

The overlap submodule helps identify and quantify such contamination, ensuring reliable assessment of the Llemma models' mathematical reasoning abilities.

## Overlap Analysis Architecture

The overlap analysis system is implemented as a Git submodule that integrates with the rest of the math-lm repository. Here's a high-level architecture diagram:

```mermaid
graph TD
    subgraph "Overlap Analysis System"
        A["overlap_module"] --> B["test_data_processor"]
        A --> C["train_data_processor"]
        B --> D["representation_generator"]
        C --> D
        D --> E["similarity_calculator"]
        E --> F["contamination_detector"]
        F --> G["results_analyzer"]
    end

    subgraph "External Components"
        H["ProofPile-2_Dataset"] --> C
        I["Evaluation_Benchmarks"] --> B
    end

    style A stroke-width:2px
    style H stroke-width:2px
    style I stroke-width:2px
```

**Diagram: Core Components of the Overlap Analysis System**

Sources: [README.md:27](), [.gitmodules:10-12]()

## Key Components

### 1. Data Processors

Two primary data processors handle the preprocessing of training and test datasets:

- **Train Data Processor**: Processes the Proof-Pile-2 dataset and other training materials.
- **Test Data Processor**: Handles evaluation benchmarks and test examples.

These processors extract relevant text segments and prepare them for similarity analysis.

### 2. Representation Generator

This component converts text segments into vector representations that can be efficiently compared. Techniques may include:

- N-gram representations
- Embedding-based representations
- Hash-based fingerprinting

### 3. Similarity Calculator

The similarity calculator computes overlap scores between training and test examples using:

- Exact substring matching
- Fuzzy matching algorithms
- Semantic similarity metrics

### 4. Contamination Detector

This component applies thresholds to the similarity scores to flag potentially contaminated test examples based on:

- Similarity score magnitude
- Statistical significance
- Pattern of matches

### 5. Results Analyzer

The results analyzer provides:

- Quantitative contamination reports
- Visualizations of overlap patterns
- Recommendations for data filtering

## Integration with Llemma Evaluation Pipeline

The overlap analysis is integrated into the broader Llemma evaluation framework as shown below:

```mermaid
flowchart TD
    A["Proof-Pile-2\nTraining Dataset"] --> B["Llemma Models"]
    C["Evaluation\nBenchmarks"] --> D["lm-evaluation-harness"]
    
    A --> E["overlap_submodule"]
    C --> E
    
    E --> F["Contamination\nReport"]
    
    D --> G["Raw Evaluation\nResults"]
    
    F --> H["Adjusted Evaluation\nResults"]
    G --> H
    
    B --> D
```

**Diagram: Integration of Overlap Analysis with Evaluation Pipeline**

Sources: [README.md:18-19](), [README.md:27]()

## Usage and Workflow

The typical workflow for using the overlap analysis submodule involves the following steps:

1. **Setup**: Clone the repository with submodules
   ```bash
   git clone --recurse-submodules https://github.com/EleutherAI/math-lm.git
   ```
   or update submodules if already cloned:
   ```bash
   git submodule update --init --recursive
   ```

2. **Prepare Data**: Format training and evaluation datasets

3. **Run Analysis**: Execute the overlap detection scripts

4. **Interpret Results**: Review contamination reports and adjust evaluation methodology as needed

## Contamination Mitigation Strategies

When contamination is detected, several strategies can be employed:

| Strategy | Description | When to Use |
|----------|-------------|-------------|
| Test Set Filtering | Remove contaminated examples from evaluation | When contamination affects specific examples |
| Training Data Filtering | Remove evaluation data from training data | When preparing new model versions |
| Adjusted Scoring | Separate reporting of scores on clean vs. contaminated examples | For transparent evaluation |
| Benchmark Replacement | Use alternative benchmarks with lower contamination | When existing benchmarks have high contamination |

## Conclusion

The overlap analysis submodule serves as a crucial quality control mechanism for the Llemma models, ensuring that performance claims are backed by rigorous methodology. By identifying and addressing data contamination issues, it helps maintain scientific integrity in the evaluation of mathematical language models.

Sources: [README.md:18-19](), [README.md:27](), [.gitmodules:10-12]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This guide provides comprehensive information for developers who want to work with or contribute to the math-lm repository. It covers the repository structure, development environment setup, workflow recommendations, and best practices for working with the various components of the Llemma system.

For detailed information about the repository structure, see [Repository Structure](#5.1), and for a complete list of dependencies, see [Dependencies](#5.2).

## Repository Overview

The math-lm repository hosts the code, training infrastructure, and evaluation tools for the Llemma language models for mathematics. It uses a modular architecture with several key components organized as Git submodules.

```mermaid
graph TD
    A["math-lm Repository"] --> B["Core Components"]
    A --> C["Git Submodules"]
    
    B --> B1["proof_pile_2"]
    B1 --> B1a["Data Processing Scripts"]
    
    C --> C1["gpt-neox"]
    C --> C2["lm-evaluation-harness"]
    C --> C3["llemma_formal2formal"]
    C --> C4["overlap"]
    C --> C5["finetunes"]
    
    C1 --> C1a["Model Architecture & Training"]
    C2 --> C2a["Evaluation Framework"]
    C3 --> C3a["Formal Theorem Proving"]
    C4 --> C4a["Data Analysis Tools"]
    C5 --> C5a["MetaMath Fine-tuning"]
```

Sources: [README.md:21-30]()

## Development Environment Setup

### Prerequisites

Before working with the math-lm repository, ensure you have the following prerequisites installed:

- Git with support for submodules
- Python 3.8 or higher
- CUDA toolkit (for GPU training)
- Sufficient disk space for data and model weights

### Cloning the Repository

Clone the repository with all its submodules using the following command:

```bash
git clone --recurse-submodules https://github.com/EleutherAI/math-lm.git
```

If you've already cloned the repository without submodules, initialize them with:

```bash
git submodule update --init --recursive
```

When pulling updates, also update the submodules:

```bash
git pull
git submodule update
```

Sources: [README.md:30-30]()

### Repository Structure

```mermaid
graph TD
    A["math-lm Repository Root"] -->|"Core Data Scripts"| B["proof_pile_2/"]
    A -->|"Model Training"| C["gpt-neox/"]
    A -->|"Model Evaluation"| D["lm-evaluation-harness/"]
    A -->|"Theorem Proving"| E["llemma_formal2formal/"]
    A -->|"Data Analysis"| F["overlap/"]
    A -->|"Model Fine-tuning"| G["finetunes/"]
    
    B --> B1["algebraic_stack/"]
    B --> B2["arXiv_redpajama/"]
    
    B1 --> B1a["get_source.sh"]
    B1 --> B1b["process_stack.py"]
    B1 --> B1c["process_github.py"]
    B1 --> B1d["process_lean_proofsteps.py"]
    B1 --> B1e["process_isabelle_proofsteps.py"]
    
    B2 --> B2a["download.sh"]
    
    C --> C1["Modified GPT-NeoX Framework"]
    D --> D1["LM Evaluation Harness"]
    E --> E1["Formal2Formal Experiments"]
    F --> F1["Overlap Analysis Tools"]
    G --> G1["MetaMath Fine-tuning Scripts"]
```

Sources: [README.md:21-28]()

## Working with Repository Components

### Data Processing Pipeline

The data processing pipeline creates the Proof-Pile-2 dataset used for training the Llemma models.

```mermaid
flowchart TD
    A["Data Sources"] --> B["proof_pile_2 Scripts"]
    
    A --> A1["The Stack Dataset"]
    A --> A2["GitHub Repositories"]
    A --> A3["ArXiv Papers"]
    A --> A4["Lean & Isabelle Proofs"]
    
    B --> B1["process_stack.py"]
    B --> B2["process_github.py"]
    B --> B3["download.sh (ArXiv)"]
    B --> B4["process_lean_proofsteps.py"]
    B --> B5["process_isabelle_proofsteps.py"]
    
    B1 --> C["Processed Data"]
    B2 --> C
    B3 --> C
    B4 --> C
    B5 --> C
    
    C --> D["data_jsonl/"]
    
    D --> D1["Train Split"]
    D --> D2["Validation Split"]
    D --> D3["Test Split"]
    
    D --> E["Proof-Pile-2 Dataset"]
```

Sources: [README.md:23-23]()

### Model Training Workflow

To train a Llemma model, you'll work with the modified GPT-NeoX framework included as a submodule.

```mermaid
flowchart TD
    A["Proof-Pile-2 Dataset"] --> B["gpt-neox Training Framework"]
    B --> C["Training Configuration"]
    C --> D["Model Training"]
    D --> E["Llemma Model Checkpoints"]
    E --> F["Model Evaluation"]
    F --> G["Iterate and Refine"]
    G --> C
```

Sources: [README.md:24-24]()

## Development Workflow

### Working with Submodules

Since the repository uses Git submodules, you'll need to follow special workflows when making changes.

1. **Viewing submodule changes**:
   ```bash
   cd [submodule_directory]
   git status
   ```

2. **Updating a submodule to the latest version**:
   ```bash
   cd [submodule_directory]
   git checkout [target_branch]
   git pull
   cd ..
   git add [submodule_directory]
   git commit -m "Update submodule to latest version"
   ```

3. **Making changes to a submodule**:
   ```bash
   cd [submodule_directory]
   # Make your changes
   git add .
   git commit -m "Your commit message"
   git push
   cd ..
   git add [submodule_directory]
   git commit -m "Update submodule with new changes"
   git push
   ```

Sources: [README.md:30-30]()

### Working with Data

When working with the data processing scripts:

1. Data files should not be committed to the repository (they are included in `.gitignore`)
2. Processed data is stored in the `data_jsonl` directory
3. Metadata is stored in the `meta_json` directory

```
Repository Root
└── proof_pile_2/
    ├── algebraic_stack/
    │   ├── data_jsonl/       (Generated, not in git)
    │   └── meta_json/        (Generated, not in git)
    └── arXiv_redpajama/
        ├── data_jsonl/       (Generated, not in git)
        └── raw_pilev2/       (Generated, not in git)
```

Sources: [.gitignore:1-14]()

## Code Organization and Style

### File Types and Organization

The repository includes various file types with specific purposes:

| File Type | Purpose | Location | Git Tracked? |
|-----------|---------|----------|--------------|
| Python scripts (`.py`) | Data processing, training, evaluation | Various directories | Yes |
| Shell scripts (`.sh`) | Data downloading, automation | Various directories | Yes |
| JSONL files (`.jsonl`) | Dataset storage | `data_jsonl/` directories | No |
| Model checkpoints (`.pt`, `.bin`) | Trained model weights | Root directory when generated | No |
| Configuration files | Model and training settings | Various directories | Yes |

Sources: [.gitignore:1-10](), [.gitignore:319-323]()

### Common Development Issues

When working with the repository, be aware of these common issues:

1. **Large file handling**: The repository uses `.gitignore` to avoid storing large files like datasets and model weights. Use external storage or Hugging Face Hub for these files.

2. **Submodule synchronization**: Always ensure your submodules are up to date when you pull changes from the main repository.

3. **Environment isolation**: Consider using virtual environments to manage dependencies for different components of the repository.

## Contributing to the Repository

When contributing to the math-lm repository:

1. **Fork the repository**: Create your own fork of the repository on GitHub
2. **Create a feature branch**: Make your changes in a new branch
3. **Follow coding standards**: Maintain consistent coding style with the existing codebase
4. **Test your changes**: Ensure your changes work as expected
5. **Submit a pull request**: Open a PR with a clear description of your changes

The repository is available under the MIT License, which allows for modifications and redistributions with attribution.

Sources: [LICENSE:1-22]()

## Dependency Management

The repository manages dependencies in several ways:

1. **Core dependencies**: Required for working with the main repository
2. **Submodule dependencies**: Each submodule may have its own dependency requirements
3. **Environment-specific dependencies**: Different components may require different Python environments

When setting up your development environment, you may need to install dependencies for each component you'll be working with.

Sources: [README.md:21-30]()

## Model Usage and Development

The Llemma models are available on the Hugging Face Hub:

- [EleutherAI/llemma_7b](https://huggingface.co/EleutherAI/llemma_7b)
- [EleutherAI/llemma_34b](https://huggingface.co/EleutherAI/llemma_34b)

When developing with these models, you can use standard Hugging Face Transformers interfaces to load and use them.

Sources: [README.md:11-16]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)

</details>



This document outlines the organization and structure of the math-lm repository, including its directories, files, and submodules. It provides a comprehensive overview of how the codebase is arranged to support the development and operation of the Llemma language models. For information about the system's dependencies, see [Dependencies](#5.2).

## High-Level Repository Organization

The math-lm repository is organized into a main repository with several git submodules that provide key functionality. This modular approach allows different components to be developed independently while maintaining a cohesive system.

```mermaid
graph TD
    A["math-lm Repository"] --> B["Main Repository"]
    A --> C["Submodules"]
    
    B --> B1["proof_pile_2/"]
    B --> B2["Configuration Files"]
    
    C --> C1["gpt-neox/"]
    C --> C2["finetunes/"]
    C --> C3["llemma_formal2formal/"]
    C --> C4["overlap/"]
    C --> C5["lm-evaluation-harness/"]
    
    B1 --> B1a["algebraic_stack/"]
    B1 --> B1b["arXiv_redpajama/"]
    
    C1 --> C1a["Model Architecture & Training"]
    C2 --> C2a["MetaMath Fine-tuning"]
    C3 --> C3a["Formal Mathematics Framework"]
    C4 --> C4a["Data Analysis Tools"]
    C5 --> C5a["Evaluation Framework"]
```

Sources: [.gitmodules:1-15]()

## Main Repository Structure

The main repository contains the code for creating and processing the Proof-Pile-2 dataset, which is the foundation for training the Llemma models. It also includes configuration files and other supporting resources.

### Top-Level Directories

```mermaid
graph LR
    A["math-lm/"] --> B["proof_pile_2/"]
    A --> C["gpt-neox/"]
    A --> D["finetunes/"]
    A --> E["llemma_formal2formal/"]
    A --> F["overlap/"]
    A --> G["lm-evaluation-harness/"]
    
    B --> B1["algebraic_stack/"]
    B --> B2["arXiv_redpajama/"]
    B --> B3["data_jsonl/"]
    B --> B4["meta_json/"]
    
    B1 --> B1a["Processing Scripts"]
    B2 --> B2a["Processing Scripts"]
    B3 --> B3a["Train/Validation/Test Data"]
    B4 --> B4a["Metadata Files"]
```

The repository follows a logical structure where:
1. `proof_pile_2/` - Contains scripts and code for creating the Proof-Pile-2 dataset
2. Submodule directories - Each submodule is kept in its own top-level directory

Sources: [.gitmodules:1-15](), [.gitignore:7-11]()

### Data Organization

The repository organizes data files in specific directories that are consistent across the project:

- `data_jsonl/` - Contains the processed data in JSONL format, typically split into train/validation/test sets
- `meta_json/` - Contains metadata about the processed data
- `raw_pilev2/` - Contains raw, unprocessed data files

Note that most data files are gitignored to keep the repository size manageable.

Sources: [.gitignore:7-11](), [.gitignore:1-7]()

## Submodule Architecture

The repository uses git submodules to incorporate external codebases. Each submodule provides specific functionality to the Llemma system:

```mermaid
graph TD
    subgraph "math-lm Repository"
        A1["Main Code"]
        
        subgraph "Data Processing"
            A2["proof_pile_2/"]
        end
        
        subgraph "Submodules"
            B1["gpt-neox/"]
            B2["finetunes/"]
            B3["llemma_formal2formal/"]
            B4["overlap/"]
            B5["lm-evaluation-harness/"]
        end
        
        A1 --- A2
        A1 --- B1
        A1 --- B2
        A1 --- B3
        A1 --- B4
        A1 --- B5
    end
    
    B1 --> C1["Model Architecture & Training"]
    B2 --> C2["MetaMath Fine-tuning"]
    B3 --> C3["Formal Math Applications"]
    B4 --> C4["Data Contamination Analysis"]
    B5 --> C5["Model Evaluation"]
```

Sources: [.gitmodules:1-15]()

### Submodule Details

The following table provides details about each submodule in the repository:

| Submodule | URL | Purpose |
|-----------|-----|---------|
| gpt-neox | https://github.com/EleutherAI/gpt-neox.git | Provides the model architecture and training infrastructure for Llemma models |
| finetunes | https://github.com/zhangir-azerbayev/MetaMath.git | Contains code for fine-tuning Llemma models using the MetaMath approach |
| llemma_formal2formal | https://github.com/wellecks/llemma_formal2formal.git | Provides tools for formal mathematics applications |
| overlap | https://github.com/wellecks/overlap.git | Contains tools for analyzing data contamination |
| lm-evaluation-harness | https://github.com/wellecks/lm-evaluation-harness | Provides a framework for evaluating language models |

Sources: [.gitmodules:1-15]()

## Proof-Pile-2 Directory Structure

The `proof_pile_2` directory is a key component of the repository, containing code for creating and processing the Proof-Pile-2 dataset:

```mermaid
graph TD
    A["proof_pile_2/"] --> B["algebraic_stack/"]
    A --> C["arXiv_redpajama/"]
    A --> D["data_jsonl/"]
    A --> E["meta_json/"]
    
    B --> B1["process_github.py"]
    B --> B2["process_stack.py"]
    B --> B3["process_lean_proofsteps.py"]
    B --> B4["process_isabelle_proofsteps.py"]
    B --> B5["get_source.sh"]
    
    C --> C1["download.sh"]
    C --> C2["process_arxiv.py"]
    
    D --> D1["train.jsonl"]
    D --> D2["validation.jsonl"]
    D --> D3["test.jsonl"]
    
    E --> E1["stats.json"]
```

Sources: [.gitignore:7-11]()

### Data Processing Flow

The data processing scripts in the repository follow a consistent pattern for creating the Proof-Pile-2 dataset:

```mermaid
flowchart LR
    A["Data Sources"] --> B["Processing Scripts"]
    B --> C["data_jsonl/"]
    C --> D["Proof-Pile-2 Dataset"]
    D --> E["Model Training"]
    
    subgraph "Data Sources"
        A1["GitHub Repositories"]
        A2["The Stack Dataset"]
        A3["ArXiv Papers"]
        A4["Lean & Isabelle Proofs"]
    end
    
    subgraph "Processing Scripts"
        B1["process_github.py"]
        B2["process_stack.py"]
        B3["download.sh for ArXiv"]
        B4["process_lean_proofsteps.py"]
        B5["process_isabelle_proofsteps.py"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A4 --> B5
    
    B1 --> C
    B2 --> C
    B3 --> C
    B4 --> C
    B5 --> C
```

Sources: [.gitignore:7-11]()

## File Organization Patterns

The repository follows several consistent patterns for organizing files:

### Data Files

Data files are typically stored in the following formats:
- `.jsonl` - JSON Lines format for processed data
- `.jsonl.zst` or `.jsonl.gz` - Compressed JSONL files
- Data directories are typically named with a consistent pattern: `data_jsonl/`, `meta_json/`

Sources: [.gitignore:1-7](), [.gitignore:7-11]()

### Model Files

Model-related files are organized as follows:
- Model weights are stored as `.pt` or `.bin` files
- Model checkpoints and other artifacts are typically gitignored to keep the repository size manageable

Sources: [.gitignore:319-321]()

### Processing Scripts

Processing scripts follow a consistent naming pattern:
- `process_*.py` - Scripts for processing specific data sources
- `download.sh` - Scripts for downloading data
- `get_source.sh` - Scripts for obtaining source code

These scripts are organized by the type of data they process, typically in subdirectories of `proof_pile_2/`.

Sources: [.gitignore:7-11]()

## Integration of Components

The following diagram illustrates how the various components of the repository integrate with each other to form the complete Llemma system:

```mermaid
graph TD
    A["proof_pile_2/"] --> B["Proof-Pile-2 Dataset"]
    B --> C["gpt-neox/"]
    C --> D["Llemma Models"]
    
    D --> E1["lm-evaluation-harness/"]
    D --> E2["finetunes/"]
    D --> E3["llemma_formal2formal/"]
    D --> E4["overlap/"]
    
    E1 --> F1["Model Evaluation"]
    E2 --> F2["Fine-tuned Models"]
    E3 --> F3["Formal Mathematics Applications"]
    E4 --> F4["Data Contamination Analysis"]
```

Sources: [.gitmodules:1-15]()

## Gitignore Patterns

The repository uses a comprehensive `.gitignore` file to exclude certain files and directories:

| Category | Ignored Patterns | Purpose |
|----------|------------------|---------|
| Data Files | `*.jsonl`, `*.jsonl.zst`, `*.jsonl.gz` | Exclude large data files |
| Data Directories | `data_jsonl/`, `meta_json/`, `raw_pilev2/` | Exclude data directories |
| Model Files | `*.pt`, `*.bin` | Exclude model weights |
| Cache | `.cache/`, `__pycache__/` | Exclude cache directories |
| Build Artifacts | `build/`, `dist/`, `*.egg-info/` | Exclude build artifacts |
| Environment | `.env`, `.venv`, `env/`, `venv/` | Exclude virtual environments |
| Editor Files | `.vscode/`, `pyrightconfig.json` | Exclude editor-specific files |

Sources: [.gitignore:1-489]()

## Summary

The math-lm repository follows a modular, well-organized structure that separates different concerns into distinct components:

1. **Main Repository** - Contains the code for creating and processing the Proof-Pile-2 dataset
2. **Submodules** - Provide specific functionality:
   - gpt-neox - Model architecture and training
   - finetunes/MetaMath - Fine-tuning
   - llemma_formal2formal - Formal mathematics applications
   - overlap - Data analysis
   - lm-evaluation-harness - Model evaluation

3. **Data Organization** - Follows consistent patterns:
   - `data_jsonl/` - Processed data
   - `meta_json/` - Metadata
   - `raw_pilev2/` - Raw data

This structure allows developers to:
- Locate specific functionality easily
- Understand how different components interact
- Contribute to specific parts of the system without affecting others
- Track changes to external dependencies through git submodules

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [requirements.txt](requirements.txt)

</details>



This page documents the dependencies required for working with the math-lm repository. It covers Python environment requirements, package dependencies, Git submodules, and hardware considerations needed to work with the Llemma language models for mathematics.

For information about how these dependencies are organized within the repository structure, see [Repository Structure](#5.1).

## Python Environment

The math-lm repository requires Python 3.10.10 as specified in the `.python-version` file. Using a virtual environment manager like pyenv, conda, or venv is recommended to ensure compatibility.

```mermaid
graph TD
    A["Python 3.10.10"] --> B["math-lm Repository"]
    B --> C["Core Scripts"]
    B --> D["Submodules"]
```

Sources: [.python-version:1-1]()

## Package Dependencies

The repository's Python package dependencies are specified in `requirements.txt`. These packages support various functionality from data processing to machine learning.

### Core Package Dependencies

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Machine Learning** | torch | 1.12.0 | Deep learning framework |
| | transformers | 4.30.2 | Hugging Face transformers library |
| | tiktoken | 0.4.0 | Tokenizer implementation |
| **Data Processing** | numpy | 1.22.3 | Numerical computations |
| | datasets | 2.13.1 | Dataset handling |
| | ndjson | 0.3.1 | NDJSON file processing |
| | PyYAML | 6.0 | YAML file handling |
| **Web/API Interaction** | beautifulsoup4 | 4.11.2 | HTML parsing |
| | PyGithub | 1.59.0 | GitHub API access |
| | backoff | 2.2.1 | API retry mechanism |
| **File Handling** | py7zr | 0.20.5 | 7zip file handling |
| **Utilities** | tqdm | 4.64.0 | Progress bars |
| **Notebook Support** | nbconvert | 7.6.0 | Notebook conversion |
| | nbformat | 5.9.0 | Notebook format handling |

Sources: [requirements.txt:1-15]()

### Package Dependency Relationships

```mermaid
flowchart TD
    A["math-lm Repository"] --> B["Data Processing"]
    A --> C["Model Training"]
    A --> D["Evaluation"]
    
    subgraph "Data Processing Dependencies"
        B --> B1["datasets"]
        B --> B2["beautifulsoup4"]
        B --> B3["PyGithub"]
        B --> B4["backoff"]
        B --> B5["py7zr"]
        B --> B6["ndjson"]
        B --> B7["PyYAML"]
    end
    
    subgraph "Model Training Dependencies"
        C --> C1["torch"]
        C --> C2["transformers"]
        C --> C3["tiktoken"]
        C --> C4["numpy"]
        C --> C5["tqdm"]
    end
    
    subgraph "Notebook Support"
        D --> D1["nbconvert"]
        D --> D2["nbformat"]
    end
```

Sources: [requirements.txt:1-15]()

## Git Submodules

The math-lm repository relies heavily on Git submodules for functionality. Each submodule has its own set of dependencies that must be installed separately.

### Submodule Structure and Dependencies

```mermaid
graph TD
    A["math-lm"] --> B["gpt-neox"]
    A --> C["lm-evaluation-harness"]
    A --> D["finetunes/MetaMath"]
    A --> E["llemma_formal2formal"]
    A --> F["overlap"]
    
    B --> B1["Model Architecture & Training"]
    C --> C1["Evaluation Framework"]
    D --> D1["Fine-tuning Scripts"]
    E --> E1["Formal Mathematics Framework"]
    F --> F1["Data Analysis Tools"]
    
    subgraph "Shared Dependencies"
        SD1["torch"]
        SD2["transformers"]
        SD3["datasets"]
    end
    
    B -.-> SD1
    B -.-> SD2
    C -.-> SD1
    C -.-> SD2
    C -.-> SD3
    D -.-> SD1
    D -.-> SD2
    E -.-> SD1
    E -.-> SD2
    F -.-> SD3
```

### Initializing Submodules

To initialize all the required submodules, run the following Git command:

```bash
git submodule update --init --recursive
```

Each submodule may have its own requirements file that specifies additional dependencies.

## Hardware Requirements

The hardware requirements vary depending on whether you're training models or running inference.

### Training Requirements

| Model | GPU RAM | Number of GPUs | CPU RAM |
|-------|---------|----------------|---------|
| Llemma 7b | 16GB+ | 4+ | 64GB+ |
| Llemma 34b | 40GB+ | 8+ | 256GB+ |

### Inference Requirements

| Model | GPU RAM | Number of GPUs | CPU RAM |
|-------|---------|----------------|---------|
| Llemma 7b | 16GB | 1 | 16GB+ |
| Llemma 34b | 40GB | 1-2 | 32GB+ |

## Dependency Flow in the Codebase

The following diagram illustrates how dependencies flow through the codebase, from package dependencies to submodules to functional components:

```mermaid
flowchart TD
    A["requirements.txt"] --> B["Core Dependencies"]
    
    B --> C["Data Processing Components"]
    B --> D["Model Components"]
    B --> E["Utility Components"]
    
    C --> F["proof_pile_2/"]
    D --> G["gpt-neox"]
    E --> H["lm-evaluation-harness"]
    E --> I["overlap"]
    
    G --> J["Model Training"]
    J --> K["finetunes/MetaMath"]
    J --> L["llemma_formal2formal"]
    
    C --> M["AlgebraicStack Processing"]
    C --> N["ArXiv Processing"]
    
    M --> O["process_stack.py"]
    M --> P["process_github.py"]
    M --> Q["process_lean_proofsteps.py"]
    M --> R["process_isabelle_proofsteps.py"]
    
    N --> S["download.sh"]
```

Sources: [requirements.txt:1-15]()

## Operating System Compatibility

The math-lm repository is primarily developed and tested on Linux environments. While many components may work on macOS, full functionality (especially for training) is best supported on Linux. Windows compatibility is limited and may require using WSL (Windows Subsystem for Linux).

## Summary

This page has documented the key dependencies required for working with the math-lm repository:

1. Python 3.10.10 is the required Python version
2. Multiple Python packages are needed for various functionalities
3. Git submodules provide core functionality and have their own dependencies
4. Hardware requirements vary based on usage (training vs. inference)
5. Linux is the recommended operating system for full compatibility

Understanding these dependencies is essential for successfully setting up, developing with, or contributing to the math-lm repository.