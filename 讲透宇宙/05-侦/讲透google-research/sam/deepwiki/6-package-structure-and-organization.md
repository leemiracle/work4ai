<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/sam · page 6 Package Structure and Organization · fetched 2026-11-24 -->

# Package Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)
- [sam_jax/__init__.py](sam_jax/__init__.py)
- [sam_jax/datasets/__init__.py](sam_jax/datasets/__init__.py)
- [sam_jax/models/__init__.py](sam_jax/models/__init__.py)
- [sam_jax/training_utils/__init__.py](sam_jax/training_utils/__init__.py)

</details>



This document provides a comprehensive overview of the SAM (Sharpness-Aware Minimization) codebase organization, including package hierarchy, module relationships, and the structural layout of the research framework. This documentation focuses on the physical organization of code rather than algorithmic details.

For information about the training workflow implementation, see [Training Pipeline](#3.1). For details about the SAM optimization algorithm, see [SAM Optimization Algorithm](#3.2). For setup and dependency information, see [Setup and Dependencies](#7).

## Top-Level Package Structure

The SAM research codebase follows a hierarchical organization with the main implementation contained within the `sam_jax` package. The structure is designed to separate concerns between different functional areas while maintaining clear dependencies.

### High-Level Package Organization

```mermaid
graph TD
    root["sam/ (root)"] --> sam_jax["sam_jax/"]
    root --> autoaugment["autoaugment/"]
    root --> figures["figures/"]
    root --> init_root["__init__.py"]
    
    sam_jax --> datasets["datasets/"]
    sam_jax --> models["models/"] 
    sam_jax --> training_utils["training_utils/"]
    sam_jax --> imagenet_models["imagenet_models/"]
    sam_jax --> train_py["train.py"]
    sam_jax --> init_sam["__init__.py"]
    
    datasets --> dataset_source["dataset_source.py"]
    datasets --> init_datasets["__init__.py"]
    
    models --> model_implementations["Model Architecture Files"]
    models --> init_models["__init__.py"]
    
    training_utils --> flax_training["flax_training.py"] 
    training_utils --> init_training["__init__.py"]
    
    imagenet_models --> load_model["load_model.py"]
    
    autoaugment --> augment_policies["Augmentation Policy Files"]
    
    figures --> visualization_files["Performance Comparison Figures"]
```

**Sources:** [__init__.py:1-14](), [sam_jax/__init__.py:1-14](), [sam_jax/datasets/__init__.py:1-14](), [sam_jax/models/__init__.py:1-14](), [sam_jax/training_utils/__init__.py:1-14]()

## Core Module Organization

The codebase is organized around four primary functional modules that encapsulate the main responsibilities of the SAM training framework.

### Primary Module Functions

| Module | Primary Responsibility | Key Files |
|--------|----------------------|-----------|
| `sam_jax/` | Main training orchestration | `train.py` |
| `sam_jax/training_utils/` | SAM algorithm implementation | `flax_training.py` |
| `sam_jax/datasets/` | Data loading and preprocessing | `dataset_source.py` |
| `sam_jax/models/` | Neural network architectures | Model-specific implementations |
| `sam_jax/imagenet_models/` | Pre-trained model handling | `load_model.py` |
| `autoaugment/` | Data augmentation policies | Policy implementations |

## Detailed Package Breakdown

### Training System Architecture

```mermaid
graph TB
    subgraph "sam_jax Package"
        train["train.py<br/>Main Entry Point"]
        
        subgraph "training_utils/"
            flax_training["flax_training.py<br/>SAM Training Loop"]
            init_training["__init__.py"]
        end
        
        subgraph "datasets/"
            dataset_source["dataset_source.py<br/>Dataset Abstraction"]
            init_datasets["__init__.py"]
        end
        
        subgraph "models/"
            model_files["Architecture Implementations<br/>WideResNet, PyramidNet, etc."]
            init_models["__init__.py"]
        end
        
        subgraph "imagenet_models/"
            load_model["load_model.py<br/>Pre-trained Model Loading"]
        end
        
        init_sam["__init__.py"]
    end
    
    subgraph "External Packages"
        autoaugment_pkg["autoaugment/<br/>Data Augmentation"]
        figures_pkg["figures/<br/>Visualization Assets"]
    end
    
    train --> flax_training
    train --> dataset_source
    train --> load_model
    flax_training --> model_files
    dataset_source --> autoaugment_pkg
    train --> figures_pkg
```

**Sources:** [sam_jax/__init__.py:1-14](), [sam_jax/training_utils/__init__.py:1-14](), [sam_jax/datasets/__init__.py:1-14](), [sam_jax/models/__init__.py:1-14]()

### Data Processing Module Structure

The data processing components are organized to provide a clean abstraction layer between different dataset sources and the training pipeline.

```mermaid
graph LR
    subgraph "sam_jax/datasets/"
        dataset_source_py["dataset_source.py"]
        datasets_init["__init__.py"]
    end
    
    subgraph "External Dataset Sources"
        cifar["CIFAR-10/100"]
        svhn["SVHN"]
        fashion_mnist["Fashion-MNIST"] 
        imagenet["ImageNet"]
    end
    
    subgraph "autoaugment/"
        autoaugment_policies["AutoAugment Policies"]
        randaugment_policies["RandAugment Policies"]
    end
    
    dataset_source_py --> cifar
    dataset_source_py --> svhn
    dataset_source_py --> fashion_mnist
    dataset_source_py --> imagenet
    
    dataset_source_py --> autoaugment_policies
    dataset_source_py --> randaugment_policies
```

**Sources:** [sam_jax/datasets/__init__.py:1-14]()

## Module Interdependencies

The SAM codebase follows a clear dependency hierarchy that minimizes circular dependencies while maintaining modularity.

### Dependency Flow

```mermaid
graph TD
    train_py["sam_jax/train.py"] --> flax_training_py["sam_jax/training_utils/flax_training.py"]
    train_py --> dataset_source_py["sam_jax/datasets/dataset_source.py"]
    train_py --> load_model_py["sam_jax/imagenet_models/load_model.py"]
    
    flax_training_py --> models_pkg["sam_jax/models/*"]
    load_model_py --> models_pkg
    
    dataset_source_py --> autoaugment_pkg["autoaugment/*"]
    
    subgraph "External Dependencies"
        jax_flax["JAX/Flax"]
        tensorflow["TensorFlow"]
        numpy_scipy["NumPy/SciPy"]
    end
    
    flax_training_py --> jax_flax
    models_pkg --> jax_flax
    dataset_source_py --> tensorflow
    train_py --> numpy_scipy
```

**Sources:** [sam_jax/__init__.py:1-14](), [sam_jax/training_utils/__init__.py:1-14](), [sam_jax/datasets/__init__.py:1-14](), [sam_jax/models/__init__.py:1-14]()

## Package Initialization Structure

Each package contains standardized initialization files that provide consistent licensing and package structure.

### Initialization File Pattern

All `__init__.py` files in the codebase follow a consistent pattern:

| Package | Init File | Purpose |
|---------|-----------|---------|
| Root | `__init__.py` | Top-level package identification |
| `sam_jax/` | `__init__.py` | Main package initialization |
| `sam_jax/datasets/` | `__init__.py` | Dataset module initialization |
| `sam_jax/models/` | `__init__.py` | Model architecture module initialization |
| `sam_jax/training_utils/` | `__init__.py` | Training utilities module initialization |

Each initialization file contains:
- Copyright notice (lines 1-2)
- Apache License 2.0 header (lines 4-13)
- Standard licensing boilerplate

**Sources:** [__init__.py:1-14](), [sam_jax/__init__.py:1-14](), [sam_jax/datasets/__init__.py:1-14](), [sam_jax/models/__init__.py:1-14](), [sam_jax/training_utils/__init__.py:1-14]()

## Package Design Principles

The SAM codebase follows several key organizational principles:

1. **Separation of Concerns**: Each package has a distinct responsibility
2. **Hierarchical Organization**: Related functionality is grouped under common parent packages  
3. **Minimal Circular Dependencies**: Clear dependency flow from top-level orchestration to implementation details
4. **Consistent Licensing**: All packages include standardized Apache 2.0 license headers
5. **Modular Design**: Components can be developed and tested independently

This structure enables researchers to easily locate relevant code, understand system boundaries, and extend functionality within appropriate modules.

---

