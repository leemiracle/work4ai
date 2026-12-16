<!-- source: DeepWiki mcp.deepwiki.com · repo bigscience-workshop/petals · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/petals/cli/run_server.py](src/petals/cli/run_server.py)
- [src/petals/server/server.py](src/petals/server/server.py)

</details>



This document provides a comprehensive overview of the Petals distributed architecture, which enables large language models to run across multiple machines in a peer-to-peer fashion. It covers the server-side components, communication protocols, and key system workflows that enable distributed inference and fine-tuning of large language models. For information about client components, see [Client Components](#4). For details on the Distributed Hash Table, see [Distributed Hash Table](#2.1).

## Core Architecture Concept

Petals implements a distributed architecture for running large language models (LLMs) that would typically be too large to fit on a single consumer-grade GPU. It splits large transformer models into blocks that can be hosted on different machines, allowing multiple users to collaborate in running inference or fine-tuning.

```mermaid
flowchart TB
    subgraph "Client"
        ClientApp["Client Application"]
        ClientLib["AutoDistributedModelForCausalLM"]
    end

    subgraph "Distributed Network"
        DHT[("Distributed Hash Table\n(Peer Discovery)")]
        
        subgraph "Server 1"
            Server1["Server"]
            MC1["ModuleContainer"]
            Block1["Blocks 0-3"]
        end
        
        subgraph "Server 2"
            Server2["Server"]
            MC2["ModuleContainer"]
            Block2["Blocks 4-7"]
        end
        
        subgraph "Server 3"
            Server3["Server"]
            MC3["ModuleContainer"]
            Block3["Blocks 8-11"]
        end
    end
    
    ClientApp --> ClientLib
    ClientLib --> DHT
    DHT <--> Server1
    DHT <--> Server2
    DHT <--> Server3
    
    Server1 --> MC1 --> Block1
    Server2 --> MC2 --> Block2
    Server3 --> MC3 --> Block3
    
    ClientLib -.-> Server1
    ClientLib -.-> Server2
    ClientLib -.-> Server3
```

Sources: [src/petals/server/server.py:46-429](), [README.md:84-91]()

## Server Component Architecture

The server-side architecture of Petals consists of several key components that work together to serve transformer model blocks over the network. The primary classes are `Server` and `ModuleContainer`, which manage lifecycle, block selection, and request handling.

```mermaid
classDiagram
    class Server {
        +ModuleContainer module_container
        +DHT dht
        +ServerInfo server_info
        +run()
        +shutdown()
        -_choose_blocks()
        -_should_choose_other_blocks()
    }
    
    class ModuleContainer {
        +Dict module_backends
        +List conn_handlers
        +Runtime runtime
        +run()
        +shutdown()
        +is_healthy()
    }
    
    class TransformerBackend {
        +block
        +memory_cache
    }
    
    class TransformerConnectionHandler {
        +handle_inference_session()
        +handle_requests()
    }
    
    class MemoryCache {
        +allocate()
        +free()
    }
    
    class ModuleAnnouncerThread {
        +announce()
        +run()
    }
    
    Server --> ModuleContainer : creates
    ModuleContainer --> "1..*" TransformerConnectionHandler : manages
    ModuleContainer --> "1..*" TransformerBackend : contains
    ModuleContainer --> ModuleAnnouncerThread : uses
    TransformerBackend --> MemoryCache : uses
```

Sources: [src/petals/server/server.py:46-429](), [src/petals/server/server.py:431-676]()

### Server

The `Server` class is the main entry point for running a Petals server. It:

1. Initializes connection to the DHT for peer discovery
2. Determines which transformer blocks to serve
3. Creates and manages the `ModuleContainer`
4. Monitors the swarm balance and server health
5. Handles automatic block rebalancing based on network needs

The server can be started with the CLI tool `run_server.py` with various configuration options:

```bash
python -m petals.cli.run_server model_name_or_path
```

Key configuration options include:
- Number of blocks to serve
- Block indices for specific blocks
- Device selection (CUDA, MPS, CPU)
- Quantization type (for memory efficiency)
- Throughput configuration
- Memory cache size

Sources: [src/petals/server/server.py:46-429](), [src/petals/cli/run_server.py:19-235]()

### ModuleContainer

The `ModuleContainer` class manages the actual transformer blocks that a server hosts. It:

1. Loads model blocks from Hugging Face Hub or local storage
2. Creates `TransformerBackend` instances for each block
3. Manages connection handlers for client requests
4. Announces available blocks to the DHT
5. Handles session lifetime and request execution

```mermaid
sequenceDiagram
    participant Server
    participant ModuleContainer
    participant TransformerBackend
    participant DHT
    
    Server->>ModuleContainer: create(block_indices=[0,1,2])
    ModuleContainer->>DHT: announce blocks joining
    
    loop For each block index
        ModuleContainer->>TransformerBackend: load_pretrained_block()
        TransformerBackend->>TransformerBackend: convert_block()
    end
    
    ModuleContainer->>DHT: announce blocks online
    
    Note over ModuleContainer: Starts connection handlers
    
    Server->>ModuleContainer: is_healthy()
    alt If imbalanced or unhealthy
        Server->>ModuleContainer: shutdown()
        Server->>ModuleContainer: create() with new blocks
    end
```

Sources: [src/petals/server/server.py:431-676]()

### Memory Management

Petals uses a specialized memory management system to efficiently handle attention caches and model weights. The core components are:

1. **MemoryCache**: Manages memory allocation for attention key/value states between inference steps
2. **Block Quantization**: Optional quantization (INT8, NF4) to reduce memory footprint
3. **Tensor Parallelism**: Option to split blocks across multiple GPUs

Memory requirements are automatically calculated based on:
- Model hidden size
- Number of blocks
- Selected data type (e.g., float16, bfloat16, int8)
- Available GPU memory

The server estimates the maximum number of blocks it can serve based on available memory and reserves space for:
- Model weights
- Attention caches
- Autograd memory for backward passes

Sources: [src/petals/server/server.py:275-326]()

## Block Selection and Load Balancing

Petals implements a dynamic block selection algorithm to maintain an optimal distribution of model blocks across the swarm.

```mermaid
flowchart TD
    A["Server Startup"] --> B["Query DHT for current block distribution"]
    B --> C["Identify underserved blocks"]
    C --> D["Choose blocks to maximize swarm efficiency"]
    D --> E["Load selected blocks"]
    
    F["Periodic Balance Check"] --> G["Check swarm balance quality"]
    G --> H{"Is swarm imbalanced?"}
    H -- "Yes" --> I["Shutdown current blocks"]
    I --> B
    H -- "No" --> J["Continue serving current blocks"]
```

Key aspects of the load balancing system:

1. **Block Selection**: When a server starts, it queries the DHT to determine which blocks are underserved in the network
2. **Balance Quality**: A balance quality threshold (default 0.75) determines when rebalancing is triggered
3. **Dynamic Rebalancing**: Servers periodically check the swarm balance and may switch to serving different blocks
4. **Block Announcements**: Servers announce their blocks to the DHT for peer discovery

The balance quality represents the ratio of current swarm throughput to optimal throughput. A value of 0.75 means rebalancing is triggered when throughput falls below 75% of optimal.

Sources: [src/petals/server/server.py:404-419](), [src/petals/cli/run_server.py:143-148]()

## Connection Handling and Request Processing

Petals servers process several types of requests from clients through the `TransformerConnectionHandler` class:

| Request Type | Description |
|---|---|
| `forward` | Single forward pass through model blocks |
| `backward` | Backward pass for gradient computation |
| `inference_step` | Forward step with attention caching |
| `inference_session` | Multi-step inference session |

```mermaid
sequenceDiagram
    participant Client
    participant ConnectionHandler
    participant TransformerBackend
    participant MemoryCache
    
    Client->>ConnectionHandler: forward(hidden_states)
    ConnectionHandler->>TransformerBackend: forward(hidden_states)
    TransformerBackend->>MemoryCache: allocate()
    TransformerBackend->>TransformerBackend: process hidden states
    TransformerBackend->>Client: return outputs
    
    Client->>ConnectionHandler: start_inference_session()
    ConnectionHandler->>ConnectionHandler: create session
    
    loop For each inference step
        Client->>ConnectionHandler: inference_step(token_id, session_id)
        ConnectionHandler->>TransformerBackend: forward with cache
        TransformerBackend->>MemoryCache: retrieve cached states
        TransformerBackend->>MemoryCache: update cached states
        TransformerBackend->>Client: return next token
    end
    
    Client->>ConnectionHandler: terminate_session(session_id)
    ConnectionHandler->>MemoryCache: free session resources
```

Each connection handler operates in a separate process to maximize throughput and responsiveness. The server can be configured to run multiple connection handlers in parallel based on workload needs.

Sources: [src/petals/server/server.py:574-603]()

## Request Flow Through the System

The following diagram depicts the end-to-end flow of a request through the Petals system during inference:

```mermaid
flowchart LR
    Client["Client App\n(AutoDistributedModel)"] --> |1. Query for blocks| DHT

    subgraph "Server 1 (Blocks 0-2)"
        S1["Server"] --> MC1["ModuleContainer"]
        MC1 --> CH1["Connection\nHandlers"]
        CH1 --> TB1["TransformerBackend"]
        TB1 --> B1["Model Blocks"]
    end

    subgraph "Server 2 (Blocks 3-5)"
        S2["Server"] --> MC2["ModuleContainer"]
        MC2 --> CH2["Connection\nHandlers"]
        CH2 --> TB2["TransformerBackend"]
        TB2 --> B2["Model Blocks"]
    end

    DHT --> |2. Return block locations| Client
    Client --> |3. Send input to first block| CH1
    CH1 --> |4. Process through blocks 0-2| TB1
    TB1 --> |5. Return intermediate output| Client
    Client --> |6. Send intermediate output| CH2
    CH2 --> |7. Process through blocks 3-5| TB2
    TB2 --> |8. Return final output| Client
```

For inference sessions (e.g., chat), the client maintains connections with all necessary servers and passes activations sequentially through the model blocks, maintaining attention caches on each server for efficient token generation.

Sources: [src/petals/server/server.py:574-603](), [README.md:84-91]()

## System Lifecycle

The Petals server follows a specific lifecycle from startup to shutdown:

1. **Initialization**: Parse configuration, connect to DHT, determine hardware capabilities
2. **Block Selection**: Choose which model blocks to serve based on swarm balance
3. **Block Loading**: Load selected model blocks from Hugging Face Hub or local storage
4. **Announcement**: Announce available blocks to the DHT
5. **Request Handling**: Process forward/backward/inference requests from clients
6. **Monitoring**: Check server health and swarm balance periodically
7. **Rebalancing**: If needed, switch to serving different blocks
8. **Shutdown**: Gracefully terminate connections and free resources

```mermaid
stateDiagram-v2
    [*] --> Initializing: Server started
    Initializing --> Joining: Block selection
    Joining --> Online: Block loading complete
    Online --> Rebalancing: Swarm imbalanced
    Rebalancing --> Joining: Choose new blocks
    Online --> Offline: Shutdown requested
    Rebalancing --> Offline: Shutdown requested
    Offline --> [*]
```

The server state is tracked in the `ServerInfo` object and announced to the DHT, allowing clients to discover available and healthy servers.

Sources: [src/petals/server/server.py:328-385](), [src/petals/server/server.py:645-671]()

## Integration Points

Petals integrates with several external systems:

1. **Hugging Face Hub**: For downloading model weights and configuration
2. **PyTorch**: For tensor operations and GPU acceleration
3. **Hivemind**: For distributed communication and DHT implementation
4. **PEFT**: For Parameter-Efficient Fine-Tuning support

The server can also be configured to use:
- Custom model implementations
- Quantization libraries (for INT8/NF4 quantization)
- Tensor parallelism across multiple GPUs

Sources: [src/petals/server/server.py:46-196](), [src/petals/cli/run_server.py:150-154]()

## Configuration Parameters

The Petals server is highly configurable through command-line parameters or a configuration file. Key parameters include:

| Parameter | Description | Default |
|---|---|---|
| `num_blocks` | Number of blocks to serve | Based on available GPU memory |
| `block_indices` | Specific blocks to serve | Chosen dynamically |
| `torch_dtype` | Data type for calculations | auto (based on model) |
| `device` | Computing device | cuda if available, else cpu |
| `throughput` | Server throughput in RPS | auto (evaluated on first run) |
| `quant_type` | Weight quantization format | NF4 for CUDA, NONE otherwise |
| `update_period` | DHT announcement interval | 60 seconds |
| `attn_cache_tokens` | Maximum tokens in attention cache | 16384 or 4096 (model dependent) |
| `balance_quality` | Threshold for rebalancing | 0.75 |

These parameters allow tuning the server for different hardware capabilities and use cases.

Sources: [src/petals/cli/run_server.py:21-166]()

## Summary

The Petals server architecture enables distributed execution of large language models across multiple machines in a peer-to-peer network. Key features include:

1. **Distributed Execution**: Split models across multiple devices and servers
2. **Dynamic Load Balancing**: Automatic block selection based on network needs
3. **Efficient Memory Management**: Optimized attention caching and memory allocation
4. **Peer Discovery**: DHT-based server discovery and coordination
5. **API Compatibility**: Implements Hugging Face Transformers-compatible interfaces

This architecture allows running models that would be too large for a single consumer device, making powerful AI models accessible to a wider audience through collaborative computing.

---

