<!-- source: DeepWiki mcp.deepwiki.com · repo activeloopai/deeplake · page 7 Asynchronous Operations · fetched 2026-11-16 -->

# Asynchronous Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/deeplake/__init__.py](python/deeplake/__init__.py)
- [python/deeplake/__init__.pyi](python/deeplake/__init__.pyi)
- [python/deeplake/_tensorflow.py](python/deeplake/_tensorflow.py)
- [python/deeplake/_torch.py](python/deeplake/_torch.py)
- [python/deeplake/core.py](python/deeplake/core.py)
- [python/deeplake/core.pyi](python/deeplake/core.pyi)
- [python/deeplake/formats.py](python/deeplake/formats.py)
- [python/deeplake/formats.pyi](python/deeplake/formats.pyi)
- [python/deeplake/schemas.py](python/deeplake/schemas.py)
- [python/deeplake/schemas.pyi](python/deeplake/schemas.pyi)
- [python/deeplake/storage.py](python/deeplake/storage.py)
- [python/deeplake/storage.pyi](python/deeplake/storage.pyi)
- [python/deeplake/tql.pyi](python/deeplake/tql.pyi)
- [python/deeplake/types.py](python/deeplake/types.py)
- [python/deeplake/types.pyi](python/deeplake/types.pyi)

</details>



Deep Lake provides a comprehensive asynchronous operations system for non-blocking data access and manipulation in machine learning workflows. This system enables you to efficiently work with large datasets by allowing operations to run in the background while your application continues execution.

Asynchronous operations are particularly valuable when:
- Loading large datasets from cloud storage
- Processing data in parallel
- Integrating with ML frameworks that support asynchronous operations
- Building responsive applications that shouldn't block on I/O

## Core Components

The asynchronous operations system in Deep Lake is built around two key classes: `Future` and `FutureVoid`, which represent pending results of operations.

```mermaid
classDiagram
    class Future {
        +result() Any
        +is_completed() bool
        +__await__() Any
    }
    
    class FutureVoid {
        +wait() None
        +is_completed() bool
        +__await__() None
    }
    
    class deeplake {
        +open_async(path) Future
        +create_async(path) Future
        +query_async(query) Future
        +open_read_only_async(path) Future
    }
    
    class Column {
        +get_async(index) Future
        +set_async(index, value) FutureVoid
    }
    
    class Dataset {
        +commit_async() FutureVoid
    }
    
    class Tag {
        +open_async() Future
    }
    
    deeplake ..> Future : returns
    deeplake ..> FutureVoid : returns
    Column ..> Future : returns
    Column ..> FutureVoid : returns
    Dataset ..> FutureVoid : returns
    Tag ..> Future : returns
```

Sources: [python/deeplake/__init__.pyi:147-388](), [python/deeplake/__init__.py:55-56]()

### Future

The `Future` class represents an asynchronous operation that will eventually produce a result. It's returned by methods that need to return data, such as `open_async()` or `get_async()`.

Key methods:
- `result()`: Blocks until the operation completes and returns the result
- `is_completed()`: Checks if the operation has completed without blocking
- `__await__()`: Makes the Future compatible with Python's `async/await` syntax

### FutureVoid

The `FutureVoid` class represents an asynchronous operation that doesn't produce a meaningful return value (like saving or updating data). It's returned by methods like `commit_async()` or `set_async()`.

Key methods:
- `wait()`: Blocks until the operation completes
- `is_completed()`: Checks if the operation has completed without blocking
- `__await__()`: Makes the FutureVoid compatible with Python's `async/await` syntax

## Asynchronous API Methods

Deep Lake provides asynchronous versions of many key operations:

| Operation Type | Synchronous Method | Asynchronous Method | Return Type |
|----------------|-------------------|---------------------|-------------|
| Dataset Opening | `deeplake.open()` | `deeplake.open_async()` | `Future` |
| Dataset Creation | `deeplake.create()` | `deeplake.create_async()` | `Future` |
| Read-Only Opening | `deeplake.open_read_only()` | `deeplake.open_read_only_async()` | `Future` |
| TQL Querying | `deeplake.query()` | `deeplake.query_async()` | `Future` |
| Column Data Retrieval | `column[index]` | `column.get_async(index)` | `Future` |
| Column Data Update | `column[index] = value` | `column.set_async(index, value)` | `FutureVoid` |
| Dataset Commit | `dataset.commit()` | `dataset.commit_async()` | `FutureVoid` |
| Tag Opening | `tag.open()` | `tag.open_async()` | `Future` |

Sources: [python/deeplake/__init__.pyi:147-388](), [python/deeplake/__init__.pyi:656-735]()

## Execution Flow

The following diagram illustrates the asynchronous execution flow in Deep Lake:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "Deep Lake API"
    participant BG as "Background Processing"
    participant Storage as "Storage Layer"
    
    App->>API: Call async method (e.g. open_async)
    API-->>App: Return Future immediately
    API->>BG: Start operation in background
    Note over App: Continue execution
    BG->>Storage: Perform I/O operations
    
    App->>API: Check future.is_completed()
    API-->>App: Return completion status (false)
    Note over App: Do other work
    
    Storage-->>BG: Return operation result
    BG->>API: Store result in Future
    
    App->>API: future.result() or future.wait()
    API-->>App: Return completed result
```

Sources: [python/deeplake/__init__.pyi:147-388]()

## Usage Patterns

### Non-Blocking Operations

The primary benefit of async operations is non-blocking behavior:

```python
# Start loading dataset without blocking
future = deeplake.open_async("s3://mybucket/large-dataset")

# Do other work while dataset loads
prepare_model()
load_config()

# Get dataset when needed
ds = future.result()
```

### Status Checking

You can check operation status without blocking:

```python
future = deeplake.open_async("s3://mybucket/large-dataset")

if future.is_completed():
    # Dataset is ready
    ds = future.result()
else:
    # Do something else while waiting
    print("Dataset still loading...")
```

### Python Async/Await Integration

Deep Lake's async operations work with Python's native async/await syntax:

```python
async def load_and_process():
    # Await dataset loading
    ds = await deeplake.open_async("s3://mybucket/large-dataset")
    
    # Await data retrieval 
    batch = await ds["images"].get_async(slice(0, 32))
    
    # Process batch
    return process_batch(batch)
```

Sources: [python/deeplake/__init__.pyi:147-388]()

## Common Use Cases

### Parallel Dataset Loading

Load multiple datasets in parallel for ML training:

```mermaid
flowchart LR
    A["Application Code"] --> B1["open_async('train_data')"]
    A --> B2["open_async('val_data')"]
    A --> B3["open_async('test_data')"]
    
    B1 --> C1["Future(train_ds)"]
    B2 --> C2["Future(val_ds)"]
    B3 --> C3["Future(test_ds)"]
    
    A --> D["prepare_model()"]
    
    C1 --> E["train_ds = future1.result()"]
    C2 --> F["val_ds = future2.result()"]
    C3 --> G["test_ds = future3.result()"]
    
    E --> H["Begin Training"]
    F --> H
    G --> H
    D --> H
```

### Asynchronous Data Retrieval

Retrieve batches of data asynchronously for training:

```python
# Start retrieving multiple batches concurrently
futures = []
for i in range(0, len(ds), batch_size):
    futures.append(ds["images"].get_async(slice(i, i + batch_size)))

# Process each batch as it becomes available
for future in futures:
    batch = future.result()
    process_batch(batch)
```

### TQL Query Optimization

Run complex TQL queries without blocking:

```python
# Start vector similarity search
future = deeplake.query_async("""
    SELECT * FROM "s3://embeddings"
    ORDER BY COSINE_SIMILARITY(vector, ARRAY[0.1, 0.2, 0.3]) DESC
    LIMIT 100
""")

# Continue with other tasks
prepare_model()

# Get results when needed
results = future.result()
```

Sources: [python/deeplake/__init__.pyi:656-735]()

## Best Practices

When working with Deep Lake's asynchronous operations:

1. **Use for I/O-bound operations**: Async methods provide the most benefit for operations that involve reading from or writing to storage.

2. **Limit concurrent operations**: While parallel operations improve throughput, too many concurrent operations can overwhelm system resources. Consider your hardware limitations.

3. **Check completion status**: Use `is_completed()` before calling `result()` or `wait()` if you want to avoid blocking.

4. **Handle exceptions properly**: Async operations can fail. When calling `result()` or `wait()`, be prepared to catch exceptions that might have occurred during the operation.

5. **Consider memory usage**: When loading multiple large datasets in parallel, be mindful of memory consumption.

## Performance Considerations

Asynchronous operations in Deep Lake can significantly improve performance in the following scenarios:

- **Cloud storage access**: Reduce latency when working with remote datasets by overlapping I/O operations with computation.
  
- **Batch processing**: Load the next batch while processing the current one to keep your ML pipeline fully utilized.
  
- **Multi-dataset operations**: Load or query multiple datasets in parallel rather than sequentially.

- **Large TQL queries**: Run complex queries in the background without blocking your application.

Sources: [python/deeplake/__init__.pyi:147-388](), [python/deeplake/__init__.pyi:656-735]()

## Relationship to Storage System

Deep Lake's async operations work closely with the storage layer to optimize I/O operations:

```mermaid
graph TD
    App["Client Application"]
    DeepLake["Deep Lake Core"]
    Future["Future/FutureVoid"]
    AsyncMethods["Async API Methods"]
    Storage["Storage Layer"]
    
    App --> |"Calls"| AsyncMethods
    AsyncMethods --> |"Returns"| Future
    AsyncMethods --> |"Initiates I/O"| Storage
    Storage --> |"Completes I/O"| Future
    App --> |"Gets result"| Future
    
    subgraph "Storage Backends"
        S3["AWS S3"]
        GCS["Google Cloud Storage"]
        Local["Local Storage"]
        Azure["Azure Blob Storage"]
        Memory["In-Memory"]
    end
    
    Storage --> S3
    Storage --> GCS
    Storage --> Local
    Storage --> Azure
    Storage --> Memory
```

Sources: [python/deeplake/__init__.pyi:147-388](), [python/deeplake/storage.pyi:1-62]()

## Related Systems

- For information about the storage system that async operations interact with, see [Storage System](#2.1)
- For details on how to query data asynchronously, see [Tensor Query Language (TQL)](#5)
- For information about integration with ML frameworks, see [Deep Learning Integrations](#6)

---

