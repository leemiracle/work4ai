<!-- source: DeepWiki mcp.deepwiki.com · repo Oneflow-Inc/oneflow · page 4 Operator System · fetched 2026-11-17 -->

# Operator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oneflow/core/framework/framework.h](oneflow/core/framework/framework.h)
- [oneflow/core/framework/infer_util.cpp](oneflow/core/framework/infer_util.cpp)
- [oneflow/core/framework/infer_util.h](oneflow/core/framework/infer_util.h)
- [oneflow/core/framework/op_kernel.cpp](oneflow/core/framework/op_kernel.cpp)
- [oneflow/core/framework/op_kernel.h](oneflow/core/framework/op_kernel.h)
- [oneflow/core/framework/op_kernel_infer_cache.cpp](oneflow/core/framework/op_kernel_infer_cache.cpp)
- [oneflow/core/framework/op_kernel_infer_cache.h](oneflow/core/framework/op_kernel_infer_cache.h)
- [oneflow/core/framework/user_op_conf.cpp](oneflow/core/framework/user_op_conf.cpp)
- [oneflow/core/framework/user_op_conf.h](oneflow/core/framework/user_op_conf.h)
- [oneflow/core/framework/user_op_conf.proto](oneflow/core/framework/user_op_conf.proto)
- [oneflow/core/framework/user_op_def.proto](oneflow/core/framework/user_op_def.proto)
- [oneflow/core/framework/user_op_registry.cpp](oneflow/core/framework/user_op_registry.cpp)
- [oneflow/core/framework/user_op_registry.h](oneflow/core/framework/user_op_registry.h)
- [oneflow/core/graph/exec_graph.cpp](oneflow/core/graph/exec_graph.cpp)
- [oneflow/core/graph/exec_graph.h](oneflow/core/graph/exec_graph.h)
- [oneflow/core/graph/op_graph.cpp](oneflow/core/graph/op_graph.cpp)
- [oneflow/core/graph/op_graph.h](oneflow/core/graph/op_graph.h)
- [oneflow/core/kernel/boxing_kernel.cpp](oneflow/core/kernel/boxing_kernel.cpp)
- [oneflow/core/kernel/cuda_graph_support.h](oneflow/core/kernel/cuda_graph_support.h)
- [oneflow/core/kernel/kernel.cpp](oneflow/core/kernel/kernel.cpp)
- [oneflow/core/kernel/kernel.h](oneflow/core/kernel/kernel.h)
- [oneflow/core/kernel/kernel.proto](oneflow/core/kernel/kernel.proto)
- [oneflow/core/kernel/kernel_context.h](oneflow/core/kernel/kernel_context.h)
- [oneflow/core/kernel/user_kernel.cpp](oneflow/core/kernel/user_kernel.cpp)
- [oneflow/core/kernel/user_kernel.h](oneflow/core/kernel/user_kernel.h)
- [oneflow/core/operator/op_attribute.proto](oneflow/core/operator/op_attribute.proto)
- [oneflow/core/operator/op_conf.proto](oneflow/core/operator/op_conf.proto)
- [oneflow/core/operator/operator.cpp](oneflow/core/operator/operator.cpp)
- [oneflow/core/operator/operator.h](oneflow/core/operator/operator.h)
- [oneflow/core/operator/user_op.cpp](oneflow/core/operator/user_op.cpp)
- [oneflow/core/operator/user_op.h](oneflow/core/operator/user_op.h)
- [oneflow/core/register/blob.cpp](oneflow/core/register/blob.cpp)
- [oneflow/core/register/blob.h](oneflow/core/register/blob.h)
- [oneflow/core/register/blob_desc.cpp](oneflow/core/register/blob_desc.cpp)
- [oneflow/core/register/blob_desc.h](oneflow/core/register/blob_desc.h)
- [oneflow/core/register/blob_desc.proto](oneflow/core/register/blob_desc.proto)
- [oneflow/user/ops/copy_op.cpp](oneflow/user/ops/copy_op.cpp)

</details>



The Operator System in OneFlow is a fundamental subsystem that defines the computational operations performed on tensors. It serves as the bridge between the Tensor System, which manages data representations, and the Kernel System, which implements the actual execution logic. This document explains the architecture, components, and processes of the Operator System.

## Purpose and Scope

The Operator System is responsible for:

1. Defining the interface for all computational operations
2. Managing operator configurations
3. Inferring shapes, data types, and other properties of tensors flowing through operators
4. Supporting distributed execution through SBP (Split, Broadcast, Partial) signatures
5. Connecting operators to form computation graphs

For information about tensor representation, see [Tensor System](#3). For details about operator execution implementation, see [Kernel System](#4.3).

## Operator System Architecture

The Operator System consists of several key components that work together to define computations and create an executable graph.

```mermaid
graph TD
    subgraph "Operator System"
        OperatorConf["OperatorConf (Configuration)"]
        Operator["Operator (Base Class)"]
        UserOp["UserOp"]
        SystemOp["SystemOp (Built-in)"]
        OpNode["OpNode"]
        OpEdge["OpEdge"]
        OpGraph["OpGraph"]
    end
    
    subgraph "Related Systems"
        Kernel["Kernel System"]
        Tensor["Tensor System"]
        BlobDesc["BlobDesc"]
    end
    
    OperatorConf -->|configures| Operator
    Operator -->|derives| UserOp
    Operator -->|derives| SystemOp
    OpNode -->|wraps| Operator
    OpEdge -->|connects| OpNode
    OpGraph -->|contains| OpNode
    OpGraph -->|contains| OpEdge
    Operator -->|uses| BlobDesc
    Operator -->|executed by| Kernel
    BlobDesc -->|describes| Tensor
```

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/operator/operator.cpp](), [oneflow/core/graph/op_graph.h](), [oneflow/core/graph/op_graph.cpp]()

### Key Components

#### 1. Operator

The `Operator` class is the foundational component that defines what computation should be performed. It is an abstract base class from which all specific operator types are derived.

Key responsibilities:
- Managing input and output blobs
- Inferring shapes and data types of output blobs
- Supporting distributed execution through SBP signatures
- Providing a common interface for all computational operations

```mermaid
classDiagram
    class Operator {
        -op_conf_: shared_ptr~OperatorConf~
        -input_bns_: PbRpf~string~
        -output_bns_: PbRpf~string~
        -tmp_bns_: PbRpf~string~
        +Init(op_conf: OperatorConf): Maybe~void~
        +InferLogicalOutBlobDescsIf(): Maybe~void~
        +InferBlobDescsIf(): Maybe~void~
        +InferSbpSignatureIf(): Maybe~void~
        +input_bns(): PbRpf~string~
        +output_bns(): PbRpf~string~
    }
    
    class UserOp {
        +InitFromOpConf(): Maybe~void~
        +user_op_conf(): UserOpConfWrapper
    }
    
    class SystemOp {
        +InitFromOpConf(): Maybe~void~
    }
    
    Operator <|-- UserOp
    Operator <|-- SystemOp
```

Sources: [oneflow/core/operator/operator.h:41-342](), [oneflow/core/operator/user_op.h]()

#### 2. OperatorConf

The `OperatorConf` protobuf message defines the configuration of an operator, including its name, type, inputs, outputs, and attributes. It serves as a blueprint for creating operator instances.

Key fields:
```
message OperatorConf {
  required string name = 1;
  optional string device_tag = 4;
  repeated string ctrl_in_op_name = 7;
  optional int64 scope_symbol_id = 8;
  oneof op_type {
    // system ops
    VariableOpConf variable_conf = 122;
    InputOpConf input_conf = 137;
    OutputOpConf output_conf = 138;
    // user-defined ops
    UserOpConf user_conf = 199;
    // other system ops...
  }
}
```

Sources: [oneflow/core/operator/op_conf.proto:392-464]()

#### 3. OpGraph and OpNode

The `OpGraph` represents the entire computation graph composed of operators. Each node in the graph (`OpNode`) wraps an operator, and edges (`OpEdge`) represent data flow between operators.

Key responsibilities:
- Building the computation graph from operator configurations
- Inferring logical blob descriptions throughout the graph
- Managing dependencies between operators
- Supporting traversal and analysis of the computation graph

```mermaid
classDiagram
    class OpGraph {
        -op_name2op_node_: HashMap~string, OpNode*~
        +OpNode4OpName(name: string): OpNode*
        +GetLogicalBlobDesc(lbi: LogicalBlobId): BlobDesc&
        +Init(job: Job): Maybe~void~
        +InferLogicalBlobDesc(job: Job): Maybe~void~
    }
    
    class OpNode {
        -op_: shared_ptr~Operator~
        -parallel_desc_: Symbol~ParallelDesc~
        +LogicalBlobDesc4Lbi(lbi: LogicalBlobId): BlobDesc&
        +SbpParallel4Lbi(lbi: LogicalBlobId): SbpParallel&
        +NdSbp4Lbi(lbi: LogicalBlobId): NdSbp&
    }
    
    class OpEdge {
        -lbis_: shared_ptr~vector~LogicalBlobId~~
        -lbi2obn_: shared_ptr~HashMap~LogicalBlobId, string~~
        -lbi2ibns_: shared_ptr~HashMap~LogicalBlobId, vector~string~~~
        +lbis(): vector~LogicalBlobId~&
        +NeedBoxing(): bool
    }
    
    OpGraph o-- "many" OpNode
    OpGraph o-- "many" OpEdge
    OpNode -- OpEdge: connected by
```

Sources: [oneflow/core/graph/op_graph.h:34-160](), [oneflow/core/graph/op_graph.cpp:82-541]()

## Operator Lifecycle

The lifecycle of an operator in OneFlow involves several stages, from registration to execution:

```mermaid
sequenceDiagram
    participant User
    participant Registry
    participant OpGraph
    participant Operator
    participant Kernel
    
    User->>Registry: Register operator type
    Note over Registry: REGISTER_OP, REGISTER_USER_OP
    User->>OpGraph: Create operator instance
    OpGraph->>Operator: Construct operator
    Operator->>Operator: Init(op_conf)
    Operator->>Operator: InitFromOpConf()
    Operator->>Operator: InferLogicalOutBlobDescsIf()
    Operator->>Operator: InferSbpSignatureIf()
    OpGraph->>Kernel: Create kernel for operator
    Kernel->>Kernel: Init(kernel_conf)
    Kernel->>Kernel: Forward execution
    Note over Kernel: ForwardHeader(), ForwardDataContent()
```

Sources: [oneflow/core/operator/operator.cpp:63-75](), [oneflow/core/kernel/kernel.cpp:46-70]()

## Operator Configuration System

Operators are configured through protobuf messages that define their inputs, outputs, attributes, and other properties. The configuration system enables a declarative approach to building computational graphs.

```mermaid
classDiagram
    class OperatorConf {
        +string name
        +string device_tag
        +repeated string ctrl_in_op_name
        +oneof op_type
    }
    
    class UserOpConf {
        +string op_type_name
        +map<string, ListString> input
        +map<string, ListString> output
        +map<string, AttrValue> attr
    }
    
    class SystemOpConf {
        +various system op configurations
    }
    
    OperatorConf *-- UserOpConf: contains for user ops
    OperatorConf *-- SystemOpConf: contains for system ops
```

Sources: [oneflow/core/operator/op_conf.proto:392-464](), [oneflow/core/framework/user_op_conf.proto]()

## Operator Types

OneFlow supports two main categories of operators:

### 1. System Operators

Built-in operators provided by OneFlow for essential operations:
- `VariableOp`: Manages model parameters
- `InputOp`: Handles inputs to the model
- `OutputOp`: Handles outputs from the model
- `BoxingOp`: Redistribution in distributed training
- Various utility operators (`CopyOp`, `CastOp`, etc.)

System operators are registered with the `REGISTER_OP` macro and are defined in the core framework.

Sources: [oneflow/core/operator/op_conf.proto:29-463]()

### 2. User Operators

Custom operators defined through the user op registration API:
- Neural network layers (convolution, normalization, etc.)
- Mathematical operations (add, multiply, etc.)
- Data manipulation (reshape, transpose, etc.)

User operators are registered with the `REGISTER_USER_OP` macro and can be extended by users.

Sources: [oneflow/core/framework/user_op_registry.h](), [oneflow/user/ops/copy_op.cpp:52-72]()

## Operator Registration

Operators are registered with the framework to define their interface and behavior:

```cpp
// System operator registration
REGISTER_OP(OperatorConf::kXxxOpTypeCase, XxxOp);

// User operator registration
REGISTER_USER_OP("op_type_name")
    .Input("input_name")
    .Output("output_name")
    .Attr<AttrType>("attr_name", default_value)
    .SetTensorDescInferFn([](user_op::InferContext* ctx) {
        // Infer shapes and data types
        return Maybe<void>::Ok();
    })
    .SetGetSbpFn([](user_op::SbpContext* ctx) {
        // Define SBP signatures for distributed execution
        return Maybe<void>::Ok();
    });
```

Sources: [oneflow/core/operator/operator.h:372-386](), [oneflow/core/framework/user_op_registry.cpp:40-69]()

## Inference Mechanisms

Operators must implement several inference mechanisms:

### 1. Shape and Data Type Inference

Determines the shapes and data types of output blobs based on input blobs:

```cpp
// For system operators
Maybe<void> InferLogicalOutBlobDescs(
    const std::function<BlobDesc*(const std::string&)>& BlobDesc4BnInOp,
    const ParallelDesc& parallel_desc) const;

// For user operators
Maybe<void> InferLogicalTensorDesc(user_op::InferContext* ctx);
```

Sources: [oneflow/core/operator/operator.cpp:339-345](), [oneflow/user/ops/copy_op.cpp:52-56]()

### 2. SBP Inference

Determines how data is distributed for parallel execution:

```cpp
// For system operators
Maybe<void> GetSbpSignatures(
    const std::function<Maybe<const BlobDesc&>(const std::string&)>& LogicalBlobDesc4Ibn,
    SbpSignatureList* sbp_sig_list) const;

// For user operators
Maybe<void> GetSbp(user_op::SbpContext* ctx);
```

Sources: [oneflow/core/operator/operator.cpp:496-508](), [oneflow/user/ops/copy_op.cpp:63-73]()

## Distributed Execution (SBP System)

OneFlow uses the SBP (Split, Broadcast, Partial) concept for distributed execution. Each operator must define its SBP signatures, which specify how inputs and outputs are distributed across devices.

```mermaid
graph TD
    subgraph "SBP Types"
        Split["Split(axis)"]
        Broadcast["Broadcast"]
        Partial["Partial"]
    end
    
    subgraph "Operator"
        Input -->|SBP config| Op
        Op -->|SBP config| Output
    end
    
    SbpParallel -->|configures| Input
    SbpParallel -->|configures| Output
    
    Split -->|type of| SbpParallel
    Broadcast -->|type of| SbpParallel
    Partial -->|type of| SbpParallel
```

Sources: [oneflow/core/job/sbp_parallel.proto](), [oneflow/core/operator/operator.cpp:665-707]()

## Execution Process

Operators are executed through kernels, which implement the actual computation logic for specific devices:

1. **Kernel Creation**: A kernel is created for each operator based on its type and the target device.
2. **Initialization**: The kernel is initialized with the operator's configuration.
3. **Execution**: The kernel executes the operator's computation through:
   - `ForwardHeader()`: Infers and sets output shapes
   - `ForwardDataContent()`: Performs the actual computation
   - `BackwardDataContent()` (for training): Computes gradients

Sources: [oneflow/core/kernel/kernel.h:30-66](), [oneflow/core/kernel/kernel.cpp:59-79]()

## Blobs: The Data Containers

Operators process and produce `Blob` objects, which are containers for tensor data. The properties of blobs are described by `BlobDesc` objects, which include:

- Shape: The dimensions of the tensor
- Data type: The type of data (float, int, etc.)
- Memory format: How data is laid out in memory
- Stride: For non-contiguous tensors

```mermaid
classDiagram
    class Blob {
        -blob_desc_: BlobDesc*
        -dptr_: void*
        -header_ptr_: char*
        +data_type(): DataType
        +shape(): ShapeView&
        +dptr~T~(): T*
        +mut_dptr~T~(): T*
    }
    
    class BlobDesc {
        -shape_: Symbol~Shape~
        -stride_: Symbol~Stride~
        -data_type_: DataType
        -is_dynamic_: bool
        +shape(): Shape&
        +data_type(): DataType
        +is_dynamic(): bool
        +memory_format(): MemoryFormat
    }
    
    Blob o-- BlobDesc: described by
```

Sources: [oneflow/core/register/blob.h:47-142](), [oneflow/core/register/blob_desc.h:32-94]()

## User-Defined Operators

OneFlow allows users to define custom operators through the user op registration API. A user operator must provide:

1. Input and output specifications
2. Attribute specifications
3. Shape and data type inference function
4. SBP signature function
5. Kernel implementation for each supported device

Example of a simple user operator registration:

```cpp
REGISTER_USER_OP("add")
    .Input("x1")
    .Input("x2")
    .Output("y")
    .SetTensorDescInferFn([](user_op::InferContext* ctx) {
        ctx->SetOutputShape("y", 0, ctx->InputShape("x1", 0));
        ctx->SetOutputDType("y", 0, ctx->InputDType("x1", 0));
        return Maybe<void>::Ok();
    })
    .SetGetSbpFn([](user_op::SbpContext* ctx) {
        ctx->NewBuilder()
            .Split(user_op::OpArg("x1", 0), 0)
            .Split(user_op::OpArg("x2", 0), 0)
            .Split(user_op::OpArg("y", 0), 0)
            .Build();
        return Maybe<void>::Ok();
    });
```

Sources: [oneflow/core/framework/user_op_registry.cpp](), [oneflow/user/ops/copy_op.cpp:52-73]()

## Execution Graph Building

The process of building and optimizing the execution graph involves several steps:

1. **OpGraph Construction**: Building the graph from operator configurations
2. **Inference**: Inferring shapes, data types, and SBP signatures
3. **Graph Optimization**: Applying optimizations to the graph
4. **ExecGraph Creation**: Converting the OpGraph to an ExecGraph for execution
5. **Plan Generation**: Creating an execution plan

```mermaid
graph TD
    OperatorConf -->|configures| Operator
    Operator -->|added to| OpGraph
    OpGraph -->|infers shapes,<br>types, SBP| BlobDesc
    OpGraph -->|optimized to| ExecGraph
    ExecGraph -->|compiled to| Plan
    Plan -->|executed by| Runtime
```

Sources: [oneflow/core/graph/op_graph.cpp:183-207](), [oneflow/core/graph/exec_graph.h:52-95]()

## Summary

The Operator System is a fundamental component of OneFlow that defines computational operations on tensors. It provides a high-level abstraction for defining what computation should be performed, while the Kernel System handles how the computation is actually executed. Understanding the Operator System is essential for extending OneFlow with custom operators and optimizing performance.

The Operator System's architecture, with its clear separation of concerns and well-defined interfaces, enables the flexibility and performance required for modern deep learning frameworks. By supporting both system operators and user-defined operators, OneFlow can be extended to meet the needs of a wide range of applications.

Sources: [oneflow/core/operator/operator.h](), [oneflow/core/operator/operator.cpp](), [oneflow/core/graph/op_graph.h](), [oneflow/core/graph/op_graph.cpp]()

---

