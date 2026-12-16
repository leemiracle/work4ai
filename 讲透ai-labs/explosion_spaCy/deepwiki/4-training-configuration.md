<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spaCy · page 4 Training & Configuration · fetched 2026-11-19 -->

# Training & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [licenses/3rd_party_licenses.txt](licenses/3rd_party_licenses.txt)
- [spacy/cli/debug_config.py](spacy/cli/debug_config.py)
- [spacy/cli/init_config.py](spacy/cli/init_config.py)
- [spacy/cli/init_pipeline.py](spacy/cli/init_pipeline.py)
- [spacy/cli/templates/quickstart_training.jinja](spacy/cli/templates/quickstart_training.jinja)
- [spacy/default_config.cfg](spacy/default_config.cfg)
- [spacy/matcher/dependencymatcher.pyi](spacy/matcher/dependencymatcher.pyi)
- [spacy/matcher/polyleven.c](spacy/matcher/polyleven.c)
- [spacy/pipeline/_edit_tree_internals/schemas.py](spacy/pipeline/_edit_tree_internals/schemas.py)
- [spacy/schemas.py](spacy/schemas.py)
- [spacy/tests/doc/test_array.py](spacy/tests/doc/test_array.py)
- [spacy/tests/doc/test_token_api.py](spacy/tests/doc/test_token_api.py)
- [spacy/tests/pipeline/test_initialize.py](spacy/tests/pipeline/test_initialize.py)
- [spacy/tests/pipeline/test_pipe_factories.py](spacy/tests/pipeline/test_pipe_factories.py)
- [spacy/tests/pipeline/test_tok2vec.py](spacy/tests/pipeline/test_tok2vec.py)
- [spacy/tests/serialize/test_serialize_config.py](spacy/tests/serialize/test_serialize_config.py)
- [spacy/tests/test_misc.py](spacy/tests/test_misc.py)
- [spacy/tests/training/test_augmenters.py](spacy/tests/training/test_augmenters.py)
- [spacy/tests/training/test_new_example.py](spacy/tests/training/test_new_example.py)
- [spacy/tests/training/test_training.py](spacy/tests/training/test_training.py)
- [spacy/tests/util.py](spacy/tests/util.py)
- [spacy/tokens/doc.pyi](spacy/tokens/doc.pyi)
- [spacy/training/alignment.py](spacy/training/alignment.py)
- [spacy/training/alignment_array.pxd](spacy/training/alignment_array.pxd)
- [spacy/training/alignment_array.pyx](spacy/training/alignment_array.pyx)
- [spacy/training/augment.py](spacy/training/augment.py)
- [spacy/training/corpus.py](spacy/training/corpus.py)
- [spacy/training/example.pyi](spacy/training/example.pyi)
- [spacy/training/example.pyx](spacy/training/example.pyx)
- [spacy/training/initialize.py](spacy/training/initialize.py)
- [spacy/training/iob_utils.py](spacy/training/iob_utils.py)
- [spacy/training/loggers.py](spacy/training/loggers.py)
- [spacy/training/loop.py](spacy/training/loop.py)

</details>



## Purpose and Scope

This document covers spaCy's training and configuration systems, including configuration file generation, the training workflow, evaluation, and debugging tools. It explains how to prepare pipelines for training, execute training runs, and evaluate model performance.

For information about individual pipeline components (tagger, parser, NER, etc.), see [Pipeline Components](#3). For the build and packaging systems used after training, see [Build & Distribution](#5). For runtime pipeline execution and management, see [Language Pipeline](#2.1).

## Configuration System Overview

spaCy uses a declarative configuration system based on `.cfg` files (parsed as Thinc `Config` objects) that define all training parameters, pipeline architecture, and hyperparameters. The configuration system integrates with a registry mechanism that allows referencing registered functions and architectures.

### Configuration File Structure

A training configuration consists of several top-level sections:

| Section | Purpose |
|---------|---------|
| `[paths]` | File paths for training/dev data, vectors, and pretrained weights |
| `[system]` | System settings like random seed and GPU allocator |
| `[nlp]` | Language, pipeline components, and tokenizer configuration |
| `[components]` | Component-specific settings and model architectures |
| `[training]` | Training hyperparameters, optimizer, batcher, and callbacks |
| `[initialize]` | Initialization settings for vocab, vectors, and components |
| `[corpora]` | Data readers for training and development corpora |
| `[pretraining]` | Optional pretraining configuration |

**Diagram: Configuration Structure and Relationships**

```mermaid
graph TB
    subgraph "Configuration Sections"
        Paths["[paths]<br/>train, dev, vectors"]
        System["[system]<br/>seed, gpu_allocator"]
        NLP["[nlp]<br/>lang, pipeline"]
        Components["[components]<br/>Component configs"]
        Training["[training]<br/>Hyperparameters"]
        Initialize["[initialize]<br/>Initialization"]
        Corpora["[corpora]<br/>Data readers"]
    end
    
    subgraph "File System"
        ConfigFile["config.cfg"]
        DefaultConfig["default_config.cfg"]
        Template["quickstart_training.jinja"]
    end
    
    subgraph "Schema Validation"
        ConfigSchema["ConfigSchema"]
        ConfigSchemaTraining["ConfigSchemaTraining"]
        ConfigSchemaPretrain["ConfigSchemaPretrain"]
    end
    
    Template -->|"renders"| ConfigFile
    DefaultConfig -->|"base settings"| ConfigFile
    ConfigFile -->|"interpolates"| Paths
    ConfigFile --> System
    ConfigFile --> NLP
    ConfigFile --> Components
    ConfigFile --> Training
    ConfigFile --> Initialize
    ConfigFile --> Corpora
    
    Training -.->|validates against| ConfigSchemaTraining
    ConfigFile -.->|validates against| ConfigSchema
    
    Paths -->|"${paths.train}"| Corpora
    System -->|"${system.seed}"| Training
    Components -->|interpolation| Training
```

Sources: [spacy/cli/templates/quickstart_training.jinja:7-14](), [spacy/default_config.cfg:1-140](), [spacy/schemas.py:378-474](), [spacy/training/initialize.py:53-53]()

### Configuration Generation Workflow

**Diagram: Configuration Generation and Initialization Flow**

```mermaid
graph LR
    subgraph "Generation Phase"
        User["User Requirements<br/>lang, components,<br/>optimize, hardware"]
        Quickstart["quickstart_training.jinja"]
        BaseConfig["base.cfg"]
    end
    
    subgraph "Fill Phase"
        FillCmd["spacy init fill-config"]
        LoadModel["load_model_from_config()<br/>auto_fill=True"]
        Registry["util.registry"]
        CompleteConfig["config.cfg"]
    end
    
    subgraph "Initialization"
        InitNLP["init_nlp()"]
        FixSeed["fix_random_seed()"]
        InitComp["nlp.initialize()"]
    end
    
    User --> Quickstart
    Quickstart -->|renders| BaseConfig
    
    BaseConfig --> FillCmd
    FillCmd --> LoadModel
    LoadModel --> Registry
    Registry -->|"resolves @architectures,<br/>@factories, etc."| CompleteConfig
    
    CompleteConfig --> InitNLP
    InitNLP --> FixSeed
    InitNLP --> InitComp
```

Sources: [spacy/cli/templates/quickstart_training.jinja:1-36](), [spacy/training/initialize.py:35-53](), [spacy/cli/init_config.py:159-201](), [spacy/cli/init_pipeline.py:141-141]()

The `quickstart_training.jinja` template generates a starter configuration by rendering parameters like `lang`, `components`, and `optimize`. The template system automatically selects appropriate architectures:
- **efficiency**: Uses CPU-optimized architectures like `spacy.HashEmbedCNN.v1` [spacy/cli/templates/quickstart_training.jinja:10-14]().
- **accuracy**: Prefers transformer-based architectures (e.g., `spacy-transformers.TransformerModel.v3`) when GPU hardware is available [spacy/cli/templates/quickstart_training.jinja:42-49]().

The `init_nlp` function resolves the configuration using `registry.resolve` and validates it against `ConfigSchemaTraining` before initializing the pipeline [spacy/training/initialize.py:53-53]().

### Registry System Integration

The configuration system integrates with spaCy's registry through special `@` keys that reference registered functions. These are used extensively in components and training logic:

| Registry | Purpose | Example |
|----------|---------|---------|
| `@architectures` | Neural network architectures | `spacy.Tagger.v2`, `spacy.TransitionBasedParser.v2` |
| `@readers` | Data corpus readers | `spacy.Corpus.v1`, `spacy.JsonlCorpus.v1` |
| `@batchers` | Batching strategies | `spacy.batch_by_words.v1` |
| `@optimizers` | Optimization algorithms | `Adam.v1` |
| `@loggers` | Training loggers | `spacy.ConsoleLogger.v1` |

Sources: [spacy/cli/templates/quickstart_training.jinja:61-61](), [spacy/training/corpus.py:22-22](), [spacy/default_config.cfg:103-114](), [spacy/training/initialize.py:25-25]()

## Training Workflow

### Training Command Execution

**Diagram: Training Command Flow (CLI → loop.train → loop.train_while_improving)**

```mermaid
graph TD
    CLI["spacy train config.cfg"]
    InitNLP["init_nlp(config)"]
    TrainLoop["loop.train()"]
    
    subgraph "Training Iteration"
        BatchGen["create_train_batches()"]
        UpdateLoop["train_while_improving()"]
        Update["nlp.update()"]
        Eval["create_evaluation_callback()"]
    end
    
    subgraph "Persistence"
        SaveBest["save_checkpoint(is_best=True)"]
        ToDisk["nlp.to_disk()"]
    end
    
    CLI --> InitNLP
    InitNLP --> TrainLoop
    TrainLoop --> BatchGen
    BatchGen --> UpdateLoop
    UpdateLoop --> Update
    UpdateLoop --> Eval
    Eval -->|if improvement| SaveBest
    SaveBest --> ToDisk
```

Sources: [spacy/cli/init_pipeline.py:105-143](), [spacy/training/initialize.py:35-110](), [spacy/training/loop.py:35-181]()

The training process follows these steps:

1. **Initialization** (`init_nlp`): Loads the config, sets random seeds via `fix_random_seed`, and sets the GPU allocator if required [spacy/training/initialize.py:35-46]().
2. **Data Preparation**: Resolves the `train_corpus` and `dev_corpus` readers from the config [spacy/training/initialize.py:67-67]().
3. **Training Loop** (`train`): Orchestrates the optimization steps using `train_while_improving`. It manages "frozen" components that should not be updated and "annotating" components that provide features during training [spacy/training/initialize.py:70-72]().
4. **Checkpointing**: The training loop manages saving the best performing model to `model-best` and the final state to `model-last`.

### Config Overrides

Config values can be overridden via command-line arguments using dot notation. The `spacy train` command (and related `init` commands) allow passing these overrides which are handled during config loading [spacy/cli/init_pipeline.py:135-139]().

### Training Loop Structure

The core training loop iterates over batches generated by the `batcher` (e.g., `minibatch_by_words`) [spacy/tests/test_misc.py:29-29](). Key elements include:

| Component | Purpose | Config Key |
|-----------|---------|------------|
| `optimizer` | Updates model weights (e.g., Adam) | `[training.optimizer]` |
| `patience` | Steps to continue without improvement | `[training.patience]` |
| `max_epochs` | Number of passes over data (0 = unlimited) | `[training.max_epochs]` |
| `eval_frequency` | Steps between evaluations | `[training.eval_frequency]` |

Sources: [spacy/default_config.cfg:76-83](), [spacy/training/initialize.py:68-70]()

## CLI Commands

### Core Training Commands

spaCy provides a suite of CLI commands for the training lifecycle:

- **`spacy train`**: The primary command to train a pipeline from a config file.
- **`spacy init config`**: Generates a starter config file based on requirements [spacy/cli/init_config.py:50-91]().
- **`spacy init fill-config`**: Fills a partial config with default values from the registry [spacy/cli/init_config.py:119-156]().
- **`spacy init nlp`**: Initializes a pipeline from a config and saves it to disk [spacy/cli/init_pipeline.py:110-143]().

### Data Management

Data must be converted to spaCy's binary `.spacy` format using the `DocBin` class for efficient training [spacy/training/corpus.py:10-19]().
- **`Corpus`**: The standard reader for `.spacy` files [spacy/training/corpus.py:109-147]().
- **`Example`**: The core data structure for training, pairing a `predicted` Doc with a `reference` Doc [spacy/training/example.pyx:78-86]().

## Evaluation and Metrics

### Scoring System

Evaluation is performed using callbacks defined in `[training.logger]`. The standard `ConsoleLogger` prints progress to stdout [spacy/default_config.cfg:99-100]().
Metrics are calculated by comparing the `predicted` and `reference` documents within an `Example` [spacy/training/example.pyx:166-188]().

### Score Weights

The `[training.score_weights]` config determines how individual component scores are aggregated to find the "best" model checkpoint [spacy/default_config.cfg:85-85]().

## Serialization and Model Loading

### Model Serialization

Trained pipelines are saved to disk using `nlp.to_disk(output_path)`. This includes:
- `config.cfg`: The full configuration including resolved defaults.
- `meta.json`: Model metadata.
- Component-specific binary data (e.g., weights).

Sources: [spacy/cli/init_pipeline.py:142-142](), [spacy/tests/pipeline/test_pipe_factories.py:40-41]()

### Model Loading

Models are loaded via `spacy.load()` or `util.load_model_from_config()`. Overrides can be provided during loading to change settings like `batch_size` or custom attributes without retraining [spacy/tests/pipeline/test_pipe_factories.py:42-44](), [spacy/tests/serialize/test_serialize_config.py:209-211]().

For details on specific commands, see [Command Line Interface](#4.1).
For configuration details, see [Configuration System](#4.2).
For the complete training loop, see [Training Workflow](#4.3).
For saving and loading models, see [Serialization & Model Loading](#4.4).

---

