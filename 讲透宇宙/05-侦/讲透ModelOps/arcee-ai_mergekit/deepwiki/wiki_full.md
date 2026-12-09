# Page: Introduction to MergeKit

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [mergekit/io/tensor_writer.py](mergekit/io/tensor_writer.py)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the process of installing MergeKit and setting up your environment to perform model merges. MergeKit is a toolkit for merging pre-trained large language models, designed to work efficiently on various hardware configurations, from powerful multi-GPU workstations to resource-constrained environments.

## System Requirements

### Python Version
MergeKit requires Python 3.10 or later [pyproject.toml:12-12](). Using the latest stable Python version is recommended for optimal compatibility.

### Hardware Requirements
MergeKit is designed to be flexible with hardware requirements:

- **CPU-only:** MergeKit can run entirely on CPU for environments without GPUs.
- **Minimal GPU:** As little as 8GB VRAM can be used to accelerate merges.
- **Multi-GPU:** MergeKit can utilize multiple GPUs for improved performance via the `MultiGPUExecutor` (detailed in later sections).

### Storage
Ensure you have sufficient storage space available for:
- Model weights (typically 2GB to 80GB+ per model depending on size).
- Merged model output (approximately the same size as the largest input model).
- Temporary cache if not merging in-memory.

Sources: [pyproject.toml:12-12](), [pyproject.toml:6-7]()

## Installation Methods

MergeKit is primarily distributed via its GitHub repository. This ensures access to the latest merge methods and architecture definitions.

### From GitHub Repository

1. **Clone the MergeKit repository:**
   ```bash
   git clone https://github.com/arcee-ai/mergekit.git
   cd mergekit
   ```

2. **Install the package:**
   The package uses `setuptools` as the build backend [pyproject.toml:1-3](). It is recommended to install in editable mode for development or to stay updated with the latest commits:
   ```bash
   pip install -e .
   ```

### Installation Troubleshooting

If you encounter an error regarding `setup.py` not being found when using editable mode, upgrade `pip` to version 21.3 or later to support PEP 517/518 `pyproject.toml` based builds:
```bash
python3 -m pip install --upgrade pip
```

Sources: [pyproject.toml:1-10]()

## Dependencies

MergeKit relies on several Python packages to function properly. The installation process automatically resolves these.

### Core Dependencies

The following diagram maps the logical dependency categories to the specific packages required in `pyproject.toml`.

```mermaid
graph TD
    subgraph "MergeKit Core Dependencies"
        A["mergekit"] --> B["Deep Learning"]
        A --> C["Serialization & IO"]
        A --> D["HF Ecosystem"]
        A --> E["Data Handling"]

        subgraph "Deep Learning"
            B1["torch (>=2.0.0)"]
            B2["accelerate (~1.6.0)"]
            B3["scipy"]
        end

        subgraph "Serialization & IO"
            C1["safetensors (~0.5.2)"]
            C2["protobuf"]
            C3["click (==8.2.1)"]
            C4["tqdm (==4.67.1)"]
        end

        subgraph "HF Ecosystem"
            D1["transformers (>=4.45.2)"]
            D2["tokenizers (>=0.20.1)"]
            D3["huggingface_hub"]
            D4["peft"]
        end

        subgraph "Data Handling"
            E1["pydantic (~2.10.6)"]
            E2["immutables (0.21)"]
            E3["datasets"]
        end
    end
```

| Category | Package | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **ML Core** | `torch` | `>=2.0.0` | Tensor operations [pyproject.toml:14-14]() |
| **Optimization** | `accelerate` | `~1.6.0` | Device management [pyproject.toml:18-18]() |
| **Serialization** | `safetensors` | `~0.5.2` | Safe tensor IO [pyproject.toml:17-17]() |
| **Models** | `transformers` | `>=4.45.2` | Model loading/configs [pyproject.toml:21-21]() |
| **Validation** | `pydantic` | `~2.10.6` | Config validation [pyproject.toml:19-19]() |

### Optional Extras

MergeKit provides optional dependency groups for specialized tasks:

- **Evolutionary Optimization (`[evolve]`)**: Required for `mergekit-evolve`. Includes `ray`, `cma`, `lm_eval`, and `wandb` [pyproject.toml:35-35]().
- **VLLM Support (`[vllm]`)**: For high-performance evaluation during merging. Includes `vllm==0.7.2` [pyproject.toml:36-36]().
- **Development (`[dev]`)**: Tools for contributors, including `black`, `isort`, and `pre-commit` [pyproject.toml:33-33]().
- **Testing (`[test]`)**: Required to run the test suite via `pytest` [pyproject.toml:34-34]().

Sources: [pyproject.toml:13-36]()

## Command-Line Entrypoints

Upon installation, several CLI tools are registered. These are defined in the `[project.scripts]` section of `pyproject.toml` [pyproject.toml:42-52]().

```mermaid
graph LR
    subgraph "CLI Entrypoints"
        YAML["mergekit-yaml"] -- "Calls" --> RY["mergekit.scripts.run_yaml:main"]
        MOE["mergekit-moe"] -- "Calls" --> MS["mergekit.scripts.moe:main"]
        EVO["mergekit-evolve"] -- "Calls" --> ES["mergekit.scripts.evolve:main"]
        LORA["mergekit-extract-lora"] -- "Calls" --> EL["mergekit.scripts.extract_lora:main"]
        TS["mergekit-tokensurgeon"] -- "Calls" --> TSM["mergekit.scripts.tokensurgeon:main"]
    end
```

Sources: [pyproject.toml:42-52]()

## Hugging Face Hub Authentication

MergeKit integrates deeply with the Hugging Face Hub to download base models and upload results.

1. **Authentication:**
   If you plan to use gated models (like Llama 3) or upload your merges, authenticate using the HF CLI:
   ```bash
   huggingface-cli login
   ```

2. **Environment Variables:**
   Alternatively, you can set the `HF_TOKEN` environment variable. MergeKit uses the standard `huggingface_hub` library to resolve credentials [pyproject.toml:23-23]().

## Output Serialization and TensorWriter

MergeKit utilizes a specialized `TensorWriter` class to handle the complexities of saving large models. It manages sharding, naming conventions, and metadata generation.

### TensorWriter Implementation Data Flow

The `TensorWriter` handles the transition from in-memory `torch.Tensor` objects to sharded `safetensors` files on disk.

```mermaid
sequenceDiagram
    participant M as Merge Engine
    participant TW as TensorWriter
    participant D as Disk (safetensors/bin)
    
    M->>TW: save_tensor("layer.0.weight", tensor)
    Note over TW: [mergekit/io/tensor_writer.py:67-84]
    TW->>TW: Check current_shard_size
    alt Size > max_shard_size
        TW->>TW: _flush_current_shard()
        TW->>D: Write shard (async/sync)
    end
    TW->>TW: Add tensor to current_shard
    
    M->>TW: finalize()
    Note over TW: [mergekit/io/tensor_writer.py:133-188]
    TW->>TW: _flush_current_shard()
    TW->>D: Rename shards to HF format
    TW->>D: Write index.json (if sharded)
```

**Key Features of `TensorWriter`:**
- **Sharding:** Automatically splits the model into shards based on `max_shard_size` (default 5GB) [mergekit/io/tensor_writer.py:36-36]().
- **Async Writing:** Supports background thread writing via `ThreadPoolExecutor` to overlap computation and IO [mergekit/io/tensor_writer.py:58-60]().
- **Safe Serialization:** Defaults to `safetensors` but supports legacy PyTorch `.bin` files [mergekit/io/tensor_writer.py:192-196]().
- **Index Generation:** Creates the `model.safetensors.index.json` required by `transformers` for multi-file models [mergekit/io/tensor_writer.py:171-188]().

Sources: [mergekit/io/tensor_writer.py:17-197]()

## Verification

To verify your setup, check the version and help output of the primary CLI:
```bash
mergekit-yaml --version
mergekit-yaml --help
```
This confirms that the `mergekit` package and its dependencies like `click` and `torch` are correctly linked.

Sources: [pyproject.toml:43-43](), [pyproject.toml:10-10]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/gradient-slerp.yml](examples/gradient-slerp.yml)
- [examples/linear.yml](examples/linear.yml)
- [examples/ties.yml](examples/ties.yml)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)
- [notebook.ipynb](notebook.ipynb)

</details>



This page walks through a minimal end-to-end example: writing a YAML merge configuration, executing it with `mergekit-yaml`, and verifying the output. It assumes you have already completed installation (see [Installation and Setup](#1.1)).

This page does not cover the full configuration schema — for that, see [Configuration System](#2.1). For a comprehensive list of available merge methods and their parameters, see [Merge Methods](#3).

---

## Prerequisites

- `mergekit` installed and accessible on your `PATH` (see [Installation and Setup](#1.1)) [README.md:60-67]()
- At least one pair of compatible Hugging Face models (same architecture) to merge
- Sufficient disk space for the output model (roughly the size of one input model)
- Optional: a CUDA-capable GPU, or sufficient RAM to run on CPU [README.md:7-7]()

---

## Step 1: Write a YAML Configuration

A merge configuration is a YAML document that tells `mergekit` which models to combine, which method to use, and what parameters to apply [README.md:119-121]().

Below is a minimal example using the `linear` method — a simple weighted average of two models:

```yaml
merge_method: linear
dtype: bfloat16

models:
  - model: mistralai/Mistral-7B-v0.1
    parameters:
      weight: 0.5
  - model: mistralai/Mistral-7B-Instruct-v0.1
    parameters:
      weight: 0.5
```

Save this as `config.yml`.

**Key fields in this config:**

| Field | Description |
|---|---|
| `merge_method` | Algorithm to use. `linear` is a weighted sum. [README.md:123-123]() |
| `dtype` | Output tensor dtype. Common choices: `float16`, `bfloat16`, `float32`. [README.md:128-128]() |
| `models` | List of input models. Each entry has a `model` path and optional `parameters`. [README.md:125-125]() |
| `parameters.weight` | Per-model weight used by the `linear` method. [README.md:127-127]() |

For methods that require a base model (e.g., `task_arithmetic`, `ties`, `slerp`), add a `base_model` field [README.md:126-126]():

```yaml
merge_method: task_arithmetic
base_model: mistralai/Mistral-7B-v0.1
dtype: bfloat16

models:
  - model: mistralai/Mistral-7B-v0.1
  - model: mistralai/Mistral-7B-Instruct-v0.1
    parameters:
      weight: 1.0
```

Sources: [README.md:119-147](), [examples/linear.yml:1-12](), [examples/ties.yml:1-22]()

---

## Step 2: Run `mergekit-yaml`

The primary CLI entry point is `mergekit-yaml`. It accepts a config file path and an output directory [README.md:92-96]():

```sh
mergekit-yaml config.yml ./output-model [OPTIONS]
```

**Common options:**

| Flag | Effect |
|---|---|
| `--cuda` | Run merge on GPU (requires CUDA) [README.md:96-96]() |
| `--lazy-unpickle` | Load tensors on demand to reduce peak memory [README.md:96-96]() |
| `--low-cpu-memory` | Further reduce CPU memory use (slower) [notebook.ipynb:30-30]() |
| `--allow-crimes` | Bypass architecture compatibility checks [README.md:96-96]() |
| `--write-model-card` | Write a `README.md` to the output directory |

**Example with GPU acceleration:**

```sh
mergekit-yaml config.yml ./output-model --cuda --lazy-unpickle
```

**Example for CPU-only with low memory:**

```sh
mergekit-yaml config.yml ./output-model --lazy-unpickle --low-cpu-memory
```

Run `mergekit-yaml --help` for the full list of options [README.md:101-101]().

Sources: [README.md:92-101](), [notebook.ipynb:25-30](), [notebook.ipynb:51-61]()

---

## What Happens Internally

The following diagram traces the call path from the CLI command to the output files, mapping each step to the responsible code entity.

**Diagram: mergekit-yaml execution path**

```mermaid
flowchart TD
    CLI["mergekit-yaml config.yml ./output"]
    RunYaml["mergekit/scripts/run_yaml.py\nmain()"]
    ReadYAML["yaml.safe_load(config_source)"]
    Validate["mergekit/config.py\nMergeConfiguration.model_validate()"]
    RunMerge["mergekit/merge.py\nrun_merge()"]
    MergePlanner["mergekit/plan.py\nMergePlanner\nplan_to_disk()"]
    Executor["mergekit/graph.py\nExecutor"]
    Tasks["IO Tasks:\nLoadTensor, GatherTensors,\nTensorWriterTask, FinalizeModel"]
    Output["./output/\n  model.safetensors.index.json\n  config.json\n  tokenizer.*\n  README.md"]

    CLI --> RunYaml
    RunYaml --> ReadYAML
    ReadYAML --> Validate
    Validate --> RunMerge
    RunMerge --> MergePlanner
    MergePlanner --> Executor
    Executor --> Tasks
    Tasks --> Output
```

Sources: [README.md:92-99](), [notebook.ipynb:42-62](), [mergekit/card.py:140-185]()

---

## Step 3: Inspect the Output

After the merge completes, the output directory contains a complete Hugging Face-compatible model [README.md:99-99]():

```
output-model/
├── config.json                      # Model architecture config
├── tokenizer.json                   # Tokenizer
├── tokenizer_config.json
├── special_tokens_map.json
├── model.safetensors.index.json     # Shard index (for sharded models)
├── model-00001-of-00002.safetensors # Weight shards
├── model-00002-of-00002.safetensors
├── mergekit_config.yml              # Copy of your merge config
└── README.md                        # Auto-generated model card
```

The `README.md` is generated by `generate_card` in [mergekit/card.py:140-185]() and includes the merge method, models used, and the full YAML configuration used to produce it.

**Loading the merged model:**

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained("./output-model")
tokenizer = AutoTokenizer.from_pretrained("./output-model")
```

Sources: [mergekit/card.py:140-185](), [README.md:103-116]()

---

## Step 4: (Optional) Upload to Hugging Face Hub

```sh
huggingface-cli login   # requires a token with write permission
huggingface-cli upload your_username/my-merged-model ./output-model .
```

Sources: [README.md:103-116]()

---

## Configuration Structure Reference

The following diagram maps the top-level YAML fields to their corresponding Python classes in the configuration system.

**Diagram: YAML config fields → Python model classes**

```mermaid
flowchart LR
    YAML["config.yml"]

    subgraph "mergekit/config.py:MergeConfiguration"
        F1["merge_method: str"]
        F2["models: list[InputModelDefinition]"]
        F3["slices: list[OutputSliceDefinition]"]
        F4["base_model: ModelReference"]
        F5["parameters: dict"]
        F6["dtype: str"]
        F7["tokenizer_source: str"]
    end

    subgraph "mergekit/config.py:InputModelDefinition"
        M1["model: ModelPath"]
        M2["parameters: dict\n(weight, density, ...)"]
    end

    subgraph "mergekit/config.py:OutputSliceDefinition"
        S1["sources: list[InputSliceDefinition]"]
        S2["parameters: dict"]
    end

    subgraph "mergekit/config.py:InputSliceDefinition"
        IS1["model: str"]
        IS2["layer_range: tuple"]
        IS3["parameters: dict"]
    end

    YAML --> F1
    YAML --> F2
    YAML --> F3
    YAML --> F4
    YAML --> F5
    YAML --> F6
    YAML --> F7

    F2 --> M1
    F2 --> M2
    F3 --> S1
    F3 --> S2
    S1 --> IS1
    S1 --> IS2
    S1 --> IS3
```

> `models` and `slices` are mutually exclusive [README.md:124-125](). Use `models` for whole-model merges. Use `slices` for layer-level "frankenmerging" where you assemble a model from layers of different sources [README.md:53-53]().

Sources: [README.md:119-131](), [mergekit/config.py:13-13](), [examples/gradient-slerp.yml:1-20]()

---

## Common Configuration Patterns

### Two-model SLERP (spherical interpolation)

```yaml
merge_method: slerp
base_model: model-a
dtype: bfloat16

models:
  - model: model-a
  - model: model-b

parameters:
  t: 0.5   # 0.0 = model-a, 1.0 = model-b
```

### TIES merge (task arithmetic with sign consensus)

```yaml
merge_method: ties
base_model: base-model-path
dtype: bfloat16

models:
  - model: finetuned-model-a
    parameters:
      density: 0.5
      weight: 1.0
  - model: finetuned-model-b
    parameters:
      density: 0.5
      weight: 1.0

parameters:
  normalize: true
  int8_mask: true
```

### Layer slicing (frankenmerge)

```yaml
merge_method: passthrough
dtype: bfloat16

slices:
  - sources:
      - model: model-a
        layer_range: [0, 16]   # layers 0–15 from model-a
  - sources:
      - model: model-b
        layer_range: [16, 32]  # layers 16–31 from model-b
```

Sources: [examples/ties.yml:1-22](), [examples/gradient-slerp.yml:1-20](), [examples/linear.yml:1-12]()

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| `Architecture mismatch` error | Models have different layer counts or types | Use `--allow-crimes` or pick compatible models |
| OOM on GPU | Model too large for VRAM | Remove `--cuda` or use `--lazy-unpickle --low-cpu-memory` |
| Slow merge on CPU | Large model, no acceleration | Add `--lazy-unpickle`; consider a GPU |
| `README.md` missing info | Hugging Face detection failed | Check if paths are local or HF repo [mergekit/card.py:62-77]() |

---

## Next Steps

- **Full configuration reference**: [Configuration System](#2.1) — `MergeConfiguration`, `ParameterSetting`, and conditional parameters
- **All merge methods and parameters**: [Merge Methods](#3)
- **All CLI flags for `mergekit-yaml`**: [YAML-based Merging](#4.1)
- **Multi-GPU and performance tuning**: [Multi-GPU and Performance Tuning](#6.1)
- **Annotated example configs**: [Examples and Recipes](#6.2)
- **Uploading and Hugging Face integration**: [Integration with Hugging Face](#6.3)

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/common.py](mergekit/common.py)
- [mergekit/config.py](mergekit/config.py)
- [mergekit/graph.py](mergekit/graph.py)
- [mergekit/merge_methods/base.py](mergekit/merge_methods/base.py)

</details>



This page covers the foundational building blocks of MergeKit: the **configuration system**, **model references**, and the **task execution framework**. Together these three subsystems translate a user-supplied YAML merge configuration into a merged model on disk.

Detailed documentation for each subsystem is in the child pages:

| Child Page | Subsystem | Key Symbols |
|---|---|---|
| [Configuration System](#2.1) | YAML parsing and parameter evaluation | `MergeConfiguration`, `ConfigReader`, `ParameterSetting` |
| [ModelReference and Architecture](#2.2) | Model loading, LoRA merging, architecture info | `ModelReference`, `ModelPath`, `WeightInfo` |
| [Task Execution Framework](#2.3) | DAG scheduling and device management | `Task`, `Executor`, `TaskUniverse` |

## System Architecture Overview

MergeKit processes a YAML configuration through a layered pipeline. The central orchestration point is `run_merge()` in `mergekit/merge.py`, which coordinates configuration parsing, planning, DAG execution, and tensor IO.

**Layer map — module-level view**

```mermaid
flowchart TD
    subgraph "User Input"
        YAML["YAML config file"]
        OPT["MergeOptions"]
    end

    subgraph "mergekit/config.py"
        MC["MergeConfiguration"]
        CR["ConfigReader"]
    end

    subgraph "mergekit/common.py"
        MRef["ModelReference"]
        MPath["ModelPath"]
    end

    subgraph "mergekit/plan.py"
        MP["MergePlanner\n.plan_to_disk()"]
    end

    subgraph "mergekit/merge_methods/"
        MM["MergeMethod (ABC)\n.make_task()"]
    end

    subgraph "mergekit/graph.py"
        EX["Executor\n.run()"]
        T["Task (ABC)"]
        TU["TaskUniverse"]
    end

    subgraph "mergekit/io/"
        LC["LoaderCache"]
        LTL["LazyTensorLoader"]
        TW["TensorWriter"]
    end

    YAML --> MC
    OPT --> MC
    MC --> MRef
    MPath --> MRef
    MC --> MP
    MRef --> MP
    MP --> MM
    MM --> T
    T --> TU
    TU --> EX
    EX --> LC
    LC --> LTL
    EX --> TW
    CR --> MC
```

| Layer | Primary Module | Role |
|---|---|---|
| Configuration | `mergekit/config.py` | Parses YAML into `MergeConfiguration`; evaluates per-tensor parameters via `ConfigReader` |
| Model References | `mergekit/common.py` | Identifies and loads model files via `ModelReference` / `ModelPath` |
| Planning | `mergekit/plan.py` | Translates `MergeConfiguration` into a list of `Task` handles |
| Execution | `mergekit/graph.py` | Runs the `Task` DAG via `Executor`; manages device placement and memory |
| IO | `mergekit/io/` | Loads tensors lazily via `LazyTensorLoader`; writes sharded output via `TensorWriter` |

Sources: [mergekit/merge.py:30-88](), [mergekit/config.py:85-150]()

## Model References

Models in MergeKit are represented by the `ModelReference` class, which abstracts the details of loading and accessing models from various sources. It handles both local paths and Hugging Face Hub identifiers.

**`ModelReference` and `ModelPath` class structure**

```mermaid
classDiagram
    class ModelPath {
        +path: str
        +revision: Optional~str~
        +_unique_id() str
        +__str__() str
    }

    class ModelReference {
        +model: ModelPath
        +lora: Optional~ModelPath~
        +override_architecture: Optional~str~
        +merged(cache_dir, trust_remote_code, lora_merge_dtype) ModelReference
        +config(trust_remote_code) PretrainedConfig
        +local_path(cache_dir) str
        +tensor_index(cache_dir) ShardedTensorIndex
        +lazy_loader(cache_dir, lazy_unpickle) LazyTensorLoader
        +parse(value) ModelReference
    }

    ModelReference --> ModelPath : "model"
    ModelReference --> ModelPath : "lora (optional)"
```

A `ModelReference` encapsulates:
- A `ModelPath` containing a local directory or HuggingFace Hub ID, with an optional revision (e.g. `mistralai/Mistral-7B-v0.1@v0.1`) [mergekit/common.py:61-90]()
- An optional LoRA adapter path (separated by `+` in string form: `base_model+lora_path`) [mergekit/common.py:97-97]()
- Logic for merging LoRAs on-the-fly via PEFT before tensor access using the `merged()` method [mergekit/common.py:100-140]()

For details, see [ModelReference and Architecture](#2.2).

Sources: [mergekit/common.py:61-225]()

## Merge Configuration

`MergeConfiguration` encapsulates all settings required for a merge. It is typically parsed from a YAML file and defines the merge method, input models, and specific layer slices.

Key features:
- **Input Definitions**: Supports three ways to define inputs: `models` (whole model merge), `slices` (layer-by-layer selection), or `modules` (fine-grained block selection) [mergekit/config.py:85-122]().
- **Parameter Evaluation**: Parameters like `weight` or `density` can be scalars, gradients (lists), or conditional (applying only to specific tensors) [mergekit/config.py:16-23]().
- **Resolution**: The `ConfigReader` resolves these parameters at runtime for specific tensors based on the current merge context [mergekit/config.py:152-210]().

For details, see [Configuration System](#2.1).

Sources: [mergekit/config.py:14-264]()

## Task Execution Framework

MergeKit uses a task-based Directed Acyclic Graph (DAG) execution system to efficiently manage the merging process. This approach enables dependency tracking and aggressive memory management by evicting tensors as soon as they are no longer needed.

**Key classes in `mergekit/graph.py`**

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +arguments() Dict~str, Task~
        +execute(**kwargs) ValueT
        +priority() int
        +uses_accelerator() bool
    }

    class TaskUniverse {
        +tasks: List~Task~
        +task_to_index: Dict~Task, int~
        +add_task(task, recursive) TaskHandle
    }

    class TaskHandle {
        +_universe: TaskUniverse
        +_index: int
        +task() Task
    }

    class Executor {
        +math_device: torch.device
        +storage_device: torch.device
        +universe: TaskUniverse
        +run(quiet) Iterator~Tuple~Task, Any~~
    }

    Task <|-- "LoadTensor"
    Task <|-- "GatherTensors"
    Task <|-- "SaveTensor"
    TaskUniverse "1" --> "*" Task : "manages"
    Executor --> TaskUniverse : "executes"
```

Key responsibilities:
- `Task` (ABC): The atomic unit of work (e.g., loading a tensor, performing a weighted sum) [mergekit/graph.py:23-37]().
- `TaskUniverse`: Deduplicates tasks and stores the dependency structure [mergekit/graph.py:126-153]().
- `Executor`: Schedules and runs tasks, handling movement between CPU (`storage_device`) and GPU (`math_device`) [mergekit/graph.py:388-410]().

For details, see [Task Execution Framework](#2.3).

Sources: [mergekit/graph.py:23-546]()

## Merge Planning and Execution

`MergePlanner` translates a `MergeConfiguration` into a list of `TaskHandle` targets. The execution flow coordinates architecture detection, IO setup, and graph execution.

**`run_merge()` execution flow**

```mermaid
sequenceDiagram
    participant Caller
    participant run_merge as "run_merge()\nmerge.py"
    participant plan as "MergePlanner\nplan.py"
    participant ex as "Executor\ngraph.py"
    participant io as "TensorWriter\nio/writer.py"

    Caller->>run_merge: "MergeConfiguration, MergeOptions"
    run_merge->>plan: "plan_to_disk(out_path)"
    plan-->>run_merge: "List[TaskHandle] targets"
    run_merge->>ex: "Executor(targets).run()"
    ex->>io: "SaveTensor tasks write to disk"
    ex-->>run_merge: "Complete"
    run_merge->>Caller: "Finalized Model"
```

Sources: [mergekit/merge.py:30-153](), [mergekit/graph.py:388-410]()

## Merge Methods

Merge methods define the algorithm for combining model weights. All methods implement the `MergeMethod` abstract base class [mergekit/merge_methods/base.py:44-70](). They produce a `Task` that the execution framework can run, typically involving matrix operations on input tensors.

Sources: [mergekit/merge_methods/base.py:44-70]()

## Tokenizer and IO Systems

- **Tokenizer Handling**: MergeKit can build a merged tokenizer (union of vocabularies) or use a specific model's tokenizer as a source [mergekit/config.py:93-96]().
- **IO System**: Tensors are loaded via `LazyTensorLoader` [mergekit/common.py:185-191]() and written using `TensorWriter`, which handles sharding and safe serialization.

For details on IO and tokenization, see [Internal Architecture](#5).

Sources: [mergekit/common.py:32-32](), [mergekit/config.py:140-143]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/config.py](mergekit/config.py)
- [mergekit/merge_methods/base.py](mergekit/merge_methods/base.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)

</details>



This page documents the configuration data model and runtime parameter evaluation system used by MergeKit. It covers how YAML configuration files are parsed into Python objects and how parameter values are resolved at merge time given context such as the current tensor name and layer position.

For information on the CLI tool that consumes these configurations, see [YAML-based Merging](#4.1). For how `ModelReference` and model paths are handled, see [ModelReference and Architecture](#2.2). For tokenizer-specific configuration fields, see [Tokenizer System](#5.4).

---

## Overview

Every merge operation in MergeKit begins with a YAML document. That document is parsed into a `MergeConfiguration` object (defined in [mergekit/config.py:85-150]()). At merge time, a `ConfigReader` wraps that object and resolves parameter values with awareness of the current tensor, layer position, model, and slice context.

**Configuration lifecycle:**

```mermaid
flowchart LR
    yaml["YAML file"]
    load["yaml.safe_load()"]
    validate["MergeConfiguration.model_validate()"]
    config["MergeConfiguration"]
    reader["ConfigReader"]
    param["evaluate_setting()"]
    value["resolved parameter value"]

    yaml --> load --> validate --> config --> reader --> param --> value
```

Sources: [mergekit/config.py:85-150](), [mergekit/config.py:26-52]()

---

## Data Model

The configuration is represented as a hierarchy of Pydantic `BaseModel` classes. All classes live in [mergekit/config.py]().

### Class Hierarchy

```mermaid
classDiagram
    class MergeConfiguration {
        +merge_method: str
        +base_model: Optional[ModelReference]
        +dtype: Optional[str]
        +out_dtype: Optional[str]
        +tokenizer_source: Union[...]
        +tokenizer: Optional[TokenizerConfig]
        +chat_template: Optional[str]
        +parameters: Optional[Dict[str, ParameterSetting]]
        +models: Optional[List[InputModelDefinition]]
        +slices: Optional[List[OutputSliceDefinition]]
        +modules: Optional[Dict[str, OutputModuleDefinition]]
        +referenced_models() List[ModelReference]
        +to_yaml() str
    }

    class OutputSliceDefinition {
        +sources: List[InputSliceDefinition]
        +base_model: Optional[ModelReference]
        +residual_weight: Optional[float]
        +parameters: Optional[Dict[str, ParameterSetting]]
    }

    class InputSliceDefinition {
        +model: ModelReference
        +layer_range: Tuple[int, int]
        +parameters: Optional[Dict[str, ParameterSetting]]
    }

    class InputModelDefinition {
        +model: ModelReference
        +parameters: Optional[Dict[str, ParameterSetting]]
    }

    class OutputModuleDefinition {
        +slices: Optional[List[OutputSliceDefinition]]
        +models: Optional[List[InputModelDefinition]]
        +parameters: Optional[Dict[str, ParameterSetting]]
    }

    class ConditionalParameter {
        +value: ScalarOrGradient
        +filter: Optional[str]
    }

    class ConfigReader {
        +config: MergeConfiguration
        +t: float
        +tensor_name: Optional[str]
        +slice_out: Optional[OutputSliceDefinition]
        +module: Optional[OutputModuleDefinition]
        +base_model: ModelReference
        +parameter(name, model, default, required) Any
        +for_out_slice(slice) ConfigReader
        +for_tensor(tensor_name) ConfigReader
        +with_t(t) ConfigReader
        +for_module(module) ConfigReader
    }

    MergeConfiguration "1" --> "0..*" OutputSliceDefinition : slices
    MergeConfiguration "1" --> "0..*" InputModelDefinition : models
    MergeConfiguration "1" --> "0..*" OutputModuleDefinition : modules
    OutputSliceDefinition "1" --> "1..*" InputSliceDefinition : sources
    OutputModuleDefinition "1" --> "0..*" OutputSliceDefinition : slices
    OutputModuleDefinition "1" --> "0..*" InputModelDefinition : models
    ConfigReader --> MergeConfiguration : wraps
    ConfigReader --> OutputSliceDefinition : context
```

Sources: [mergekit/config.py:16-251]()

---

## MergeConfiguration

`MergeConfiguration` is the root object. It is validated from a parsed YAML dict using `MergeConfiguration.model_validate()`.

[mergekit/config.py:85-150]()

### Top-level fields

| Field | Type | Description |
|---|---|---|
| `merge_method` | `str` | The merge algorithm name (e.g. `"linear"`, `"ties"`, `"slerp"`) |
| `base_model` | `Optional[ModelReference]` | Reference to the base model, required by some methods |
| `dtype` | `Optional[str]` | Data type for loading tensors (e.g. `"bfloat16"`, `"float32"`) |
| `out_dtype` | `Optional[str]` | Override dtype for output tensors |
| `parameters` | `Optional[Dict[str, ParameterSetting]]` | Global catch-all parameters |
| `models` | `Optional[List[InputModelDefinition]]` | Whole-model input definitions |
| `slices` | `Optional[List[OutputSliceDefinition]]` | Layer-slice output definitions |
| `modules` | `Optional[Dict[str, OutputModuleDefinition]]` | Named module-level merge definitions |
| `tokenizer_source` | `Union["union", "base", ModelReference, None]` | Legacy tokenizer selection |
| `tokenizer` | `Optional[TokenizerConfig]` | Modern tokenizer configuration |
| `chat_template` | `Optional[str]` | Chat template override |

**Constraints enforced by validators:**
- Exactly one of `models`, `slices`, or `modules` must be set ([mergekit/config.py:124-137]()).
- `tokenizer_source` and `tokenizer` are mutually exclusive ([mergekit/config.py:139-143]()).

### Input modes: `models` vs `slices` vs `modules`

The `models` and `slices` fields are mutually exclusive at the top level. A config must use one or the other (or `modules` for module-level granularity).

```mermaid
flowchart TD
    root["MergeConfiguration"]
    m["models\n(List[InputModelDefinition])\nMerge full models"]
    s["slices\n(List[OutputSliceDefinition])\nMerge layer ranges"]
    mod["modules\n(Dict[str, OutputModuleDefinition])\nPer-module control"]

    root -->|"one of"| m
    root -->|"one of"| s
    root -->|"one of"| mod
```

Sources: [mergekit/config.py:85-137]()

---

## Parameter Settings

Parameters control merge behavior (e.g. `weight`, `density`, `t`). They can be scalars, gradient lists, or conditional values. The type alias is:

```python
ScalarOrGradient = Union[float, List[float]]
ParameterSetting = Union[ConditionalParameter, List[ConditionalParameter], ScalarOrGradient]
```

[mergekit/config.py:13-23]()

### `ConditionalParameter`

A `ConditionalParameter` pairs a value with an optional `filter` string. At evaluation time, if `filter` is a substring of the current tensor name (or is `None` / `"*"`), the value is used.

[mergekit/config.py:16-19]()

| Field | Type | Description |
|---|---|---|
| `value` | `ScalarOrGradient` | The actual value (scalar or gradient list) |
| `filter` | `Optional[str]` | Substring to match against tensor name; `None` matches all |

### Gradient Interpolation

When a `ParameterSetting` is a list of floats, `evaluate_setting` interpolates it based on the position `t` ∈ [0, 1], where `t` represents how far through the model's layers the current tensor is.

[mergekit/config.py:26-52]()

```mermaid
flowchart LR
    t["t: float\n(layer position 0..1)"]
    setting["ParameterSetting"]
    es["evaluate_setting(tensor_name, setting, t)"]
    result["resolved float value"]

    t --> es
    setting --> es
    es -->|"scalar"| result
    es -->|"gradient list → interpolate"| result
    es -->|"ConditionalParameter list → filter match"| result
```

### Parameter evaluation rules

`evaluate_setting` handles three cases:

| Input type | Behavior |
|---|---|
| `float` / `int` / `bool` / `str` | Returned directly |
| `List[float]` (all numeric) | Linearly interpolated at position `t` |
| `List[ConditionalParameter]` | First matching `filter` wins; value is recursively evaluated |

Sources: [mergekit/config.py:26-52]()

---

## Slice and Model Definitions

### `InputSliceDefinition`

Refers to a contiguous range of layers from one model.

[mergekit/config.py:55-58]()

| Field | Type | Description |
|---|---|---|
| `model` | `ModelReference` | The source model |
| `layer_range` | `Tuple[int, int]` | Inclusive start, exclusive end layer indices |
| `parameters` | `Optional[Dict[str, ParameterSetting]]` | Per-source-slice parameters (highest precedence) |

### `OutputSliceDefinition`

Specifies one output slice, assembled from one or more `InputSliceDefinition` sources.

[mergekit/config.py:66-70]()

| Field | Type | Description |
|---|---|---|
| `sources` | `List[InputSliceDefinition]` | Input slices to merge |
| `base_model` | `Optional[ModelReference]` | Slice-local base model override |
| `residual_weight` | `Optional[float]` | Residual weight for this slice |
| `parameters` | `Optional[Dict[str, ParameterSetting]]` | Per-output-slice parameters |

### `InputModelDefinition`

Used in `models` mode. References an entire model.

[mergekit/config.py:61-63]()

| Field | Type | Description |
|---|---|---|
| `model` | `ModelReference` | The source model |
| `parameters` | `Optional[Dict[str, ParameterSetting]]` | Per-model parameters |

### `OutputModuleDefinition`

Used in `modules` mode. Allows different merge strategies per named module.

[mergekit/config.py:73-82]()

| Field | Type | Description |
|---|---|---|
| `slices` | `Optional[List[OutputSliceDefinition]]` | Slice-based inputs for this module |
| `models` | `Optional[List[InputModelDefinition]]` | Model-based inputs for this module |
| `parameters` | `Optional[Dict[str, ParameterSetting]]` | Module-level parameters |

---

## Parameter Precedence

Parameters at more specific scopes override those at broader scopes. The resolution order, from highest to lowest precedence, is:

```mermaid
flowchart TD
    p1["slices[*].sources[*].parameters\n(InputSliceDefinition)"]
    p2["slices[*].parameters\n(OutputSliceDefinition)"]
    p3["modules[*].parameters\n(OutputModuleDefinition)"]
    p4["parameters\n(MergeConfiguration - global)"]

    p1 -->|"falls through to"| p2
    p2 -->|"falls through to"| p3
    p3 -->|"falls through to"| p4
```

This lookup is implemented in `ConfigReader.parameter()` at [mergekit/config.py:204-251]().

---

## ConfigReader

`ConfigReader` is a read-only view over a `MergeConfiguration` that carries evaluation context. It is the primary interface through which the merge planner and merge methods query configuration parameters.

[mergekit/config.py:152-251]()

### Context fields

| Field | Description |
|---|---|
| `config` | The underlying `MergeConfiguration` |
| `t` | Current layer position in [0, 1], used for gradient interpolation |
| `tensor_name` | Current tensor name, used for `ConditionalParameter` filter matching |
| `slice_out` | Current `OutputSliceDefinition` context |
| `module` | Current `OutputModuleDefinition` context |

### Factory methods

`ConfigReader` is designed to be composed by creating narrowed copies:

| Method | Description |
|---|---|
| `for_out_slice(slice)` | Returns a reader scoped to a specific output slice |
| `for_tensor(tensor_name)` | Returns a reader with tensor name context set |
| `with_t(t)` | Returns a reader with a new `t` value |
| `for_module(module)` | Returns a reader scoped to a specific module |

These are all pure operations — they return new `ConfigReader` instances without mutating the original.

### `parameter()` method

```python
ConfigReader.parameter(name, model=None, default=None, required=False) -> Any
```

Resolves a named parameter using the precedence chain above. If `model` is provided, it also checks the matching `InputSliceDefinition.parameters` entry. If `required=True` and no value is found, raises `RuntimeError`.

Sources: [mergekit/config.py:152-251]()

---

## ConfigYamlDumper

When serializing a `MergeConfiguration` back to YAML (e.g. for model cards or `to_yaml()`), MergeKit uses `ConfigYamlDumper`, a custom subclass of `yaml.Dumper`.

[mergekit/config.py:254-264]()

Its only customization: lists of all-numeric values are written in flow style (inline), while mixed or nested lists use block style. This keeps gradient parameter lists readable on a single line.

```yaml
# Flow style (numeric list) - ConfigYamlDumper output
parameters:
  weight: [0.3, 0.5, 0.7, 1.0]

# Block style (mixed content) stays block
```

The `MergeConfiguration.to_yaml()` method calls this via `yaml.dump(..., Dumper=ConfigYamlDumper)` at [mergekit/config.py:145-149]().

Sources: [mergekit/config.py:254-264]()

---

## Example YAML and Corresponding Objects

The following example shows a TIES merge using `slices` mode with per-source parameters:

```yaml
merge_method: ties
base_model: path/to/base
dtype: bfloat16
parameters:
  density: 0.5
  normalize: true
slices:
  - sources:
      - model: path/to/model_a
        layer_range: [0, 32]
        parameters:
          weight: 1.0
      - model: path/to/model_b
        layer_range: [0, 32]
        parameters:
          weight: 0.5
    parameters:
      density: 0.7
```

**Object mapping:**

```mermaid
flowchart LR
    subgraph "MergeConfiguration"
        mc_method["merge_method = 'ties'"]
        mc_base["base_model = ModelReference('path/to/base')"]
        mc_params["parameters = {density: 0.5, normalize: true}"]
    end

    subgraph "OutputSliceDefinition"
        osd_params["parameters = {density: 0.7}"]
    end

    subgraph "InputSliceDefinition_A"
        isd_a_model["model = ModelReference('path/to/model_a')"]
        isd_a_range["layer_range = (0, 32)"]
        isd_a_params["parameters = {weight: 1.0}"]
    end

    subgraph "InputSliceDefinition_B"
        isd_b_model["model = ModelReference('path/to/model_b')"]
        isd_b_range["layer_range = (0, 32)"]
        isd_b_params["parameters = {weight: 0.5}"]
    end

    mc_method --> osd_params
    osd_params --> isd_a_model
    osd_params --> isd_b_model
```

Sources: [mergekit/config.py:55-70](), [README.md:120-131]()

---

## Gradient Parameter Example

A `weight` parameter that ramps from 0.3 to 1.0 across layers can be expressed as a list:

```yaml
parameters:
  weight: [0.3, 0.5, 0.7, 1.0]
```

At evaluation, `evaluate_setting` linearly interpolates this list using `t`, the fractional position of the current layer in the model. For example, at `t=0.5` (halfway through the model), the value would be interpolated between the middle two entries.

A conditional parameter that applies different weights to attention vs feed-forward tensors:

```yaml
parameters:
  weight:
    - value: 1.0
      filter: "self_attn"
    - value: 0.5
      filter: "mlp"
    - value: 0.7
      filter: null
```

`evaluate_setting` tries each `ConditionalParameter` in order and returns the value of the first whose `filter` is a substring of the current tensor name.

Sources: [mergekit/config.py:26-52](), [README.md:132-147]()

---

# Page: ModelReference and Architecture

# ModelReference and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/_data/architectures/afmoe_partial.json](mergekit/_data/architectures/afmoe_partial.json)
- [mergekit/_data/architectures/gemma3vl.json](mergekit/_data/architectures/gemma3vl.json)
- [mergekit/_data/architectures/glm4moe.json](mergekit/_data/architectures/glm4moe.json)
- [mergekit/architecture/__init__.py](mergekit/architecture/__init__.py)
- [mergekit/architecture/auto.py](mergekit/architecture/auto.py)
- [mergekit/architecture/base.py](mergekit/architecture/base.py)
- [mergekit/architecture/json_definitions.py](mergekit/architecture/json_definitions.py)
- [mergekit/architecture/moe_defs.py](mergekit/architecture/moe_defs.py)
- [mergekit/common.py](mergekit/common.py)
- [mergekit/graph.py](mergekit/graph.py)
- [mergekit/io/lazy_tensor_loader.py](mergekit/io/lazy_tensor_loader.py)
- [mergekit/tokenizer/build.py](mergekit/tokenizer/build.py)

</details>



This page covers two closely related concerns: how MergeKit identifies and loads models (`ModelPath`, `ModelReference`, `LazyTensorLoader`, `ShardedTensorIndex`), and how it understands the internal structure of those models (`ModelArchitecture`, `ModuleArchitecture`, `WeightInfo`, and the JSON architecture definition system).

For details on how architecture information feeds into the merge planning and execution pipeline, see [MergePlanner and Execution](#5.2). For the IO system (`TensorWriter`, shard writing/reading), see [IO System and TensorWriter](#5.1).

---

## ModelPath and ModelReference

### ModelPath

`ModelPath` ([mergekit/common.py:61-88]()) is a frozen Pydantic model representing a single model location — either a Hugging Face Hub repo ID or a local filesystem path — with an optional revision.

| Field | Type | Description |
|---|---|---|
| `path` | `str` | HF Hub repo ID or local path |
| `revision` | `Optional[str]` | Git revision, branch, or tag |

**String format:** `path@revision` — the `@` separator is parsed by the `validate_string` model validator [mergekit/common.py:65-76](). Multiple `@` characters raise a `RuntimeError`.

```python
# These are equivalent:
ModelPath(path="meta-llama/Llama-3-8B", revision="main")
ModelPath.model_validate("meta-llama/Llama-3-8B@main")
```

---

### ModelReference

`ModelReference` ([mergekit/common.py:91-225]()) extends `ModelPath` to allow an optional LoRA adapter and an optional architecture override. It is the primary type used throughout the codebase to identify a model input.

| Field | Type | Description |
|---|---|---|
| `model` | `ModelPath` | Base model location |
| `lora` | `Optional[ModelPath]` | LoRA adapter location |
| `override_architecture` | `Optional[str]` | Force a specific architecture class name |

**String format:** `<model_path>(+<lora_path>)?` [mergekit/common.py:218-220]()  
Examples: `"mistralai/Mistral-7B-v0.1"`, `"mistralai/Mistral-7B-v0.1+my-lora-adapter"`

#### Key Methods

| Method | Signature | Description |
|---|---|---|
| `merged()` | `(cache_dir, trust_remote_code, lora_merge_dtype) → ModelReference` | Materializes LoRA into the base weights using `peft.PeftModel.merge_and_unload()` [mergekit/common.py:100-140](). Caches result under `cache_dir`. |
| `config()` | `(trust_remote_code) → PretrainedConfig` | Calls `AutoConfig.from_pretrained`. Applies `override_architecture` if set [mergekit/common.py:142-150](). |
| `local_path()` | `(cache_dir, ignore_lora) → str` | Returns local path; downloads from HF Hub via `snapshot_download` if not local [mergekit/common.py:152-180](). |
| `tensor_index()` | `(cache_dir) → ShardedTensorIndex` | Builds a tensor index from the local path [mergekit/common.py:182-183](). |
| `lazy_loader()` | `(cache_dir, lazy_unpickle) → LazyTensorLoader` | Constructs a `LazyTensorLoader` for on-demand tensor access [mergekit/common.py:185-191](). |

**LoRA merging flow:**

```mermaid
flowchart LR
    MR["ModelReference\n(model + lora)"]
    merged["merged()"]
    cache["cache_dir/\nmodel_id_lora_id/"]
    peft["peft.PeftModel\n.merge_and_unload()"]
    result["ModelReference\n(model only)"]

    MR --> merged
    merged -->|"lora is None"| result
    merged -->|"lora present"| cache
    cache -->|"not on disk"| peft
    peft --> cache
    cache --> result
```

Sources: [mergekit/common.py:91-226]()

---

## IO Abstractions: ShardedTensorIndex and LazyTensorLoader

These two classes ([mergekit/io/lazy_tensor_loader.py]()) sit between `ModelReference` and raw tensor data.

### ShardedTensorIndex

`ShardedTensorIndex` [mergekit/io/lazy_tensor_loader.py:27-104]() maps tensor names to the shard files that contain them.

| Field | Type | Description |
|---|---|---|
| `base_path` | `str` | Directory containing shard files |
| `is_safetensors` | `bool` | True for `.safetensors`, False for `.bin` |
| `tensor_paths` | `Dict[str, str]` | tensor name → shard filename |
| `shards` | `List[ShardInfo]` | List of shard metadata |

**Construction:**
- `ShardedTensorIndex.from_disk(base_path)` [mergekit/io/lazy_tensor_loader.py:34-80]() — reads `model.safetensors.index.json` or `pytorch_model.bin.index.json` if present; otherwise opens the single model file directly.
- `ShardedTensorIndex.from_file(file_path)` [mergekit/io/lazy_tensor_loader.py:82-103]() — opens a specific shard file.

### LazyTensorLoader

`LazyTensorLoader` ([mergekit/io/lazy_tensor_loader.py:106-159]()) provides thread-safe, on-demand tensor loading. It keeps at most one shard open at a time using `TensorLoader.get()`, swapping shards as needed [mergekit/io/lazy_tensor_loader.py:132-146]().

| Method | Description |
|---|---|
| `get_tensor(key, device, aliases, raise_on_missing)` | Returns the named tensor, loading the appropriate shard if necessary [mergekit/io/lazy_tensor_loader.py:118-148](). |
| `flush()` | Closes the currently cached shard [mergekit/io/lazy_tensor_loader.py:150-153](). |
| `from_disk(base_path, lazy_unpickle)` | Class method — constructs from a directory path [mergekit/io/lazy_tensor_loader.py:155-159](). |

The `lazy_unpickle` flag controls whether `.bin` (pickle-format) files are loaded using a lazy unpickler that avoids deserializing the full checkpoint at once.

**Relationship diagram:**

```mermaid
flowchart TD
    MR["ModelReference"]
    LP["local_path()"]
    STI["ShardedTensorIndex\n.from_disk()"]
    LTL["LazyTensorLoader"]
    SHARD["shard file\n(.safetensors or .bin)"]
    TENSOR["torch.Tensor"]

    MR --> LP
    LP --> STI
    STI --> LTL
    LTL -->|"get_tensor(key)"| SHARD
    SHARD --> TENSOR
```

Sources: [mergekit/common.py:182-191](), [mergekit/io/lazy_tensor_loader.py:20-159]()

---

## Architecture Info System

The architecture system answers the question: *what tensors does this model have, and what are they for?* This information drives merge planning, tokenizer alignment, and output model config generation.

All architecture types are defined under `mergekit/architecture/`.

### WeightInfo

`WeightInfo` ([mergekit/architecture/base.py:13-35]()) describes a single tensor in a model.

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Tensor name (may contain `${layer_index}` for layer templates) |
| `optional` | `bool` | If `True`, the tensor need not be present |
| `is_embed` | `bool` | True for embedding/lm-head weights (special handling during tokenizer merges) |
| `aliases` | `Tuple[str, ...]` | Alternative tensor names to search under |
| `tied_names` | `Tuple[str, ...]` | Names this weight may be tied to |

### ModuleArchitecture and ModelArchitecture

`ModuleArchitecture` ([mergekit/architecture/base.py:49-82]()) is an abstract base class. Concrete implementations enumerate tensor names for a single model module.

| Method | Returns | Description |
|---|---|---|
| `pre_weights(config)` | `List[WeightInfo]` | Weights before the layer stack (e.g., embeddings) |
| `post_weights(config)` | `List[WeightInfo]` | Weights after the layer stack (e.g., final norm, LM head) |
| `layer_weights(index, config)` | `List[WeightInfo]` | Per-layer weights at a specific layer index |
| `num_layers_config_key()` | `str` | Config attribute that stores the layer count (default: `"num_hidden_layers"`) |

`ModelArchitecture` ([mergekit/architecture/base.py:126-139]()) is a container holding one or more named modules:

| Field | Type | Description |
|---|---|---|
| `modules` | `Dict[str, ModuleDefinition]` | Named module definitions (usually just `"default"`) |
| `architectures` | `List[str]` | HF architecture class names |
| `expected_model_type` | `str` | HF `model_type` string |
| `vocab_size_config_key` | `Optional[str]` | Config key for vocabulary size |
| `tagalong_files` | `Optional[List[str]]` | Extra files to copy from the base model |

Sources: [mergekit/architecture/base.py:13-154]()

---

### JSON Architecture Definitions

For standard (non-MoE) models, architecture definitions are stored as JSON files under `mergekit/_data/architectures/`. Each file maps to one `JsonModuleArchitecture` instance loaded by `mergekit/architecture/json_definitions.py` into the `NAME_TO_ARCH` registry [mergekit/architecture/json_definitions.py:171-188]().

**JSON structure:**

| Key | Type | Description |
|---|---|---|
| `model_type` | `str` | Value of `config.model_type` |
| `architectures` | `List[str]` | HF architecture class names that this definition handles |
| `pre_weights` | `List[WeightInfo-like]` | Non-layered weights before the stack |
| `post_weights` | `List[WeightInfo-like]` | Non-layered weights after the stack |
| `layer_templates.weights` | `List[WeightInfo-like]` | Per-layer templates using `${layer_index}` [mergekit/architecture/json_definitions.py:115-136]() |
| `num_layers_config_key` | `str` | Config attribute for layer count |

**Example — `glm4moe.json` (partial):**
[mergekit/_data/architectures/glm4moe.json:1-77]() defines weights for `Glm4MoeForCausalLM`, including `model.embed_tokens.weight` as an embedding [mergekit/_data/architectures/glm4moe.json:6-11]().

Sources: [mergekit/architecture/json_definitions.py:23-189](), [mergekit/_data/architectures/glm4moe.json:1-77]()

---

### Architecture Lookup: arch_info_for_config

`arch_info_for_config(config)` ([mergekit/architecture/__init__.py:36-84]()) is the primary entry point for resolving a `PretrainedConfig` into a `ModelArchitecture`.

**Resolution order:**

```mermaid
flowchart TD
    CFG["PretrainedConfig"]
    ARCH["config.architectures[0]"]
    MOE_CHECK{"Is it a known\nMoE architecture?"}
    JSON_CHECK{"In NAME_TO_ARCH\n(json_definitions)?"}
    MULTI{"Multiple candidates?"}
    WARN["Log warning,\nreturn None"]
    MOE_BUILD["Build MoE-specific\nModuleArchitecture\n(e.g. MixtralModuleArchitecture)"]
    JSON_BUILD["Return ModelArchitecture\nfrom JSON definition"]
    MATCH{"Matches config.model_type?"}

    CFG --> ARCH
    ARCH --> MOE_CHECK
    MOE_CHECK -->|"yes"| MOE_BUILD
    MOE_CHECK -->|"no"| JSON_CHECK
    JSON_CHECK -->|"yes"| MULTI
    MULTI -->|"one candidate"| JSON_BUILD
    MULTI -->|"multiple"| MATCH
    MATCH -->|"yes"| JSON_BUILD
    MATCH -->|"no"| WARN
    JSON_CHECK -->|"no"| WARN
```

Sources: [mergekit/architecture/__init__.py:36-84]()

---

### Architecture Lookup: get_architecture_info

`get_architecture_info(config, options)` ([mergekit/architecture/__init__.py:87-108]()) is called at the start of a merge run to determine the architecture for the full set of input models.

1. Calls `arch_info_for_config` for each referenced model [mergekit/architecture/__init__.py:94-97]().
2. If all models have a known architecture, verifies they all match (unless `options.allow_crimes` is set), and returns the first [mergekit/architecture/__init__.py:98-105]().
3. If any model's architecture is unknown, falls back to `infer_architecture_info` [mergekit/architecture/__init__.py:108]().

---

### Architecture Inference: infer_architecture_info

`infer_architecture_info(models, base_model, options)` ([mergekit/architecture/auto.py:94-201]()) builds a `ModelArchitecture` dynamically from the actual tensor names in the model files.

**Algorithm:**

1. Load tensor names from all models via `get_model_tensor_names` [mergekit/architecture/auto.py:35-39]().
2. Load the base model with `transformers` (on `meta` device) to discover tied weights and ignored-on-save keys via `get_transformers_info` [mergekit/architecture/auto.py:42-90]().
3. Scan tensor names for the pattern `.\d+.` (layer index) to identify module prefixes and layer counts [mergekit/architecture/auto.py:117-130]().
4. Construct a `JsonModuleArchitecture` for each identified module [mergekit/architecture/auto.py:176-191]().

Sources: [mergekit/architecture/auto.py:35-201]()

---

### MoE Architecture Definitions

Standard JSON definitions cannot express architectures where the number of expert sub-tensors varies. These are handled by Python classes in `mergekit/architecture/moe_defs.py`:

| Class | `ARCHITECTURE_NAME` | Config field |
|---|---|---|
| `MixtralModuleArchitecture` [mergekit/architecture/moe_defs.py:19-59]() | `MixtralForCausalLM` | `num_local_experts` |
| `Qwen3MoeModuleArchitecture` [mergekit/architecture/moe_defs.py:65-103]() | `Qwen3MoeForCausalLM` | `num_experts` |
| `AfmoeModuleArchitecture` [mergekit/architecture/moe_defs.py:110-143]() | `AfmoeForCausalLM` | `num_experts` |
| `Glm4MoeModuleArchitecture` [mergekit/architecture/moe_defs.py:150-202]() | `Glm4MoeForCausalLM` | `n_routed_experts` |

`Glm4MoeModuleArchitecture` also handles the hybrid dense/sparse layer pattern: layers with index `< config.first_k_dense_replace` use standard dense layer weights [mergekit/architecture/moe_defs.py:175-176]().

---

## Full Lookup Flow Diagram

**Architecture resolution pipeline**

```mermaid
flowchart TD
    YAML["MergeConfiguration\n(YAML)"]
    REF["ModelReference list\nvia referenced_models()"]
    CONFIG["PretrainedConfig\nvia AutoConfig.from_pretrained"]
    GAI["get_architecture_info()\nmergekit/architecture/__init__.py"]
    AIFC["arch_info_for_config()\nmergekit/architecture/__init__.py"]
    N2A["NAME_TO_ARCH dict\njson_definitions.py"]
    MOEDEFS["MoE-specific classes\nmoe_defs.py"]
    IAI["infer_architecture_info()\nauto.py"]
    LTL["LazyTensorLoader\nlazy_tensor_loader.py"]
    STI["ShardedTensorIndex\nlazy_tensor_loader.py"]
    MA["ModelArchitecture"]
    PLAN["MergePlanner"]

    YAML --> REF
    REF --> CONFIG
    CONFIG --> GAI
    GAI --> AIFC
    AIFC -->|"known JSON arch"| N2A
    AIFC -->|"known MoE arch"| MOEDEFS
    N2A --> MA
    MOEDEFS --> MA
    GAI -->|"unknown arch"| IAI
    IAI --> LTL
    LTL --> STI
    IAI --> MA
    MA --> PLAN
```

Sources: [mergekit/architecture/__init__.py](), [mergekit/architecture/auto.py](), [mergekit/architecture/moe_defs.py](), [mergekit/common.py](), [mergekit/io/lazy_tensor_loader.py]()

---

# Page: Task Execution Framework

# Task Execution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/common.py](mergekit/common.py)
- [mergekit/graph.py](mergekit/graph.py)
- [mergekit/multigpu_executor.py](mergekit/multigpu_executor.py)
- [tests/test_graph.py](tests/test_graph.py)

</details>



This page covers the computational graph execution system in MergeKit, centered on `mergekit/graph.py`. It explains how individual operations are modeled as `Task` objects, how their dependencies are resolved into a DAG, and how the `Executor` schedules and runs them with device-aware memory management.

For how the task graph is *constructed* from a merge configuration, see the MergePlanner documentation ([5.2]()). For the multi-GPU execution variant, see [6.1]().

---

## Overview

MergeKit models every operation in a merge — loading tensors, applying merge methods, writing outputs — as a node in a directed acyclic graph (DAG). Tasks declare their inputs by returning other `Task` instances from `arguments()`. The `Executor` topologically sorts this graph, executes each node once, moves tensors between devices as needed, and evicts intermediate results as soon as they are no longer referenced.

**Key types:**

| Type | File | Role |
|---|---|---|
| `Task` | [mergekit/graph.py:23-124]() | Abstract base: one unit of computation |
| `TaskUniverse` | [mergekit/graph.py:126-201]() | Registry of all tasks and their dependency edges |
| `TaskHandle` | [mergekit/graph.py:202-276]() | Lightweight reference to a task inside a universe |
| `ExecutionSchedule` | [mergekit/graph.py:279-302]() | Topologically-sorted list + last-use indices |
| `build_schedule` | [mergekit/graph.py:305-382]() | Produces an `ExecutionSchedule` from target handles |
| `Executor` | [mergekit/graph.py:385-545]() | Runs the schedule, manages device placement |

Sources: [mergekit/graph.py:1-20]()

---

## The `Task` Abstract Class

Every operation is a subclass of `Task`, defined in [mergekit/graph.py:23-124](). `Task` extends both `pydantic.BaseModel` and `abc.ABC`, so each subclass is a frozen, hashable value object. Equality and hashing are derived from field values, meaning two `Task` instances with identical fields are considered the same node in the graph — this is what allows dependency deduplication.

**Required methods:**

| Method | Signature | Description |
|---|---|---|
| `arguments` | `() -> Dict[str, Task]` | Returns named dependencies. Keys become kwargs in `execute`. |
| `execute` | `(**kwargs) -> ValueT` | Runs the computation using resolved dependency values. |

**Optional overrides:**

| Method | Default | Description |
|---|---|---|
| `priority` | `0` | Higher values run earlier within topological constraints. |
| `group_label` | `None` | Hint for lexicographic scheduling — tasks with the same label are batched together when possible. |
| `uses_accelerator` | `False` | If `True`, input tensors are moved to `math_device` before `execute` is called. |
| `main_thread_only` | `False` | Restricts execution to the main thread (used by `MultiGPUExecutor`). |
| `duplicate_per_gpu` | `False` | Task should be replicated per GPU rather than shared. |

The generic parameter `ValueT` records the return type at the class level, e.g. `Task[torch.Tensor]` or `Task[None]`.

Sources: [mergekit/graph.py:23-124]()

---

## Task Graph Construction

**TaskUniverse** ([mergekit/graph.py:126-201]()) is a container that maintains a canonical list of all tasks and a mapping from tasks to integer indices. When a task is added via `add_task`, it recursively adds all its dependencies too. The universe deduplicates by value: if two different Python objects compare equal (same type, same field values), only one entry is created.

**TaskHandle** ([mergekit/graph.py:202-276]()) is a thin wrapper over `(TaskUniverse, int)`. It is cheap to hash and compare — hash is just the integer index — making it suitable for use in sets and dict keys during scheduling.

**Diagram: Task Graph Construction**

```mermaid
flowchart TD
    caller["Executor.__init__(targets)"]
    universe["TaskUniverse"]
    add["TaskUniverse.add_task(task, recursive=True)"]
    tasks_list["universe.tasks: List[Task]"]
    task_args["universe.task_arguments: Dict[int, Dict[str, int]]"]
    handle["TaskHandle(universe, index)"]

    caller -->|"constructs"| universe
    caller -->|"calls"| add
    add -->|"appends to"| tasks_list
    add -->|"populates"| task_args
    add -->|"returns"| handle
    add -->|"recurses on task.arguments()"| add
```

Sources: [mergekit/graph.py:126-201](), [mergekit/graph.py:407-441]()

---

## Scheduling

`build_schedule` ([mergekit/graph.py:305-382]()) accepts a list of target `TaskHandle`s and a dict of already-cached values, then:

1. Traverses the dependency graph from each target, building a directed edge list.
2. Constructs a `networkx.DiGraph` from those edges.
3. Calls `networkx.lexicographical_topological_sort` with a key function that sorts first by `group_label` (ascending), then by `-priority` (so higher priority comes first within a group).
4. Filters out already-cached tasks and a synthetic dummy root node.
5. Computes `last_use_index`: for each task handle, the index in the schedule where it is last consumed as a dependency.

The result is an `ExecutionSchedule` ([mergekit/graph.py:279-302]()) containing the ordered task list and the `last_use_index` map.

**Diagram: Schedule Build Flow**

```mermaid
flowchart LR
    targets["List[TaskHandle] targets"]
    cached["cached_values: Dict[TaskHandle, Any]"]
    explore["BFS over task.arguments()"]
    edges["List of (dep, task) edges"]
    digraph["networkx.DiGraph"]
    topo["lexicographical_topological_sort(key=group_label, -priority)"]
    last_use["last_use_index: Dict[TaskHandle, int]"]
    schedule["ExecutionSchedule(tasks, last_use_index)"]

    targets --> explore
    cached -->|"skip cached nodes"| explore
    explore --> edges
    edges --> digraph
    digraph --> topo
    topo --> schedule
    topo --> last_use
    last_use --> schedule
```

Sources: [mergekit/graph.py:305-382]()

---

## The `Executor`

`Executor` ([mergekit/graph.py:385-545]()) owns the full lifecycle of a merge execution.

**Constructor parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `targets` | `List[Task]` or `List[TaskHandle]` | — | The terminal nodes of the graph to execute |
| `math_device` | `torch.device` | `cpu` | Device where `uses_accelerator=True` tasks run |
| `storage_device` | `torch.device` | `cpu` | Device where intermediate results are stored |
| `cached_values` | `Dict[TaskHandle, Any]` | `None` | Pre-computed results to inject |

**Execution loop** (`_run` method, [mergekit/graph.py:442-503]()):

1. Iterates over `schedule.tasks` in order.
2. For each task, resolves argument values from the `values` dict.
3. If the task returns `uses_accelerator() == True`, moves all input tensors to `math_device` before calling `execute`.
4. Calls `task.execute(**arguments)`.
5. Moves the result to `storage_device` via `_move_tensors`.
6. Yields `(task_handle, result)` if the task is a target.
7. Evicts any entries from `values` whose `last_use_index` has been passed.

The public `run()` method wraps `_run()` and yields `(Task, Any)` pairs instead of `(TaskHandle, Any)`. The `execute()` method runs the schedule and discards all results (used for pure side-effect tasks like writing to disk).

**Diagram: Executor Run Loop**

```mermaid
sequenceDiagram
    participant caller as "caller"
    participant exec as "Executor"
    participant task as "Task.execute()"
    participant move as "_move_tensors()"

    caller->>exec: "run(quiet=False)"
    loop "for idx, task_handle in schedule.tasks"
        exec->>exec: "resolve arguments from values dict"
        alt "task.uses_accelerator()"
            exec->>move: "move inputs to math_device"
        end
        exec->>task: "execute(**arguments)"
        task-->>exec: "result"
        exec->>move: "move result to storage_device"
        exec->>exec: "evict expired entries from values"
        alt "task_handle in targets"
            exec-->>caller: "yield (task, result)"
        end
    end
```

Sources: [mergekit/graph.py:385-545]()

---

## Device Management

`_move_tensors` ([mergekit/graph.py:528-545]()) recursively walks `torch.Tensor`, `dict`, `list`, and `tuple` values, moving any tensors to the given device. The `non_blocking` flag is set to `True` automatically when the destination is a CUDA or XPU device.

The two-device model separates concerns:

| Device | Role | Controlled by |
|---|---|---|
| `math_device` | Where `uses_accelerator` tasks compute | `--device` / `options.device` |
| `storage_device` | Where intermediate tensors rest between tasks | `--low-cpu-memory` flag |

When `--low-cpu-memory` is set, `storage_device` typically equals `math_device` (e.g., GPU), keeping tensors on the GPU between steps. Otherwise, results are moved back to CPU after each task to conserve GPU memory.

Sources: [mergekit/graph.py:528-545]()

---

## Concrete Task Implementations

The merge pipeline uses a set of concrete `Task` subclasses to represent I/O and computation.

**Diagram: IO Task Hierarchy and Dependencies**

```mermaid
flowchart TD
    LoadTensor["LoadTensor\n(mergekit/io/tasks.py)\nmodel, tensor, dtype, device, optional"]
    GatherTensors["GatherTensors\n(mergekit/io/tasks.py)\nweight_info, dtype, device"]
    MergeTask["merge method Task\n(Task[Tensor])\nproduced by MergeMethod.make_task()"]
    TensorWriterTask["TensorWriterTask\n(mergekit/io/tasks.py)\nout_path, max_shard_size"]
    SaveTensor["SaveTensor\n(mergekit/io/tasks.py)\ntensor_name, clone, dtype"]
    FinalizeModel["FinalizeModel\n(mergekit/io/tasks.py)\ntensor_save_tasks, writer_task"]
    ReturnTensor["ReturnTensor\n(mergekit/io/tasks.py)\nweight_info, tensor_task, dtype"]

    LoadTensor -->|"per model"| GatherTensors
    GatherTensors --> MergeTask
    MergeTask --> SaveTensor
    TensorWriterTask --> SaveTensor
    TensorWriterTask --> FinalizeModel
    SaveTensor -->|"dependency chain"| FinalizeModel
    MergeTask --> ReturnTensor
```

Sources: [mergekit/graph.py:40-53](), [mergekit/graph.py:181-185]()

---

## Parallel Execution: MultiGPUExecutor

The `MultiGPUExecutor` ([mergekit/multigpu_executor.py:40-234]()) provides a parallelized alternative to the standard `Executor`. It analyzes the task graph to identify "islands" of tasks that can be executed independently across multiple GPUs.

**Key features:**
- **Task Partitioning**: Identifies `leading_main_handles` (must run on main thread before parallelization), `parallel_handles` (distributable), and `trailing_main_handles` (must run on main thread after). [mergekit/multigpu_executor.py:96-99]()
- **Island Assignment**: Uses `_assign_islands_to_gpus` to distribute connected components of the task graph to specific GPU workers. [mergekit/multigpu_executor.py:126]()
- **Worker Threads**: Spawns `_device_worker` threads per GPU to execute assigned tasks. [mergekit/multigpu_executor.py:172]()
- **Data Locality**: Respects `duplicate_per_gpu()` for tasks that are cheaper to recompute than transfer. [mergekit/multigpu_executor.py:93-95]()

Sources: [mergekit/multigpu_executor.py:40-130]()

---

## Memory Lifecycle

The `last_use_index` map enables deterministic eviction of intermediate results. After step `idx`, any entry in the `values` dict whose `last_use_index` is `<= idx` is deleted. For long tensor pipelines this ensures that loaded tensors are freed as soon as the merge task consuming them has completed, rather than accumulating until the graph finishes.

```
values dict after each step:
  step 0: {LoadTensor_A: tensor}
  step 1: {LoadTensor_A: tensor, LoadTensor_B: tensor}
  step 2: {GatherTensors: {A: t, B: t}}   ← LoadTensor_A, _B evicted
  step 3: {MergeTask: result}             ← GatherTensors evicted
  step 4: {}                              ← MergeTask evicted after SaveTensor
```

Sources: [mergekit/graph.py:457-501](), [mergekit/graph.py:367-378]()

---

## Testing

`tests/test_graph.py` contains the test suite for the graph module. It defines a `DummyTask` with configurable results and dependencies, then tests:

- Single task execution ([tests/test_graph.py:43-46]())
- Topological ordering with multi-level dependency chains ([tests/test_graph.py:111-124]())
- That shared dependencies are executed exactly once ([tests/test_graph.py:178-192]())
- Group label scheduling behavior ([tests/test_graph.py:127-149]())
- That circular dependencies raise errors ([tests/test_graph.py:194-209]())

Sources: [tests/test_graph.py:1-209]()

---

# Page: Merge Methods

# Merge Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/create_a_merge_method.md](docs/create_a_merge_method.md)
- [docs/merge_methods.md](docs/merge_methods.md)
- [mergekit/merge_methods/__init__.py](mergekit/merge_methods/__init__.py)
- [mergekit/merge_methods/easy_define.py](mergekit/merge_methods/easy_define.py)
- [mergekit/merge_methods/generalized_task_arithmetic.py](mergekit/merge_methods/generalized_task_arithmetic.py)
- [mergekit/merge_methods/karcher.py](mergekit/merge_methods/karcher.py)
- [mergekit/merge_methods/nearswap.py](mergekit/merge_methods/nearswap.py)
- [mergekit/merge_methods/ram.py](mergekit/merge_methods/ram.py)
- [mergekit/merge_methods/registry.py](mergekit/merge_methods/registry.py)
- [mergekit/sparsify.py](mergekit/sparsify.py)
- [tests/test_basic_merges.py](tests/test_basic_merges.py)
- [tests/test_sparsify.py](tests/test_sparsify.py)

</details>



This page documents the merge method system: the abstract `MergeMethod` interface, the `REGISTERED_MERGE_METHODS` registry, how a method is selected via YAML configuration, and a reference summary of all built-in methods.

For detailed parameter documentation and usage examples for each method, see the child pages:
- Linear and interpolation methods → [Linear and SLERP Methods](#3.1)
- Task arithmetic family → [Task Arithmetic Methods](#3.2)
- Model Stock, Karcher, Passthrough, SCE, RAM, Arcee Fusion → [Advanced Methods](#3.3)
- Sparsification internals → [Sparsification Techniques](#3.4)
- Adding your own method → [Creating Custom Merge Methods](#3.5)

---

## The `MergeMethod` Interface

Every merge strategy in MergeKit is an instance of a class that satisfies the `MergeMethod` abstract base class, defined in [mergekit/merge_methods/base.py]().

Each `MergeMethod` instance must implement:

| Method | Return Type | Purpose |
|---|---|---|
| `name()` | `str` | YAML key used in `merge_method:` field |
| `pretty_name()` | `Optional[str]` | Human-readable display name (model cards) |
| `reference_url()` | `Optional[str]` | Link to paper or reference source |
| `parameters()` | `List[ConfigParameterDef]` | Method-level parameters (applied globally) |
| `tensor_parameters()` | `List[ConfigParameterDef]` | Per-model parameters (applied per tensor) |
| `make_task(...)` | `Task` | Produces a DAG task node for this merge operation |

`ConfigParameterDef` specifies a parameter name, whether it is required, and a default value. The `make_task()` method receives resolved parameter values and returns a `Task` object that integrates into the execution graph (see [Task Execution Framework](#2.3)).

Sources: [mergekit/merge_methods/base.py](), [mergekit/merge_methods/karcher.py:63-107](), [mergekit/merge_methods/generalized_task_arithmetic.py:28-99]()

---

## The Registry

**Method lookup diagram:**

```mermaid
flowchart LR
    A["YAML: merge_method: ties"] --> B["MergeConfiguration.merge_method"]
    B --> C["mergekit.merge_methods.get(method_name)"]
    C --> D["REGISTERED_MERGE_METHODS dict"]
    D --> E["MergeMethod instance"]
    E --> F["MergeMethod.make_task(...)"]
    F --> G["Task node in DAG"]
```

Sources: [mergekit/merge_methods/__init__.py:15-18](), [mergekit/merge_methods/registry.py:103-105]()

### `STATIC_MERGE_METHODS` and `REGISTERED_MERGE_METHODS`

[mergekit/merge_methods/registry.py:20-101]() defines `STATIC_MERGE_METHODS`, a list of pre-constructed `MergeMethod` instances. These are converted into `REGISTERED_MERGE_METHODS`, a `Dict[str, MergeMethod]` keyed by `method.name()`.

```python
REGISTERED_MERGE_METHODS: Dict[str, MergeMethod] = {
    method.name(): method for method in STATIC_MERGE_METHODS
}
```

[mergekit/merge_methods/registry.py:103-105]()

### Decorator-Registered Methods

Several methods are registered via the `@merge_method` decorator defined in [mergekit/merge_methods/easy_define.py:26-31](). The decorator generates a `MergeMethod` subclass and inserts it into `REGISTERED_MERGE_METHODS` as a side effect of module import.

The `__init__.py` triggers these registrations explicitly:

```python
import mergekit.merge_methods.multislerp
import mergekit.merge_methods.nearswap
import mergekit.merge_methods.ram
import mergekit.merge_methods.sce
```

[mergekit/merge_methods/__init__.py:4-7]()

### `get()` Function

The `get()` function provides a single entry point for retrieving a method instance by name.

```python
def get(method: str) -> MergeMethod:
    if method in REGISTERED_MERGE_METHODS:
        return REGISTERED_MERGE_METHODS[method]
    raise RuntimeError(f"Unimplemented merge method {method}")
```

[mergekit/merge_methods/__init__.py:15-18]()

---

## Method Class Hierarchy

**Class hierarchy diagram:**

```mermaid
classDiagram
    class MergeMethod {
        <<abstract>>
        +name() str
        +pretty_name() Optional~str~
        +reference_url() Optional~str~
        +parameters() List~ConfigParameterDef~
        +tensor_parameters() List~ConfigParameterDef~
        +make_task(...) Task
    }
    class GeneralizedTaskArithmeticMerge {
        +consensus_method Optional~ConsensusMethod~
        +sparsification_method Optional~SparsificationMethod~
        +default_normalize bool
        +default_rescale bool
        +method_name str
    }
    class LinearMerge
    class SlerpMerge
    class NuSlerpMerge
    class PassthroughMerge
    class ModelStockMerge
    class ArceeFusionMerge
    class KarcherMerge

    MergeMethod <|-- LinearMerge
    MergeMethod <|-- SlerpMerge
    MergeMethod <|-- NuSlerpMerge
    MergeMethod <|-- PassthroughMerge
    MergeMethod <|-- ModelStockMerge
    MergeMethod <|-- ArceeFusionMerge
    MergeMethod <|-- KarcherMerge
    MergeMethod <|-- GeneralizedTaskArithmeticMerge
```

Sources: [mergekit/merge_methods/registry.py:20-101](), [mergekit/merge_methods/generalized_task_arithmetic.py:28-34](), [mergekit/merge_methods/karcher.py:63-72]()

Decorator-registered methods (`nearswap`, `sce`, `ram`, `multislerp`) also effectively subclass `MergeMethod`, though their class definitions are generated dynamically by the `pydantic.create_model` call in the decorator logic [mergekit/merge_methods/easy_define.py:171]().

---

## All Available Methods

| YAML `merge_method` | Implementation Class / Origin | Min Models | Base Model | Child Page |
|---|---|---|---|---|
| `linear` | `LinearMerge` | 2 | Not required | [Linear and SLERP Methods](#3.1) |
| `slerp` | `SlerpMerge` | 2 | Required | [Linear and SLERP Methods](#3.1) |
| `nuslerp` | `NuSlerpMerge` | 2 | Optional | [Linear and SLERP Methods](#3.1) |
| `multislerp` | `@merge_method` (multislerp.py) | 2 | Optional | [Linear and SLERP Methods](#3.1) |
| `task_arithmetic` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `ties` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `dare_ties` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `dare_linear` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `breadcrumbs` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `breadcrumbs_ties` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `della` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `della_linear` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `model_stock` | `ModelStockMerge` | 3 | Required | [Advanced Methods](#3.3) |
| `karcher` | `KarcherMerge` | 2 | Not required | [Advanced Methods](#3.3) |
| `passthrough` | `PassthroughMerge` | 1 | Not required | [Advanced Methods](#3.3) |
| `nearswap` | `@merge_method` (nearswap.py) | 2 | Required | [Advanced Methods](#3.3) |
| `sce` | `@merge_method` (sce.py) | 2 | Required | [Advanced Methods](#3.3) |
| `ram` | `@merge_method` (ram.py) | 2 | Required | [Advanced Methods](#3.3) |
| `arcee_fusion` | `ArceeFusionMerge` | 2 | Required | [Advanced Methods](#3.3) |

Sources: [mergekit/merge_methods/registry.py:20-101](), [mergekit/merge_methods/__init__.py:4-7](), [docs/merge_methods.md:5-25]()

---

## The `GeneralizedTaskArithmeticMerge` Framework

Eight of the registered methods share a single implementation: `GeneralizedTaskArithmeticMerge` [mergekit/merge_methods/generalized_task_arithmetic.py:28-34](). Each is a distinct frozen instance that varies in its configuration of consensus and sparsification:

| YAML name | `consensus_method` | `sparsification_method` | `default_normalize` | `default_rescale` |
|---|---|---|---|---|
| `task_arithmetic` | `None` | `None` | `False` | `False` |
| `ties` | `sum` | `magnitude` | `True` | `False` |
| `dare_ties` | `sum` | `random` | `False` | `True` |
| `dare_linear` | `None` | `random` | `False` | `True` |
| `breadcrumbs` | `None` | `magnitude_outliers` | `False` | `False` |
| `breadcrumbs_ties` | `sum` | `magnitude_outliers` | `False` | `False` |
| `della` | `sum` | `della_magprune` | `True` | `True` |
| `della_linear` | `None` | `della_magprune` | `False` | `True` |

Sources: [mergekit/merge_methods/registry.py:29-101]()

**Execution flow for `GTATask`:**

```mermaid
flowchart TD
    A["GTATask.execute()"] --> B["get_task_vectors()"]
    B --> C["Compute delta = model_tensor - base_tensor"]
    C --> D{"method.sparsification_method?"}
    D -- "None" --> F["Stack weighted deltas"]
    D -- "magnitude / random / etc" --> E["sparsify() from mergekit/sparsify.py"]
    E --> F
    F --> G{"method.consensus_method?"}
    G -- "None" --> H["Sum weighted deltas"]
    G -- "sum / count" --> I["get_mask(): sign consensus"]
    I --> H
    H --> J{"normalize?"}
    J -- "True" --> K["Divide by weight sum"]
    J -- "False" --> L["Apply lambda scaling"]
    K --> L
    L --> M["Return base + mixed_delta"]
```

Sources: [mergekit/merge_methods/generalized_task_arithmetic.py:119-184]()

### `ConsensusMethod` and `SparsificationMethod`

- **Consensus**: Defined in [mergekit/merge_methods/generalized_task_arithmetic.py:23-25](). `sum` is the standard TIES approach (majority sign weighted by magnitude).
- **Sparsification**: Defined in [mergekit/sparsify.py:10-14](). Methods include `magnitude` pruning, `random` (Bernoulli) pruning, and specialized variants like `della_magprune`.
- **Rescaling**: `RescaleNorm` [mergekit/sparsify.py:17-19]() allows the `sparsify()` function to restore the L1, L2, or Linf norm of the tensor after pruning.

---

## Selecting a Method in YAML

The `merge_method` field in a YAML configuration selects the method by its `name()` string. At runtime, the `MergeConfiguration` reader uses the registry to find the corresponding `MergeMethod` object.

```yaml
merge_method: ties
base_model: path/to/base
models:
  - model: path/to/model_a
    parameters:
      weight: 0.5
      density: 0.5
  - model: path/to/model_b
    parameters:
      weight: 0.5
      density: 0.5
```

The planner calls `MergeMethod.make_task()` for every weight in the model architecture, creating a `Task` that will eventually be executed by the `Executor` [mergekit/merge_methods/base.py:53-61]().

Sources: [mergekit/merge_methods/__init__.py:15-18](), [tests/test_basic_merges.py:171-179]()

---

# Page: Linear and SLERP Methods

# Linear and SLERP Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gradient-slerp.yml](examples/gradient-slerp.yml)
- [examples/linear.yml](examples/linear.yml)
- [examples/ties.yml](examples/ties.yml)
- [mergekit/merge_methods/linear.py](mergekit/merge_methods/linear.py)
- [mergekit/merge_methods/model_stock.py](mergekit/merge_methods/model_stock.py)
- [mergekit/merge_methods/multislerp.py](mergekit/merge_methods/multislerp.py)
- [mergekit/merge_methods/nuslerp.py](mergekit/merge_methods/nuslerp.py)
- [mergekit/merge_methods/passthrough.py](mergekit/merge_methods/passthrough.py)
- [mergekit/merge_methods/slerp.py](mergekit/merge_methods/slerp.py)

</details>



This page covers four merge methods that perform geometric interpolation of model weights: `linear`, `slerp`, `nuslerp`, and `multislerp`. These methods all operate by blending weight tensors directly without computing task vectors or applying sparsification. For task-vector-based methods (TIES, DARE, etc.), see [Task Arithmetic Methods](#3.2). For the Passthrough and Model Stock methods, see [Advanced Methods](#3.3).

---

## Overview

All four methods share the same integration point: they implement `MergeMethod` from [mergekit/merge_methods/base.py]() and are registered in the global method registry described in [Merge Methods](#3). Each method produces a `Task` subclass that receives gathered tensors and returns a merged tensor.

**Method summary:**

| Method name | Models supported | Key parameter(s) | Interpolation geometry |
|---|---|---|---|
| `linear` | Any number | `weight`, `normalize` | Euclidean weighted sum |
| `slerp` | Exactly 2 (base + 1) | `t` | Spherical arc (flat tensor) |
| `nuslerp` | Exactly 2 (+ optional base) | `weight`, `nuslerp_row_wise`, `nuslerp_flatten` | Spherical arc (row- or column-wise) |
| `multislerp` | Any number | `weight`, `normalize_weights` | Barycentric hypersphere interpolation |

---

## Linear Method

**File:** [mergekit/merge_methods/linear.py]()

### Classes

- `LinearMerge` — `MergeMethod` subclass, name `"linear"` [mergekit/merge_methods/linear.py:63-65]().
- `LinearMergeTask` — `Task[torch.Tensor]` that executes the weighted sum [mergekit/merge_methods/linear.py:20-24]().

### Algorithm

For each weight tensor, `LinearMergeTask.execute` [mergekit/merge_methods/linear.py:32-57]() does:

1. Collect tensors and their per-model `weight` parameters into parallel lists.
2. Call `rectify_embed_sizes` to align embedding dimensions when vocabulary sizes differ [mergekit/merge_methods/linear.py:40]().
3. Stack tensors along a new leading dimension [mergekit/merge_methods/linear.py:48]().
4. Compute the element-wise weighted sum: `res = (weights * tensors).sum(dim=0)` [mergekit/merge_methods/linear.py:53]().
5. If `normalize=True` (the default), divide by the total weight [mergekit/merge_methods/linear.py:54-55]().

When `normalize=True`, weights act as proportions and need not sum to 1.0 in the config. When `normalize=False`, the raw weighted sum is used—useful if weights already sum to 1 or when scaling magnitude is intentional.

### Parameters

| Scope | Name | Type | Default | Description |
|---|---|---|---|---|
| global | `normalize` | `bool` | `True` | Divide result by sum of weights [mergekit/merge_methods/linear.py:77]() |
| per-model | `weight` | `float` | *(required)* | Relative weight for this model [mergekit/merge_methods/linear.py:81]() |

### Example YAML

```yaml
merge_method: linear
models:
  - model: model_a
    parameters:
      weight: 0.6
  - model: model_b
    parameters:
      weight: 0.4
parameters:
  normalize: true
```

Sources: [mergekit/merge_methods/linear.py:1-98](), [examples/linear.yml:1-13]()

---

## SLERP Method

**File:** [mergekit/merge_methods/slerp.py]()

### Classes

- `SlerpMerge` — `MergeMethod` subclass, name `"slerp"` [mergekit/merge_methods/slerp.py:62-64]().
- `SlerpTask` — `Task[torch.Tensor]` that executes spherical interpolation [mergekit/merge_methods/slerp.py:21-25]().

### Algorithm

SLERP (Spherical Linear Interpolation) interpolates along the shortest arc of a hypersphere between two weight vectors. The `slerp` function [mergekit/merge_methods/slerp.py:100-157]() operates as follows:

1. Flatten both tensors and cast to `float32` numpy arrays [mergekit/merge_methods/slerp.py:121-126]().
2. Normalize both vectors to unit length [mergekit/merge_methods/slerp.py:133-134]().
3. Compute dot product of the normalized vectors [mergekit/merge_methods/slerp.py:137]().
4. If `|dot| > DOT_THRESHOLD` (0.9995), vectors are nearly colinear — fall back to `lerp` (linear interpolation) [mergekit/merge_methods/slerp.py:140-142]().
5. Otherwise:
   - Compute `theta_0 = arccos(dot)` [mergekit/merge_methods/slerp.py:145]().
   - Compute `s0 = sin(theta_0 - theta_t) / sin(theta_0)` and `s1 = sin(theta_t) / sin(theta_0)` [mergekit/merge_methods/slerp.py:153-154]().
   - Result = `s0 * v0_copy + s1 * v1_copy` [mergekit/merge_methods/slerp.py:155]().
6. Return result cast back to the original dtype and device [mergekit/merge_methods/slerp.py:157]().

`SlerpTask.execute` [mergekit/merge_methods/slerp.py:33-56]() enforces that exactly two models are present and that `base_model` is one of them.

### Parameters

| Scope | Name | Type | Default | Description |
|---|---|---|---|---|
| global | `t` | `float` | *(required)* | Interpolation factor (0.0 = base, 1.0 = other model) [mergekit/merge_methods/slerp.py:75]() |

### Example YAML

```yaml
merge_method: slerp
base_model: model_a
models:
  - model: model_a
  - model: model_b
parameters:
  t: 0.5
```

Sources: [mergekit/merge_methods/slerp.py:1-171](), [examples/gradient-slerp.yml:1-21]()

---

## NuSLERP Method

**File:** [mergekit/merge_methods/nuslerp.py]()

### Classes

- `NuSlerpMerge` — `MergeMethod` subclass, name `"nuslerp"` [mergekit/merge_methods/nuslerp.py:85-87]().
- `NuSlerpTask` — `Task[torch.Tensor]` that executes the interpolation [mergekit/merge_methods/nuslerp.py:21-27]().

### Algorithm

`NuSlerpTask.execute` [mergekit/merge_methods/nuslerp.py:35-82]() does:

1. If a base model is provided, extract and subtract its tensor from both inputs [mergekit/merge_methods/nuslerp.py:69-75]().
2. Derive `t` from per-model weights: `t = weights[1] / sum(weights)` [mergekit/merge_methods/nuslerp.py:61]().
3. Call `nuslerp(t, v0, v1, dim=..., flatten=...)`.

The `nuslerp` function [mergekit/merge_methods/nuslerp.py:130-165]() is a fully PyTorch-native SLERP that handles batched row- or column-wise operation:

- `flatten=True`: flattens the entire tensor to a 1D vector before slerping [mergekit/merge_methods/nuslerp.py:143-145]().
- `flatten=False, row_wise=True`: transposes to operate along dim=0 [mergekit/merge_methods/nuslerp.py:73]().
- `flatten=False, row_wise=False`: operates along dim=-1 [mergekit/merge_methods/nuslerp.py:73]().

For near-colinear vectors (per slice), it falls back to linear interpolation element-wise [mergekit/merge_methods/nuslerp.py:161]().

### Parameters

| Scope | Name | Type | Default | Description |
|---|---|---|---|---|
| global | `nuslerp_row_wise` | `bool` | `False` | Slerp per row (dim=0) rather than column [mergekit/merge_methods/nuslerp.py:96-98]|
| global | `nuslerp_flatten` | `bool` | `True` | Flatten tensor to 1D before slerping [mergekit/merge_methods/nuslerp.py:101-103]|
| per-model | `weight` | `float` | *(required)* | Weight for this model [mergekit/merge_methods/nuslerp.py:108]|

Sources: [mergekit/merge_methods/nuslerp.py:1-166]()

---

## Multi-SLERP Method

**File:** [mergekit/merge_methods/multislerp.py]()

### Definition

`multislerp` is defined using the `@merge_method` decorator [mergekit/merge_methods/multislerp.py:11-15](). It implements barycentric interpolation on a hypersphere.

### Algorithm

`multislerp` [mergekit/merge_methods/multislerp.py:16-99]() supports any number of input models:

1. Stack all tensors and optionally subtract `base_tensor` (offset mode) [mergekit/merge_methods/multislerp.py:46-48]().
2. Project to unit hypersphere: `unit_tensors = tensors_flat / (norms + eps)` [mergekit/merge_methods/multislerp.py:58]().
3. Compute the weighted mean of unit vectors: `mean = (unit_tensors * weights.view(-1, 1)).sum(0)` [mergekit/merge_methods/multislerp.py:60]().
4. Project each unit vector onto the tangent space at `mean` [mergekit/merge_methods/multislerp.py:80-81]().
5. Compute the weighted sum of tangent vectors [mergekit/merge_methods/multislerp.py:84]().
6. Map back to the sphere using the exponential map [mergekit/merge_methods/multislerp.py:88-90]().
7. Scale by the weighted average of the original norms [mergekit/merge_methods/multislerp.py:92-93]().

### Parameters

| Scope | Name | Type | Default | Description |
|---|---|---|---|---|
| global | `normalize_weights` | `bool` | `True` | Normalize weights to sum to 1.0 [mergekit/merge_methods/multislerp.py:20] |
| per-model | `weight` | `float` | *(required)* | Weight for this model [mergekit/merge_methods/multislerp.py:18] |

Sources: [mergekit/merge_methods/multislerp.py:1-99]()

---

## Code Entity Map

**Diagram: Method Names to Code Entities**

```mermaid
graph LR
  subgraph "YAML method names"
    L["\"linear\""]
    S["\"slerp\""]
    N["\"nuslerp\""]
    M["\"multislerp\""]
  end

  subgraph "mergekit/merge_methods/linear.py"
    LM["LinearMerge"]
    LT["LinearMergeTask"]
  end

  subgraph "mergekit/merge_methods/slerp.py"
    SM["SlerpMerge"]
    ST["SlerpTask"]
    SF["slerp()"]
    LF["lerp()"]
  end

  subgraph "mergekit/merge_methods/nuslerp.py"
    NM["NuSlerpMerge"]
    NT["NuSlerpTask"]
    NF["nuslerp()"]
  end

  subgraph "mergekit/merge_methods/multislerp.py"
    MF["multislerp()"]
  end

  L --> LM --> LT
  S --> SM --> ST --> SF
  SF --> LF
  N --> NM --> NT --> NF
  M --> MF
```

Sources: [mergekit/merge_methods/linear.py:63-97](), [mergekit/merge_methods/slerp.py:62-91](), [mergekit/merge_methods/nuslerp.py:85-127](), [mergekit/merge_methods/multislerp.py:11-15]()

---

## Interpolation Geometry Comparison

**Diagram: Interpolation strategies across methods**

```mermaid
graph TD
  subgraph "Euclidean"
    lin["linear\nresult = Σ(w_i * t_i) / Σw_i"]
  end

  subgraph "Spherical - flat tensor"
    sl["slerp\nsingle arc, global t\n(numpy, flat)"]
  end

  subgraph "Spherical - structured tensor"
    nu_flat["nuslerp\nnuslerp_flatten=True\n(PyTorch, 1D)"]
    nu_row["nuslerp\nnuslerp_row_wise=True\n(PyTorch, per row)"]
    nu_col["nuslerp\nnuslerp_flatten=False row_wise=False\n(PyTorch, per col)"]
  end

  subgraph "Hypersphere barycentric"
    ms["multislerp\ntangent-space blend\nN models"]
  end

  lin -->|"add more models"| lin
  sl -->|"exactly 2 models"| sl
  nu_flat --- nu_row
  nu_flat --- nu_col
  ms -->|"fallback when N=2 antipodal"| lin
  sl -->|"fallback when colinear"| lin
  nu_flat -->|"fallback when colinear per-slice"| lin
```

Sources: [mergekit/merge_methods/linear.py:48-56](), [mergekit/merge_methods/slerp.py:100-157](), [mergekit/merge_methods/nuslerp.py:130-165](), [mergekit/merge_methods/multislerp.py:42-99]()

---

## Execution Flow

**Diagram: Task graph for a linear/slerp merge**

```mermaid
flowchart LR
  LT1["LoadTensor\n(model_a, weight_name)"]
  LT2["LoadTensor\n(model_b, weight_name)"]
  GT["GatherTensors"]
  MT["LinearMergeTask\nor SlerpTask\nor NuSlerpTask\nor multislerp task"]
  SW["SaveTensor / TensorWriterTask"]

  LT1 --> GT
  LT2 --> GT
  GT --> MT
  MT --> SW
```

Sources: [mergekit/merge_methods/linear.py:29-31](), [mergekit/merge_methods/slerp.py:30-32](), [mergekit/merge_methods/nuslerp.py:32-34]()

---

# Page: Task Arithmetic Methods

# Task Arithmetic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/merge_methods/__init__.py](mergekit/merge_methods/__init__.py)
- [mergekit/merge_methods/generalized_task_arithmetic.py](mergekit/merge_methods/generalized_task_arithmetic.py)
- [mergekit/merge_methods/karcher.py](mergekit/merge_methods/karcher.py)
- [mergekit/merge_methods/nearswap.py](mergekit/merge_methods/nearswap.py)
- [mergekit/merge_methods/registry.py](mergekit/merge_methods/registry.py)
- [mergekit/sparsify.py](mergekit/sparsify.py)
- [tests/test_basic_merges.py](tests/test_basic_merges.py)
- [tests/test_sparsify.py](tests/test_sparsify.py)

</details>



This page documents the family of Task Arithmetic merge methods implemented in MergeKit. These methods are based on the concept of "task vectors" — the difference between fine-tuned models and their base model — and provide various techniques for combining these vectors effectively. For basic merging methods like Linear and SLERP, see page 3.1. For full details on the sparsification functions these methods use, see page 3.4.

## Overview of Task Arithmetic

Task Arithmetic is based on a simple but powerful idea: when a language model is fine-tuned from a base model for a specific task, the difference between the fine-tuned model and the base model represents the "task knowledge" learned during fine-tuning. These differences are called "task vectors."

By manipulating these task vectors (adding, scaling, masking), we can combine knowledge from multiple fine-tuned models while reducing interference between them.

### Concept Space to Code Space: Task Vectors
The following diagram maps the mathematical concept of task vectors to the internal MergeKit execution flow within `GeneralizedTaskArithmeticMerge`.

```mermaid
graph TD
    subgraph "Natural Language / Math Concept"
        A["Base Model"] 
        B["Fine-tuned Model 1"]
        C["Fine-tuned Model 2"]
        D["Task Vector 1"]
        E["Task Vector 2"]
    end
    
    subgraph "Code Entity Space (mergekit/merge_methods/generalized_task_arithmetic.py)"
        BaseT["base = tensors[base_model]"]
        ModelT1["tensors[model_1]"]
        ModelT2["tensors[model_2]"]
        
        Calc1["get_task_vectors() -> delta = x - base"]
        Calc2["get_task_vectors() -> delta = x - base"]
        
        BaseT --> Calc1
        ModelT1 --> Calc1
        BaseT --> Calc2
        ModelT2 --> Calc2
        
        Calc1 --> TVList["tvs: List[Dict]"]
        Calc2 --> TVList
        
        TVList --> GTATask_Exec["GTATask.execute()"]
    end
    
    A -.-> BaseT
    B -.-> ModelT1
    C -.-> ModelT2
    D -.-> Calc1
    E -.-> Calc2
```
Sources: [mergekit/merge_methods/generalized_task_arithmetic.py:190-227]()

## Generalized Task Arithmetic Framework

MergeKit implements Task Arithmetic methods through a unified framework called `GeneralizedTaskArithmeticMerge`. This provides common functionality while allowing for variations in how task vectors are processed and combined.

```mermaid
classDiagram
    class MergeMethod {
        <<interface>>
        +name()
        +pretty_name()
        +reference_url()
        +parameters()
        +tensor_parameters()
        +make_task()
    }
    
    class GeneralizedTaskArithmeticMerge {
        +consensus_method: ConsensusMethod
        +sparsification_method: SparsificationMethod
        +default_normalize: bool
        +default_rescale: bool
        +method_name: str
        +make_task()
    }
    
    class GTATask {
        +method: GeneralizedTaskArithmeticMerge
        +tensors: MergeTensorInput
        +base_model: ModelReference
        +tensor_parameters: ImmutableMap
        +execute()
    }
    
    MergeMethod <|-- GeneralizedTaskArithmeticMerge
    GeneralizedTaskArithmeticMerge --> GTATask: creates
    
    class ConsensusMethod {
        <<enum>>
        count
        sum
    }
    
    class SparsificationMethod {
        <<enum>>
        magnitude
        random
        magnitude_outliers
        della_magprune
    }
    
    GeneralizedTaskArithmeticMerge --> ConsensusMethod: uses
    GeneralizedTaskArithmeticMerge --> SparsificationMethod: uses
```

Sources: [mergekit/merge_methods/generalized_task_arithmetic.py:28-99](), [mergekit/merge_methods/__init__.py:7-10]()

The `GeneralizedTaskArithmeticMerge` class is parameterized at construction time (see `registry.py`) to produce each named method. The four axis of variation are:

1. **`consensus_method`** — Whether to apply sign-based filtering (`ConsensusMethod.sum`, `ConsensusMethod.count`, or `None`)
2. **`sparsification_method`** — Which pruning strategy to apply to task vectors (`SparsificationMethod.*` or `None`)
3. **`default_normalize`** — Whether to divide the combined delta by the sum of weights
4. **`default_rescale`** — Whether to restore the L1 norm of task vectors after sparsification

The `GTATask.execute()` method carries out the merge pipeline for a single tensor weight.

### Common Parameters

All GTA-based methods share the same parameter interface, split into global parameters (applied to the whole merge) and tensor parameters (per-model).

**Global parameters** (set under top-level `parameters:`):

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `int8_mask` | bool | Use `torch.int8` for sign consensus masks to reduce memory usage | `false` |
| `normalize` | bool | Divide combined delta by the sum of weights | Method-specific |
| `rescale` | bool | Rescale sparsified task vectors to preserve their L1 norm | Method-specific |
| `lambda` | float | Global scalar applied to the combined task vector before adding to base | `1.0` |

**Tensor parameters** (set per-model under `parameters:`):

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `weight` | float | Contribution weight for this model's task vector | Required |
| `density` | float | Fraction of task vector elements to retain after sparsification | `1.0` |
| `gamma` | float | Fraction of largest-magnitude elements to additionally remove (breadcrumbs only) | `0.01` |
| `epsilon` | float | Width of the probability band around `density` for DELLA's adaptive pruning | `0.15` |

Sources: [mergekit/merge_methods/generalized_task_arithmetic.py:48-79](), [mergekit/merge_methods/registry.py:1-105]()

## GTA Method Variants

All eight GTA-based methods are registered in `REGISTERED_MERGE_METHODS` via `STATIC_MERGE_METHODS` in `registry.py`. The table below shows how each is configured:

| Method Name | `consensus_method` | `sparsification_method` | `default_normalize` | `default_rescale` |
|---|---|---|---|---|
| `task_arithmetic` | None | None | `False` | `False` |
| `ties` | `sum` | `magnitude` | `True` | `False` |
| `dare_ties` | `sum` | `random` | `False` | `True` |
| `dare_linear` | None | `random` | `False` | `True` |
| `breadcrumbs` | None | `magnitude_outliers` | `False` | `False` |
| `breadcrumbs_ties` | `sum` | `magnitude_outliers` | `False` | `False` |
| `della` | `sum` | `della_magprune` | `True` | `True` |
| `della_linear` | None | `della_magprune` | `False` | `True` |

Sources: [mergekit/merge_methods/registry.py:29-101]()

### Basic Task Arithmetic

The original [Task Arithmetic](https://arxiv.org/abs/2212.04089) method simply computes a weighted sum of task vectors and adds it back to the base model. No sparsification or consensus mechanism is used.

Sources: [mergekit/merge_methods/registry.py:29-37]()

### TIES (Task Vectors with Interference Elimination via Sparsification)

[TIES](https://arxiv.org/abs/2306.01708) extends Task Arithmetic by:
1. Sparsifying task vectors using `SparsificationMethod.magnitude` to retain only the most significant changes.
2. Using a sign consensus algorithm (`ConsensusMethod.sum`) to eliminate interference between models.

Sources: [mergekit/merge_methods/registry.py:38-46](), [mergekit/merge_methods/generalized_task_arithmetic.py:163-172]()

### DARE (Drop And REscale)

[DARE](https://arxiv.org/abs/2311.03099) uses `SparsificationMethod.random` (Bernoulli sampling) to drop task vector elements and rescales the survivors to preserve the original L1 norm. 

- **`dare_ties`**: Applies DARE sparsification followed by TIES sign consensus.
- **`dare_linear`**: Applies DARE sparsification with no consensus step.

Sources: [mergekit/merge_methods/registry.py:47-64](), [mergekit/sparsify.py:119-135]()

### Breadcrumbs

[Model Breadcrumbs](https://arxiv.org/abs/2312.06795) uses `SparsificationMethod.magnitude_outliers`, which discards both the smallest values (noise) and the top `gamma` fraction of largest values (outliers).

- **`breadcrumbs`**: No consensus step.
- **`breadcrumbs_ties`**: Applies TIES sign consensus after sparsification.

Sources: [mergekit/merge_methods/registry.py:65-83](), [mergekit/sparsify.py:77-116]()

### DELLA (Drop and rEscaLe via mAgnitude)

[DELLA](https://arxiv.org/abs/2406.11617) uses `SparsificationMethod.della_magprune`, assigning retention probabilities based on magnitude rank within each row. 

- **`della`**: Applies TIES sign consensus after `della_magprune`, with `normalize` and `rescale` enabled by default.
- **`della_linear`**: No consensus step, `rescale` enabled by default.

Sources: [mergekit/merge_methods/registry.py:83-101](), [mergekit/sparsify.py:138-175]()

## Implementation Details

### Task Execution Process

When a Task Arithmetic merge is executed, `GTATask.execute` orchestrates the following flow:

```mermaid
flowchart LR
    A["Inputs:\n- Model Tensors\n- Base Tensor\n- Parameters"] --> B["get_task_vectors()"]
    
    subgraph "GTATask.execute()"
        B --> C{"Sparsification\nMethod?"}
        C -- "Yes" --> D["sparsify()\nMagnitude/Random/\nOutliers/DELLA"]
        C -- "No" --> E
        D --> E["Stack Task Vectors"]
        E --> F{"Consensus\nMethod?"}
        F -- "Yes" --> G["get_mask()\nSign Consensus"]
        F -- "No" --> H
        G --> H["Weight & Combine"]
        H --> I["Normalize\n(Optional)"]
        I --> J["Scale by lambda"]
    end
    
    J --> K["base_tensor + result"]
```

Sources: [mergekit/merge_methods/generalized_task_arithmetic.py:119-188]()

### Sign Consensus (`get_mask`)

The `get_mask` function implements the sign consensus step. It returns a boolean mask over the stacked weighted task vectors, keeping only elements whose sign agrees with the majority direction.

**`ConsensusMethod` values** (defined in `generalized_task_arithmetic.py`):

| Value | Behavior |
|---|---|
| `ConsensusMethod.sum` | Majority direction determined by the weighted sum of all deltas (`delta.sum(dim=0) >= 0`) |
| `ConsensusMethod.count` | Majority direction determined by a simple sign vote across models |

The `int8_mask` parameter allows the mask to be stored as `torch.int8` instead of the base model's `dtype` to save memory.

Sources: [mergekit/merge_methods/generalized_task_arithmetic.py:230-254]()

### Sparsification Logic (`mergekit/sparsify.py`)

The `sparsify()` function serves as the central entry point for pruning task vectors.

| Function | Logic | Code Pointer |
|---|---|---|
| `magnitude` | Retains top `density` percentage of elements by absolute value. | [mergekit/sparsify.py:56-75]() |
| `magnitude_outliers` | Removes `gamma` fraction of largest weights, then removes smallest weights to hit `density`. | [mergekit/sparsify.py:77-116]() |
| `bernoulli` | Randomly drops weights with probability `1 - density`. Used by DARE. | [mergekit/sparsify.py:119-135]() |
| `della_magprune` | Ranks magnitudes per row; probability of retention scales linearly with rank within `density ± epsilon`. | [mergekit/sparsify.py:138-175]() |

Sources: [mergekit/sparsify.py:178-199]()

## Other Arithmetic Methods

### NearSwap
`nearswap` is a specialized two-model merge method that calculates weights based on the absolute difference between the base and a target model. It is defined using the `@merge_method` decorator.

Sources: [mergekit/merge_methods/nearswap.py:11-31]()

### Karcher Mean
`karcher` implements the Riemannian (Karcher) mean algorithm. This provides a geometrically meaningful way to average points on a manifold, interpreting model weights as points on a hypersphere. It iteratively computes the mean using the `karcher_merge_tensors` utility.

Sources: [mergekit/merge_methods/karcher.py:20-107](), [mergekit/merge_methods/karcher.py:110-195]()

---

# Page: Advanced Methods

# Advanced Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/merge_methods/arcee_fusion.py](mergekit/merge_methods/arcee_fusion.py)
- [mergekit/merge_methods/karcher.py](mergekit/merge_methods/karcher.py)
- [mergekit/merge_methods/linear.py](mergekit/merge_methods/linear.py)
- [mergekit/merge_methods/model_stock.py](mergekit/merge_methods/model_stock.py)
- [mergekit/merge_methods/nearswap.py](mergekit/merge_methods/nearswap.py)
- [mergekit/merge_methods/passthrough.py](mergekit/merge_methods/passthrough.py)
- [mergekit/merge_methods/registry.py](mergekit/merge_methods/registry.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)
- [mergekit/merge_methods/slerp.py](mergekit/merge_methods/slerp.py)
- [tests/test_basic_merges.py](tests/test_basic_merges.py)

</details>



This page documents the advanced model merging techniques available in MergeKit that go beyond basic linear interpolation and SLERP. These methods provide more sophisticated approaches for specific use cases, offering enhancements or specialized behaviors when combining language models. For basic merging techniques, see [Linear and SLERP Methods](#3.1), and for task arithmetic methods, see [Task Arithmetic Methods](#3.2).

## Overview of Advanced Methods

MergeKit implements several advanced merge methods, ranging from geometric averaging to dynamic thresholding of task vectors:

1.  **NuSLERP** - A non-uniform variant of SLERP that provides more control over tensor interpolation.
2.  **Model Stock** - A technique for combining multiple models using angular relationships.
3.  **Passthrough** - A method for using tensors directly from a source model, optionally with scaling.
4.  **MultiSLERP** - An extension of SLERP that supports interpolating between multiple models.
5.  **Karcher Mean** - A Riemannian geodesic averaging method for merging weights on a manifold.
6.  **NearSwap** - A proximity-based swap method that weights weights based on their absolute difference.
7.  **SCE (Sign Consensus Evaluation)** - A method using importance weighting and sign consensus for task vectors.
8.  **Arcee Fusion** - A dynamic thresholding method using KL-divergence for importance scoring.

The following diagram shows how these advanced methods fit into MergeKit's merge method hierarchy:

```mermaid
classDiagram
    class MergeMethod {
        <<interface>>
        +name()
        +pretty_name()
        +reference_url()
        +parameters()
        +tensor_parameters()
        +make_task()
    }
    
    MergeMethod <|-- "Basic Methods"
    MergeMethod <|-- "Task Arithmetic"
    MergeMethod <|-- "Advanced Methods"
    
    class "Basic Methods" {
        LinearMerge
        SlerpMerge
    }
    
    class "Task Arithmetic" {
        GeneralizedTaskArithmeticMerge
        TIES
        DARE
        DELLA
    }
    
    class "Advanced Methods" {
        NuSlerpMerge
        ModelStockMerge
        PassthroughMerge
        KarcherMerge
        ArceeFusionMerge
        NearSwap (via easy_define)
        SCE (via easy_define)
    }
```

Sources: [mergekit/merge_methods/registry.py:20-101](), [mergekit/merge_methods/base.py:105-144]()

## Model Stock

Model Stock is an advanced merging technique based on the paper "[Model Stock: A Universal Weight Space for Language Models](https://arxiv.org/abs/2403.19522)". It creates an effective merged model by analyzing the angular relationships between the weight vectors of different models.

### Implementation and Workflow

The `ModelStockMerge` class requires at least three models: a base model and at least two other models [mergekit/merge_methods/model_stock.py:36-45](). It works by calculating the average of pairwise angles between model offsets from the base [mergekit/merge_methods/model_stock.py:67-79]().

```mermaid
flowchart TD
    A["Base Model (w_0) + Other Models (ws)"] --> B["Load and Rectify Tensors"]
    B --> C["Calculate Offset Vectors: w_i - w_0"]
    C --> D["Compute Pairwise Cosine Similarities"]
    D --> E["Average Cosine Similarities (cos_theta)"]
    E --> F["Calculate Interpolation Factor t"]
    F --> G["t = (N * cos_theta) / (1 + (N - 1) * cos_theta)"]
    G --> H["Compute Final Merged Weights"]
    H --> I["w_h = t * w_avg + (1 - t) * w_0"]
    I --> J["Output Tensor"]
```

### Parameters

Model Stock accepts the following parameter:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `filter_wise` | Boolean | `False` | When true, applies merging per-filter (treating biases as row vectors) rather than on flattened tensors [mergekit/merge_methods/model_stock.py:50-57](). |

Sources: [mergekit/merge_methods/model_stock.py:21-87](), [mergekit/merge_methods/model_stock.py:117-120]()

## Karcher Mean

The Karcher mean provides a geometrically meaningful way to average points on a manifold, which is particularly useful for merging model weights interpreted as points on a hypersphere [mergekit/merge_methods/karcher.py:21-27]().

### Implementation

Implemented in `KarcherMerge`, the algorithm iteratively computes the Riemannian mean. It projects unit vectors to a tangent space, performs interpolation, and projects back to the hypersphere [mergekit/merge_methods/karcher.py:161-189]().

```mermaid
flowchart TD
    A["Input Tensors"] --> B["Calculate Norms & Unit Vectors"]
    B --> C["Initial Guess: Weighted Arithmetic Mean"]
    C --> D{"Iterate (max_iter)"}
    D --> E["Compute Tangent Vectors (T) via arccos"]
    E --> F["Update u via cos/sin of norm_T"]
    F --> G{"Convergence / Tol?"}
    G -- No --> D
    G -- Yes --> H["Apply Global Weighted Scale"]
    H --> I["Output Tensor"]
```

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `max_iter` | Integer | `10` | Maximum iterations for the Karcher mean algorithm [mergekit/merge_methods/karcher.py:84](). |
| `tol` | Float | `1e-5` | Convergence tolerance [mergekit/merge_methods/karcher.py:85](). |

Sources: [mergekit/merge_methods/karcher.py:63-107](), [mergekit/merge_methods/karcher.py:110-195]()

## Passthrough

Passthrough forwards a single model's tensor to the output, optionally with scaling. This is used for "Frankenmerging" or selective layer scaling.

### Implementation

The `PassthroughMergeTask` expects exactly one tensor [mergekit/merge_methods/passthrough.py:26-27]().

```mermaid
flowchart LR
    A["Input Model"] --> B["PassthroughMergeTask.execute()"]
    B --> C{"scale parameter?"}
    C -- Yes --> D["tensor * scale"]
    C -- No --> E["tensor"]
    D --> F["Output"]
    E --> F
```

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `scale` | Float | `None` | A factor by which to scale the input tensor [mergekit/merge_methods/passthrough.py:49](). |

Sources: [mergekit/merge_methods/passthrough.py:18-37](), [mergekit/merge_methods/passthrough.py:40-60]()

## NearSwap

NearSwap is a specialized merge method that performs a weighted swap between a base tensor and a secondary tensor based on their absolute difference [mergekit/merge_methods/nearswap.py:11-15]().

### Algorithm
The weight is calculated as $weight = (t / |a - b|)$, clamped between 0 and 1. The result is $weight \times b + (1 - weight) \times a$ [mergekit/merge_methods/nearswap.py:28-30]().

Sources: [mergekit/merge_methods/nearswap.py:11-31]()

## Arcee Fusion

Arcee Fusion uses dynamic thresholding and KL-divergence to merge models by identifying "important" deltas between a base model and a target model [mergekit/merge_methods/arcee_fusion.py:110-120]().

### Workflow

1.  **Importance Scoring**: Computes $diff \times KL(p || q)$ where $p, q$ are softmax distributions of the weights [mergekit/merge_methods/arcee_fusion.py:100-107]().
2.  **Dynamic Thresholding**: Uses Interquartile Range (IQR) to set a threshold at $median + 1.5 \times IQR$ [mergekit/merge_methods/arcee_fusion.py:39-52]().
3.  **Fusion Mask**: Applies the threshold to the target model's delta from base [mergekit/merge_methods/arcee_fusion.py:89-96]().

Sources: [mergekit/merge_methods/arcee_fusion.py:60-98](), [mergekit/merge_methods/arcee_fusion.py:21-58]()

## SCE (Sign Consensus Evaluation)

SCE merges models using a combination of importance weighting (based on squared values) and sign consensus masking [mergekit/merge_methods/sce.py:14-18]().

### Implementation
- **sce_weight**: Weights task vectors by the mean of their squared values [mergekit/merge_methods/sce.py:47-53]().
- **sce_mask**: A top-k mask based on the variance of task vectors [mergekit/merge_methods/sce.py:55-72]().
- **Sign Consensus**: Uses `sign_consensus_mask` (from GTA) to resolve conflicts [mergekit/merge_methods/sce.py:34]().

Sources: [mergekit/merge_methods/sce.py:19-44]()

## NuSLERP and MultiSLERP

These methods extend Spherical Linear Interpolation to non-uniform or multi-model scenarios.

### NuSLERP
Provides `nuslerp_row_wise` and `nuslerp_flatten` parameters to control the geometry of the interpolation [mergekit/merge_methods/nuslerp.py:130-166]().

### MultiSLERP
Implements barycentric interpolation on a hypersphere for $N > 2$ models [mergekit/merge_methods/multislerp.py:11-99]().

Sources: [mergekit/merge_methods/nuslerp.py:21-84](), [mergekit/merge_methods/multislerp.py:11-99]()

---

# Page: Sparsification Techniques

# Sparsification Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/merge_methods/__init__.py](mergekit/merge_methods/__init__.py)
- [mergekit/merge_methods/generalized_task_arithmetic.py](mergekit/merge_methods/generalized_task_arithmetic.py)
- [mergekit/sparsify.py](mergekit/sparsify.py)
- [tests/test_sparsify.py](tests/test_sparsify.py)

</details>



## Overview

Sparsification selectively zeroes out elements of a task vector (the difference between a fine-tuned model and its base) before merging. This filters noise and focuses the merge on statistically significant weight changes. The techniques here are used exclusively within GTA-based merge methods (TIES, DARE, DELLA, breadcrumbs, etc.).

For information about the merge methods that consume these techniques, see page 3.2 (Task Arithmetic Methods).

Sources: [mergekit/sparsify.py:10-14](), [mergekit/merge_methods/generalized_task_arithmetic.py:28-35]()

## Sparsification Methods

MergeKit implements four distinct sparsification methods, each with different approaches to selecting which weights to retain:

**Module:** `mergekit/sparsify.py` — `SparsificationMethod` enum dispatch via `sparsify()`

```mermaid
flowchart TD
    sparsify["sparsify(tensor, density, method, gamma, epsilon, rescale_norm)"]
    
    sparsify -->|"SparsificationMethod.magnitude"| magnitude["magnitude(tensor, density, rescale_norm)"]
    sparsify -->|"SparsificationMethod.random"| bernoulli["bernoulli(tensor, density, rescale_norm)"]
    sparsify -->|"SparsificationMethod.magnitude_outliers"| magnitude_outliers["magnitude_outliers(tensor, density, rescale_norm, gamma)"]
    sparsify -->|"SparsificationMethod.della_magprune"| della_magprune["della_magprune(tensor, density, epsilon, rescale_norm)"]
    
    magnitude --> rmt["rescaled_masked_tensor(tensor, mask, norm)"]
    bernoulli --> rmt
    magnitude_outliers --> rmt
    della_magprune --> rmt
    
    rmt --> output["Sparsified Tensor"]
```

### Magnitude-Based Sparsification

The `magnitude` function retains only the weights with the largest absolute values:

1. Computes `k = int(density * tensor.numel())` [mergekit/sparsify.py:63]()
2. Sorts all elements by absolute value (descending) using `torch.argsort` [mergekit/sparsify.py:70]()
3. Keeps the top `k` elements; all others are zeroed [mergekit/sparsify.py:71]()

Raises `AssertionError` if `k == 0` (density too low to keep any weights). [mergekit/sparsify.py:65]()

Sources: [mergekit/sparsify.py:56-74]()

### Random Sparsification

The `random` method (`bernoulli` internally) applies element-wise random dropout:

1. Samples a mask from `Bernoulli(density)` — each weight is independently kept with probability `density` [mergekit/sparsify.py:131-133]()
2. Does not consider weight magnitudes.

**Note:** `torch.bernoulli` is not implemented for `float16` on CPU. The implementation upcasts to `float32` in that case before returning to the original dtype. [mergekit/sparsify.py:125-135]()

Sources: [mergekit/sparsify.py:119-135]()

### Magnitude Outliers Sparsification

The `magnitude_outliers` function removes both small and large-outlier weights:

1. Computes `n_top = int(gamma * num_elems)` (number of largest weights to drop) [mergekit/sparsify.py:98]()
2. Computes `n_bot = num_elems - target_n - n_top` (number of smallest to drop) [mergekit/sparsify.py:99]()
3. If `n_bot < 0` (target density is too aggressive to also drop outliers), `n_top` is reduced accordingly [mergekit/sparsify.py:101-105]()
4. Keeps the middle range of weights by absolute value using `indices[n_bot:-n_top]` [mergekit/sparsify.py:113]()

The `gamma` parameter (default `0.01`) is the fraction of the largest weights to remove as outliers. It is exposed as a per-tensor parameter when the method is `magnitude_outliers`. [mergekit/merge_methods/generalized_task_arithmetic.py:65-71]()

Sources: [mergekit/sparsify.py:77-116](), [mergekit/merge_methods/generalized_task_arithmetic.py:65-70]()

### DELLA Magnitude Pruning

The `della_magprune` function implements the probabilistic pruning from the DELLA paper. Instead of a hard cutoff, it assigns a keep-probability to each weight based on its rank within a row:

1. Computes per-row magnitude ranks (ascending) [mergekit/sparsify.py:165-166]()
2. Normalizes ranks to `[0, 1]` range: `rank_norm = ((ranks - min_ranks) / (max_ranks - min_ranks))` [mergekit/sparsify.py:170]()
3. Keep probability: `probs = (density - epsilon) + rank_norm * 2 * epsilon` [mergekit/sparsify.py:171]()
4. Samples a mask via `torch.bernoulli(probs)` [mergekit/sparsify.py:172]()

This means low-ranked (small) weights get probability `density - epsilon` and high-ranked (large) weights get `density + epsilon`. The `epsilon` parameter (default `0.15`) controls the spread of this probability gradient. [mergekit/merge_methods/generalized_task_arithmetic.py:72-78]()

**Constraint:** `density + epsilon` and `density - epsilon` must both be in `(0, 1)`, otherwise a `ValueError` is raised. [mergekit/sparsify.py:150-153]()

Sources: [mergekit/sparsify.py:138-175](), [mergekit/merge_methods/generalized_task_arithmetic.py:72-78]()

## Rescaling After Sparsification

After sparsification, tensors can be rescaled to maintain their original norm, which helps preserve the model's statistical properties:

**Function:** `rescaled_masked_tensor(tensor, mask, norm, eps=1e-7)` in `mergekit/sparsify.py` [mergekit/sparsify.py:23-28]()

```mermaid
flowchart LR
    tensor["Original Tensor"]
    mask["Sparsification Mask"]
    tensor --> apply["tensor * mask"]
    mask --> apply
    apply --> check{"norm is None?"}
    check -->|"Yes"| out["Return masked"]
    check -->|"No"| calc["Compute before_scale / after_scale"]
    calc --> scale["masked * (before_scale / after_scale)"]
    scale --> out2["Return rescaled"]
```

### Available Norms

The `RescaleNorm` enum defines three options. If `rescale_norm` is `None`, no rescaling is applied. [mergekit/sparsify.py:17-20]()

| `RescaleNorm` value | Metric computed | PyTorch expression |
|---|---|---|
| `l1` | Sum of absolute values | `tensor.abs().sum()` |
| `l2` | Euclidean norm | `tensor.norm()` |
| `linf` | Max absolute value | `tensor.abs().max()` |

The scale factor applied is `before_scale / after_scale`. If either is below `eps` (default `1e-7`), rescaling is skipped to avoid division by zero. [mergekit/sparsify.py:51-53]()

**In `GeneralizedTaskArithmeticMerge`:** when the `rescale` parameter is `True`, `rescale_norm` is set to `RescaleNorm.l1`. [mergekit/merge_methods/generalized_task_arithmetic.py:97]()

Sources: [mergekit/sparsify.py:17-21](), [mergekit/sparsify.py:23-53]()

## Integration with Merge Methods

Sparsification is primarily used within the `GeneralizedTaskArithmeticMerge` class, which serves as the base for several advanced merge methods:

**Files:** `mergekit/merge_methods/generalized_task_arithmetic.py`, `mergekit/sparsify.py`

```mermaid
classDiagram
    class GeneralizedTaskArithmeticMerge {
        +sparsification_method: Optional[SparsificationMethod]
        +consensus_method: Optional[ConsensusMethod]
        +default_normalize: bool
        +default_rescale: bool
        +tensor_parameters() List[ConfigParameterDef]
        +make_task(...) GTATask
    }

    class GTATask {
        +method: GeneralizedTaskArithmeticMerge
        +rescale_norm: Optional[RescaleNorm]
        +execute(tensors) torch.Tensor
    }

    class SparsificationMethod {
        <<enum>>
        magnitude
        random
        magnitude_outliers
        della_magprune
    }

    class RescaleNorm {
        <<enum>>
        l1
        l2
        linf
    }

    class sparsify {
        <<function>>
        tensor, density, method, gamma, epsilon, rescale_norm
    }

    GeneralizedTaskArithmeticMerge --> GTATask : "make_task() creates"
    GeneralizedTaskArithmeticMerge --> SparsificationMethod : "sparsification_method"
    GTATask --> sparsify : "calls per task vector"
    GTATask --> RescaleNorm : "rescale_norm"
    sparsify --> SparsificationMethod : "dispatches on"
```

### Implementation Details

Sparsification is applied inside `GTATask.execute()` after task vectors are computed by `get_task_vectors()`: [mergekit/merge_methods/generalized_task_arithmetic.py:125-150]()

1. `get_task_vectors()` computes per-model deltas (`x - base`) and collects per-tensor parameters (`density`, `gamma`, `epsilon`) into a list of dicts. [mergekit/merge_methods/generalized_task_arithmetic.py:190-227]()
2. If `method.sparsification_method` is set, `sparsify()` is called on each delta with the model's `density` and any method-specific kwargs (`gamma` or `epsilon`). [mergekit/merge_methods/generalized_task_arithmetic.py:135-150]()
3. Sparsified deltas are stacked, weighted, optionally sign-masked (TIES consensus), and summed to produce the final merge output. [mergekit/merge_methods/generalized_task_arithmetic.py:152-184]()

Sources: [mergekit/merge_methods/generalized_task_arithmetic.py:119-184](), [mergekit/merge_methods/generalized_task_arithmetic.py:190-227]()

## Usage in Configuration

Sparsification parameters are specified per-model (as tensor-level parameters) in the YAML config. The available parameters depend on which merge method is used:

| Parameter | Methods | Default | Description |
|---|---|---|---|
| `density` | all GTA methods | `1.0` | Fraction of task-vector elements to retain |
| `gamma` | `magnitude_outliers` only | `0.01` | Fraction of largest weights to remove as outliers |
| `epsilon` | `della_magprune` only | `0.15` | Half-width of the probability gradient around `density` |

**Example — DARE (magnitude) with per-model density:**

```yaml
merge_method: dare_ties
base_model: base
models:
  - model: model_a
    parameters:
      weight: 1.0
      density: 0.7     # retain 70% of task vector elements
  - model: model_b
    parameters:
      weight: 0.5
      density: 0.5
parameters:
  normalize: true
```

**Example — DELLA with epsilon:**

```yaml
merge_method: della
base_model: base
models:
  - model: model_a
    parameters:
      weight: 1.0
      density: 0.6
      epsilon: 0.1    # probability gradient ±0.1 around density
```

The sparsification method itself is determined by the `MergeMethod` instance (e.g., `TIES`, `DARE`, `DELLA`), not the config. Users control only `density` and method-specific tuning parameters.

Sources: [mergekit/merge_methods/generalized_task_arithmetic.py:60-79]()

## Technical Details

### Execution Flow

The following diagram illustrates how sparsification is applied during a merge operation:

```mermaid
sequenceDiagram
    participant User as "User Config"
    participant GTA as "GeneralizedTaskArithmeticMerge"
    participant Task as "GTATask"
    participant TVs as "get_task_vectors()"
    participant Sparsify as "sparsify()"
    
    User->>GTA: Configure merge
    GTA->>Task: make_task()
    Task->>TVs: Compute deltas (x - base)
    
    loop For each task vector info
        Task->>Sparsify: sparsify(delta, density, method, ...)
        Sparsify-->>Task: Return sparsified tensor
    end
    
    Task->>Task: Combine deltas (weighted sum/consensus)
    Task-->>User: Return merged tensor
```

### Performance Considerations

Sparsification can affect both the performance and quality of merged models:

1. **Computation Efficiency**:
   - Sparsification temporarily increases memory usage during the merge process.
   - The `magnitude` method requires sorting operations (`torch.argsort`) which can be expensive for very large tensors. [mergekit/sparsify.py:70]()
   - `della_magprune` performs per-row sorting and ranking. [mergekit/sparsify.py:165-166]()

2. **Model Quality**:
   - Higher density generally preserves more information but may include more noise.
   - Lower density is more aggressive in filtering but might lose important information.

Sources: [mergekit/sparsify.py:178-199](), [tests/test_sparsify.py:1-120]()

---

# Page: Creating Custom Merge Methods

# Creating Custom Merge Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/create_a_merge_method.md](docs/create_a_merge_method.md)
- [docs/merge_methods.md](docs/merge_methods.md)
- [mergekit/config.py](mergekit/config.py)
- [mergekit/merge_methods/base.py](mergekit/merge_methods/base.py)
- [mergekit/merge_methods/easy_define.py](mergekit/merge_methods/easy_define.py)
- [mergekit/merge_methods/ram.py](mergekit/merge_methods/ram.py)

</details>



This page explains how to implement new merge algorithms and register them with MergeKit so they can be selected by name in YAML configurations. It covers both the high-level `@merge_method` decorator API and the lower-level `MergeMethod` / `Task` class-based API.

For background on the configuration system and how parameters are resolved from YAML, see [Configuration System](#2.1). For the task graph execution system that underpins all merge methods, see [Task Execution Framework](#2.3). For documentation on the built-in merge methods themselves, see [Merge Methods](#3).

---

## How Merge Methods Fit Into the Pipeline

Every merge operation produces one output tensor per weight. When `MergePlanner` builds the task graph, it calls `MergeMethod.make_task()` once per weight, generating a `Task[torch.Tensor]` node. The executor resolves that task's declared dependencies, loads the required tensors from disk, and calls `Task.execute()`.

**Diagram: Merge method execution flow**

```mermaid
flowchart TD
    YAML["YAML config\n(merge_method: my_method)"] --> Registry["REGISTERED_MERGE_METHODS\n(mergekit/merge_methods/registry.py)"]
    Registry --> MM["MergeMethod instance\n(base.py: MergeMethod)"]
    MM -->|"make_task(output_weight, tensors, parameters, ...)"| MTask["Task[torch.Tensor]\n(graph.py: Task)"]
    MTask -->|"arguments()"| Deps["Dependency Tasks\n(e.g. GatherTensors)"]
    Deps --> Executor["Executor\n(graph.py: Executor)"]
    Executor -->|"execute(**resolved_deps)"| Result["torch.Tensor\n(written to output shard)"]
```

Sources: [mergekit/merge_methods/base.py:44-69](), [mergekit/merge_methods/easy_define.py:21-30]()

---

## Choosing an API

| Criterion | Decorator API | Class-based API |
|---|---|---|
| **Location** | `mergekit/merge_methods/easy_define.py` | `mergekit/merge_methods/base.py` |
| **Implementation style** | Single annotated function | `MergeMethod` + `Task` subclasses |
| **Parameter handling** | Automatic from type annotations | Manual via `parameters()` / `tensor_parameters()` |
| **Multi-stage computation** | Not supported | Supported (compose multiple `Task` nodes) |
| **Registration** | Automatic via decorator | Manual entry in `STATIC_MERGE_METHODS` |
| **Best for** | Most merge algorithms | Complex pipelines, custom dependency graphs |

Sources: [docs/create_a_merge_method.md:7-15]()

---

## Decorator API

### Signature Requirements

The `merge_method` decorator in [mergekit/merge_methods/easy_define.py:229-315]() wraps a plain Python function and generates both a `Task` subclass and a `MergeMethod` subclass automatically. The function must satisfy:

- A `tensors: List[torch.Tensor]` parameter is **required** [mergekit/merge_methods/easy_define.py:38-39]().
- The function must **return** a single `torch.Tensor`.
- All non-standard parameters must have type annotations [mergekit/merge_methods/easy_define.py:74-77]().

**Diagram: How function parameters map to MergeKit concepts**

```mermaid
flowchart LR
    subgraph "Function Signature"
        P1["tensors: List[torch.Tensor]"]
        P2["base_tensor: torch.Tensor\nor Optional[torch.Tensor]"]
        P3["weight: List[float]\nor List[int]"]
        P4["normalize: bool\nalpha: float\nstep: int"]
        P5["output_weight: WeightInfo"]
        P6["base_model: ModelReference"]
    end
    subgraph "MergeKit Concept"
        C1["Input tensors from all models\n(base model first if no base_tensor param)"]
        C2["Tensor from base_model\n(auto-populated by executor)"]
        C3["ConfigParameterDef in tensor_parameters()\nOne value per model from YAML"]
        C4["ConfigParameterDef in parameters()\nSingle global value from YAML"]
        C5["WeightInfo metadata\n(auto-populated)"]
        C6["ModelReference\n(auto-populated)"]
    end
    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4
    P5 --> C5
    P6 --> C6
```

Sources: [mergekit/merge_methods/easy_define.py:37-110](), [docs/create_a_merge_method.md:105-135]()

### Parameter Categories

| Type annotation | Category | YAML location | Notes |
|---|---|---|---|
| `List[torch.Tensor]` (named `tensors`) | Input tensors | N/A | Required; always present [mergekit/merge_methods/easy_define.py:38-39]() |
| `torch.Tensor` (named `base_tensor`) | Base tensor | N/A | Auto-populated; requires `base_model` in config [mergekit/merge_methods/easy_define.py:50-53]() |
| `Optional[torch.Tensor]` (named `base_tensor`) | Optional base tensor | N/A | Auto-populated; `None` if no `base_model` [mergekit/merge_methods/easy_define.py:54-62]() |
| `bool`, `float`, `int` | Scalar parameter | `parameters:` block | Global to the merge operation [mergekit/merge_methods/easy_define.py:78-89]() |
| `List[float]`, `List[int]` | Vector / tensor parameter | Per-model `parameters:` | One value per input model, collected in order [mergekit/merge_methods/easy_define.py:90-109]() |
| `WeightInfo` (named `output_weight`) | Weight metadata | N/A | Auto-populated by `make_task` [mergekit/merge_methods/easy_define.py:118]() |
| `ModelReference` (named `base_model`) | Base model reference | N/A | Auto-populated [mergekit/merge_methods/easy_define.py:113-116]() |

### Base Tensor Behavior

When your function **does not** include a `base_tensor` parameter, the base model's tensor is placed as the first element of `tensors` if a `base_model` is configured. When `base_tensor` is present, the base model's tensor is routed to `base_tensor` and is excluded from `tensors` [mergekit/merge_methods/easy_define.py:143-166]().

### Decorator Usage

```python
@merge_method(
    name="...",           # required: YAML key
    pretty_name="...",    # optional: used in model card
    reference_url="...",  # optional: used in model card
)
def my_merge_fn(tensors: List[torch.Tensor], ...) -> torch.Tensor:
    ...
```

Sources: [mergekit/merge_methods/easy_define.py:229-315]()

### Real Example: RAM Merge

The `ram` and `ramplus_tl` methods in [mergekit/merge_methods/ram.py:11-38]() demonstrate the decorator API with a `base_tensor: torch.Tensor` parameter (required base model) and scalar parameters (`epsilon`, `r`, `alpha`).

```python
@merge_method(name="ram", ...)
def ram_merge(
    tensors: List[torch.Tensor],   # non-base model tensors
    base_tensor: torch.Tensor,     # base model tensor (required)
    epsilon: float = 1e-5,         # scalar parameter
) -> torch.Tensor:
    ...
```

Sources: [mergekit/merge_methods/ram.py:11-38]()

The corresponding YAML:

```yaml
merge_method: ram
base_model: path/to/base
models:
  - model: path/to/model_a
  - model: path/to/model_b
parameters:
  epsilon: 1e-5
```

### Registration (Decorator API)

The decorator automatically calls `REGISTERED_MERGE_METHODS[name] = mm_cls()` at import time [mergekit/merge_methods/easy_define.py:225](). You must ensure the module containing your function is **imported** before any merge runs. The conventional place to add the import is `mergekit/merge_methods/__init__.py` [docs/create_a_merge_method.md:63]().

---

## Class-based API

Use this API when you need multi-stage computation, custom dependency graphs, or direct control over task scheduling [docs/create_a_merge_method.md:46-55]().

### Required Classes

You must implement two classes:

1. A `Task[torch.Tensor]` subclass — the unit of computation.
2. A `MergeMethod` subclass — the factory that creates task instances.

**Diagram: Class relationships in the class-based API**

```mermaid
classDiagram
    class MergeMethod {
        +name() str
        +pretty_name() Optional[str]
        +reference_url() Optional[str]
        +parameters() List[ConfigParameterDef]
        +tensor_parameters() List[ConfigParameterDef]
        +make_task(output_weight, tensors, parameters, tensor_parameters, base_model) Task
    }
    class Task {
        <<abstract>>
        +arguments() Dict[str, Task]
        +execute(**kwargs) T
        +priority() int
        +group_label() Optional[str]
        +uses_accelerator() bool
    }
    class ConfigParameterDef {
        +name: str
        +required: bool
        +default_value: Any
    }
    class MergeTensorInput {
        <<TypeAlias>>
        GatherTensors | PermutedEmbeddings | TensorDictWrapper
    }
    MergeMethod --> ConfigParameterDef : "declares via parameters()\nand tensor_parameters()"
    MergeMethod --> Task : "creates via make_task()"
    Task --> MergeTensorInput : "holds as gather_tensors field"
```

Sources: [mergekit/merge_methods/base.py:38-69](), [mergekit/merge_methods/easy_define.py:111-171]()

### `Task` Class Requirements

A `Task` subclass must be a Pydantic model (it inherits from `Task[T]` which is itself a Pydantic model):

| Method | Required | Purpose |
|---|---|---|
| `execute(**kwargs)` | Yes | Core merge logic; receives results of declared dependencies [mergekit/graph.py:28-31]() |
| `arguments()` | Yes | Returns `Dict[str, Task]`; declares dependency tasks [mergekit/graph.py:25-26]() |
| `priority()` | No | Influences execution order within a group; default 0 [mergekit/graph.py:33-34]() |
| `group_label()` | No | Batches tasks together for shard optimization [mergekit/graph.py:36-37]() |
| `uses_accelerator()` | No | Opt into GPU execution; default False [mergekit/graph.py:39-40]() |

The `gather_tensors` field of your task should be typed as `MergeTensorInput` [mergekit/merge_methods/base.py:33-35]() and listed in `arguments()` under the key `"tensors"`. Its resolved value in `execute()` will be a `Dict[ModelReference, torch.Tensor]`.

### `MergeMethod` Class Requirements

| Method | Required | Purpose |
|---|---|---|
| `name()` | Yes | Returns the string key used in `merge_method:` YAML field [mergekit/merge_methods/base.py:52]() |
| `make_task(...)` | Yes | Constructs and returns the task instance for one weight [mergekit/merge_methods/base.py:61-69]() |
| `parameters()` | No | Declares global `ConfigParameterDef` list [mergekit/merge_methods/base.py:48-49]() |
| `tensor_parameters()` | No | Declares per-model `ConfigParameterDef` list [mergekit/merge_methods/base.py:45-46]() |
| `pretty_name()` | No | Human-readable name for model cards [mergekit/merge_methods/base.py:54-55]() |
| `reference_url()` | No | Paper/doc URL for model cards [mergekit/merge_methods/base.py:57-58]() |

The `make_task` signature [mergekit/merge_methods/base.py:61-69]():

```python
def make_task(
    self,
    *,
    output_weight: WeightInfo,
    tensors: MergeTensorInput,
    parameters: ImmutableMap[str, Any],
    tensor_parameters: ImmutableMap[ModelReference, ImmutableMap[str, Any]],
    base_model: Optional[ModelReference],
) -> Task: ...
```

- `output_weight`: metadata (`WeightInfo`) for the weight tensor being computed.
- `tensors`: an opaque `MergeTensorInput` task; pass it through to your `Task` as `gather_tensors`.
- `parameters`: pre-resolved global parameters keyed by name.
- `tensor_parameters`: pre-resolved per-model parameters; keyed by `ModelReference`, then by parameter name.
- `base_model`: the base model reference from the config, or `None`.

### `ConfigParameterDef`

Defined in [mergekit/merge_methods/base.py:38-42]():

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Parameter name as it appears in YAML |
| `required` | `bool` | Raises at plan time if missing when `True` |
| `default_value` | `Any` | Used if parameter is absent from config |

### Registration (Class-based API)

Add an instance of your `MergeMethod` subclass to `STATIC_MERGE_METHODS` in `mergekit/merge_methods/registry.py` [mergekit/merge_methods/registry.py:21-22]().

---

## Internals: What the Decorator Generates

For transparency, the decorator dynamically constructs the same two-class structure as the class-based API. Understanding this helps when debugging.

**Diagram: What `@merge_method` generates at import time**

```mermaid
flowchart TD
    F["Your function\nmy_merge_fn(tensors, weight, normalize)"]
    subgraph "Generated by __merge_method()"
        TT["Task subclass\nMyMergeFnMergeTask\n(pydantic.create_model)"]
        MM["MergeMethod subclass\nMyMergeFnMergeMethod\n(type(...))"]
        TT_exec["execute() calls your function\nwith resolved tensors/params"]
        TT_args["arguments() returns\n{'tensors': self.gather_tensors}"]
        MM_mt["make_task() instantiates\nMyMergeFnMergeTask"]
        MM_p["parameters() / tensor_parameters()\nderived from type annotations"]
    end
    REG["REGISTERED_MERGE_METHODS[name]\n= MyMergeFnMergeMethod()"]

    F --> TT
    F --> MM
    TT --> TT_exec
    TT --> TT_args
    MM --> MM_mt
    MM --> MM_p
    MM --> REG
```

Sources: [mergekit/merge_methods/easy_define.py:111-226]()

The generated task class name follows the pattern `{TitleCaseName}MergeTask` and the method class name follows `{TitleCaseName}MergeMethod` [mergekit/merge_methods/easy_define.py:170-224]().

---

## Reference Implementations

| Method | File | API | Notable features |
|---|---|---|---|
| `ram`, `ramplus_tl` | `mergekit/merge_methods/ram.py` | Decorator | `base_tensor: torch.Tensor`, scalar params |
| `linear` | `mergekit/merge_methods/linear.py` | Class-based | Basic weighted sum |
| `task_arithmetic` | `mergekit/merge_methods/task_arithmetic.py` | Class-based | Multi-stage graph, `GeneralizedTaskArithmeticMerge` |

For a description of what each built-in method does, see [Linear and SLERP Methods](#3.1), [Task Arithmetic Methods](#3.2), and [Advanced Methods](#3.3).

---

## Quick Reference: Which API to Choose

```mermaid
flowchart TD
    Q1{"Does your merge fit\nin a single function call?"}
    Q2{"Do you need multiple\nsequential computations\nor custom sub-tasks?"}
    Q3{"Do you need raw access\nto WeightInfo or custom\nscheduling/grouping?"}
    DA["Use Decorator API\n@merge_method in easy_define.py"]
    CB["Use Class-based API\nMergeMethod + Task in base.py"]

    Q1 -->|Yes| DA
    Q1 -->|No| Q2
    Q2 -->|Yes| CB
    Q2 -->|No| Q3
    Q3 -->|Yes| CB
    Q3 -->|No| DA
```

Sources: [mergekit/merge_methods/base.py:44-69](), [mergekit/merge_methods/easy_define.py:229-315](), [docs/create_a_merge_method.md:7-15]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/io/tensor_writer.py](mergekit/io/tensor_writer.py)
- [mergekit/scripts/bakllama.py](mergekit/scripts/bakllama.py)
- [mergekit/scripts/layershuffle.py](mergekit/scripts/layershuffle.py)
- [mergekit/scripts/legacy.py](mergekit/scripts/legacy.py)
- [mergekit/scripts/run_yaml.py](mergekit/scripts/run_yaml.py)
- [pyproject.toml](pyproject.toml)

</details>



This page is an index of all CLI entrypoints shipped with `mergekit`. Each tool is registered as a script in [pyproject.toml:42-52]() and becomes available on the system `PATH` after `pip install`. The sub-pages linked from each entry document the full option sets, configuration formats, and underlying implementation details.

This page covers the entry points only. For the internal merge pipeline that these tools drive, see [Internal Architecture](#5). For the YAML configuration format accepted by most tools, see [Configuration System](#2.1).

---

## Entrypoint Registry

All CLI commands are declared in [pyproject.toml:42-52]() under `[project.scripts]`. Each maps a command name to a `module:function` pair inside `mergekit/scripts/`.

**Entrypoint map:**

| Command | Module | Entry Function | Detail Page |
|---|---|---|---|
| `mergekit-yaml` | `mergekit.scripts.run_yaml` | `main` | [YAML-based Merging](#4.1) |
| `mergekit-legacy` | `mergekit.scripts.legacy` | `main` | [Layer Shuffling and Legacy Tools](#4.2) |
| `mergekit-layershuffle` | `mergekit.scripts.layershuffle` | `main` | [Layer Shuffling and Legacy Tools](#4.2) |
| `bakllama` | `mergekit.scripts.bakllama` | `main` | [Layer Shuffling and Legacy Tools](#4.2) |
| `mergekit-moe` | `mergekit.scripts.moe` | `main` | [Mixture of Experts (MoE)](#4.5) |
| `mergekit-tokensurgeon` | `mergekit.scripts.tokensurgeon` | `main` | [Token Surgery](#4.3) |
| `mergekit-extract-lora` | `mergekit.scripts.extract_lora` | `main` | [LoRA Extraction](#4.4) |
| `mergekit-evolve` | `mergekit.scripts.evolve` | `main` | [Evolutionary Optimization](#4.6) |
| `mergekit-pytorch` | `mergekit.scripts.merge_raw_pytorch` | `main` | [Multi-Stage and Raw PyTorch Merging](#4.7) |
| `mergekit-multi` | `mergekit.scripts.multimerge` | `main` | [Multi-Stage and Raw PyTorch Merging](#4.7) |

Sources: [pyproject.toml:42-52]()

---

## Tool Overview

### Tool Dependency Diagram

This diagram shows how each CLI tool relates to the underlying subsystems it drives.

```mermaid
flowchart TD
    subgraph "CLI Entrypoints (mergekit/scripts/)"
        A["mergekit-yaml\n(run_yaml:main)"]
        B["mergekit-legacy\n(legacy:main)"]
        C["mergekit-layershuffle\n(layershuffle:main)"]
        D["bakllama\n(bakllama:main)"]
        E["mergekit-moe\n(moe:main)"]
        F["mergekit-tokensurgeon\n(tokensurgeon:main)"]
        G["mergekit-extract-lora\n(extract_lora:main)"]
        H["mergekit-evolve\n(evolve:main)"]
        I["mergekit-pytorch\n(merge_raw_pytorch:main)"]
        J["mergekit-multi\n(multimerge:main)"]
    end

    subgraph "Core Subsystems"
        K["MergeConfiguration\n(mergekit.config)"]
        L["run_merge\n(mergekit.merge)"]
        M["MoEMergeConfig\n(mergekit.moe)"]
        N["TokenSurgeon\n(mergekit.tokensurgeon)"]
        O["LoRA extraction\n(mergekit.scripts.extract_lora)"]
        P["EvolMergeConfiguration\n(mergekit.evo)"]
        Q["TensorWriter\n(mergekit.io.tensor_writer)"]
    end

    A --> K
    A --> L
    B --> K
    B --> L
    C --> L
    D --> K
    D --> L
    J --> K
    J --> L
    I --> Q
    E --> M
    F --> N
    G --> O
    H --> P
    H --> L
```

Sources: [mergekit/scripts/run_yaml.py:27-35](), [mergekit/scripts/legacy.py:111-128](), [mergekit/scripts/layershuffle.py:108-128](), [mergekit/scripts/bakllama.py:66-69](), [mergekit/io/tensor_writer.py:17-41]()

---

### Script-to-File Map

```mermaid
flowchart LR
    subgraph "pyproject.toml scripts"
        cmd1["mergekit-yaml"]
        cmd2["mergekit-legacy"]
        cmd3["mergekit-layershuffle"]
        cmd4["bakllama"]
        cmd5["mergekit-moe"]
        cmd6["mergekit-tokensurgeon"]
        cmd7["mergekit-extract-lora"]
        cmd8["mergekit-evolve"]
        cmd9["mergekit-pytorch"]
        cmd10["mergekit-multi"]
    end

    subgraph "mergekit/scripts/"
        f1["run_yaml.py"]
        f2["legacy.py"]
        f3["layershuffle.py"]
        f4["bakllama.py"]
        f5["moe.py"]
        f6["tokensurgeon.py"]
        f7["extract_lora.py"]
        f8["evolve.py"]
        f9["merge_raw_pytorch.py"]
        f10["multimerge.py"]
    end

    cmd1 --> f1
    cmd2 --> f2
    cmd3 --> f3
    cmd4 --> f4
    cmd5 --> f5
    cmd6 --> f6
    cmd7 --> f7
    cmd8 --> f8
    cmd9 --> f9
    cmd10 --> f10
```

Sources: [pyproject.toml:42-52]()

---

## Tool Summaries

### `mergekit-yaml` — Primary Merge Runner

The primary entry point for all standard merges. Accepts a YAML configuration file and an output directory. Drives the full merge pipeline through `run_merge` [mergekit/scripts/run_yaml.py:30-35]().

```sh
mergekit-yaml path/to/config.yml ./output-model-directory [--cuda] [--lazy-unpickle] [...]
```

Key flags: `--cuda`, `--device`, `--lazy-unpickle`, `--low-cpu-memory`, `--out-shard-size`, `--safe-serialization`, `--write-model-card`. See [YAML-based Merging](#4.1) for full documentation.

---

### `mergekit-legacy` — Legacy Argument Format

Accepts merge parameters as CLI flags rather than a YAML file. Intended for backward compatibility with older scripts. Internally builds a `MergeConfiguration` [mergekit/scripts/legacy.py:111-117]() from flags and delegates to the same `run_merge` function. See [Layer Shuffling and Legacy Tools](#4.2).

---

### `mergekit-layershuffle` — Layer Shuffling

Assembles a new model by selecting and reordering layers from one or more source models. Supports random and manual layer selection. Internally uses the `passthrough` merge method on layer slices [mergekit/scripts/layershuffle.py:108-110](). See [Layer Shuffling and Legacy Tools](#4.2).

---

### `bakllama` — BaKLLaMA-format Merge

Parses a `BakllamaConfig` [mergekit/scripts/bakllama.py:26-30]() YAML format (distinct from the standard `MergeConfiguration`) to produce franken-merged models. A legacy tool predating the current YAML configuration system. See [Layer Shuffling and Legacy Tools](#4.2).

---

### `mergekit-tokensurgeon` — Tokenizer Transplantation

Transplants a tokenizer from one model onto another, producing an approximated embedding matrix for any new vocabulary tokens. Useful for producing cross-tokenizer draft models (e.g., for speculative decoding). See [Token Surgery](#4.3) for all approximation methods and options.

---

### `mergekit-extract-lora` — LoRA Extraction

Performs SVD-based low-rank decomposition to extract a PEFT-compatible LoRA adapter from the difference between a fine-tuned model and its base. Writes a standard `adapter_config.json`. See [LoRA Extraction](#4.4).

```sh
mergekit-extract-lora --model finetuned_model --base-model base_model --out-path output_path [--max-rank N]
```

---

### `mergekit-moe` — Mixture of Experts Upcycling

Merges multiple dense models into a sparse Mixture-of-Experts architecture. Supports `MoEMergeConfig` YAML with `base_model`, `expert_model` entries, and `gate_mode` selection. Output formats include Mixtral and Qwen MoE variants. See [Mixture of Experts (MoE)](#4.5).

---

### `mergekit-evolve` — Evolutionary Merge Optimization

Uses CMA-ES to search for optimal merge hyperparameters against a benchmark task. Accepts `EvolMergeConfiguration` YAML with `ModelGenomeDefinition` and `TaskConfiguration`. Supports Ray-distributed evaluation and Weights & Biases logging. Requires the `evolve` optional dependency group [pyproject.toml:35](). See [Evolutionary Optimization](#4.6).

Install extras:
```sh
pip install mergekit[evolve]
```

---

### `mergekit-multi` — Multi-Stage Merging

Accepts a single YAML file containing multiple merge configurations. Later stages can reference outputs of earlier stages as inputs, enabling complex chained workflows. See [Multi-Stage and Raw PyTorch Merging](#4.7).

---

### `mergekit-pytorch` — Raw PyTorch Checkpoint Merging

Applies mergekit merge algorithms directly to `.pt` or `.safetensors` checkpoints without requiring Hugging Face Transformers model structure. Does not support layer slicing or tokenizer configuration. Uses `TensorWriter` [mergekit/io/tensor_writer.py:17]() for output. See [Multi-Stage and Raw PyTorch Merging](#4.7).

```sh
mergekit-pytorch path/to/raw_config.yml ./output_dir [options]
```

---

## Optional Dependencies

Some tools require extras beyond the base install:

| Tool | Required Extra | Install Command |
|---|---|---|
| `mergekit-evolve` | `evolve` (`ray`, `cma`, `lm_eval`, `wandb`) | `pip install mergekit[evolve]` |
| `mergekit-evolve` (vLLM eval) | `vllm` | `pip install mergekit[vllm]` |

Sources: [pyproject.toml:32-36]()

---

# Page: YAML-based Merging

# YAML-based Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/merge.py](mergekit/merge.py)
- [mergekit/options.py](mergekit/options.py)
- [mergekit/scripts/bakllama.py](mergekit/scripts/bakllama.py)
- [mergekit/scripts/layershuffle.py](mergekit/scripts/layershuffle.py)
- [mergekit/scripts/legacy.py](mergekit/scripts/legacy.py)
- [mergekit/scripts/run_yaml.py](mergekit/scripts/run_yaml.py)
- [mergekit/scripts/tokensurgeon.py](mergekit/scripts/tokensurgeon.py)

</details>



YAML-based Merging is the primary method for defining and executing model merges in MergeKit. This page explains how to use the `mergekit-yaml` command-line tool, which processes YAML configuration files to merge language models according to user specifications.

For specialized merging techniques such as layer shuffling, token surgery, or LoRA extraction, see their respective pages: [Layer Shuffling and Legacy Tools](./4.2), [Token Surgery](./4.3), and [LoRA Extraction](./4.4).

## Overview of YAML-based Merging

YAML-based Merging provides a flexible, declarative approach to model merging by allowing users to specify merge operations in a structured YAML configuration file. This approach supports all merge methods available in MergeKit and offers fine-grained control over the merging process.

The process is initiated via the `mergekit-yaml` CLI entry point, which parses the YAML into a `MergeConfiguration` object and passes it to the `run_merge` function.

### System Data Flow

```mermaid
flowchart LR
    subgraph "User Input"
        Y["YAML Config File"]
    end
    
    subgraph "CLI Entry Point (mergekit/scripts/run_yaml.py)"
        CMD["main()"]
    end
    
    subgraph "Core Logic (mergekit/merge.py)"
        RM["run_merge()"]
        MPL["MergePlanner"]
        LC["LoaderCache"]
    end

    subgraph "Execution (mergekit/graph.py)"
        EX["Executor / MultiGPUExecutor"]
    end
    
    subgraph "Output"
        OUT["Merged Model (Safetensors)"]
        CARD["README.md & mergekit_config.yml"]
    end
    
    Y --> CMD
    CMD -- "MergeConfiguration" --> RM
    RM --> LC
    RM --> MPL
    MPL -- "Task Graph" --> EX
    EX --> OUT
    RM -- "generate_card()" --> CARD
```

Sources: [mergekit/scripts/run_yaml.py:13-36](), [mergekit/merge.py:30-153]()

## The `mergekit-yaml` Command

The `mergekit-yaml` command is the main entry point for YAML-based merging. It takes a YAML configuration file and an output path, along with various optional parameters defined in `MergeOptions`.

### Basic Usage

```bash
mergekit-yaml path/to/your/config.yml ./output-model-directory [options]
```

### Command-line Arguments

The command requires two positional arguments:
1. `config_file` - Path to a YAML configuration file defining the merge.
2. `out_path` - Path where the merged model will be saved.

Sources: [mergekit/scripts/run_yaml.py:13-21]()

## MergeOptions and Hardware Configuration

The behavior of the merge engine is controlled by the `MergeOptions` class. These flags determine how memory is managed, which devices are used for computation, and how the output is serialized.

### Code Entity Association: Options to Implementation

```mermaid
classDiagram
    class MergeOptions {
        +bool cuda
        +bool multi_gpu
        +bool low_cpu_memory
        +bool read_to_gpu
        +bool gpu_rich
        +bool lazy_unpickle
        +int out_shard_size
        +bool safe_serialization
        +apply_global_options()
    }
    
    class run_merge {
        +MergeConfiguration merge_config
        +MergeOptions options
    }

    class Executor {
        +str math_device
        +str storage_device
    }

    class MultiGPUExecutor {
        +str storage_device
    }

    MergeOptions --|> run_merge : Configures
    run_merge ..> Executor : Instantiates (Single GPU/CPU)
    run_merge ..> MultiGPUExecutor : Instantiates (Multi GPU)
```

Sources: [mergekit/options.py:18-41](), [mergekit/merge.py:71-81]()

### Key Performance Flags

| Flag | Description | Code Impact |
| :--- | :--- | :--- |
| `--cuda` | Enables GPU arithmetic. | Sets `math_device="cuda"` in `Executor`. [mergekit/options.py:75-76]() |
| `--device` | Specifies a particular device (e.g., `cuda:1`, `cpu`, `xpu`). | Passed to `Executor` for task execution. [mergekit/merge.py:79-80]() |
| `--low-cpu-memory` | Keeps intermediate tensors on the accelerator device. | Sets `storage_device` to the active device instead of `"cpu"`. [mergekit/merge.py:74-80]() |
| `--gpu-rich` | Alias for `--cuda --low-cpu-memory --read-to-gpu --multi-gpu`. | Automated via `handle_gpu_rich` validator. [mergekit/options.py:60-66]() |
| `--multi-gpu` | Uses `MultiGPUExecutor` for parallel task execution. | Switches execution engine in `run_merge`. [mergekit/merge.py:71-75]() |
| `--lazy-unpickle` | Uses an experimental lazy unpickler for PyTorch checkpoints. | Passed to `LoaderCache` to reduce initial RAM spikes. [mergekit/options.py:31-31]() |
| `--out-shard-size` | Controls the size of output `.safetensors` shards. | Passed to `MergePlanner` and eventually `TensorWriter`. [mergekit/options.py:26-26]() |
| `--safe-serialization` | Saves output using `safetensors` format (recommended). | Default is `True`. [mergekit/options.py:33-33]() |

Sources: [mergekit/options.py:18-115](), [mergekit/merge.py:71-81]()

## The `run_merge` Function

The `run_merge` function in `mergekit/merge.py` is the core pipeline that orchestrates the merge.

### Implementation Details

1.  **Architecture Detection**: It first calls `get_architecture_info` to identify the model family and structure. [mergekit/merge.py:42-42]()
2.  **Loader Warmup**: It initializes a `LoaderCache` and warms it up by referencing all models in the configuration. [mergekit/merge.py:44-61]()
3.  **Planning**: A `MergePlanner` is instantiated to create a Directed Acyclic Graph (DAG) of tasks (e.g., `LoadTensor`, `MergeTensor`, `SaveTensor`). [mergekit/merge.py:64-69]()
4.  **Execution**: The planner's output is passed to an `Executor` (or `MultiGPUExecutor`), which runs the tasks. [mergekit/merge.py:71-86]()
5.  **Finalization**: It saves the final config, tokenizer, and generates the model card. [mergekit/merge.py:96-119]()

Sources: [mergekit/merge.py:30-153]()

## Model Card and Configuration Export

When a merge is successful and `--write-model-card` is enabled (default), MergeKit produces two documentation files in the output directory:

1.  **README.md**: A human-readable model card generated by `mergekit.card.generate_card`. It includes the merge method, base models, and the YAML source. [mergekit/merge.py:103-109]()
2.  **mergekit_config.yml**: A copy of the input YAML configuration for reproducibility. [mergekit/merge.py:111-114]()

Sources: [mergekit/merge.py:99-114](), [mergekit/card.py:17-17]()

## Example Configuration Snippet

While configuration details are covered in [Configuration System](./2.1), a standard YAML for `mergekit-yaml` looks like this:

```yaml
merge_method: linear
parameters:
  normalize: true
models:
  - model: psmathur/orca_mini_v3_7b
    parameters:
      weight: 0.5
  - model: garage-bAInd/Platypus2-7B
    parameters:
      weight: 0.5
dtype: float16
```

This configuration is loaded by `MergeConfiguration.model_validate` in the `mergekit-yaml` main function. [mergekit/scripts/run_yaml.py:27-29]()

Sources: [mergekit/scripts/run_yaml.py:24-29]()

---

# Page: Layer Shuffling and Legacy Tools

# Layer Shuffling and Legacy Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/scripts/bakllama.py](mergekit/scripts/bakllama.py)
- [mergekit/scripts/layershuffle.py](mergekit/scripts/layershuffle.py)
- [mergekit/scripts/legacy.py](mergekit/scripts/legacy.py)
- [mergekit/scripts/run_yaml.py](mergekit/scripts/run_yaml.py)

</details>



This page documents three specialized CLI tools in MergeKit: `mergekit-layershuffle` for constructing models from layer selections across multiple source models, `mergekit-legacy` for a flat command-line argument interface to common merge methods, and `bakllama` for compatibility with the legacy bakllama YAML configuration format. All three ultimately build a `MergeConfiguration` and call `run_merge` internally.

For the primary YAML-based CLI, see page [4.1](). For the core configuration structures (`MergeConfiguration`, `InputSliceDefinition`, `OutputSliceDefinition`), see page [2.1]().

Sources: [mergekit/scripts/layershuffle.py:1-132](), [mergekit/scripts/legacy.py:1-131](), [mergekit/scripts/bakllama.py:1-74]()

## `mergekit-layershuffle`

Layer shuffling constructs a new model by picking individual layers from multiple source models and concatenating them. All tensor values are copied verbatim using the `passthrough` merge method — no weight blending occurs. The tool uses `arch_info_for_config` [mergekit/scripts/layershuffle.py:67]() and `num_layers` [mergekit/scripts/layershuffle.py:68]() to determine the total layer count from the first model, then builds a list of `OutputSliceDefinition` objects.

Layer shuffling can be performed in two modes:
1. **Weighted random selection** (default): For each layer position, a source model is randomly chosen based on provided weights. Consecutive layers from the same model are merged into a single slice range for efficiency [mergekit/scripts/layershuffle.py:90-107]().
2. **Full random shuffling** (`--full-random`): Both the source model *and* the source layer index are randomized independently. The resulting slices are then shuffled globally [mergekit/scripts/layershuffle.py:72-88]().

**Conceptual diagram: layer selection**

```mermaid
flowchart LR
    subgraph "Model A (weight=0.7)"
        A1["Layer 0"] 
        A2["Layer 1"] 
        A3["Layer 2"] 
        A4["Layer N"]
    end
    subgraph "Model B (weight=0.3)"
        B1["Layer 0"] 
        B2["Layer 1"] 
        B3["Layer 2"] 
        B4["Layer N"]
    end
    subgraph "Output Model"
        S1["Slot 0"] --> S2["Slot 1"] --> S3["Slot 2"] --> S4["Slot N"]
    end
    A1 -.-> S1
    B2 -.-> S2
    A3 -.-> S3
    A4 -.-> S4
```

Sources: [mergekit/scripts/layershuffle.py:64-107]()

### Command-Line Options

```bash
mergekit-layershuffle [OPTIONS] OUT_PATH
```

| Option | Type | Description |
|--------|------|-------------|
| `--model`, `-m` | `str` (multiple) | Source model path or HF repo ID |
| `--weight`, `-w` | `float` (multiple) | Sampling weight for each model (positional match to `--model`) |
| `--full-random` | flag | Randomize source layer index in addition to source model |
| `--print-yaml` | flag | Print the generated `MergeConfiguration` as YAML |
| `--write-yaml PATH` | path | Write generated YAML to a file |
| `--dry-run` | flag | Build config but skip calling `run_merge` |
| `--fp16` | flag | Set output dtype to `float16` |

All standard `MergeOptions` flags (e.g., `--cuda`, `--lazy-unpickle`) are also accepted via `add_merge_options` [mergekit/scripts/layershuffle.py:52]().

Sources: [mergekit/scripts/layershuffle.py:21-62]()

### Internal Flow

**Diagram: `mergekit-layershuffle` code path**

```mermaid
flowchart TD
    CLI["mergekit-layershuffle\n(layershuffle.py:main)"]
    CLI --> ParseModels["ModelReference.parse(m)\nfor each --model"]
    ParseModels --> ArchInfo["arch_info_for_config(m0_cfg)\n→ total_num_layers"]
    ArchInfo --> ModeCheck{"--full-random?"}

    ModeCheck -->|"No (default)"| WeightedLoop["for layer_idx in range(total_num_layers):\n  random.choices(models, weights=weight)"]
    WeightedLoop --> ExtendSlice["extend or append\nOutputSliceDefinition"]

    ModeCheck -->|"Yes"| FullRandom["for model, frac in zip(models, weight):\n  num_layers = int(N * frac)\n  pick random src_idx per layer"]
    FullRandom --> Shuffle["random.shuffle(out_slices)"]

    ExtendSlice --> BuildConfig["MergeConfiguration(\n  merge_method='passthrough',\n  slices=out_slices\n)"]
    Shuffle --> BuildConfig

    BuildConfig --> YAMLOut["--print-yaml / --write-yaml"]
    BuildConfig --> RunMerge["run_merge(merge_config, out_path, options)"]
```

Sources: [mergekit/scripts/layershuffle.py:64-128]()

## `mergekit-legacy`

The `mergekit-legacy` script provides a flat CLI for users who prefer passing parameters like `--method`, `--density`, and `--weight` directly rather than writing a YAML file. It internally translates these flags into a `MergeConfiguration` [mergekit/scripts/legacy.py:111-117]().

### Parameter Translation Logic
- **Models**: Every `--merge` argument creates an `InputModelDefinition` [mergekit/scripts/legacy.py:83]().
- **TIES/DARE Density**: If `--density` is provided, it is assigned to each model's `parameters` dict [mergekit/scripts/legacy.py:93]().
- **Weights**: For SLERP, the first weight is assigned to the `t` parameter [mergekit/scripts/legacy.py:97](). For other methods, weights are assigned per-model [mergekit/scripts/legacy.py:103]().
- **Consensus**: `--naive-count` sets `consensus_method: "count"` [mergekit/scripts/legacy.py:108]().

**Diagram: `mergekit-legacy` Parameter Mapping**

```mermaid
flowchart LR
    subgraph CLI_Args ["CLI Arguments (legacy.py:main)"]
        M["--merge model_a"]
        W["--weight 0.5"]
        D["--density 0.9"]
        MET["--method ties"]
    end

    subgraph Config_Obj ["MergeConfiguration"]
        MODS["models: [InputModelDefinition]"]
        PARAMS["parameters: {density: 0.9, ...}"]
        METHOD["merge_method: 'ties'"]
    end

    M --> MODS
    W --> MODS
    D --> MODS
    MET --> METHOD
    MET -.-> PARAMS
```

Sources: [mergekit/scripts/legacy.py:83-117]()

## `bakllama` Compatibility

The `bakllama` script is a specialized wrapper for legacy configuration files using the `BakllamaConfig` format [mergekit/scripts/bakllama.py:26-30](). It specifically supports the `scale` parameter for `down_proj` layers via `ConditionalParameter` [mergekit/scripts/bakllama.py:56-59]().

### `BakllamaConfig` Structure
The input YAML must match the following schema:
- `layer_slices`: A list of objects containing `model`, `start`, `end`, and an optional `scale` [mergekit/scripts/bakllama.py:19-24]().
- `embedding_source`: Optional source for embeddings [mergekit/scripts/bakllama.py:28]().
- `lm_head_source`: Optional source for the LM head [mergekit/scripts/bakllama.py:29]().

The script converts these slices into a `passthrough` merge configuration [mergekit/scripts/bakllama.py:67](). If `clone_tensors` is enabled in `MergeOptions`, the same layer can be used multiple times in the output model without referencing the same memory [mergekit/scripts/bakllama.py:69]().

Sources: [mergekit/scripts/bakllama.py:19-69]()

## Summary of CLI Tools

| Tool | Primary Use Case | Key Code Entities |
|------|------------------|-------------------|
| `mergekit-layershuffle` | Randomizing/Slicing layer orders | `arch_info_for_config`, `OutputSliceDefinition` |
| `mergekit-legacy` | Quick CLI-based merging (TIES, SLERP) | `InputModelDefinition`, `MergeConfiguration` |
| `bakllama` | Legacy scale-based passthrough configs | `BakllamaConfig`, `ConditionalParameter` |

Sources: [mergekit/scripts/layershuffle.py:21](), [mergekit/scripts/legacy.py:14](), [mergekit/scripts/bakllama.py:32]()

---

# Page: Token Surgery

# Token Surgery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tokensurgeon.md](docs/tokensurgeon.md)
- [mergekit/options.py](mergekit/options.py)
- [mergekit/scripts/tokensurgeon.py](mergekit/scripts/tokensurgeon.py)
- [mergekit/tokenizer/__init__.py](mergekit/tokenizer/__init__.py)
- [mergekit/tokenizer/normalization.py](mergekit/tokenizer/normalization.py)
- [mergekit/tokensurgeon/__init__.py](mergekit/tokensurgeon/__init__.py)
- [mergekit/tokensurgeon/common_interpolation.py](mergekit/tokensurgeon/common_interpolation.py)
- [mergekit/tokensurgeon/magikarp.py](mergekit/tokensurgeon/magikarp.py)
- [mergekit/tokensurgeon/omp.py](mergekit/tokensurgeon/omp.py)
- [mergekit/tokensurgeon/pca.py](mergekit/tokensurgeon/pca.py)
- [mergekit/tokensurgeon/subword.py](mergekit/tokensurgeon/subword.py)

</details>



Token Surgery (`mergekit-tokensurgeon`) transplants a tokenizer from a donor model into a base model, reconstructing embedding rows for vocabulary entries that do not exist in the original model. The result is a model that uses the donor's vocabulary and ID mapping, with embeddings calibrated to the base model's representation space. No additional training is strictly required, though fine-tuning is recommended when vocabularies diverge significantly.

The default approximation method is **Orthogonal Matching Pursuit (OMP)**, described in the paper [*Training-Free Tokenizer Transplantation via Orthogonal Matching Pursuit*](https://arxiv.org/abs/2506.06607). Several other methods are also available.

Sources: `[mergekit/scripts/tokensurgeon.py:1-45]()`, `[docs/tokensurgeon.md:1-10]()`

## Basic Workflow

**High-level pipeline — `main()` in `mergekit/scripts/tokensurgeon.py`**

```mermaid
flowchart TD
    A["Base model (MODEL)"] --> B["get_stuff(): orig_vocab, orig_embed, orig_lm_head"]
    C["Donor model (DONOR)"] --> D["get_stuff(): donor_vocab, donor_embed, donor_lm_head"]
    D --> E["donor tokenizer saved to output"]
    B --> F["build_embedding_matrix()"]
    D --> F
    F --> G["write new embed tensor"]
    F --> H["write new lm_head tensor"]
    A --> I["copy all other weights unchanged"]
    G --> J["TensorWriter.finalize()"]
    H --> J
    I --> J
    J --> K["Output model with donor tokenizer"]
    E --> K
```

Sources: `[mergekit/scripts/tokensurgeon.py:659-797]()`

## Command-Line Usage

```bash
mergekit-tokensurgeon MODEL DONOR OUT_PATH [options]
```

| Argument | Description |
|----------|-------------|
| `MODEL` | Base model path (provides weights and architecture) |
| `DONOR` | Donor model path (provides tokenizer and donor embeddings) |
| `OUT_PATH` | Output directory for the new model |

### Script-Specific Options

| Option | Default | Description |
|--------|---------|-------------|
| `--approximation-method` / `-a` | `omp` | Approximation method for missing tokens (see below) |
| `--k` / `-k` | `64` | Sparsity level (OMP/STB/mp_rope) or neighbor count (common_interpolation) |
| `--weight-scheme` / `-w` | `distance_proportional` | Weighting scheme for `common_interpolation` |
| `--subword-method` / `-s` | `mean` | Combination method for `subword` approximation |
| `--cosine-similarity` / `-c` | `False` | Use cosine distance instead of Euclidean for neighbor search |
| `--prefix-match` / `-pm` | `no` | Allow prefix-based token reuse (`no`, `yes`, `lm_head`, `embed`) |
| `--byte-match` / `-bm` | `no` | Allow byte-equivalent token reuse (`no`, `yes`, `lm_head`, `embed`) |
| `--magikarp` | `False` | Filter poorly trained tokens before approximation |
| `--batch-size` | `512` | Tokens per approximation batch; `-1` for no batching |
| `--new-vocab-noise` / `-nvn` | `None` | Gaussian noise std-dev added to newly approximated embeddings |
| `--new-vocab-scale` / `-nvs` | `None` | Scalar multiplier applied to newly approximated embeddings |

Standard `MergeOptions` flags (e.g. `--device`, `--cuda`, `--trust-remote-code`, `--out-shard-size`) are also accepted via `add_merge_options`.

Sources: `[mergekit/scripts/tokensurgeon.py:533-655]()`, `[mergekit/options.py:18-42]()`

## Technical Implementation

### Token Assignment Priority

For each token in the donor vocabulary, `build_embedding_matrix()` applies the following priority order:

**Token assignment decision tree — `build_embedding_matrix()` in `mergekit/scripts/tokensurgeon.py`**

```mermaid
flowchart TD
    A["donor token"] --> B{"exact match in\norig_vocab?"}
    B -->|"yes"| C["copy orig_embed row\nstats.exact_match++"]
    B -->|"no"| D{"allow_byte and\nmatch_byte_token()?"}
    D -->|"yes"| E["copy byte-matched row\nstats.byte_match++"]
    D -->|"no"| F{"allow_prefix and\nmatch_prefix()?"}
    F -->|"yes"| G["copy prefix-matched row\nstats.prefix_match++"]
    F -->|"no"| H["add to new_tokens list\nstats.to_approximate++"]
    H --> I["compute_new_embeddings()"]
    I --> J["place result in output matrix"]
    C --> J
    E --> J
    G --> J
```

After all tokens are assigned, any `junk_tokens` (from `--magikarp`) are zero-initialized.

Sources: `[mergekit/scripts/tokensurgeon.py:392-523]()`

### Normalization and Vocabulary Comparison

Vocabularies are compared via `normalized_vocabulary()` in `mergekit/tokenizer/normalization.py`, which strips tokenizer-specific word-start prefixes (`▁` for SentencePiece, `Ġ` for GPT-2 style) and annotates special tokens, producing a `NormalizedToken` (`str | Tuple[TokenMarker, str]`) that is consistent across tokenizer families.

- `match_byte_token()`: maps single-character tokens to `<0xNN>` byte tokens and vice versa `[mergekit/scripts/tokensurgeon.py:171-190]()`.
- `match_prefix()`: uses `token_prefixes()` to find the longest common prefix in the original vocabulary `[mergekit/scripts/tokensurgeon.py:193-199]()`.

Sources: `[mergekit/scripts/tokensurgeon.py:171-199]()`, `[mergekit/tokenizer/normalization.py:1-121]()`

### Magikarp Token Filtering

When `--magikarp` is active, `well_trained_tokens()` (`mergekit/tokensurgeon/magikarp.py`) identifies under-trained tokens in both models using the approach from the "Fishing for Magikarp" paper:

1. Finds embedding rows corresponding to known-unused vocabulary slots `[mergekit/tokensurgeon/magikarp.py:33-40]()`.
2. Removes tokens whose L2 norm falls below the 1st percentile `[mergekit/tokensurgeon/magikarp.py:56-64]()`.
3. Removes tokens with high cosine similarity to the mean of unused token embeddings (both `embed_tokens` and `lm_head`) `[mergekit/tokensurgeon/magikarp.py:66-102]()`.

Only tokens that are well-trained in **both** models are used as reference points. Tokens that are poorly trained in the donor are zero-initialized in the output.

Sources: `[mergekit/tokensurgeon/magikarp.py:11-108]()`, `[mergekit/scripts/tokensurgeon.py:673-706]()`

## Approximation Methods

All methods are implemented in `mergekit/tokensurgeon/` and dispatched by `compute_new_embeddings()` in `mergekit/scripts/tokensurgeon.py`.

| Method (`--approximation-method`) | Module / Function | Description |
|---|---|---|
| `omp` *(default)* | `omp.py` → `batch_omp()` | Orthogonal Matching Pursuit: sparse linear combination of up to `k` shared tokens `[mergekit/tokensurgeon/omp.py:14-118]()` |
| `common_interpolation` | `common_interpolation.py` → `common_interp_approximate()` | k-NN in donor embedding space, weighted interpolation into original space `[mergekit/tokensurgeon/common_interpolation.py:81-127]()` |
| `subword` | `subword.py` → `subword_approximate()` | Re-tokenizes the surface form with the base tokenizer, combines subword embeddings `[mergekit/tokensurgeon/subword.py:20-61]()` |
| `landmark_pca` | `pca.py` → `landmark_pca_approximate()` | Builds a Procrustes-aligned PCA linear map between shared embedding sets `[mergekit/tokensurgeon/pca.py:11-65]()` |
| `stb` | `token_basis.py` → `compute_token_basis()` | Sparse Token Basis: encodes tokens as coefficients on a shared sparse basis `[mergekit/tokensurgeon/token_basis.py]()` |
| `mp_rope` | `omp.py` → `batch_mp_rope()` | Matching pursuit with RoPE-aware position estimation across models `[mergekit/tokensurgeon/omp.py]()` |
| `john_hewitt` | `tokensurgeon.py` → `john_hewitt_init()` | Samples from the multivariate normal fit to the base embedding distribution `[mergekit/scripts/tokensurgeon.py:228-254]()` |
| `mean` | inline in `compute_new_embeddings()` | Sets every new token to the mean of original embeddings `[mergekit/scripts/tokensurgeon.py:372-375]()` |
| `zero` | inline in `compute_new_embeddings()` | Zero-initializes all new token embeddings `[mergekit/scripts/tokensurgeon.py:376-378]()` |
| `randn` | inline in `compute_new_embeddings()` | Initializes new embeddings from standard Gaussian noise `[mergekit/scripts/tokensurgeon.py:379-381]()` |

Sources: `[mergekit/scripts/tokensurgeon.py:256-389]()`, `[mergekit/tokensurgeon/__init__.py:1-26]()`

### `common_interpolation` Weighting Schemes (`--weight-scheme`)

| Value | `WeightingScheme` enum | Behavior |
|---|---|---|
| `distance_proportional` | `DISTANCE_PROPORTIONAL` | Weights are `1/distance`; normalized to sum to 1 `[mergekit/tokensurgeon/common_interpolation.py:41-46]()` |
| `barycentric` | `BARYCENTRIC` | Solves a constrained least-squares system for affine weights `[mergekit/tokensurgeon/common_interpolation.py:47-48]()` |
| `least_squares` | `LEAST_SQUARES` | Unconstrained least-squares fit of neighbor embeddings to target `[mergekit/tokensurgeon/common_interpolation.py:49-52]()` |

Sources: `[mergekit/tokensurgeon/common_interpolation.py:13-55]()`

### `subword` Combination Methods (`--subword-method`)

| Value | `SubwordMethod` enum | Behavior |
|---|---|---|
| `mean` | `MEAN` | Average of all subword embeddings `[mergekit/tokensurgeon/subword.py:37-41]()` |
| `sum` | `SUM` | Sum of all subword embeddings `[mergekit/tokensurgeon/subword.py:37-39]()` |
| `weighted_mean` | `WEIGHTED_MEAN` | Linearly weighted; last subword weighted highest for `embed_tokens`, first for `lm_head` `[mergekit/tokensurgeon/subword.py:42-51]()` |
| `first_last` | `FIRST_LAST` | Takes only the last subword for `embed_tokens`, first for `lm_head` `[mergekit/tokensurgeon/subword.py:52-58]()` |

Sources: `[mergekit/tokensurgeon/subword.py:13-61]()`

## Code Structure

**Key classes and functions across the tokensurgeon subsystem**

```mermaid
classDiagram
    class TokenSurgeonOptions {
        +model: ModelReference
        +donor: ModelReference
        +out_path: str
        +method: ApproximationMethod
        +weight_scheme: WeightingScheme
        +k: int
        +cosine_similarity: bool
        +subword_method: SubwordMethod
        +batch_size: Optional[int]
        +new_vocab_noise: Optional[float]
        +new_vocab_scale: Optional[float]
    }
    class ApproximationMethod {
        <<enum>>
        ORTHOGONAL_MATCHING_PURSUIT
        COMMON_INTERPOLATION
        SUBWORD
        LANDMARK_PCA
        SPARSE_TOKEN_BASIS
        MATCHING_PURSUIT_ROPE
        JOHN_HEWITT
        MEAN
        ZERO
        RANDN
    }
    class WeightingScheme {
        <<enum>>
        DISTANCE_PROPORTIONAL
        BARYCENTRIC
        LEAST_SQUARES
    }
    class SubwordMethod {
        <<enum>>
        MEAN
        SUM
        WEIGHTED_MEAN
        FIRST_LAST
    }
    class AllowMatch {
        <<enum>>
        YES
        NO
        LM_HEAD_ONLY
        EMBED_ONLY
    }
    class TokenAssignmentStats {
        +exact_match: int
        +byte_match: int
        +prefix_match: int
        +to_approximate: int
        +pretty_print()
    }
    TokenSurgeonOptions --> ApproximationMethod
    TokenSurgeonOptions --> WeightingScheme
    TokenSurgeonOptions --> SubwordMethod
```

Sources: `[mergekit/scripts/tokensurgeon.py:48-95]()`, `[mergekit/tokensurgeon/common_interpolation.py:13-22]()`, `[mergekit/tokensurgeon/subword.py:13-18]()`

## Practical Tips

- **Recommended baseline**: `--approximation-method omp --k 64`. This is the default and provides the best quality-to-compute trade-off for most models `[docs/tokensurgeon.md:48]()`.
- **Magikarp filtering**: Add `--magikarp` to exclude poorly trained tokens from serving as reference points. This can improve approximation quality but reduces the reference vocabulary size `[mergekit/tokensurgeon/magikarp.py]()`.
- **Prefix/byte matching**: `--prefix-match yes` and `--byte-match yes` extend exact matching to near-identical tokens. Use `lm_head` or `embed` to restrict to one of the two embedding matrices `[mergekit/scripts/tokensurgeon.py:506-522]()`.
- **Large vocabulary gaps**: When the overlap between vocabularies is small, reconstruction error will be higher and some fine-tuning is strongly recommended `[docs/tokensurgeon.md:50]()`.
- **Numerical tokenization**: If both tokenizers handle digit sequences similarly, arithmetic capability is generally retained. Large divergences in number splitting will degrade math tasks `[docs/tokensurgeon.md:51]()`.
- **Noise and scaling**: `--new-vocab-noise` and `--new-vocab-scale` can be used to slightly perturb newly computed embeddings, which may help downstream fine-tuning converge `[mergekit/scripts/tokensurgeon.py:83-95]()`.

Sources: `[docs/tokensurgeon.md:46-54]()`, `[mergekit/scripts/tokensurgeon.py:506-522]()`

---

# Page: LoRA Extraction

# LoRA Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/scripts/extract_lora.py](mergekit/scripts/extract_lora.py)
- [mergekit/scripts/merge_raw_pytorch.py](mergekit/scripts/merge_raw_pytorch.py)

</details>



This page documents the `mergekit-extract-lora` command, which extracts a PEFT-compatible LoRA adapter from the difference between a fine-tuned model and its base model using truncated singular value decomposition (SVD). This tool produces adapters that are directly loadable by the PEFT library.

For general model merging with YAML configs, see [4.1](). For the internal Task execution system that drives this tool, see [2.3](). For model card generation, see [5.5]().

---

## Conceptual Overview

LoRA extraction approximates the weight change introduced by fine-tuning as a low-rank product of two matrices. Given a base weight matrix **W₀** and a fine-tuned weight matrix **W**, the tool computes the **task vector** Δ = W − W₀, then factorizes it via SVD:

```
ΔW ≈ B · A
```

where **A** and **B** have rank ≤ `max_rank`. The resulting adapter is compatible with PEFT's LoRA format and can be applied on top of the original base model.

**Supported module types for decomposition:** `nn.Linear`, `nn.Conv1d`, `nn.Conv2d`, `nn.Embedding` [mergekit/scripts/extract_lora.py:441-450]().

Modules of other types (e.g., `nn.LayerNorm`) are either saved at full rank or skipped, depending on the `--skip-undecomposable` flag [mergekit/scripts/extract_lora.py:455-460]().

---

## CLI Usage

```sh
mergekit-extract-lora \
  --model <finetuned_model_path_or_id> \
  --base-model <base_model_path_or_id> \
  --out-path <output_directory> \
  [options]
```

### Options Reference

| Option | Type | Default | Description |
|---|---|---|---|
| `--model` | str | *(required)* | Fine-tuned model path or Hugging Face ID [mergekit/scripts/extract_lora.py:31-35]() |
| `--base-model` | str | *(required)* | Base model path or Hugging Face ID [mergekit/scripts/extract_lora.py:36-40]() |
| `--out-path` | str | *(required)* | Output directory for the LoRA adapter [mergekit/scripts/extract_lora.py:41-45]() |
| `--max-rank` | int | `128` | Maximum rank for SVD truncation [mergekit/scripts/extract_lora.py:47-51]() |
| `--sv-epsilon` | float | `0` | Discard singular values below this threshold [mergekit/scripts/extract_lora.py:89-94]() |
| `--distribute-scale/--no-distribute-scale` | flag | `True` | Split singular value scale between A and B matrices equally [mergekit/scripts/extract_lora.py:53-57]() |
| `--embed-lora/--no-embed-lora` | flag | `False` | Decompose embedding layers as LoRA (vs. saving at full rank) [mergekit/scripts/extract_lora.py:59-63]() |
| `--save-module` | str (repeatable) | `[]` | Save specified modules at full rank (by module name suffix) [mergekit/scripts/extract_lora.py:65-71]() |
| `--exclude-regex` / `-e` | str (repeatable) | — | Exclude modules matching a regex pattern [mergekit/scripts/extract_lora.py:73-79]() |
| `--include-regex` / `-i` | str (repeatable) | — | Restrict extraction to modules matching a regex pattern [mergekit/scripts/extract_lora.py:81-87]() |
| `--skip-undecomposable` | flag | `False` | Skip rather than full-rank-save modules with unsupported types [mergekit/scripts/extract_lora.py:96-100]() |

Standard `MergeOptions` flags (`--cuda`, `--lazy-unpickle`, `--low-cpu-memory`, etc.) are also accepted via the `@add_merge_options` decorator [mergekit/scripts/extract_lora.py:101-102]().

---

## SVD Decomposition

The core decomposition is implemented in `TaskVectorDecompositionTask.execute` in [mergekit/scripts/extract_lora.py:232-253]().

**Algorithm:**

1. Compute task vector: Δ = W_finetuned − W_base.
2. Run full SVD: `u, s, vh = torch.linalg.svd(task_vector.to(dtype=torch.float32), full_matrices=False)` [mergekit/scripts/extract_lora.py:236-238]().
3. Determine effective rank:
   - Start with `rank = min(self.max_rank, s.shape[0])` [mergekit/scripts/extract_lora.py:239]().
   - If `sv_epsilon > 0`: further reduce to include only singular values above the threshold [mergekit/scripts/extract_lora.py:240-243]().
4. Construct A and B matrices based on `distribute_scale` [mergekit/scripts/extract_lora.py:245-253]():

| `distribute_scale` | `lora_A` | `lora_B` |
|---|---|---|
| `True` (default) | `diag(√s[:rank]) @ vh[:rank]` | `u[:, :rank] @ diag(√s[:rank])` |
| `False` | `diag(s[:rank]) @ vh[:rank]` | `u[:, :rank]` |

With `distribute_scale=True`, the singular value magnitudes are split symmetrically between A and B. With `distribute_scale=False`, all scale is concentrated in A (the "down" projection), and B is orthonormal.

**Note:** Embeddings (`nn.Embedding`) are transposed before decomposition (`transpose=True`) [mergekit/scripts/extract_lora.py:233-234](), and their outputs are saved with `lora_embedding_A` / `lora_embedding_B` key names [mergekit/scripts/extract_lora.py:302-303]().

---

## Execution Pipeline

The extraction process uses the same task-graph executor as the merge pipeline. The `plan_extraction` function ([mergekit/scripts/extract_lora.py:348-474]()) builds a DAG of tasks that is then handed to `Executor` or `MultiGPUExecutor` [mergekit/scripts/extract_lora.py:147-158]().

**Task dependency diagram:**

```mermaid
flowchart TD
    LoadBase["LoadTensor\n(base model weight)"]
    LoadFT["LoadTensor\n(fine-tuned weight)"]
    TV["TaskVectorTask\n(model - base)"]
    Decomp["TaskVectorDecompositionTask\n(SVD, rank truncation)"]
    SaveLoRA["LoRAModuleSaveTask\n(write lora_A, lora_B)"]
    Writer["TensorWriterTask\n(adapter_model.safetensors)"]
    Finalize["FinalizeModel\n(flush + index)"]

    LoadBase --> TV
    LoadFT --> TV
    TV --> Decomp
    Decomp --> SaveLoRA
    Writer --> SaveLoRA
    SaveLoRA --> Finalize
```

For modules in `modules_to_save` or with unsupported types, a simpler path is used:

```mermaid
flowchart TD
    LoadFT2["LoadTensor\n(fine-tuned weight)"]
    SaveFull["SaveTensor\n(full rank copy)"]
    Writer2["TensorWriterTask"]
    Finalize2["FinalizeModel"]

    LoadFT2 --> SaveFull
    Writer2 --> SaveFull
    SaveFull --> Finalize2
```

Sources: [mergekit/scripts/extract_lora.py:477-526](), [mergekit/scripts/extract_lora.py:529-555](), [mergekit/scripts/extract_lora.py:348-474]()

---

## Module Classification Logic

The `plan_extraction` function iterates over the fine-tuned model's module tree (via `dummy_model.named_modules()`) and classifies each module:

```mermaid
flowchart TD
    Start["Module from dummy_model.named_modules()"]
    HasWeight{"Has .weight\nin WeightInfo?"}
    InSave{"In modules_to_save\nor matched suffix?"}
    ShouldExtract{"_should_extract(name)?\n(include/exclude regex)"}
    Decomposable{"isinstance Linear\nConv1d, Conv2d, or Embedding?"}
    SaveFull["plan_module_to_save\n(full rank)"]
    PlanLoRA["plan_lora_module\n(SVD decomp)"]
    SkipOrSave{"--skip-undecomposable?"}
    Skip["Skip module"]
    AddToSave["Add to modules_to_save\nplan_module_to_save"]
    IsEmbed{"Is embedding and\n--no-embed-lora?"}

    Start --> HasWeight
    HasWeight -- No --> Skip
    HasWeight -- Yes --> IsEmbed
    IsEmbed -- Yes --> SaveFull
    IsEmbed -- No --> InSave
    InSave -- Yes --> SaveFull
    InSave -- No --> ShouldExtract
    ShouldExtract -- No --> Skip
    ShouldExtract -- Yes --> Decomposable
    Decomposable -- Yes --> PlanLoRA
    Decomposable -- No --> SkipOrSave
    SkipOrSave -- skip --> Skip
    SkipOrSave -- save --> AddToSave --> SaveFull
```

Sources: [mergekit/scripts/extract_lora.py:388-467]()

---

## Output Files

The tool writes the following files to `--out-path`:

| File | Description |
|---|---|
| `adapter_model.safetensors` | The LoRA weight tensors (sharded if necessary) [mergekit/scripts/extract_lora.py:369-374]() |
| `adapter_config.json` | PEFT configuration for loading the adapter [mergekit/scripts/extract_lora.py:177-178]() |
| `README.md` | Auto-generated model card [mergekit/scripts/extract_lora.py:181-191]() |

### Tensor Naming Convention

Tensor keys in the output file follow the PEFT naming scheme:

| Module type | Key pattern |
|---|---|
| `nn.Linear`, `nn.Conv*` | `base_model.model.<name>.lora_A.weight` |
| `nn.Linear`, `nn.Conv*` | `base_model.model.<name>.lora_B.weight` |
| `nn.Embedding` | `base_model.model.<name>.lora_embedding_A` |
| `nn.Embedding` | `base_model.model.<name>.lora_embedding_B` |
| Full-rank module | `base_model.model.<name>.weight` |
| Bias (if present) | `base_model.model.<name>.lora_B.bias` |

Sources: [mergekit/scripts/extract_lora.py:281-314]()

### `adapter_config.json` Format

The config is produced by `make_config_dict` ([mergekit/scripts/extract_lora.py:196-218]()):

```json
{
    "base_model_name_or_path": "base/model/path",
    "peft_type": "LORA",
    "use_rslora": false,
    "target_modules": ["q_proj", "v_proj"],
    "modules_to_save": ["embed_tokens"],
    "task_type": "CAUSAL_LM",
    "r": 128,
    "lora_alpha": 128,
    "rank_pattern": {"model.layers.0.self_attn.q_proj": 64},
    "alpha_pattern": {"model.layers.0.self_attn.q_proj": 64},
    "lora_dropout": 0.0,
    "fan_in_fan_out": false,
    "inference_mode": true
}
```

Key notes:
- `r` and `lora_alpha` are set to the **actual maximum rank used** across all extracted modules [mergekit/scripts/extract_lora.py:167-176]().
- `rank_pattern` and `alpha_pattern` record modules whose effective rank was lower than the global maximum (due to `sv_epsilon` truncation or matrix shape limits) [mergekit/scripts/extract_lora.py:203]().
- `target_modules` contains the unique **last-component** names of all decomposed modules [mergekit/scripts/extract_lora.py:172-174]().

Sources: [mergekit/scripts/extract_lora.py:160-178](), [mergekit/scripts/extract_lora.py:196-218]()

---

## Embedding Handling

Embedding layers require special treatment:

1. **Transpose:** LoRA for embeddings uses transposed `A`/`B` naming because embedding matrices are indexed differently from linear layers [mergekit/scripts/extract_lora.py:233-234]().
2. **Vocabulary mismatch:** If the fine-tuned model has a different vocabulary size than the base model, LoRA decomposition of embeddings is not possible. The tool detects this and forces `embed_lora=False`, placing embeddings into `modules_to_save` [mergekit/scripts/extract_lora.py:376-386]().

Sources: [mergekit/scripts/extract_lora.py:376-386](), [mergekit/scripts/extract_lora.py:416-429]()

---

## Internal Class and Function Map

```mermaid
flowchart LR
    CLI["main()\nmergekit-extract-lora"]
    Plan["plan_extraction()"]
    AllW["all_weights_map()"]
    DummyM["_make_dummy_model()"]
    PlanLoRA["plan_lora_module()"]
    PlanSave["plan_module_to_save()"]
    TVTask["TaskVectorTask"]
    DecompTask["TaskVectorDecompositionTask"]
    SaveTask["LoRAModuleSaveTask"]
    STTask["SaveTensor"]
    WriterTask["TensorWriterTask"]
    FinalTask["FinalizeModel"]
    Exec["Executor / MultiGPUExecutor"]
    MakeConf["make_config_dict()"]
    CardFn["generate_card_lora()"]

    CLI --> Plan
    CLI --> MakeConf
    CLI --> CardFn
    Plan --> AllW
    Plan --> DummyM
    Plan --> PlanLoRA
    Plan --> PlanSave
    PlanLoRA --> TVTask
    PlanLoRA --> DecompTask
    PlanLoRA --> SaveTask
    PlanSave --> STTask
    SaveTask --> WriterTask
    STTask --> WriterTask
    WriterTask --> FinalTask
    Plan --> Exec
```

Sources: [mergekit/scripts/extract_lora.py:102-193](), [mergekit/scripts/extract_lora.py:221-315](), [mergekit/scripts/extract_lora.py:342-566]()

---

# Page: Mixture of Experts (MoE)

# Mixture of Experts (MoE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moe.md](docs/moe.md)
- [mergekit/moe/__init__.py](mergekit/moe/__init__.py)
- [mergekit/moe/arch.py](mergekit/moe/arch.py)
- [mergekit/moe/config.py](mergekit/moe/config.py)
- [mergekit/moe/deepseek.py](mergekit/moe/deepseek.py)
- [mergekit/moe/mixtral.py](mergekit/moe/mixtral.py)
- [mergekit/moe/qwen.py](mergekit/moe/qwen.py)
- [mergekit/moe/qwen3.py](mergekit/moe/qwen3.py)
- [mergekit/moe/router.py](mergekit/moe/router.py)
- [mergekit/scripts/moe.py](mergekit/scripts/moe.py)
- [mergekit/scripts/multimerge.py](mergekit/scripts/multimerge.py)

</details>



This page documents the Mixture of Experts (MoE) functionality in MergeKit, which allows combining multiple models into a single Mixture of Experts architecture. MergeKit's MOE tool enables the creation of models where different "expert" neural networks specialize in different parts of the input space, with a router mechanism determining which expert(s) to use for each token.

## Overview

The `mergekit-moe` command-line tool combines models of compatible architectures into a Mixture of Experts architecture. The system creates a model that combines:

1. Self-attention and layer normalization parameters from a "base" model.
2. MLP (feed-forward) parameters from multiple "expert" models.
3. Newly initialized or constructed router weights that determine which experts handle which tokens.

The tool supports various output architectures, including Mixtral, DeepSeek MoE, Qwen MoE, and Qwen3 MoE.

```mermaid
flowchart TD
    A["YAML Configuration"] --> B["MoEMergeConfig"]
    B --> C["build() in mergekit/scripts/moe.py"]
    
    subgraph "Input Sources"
        D["Base Model\n(Self-attention + Layer Norm)"]
        E["Expert Model 1\n(MLP parameters)"]
        F["Expert Model 2\n(MLP parameters)"]
        G["Expert Model N\n(MLP parameters)"]
        H["Optional Shared Expert\n(For some architectures)"]
    end
    
    subgraph "Router Generation"
        I["get_gate_params() in mergekit/moe/router.py"]
        J["gate_mode\n(hidden/cheap_embed/random)"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    J --> I
    
    I --> K["MoEOutputArchitecture\nwrite_model()"]
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    
    K --> L["Output MoE Model"]
```

Sources: [mergekit/scripts/moe.py:20-84](), [mergekit/moe/config.py:25-43](), [mergekit/moe/router.py:71-143]()

## Components and Architecture

The MoE implementation in MergeKit consists of several key components:

**`MoEMergeConfig` / `Expert` model (data)**

```mermaid
classDiagram
    class MoEMergeConfig {
        +base_model: ModelReference
        +experts: List[Expert]
        +shared_experts: Optional[List[Expert]]
        +gate_mode: str
        +dtype: Optional[str]
        +experts_per_token: int
        +architecture: Optional[str]
    }

    class Expert {
        +source_model: ModelReference
        +positive_prompts: Optional[List[str]]
        +negative_prompts: Optional[List[str]]
        +noise_scale: Optional[float]
        +residual_scale: Optional[float]
    }

    class MoEOutputArchitecture {
        <<abstract>>
        +name() str
        +supports_config() bool
        +write_model() None
    }

    class MixtralMoE
    class DeepseekMoE
    class QwenMoE
    class Qwen3MoE

    MoEOutputArchitecture <|-- MixtralMoE
    MoEOutputArchitecture <|-- DeepseekMoE
    MoEOutputArchitecture <|-- QwenMoE
    MoEOutputArchitecture <|-- Qwen3MoE

    MoEMergeConfig "1" --> "1..*" Expert : experts
    MoEMergeConfig "1" --> "0..*" Expert : shared_experts
```

Sources: [mergekit/moe/__init__.py:1-26](), [mergekit/moe/arch.py:13-41](), [mergekit/moe/config.py:12-43]()

**`ALL_OUTPUT_ARCHITECTURES` registration**

Output architectures are registered in `mergekit/moe/__init__.py`. `MixtralMoE` and `DeepseekMoE` are always present; `QwenMoE` and `Qwen3MoE` are added conditionally based on successful import of their respective `transformers` config classes.

Sources: [mergekit/moe/__init__.py:1-26]()

### Key Files and Classes

| Symbol | File | Role |
|--------|------|------|
| `mergekit-moe` CLI | `mergekit/scripts/moe.py` | Entry point; parses config, selects arch, calls `build()` |
| `MoEMergeConfig` | `mergekit/moe/config.py` | Pydantic config model for MoE YAML input |
| `Expert` | `mergekit/moe/config.py` | Per-expert config including prompts and scaling |
| `MoEOutputArchitecture` | `mergekit/moe/arch.py` | Abstract base for output format writers |
| `MixtralMoE` | `mergekit/moe/mixtral.py` | Writes Mixtral-format MoE (Llama/Mistral input) |
| `DeepseekMoE` | `mergekit/moe/deepseek.py` | Writes DeepSeek-format MoE (optional shared expert) |
| `QwenMoE` | `mergekit/moe/qwen.py` | Writes Qwen2 MoE-format (requires shared expert) |
| `Qwen3MoE` | `mergekit/moe/qwen3.py` | Writes Qwen3 MoE-format (Qwen3 input only) |
| `get_gate_params` | `mergekit/moe/router.py` | Computes router weight vectors per gate mode |
| `initialize_io` | `mergekit/moe/common.py` | Sets up loaders and `TensorWriter` for the build |
| `copy_tensor_out` | `mergekit/moe/common.py` | Reads a tensor and writes it to the output with optional noise/scale |

Sources: [mergekit/scripts/moe.py:142-202](), [mergekit/moe/__init__.py:1-26](), [mergekit/moe/common.py:18-103]()

## Creating MoE Models

The MoE creation process consists of several steps:

1. Parse the configuration file and validate it using `MoEMergeConfig.model_validate`.
2. Select an appropriate output architecture via `select_output_arch`.
3. Generate gate (router) parameters using `get_gate_params` based on the specified `gate_mode`.
4. Write the model by calling `out_arch.write_model`, which handles:
   - Copying base model parameters for attention and normalization.
   - Copying expert model parameters for MLP blocks.
   - Adding router weights.
   - Saving the config and tokenizer.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "mergekit-moe CLI"
    participant Config as "MoEMergeConfig"
    participant ArchSelector as "select_output_arch()"
    participant Router as "get_gate_params()"
    participant OutputArch as "MoEOutputArchitecture"
    
    User->>CLI: Run with config path & output path
    CLI->>Config: model_validate()
    CLI->>ArchSelector: Find compatible architecture
    ArchSelector-->>CLI: Return implementation (e.g. MixtralMoE)
    CLI->>Router: Compute gate vectors
    Router-->>CLI: Return router weights
    CLI->>OutputArch: write_model()
    OutputArch->>OutputArch: Copy base & expert tensors
    OutputArch->>OutputArch: Save router weights
    OutputArch-->>CLI: Finalize output
    CLI-->>User: Done
```

Sources: [mergekit/scripts/moe.py:20-84](), [mergekit/scripts/moe.py:87-139]()

## Configuration Options

The `mergekit-moe` tool uses YAML configuration files mapped to the `MoEMergeConfig` class:

```yaml
base_model: path/to/base_model        # Model for attention parameters
architecture: mixtral                  # Optional, can be mixtral, deepseek, qwen, or qwen3
gate_mode: hidden                      # hidden, cheap_embed, random, or uniform_random
dtype: bfloat16                        # Output data type
experts_per_token: 2                   # How many experts to route to per token

experts:                               # List of expert models
  - source_model: path/to/expert1
    positive_prompts:                  # Prompts that should route to this expert
      - "This is a prompt for expert 1"
    negative_prompts:                  # Prompts that should NOT route to this expert
      - "This is NOT for expert 1"
    noise_scale: 0.01                  # Optional: Add noise to weights
    residual_scale: 1.0                # Optional: Scale residual connection

shared_experts:                        # Optional shared experts (architecture dependent)
  - source_model: path/to/shared_expert
    residual_scale: 0.1                # Recommended to downweight shared expert
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `base_model` | Model to use for attention parameters | Required |
| `gate_mode` | Method for generating router weights | `"hidden"` |
| `experts` | List of expert models for MLP parameters | Required |
| `architecture` | Output architecture to use | Auto-detected |
| `dtype` | Output precision | Based on base model |
| `experts_per_token` | Number of experts to activate per token | 2 |
| `shared_experts` | Expert(s) that process all tokens | None |

Sources: [docs/moe.md:9-54](), [mergekit/moe/config.py:25-43]()

## Gate Modes

MergeKit supports four methods for initializing the router parameters in `get_gate_params` [mergekit/moe/router.py:71-143]().

| `gate_mode` | Description | Hardware requirement | Use case |
|-------------|-------------|----------------------|----------|
| `hidden` | Hidden state activations of the base model on the given prompts. Best routing quality. | Full model must fit in VRAM (use `--load-in-4bit` / `--load-in-8bit` to reduce) | Inference-ready models |
| `cheap_embed` | Average of raw token embeddings. Same gate vector used for every layer. | Minimal; only embeddings needed | Constrained hardware |
| `random` | `torch.randn` (standard normal) | None | Fine-tuning initialization / sparse upcycling |
| `uniform_random` | Uniform random scaled to match default `torch.nn.Linear` init (scale `sqrt(1/hidden_size)`) | None | Fine-tuning initialization |

All modes that use prompts (`hidden`, `cheap_embed`) require each `Expert` to have `positive_prompts` set. `negative_prompts` are subtracted from the positive representation before normalization [mergekit/moe/router.py:135-141]().

After gate vectors are computed, `warn_degenerate_gates` checks the condition number of the gate matrix per layer. A high condition number (threshold: 5.0) means experts will be poorly differentiated — typically caused by prompts that are too similar [mergekit/moe/router.py:146-177]().

Sources: [mergekit/moe/router.py:71-143](), [mergekit/moe/router.py:146-177](), [mergekit/moe/config.py:25-43]()

## Output Architectures

Architecture selection is automatic unless `architecture:` is set in the config.

| Architecture class | `name()` | Input model types | Shared experts | Notes |
|--------------------|----------|-------------------|----------------|-------|
| `MixtralMoE` | `"Mixtral"` | `llama`, `mistral` | Not supported | Default when Mixtral is a candidate |
| `DeepseekMoE` | `"DeepSeek MoE"` | `llama`, `mistral` | 0 or 1 (no prompts) | Writes `config.json` manually; uses `trust_remote_code` |
| `QwenMoE` | `"Qwen MoE"` | `llama`, `mistral`, `qwen2` | Exactly 1 (prompts required for `hidden` mode) | Outputs `Qwen2MoeForCausalLM` |
| `Qwen3MoE` | `"Qwen3 MoE"` | `qwen3` only | Not supported | Outputs `Qwen3MoeForCausalLM` |

Sources: [mergekit/moe/mixtral.py:19-52](), [mergekit/moe/deepseek.py:20-69](), [mergekit/moe/qwen.py:24-68](), [mergekit/moe/qwen3.py:21-46]()

### Architecture selection flow

**Output architecture selection (`select_output_arch` in `mergekit/scripts/moe.py`)**

```mermaid
flowchart TD
    A["ALL_OUTPUT_ARCHITECTURES\n[MixtralMoE, DeepseekMoE, QwenMoE, Qwen3MoE]"] --> B{"config.architecture set?"}
    B -->|"yes"| C["Filter by name prefix"]
    B -->|"no"| D["Use all candidates"]
    C --> E["Call supports_config() on each"]
    D --> E
    E --> F{"Mixtral in candidates?"}
    F -->|"yes"| G["Return MixtralMoE\n(backward-compat default)"]
    F -->|"no"| H["Return first compatible arch"]
```

Sources: [mergekit/scripts/moe.py:87-139]()

### Mixtral MoE (`MixtralMoE`)

- Input: Llama or Mistral models only; all must be the same type.
- No shared experts.
- MLP weights are remapped: `gate_proj` → `w1`, `down_proj` → `w2`, `up_proj` → `w3` inside `block_sparse_moe.experts.{i}` [mergekit/moe/mixtral.py:90-95]().
- Router: `model.layers.{i}.block_sparse_moe.gate.weight` [mergekit/moe/mixtral.py:99]().

Sources: [mergekit/moe/mixtral.py:19-166]()

### DeepSeek MoE (`DeepseekMoE`)

- Input: Llama or Mistral models only.
- Optional single shared expert (no prompts allowed for shared expert) [mergekit/moe/deepseek.py:30-46]().
- Writes `config.json` directly (uses `trust_remote_code` auto-map to `deepseek-ai/deepseek-moe-16b-base`) [mergekit/moe/deepseek.py:94-98]().
- Router: `model.layers.{i}.mlp.gate.weight` [mergekit/moe/deepseek.py:175]().

Sources: [mergekit/moe/deepseek.py:20-182]()

### Qwen MoE (`QwenMoE`)

- Input: `llama`, `mistral`, or `qwen2` model types.
- Requires exactly one shared expert; shared expert must have `positive_prompts` if `gate_mode` is not `random` [mergekit/moe/qwen.py:34-45]().
- MLP experts placed at `model.layers.{i}.mlp.experts.{j}.*`; shared expert at `model.layers.{i}.mlp.shared_expert.*` [mergekit/moe/qwen.py:126-150]().
- Router: `model.layers.{i}.mlp.gate.weight` [mergekit/moe/qwen.py:184]().

Sources: [mergekit/moe/qwen.py:24-195]()

### Qwen3 MoE (`Qwen3MoE`)

- Input: `qwen3` model type only [mergekit/moe/qwen3.py:42]().
- No shared experts supported [mergekit/moe/qwen3.py:31]().
- MLP experts placed at `model.layers.{i}.mlp.experts.{j}.*` [mergekit/moe/qwen3.py:98-111]().
- Router: `model.layers.{i}.mlp.gate.weight` [mergekit/moe/qwen3.py:131]().

Sources: [mergekit/moe/qwen3.py:21-136]()

## Usage Examples

### Sparse Upcycling Initialization

Sparse upcycling involves taking a dense model and expanding it into an MoE by duplicating its MLP layers as experts.

```yaml
base_model: BEE-spoke-data/smol_llama-220M-GQA
gate_mode: random
dtype: bfloat16
experts:
  - source_model: BEE-spoke-data/smol_llama-220M-GQA
  - source_model: BEE-spoke-data/smol_llama-220M-GQA
  - source_model: BEE-spoke-data/smol_llama-220M-GQA
  - source_model: BEE-spoke-data/smol_llama-220M-GQA
  - source_model: BEE-spoke-data/smol_llama-220M-GQA
  - source_model: BEE-spoke-data/smol_llama-220M-GQA
  - source_model: BEE-spoke-data/smol_llama-220M-GQA
  - source_model: BEE-spoke-data/smol_llama-220M-GQA
```

Sources: [docs/moe.md:74-90]()

## Implementation Details

### Router Weight Generation

Router weights are generated in `get_gate_params` [mergekit/moe/router.py:71-143]().

- **"hidden"**: Evaluates prompts through the base model using `get_hidden_states` [mergekit/moe/router.py:18-36]().
- **"cheap_embed"**: Uses `get_cheap_embedding` to compute an average embedding vector [mergekit/moe/router.py:39-57]().
- **"random"**: Uses `torch.randn`.
- **"uniform_random"**: Uses `torch.rand` scaled by `sqrt(1.0 / hidden_size)`.

### Tensor Operations

The `copy_tensor_out` function in `mergekit/moe/common.py` is the workhorse for moving weights. It handles:
- Expert-specific scaling via `residual_scale`.
- Adding noise via `noise_scale`.
- Precision conversion to `out_dtype`.
- Sharding via `TensorWriter`.

Sources: [mergekit/moe/common.py:18-103]()

## Command-line Options

The `mergekit-moe` CLI [mergekit/scripts/moe.py:142-202]() accepts several performance and safety flags:

| Option | Description |
|--------|-------------|
| `--load-in-4bit` | Load model in 4-bit precision for computing hidden states |
| `--load-in-8bit` | Load model in 8-bit precision for computing hidden states |
| `--i-understand-this-is-not-useful-without-training` | Override warning when creating a model with all identical experts |
| `--copy-tokenizer` | Save the base model's tokenizer to the output path |

Sources: [mergekit/scripts/moe.py:142-183]()

---

# Page: Evolutionary Optimization

# Evolutionary Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/evolve.md](docs/evolve.md)
- [mergekit/evo/__init__.py](mergekit/evo/__init__.py)
- [mergekit/evo/actors.py](mergekit/evo/actors.py)
- [mergekit/evo/config.py](mergekit/evo/config.py)
- [mergekit/evo/genome.py](mergekit/evo/genome.py)
- [mergekit/evo/helpers.py](mergekit/evo/helpers.py)
- [mergekit/evo/monkeypatch.py](mergekit/evo/monkeypatch.py)
- [mergekit/evo/strategy.py](mergekit/evo/strategy.py)
- [mergekit/scripts/evolve.py](mergekit/scripts/evolve.py)

</details>



This page documents `mergekit-evolve`, the evolutionary merge optimization subsystem. It covers the configuration schema, how the merge parameter space (genome) is defined and encoded, the CMA-ES optimization loop, the three evaluation scheduling strategies, the two evaluation modes (on-disk and in-memory), Ray-based distribution, and Weights & Biases integration.

For details on the underlying merge execution that runs inside each evaluation, see the merge methods documentation in [Merge Methods](#3) and the core execution pipeline in [MergePlanner and Execution](#5.2).

---

## Overview

`mergekit-evolve` treats merge hyperparameters (weights, densities, interpolation coefficients) as a continuous vector and uses **CMA-ES** (Covariance Matrix Adaptation Evolution Strategy) to search for the combination that maximizes a score computed by the [EleutherAI LM Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness). Each candidate solution ("genotype") is decoded into a full `MergeConfiguration`, merged, and evaluated. Results are fed back to the CMA-ES optimizer.

This approach is inspired by SakanaAI's *Evolutionary Optimization of Model Merging Recipes* paper.

**Entry point:** `mergekit/scripts/evolve.py` — registered as `mergekit-evolve` in `pyproject.toml`.

Sources: [mergekit/scripts/evolve.py:1-50](), [docs/evolve.md:1-10]()

---

## Configuration Schema

### `EvolMergeConfiguration`

Defined in [mergekit/evo/config.py:24-32]().

| Field | Type | Default | Description |
|---|---|---|---|
| `genome` | `ModelGenomeDefinition` | required | Defines the parameter search space |
| `tasks` | `List[TaskConfiguration]` | required | Evaluation tasks and weights |
| `limit` | `Optional[int]` | `None` | Max samples per task during evaluation |
| `num_fewshot` | `Optional[int]` | `None` | Few-shot examples per task |
| `shuffle` | `bool` | `False` | Shuffle evaluation datasets |
| `random_init` | `bool` | `False` | Start from random vs. uniform genotype |
| `apply_chat_template` | `bool` | `True` | Apply chat template during evaluation |
| `fewshot_as_multiturn` | `bool` | `True` | Use multiturn format for few-shot |

### `ModelGenomeDefinition`

Defined in [mergekit/evo/genome.py:29-53]().

| Field | Type | Default | Description |
|---|---|---|---|
| `models` | `List[ModelReference]` | required | Candidate models available for merging |
| `merge_method` | `str` | required | One of: `linear`, `task_arithmetic`, `ties`, `dare_ties`, `slerp` |
| `base_model` | `Optional[ModelReference]` | `None` | Base model (required for TA-based methods) |
| `tokenizer_source` | `Optional[str]` | `None` | Tokenizer source hint |
| `layer_granularity` | `int` | `0` | Number of layers per parameter group (`0` = single group) |
| `normalize` | `Optional[bool]` | `None` | Override normalize flag; defaults per-method if `None` |
| `allow_negative_weights` | `bool` | `False` | If `False`, weights are absolute-valued |
| `filters` | `Optional[List[str]]` | `None` | Weight name substrings for per-component parameters |
| `smooth` | `bool` | `False` | Interpolate parameters across layers instead of step function |

### `TaskConfiguration`

Defined in [mergekit/evo/config.py:12-22]().

| Field | Type | Default | Description |
|---|---|---|---|
| `name` | `str` | required | lm-eval task name |
| `weight` | `float` | `1.0` | Contribution to aggregate score |
| `metric` | `str` | `"acc,none"` | lm-eval metric key |

A plain string is accepted as shorthand: `"arc_easy"` is equivalent to `{"name": "arc_easy"}`.

The final score is the weighted sum: `score = Σ (results[task.name][task.metric] * task.weight)`.

Sources: [mergekit/evo/config.py:1-87](), [mergekit/evo/genome.py:29-53]()

---

## Example Configuration

```yaml
genome:
  models:
    - mistralai/Mistral-7B-v0.1
    - some-org/finetuned-model-a
    - some-org/finetuned-model-b
  merge_method: dare_ties
  base_model: mistralai/Mistral-7B-v0.1
  layer_granularity: 8
  normalize: false
  allow_negative_weights: true
  filters:
    - self_attn
    - mlp

tasks:
  - name: my_custom_task
    weight: 1.0
    metric: "acc,none"
  - name: perplexity_task
    weight: -1.0
    metric: "word_perplexity,none"
```

Sources: [docs/evolve.md:27-50]()

---

## Genome Encoding

The `ModelGenome` class ([mergekit/evo/genome.py:56-371]()) manages the mapping between the flat numeric vector used by CMA-ES and the structured `MergeConfiguration`.

### Genotype Tensor Shape

The genotype is a 4D tensor of shape:

```
(n_layer_groups, n_models, n_param_sets, n_params)
```

Where:
- `n_layer_groups` = `num_layers / layer_granularity` (or `1` if `layer_granularity == 0`)
- `n_models` = number of models in `genome.models`
- `n_param_sets` = `len(filters) + 1`
- `n_params` = number of parameters for the merge method

### Method Parameter Mapping

Defined as `METHOD_PARAM_MAPS` in [mergekit/evo/genome.py:16-22]():

| Method | Parameters |
|---|---|
| `linear` | `weight` |
| `task_arithmetic` | `weight` |
| `ties` | `weight`, `density` |
| `dare_ties` | `weight`, `density` |
| `slerp` | `t` |

### Genotype Decoding

**Diagram: Genotype → MergeConfiguration**

```mermaid
flowchart TD
    G["genotype tensor\n(n_layer_groups, n_models,\nn_param_sets, n_params)"]
    G --> SM{"merge_method\n== slerp?"}
    SM -->|"yes"| SL["_slerp_slices()\ntop-2 models by weight\ncompute t via softmax"]
    SM -->|"no"| SB{"smooth == True?"}
    SB -->|"yes"| SC["_smooth_config_models()\nparameters as list\nfor interpolation across layers"]
    SB -->|"no"| SD["_discrete_config_slices()\none slice per layer_group\nfilter-based conditional params"]
    SL --> MC["MergeConfiguration\n(genotype_merge_config)"]
    SC --> MC
    SD --> MC
```

Sources: [mergekit/evo/genome.py:97-154]()

The `_discrete_config_slices` method generates one output slice per layer group, with per-model parameter values optionally split by `filters`. The `_smooth_config_models` method instead produces a model-level config where each parameter is a list of values across layer groups, which mergekit's `ConditionalParameter` system interpolates at runtime.

For `slerp`, the two models with the highest weights at each layer group are selected via `torch.topk`, and `t` is the softmax-normalized weight of the second model.

Sources: [mergekit/evo/genome.py:156-316]()

---

## CMA-ES Optimization Loop

The main loop is in [mergekit/scripts/evolve.py:124-376]().

**Diagram: CMA-ES Loop**

```mermaid
sequenceDiagram
    participant main as "main()"
    participant cma as "cma.fmin2()"
    participant pe as "parallel_evaluate()"
    participant strat as "EvaluationStrategy"
    participant cb as "progress_callback()"

    main->>cma: "fmin2(parallel_objective=parallel_evaluate, x0, sigma0)"
    loop "each generation"
        cma->>pe: "List[np.ndarray] genotypes"
        pe->>strat: "evaluate_genotypes(genotypes)"
        strat-->>pe: "List[{score, results}]"
        pe-->>cma: "List[float] negative scores"
        cma->>cb: "es (CMAEvolutionStrategy)"
        cb->>cb: "save best_config.yaml"
        cb->>cb: "log to wandb (optional)"
    end
    cma-->>main: "xbest, es"
    main->>main: "run_merge(best_config, final_model)"
```

Key implementation details:
- `x0` is initialized by `genome.initial_genotype(random=config.random_init).view(-1).numpy()` — a flat 1D array
- Scores are **negated** before returning to CMA-ES (`-x["score"]`) because CMA-ES minimizes
- `sigma0` defaults to `1/6`; `maxfevals` defaults to `100`
- `progress_callback` writes `best_config.yaml` to `storage_path` every time a new best is found

Sources: [mergekit/scripts/evolve.py:265-376]()

---

## Evaluation Strategies

Three strategies, all inheriting from `EvaluationStrategyBase` ([mergekit/evo/strategy.py:25-56]()), are selectable via `--strategy`.

**Diagram: Strategy Class Hierarchy**

```mermaid
classDiagram
    class EvaluationStrategyBase {
        +config EvolMergeConfiguration
        +genome ModelGenome
        +merge_options MergeOptions
        +num_gpus int
        +task_manager TaskManager
        +evaluate_genotypes(genotypes) List~dict~
        +evaluate_genotype(genotype) dict
    }

    class ActorPoolEvaluationStrategy {
        +actor_cls InMemoryMergeEvaluator|OnDiskMergeEvaluator
        +actor_pool ray.util.ActorPool
        +evaluate_genotypes(genotypes) List~dict~
    }

    class BufferedRayEvaluationStrategy {
        +actor BufferedRayEvaluationStrategyActor
        +evaluate_genotypes(genotypes) List~dict~
    }

    class SerialEvaluationStrategy {
        +evaluate_genotypes(genotypes) List~dict~
    }

    EvaluationStrategyBase <|-- ActorPoolEvaluationStrategy
    EvaluationStrategyBase <|-- BufferedRayEvaluationStrategy
    EvaluationStrategyBase <|-- SerialEvaluationStrategy
```

Sources: [mergekit/evo/strategy.py:25-316]()

### `ActorPoolEvaluationStrategy` (`--strategy pool`)

- Creates one Ray actor per GPU (`num_gpus` actors total)
- Uses `ray.util.ActorPool.map()` for parallel evaluation
- Actor is either `OnDiskMergeEvaluator` or `InMemoryMergeEvaluator` depending on `--in-memory`
- Guarantees merge and evaluation happen on the same node/GPU

### `BufferedRayEvaluationStrategy` (`--strategy buffered`)

- Spawns a single `BufferedRayEvaluationStrategyActor` with `max_concurrency=1000`
- That actor maintains three queues: `merging`, `merged` (ready for eval), `evaluating`
- Overlaps merge and evaluation on the same GPU when VRAM permits
- Does **not** support `--in-memory`
- Best for single-node setups or fast shared filesystems

### `SerialEvaluationStrategy` (`--strategy serial`)

- Uses Ray placement groups (`STRICT_PACK`) per genotype to pin merge+eval to the same node
- Submits all evaluations as independent Ray remote tasks
- Does **not** support `--in-memory`

| Strategy | In-Memory | Multi-Node | Overlaps Merge+Eval |
|---|---|---|---|
| `pool` | ✓ | ✓ | ✗ |
| `buffered` | ✗ | ✗ (shared FS only) | ✓ |
| `serial` | ✗ | ✓ | ✗ |

Sources: [mergekit/evo/strategy.py:59-315]()

---

## Evaluation Actors

Both actor classes inherit from `MergeActorBase` ([mergekit/evo/actors.py:48-76]()) and are decorated with `@ray.remote(num_cpus=1, num_gpus=1)`.

**Diagram: Actor Evaluation Flow**

```mermaid
flowchart LR
    subgraph "OnDiskMergeEvaluator"
        OD1["evaluate_genotype(genotype)"]
        OD2["merge_model()\nrun_merge() → tempdir"]
        OD3["evaluate_model()\nlm_eval.simple_evaluate()"]
        OD4["shutil.rmtree(merged_path)"]
        OD1 --> OD2 --> OD3 --> OD4
    end

    subgraph "InMemoryMergeEvaluator"
        IM1["evaluate_genotype(genotype)"]
        IM2["genome.genotype_merge_config()"]
        IM3["_maybe_init_model()\nAutoModelForCausalLM.from_config()"]
        IM4["MergePlanner.plan_in_memory()"]
        IM5["Executor.run()\ncopy tensors into model.named_parameters()"]
        IM6["_eval_model()"]
        IM1 --> IM2 --> IM3 --> IM4 --> IM5 --> IM6
    end
```

Sources: [mergekit/evo/actors.py:79-354]()

### `OnDiskMergeEvaluator`

Defined at [mergekit/evo/actors.py:79-121]().

1. Calls `merge_model()` from [mergekit/evo/helpers.py:95-110](), which calls `run_merge()` and writes the model to a temp directory under `model_storage_path`
2. Calls `evaluate_model()` from [mergekit/evo/helpers.py:50-90](), which loads the merged model via `lm_eval` and cleans up the temp directory when done

### `InMemoryMergeEvaluator`

Defined at [mergekit/evo/actors.py:124-353]().

1. Decodes the genotype to a `MergeConfiguration` via `genome.genotype_merge_config()`
2. Calls `_maybe_init_model()` to lazily construct an uninitialized model (`NoInit` context manager suppresses weight initialization)
3. Uses `MergePlanner.plan_in_memory()` and `Executor` to compute merged tensors and copy them directly into `model.named_parameters()`
4. Handles vLLM's packed QKV/gate-up projections via `stacked_mapping` [mergekit/evo/actors.py:291-298]()
5. Calls `_eval_model()` on the already-loaded model instance

This avoids disk I/O and model reload overhead at the cost of implementation fragility (direct manipulation of vLLM and transformers internals).

Sources: [mergekit/evo/actors.py:124-353](), [mergekit/evo/helpers.py:26-118]()

---

## Model Pre-processing (Resharding)

Before optimization begins, input models are optionally converted to single-shard safetensors via `_reshard_model()` ([mergekit/scripts/evolve.py:378-420]()). This:

- Merges any LoRA adapters on the source model
- Loads and re-saves the model as a single safetensors shard (`out_shard_size=1_000_000_000_000`)
- Caches the resharded copy under `storage_path/input_models/<unique_id>/`
- Replaces `ModelReference` objects in the genome with local paths

This is controlled by `--reshard/--no-reshard` (default: on).

Sources: [mergekit/scripts/evolve.py:203-241](), [mergekit/scripts/evolve.py:378-420]()

---

## Benchmark Task Guard

`check_for_naughty_config()` ([mergekit/evo/config.py:52-86]()) raises a `ValueError` if any task name starts with a prefix from `NAUGHTY_PREFIXES` (e.g., `mmlu`, `hellaswag`, `arc_`, `gsm8k`, etc.).

This prevents direct optimization against common public benchmark test sets. To override, pass `--i-understand-the-depths-of-the-evils-i-am-unleashing`.

Sources: [mergekit/evo/config.py:35-86]()

---

## Weights & Biases Integration

When `--wandb` is passed, the script:

1. Initializes a W&B run with the full `EvolMergeConfiguration` as config
2. After each generation logs:
   - `best_score` and `evaluations` count
   - `best_genome` and `mean_genome` as `wandb.Table` objects (via `genome.genotype_to_param_arrays()`)
   - Per-task metric statistics (`mean`, `max`, `min`) across the population
3. Saves `best_config.yaml` as a `wandb.Artifact` named `best_config` whenever a new best is found

Sources: [mergekit/scripts/evolve.py:177-184](), [mergekit/scripts/evolve.py:269-342]()

---

## CLI Reference

```
mergekit-evolve [OPTIONS] GENOME_CONFIG_PATH
```

| Option | Default | Description |
|---|---|---|
| `--storage-path PATH` | required | Path for models, cache, and output |
| `--strategy {pool,buffered,serial}` | `pool` | Evaluation scheduling strategy |
| `--in-memory / --no-in-memory` | off | Keep model in RAM, update tensors directly |
| `--vllm / --no-vllm` | off | Use vLLM backend for lm-eval |
| `--max-fevals INT` | `100` | CMA-ES function evaluation budget |
| `--sigma0 FLOAT` | `1/6` | Initial CMA-ES step size |
| `--num-gpus INT` | auto-detect | GPU count across cluster |
| `--merge-cuda / --no-merge-cuda` | on | Use CUDA for merging |
| `--trust-remote-code` | off | Pass to transformers |
| `--allow-crimes` | off | Allow cross-architecture merges |
| `--random-seed INT` | `0` | RNG seed |
| `--batch-size INT` | `None` | lm-eval batch size |
| `--reshard / --no-reshard` | on | Convert to single-shard safetensors first |
| `--save-final-model / --no-save-final-model` | on | Save best model after optimization |
| `--timeout FLOAT` | `None` | Wall-clock time limit in seconds |
| `--load-in-8bit` | off | BitsAndBytes 8-bit evaluation |
| `--load-in-4bit` | off | BitsAndBytes 4-bit (nf4) evaluation |
| `--force-population-size INT` | `None` | Override CMA-ES population size |
| `--wandb / --no-wandb` | off | Enable W&B logging |
| `--wandb-project STR` | `mergekit-evolve` | W&B project name |
| `--wandb-entity STR` | `None` | W&B entity name |
| `--task-search-path STR` (repeatable) | `[]` | Custom lm-eval task directories |
| `--i-understand-the-depths-of-the-evils-i-am-unleashing` | off | Allow benchmark tasks |

Sources: [mergekit/scripts/evolve.py:42-124]()

---

## Output

| Path | Content |
|---|---|
| `<storage-path>/best_config.yaml` | `MergeConfiguration` YAML for best genotype found so far |
| `<storage-path>/final_model/` | Fully merged model (if `--save-final-model`) |
| `<storage-path>/input_models/` | Resharded input model copies |
| `<storage-path>/merged/` | Temporary per-evaluation merge outputs |
| `<storage-path>/transformers_cache/` | HF model download cache |

Sources: [mergekit/scripts/evolve.py:188-201](), [mergekit/scripts/evolve.py:289-299](), [mergekit/scripts/evolve.py:373-375]()

---

# Page: Multi-Stage and Raw PyTorch Merging

# Multi-Stage and Raw PyTorch Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/multimerge.md](docs/multimerge.md)
- [mergekit/scripts/extract_lora.py](mergekit/scripts/extract_lora.py)
- [mergekit/scripts/merge_raw_pytorch.py](mergekit/scripts/merge_raw_pytorch.py)
- [mergekit/scripts/moe.py](mergekit/scripts/moe.py)
- [mergekit/scripts/multimerge.py](mergekit/scripts/multimerge.py)

</details>



This page covers two CLI tools that extend MergeKit beyond single-step, architecture-aware merging:

- **`mergekit-multimerge`** — chains multiple standard merge recipes together into a dependency graph, where intermediate outputs can feed into later stages.
- **`mergekit-pytorch`** — merges arbitrary PyTorch checkpoints directly by tensor name, with no model architecture awareness required.

For the primary single-step YAML-driven merge workflow, see [YAML-based Merging](4.1). For the underlying task execution graph that both tools rely on, see [Task Execution Framework](2.3).

---

## mergekit-multimerge

**Source:** [mergekit/scripts/multimerge.py:1-17]()

### Purpose

`mergekit-multimerge` allows you to express multiple `mergekit-yaml`-compatible merge recipes in a single YAML file, where named intermediate merges can be referenced by later recipes as input models. The tool resolves dependencies automatically and executes stages in topological order.

### Configuration Format

The config file is a **multi-document YAML** (documents separated by `---`). Each document is a standard `MergeConfiguration` with one additional optional field:

| Field | Required | Description |
|---|---|---|
| `name` | No | Identifier for this merge. Required for all but the final merge. |
| `merge_method` | Yes | Standard mergekit merge method name. |
| `models` | Yes | List of input models. Can reference prior `name` values. |
| `base_model` | Varies | Base model; can also be a prior `name`. |
| Other fields | — | Any field valid in a standard `MergeConfiguration`. |

At most one document may omit `name`; that document is the final merge and its output goes to `--out-path`. [mergekit/scripts/multimerge.py:91-100]()

**Example multi-document config:**

```yaml
name: bio-linear
merge_method: linear
models:
  - model: mistralai/Mistral-7B-v0.1
  - model: BioMistral/BioMistral-7B
parameters:
  weight: 0.5
---
name: hermes-slerp
merge_method: slerp
base_model: bio-linear        # references the first stage
models:
  - model: NousResearch/Hermes-2-Pro-Mistral-7B
parameters:
  t: 0.5
---
# Final merge — no name, output goes to --out-path
merge_method: dare_ties
base_model: mistralai/Mistral-7B-v0.1
models:
  - model: hermes-slerp       # references the second stage
    parameters:
      density: 0.6
      weight: 0.7
  - model: teknium/OpenHermes-2.5-Mistral-7B
    parameters:
      density: 0.8
      weight: 0.3
```

When a model path matches a known `name`, the `patched_config` function rewrites it to the full intermediate directory path before passing the config to `run_merge`. [mergekit/scripts/multimerge.py:124-169]()

### CLI Options

```bash
mergekit-multimerge <config_file> --intermediate-dir <dir> [--out-path <path>] [--lazy/--no-lazy] [merge-options]
```

| Option | Default | Description |
|---|---|---|
| `--intermediate-dir` / `-I` | *(required)* | Directory where intermediate merges are saved. [mergekit/scripts/multimerge.py:72-77]() |
| `--out-path` | *(required if unnamed)* | Output path for the final unnamed merge. [mergekit/scripts/multimerge.py:65-70]() |
| `--lazy` / `--no-lazy` | `--lazy` | Skip any stage where output already exists. [mergekit/scripts/multimerge.py:79-82]() |

All standard `MergeOptions` flags also apply and are forwarded to each inner `run_merge` call. [mergekit/scripts/multimerge.py:101-116]()

### Internal Architecture

**Execution flow diagram:**

```mermaid
graph TD
    subgraph CLI ["mergekit-multimerge CLI"]
        main["main()"]
    end

    subgraph ConfigParsing ["Config Loading & Patching"]
        load["load_config()"]
        patch["patched_config()"]
    end

    subgraph TaskGraph ["Task Generation"]
        MT["make_tasks()"]
        MMT["MergeModelTask (Task[str])"]
    end

    subgraph Exec ["Execution"]
        EX["Executor (cpu/cpu)"]
        RM["run_merge()"]
    end

    main --> load
    load --> patch
    patch --> MT
    MT --> MMT
    MMT --> EX
    EX -- "execute()" --> J{"Lazy Check"}
    J -- "False" --> RM
    RM -- "recurses to" --> MMT
```
Sources: [mergekit/scripts/multimerge.py:63-122](), [mergekit/scripts/multimerge.py:171-212]()

**Key classes and functions:**

```mermaid
classDiagram
    class MergeModelTask {
        +config_yaml: str
        +name: str
        +input_merges: ImmutableMap[str, MergeModelTask]
        +options: MergeOptions
        +out_path: str
        +lazy: bool
        +arguments() dict
        +execute(**kwargs) str
    }
    class MergeConfiguration {
        +merge_method: str
        +models: list
        +base_model: Optional[str]
    }
    class Executor {
        +execute()
    }
    MergeModelTask ..> MergeConfiguration : "deserializes config_yaml"
    MergeModelTask ..> Executor : "uses Executor for DAG"
    MergeModelTask --> MergeModelTask : "depends on"
```
Sources: [mergekit/scripts/multimerge.py:28-60](), [mergekit/scripts/multimerge.py:171-212]()

### Dependency Resolution

`load_config` produces two dictionaries: `merge_configs` (name → `MergeConfiguration`) and `dependencies` (name → set of names that must run first). `make_tasks` then builds `MergeModelTask` instances recursively, passing dependent tasks via `input_merges`. The outer `Executor` resolves the DAG and runs tasks in order. [mergekit/scripts/multimerge.py:171-212]()

Cycle detection is implemented in `make_tasks` via a `touched` set — a `ValueError` is raised if a name is encountered twice during recursion. [mergekit/scripts/multimerge.py:187-189]()

### Lazy Skip Behavior

When `--lazy` is active (the default), `MergeModelTask.execute` checks whether both `config.json` and any of the model weight files listed in `MODEL_CHECK_FILENAMES` already exist at the output path. [mergekit/scripts/multimerge.py:39-49]()

`MODEL_CHECK_FILENAMES` covers:
- `model.safetensors`
- `pytorch_model.bin`
- `model.safetensors.index.json`
- `pytorch_model.bin.index.json`

Sources: [mergekit/scripts/multimerge.py:20-25]()

---

## mergekit-pytorch

**Source:** [mergekit/scripts/merge_raw_pytorch.py:1-22]()

### Purpose

`mergekit-pytorch` merges raw PyTorch checkpoint files directly, operating on tensors by name without any model architecture detection. It uses the same merge methods as `mergekit-yaml` but skips the architecture-aware planning layer entirely. [mergekit/scripts/merge_raw_pytorch.py:75-81]()

### Configuration Format

The config is a YAML file parsed into `RawPyTorchMergeConfig`:

| Field | Type | Description |
|---|---|---|
| `merge_method` | `str` | Any registered merge method name. |
| `models` | `List[InputModelDefinition]` | Input model paths and per-model parameters. |
| `base_model` | `Optional[str]` | Base model path. |
| `parameters` | `Optional[Dict]` | Global merge parameters. |
| `dtype` | `Optional[str]` | Target tensor dtype. |

Sources: [mergekit/scripts/merge_raw_pytorch.py:24-35]()

### CLI Options

```bash
mergekit-pytorch <config_path> <out_path> [--tensor-intersection] [--tensor-union] [merge-options]
```

| Option | Default | Description |
|---|---|---|
| `--tensor-intersection` / `-i` | `False` | Only merge tensors present in **all** input models. |
| `--tensor-union` / `-u` | `False` | Merge tensors present in **any** input model. |

Sources: [mergekit/scripts/merge_raw_pytorch.py:118-121]()

### Tensor Handling Modes

```mermaid
flowchart LR
    A["Tensor Check"] --> B{"Present in all?"}
    B -- "Yes" --> C["Standard Merge"]
    B -- "No" --> D{"Flags"}
    D -- "--tensor-intersection" --> E["Skip Tensor"]
    D -- "--tensor-union" --> F["Merge partial set"]
    D -- "None" --> G["RuntimeError"]
```
Sources: [mergekit/scripts/merge_raw_pytorch.py:112-130]()

### Internal Architecture

```mermaid
graph TD
    subgraph Input ["Input Layer"]
        RPC["RawPyTorchMergeConfig"]
        SLC["SimpleLoaderCache"]
    end

    subgraph Tasks ["Task Generation"]
        SLT["SimpleLoadTensor"]
        ST["SaveTensor"]
        FM["FinalizeModel"]
    end

    subgraph Exec ["Execution Engine"]
        EX2["Executor"]
        MM["MergeMethod.make_task()"]
    end

    RPC --> SLC
    SLC --> SLT
    SLT --> MM
    MM --> ST
    ST --> FM
    FM --> EX2
```
Sources: [mergekit/scripts/merge_raw_pytorch.py:75-166]()

**Key classes:**

```mermaid
classDiagram
    class RawPyTorchMergeConfig {
        +merge_method: str
        +models: List[InputModelDefinition]
        +dtype: Optional[str]
    }
    class SimpleLoaderCache {
        +loaders: Dict[str, LazyTensorLoader]
        +get(model: str) LazyTensorLoader
    }
    class SimpleLoadTensor {
        +model: str
        +tensor_name: str
        +execute() Tensor
    }
    SimpleLoadTensor ..> SimpleLoaderCache : "requests tensor"
```
Sources: [mergekit/scripts/merge_raw_pytorch.py:24-73]()

### Parameter Construction

`construct_param_dicts` evaluates parameters for each tensor using the `evaluate_setting` function. Parameters are resolved in this precedence:
1. Per-model `parameters` in `InputModelDefinition`.
2. Global `parameters` in `RawPyTorchMergeConfig`.
3. Method default value.

Sources: [mergekit/scripts/merge_raw_pytorch.py:169-207]()

---

## Comparison of the Two Tools

| Feature | `mergekit-multimerge` | `mergekit-pytorch` |
|---|---|---|
| Entry point | `mergekit-multimerge` | `mergekit-pytorch` |
| Source file | `mergekit/scripts/multimerge.py` | `mergekit/scripts/merge_raw_pytorch.py` |
| Architecture awareness | Yes | No |
| Multi-stage support | Yes — explicit graph | No — flat single merge |
| Intermediate caching | Yes — `--lazy` flag | No |
| Tensor set handling | N/A (arch-driven) | Intersection / union / strict |

Sources: [mergekit/scripts/multimerge.py](), [mergekit/scripts/merge_raw_pytorch.py]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/merge.py](mergekit/merge.py)
- [mergekit/plan.py](mergekit/plan.py)

</details>



This page describes how MergeKit's internal subsystems assemble into the core merge pipeline. Each major subsystem has its own dedicated page:

| Subsystem | Page |
|---|---|
| IO System and TensorWriter | [IO System and TensorWriter](#5.1) |
| MergePlanner and Execution | [MergePlanner and Execution](#5.2) |
| Model Architecture Handling | [Model Architecture Handling](#5.3) |
| Tokenizer System | [Tokenizer System](#5.4) |
| Model Card Generation | [Model Card Generation](#5.5) |

For usage information, see [Core Concepts](#2). For details about specific merge methods, see [Merge Methods](#3).

## System Overview

MergeKit's architecture follows a layered design. The top-level entry point is `run_merge` in `mergekit/merge.py`, which orchestrates configuration handling, architecture detection, merge planning, task execution, and output finalization.

**Top-level pipeline components**

```mermaid
graph TB
    subgraph "Configuration Layer"
        MC["MergeConfiguration"]
        CR["ConfigReader"]
    end

    subgraph "Architecture Layer"
        AI["get_architecture_info()"]
        MAI["ModelArchitecture"]
    end

    subgraph "Planning Layer"
        MP["MergePlanner"]
        MM["MergeMethod"]
    end

    subgraph "Execution Layer"
        EX["Executor / MultiGPUExecutor"]
        TK["Task (graph.py)"]
    end

    subgraph "I/O Layer"
        LC["LoaderCache"]
        TW["TensorWriter"]
        LTL["LazyTensorLoader"]
    end

    subgraph "Output Layer"
        TOK["build_tokenizer()"]
        CARD["generate_card()"]
        CFG["cfg_out.save_pretrained()"]
    end

    MC --> CR
    CR --> MP
    MC --> AI
    AI --> MAI
    MAI --> MP
    MP --> MM
    MP --> EX
    EX --> TK
    TK --> LC
    TK --> TW
    LC --> LTL
    EX --> TOK
    EX --> CARD
    EX --> CFG
```

Sources: [mergekit/merge.py:30-156](), [mergekit/plan.py:37-381](), [mergekit/graph.py:26-106](), [mergekit/graph.py:107-309]()

## Package Structure

The codebase is organized into several Python packages under `mergekit/`:

| Package | Contents |
|---|---|
| `mergekit/` | Top-level: `merge.py`, `graph.py`, `plan.py`, `common.py`, `config.py`, `options.py` |
| `mergekit/io/` | `TensorWriter`, `LazyTensorLoader`, `ShardedTensorIndex`, IO task classes |
| `mergekit/merge_methods/` | `MergeMethod` base class and all method implementations |
| `mergekit/architecture/` | `ModelArchitecture`, `WeightInfo`, architecture detection |
| `mergekit/tokenizer/` | `build_tokenizer`, `TokenizerInfo`, `PermutedEmbeddings` |
| `mergekit/moe/` | MoE upcycling support |
| `mergekit/evo/` | Evolutionary optimization |
| `mergekit/scripts/` | CLI entrypoints |
| `mergekit/_data/architectures/` | JSON architecture definition files |
| `mergekit/_data/chat_templates/` | Jinja chat template files |

Sources: [pyproject.toml:54-68]()

## Core Components

### Configuration System

The configuration system defines what models to merge and how to merge them. The primary data structure is `MergeConfiguration`, which supports three specification formats:

| Format | Field | Use Case |
|---|---|---|
| Model list | `models` | Simple combination of whole models |
| Slice list | `slices` | Combining specific layer ranges from different models |
| Module map | `modules` | Complex merges with independently-configured modules |

`ConfigReader` resolves parameters at runtime, supporting hierarchical lookup across global, module, slice, and per-model scopes. Gradient parameters allow values to change progressively across layers.

See [Configuration System](#2.1) for full details.

**Configuration and model reference class relationships**

```mermaid
classDiagram
    class MergeConfiguration {
        +modules: Dict
        +slices: List
        +models: List
        +merge_method: str
        +base_model: ModelReference
        +dtype: str
        +tokenizer: TokenizerConfig
        +parameters: Dict
        +referenced_models()
        +to_yaml()
    }

    class ModelReference {
        +model: ModelPath
        +lora: ModelPath
        +override_architecture: str
        +merged()
        +config()
        +local_path()
        +tensor_index()
        +lazy_loader()
    }

    class ModelPath {
        +path: str
        +revision: str
    }

    MergeConfiguration --> ModelReference : "base_model"
    ModelReference --> ModelPath : "model"
    ModelReference --> ModelPath : "lora"
```

Sources: [mergekit/config.py:16-137](), [mergekit/common.py:61-220]()

### Model Architecture Handling

Architecture detection runs before planning. `get_architecture_info` in `mergekit/architecture/__init__.py` inspects each input model's `config.json` to identify its architecture and returns a `ModelArchitecture` object [mergekit/merge.py:42](). This drives which weight names are merged, how layers are numbered, and what the vocabulary-size config key is.

Architecture definitions are stored as JSON files under `mergekit/_data/architectures/`. See [Model Architecture Handling](#5.3) for full details.

### Merge Planning

`MergePlanner` (in `mergekit/plan.py`) translates a `MergeConfiguration` and a `ModelArchitecture` into a flat list of `Task` instances. It calls `plan_to_disk()` (writing to disk) or `plan_in_memory()` (returning tensors directly) [mergekit/plan.py:328-381]().

**MergePlanner internal call flow**

```mermaid
flowchart TB
    subgraph "MergePlanner (plan.py)"
        PTD["plan_to_disk()"]
        PIM["plan_in_memory()"]
        PM["plan_module()"]
        PS["plan_slice()"]
        PL["plan_layer()"]
        PT["plan_tensor()"]
        NC["normalize_config()"]
    end

    MC["MergeConfiguration"] --> PTD
    AI["ModelArchitecture"] --> PTD
    OPT["MergeOptions"] --> PTD
    PTD --> NC
    NC --> PM --> PS --> PL --> PT
    PT --> TL["List[Task]"]
```

`MergePlanner` is responsible for:
- Converting `models`, `slices`, and `modules` formats into a unified internal representation via `normalize_config()` [mergekit/plan.py:90-156]().
- Resolving which `WeightInfo` entries to include in output.
- Calling `MergeMethod.make_task()` for each tensor [mergekit/plan.py:228-232]().
- Setting up tokenizer tasks when `tokenizer_source` is set [mergekit/plan.py:61-74]().

See [MergePlanner and Execution](#5.2) for full details on `MergePlanner`, `LoaderCache`, and the IO task classes.

### Task Execution System

The task graph system in `mergekit/graph.py` provides the execution backbone. Tasks are pure, immutable models that declare their dependencies via `arguments()` and their computation via `execute()` [mergekit/graph.py:26-106]().

**Task class hierarchy and Executor**

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +arguments() Dict
        +execute(**kwargs) ValueT
        +priority() int
        +group_label() Optional[str]
        +uses_accelerator() bool
        +main_thread_only() bool
        +duplicate_per_gpu() bool
    }

    class LoadTensor {
        +arguments()
        +execute()
    }

    class GatherTensors {
        +arguments()
        +execute()
    }

    class SaveTensor {
        +arguments()
        +execute()
    }

    class TensorWriterTask {
        +arguments()
        +execute()
    }

    class FinalizeModel {
        +arguments()
        +execute()
    }

    class Executor {
        +math_device: device
        +storage_device: device
        +universe: TaskUniverse
        +schedule: ExecutionSchedule
        +run() Iterator
        +execute()
    }

    Task <|-- LoadTensor
    Task <|-- GatherTensors
    Task <|-- SaveTensor
    Task <|-- TensorWriterTask
    Task <|-- FinalizeModel
    Executor --> Task : "schedules and runs"
```

`Executor` builds a `TaskUniverse` from the target task list, builds an execution schedule, and then executes tasks in order — moving tensors between `storage_device` and `math_device` as needed, and evicting intermediate results once they are no longer referenced [mergekit/graph.py:107-309]().

`MultiGPUExecutor` (in `mergekit/multigpu_executor.py`) extends this pattern across multiple GPU workers [mergekit/merge.py:72-75]().

See [Task Execution Framework](#2.3) for a full description.

### Merge Methods Framework

All merge methods implement the `MergeMethod` abstract interface defined in `mergekit/merge_methods/base.py`. The interface's key method is `make_task()`, which returns a `Task` that performs the actual tensor computation.

Methods are registered in `REGISTERED_MERGE_METHODS` and selected by name from the YAML config's `merge_method` field [mergekit/plan.py:58](). See [Merge Methods](#3) for full documentation.

### IO System

The IO subsystem handles reading tensors from disk and writing merged tensors out. Key classes:

| Class | File | Role |
|---|---|---|
| `TensorWriter` | `mergekit/io/tensor_writer.py` | Sharded safetensors/pickle writing with optional async |
| `LazyTensorLoader` | `mergekit/io/` | On-demand tensor loading from sharded checkpoints |
| `ShardedTensorIndex` | `mergekit/io/` | Index of shard filenames to tensor names |
| `LoaderCache` | `mergekit/io/tasks.py` | Per-model `LazyTensorLoader` cache across tasks |

See [IO System and TensorWriter](#5.1) for full details.

## End-to-End Flow

The following sequence diagram traces a complete call to `run_merge` in `mergekit/merge.py`.

**`run_merge` end-to-end execution sequence**

```mermaid
sequenceDiagram
    participant User
    participant run_merge as "run_merge() [merge.py]"
    participant get_arch as "get_architecture_info()"
    participant LoaderCache as "LoaderCache [io/tasks.py]"
    participant MergePlanner as "MergePlanner [plan.py]"
    participant MergeMethod as "MergeMethod.make_task()"
    participant Executor as "Executor [graph.py]"
    participant TensorWriter as "TensorWriter [io/tensor_writer.py]"
    participant card as "generate_card() [card.py]"

    User->>run_merge: "MergeConfiguration, out_path, MergeOptions"
    run_merge->>get_arch: "merge_config, options"
    get_arch-->>run_merge: "ModelArchitecture"
    run_merge->>LoaderCache: "setup(options)"
    run_merge->>MergePlanner: "plan_to_disk(out_path)"
    MergePlanner->>MergeMethod: "make_task() per tensor"
    MergeMethod-->>MergePlanner: "Task instances"
    MergePlanner-->>run_merge: "List[Task] targets"
    run_merge->>Executor: "Executor(targets, math_device, storage_device)"
    loop "for each scheduled task"
        Executor->>LoaderCache: "get tensors via LoadTensor/GatherTensors"
        LoaderCache-->>Executor: "tensor data"
        Executor->>Executor: "execute merge task"
        Executor->>TensorWriter: "SaveTensor / FinalizeModel"
    end
    Executor-->>run_merge: "TokenizerInfo (if tokenizer task ran)"
    run_merge->>run_merge: "_update_config_vocab(), cfg_out.save_pretrained()"
    run_merge->>card: "generate_card(config, yaml, name)"
    card-->>run_merge: "README.md content"
    run_merge->>run_merge: "save tokenizer"
    run_merge-->>User: "merged model on disk"
```

Sources: [mergekit/merge.py:30-156]()

## Key Design Patterns

MergeKit employs several design patterns that ensure the system is maintainable, extensible, and efficient:

1. **Dependency Injection**: Components receive their dependencies explicitly, making them easier to test and reuse.

2. **Task-based Parallelism**: The task abstraction allows for efficient execution with explicit dependencies [mergekit/graph.py:26-106]().

3. **Memory Management**: The executor handles memory efficiently by freeing tensors when they're no longer needed [mergekit/graph.py:263-267]().

4. **Extensible Merge Methods**: New merge methods can be easily added by implementing the `MergeMethod` interface.

5. **Configuration Layers**: Parameters can be specified at multiple levels (global, module, slice, tensor) with inheritance [mergekit/plan.py:182-208]().

6. **Lazy Loading**: Tensors are loaded only when needed to minimize memory usage [mergekit/merge.py:44-61]().

Sources: [mergekit/graph.py:107-309](), [mergekit/plan.py:182-208]()

## Tokenizer System

MergeKit includes a sophisticated tokenizer merging system that allows for combining vocabularies and approximating embeddings for new tokens.

```mermaid
flowchart TB
    subgraph "Token Surgery"
        TS["mergekit-tokensurgeon"]
        LD["load_tokenizer()"]
        GE["get_embeddings()"]
    end

    subgraph "Regular Merge Flow"
        BTK["BuildTokenizer"]
        PE["PermutedEmbeddings"]
    end

    subgraph "Tokenizer Config"
        TC["TokenizerConfig"]
        TKS["tokens"]
        SRC["source"]
    end

    TS --> LD
    LD --> GE
    
    TC --> BTK
    TKS --> PE
    SRC --> BTK
    
    BTK --> PE
```

Key functionality:

1. **Token Surgery**: Specialized tool to replace a model's tokenizer with minimal embedding disruption.
2. **Vocabulary Union**: Option to combine vocabularies from multiple models [mergekit/plan.py:61-74]().
3. **Embedding Approximation**: Uses techniques like `PermutedEmbeddings` to align vocabularies [mergekit/plan.py:34]().
4. **Chat Template Management**: Handles copying and setting of chat templates, including auto-selection [mergekit/merge.py:155-199]().

Sources: [mergekit/merge.py:155-199](), [mergekit/plan.py:61-74]()

## Summary

MergeKit's internal architecture is designed to be flexible, extensible, and memory-efficient. The modular design allows for easy implementation of new merge methods, while the task-based execution system ensures efficient processing of potentially large models. The configuration system provides a convenient way to specify complex merge operations, and the planning system translates these specifications into concrete execution plans.

---

# Page: IO System and TensorWriter

# IO System and TensorWriter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/io/__init__.py](mergekit/io/__init__.py)
- [mergekit/io/lazy_tensor_loader.py](mergekit/io/lazy_tensor_loader.py)
- [mergekit/io/lazy_unpickle.py](mergekit/io/lazy_unpickle.py)
- [mergekit/io/loader.py](mergekit/io/loader.py)
- [mergekit/io/tensor_writer.py](mergekit/io/tensor_writer.py)
- [mergekit/moe/common.py](mergekit/moe/common.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_io.py](tests/test_io.py)

</details>



## Purpose and Scope

This page covers the `mergekit.io` package: the classes responsible for writing merged model tensors to disk and reading tensors from sharded model checkpoints. The two halves of the system are:

- **Write side** — `TensorWriter`, which accumulates tensors in memory, splits them into shards based on size limits, and writes them in either safetensors or PyTorch pickle format.
- **Read side** — `ShardedTensorIndex` and `LazyTensorLoader`, which parse an existing sharded checkpoint on disk and load individual tensors on demand.

The IO system is a low-level building block. Higher-level concerns — how tensors are scheduled for loading, merged, and dispatched to the writer — are covered in the merge planner (see [MergePlanner and Execution]()) and the task execution framework (see [Task Execution Framework]()).

---

## Package Overview

The public surface of the `mergekit.io` package is exported from `mergekit/io/__init__.py` [[mergekit/io/__init__.py:1-17]]():

| Exported Name | Source File | Role |
|---|---|---|
| `TensorWriter` | `mergekit/io/tensor_writer.py` | Writes tensors to sharded model files |
| `ShardedTensorIndex` | `mergekit/io/lazy_tensor_loader.py` | In-memory map of tensor names → shard files |
| `ShardInfo` | `mergekit/io/lazy_tensor_loader.py` | Per-shard filename + key list |
| `LazyTensorLoader` | `mergekit/io/lazy_tensor_loader.py` | Loads individual tensors from a sharded index |

Internal utilities (`TensorLoader`, `LazyPickleLoader`, `DumbPytorchLoader`, `DeferredLoad`, `LazyTorchUnpickler`, `TorchArchiveReader`) live in `mergekit/io/loader.py` and `mergekit/io/lazy_unpickle.py` but are not re-exported.

**Class relationship diagram:**

```mermaid
classDiagram
    class TensorWriter {
        +str out_path
        +int max_shard_size
        +bool safe_serialization
        +bool use_async
        +int shards_written
        +Dict weight_map
        +save_tensor(name, tensor, clone)
        +finalize()
        -_flush_current_shard()
        -_write_shard_task(shard_data, shard_index, shard_path)
        -_save_st(shard_data, shard_path)
        -_get_name_components()
    }

    class ShardedTensorIndex {
        +str base_path
        +bool is_safetensors
        +Dict tensor_paths
        +List shards
        +from_disk(base_path)$
        +from_file(file_path)$
    }

    class ShardInfo {
        +str filename
        +List contained_keys
    }

    class LazyTensorLoader {
        +ShardedTensorIndex index
        +TensorLoader current_shard
        +bool lazy_unpickle
        +threading.Lock lock
        +get_tensor(key, device, aliases, raise_on_missing)
        +flush()
        +from_disk(base_path, lazy_unpickle)$
    }

    class TensorLoader {
        <<abstract>>
        +get_tensor(key)
        +keys()
        +get(shard_path, use_lazy_unpickle, device)$
    }

    class LazyPickleLoader {
        +TorchArchiveReader zip_reader
        +Dict index
        +get_tensor(key)
        +keys()
    }

    class DumbPytorchLoader {
        +Dict tensors
        +get_tensor(key)
        +keys()
    }

    ShardedTensorIndex "1" --> "*" ShardInfo : "shards"
    LazyTensorLoader --> ShardedTensorIndex : "index"
    LazyTensorLoader --> TensorLoader : "current_shard"
    TensorLoader <|-- LazyPickleLoader
    TensorLoader <|-- DumbPytorchLoader
```
Sources: [mergekit/io/__init__.py:1-17](), [mergekit/io/tensor_writer.py:17-32](), [mergekit/io/lazy_tensor_loader.py:21-160](), [mergekit/io/loader.py:18-80]()

---

## TensorWriter

`TensorWriter` [[mergekit/io/tensor_writer.py:17-41]]() writes a sequence of named tensors to an output directory as one or more shard files. It supports both safetensors and legacy PyTorch pickle formats, optional background writes, and produces Hugging Face-compatible shard names and index files.

### Constructor Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `out_path` | `str` | — | Output directory (created if missing) |
| `max_shard_size` | `int` | `5 × 10⁹` (5 GB) | Maximum bytes per shard; `0` disables splitting |
| `safe_serialization` | `bool` | `True` | Use safetensors if `True`, PyTorch pickle if `False` |
| `override_basename` | `Optional[str]` | `None` | Custom filename stem (default: `model` or `pytorch_model`) |
| `use_async` | `bool` | `False` | Write shards in background threads |
| `max_write_threads` | `int` | `1` | Number of background write threads (only used if `use_async=True`) |

Sources: [mergekit/io/tensor_writer.py:33-60]()

### Saving Tensors

The primary method is `save_tensor(name, tensor, clone=False)` [[mergekit/io/tensor_writer.py:67-84]]():

1. Ensures the tensor is contiguous [[mergekit/io/tensor_writer.py:68-69]](); optionally clones it [[mergekit/io/tensor_writer.py:70-71]]().
2. Acquires `_lock` (a `threading.RLock`) [[mergekit/io/tensor_writer.py:74]]().
3. Computes `tensor_size = numel × element_size` [[mergekit/io/tensor_writer.py:73]]().
4. If adding the tensor would exceed `max_shard_size` and the current shard is non-empty, calls `_flush_current_shard()` first [[mergekit/io/tensor_writer.py:75-80]]().
5. Appends the tensor to `current_shard` and increments `current_shard_size` [[mergekit/io/tensor_writer.py:82-83]]().

### Sharding Logic

`_flush_current_shard()` [[mergekit/io/tensor_writer.py:85-122]]() moves the in-progress shard to disk:

- Snapshots `current_shard` and resets the buffer [[mergekit/io/tensor_writer.py:94-99]]().
- Increments `shards_written` [[mergekit/io/tensor_writer.py:100]]().
- Computes a provisional filename: `{prefix}-{N}.{ext}` where `N` is 1-based [[mergekit/io/tensor_writer.py:102-104]]().
- Updates `weight_map` (a `dict[tensor_name → filename]`) for every key in the flushed shard [[mergekit/io/tensor_writer.py:105-106]]().
- Dispatches `_write_shard_task` either via `ThreadPoolExecutor` if `use_async` is True [[mergekit/io/tensor_writer.py:108-114]]() or synchronously [[mergekit/io/tensor_writer.py:117-121]]().

`_write_shard_task` [[mergekit/io/tensor_writer.py:123-131]]() calls either `_save_st` (safetensors) or `torch.save` (pickle).

### Finalize and Index Generation

`finalize()` [[mergekit/io/tensor_writer.py:133-188]]() performs three steps:

1. Flushes the last partial shard [[mergekit/io/tensor_writer.py:134-135]]().
2. If `use_async`, waits on all pending `Future` objects [[mergekit/io/tensor_writer.py:137-146]]().
3. Renames shards to Hugging Face-standard filenames [[mergekit/io/tensor_writer.py:153-168]]() and optionally writes an index file if multiple shards were produced [[mergekit/io/tensor_writer.py:171-187]]().

**Filename renaming rules [[mergekit/io/tensor_writer.py:155-163]]():**

| Total shards | Output filename |
|---|---|
| 1 | `model.safetensors` (or `pytorch_model.bin`) |
| > 1 | `model-{N:05d}-of-{total:05d}.safetensors` |

If there are multiple shards, `finalize()` writes an index file (e.g., `model.safetensors.index.json`) containing a `weight_map` and `metadata` [[mergekit/io/tensor_writer.py:177-187]]().

### Async Write Flow

**TensorWriter async shard dispatch:**

```mermaid
sequenceDiagram
    participant "Caller" as caller
    participant "TensorWriter" as tw
    participant "ThreadPoolExecutor" as pool
    participant "Disk" as disk

    caller->>tw: "save_tensor(name, tensor)"
    tw->>tw: "current_shard_size > max_shard_size?"
    tw->>tw: "_flush_current_shard()"
    tw->>pool: "submit(_write_shard_task)"
    pool-->>tw: "Future stored in _write_futures"
    tw->>tw: "current_shard = {}, shards_written += 1"
    caller->>tw: "finalize()"
    tw->>tw: "_flush_current_shard() [last shard]"
    tw->>pool: "future.result() for each Future"
    pool->>disk: "_write_shard_task() executes"
    disk-->>pool: "done"
    pool-->>tw: "all Futures resolved"
    tw->>disk: "rename shards to HF format"
    tw->>disk: "write index.json"
```
Sources: [mergekit/io/tensor_writer.py:85-146]()

---

## ShardedTensorIndex

`ShardedTensorIndex` [[mergekit/io/lazy_tensor_loader.py:27-31]]() is a dataclass that holds an in-memory map of tensor names to their shard filenames for an existing checkpoint directory.

### Fields

| Field | Type | Description |
|---|---|---|
| `base_path` | `str` | Root directory of the checkpoint |
| `is_safetensors` | `bool` | `True` if shard files are `.safetensors` |
| `tensor_paths` | `Dict[str, str]` | Maps each tensor name to its shard filename |
| `shards` | `List[ShardInfo]` | One `ShardInfo` per shard file |

### Construction

**`from_disk(base_path)`** [[mergekit/io/lazy_tensor_loader.py:34-79]]() — scans `base_path` for model files. If an `.index.json` file exists, it reads the `weight_map` and builds `ShardInfo` objects for each distinct shard filename [[mergekit/io/lazy_tensor_loader.py:54-73]]().

**`from_file(file_path)`** [[mergekit/io/lazy_tensor_loader.py:82-103]]() — builds an index for a single file. For safetensors, it uses `safetensors.safe_open` to enumerate keys [[mergekit/io/lazy_tensor_loader.py:88-90]](). For PyTorch, it uses `torch.load(..., map_location="meta")` to get keys without loading data [[mergekit/io/lazy_tensor_loader.py:92-96]]().

---

## LazyTensorLoader

`LazyTensorLoader` [[mergekit/io/lazy_tensor_loader.py:106-116]]() wraps a `ShardedTensorIndex` and loads individual tensors on demand. It keeps the currently open shard cached to optimize sequential access to tensors within the same file.

### Key Behaviors

**`get_tensor(key, device, aliases, raise_on_missing)`** [[mergekit/io/lazy_tensor_loader.py:118-149]]():
1. Checks for `aliases` if the primary `key` is missing from the index [[mergekit/io/lazy_tensor_loader.py:125-129]]().
2. Acquires a `threading.Lock` [[mergekit/io/lazy_tensor_loader.py:131]]().
3. If the requested key is not in the `current_shard` cache, it opens the required shard file via `TensorLoader.get(...)` [[mergekit/io/lazy_tensor_loader.py:132-146]]().
4. Returns the tensor moved to the specified `device` [[mergekit/io/lazy_tensor_loader.py:148]]().

**`flush()`** [[mergekit/io/lazy_tensor_loader.py:150-153]]() — clears the `current_shard` cache to free memory.

### Thread Safety

`LazyTensorLoader` uses a `threading.Lock` [[mergekit/io/lazy_tensor_loader.py:116]]() around all shard access, making `get_tensor` and `flush` safe to call from multiple threads [[mergekit/io/lazy_tensor_loader.py:131]]().

---

## Underlying Loader Utilities

`TensorLoader` [[mergekit/io/loader.py:18-25]]() is an abstract base class for shard loaders. The `TensorLoader.get()` factory method [[mergekit/io/loader.py:27-41]]() selects the implementation:

- **safetensors**: Uses `safetensors.safe_open` [[mergekit/io/loader.py:34-38]]().
- **`LazyPickleLoader`**: Used for PyTorch files when `use_lazy_unpickle=True` [[mergekit/io/loader.py:39-40]](). It uses `DeferredLoad` and a custom unpickler to avoid loading the whole file into memory [[mergekit/io/loader.py:44-64]]().
- **`DumbPytorchLoader`**: Naive `torch.load` that materializes all tensors in the shard immediately [[mergekit/io/loader.py:67-80]]().

### Lazy Unpickle System

`mergekit/io/lazy_unpickle.py` implements the lazy loading for PyTorch pickle files:
- `DeferredLoad` [[mergekit/io/lazy_unpickle.py:43-90]]() records a tensor's location within the ZIP archive.
- `LazyTorchUnpickler` [[mergekit/io/lazy_unpickle.py:92-104]]() returns `DeferredLoad` objects instead of tensors during unpickling.
- `torch_lazy_load()` [[mergekit/io/lazy_unpickle.py:154-179]]() is a context manager that monkey-patches `pickle` and `torch` internals to enable this behavior.

**Flow for a lazy pickle load:**

```mermaid
flowchart TD
    A["LazyPickleLoader.__init__(path)"] --> B["TorchArchiveReader(path)\nopens ZIP"]
    A --> C["torch_lazy_load() context manager\nmonkey-patches pickle internals"]
    C --> D["torch.load(path, pickle_module=LazyUnpickleModule)\nruns LazyTorchUnpickler"]
    D --> E["LazyTorchUnpickler.persistent_load()\nreturns DeferredLoad per tensor"]
    E --> F["index: Dict[str, DeferredLoad]\nno tensor data read yet"]
    F --> G["LazyPickleLoader.get_tensor(key)"]
    G --> H["DeferredLoad.execute(zip_reader, map_location)\nreads bytes from ZIP at file_offset"]
    H --> I["torch.UntypedStorage.from_buffer()\nreturns materialized Tensor"]
```
Sources: [mergekit/io/lazy_unpickle.py:43-179](), [mergekit/io/loader.py:44-64]()

---

## Data Flow: End-to-End IO

**Full read → merge → write pipeline (IO layer only):**

```mermaid
flowchart LR
    subgraph "Read Side"
        A["ShardedTensorIndex.from_disk(path)"] --> B["ShardedTensorIndex\ntensor_paths, shards"]
        B --> C["LazyTensorLoader\nindex, current_shard, lock"]
        C --> D["TensorLoader.get(shard_path)"]
        D --> E1["safetensors.safe_open"]
        D --> E2["LazyPickleLoader\n(lazy_unpickle=True)"]
        D --> E3["DumbPytorchLoader\n(lazy_unpickle=False)"]
    end

    subgraph "Write Side"
        F["TensorWriter\ncurrent_shard, weight_map"] --> G["_flush_current_shard()"]
        G --> H["_write_shard_task()\n_save_st() or torch.save()"]
        H --> I["shard files on disk\n.safetensors or .bin"]
        F --> J["finalize()\nrename + write index.json"]
    end

    C -- "get_tensor(key)" --> F
```
Sources: [mergekit/io/lazy_tensor_loader.py:106-159](), [mergekit/io/tensor_writer.py:67-188](), [mergekit/io/loader.py:27-41]()

---

# Page: MergePlanner and Execution

# MergePlanner and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/io/tasks.py](mergekit/io/tasks.py)
- [mergekit/merge.py](mergekit/merge.py)
- [mergekit/plan.py](mergekit/plan.py)

</details>



This document covers MergeKit's planning and execution systems, which are responsible for translating high-level merge configurations into specific tensor operations and efficiently executing them. For information about the configuration system itself, see [Configuration System](#2.1). For details on merge methods, see [Merge Methods](#3).

## Overview

`MergePlanner` translates a `MergeConfiguration` into a DAG of tasks representing tensor operations. `LoaderCache` manages `LazyTensorLoader` instances for each input model. The `Executor` in `graph.py` then topologically sorts and runs those tasks, handling device placement and memory eviction.

**High-level data flow**

```mermaid
flowchart LR
    cfg["MergeConfiguration"]
    planner["MergePlanner\n(mergekit/plan.py)"]
    cache["LoaderCache\n(mergekit/io/tasks.py)"]
    tasks["Task DAG\n(mergekit/graph.py)"]
    executor["Executor\n(mergekit/graph.py)"]
    writer["TensorWriter\n(mergekit/io/tensor_writer.py)"]

    cfg --> planner
    planner -->|"checks tensor existence"| cache
    planner -->|"emits"| tasks
    cache -->|"LazyTensorLoader"| tasks
    tasks --> executor
    executor -->|"plan_to_disk"| writer
    executor -->|"plan_in_memory"| result["Dict tensors"]
```

**IO task dependency chain (plan_to_disk)**

```mermaid
flowchart LR
    TWT["TensorWriterTask"]
    LT["LoadTensor\n(per model)"]
    GT["GatherTensors"]
    merge["merge Task\n(method-specific)"]
    ST["SaveTensor"]
    FM["FinalizeModel"]

    TWT --> ST
    LT --> GT
    GT --> merge
    merge --> ST
    ST --> FM
```

Sources: [mergekit/plan.py:37-383](), [mergekit/io/tasks.py:1-252](), [mergekit/graph.py:385-546]()

## MergePlanner

The `MergePlanner` is responsible for converting a merge configuration into a concrete plan of operations for merging model tensors.

### Initialization and Components

**MergePlanner class structure**

```mermaid
classDiagram
    class MergePlanner {
        +config: MergeConfiguration
        +arch_info: ModelArchitecture
        +options: MergeOptions
        +out_model_config: Any
        -_method: MergeMethod
        -_tensors: List~Tuple~WeightInfo, Task~~
        -_current_module_layers: int
        -_tokenizer_task: Optional~BuildTokenizer~
        +normalize_config()
        +plan_tensor(weight, weights_in, models, cfg_reader)
        +plan_layer(sources, layer_offset, t, cfg_reader, module_name)
        +plan_slice(definition, module_def, module_name)
        +plan_module(module_name, definition)
        +plan_to_disk(out_path) List~Task~
        +plan_in_memory() List~ReturnTensor~
        -_plan()
    }
```

`MergePlanner.__init__` accepts:

| Parameter | Type | Purpose |
|---|---|---|
| `config` | `MergeConfiguration` | Defines which models to merge and how |
| `arch_info` | `ModelArchitecture` | Weight names, layer counts, pre/post weights |
| `options` | `MergeOptions` | Device, shard size, dtype, etc. |
| `out_model_config` | `PretrainedConfig` | Output model config for weight name resolution |

During init, if `tokenizer_source` is configured, a `BuildTokenizer` task is created and stored as `_tokenizer_task` [mergekit/plan.py:62-73]().

Sources: [mergekit/plan.py:37-74]()

### Configuration Normalization

`normalize_config()` converts the three user-facing configuration styles into a single canonical form (`modules.slices`) before planning begins [mergekit/plan.py:90-156]().

**Config normalization flow**

```mermaid
flowchart TD
    A["Input Configuration"]
    A -->|"config.models set"| B["models -> modules.models\n(one entry per arch module)"]
    A -->|"config.slices set"| C["slices -> modules.slices\n(single-module arch only)"]
    A -->|"config.modules.models set"| D["modules.models -> modules.slices\n(expand layer_range per model)"]
    A -->|"config.modules.slices set"| E["Already canonical"]
    B --> D
    C --> E
    D --> E
    E --> F["_plan()"]
```

If `base_model` is specified but absent from `module_out.models`, it is appended automatically with default parameters [mergekit/plan.py:140-153]().

Sources: [mergekit/plan.py:90-156]()

## Planning Process

### Planning Hierarchy

`_plan()` calls `normalize_config()` then iterates over `config.modules`, calling `plan_module()` for each [mergekit/plan.py:238-251](). Planning follows this hierarchy:

**Call hierarchy in _plan()**

```mermaid
flowchart TD
    pd["plan_to_disk(out_path)\nor plan_in_memory()"]
    p["_plan()"]
    pm["plan_module(module_name, definition)"]
    pre["plan_tensor()\nfor pre_weights()"]
    ps["plan_slice(definition, module_def, module_name)"]
    pl["plan_layer(sources, layer_offset, t, cfg_reader, module_name)"]
    ptw["plan_tensor(weight, weights_in, models, cfg_reader)\nfor each layer weight"]
    post["plan_tensor()\nfor post_weights()"]

    pd --> p
    p --> pm
    pm --> pre
    pm --> ps
    ps --> pl
    pl --> ptw
    pm --> post
```

Sources: [mergekit/plan.py:238-383]()

### plan_tensor

`plan_tensor()` is the leaf of the hierarchy. For each output `WeightInfo` it:

1. If `weight.optional`, checks `LoaderCache().get(model).index` for the tensor's presence; skips if absent in all models [mergekit/plan.py:165-179]().
2. Resolves global and per-model parameters from `ConfigReader` [mergekit/plan.py:181-202]().
3. Creates a `GatherTensors` task mapping each `ModelReference` to its `WeightInfo` [mergekit/plan.py:204-209]().
4. If `weight.is_embed` and a tokenizer task exists, wraps `GatherTensors` in a `PermutedEmbeddings` task [mergekit/plan.py:211-220]().
5. Calls `_method.make_task(...)` to produce a merge task [mergekit/plan.py:222-234]().
6. Appends `(weight, tensor_task)` to `self._tensors` [mergekit/plan.py:236-236]().

Sources: [mergekit/plan.py:158-236]()

### Output Planning: plan_to_disk vs plan_in_memory

| Method | Returns | Task types produced |
|---|---|---|
| `plan_to_disk(out_path)` | `List[Task]` | `SaveTensor` per tensor, one `FinalizeModel`, optional `BuildTokenizer` |
| `plan_in_memory()` | `List[ReturnTensor]` | `ReturnTensor` per tensor |

`plan_to_disk` also creates a single `TensorWriterTask` shared by all `SaveTensor` tasks, configured from `MergeOptions` (shard size, safe serialization, async writes) [mergekit/plan.py:338-345]().

Sources: [mergekit/plan.py:333-383]()

## LoaderCache

`LoaderCache` (`mergekit/io/tasks.py`) is a **thread-local singleton** that manages `LazyTensorLoader` instances, one per `ModelReference` [mergekit/io/tasks.py:19-56](). It is initialized once in `run_merge` and accessed from within task `execute()` calls.

**LoaderCache API**

```mermaid
classDiagram
    class LoaderCache {
        +loaders: Dict~ModelReference, LazyTensorLoader~
        +lora_cache_dir: Optional~str~
        +hf_cache_dir: Optional~str~
        +lazy_unpickle: bool
        +trust_remote_code: bool
        +lora_merge_dtype: Optional~str~
        +setup(options: MergeOptions)
        +get(model: ModelReference) LazyTensorLoader
        +flush_all()
    }
```

| Method | Behavior |
|---|---|
| `setup(options)` | Copies `lora_merge_cache`, `transformers_cache`, `lazy_unpickle`, `trust_remote_code`, `lora_merge_dtype` from `MergeOptions` [mergekit/io/tasks.py:51-56]() |
| `get(model)` | Returns cached `LazyTensorLoader`; on first call, merges LoRA if present, then creates loader [mergekit/io/tasks.py:35-45]() |
| `flush_all()` | Calls `loader.flush()` on every cached loader to release shard file handles [mergekit/io/tasks.py:47-49]() |

`LoaderCache()` returns the same instance per thread (implemented via `threading.local` in `_instance`) [mergekit/io/tasks.py:28-33](). This allows `LoadTensor.execute()` and `plan_tensor()` to call `LoaderCache().get(model)` without passing the cache explicitly.

In `run_merge`, all referenced models are pre-warmed [mergekit/merge.py:53-61]().

Sources: [mergekit/io/tasks.py:19-56](), [mergekit/merge.py:44-60]()

## IO Task Classes

All IO task classes extend `Task` from `mergekit/graph.py` and live in `mergekit/io/tasks.py`.

**IO task class hierarchy**

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +arguments() Dict~str, Task~
        +execute(**kwargs) ValueT
        +priority() int
        +group_label() Optional~str~
        +uses_accelerator() bool
        +main_thread_only() bool
        +duplicate_per_gpu() bool
    }
    class LoadTensor {
        +model: ModelReference
        +tensor: str
        +dtype: Optional~str~
        +device: Optional~str~
        +optional: bool
        +aliases: Optional~Tuple~str~~
        +tied_names: Optional~Tuple~str~~
        +per_gpu: bool
        +priority() -1000
        +duplicate_per_gpu() bool
    }
    class GatherTensors {
        +weight_info: ImmutableMap~ModelReference, WeightInfo~
        +dtype: Optional~str~
        +device: Optional~str~
        +priority() -10
    }
    class TensorWriterTask {
        +out_path: str
        +max_shard_size: int
        +safe_serialization: bool
        +override_basename: Optional~str~
        +use_async: bool
        +write_threads: int
        +priority() 10000
        +main_thread_only() True
    }
    class SaveTensor {
        +tensor_name: str
        +tensor_task: Task
        +writer_task: TensorWriterTask
        +clone: bool
        +optional: bool
        +dtype: Optional~str~
        +force_main_thread: bool
        +priority() 1000
    }
    class FinalizeModel {
        +tensor_save_tasks: Tuple~Task~
        +writer_task: TensorWriterTask
        +main_thread_only() True
    }
    class ReturnTensor {
        +weight_info: WeightInfo
        +tensor_task: Task~torch.Tensor~
        +dtype: Optional~str~
        +priority() 10000
    }

    Task <|-- LoadTensor
    Task <|-- GatherTensors
    Task <|-- TensorWriterTask
    Task <|-- SaveTensor
    Task <|-- FinalizeModel
    Task <|-- ReturnTensor
    GatherTensors --> LoadTensor : "arguments() -> LoadTensor per model"
    SaveTensor --> TensorWriterTask : "depends on"
    FinalizeModel --> SaveTensor : "depends on all"
    FinalizeModel --> TensorWriterTask : "depends on"
```

### Task Reference Table

| Task class | Return type | `priority()` | `main_thread_only()` | Role |
|---|---|---|---|---|
| `TensorWriterTask` | `TensorWriter` | 10000 | `True` | Creates `TensorWriter`; must exist before any write [mergekit/io/tasks.py:158-184]() |
| `LoadTensor` | `Optional[torch.Tensor]` | -1000 | `False` | Loads one tensor from one model via `LoaderCache` [mergekit/io/tasks.py:71-122]() |
| `GatherTensors` | `Dict[ModelReference, torch.Tensor]` | -10 | `False` | Aggregates `LoadTensor` results across all models [mergekit/io/tasks.py:124-155]() |
| `SaveTensor` | `None` | 1000 | `force_main_thread` | Writes one tensor to `TensorWriter` [mergekit/io/tasks.py:186-215]() |
| `FinalizeModel` | `None` | 0 | `True` | Calls `writer.finalize()` after all saves [mergekit/io/tasks.py:217-232]() |
| `ReturnTensor` | `torch.Tensor` | 10000 | `False` | Returns merged tensor to caller (in-memory mode) [mergekit/io/tasks.py:235-252]() |

### LoadTensor

`LoadTensor` resolves the actual tensor name from its `aliases` and `tied_names` lists before loading, using `LoaderCache().get(model).index.tensor_paths` [mergekit/io/tasks.py:84-91](). If `optional=True` and the tensor is absent in all name variants, it returns `None` without raising an error [mergekit/io/tasks.py:96-101]().

`duplicate_per_gpu()` returns `self.per_gpu`, which allows the executor to replicate this task per GPU when running in multi-GPU mode [mergekit/io/tasks.py:120-121]().

Sources: [mergekit/io/tasks.py:71-122]()

### GatherTensors

`arguments()` builds one `LoadTensor` task per `(ModelReference, WeightInfo)` pair in `weight_info` [mergekit/io/tasks.py:129-141](). The key format is `"{str(model)}:{wi.name}"`. `execute()` filters out `None` values (from optional missing tensors) before returning the dict [mergekit/io/tasks.py:149-155]().

Sources: [mergekit/io/tasks.py:124-155]()

### TensorWriterTask, SaveTensor, FinalizeModel

`TensorWriterTask.execute()` constructs a `TensorWriter` with the provided shard/serialization settings [mergekit/io/tasks.py:169-177](). It runs with `priority() = 10000` so the writer is always created before any `SaveTensor` runs [mergekit/io/tasks.py:179-180]().

`SaveTensor.execute()` calls `writer.save_tensor(name, tensor, clone=self.clone)` [mergekit/io/tasks.py:207-214](). Optional dtype casting is applied before writing if `self.dtype` is set [mergekit/io/tasks.py:212-213]().

`FinalizeModel` lists all `SaveTensor` tasks as dummy dependencies (via `_unused_{idx}` keys) to ensure it executes last, then calls `writer.finalize()` [mergekit/io/tasks.py:217-232]().

Sources: [mergekit/io/tasks.py:158-232]()

## Task Execution System

### Task Abstract Class

`Task` (`mergekit/graph.py`) is a frozen Pydantic `BaseModel` and ABC. Subclasses declare their dependencies by returning a `Dict[str, Task]` from `arguments()`. The executor passes the resolved values as keyword arguments to `execute()`.

Key scheduling hooks:

| Method | Default | Meaning |
|---|---|---|
| `priority()` | `0` | Higher = scheduled earlier within topological constraints [mergekit/graph.py:75-76]() |
| `group_label()` | `None` | Tasks sharing a label are batched together [mergekit/graph.py:85-86]() |
| `uses_accelerator()` | `False` | If `True`, inputs are moved to `math_device` before execution [mergekit/graph.py:97-98]() |
| `main_thread_only()` | `False` | If `True`, only runs on the main thread [mergekit/graph.py:107-108]() |
| `duplicate_per_gpu()` | `False` | If `True`, replicated for each GPU in multi-GPU mode [mergekit/graph.py:117-118]() |

Sources: [mergekit/graph.py:23-124]()

### Executor

**Executor execution loop**

```mermaid
flowchart TD
    init["Executor.__init__(targets, math_device, storage_device)"]
    univ["TaskUniverse(targets)\nbuild task registry"]
    sched["build_schedule(targets, cached_values)\ntopological sort via networkx"]
    loop["iterate schedule"]
    move["_move_tensors(value, math_device)\nif task.uses_accelerator()"]
    exec["task.execute(**arguments)"]
    store["values[task_handle] = result\n_move_tensors to storage_device"]
    yield_["yield (task, value)\nif task in targets"]
    evict["del values[key]\nfor expired keys"]

    init --> univ --> sched --> loop
    loop --> move --> exec --> store --> yield_ --> evict --> loop
```

`build_schedule()` uses `networkx.lexicographical_topological_sort` with a key of `(group_label, -priority)` [mergekit/graph.py:348-360](). This means tasks in the same group are executed together, and within a group, higher-priority tasks run first.

After each task executes, the executor checks `last_use_index` (computed during schedule building) to evict values that are no longer needed by any future task, keeping peak memory low [mergekit/graph.py:444-450]().

Sources: [mergekit/graph.py:305-382](), [mergekit/graph.py:385-546]()

### TaskUniverse and TaskHandle

`TaskUniverse` maintains a deduplication registry. When `add_task(task)` is called, it checks `(type(task), id(task))` and the full pydantic equality of the task; duplicate tasks resolve to the same index [mergekit/graph.py:141-171](). `TaskHandle` is a lightweight wrapper holding just the universe reference and integer index — hash and equality are `O(1)` [mergekit/graph.py:253-276]().

Sources: [mergekit/graph.py:126-276]()

## Integration with Configuration System

`MergePlanner.plan_tensor()` uses `ConfigReader` to resolve parameters at the right scope. A `ConfigReader` is created per slice via `ConfigReader(config=self.config, slice_out=definition, t=0, module=module_def)`, then narrowed with `.for_tensor(weight.name)` and `.with_t(t)` for per-layer interpolation [mergekit/plan.py:182-198]().

Parameter resolution order during `plan_tensor()`:

1. Global merge method parameters (`_method.parameters()`) → `cfg_reader.for_tensor(weight.name).parameter(p.name, model=None)` [mergekit/plan.py:184-187]()
2. Per-model tensor parameters (`_method.tensor_parameters()`) → `cfg_reader.for_tensor(weight_in.name).parameter(p.name, model=model)` [mergekit/plan.py:196-198]()
3. Base model parameters are not required (`required=p.required and not is_base`) [mergekit/plan.py:199]()

Sources: [mergekit/plan.py:181-202]()

## Integration with Merge Methods

`MergePlanner.__init__` calls `merge_methods.get(config.merge_method)` to look up the `MergeMethod` instance, stored as `self._method` [mergekit/plan.py:58](). For each tensor, `plan_tensor()` calls:

```python
tensor_task = tensor_merge_method.make_task(
    output_weight=weight,
    tensors=tensor_input_task,        # GatherTensors or PermutedEmbeddings
    parameters=ImmutableMap(...),     # global params
    tensor_parameters=ImmutableMap(...),  # per-model params
    base_model=base_model,
)
```

The returned `tensor_task` is a method-specific `Task` subclass [mergekit/plan.py:222-234](). For documentation on available merge methods and their parameters, see page 3.

Sources: [mergekit/plan.py:158-236](), [mergekit/plan.py:58-58]()

## Conclusion

The `MergePlanner` and execution system form the core of MergeKit's model merging functionality:

1. The `MergePlanner` translates a user-provided configuration into a concrete plan of tensor operations.
2. The task system provides a flexible abstraction for computational tasks.
3. The `Executor` efficiently schedules and executes these tasks.
4. The configuration system provides the parameters that control the merge process.
5. Merge methods define how tensors are combined.

Together, these components allow MergeKit to efficiently merge models with various architectures and merge strategies.

---

# Page: Model Architecture Handling

# Model Architecture Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/_data/__init__.py](mergekit/_data/__init__.py)
- [mergekit/_data/architectures/__init__.py](mergekit/_data/architectures/__init__.py)
- [mergekit/_data/architectures/afmoe_partial.json](mergekit/_data/architectures/afmoe_partial.json)
- [mergekit/_data/architectures/baichuan.json](mergekit/_data/architectures/baichuan.json)
- [mergekit/_data/architectures/chatglm.json](mergekit/_data/architectures/chatglm.json)
- [mergekit/_data/architectures/gemma2.json](mergekit/_data/architectures/gemma2.json)
- [mergekit/_data/architectures/gemma3vl.json](mergekit/_data/architectures/gemma3vl.json)
- [mergekit/_data/architectures/glm4moe.json](mergekit/_data/architectures/glm4moe.json)
- [mergekit/_data/architectures/llama.json](mergekit/_data/architectures/llama.json)
- [mergekit/_data/architectures/llama4.json](mergekit/_data/architectures/llama4.json)
- [mergekit/_data/architectures/mistral.json](mergekit/_data/architectures/mistral.json)
- [mergekit/_data/architectures/qwen3.json](mergekit/_data/architectures/qwen3.json)
- [mergekit/architecture/__init__.py](mergekit/architecture/__init__.py)
- [mergekit/architecture/auto.py](mergekit/architecture/auto.py)
- [mergekit/architecture/base.py](mergekit/architecture/base.py)
- [mergekit/architecture/json_definitions.py](mergekit/architecture/json_definitions.py)
- [mergekit/architecture/moe_defs.py](mergekit/architecture/moe_defs.py)
- [mergekit/tokenizer/build.py](mergekit/tokenizer/build.py)

</details>



This document explains how MergeKit detects, interprets, and processes various model architectures during model merging operations. The architecture handling system enables MergeKit to work with different language model architectures by mapping their internal structures and ensuring compatible weight merging.

## Architecture Representation and Classes

MergeKit uses a structured class hierarchy to represent model architectures. These classes are defined in `mergekit/architecture/base.py` and implemented via JSON definitions or specialized Python classes for complex cases like Mixture of Experts (MoE).

### Key Classes

*   **`ModelArchitecture`**: The top-level container describing a model's full structure. It maps module names (e.g., "default", "vision_model") to their respective `ModuleDefinition`. [mergekit/architecture/base.py:116-128]()
*   **`ModuleArchitecture`**: An abstract base class for a specific component's architecture (e.g., a text decoder). It defines methods to retrieve weight information for pre-layers, post-layers, and transformer layers. [mergekit/architecture/base.py:64-100]()
*   **`WeightInfo`**: Metadata for a single tensor, including its name, whether it is an embedding, if it is optional, and any tied weights. [mergekit/architecture/base.py:22-38]()
*   **`ModuleDefinition`**: Pairs a `ModuleArchitecture` with a `weight_prefix` (e.g., `language_model.`) and an optional subfolder. [mergekit/architecture/base.py:103-113]()

### Architecture Data Flow

```mermaid
flowchart TD
    A["MergeConfiguration"] --> B["get_architecture_info()"]
    B --> C["arch_info_for_config()"]
    C --> D{"Architecture in\nNAME_TO_ARCH?"}
    D -- "Yes" --> E["Load from JSON Definitions"]
    D -- "No" --> F["Check MoE Classes"]
    F -- "Match" --> G["Mixtral/Qwen3/Afmoe/Glm4Moe"]
    B -- "Fallback" --> H["infer_architecture_info()"]
    E & G & H --> I["ModelArchitecture"]
```
Sources: [mergekit/architecture/__init__.py:36-109](), [mergekit/architecture/base.py:116-128]()

## Architecture Detection Logic

The primary entry point for architecture resolution is `get_architecture_info`.

1.  **Direct Lookup**: It first attempts to resolve the architecture for every model referenced in the config using `arch_info_for_config`. [mergekit/architecture/__init__.py:94-97]()
2.  **Consistency Check**: Unless `--allow-crimes` is specified, MergeKit requires all models in a merge to share the same architecture. [mergekit/architecture/__init__.py:99-105]()
3.  **Inference Fallback**: If a model's architecture is not recognized (i.e., not in the JSON database or hardcoded MoE classes), MergeKit calls `infer_architecture_info` to guess the structure by inspecting tensor names. [mergekit/architecture/__init__.py:108]()

### `arch_info_for_config`
This function maps a `transformers.PretrainedConfig` to a `ModelArchitecture`. It checks:
*   **MoE Architectures**: Hardcoded logic for `MixtralForCausalLM`, `Qwen3MoeForCausalLM`, `AfmoeForCausalLM`, and `Glm4MoeForCausalLM`. [mergekit/architecture/__init__.py:41-68]()
*   **JSON Registry**: Lookups in `NAME_TO_ARCH`, which is populated by loading all `.json` files in `mergekit/_data/architectures/`. [mergekit/architecture/__init__.py:69-80]()

Sources: [mergekit/architecture/__init__.py:36-84](), [mergekit/architecture/json_definitions.py:188]()

## JSON Architecture Definitions

Most architectures are defined in JSON files located in `mergekit/_data/architectures/`. These files are parsed into `JsonModuleArchitecture` objects.

### JSON Structure
A typical architecture definition includes:
*   **`model_type`**: The internal identifier (e.g., "llama", "qwen3"). [mergekit/_data/architectures/llama.json:2]()
*   **`pre_weights`**: Tensors occurring before the transformer block (e.g., `model.embed_tokens.weight`). [mergekit/_data/architectures/mistral.json:6-11]()
*   **`layer_templates`**: A list of `WeightInfo` objects using `${layer_index}` as a placeholder for repeated transformer layers. [mergekit/_data/architectures/qwen3.json:26-62]()
*   **`post_weights`**: Tensors occurring after the transformer block (e.g., `model.norm.weight`, `lm_head.weight`). [mergekit/_data/architectures/gemma2.json:50-62]()
*   **`num_layers_config_key`**: The key in `config.json` used to determine the number of layers (e.g., `num_hidden_layers`). [mergekit/_data/architectures/llama.json:14]()

### Template Substitution
MergeKit uses `TemplateWithArithmetic` to resolve layer indices and arithmetic within weight names (e.g., `${layer_index+1}`). [mergekit/architecture/json_definitions.py:111-136]()

Sources: [mergekit/architecture/json_definitions.py:27-34](), [mergekit/_data/architectures/llama.json](), [mergekit/_data/architectures/mistral.json]()

## Mixture of Experts (MoE) Architectures

MoE models require dynamic architecture handling because the number of experts is often configurable. MergeKit implements specialized classes in `mergekit/architecture/moe_defs.py`.

| Class | Base Model Reference | Expert Weight Pattern |
|-------|----------------------|-----------------------|
| `MixtralModuleArchitecture` | Mistral | `block_sparse_moe.experts.{idx}.{w1,w2,w3}` |
| `Qwen3MoeModuleArchitecture` | Qwen3 | `mlp.experts.{idx}.{up,gate,down}_proj` |
| `AfmoeModuleArchitecture` | Afmoe (Partial) | `mlp.experts.{idx}.{up,gate,down}_proj` |
| `Glm4MoeModuleArchitecture` | GLM4 | `mlp.experts.{idx}.{up,gate,down}_proj` |

These classes override `layer_weights` to programmatically generate the correct expert tensor names based on the `num_local_experts` or `num_experts` found in the model's configuration. [mergekit/architecture/moe_defs.py:39-59](), [mergekit/architecture/moe_defs.py:85-103]()

Sources: [mergekit/architecture/moe_defs.py:19-21](), [mergekit/architecture/moe_defs.py:65-67](), [mergekit/architecture/moe_defs.py:110-112](), [mergekit/architecture/moe_defs.py:150-152]()

## Architecture Inference

When a model is not recognized, `infer_architecture_info` attempts to reconstruct the architecture by analyzing the keys in the model's tensor index.

1.  **Tied Weight Detection**: It uses `transformers` and `torch` (with the `meta` device) to detect tied weights and embeddings. [mergekit/architecture/auto.py:42-90]()
2.  **Prefix Identification**: It searches for common patterns (e.g., `.0.`, `.1.`) to identify transformer layer blocks. [mergekit/architecture/auto.py:117-130]()
3.  **Template Generation**: It replaces numeric indices with `${layer_index}` to create `layer_templates`. [mergekit/architecture/auto.py:128]()
4.  **Module Grouping**: If multiple distinct prefixes are found, it creates a "modular" architecture; otherwise, it defaults to a single module. [mergekit/architecture/auto.py:131-152]()

```mermaid
chart LR
    subgraph "Natural Language Space"
        A["'I have a custom Llama variant'"]
        B["'My model has 32 layers'"]
    end

    subgraph "Code Entity Space"
        C["infer_architecture_info()"]
        D["RE_LAYER_INDEX = re.compile(r'\.(\d+)\.')"]
        E["WeightInfo(optional=True)"]
        F["JsonModuleArchitecture"]
    end

    A --> C
    C --> D
    D --> B
    C --> E
    E --> F
```
Sources: [mergekit/architecture/auto.py:30](), [mergekit/architecture/auto.py:94-109](), [mergekit/architecture/auto.py:160-191]()

## Supported Model Families

MergeKit supports a wide range of architectures through its JSON definition system. Notable supported families include:

*   **Llama**: [mergekit/_data/architectures/llama.json]()
*   **Mistral**: [mergekit/_data/architectures/mistral.json]()
*   **Gemma 2**: [mergekit/_data/architectures/gemma2.json]()
*   **Qwen 3**: [mergekit/_data/architectures/qwen3.json]()
*   **Mixtral**: [mergekit/architecture/moe_defs.py:19]()
*   **GLM4 MoE**: [mergekit/_data/architectures/glm4moe.json]()
*   **Modular Architectures**: Supports complex models like `Llama4` which consist of multiple sub-modules (text decoder, vision model, projector). [mergekit/_data/architectures/llama4.json]()

Sources: [mergekit/architecture/json_definitions.py:142-166](), [mergekit/architecture/moe_defs.py:1-170]()

---

# Page: Tokenizer System

# Tokenizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tokensurgeon.md](docs/tokensurgeon.md)
- [mergekit/_data/architectures/afmoe_partial.json](mergekit/_data/architectures/afmoe_partial.json)
- [mergekit/_data/architectures/glm4moe.json](mergekit/_data/architectures/glm4moe.json)
- [mergekit/architecture/__init__.py](mergekit/architecture/__init__.py)
- [mergekit/architecture/auto.py](mergekit/architecture/auto.py)
- [mergekit/architecture/moe_defs.py](mergekit/architecture/moe_defs.py)
- [mergekit/tokenizer/__init__.py](mergekit/tokenizer/__init__.py)
- [mergekit/tokenizer/build.py](mergekit/tokenizer/build.py)
- [mergekit/tokenizer/config.py](mergekit/tokenizer/config.py)
- [mergekit/tokenizer/embed.py](mergekit/tokenizer/embed.py)
- [mergekit/tokenizer/normalization.py](mergekit/tokenizer/normalization.py)
- [mergekit/tokensurgeon/__init__.py](mergekit/tokensurgeon/__init__.py)
- [mergekit/tokensurgeon/common_interpolation.py](mergekit/tokensurgeon/common_interpolation.py)
- [mergekit/tokensurgeon/magikarp.py](mergekit/tokensurgeon/magikarp.py)
- [mergekit/tokensurgeon/omp.py](mergekit/tokensurgeon/omp.py)
- [mergekit/tokensurgeon/pca.py](mergekit/tokensurgeon/pca.py)
- [mergekit/tokensurgeon/subword.py](mergekit/tokensurgeon/subword.py)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)

</details>



The Tokenizer System handles vocabulary management for merged models. It loads tokenizers from source models, creates unified vocabularies, builds token index permutation maps, and realigns embedding matrices so that merged weights correspond to the correct tokens.

The public API is exported from `mergekit/tokenizer/__init__.py`:

| Symbol | Source file | Role |
|---|---|---|
| `BuildTokenizer` | [mergekit/tokenizer/build.py:178]() | Task that constructs a `TokenizerInfo` |
| `TokenizerInfo` | [mergekit/tokenizer/build.py:172]() | Holds output tokenizer + permutation maps |
| `TokenizerConfig` | [mergekit/tokenizer/config.py:37]() | User-facing per-merge tokenizer config |
| `PermutedEmbeddings` | [mergekit/tokenizer/embed.py:20]() | Task that realigns embedding tensors |
| `normalization` | [mergekit/tokenizer/normalization.py:1]() | Token string normalization utilities |

Sources: [mergekit/tokenizer/__init__.py:1-15]()

## Core Components

**Class and function relationships in `mergekit/tokenizer/`**

```mermaid
classDiagram
    class TokenizerInfo {
        +tokenizer: PreTrainedTokenizerBase
        +permutations: Dict[ModelReference, Dict[int, int]]
        +original_vocabs: Dict[ModelReference, Dict[str, int]]
    }

    class BuildTokenizer {
        +base_model: Optional[ModelReference]
        +referenced_models: List[ModelReference]
        +tokenizer_source: Union["union","base",ModelReference]
        +add_tokens: Optional[List[str]]
        +trust_remote_code: bool
        +arguments() Dict[str, Task]
        +execute() TokenizerInfo
    }

    class PermutedEmbeddings {
        +gather_tensors: GatherTensors
        +tokenizer_task: BuildTokenizer
        +tokens: Optional[ImmutableMap[str, TokenEmbeddingConfig]]
        +pad_to_multiple_of: Optional[int]
        +base_model: Optional[ModelReference]
        +arguments() Dict[str, Task]
        +execute() Dict[ModelReference, Tensor]
    }

    class TokenizerConfig {
        +source: Union[ModelReference,"union","base"]
        +tokens: Optional[Dict[str, TokenEmbeddingConfig]]
        +pad_to_multiple_of: Optional[int]
    }

    class TokenEmbeddingConfig {
        +source: Union[ModelTokenEmbedding,ZeroEmbedding,ModelReference,None]
        +force: bool
    }

    class ModelTokenEmbedding {
        +kind: "model_token"
        +model: ModelReference
        +token_id: Optional[int]
        +token: Optional[str]
    }

    class ZeroEmbedding {
        +kind: "zero"
    }

    BuildTokenizer --> TokenizerInfo : "produces"
    PermutedEmbeddings --> BuildTokenizer : "depends on"
    TokenizerConfig --> TokenEmbeddingConfig : "contains"
    TokenEmbeddingConfig --> ModelTokenEmbedding : "source may be"
    TokenEmbeddingConfig --> ZeroEmbedding : "source may be"
```

**Core build functions in `mergekit/tokenizer/build.py`**

| Function | Purpose |
|---|---|
| `build_tokenizer()` | Orchestrates tokenizer loading, union/base/model selection, and permutation building |
| `get_stripped_tokenizer()` | Loads a tokenizer and removes tokens with indices ≥ `vocab_size` |
| `build_union_tokenizer()` | Merges vocabularies from multiple tokenizers into one |
| `get_vocab_size()` | Looks up the model's declared vocab size from its config |

Sources: [mergekit/tokenizer/build.py:178-300](), [mergekit/tokenizer/embed.py:20-108](), [mergekit/tokenizer/config.py:1-41]()

## Tokenizer Creation Process

```mermaid
flowchart TD
    A["User Configuration"] --> B["BuildTokenizer Task"]
    
    subgraph "Model References"
        C["Base Model"]
        D["Referenced Models"]
    end
    
    subgraph "Tokenizer Loading"
        E["get_stripped_tokenizer()"]
        F["Load Base Tokenizer"]
        G["Load Additional Tokenizers"]
    end
    
    subgraph "Tokenizer Construction"
        H["Tokenizer Source Selection"]
        I["Base Model Tokenizer"] 
        J["Union Tokenizer"]
        K["Custom Tokenizer"]
        L["Add Custom Tokens"]
    end
    
    subgraph "Permutation Creation"
        M["Map Token Indices"]
        N["Handle Missing Tokens"]
        O["Store Original Vocabularies"]
    end
    
    B --> C
    B --> D
    C --> E
    D --> G
    E --> F
    F --> H
    G --> H
    H --> I
    H --> J
    H --> K
    I --> L
    J --> L
    K --> L
    L --> M
    M --> N
    N --> O
    O --> P["TokenizerInfo"]
```

The tokenizer creation process follows these steps:

1. **Initialize with model references**: The process begins with a base model and a list of referenced models [mergekit/tokenizer/build.py:179-180]().
2. **Load tokenizers**: The system loads the tokenizer for the base model using `get_stripped_tokenizer()`, which ensures only used tokens are included [mergekit/tokenizer/build.py:191-193](). It then attempts to load tokenizers for all referenced models [mergekit/tokenizer/build.py:198-214]().
3. **Build output tokenizer**: Based on the specified `tokenizer_source` parameter, the system creates an output tokenizer [mergekit/tokenizer/build.py:218-232]():
   - `"base"`: Use the base model's tokenizer.
   - `"union"`: Create a union of all tokenizers' vocabularies via `build_union_tokenizer()`.
   - Custom `ModelReference`: Use a tokenizer from a specific model.
4. **Add custom tokens**: If specified, additional tokens are added to the output tokenizer [mergekit/tokenizer/build.py:234-237]().
5. **Build permutations**: For each model, the system creates a mapping between token indices in the original and merged vocabularies [mergekit/tokenizer/build.py:245-269]().
6. **Return TokenizerInfo**: The process completes by returning a `TokenizerInfo` object containing the tokenizer and mappings [mergekit/tokenizer/build.py:295-299]().

Sources: [mergekit/tokenizer/build.py:178-300]()

## Token Stripping and Vocabulary Management

Models sometimes declare tokens with indices ≥ their `vocab_size` (e.g., unused padding slots). `get_stripped_tokenizer()` removes these before any merging work is done.

**Steps performed by `get_stripped_tokenizer()`:**

1. Load tokenizer via `transformers.AutoTokenizer.from_pretrained()` [mergekit/tokenizer/build.py:49-54]().
2. Determine the effective vocabulary size via `get_vocab_size()`, which reads the architecture-specific config key [mergekit/tokenizer/build.py:23-34]().
3. Identify tokens with `idx >= vocab_size` [mergekit/tokenizer/build.py:59-61]().
4. Remove them from `added_tokens` and the BPE `vocab` dict [mergekit/tokenizer/build.py:79-85]().
5. Remove any BPE merge rules that reference a removed token [mergekit/tokenizer/build.py:99-101]().

Only BPE tokenizers are currently supported for this stripping operation [mergekit/tokenizer/build.py:73-77]().

Sources: [mergekit/tokenizer/build.py:41-103]()

## Union Tokenizer Construction

```mermaid
flowchart TD
    A["build_union_tokenizer()"] --> B["Extract Vocabularies"]
    
    subgraph "Token Processing"
        B --> C["Collect Standard Tokens"]
        B --> D["Collect Added Tokens"]
        C --> E["Build Output Vocabulary"]
        D --> E
    end
    
    subgraph "Tokenizer Creation"
        E --> F["Save Base Tokenizer"]
        F --> G["Reload Tokenizer"]
        G --> H["Add Missing Tokens"]
    end
    
    H --> I["Return Union Tokenizer"]
```

When merging models with different vocabularies, `build_union_tokenizer()` creates a union tokenizer including all tokens from all source models [mergekit/tokenizer/build.py:106-110]().

1. **Extract Vocabularies**: Iterates through all tokenizers and their vocabularies [mergekit/tokenizer/build.py:116-123]().
2. **Handle Standard/Added Tokens**: Separately tracks standard tokens and `added_tokens_decoder` entries [mergekit/tokenizer/build.py:124-150]().
3. **Save/Reload**: To avoid mutating the base tokenizer, it is saved to a temporary directory and reloaded as a new instance [mergekit/tokenizer/build.py:153-157]().
4. **Final Assembly**: Adds all discovered standard and special tokens to the new tokenizer instance [mergekit/tokenizer/build.py:160-168]().

Sources: [mergekit/tokenizer/build.py:106-169]()

## Vocabulary Alignment with PermutedEmbeddings

`PermutedEmbeddings` is a `Task` that realigns embedding matrices to match the new output vocabulary [mergekit/tokenizer/embed.py:20]().

- **Execution**: It takes the `TokenizerInfo` and original embedding tensors as input [mergekit/tokenizer/embed.py:31]().
- **Source Assignment**: It determines where each token's embedding should come from. If a token exists in multiple models, it can be averaged [mergekit/tokenizer/embed.py:63-71]().
- **Defaulting**: For tokens missing from a model, it can use a specified `TokenEmbeddingConfig` (e.g., from another model or `ZeroEmbedding`) [mergekit/tokenizer/embed.py:72-77]().
- **Padding**: It handles `pad_to_multiple_of` requirements by appending averaged embeddings for the extra slots [mergekit/tokenizer/embed.py:102-105]().

Sources: [mergekit/tokenizer/embed.py:20-108](), [mergekit/tokenizer/config.py:32-41]()

## Token Surgeon

`mergekit-tokensurgeon` is a specialized tool for transplanting tokenizers between models without full merging [docs/tokensurgeon.md:1-5]().

It implements several approximation methods for tokens present in a donor model but missing from the base model:
- **OMP**: Orthogonal Matching Pursuit to approximate missing tokens as sparse combinations of shared tokens [docs/tokensurgeon.md:37]().
- **Subword**: Decomposing tokens into base-tokenizer subwords [docs/tokensurgeon.md:39]().
- **Landmark PCA**: Building a linear map between embedding spaces [mergekit/tokensurgeon/pca.py:11-15]().
- **MP RoPE**: Matching pursuit accounting for rotary positional embeddings [docs/tokensurgeon.md:41]().

Sources: [docs/tokensurgeon.md:1-55](), [mergekit/tokensurgeon/pca.py:1-65]()

## Architecture Integration

The Tokenizer System interacts with the Model Architecture System to determine vocabulary sizes and configuration keys [mergekit/tokenizer/build.py:16]().

1. `get_vocab_size()` uses `arch_info_for_config()` to find the correct `vocab_size_config_key` (e.g., `num_hidden_layers` or `vocab_size`) [mergekit/tokenizer/build.py:23-34]().
2. Inferred architectures also provide `override_num_layers` and weight templates used to identify embedding tensors [mergekit/architecture/auto.py:160-191]().

Sources: [mergekit/tokenizer/build.py:23-35](), [mergekit/architecture/auto.py:94-192]()

---

# Page: Model Card Generation

# Model Card Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/merge.py](mergekit/merge.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)

</details>



This page documents the `mergekit/card.py` module, which is responsible for generating human-readable model cards (Markdown `README.md` files) and companion configuration files written to a merge output directory. It also documents where and how card generation is triggered during a merge run.

For the CLI flag that enables card generation, see page [4.1]() (`--write-model-card`). For the LoRA extraction CLI that calls `generate_card_lora`, see page [4.4]().

---

## Overview

After a merge completes, MergeKit can write two files to the output directory:

| File | Contents |
|---|---|
| `README.md` | A Hugging Face-compatible model card in Markdown, with YAML front-matter metadata |
| `mergekit_config.yml` | A verbatim copy of the YAML configuration used to produce the merge |

Card generation is optional. It is triggered when `MergeOptions.write_model_card` is `True` inside `run_merge` in [mergekit/merge.py:99-114]().

Two separate card generators exist:

| Function | Purpose |
|---|---|
| `generate_card` | Merged model via `mergekit-yaml` [mergekit/card.py:140-185]() |
| `generate_card_lora` | Extracted LoRA adapter via `mergekit-extract-lora` [mergekit/card.py:188-222]() |

---

## Integration with `run_merge`

**Diagram: Card generation call site in the merge pipeline**

```mermaid
flowchart TD
    A["run_merge()"] --> B["Execute task graph (Executor.run)"]
    B --> C["cfg_out.save_pretrained(out_path)"]
    C --> D{"options.write_model_card?"}
    D -- "No" --> E["Save tokenizer / copy files"]
    D -- "Yes" --> F["generate_card(config, config_yaml, name)"]
    F --> G["Write README.md"]
    F --> H["Write mergekit_config.yml"]
    G --> E
    H --> E
```

Sources: [mergekit/merge.py:99-114]()

The `config_source` parameter passed to `run_merge` holds the original YAML text. If `config_source` is `None`, `merge_config.to_yaml()` is called to serialize the config object back to YAML before writing [mergekit/merge.py:100-101]().

---

## `mergekit/card.py` Module

### Templates

The module defines two top-level string templates:

- **`CARD_TEMPLATE`** — used by `generate_card` for merged models [mergekit/card.py:15-39]()
- **`CARD_TEMPLATE_LORA`** — used by `generate_card_lora` for extracted adapters [mergekit/card.py:41-59]()

Both templates begin with a YAML front-matter block (`---`) that carries Hugging Face Hub metadata fields: `base_model`, `tags`, and `library_name`.

**`CARD_TEMPLATE` structure:**

```
---
{metadata}          ← YAML: base_model list, tags, library_name
---
# {name}

... merge description ...

### Merge Method
... {merge_method} ... {base_text} ...

### Models Merged
{model_list}

### Configuration
```yaml
{config_yaml}
```
```

**`CARD_TEMPLATE_LORA` structure:**

```
---
{metadata}          ← YAML: base_model list, tags: [mergekit, peft], library_name: peft
---
# {name}

{details}           ← adapter source, base model, optional vocab size warning

### Parameters
```sh
{invocation}        ← command-line string used to run mergekit-extract-lora
```
```

Sources: [mergekit/card.py:15-59]()

---

### Helper Functions

**Diagram: Helper function relationships**

```mermaid
flowchart LR
    GC["generate_card()"] --> EPH["extract_hf_paths()"]
    GC --> MRD["modelref_md()"]
    GC --> MMD["method_md()"]
    MRD --> MLH["maybe_link_hf()"]
    MLH --> IHF["is_hf()"]
    EPH --> IHF

    GCL["generate_card_lora()"] --> EPH
    GCL --> MRD
```

Sources: [mergekit/card.py:62-185]()

#### `is_hf(path: str) -> bool`

Determines whether a given string path refers to a Hugging Face Hub repository rather than a local filesystem path [mergekit/card.py:62-76]().

Logic:

1. If the path starts with `/` or `~`, or contains more than one `/`, it is treated as a local path → returns `False` [mergekit/card.py:69-70]().
2. If the path does not exist on the local filesystem → assumed to be a HF repo → returns `True` [mergekit/card.py:71-72]().
3. Otherwise calls `huggingface_hub.repo_exists(path, repo_type="model", token=False)` and returns its result. Catches `HFValidationError` and returns `False` [mergekit/card.py:73-76]().

#### `extract_hf_paths(models: List[ModelReference]) -> Generator[str, None, None]`

Yields all HF-hosted paths from a list of `ModelReference` objects, checking both `.model.path` and `.lora.path` (if present) via `is_hf` [mergekit/card.py:79-91]().

These paths populate the `base_model` YAML front-matter field, which Hugging Face Hub uses to display model lineage.

#### `method_md(merge_method: str) -> str`

Looks up the merge method by name via `merge_methods.get(merge_method)` and returns either a Markdown hyperlink `[Pretty Name](reference_url)` if the method has a `reference_url`, or just the plain name [mergekit/card.py:94-109]().

Falls back to returning the raw method string if the name is not registered.

#### `maybe_link_hf(path: str) -> str`

Returns a Markdown link `[path](https://huggingface.co/{path})` if `is_hf(path)` is true; otherwise returns the path unchanged [mergekit/card.py:112-121]().

#### `modelref_md(model: ModelReference) -> str`

Generates a Markdown string for a `ModelReference`. If a LoRA adapter is attached, the output reads `base_model_link + lora_model_link` [mergekit/card.py:124-137]().

---

### `generate_card`

```python
def generate_card(
    config: MergeConfiguration,
    config_yaml: str,
    name: Optional[str] = None,
) -> str
```

[mergekit/card.py:140-185]()

**Steps performed:**

1. Default `name` to `"Untitled Model (1)"` if not provided [mergekit/card.py:153-154]().
2. Collect all HF-hosted paths via `extract_hf_paths(config.referenced_models())` → used as `base_model` in front-matter [mergekit/card.py:156-157]().
3. Set `tags = ["mergekit", "merge"]` [mergekit/card.py:157]().
4. Determine `actual_base`: use `config.base_model`, but set to `None` for `slerp` (historical special-case) [mergekit/card.py:159-162]().
5. If `actual_base` is set, produce `base_text = " using {modelref_md(actual_base)} as a base"` [mergekit/card.py:165-166]().
6. Build `model_bullets`: one bullet per model in `config.referenced_models()`, skipping `actual_base` (since it is mentioned in `base_text`) [mergekit/card.py:168-174]().
7. Call `CARD_TEMPLATE.format(...)` with all assembled pieces [mergekit/card.py:176-185]().

**`generate_card` input→output mapping:**

```mermaid
flowchart LR
    MC["MergeConfiguration"] --> |"referenced_models()"| RF["ModelReference list"]
    RF --> EPH["extract_hf_paths()"]
    EPH --> |"base_model field"| META["YAML front-matter"]
    RF --> MRD["modelref_md()"]
    MRD --> ML["model_list bullets"]
    MC --> |"merge_method"| MMD["method_md()"]
    MMD --> MM["merge_method string"]
    MC --> |"base_model"| BT["base_text string"]
    CY["config_yaml (str)"] --> CY2["config_yaml block"]
    META --> OUT["CARD_TEMPLATE output (README.md)"]
    ML --> OUT
    MM --> OUT
    BT --> OUT
    CY2 --> OUT
```

Sources: [mergekit/card.py:140-185]()

---

### `generate_card_lora`

```python
def generate_card_lora(
    base_ref: ModelReference,
    finetuned_ref: ModelReference,
    invocation: str,
    name: str,
    base_vocab_size: Optional[int] = None,
    final_vocab_size: Optional[int] = None,
) -> str
```

[mergekit/card.py:188-222]()

**Steps performed:**

1. Default `name` to `"Untitled LoRA Model (1)"` if empty [mergekit/card.py:196-197]().
2. Collect HF paths from `[base_ref, finetuned_ref]` → `base_model` front-matter [mergekit/card.py:199-200]().
3. Set `tags = ["mergekit", "peft"]`, `library_name = "peft"` [mergekit/card.py:200]().
4. Build `details`: a sentence describing which model was the source and which was the base [mergekit/card.py:202-205]().
5. **Vocabulary size warning**: if `base_vocab_size` and `final_vocab_size` are both provided and differ, appends a Markdown `[!WARNING]` block instructing the user to call `model.resize_token_embeddings(final_vocab_size)` before loading the adapter [mergekit/card.py:207-213]().
6. Render `CARD_TEMPLATE_LORA` [mergekit/card.py:215-222]().

The `invocation` string is supplied by the calling CLI script and contains the full shell command that was run.

---

## Output Files

**Diagram: Files written to the output directory**

```mermaid
flowchart TD
    RM["run_merge()"] --> RD["out_path/ (output directory)"]
    RD --> CFG["config.json (saved by cfg_out.save_pretrained)"]
    RD --> ST["model.safetensors.index.json + shards"]
    RD --> TOK["tokenizer files"]
    RD --> README["README.md (generate_card output)"]
    RD --> MKYML["mergekit_config.yml (verbatim config_source)"]
```

Sources: [mergekit/merge.py:96-114]()

| File | Written by | Condition |
|---|---|---|
| `config.json` | `cfg_out.save_pretrained(out_path)` | Always [mergekit/merge.py:97]() |
| `model.safetensors.*` | `TensorWriter` task | Always |
| `tokenizer.*` | `tokenizer.save_pretrained` | When tokenizer is available [mergekit/merge.py:119]() |
| `README.md` | `generate_card()` result | `options.write_model_card == True` [mergekit/merge.py:108-109]() |
| `mergekit_config.yml` | verbatim `config_source` | `options.write_model_card == True` [mergekit/merge.py:111-114]() |

---

## Front-Matter Metadata

The YAML front-matter embedded at the top of `README.md` is assembled by `yaml.dump(...)` [mergekit/card.py:177-179]() and includes:

| Field | Value |
|---|---|
| `base_model` | List of HF repo paths from `extract_hf_paths()` [mergekit/card.py:178]() |
| `tags` | `["mergekit", "merge"]` (or `["mergekit", "peft"]` for LoRA) [mergekit/card.py:178]() |
| `library_name` | `"transformers"` (or `"peft"` for LoRA) [mergekit/card.py:178]() |

The `base_model` field is interpreted by the Hugging Face Hub to display a model's ancestry and populate the "Merge of" section on the Hub model page.

Sources: [mergekit/card.py:15-185](), [mergekit/merge.py:99-114]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)
- [mergekit/multigpu_executor.py](mergekit/multigpu_executor.py)

</details>



This page covers advanced usage scenarios and capabilities of MergeKit that go beyond basic model merging. These features enable more sophisticated workflows, specialized model transformations, and high-performance execution. For basic usage, refer to [Quick Start Guide](#1.2).

## Performance and Resource Optimization

MergeKit is designed to handle "unreasonably elaborate merges" in resource-constrained situations [README.md:7-7](). It uses an out-of-core approach with lazy loading of tensors to minimize memory footprint [README.md:51-51]().

### Multi-GPU Execution
For large-scale merges, the `MultiGPUExecutor` class allows distributing computational tasks across multiple accelerators [mergekit/multigpu_executor.py:40-58](). It analyzes the task graph and partitions it into leading (main thread), parallel (GPU-distributed), and trailing tasks [mergekit/multigpu_executor.py:51-52]().

Key performance flags for `mergekit-yaml`:
- `--multi-gpu`: Enables parallel execution across available GPUs [mergekit/multigpu_executor.py:86-86]().
- `--low-cpu-memory`: Reduces RAM usage during the merge process.
- `--write-threads`: Controls the number of threads used for writing output shards [mergekit/options.py:46-46]().

For detailed tuning, see [Multi-GPU and Performance Tuning](#6.1).

## Advanced Command-Line Tools

MergeKit provides several specialized entry points for complex model surgery and optimization.

### Mixture of Experts (MoE)
The `mergekit-moe` tool allows for "sparse upcycling" of dense models into a MoE architecture [README.md:54-54](). It supports various gating modes, including `hidden_states` (computed from positive prompts), `random`, and `cheap_embed` [mergekit/scripts/moe.py:20-85]().

### LoRA Extraction
The `mergekit-extract-lora` script performs SVD-based low-rank decomposition to extract the difference between a fine-tuned model and its base as a PEFT adapter [README.md:357-364]().

### Evolutionary Optimization
The `mergekit-evolve` command implements evolutionary algorithms (like CMA-ES) to search for optimal merge parameters (weights, densities) based on evaluation scores [README.md:370-371]().

### Multi-Stage Merging
For workflows where the output of one merge is the input to another, `mergekit-multi` (and the `mergekit-multimerge` script) handles complex dependency graphs between multiple merge YAMLs [mergekit/scripts/multimerge.py:28-61]().

## Integration with Code Entities

The following diagrams illustrate how high-level advanced features map to specific classes and modules within the MergeKit codebase.

### Task Execution Architecture
Title: Multi-GPU Task Distribution Flow
```mermaid
graph TD
    subgraph "User Space"
        YAML["YAML Config"]
    end

    subgraph "Planning Phase"
        MP["MergePlanner"]
        TG["Task Graph (graph.py)"]
    end

    subgraph "Execution Phase (multigpu_executor.py)"
        MGE["MultiGPUExecutor"]
        LMT["Leading Main Tasks"]
        PT["Parallel Tasks (Islands)"]
        TMT["Trailing Main Tasks"]
    end

    subgraph "Hardware"
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        CPU["System RAM / Disk"]
    end

    YAML --> MP
    MP --> TG
    TG --> MGE
    MGE --> LMT
    LMT --> CPU
    MGE --> PT
    PT --> GPU0
    PT --> GPU1
    MGE --> TMT
    TMT --> CPU
```
Sources: [mergekit/multigpu_executor.py:40-130](), [mergekit/graph.py:29-35]()

### Model Card Generation Flow
Title: Metadata and Documentation Logic
```mermaid
graph LR
    subgraph "Code Entities (card.py)"
        GC["generate_card()"]
        GCL["generate_card_lora()"]
        ISHF["is_hf()"]
    end

    subgraph "Inputs"
        MC["MergeConfiguration"]
        MR["ModelReference"]
    end

    subgraph "Outputs"
        RM["README.md"]
    end

    MC --> GC
    MR --> ISHF
    ISHF --> GC
    GC --> RM
    GCL --> RM
```
Sources: [mergekit/card.py:140-185](), [mergekit/card.py:62-77]()

## Integration with Hugging Face

MergeKit is tightly integrated with the Hugging Face ecosystem. It uses `huggingface_hub` for repository detection and `transformers` for architecture handling [mergekit/card.py:7-9]().

- **Model Loading**: Automatically handles `trust_remote_code` and downloads models from the Hub.
- **Documentation**: The `card.py` module generates standardized `README.md` files including the YAML configuration used for the merge [mergekit/card.py:32-39]().
- **Safety**: Supports `safe_serialization` (Safetensors) for all outputs [mergekit/options.py:38-38]().

For details, see [Integration with Hugging Face](#6.3).

## Testing and Contributions

MergeKit maintains a robust test suite to ensure merge method correctness and tokenizer compatibility.

- **Pytest Suite**: Includes `test_basic_merges`, `test_tokenizer`, and `test_graph` to validate the execution engine.
- **CI Pipeline**: Uses GitHub Actions for pre-commit hooks and testing across multiple Python versions [README.md:4-4]().
- **Contribution**: Developers are encouraged to add new merge methods using the `@merge_method` decorator API [mergekit/merge_methods/sce.py:14-18]().

For details, see [Testing and Contributions](#6.4).

## Examples and Recipes

Practical applications of these advanced features—such as "Frankenmerging" (layer slicing) and complex TIES/DARE configurations—are documented with annotated YAML examples.

For details, see [Examples and Recipes](#6.2).

Sources: [README.md:1-118](), [mergekit/card.py:1-222](), [mergekit/multigpu_executor.py:1-186](), [mergekit/merge_methods/sce.py:1-73]()

---

# Page: Multi-GPU and Performance Tuning

# Multi-GPU and Performance Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/merge.py](mergekit/merge.py)
- [mergekit/multigpu_executor.py](mergekit/multigpu_executor.py)
- [mergekit/options.py](mergekit/options.py)
- [mergekit/scripts/tokensurgeon.py](mergekit/scripts/tokensurgeon.py)

</details>



## Purpose and Overview

This page covers how MergeKit distributes work across multiple GPUs, controls memory placement, and tunes I/O throughput. The relevant flags live in `MergeOptions` ([mergekit/options.py:18-41]()) and are surfaced through the CLI as documented in page 4.1. The two execution engines are `Executor` ([mergekit/graph.py:385-545]()) for single-device runs and `MultiGPUExecutor` ([mergekit/multigpu_executor.py:40-377]()) for multi-GPU runs.

For a detailed description of the task graph and scheduling system those executors build on, see page 2.3.

Sources: [mergekit/options.py:18-41](), [mergekit/merge.py:71-81]()

## Performance Options Reference

All performance-related options are fields on the `MergeOptions` model. They can be passed as CLI flags (see page 4.1) or set directly when calling `run_merge` programmatically.

### GPU Compute Options

| Option | CLI flag | Default | Description |
|--------|----------|---------|-------------|
| `cuda` | `--cuda/--no-cuda` | `False` | Perform matrix arithmetic on GPU |
| `device` | `--device` | `"cpu"` | Explicit device string (e.g. `"cuda"`, `"cuda:1"`, `"xpu"`). Set to `"auto"` to detect automatically. |
| `low_cpu_memory` | `--low-cpu-memory` | `False` | Store intermediate results on the accelerator. Reduces CPU RAM pressure when VRAM > RAM. |
| `read_to_gpu` | `--read-to-gpu` | `False` | Load tensor shards directly onto the GPU rather than going through CPU RAM first. |
| `multi_gpu` | `--multi-gpu` | `False` | Use `MultiGPUExecutor` to distribute work across all available GPUs. |
| `gpu_rich` | `--gpu-rich` | `False` | Alias that implies `cuda=True`, `low_cpu_memory=True`, `read_to_gpu=True`, `multi_gpu=True`. |

### I/O Throughput Options

| Option | CLI flag | Default | Description |
|--------|----------|---------|-------------|
| `out_shard_size` | `--out-shard-size` | `5B` | Maximum parameter count per output shard. Accepts `k`/`m`/`b` suffixes. |
| `async_write` | `--async-write/--no-async-write` | `False` | Write output shards asynchronously (faster, uses more memory). |
| `write_threads` | `--write-threads` | `1` | Number of threads for asynchronous shard writes. Only meaningful when `async_write=True`. |
| `lazy_unpickle` | `--lazy-unpickle` | `False` | Experimental lazy unpickler that reduces peak memory when reading `.bin` checkpoints. |

### CPU Threading

| Option | CLI flag | Default | Description |
|--------|----------|---------|-------------|
| `num_threads` | `--num-threads` / `-j` | `None` | Sets `torch.set_num_threads` and `torch.set_num_interop_threads`. Limits CPU parallelism for merge operations. Useful when running multiple jobs on the same machine. |

The `gpu_rich` model validator expands the alias at instantiation time [mergekit/options.py:60-66](). The `device="auto"` case uses `torch.cuda` / `torch.xpu` availability detection [mergekit/options.py:68-88]().

`num_threads` is applied inside `apply_global_options()` [mergekit/options.py:43-57](), which must be called explicitly when using the library API.

Sources: [mergekit/options.py:18-115]()

## Execution Engine Selection

`run_merge` selects between the two executors based on `options.multi_gpu` [mergekit/merge.py:71-81]():

- **`multi_gpu=False`** → `Executor(math_device=options.device, storage_device=...)`
- **`multi_gpu=True`** → `MultiGPUExecutor(targets=targets, storage_device=...)`

When `low_cpu_memory=True`, `storage_device` is set to `None` (each GPU keeps results in its own VRAM) for the `MultiGPUExecutor` [mergekit/merge.py:74-75](). Otherwise it defaults to `"cpu"`.

**Executor selection diagram**

```mermaid
flowchart TD
    RM["run_merge()"] --> Q{"options.multi_gpu?"}
    Q -->|"No"| SE["Executor\ngraph.py"]
    Q -->|"Yes"| ME["MultiGPUExecutor\nmultigpu_executor.py"]
    SE --> SD{"options.low_cpu_memory?"}
    SD -->|"Yes"| SDGPU["storage_device = options.device"]
    SD -->|"No"| SDCPU["storage_device = 'cpu'"]
    ME --> MD2{"options.low_cpu_memory?"}
    MD2 -->|"Yes"| NONE["storage_device = None\n(each GPU keeps its own)"]
    MD2 -->|"No"| CPU2["storage_device = 'cpu'"]
```

Sources: [mergekit/merge.py:71-81](), [mergekit/options.py:18-41]()

## Device Management in the Single-GPU Executor

`Executor` tracks two device roles [mergekit/graph.py:385-440]():

- **`math_device`**: where tensors are moved before a task that returns `uses_accelerator() = True`
- **`storage_device`**: where results are placed after a task completes

`_move_tensors` handles non-blocking transfers for CUDA/XPU devices [mergekit/graph.py:528-545]().

**Device flow in Executor._run()**

```mermaid
flowchart LR
    T["task.execute()"] --> RES["result tensor"]
    RES -->|"_move_tensors(result, storage_device)"| STORE["values[task_handle]"]
    STORE -->|"if next task uses_accelerator()"| MATH["_move_tensors(value, math_device)"]
    MATH --> T2["next task.execute()"]
```

Sources: [mergekit/graph.py:442-545]()

## Task Scheduling Hints

Tasks control their own scheduling behaviour through methods on the `Task` abstract base class [mergekit/graph.py:23-124]():

| Method | Default | Purpose |
|--------|---------|---------|
| `uses_accelerator()` | `False` | Return `True` to request that inputs are moved to `math_device` before execution |
| `main_thread_only()` | `False` | Return `True` to prevent the task from running in a GPU worker thread |
| `duplicate_per_gpu()` | `False` | Return `True` to run the task on every GPU independently (avoids cross-GPU transfers for cheap shared dependencies) |
| `priority()` | `0` | Higher values are scheduled earlier within the topological sort |
| `group_label()` | `None` | Tasks sharing a label are kept adjacent in the schedule |

**Task scheduling interface**

```mermaid
classDiagram
    class Task {
        <<abstract, graph.py>>
        +arguments() Dict
        +execute(**kwargs) ValueT
        +priority() int
        +group_label() Optional[str]
        +uses_accelerator() bool
        +main_thread_only() bool
        +duplicate_per_gpu() bool
    }
```

Sources: [mergekit/graph.py:23-124]()

## MultiGPUExecutor Internals

`MultiGPUExecutor.__init__` analyses the full task graph and partitions it into four distinct groups [mergekit/multigpu_executor.py:63-129]():

1. **Leading tasks** — `main_thread_only()` tasks with no non-leading dependencies. Run serially on the main thread before GPU work starts [mergekit/multigpu_executor.py:96-99]().
2. **Per-GPU tasks** — `duplicate_per_gpu()` tasks. Run on every GPU worker independently to avoid cross-GPU transfers for common shared dependencies [mergekit/multigpu_executor.py:93-95]().
3. **Parallel tasks** — everything else. Partitioned into independent *islands* (weakly connected components of the dependency subgraph) and assigned to GPUs [mergekit/multigpu_executor.py:105-126]().
4. **Trailing tasks** — `main_thread_only()` tasks with no non-trailing dependants. Run serially on the main thread after GPU work completes [mergekit/multigpu_executor.py:97-98]().

**MultiGPUExecutor task partitioning**

```mermaid
flowchart TD
    INPUT["targets: List[Task]"] --> UNIV["TaskUniverse\n+ build_schedule()"]
    UNIV --> LEAD["_find_leading_tasks()\nmain_thread_only, no non-leading deps"]
    UNIV --> TRAIL["_find_trailing_tasks()\nmain_thread_only, no non-trailing dependants"]
    UNIV --> PERGPU["per_gpu_tasks\nduplicate_per_gpu() == True"]
    UNIV --> PAR["parallel_handles\neverything else"]
    PAR --> ISLAND["_assign_islands_to_gpus()\nweakly_connected_components"]
    ISLAND --> GPU0["GPU:0 worker\n_device_worker()"]
    ISLAND --> GPU1["GPU:1 worker\n_device_worker()"]
    PERGPU --> GPU0
    PERGPU --> GPU1
    LEAD --> MAINPRE["Executor (main thread)\nbefore GPU workers"]
    TRAIL --> MAINPOST["Executor (main thread)\nafter GPU workers"]
```

Sources: [mergekit/multigpu_executor.py:63-129]()

### Island Assignment and Load Balancing

`_assign_islands_to_gpus` builds a directed graph from inter-parallel-task edges, extracts weakly connected components (islands), and assigns each island to whichever GPU currently has the fewest tasks — a simple but effective greedy load-balance [mergekit/multigpu_executor.py:277-327]().

### GPU Worker Threads

Each GPU gets a `_device_worker` call in a `concurrent.futures.ThreadPoolExecutor` [mergekit/multigpu_executor.py:167-179](). The worker creates a CUDA/XPU stream, wraps an `Executor` that runs only its assigned tasks (plus the per-GPU tasks), and pushes completed results back to the main thread via a `queue.Queue` [mergekit/multigpu_executor.py:329-377]().

Only results needed by `targets` or `trailing_dependencies` are retained; all other intermediate tensors are set to `None` to free VRAM promptly [mergekit/multigpu_executor.py:365-375]().

**MultiGPUExecutor.run() sequence**

```mermaid
sequenceDiagram
    participant Main
    participant Progress as "progress_thread"
    participant W0 as "_device_worker(GPU:0)"
    participant W1 as "_device_worker(GPU:1)"

    Main->>Main: "Executor (leading tasks)"
    Main->>Progress: "start()"
    Main->>W0: "ThreadPoolExecutor.submit()"
    Main->>W1: "ThreadPoolExecutor.submit()"
    W0-->>Progress: "task_completion_queue.put()"
    W1-->>Progress: "task_completion_queue.put()"
    W0-->>Main: "future done"
    W1-->>Main: "future done"
    Main->>Progress: "done_event.set()"
    Main->>Main: "Executor (trailing tasks)"
    Main->>Main: "yield target results"
```

Sources: [mergekit/multigpu_executor.py:131-205]()

## Using Multi-GPU Acceleration

### Command-Line Usage

To enable multi-GPU support via command line:

```bash
mergekit-yaml config.yaml output_path --gpu-rich
```

Or with individual options:

```bash
mergekit-yaml config.yaml output_path --cuda --low-cpu-memory --read-to-gpu --multi-gpu
```

Sources: [mergekit/options.py:105-112](), [mergekit/merge.py:71-75]()

### Memory Considerations

When using multiple GPUs, consider these factors:

1. **Model Size**: Each GPU needs sufficient VRAM to handle its assigned tasks.
2. **Storage Device**: Set `low_cpu_memory=True` if your GPU VRAM exceeds your CPU RAM.
3. **Read to GPU**: Enable `read_to_gpu=True` to load tensors directly to GPU, reducing CPU memory usage and potential bottlenecking [mergekit/options.py:108-109]().
4. **Async Write**: Using `--async-write` with `--write-threads` can speed up the final saving phase but increases peak memory as multiple output shards are held in memory simultaneously [mergekit/options.py:113-114]().

### Example Configuration

Here's an example of how you might configure MergeKit for multi-GPU merging in a Python script:

```python
import yaml
from mergekit.config import MergeConfiguration
from mergekit.merge import run_merge
from mergekit.options import MergeOptions

# Configure GPU options
options = MergeOptions(
    gpu_rich=True,  # Enable all GPU acceleration options
    out_shard_size="5B", # Set output shard size
    async_write=True,
    write_threads=4
)

# Apply global options (sets seed, configures logging, sets torch threads)
options.apply_global_options()

# Load merge configuration
with open("config.yaml", "r") as f:
    merge_config = MergeConfiguration.model_validate(yaml.safe_load(f))

# Run the merge with GPU acceleration
run_merge(
    merge_config,
    "output_model_path",
    options=options
)
```

Sources: [mergekit/merge.py:30-35](), [mergekit/options.py:43-57](), [mergekit/options.py:60-66]()

---

# Page: Examples and Recipes

# Examples and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/arcee_fusion.yml](examples/arcee_fusion.yml)
- [examples/bio-merge.yml](examples/bio-merge.yml)
- [examples/gradient-slerp.yml](examples/gradient-slerp.yml)
- [examples/linear.yml](examples/linear.yml)
- [examples/orcamini-platy-44layer.yml](examples/orcamini-platy-44layer.yml)
- [examples/ties.yml](examples/ties.yml)
- [notebook.ipynb](notebook.ipynb)

</details>



This page provides practical examples and ready-to-use configurations for common model merging scenarios with MergeKit. These recipes demonstrate effective patterns and best practices for merging language models in various situations.

For theoretical information about merge methods and their parameters, see [Merge Methods](). For details on the configuration system syntax, see [Configuration System]().

## Merge Configuration Patterns

MergeKit supports several fundamental patterns for merging models. Each pattern addresses different use cases and requires specific configuration approaches.

### Recipe Architecture Mapping

The following diagram bridges the natural language "Recipe" concepts to the internal `MergeConfiguration` structure defined in `mergekit/config.py`.

**System Name to Code Entity Mapping:**

```mermaid
flowchart TD
    subgraph "Recipe Types (Conceptual)"
        R1["Linear Blend"]
        R2["Task Vector (TIES/DARE)"]
        R3["Layer Slicing (Passthrough)"]
    end

    subgraph "MergeConfiguration [mergekit/config.py:166-200]"
        MC["MergeConfiguration (Class)"]
        MC_M["models: List[InputModelDefinition]"]
        MC_S["slices: List[OutputSliceDefinition]"]
        MC_B["base_model: Optional[ModelReference]"]
        MC_MM["merge_method: str"]
    end

    subgraph "Execution Logic [mergekit/merge.py]"
        RM["run_merge()"]
    end

    R1 -->|"uses"| MC_M
    R2 -->|"uses"| MC_B
    R3 -->|"uses"| MC_S
    
    MC_M --> MC
    MC_S --> MC
    MC_B --> MC
    MC_MM --> MC
    
    MC --> RM
```

**How recipe patterns map to YAML top-level structure:**

| Pattern | Top-level Key | Required | Notes |
|---|---|---|---|
| Full-model merge | `models:` | `merge_method` | Standard weighted merge of entire models. |
| Task vector merge | `models:` + `base_model:` | `merge_method` | Base subtracted to form task vectors (TIES, DARE). |
| Layer stacking | `slices:` | `merge_method: passthrough` | Manual selection of layer ranges. |
| Per-layer gradient | `parameters.t` or `weight` as list | | Values interpolated across model depth. |

Sources: [mergekit/config.py:166-200](), [examples/linear.yml:1-12](), [examples/ties.yml:1-22](), [examples/gradient-slerp.yml:1-20](), [examples/orcamini-platy-44layer.yml:1-9](), [examples/bio-merge.yml:1-15]()

## Basic Examples

### Linear Merging

The simplest technique is a weighted average. From `examples/linear.yml`:

```yaml
models:
  - model: psmathur/orca_mini_v3_13b
    parameters:
      weight: 1.0
  - model: WizardLM/WizardLM-13B-V1.2
    parameters:
      weight: 0.3
  - model: garage-bAInd/Platypus2-13B
    parameters:
      weight: 0.5
merge_method: linear
dtype: float16
```

Note that `weight` is specified under each model's `parameters:` block [examples/linear.yml:3-10]().

### SLERP with Per-Layer Gradient Parameters

SLERP interpolates spherically between two models. The `t` parameter controls the interpolation ratio. From `examples/gradient-slerp.yml`:

```yaml
slices:
  - sources:
      - model: psmathur/orca_mini_v3_13b
        layer_range: [0, 40]
      - model: garage-bAInd/Platypus2-13B
        layer_range: [0, 40]
merge_method: slerp
base_model: psmathur/orca_mini_v3_13b
parameters:
  t:
    - filter: self_attn
      value: [0, 0.5, 0.3, 0.7, 1]
    - filter: mlp
      value: [1, 0.5, 0.7, 0.3, 0]
    - value: 0.5 # fallback
dtype: float16
```

This configuration applies different layer-wise gradients to attention versus MLP tensors [examples/gradient-slerp.yml:13-19]().

### Layer Stacking (Frankenmerging)

Layer stacking uses `passthrough` to concatenate layers from different models:

```yaml
slices:
  - sources:
    - model: psmathur/orca_mini_v3_13b
      layer_range: [0, 24]
  - sources:
    - model: garage-bAInd/Platypus2-13B
      layer_range: [20, 40]
merge_method: passthrough
dtype: float16
```

This creates a 44-layer model by taking layers 0-24 from the first model and 20-40 from the second [examples/orcamini-platy-44layer.yml:1-10]().

## Advanced Recipes

### TIES Merging

TIES reduces interference by sparsifying task vectors. From `examples/ties.yml`:

```yaml
models:
  - model: psmathur/orca_mini_v3_13b
    parameters:
      density: [1, 0.7, 0.1]   # density gradient
      weight: 1.0
  - model: garage-bAInd/Platypus2-13B
    parameters:
      density: 0.5
      weight: [0, 0.3, 0.7, 1]  # weight gradient
  - model: WizardLM/WizardMath-13B-V1.0
    parameters:
      density: 0.33
      weight:
        - filter: mlp
          value: 0.5
        - value: 0
merge_method: ties
base_model: TheBloke/Llama-2-13B-fp16
parameters:
  normalize: true
  int8_mask: true
dtype: float16
```

This demonstrates **density gradients** and **filter-based weights** [examples/ties.yml:1-22]().

### Domain-Specific Bio-Merge

The `examples/bio-merge.yml` demonstrates merging a general instruction model with a domain-specialized one:

```yaml
models:
  - model: mistralai/Mistral-7B-Instruct-v0.2
    parameters:
      density: 0.5
      weight: 0.5
  - model: BioMistral/BioMistral-7B
    parameters:
      density: 0.5
      weight: 0.5
merge_method: ties
base_model: mistralai/Mistral-7B-v0.1
parameters:
  normalize: false
  int8_mask: true
dtype: float16
```

Sources: [examples/bio-merge.yml:1-15]()

### Arcee Fusion

Arcee Fusion is a specialized method typically used for merging two models with a shared base:

```yaml
models:
  - model: model_a
  - model: model_b
merge_method: arcee_fusion
base_model: model_a
dtype: bfloat16
```

Sources: [examples/arcee_fusion.yml:1-7]()

## Parameter Specification Patterns

Parameters can be specified at different levels with varying precedence.

**Precedence Hierarchy Diagram:**

```mermaid
graph TD
    subgraph "Precedence (Highest to Lowest)"
        P1["Tensor-specific Parameters [ConditionalParameter]"]
        P2["Output Slice Parameters [ParameterSetting]"]
        P3["Input Model Parameters [ParameterSetting]"]
        P4["Global Parameters [dict]"]
    end

    P1 --> P2
    P2 --> P3
    P3 --> P4
```

Sources: [mergekit/config.py:46-75](), [mergekit/config.py:80-97]()

## Python API Usage (Notebook)

The `notebook.ipynb` demonstrates how to execute these recipes programmatically.

**Code to System Mapping:**

```mermaid
sequenceDiagram
    participant U as User Script
    participant C as MergeConfiguration [mergekit/config.py]
    participant O as MergeOptions [mergekit/merge.py]
    participant R as run_merge() [mergekit/merge.py]

    U->>C: model_validate(yaml_data)
    U->>O: MergeOptions(cuda=True, ...)
    U->>R: run_merge(config, options)
```

**Implementation snippet from notebook:**

```python
from mergekit.config import MergeConfiguration
from mergekit.merge import MergeOptions, run_merge

with open(CONFIG_YML, "r", encoding="utf-8") as fp:
    merge_config = MergeConfiguration.model_validate(yaml.safe_load(fp))

run_merge(
    merge_config,
    out_path=OUTPUT_PATH,
    options=MergeOptions(
        cuda=torch.cuda.is_available(),
        copy_tokenizer=True,
        lazy_unpickle=False,
        low_cpu_memory=False,
    ),
)
```

Sources: [notebook.ipynb:45-61]()

---

# Page: Integration with Hugging Face

# Integration with Hugging Face

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/common.py](mergekit/common.py)
- [mergekit/graph.py](mergekit/graph.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)

</details>



MergeKit is designed for deep integration with the Hugging Face (HF) ecosystem, leveraging the `transformers`, `huggingface_hub`, and `peft` libraries to facilitate model downloading, architecture handling, and result sharing.

## Hugging Face Hub Interaction

MergeKit interacts with the Hugging Face Hub for both fetching input models and preparing the output model's metadata.

### Model Downloading and Caching
The `ModelPath` class handles the identification of models on the Hub, including support for specific revisions using the `@` syntax [mergekit/common.py:61-76](). When a model is not found locally, `ModelReference` uses `huggingface_hub.snapshot_download` to fetch the necessary files, specifically targeting safetensors, PyTorch bins, and tokenizer configurations [mergekit/common.py:161-180]().

### Model Card Generation
MergeKit automatically generates a `README.md` (model card) for merged models using the `mergekit/card.py` module. This card includes:
*   **Metadata**: YAML frontmatter containing `base_model` references, `tags` (e.g., "mergekit", "merge"), and the `library_name: transformers` [mergekit/card.py:176-179]().
*   **Merge Details**: The specific merge method used, with links to relevant papers if available [mergekit/card.py:101-109]().
*   **Configuration**: The full YAML configuration used to produce the merge, embedded in the card for reproducibility [mergekit/card.py:184]().

### Hub Detection
The `is_hf()` utility function determines if a given string is a valid Hugging Face repository or a local path by checking for local existence and using `huggingface_hub.repo_exists()` [mergekit/card.py:62-76]().

Sources: [mergekit/common.py:61-180](), [mergekit/card.py:15-185]()

## Transformers Library Dependency Surface

MergeKit utilizes the `transformers` library primarily for configuration management and architecture-agnostic loading.

### Configuration and AutoClasses
MergeKit uses `AutoConfig` to inspect model properties without loading the full weights [mergekit/common.py:142-150](). It also maps architecture names to the appropriate `AutoModel` class (e.g., `AutoModelForCausalLM`) to support specialized model types like Masked LM or Sequence Classification [mergekit/common.py:361-378]().

### Tokenizer Integration
Tokenizers are handled through `transformers` classes, with MergeKit providing utilities to build union tokenizers or strip specific components. The system supports multiple `tokenizer_source` options, allowing the merged model to inherit the tokenizer from the base model, a specific input model, or a combination of all inputs.

| Function | Role | Source |
| :--- | :--- | :--- |
| `get_config_value` | Retrieves nested attributes from a `PretrainedConfig` | [mergekit/common.py:48-58]() |
| `set_config_value` | Updates nested attributes in a `PretrainedConfig` | [mergekit/common.py:35-46]() |
| `get_auto_cls` | Maps architecture strings to `transformers` Auto classes | [mergekit/common.py:361-378]() |

Sources: [mergekit/common.py:26-150](), [mergekit/common.py:361-378]()

## PEFT and LoRA Merging

MergeKit integrates with the `peft` library to handle Low-Rank Adaptation (LoRA) modules.

### On-the-fly LoRA Merging
If a `ModelReference` includes a LoRA path (formatted as `base_model+lora_model`), MergeKit can perform a "pre-merge" to flatten the adapter into the base model before the main merging process begins [mergekit/common.py:100-140]().

### Data Flow for LoRA Integration
The following diagram illustrates how MergeKit uses `peft` to resolve adapters into a standard model format for the execution graph.

**LoRA Resolution Process**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Input["User Config: 'model+lora'"]
    end

    subgraph "Code Entity Space"
        MR["ModelReference [mergekit/common.py]"]
        MRM["ModelReference.merged() [mergekit/common.py]"]
        PEFT["peft.PeftModel [peft]"]
        MU["merge_and_unload() [peft]"]
        Save["model.save_pretrained() [transformers]"]
    end

    Input --> MR
    MR --> MRM
    MRM -->|Load Base| PEFT
    PEFT -->|Apply Adapter| MU
    MU -->|Flatten Weights| Save
    Save -->|Local Cache Path| NewMR["New ModelReference (Local)"]
```

Sources: [mergekit/common.py:91-140]()

## Implementation Details

### trust_remote_code Handling
MergeKit explicitly propagates the `trust_remote_code` flag through its configuration and loading functions. This is essential for models that use custom code not yet integrated into the main `transformers` library [mergekit/common.py:103-146]().

### Architecture Overrides
Users can force a specific architecture using `override_architecture` in the `ModelReference`. This modifies the `architectures` list in the `PretrainedConfig` before it is used to instantiate the model or infer tensor mappings [mergekit/common.py:148-150]().

**Integration Logic Flow**
```mermaid
flowchart LR
    subgraph "Hugging Face Hub"
        Repo["Model Repo"]
    end

    subgraph "MergeKit IO [mergekit/io]"
        STI["ShardedTensorIndex"]
        LTL["LazyTensorLoader"]
    end

    subgraph "MergeKit Core [mergekit/common.py]"
        MRef["ModelReference"]
        MPath["ModelPath"]
    end

    MPath -->|Validates| Repo
    MRef -->|huggingface_hub.snapshot_download| Repo
    MRef -->|Initializes| STI
    STI -->|Provides Index| LTL
    LTL -->|Lazy Load| Tasks["Merge Tasks"]
```

Sources: [mergekit/common.py:61-191](), [mergekit/io/loader.py:1-79]()

---

# Page: Testing and Contributions

# Testing and Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/create_a_merge_method.md](docs/create_a_merge_method.md)
- [docs/merge_methods.md](docs/merge_methods.md)
- [mergekit/_data/architectures/gpt2.json](mergekit/_data/architectures/gpt2.json)
- [mergekit/merge_methods/easy_define.py](mergekit/merge_methods/easy_define.py)
- [mergekit/merge_methods/karcher.py](mergekit/merge_methods/karcher.py)
- [mergekit/merge_methods/nearswap.py](mergekit/merge_methods/nearswap.py)
- [mergekit/merge_methods/ram.py](mergekit/merge_methods/ram.py)
- [mergekit/merge_methods/registry.py](mergekit/merge_methods/registry.py)
- [tests/common.py](tests/common.py)
- [tests/test_basic_merges.py](tests/test_basic_merges.py)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)

</details>



This page covers the MergeKit test suite, the CI pipeline that enforces code quality, and the workflow for contributing changes. It describes the test utilities in `tests/common.py`, the individual test modules, and the pre-commit and pytest configuration.

For information on the merge methods themselves, see [Merge Methods (3)](). For the internal execution framework being tested, see [Task Execution Framework (2.3)]().

---

## Test Suite Overview

The test suite lives under the `tests/` directory and is organized around three concerns:

| File | Test Class(es) | What It Covers |
|---|---|---|
| `tests/test_basic_merges.py` | `TestBasicMerges` | End-to-end execution of every registered merge method |
| `tests/test_tokenizer.py` | `TestTokenizerMerges` | Tokenizer union/base/model sourcing and embedding alignment |
| `tests/test_graph.py` | `TestTaskClass`, `TestExecutorClass`, `TestExecutorGroupLabel`, `TestExecutorSingleExecution`, `TestExecutorCircularDependency` | DAG execution, scheduling, deduplication, circular dependency detection |

All test modules share the utilities defined in `tests/common.py`.

Sources: `tests/test_basic_merges.py`, `tests/test_tokenizer.py`, `tests/test_graph.py`, `tests/common.py`

---

## Test Infrastructure (`tests/common.py`)

`tests/common.py` provides the core helpers used by all test modules.

### Model Fixtures

Three factory functions create minimal in-memory models and save them to disk as `safetensors` checkpoints:

| Function | Architecture | Key Config |
|---|---|---|
| `make_picollama(path, vocab_size=64)` | `LlamaForCausalLM` | `hidden_size=32`, `num_hidden_layers=2` |
| `make_gpt2size(path)` | `GPT2LMHeadModel` | `n_layer=12`, `n_embd=768` |
| `make_picoLlaVa(path)` | `LlavaForConditionalGeneration` | Llama text (`hidden_size=32`) + CLIP vision (`hidden_size=64`) |

All three save via `model.save_pretrained(path, safe_serialization=True)` and return the path as a string.

Sources: [tests/common.py:76-133]()

### `run_and_check_merge`

`run_and_check_merge` is the single assertion harness used by every integration test. Its signature:

```python
def run_and_check_merge(
    config: MergeConfiguration,
    check_nan: bool = True,
    check_tensors: bool = True,
    validate: Optional[Callable[[str], None]] = None,
    index_json_name: Optional[str] = None,
    auto_arch: bool = False,
)
```

It runs in a temporary directory via `tempfile.TemporaryDirectory`, then performs several checks:

**Run and check flow:**

```mermaid
flowchart TD
    A["run_and_check_merge(config)"] --> B["run_merge(config, out_path=tmpdir, options=MergeOptions())"]
    B --> C{"index.json or\nsingle shard exists?"}
    C -- "No" --> FAIL1["AssertionError:\nNo model produced"]
    C -- "Yes" --> D{"config.json\nexists?"}
    D -- "No" --> FAIL2["AssertionError:\nNo config json"]
    D -- "Yes" --> E{"check_nan=True?"}
    E -- "Yes" --> F["LazyTensorLoader.from_disk(tmpdir)\ncheck isnan() for all tensors"]
    F --> G{"check_tensors=True?"}
    E -- "No" --> G
    G -- "Yes" --> H["arch_info_for_config or\nget_architecture_info\nverify all non-optional WeightInfo present"]
    H --> I{"validate callable?"}
    G -- "No" --> I
    I -- "Yes" --> J["validate(tmpdir)"]
    J --> DONE["Pass"]
    I -- "No" --> DONE
```

Sources: [tests/common.py:25-73]()

The `validate` parameter accepts a `Callable[[str], None]` that receives the output path; individual tests use this to assert specific tensor values, tokenizer sizes, or config fields.

---

## Test Modules

### `tests/test_basic_merges.py` — End-to-End Merge Tests

`TestBasicMerges` uses `pytest` session-scoped fixtures to create model checkpoints once per test session:

```mermaid
flowchart LR
    subgraph "Session Fixtures"
        FA["model_a\nmake_picollama()"]
        FB["model_b\nmake_picollama()"]
        FC["model_c\nmake_picollama()"]
        FVLMA["vlm_a\nmake_picoLlaVa()"]
        FVLMB["vlm_b\nmake_picoLlaVa()"]
        FVLMC["vlm_c\nmake_picoLlaVa()"]
        FGPT["gpt2_like\nmake_gpt2size()"]
    end

    subgraph "TestBasicMerges"
        T1["test_gpt2_copy\npassthrough"]
        T2["test_gpt2_stack\npassthrough + slices"]
        T3["test_passthrough_scale\nscale=0 filter"]
        T4["test_linear_merge"]
        T5["test_slerp_merge"]
        T6["test_nuslerp_merges"]
        T7["test_task_arithmetic_merge"]
        T8["test_ties_merge"]
        T9["test_dare_ties_merge"]
        T10["test_model_stock_merge"]
        T11["test_arcee_fusion_merge"]
        T12["test_nearswap_merge"]
        T13["test_della_merge"]
        T14["test_karcher_merge"]
        T15["test_sce_merge / test_ram_merge\ntest_ramplus_tl_merge"]
        T16["test_breadcrumbs_merge"]
        T17["test_multislerp_merge"]
    end

    FA --> T4
    FB --> T4
    FA & FB & FC --> T7
    FVLMA & FVLMB --> T5
```

Sources: [tests/test_basic_merges.py:22-54](), [tests/test_basic_merges.py:57-410]()

The `two_model_config` helper constructs a standard `MergeConfiguration` with two models at weights `0.6` / `0.4`, an optional `base_model`, and optional global parameters. Tests that expect failures (e.g., `test_della_invalid_epsilon`) wrap `run_and_check_merge` in `pytest.raises(ValueError)`.

Every VLM test passes `auto_arch=True` to `run_and_check_merge`, which calls `get_architecture_info(config, MergeOptions())` instead of `arch_info_for_config(model_config)` because `LlavaForConditionalGeneration` requires architecture detection from the merge config rather than model config alone.

Sources: [tests/test_basic_merges.py:292-317](), [tests/common.py:57-70]()

#### Merge Methods Covered

| Test Method | Merge Method | Notable Parameters Tested |
|---|---|---|
| `test_linear_merge` | `linear` | — |
| `test_slerp_merge` | `slerp` | `t=0.35` |
| `test_nuslerp_merges` | `nuslerp` | all combos of `nuslerp_row_wise`, `nuslerp_flatten`; zero-sum weights |
| `test_task_arithmetic_merge` | `task_arithmetic` | — |
| `test_ties_merge` | `ties` | `density=0.3` |
| `test_dare_ties_merge` | `dare_ties` | `density=0.66` |
| `test_breadcrumbs_merge` | `breadcrumbs` | — |
| `test_della_merge` | `della` | `density=0.66`, `epsilon=0.05`, `lambda=0.5` |
| `test_della_invalid_epsilon` | `della` | `epsilon=1.35` → expects `ValueError` |
| `test_model_stock_merge` | `model_stock` | — |
| `test_model_stock_filterwise_merge` | `model_stock` | `filter_wise=True` |
| `test_arcee_fusion_merge` | `arcee_fusion` | — |
| `test_nearswap_merge` | `nearswap` | `t=0.0001` |
| `test_karcher_merge` | `karcher` | `max_iter=5`, `tol=1e-5` |
| `test_sce_merge` | `sce` | `select_topk=0.5` |
| `test_ram_merge` | `ram` | — |
| `test_ramplus_tl_merge` | `ramplus_tl` | `r=0.05`, `alpha=1.0` |
| `test_multislerp_merge` | `multislerp` | — |
| `test_passthrough_scale` | `passthrough` | `scale=0` filtered to `o_proj`; verifies tensor is all-zero |
| `test_gpt2_stack` | `passthrough` + `slices` | Stacks 2×12 layers, verifies `config.n_layer == 24` |

Sources: [tests/test_basic_merges.py:57-410]()

---

### `tests/test_tokenizer.py` — Tokenizer Merge Tests

`TestTokenizerMerges` tests `tokenizer_source` handling for merges involving models with different vocabularies. It uses three session fixtures:

| Fixture | Vocab Size | Added Tokens |
|---|---|---|
| `model_base` | 64 | None |
| `model_chatml` | 66 | `<|im_start|>`, `<|im_end|>` |
| `model_padded` | 64 | `<UNUSED_0>` through `<UNUSED_3>` |

`make_tokenizer` in `tests/test_tokenizer.py` constructs a BPE tokenizer from scratch using the `tokenizers` library and saves it via `LlamaTokenizerFast`.

The `ModelEmbeddings` helper class loads `model.embed_tokens.weight` from disk via `LazyTensorLoader` to enable per-token embedding comparisons.

| Test | `tokenizer_source` | Key Assertion |
|---|---|---|
| `test_legacy_mode` | None (unset) | Output vocab = 64; tokenizer from base |
| `test_source_base` | `"base"` | Output vocab = 64 |
| `test_source_union` | `"union"` | Output vocab = 66; ChatML tokens present; unused tokens absent; embeddings from source model |
| `test_source_model` | `model_chatml` path | Output vocab = 66 |
| `test_slerp_union` | `"union"` + `slerp` | Union vocab preserved through slerp |
| `test_force_token` | `TokenizerConfig` | Per-token source forcing via `TokenizerConfig.tokens` |
| `test_model_token_id` | `TokenizerConfig` | Per-token source by raw token ID |
| `test_pad_to_multiple_of` | `TokenizerConfig` | `pad_to_multiple_of=16`; embedding matrix padded; `config.vocab_size` rounded up |

Sources: [tests/test_tokenizer.py:1-329]()

---

### `tests/test_graph.py` — Execution Graph Tests

Tests the `Executor` and `Task` classes from `mergekit/graph.py` using a `DummyTask` that stores a result value and a dict of dependency tasks.

| Test Class | Coverage |
|---|---|
| `TestTaskClass` | `execute()` returns value; default `priority()` is 0; default `group_label()` is None |
| `TestExecutorClass` | Initialization, empty list, scheduling with dependencies, dependency ordering, `run()` yielding results, `execute()` side effects |
| `TestExecutorGroupLabel` | Tasks sharing a group label are scheduled consecutively when possible |
| `TestExecutorSingleExecution` | A shared dependency task is executed exactly once even when referenced by multiple downstream tasks |
| `TestExecutorCircularDependency` | `CircularTask` (depends on itself) raises `networkx.NetworkXUnfeasible` |

`_make_schedule` is a test helper that constructs an `Executor` and returns the ordered list of tasks from `executor.schedule.tasks`.

Sources: [tests/test_graph.py:1-210]()

---

## CI Pipeline

The CI is defined in `.github/workflows/pre-commit.yml` and runs two jobs on every push and pull request.

```mermaid
flowchart TD
    subgraph "Trigger: push or pull_request"
        PUSH["git push / PR opened"]
    end

    PUSH --> JOB1["Job: pre-commit\nubuntu-latest"]
    JOB1 --> UV1["astral-sh/setup-uv@v5\nuv 0.5.29"]
    UV1 --> PRECOMMIT["uv run pre-commit run\n--all-files"]

    PRECOMMIT --> HOOK1["check-added-large-files"]
    PRECOMMIT --> HOOK2["check-yaml\n--allow-multiple-documents"]
    PRECOMMIT --> HOOK3["check-json"]
    PRECOMMIT --> HOOK4["check-ast"]
    PRECOMMIT --> HOOK5["isort"]
    PRECOMMIT --> HOOK6["black 25.1.0"]
    PRECOMMIT --> HOOK7["trailing-whitespace"]
    PRECOMMIT --> HOOK8["end-of-file-fixer"]

    JOB1 -->|"needs: pre-commit\nonly on main or PR"| JOB2["Job: pytest\nmatrix: 3.10, 3.11, 3.12"]
    JOB2 --> UV2["astral-sh/setup-uv@v5"]
    UV2 --> INSTALL["uv python pin VERSION\nuv sync --dev --no-extra vllm --extra test"]
    INSTALL --> RUN["uv run pytest\ntimeout: 5 min"]
```

Key details:
- The `pytest` job only runs when `github.ref == 'refs/heads/main'` or `github.event_name == 'pull_request'`. It does not run on arbitrary pushes to non-main branches.
- `fail-fast: false` is set on the matrix, so a failure on one Python version does not cancel the others.
- `timeout-minutes: 5` keeps the suite fast.
- The `vllm` extra is explicitly excluded (`--no-extra vllm`) to avoid heavy GPU dependencies in CI.

Sources: [.github/workflows/pre-commit.yml:1-41](), [.pre-commit-config.yaml:1-22]()

---

## Development Environment Setup

From `CONTRIBUTING.md`, the recommended setup uses `uv`:

```bash
# 1. Fork and clone
git clone https://github.com/arcee-ai/mergekit.git && cd mergekit

# 2. Create virtual environment
uv venv .venv && source .venv/bin/activate

# 3. Install in editable mode with dev + test extras
uv pip install -e ".[test,dev]"

# 4. Install pre-commit hooks
pre-commit install
```

To run the test suite locally:

```bash
pytest tests/
```

To run pre-commit checks manually:

```bash
pre-commit run --all-files
```

Sources: [CONTRIBUTING.md:44-113]()

---

## Contribution Workflow

```mermaid
flowchart LR
    A["Fork arcee-ai/mergekit"] --> B["git checkout -b my-feature-branch"]
    B --> C["Make changes\n(code + tests + docs)"]
    C --> D["git commit\n(pre-commit runs automatically)"]
    D --> E{"Hooks pass?"}
    E -- "No" --> C
    E -- "Yes" --> F["pytest tests/\nAll tests must pass"]
    F --> G{"Tests pass?"}
    G -- "No" --> C
    G -- "Yes" --> H["git push origin my-feature-branch"]
    H --> I["Open PR targeting\narcee-ai/mergekit main"]
    I --> J["CLA bot comments\n(sign once)"]
    J --> K["CI: pre-commit + pytest matrix\n3.10 / 3.11 / 3.12"]
    K --> L["Maintainer review"]
    L --> M["Squash + merge"]
```

Key policies from `CONTRIBUTING.md`:

- PRs are always **squash merged**, so commit history on the branch does not need to be clean.
- A **CLA** (Contributor License Agreement) must be signed once via the CLA Assistant Lite bot before any contribution can be merged.
- The PR description should link related issues using `#<issue-number>` (e.g., `Closes #123`).
- PRs can be opened as **drafts** and marked ready when complete.

Sources: [CONTRIBUTING.md:1-148]()

---

## Adding Tests for New Merge Methods

When adding a new merge method (see [Creating Custom Merge Methods (3.5)]()), a corresponding test in `TestBasicMerges` is expected. The standard pattern:

1. Add a test method `test_<method_name>_merge` to `TestBasicMerges` in `tests/test_basic_merges.py`.
2. Use `self.two_model_config(model_a, model_b, merge_method="<name>", base_model=..., params={...})` to construct the config.
3. Call `run_and_check_merge(config)` — this verifies no NaN output, all expected tensors are present, and `config.json` was written.
4. Add a `validate=` callback if the method has specific output properties to verify (e.g., tensor values, shape, config fields).

For VLM coverage, mirror the LLM test with `vlm_a/vlm_b/vlm_c` fixtures and `auto_arch=True`.

Sources: [tests/test_basic_merges.py:292-317](), [tests/common.py:25-73]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mergekit/_data/architectures/afmoe_partial.json](mergekit/_data/architectures/afmoe_partial.json)
- [mergekit/_data/architectures/glm4moe.json](mergekit/_data/architectures/glm4moe.json)
- [mergekit/architecture/__init__.py](mergekit/architecture/__init__.py)
- [mergekit/architecture/auto.py](mergekit/architecture/auto.py)
- [mergekit/architecture/moe_defs.py](mergekit/architecture/moe_defs.py)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/common.py](mergekit/common.py)
- [mergekit/evo/actors.py](mergekit/evo/actors.py)
- [mergekit/evo/strategy.py](mergekit/evo/strategy.py)
- [mergekit/graph.py](mergekit/graph.py)
- [mergekit/io/tensor_writer.py](mergekit/io/tensor_writer.py)
- [mergekit/merge_methods/__init__.py](mergekit/merge_methods/__init__.py)
- [mergekit/merge_methods/generalized_task_arithmetic.py](mergekit/merge_methods/generalized_task_arithmetic.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)
- [mergekit/options.py](mergekit/options.py)
- [mergekit/scripts/evolve.py](mergekit/scripts/evolve.py)
- [mergekit/scripts/tokensurgeon.py](mergekit/scripts/tokensurgeon.py)
- [mergekit/sparsify.py](mergekit/sparsify.py)
- [mergekit/tokenizer/build.py](mergekit/tokenizer/build.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_sparsify.py](tests/test_sparsify.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and abbreviations used throughout MergeKit. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the toolkit.

## Merge Methods & Jargon

Terminology related to the mathematical algorithms used to combine model weights.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Task Vector** | The difference between a fine-tuned model's weights and its base model's weights ($W_{ft} - W_{base}$). | [mergekit/merge_methods/generalized_task_arithmetic.py:217-217]() |
| **Sparsification** | The process of removing (zeroing out) weights from a task vector based on a criteria (e.g., magnitude) to reduce interference. | [mergekit/sparsify.py:178-185]() |
| **Density** | A parameter (0.0 to 1.0) defining the fraction of weights to retain during sparsification. | [mergekit/merge_methods/generalized_task_arithmetic.py:63-63]() |
| **Consensus** | A method (e.g., `count`, `sum`) used to resolve conflicting signs in task vectors across multiple models. | [mergekit/merge_methods/generalized_task_arithmetic.py:23-26]() |
| **SLERP** | Spherical Linear Interpolation. Used to interpolate between two vectors while preserving the geometric properties of the hypersphere. | [mergekit/merge_methods/__init__.py:4-4]() |
| **Frankenmerging** | Informally used to describe "Passthrough" merges where layers from different models are stacked sequentially. | [README.md:53-53]() |

**Sources:** [mergekit/merge_methods/generalized_task_arithmetic.py:23-220](), [mergekit/sparsify.py:10-20](), [README.md:53-53]()

---

## Architecture Concepts

Terms used by the system to identify and map the internal structure of various LLM families.

*   **ModelArchitecture**: A high-level definition of a model's structure, mapping logical components to `ModuleDefinition` objects. [mergekit/architecture/base.py:14-18]()
*   **WeightInfo**: Metadata about a specific tensor, including its name, whether it is an embedding, and its tied/alias names. [mergekit/architecture/base.py:17-17]()
*   **JSON Architecture**: Static definitions stored in `mergekit/_data/architectures/` used to support model families like Llama, Mistral, and Qwen. [mergekit/architecture/json_definitions.py:19-19]()
*   **Architecture Crime**: A user-enabled state (`--allow-crimes`) that permits merging models with mismatched architectures. [mergekit/options.py:19-19]()

### Natural Language to Code Entity Space: Architecture
The following diagram illustrates how MergeKit translates a high-level model request into specific code objects.

```mermaid
graph TD
    subgraph "Natural Language / Config Space"
        UserConfig["'mistral' model_type in YAML"]
    end

    subgraph "Code Entity Space"
        arch_info_for_config["arch_info_for_config()"]
        NAME_TO_ARCH["NAME_TO_ARCH (registry)"]
        ModelArchitecture["ModelArchitecture (Class)"]
        ModuleArchitecture["ModuleArchitecture (Class)"]
        WeightInfo["WeightInfo (Class)"]
    end

    UserConfig --> arch_info_for_config
    arch_info_for_config --> NAME_TO_ARCH
    NAME_TO_ARCH --> ModelArchitecture
    ModelArchitecture --> ModuleArchitecture
    ModuleArchitecture --> WeightInfo
```
**Sources:** [mergekit/architecture/__init__.py:36-84](), [mergekit/architecture/base.py:11-18](), [mergekit/options.py:19-19]()

---

## IO & Execution System

Terms related to how MergeKit handles large tensors without exceeding system memory.

*   **Lazy Loading**: A technique where tensors are only read from disk when required for a specific task and flushed immediately after use. [README.md:51-51]()
*   **TensorWriter**: The class responsible for sharding and saving the final merged model to disk, supporting both `bin` and `safetensors` formats. [mergekit/io/tensor_writer.py:17-17]()
*   **Task Graph**: A Directed Acyclic Graph (DAG) where nodes are `Task` objects representing discrete operations (Load, Merge, Save). [mergekit/graph.py:14-14]()
*   **Shard**: A single file containing a subset of the model's weights. Controlled by `out_shard_size`. [mergekit/io/tensor_writer.py:20-20]()

### Natural Language to Code Entity Space: IO Flow
This diagram maps the process of weight manipulation to the specific classes handling the data.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Load["'Load Weight'"]
        Compute["'Merge Tensors'"]
        Save["'Save to Disk'"]
    end

    subgraph "Code Entity Space"
        LazyTensorLoader["LazyTensorLoader.get_tensor()"]
        GTATask["GTATask.execute()"]
        TensorWriter["TensorWriter.save_tensor()"]
        FinalizeModel["FinalizeModel (Task)"]
    end

    Load --> LazyTensorLoader
    LazyTensorLoader --> GTATask
    GTATask --> TensorWriter
    TensorWriter --> FinalizeModel
```
**Sources:** [mergekit/io/tensor_writer.py:17-133](), [mergekit/merge_methods/generalized_task_arithmetic.py:102-119](), [mergekit/common.py:188-191]()

---

## Tokenizer & Token Surgeon

Terminology for vocabulary manipulation and transplantation.

*   **Tokenizer Transplantation**: Replacing the tokenizer of a model with a donor's, often requiring embedding approximation. [README.md:29-29]()
*   **NormalizedToken**: A standardized representation of a token used to compare vocabularies across different tokenizer implementations. [mergekit/scripts/tokensurgeon.py:28-28]()
*   **Approximation Method**: Algorithms (e.g., `omp`, `landmark_pca`) used to estimate new embedding vectors for tokens not present in the original model. [mergekit/scripts/tokensurgeon.py:70-81]()
*   **Tied Weights**: Tensors where the input embedding and output (LM Head) weights are shared/aliased. [mergekit/scripts/tokensurgeon.py:132-137]()

**Sources:** [mergekit/scripts/tokensurgeon.py:27-81](), [mergekit/scripts/tokensurgeon.py:132-137]()

---

## Evolutionary Optimization

Vocabulary used in the `mergekit-evolve` workflow.

*   **Genome**: A set of merge parameters (weights, densities, etc.) being optimized.
*   **CMA-ES**: Covariance Matrix Adaptation Evolution Strategy; the primary algorithm used for finding optimal merge configurations. [pyproject.toml:35-35]()
*   **ActorPool**: A system for distributed evaluation of model performance across multiple processes or Ray nodes.
*   **Token Basis**: A reduced-rank representation of the embedding space used during evolutionary token surgery. [mergekit/scripts/tokensurgeon.py:38-38]()

**Sources:** [pyproject.toml:35-35](), [mergekit/scripts/tokensurgeon.py:38-38]()