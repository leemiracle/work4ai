<!-- source: DeepWiki mcp.deepwiki.com · repo arcee-ai/mergekit · page 4 Command-Line Tools · fetched 2026-11-28 -->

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

