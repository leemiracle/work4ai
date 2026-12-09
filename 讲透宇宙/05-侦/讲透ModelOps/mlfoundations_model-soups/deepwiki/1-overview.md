<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/model-soups · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the model-soups repository, which implements the research paper "Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time." The repository demonstrates techniques for combining multiple fine-tuned models by averaging their weights to achieve better performance than individual models without increasing inference costs.

This overview covers the core concepts, system architecture, and main workflow. For detailed implementation of specific components, see [Core Pipeline](#2), [Model Combination Techniques](#3), [Dataset Management](#4), and [Utility Functions](#5).

## What are Model Soups?

Model soups refer to the technique of averaging the weights of multiple fine-tuned models trained on the same task but with different hyperparameters or random seeds. This simple approach can improve accuracy and robustness compared to selecting the single best model, while maintaining the same inference cost as an individual model.

The repository implements and compares several model combination strategies:

| Strategy | Description | Key Benefit |
|----------|-------------|-------------|
| **Uniform Soup** | Equal-weight averaging of all models | Simple baseline approach |
| **Greedy Soup** | Performance-driven model selection | Better accuracy through selective inclusion |
| **Learned by Layer** | Optimized alpha/beta weight combinations | Advanced parameter-specific combination |
| **WiSE-FT** | Zero-shot and fine-tuned model interpolation | Balances robustness and accuracy |

## System Architecture

The following diagram shows the core system components and their relationships, using actual code entities from the repository:

```mermaid
graph TB
    subgraph "Main Pipeline - main.py"
        main_py["main.py"]
        download_models["--download-models"]
        eval_individual["--eval-individual-models"] 
        uniform_soup["--uniform-soup"]
        greedy_soup["--greedy-soup"]
        plot_flag["--plot"]
    end
    
    subgraph "Model Management"
        model_location["--model-location"]
        github_models["72 pre-trained models from GitHub"]
        model_files["*.pt model files"]
    end
    
    subgraph "Dataset Infrastructure" 
        data_location["--data-location"]
        datasets_md["datasets.md"]
        dataset_classes["Dataset classes in src/"]
        imagenet_variants["ImageNet/ImageNetV2/ImageNetR/etc"]
        objectnet["ObjectNet"]
    end
    
    subgraph "Evaluation System"
        utils_py["utils.py"]
        ModelWrapper["ModelWrapper class"]
        test_model_on_dataset["test_model_on_dataset()"]
        individual_results["individual_model_results.jsonl"]
        uniform_results["uniform_soup_results.jsonl"]
        greedy_results["greedy_soup_results.jsonl"]
    end
    
    subgraph "Alternative Approaches"
        learned_bylayer["learned_bylayer.py"]
        wise_ft_example["wise-ft-example.py"]
        zeroshot_py["zeroshot.py"]
        finetune_py["finetune.py"]
    end
    
    subgraph "Output"
        figure_png["figure.png"]
        result_files["*.jsonl result files"]
    end
    
    main_py --> download_models
    main_py --> eval_individual
    main_py --> uniform_soup
    main_py --> greedy_soup
    main_py --> plot_flag
    
    download_models --> model_location
    model_location --> github_models
    github_models --> model_files
    
    eval_individual --> data_location
    data_location --> datasets_md
    datasets_md --> dataset_classes
    dataset_classes --> imagenet_variants
    dataset_classes --> objectnet
    
    eval_individual --> utils_py
    utils_py --> ModelWrapper
    ModelWrapper --> test_model_on_dataset
    test_model_on_dataset --> individual_results
    
    uniform_soup --> uniform_results
    greedy_soup --> greedy_results
    
    plot_flag --> figure_png
    individual_results --> figure_png
    uniform_results --> figure_png
    greedy_results --> figure_png
```

Sources: [README.md:1-124](), [main.py](), [utils.py](), [datasets.md]()

## Core Pipeline Workflow

The main execution flow follows a five-step process orchestrated through `main.py`:

```mermaid
flowchart TD
    start["Start: python main.py"]
    
    subgraph "Step 1: Model Acquisition"
        download["download_models()"]
        github_dl["Download 72 models from GitHub"]
        store_models["Store to --model-location"]
    end
    
    subgraph "Step 2: Individual Evaluation"
        eval_indiv["eval_individual_models()"]
        load_datasets["Load datasets from --data-location"]
        test_each["test_model_on_dataset() for each model"]
        save_individual["Save individual_model_results.jsonl"]
    end
    
    subgraph "Step 3: Uniform Soup Creation"
        uniform["uniform_soup()"]
        avg_weights["Average all model weights equally"]
        test_uniform["Evaluate uniform soup"]
        save_uniform["Save uniform_soup_results.jsonl"]
    end
    
    subgraph "Step 4: Greedy Soup Creation"
        greedy["greedy_soup()"]
        select_models["Greedily select models based on validation performance"]
        avg_selected["Average selected model weights"]
        test_greedy["Evaluate greedy soup"]
        save_greedy["Save greedy_soup_results.jsonl"]
    end
    
    subgraph "Step 5: Visualization"
        plot["plot()"]
        load_results["Load all *.jsonl files"]
        generate_plot["Generate comparison plot"]
        save_figure["Save figure.png"]
    end
    
    start --> download
    download --> github_dl
    github_dl --> store_models
    store_models --> eval_indiv
    
    eval_indiv --> load_datasets
    load_datasets --> test_each
    test_each --> save_individual
    save_individual --> uniform
    
    uniform --> avg_weights
    avg_weights --> test_uniform
    test_uniform --> save_uniform
    save_uniform --> greedy
    
    greedy --> select_models
    select_models --> avg_selected
    avg_selected --> test_greedy
    test_greedy --> save_greedy
    save_greedy --> plot
    
    plot --> load_results
    load_results --> generate_plot
    generate_plot --> save_figure
```

Sources: [README.md:13-76](), [main.py]()

## Key Components

The repository is organized into several key functional areas:

### Core Execution Engine
- **`main.py`**: Primary orchestrator with command-line interface for the complete pipeline
- **`utils.py`**: Core utilities including `ModelWrapper` class and `test_model_on_dataset()` function
- **Result files**: `individual_model_results.jsonl`, `uniform_soup_results.jsonl`, `greedy_soup_results.jsonl`

### Model Combination Techniques
- **Uniform/Greedy Soups**: Implemented in `main.py` with different averaging strategies
- **Learned by Layer**: Advanced optimization in `learned_bylayer.py` 
- **WiSE-FT**: Weight-space ensembling in `wise-ft-example.py`

### Dataset Infrastructure
- **Dataset acquisition**: Manual instructions in `datasets.md`
- **Dataset classes**: Multiple ImageNet variants and ObjectNet implementations
- **Template system**: Text templates for CLIP model prompts

### Minimal Examples
- **`zeroshot.py`**: Zero-shot classification demonstration
- **`finetune.py`**: Basic fine-tuning example

## Repository Structure

The codebase follows a research-oriented structure optimized for reproducibility:

```mermaid
graph LR
    subgraph "Entry Points"
        main["main.py - Main pipeline"]
        examples["zeroshot.py, finetune.py - Examples"]
        alternatives["learned_bylayer.py, wise-ft-example.py - Alternative methods"]
    end
    
    subgraph "Core Infrastructure"
        utils["utils.py - ModelWrapper, evaluation"]
        src_dir["src/ - Dataset classes"] 
        templates["templates/ - CLIP prompts"]
    end
    
    subgraph "Configuration"
        environment["environment.yml - Dependencies"]
        datasets_doc["datasets.md - Data setup"]
        hyperparams["hyperparameters/ - Model configs"]
    end
    
    subgraph "Results"
        jsonl_files["*.jsonl - Evaluation results"]
        figure["figure.png - Visualization"]
        precomputed["Pre-computed results included"]
    end
    
    main --> utils
    main --> src_dir
    examples --> utils
    alternatives --> utils
    alternatives --> src_dir
    
    utils --> templates
    environment --> main
    datasets_doc --> src_dir
    hyperparams --> main
    
    main --> jsonl_files
    main --> figure
```

Sources: [README.md:1-124](), repository structure

## Getting Started

The repository provides multiple entry points depending on your needs:

1. **Quick visualization**: Run `python main.py --plot` to generate the paper's main figure using pre-computed results
2. **Full reproduction**: Follow the five-step pipeline described in [Core Pipeline](#2)
3. **Minimal examples**: Start with `python zeroshot.py` or `python finetune.py` for basic CLIP usage
4. **Alternative techniques**: Explore `python wise-ft-example.py --download-models` for WiSE-FT

For complete setup instructions, see [Environment Setup](#7.1) and [Dataset Acquisition](#4.1).

Sources: [README.md:13-82]()

---

