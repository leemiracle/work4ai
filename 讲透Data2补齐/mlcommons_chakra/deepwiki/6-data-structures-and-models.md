<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · page 6 Data Structures and Models · fetched 2026-11-22 -->

# Data Structures and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [src/trace_link/kineto_operator.py](src/trace_link/kineto_operator.py)
- [src/trace_link/unique_id_assigner.py](src/trace_link/unique_id_assigner.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)
- [tests/trace_link/test_kineto_operator.py](tests/trace_link/test_kineto_operator.py)

</details>



This page provides reference documentation for the key data structures and models used throughout the Chakra trace processing framework. These structures serve as intermediate representations that enable trace ingestion, processing, and transformation from various sources into a unified format.

## Overview

Chakra employs four categories of data structures:

1. **Protobuf Schema Structures** - `ChakraNode`, `GlobalMetadata`, `AttributeProto` defined in `et_def.proto`
2. **PyTorch Trace Structures** - `PyTorchNode`, `PyTorchNodeType`, `PyTorchTensor` for host trace representation
3. **Kineto Device Structures** - `KinetoOperator` for device trace events
4. **Processing Utilities** - `UniqueIdAssigner` for ID management during trace linking

These structures enable Chakra's core functionality of merging heterogeneous trace data into coherent execution graphs suitable for simulation.

## Complete Data Structure Reference

| Structure | Module | Purpose | Detailed Documentation |
|-----------|--------|---------|----------------------|
| `ChakraNode` | `et_def_pb2` | Protobuf node message for execution trace | Section 6.3 |
| `GlobalMetadata` | `et_def_pb2` | Protobuf metadata message for trace files | Section 6.3 |
| `AttributeProto` | `et_def_pb2` | Protobuf attribute container (aliased as `ChakraAttr`) | Section 6.3 |
| `PyTorchNode` | `pytorch_node.py` | Host execution trace node representation | Section 6.2 |
| `PyTorchNodeType` | `pytorch_node.py` | Enum for node type classification | Section 6.2 |
| `PyTorchTensor` | `pytorch_tensor.py` | Tensor metadata structure | Section 6.2 |
| `KinetoOperator` | `kineto_operator.py` | Device trace event representation | Section 6.1 |
| `UniqueIdAssigner` | `unique_id_assigner.py` | ID assignment and mapping utility | Section 6.4 |

**Sources:** [src/converter/pytorch_converter.py:5-21](), [src/converter/pytorch_node.py:1-282](), [src/trace_link/kineto_operator.py:1-181](), [src/trace_link/unique_id_assigner.py:1-66]()

## Data Structure Relationships and Data Flow

### Trace Processing Pipeline with Actual Classes

```mermaid
graph TB
    subgraph "Input_Representations"
        KO["KinetoOperator<br/>(kineto_operator.py)"]
        PTN["PyTorchNode<br/>(pytorch_node.py)"]
        PTT["PyTorchTensor<br/>(pytorch_tensor.py)"]
    end
    
    subgraph "Processing_Layer"
        TL["TraceLinker.link()<br/>(trace_linker.py)"]
        PTC["PyTorchConverter.convert()<br/>(pytorch_converter.py)"]
        UIA["UniqueIdAssigner<br/>(unique_id_assigner.py)"]
    end
    
    subgraph "Output_Format"
        CN["ChakraNode<br/>(et_def.proto)"]
        GM["GlobalMetadata<br/>(et_def.proto)"]
        AP["AttributeProto<br/>(et_def.proto)"]
    end
    
    KO --> TL
    PTN --> TL
    PTT --> PTC
    UIA --> TL
    UIA --> PTC
    TL --> PTC
    PTC --> CN
    PTC --> GM
    CN --> AP
```

**Sources:** [src/trace_link/kineto_operator.py:1-181](), [src/converter/pytorch_node.py:1-282](), [src/converter/pytorch_converter.py:1-777](), [src/trace_link/unique_id_assigner.py:1-66]()

## Protobuf Schema Structures

The Chakra protobuf schema defines the unified execution trace format. All traces are ultimately converted to these structures before serialization to `.et` files.

### Protobuf Message Types

| Message Type | Purpose | Key Fields | Defined In |
|--------------|---------|------------|------------|
| `GlobalMetadata` | Trace file header | `attr` (list of AttributeProto) | `et_def.proto` |
| `Node` (ChakraNode) | Execution graph node | `id`, `name`, `type`, `data_deps`, `duration_micros`, `inputs`, `outputs`, `attr` | `et_def.proto` |
| `AttributeProto` | Generic attribute container | `name`, typed value fields (`int64_val`, `uint64_val`, `string_val`, `bool_val`) | `et_def.proto` |

### ChakraNode Types

The `Node.type` field uses these enum constants defined in `et_def_pb2`:

| Constant | Value | Description | Usage |
|----------|-------|-------------|-------|
| `COMP_NODE` | 0 | Computation operation | Default for CPU/GPU compute operations |
| `COMM_SEND_NODE` | 1 | Point-to-point send | NCCL send operations |
| `COMM_RECV_NODE` | 2 | Point-to-point receive | NCCL recv operations |
| `COMM_COLL_NODE` | 3 | Collective communication | All-reduce, all-gather, broadcast, etc. |
| `METADATA_NODE` | 4 | Metadata operation | Process group initialization |

### Collective Communication Types

For `COMM_COLL_NODE` nodes, the `comm_type` attribute specifies the collective operation:

| Constant | Value | Operation | Pattern |
|----------|-------|-----------|---------|
| `ALL_REDUCE` | 0 | All-reduce | All ranks contribute and receive result |
| `ALL_TO_ALL` | 1 | All-to-all | Full data exchange between ranks |
| `ALL_GATHER` | 2 | All-gather | Gather from all ranks to all ranks |
| `REDUCE_SCATTER` | 3 | Reduce-scatter | Reduce then scatter result chunks |
| `BROADCAST` | 4 | Broadcast | One rank sends to all |

**Sources:** [src/converter/pytorch_converter.py:5-21](), [src/converter/pytorch_converter.py:367-403]()

### ChakraNode Structure Diagram

```mermaid
classDiagram
    class ChakraNode {
        +int64 id
        +string name
        +NodeType type
        +repeated int64 ctrl_deps
        +repeated int64 data_deps
        +uint64 duration_micros
        +TensorProto inputs
        +TensorProto outputs
        +repeated AttributeProto attr
        +uint64 start_time_micros
    }
    
    class GlobalMetadata {
        +repeated AttributeProto attr
    }
    
    class AttributeProto {
        +string name
        +int64 int64_val
        +uint64 uint64_val
        +string string_val
        +bool bool_val
    }
    
    class TensorProto {
        +string values
        +string shapes
        +string types
    }
    
    ChakraNode --> AttributeProto : "attr"
    ChakraNode --> TensorProto : "inputs/outputs"
    GlobalMetadata --> AttributeProto : "attr"
```

**Sources:** [src/converter/pytorch_converter.py:294-327]()

## PyTorch Trace Structures

### PyTorchNode Class

The `PyTorchNode` class represents nodes in PyTorch execution traces before conversion to protobuf format. It supports multiple schema versions for backward compatibility.

#### PyTorchNode Attributes

| Attribute | Type | Description | Populated By |
|-----------|------|-------------|--------------|
| `id` | `int` | Unique node identifier | JSON trace data |
| `name` | `str` | Operation name | JSON trace data |
| `parent` | `int` | Parent node ID (control dependency) | `ctrl_deps` field |
| `inputs` | `Dict` | Input tensor metadata (`values`, `shapes`, `types`) | JSON trace data |
| `outputs` | `Dict` | Output tensor metadata | JSON trace data |
| `inclusive_dur` | `Optional[float]` | Total duration including children | JSON trace data |
| `exclusive_dur` | `float` | Duration of operation alone | JSON trace data |
| `ts` | `Optional[float]` | Start timestamp | JSON trace data |
| `inter_thread_dep` | `Any` | Inter-thread dependency ID | JSON trace data |
| `sync_dep` | `List` | Synchronization dependencies | Added by `TraceLinker` |
| `cat` | `Any` | Category (GPU ops only) | JSON trace data |
| `stream` | `int` | CUDA stream ID | JSON trace data |
| `pg_name` | `str` | Process group name for collectives | JSON trace data |
| `children` | `List[PyTorchNode]` | Child nodes in control flow | Constructed by converter |
| `gpu_children` | `List[PyTorchNode]` | GPU child nodes specifically | Constructed by converter |
| `record_param_comms_node` | `Optional[PyTorchNode]` | Associated metadata node | Constructed by converter |
| `nccl_node` | `Optional[PyTorchNode]` | Associated NCCL kernel node | Constructed by converter |

**Sources:** [src/converter/pytorch_node.py:25-282]()

### PyTorchNodeType Enum

The `PyTorchNodeType` enum classifies nodes for processing decisions:

```python
class PyTorchNodeType(Enum):
    CPU_OP = 1      # CPU operation
    GPU_OP = 2      # GPU operation  
    LABEL = 3       # Non-operator node (labels)
    METADATA = 4    # Metadata node (e.g., process group init)
```

Classification logic in `PyTorchNode.get_op_type()`:
1. If name contains `"process_group:init"` → `METADATA`
2. If `is_gpu_op()` returns True (has `cat` attribute) → `GPU_OP`
3. If has `op_schema` or `outputs` attributes → `CPU_OP`
4. Otherwise → `LABEL`

**Sources:** [src/converter/pytorch_node.py:8-23](), [src/converter/pytorch_node.py:124-139]()

### PyTorchNode Relationship Management

```mermaid
graph TD
    PTN["PyTorchNode"]
    PTN --> |"parent (int)"| ParentNode["Parent PyTorchNode"]
    PTN --> |"children: List"| ChildNodes["Child PyTorchNodes"]
    PTN --> |"gpu_children: List"| GPUChildren["GPU Child PyTorchNodes"]
    PTN --> |"record_param_comms_node"| RecordNode["Metadata Node"]
    PTN --> |"nccl_node"| NCCLNode["NCCL Kernel Node"]
    
    Methods["Methods"]
    Methods --> AddChild["add_child(child_node)"]
    Methods --> AddGPUChild["add_gpu_child(gpu_child_node)"]
    Methods --> IsGPUOp["is_gpu_op()"]
    Methods --> IsNCCLOp["is_nccl_op()"]
    Methods --> IsRecordParamComms["is_record_param_comms_op()"]
```

**Sources:** [src/converter/pytorch_node.py:176-214]()

### PyTorchTensor Structure

The `PyTorchTensor` class represents tensor metadata with a 6-element tuple structure:

| Index | Property | Type | Description |
|-------|----------|------|-------------|
| 0 | `tensor_id` | `int` | Unique tensor identifier |
| 1 | `storage_id` | `int` | Storage location identifier |
| 2 | `offset` | `int` | Offset within storage |
| 3 | `num_elem` | `int` | Number of elements in tensor |
| 4 | `elem_bytes` | `int` | Bytes per element (data type size) |
| 5 | *(reserved)* | `int` | Additional metadata |

The `PyTorchNode.comm_size` property uses `PyTorchTensor` to calculate communication sizes by multiplying `num_elem * elem_bytes` for all tensor inputs.

**Sources:** [src/converter/pytorch_node.py:212-233](), [tests/converter/test_pytorch_tensor.py:4-60]()

## Kineto Device Trace Structures

The `KinetoOperator` class represents individual events from Kineto device traces. For detailed documentation, see [KinetoOperator and Device Traces](6.1).

### KinetoOperator Key Attributes

| Attribute | Type | Description | Source Field |
|-----------|------|-------------|--------------|
| `id` | `Optional[int]` | Operator identifier | `id` |
| `category` | `str` | Event category | `cat` |
| `name` | `str` | Event name | `name` |
| `timestamp` | `int` | Start time in microseconds | `ts` |
| `inclusive_dur` | `int` | Total duration including children | `dur` |
| `exclusive_dur` | `int` | Duration excluding children | `dur` |
| `correlation` | `int` | Correlation ID for CPU-GPU linking | `args.correlation` |
| `stream` | `Optional[int]` | CUDA stream ID | `args.stream` |
| `rf_id` | `Optional[int]` | Record function ID | `args.Record function id` |
| `external_id` | `int` | External ID for linking | `args.External id` |
| `host_op` | `Optional[PyTorchOperator]` | Linked host operation | Set by `TraceLinker` |
| `parent_host_op_id` | `Optional[int]` | Parent host operation ID | Set by `TraceLinker` |
| `sync_dep` | `List[KinetoOperator]` | Synchronization dependencies | Set by `TraceLinker` |

**Sources:** [src/trace_link/kineto_operator.py:6-58]()

### KinetoOperator Classification Methods

```mermaid
graph TB
    KO["KinetoOperator"]
    
    KO --> IsCPU["is_cpu_op()<br/>category in {cpu_op, user_annotation}"]
    KO --> IsCUDARuntime["is_cuda_runtime_op()<br/>category == cuda_runtime"]
    KO --> IsCUDADriver["is_cuda_driver_op()<br/>category == cuda_driver"]
    KO --> IsAC2G["is_ac2g_op()<br/>category == ac2g"]
    KO --> IsKernelLaunch["is_kernel_launch_op()<br/>cudaLaunchKernel, cuLaunchKernel, etc."]
    KO --> IsGPUOp["is_gpu_op()<br/>category in {kernel, gpu_memcpy}"]
    KO --> IsInterGPUComms["is_inter_gpu_comms_op()<br/>ncclDevKernel in name"]
```

**Sources:** [src/trace_link/kineto_operator.py:76-181]()

## Processing Utilities

### UniqueIdAssigner

The `UniqueIdAssigner` class provides consistent ID management during trace linking and conversion. For detailed documentation, see [UniqueIdAssigner](6.4).

#### UniqueIdAssigner Methods

| Method | Signature | Purpose | Returns |
|--------|-----------|---------|---------|
| `assign_or_retrieve_id()` | `(original_id: int) -> int` | Get or create unique ID for original ID | New unique ID |
| `generate_new_id()` | `() -> int` | Generate new ID without original ID | New unique ID |
| `lookup_new_id()` | `(original_id: int) -> int` | Lookup existing mapping | Unique ID or original if not found |

#### Internal State

- `next_id: int` - Counter for next available unique ID (starts at 0)
- `original_to_new_ids: Dict[int, int]` - Mapping from original to unique IDs

**Sources:** [src/trace_link/unique_id_assigner.py:4-66]()

### UniqueIdAssigner Usage Pattern

```mermaid
stateDiagram-v2
    [*] --> Init: "UniqueIdAssigner()"
    Init --> Ready: "next_id = 0<br/>original_to_new_ids = {}"
    
    Ready --> CheckMapping: "assign_or_retrieve_id(original_id)"
    CheckMapping --> ReturnExisting: "ID in mapping"
    CheckMapping --> CreateNew: "ID not in mapping"
    
    CreateNew --> StoreMapping: "original_to_new_ids[original_id] = next_id"
    StoreMapping --> IncrementCounter: "next_id += 1"
    IncrementCounter --> ReturnNewID
    
    Ready --> GenerateID: "generate_new_id()"
    GenerateID --> IncrementCounter2: "next_id += 1"
    IncrementCounter2 --> ReturnGeneratedID
    
    ReturnExisting --> Ready
    ReturnNewID --> Ready
    ReturnGeneratedID --> Ready
```

**Sources:** [src/trace_link/unique_id_assigner.py:19-66]()

## Data Type Mappings

### PyTorchNode Data Type Size Mapping

The `PyTorchNode.get_data_type_size()` static method maps tensor data type strings to byte sizes:

| Data Type String | Size (bytes) | Description |
|------------------|--------------|-------------|
| `Tensor(float32)`, `Tensor(float)` | 4 | 32-bit floating point |
| `Tensor(float64)`, `Tensor(double)` | 8 | 64-bit floating point |
| `Tensor(float16)`, `Tensor(half)` | 2 | 16-bit floating point |
| `Tensor(bfloat16)`, `Tensor(c10::BFloat16)` | 2 | Brain floating point |
| `Tensor(complex64)` | 8 | 64-bit complex number |
| `Tensor(complex128)` | 16 | 128-bit complex number |
| `Tensor(int8)` | 1 | 8-bit signed integer |
| `Tensor(uint8)`, `Tensor(unsigned char)` | 1 | 8-bit unsigned integer |
| `Tensor(int16)`, `Tensor(short)` | 2 | 16-bit signed integer |
| `Tensor(int32)`, `Tensor(int)` | 4 | 32-bit signed integer |
| `Tensor(int64)`, `Tensor(long)`, `Tensor(long int)` | 8 | 64-bit signed integer |
| `Tensor(c10::Half)` | 2 | C10 half precision |

**Sources:** [src/converter/pytorch_node.py:234-282]()

## Data Validation and Integrity

### PyTorchTensor Validation

Based on the test structure, `PyTorchTensor` implements validation for its 6-element data format:

| Element Index | Property | Purpose |
|---------------|----------|---------|
| 0 | `tensor_id` | Unique tensor identifier |
| 1 | `storage_id` | Storage location identifier |
| 2 | `offset` | Offset within storage |
| 3 | `num_elem` | Number of elements |
| 4 | `elem_bytes` | Bytes per element |
| 5 | *(reserved)* | Additional metadata |

The validation ensures:
- Exactly 6 elements in the tensor data
- All elements are integers
- Valid storage IDs (non-zero)

**Sources:** [tests/converter/test_pytorch_tensor.py:4-60]()

### KinetoOperator Initialization and Defaults

The `KinetoOperator` constructor handles missing or optional fields gracefully:

| Field | Default Value | Source |
|-------|---------------|--------|
| `id` | `None` | Optional field |
| `category` | `""` | Empty string if missing |
| `name` | `""` | Empty string if missing |
| `inclusive_dur` | `0` | Zero duration if missing |
| `external_id` | `-1` | Invalid marker if missing |
| `correlation` | `-1` | Invalid marker if missing |

**Sources:** [src/trace_link/kineto_operator.py:32-57]()

---

