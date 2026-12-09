<!-- source: DeepWiki mcp.deepwiki.com · repo arcee-ai/mergekit · page 1 Introduction to MergeKit · fetched 2026-11-28 -->

# Introduction to MergeKit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mergekit/__init__.py](mergekit/__init__.py)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/io/tensor_writer.py](mergekit/io/tensor_writer.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)
- [mergekit/scripts/__init__.py](mergekit/scripts/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the purpose, key capabilities, supported merge methods, and high-level system architecture of MergeKit. It is intended as an orientation for developers working with or contributing to the codebase. For installation steps see [Installation and Setup](#1.1), and for a runnable first example see [Quick Start Guide](#1.2).

---

## What MergeKit Is

MergeKit is a Python library and set of command-line tools for merging pre-trained language models by directly combining their weight tensors. It uses an **out-of-core** execution model, meaning tensors are loaded, processed, and written one at a time rather than held entirely in memory. This allows merges to run on CPU-only machines or with as little as 8 GB of GPU VRAM, regardless of model size [[README.md:7-7]]().

The project is licensed under LGPL v3 [[README.md:3-3]]() and published as the `mergekit` package [[pyproject.toml:6-9]]().

---

## Why Merge Models?

Weight-space merging lets you combine capabilities from different fine-tuned models without:
- Running multiple models at inference time (unlike ensembling)
- Requiring access to original training data
- Additional training compute

A merged model has the same inference cost as a single model while transferring capabilities or finding optimal trade-offs between behaviors [[README.md:34-42]]().

---

## Key Capabilities

| Capability | Description |
|---|---|
| Many merge algorithms | Linear, SLERP, Task Arithmetic, TIES, DARE, DELLA, Model Stock, SCE, and more |
| GPU or CPU execution | Automatic device management; CUDA acceleration is optional |
| Lazy tensor loading | Tensors are read on demand to keep memory usage low |
| Layer-level composition | "Frankenmerging": assemble a model from slices of different source models |
| LoRA extraction | Extract a PEFT-compatible low-rank adapter from a fine-tuned model |
| Mixture-of-Experts upcycling | Convert multiple dense models into a sparse MoE architecture |
| Evolutionary optimization | CMA-ES-based search over merge hyperparameters guided by eval tasks |
| Multi-stage merging | Chain merge operations in a single workflow file |
| Tokenizer surgery | Transplant a tokenizer vocabulary onto a model with a different tokenizer |
| Raw PyTorch support | Merge arbitrary `.pt`/`.safetensors` checkpoints outside Hugging Face |
| Model card generation | Auto-generate a `README.md` describing the merge |

Sources: [README.md:44-58](), [pyproject.toml:42-52](), [mergekit/merge_methods/sce.py:14-18]()

---

## High-Level System Architecture

**Diagram: MergeKit Subsystem Map**

```mermaid
graph TD
    CLI["CLI Entrypoints\n(mergekit.scripts)"]
    CONFIG["Configuration\n(mergekit.config)"]
    PLANNER["MergePlanner\n(mergekit.plan)"]
    GRAPH["DAG Executor\n(mergekit.graph)"]
    METHODS["Merge Methods\n(mergekit.merge_methods)"]
    IO["IO System\n(mergekit.io)"]
    ARCH["Architecture Info\n(mergekit.architecture)"]
    TOKENIZER["Tokenizer System\n(mergekit.tokenizer)"]
    CARD["Model Card\n(mergekit.card)"]
    DATA["Data Files\n(mergekit._data)"]

    CLI --> CONFIG
    CONFIG --> PLANNER
    PLANNER --> GRAPH
    GRAPH --> METHODS
    GRAPH --> IO
    PLANNER --> ARCH
    PLANNER --> TOKENIZER
    ARCH --> DATA
    CLI --> CARD
    IO --> CARD
```

Sources: [pyproject.toml:54-68](), [README.md:92-101](), [mergekit/card.py:12-14]()

---

## Package Structure

The `mergekit` distribution is split into the following importable packages:

| Package | Path | Role |
|---|---|---|
| `mergekit` | `mergekit/` | Core types, config, planning, graph execution |
| `mergekit.io` | `mergekit/io/` | Tensor reading (`LazyTensorLoader`) and writing (`TensorWriter`) |
| `mergekit.merge_methods` | `mergekit/merge_methods/` | All merge algorithm implementations |
| `mergekit.architecture` | `mergekit/architecture/` | Model architecture detection and weight metadata |
| `mergekit.tokenizer` | `mergekit/tokenizer/` | Tokenizer union/alignment logic |
| `mergekit.tokensurgeon` | `mergekit/tokensurgeon/` | Tokenizer transplantation tool |
| `mergekit.moe` | `mergekit/moe/` | Mixture-of-Experts upcycling |
| `mergekit.evo` | `mergekit/evo/` | Evolutionary merge optimization |
| `mergekit.scripts` | `mergekit/scripts/` | CLI entry points |
| `mergekit._data` | `mergekit/_data/` | Bundled JSON architecture definitions and Jinja chat templates |

Sources: [pyproject.toml:54-68](), [mergekit/io/tensor_writer.py:17-17]()

---

## CLI Tools

Each tool is registered as a console script in `pyproject.toml`.

**Diagram: CLI Entrypoints to Script Modules**

```mermaid
graph LR
    yaml["mergekit-yaml"] --> run_yaml["mergekit.scripts.run_yaml:main"]
    legacy["mergekit-legacy"] --> leg["mergekit.scripts.legacy:main"]
    layershuffle["mergekit-layershuffle"] --> ls["mergekit.scripts.layershuffle:main"]
    bak["bakllama"] --> bakl["mergekit.scripts.bakllama:main"]
    moe["mergekit-moe"] --> moescript["mergekit.scripts.moe:main"]
    tokensurgeon["mergekit-tokensurgeon"] --> ts["mergekit.scripts.tokensurgeon:main"]
    extractlora["mergekit-extract-lora"] --> el["mergekit.scripts.extract_lora:main"]
    evolve["mergekit-evolve"] --> ev["mergekit.scripts.evolve:main"]
    pytorch["mergekit-pytorch"] --> pt["mergekit.scripts.merge_raw_pytorch:main"]
    multi["mergekit-multi"] --> mm["mergekit.scripts.multimerge:main"]
```

The primary entrypoint is `mergekit-yaml`. It accepts a YAML configuration file and an output directory:

```sh
mergekit-yaml path/to/config.yml ./output-model-directory [--cuda] [--lazy-unpickle]
```

Sources: [pyproject.toml:42-52](), [README.md:93-101]()

For detailed documentation on each tool, see [Command-Line Tools](#4).

---

## Merge Methods Overview

MergeKit implements the following merge algorithms. The `merge_method` value is what appears in YAML configuration files.

| Method (`merge_method` value) | Core Idea | Min Models | Base Model Required |
|---|---|:---:|:---:|
| `linear` | Weighted sum of parameters | ≥2 | No |
| `slerp` | Spherical linear interpolation | 2 | Yes |
| `nuslerp` | Enhanced SLERP with flexible weighting | 2 | Optional |
| `multislerp` | Barycentric SLERP for multiple models | ≥2 | Optional |
| `karcher` | Riemannian barycenter | ≥2 | No |
| `task_arithmetic` | Linear combination of task vectors | ≥2 | Yes |
| `ties` | Task arithmetic + sign consensus + sparsification | ≥2 | Yes |
| `dare_linear` / `dare_ties` | Task arithmetic + random pruning and rescaling | ≥2 | Yes |
| `della` / `della_linear` | Task arithmetic + magnitude-based adaptive pruning | ≥2 | Yes |
| `breadcrumbs` / `breadcrumbs_ties` | Task arithmetic + outlier removal | ≥2 | Yes |
| `sce` | Task arithmetic + variance-weighted adaptive merging | ≥2 | Yes |
| `model_stock` | Cosine-similarity-based interpolation weights | ≥3 | Yes |
| `nearswap` | Interpolate where parameters are similar | 2 | Yes |
| `arcee_fusion` | Dynamic thresholding for salient changes | 2 | Yes |
| `passthrough` | Copies tensors directly (used in Frankenmerging) | 1 | No |

Sources: [README.md:274-291](), [mergekit/merge_methods/sce.py:14-24]()

For full parameter descriptions, see [Merge Methods](#3) and its sub-pages.

---

## Typical Merge Pipeline

The following diagram shows how data flows from a YAML config file through the internal systems to a written model.

**Diagram: Data Flow Through the Merge Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant "mergekit-yaml" as CLI
    participant "MergeConfiguration" as Config
    participant "MergePlanner" as Planner
    participant "Executor (graph.py)" as Exec
    participant "MergeMethod" as Method
    participant "TensorWriter" as Writer

    User->>CLI: "YAML file + output path"
    CLI->>Config: "parse and validate YAML"
    Config->>Planner: "MergeConfiguration object"
    Planner->>Exec: "Task DAG (LoadTensor, GatherTensors, SaveTensor, ...)"
    Exec->>Method: "invoke merge algorithm per tensor"
    Method-->>Exec: "merged tensor"
    Exec->>Writer: "save_tensor(name, tensor)"
    Writer-->>User: "sharded safetensors + model card"
```

Sources: [README.md:93-101](), [mergekit/io/tensor_writer.py:17-67](), [mergekit/card.py:140-185]()

For details on `MergePlanner` and the task graph see [MergePlanner and Execution](#5.2) and [Task Execution Framework](#2.3). For `TensorWriter` internals see [IO System and TensorWriter](#5.1).

---

## Configuration File Structure

A merge is described by a YAML document. The top-level fields are:

| Field | Purpose |
|---|---|
| `merge_method` | Which algorithm to use (e.g. `ties`, `slerp`) |
| `models` | List of full models to merge (mutually exclusive with `slices`) |
| `slices` | Layer-level slice definitions for Frankenmerging |
| `base_model` | Reference to the base model (required by some methods) |
| `parameters` | Global merge parameters (weights, densities, etc.) |
| `dtype` | Output data type |
| `tokenizer` | Vocabulary/embedding alignment configuration |
| `chat_template` | Chat template override for the merged model |

Parameters can be scoped at four levels of decreasing precedence:
1. Per input slice (`slices.*.sources.parameters`)
2. Per output slice (`slices.*.parameters`)
3. Per input model (`models.*.parameters`)
4. Global (`parameters`)

Sources: [README.md:118-147]()

For the full configuration system, see [Configuration System](#2.1).

---

## Dependencies

Core runtime dependencies declared in `pyproject.toml`:

| Dependency | Role |
|---|---|
| `torch>=2.0.0` | Tensor operations |
| `transformers>=4.45.2` | Model loading and config parsing |
| `safetensors~=0.5.2` | Safe tensor serialization |
| `peft` | LoRA adapter support |
| `accelerate~=1.6.0` | Device management helpers |
| `pydantic~=2.10.6` | Configuration schema validation |
| `huggingface_hub` | Model download and upload |
| `datasets` | Used by evolutionary evaluation |

Optional extras: `evolve` (adds `ray`, `cma`, `lm_eval`, `wandb`), `vllm` (adds `vllm`, `lm_eval[vllm]`), `dev`, `test`.

Sources: [pyproject.toml:13-36]()

---

## Citation

MergeKit was published in EMNLP 2024. If using it in research:

```bibtex
@inproceedings{goddard-etal-2024-arcees,
    title = "Arcee's {M}erge{K}it: A Toolkit for Merging Large Language Models",
    author = "Goddard, Charles and ...",
    booktitle = "Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing: Industry Track",
    year = "2024",
    pages = "477--485",
}
```

Sources: [README.md:340-366]()

---

