<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rlds · page 4 Creating Datasets · fetched 2026-11-24 -->

# Creating Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/examples.md](docs/examples.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [docs/tfds-add.md](docs/tfds-add.md)

</details>



## Purpose and Scope

This page provides an overview of the different methods for creating RLDS-compliant datasets. It covers the fundamental dataset format requirements, the three primary dataset creation approaches, and guidance on choosing the appropriate method for your use case.

For detailed instructions on each creation method, see:
- [Using EnvLogger](#4.1) - for recording synthetic datasets from agent-environment interactions
- [Using RLDS Creator](#4.2) - for collecting human demonstration datasets
- [Converting Existing Datasets](#4.3) - for transforming existing RL datasets to RLDS format

For information about loading and using datasets after creation, see [TFDS Integration](#6).

## RLDS Dataset Format Requirements

RLDS datasets follow a hierarchical structure where each dataset contains Episodes, and each Episode contains Steps. Understanding this format is essential before creating datasets.

### Episode Structure

Episodes are dictionaries containing:
- `steps`: A `tf.data.Dataset` of Step dictionaries
- **Optional metadata fields** (user-defined, but standardized names are recommended):
  - `episode_id`: Unique identifier across all episodes and datasets
  - `agent_id`: Identifier of the agent(s) that generated the episode
  - `environment_config`: Configuration parameters used during episode generation
  - `experiment_id`: Identifier linking episodes to specific experiments
  - `invalid`: Boolean flag indicating incomplete/corrupted episodes

### Step Structure

Steps are dictionaries with:

**Mandatory fields:**
- `is_first`: Boolean indicating the initial state (first observation)
- `is_last`: Boolean indicating the final step

**Optional fields:**
- `observation`: Current environment observation
- `action`: Action taken at this step
- `reward`: Reward received after applying the action
- `discount`: Discount factor for this step
- `is_terminal`: Boolean indicating terminal state
- Custom fields for additional metadata

**Important semantics:**
- When `is_terminal = True`, the observation is a final state where `action`, `reward`, and `discount` are meaningless
- When `is_last = True` but `is_terminal = False`, the episode was truncated (not completed naturally)
- All steps within a dataset must have the same fields (consistent schema)

Sources: [README.md:59-116](), [rlds/rlds_types.py]()

### Data Alignment Convention

```mermaid
graph LR
    subgraph "Environment Interaction Timeline"
        o0["o₀<br/>(initial obs)"]
        a0["a₀"]
        r0["r₀"]
        o1["o₁"]
        a1["a₁"]
        r1["r₁"]
        o2["o₂"]
    end
    
    subgraph "RLDS Step 0"
        step0_obs["observation: o₀"]
        step0_act["action: a₀"]
        step0_rew["reward: r₀"]
        step0_first["is_first: True"]
    end
    
    subgraph "RLDS Step 1"
        step1_obs["observation: o₁"]
        step1_act["action: a₁"]
        step1_rew["reward: r₁"]
        step1_first["is_first: False"]
    end
    
    subgraph "RLDS Step 2"
        step2_obs["observation: o₂"]
        step2_act["action: a₂"]
        step2_rew["reward: r₂"]
        step2_first["is_first: False"]
    end
    
    o0 --> step0_obs
    a0 --> step0_act
    r0 --> step0_rew
    
    o1 --> step1_obs
    a1 --> step1_act
    r1 --> step1_rew
    
    o2 --> step2_obs
```

**RLDS Alignment**: Each step contains `(observation, action, reward)` where the action and reward are aligned with the observation. This differs from the `dm_env` convention where actions and rewards are offset.

**Conversion**: EnvLogger automatically converts from `dm_env` convention `(o₀, _, _, _) → (o₁, a₀, r₀, d₀)` to RLDS convention `(o₀, a₀, r₀, d₀) → (o₁, a₁, r₁, d₁)` during recording.

Sources: [README.md:147-165]()

## Dataset Creation Methods Overview

RLDS supports three primary methods for creating datasets, each suited to different use cases:

| Method | Use Case | Output Format | Key Component |
|--------|----------|---------------|---------------|
| **EnvLogger** | Synthetic data from agent-environment interactions | TFDS-compatible shards | `envlogger.EnvLogger` wrapper |
| **RLDS Creator** | Human demonstrations and interactions | RLDS Episodes | RLDS Creator application |
| **Manual Conversion** | Existing datasets (D4RL, RLU, etc.) | TFDS catalog entries | `EpisodeWriter` + custom logic |

Sources: [README.md:10-16](), [README.md:118-171]()

### Method 1: EnvLogger (Synthetic Datasets)

EnvLogger wraps a `dm_env.Environment` to automatically record agent-environment interactions in RLDS format.

```mermaid
graph TB
    Agent["Agent<br/>(Policy)"]
    EnvWrapper["envlogger.EnvLogger<br/>(Wrapper)"]
    RealEnv["dm_env.Environment<br/>(Actual Environment)"]
    TFDSBackend["TFDS Backend<br/>(tfds_backend_writer.py)"]
    Shards["TFDS Shards<br/>(episode_*.tfrecord)"]
    
    Agent -->|"step(action)"| EnvWrapper
    EnvWrapper -->|"step(action)"| RealEnv
    RealEnv -->|"TimeStep"| EnvWrapper
    EnvWrapper -->|"TimeStep"| Agent
    
    EnvWrapper -->|"record interaction"| TFDSBackend
    TFDSBackend -->|"write"| Shards
    
    EnvWrapper -.->|"per-step callback"| StepMeta["Step Metadata"]
    EnvWrapper -.->|"per-episode callback"| EpMeta["Episode Metadata"]
    
    StepMeta -.-> TFDSBackend
    EpMeta -.-> TFDSBackend
```

**Key characteristics:**
- Minimal code changes (wraps existing environment)
- Automatic format conversion from `dm_env` to RLDS conventions
- Optional callbacks for adding custom metadata
- Direct writing to TFDS format when using TFDS backend

**Basic usage pattern:**
```python
env = envlogger.EnvLogger(
    environment,
    data_directory='/tmp/mydataset',
    # Optional: TFDS backend for direct TFDS writing
)
```

For detailed setup and configuration, see [Using EnvLogger](#4.1).

Sources: [README.md:125-145]()

### Method 2: RLDS Creator (Human Datasets)

RLDS Creator is a separate application designed for collecting data from human interactions with environments. It provides a UI for human operators to control environments while automatically recording the interactions in RLDS format.

**Key characteristics:**
- Interactive UI for human control
- Designed for demonstration collection and teleoperation
- Outputs RLDS-formatted episodes
- Suitable for imitation learning and behavior cloning datasets

**When to use:**
- Collecting expert demonstrations
- Human-in-the-loop data generation
- Teleoperation scenarios
- Datasets where human judgment is required

For detailed information, see [Using RLDS Creator](#4.2) and the [RLDS Creator repository](http://github.com/google-research/rlds-creator).

Sources: [README.md:13-14](), [README.md:167-170]()

### Method 3: Manual Conversion (Existing Datasets)

For datasets that already exist in other formats, manual conversion involves writing code to transform the data into RLDS format and optionally adding it to the TFDS catalog.

```mermaid
graph TB
    subgraph "Source Data"
        D4RL["D4RL Dataset<br/>(HDF5 files)"]
        RLU["RLU Dataset<br/>(Custom format)"]
        Custom["Other RL Dataset<br/>(Various formats)"]
    end
    
    subgraph "Conversion Pipeline"
        Loader["Custom Data Loader<br/>(Read source format)"]
        Converter["Format Converter<br/>(Transform to RLDS)"]
        Validator["rlds_types Validation<br/>(Ensure compliance)"]
    end
    
    subgraph "RLDS Writing"
        ConfigGen["config_generator<br/>extract_feature_from_data()"]
        EpWriter["episode_writer.EpisodeWriter<br/>add_episode()"]
        Shards["TFDS Shards"]
    end
    
    subgraph "TFDS Catalog"
        Builder["TFDS Builder<br/>(DatasetBuilder class)"]
        Catalog["TFDS Catalog<br/>(Public datasets)"]
    end
    
    D4RL --> Loader
    RLU --> Loader
    Custom --> Loader
    
    Loader --> Converter
    Converter --> Validator
    
    Validator --> ConfigGen
    ConfigGen -->|"DatasetConfig"| EpWriter
    Converter -->|"Episode dicts"| EpWriter
    EpWriter --> Shards
    
    Shards -.->|"optional"| Builder
    Builder -.->|"publish"| Catalog
```

**Key components:**
- **`rlds.tfds.config_generator`**: Automatically generates TFDS configuration from RLDS data specs
- **`rlds.tfds.episode_writer.EpisodeWriter`**: Writes RLDS episodes to TFDS format
- **`rlds_types`**: Validates dataset structure and field types

**Conversion approaches:**

1. **Convert and use locally**: Transform data to TFDS format for local use
2. **Convert and add to TFDS catalog**: Create a TFDS builder for public sharing
3. **Direct rewrite**: Use EpisodeWriter to rewrite data in lossless RLDS format

For step-by-step conversion instructions, see [Converting Existing Datasets](#4.3).

Sources: [README.md:219-224](), [docs/tfds-add.md:1-71]()

## Dataset Creation Workflow

The following diagram shows how the three creation methods fit into the overall RLDS ecosystem:

```mermaid
graph TB
    subgraph "1. Data Source Selection"
        Synthetic["Synthetic Data<br/>(Agent interactions)"]
        Human["Human Data<br/>(Demonstrations)"]
        Existing["Existing Datasets<br/>(D4RL, RLU, etc.)"]
    end
    
    subgraph "2. Creation Method"
        EnvLogger["envlogger.EnvLogger<br/>+ TFDS Backend"]
        Creator["RLDS Creator<br/>Application"]
        Manual["Custom Conversion<br/>+ EpisodeWriter"]
    end
    
    subgraph "3. Format Validation"
        Types["rlds_types.py<br/>Episode & Step validation"]
        ConfigGen["config_generator.py<br/>TFDS config generation"]
    end
    
    subgraph "4. Storage"
        LocalTFDS["Local TFDS<br/>episode_*.tfrecord"]
        CatalogTFDS["TFDS Catalog<br/>(Published)"]
    end
    
    subgraph "5. Consumption"
        Load["tfds.load()<br/>tfds.builder_from_directory()"]
        Transform["rlds.transformations"]
        Training["ML Training"]
    end
    
    Synthetic --> EnvLogger
    Human --> Creator
    Existing --> Manual
    
    EnvLogger -->|"auto-validate"| Types
    Creator -->|"generates"| Types
    Manual -->|"must validate"| Types
    
    Types --> ConfigGen
    ConfigGen -->|"creates config"| LocalTFDS
    
    EnvLogger -.->|"direct write"| LocalTFDS
    
    LocalTFDS -->|"optional publish"| CatalogTFDS
    
    LocalTFDS --> Load
    CatalogTFDS --> Load
    Load --> Transform
    Transform --> Training
```

**Workflow steps:**

1. **Choose data source** based on your use case
2. **Select appropriate creation method** (EnvLogger, RLDS Creator, or manual)
3. **Validate format** using `rlds_types` and generate TFDS configuration
4. **Store data** in TFDS format (locally or in catalog)
5. **Load and consume** using TFDS and RLDS transformations

Sources: [README.md:10-16](), [README.md:118-224]()

## Code Components for Dataset Creation

### Core Types and Validation

The `rlds_types` module defines the canonical RLDS data structures and provides validation:

| Component | Location | Purpose |
|-----------|----------|---------|
| `build_episode()` | [rlds/rlds_types.py]() | Construct Episode dictionaries |
| `build_step()` | [rlds/rlds_types.py]() | Construct Step dictionaries |
| `OBSERVATION`, `ACTION`, `REWARD` | [rlds/rlds_types.py]() | Standard field name constants |
| `STEPS` | [rlds/rlds_types.py]() | Key for accessing steps within episodes |
| `EPISODE_ID`, `AGENT_ID` | [rlds/metadata/metadata_types.py]() | Standard metadata constants |

### TFDS Integration Components

When writing datasets to TFDS format:

```mermaid
graph LR
    subgraph "Input"
        Episodes["RLDS Episodes<br/>(Python dicts)"]
        DataSpec["Data Specification<br/>(shapes & types)"]
    end
    
    subgraph "Configuration Generation"
        ExtractFeature["extract_feature_from_data()<br/>(config_generator.py)"]
        GenConfig["generate_config_from_spec()<br/>(config_generator.py)"]
        DatasetConfig["DatasetConfig<br/>(TFDS configuration)"]
    end
    
    subgraph "Episode Writing"
        Writer["EpisodeWriter<br/>(episode_writer.py)"]
        AddEp["add_episode()<br/>(single episode)"]
        AddSplit["add_episode_to_split()<br/>(with split name)"]
        SeqWriter["SequentialWriter<br/>(TFDS low-level)"]
    end
    
    subgraph "Output"
        Shards["TFDS Shards<br/>(TFRecord files)"]
    end
    
    Episodes --> ExtractFeature
    DataSpec --> GenConfig
    ExtractFeature --> DatasetConfig
    GenConfig --> DatasetConfig
    
    DatasetConfig --> Writer
    Episodes --> AddEp
    Episodes --> AddSplit
    
    AddEp --> SeqWriter
    AddSplit --> SeqWriter
    SeqWriter --> Shards
```

| Component | Location | Purpose |
|-----------|----------|---------|
| `extract_feature_from_data()` | [rlds/tfds/config_generator.py]() | Infer TFDS features from sample data |
| `generate_config_from_spec()` | [rlds/tfds/config_generator.py]() | Create TFDS config from data specification |
| `EpisodeWriter` | [rlds/tfds/episode_writer.py]() | High-level API for writing episodes to TFDS |
| `add_episode()` | [rlds/tfds/episode_writer.py]() | Write a single episode |
| `add_episode_to_split()` | [rlds/tfds/episode_writer.py]() | Write episode to specific split (train/test) |

Sources: [rlds/tfds/config_generator.py](), [rlds/tfds/episode_writer.py]()

## Data Generation vs Storage

RLDS separates the concerns of data generation (how data is created) from data storage (how data is persisted):

### Data Generation Layer

- **EnvLogger**: Records interactions in real-time
- **RLDS Creator**: Captures human demonstrations
- **Custom converters**: Transform existing data

### Storage Layer (TFDS)

- **TFDS format**: TFRecord files with episode sharding
- **TFDS catalog**: Public dataset registry
- **Local storage**: Private datasets in TFDS format

**Key benefit**: Datasets created by any method can be stored in the same TFDS format, enabling consistent loading and processing regardless of origin.

Sources: [README.md:172-224]()

## Choosing the Right Method

Use this decision tree to select the appropriate dataset creation method:

```mermaid
graph TD
    Start["Need to create<br/>RLDS dataset?"]
    
    Start -->|"Yes"| Source{"Data source?"}
    
    Source -->|"Agent-environment<br/>interactions"| HasEnv{"Have dm_env<br/>environment?"}
    Source -->|"Human<br/>demonstrations"| UseCreator["Use RLDS Creator<br/>See page 4.2"]
    Source -->|"Existing dataset<br/>(D4RL, RLU, etc.)"| Convert["Manual conversion<br/>See page 4.3"]
    
    HasEnv -->|"Yes"| WrapEnv["Use EnvLogger<br/>See page 4.1"]
    HasEnv -->|"No"| Adapt{"Can adapt to<br/>dm_env interface?"}
    
    Adapt -->|"Yes"| WrapEnv
    Adapt -->|"No"| CustomGen["Custom generation<br/>+ EpisodeWriter"]
    
    WrapEnv --> Backend{"Storage<br/>preference?"}
    Backend -->|"TFDS format"| TFDSBackend["Use TFDS backend<br/>(recommended)"]
    Backend -->|"Other"| OtherBackend["Use Riegeli backend<br/>+ convert later"]
    
    UseCreator --> LocalUse["Local TFDS<br/>or publish?"]
    Convert --> LocalUse
    TFDSBackend --> LocalUse
    OtherBackend --> Reconvert["Convert to TFDS<br/>using EpisodeWriter"]
    CustomGen --> Reconvert
    
    LocalUse -->|"Local only"| LoadLocal["Load with<br/>builder_from_directory()"]
    LocalUse -->|"Share publicly"| Publish["Add to TFDS catalog<br/>See docs/tfds-add.md"]
    
    Reconvert --> LocalUse
    
    Publish --> LoadCatalog["Load with<br/>tfds.load()"]
    
    LoadLocal --> Done["Ready for use"]
    LoadCatalog --> Done
```

### Quick Selection Guide

**Use EnvLogger when:**
- Recording synthetic agent-environment interactions
- Environment implements `dm_env.Environment` interface
- Want automatic format conversion and validation
- Need minimal code changes to existing training loops

**Use RLDS Creator when:**
- Collecting human demonstrations
- Need interactive control interface
- Building imitation learning datasets
- Teleoperation scenarios

**Use Manual Conversion when:**
- Converting existing RL datasets (D4RL, RLU, etc.)
- Data already exists in another format
- Need full control over conversion process
- Want to add dataset to TFDS catalog

Sources: [README.md:10-16](), [README.md:118-171](), [docs/tfds-add.md:1-71]()

## Next Steps

After creating your dataset:

1. **Verify format compliance**: Ensure all episodes have consistent step schemas
2. **Test loading**: Use `tfds.builder_from_directory()` to load and inspect
3. **Apply transformations**: Use [Data Transformations](#5) for preprocessing
4. **Optimize performance**: See [Performance Optimization](#7.2) for best practices

For detailed instructions on each creation method, refer to the respective child pages:
- [Using EnvLogger](#4.1)
- [Using RLDS Creator](#4.2)
- [Converting Existing Datasets](#4.3)

Sources: [README.md:172-224](), [docs/examples.md:1-17]()

---

