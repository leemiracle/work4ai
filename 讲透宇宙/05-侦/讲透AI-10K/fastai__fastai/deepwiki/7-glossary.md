<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/data/core.py](fastai/data/core.py)
- [fastai/learner.py](fastai/learner.py)
- [fastai/torch_core.py](fastai/torch_core.py)
- [nbs/00_torch_core.ipynb](nbs/00_torch_core.ipynb)
- [nbs/03_data.core.ipynb](nbs/03_data.core.ipynb)
- [nbs/13a_learner.ipynb](nbs/13a_learner.ipynb)
- [nbs/dev/abbr.qmd](nbs/dev/abbr.qmd)
- [nbs/dev/develop.qmd](nbs/dev/develop.qmd)
- [nbs/dev/git.qmd](nbs/dev/git.qmd)
- [nbs/dev/gpu.qmd](nbs/dev/gpu.qmd)
- [nbs/dev/performance.qmd](nbs/dev/performance.qmd)
- [nbs/dev/style.qmd](nbs/dev/style.qmd)

</details>



## Purpose and Scope
This document defines core fastai codebase terms, jargon, abbreviations, and domain concepts. It provides explicit code pointers, implementation insights, and architectural context for major classes, methods, and systems across the library.

Sources: `nbs/dev/abbr.qmd:1-71` [nbs/dev/abbr.qmd:1-71]()

## Core Training and Execution Concepts

### Learner
`Learner` is the primary class responsible for handling the training loop, managing the model, data loaders, optimizers, loss functions, metrics, and callbacks [fastai/learner.py:107-125](). It coordinates training execution through an extensive event-driven callback architecture.

Sources: `fastai/learner.py:107-125` [fastai/learner.py:107-125]()

### TfmdDL
`TfmdDL` stands for Transformed `DataLoader`. It subclasses PyTorch's `DataLoader` to apply fastai pipelines (`after_item`, `before_batch`, `after_batch`) dynamically on batches during iteration [fastai/data/core.py:65-84](). It also determines `_n_inp` (the number of input elements in a batch) and infers data types [fastai/data/core.py:85-91]().

Sources: `fastai/data/core.py:65-91` [fastai/data/core.py:65-91]()

### split_idx
`split_idx` is an integer attribute (`0` for training, `1` for validation) assigned to datasets, dataloaders, and pipelines to control whether specific training-only transforms (like data augmentation) are executed or bypassed [fastai/data/core.py:113-119]().

Sources: `fastai/data/core.py:113-119` [fastai/data/core.py:113-119]()

### n_inp
`n_inp` represents the number of input arguments extracted from a batch before passing tensors to the model and loss function. It is automatically computed during the dataloader's initial test pass (`_one_pass`) [fastai/data/core.py:85-89]().

Sources: `fastai/data/core.py:85-89` [fastai/data/core.py:85-89]()

Diagram: Training Data Flow & Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DL["Data Loader"] -->|Transforms Batch| TDL["Transformed Data Loader"]
        TN["Training Loop"] -->|Managed By| LRN["Learner Instance"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TDL_Code["TfmdDL"] -->|Computes n_inp & split_idx| DataCore["fastai/data/core.py"]
        LRN_Code["Learner"] -->|Executes Events via Callbacks| LearnerPy["fastai/learner.py"]
    end

    DL --> TDL_Code
    TN --> LRN_Code
```
Sources: `fastai/learner.py:107-137` [fastai/learner.py:107-137](), `fastai/data/core.py:65-91` [fastai/data/core.py:65-91]()

## Tensor Architecture and Data Structures

### TensorBase
`TensorBase` is the base class for fastai's custom PyTorch tensor subclasses (`TensorImage`, `TensorMask`, `TensorCategory`, etc.). It enables method dispatch, custom display behavior (`show`), and metadata retention through tensor operations [fastai/torch_core.py:11-12]().

Sources: `fastai/torch_core.py:11-12` [fastai/torch_core.py:11-12]()

### RandTransform
`RandTransform` is the base class for all randomized transformations in fastai. It handles probability checks (`p`), cumulative application states, and deterministic/random execution flags across item and batch pipelines.

Sources: `fastai/data/core.py:62-63` [fastai/data/core.py:62-63]()

### TabularProc
`TabularProc` is the base class for tabular data preprocessing steps (such as missing value imputation, categorization, and normalization) implemented via `TabularPandas`.

Sources: `nbs/13a_learner.ipynb:1-50` [nbs/13a_learner.ipynb:1-50]()

Diagram: Tensor Subclass and Data Flow Hierarchy
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        BaseTensor["Base Tensor"] -->|Subclasses| ImageTensor["Image Tensor"]
        BaseDataset["Dataset Pipeline"] -->|Batch Loading| TransformedDL["Transformed DataLoader"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TB["TensorBase"] -->|Inherited By| TI["TensorImage"]
        DS["Datasets"] -->|Wrapped By| TDL["TfmdDL"]
    end

    BaseTensor --> TB
    ImageTensor --> TI
    BaseDataset --> DS
    TransformedDL --> TDL
```
Sources: `fastai/torch_core.py:11-12` [fastai/torch_core.py:11-12](), `fastai/data/core.py:65-79` [fastai/data/core.py:65-79]()

## Advanced Training and Scaling Jargon

### DDP
Distributed Data Parallel (`DDP`) is a PyTorch-backed training strategy utilized by fastai's distributed utilities (`distrib_ctx`, `DistributedTrainer`) to scale training across multiple GPUs and machines [fastai/torch_core.py:16-16]().

Sources: `fastai/torch_core.py:16-16` [fastai/torch_core.py:16-16]()

### AMP
Automatic Mixed Precision (`AMP`) refers to training neural networks using both single-precision (FP32) and half-precision (FP16/BF16) data types to accelerate execution and reduce memory consumption, managed via fastai's `MixedPrecision` callback.

Sources: `nbs/dev/performance.qmd:7-11` [nbs/dev/performance.qmd:7-11]()

### TTA
Test Time Augmentation (`TTA`) is a technique where multiple augmented versions of validation/test images are passed through a trained model, and their predictions are averaged (or combined) to improve generalization performance.

Sources: `fastai/learner.py:8-11` [fastai/learner.py:8-11]()

Sources: `fastai/torch_core.py:16-16` [fastai/torch_core.py:16-16](), `nbs/dev/performance.qmd:7-11` [nbs/dev/performance.qmd:7-11]()

## Development Tools and Naming Conventions

### nbdev
`nbdev` is a notebook-driven development platform created by fast.ai. It allows developers to write code, documentation, tests, and package configurations inside Jupyter Notebooks (`.ipynb`), automatically exporting them to Python modules (`.py`) and documentation files (`.qmd`/`.html`).

Sources: `fastai/learner.py:5-6` [fastai/learner.py:5-6]()

### Huffman Coding Naming Principle
A core design tenet in fastai symbol naming, inspired by information theory and Larry Wall's principles. Frequently used, short-lived, or generic objects (e.g., `x` for inputs, `o` for objects, `sz` for size, `lm` for language model) receive extremely short names, while long-lived module or class names remain descriptive [nbs/dev/abbr.qmd:5-23]().

Sources: `nbs/dev/abbr.qmd:5-23` [nbs/dev/abbr.qmd:5-23]()

Sources: `fastai/learner.py:5-6` [fastai/learner.py:5-6](), `nbs/dev/abbr.qmd:5-23` [nbs/dev/abbr.qmd:5-23]()