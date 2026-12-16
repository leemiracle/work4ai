<!-- source: DeepWiki mcp.deepwiki.com · repo LeelaChessZero/lc0 · page 6 Neural Network System · fetched 2026-11-13 -->

# Neural Network System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/backend.cc](src/neural/backend.cc)
- [src/neural/backend.h](src/neural/backend.h)
- [src/neural/backends/network_demux.cc](src/neural/backends/network_demux.cc)
- [src/neural/backends/xla/network_xla.cc](src/neural/backends/xla/network_xla.cc)
- [src/neural/backends/xla/xla_runner.cc](src/neural/backends/xla/xla_runner.cc)
- [src/neural/backends/xla/xla_runner.h](src/neural/backends/xla/xla_runner.h)
- [src/neural/batchsplit.cc](src/neural/batchsplit.cc)
- [src/neural/factory.cc](src/neural/factory.cc)
- [src/neural/factory.h](src/neural/factory.h)
- [src/neural/loader.cc](src/neural/loader.cc)
- [src/neural/loader.h](src/neural/loader.h)
- [src/neural/memcache.cc](src/neural/memcache.cc)
- [src/neural/memcache.h](src/neural/memcache.h)
- [src/neural/network.h](src/neural/network.h)
- [src/neural/register.cc](src/neural/register.cc)
- [src/neural/register.h](src/neural/register.h)
- [src/neural/wrapper.cc](src/neural/wrapper.cc)
- [src/neural/wrapper.h](src/neural/wrapper.h)

</details>



## Purpose and Scope

The Neural Network System provides the infrastructure for neural network inference in Leela Chess Zero. This system abstracts neural network evaluation across multiple hardware backends (CUDA, cuDNN, ONNX variants, BLAS, Metal, OpenCL, XLA) and provides weight loading, caching, batching, and performance optimization capabilities. The system bridges between the chess search algorithm and the underlying neural network implementations.

This page provides an overview of the neural network system architecture, the dual abstraction layers (`Network` and `Backend`), and the evaluation pipeline. For detailed information:

- **Network registration and backend selection**: See [Network Factory and Backend Architecture](#6.1)
- **Weight file loading and protocol buffers**: See [Weights Loading and Protocol Buffers](#6.2)
- **CUDA/cuDNN implementations**: See [CUDA and cuDNN Backends](#6.3)
- **CPU and alternative backends**: See [CPU and Alternative Backends](#6.4)
- **ONNX model support**: See [ONNX Model Integration](#6.5)
- **XLA/HLO compilation**: See [XLA and HLO Compilation](#6.6)
- **Caching mechanisms**: See [Neural Network Caching](#6.7)

For search algorithm integration, see page 5 Search Algorithm.

## System Architecture

The neural network system is organized in multiple abstraction layers, each providing specific functionality while maintaining clean separation of concerns.

### Component Overview

```mermaid
graph TB
    subgraph "Application Layer"
        Search["Search<br/>(Search class)"]
        SelfPlay["SelfPlayTournament"]
        Benchmark["Benchmark Tools"]
    end
    
    subgraph "Weight Loading System"
        WeightsFile["WeightsFile<br/>(pblczero::Net protobuf)"]
        LoadWeights["LoadWeights()<br/>loader.cc"]
        LayerAdapter["LayerAdapter<br/>(LINEAR16/FLOAT16/BFLOAT16/FLOAT32)"]
    end
    
    subgraph "Factory and Registration"
        NetworkFactory["NetworkFactory<br/>(singleton)"]
        REGISTER_NETWORK["REGISTER_NETWORK macro<br/>(static registration)"]
        BackendManager["BackendManager<br/>(singleton)"]
    end
    
    subgraph "Backend Enhancement Layers"
        Backend["Backend interface"]
        MemCache["MemCache<br/>(CachingBackend)"]
        BatchSplit["BatchSplittingBackend"]
        NetworkAsBackend["NetworkAsBackend"]
    end
    
    subgraph "Network Interface Layer"
        Network["Network interface"]
        NetworkComputation["NetworkComputation"]
        NetworkCapabilities["NetworkCapabilities"]
    end
    
    subgraph "Hardware Implementations"
        CudaNetwork["CudaNetwork"]
        CudnnNetwork["CudnnNetwork"]
        ONNXBackends["ONNX Backends"]
        BlasNetwork["BlasNetwork"]
        XlaRunner["XlaRunner"]
    end
    
    LoadWeights --> WeightsFile
    WeightsFile --> LayerAdapter
    LayerAdapter --> NetworkFactory
    
    REGISTER_NETWORK -.->|"registers"| NetworkFactory
    NetworkFactory --> BackendManager
    
    Search --> Backend
    SelfPlay --> Backend
    Benchmark --> Backend
    
    Backend --> MemCache
    MemCache --> BatchSplit
    BatchSplit --> NetworkAsBackend
    
    NetworkAsBackend --> Network
    Network --> NetworkComputation
    Network --> NetworkCapabilities
    
    NetworkFactory --> CudaNetwork
    NetworkFactory --> CudnnNetwork
    NetworkFactory --> ONNXBackends
    NetworkFactory --> BlasNetwork
    NetworkFactory --> XlaRunner
```

**System Architecture: Neural Network Evaluation Pipeline**

Sources: [src/neural/backend.h:89-125](), [src/neural/network.h:116-126](), [src/neural/factory.h:42-109](), [src/neural/loader.h:38-60](), [src/neural/memcache.cc:60-98]()

### Dual Abstraction Layers

The system provides two primary interfaces that serve different purposes:

| Interface | Purpose | Used By | Key Methods | Implementation Location |
|-----------|---------|---------|-------------|------------------------|
| `Network` | Raw neural network inference | Backend adapters | `NewComputation()`, `GetCapabilities()` | [src/neural/network.h:116-126]() |
| `Backend` | High-level evaluation interface | Search algorithms | `CreateComputation()`, `GetCachedEvaluation()` | [src/neural/backend.h:89-125]() |

The `Backend` interface provides additional functionality like caching, configuration management, and batch optimization that the search algorithm requires, while `Network` focuses purely on neural network inference.

**Design Rationale**: The dual-layer architecture allows backends to wrap `Network` implementations with performance enhancements (caching, batching) while keeping the core neural network inference logic separate. This is implemented through the `NetworkAsBackend` adapter class that bridges the two interfaces.

Sources: [src/neural/backend.h:89-125](), [src/neural/network.h:116-126](), [src/neural/wrapper.cc:49-97]()

## Weight File Format and Loading

The neural network weights are stored in Protocol Buffer format, compressed with gzip.

### Weight File Structure

The weight file format is defined as the `pblczero::Net` message, which is aliased as `WeightsFile` in the engine code [src/neural/loader.h:44]().

| Field | Purpose |
|-------|---------|
| `magic` | Magic number `0x1c0` for validation [src/neural/loader.cc:57]() |
| `min_version` | Minimum engine version required for compatibility [src/neural/loader.cc:168-171]() |
| `format` | Network architecture and encoding information [src/neural/loader.cc:109-111]() |
| `weights` | Network layer weights (for native formats) |

### Weight Loading Process

```mermaid
graph TB
    Discovery["DiscoverWeightsFile()<br/>Search directories"]
    Location["LoadWeights(location)<br/>(path, &lt;autodiscover&gt;, &lt;embed&gt;)"]
    Decompress["DecompressGzip()<br/>zlib decompression"]
    Parse["ParseWeightsProto()<br/>Protobuf parsing"]
    Validate["Validation<br/>(magic, version check)"]
    FixOlder["FixOlderWeightsFile()<br/>Compatibility fixes"]
    WeightsFile["WeightsFile object<br/>(pblczero::Net)"]
    
    Location --> Discovery
    Discovery --> Decompress
    Decompress --> Parse
    Parse --> Validate
    Validate --> FixOlder
    FixOlder --> WeightsFile
```

**Weight File Loading Pipeline**

The loading process handles three scenarios via `LoadWeights()` [src/neural/loader.h:54]():
- **File path**: Direct loading from specified file.
- **`<autodiscover>`**: Searches directories for the newest compatible weights file [src/neural/loader.h:59]().
- **`<embed>`**: Extracts weights appended to the `lc0` executable binary [src/neural/loader.cc:70-80]().

Sources: [src/neural/loader.cc:59-106](), [src/neural/loader.cc:108-158](), [src/neural/loader.cc:160-191](), [src/neural/loader.h:47-60]()

## Evaluation Pipeline

The neural network evaluation follows a structured pipeline from chess positions to evaluation results.

### Evaluation Flow

```mermaid
graph TB
    subgraph "Input Preparation"
        Position["Position<br/>(chess position)"]
        LegalMoves["Legal Moves<br/>(move list)"]
        EncodeInput["EncodePositionForNN()<br/>(encoder.cc)"]
        InputPlanes["InputPlanes<br/>(112 planes × 64 squares)"]
    end
    
    subgraph "Backend Computation"
        CreateComp["CreateComputation()<br/>(Backend interface)"]
        AddInput["AddInput(pos, result)<br/>(BackendComputation)"]
        CacheCheck["MemCache lookup<br/>(HashKeyedCache)"]
    end
    
    subgraph "Network Inference"
        CacheHit{Cache Hit?}
        NetworkComp["NetworkComputation<br/>(hardware backend)"]
        NNInference["ComputeBlocking()<br/>(hardware execution)"]
    end
    
    subgraph "Output Processing"
        RawOutput["Raw NN Output<br/>{Q, D, M, Policy}"]
        SoftmaxPolicy["SoftmaxPolicy()<br/>(wrapper.cc)"]
        GetEvalResult["EvalResultPtr populated"]
    end
    
    Position --> EncodeInput
    LegalMoves --> EncodeInput
    EncodeInput --> InputPlanes
    InputPlanes --> CreateComp
    CreateComp --> AddInput
    AddInput --> CacheCheck
    CacheCheck --> CacheHit
    CacheHit -->|Miss| NetworkComp
    NetworkComp --> NNInference
    NNInference --> RawOutput
    CacheHit -->|Hit| RawOutput
    RawOutput --> SoftmaxPolicy
    SoftmaxPolicy --> GetEvalResult
```

**Neural Network Evaluation Pipeline**

Sources: [src/neural/backend.h:75-87](), [src/neural/network.h:56-71](), [src/neural/wrapper.cc:100-133](), [src/neural/memcache.cc:100-150]()

### Input and Output Data Structures

The system processes chess positions through standardized data structures:

**Backend Input Format**

The `BackendComputation::AddInput()` method accepts positions through the `EvalPosition` structure [src/neural/backend.h:70-73]():

```cpp
struct EvalPosition {
  std::span<const Position> pos;
  std::span<const Move> legal_moves;
};
```

**Network Input Format**

The `NetworkComputation::AddInput()` method receives encoded positions as `InputPlanes` [src/neural/network.h:53]():

- 112 input planes (`kInputPlanes`) [src/neural/network.h:38]().
- Each plane is a 64-bit mask plus a float value for memory efficiency [src/neural/network.h:43-52]().

**Network Output Format**

The `NetworkComputation` returns evaluation components via specific getters [src/neural/network.h:65-69]():

| Method | Return Type | Description |
|--------|-------------|-------------|
| `GetQVal(sample)` | `float` | Win/Loss expectation (Q-value) |
| `GetDVal(sample)` | `float` | Draw probability (D-value) |
| `GetMVal(sample)` | `float` | Moves-left expectation (M-value) |
| `GetPVal(sample, move_id)` | `float` | Policy logit for a specific move |

Sources: [src/neural/backend.h:52-73](), [src/neural/network.h:38-71]()

## Network Factory and Backend Registration

The `NetworkFactory` singleton manages backend registration and creation. Backends register themselves at program startup using the `REGISTER_NETWORK` macro [src/neural/factory.h:141-142]().

### Factory Registration System

```mermaid
graph TB
    subgraph "Static Registration"
        REGISTER_NETWORK["REGISTER_NETWORK macro"]
        NetworkReg["NetworkFactory::Register<br/>constructor"]
        BackendReg["BackendManager::Register<br/>constructor"]
    end
    
    subgraph "NetworkFactory Singleton"
        Singleton["NetworkFactory::Get()"]
        FactoryList["vector&lt;Factory&gt; factories_"]
    end
    
    subgraph "Backend Creation"
        LoadNetwork["LoadNetwork(options)"]
        CreateNetwork["Create(name, weights, options)"]
    end
    
    REGISTER_NETWORK --> NetworkReg
    REGISTER_NETWORK --> BackendReg
    NetworkReg --> Singleton
    Singleton --> FactoryList
    LoadNetwork --> CreateNetwork
    CreateNetwork --> FactoryList
```

**Network Factory Registration and Creation Process**

Sources: [src/neural/factory.h:42-109](), [src/neural/factory.cc:40-80](), [src/neural/register.h:37-72]()

### Priority-Based Backend Selection

The factory maintains backends sorted by priority. The backend with the highest priority is used as the default if none is specified [src/neural/factory.h:52-53](). Priority logic is handled in `NetworkFactory::RegisterNetwork()` [src/neural/factory.cc:50-54]().

## Neural Network Caching

The `MemCache` layer [src/neural/memcache.cc:60-98]() provides hash-based caching of neural network evaluations to avoid redundant computation.

**Cache Architecture**:
- Uses `HashKeyedCache<CachedValue>` [src/neural/memcache.cc:95]().
- Keys are generated from position hashes via `ComputeEvalPositionHash()` [src/neural/memcache.cc:41-43]().
- Evaluations are fetched immediately if present, returning `FETCHED_IMMEDIATELY` [src/neural/memcache.cc:126]().
- Cache size is configurable via `kNNCacheSizeId` [src/neural/memcache.cc:64]().

For detailed caching implementation, see [Neural Network Caching](#6.7).

Sources: [src/neural/memcache.cc:36-185](), [src/neural/memcache.h:34-45]()

## XLA and Hardware Runners

Modern backends like XLA utilize specialized runners such as `XlaRunner` [src/neural/backends/xla/xla_runner.h]().

**XLA Runner Features**:
- Manages `PjrtClient` for hardware interaction [src/neural/backends/xla/xla_runner.cc:111]().
- Compiles HLO modules for specific batch sizes [src/neural/backends/xla/xla_runner.cc:122-141]().
- Handles device memory transfers for frozen inputs (weights) and activation buffers [src/neural/backends/xla/xla_runner.cc:143-170]().

Sources: [src/neural/backends/xla/xla_runner.cc:110-195]()

---

