<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/math-lm · page 5 Development Guide · fetched 2026-11-18 -->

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

