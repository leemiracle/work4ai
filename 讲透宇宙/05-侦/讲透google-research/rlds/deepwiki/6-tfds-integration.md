<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rlds · page 6 TFDS Integration · fetched 2026-11-24 -->

# TFDS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/examples.md](docs/examples.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [docs/tfds-add.md](docs/tfds-add.md)

</details>



## Purpose and Scope

This document explains how RLDS integrates with TensorFlow Datasets (TFDS) to provide persistent storage, cataloging, and efficient loading of episodic reinforcement learning datasets. The TFDS integration layer enables RLDS-compliant datasets to be written to disk in TFDS format and subsequently loaded as `tf.data.Dataset` objects for training and analysis.

For information about the core RLDS data structures being stored, see [Data Structures](#3.1). For guidance on creating datasets from scratch, see [Creating Datasets](#4). For loading and transforming datasets once loaded, see [Data Transformations](#5).

**Sources:** [README.md:1-224](), [docs/tfds-add.md:1-71](), Diagram 1, Diagram 4

---

## Overview of TFDS Integration Layer

The TFDS integration layer consists of two primary modules that enable bidirectional data flow between RLDS format and TFDS storage:

```mermaid
graph TB
    subgraph "rlds.tfds Package"
        ConfigGen["config_generator.py<br/>generate_config_from_spec()<br/>extract_feature_from_data()"]
        EpWriter["episode_writer.py<br/>EpisodeWriter class<br/>add_episode()<br/>add_episode_to_split()"]
    end
    
    subgraph "Input Data"
        RLDSEps["RLDS Episodes<br/>rlds_types.Episode<br/>rlds_types.Step"]
        DataSpec["Data Specifications<br/>tf.data.DatasetSpec<br/>Feature descriptions"]
    end
    
    subgraph "TFDS Storage Layer"
        TFDSConfig["DatasetConfig<br/>tfds.core.DatasetInfo<br/>FeatureConnector specs"]
        TFRecords["TFRecord Shards<br/>episode_000000.tfrecord<br/>episode_000001.tfrecord"]
        Metadata["dataset_info.json<br/>features.json"]
    end
    
    subgraph "Loading APIs"
        BuilderDir["tfds.builder_from_directory()"]
        BuilderDirs["tfds.builder_from_directories()"]
        TFDSLoad["tfds.load()"]
    end
    
    subgraph "Output"
        Dataset["tf.data.Dataset<br/>Nested episodes and steps"]
    end
    
    RLDSEps --> ConfigGen
    DataSpec --> ConfigGen
    ConfigGen --> TFDSConfig
    
    RLDSEps --> EpWriter
    TFDSConfig --> EpWriter
    EpWriter --> TFRecords
    EpWriter --> Metadata
    
    TFRecords --> BuilderDir
    TFRecords --> BuilderDirs
    Metadata --> BuilderDir
    Metadata --> BuilderDirs
    Metadata --> TFDSLoad
    
    BuilderDir --> Dataset
    BuilderDirs --> Dataset
    TFDSLoad --> Dataset
```

**TFDS Integration Components**

| Component | Module | Primary Functions | Purpose |
|-----------|--------|------------------|---------|
| Config Generator | `rlds/tfds/config_generator.py` | `generate_config_from_spec()`<br/>`extract_feature_from_data()` | Automatically infer TFDS configuration from RLDS data specifications |
| Episode Writer | `rlds/tfds/episode_writer.py` | `EpisodeWriter.add_episode()`<br/>`EpisodeWriter.add_episode_to_split()` | Write RLDS episodes to TFDS format with automatic sharding |

**Sources:** [rlds/tfds/config_generator.py](), [rlds/tfds/episode_writer.py](), Diagram 2, Diagram 4

---

## Configuration Generation

### Automatic Config Generation

TFDS requires a `DatasetConfig` object that describes the structure and types of all features in a dataset. The `config_generator` module automates this process by inspecting RLDS episode data and generating appropriate TFDS feature specifications.

```mermaid
graph LR
    subgraph "Input Sources"
        EpisodeDS["Episode Dataset<br/>tf.data.Dataset"]
        DatasetSpec["DatasetSpec<br/>from dataset.element_spec"]
        ManualSpec["Manual Specification<br/>Dict of feature specs"]
    end
    
    subgraph "config_generator Functions"
        ExtractFeature["extract_feature_from_data()<br/>Analyzes actual data samples"]
        GenConfig["generate_config_from_spec()<br/>Converts spec to TFDS config"]
    end
    
    subgraph "Output"
        TFDSConfig["DatasetConfig<br/>episode_metadata_feature<br/>step_metadata_feature<br/>FeatureConnectors"]
    end
    
    EpisodeDS --> ExtractFeature
    DatasetSpec --> GenConfig
    ManualSpec --> GenConfig
    ExtractFeature --> TFDSConfig
    GenConfig --> TFDSConfig
```

**Key Functions in config_generator.py**

The `generate_config_from_spec()` function converts a TensorFlow dataset specification into TFDS-compatible feature connectors:

```python
# Typical usage pattern (not actual code)
dataset_spec = dataset.element_spec
config = rlds.tfds.generate_config_from_spec(dataset_spec)
```

The function handles:
- Nested dictionaries representing episodes and steps
- Variable-length sequences (steps within episodes)
- Standard RLDS fields: `OBSERVATION`, `ACTION`, `REWARD`, `DISCOUNT`, `IS_FIRST`, `IS_LAST`, `IS_TERMINAL`
- Custom metadata fields
- Tensor shape and dtype inference

**Sources:** [rlds/tfds/config_generator.py](), [docs/tfds-add.md:24-31]()

### Feature Extraction from Data

When data specifications are not readily available, `extract_feature_from_data()` inspects actual episode samples to infer the structure:

```mermaid
graph TB
    SampleEps["Sample Episode<br/>from dataset.take(1)"]
    
    subgraph "extract_feature_from_data()"
        InspectMeta["Inspect Episode Metadata<br/>episode_id, agent_id, etc."]
        InspectSteps["Iterate Through Steps<br/>observation, action, reward"]
        InferTypes["Infer Tensor Shapes<br/>and dtypes"]
        BuildFeatures["Build Feature Dictionary<br/>tfds.features.FeaturesDict"]
    end
    
    FeatureDict["Complete Feature Specification<br/>Ready for DatasetConfig"]
    
    SampleEps --> InspectMeta
    SampleEps --> InspectSteps
    InspectMeta --> InferTypes
    InspectSteps --> InferTypes
    InferTypes --> BuildFeatures
    BuildFeatures --> FeatureDict
```

This function is particularly useful when:
- Converting existing datasets without explicit specifications
- Prototyping new dataset formats
- Validating that recorded data matches expectations

**Sources:** [rlds/tfds/config_generator.py](), [docs/tfds-add.md:8-31]()

---

## Writing Episodes to TFDS

### EpisodeWriter API

The `EpisodeWriter` class provides the primary interface for persisting RLDS episodes in TFDS format. It handles all low-level details of TFDS writing, including sharding, serialization, and metadata generation.

```mermaid
graph TB
    subgraph "Initialization"
        DataSpec["Dataset Specification<br/>or DatasetConfig"]
        OutputPath["Output Directory Path<br/>e.g., /tmp/my_dataset"]
        WriterInit["EpisodeWriter.__init__()<br/>config, data_directory"]
    end
    
    subgraph "EpisodeWriter Instance"
        Writer["EpisodeWriter Object"]
        SeqWriter["SequentialWriter<br/>(TFDS internal)"]
        ShardTracker["Shard Tracker<br/>Current file index"]
    end
    
    subgraph "Writing Operations"
        AddEp["add_episode(episode)<br/>Write single episode"]
        AddSplit["add_episode_to_split(episode, split)<br/>Write to specific split"]
        Flush["flush()<br/>Complete current shard"]
        Close["close()<br/>Finalize dataset"]
    end
    
    subgraph "Output Files"
        Shard1["episode_000000.tfrecord"]
        Shard2["episode_000001.tfrecord"]
        Metadata["dataset_info.json"]
        Features["features.json"]
    end
    
    DataSpec --> WriterInit
    OutputPath --> WriterInit
    WriterInit --> Writer
    Writer --> SeqWriter
    Writer --> ShardTracker
    
    Writer --> AddEp
    Writer --> AddSplit
    Writer --> Flush
    Writer --> Close
    
    AddEp --> Shard1
    AddSplit --> Shard2
    Flush --> Shard1
    Close --> Metadata
    Close --> Features
```

**Basic Usage Pattern**

Creating and writing episodes to TFDS:

```python
# Pattern shown in documentation (not actual code)
writer = rlds.tfds.EpisodeWriter(
    config=dataset_config,
    data_directory='/path/to/output',
)

for episode in episode_generator:
    writer.add_episode(episode)

writer.close()
```

**Sources:** [rlds/tfds/episode_writer.py](), [docs/tfds-add.md:24-31](), [README.md:130-145]()

### Shard Management

TFDS automatically splits large datasets into multiple shard files to optimize reading performance and enable parallel processing. The `EpisodeWriter` manages this transparently:

**Sharding Behavior**

| Aspect | Behavior |
|--------|----------|
| File naming | `episode_000000.tfrecord`, `episode_000001.tfrecord`, etc. |
| Shard size | Automatically determined based on episode count and size |
| Episode placement | Episodes are not split across shards (atomic units) |
| Ordering | Episodes maintain insertion order within shards |

**Sources:** [rlds/tfds/episode_writer.py](), Diagram 4

### Write Workflows

Three common patterns for writing RLDS data to TFDS:

```mermaid
graph TB
    subgraph "Pattern 1: Direct EnvLogger Write"
        Env1["Environment"]
        EnvLogger1["EnvLogger<br/>with TFDS backend"]
        TFDS1["TFDS Shards<br/>(direct write)"]
        
        Env1 --> EnvLogger1
        EnvLogger1 -.-> TFDS1
    end
    
    subgraph "Pattern 2: Two-Stage with EpisodeWriter"
        Env2["Environment"]
        EnvLogger2["EnvLogger<br/>with Riegeli backend"]
        RiegeliFiles["Riegeli Files"]
        EpWriter2["EpisodeWriter"]
        TFDS2["TFDS Shards"]
        
        Env2 --> EnvLogger2
        EnvLogger2 --> RiegeliFiles
        RiegeliFiles --> EpWriter2
        EpWriter2 --> TFDS2
    end
    
    subgraph "Pattern 3: Manual Conversion"
        ExistingData["Existing Dataset<br/>(D4RL, custom format)"]
        Converter["Custom Converter<br/>To RLDS format"]
        ConfigGen3["config_generator"]
        EpWriter3["EpisodeWriter"]
        TFDS3["TFDS Shards"]
        
        ExistingData --> Converter
        Converter --> ConfigGen3
        ConfigGen3 --> EpWriter3
        Converter --> EpWriter3
        EpWriter3 --> TFDS3
    end
```

**Pattern 1: Direct EnvLogger Write** - EnvLogger with TFDS backend writes directly to TFDS format during environment interaction. This is the recommended approach for new datasets.

**Pattern 2: Two-Stage Write** - EnvLogger first writes to Riegeli format, then `EpisodeWriter` converts to TFDS. Useful when post-processing or filtering is needed before final storage.

**Pattern 3: Manual Conversion** - Custom code reads existing datasets, converts to RLDS format, and uses `EpisodeWriter` to persist to TFDS. Required for integrating external datasets.

**Sources:** [README.md:130-145](), [docs/tfds-add.md:1-71](), [rlds/tfds/episode_writer.py]()

---

## Loading Datasets

### Loading from Local Directories

For datasets stored locally (e.g., generated by EnvLogger with TFDS backend), use `tfds.builder_from_directory()`:

```mermaid
graph LR
    subgraph "Local Storage"
        DataDir["Dataset Directory<br/>/path/to/dataset"]
        Shards["TFRecord Shards<br/>episode_*.tfrecord"]
        Meta["Metadata Files<br/>dataset_info.json"]
    end
    
    subgraph "Loading API"
        BuilderDir["tfds.builder_from_directory()<br/>path"]
        Builder["DatasetBuilder Object"]
        AsDataset["builder.as_dataset()<br/>split='all'"]
    end
    
    subgraph "Output"
        TFDataset["tf.data.Dataset<br/>Episodes with nested steps"]
    end
    
    DataDir --> BuilderDir
    Shards --> BuilderDir
    Meta --> BuilderDir
    BuilderDir --> Builder
    Builder --> AsDataset
    AsDataset --> TFDataset
```

**Usage Example Pattern:**

```python
# Loading from local directory (pattern from docs)
builder = tfds.builder_from_directory('/path/to/dataset')
dataset = builder.as_dataset(split='all')

# Iterate over episodes
for episode in dataset:
    steps = episode[rlds.STEPS]
    # Process steps...
```

**Sources:** [README.md:183-199](), [docs/tfds-add.md:42-44]()

### Loading from TFDS Catalog

For datasets published to the TFDS catalog (e.g., D4RL, RL Unplugged), use `tfds.load()`:

```mermaid
graph LR
    subgraph "TFDS Catalog"
        CatalogDS["Published Dataset<br/>d4rl_mujoco_halfcheetah"]
        RemoteShards["Remote Storage<br/>GCS or public mirror"]
    end
    
    subgraph "Loading API"
        TFDSLoad["tfds.load()<br/>dataset_name, split"]
        Download["Download & Cache<br/>Local TFDS cache"]
    end
    
    subgraph "Output"
        TFDataset["tf.data.Dataset<br/>Episodes with nested steps"]
    end
    
    CatalogDS --> TFDSLoad
    RemoteShards --> TFDSLoad
    TFDSLoad --> Download
    Download --> TFDataset
```

**Usage Example Pattern:**

```python
# Loading from TFDS catalog (pattern from docs)
dataset = tfds.load('d4rl_mujoco_halfcheetah/v0-medium', split='train')

for episode in dataset:
    # Process episode...
```

**Sources:** [README.md:200-211](), Diagram 4

### Loading Multiple Datasets

The `tfds.builder_from_directories()` function enables loading and concatenating multiple dataset directories:

```mermaid
graph TB
    subgraph "Multiple Dataset Directories"
        Dir1["Dataset 1<br/>/path/to/dataset1"]
        Dir2["Dataset 2<br/>/path/to/dataset2"]
        Dir3["Dataset 3<br/>/path/to/dataset3"]
    end
    
    subgraph "Loading API"
        BuilderDirs["tfds.builder_from_directories()<br/>[paths]"]
        MergedBuilder["Merged DatasetBuilder"]
        AsDataset["builder.as_dataset()<br/>split='all'"]
    end
    
    subgraph "Output"
        CombinedDS["Combined tf.data.Dataset<br/>Episodes from all sources"]
    end
    
    Dir1 --> BuilderDirs
    Dir2 --> BuilderDirs
    Dir3 --> BuilderDirs
    BuilderDirs --> MergedBuilder
    MergedBuilder --> AsDataset
    AsDataset --> CombinedDS
```

**Usage Example Pattern:**

```python
# Merging multiple datasets (pattern from docs)
paths = ['/path/to/dataset1', '/path/to/dataset2', '/path/to/dataset3']
builder = tfds.builder_from_directories(paths)
dataset = builder.as_dataset(split='all')
```

This is useful for:
- Combining data collected from multiple sessions
- Merging datasets with different agents or environments
- Creating mixed-quality training datasets

**Sources:** [README.md:191-198](), Diagram 4

---

## Integration Patterns

### End-to-End Workflow

Complete data lifecycle from generation through storage to consumption:

```mermaid
graph TB
    subgraph "1. Data Generation"
        Env["RL Environment<br/>dm_env interface"]
        Agent["Agent Policy"]
        EnvLogger["EnvLogger<br/>TFDS backend enabled"]
    end
    
    subgraph "2. RLDS Format Validation"
        RLDSTypes["rlds_types validation<br/>Episode and Step structure"]
    end
    
    subgraph "3. TFDS Storage"
        ConfigGen["config_generator<br/>Auto-infer configuration"]
        DirectWrite["Direct TFDS Write<br/>(if using TFDS backend)"]
        EpWriter["EpisodeWriter<br/>(if converting)"]
        TFDSFiles["TFDS Shards<br/>episode_*.tfrecord"]
    end
    
    subgraph "4. Loading & Processing"
        Loader["tfds.builder_from_directory()<br/>or tfds.load()"]
        Dataset["tf.data.Dataset"]
        Transform["rlds.transformations<br/>Data processing"]
    end
    
    subgraph "5. Consumption"
        Training["ML Training Pipeline"]
        Analysis["Dataset Analysis"]
    end
    
    Env --> Agent
    Agent --> EnvLogger
    EnvLogger --> RLDSTypes
    
    RLDSTypes --> ConfigGen
    ConfigGen --> DirectWrite
    ConfigGen --> EpWriter
    DirectWrite --> TFDSFiles
    EpWriter --> TFDSFiles
    
    TFDSFiles --> Loader
    Loader --> Dataset
    Dataset --> Transform
    
    Transform --> Training
    Transform --> Analysis
```

**Workflow Stages:**

1. **Data Generation** - Environment interactions recorded by EnvLogger
2. **RLDS Validation** - Data conforms to RLDS episode/step structure
3. **TFDS Storage** - Configuration generated, episodes written to shards
4. **Loading & Processing** - Dataset loaded and transformed as needed
5. **Consumption** - Used for training or analysis

**Sources:** [README.md:118-224](), Diagram 1, Diagram 4

### EnvLogger Direct Write

The recommended pattern using EnvLogger with TFDS backend:

```python
# Pattern from documentation (not actual code)
import envlogger
import rlds

env = envlogger.EnvLogger(
    environment=base_environment,
    data_directory='/tmp/my_dataset',
    # TFDS backend writes directly to TFDS format
)

# Interact with environment
timestep = env.reset()
while not timestep.last():
    action = agent.select_action(timestep.observation)
    timestep = env.step(action)

# Data is automatically written to TFDS format
```

Later, load the data:

```python
# Load the dataset
dataset = tfds.builder_from_directory('/tmp/my_dataset').as_dataset(split='all')
```

**Sources:** [README.md:130-145](), [README.md:183-198]()

### Manual Dataset Conversion

For converting existing datasets to RLDS/TFDS format:

```mermaid
graph TB
    subgraph "Source Data"
        ExistData["Existing Dataset<br/>D4RL, custom format"]
        ReadFunc["Custom Reader<br/>Parse source format"]
    end
    
    subgraph "Convert to RLDS"
        BuildEp["Build Episode Dict<br/>rlds.build_episode()"]
        BuildStep["Build Step Dicts<br/>rlds.build_step()"]
        ValidateRLDS["Validate RLDS Structure<br/>Required fields present"]
    end
    
    subgraph "Generate Configuration"
        SampleEps["Sample Episodes<br/>For inspection"]
        ConfigGen["config_generator.extract_feature_from_data()"]
        DatasetConfig["DatasetConfig Object"]
    end
    
    subgraph "Write to TFDS"
        EpWriter["EpisodeWriter<br/>Initialized with config"]
        WriteLoop["Iterate and Write<br/>writer.add_episode()"]
        CloseWriter["writer.close()"]
    end
    
    subgraph "Output"
        TFDSShards["TFDS Shards<br/>Ready to load"]
    end
    
    ExistData --> ReadFunc
    ReadFunc --> BuildEp
    ReadFunc --> BuildStep
    BuildEp --> ValidateRLDS
    BuildStep --> ValidateRLDS
    
    ValidateRLDS --> SampleEps
    SampleEps --> ConfigGen
    ConfigGen --> DatasetConfig
    
    DatasetConfig --> EpWriter
    ValidateRLDS --> WriteLoop
    WriteLoop --> CloseWriter
    EpWriter --> WriteLoop
    
    CloseWriter --> TFDSShards
```

**Key Steps:**

1. **Read Source Data** - Parse the existing dataset format
2. **Convert to RLDS** - Transform to episode/step dictionaries using `rlds.build_episode()` and `rlds.build_step()`
3. **Generate Config** - Use `extract_feature_from_data()` to auto-generate TFDS configuration
4. **Write to TFDS** - Use `EpisodeWriter` to persist in TFDS format
5. **Verify** - Load with `tfds.builder_from_directory()` to validate

**Sources:** [docs/tfds-add.md:1-71](), [rlds/tfds/config_generator.py](), [rlds/tfds/episode_writer.py]()

---

## Special Considerations

### Loading Steps as Batched Sequences

By default, TFDS loads episodes with steps as nested `tf.data.Dataset` objects. To load steps as batched tensors instead:

```python
# Using SkipDecoding to load steps as batches
ds = tfds.load(
    'd4rl_mujoco_halfcheetah/v0-medium',
    decoders={rlds.STEPS: tfds.decode.SkipDecoding()},
    split='train'
)

# Convert back to dataset when needed
for episode in ds:
    step_dataset = tf.data.Dataset.from_tensor_slices(episode[rlds.STEPS])
```

This approach can improve performance when:
- Processing entire episodes at once
- Computing episode-level statistics
- Using frameworks that prefer batched inputs

**Sources:** [README.md:299-321]()

### Dataset Splits

TFDS supports standard dataset splits (`train`, `test`, `validation`). When writing episodes:

```python
# Writing to specific splits
writer.add_episode_to_split(episode, split='train')
writer.add_episode_to_split(test_episode, split='test')
```

When loading:

```python
# Load specific split
train_ds = builder.as_dataset(split='train')
test_ds = builder.as_dataset(split='test')

# Load all splits
all_ds = builder.as_dataset(split='all')
```

**Sources:** [rlds/tfds/episode_writer.py](), Diagram 4

### Performance and Memory

For datasets with large episodes, configure TFDS read options to control memory usage:

```python
# Control parallel reading to manage memory
read_config = tfds.ReadConfig(
    num_parallel_calls_for_decode=4,
    num_parallel_calls_for_interleave_files=2,
)

dataset = builder.as_dataset(
    split='all',
    read_config=read_config
)
```

**Sources:** [README.md:292-298]()

---

## Adding Datasets to TFDS Catalog

To publish a dataset to the public TFDS catalog (making it available via `tfds.load()`), follow the TFDS contribution process:

1. **Create Dataset Builder Class** - Implement `tfds.core.DatasetBuilder` with RLDS structure
2. **Add to TFDS Repository** - Submit pull request to tensorflow-datasets repository
3. **Generate Dataset** - Run `download_and_prepare` to create TFDS shards
4. **Documentation** - Add dataset card and examples

For detailed instructions, see [Adding Datasets to TFDS](#4.3) and the external [TFDS documentation](https://www.tensorflow.org/datasets/add_dataset).

**Sources:** [docs/tfds-add.md:55-71](), [README.md:219-223]()

---

