<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · page 7 Installation and Setup · fetched 2026-11-28 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for setting up the Wanda repository for pruning Large Language Models (LLMs). It covers the installation of required dependencies, environment configuration, and initial setup verification. For information on how to use the pruning pipeline after installation, see [Main Pruning Pipeline](#2).

## System Requirements

Before installing the Wanda pruning toolkit, ensure your system meets the following requirements:

```mermaid
flowchart TD
    A["System Requirements"] --> B["Hardware"]
    A --> C["Software"]
    
    B --> B1["CUDA-capable GPU"]
    B --> B2["Sufficient RAM (16GB+ recommended)"]
    B --> B3["Storage space for model weights"]
    
    C --> C1["Linux/macOS"]
    C --> C2["CUDA Toolkit 11.3"]
    C --> C3["Conda package manager"]
    C --> C4["Git"]
```

Sources: [INSTALL.md:9]()

## Installation Process

The installation process consists of creating a dedicated conda environment and installing the required dependencies:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Install PyTorch"]
    C --> D["Install HuggingFace Libraries"]
    D --> E["Install Additional Dependencies"]
    E --> F["Verify Installation"]
```

Sources: [INSTALL.md:1-12]()

### Step 1: Clone the Repository

First, clone the Wanda repository from GitHub:

```bash
git clone https://github.com/locuslab/wanda.git
cd wanda
```

### Step 2: Create a Conda Environment

Create a dedicated conda environment for the project:

```bash
conda create -n prune_llm python=3.9
conda activate prune_llm
```

Sources: [INSTALL.md:2-6]()

### Step 3: Install Required Packages

Install the specific versions of packages required by the project:

| Package | Version | Purpose |
|---------|---------|---------|
| PyTorch | 1.10.1 | Deep learning framework |
| torchvision | 0.11.2 | PyTorch computer vision library |
| torchaudio | 0.10.1 | PyTorch audio processing library |
| cudatoolkit | 11.3 | CUDA tools for GPU computation |
| transformers | 4.28.0 | Hugging Face Transformers library for working with LLMs |
| datasets | 2.11.0 | Hugging Face Datasets library for evaluation data |
| wandb | latest | Weights & Biases for experiment tracking |
| sentencepiece | latest | Tokenization library |
| accelerate | 0.18.0 | Library for distributed training |

Run the following commands to install these packages:

```bash
conda install pytorch==1.10.1 torchvision==0.11.2 torchaudio==0.10.1 cudatoolkit=11.3 -c pytorch -c conda-forge
pip install transformers==4.28.0 datasets==2.11.0 wandb sentencepiece
pip install accelerate==0.18.0
```

Sources: [INSTALL.md:7-12]()

## Dependency Structure

The Wanda repository depends on several key libraries with specific version requirements to ensure compatibility:

```mermaid
flowchart TD
    A["main.py"] --> B["PyTorch 1.10.1"]
    A --> C["transformers 4.28.0"]
    A --> D["accelerate 0.18.0"]
    
    B --> E["CUDA Toolkit 11.3"]
    
    C --> F["LLM Access"]
    C --> G["Tokenizers"]
    
    F --> H["Model Loading"] 
    F --> I["Cache Handling"]
    
    subgraph "Core Functionality"
        A
        J["lib/prune.py"]
        K["lib/eval.py"]
    end
    
    J --> B
    K --> B
    K --> C
```

Sources: [INSTALL.md:9-10](), [README.md:42-57]()

## Additional Setup for Zero-Shot Evaluation

For evaluating pruned models on zero-shot tasks, you need to install a modified version of the EleutherAI LM Harness:

```mermaid
flowchart TD
    A["Zero-Shot Evaluation Setup"] --> B["Download Modified lm-eval"]
    B --> C["Extract Package"]
    C --> D["Install from Source"]
    D --> E["Verify Installation"]
    
    B --> F["Google Drive Link"]
    E --> G["Ready for Zero-Shot Tasks"]
    
    subgraph "Supported Tasks"
        H["BoolQ"]
        I["RTE"]
        J["HellaSwag"]
        K["WinoGrande"]
        L["ARC"]
        M["OpenBookQA"]
    end
    
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
```

1. Download the modified `lm_eval` package from the provided Google Drive link: [https://drive.google.com/file/d/1zugbLyGZKsH1L19L9biHLfaGGFnEc7XL/view?usp=sharing](https://drive.google.com/file/d/1zugbLyGZKsH1L19L9biHLfaGGFnEc7XL/view?usp=sharing)
2. Extract the package
3. Install the package from source:
   ```bash
   cd lm-evaluation-harness
   pip install -e .
   ```

Sources: [README.md:107-112]()

## Cache Directory Configuration

The Wanda pruning toolkit downloads and caches large language models. You can configure the cache directory using the `--cache_dir` parameter:

```mermaid
flowchart LR
    A["main.py"] --> B["Model Loading"]
    B --> C["Default Cache: ./llm_weights"]
    B --> D["Custom Cache: --cache_dir path"]
    
    C --> E["Model Storage"]
    D --> E
    
    E --> F["LLaMA"]
    E --> G["LLaMA-2"]
    E --> H["OPT"]
```

By default, models are cached in the `llm_weights` directory. To specify a different cache location, use:

```bash
python main.py --model meta-llama/Llama-2-7b-hf --cache_dir /path/to/custom/cache ...
```

Sources: [README.md:51]()

## Known Issues and Troubleshooting

### LLaMA Tokenizer Issue

There are known issues with the transformers library when loading the LLaMA tokenizer. The INSTALL.md file references this problem:

```mermaid
flowchart TD
    A["LLaMA Tokenizer Issue"] --> B["Transformers Issue #22222"]
    B --> C["Follow GitHub Issue Suggestions"]
    C --> D["Issue Resolution"]
```

To resolve this issue:
1. Check the referenced GitHub issue: [transformers#22222](https://github.com/huggingface/transformers/issues/22222)
2. Follow the suggested solutions in the issue thread
3. If problems persist, consider temporarily downgrading or upgrading the transformers library

Sources: [INSTALL.md:12-13]()

## Verifying Installation

After completing the installation, you can verify that everything is working correctly by running a simple test:

```bash
python main.py \
    --model decapoda-research/llama-7b-hf \
    --prune_method wanda \
    --sparsity_ratio 0.5 \
    --sparsity_type unstructured \
    --save out/test_install/ \
    --device cpu \
    --nsamples 10
```

The `--device cpu` flag allows testing without a GPU, and `--nsamples 10` reduces the computational load for the test. If running on a system with a GPU, you can omit the `--device cpu` flag.

This test will attempt to:
1. Download a small portion of the model
2. Apply the Wanda pruning method
3. Save the result

If successful, you should see output indicating the pruning process completed and files saved to the specified output directory.

Sources: [README.md:42-48]()

## Environment Diagram

The following diagram illustrates how the various components of the Wanda repository interact with the environment and dependencies:

```mermaid
flowchart TD
    A["User Input"] --> B["main.py"]
    
    B --> C["ModelPruner"]
    B --> D["SparsityConfig"]
    
    C --> E["transformers.AutoModelForCausalLM"]
    C --> F["lib.prune"]
    
    F --> G["wanda_pruner"]
    F --> H["magnitude_pruner"]
    F --> I["sparsegpt_pruner"]
    
    E --> J["LLM Cache Directory"]
    J --> K["Model Weights"]
    
    subgraph "CUDA Environment"
        L["PyTorch"]
        M["CUDA Runtime"]
        N["cuSPARSELt/CUTLASS"]
    end
    
    L --> M
    M --> N
    
    C --> L
    
    B --> O["Evaluation"]
    O --> P["Perplexity"]
    O --> Q["Zero-Shot Tasks"]
    
    Q --> R["lm_eval Package"]
```

Sources: [README.md:42-57](), [README.md:107-112](), [INSTALL.md:9-10]()