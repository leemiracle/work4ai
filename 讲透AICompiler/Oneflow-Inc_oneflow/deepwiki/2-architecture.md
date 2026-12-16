<!-- source: DeepWiki mcp.deepwiki.com · repo Oneflow-Inc/oneflow · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cuda.rst](docs/source/cuda.rst)
- [oneflow/api/python/env/env.cpp](oneflow/api/python/env/env.cpp)
- [oneflow/api/python/env/env.h](oneflow/api/python/env/env.h)
- [oneflow/api/python/framework/random_generator.cpp](oneflow/api/python/framework/random_generator.cpp)
- [oneflow/core/framework/random_generator.cpp](oneflow/core/framework/random_generator.cpp)
- [oneflow/core/framework/random_generator.h](oneflow/core/framework/random_generator.h)
- [oneflow/core/graph/exec_graph.cpp](oneflow/core/graph/exec_graph.cpp)
- [oneflow/core/graph/exec_graph.h](oneflow/core/graph/exec_graph.h)
- [oneflow/core/graph/op_graph.cpp](oneflow/core/graph/op_graph.cpp)
- [oneflow/core/graph/op_graph.h](oneflow/core/graph/op_graph.h)
- [oneflow/core/job/cluster_instruction.cpp](oneflow/core/job/cluster_instruction.cpp)
- [oneflow/core/job/cluster_instruction.h](oneflow/core/job/cluster_instruction.h)
- [oneflow/core/job/cluster_instruction.proto](oneflow/core/job/cluster_instruction.proto)
- [oneflow/core/job/env.proto](oneflow/core/job/env.proto)
- [oneflow/core/job/env_global_objects_scope.cpp](oneflow/core/job/env_global_objects_scope.cpp)
- [oneflow/core/job/env_global_objects_scope.h](oneflow/core/job/env_global_objects_scope.h)
- [oneflow/core/job/graph_scope_vars.cpp](oneflow/core/job/graph_scope_vars.cpp)
- [oneflow/core/job/graph_scope_vars.h](oneflow/core/job/graph_scope_vars.h)
- [oneflow/core/job/job.proto](oneflow/core/job/job.proto)
- [oneflow/core/job/job_build_and_infer_ctx.cpp](oneflow/core/job/job_build_and_infer_ctx.cpp)
- [oneflow/core/job/job_build_and_infer_ctx.h](oneflow/core/job/job_build_and_infer_ctx.h)
- [oneflow/core/job/job_build_and_infer_ctx_mgr.cpp](oneflow/core/job/job_build_and_infer_ctx_mgr.cpp)
- [oneflow/core/job/job_build_and_infer_ctx_mgr.h](oneflow/core/job/job_build_and_infer_ctx_mgr.h)
- [oneflow/core/job/job_conf.proto](oneflow/core/job/job_conf.proto)
- [oneflow/core/job/job_desc.cpp](oneflow/core/job/job_desc.cpp)
- [oneflow/core/job/job_desc.h](oneflow/core/job/job_desc.h)
- [oneflow/core/job/oneflow.cpp](oneflow/core/job/oneflow.cpp)
- [oneflow/core/job/oneflow.h](oneflow/core/job/oneflow.h)
- [oneflow/core/job/runtime.cpp](oneflow/core/job/runtime.cpp)
- [oneflow/core/job/session.cpp](oneflow/core/job/session.cpp)
- [oneflow/core/job/session.h](oneflow/core/job/session.h)
- [oneflow/core/kernel/boxing_kernel.cpp](oneflow/core/kernel/boxing_kernel.cpp)
- [oneflow/core/kernel/kernel.cpp](oneflow/core/kernel/kernel.cpp)
- [oneflow/core/kernel/kernel.h](oneflow/core/kernel/kernel.h)
- [oneflow/core/kernel/kernel.proto](oneflow/core/kernel/kernel.proto)
- [oneflow/core/operator/op_attribute.proto](oneflow/core/operator/op_attribute.proto)
- [oneflow/core/operator/op_conf.proto](oneflow/core/operator/op_conf.proto)
- [oneflow/core/operator/operator.cpp](oneflow/core/operator/operator.cpp)
- [oneflow/core/operator/operator.h](oneflow/core/operator/operator.h)
- [oneflow/core/register/blob.cpp](oneflow/core/register/blob.cpp)
- [oneflow/core/register/blob.h](oneflow/core/register/blob.h)
- [oneflow/core/register/blob_desc.cpp](oneflow/core/register/blob_desc.cpp)
- [oneflow/core/register/blob_desc.h](oneflow/core/register/blob_desc.h)
- [oneflow/core/register/blob_desc.proto](oneflow/core/register/blob_desc.proto)
- [oneflow/core/thread/thread.cpp](oneflow/core/thread/thread.cpp)
- [oneflow/core/thread/thread.h](oneflow/core/thread/thread.h)
- [oneflow/core/thread/thread_manager.cpp](oneflow/core/thread/thread_manager.cpp)
- [oneflow/core/thread/thread_manager.h](oneflow/core/thread/thread_manager.h)
- [oneflow/user/kernels/distributions/distribution_template_util.cuh](oneflow/user/kernels/distributions/distribution_template_util.cuh)
- [oneflow/user/kernels/random_mask_generator.cpp](oneflow/user/kernels/random_mask_generator.cpp)
- [oneflow/user/kernels/random_mask_generator.cu](oneflow/user/kernels/random_mask_generator.cu)
- [oneflow/user/kernels/random_seed_util.cpp](oneflow/user/kernels/random_seed_util.cpp)
- [oneflow/user/kernels/random_seed_util.h](oneflow/user/kernels/random_seed_util.h)
- [python/oneflow/cuda/__init__.py](python/oneflow/cuda/__init__.py)
- [python/oneflow/cuda/_utils.py](python/oneflow/cuda/_utils.py)
- [python/oneflow/cuda/random.py](python/oneflow/cuda/random.py)
- [python/oneflow/framework/generator.py](python/oneflow/framework/generator.py)
- [python/oneflow/test/graph/test_graph_normal_inplace.py](python/oneflow/test/graph/test_graph_normal_inplace.py)
- [python/oneflow/test/misc/test_env_cuda.py](python/oneflow/test/misc/test_env_cuda.py)
- [python/oneflow/test/modules/test_generator.py](python/oneflow/test/modules/test_generator.py)

</details>



This page provides a comprehensive overview of OneFlow's core architecture - how the system is structured, how data flows through it, and how it compiles and executes deep learning computations. This document focuses on the foundational components and their interactions in the OneFlow distributed deep learning framework.

## High-Level Architecture Overview

OneFlow's architecture is organized into three primary layers, with specific systems handling different aspects of the deep learning workflow.

```mermaid
graph TD
    subgraph "User Interface"
        PythonAPI["Python API"]
        TensorOps["Tensor Operations"]
        NNModules["Neural Network Modules"]
        StaticGraph["Static Graph (nn.Graph)"]
    end
    
    subgraph "Core Engine"
        Tensors["Tensor System"]
        Operators["Operator System"]
        Kernels["Kernel System"]
        Autograd["Autograd System"]
        JobCompilation["Job Compilation"]
        RuntimeExec["Runtime Execution"]
    end
    
    subgraph "Infrastructure"
        BuildSystem["Build System"]
        MemoryMgmt["Memory Management"]
        EnvInit["Environment Initialization"]
    end
    
    PythonAPI --> Tensors
    TensorOps --> Operators
    NNModules --> Operators
    StaticGraph --> JobCompilation
    
    Tensors --> Kernels
    Operators --> Kernels
    Autograd --> Operators
    JobCompilation --> RuntimeExec
    Kernels --> RuntimeExec
    
    EnvInit --> RuntimeExec
    MemoryMgmt --> Tensors
    MemoryMgmt --> RuntimeExec

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class PythonAPI,TensorOps,NNModules,StaticGraph,Tensors,Operators,Kernels,Autograd,JobCompilation,RuntimeExec,BuildSystem,MemoryMgmt,EnvInit plain
```

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/job/job_build_and_infer_ctx.h](), [oneflow/core/job/runtime.cpp](), [oneflow/core/kernel/kernel.h]()

### Logical Execution Flow

The following diagram illustrates the logical flow of execution in OneFlow, from defining a model to executing it:

```mermaid
flowchart LR
    subgraph "Model Definition"
        PythonAPI["Python API"] --> NNModules["nn.Module"]
        NNModules --> StaticGraph["nn.Graph"]
    end
    
    subgraph "Compilation"
        StaticGraph --> Job["Job"]
        Job --> OpGraph["OpGraph"]
        OpGraph --> TaskGraph["TaskGraph"]
        TaskGraph --> Plan["Plan"]
    end
    
    subgraph "Execution"
        Plan --> Runtime["Runtime"]
        Runtime --> ThreadMgr["ThreadManager"]
        ThreadMgr --> Actors["Actors"]
        Actors --> Kernels["Kernels"]
        Kernels --> Regst["Registers/Blobs"]
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class PythonAPI,NNModules,StaticGraph,Job,OpGraph,TaskGraph,Plan,Runtime,ThreadMgr,Actors,Kernels,Regst plain
```

Sources: [oneflow/core/job/oneflow.cpp](), [oneflow/core/job/job_build_and_infer_ctx.cpp](), [oneflow/core/graph/op_graph.cpp](), [oneflow/core/job/runtime.cpp]()

## Component Hierarchy and Core Concepts

### Job System

The Job is the top-level abstraction in OneFlow, representing a complete computation graph:

```mermaid
classDiagram
    class Job {
        DLNetConf net
        Placement placement
        JobConfigProto job_conf
        JobParallelViewConf job_parallel_view_conf
        JobHelperConf helper
    }
    
    class OperatorConf {
        string name
        string device_tag
        repeated string ctrl_in_op_name
        oneof op_type
    }
    
    class JobDesc {
        int64_t job_id()
        string job_name()
        DataType DefaultDataType()
        bool IsTrain()
    }
    
    Job --> OperatorConf : contains
    Job --> JobDesc : describes
    
    class OpNode {
        Symbol~ParallelDesc~ parallel_desc_
        shared_ptr~Operator~ op_
        HashSet~string~ ibns_
        HashMap~LogicalBlobId, OpNode*~ lbi2source_node_
    }
    
    class OpGraph {
        vector~string~ op_names_
        HashMap~string, OpNode*~ op_name2op_node_
    }
    
    OpGraph --> OpNode : contains

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Job,OperatorConf,JobDesc,OpNode,OpGraph plain
```

Sources: [oneflow/core/job/job.proto](), [oneflow/core/job/job_desc.h](), [oneflow/core/graph/op_graph.h]()

The Job contains:
- A network of operators (`net`)
- Placement information about where operators will run (`placement`)
- Configuration parameters (`job_conf`)
- Parallel execution view information (`job_parallel_view_conf`)
- Helper configurations for compilation (`helper`)

### Operator System

Operators are the fundamental computational units in OneFlow:

```mermaid
classDiagram
    class Operator {
        shared_ptr~OperatorConf~ op_conf_
        DeviceType device_type_
        PbRpf~string~ input_bns_
        PbRpf~string~ output_bns_
        PbRpf~string~ tmp_bns_
        
        LogicalBlobId BnInOp2Lbi(string)
        Maybe~void~ InferLogicalOutBlobDescs()
        Maybe~void~ InferBlobDescsIf()
    }
    
    class OperatorConf {
        string name
        string device_tag
        oneof op_type
    }
    
    class UserOpConf {
        string op_type_name
        map<string, AttrValue> attr
        map<string, string> input
        map<string, string> output
    }
    
    class BoxingOpConf {
        LogicalBlobId lbi
        int32 in_num
        int32 out_num
        oneof in_box
        oneof out_box
    }
    
    Operator --> OperatorConf : contains
    OperatorConf --> UserOpConf : may contain
    OperatorConf --> BoxingOpConf : may contain

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Operator,OperatorConf,UserOpConf,BoxingOpConf plain
```

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/operator/op_conf.proto]()

The Operator class:
- Contains an `OperatorConf` that defines its behavior
- Has input, output, and temporary "blob names" (`input_bns_`, `output_bns_`, `tmp_bns_`)
- Maps blob names to Logical Blob IDs (`BnInOp2Lbi`)
- Infers the shapes and data types of output blobs

### Kernel System

Kernels implement the actual computation for operators:

```mermaid
classDiagram
    class Kernel {
        KernelConf kernel_conf_
        
        void Init(KernelConf, KernelContext*)
        void Launch(KernelContext*) const
        void Forward(KernelContext*) const
        void ForwardHeader(KernelContext*) const
        virtual void ForwardDataContent(KernelContext*) const
    }
    
    class KernelConf {
        DataType data_type
        bool all_blobs_are_static
        DTypeSignature dtype_signature
        ParallelContext parallel_ctx
        OpAttribute op_attribute
        oneof kernel_type
    }
    
    class UserKernelConf {
        map<string, BlobDescProto> bn_in_op2blob_desc
    }
    
    Kernel --> KernelConf : contains
    KernelConf --> UserKernelConf : may contain

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Kernel,KernelConf,UserKernelConf plain
```

Sources: [oneflow/core/kernel/kernel.h](), [oneflow/core/kernel/kernel.cpp](), [oneflow/core/kernel/kernel.proto]()

The Kernel class:
- Is initialized with a `KernelConf` that configures its behavior
- Has a `Launch` method that performs the computation
- Forward method splits into `ForwardHeader` (for shape inference) and `ForwardDataContent` (for actual computation)

### Compilation Pipeline

OneFlow's compilation pipeline transforms a Job into an executable Plan:

```mermaid
flowchart LR
    subgraph "Compilation Steps"
        Job[("Job\n(OperatorConf)")]
        OpGraph["OpGraph\n(OpNode, OpEdge)"]
        TaskGraph["TaskGraph\n(TaskNode)"]
        Plan["Plan\n(TaskProto)"]
        
        Job -->|"Build and Infer"| OpGraph
        OpGraph -->|"Convert to Tasks"| TaskGraph
        TaskGraph -->|"Optimize and Build"| Plan
    end
    
    subgraph "Task Graph Optimization"
        TG1["ProduceAllRegsts"]
        TG2["ConsumeAllRegsts"]
        TG3["Build"]
        TG4["EnableInplaceMem"]
        TG5["MergeChain"]
        
        TG1 --> TG2 --> TG3 --> TG4 --> TG5
    end
    
    TaskGraph --- TG1

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Job,OpGraph,TaskGraph,Plan,TG1,TG2,TG3,TG4,TG5 plain
```

Sources: [oneflow/core/job/oneflow.cpp:185-202](), [oneflow/core/graph/op_graph.cpp]()

The compilation process involves:
1. Creating an OpGraph that represents data dependencies between operators
2. Transforming the OpGraph into a TaskGraph that represents execution units
3. Optimizing the TaskGraph (register allocation, memory sharing, etc.)
4. Building a Plan that can be executed by the runtime

### Execution Model

OneFlow uses an actor-based execution model:

```mermaid
flowchart TB
    subgraph "Runtime System"
        Plan["Plan"]
        Runtime["Runtime"]
        ThreadMgr["ThreadManager"]
        Threads["Threads"]
        
        Plan --> Runtime
        Runtime -->|"Manage"| ThreadMgr
        ThreadMgr -->|"Manage"| Threads
    end
    
    subgraph "Execution Units"
        Actors["Actors"]
        Kernels["Kernels"]
        Blobs["Blobs"]
        RegstMgr["RegisterManager"]
        
        Threads -->|"Execute"| Actors
        Actors -->|"Launch"| Kernels
        Actors -->|"Access"| RegstMgr
        RegstMgr -->|"Manage"| Blobs
        Kernels -->|"Read/Write"| Blobs
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Plan,Runtime,ThreadMgr,Threads,Actors,Kernels,Blobs,RegstMgr plain
```

Sources: [oneflow/core/job/runtime.cpp](), [oneflow/core/thread/thread_manager.cpp](), [oneflow/core/register/blob.h]()

The execution model consists of:
1. A Runtime that executes a Plan
2. A ThreadManager that manages threads for execution
3. Actors that perform computations
4. Kernels that implement specific operations
5. Blobs that store tensor data
6. A RegisterManager that manages memory for blobs

### Data Representation: Blob System

Blobs are OneFlow's fundamental data structure for tensors:

```mermaid
classDiagram
    class Blob {
        BlobAccessChecker* blob_access_checker_
        MemoryCase mem_case_
        BlobDesc* blob_desc_
        void* dptr_
        char* header_ptr_
        int64_t storage_offset_
        
        T* dptr~T~() const
        T* mut_dptr~T~()
        ShapeView shape() const
        MutShapeView* mut_shape_view()
    }
    
    class BlobDesc {
        Symbol~Shape~ shape_
        Symbol~Stride~ stride_
        DataType data_type_
        MemoryFormat memory_format_
        bool is_dynamic_
        
        const Shape& shape() const
        const Stride& stride() const
        size_t ByteSizeOfBlobBody() const
    }
    
    Blob --> BlobDesc : references

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Blob,BlobDesc plain
```

Sources: [oneflow/core/register/blob.h](), [oneflow/core/register/blob.cpp](), [oneflow/core/register/blob_desc.h](), [oneflow/core/register/blob_desc.cpp]()

The Blob system consists of:
- `Blob`: Contains data pointer and metadata
- `BlobDesc`: Describes the shape, stride, data type, and memory format
- Access mechanisms for both header (metadata) and body (tensor data)

## Distributed Execution and Parallelism

OneFlow employs sophisticated parallelism strategies through its SBP (Split, Broadcast, Partial) system:

```mermaid
classDiagram
    class ParallelDesc {
        DeviceType device_type
        Symbol~Shape~ hierarchy
        HashMap~int64_t, HashSet~int64_t~~ machine_id2device_id_set_
        
        int64_t parallel_num() const
        DeviceType device_type() const
    }
    
    class SbpParallel {
        oneof parallel_type {
            SplitParallel split_parallel
            BroadcastParallel broadcast_parallel
            PartialParallel partial_parallel
        }
    }
    
    class NdSbp {
        repeated SbpParallel sbp_parallel
    }
    
    class OpNode {
        SbpParallel SbpParallel4Lbi(LogicalBlobId)
        NdSbp NdSbp4Lbi(LogicalBlobId)
    }
    
    OpNode --> ParallelDesc : has
    OpNode --> SbpParallel : uses
    OpNode --> NdSbp : uses
    NdSbp --> SbpParallel : contains

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class ParallelDesc,SbpParallel,NdSbp,OpNode plain
```

Sources: [oneflow/core/job/sbp_parallel.proto](), [oneflow/core/graph/op_graph.h](), [oneflow/core/graph/op_graph.cpp]()

The distributed execution model uses:
- `ParallelDesc`: Describes how operators are distributed across devices
- `SbpParallel`: Defines data parallelism strategy (Split, Broadcast, or Partial)
- `NdSbp`: Extends SBP to multi-dimensional parallelism
- Boxing operations for communication between different parallelism strategies

## Compilation Pipeline in Detail

The compilation process transforms high-level operations into executable tasks:

### 1. Job Building and Inference

```mermaid
flowchart TD
    subgraph "Job Building"
        OpConf["OperatorConf\n(User Definition)"]
        Job["Job\n(Network of Operators)"]
        JobCtx["JobBuildAndInferCtx"]
        
        OpConf -->|"AddOp"| JobCtx
        JobCtx -->|"Builds"| Job
    end
    
    subgraph "Shape and Type Inference"
        LBDesc["Logical Blob Descriptors"]
        ParallelDesc["Parallel Descriptors"]
        SbpSignature["SBP Signatures"]
        
        JobCtx -->|"Infers"| LBDesc
        JobCtx -->|"Assigns"| ParallelDesc
        JobCtx -->|"Infers"| SbpSignature
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class OpConf,Job,JobCtx,LBDesc,ParallelDesc,SbpSignature plain
```

Sources: [oneflow/core/job/job_build_and_infer_ctx.cpp](), [oneflow/core/job/job_build_and_infer_ctx.h]()

The job building process:
1. Adds operators to the job
2. Infers shapes and data types for all tensors (logical blobs)
3. Assigns parallel execution strategies
4. Builds a complete Job ready for further compilation

### 2. OpGraph Construction

```mermaid
flowchart TD
    subgraph "OpGraph Construction"
        Job["Job"]
        OpGraphObj["OpGraph"]
        OpNodes["OpNodes"]
        OpEdges["OpEdges"]
        
        Job -->|"InitNodes"| OpNodes
        Job -->|"InitEdges"| OpEdges
        OpNodes --> OpGraphObj
        OpEdges --> OpGraphObj
    end
    
    subgraph "Operator Inference"
        LogicalBlobDesc["Logical Blob Descriptors"]
        TimeShape["Time Shape"]
        
        OpGraphObj -->|"InferLogicalBlobDesc"| LogicalBlobDesc
        OpGraphObj -->|"InferTimeShape"| TimeShape
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Job,OpGraphObj,OpNodes,OpEdges,LogicalBlobDesc,TimeShape plain
```

Sources: [oneflow/core/graph/op_graph.cpp:183-206]()

The OpGraph construction:
1. Creates OpNode for each operator in the Job
2. Connects OpNodes with OpEdges based on data dependencies
3. Performs additional inference on the complete graph
4. Checks that the graph is a directed acyclic graph (DAG)

### 3. Compilation to Plan

```mermaid
flowchart TD
    subgraph "Compile Process"
        OpGraph["OpGraph"]
        TaskGraph["TaskGraph"]
        Plan["Plan"]
        
        OpGraph -->|"Convert"| TaskGraph
        TaskGraph -->|"Compile"| Plan
    end
    
    subgraph "Plan Distribution"
        MasterPlan["Master Plan"]
        WorkerPlans["Worker Plans"]
        PushPlan["PushPlan"]
        PullPlan["PullPlan"]
        
        Plan -->|"Master builds"| MasterPlan
        MasterPlan -->|"Distribute"| PushPlan
        PushPlan --> WorkerPlans
        WorkerPlans -->|"Workers load"| PullPlan
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class OpGraph,TaskGraph,Plan,MasterPlan,WorkerPlans,PushPlan,PullPlan plain
```

Sources: [oneflow/core/job/oneflow.cpp:101-184]()

The compilation to Plan:
1. Converts the OpGraph to a TaskGraph with executable tasks
2. Compiles the TaskGraph to a Plan
3. The master process distributes the Plan to worker processes
4. Each worker pulls its portion of the Plan

## Runtime Execution Model

The runtime system executes the compiled Plan:

```mermaid
flowchart TD
    subgraph "Runtime Initialization"
        Plan["Plan"]
        Runtime["Runtime"]
        RegstMgr["Register Manager"]
        ThreadMgr["Thread Manager"]
        Tasks["Task Protos"]
        
        Plan -->|"Initialize"| Runtime
        Runtime -->|"Add Plan"| RegstMgr
        Runtime -->|"Add Threads"| ThreadMgr
        Plan -->|"Extract"| Tasks
    end
    
    subgraph "Actor Execution"
        HandoutTasks["Handout Tasks"]
        ConstructActors["Construct Actors"]
        StartActors["Start Actors"]
        
        Tasks -->|"Distribute"| HandoutTasks
        HandoutTasks -->|"Build"| ConstructActors
        ConstructActors -->|"Command"| StartActors
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Plan,Runtime,RegstMgr,ThreadMgr,Tasks,HandoutTasks,ConstructActors,StartActors plain
```

Sources: [oneflow/core/job/runtime.cpp:62-116]()

The runtime execution:
1. Initializes the Runtime with a Plan
2. Sets up the Register Manager for memory management
3. Sets up the Thread Manager for task execution
4. Hands out tasks to threads
5. Constructs actors to execute the tasks
6. Starts execution by sending commands to source actors

### Actor System

Actors are the execution units that perform computations:

```mermaid
flowchart LR
    subgraph "Actor Architecture"
        Actor["Actor"]
        Kernel["Kernel"]
        RegstMgr["Register Manager"]
        Regst["Register (Blob Container)"]
        Blob["Blob (Tensor Data)"]
        
        Actor -->|"Uses"| Kernel
        Actor -->|"Accesses"| RegstMgr
        RegstMgr -->|"Manages"| Regst
        Regst -->|"Contains"| Blob
        Kernel -->|"Operates on"| Blob
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class Actor,Kernel,RegstMgr,Regst,Blob plain
```

Sources: [oneflow/core/kernel/kernel.cpp](), [oneflow/core/register/blob.h]()

The actor system:
1. Actors receive messages through a message-passing system
2. They use kernels to perform computations on blobs
3. Blobs are contained in registers managed by the Register Manager
4. After computation, actors send messages to downstream actors

## Memory Management

OneFlow uses a sophisticated memory management system:

```mermaid
flowchart TD
    subgraph "Memory Management"
        RegstMgr["Register Manager"]
        MemAlloc["Memory Allocator"]
        MemBlocks["Memory Blocks"]
        Chunks["Memory Chunks"]
        
        RegstMgr -->|"Uses"| MemAlloc
        MemAlloc -->|"Manages"| MemBlocks
        MemBlocks -->|"Contains"| Chunks
    end
    
    subgraph "Blob Memory Layout"
        Blob["Blob"]
        Header["Header (Shape)"]
        Body["Body (Tensor Data)"]
        
        Blob -->|"Contains"| Header
        Blob -->|"Contains"| Body
    end

    classDef plain fill:#ddd,stroke:#000,stroke-width:1px
    class RegstMgr,MemAlloc,MemBlocks,Chunks,Blob,Header,Body plain
```

Sources: [oneflow/core/register/blob.h](), [oneflow/core/register/blob_desc.cpp:97-117]()

The memory management system:
1. Allocates memory blocks for registers
2. Efficiently reuses memory through memory sharing algorithms
3. Manages blob memory layout with header (metadata) and body (tensor data)
4. Aligns memory to optimize performance

## Summary

OneFlow's architecture is designed to efficiently compile and execute deep learning computations across distributed systems. The architecture consists of:

1. A **Job system** that defines the computation graph
2. An **Operator system** that defines the computations
3. A **Kernel system** that implements the computations
4. A **Compilation pipeline** that transforms Jobs to Plans
5. A **Runtime system** with actor-based execution
6. A **Parallelism system** for distributed execution
7. A **Blob system** for tensor representation

This architecture enables OneFlow to efficiently execute deep learning models with a high degree of parallelism and optimization.

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/job/job_build_and_infer_ctx.cpp](), [oneflow/core/graph/op_graph.cpp](), [oneflow/core/job/runtime.cpp](), [oneflow/core/kernel/kernel.h](), [oneflow/core/register/blob.h]()

---

