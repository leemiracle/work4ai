<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · extra page Node Type Classification · fetched 2026-11-22 -->

# Node Type Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)

</details>



This document describes how the PyTorchConverter classifies nodes from PyTorch execution traces into appropriate Chakra protobuf node types. The classification process determines whether a node represents computation, collective communication, point-to-point communication, or metadata based on node names and attributes.

For information about the overall conversion process, see [Format Conversion System](#4.2). For details on dependency transformation, see [Control to Data Dependency Conversion](#4.2.1).

## Overview

Node type classification is a critical step in the conversion pipeline that maps PyTorch nodes to one of five protobuf node types defined in the Chakra schema. This classification directly impacts how simulators interpret and execute the nodes.

| Protobuf Node Type | Purpose | Example Operations |
|-------------------|---------|-------------------|
| `COMP_NODE` | General computation operations | MatMul, Convolution, Activation functions |
| `COMM_COLL_NODE` | Collective communication | AllReduce, AllGather, ReduceScatter |
| `COMM_SEND_NODE` | Point-to-point send | NCCL Send |
| `COMM_RECV_NODE` | Point-to-point receive | NCCL Recv |
| `METADATA_NODE` | Process group initialization | process_group:init |

Sources: [src/converter/pytorch_converter.py:5-17](), [schema/protobuf/et_def.proto]()

## Classification Flow

The classification process follows a decision tree based on node characteristics:

```mermaid
graph TD
    Start["PyTorchNode from JSON trace"]
    
    CheckMetadata{"is_metadata_op()"}
    ReturnMetadata["Return METADATA_NODE"]
    
    CheckGPU{"is_gpu_op()"}
    
    CheckSendRecv{"name contains<br/>'ncclDevKernel_SendRecv'"}
    
    CheckParent["Get parent node"]
    DetermineKeyword["Determine keyword from<br/>parent or grandparent"]
    
    CheckSend{"keyword contains<br/>'send'"}
    ReturnSend["Return COMM_SEND_NODE"]
    
    CheckRecv{"keyword contains<br/>'recv'"}
    ReturnRecv["Return COMM_RECV_NODE"]
    
    CheckAllToAll{"keyword contains<br/>'nccl:all_to_all'"}
    ReturnCollSR["Return COMM_COLL_NODE<br/>(all_to_all special case)"]
    
    CheckNCCL{"name contains<br/>'ncclKernel' or<br/>'ncclDevKernel'"}
    ReturnColl["Return COMM_COLL_NODE"]
    
    ReturnComp["Return COMP_NODE"]
    
    Start --> CheckMetadata
    CheckMetadata -->|Yes| ReturnMetadata
    CheckMetadata -->|No| CheckGPU
    
    CheckGPU -->|Yes| CheckSendRecv
    CheckGPU -->|No| ReturnComp
    
    CheckSendRecv -->|Yes| CheckParent
    CheckSendRecv -->|No| CheckNCCL
    
    CheckParent --> DetermineKeyword
    DetermineKeyword --> CheckSend
    
    CheckSend -->|Yes| ReturnSend
    CheckSend -->|No| CheckRecv
    
    CheckRecv -->|Yes| ReturnRecv
    CheckRecv -->|No| CheckAllToAll
    
    CheckAllToAll -->|Yes| ReturnCollSR
    CheckAllToAll -->|No| ReturnComp
    
    CheckNCCL -->|Yes| ReturnColl
    CheckNCCL -->|No| ReturnComp
```

Sources: [src/converter/pytorch_converter.py:329-365]()

## Primary Classification Logic

The `get_protobuf_node_type_from_json_node()` method implements the classification logic:

### Metadata Node Detection

Metadata nodes represent initialization operations like process group setup. These are identified by checking the node name:

```python
if json_node.is_metadata_op():
    return METADATA_NODE
```

The `is_metadata_op()` method in `PyTorchNode` checks for the presence of `"process_group:init"` in the node name.

Sources: [src/converter/pytorch_converter.py:342-343](), [src/converter/pytorch_node.py:140-147]()

### GPU Operation Classification

GPU operations require more complex classification to distinguish between computation and communication:

```mermaid
graph TB
    GPUNode["GPU Node"]
    
    CheckSendRecv{"name ==<br/>'ncclDevKernel_SendRecv'"}
    
    ParentAnalysis["Analyze Parent Node"]
    
    CheckRecordParam{"parent.name ==<br/>'record_param_comms'"}
    
    UseParent["keyword = parent.name"]
    UseGrandparent["keyword = grandparent.name"]
    
    CopyPGName["Copy pg_name from<br/>record_param_comms parent"]
    
    KeywordCheck{"Keyword Analysis"}
    
    SendNode["COMM_SEND_NODE"]
    RecvNode["COMM_RECV_NODE"]
    AllToAllNode["COMM_COLL_NODE<br/>(all_to_all)"]
    
    CheckNCCL{"name contains<br/>'ncclKernel' or<br/>'ncclDevKernel'"}
    
    CollNode["COMM_COLL_NODE"]
    CompNode["COMP_NODE"]
    
    GPUNode --> CheckSendRecv
    CheckSendRecv -->|Yes| ParentAnalysis
    CheckSendRecv -->|No| CheckNCCL
    
    ParentAnalysis --> CheckRecordParam
    
    CheckRecordParam -->|Yes| UseGrandparent
    CheckRecordParam -->|No| UseParent
    
    UseGrandparent --> CopyPGName
    CopyPGName --> KeywordCheck
    UseParent --> KeywordCheck
    
    KeywordCheck -->|"'send' in keyword"| SendNode
    KeywordCheck -->|"'recv' in keyword"| RecvNode
    KeywordCheck -->|"'nccl:all_to_all' in keyword"| AllToAllNode
    
    CheckNCCL -->|Yes| CollNode
    CheckNCCL -->|No| CompNode
```

Sources: [src/converter/pytorch_converter.py:344-365]()

### SendRecv Special Case

NCCL's point-to-point operations use the kernel name `ncclDevKernel_SendRecv` for both send and receive. The converter distinguishes between them by examining the parent node hierarchy:

1. **Direct Parent Check**: If the parent node's name is not `record_param_comms`, use the parent's name as the keyword
2. **Grandparent Check**: If the parent is `record_param_comms`, use the grandparent's name as the keyword
3. **Keyword Matching**: Look for `"send"` or `"recv"` in the keyword
4. **Process Group Propagation**: Copy `pg_name` from `record_param_comms` parent if available

This logic handles the PyTorch tracing structure where communication operators have intermediate metadata nodes.

Sources: [src/converter/pytorch_converter.py:345-357]()

### NCCL All-to-All Handling

NCCL implements all-to-all collective communication using point-to-point communications internally. The converter detects this pattern:

```python
if "nccl:all_to_all" in keyword:
    return COMM_COLL_NODE
```

This ensures that all-to-all operations are classified as collective communication nodes despite using SendRecv kernels.

Sources: [src/converter/pytorch_converter.py:358-362](), [src/converter/pytorch_converter.py:392-394]()

## Collective Communication Type Mapping

For nodes classified as `COMM_COLL_NODE`, the converter determines the specific collective type using `get_collective_comm_type()`:

```mermaid
graph LR
    NodeName["Node Name String"]
    
    Normalize["Normalize:<br/>remove underscores,<br/>hyphens, lowercase"]
    
    CheckAllReduce{"'allreduce' in<br/>normalized"}
    CheckAllToAll{"'alltoall' in<br/>normalized"}
    CheckAllGather{"'allgather' in<br/>normalized"}
    CheckReduceScatter{"'reducescatter' in<br/>normalized"}
    CheckBroadcast{"'broadcast' in<br/>normalized"}
    CheckSendRecv{"'ncclDevKernel_SendRecv'<br/>in original"}
    
    AllReduce["ALL_REDUCE"]
    AllToAll["ALL_TO_ALL"]
    AllGather["ALL_GATHER"]
    ReduceScatter["REDUCE_SCATTER"]
    Broadcast["BROADCAST"]
    AllToAllSR["ALL_TO_ALL<br/>(SendRecv variant)"]
    
    Error["ValueError:<br/>Unrecognized type"]
    
    NodeName --> Normalize
    Normalize --> CheckAllReduce
    
    CheckAllReduce -->|Yes| AllReduce
    CheckAllReduce -->|No| CheckAllToAll
    
    CheckAllToAll -->|Yes| AllToAll
    CheckAllToAll -->|No| CheckAllGather
    
    CheckAllGather -->|Yes| AllGather
    CheckAllGather -->|No| CheckReduceScatter
    
    CheckReduceScatter -->|Yes| ReduceScatter
    CheckReduceScatter -->|No| CheckBroadcast
    
    CheckBroadcast -->|Yes| Broadcast
    CheckBroadcast -->|No| CheckSendRecv
    
    CheckSendRecv -->|Yes| AllToAllSR
    CheckSendRecv -->|No| Error
```

### Supported Collective Types

The mapping table used by the converter:

| Normalized Keyword | Protobuf Enum | Description |
|-------------------|---------------|-------------|
| `allreduce` | `ALL_REDUCE` | Reduction operation across all ranks |
| `alltoall` | `ALL_TO_ALL` | Each rank sends unique data to every rank |
| `allgather` | `ALL_GATHER` | Gather data from all ranks to all ranks |
| `reducescatter` | `REDUCE_SCATTER` | Reduce and scatter results across ranks |
| `broadcast` | `BROADCAST` | Broadcast data from one rank to all |

Sources: [src/converter/pytorch_converter.py:367-403]()

### Name Normalization

The converter normalizes node names before matching by:
1. Removing underscores (`_`)
2. Removing hyphens (`-`)
3. Converting to lowercase

This allows matching variations like `"all_reduce"`, `"all-reduce"`, and `"AllReduce"` to the same type.

Sources: [src/converter/pytorch_converter.py:388-391]()

## Attribute Assignment by Type

After classification, the converter adds type-specific attributes to the protobuf node:

### Collective Communication Attributes

For `COMM_COLL_NODE`, three attributes are added:

```python
ChakraAttr(name="comm_type", int64_val=collective_comm_type)
ChakraAttr(name="comm_size", int64_val=pytorch_gpu_node.comm_size)
ChakraAttr(name="pg_name", string_val=pytorch_gpu_node.pg_name)  # if present
```

The `comm_size` is calculated by the `PyTorchNode.comm_size` property, which iterates through input tensors and sums their byte sizes.

Sources: [src/converter/pytorch_converter.py:242-254](), [src/converter/pytorch_node.py:212-232]()

### Point-to-Point Communication Attributes

For `COMM_SEND_NODE` and `COMM_RECV_NODE`, two attributes are added:

```python
ChakraAttr(name="comm_size", int64_val=pytorch_gpu_node.comm_size)
ChakraAttr(name="pg_name", string_val=pytorch_gpu_node.pg_name)  # if present
```

Sources: [src/converter/pytorch_converter.py:256-266]()

### Common Attributes

All node types receive a standard set of attributes regardless of classification:

| Attribute | Type | Source | Purpose |
|-----------|------|--------|---------|
| `rf_id` | int64 | JSON node | Runtime framework ID |
| `fw_parent` | int64 | JSON node | Framework parent ID |
| `seq_id` | int64 | JSON node | Sequence ID |
| `scope` | int64 | JSON node | Scope identifier |
| `tid` | int64 | JSON node | Thread ID |
| `fw_tid` | int64 | JSON node | Framework thread ID |
| `op_schema` | string | JSON node | Operator schema |
| `is_cpu_op` | bool | Derived | Whether node is CPU operation |
| `stream` | int64 | JSON node (optional) | GPU stream ID |

Sources: [src/converter/pytorch_converter.py:312-326]()

## Classification in Context

The classification process integrates with the broader conversion pipeline:

```mermaid
sequenceDiagram
    participant JNM as "json_node_map<br/>(PyTorchNode)"
    participant Converter as "PyTorchConverter"
    participant PNM as "protobuf_node_map<br/>(ChakraNode)"
    
    Note over JNM,PNM: For each JSON node
    
    JNM->>Converter: convert_json_to_protobuf_node()
    
    Converter->>Converter: get_protobuf_node_type_from_json_node()
    Note over Converter: Apply classification logic
    
    alt Metadata Node
        Converter->>Converter: type = METADATA_NODE
    else GPU Communication
        Converter->>Converter: Analyze parent hierarchy
        Converter->>Converter: type = COMM_COLL_NODE/SEND/RECV
    else GPU Computation
        Converter->>Converter: type = COMP_NODE
    else CPU Operation
        Converter->>Converter: type = COMP_NODE
    end
    
    Converter->>Converter: Create ChakraNode with type
    
    alt type == COMM_COLL_NODE
        Converter->>Converter: get_collective_comm_type()
        Converter->>Converter: Add comm_type, comm_size, pg_name
    else type in [COMM_SEND_NODE, COMM_RECV_NODE]
        Converter->>Converter: Add comm_size, pg_name
    end
    
    Converter->>Converter: Add common attributes
    
    Converter->>PNM: Store ChakraNode
```

Sources: [src/converter/pytorch_converter.py:215-268](), [src/converter/pytorch_converter.py:270-327]()

## Special Considerations

### Record Param Comms Nodes

The `record_param_comms` operator is a metadata operator inserted by PyTorch profiling that sits between CPU launcher operators and actual GPU communication operators. The converter handles this by:

1. Skipping over `record_param_comms` when determining the operation type
2. Using the grandparent node's name for classification
3. Propagating process group names through the hierarchy

Sources: [src/converter/pytorch_converter.py:347-353](), [src/converter/pytorch_node.py:194-207]()

### NCCL Node Registration

During parent-child relationship establishment, NCCL nodes are registered with their parent CPU operators:

```python
if json_node.is_nccl_op():
    parent_node.nccl_node = json_node
```

This allows the converter to easily locate the actual GPU communication operator when processing the CPU launcher.

Sources: [src/converter/pytorch_node.py:203-213](), [src/converter/pytorch_converter.py:209-213]()

### Error Handling

If a node name doesn't match any known collective communication pattern, the converter raises a descriptive `ValueError` with suggestions for updating the mapping:

```python
raise ValueError(
    f"The name '{name}' does not correspond to a recognized collective communication type. "
    "The converter determines collective communication types based on the node name of a GPU operator. "
    f"However, it failed to identify the type for '{name}'. "
    "If this is a valid collective communication type, please update the converter code to include "
    "the appropriate mapping in comm_type_mapping."
)
```

Sources: [src/converter/pytorch_converter.py:396-403]()

## Testing

The classification logic is tested through parametrized unit tests that verify correct type assignment:

```python
@pytest.mark.parametrize(
    "pytorch_node_data, expected_type",
    [
        ({"name": "process_group:init", "is_gpu_op": False, "is_metadata_op": True}, METADATA_NODE),
        ({"name": "ncclKernel", "is_gpu_op": True, "is_metadata_op": False}, COMM_COLL_NODE),
        ({"name": "ncclDevKernel", "is_gpu_op": True, "is_metadata_op": False}, COMM_COLL_NODE),
        ({"name": "c10d::all_reduce", "is_gpu_op": True, "is_metadata_op": False}, COMP_NODE),
        ({"name": "other_op", "is_gpu_op": False, "is_metadata_op": False}, COMP_NODE),
    ],
)
def test_get_protobuf_node_type_from_json_node(pytorch_node_data, expected_type):
    ...
```

Sources: [tests/converter/test_pytorch_converter.py:168-200](), [tests/converter/test_pytorch_converter.py:203-216]()

---

