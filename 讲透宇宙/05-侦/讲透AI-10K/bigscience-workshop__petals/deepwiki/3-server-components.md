<!-- source: DeepWiki mcp.deepwiki.com · repo bigscience-workshop/petals · page 3 Server Components · fetched 2026-11-19 -->

# Server Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/cli/run_server.py](src/petals/cli/run_server.py)
- [src/petals/server/server.py](src/petals/server/server.py)

</details>



This page details the main components of a Petals server, which is responsible for hosting and serving model blocks in the distributed inference system. For information about the client components that connect to these servers, see [Client Components](#4).

The server components form the backbone of the Petals system, enabling large language models to be distributed across multiple machines. Each server hosts one or more blocks (layers) of a transformer model and collaborates with other servers to process inference and fine-tuning requests.

## Server Architecture Overview

The following diagram shows the key components that make up a Petals server:

```mermaid
graph TD
    subgraph "Petals Server"
        Server["Server Class"] -->|"Creates & manages"| ModuleContainer["ModuleContainer"]
        Server -->|"Selects blocks"| BlockSelection["Block Selection"]
        
        ModuleContainer -->|"Loads"| TransformerBackend["TransformerBackend"]
        ModuleContainer -->|"Starts"| ConnHandler["TransformerConnectionHandler"]
        ModuleContainer -->|"Uses"| MemoryCache["MemoryCache"]
        ModuleContainer -->|"Announces via"| DHTAnnouncer["ModuleAnnouncerThread"]
        
        TransformerBackend -->|"Executes"| ModelBlock["Model Block"]
        ConnHandler -->|"Handles"| RPCRequests["RPC Requests"]
        
        DHTAnnouncer -->|"Updates"| DHT["Distributed Hash Table"]
    end
```

Sources: [src/petals/server/server.py:45-429](), [src/petals/server/server.py:431-672]()

## Main Server Components

### Server Class

The `Server` class is the main entry point for running a Petals server. It is responsible for:

1. Initializing the DHT (Distributed Hash Table) connection
2. Determining which model blocks to serve
3. Creating and managing the `ModuleContainer`
4. Periodically checking the network balance and restarting with different blocks if necessary

```mermaid
flowchart TD
    RunServer["run_server.py"]-->|"Creates"| Server["Server"]
    Server-->|"1. Connects to"| DHT["DHT"]
    Server-->|"2. Selects"| Blocks["Model Blocks"]
    Server-->|"3. Creates"| ModuleContainer["ModuleContainer"]
    Server-->|"4. Monitors"| Balance["Network Balance"]
    Balance-->|"If imbalanced"| Restart["Restart ModuleContainer \nwith different blocks"]
```

Sources: [src/petals/server/server.py:45-429](), [src/petals/cli/run_server.py:19-231]()

### Block Selection

The server dynamically selects which blocks (layers) of the model to serve based on:

- The server's hardware capabilities (`num_blocks` parameter)
- The current distribution of blocks across the network (for load balancing)
- Explicit configuration (when `block_indices` is specified)

The server determines the optimal number of blocks to serve based on:
- Available GPU memory
- Model size
- Memory required for attention caching
- Memory needed for PEFT adapters (if used)

Sources: [src/petals/server/server.py:275-326](), [src/petals/server/server.py:403-418]()

### ModuleContainer

The `ModuleContainer` class manages the core functionality of serving model blocks:

1. Loading model blocks into memory
2. Converting blocks to appropriate format (quantization if specified)
3. Creating `TransformerBackend` instances for each block
4. Starting connection handlers to process requests
5. Announcing block availability to the DHT

```mermaid
classDiagram
    class ModuleContainer {
        +module_backends: Dict[str, TransformerBackend]
        +conn_handlers: List[TransformerConnectionHandler]
        +runtime: RuntimeWithDeduplicatedPools
        +dht_announcer: ModuleAnnouncerThread
        +create()
        +run()
        +run_in_background()
        +shutdown()
    }
    
    ModuleContainer --> TransformerBackend : manages
    ModuleContainer --> TransformerConnectionHandler : starts
    ModuleContainer --> RuntimeWithDeduplicatedPools : uses
    ModuleContainer --> ModuleAnnouncerThread : announces through
```

Sources: [src/petals/server/server.py:431-672]()

### Block Loading and Management

When a server starts, it:

1. Loads the model configuration from Hugging Face
2. Determines which blocks to serve based on hardware and network balance
3. Loads those blocks using `load_pretrained_block`
4. Optimizes the blocks with `convert_block` (handles quantization and tensor parallelism)
5. Creates `TransformerBackend` instances for each block

Memory consumption from blocks is carefully managed based on:
- Model architecture (hidden size, number of key-value groups)
- Data type (float32, float16, bfloat16)
- Quantization (None, Int8, NF4)
- Tensor parallelism configuration

Sources: [src/petals/server/server.py:484-533]()

## Memory Management

### Memory Cache

The `MemoryCache` system is crucial for efficient inference, particularly for autoregressive text generation. It:

1. Stores attention key/value pairs from previous steps
2. Allows for efficient processing of subsequential tokens
3. Manages memory allocation and deallocation
4. Enforces timeout policies when memory is exhausted

The cache size is configured through:
- `attn_cache_tokens`: Number of tokens that can be cached
- Cache size calculation: `2 * hidden_size * attn_cache_tokens / num_key_value_groups`

```mermaid
graph TD
    subgraph "Memory Management"
        Server["Server"] -->|"Allocates"| CacheMem["Cache Memory"]
        
        ModuleContainer -->|"Creates"| MemoryCache["MemoryCache"]
        
        TransformerBackend -->|"Uses"| MemoryCache
        ModelBlock -->|"Stores KV pairs in"| MemoryCache
        
        MemoryCache -->|"Manages"| CacheMem
    end
```

Sources: [src/petals/server/server.py:206-214](), [src/petals/server/server.py:466]()

## Connection Handling

### TransformerConnectionHandler

The `TransformerConnectionHandler` manages communication between clients and model blocks:

1. Receives inference and training requests
2. Routes requests to appropriate backends
3. Manages inference sessions and their state
4. Enforces timeouts and resource limits

Each server creates multiple handlers (controlled by `num_handlers` parameter) to process requests in parallel.

```mermaid
sequenceDiagram
    participant Client
    participant ConnectionHandler as "TransformerConnectionHandler"
    participant Backend as "TransformerBackend"
    participant MemCache as "MemoryCache"
    
    Client->>ConnectionHandler: RPC request
    ConnectionHandler->>Backend: Forward/Backward call
    Backend->>MemCache: Allocate/use cache
    Backend->>Backend: Process tensors
    Backend->>ConnectionHandler: Return result
    ConnectionHandler->>Client: RPC response
```

Sources: [src/petals/server/server.py:581-596]()

## DHT Integration and Announcement

### ModuleAnnouncerThread

The `ModuleAnnouncerThread` handles server participation in the network:

1. Periodically announces block availability to the DHT
2. Reports server status (online/joining/offline)
3. Shares performance metrics like throughput
4. Pings other servers to measure latency
5. Publishes model metadata to the network

This information is used by clients to discover available servers and optimize routing.

```mermaid
graph TD
    subgraph "DHT Integration"
        MAThread["ModuleAnnouncerThread"] -->|"Periodically announces"| DHT["Distributed Hash Table"]
        MAThread -->|"Reports"| ServerInfo["ServerInfo"]
        MAThread -->|"Measures"| Latency["Latency to other servers"]
        MAThread -->|"Publishes"| ModelInfo["ModelInfo"]
        
        ServerInfo -->|"Contains"| Status["Server Status"]
        ServerInfo -->|"Contains"| Throughput["Throughput"]
        ServerInfo -->|"Contains"| BlockRange["Block Range"]
        ServerInfo -->|"Contains"| CacheInfo["Cache Availability"]
    end
```

Sources: [src/petals/server/server.py:674-767]()

## Performance Optimization

The server implements several optimizations to maximize performance:

### Throughput Estimation

Servers report their estimated throughput (requests per second) to help clients make optimal routing decisions. This can be:
- Manually specified
- Automatically estimated based on hardware benchmarks
- Re-evaluated with the "eval" mode

Sources: [src/petals/server/server.py:234-266](), [src/petals/cli/run_server.py:108-115]()

### Runtime Optimization

The `RuntimeWithDeduplicatedPools` class optimizes resource usage by:
- Allowing multiple backends to share task pools
- Efficiently managing worker processes
- Handling batched requests

Sources: [src/petals/server/server.py:770-775]()

### Tensor Parallelism

For servers with multiple GPUs, the system supports tensor parallelism:
- Splitting model blocks across multiple devices
- Reducing per-GPU memory requirements
- Enabling efficient parallel computation

```mermaid
graph TD
    subgraph "Tensor Parallelism (Multiple GPUs)"
        Server -->|"Creates with"| TPDevices["tensor_parallel_devices"]
        TPDevices -->|"Splits blocks across"| GPU1["GPU 1"]
        TPDevices -->|"Splits blocks across"| GPU2["GPU 2"]
        TPDevices -->|"Splits blocks across"| GPUn["GPU n"]
        
        GPU1 ---|"Synchronized computation"| GPU2
        GPU2 ---|"Synchronized computation"| GPUn
    end
```

Sources: [src/petals/server/server.py:182-187](), [src/petals/cli/run_server.py:154-157]()

### Quantization

To reduce memory usage, servers can quantize model weights:
- Int8 quantization (from LLM.int8 paper)
- NF4 quantization (4-bit, from QLoRA paper)
- Automatically selected based on hardware (NF4 for CUDA, none for CPU)

Sources: [src/petals/server/server.py:189-192](), [src/petals/cli/run_server.py:150-153]()

## Configuration Parameters

The server can be configured with numerous parameters to optimize performance and resource usage:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_blocks` | Number of blocks to serve | Auto-determined based on GPU memory |
| `inference_max_length` | Maximum sequence length | 8192 for multi-query attention models, 2048 for others |
| `attn_cache_tokens` | Max tokens in attention cache | 16384 for multi-query attention models, 4096 for others |
| `torch_dtype` | Data type for computation | Auto (based on model) |
| `quant_type` | Quantization method | NF4 for CUDA, none for CPU |
| `num_handlers` | Connection handlers | 8 |
| `update_period` | DHT announcement frequency | 60 seconds |
| `balance_quality` | Rebalance threshold | 0.75 |

Sources: [src/petals/cli/run_server.py:20-167]()

## Server Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialize: "Server()"
    Initialize --> ChooseBlocks: "run()"
    ChooseBlocks --> CreateContainer: "ModuleContainer.create()"
    CreateContainer --> Ready: "ready.wait()"
    Ready --> Running: "Process requests"
    Running --> CheckBalance: "Every mean_balance_check_period"
    CheckBalance --> Running: "Balanced"
    CheckBalance --> ChooseBlocks: "Imbalanced"
    Running --> Shutdown: "shutdown()"
    Shutdown --> [*]
```

Sources: [src/petals/server/server.py:328-385](), [src/petals/server/server.py:420-428]()

## Integration with PEFT Adapters

Servers can load and serve PEFT (Parameter-Efficient Fine-Tuning) adapters:
- Supports LoRA adapters specified via the `adapters` parameter
- Adapters are loaded when blocks are initialized
- Memory requirements are calculated for adapters when determining `num_blocks`

Sources: [src/petals/server/server.py:306-316](), [src/petals/cli/run_server.py:164-165]()

This page has provided an overview of the server components in Petals. For more detailed information about specific aspects of server functionality, see the subsections on [Block Management](#3.1), [Memory Caching](#3.2), [Request Handling](#3.3), and [Performance Optimization](#3.4).

---

