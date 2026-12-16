<!-- source: DeepWiki mcp.deepwiki.com · repo lightgbm-org/LightGBM · page 7 Distributed Computing · fetched 2026-11-19 -->

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/Development-Guide.rst](docs/Development-Guide.rst)
- [docs/Experiments.rst](docs/Experiments.rst)
- [docs/FAQ.rst](docs/FAQ.rst)
- [docs/Parallel-Learning-Guide.rst](docs/Parallel-Learning-Guide.rst)
- [include/LightGBM/boosting.h](include/LightGBM/boosting.h)
- [include/LightGBM/c_api.h](include/LightGBM/c_api.h)
- [src/application/application.cpp](src/application/application.cpp)
- [src/application/predictor.hpp](src/application/predictor.hpp)
- [src/boosting/gbdt.cpp](src/boosting/gbdt.cpp)
- [src/boosting/gbdt.h](src/boosting/gbdt.h)
- [src/c_api.cpp](src/c_api.cpp)

</details>



## Purpose and Scope

This page provides an overview of LightGBM's distributed computing capabilities, including parallelization strategies, communication infrastructure, and integration with distributed computing frameworks. For detailed information on parallelization algorithms and communication protocols, see [Parallelization and Communication](#7.1). For framework-specific integration details (Dask, Spark, Ray, Mars), see [Framework Integrations](#7.2).

LightGBM supports distributed training across multiple machines to handle large-scale datasets and accelerate model training. The distributed architecture enables linear speedup while maintaining model accuracy.

## Distributed Learning Architecture

LightGBM's distributed learning system consists of three main layers: the parallelization strategy layer, the communication layer, and the framework integration layer.

```mermaid
graph TB
    subgraph "User Layer"
        PythonDask["Python Dask API<br/>lightgbm.dask"]
        SynapseML["SynapseML<br/>Spark Integration"]
        RayTune["Ray Tune"]
        CLI["LightGBM CLI"]
    end
    
    subgraph "Parallelization Strategy Layer"
        DataParallel["Data Parallel<br/>tree_learner=data"]
        FeatureParallel["Feature Parallel<br/>tree_learner=feature"]
        VotingParallel["Voting Parallel<br/>tree_learner=voting"]
    end
    
    subgraph "Communication Layer"
        NetworkAbstraction["Network Class<br/>Network::Init()"]
        SocketLinker["Socket Communication<br/>TCP/IP"]
        MPILinker["MPI Communication<br/>Message Passing"]
    end
    
    subgraph "Core Boosting Layer"
        GBDT["GBDT::Init()<br/>GBDT::TrainOneIter()"]
        TreeLearner["TreeLearner::Train()"]
        Dataset["Dataset<br/>Local Data Chunks"]
    end
    
    PythonDask --> DataParallel
    SynapseML --> SocketLinker
    RayTune --> SocketLinker
    CLI --> DataParallel
    CLI --> MPILinker
    
    DataParallel --> TreeLearner
    FeatureParallel --> TreeLearner
    VotingParallel --> TreeLearner
    
    TreeLearner --> NetworkAbstraction
    NetworkAbstraction --> SocketLinker
    NetworkAbstraction --> MPILinker
    
    TreeLearner --> Dataset
    GBDT --> TreeLearner
    
    SocketLinker --> GBDT
    MPILinker --> GBDT
```

**Sources:** [src/boosting/gbdt.cpp:113-118](), [docs/Parallel-Learning-Guide.rst:10-45](), [README.md:25-31]()

## Parallelization Strategies

LightGBM provides three distributed learning algorithms optimized for different data characteristics. The choice depends on the dataset dimensions.

### Strategy Selection Matrix

| Data Characteristics | #data is small | #data is large |
|---------------------|----------------|----------------|
| **#features is small** | Feature Parallel | Data Parallel |
| **#features is large** | Feature Parallel | Voting Parallel |

### Configuration

Each strategy is configured via the `tree_learner` parameter:

- **Data Parallel** (`tree_learner=data`): Optimized for datasets with many rows but relatively few features
- **Feature Parallel** (`tree_learner=feature`): Optimized for datasets with many features
- **Voting Parallel** (`tree_learner=voting`): Optimized for datasets large in both dimensions

```mermaid
graph LR
    subgraph "Data Parallel Strategy"
        D1["Machine 1<br/>Data Partition 1"]
        D2["Machine 2<br/>Data Partition 2"]
        D3["Machine 3<br/>Data Partition 3"]
        DSync["Histogram<br/>AllReduce"]
        
        D1 --> DSync
        D2 --> DSync
        D3 --> DSync
    end
    
    subgraph "Feature Parallel Strategy"
        F1["Machine 1<br/>Feature Partition 1"]
        F2["Machine 2<br/>Feature Partition 2"]
        F3["Machine 3<br/>Feature Partition 3"]
        FSync["Best Split<br/>AllReduce"]
        
        F1 --> FSync
        F2 --> FSync
        F3 --> FSync
    end
    
    subgraph "Voting Parallel Strategy"
        V1["Machine 1<br/>Local Tree"]
        V2["Machine 2<br/>Local Tree"]
        V3["Machine 3<br/>Local Tree"]
        VSync["Vote & Merge<br/>Global Tree"]
        
        V1 --> VSync
        V2 --> VSync
        V3 --> VSync
    end
```

**Sources:** [docs/Parallel-Learning-Guide.rst:15-40](), [src/boosting/gbdt.cpp:188-194]()

## Communication Infrastructure

LightGBM abstracts network communication through the `Network` class, supporting two communication backends: socket-based TCP/IP and MPI.

### Network Initialization and Configuration

The distributed training setup requires network initialization before boosting begins. This is handled differently depending on the execution context.

```mermaid
graph TB
    subgraph "Network Configuration Flow"
        AppInit["Application::InitTrain()"]
        NetworkInit["Network::Init(config)"]
        CheckMachines["Check num_machines()"]
        SetupComm["Setup Communication<br/>Socket or MPI"]
        SyncParams["Sync Parameters<br/>GlobalSyncUpByMin()"]
    end
    
    subgraph "Communication Backends"
        SocketBackend["Socket Backend<br/>machines parameter<br/>TCP/IP ports"]
        MPIBackend["MPI Backend<br/>machinefile parameter<br/>MPI ranks"]
    end
    
    AppInit --> NetworkInit
    NetworkInit --> CheckMachines
    CheckMachines --> SetupComm
    SetupComm --> SocketBackend
    SetupComm --> MPIBackend
    SetupComm --> SyncParams
    
    subgraph "Worker Coordination Patterns"
        AllReduce["AllReduce<br/>Histogram Aggregation"]
        Broadcast["Broadcast<br/>Tree Structure Sync"]
        AllGather["AllGather<br/>Gradient Communication"]
    end
    
    SyncParams --> AllReduce
    SyncParams --> Broadcast
    SyncParams --> AllGather
```

**Sources:** [src/application/application.cpp:176-186](), [src/boosting/gbdt.cpp:191-194](), [docs/Parallel-Learning-Guide.rst:158-196]()

### Key Communication Operations

The `Network` class provides several synchronization primitives used during distributed training:

- **`Network::Init(config)`**: Initializes the network layer with configuration
- **`Network::num_machines()`**: Returns the number of worker machines
- **`Network::rank()`**: Returns the current machine's rank (0 to num_machines-1)
- **`Network::GlobalSyncUpByMin(value)`**: Synchronizes a value across all workers using minimum
- **`Network::GlobalSyncUpByMean(value)`**: Synchronizes a value across all workers using mean

**Sources:** [src/boosting/gbdt.cpp:321-323](), [src/application/application.cpp:103-105](), [src/application/application.cpp:180-185]()

## Framework Integrations

LightGBM integrates with multiple distributed computing frameworks, each providing different abstraction levels and use cases.

### Integration Architecture Overview

```mermaid
graph TB
    subgraph "High-Level Frameworks"
        Dask["Dask<br/>lightgbm.dask<br/>Python native"]
        Spark["Apache Spark<br/>SynapseML<br/>Scala/PySpark"]
        Ray["Ray Tune<br/>lightgbm_ray<br/>Distributed tuning"]
        Mars["Mars<br/>Tensor framework"]
        Kubeflow["Kubeflow<br/>Kubernetes operator"]
    end
    
    subgraph "LightGBM Core API"
        PythonAPI["Python API<br/>lightgbm.train()"]
        CAPI["C API<br/>LGBM_BoosterCreate"]
        NetworkLayer["Network Layer<br/>Socket/MPI"]
    end
    
    subgraph "Worker Setup"
        DaskWorker["Dask Workers<br/>Task-based"]
        SparkExecutor["Spark Executors<br/>JVM-based"]
        RayWorker["Ray Actors<br/>Python processes"]
    end
    
    Dask --> PythonAPI
    Spark --> NetworkLayer
    Ray --> PythonAPI
    Mars --> PythonAPI
    Kubeflow --> CAPI
    
    Dask --> DaskWorker
    Spark --> SparkExecutor
    Ray --> RayWorker
    
    DaskWorker --> NetworkLayer
    SparkExecutor --> NetworkLayer
    RayWorker --> NetworkLayer
```

### Integration Characteristics

| Framework | Maintained By | Language | Communication Method | Use Case |
|-----------|--------------|----------|---------------------|----------|
| **Dask** | LightGBM maintainers | Python | Socket (auto-configured) | Python-native distributed workflows |
| **SynapseML** | Microsoft (external) | Scala/PySpark | Socket | Spark ML pipelines |
| **Ray** | Ray community (external) | Python | Socket | Distributed hyperparameter tuning |
| **Mars** | Mars community (external) | Python | Socket | Tensor-based workflows |
| **Kubeflow** | Kubeflow community (external) | Various | Socket/MPI | Kubernetes deployments |

**Sources:** [README.md:100-111](), [docs/Parallel-Learning-Guide.rst:42-67]()

### Dask Integration Details

The Dask integration is the most tightly integrated framework, maintained directly by LightGBM developers. It uses Dask's distributed scheduler to coordinate LightGBM workers.

**Key Classes:**
- `lightgbm.dask.DaskLGBMClassifier`
- `lightgbm.dask.DaskLGBMRegressor`
- `lightgbm.dask.DaskLGBMRanker`

**Worker Setup Process:**
1. Dask client distributes data partitions to workers
2. LightGBM establishes network connections between workers
3. Data partitions are concatenated on each worker
4. Standard LightGBM distributed training proceeds
5. Final model is collected and returned to client

**Sources:** [docs/Parallel-Learning-Guide.rst:59-196]()

## Performance Characteristics

Distributed LightGBM achieves near-linear speedup with proper configuration. Experimental results demonstrate this scalability.

### Speedup with Increasing Machines

The following table shows results from distributed training on a 1.7 billion record dataset with 67 features:

| #Machines | Time per Tree | Memory per Machine | Speedup Factor |
|-----------|---------------|-------------------|----------------|
| 1         | 627.8 s       | 176 GB            | 1.0×           |
| 2         | 311 s         | 87 GB             | 2.0×           |
| 4         | 156 s         | 43 GB             | 4.0×           |
| 8         | 80 s          | 22 GB             | 7.8×           |
| 16        | 42 s          | 11 GB             | 14.9×          |

These results demonstrate:
- **Linear speedup**: Near-perfect scaling with added machines
- **Memory efficiency**: Memory usage per machine decreases proportionally
- **Data parallel strategy**: Used for datasets with many rows (tree_learner=data)

**Sources:** [docs/Experiments.rst:177-242](), [docs/Parallel-Learning-Guide.rst:220-223]()

### Configuration Recommendations

For optimal distributed performance:

1. **Data Partitioning**: Ensure each worker has roughly equal amounts of data
2. **Network Configuration**: Use high-bandwidth, low-latency networks (RDMA recommended for HPC)
3. **Thread Allocation**: Allocate at least 2 threads per Dask worker for communication and computation overlap
4. **Memory Management**: Monitor memory usage to avoid disk spilling
5. **Parameter Synchronization**: Network automatically synchronizes random seeds for reproducibility

**Sources:** [docs/Parallel-Learning-Guide.rst:82-106](), [docs/Experiments.rst:201-210]()

## Key Configuration Parameters

Essential parameters for distributed training:

| Parameter | Values | Description |
|-----------|--------|-------------|
| `tree_learner` | `serial`, `data`, `feature`, `voting` | Parallelization strategy |
| `machines` | `host1:port1,host2:port2,...` | Socket communication endpoints |
| `local_listen_port` | Integer (default: random) | Port for listening to other workers |
| `num_machines` | Integer | Total number of worker machines |
| `machine_list_file` | File path | Alternative to `machines` parameter |

**Important Notes:**
- `tree_learner=serial` is used for single-machine training (default)
- `tree_learner=feature` is not supported in the C API and raises a fatal error
- Socket communication uses random ports by default; specify `machines` parameter for firewall configurations
- MPI communication requires a machine file and is initialized through environment

**Sources:** [src/boosting/gbdt.cpp:188-194](), [docs/Parallel-Learning-Guide.rst:163-196](), [src/application/application.cpp:176-186]()

## Limitations and Constraints

1. **Feature Parallel in C API**: Not supported; raises fatal error if attempted
2. **Single Machine Auto-Switch**: Automatically switches to serial learning if `num_machines() == 1`
3. **Network Initialization**: Must call `Network::Init()` before distributed training begins
4. **Data Alignment**: All workers must have compatible bin mappers for the same features
5. **Firewall Requirements**: Socket mode requires open TCP ports between all workers

**Sources:** [src/boosting/gbdt.cpp:188-194](), [docs/FAQ.rst:134-152]()

---

