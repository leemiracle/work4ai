<!-- source: DeepWiki mcp.deepwiki.com · repo hyunwoongko/nanoRLHF · page 2 nanosets: Zero-Copy Data Handling · fetched 2026-12-07 -->

# nanosets: Zero-Copy Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/nanosets/api.py](nanorlhf/nanosets/api.py)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)

</details>



## Purpose and Scope

The `nanosets` module is the data infrastructure layer of nanoRLHF, providing an Arrow-inspired columnar dataset library focused on zero-copy operations and efficient data representation. This module enables fast, memory-efficient loading and manipulation of training data for supervised fine-tuning and reinforcement learning workflows.

**Scope of this page:** This page introduces the high-level architecture, core concepts, and primary components of nanosets. For detailed information on specific subsystems, see:
- Array type system and validity tracking: [Columnar Array System](#2.1)
- Binary serialization and memory-mapping: [IPC Serialization Format](#2.2)
- High-level Dataset API and file I/O: [Dataset API and I/O](#2.3)

**Sources:** [README.md:40-46](), [nanorlhf/nanosets/api.py:1-580]()

## Core Concepts

### Zero-Copy Data Access

Zero-copy refers to accessing data without duplicating underlying memory buffers. Traditional row-oriented Python structures (lists of dictionaries) require constructing new objects for each access. In contrast, nanosets stores data in contiguous memory buffers that can be shared across operations through slicing and pointer manipulation.

**Key benefits:**
- **Memory efficiency**: Multiple views of the same data share underlying buffers
- **Speed**: Eliminates allocation and copying overhead during slicing and batching
- **Memory-mapping**: `.nano` files can be loaded via `mmap`, loading data on-demand without reading entire files into RAM

### Columnar Storage

Instead of storing data as rows (list of dicts), nanosets stores data as columns (arrays). Each column is a typed array containing values for all rows. This organization enables:

- **Cache-friendly access patterns**: Operations on a single column (e.g., filtering by value) access contiguous memory
- **Type-specific optimizations**: Each column has a known type with specialized storage (e.g., null bitmaps for validity tracking)
- **Efficient batching**: RecordBatches represent contiguous slices of columns without reconstructing row objects

### The .nano IPC Format

The `.nano` format is a binary serialization format that stores columnar data with a JSON metadata header and raw buffer sections. Files can be memory-mapped for zero-copy loading. This format is similar in spirit to Apache Arrow's IPC format (`.arrow` files).

**Sources:** [README.md:93-99](), [nanorlhf/nanosets/io/ipc.py:5-6]()

## Architecture Overview

The following diagram shows how the main components of nanosets relate to each other:

```mermaid
graph TB
    subgraph "User-Facing API"
        Dataset["<b>Dataset</b><br/>api.py<br/>High-level operations:<br/>map, filter, shuffle"]
        load_dataset["<b>load_dataset()</b><br/>api.py:487-576<br/>Entry point for loading data"]
    end
    
    subgraph "Columnar Storage Layer"
        Table["<b>Table</b><br/>table/table.py<br/>Collection of RecordBatches<br/>Schema + batches[]"]
        RecordBatch["<b>RecordBatch</b><br/>table/record_batch.py<br/>Single batch of rows<br/>Schema + columns[]"]
    end
    
    subgraph "Array Type System"
        Arrays["<b>Array Types</b><br/>array/ directory<br/>PrimitiveArray, StringArray<br/>ListArray, StructArray, TensorArray"]
        Bitmap["<b>Bitmap</b><br/>array/bitmap.py<br/>Validity tracking"]
        Buffer["<b>Buffer</b><br/>core/buffer.py<br/>Zero-copy memory"]
    end
    
    subgraph "Serialization Layer"
        IPC["<b>IPC Format</b><br/>io/ipc.py<br/>read_table()<br/>write_table()"]
        JSON["<b>JSON I/O</b><br/>io/json_io.py<br/>from_json(), to_json()<br/>from_jsonl(), to_jsonl()"]
    end
    
    Dataset --> Table
    load_dataset --> JSON
    load_dataset --> IPC
    JSON --> Table
    IPC --> Table
    Table --> RecordBatch
    RecordBatch --> Arrays
    Arrays --> Bitmap
    Arrays --> Buffer
```

**Sources:** [nanorlhf/nanosets/api.py:12-46](), [nanorlhf/nanosets/io/json_io.py:1-219]()

## Data Representation: Row-Oriented to Columnar

The following diagram illustrates how nanosets converts row-oriented data (Python dicts) into columnar storage:

```mermaid
graph LR
    subgraph "Row-Oriented Input"
        Rows["[<br/>&nbsp;&nbsp;{id: 1, name: 'Alice', score: 95},<br/>&nbsp;&nbsp;{id: 2, name: 'Bob', score: 87},<br/>&nbsp;&nbsp;{id: 3, name: 'Carol', score: 92}<br/>]"]
    end
    
    subgraph "Conversion Process"
        FromList["<b>RecordBatch.from_list()</b><br/>or Table.from_list()<br/>record_batch.py:40-71<br/>table.py:41-73"]
    end
    
    subgraph "Columnar Storage"
        Schema["<b>Schema</b><br/>[<br/>&nbsp;&nbsp;(id, Int64),<br/>&nbsp;&nbsp;(name, String),<br/>&nbsp;&nbsp;(score, Int64)<br/>]"]
        Col1["<b>PrimitiveArray[Int64]</b><br/>Buffer: [1, 2, 3]<br/>Bitmap: [1, 1, 1]"]
        Col2["<b>StringArray</b><br/>Buffer: 'AliceBobCarol'<br/>Offsets: [0, 5, 8, 13]<br/>Bitmap: [1, 1, 1]"]
        Col3["<b>PrimitiveArray[Int64]</b><br/>Buffer: [95, 87, 92]<br/>Bitmap: [1, 1, 1]"]
        
        Schema --> Col1
        Schema --> Col2
        Schema --> Col3
    end
    
    Rows --> FromList
    FromList --> Schema
```

**Sources:** [nanorlhf/nanosets/table/record_batch.py:40-71](), [nanorlhf/nanosets/table/table.py:41-73]()

## Key Components

### Dataset Class

The `Dataset` class ([api.py:12-485]()) is the primary user-facing interface. It wraps a `Table` and provides convenience methods common in dataset workflows.

**Core operations:**
- **Indexing**: `dataset[i]` returns row as dict, `dataset[slice]` returns list of dicts ([api.py:48-90]())
- **Selection**: `select(indices)` creates subset by row indices ([api.py:281-303]())
- **Transformation**: `map(fn)` applies function to rows ([api.py:334-421]())
- **Filtering**: `filter(predicate)` removes rows ([api.py:423-484]())
- **Shuffling**: `shuffle(seed)` permutes rows ([api.py:305-332]())
- **Column operations**: `select_columns()`, `remove_columns()` ([api.py:228-279]())

**Example usage:**
```python
# Load dataset
ds = load_dataset("train.jsonl", batch_size=1024)

# Filter and transform
ds = ds.filter(lambda r: r["score"] > 80)
ds = ds.map(lambda r: {"text": r["prompt"] + r["response"]})

# Save in zero-copy format
ds.save_to_disk("processed.nano")
```

**Sources:** [nanorlhf/nanosets/api.py:12-485]()

### Table Class

The `Table` class represents a collection of `RecordBatch` objects sharing the same schema. It provides the core columnar container functionality.

**Key methods:**
- `from_list(rows, batch_size=...)`: Convert row-oriented data to columnar form ([table/table.py:41-73]())
- `from_batches(batches)`: Construct from RecordBatch list ([table/table.py:75-106]())
- `concat(tables)`: Concatenate multiple tables ([table/table.py:108-137]())
- `take(indices)`: Select rows by index ([table/table.py:184-232]())
- `select(column_names)`: Select columns by name ([table/table.py:139-159]())
- `to_list()`: Materialize to row dicts ([table/table.py:161-182]())

**Properties:**
- `schema`: Column names and types
- `batches`: List of `RecordBatch` objects
- `length`: Total row count

**Sources:** [nanorlhf/nanosets/table/table.py]()

### RecordBatch Class

A `RecordBatch` ([table/record_batch.py]()) represents a single contiguous batch of rows in columnar form. It consists of a schema and a list of column arrays.

**Key methods:**
- `from_list(rows)`: Build batch from row dicts ([table/record_batch.py:40-71]())
- `to_list()`: Convert to row dicts ([table/record_batch.py:73-91]())
- `slice(offset, length)`: Zero-copy slice ([table/record_batch.py:93-116]())
- `take(indices)`: Select specific rows ([table/record_batch.py:118-141]())

**Zero-copy operations:**
- `slice()` creates a new RecordBatch that shares underlying buffers with the original
- Slicing delegates to each column array's slice method, which uses buffer slicing

**Sources:** [nanorlhf/nanosets/table/record_batch.py]()

### Array Type System

nanosets implements a hierarchy of typed array classes, each optimized for specific data types. The array system provides the foundation for columnar storage with validity tracking.

**Core array types:**

| Array Type | Purpose | Key Features |
|------------|---------|--------------|
| `PrimitiveArray` | Fixed-size numeric types | int8/16/32/64, float32/64, bool |
| `StringArray` | Variable-length UTF-8 strings | Offset buffer for string boundaries |
| `ListArray` | Variable-length lists | Nested array with offset buffer |
| `StructArray` | Record types (dicts) | Named fields, each a child array |
| `TensorArray` | Multi-dimensional arrays | Shape metadata + flattened data buffer |

All arrays include a `Bitmap` for tracking null/valid values at each position.

**For detailed array implementation:** See [Columnar Array System](#2.1)

**Sources:** [nanorlhf/nanosets/api.py:1-10]() (imports), README documentation

### Buffer and Zero-Copy Mechanics

The `Buffer` class ([core/buffer.py]()) wraps contiguous memory (bytes, bytearray, memoryview) and supports zero-copy slicing.

**Key operations:**
- `slice(offset, length)`: Create view of buffer subset without copying
- Memory-mapped files via `mmap.mmap` for on-demand loading
- Int32 packing/unpacking for offset arrays ([utils.py:40-85]())

**Zero-copy guarantee:**
- Slicing a buffer creates a new `Buffer` that shares the same underlying memory
- Array slicing delegates to buffer slicing, preserving zero-copy semantics
- RecordBatch and Table slicing compose zero-copy operations across all columns

**Sources:** [nanorlhf/nanosets/core/buffer.py](), [nanorlhf/nanosets/utils.py:40-85]()

## I/O and Serialization

### The .nano IPC Format

The `.nano` format is a custom binary serialization format that enables zero-copy loading via memory-mapping. The format consists of:

1. **JSON Header**: Schema metadata, buffer offsets, and array structure
2. **Raw Buffers**: Contiguous binary data for all arrays

**Key functions:**
- `write_table(fp, table)`: Serialize Table to binary format ([io/ipc.py:5]())
- `read_table(path)`: Load Table from file, optionally using mmap ([io/ipc.py:5]())

**Usage:**
```python
# Save
with open("data.nano", "wb") as f:
    write_table(f, table)

# Load (supports mmap for zero-copy)
table = read_table("data.nano")
```

**For detailed IPC format specification:** See [IPC Serialization Format](#2.2)

**Sources:** [nanorlhf/nanosets/io/ipc.py:5-6](), [nanorlhf/nanosets/api.py:154-177]()

### JSON and JSONL I/O

nanosets supports row-oriented JSON formats for interoperability:

**Functions:**
- `from_json(path, batch_size)`: Load JSON array into Table ([io/json_io.py:149-181]())
- `from_jsonl(path, batch_size)`: Load JSON Lines into Table ([io/json_io.py:184-219]())
- `to_json(fp, obj, indent)`: Write Table as JSON array ([io/json_io.py:81-114]())
- `to_jsonl(fp, obj)`: Write Table as JSON Lines ([io/json_io.py:117-146]())

**Format notes:**
- JSON uses single array at root: `[{...}, {...}]`
- JSONL uses one JSON object per line (streaming-friendly)
- Both formats materialize rows during conversion (not zero-copy)

**Sources:** [nanorlhf/nanosets/io/json_io.py:1-219]()

### load_dataset Function

The `load_dataset()` function ([api.py:487-576]()) provides a unified entry point for loading data from multiple formats:

```python
def load_dataset(
    data_files: Union[str, List[str]],
    batch_size: Optional[int] = DEFAULT_BATCH_SIZE,
) -> Dataset
```

**Supported formats (auto-detected by extension):**
- `.json` → `from_json()`
- `.jsonl` / `.ndjson` → `from_jsonl()`
- `.nano` → `read_table()`

**Multi-file support:**
- Accepts single path or list of paths
- Concatenates multiple files via `Table.concat()`

**Usage:**
```python
# Single file
ds = load_dataset("train.jsonl")

# Multiple files (concatenated)
ds = load_dataset(["part1.nano", "part2.nano", "part3.nano"])
```

**Sources:** [nanorlhf/nanosets/api.py:487-579]()

## Usage Patterns

### Data Preparation Pipeline

The typical workflow for preparing training data:

```mermaid
graph LR
    Raw["Raw Data<br/>(JSONL)"]
    Load["<b>load_dataset()</b><br/>from_jsonl()"]
    Transform["<b>Dataset Operations</b><br/>map(), filter()<br/>shuffle()"]
    Save["<b>save_to_disk()</b><br/>write_table()"]
    Final[".nano File<br/>(zero-copy)"]
    
    Raw --> Load
    Load --> Transform
    Transform --> Save
    Save --> Final
```

**Example from nanoRLHF:**
```python
# Load raw JSONL
ds = load_dataset("NuminaMath-CoT.jsonl")

# Transform: tokenize and pack sequences
ds = ds.map(lambda row: tokenize_and_pack(row), batched=True)

# Shuffle for training
ds = ds.shuffle(seed=42)

# Save as .nano for fast loading during training
ds.save_to_disk("train.nano")
```

**Sources:** [README.md:93-99](), [nanorlhf/nanosets/api.py:334-421]()

### Training Data Loading

During training, datasets are loaded from `.nano` format for efficient access:

```python
# Load from disk (uses mmap for zero-copy)
train_ds = load_dataset("train.nano")
val_ds = load_dataset("val.nano")

# Select columns needed for training
train_ds = train_ds.select_columns(["input_ids", "loss_mask", "position_ids"])

# Access via DataLoader (converts to tensors)
for batch in DataLoader(train_ds, batch_size=256):
    # batch contains RecordBatch with zero-copy arrays
    input_ids = torch.from_numpy(batch["input_ids"])
```

**Key benefits:**
- `.nano` files support memory-mapping for large datasets
- Columnar layout enables efficient column selection
- Zero-copy slicing in `RecordBatch.slice()` for batch iteration

**Sources:** [nanorlhf/nanosets/api.py:487-576](), README training workflow

### Batch Size Configuration

The `batch_size` parameter controls how rows are grouped into RecordBatches:

**Default value:** `DEFAULT_BATCH_SIZE = 1000` ([utils.py:8]())

**Where it applies:**
- `Dataset.from_list(batch_size=...)`: Controls RecordBatch granularity
- `load_dataset(batch_size=...)`: Used by JSON/JSONL loaders
- `Table.from_list(batch_size=...)`: Splits rows into multiple batches

**Trade-offs:**
- **Larger batches**: Fewer RecordBatches, less overhead, more memory per batch
- **Smaller batches**: More fine-grained access, potentially more iteration overhead

**Sources:** [nanorlhf/nanosets/utils.py:8](), [nanorlhf/nanosets/api.py:120-152]()

## Integration with nanoRLHF

nanosets serves as the data foundation for the entire RLHF training pipeline:

**SFT Training:**
- Dataset preparation: `prepare_sft_data.sh` converts JSONL to `.nano` ([README.md:93-99]())
- `SFTDataset` wraps nanosets Dataset for PyTorch DataLoader
- Zero-copy loading reduces data loading bottleneck

**RL Training:**
- Dataset preparation: `prepare_rl_data.sh` converts prompts to `.nano` ([README.md:138-145]())
- `RLDataset` provides batches to rollout generation
- Efficient column selection (only prompts needed for rollout)

**For complete training workflows:** See [Complete Training Workflows](#8)

**Sources:** [README.md:93-145](), architecture diagrams

---

