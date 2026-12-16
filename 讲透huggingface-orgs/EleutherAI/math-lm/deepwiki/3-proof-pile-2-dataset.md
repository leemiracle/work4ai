<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/math-lm · page 3 Proof-Pile-2 Dataset · fetched 2026-11-18 -->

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

