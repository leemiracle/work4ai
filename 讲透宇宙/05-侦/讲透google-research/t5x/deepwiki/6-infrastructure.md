<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/t5x · page 6 Infrastructure · fetched 2026-11-24 -->

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/__init__.py](t5x/__init__.py)
- [t5x/config_utils.py](t5x/config_utils.py)
- [t5x/configs/__init__.py](t5x/configs/__init__.py)
- [t5x/configs/runs/__init__.py](t5x/configs/runs/__init__.py)
- [t5x/gin_utils.py](t5x/gin_utils.py)
- [t5x/partitioning.py](t5x/partitioning.py)
- [t5x/partitioning_test.py](t5x/partitioning_test.py)

</details>



This page provides an overview of the supporting infrastructure components in T5X. Infrastructure components are the foundational utilities that enable the core training and inference systems to operate efficiently on distributed hardware. 

For detailed information about specific infrastructure components, see the following pages:
- [Partitioning](#6.1) - System for distributing computation across accelerator devices
- [Configuration System](#6.2) - Managing configuration with Gin and Fiddle
- [Model Export](#6.3) - Exporting models to TensorFlow SavedModel format
- [Loss Functions](#6.4) - Loss computation and normalization strategies

## Infrastructure Components Overview

The T5X framework provides several key infrastructure components that support the main training and inference pipelines. These components are primarily utilities that enable efficient model training, evaluation, and inference across distributed hardware.

```mermaid
graph TD
    subgraph "T5X Infrastructure Components"
        Part["Partitioning System<br>partitioning.py"] --> Mesh["JAX Mesh<br>jax.sharding.Mesh"]
        Part --> LogicalRules["Logical Axis Rules<br>standard_logical_axis_rules()"]
        Part --> DataLayout["Data Layout<br>DataLayout"]
        
        Config["Configuration System"] --> Gin["Gin Config<br>gin_utils.py"]
        Config --> Fiddle["Fiddle Config<br>config_utils.py"]
        
        Export["Model Export<br>export_lib.py"]
        
        Loss["Loss Functions<br>losses.py"]
    end
    
    subgraph "Uses Infrastructure"
        Training["Training System<br>train.py"]
        Eval["Evaluation<br>eval.py"]
        Infer["Inference<br>infer.py"]
    end
    
    Part --> Training
    Part --> Eval
    Part --> Infer
    
    Config --> Training
    Config --> Eval
    Config --> Infer
    
    Export --> Infer
    
    Loss --> Training
    Loss --> Eval
```

Sources: [t5x/partitioning.py:15-16](), [t5x/gin_utils.py:15-16](), [t5x/config_utils.py:15-16]()

## Partitioning System

The partitioning system is a critical infrastructure component that enables T5X to distribute computation across hardware accelerators like TPUs and GPUs. It handles how model parameters, activations, and computations are distributed across devices.

### Core Components of the Partitioning System

```mermaid
classDiagram
    class BasePartitioner {
        <<abstract>>
        +mesh: Mesh
        +data_partition_spec
        +get_data_layout()
        +get_mesh_axes()
        +partition()
        +compile()
    }
    
    class PjitPartitioner {
        +mesh: Mesh
        +logical_axis_rules
        +partition()
        +compile()
    }
    
    Mesh -- BasePartitioner
    BasePartitioner <|-- PjitPartitioner
    
    class LocalChunker {
        +get_local_chunk_info()
        +get_shard_id()
        +get_replica_id()
    }
    
    BasePartitioner -- LocalChunker
    
    class DataLayout {
        +batch_size
        +shard_id
        +num_shards
        +is_first_host_in_replica_set
    }
    
    BasePartitioner -- DataLayout : creates
```

Sources: [t5x/partitioning.py:650-968]()

### Mesh Creation and Management

The partitioning system provides utilities for creating and managing JAX device meshes, which define how devices are organized for distributed computation:

- `default_mesh()`: Creates a default mesh for common hardware configurations
- `get_mesh()`: Constructs a specific JAX mesh for model-parallel computation
- `get_cpu_mesh()`: Creates a mesh for CPU testing
- `get_gpu_mesh()`: Creates a mesh that takes advantage of NVLink for GPUs

Partitioning also provides logical axis rules that map model dimensions (e.g., "batch", "embed", "vocab") to mesh axes (e.g., "data", "model").

Sources: [t5x/partitioning.py:294-411](), [t5x/partitioning.py:545-624]()

### Hardware Mapping Strategies

```mermaid
flowchart TD
    subgraph "Hardware"
        TPU["TPU Mesh"]
        GPU["GPU Cluster"]
        CPU["CPU"]
    end
    
    subgraph "Logical Mesh"
        DataParallel["Data Parallelism<br>'data' axis"]
        ModelParallel["Model Parallelism<br>'model' axis"]
    end
    
    subgraph "Logical Axes"
        Batch["'batch'"]
        Vocab["'vocab'"]
        Embed["'embed'"]
        Heads["'heads'"]
        Mlp["'mlp'"]
    end
    
    TPU --- Mesh
    GPU --- Mesh
    CPU --- Mesh
    
    Mesh(["Hardware Mesh<br>jax.sharding.Mesh"]) --- DataParallel
    Mesh --- ModelParallel
    
    Batch --> DataParallel
    Vocab --> ModelParallel
    Heads --> ModelParallel
    Mlp --> ModelParallel
    Embed --> ModelParallel
    
    Rules["Logical Axis Rules<br>standard_logical_axis_rules()"] -.-> |maps| Batch
    Rules -.-> |maps| Vocab
    Rules -.-> |maps| Heads
    Rules -.-> |maps| Mlp
    Rules -.-> |maps| Embed
```

Sources: [t5x/partitioning.py:77-109](), [t5x/partitioning.py:545-624]()

## Configuration System

T5X provides two configuration systems that work together to enable flexible configuration of training, evaluation, and inference pipelines:

### Gin Configuration

The Gin configuration system allows runtime configuration through gin files and command-line bindings:

- Parses configuration files and bindings
- Provides utility functions for processing gin flags and arguments
- Enables writing gin configurations to model directories and TensorBoard summaries

Sources: [t5x/gin_utils.py:15-168]()

### Fiddle Configuration

Fiddle is a more recent configuration system that complements Gin:

- Provides a Python-based configuration API
- Supports serialization and deserialization of configurations
- Integrates with command-line flags

Sources: [t5x/config_utils.py:15-216]()

### Usage Example

T5X provides infrastructure for loading configurations in multiple ways:

```
# Gin configuration
--gin_file=configs/runs/pretrain.gin
--gin.MODEL_DIR="gs://my-bucket/experiment"

# Fiddle configuration
--fdl_config_file=path/to/config.json
```

Sources: [t5x/gin_utils.py:52-91](), [t5x/config_utils.py:125-201]()

## Model Export

T5X includes infrastructure for exporting trained models to formats that can be served in production environments:

- Export to TensorFlow SavedModel format
- Support for different serving signatures
- Integration with the partitioning system to handle distributed models

The export system translates T5X JAX-based models into TensorFlow-compatible formats for deployment.

Sources: Architecture diagram

## Loss Functions

The loss functions infrastructure provides computations used for model training:

- Cross-entropy loss functions
- Z-loss (auxiliary loss to stabilize training)
- Support for different normalization strategies
- Adaptable for sequence modeling tasks

These loss functions are configurable and can be customized for different training setups.

Sources: Architecture diagram

## End-to-End Infrastructure Flow

The following diagram shows how infrastructure components interact in a typical T5X workflow:

```mermaid
sequenceDiagram
    participant Config as "Configuration System"
    participant Part as "Partitioning System"
    participant Loss as "Loss Functions"
    participant Train as "Training System"
    participant Export as "Model Export"
    participant Serve as "Serving Environment"
    
    Config->>Part: Configure partitioning strategy
    Config->>Train: Configure training parameters
    Config->>Loss: Configure loss functions
    
    Part->>Train: Set up distributed execution
    Loss->>Train: Provide loss computation
    
    Train->>Export: Trained model
    Part->>Export: Partitioning information
    Export->>Serve: Exported SavedModel
```

Sources: [t5x/partitioning.py](), [t5x/gin_utils.py](), [t5x/config_utils.py]()

## Infrastructure Integration with Models

The infrastructure components are designed to work seamlessly with T5X models:

| Infrastructure Component | Primary Role | Integration with Models |
|--------------------------|--------------|-------------------------|
| Partitioning System | Distribute computation | Maps model logical axes to hardware |
| Configuration System | Manage runtime settings | Configures model architectures and hyperparameters |
| Model Export | Enable deployment | Translates JAX models to TensorFlow format |
| Loss Functions | Enable training | Provides optimization targets for models |

Sources: [t5x/partitioning.py:545-624]()

## Key Design Principles

The T5X infrastructure components follow several key design principles:

1. **Hardware Independence**: Models can be defined without knowledge of the underlying hardware
2. **Flexible Partitioning**: Support for different parallelism strategies (data, model, expert)
3. **Configuration Flexibility**: Multiple ways to configure the system (Gin, Fiddle)
4. **Scalability**: Designed to scale from single devices to large TPU/GPU clusters

These principles enable T5X to effectively utilize modern hardware accelerators while maintaining a clean model definition interface.

Sources: [t5x/partitioning.py:650-696]()

---

