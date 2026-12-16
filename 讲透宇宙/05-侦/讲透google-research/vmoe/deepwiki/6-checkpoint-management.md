<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vmoe · page 6 Checkpoint Management · fetched 2026-11-24 -->

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/checkpoints/partitioned.py](vmoe/checkpoints/partitioned.py)
- [vmoe/initialization/initialization.py](vmoe/initialization/initialization.py)
- [vmoe/initialization/initialization_test.py](vmoe/initialization/initialization_test.py)
- [vmoe/initialization/mapping.py](vmoe/initialization/mapping.py)
- [vmoe/initialization/mapping_test.py](vmoe/initialization/mapping_test.py)
- [vmoe/initialization/rules.py](vmoe/initialization/rules.py)
- [vmoe/initialization/rules_test.py](vmoe/initialization/rules_test.py)

</details>



## Purpose and Scope

The Checkpoint Management system provides functionality for saving, loading, and transforming model checkpoints in distributed multi-device environments. This includes:

1. **Sharded checkpoint persistence**: Efficiently saving and restoring large models partitioned across multiple devices/hosts
2. **Multi-format initialization**: Loading checkpoints from different frameworks (VMoE, ViT, Orbax)
3. **Parameter transformation**: Mapping and transforming parameters between different model architectures

For details on distributed array partitioning used by the checkpoint system, see [Distributed Computing](#5). For information about the training loop that uses checkpoints, see [Training System](#4).

**Sources:** [vmoe/checkpoints/partitioned.py:15-33](), [vmoe/initialization/initialization.py:15]()

## System Architecture

The checkpoint management system consists of three major subsystems that work together to provide flexible checkpoint handling:

```mermaid
graph TB
    subgraph "Checkpoint Formats"
        VMoEFmt["VMoE Format<br/>.index + .data-NNNNN-of-NNNNN"]
        ViTFmt["ViT Format<br/>Single .npz file"]
        OrbaxFmt["Orbax Format<br/>Directory with .zarray files"]
    end
    
    subgraph "Initialization Layer"
        InitVMoE["initialize_from_vmoe()<br/>vmoe/initialization/initialization.py"]
        InitViT["initialize_from_vit()<br/>vmoe/initialization/initialization.py"]
        InitOrbax["initialize_from_orbax()<br/>vmoe/initialization/initialization.py"]
    end
    
    subgraph "Parameter Mapping"
        MapStateDict["map_state_dict()<br/>vmoe/initialization/mapping.py"]
        Rules["Rules.parse()<br/>vmoe/initialization/rules.py"]
        Transformations["Transformations:<br/>Reshape, Stack, Zoom, etc."]
    end
    
    subgraph "Sharded Checkpoint I/O"
        SaveCkpt["save_checkpoint()<br/>vmoe/checkpoints/partitioned.py"]
        RestoreCkpt["restore_checkpoint()<br/>vmoe/checkpoints/partitioned.py"]
        IndexMgmt["Index Management<br/>IndexInfo, SliceNd"]
        ChunkMgmt["Chunk Management<br/>ArrayChunks, LazyArrayChunks"]
    end
    
    subgraph "Target State"
        TrainState["TrainState<br/>params, opt_state, rngs"]
    end
    
    VMoEFmt --> InitVMoE
    ViTFmt --> InitViT
    OrbaxFmt --> InitOrbax
    
    InitVMoE --> MapStateDict
    InitViT --> MapStateDict
    InitOrbax --> MapStateDict
    
    MapStateDict --> Rules
    Rules --> Transformations
    MapStateDict --> TrainState
    
    TrainState --> SaveCkpt
    SaveCkpt --> IndexMgmt
    SaveCkpt --> ChunkMgmt
    SaveCkpt --> VMoEFmt
    
    VMoEFmt --> RestoreCkpt
    RestoreCkpt --> IndexMgmt
    RestoreCkpt --> ChunkMgmt
    RestoreCkpt --> InitVMoE
```

**Diagram: Checkpoint Management System Architecture**

The system is organized into four layers:

1. **Checkpoint Formats**: Three supported formats for loading checkpoints
2. **Initialization Layer**: Format-specific loaders that read checkpoint data
3. **Parameter Mapping**: Core logic for transforming parameters between architectures
4. **Sharded Checkpoint I/O**: Low-level reading/writing of distributed checkpoints

**Sources:** [vmoe/initialization/initialization.py:43-47](), [vmoe/checkpoints/partitioned.py:53](), [vmoe/initialization/mapping.py:86-104]()

## Checkpoint Formats

VMoE supports three checkpoint formats for initialization:

| Format | Description | File Structure | Use Case |
|--------|-------------|----------------|----------|
| **VMoE** | Native sharded format | `.index` file + `.data-NNNNN-of-NNNNN` shards | Distributed VMoE models, resume training |
| **ViT** | Vision Transformer single-file | Single `.npz` file | Fine-tuning from ViT pre-trained models |
| **Orbax** | Google's checkpoint format | Directory with `.zarray` metadata | Fine-tuning from models using Orbax |

### VMoE Format Structure

```mermaid
graph LR
    subgraph "VMoE Checkpoint"
        Index[".index file<br/>JSON metadata"]
        Shard0[".data-00000-of-N<br/>Binary data"]
        Shard1[".data-00001-of-N<br/>Binary data"]
        ShardN[".data-NNNNN-of-N<br/>Binary data"]
    end
    
    Index --> IndexContent["version: Version<br/>shard_count: int<br/>index: PyTree[IndexInfo]"]
    
    IndexContent --> IndexInfo["IndexInfo:<br/>global_shape<br/>global_slices<br/>shards"]
    
    Shard0 --> ArrayChunks0["ArrayChunks:<br/>chunks: Dict[int, List]<br/>global_slices: Dict[int, List]"]
    Shard1 --> ArrayChunks1["ArrayChunks:<br/>..."]
    ShardN --> ArrayChunksN["ArrayChunks:<br/>..."]
```

**Diagram: VMoE Sharded Checkpoint Format**

The `.index` file contains metadata about array shapes and which shards contain which array slices. Each `.data` shard contains actual array data chunks serialized using msgpack.

**Sources:** [vmoe/checkpoints/partitioned.py:84-87](), [vmoe/checkpoints/types.py]()

## Key Components

### Sharded Checkpoint Functions

The `vmoe.checkpoints.partitioned` module provides the core checkpoint I/O functions:

```mermaid
graph TB
    subgraph "save_checkpoint()"
        Input1["PyTree[jax.Array]"]
        Flatten1["Flatten tree structure"]
        Chunk1["Chunk arrays<br/>max_chunk_bytes"]
        Assign1["Assign chunks to shards<br/>Load balancing"]
        LazyChunks["LazyArrayChunks<br/>per shard"]
        WriteAsync["Async write<br/>ThreadPool"]
    end
    
    subgraph "restore_checkpoint()"
        ReadIndex["Read .index file<br/>Get IndexInfo"]
        FindShards["Find shards to read<br/>Based on addressable devices"]
        ReadShards["Read shard files<br/>ArrayChunks"]
        Reassemble["Reassemble local buffers"]
        MakeArrays["jax.make_array_from_callback()"]
        Output1["PyTree[jax.Array]"]
    end
    
    Input1 --> Flatten1
    Flatten1 --> Chunk1
    Chunk1 --> Assign1
    Assign1 --> LazyChunks
    LazyChunks --> WriteAsync
    
    ReadIndex --> FindShards
    FindShards --> ReadShards
    ReadShards --> Reassemble
    Reassemble --> MakeArrays
    MakeArrays --> Output1
```

**Diagram: Checkpoint Save and Restore Data Flow**

**Key functions:**
- `save_checkpoint(prefix, tree, num_shards, ...)` - [vmoe/checkpoints/partitioned.py:127-213]()
- `restore_checkpoint(prefix, tree, ...)` - [vmoe/checkpoints/partitioned.py:89-124]()

**Sources:** [vmoe/checkpoints/partitioned.py:127-213](), [vmoe/checkpoints/partitioned.py:89-124]()

### Initialization Functions

The `vmoe.initialization.initialization` module provides format-specific initialization:

```mermaid
graph TB
    subgraph "Initialization Functions"
        InitVMoE["initialize_from_vmoe()<br/>prefix, target, rules, mesh"]
        InitViT["initialize_from_vit()<br/>filepath, target, rules, mesh"]
        InitOrbax["initialize_from_orbax()<br/>directory, target, rules, mesh"]
    end
    
    subgraph "Common Processing"
        LoadCkpt["Load checkpoint<br/>Format-specific"]
        ApplySharding["Apply axis_resources_regexes<br/>Partition checkpoint arrays"]
        MapState["map_state_dict()<br/>Apply rules & transforms"]
        Output["Updated target PyTree"]
    end
    
    InitVMoE --> LoadCkpt
    InitViT --> LoadCkpt
    InitOrbax --> LoadCkpt
    
    LoadCkpt --> ApplySharding
    ApplySharding --> MapState
    MapState --> Output
```

**Diagram: Initialization Function Processing Pipeline**

All three functions share a common pattern:
1. Load checkpoint in format-specific way
2. Apply sharding specification via `axis_resources_regexes`
3. Map and transform parameters using `map_state_dict()`

**Sources:** [vmoe/initialization/initialization.py:205-267](), [vmoe/initialization/initialization.py:149-202](), [vmoe/initialization/initialization.py:68-146]()

### Parameter Mapping System

The parameter mapping system enables flexible transformation of checkpoint parameters to match the target model architecture:

```mermaid
graph TB
    subgraph "Rules System"
        UnparsedRules["UnparsedRules<br/>List of tuples"]
        Parse["Rules.parse()"]
        ParsedRules["Rules object"]
        
        RegexRule["RegexRule<br/>pattern + replacement"]
        DropRule["DropRule<br/>Skip parameter"]
        ReshapeRule["ReshapeRule<br/>Reshape array"]
        StackRule["StackRule<br/>Stack multiple arrays"]
        ExpandTileRule["ExpandTileRule<br/>Expand + tile"]
        VitZoomRule["VitZoomRule<br/>Zoom positional embeddings"]
    end
    
    subgraph "Mapping Process"
        SourceFlat["Source state dict<br/>Flattened"]
        TargetFlat["Target state dict<br/>Flattened"]
        BuildTx["_flat_state_dict_mapping_build()<br/>Match rules, create transformations"]
        ApplyTx["_flat_state_dict_mapping_apply()<br/>Execute transformations on-device"]
        OutputFlat["Updated target state dict"]
    end
    
    UnparsedRules --> Parse
    Parse --> ParsedRules
    ParsedRules --> RegexRule
    ParsedRules --> DropRule
    ParsedRules --> ReshapeRule
    ParsedRules --> StackRule
    ParsedRules --> ExpandTileRule
    ParsedRules --> VitZoomRule
    
    SourceFlat --> BuildTx
    TargetFlat --> BuildTx
    ParsedRules --> BuildTx
    BuildTx --> ApplyTx
    ApplyTx --> OutputFlat
```

**Diagram: Parameter Mapping System Components**

The `map_state_dict()` function takes source and target PyTrees along with transformation rules, then:
1. Flattens both trees into dictionaries with string keys
2. Matches source keys to target keys using regex patterns
3. Creates transformation objects for each matched pair
4. Executes transformations on-device using `pjit`

**Sources:** [vmoe/initialization/mapping.py:86-104](), [vmoe/initialization/rules.py:40-121]()

## Typical Usage Patterns

### Saving a Checkpoint During Training

```python
# In training loop
from vmoe.checkpoints import partitioned

# Save checkpoint periodically
partitioned.save_checkpoint(
    prefix=f'/path/to/checkpoint_{step}',
    tree=train_state,
    num_shards=None,  # Defaults to jax.process_count()
    overwrite=True,
    thread_pool=thread_pool,
    max_chunk_bytes=268_435_456,  # 256MB chunks
)
```

The checkpoint is saved as sharded files distributed across processes for efficient I/O.

**Sources:** [vmoe/checkpoints/partitioned.py:127-213]()

### Resuming Training from Checkpoint

```python
# Restore latest checkpoint
train_state = partitioned.restore_checkpoint(
    prefix=f'/path/to/checkpoint_{step}',
    tree=None,  # Returns state dict
    thread_pool=thread_pool,
)
```

**Sources:** [vmoe/checkpoints/partitioned.py:89-124]()

### Fine-tuning from ViT Checkpoint

```python
from vmoe.initialization import initialization

# Define transformation rules
rules = [
    # Copy encoder parameters
    (r'params/Transformer/encoder/(.*)', r'params/encoder/\1'),
    # Zoom positional embeddings to match new resolution
    (r'params/Transformer/posembed_input/pos_embedding',
     r'params/pos_embedding', 'vit_zoom'),
    # Drop unused parameters
    (r'params/pre_logits/.*', None),
]

# Initialize from ViT checkpoint
target = initialization.initialize_from_vit(
    target=train_state,
    filepath='/path/to/vit_checkpoint.npz',
    rules=rules,
    mesh=mesh,
    raise_if_target_unmatched=False,  # Keep unmatched target params
)
```

**Sources:** [vmoe/initialization/initialization.py:149-202](), [vmoe/initialization/rules.py:209-224]()

### Expanding Dense Model to MoE

```python
# Rules to expand dense MLP to multiple experts
rules = [
    # Stack dense layers into expert dimension
    (r'params/encoder/encoderblock_(\d+)/mlp/(Dense_\d+)/(kernel|bias)',
     r'params/encoder/encoderblock_\1/moe/\2/\3',
     'expand_tile', 0, 32),  # Expand and tile to 32 experts
    # Copy other parameters normally
    (r'params/encoder/(.*)', r'params/encoder/\1'),
]

target = initialization.initialize_from_vit(
    target=moe_train_state,
    filepath='/path/to/dense_checkpoint.npz',
    rules=rules,
    mesh=mesh,
)
```

This pattern is commonly used to initialize a sparse MoE model from a dense pre-trained model by replicating dense layer weights across all experts.

**Sources:** [vmoe/initialization/rules.py:159-168]()

## Multi-Process Coordination

The checkpoint system handles multi-process coordination automatically:

```mermaid
graph TB
    subgraph "Process 0"
        P0Write["Write shards 0, N, 2N, ..."]
        P0Index["Write .index file"]
    end
    
    subgraph "Process 1"
        P1Write["Write shards 1, N+1, 2N+1, ..."]
    end
    
    subgraph "Process K"
        PKWrite["Write shards K, N+K, 2N+K, ..."]
    end
    
    subgraph "Load Balancing"
        ChunkAssign["Assign chunks to shards<br/>Balance by bytes"]
        ProcessSelect["Each process handles<br/>shard % process_count == process_index"]
    end
    
    ChunkAssign --> ProcessSelect
    ProcessSelect --> P0Write
    ProcessSelect --> P1Write
    ProcessSelect --> PKWrite
    
    P0Write --> P0Index
```

**Diagram: Multi-Process Checkpoint Coordination**

Key properties:
- Each process writes only its assigned shards (determined by `shard_id % process_count`)
- Process 0 additionally writes the `.index` file
- Shards are load-balanced to contain roughly equal amounts of data
- Reading is similarly distributed: each process reads only needed shards

**Sources:** [vmoe/checkpoints/partitioned.py:171-186](), [vmoe/checkpoints/partitioned.py:292-330]()

## Data Types and Structures

### Core Types

The checkpoint system uses several custom data types defined in `vmoe.checkpoints.types`:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Slice` | Represents a 1D slice | `start: int`, `stop: int` |
| `SliceNd` | N-dimensional slice | `Tuple[Slice, ...]` |
| `IndexInfo` | Checkpoint index entry | `global_shape`, `global_slices`, `shards` |
| `ArrayChunks` | Container for array chunks | `chunks: Dict[int, List]`, `global_slices: Dict[int, List]` |
| `LazyArrayChunks` | Lazy chunk container | Similar to `ArrayChunks`, constructed during save |

**Sources:** [vmoe/checkpoints/types.py](), [vmoe/checkpoints/partitioned.py:55-66]()

### Version Management

Checkpoint versions are tracked using the `Version` enum:

```python
class Version(enum.Enum):
  UNKNOWN = None  # Old checkpoints before 2022/06/22
  V1 = '20220622'  # Current version
```

Different versions are handled by separate restore functions: `_restore_checkpoint_from_index_unknown()` and `_restore_checkpoint_from_index_v1()`.

**Sources:** [vmoe/checkpoints/partitioned.py:84-87](), [vmoe/checkpoints/partitioned.py:481-509]()

## Advanced Features

### Chunking Strategy

Large arrays are automatically chunked into smaller pieces (default 256MB per chunk) to:
1. Enable parallel writing across multiple checkpoint shards
2. Improve I/O performance by distributing large arrays
3. Facilitate concurrent reading during restoration

The chunking algorithm (`_split_slicend()`) divides arrays by trying divisors in increasing dimension order.

**Sources:** [vmoe/checkpoints/partitioned.py:549-580](), [vmoe/checkpoints/partitioned.py:259-289]()

### Concurrent Read Limits

During checkpoint restoration, the system limits concurrent memory usage via `max_concurrent_bytes` parameter (default 8GB). This prevents OOM errors when loading very large checkpoints.

**Sources:** [vmoe/checkpoints/partitioned.py:70-75](), [vmoe/checkpoints/partitioned.py:455-463]()

### Custom Serialization

The checkpoint system uses `msgpack` with custom type extensions for `Slice`, `SliceNd`, `ArrayChunks`, etc. This is handled by `vmoe.checkpoints.serialization`.

**Sources:** [vmoe/checkpoints/serialization.py]()

## Related Pages

For detailed information about specific subsystems:
- **Sharded checkpoint format and I/O**: See [Sharded Checkpoints](#6.1)
- **Initializing from different checkpoint formats**: See [Checkpoint Initialization](#6.2)  
- **Parameter transformation rules and transformations**: See [Parameter Mapping Rules](#6.3)
- **Distributed array partitioning concepts**: See [Mesh and Partitioning](#5.1)

---

