<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/glow · page 6 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Partitioner/Partitioner.h](include/glow/Partitioner/Partitioner.h)
- [include/glow/Partitioner/PartitionerBase.h](include/glow/Partitioner/PartitionerBase.h)
- [include/glow/Partitioner/PartitionerOptimizer.h](include/glow/Partitioner/PartitionerOptimizer.h)
- [include/glow/Partitioner/PartitionerTypes.h](include/glow/Partitioner/PartitionerTypes.h)
- [include/glow/Partitioner/PartitionerUtils.h](include/glow/Partitioner/PartitionerUtils.h)
- [include/glow/Partitioner/PartitionerValidation.h](include/glow/Partitioner/PartitionerValidation.h)
- [include/glow/Runtime/HostManager/HostManager.h](include/glow/Runtime/HostManager/HostManager.h)
- [include/glow/Runtime/Provisioner/Provisioner.h](include/glow/Runtime/Provisioner/Provisioner.h)
- [include/glow/Runtime/RuntimeTypes.h](include/glow/Runtime/RuntimeTypes.h)
- [lib/Backends/NNPI/tests/NNPIHostManagerTest.cpp](lib/Backends/NNPI/tests/NNPIHostManagerTest.cpp)
- [lib/Partitioner/Partitioner.cpp](lib/Partitioner/Partitioner.cpp)
- [lib/Partitioner/PartitionerBase.cpp](lib/Partitioner/PartitionerBase.cpp)
- [lib/Partitioner/PartitionerOptimizer.cpp](lib/Partitioner/PartitionerOptimizer.cpp)
- [lib/Partitioner/PartitionerUtils.cpp](lib/Partitioner/PartitionerUtils.cpp)
- [lib/Partitioner/PartitionerValidation.cpp](lib/Partitioner/PartitionerValidation.cpp)
- [lib/Runtime/HostManager/HostManager.cpp](lib/Runtime/HostManager/HostManager.cpp)
- [lib/Runtime/Provisioner/Provisioner.cpp](lib/Runtime/Provisioner/Provisioner.cpp)
- [tests/models/onnxModels/glow_custom_op_node_opts.onnxtxt](tests/models/onnxModels/glow_custom_op_node_opts.onnxtxt)
- [tests/unittests/HostManagerTest.cpp](tests/unittests/HostManagerTest.cpp)
- [tests/unittests/PartitionerTest.cpp](tests/unittests/PartitionerTest.cpp)
- [tests/unittests/ProvisionerTest.cpp](tests/unittests/ProvisionerTest.cpp)

</details>



The Runtime System in Glow is responsible for efficiently deploying and executing neural network models across one or more hardware devices. It handles network partitioning, device assignment, memory management, compilation, and coordinated execution. This page describes the core components of the Runtime System and how they work together to run inference.

For details on specific components, see [Host Manager](#6.1) and [Partitioning System](#6.2).

## Runtime System Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        Client["Client Application"]
    end

    subgraph "Host Management"
        HostManager["HostManager\nCoordinates the entire execution flow"]
    end

    subgraph "Compilation & Partitioning"
        Partitioner["Partitioner\nDivides networks across devices"]
        Provisioner["Provisioner\nCompiles and loads networks"]
    end

    subgraph "Execution"
        Executor["Executor\nManages network execution"]
        DeviceManagers["DeviceManager[]\nInterface to hardware"]
    end

    Client -- "addNetwork(module)" --> HostManager
    Client -- "runNetwork(name, context)" --> HostManager
    Client -- "removeNetwork(name)" --> HostManager
    
    HostManager -- "partition()" --> Partitioner
    HostManager -- "provision()" --> Provisioner
    HostManager -- "run()" --> Executor
    
    Partitioner -- "DAG" --> Provisioner
    Provisioner -- "addNetwork()" --> DeviceManagers
    Executor -- "runFunction()" --> DeviceManagers
```

Sources: [lib/Runtime/HostManager/HostManager.cpp:87-109](), [lib/Runtime/HostManager/HostManager.cpp:250-456](), [include/glow/Runtime/HostManager/HostManager.h:47-87]()

## Core Components

The Runtime System consists of several key components that work together:

1. **HostManager**: The main entry point and coordinator that manages the lifecycle of models
2. **Partitioner**: Splits neural networks into smaller parts for distributed execution
3. **Provisioner**: Compiles network partitions and loads them onto appropriate devices
4. **Executor**: Orchestrates the execution of partitioned networks
5. **DeviceManager**: Provides an interface to hardware devices

### Runtime Data Structures

```mermaid
classDiagram
    class HostManager {
        -networks_ : Map<string, NetworkData>
        -devices_ : Map<DeviceIDTy, DeviceManager*>
        -executor_ : Executor*
        -provisioner_ : Provisioner*
        +addNetwork(module, cctx)
        +runNetwork(name, context, callback)
        +removeNetwork(name)
    }
    
    class DAG {
        +root : DAGNode*
        +nodes : vector<DAGNode*>
    }
    
    class DAGNode {
        +name : string
        +logicalDevices : vector<DeviceIDTy>
        +backendName : string
        +parents : vector<DAGNode*>
        +children : vector<DAGNode*>
        +size : uint64_t
        +module : Module*
        +deviceRuntimeInfos : Map<DeviceIDTy, DeviceRuntimeInfo>
    }
    
    class Partitioner {
        +partition(cctx) : DAGListTy
        -heterogeneousPartition(cctx)
        -loadBalancedPartition(cctx, numDevices)
    }
    
    class Provisioner {
        -backends_ : Map<string, Backend*>
        -functions_ : Map<string, CompiledFunction*>
        +provision(networks, module, cctx)
        +evictFunction(name, device, replicaCount)
    }
    
    class DeviceManager {
        <<interface>>
        +addNetwork(module, functionMap, callback)
        +removeNetwork(name)
        +runFunction(name, context, callback)
    }
    
    HostManager "1" *-- "1" Provisioner
    HostManager "1" *-- "1" Executor
    HostManager "1" *-- "many" DeviceManager
    Provisioner "1" o-- "many" DAG
    DAG "1" *-- "many" DAGNode
```

Sources: [include/glow/Runtime/HostManager/HostManager.h:47-317](), [include/glow/Runtime/RuntimeTypes.h:95-206](), [include/glow/Partitioner/Partitioner.h:28-201](), [include/glow/Runtime/Provisioner/Provisioner.h:91-180]()

## Network Lifecycle

### 1. Adding a Network

When you add a network to the runtime system:

```mermaid
sequenceDiagram
    participant Client
    participant HM as HostManager
    participant PT as Partitioner
    participant PV as Provisioner
    participant DM as DeviceManager

    Client->>HM: addNetwork(module, cctx)
    HM->>PT: partition(cctx)
    PT-->>HM: DAGListTy (partitioned networks)
    HM->>PV: provision(networks, module, cctx)
    PV->>PV: Compile each partition
    PV->>DM: addNetwork(module, functionMap)
    DM-->>PV: success/error
    PV-->>HM: success/error
    HM-->>Client: success/error
```

The key steps in this process are:

1. The client calls `addNetwork` with a Module and CompilationContext
2. HostManager calls the Partitioner to divide the network into manageable parts
3. Partitioner creates a DAG representing the partitioned network
4. HostManager calls Provisioner to compile and load the partitions
5. Provisioner compiles each partition for its target backend
6. Provisioner loads the compiled functions onto the appropriate devices

Sources: [lib/Runtime/HostManager/HostManager.cpp:250-617](), [lib/Runtime/Provisioner/Provisioner.cpp:131-540]()

### 2. Running a Network

When executing a network:

```mermaid
sequenceDiagram
    participant Client
    participant HM as HostManager
    participant EX as Executor
    participant DM as DeviceManager

    Client->>HM: runNetwork(name, context, callback)
    HM->>HM: Queue request in inferQueue_
    HM->>HM: dispatchNextRun()
    HM->>EX: run(dagNode, context, runId, callback)
    EX->>DM: runFunction(name, context)
    DM-->>EX: Results
    EX-->>HM: Complete with result
    HM-->>Client: Invoke callback with result
```

The key steps in this process are:

1. The client calls `runNetwork` with a network name, execution context, and callback
2. HostManager queues the request
3. When resources are available, `dispatchNextRun` is called
4. Executor is called to run the network's DAG
5. Executor coordinates execution across devices
6. When execution completes, the callback is invoked

Sources: [lib/Runtime/HostManager/HostManager.cpp:856-953](), [lib/Runtime/HostManager/HostManager.cpp:903-954]()

## Partitioning Strategies

The Partitioner offers different strategies to split networks:

1. **Heterogeneous Partitioning**: Divides the network based on backend compatibility, ensuring each operation runs on a compatible device.

2. **Load-Balanced Partitioning**: Distributes the computational load evenly across available devices while respecting memory constraints.

3. **No Partitioning**: For small networks that can fit on a single device, no partitioning is performed.

```mermaid
flowchart TD
    subgraph "Network"
        Module["Neural Network Model"]
    end

    subgraph "Partitioning Strategies"
        heterogeneous["heterogeneousPartition()\nPartition by backend compatibility"]
        loadBalanced["loadBalancedPartition()\nBalance workload across devices"]
        noPartition["createDAGWithoutPartition()\nNo partitioning needed"]
    end

    subgraph "Result"
        DAG["Directed Acyclic Graph (DAG)\nRepresenting partitioned network"]
    end

    Module --> Partitioner
    
    Partitioner --> heterogeneous
    Partitioner --> loadBalanced
    Partitioner --> noPartition
    
    heterogeneous --> DAG
    loadBalanced --> DAG
    noPartition --> DAG
```

Sources: [lib/Partitioner/Partitioner.cpp:119-128](), [lib/Partitioner/Partitioner.cpp:662-700](), [lib/Partitioner/Partitioner.cpp:474-660](), [lib/Partitioner/Partitioner.cpp:429-472]()

## Device Assignment

After partitioning, each partition must be assigned to a specific physical device:

1. **Logical Devices**: Each partition is initially assigned to logical device(s)
2. **Physical Devices**: Logical devices are mapped to physical devices based on:
   - Backend compatibility
   - Available memory
   - Current device load

```mermaid
flowchart TD
    Partitions["Partitioned Network (DAG)"] --> logicalDevices["Assign Logical Device IDs"]
    logicalDevices --> calculateSize["Calculate Memory Requirements"]
    calculateSize --> generateAssignments["Generate Device Assignments"]
    generateAssignments --> mapping["Map Logical to Physical Devices"]
    
    subgraph "Physical Devices"
        Device1["DeviceManager[0]\nAvailable Memory: X"]
        Device2["DeviceManager[1]\nAvailable Memory: Y"]
        Device3["DeviceManager[2]\nAvailable Memory: Z"]
    end
    
    mapping --> Device1
    mapping --> Device2
    mapping --> Device3
```

Sources: [lib/Runtime/Provisioner/Provisioner.cpp:110-240](), [lib/Partitioner/Partitioner.cpp:228-264]()

## Compilation and Provisioning

The Provisioner handles the compilation and loading of partitions:

```mermaid
flowchart TD
    DAG["Partitioned Network (DAG)"] --> logicalDevices["Generate Logical Devices"]
    logicalDevices --> deviceMemory["Get Available Device Memory"]
    deviceMemory --> deviceAssignments["Generate Device Assignments"]
    
    deviceAssignments --> compileLoop["For each device assignment"]
    
    compileLoop --> compileFunctions["Compile Functions for Backend"]
    compileFunctions --> loadFunctions["Load Functions onto Device"]
    loadFunctions --> cleanup["Free Compilation Resources"]
    
    cleanup --> nextDevice["Move to Next Device"]
    nextDevice --> compileLoop
```

For each partition, the Provisioner:

1. Compiles the function for its target backend
2. Creates replication if needed
3. Loads the compiled function onto its assigned device
4. Frees compilation resources once loading is complete

Sources: [lib/Runtime/Provisioner/Provisioner.cpp:243-617]()

## Request Execution

When executing a network, the HostManager and Executor coordinate to:

1. Queue the request with appropriate priority
2. Wait for resources to become available
3. Execute the network across devices
4. Collect and return results

The system supports:

- **Asynchronous execution** with callbacks
- **Blocking execution** for synchronous workflows
- **Priority-based queuing** to handle different request priorities

Sources: [lib/Runtime/HostManager/HostManager.cpp:856-953](), [lib/Runtime/HostManager/HostManager.cpp:903-954]()

## Summary

The Glow Runtime System provides a flexible framework for deploying neural networks across various hardware devices. It handles the complexity of partitioning, device assignment, compilation, and coordinated execution, presenting a simple interface to clients while maximizing hardware utilization.

Key strengths include:
- Support for heterogeneous hardware environments
- Memory-aware partitioning strategies
- Optimized communication between partitions
- Flexible execution schemes with priorities

---

