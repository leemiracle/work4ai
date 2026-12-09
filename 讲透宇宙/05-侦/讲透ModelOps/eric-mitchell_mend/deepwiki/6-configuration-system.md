<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/mend · page 6 Configuration System · fetched 2026-11-28 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)

</details>



This document explains MEND's Hydra-based configuration system, which manages the complex interactions between algorithms, models, experiments, and data parameters. The configuration system enables flexible composition of different components while maintaining type safety and validation.

For specific algorithm parameters, see [Algorithm Configuration](#6.1). For model-specific settings, see [Model Configuration](#6.2). For data management configuration, see [Data Management](#7).

## Overview

MEND uses Facebook's Hydra framework to manage a hierarchical configuration system that supports:

- **Compositional configuration**: Combine different algorithms, models, and experiments
- **Command-line overrides**: Modify any parameter from the command line
- **Type safety**: Validate configuration parameters at runtime
- **Reproducibility**: Complete configuration tracking for experiments

### Configuration Architecture

The configuration system follows a hierarchical structure where specialized configurations are composed with a base configuration to create the final runtime configuration.

```mermaid
graph TB
    A["config.yaml<br/>Root Configuration"] --> B["Hydra Composition Engine"]
    
    C["config/alg/<br/>Algorithm Configs"] --> B
    D["config/model/<br/>Model Configs"] --> B  
    E["config/experiment/<br/>Experiment Configs"] --> B
    
    F["Command Line Overrides"] --> B
    
    B --> G["Final Runtime Configuration"]
    
    G --> H["Training Parameters"]
    G --> I["Model Parameters"]
    G --> J["Data Parameters"]
    G --> K["Algorithm Parameters"]
    
    subgraph "Algorithm Options"
        C1["mend.yaml"]
        C2["efk.yaml"]
        C3["enn.yaml"]
        C4["ft.yaml"]
    end
    
    subgraph "Model Options"
        D1["distilgpt2.yaml"]
        D2["gpt2.yaml"]
        D3["bert-base.yaml"]
        D4["bart-base.yaml"]
    end
    
    subgraph "Experiment Options"
        E1["gen.yaml"]
        E2["fc.yaml"]
        E3["qa.yaml"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    
    E --> E1
    E --> E2
    E --> E3
```

Sources: [README.md:26-43](), [config/config.yaml:1-61]()

## Base Configuration Structure

The root configuration file defines default values and core parameters that apply across all experiments.

### Core Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `alg` | `enn` | Algorithm selection (mend, efk, enn, ft) |
| `lr` | `1e-5` | Base learning rate |
| `edit_lr` | `1e-2` | Edit-specific learning rate |
| `batch_size` | `2` | Training batch size |
| `val_batch_size` | `5` | Validation batch size |
| `max_iters` | `1000000` | Maximum training iterations |
| `device` | `cuda` | Compute device |

### Training Configuration

```mermaid
graph LR
    A["Training Config"] --> B["Learning Parameters"]
    A --> C["Batch Processing"]
    A --> D["Validation"]
    A --> E["Checkpointing"]
    
    B --> B1["lr: 1e-5"]
    B --> B2["edit_lr: 1e-2"]
    B --> B3["lr_lr: 1e-3"]
    B --> B4["opt: Adam"]
    
    C --> C1["batch_size: 2"]
    C --> C2["accumulate_bs: 10"]
    C --> C3["edit_bs: 1"]
    
    D --> D1["val_interval: 5000"]
    D --> D2["val_steps: 500"]
    D --> D3["early_stop_patience: 20000"]
    
    E --> E1["model_save_pt: 5000"]
    E --> E2["save: False"]
```

Sources: [config/config.yaml:2-3](), [config/config.yaml:12-15](), [config/config.yaml:19-30]()

## Configuration Composition

MEND uses Hydra's composition system to combine configurations at runtime. The composition follows this pattern:

```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 data.wiki_webtext=False
```

### Composition Process

```mermaid
graph TB
    A["Command Line"] --> B["Parse Arguments"]
    B --> C["Load Base Config"]
    C --> D["Compose Algorithm Config"]
    D --> E["Compose Model Config"]
    E --> F["Compose Experiment Config"]
    F --> G["Apply Overrides"]
    G --> H["Validate Configuration"]
    H --> I["Runtime Configuration"]
    
    subgraph "Configuration Sources"
        J["config.yaml"]
        K["config/alg/{algorithm}.yaml"]
        L["config/model/{model}.yaml"]
        M["config/experiment/{experiment}.yaml"]
        N["CLI Overrides"]
    end
    
    C --> J
    D --> K
    E --> L
    F --> M
    G --> N
```

Sources: [README.md:28]()

## Data Configuration

The data configuration section controls dataset selection and preprocessing parameters.

### Data Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `data.path` | `string` | Path to dataset files |
| `data.rephrase` | `boolean` | Use rephrased versions of examples |
| `data.zsre_nq` | `boolean` | Include zsRE and Natural Questions data |
| `data.wiki_webtext` | `boolean` | Include WikiText and OpenWebText data |
| `data.n_edits` | `integer` | Number of edits per batch |
| `data.nq_path` | `string` | Path to Natural Questions dataset |

### Locality Data Configuration

Different models require different locality data configurations to prevent training data leakage during evaluation:

```mermaid
graph TB
    A["Model Type"] --> B["Data Configuration Override"]
    
    C["distilgpt2"] --> D["data.wiki_webtext=False"]
    E["bart-base"] --> F["data.zsre_nq=False"]
    G["Other Models"] --> H["Default Configuration"]
    
    D --> I["Prevents WikiText/OpenWebText<br/>in Locality Evaluation"]
    F --> J["Prevents zsRE/NQ<br/>in Locality Evaluation"]
    H --> K["Uses All Available<br/>Locality Data"]
```

Sources: [README.md:38-43](), [config/config.yaml:43-49]()

## Multi-Edit Configuration

For experiments involving multiple edits, the configuration system supports batch-level edit specification.

### Multi-Edit Parameters

The multi-edit system uses a specific batching convention:

```yaml
data:
  n_edits: 5
batch_size: 6
val_batch_size: 6
```

This configuration creates batches of size 6, where 5 examples are used for edits and 1 example is used for drawdown computation.

```mermaid
graph LR
    A["Batch Size: 6"] --> B["Edit Examples: 5"]
    A --> C["Drawdown Examples: 1"]
    
    B --> D["Apply Model Edits"]
    C --> E["Compute Locality Loss"]
    
    D --> F["Edit Performance"]
    E --> G["Locality Performance"]
    
    F --> H["Combined Loss"]
    G --> H
```

Sources: [README.md:45-52](), [config/config.yaml:49]()

## Command-Line Overrides

Hydra supports flexible parameter overrides from the command line using dot notation.

### Override Syntax

| Syntax | Description | Example |
|--------|-------------|---------|
| `+group=value` | Add configuration group | `+alg=mend` |
| `param=value` | Override parameter | `lr=1e-4` |
| `group.param=value` | Override nested parameter | `data.n_edits=5` |
| `++param=value` | Force add new parameter | `++debug_mode=true` |

### Common Override Patterns

```bash
# Algorithm and experiment selection
python -m run +alg=mend +experiment=gen +model=distilgpt2

# Learning rate adjustments
python -m run lr=1e-4 edit_lr=5e-3

# Multi-edit configuration
python -m run data.n_edits=5 batch_size=6 val_batch_size=6

# Data configuration overrides
python -m run data.wiki_webtext=False data.zsre_nq=True

# Training configuration
python -m run max_iters=50000 val_interval=1000 early_stop_patience=10000
```

Sources: [README.md:28](), [README.md:48]()

## Output and Logging Configuration

The configuration system includes settings for experiment tracking and output management.

### Hydra Output Configuration

```yaml
hydra:
  run:
    dir: ./outputs/${now:%Y-%m-%d_%H-%M-%S_%f${uuid:}}
  sweep:
    dir: ./outputs/${now:%Y-%m-%d_%H-%M-%S_%f}
    subdir: ${hydra.job.num}
```

This creates timestamped output directories with unique identifiers for each experiment run.

### Evaluation Configuration

```yaml
eval:
  verbose: True
  log_interval: 100
  final_eval: True
```

Controls evaluation behavior including logging frequency and final evaluation execution.

Sources: [config/config.yaml:51-61]()

---

