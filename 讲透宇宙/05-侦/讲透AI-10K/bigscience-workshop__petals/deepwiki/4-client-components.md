<!-- source: DeepWiki mcp.deepwiki.com · repo bigscience-workshop/petals · page 4 Client Components · fetched 2026-11-19 -->

# Client Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/petals/client/__init__.py](src/petals/client/__init__.py)
- [src/petals/client/inference_session.py](src/petals/client/inference_session.py)
- [src/petals/client/remote_forward_backward.py](src/petals/client/remote_forward_backward.py)
- [src/petals/client/remote_sequential.py](src/petals/client/remote_sequential.py)
- [src/petals/client/routing/__init__.py](src/petals/client/routing/__init__.py)
- [src/petals/client/sequential_autograd.py](src/petals/client/sequential_autograd.py)
- [src/petals/dht_utils.py](src/petals/dht_utils.py)

</details>



The Client Components in Petals provide the interface and functionality that allow applications to interact with distributed language models running across the network. This page documents the client-side architecture, which manages connections to remote servers, orchestrates distributed model execution, and presents a PyTorch-compatible API to developers.

For server-side implementation details, see [Server Components](#3).

## Overview of Client Architecture

The Petals client architecture is designed to make distributed inference and training feel like working with a regular Hugging Face Transformers model. It abstracts away the complexities of distributed execution, routing, and fault tolerance while maintaining compatibility with the PyTorch ecosystem.

```mermaid
graph TD
    subgraph "Client Components"
        RemoteSeq["RemoteSequential"] -->|"Uses"| SeqManager["RemoteSequenceManager"]
        RemoteSeq -->|"Creates"| InfSession["InferenceSession"]
        InfSession -->|"Creates"| ServerSessions["_ServerInferenceSession(s)"]
        
        SeqManager -->|"Discovers servers"| DHT["Distributed Hash Table"]
        SeqManager -->|"Manages"| RoutingInfo["RemoteSpanInfo"]
        
        ServerSessions -->|"Makes RPC calls"| RemoteFB["Remote Forward/Backward"]
        
        RemoteSeq -->|"Uses for training"| SeqAutograd["_RemoteSequentialAutogradFunction"]
        SeqAutograd -->|"Distributes work"| SeqForward["sequential_forward"]
        SeqAutograd -->|"Distributes work"| SeqBackward["sequential_backward"]
    end
    
    subgraph "Server Network"
        DHT --- Servers["Petals Servers"]
        ServerSessions -->|"Communicates with"| Servers
        RemoteFB -->|"Calls RPCs on"| Servers
    end
```

Sources: [src/petals/client/remote_sequential.py:20-112](), [src/petals/client/inference_session.py:26-220]()

## Key Components and Their Relationships

The client architecture consists of several interconnected components that work together to provide a seamless interface to distributed language models:

```mermaid
classDiagram
    class RemoteSequential {
        +sequence_manager
        +active_session
        +forward()
        +inference_session()
        +use_session()
    }
    
    class RemoteSequenceManager {
        +block_uids
        +make_sequence()
        +get_request_metadata()
        +on_request_success()
        +on_request_failure()
    }
    
    class InferenceSession {
        +num_blocks
        +position
        +step()
        +close()
    }
    
    class _ServerInferenceSession {
        +session_id
        +span
        +uid
        +position
        +step()
        +close()
    }
    
    class _RemoteSequentialAutogradFunction {
        +forward()
        +backward()
    }
    
    RemoteSequential --> RemoteSequenceManager : manages
    RemoteSequential --> InferenceSession : creates
    InferenceSession --> _ServerInferenceSession : creates
    RemoteSequential ..> _RemoteSequentialAutogradFunction : uses for training
```

Sources: [src/petals/client/remote_sequential.py:20-112](), [src/petals/client/inference_session.py:26-220](), [src/petals/client/sequential_autograd.py:223-277]()

## RemoteSequential: Main Interface

The `RemoteSequential` class serves as the primary interface for clients interacting with distributed language models. It mimics the behavior of PyTorch's `nn.Sequential` but operates on remote model blocks.

### Initialization and Configuration

`RemoteSequential` is initialized with a `ClientConfig` and optionally a custom `RemoteSequenceManager`. If no sequence manager is provided, it creates one based on the configuration.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant RemoteSeq as "RemoteSequential"
    participant SeqManager as "RemoteSequenceManager"
    participant DHT as "Distributed Hash Table"
    
    Client->>RemoteSeq: "__init__(config, ...)"
    alt Custom sequence_manager provided
        RemoteSeq->>RemoteSeq: Use provided sequence_manager
    else No custom sequence_manager
        RemoteSeq->>RemoteSeq: Generate block_uids from config
        RemoteSeq->>SeqManager: "Create new(config, block_uids, dht, ...)"
        SeqManager->>DHT: Connect
    end
    Client->>RemoteSeq: "forward(inputs, prompts)"
    alt active_session exists
        RemoteSeq->>RemoteSeq: "active_session.step(inputs, prompts)"
    else No active session
        RemoteSeq->>RemoteSeq: "_RemoteSequentialAutogradFunction.apply()"
    end
```

Sources: [src/petals/client/remote_sequential.py:20-49]()

### Forward Pass and Sessions

`RemoteSequential` supports two modes of operation:
1. **Default mode**: Uses `_RemoteSequentialAutogradFunction` for regular forward/backward passes
2. **Session mode**: Uses an `InferenceSession` for multi-step inference (useful for text generation)

The session mode is activated using context managers:

```python
with model.inference_session(max_length=512):
    outputs = model(inputs)  # Uses InferenceSession internally
```

Sources: [src/petals/client/remote_sequential.py:52-95]()

## InferenceSession: Managing Multi-Step Inference

The `InferenceSession` class manages multi-step inference across a sequence of remote transformer blocks. It provides fault tolerance and handles server failures transparently.

### Session Structure and Operation

```mermaid
graph TD
    subgraph "InferenceSession"
        Step["step()"] --> UpdateSeq["_update_sequence()"]
        UpdateSeq --> MakeSeq["sequence_manager.make_sequence()"]
        UpdateSeq --> EnterSessions["_enter_server_sessions()"]
        Step --> ServerStep["server_session.step()"]
    end
    
    subgraph "For each server in path"
        ServerSession["_ServerInferenceSession"] --> RPC["RPC inference"]
        ServerSession --> Cache["Maintains history & position"]
    end
    
    Step -->|"Input tensor"| ServerSession
    ServerSession -->|"Output tensor"| Step
```

Sources: [src/petals/client/inference_session.py:220-414]()

### Key Features of InferenceSession

1. **Fault Tolerance**: Automatically retries on server failures
2. **Position Tracking**: Maintains a consistent position across all servers
3. **Caching**: Servers maintain attention caches for efficient processing
4. **Server-to-Server Communication**: Optionally enables direct server-to-server communication

The session creates a series of `_ServerInferenceSession` instances, each managing the connection to a specific server that hosts one or more model blocks.

Sources: [src/petals/client/inference_session.py:284-362]()

## _ServerInferenceSession: Server-Specific Connection

Each `_ServerInferenceSession` represents a connection to a specific server hosting a span of model blocks. It handles:

1. Creating and maintaining an RPC connection
2. Sending input tensors to the server
3. Receiving output tensors
4. Managing server-side caching

```mermaid
sequenceDiagram
    participant InfSession as "InferenceSession"
    participant ServerSession as "_ServerInferenceSession"
    participant Server as "Petals Server"
    
    InfSession->>ServerSession: "create(span, uid, ...)"
    ServerSession->>Server: "stub.rpc_inference()"
    ServerSession-->>InfSession: Return session
    
    InfSession->>ServerSession: "step(inputs, prompts, hypo_ids)"
    ServerSession->>ServerSession: Update history
    ServerSession->>ServerSession: Serialize inputs
    ServerSession->>Server: Send request
    Server-->>ServerSession: Return outputs
    ServerSession->>ServerSession: Update position
    ServerSession-->>InfSession: Return outputs
```

Sources: [src/petals/client/inference_session.py:26-218]()

## Distributed Autograd Function

For training and single-pass inference, Petals uses `_RemoteSequentialAutogradFunction`, a custom PyTorch autograd function that:

1. Splits input data into batches for efficient processing
2. Performs parallel forward passes across servers
3. Handles gradient propagation during backward passes

```mermaid
graph TD
    subgraph "Forward Pass"
        Forward["forward()"] --> SplitBatches["Split into batches"]
        SplitBatches --> GatherForward["_gather_forward()"]
        GatherForward --> ParForward["Parallel sequential_forward()"]
        ParForward --> CatOutputs["Concatenate outputs"]
    end
    
    subgraph "Backward Pass"
        Backward["backward()"] --> SplitGrads["Split gradients"]
        SplitGrads --> GatherBackward["_gather_backward()"]
        GatherBackward --> ParBackward["Parallel sequential_backward()"]
        ParBackward --> CatGrads["Concatenate gradients"]
    end
```

Sources: [src/petals/client/sequential_autograd.py:223-277]()

### Sequential Forward and Backward

The `sequential_forward` and `sequential_backward` functions manage distributed execution across servers:

1. Construct a routing path using `make_sequence()`
2. Execute forward/backward passes on each server
3. Handle server failures with retries and rerouting

These functions ensure fault tolerance by reconstructing paths when servers fail.

Sources: [src/petals/client/sequential_autograd.py:26-196]()

## Remote Forward and Backward Calls

At the lowest level, the client components use RPC calls to execute operations on remote servers:

```mermaid
flowchart TD
    subgraph "Remote Function Calls"
        RunForward["run_remote_forward()"] --> SerializeF["Serialize tensors"]
        SerializeF --> SizeCheck["Check payload size"]
        SizeCheck --> ForwardChoice{"Size > threshold?"}
        ForwardChoice -->|"Yes"| StreamF["_forward_stream()"]
        ForwardChoice -->|"No"| UnaryF["_forward_unary()"]
        
        RunBackward["run_remote_backward()"] --> SerializeB["Serialize tensors"]
        SerializeB --> SizeCheckB["Check payload size"]
        SizeCheckB --> BackwardChoice{"Size > threshold?"}
        BackwardChoice -->|"Yes"| StreamB["_backward_stream()"]
        BackwardChoice -->|"No"| UnaryB["_backward_unary()"]
    end
    
    UnaryF -->|"RPC call"| ServerF["Server rpc_forward"]
    StreamF -->|"Streaming RPC"| ServerF
    
    UnaryB -->|"RPC call"| ServerB["Server rpc_backward"]
    StreamB -->|"Streaming RPC"| ServerB
```

Sources: [src/petals/client/remote_forward_backward.py:67-149]()

### Adaptive Payload Handling

The RPC functions automatically choose between:
- **Unary mode**: For smaller payloads, using single RPC calls
- **Streaming mode**: For larger payloads, splitting them into chunks

This ensures efficient handling of both small and large tensor operations.

Sources: [src/petals/client/remote_forward_backward.py:21-65]()

## Data Flow During Inference

The following diagram illustrates the flow of data during a typical inference operation:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant RemoteSeq as "RemoteSequential"
    participant InfSession as "InferenceSession"
    participant ServerSessions as "_ServerInferenceSession(s)"
    participant Servers as "Petals Servers"
    
    Client->>RemoteSeq: "model.inference_session(max_length=512)"
    RemoteSeq->>InfSession: Create InferenceSession
    Client->>RemoteSeq: "model(inputs)"
    RemoteSeq->>InfSession: "step(inputs)"
    
    InfSession->>InfSession: Create ServerSessions if needed
    
    loop For each server in sequence
        InfSession->>ServerSessions: "step(inputs, prompts)"
        ServerSessions->>Servers: RPC request with inputs
        Servers->>Servers: Process through blocks
        Servers-->>ServerSessions: Return outputs
        ServerSessions-->>InfSession: Return outputs
        InfSession->>InfSession: inputs = outputs (for next server)
    end
    
    InfSession-->>RemoteSeq: Return final outputs
    RemoteSeq-->>Client: Return outputs
```

Sources: [src/petals/client/inference_session.py:284-362](), [src/petals/client/remote_sequential.py:52-58]()

## Summary

The Petals client components provide a PyTorch-compatible interface to distributed language models. They handle the complexities of:

| Component | Responsibility |
|-----------|----------------|
| `RemoteSequential` | Main interface mimicking PyTorch modules |
| `RemoteSequenceManager` | Server discovery and routing |
| `InferenceSession` | Multi-step inference and fault tolerance |
| `_ServerInferenceSession` | Server-specific connection management |
| `_RemoteSequentialAutogradFunction` | Distributed autograd for training |
| Remote RPC functions | Low-level communication with servers |

This architecture enables seamless interaction with large language models distributed across multiple machines, with built-in fault tolerance and efficient routing.

Sources: [src/petals/client/__init__.py:1-4](), [src/petals/client/remote_sequential.py:20-112](), [src/petals/client/inference_session.py:26-414](), [src/petals/client/sequential_autograd.py:26-277]()

---

