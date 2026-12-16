<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Collective Operations · fetched 2026-11-17 -->

# Collective Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/torch-frontend/scripts/build_and_test.sh](frontends/torch-frontend/scripts/build_and_test.sh)
- [frontends/torch-frontend/scripts/envsetup.sh](frontends/torch-frontend/scripts/envsetup.sh)
- [frontends/torch-frontend/third_party/patches/fx_importer.patch](frontends/torch-frontend/third_party/patches/fx_importer.patch)
- [frontends/torch-frontend/torch-cpu-requirements.txt](frontends/torch-frontend/torch-cpu-requirements.txt)
- [frontends/torch-frontend/torch-cuda-requirements.txt](frontends/torch-frontend/torch-cuda-requirements.txt)
- [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py](frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py)
- [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py](frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py)
- [runtime/python/examples/distribute_mlp.py](runtime/python/examples/distribute_mlp.py)

</details>



This page documents the collective communication operations in ByteIR's CCL (Collective Communication Library) dialect and their compilation from PyTorch's `torch.distributed._functional_collectives` API. These operations enable multi-GPU distributed computation by implementing standard collective communication primitives such as all-reduce, all-gather, reduce-scatter, and broadcast.

For information about distributed session management and execution, see [Distributed Session Management](#5.2.2). For details on PyTorch frontend compilation of distributed models, see [Distributed Operations](#3.1.3).

## Overview

ByteIR supports collective operations through a compilation pipeline that transforms PyTorch's functional collective operations into the CCL dialect. The CCL dialect provides a runtime-agnostic representation of collective operations that can be executed using backends like NCCL for GPU or Gloo for CPU.

The compilation flow follows these stages:
1. PyTorch model with `torch.distributed._functional_collectives` operations
2. FX graph export with `torch.export.export`
3. Conversion to StableHLO MLIR with CCL operations
4. Lowering through ByteIR compilation pipeline
5. Execution via BRT distributed runtime with NCCL backend

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:1-139](), [runtime/python/examples/distribute_mlp.py:1-139]()

## Supported Collective Operations

ByteIR implements four primary collective operations in the CCL dialect:

| Operation | PyTorch API | CCL Dialect Op | Description |
|-----------|-------------|----------------|-------------|
| All-Reduce | `funcol.all_reduce(tensor, op, group)` | `ccl.all_reduce` | Reduces tensor across all ranks using specified operation (sum, product, min, max) |
| All-Gather | `funcol.all_gather_tensor(tensor, dim, group)` | `ccl.all_gather` | Gathers tensors from all ranks and concatenates along specified dimension |
| Reduce-Scatter | `funcol.reduce_scatter_tensor(tensor, op, dim, group)` | `ccl.reduce_scatter` | Reduces tensor and scatters result chunks to respective ranks |
| Broadcast | `funcol.broadcast(tensor, src, group)` | `ccl.broadcast` | Broadcasts tensor from source rank to all ranks in group |

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:14-44]()

## Compilation Pipeline

### From PyTorch to CCL Dialect

```mermaid
graph TB
    subgraph "PyTorch Model"
        PT_MODEL["torch.nn.Module<br/>with funcol operations"]
        PT_EXPORT["torch.export.export()"]
        FX_GRAPH["FX GraphModule<br/>c10d_functional ops"]
    end
    
    subgraph "FX Importer Processing"
        PATCH["fx_importer.patch<br/>_import_torch_c10d_functional_op_overload"]
        RESOLVE_GROUP["resolve_group_name()<br/>Extract replica_groups"]
        IMPORT_ARGS["Import operands<br/>with group metadata"]
    end
    
    subgraph "StableHLO + CCL"
        CCL_OPS["torch.operator with<br/>ccl.all_reduce<br/>ccl.all_gather<br/>ccl.reduce_scatter<br/>ccl.broadcast"]
        STABLEHLO_MODULE["StableHLO MLIR Module<br/>with CCL operations"]
    end
    
    subgraph "ByteIR Compilation"
        BYTEIR_COMPILE["byteir.compile()"]
        BYRE_MODULE["ByRE MLIR<br/>with CCL compute ops"]
    end
    
    PT_MODEL --> PT_EXPORT
    PT_EXPORT --> FX_GRAPH
    FX_GRAPH --> PATCH
    PATCH --> RESOLVE_GROUP
    RESOLVE_GROUP --> IMPORT_ARGS
    IMPORT_ARGS --> CCL_OPS
    CCL_OPS --> STABLEHLO_MODULE
    STABLEHLO_MODULE --> BYTEIR_COMPILE
    BYTEIR_COMPILE --> BYRE_MODULE
```

The compilation pipeline involves special handling for PyTorch's c10d_functional operations. The FX importer patch [frontends/torch-frontend/third_party/patches/fx_importer.patch:32-86]() implements `_import_torch_c10d_functional_op_overload` which:

1. **Resolves Process Groups**: Extracts the process group information including rank, size, and global ranks
2. **Transforms Operands**: Converts group_name parameter into three separate operands: tag (group name string), global ranks list, and group size
3. **Generates CCL Operations**: Creates torch.operator nodes with CCL operation names

Sources: [frontends/torch-frontend/third_party/patches/fx_importer.patch:32-86](), [frontends/torch-frontend/third_party/patches/fx_importer.patch:104-108]()

### CCL Operation Attributes

Each CCL operation in the generated MLIR includes specific attributes:

```mermaid
graph LR
    subgraph "All-Reduce Attributes"
        AR_RED["reduction<br/>sum/product/min/max"]
        AR_REPL["replica_groups<br/>[[rank list]]"]
    end
    
    subgraph "All-Gather Attributes"
        AG_AXIS["axis<br/>concatenation dimension"]
        AG_REPL["replica_groups<br/>[[rank list]]"]
    end
    
    subgraph "Reduce-Scatter Attributes"
        RS_AXIS["axis<br/>scatter dimension"]
        RS_RED["reduction<br/>sum/product/min/max"]
        RS_REPL["replica_groups<br/>[[rank list]]"]
    end
    
    subgraph "Broadcast Attributes"
        BC_REPL["replica_groups<br/>[[src, ...ranks]]"]
    end
```

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:59-65](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:75-77]()

## Operation Semantics

### All-Reduce

**Purpose**: Performs element-wise reduction across all ranks and distributes the result to all ranks.

**Generated MLIR**:
```mlir
%result = torch.operator "ccl.all_reduce"(%input, %tag, %ranks, %size) 
  {reduction = "sum", replica_groups = [[0, 1, 2, 3]]} 
  : (!torch.vtensor<[4],f32>, ...) -> !torch.vtensor<[4],f32>
```

**Semantics**:
- Input tensor shape: `[...]`
- Output tensor shape: `[...]` (unchanged)
- Reduction operations: `"sum"`, `"product"`, `"min"`, `"max"`
- Result: Each rank receives the reduced tensor computed across all ranks

**Example**:
```python
class AllReduceModule(torch.nn.Module):
    def forward(self, x):
        return funcol.all_reduce(x, "sum", [0, 1, 2, 3])
```

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:14-20](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:68-77]()

### All-Gather

**Purpose**: Gathers tensors from all ranks and concatenates them along a specified dimension.

**Generated MLIR**:
```mlir
%result = torch.operator "ccl.all_gather"(%input, %tag, %ranks, %size) 
  {axis = 0, replica_groups = [[0, 1, 2, 3]]} 
  : (!torch.vtensor<[4],f32>, ...) -> !torch.vtensor<[16],f32>
```

**Semantics**:
- Input tensor shape: `[d0, d1, ..., dn]`
- Output tensor shape: `[d0 * world_size, d1, ..., dn]` (when axis=0)
- Result: Tensors from all ranks concatenated along specified axis

**Example**:
```python
class AllGatherModule(torch.nn.Module):
    def forward(self, x):
        return funcol.all_gather_tensor(x, 0, [0, 1, 2, 3])
```

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:22-28](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:79-89]()

### Reduce-Scatter

**Purpose**: Reduces tensor across all ranks and scatters chunks to respective ranks along a dimension.

**Generated MLIR**:
```mlir
%result = torch.operator "ccl.reduce_scatter"(%input, %tag, %ranks, %size) 
  {axis = 0, reduction = "sum", replica_groups = [[0, 1, 2, 3]]} 
  : (!torch.vtensor<[4],f32>, ...) -> !torch.vtensor<[1],f32>
```

**Semantics**:
- Input tensor shape: `[d0, d1, ..., dn]` where `d0` must be divisible by world_size
- Output tensor shape: `[d0 / world_size, d1, ..., dn]`
- Result: Each rank receives a chunk of the reduced tensor

**Example**:
```python
class ReduceScatterModule(torch.nn.Module):
    def forward(self, x):
        return funcol.reduce_scatter_tensor(x, "sum", 0, [0, 1, 2, 3])
```

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:30-36](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:52-65]()

### Broadcast

**Purpose**: Broadcasts tensor from a source rank to all ranks in the group.

**Generated MLIR**:
```mlir
%result = torch.operator "ccl.broadcast"(%input, %tag, %ranks, %size) 
  {replica_groups = [[2, 0, 1, 3]]} 
  : (!torch.vtensor<[4],f32>, ...) -> !torch.vtensor<[4],f32>
```

**Semantics**:
- Input tensor shape: `[...]`
- Output tensor shape: `[...]` (unchanged)
- The first rank in `replica_groups` is the source rank (rank 2 in example above)
- Result: All ranks receive the tensor from source rank

**Example**:
```python
class BroadcastModule(torch.nn.Module):
    def forward(self, x):
        return funcol.broadcast(x, 2, [0, 1, 2, 3])
```

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:38-44](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:91-101]()

## Process Group Resolution

The FX importer performs process group resolution to translate PyTorch's group handles into explicit rank lists:

```mermaid
graph TB
    subgraph "PyTorch Side"
        PG_HANDLE["group_name parameter<br/>string identifier"]
        C10D_RESOLVE["torch._C._distributed_c10d<br/>._resolve_process_group"]
        PG_INFO["ProcessGroup object<br/>rank(), size()"]
        GET_RANKS["c10d.get_process_group_ranks"]
    end
    
    subgraph "Resolved Information"
        TAG["tag: str<br/>group identifier"]
        GLOBAL_RANKS["global_ranks: List[int]<br/>[0,1,2,3]"]
        GROUP_SIZE["group_size: int<br/>4"]
    end
    
    subgraph "MLIR Operands"
        TAG_OP["StringAttr operand"]
        RANKS_OP["ListType.ofInts() operand"]
        SIZE_OP["int operand"]
    end
    
    PG_HANDLE --> C10D_RESOLVE
    C10D_RESOLVE --> PG_INFO
    PG_INFO --> GET_RANKS
    PG_INFO --> TAG
    GET_RANKS --> GLOBAL_RANKS
    PG_INFO --> GROUP_SIZE
    
    TAG --> TAG_OP
    GLOBAL_RANKS --> RANKS_OP
    GROUP_SIZE --> SIZE_OP
```

The resolution function [frontends/torch-frontend/third_party/patches/fx_importer.patch:39-44]() extracts:
1. **group_name**: String identifier for the process group
2. **global_ranks**: List of global rank IDs participating in the group
3. **group_size**: Number of processes in the group

These three pieces of information replace the original `group_name` parameter in the MLIR representation.

Sources: [frontends/torch-frontend/third_party/patches/fx_importer.patch:38-64]()

## End-to-End Example

### Distributed MLP with All-Reduce

The following example demonstrates a complete workflow using collective operations:

```python
class MLP(nn.Module):
    def __init__(self, hidden_dim, world_size):
        super().__init__()
        self.hidden_dim = hidden_dim
        self.world_size = world_size
        self.fc1 = nn.Linear(self.hidden_dim, self.hidden_dim * 4)
        self.fc2 = nn.Linear(self.hidden_dim * 4, self.hidden_dim)

    def forward(self, x):
        return funcol.all_reduce(
            self.fc2(self.fc1(x)), "sum", list(range(self.world_size))
        )
```

**Compilation Flow**:
```mermaid
graph TB
    MODEL["MLP Module<br/>with all_reduce"]
    EXPORT["torch.export.export(module, args)"]
    FX_PROG["ExportedProgram<br/>FX graph with c10d_functional ops"]
    COMPILE["compile_dynamo_model(prog, 'stablehlo')"]
    STABLEHLO["StableHLO MLIR<br/>with ccl.all_reduce"]
    BYTEIR["byteir.compile(input, output)"]
    BYRE["ByRE MLIR<br/>serialized format"]
    BRT_SESSION["brt.DistributedSession<br/>load and execute"]
    
    MODEL --> EXPORT
    EXPORT --> FX_PROG
    FX_PROG --> COMPILE
    COMPILE --> STABLEHLO
    STABLEHLO --> BYTEIR
    BYTEIR --> BYRE
    BYRE --> BRT_SESSION
```

**Usage Pattern**:
```python
# 1. Export and compile
module = MLP(hidden_dim=16, world_size=4)
x = torch.rand(10, 16)
prog = torch.export.export(module, (x,))
compiled_module = compile_dynamo_model(prog, "stablehlo")

# 2. ByteIR compilation
ir = compiled_module.operation.get_asm()
with open("stablehlo_ccl.mlir", "w") as f:
    f.write(ir)
byteir.compile("stablehlo_ccl.mlir", "ccl.mlir", entry_func="main")

# 3. Distributed execution
d_session = brt.DistributedSession(rank, nranks, host, port)
d_session.load("ccl.mlir")
req = d_session.new_request_context(None)
# Bind inputs and outputs
req.bind_arg(input_offset, data.data_ptr())
req.bind_arg(output_offset, output.data_ptr())
req.finish_io_binding()
req.run()
req.sync()
```

Sources: [runtime/python/examples/distribute_mlp.py:18-39](), [runtime/python/examples/distribute_mlp.py:111-138](), [runtime/python/examples/distribute_mlp.py:51-80]()

## Implementation Details

### FX Importer Patch

The FX importer requires patching to handle c10d_functional operations. Key modifications include:

1. **Import AsyncCollectiveTensor** [frontends/torch-frontend/third_party/patches/fx_importer.patch:9-11](): Support for PyTorch's asynchronous collective tensor type

2. **Handle OpOverloadPacket** [frontends/torch-frontend/third_party/patches/fx_importer.patch:20-24](): Dispatch operations that don't have a specific overload

3. **Special c10d_functional Processing** [frontends/torch-frontend/third_party/patches/fx_importer.patch:104-108](): Replace namespace in operation names from `_c10d_functional` to `c10d_functional` for consistency

4. **Unwrap AsyncCollectiveTensor** [frontends/torch-frontend/third_party/patches/fx_importer.patch:141-142](): Extract underlying tensor from async collective wrapper

### Testing Infrastructure

The test suite [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py]() validates:

- **Correct IR Generation**: FileCheck assertions verify operation names, attributes, and result types
- **Multi-Process Testing**: `DistributedTestBase` with 4 GPUs using NCCL backend
- **End-to-End Compilation**: MLP model with all_reduce demonstrates complete workflow

Test utilities [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py:26-84]() provide:
- `DistributedTestBase`: Base class for multi-process distributed tests
- `@with_comms` decorator: Automatic process group initialization and cleanup
- Backend selection: NCCL for CUDA, Gloo for CPU

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:46-104](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py:26-84]()

## Limitations and Future Work

Current implementation notes:

1. **Send/Recv Operations**: Point-to-point communication operations are not yet implemented [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:103]()

2. **Group Constraints**: Process groups must be known at compile time; dynamic group formation is not supported

3. **Backend Support**: Primary backend is NCCL for GPU; CPU collective operations use Gloo but are less optimized

4. **Replica Groups**: All operations must specify explicit replica groups in the format `[[rank0, rank1, ...]]`

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:103]()

---

