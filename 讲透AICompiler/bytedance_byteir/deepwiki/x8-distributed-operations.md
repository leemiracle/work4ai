<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Distributed Operations · fetched 2026-11-17 -->

# Distributed Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Transforms/GraphClusteringByDevice.h](compiler/include/byteir/Transforms/GraphClusteringByDevice.h)
- [compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp](compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp)
- [compiler/lib/Transforms/GraphClusteringByDevice.cpp](compiler/lib/Transforms/GraphClusteringByDevice.cpp)
- [compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir](compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir)
- [compiler/test/lib/Analysis/CMakeLists.txt](compiler/test/lib/Analysis/CMakeLists.txt)
- [compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp](compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp)
- [frontends/torch-frontend/scripts/build_and_test.sh](frontends/torch-frontend/scripts/build_and_test.sh)
- [frontends/torch-frontend/scripts/envsetup.sh](frontends/torch-frontend/scripts/envsetup.sh)
- [frontends/torch-frontend/third_party/patches/fx_importer.patch](frontends/torch-frontend/third_party/patches/fx_importer.patch)
- [frontends/torch-frontend/torch-cpu-requirements.txt](frontends/torch-frontend/torch-cpu-requirements.txt)
- [frontends/torch-frontend/torch-cuda-requirements.txt](frontends/torch-frontend/torch-cuda-requirements.txt)
- [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py](frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py)
- [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py](frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py)
- [runtime/python/examples/distribute_mlp.py](runtime/python/examples/distribute_mlp.py)
- [tests/build_and_test_e2e.sh](tests/build_and_test_e2e.sh)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir)
- [tests/numerical_test/torch_dynamo_e2e_testing/backend.py](tests/numerical_test/torch_dynamo_e2e_testing/backend.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/execute.py](tests/numerical_test/torch_dynamo_e2e_testing/execute.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py](tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py)

</details>



## Purpose and Scope

This page documents the PyTorch frontend's support for distributed collective communication operations from `torch.distributed._functional_collectives`. It covers how these operations are imported from FX graphs, converted to ByteIR's CCL dialect, and executed in a distributed runtime environment.

For general PyTorch frontend compilation, see [3.1.1](#3.1.1). For FX graph processing patterns, see [3.1.2](#3.1.2). For distributed runtime execution details, see [5.2.2](#5.2.2).

## Overview

The torch frontend supports PyTorch's functional collective operations (`funcol`) for data-parallel and model-parallel training patterns. These operations enable communication between multiple processes in distributed PyTorch models.

**Supported Operations**:
- `funcol.all_reduce` - Reduce tensors across all processes
- `funcol.all_gather_tensor` - Gather tensors from all processes
- `funcol.reduce_scatter_tensor` - Reduce and scatter tensors
- `funcol.broadcast` - Broadcast tensor from one process to all

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:1-104]()

## FX Importer Patches

### Patching torch-mlir

The torch frontend applies patches to torch-mlir's `fx_importer.py` to handle c10d_functional operations. The patches are located at [frontends/torch-frontend/third_party/patches/fx_importer.patch:1-178]() and are applied during build via [frontends/torch-frontend/scripts/envsetup.sh:23-29]().

**Key Modifications**:

1. **AsyncCollectiveTensor Import**: Adds support for `torch.distributed._functional_collectives.AsyncCollectiveTensor`
2. **OpOverloadPacket Handling**: Retrieves actual operation from `node.meta["original_aten"]`
3. **Custom Operand Import**: New method `_import_torch_c10d_functional_op_overload` for collective ops
4. **Operation Name Normalization**: Standardizes namespace to `c10d_functional`

Sources: [frontends/torch-frontend/third_party/patches/fx_importer.patch:9-11](), [frontends/torch-frontend/third_party/patches/fx_importer.patch:20-24](), [frontends/torch-frontend/third_party/patches/fx_importer.patch:104-108]()

### Process Group Resolution

```mermaid
graph TD
    FXNode["FX Node<br/>c10d_functional.all_reduce"]
    ExtractArgs["Extract Arguments<br/>tensor, reduction, group_name"]
    ResolveGroup["resolve_group_name()<br/>torch._C._distributed_c10d"]
    GetRanks["get_process_group_ranks()<br/>Global rank list"]
    CreateOperands["Create MLIR Operands<br/>tag, global_ranks, group_size"]
    ImportOther["Import Other Arguments<br/>tensor, reduction"]
    MLIROp["MLIR Operation<br/>torch.operator"]
    
    FXNode --> ExtractArgs
    ExtractArgs --> ResolveGroup
    ResolveGroup --> GetRanks
    GetRanks --> CreateOperands
    ExtractArgs --> ImportOther
    CreateOperands --> MLIROp
    ImportOther --> MLIROp
```

The `resolve_group_name` function transforms a process group name into three values:

```python
def resolve_group_name(group_name: str) -> Tuple[str, List[int], int]:
    group = torch._C._distributed_c10d._resolve_process_group(group_name)
    group_rank = group.rank()
    group_size = group.size()
    global_group_ranks = c10d.get_process_group_ranks(group)
    return group_name, global_group_ranks, group_size
```

**Output**:
- `group_name` (str): Tag for the process group
- `global_group_ranks` (List[int]): Global ranks participating in the group
- `group_size` (int): Number of processes in the group

Sources: [frontends/torch-frontend/third_party/patches/fx_importer.patch:39-44]()

### AsyncCollectiveTensor Unwrapping

When creating tensor literals, the importer unwraps `AsyncCollectiveTensor` to access underlying data:

```python
tensor = tensor.elem if isinstance(tensor, TorchAsyncCollectiveTensor) else tensor
```

This occurs in `_make_vtensor_literal_op` at [frontends/torch-frontend/third_party/patches/fx_importer.patch:141-142]().

### OpOverloadPacket Support

The patch adds handling for `OpOverloadPacket` targets by retrieving the actual operation from metadata:

```python
elif isinstance(target, torch._ops.OpOverloadPacket):
    # Retrieval OpOverload from node.meta and dispatch a aten op
    assert "original_aten" in node.meta and node.meta["original_aten"] is not None
    self._import_torch_op_overload(loc, node, node.meta["original_aten"])
```

Sources: [frontends/torch-frontend/third_party/patches/fx_importer.patch:20-24]()

## Compilation Pipeline

### End-to-End Flow

```mermaid
graph TB
    PyTorchModel["torch.nn.Module<br/>with funcol.all_reduce"]
    TorchExport["torch.export.export<br/>ExportedProgram"]
    FXGraph["FX GraphModule<br/>call_function nodes"]
    PatchedImporter["Patched FX Importer<br/>_import_torch_c10d_functional"]
    TorchOps["torch.operator<br/>c10d_functional.all_reduce"]
    CompileDynamo["compile_dynamo_model<br/>(stablehlo)"]
    CCLOps["CCL Dialect<br/>ccl.all_reduce"]
    StableHLOIR["StableHLO MLIR"]
    ByteIRCompile["byteir.compile<br/>(entry_func='main')"]
    ByreMLIR["Byre MLIR<br/>with CCL ops"]
    
    PyTorchModel --> TorchExport
    TorchExport --> FXGraph
    FXGraph --> PatchedImporter
    PatchedImporter --> TorchOps
    TorchOps --> CompileDynamo
    CompileDynamo --> CCLOps
    CompileDynamo --> StableHLOIR
    CCLOps --> StableHLOIR
    StableHLOIR --> ByteIRCompile
    ByteIRCompile --> ByreMLIR
```

Sources: [runtime/python/examples/distribute_mlp.py:116-127]()

### PyTorch to CCL Mapping

| PyTorch Operation | CCL Operation | Key Attributes |
|-------------------|---------------|----------------|
| `funcol.all_reduce(x, "sum", [0,1,2,3])` | `ccl.all_reduce` | `reduction = "sum"`, `replica_groups = [[0, 1, 2, 3]]` |
| `funcol.all_gather_tensor(x, 0, [0,1,2,3])` | `ccl.all_gather` | `axis = 0`, `replica_groups = [[0, 1, 2, 3]]` |
| `funcol.reduce_scatter_tensor(x, "sum", 0, [0,1,2,3])` | `ccl.reduce_scatter` | `axis = 0`, `reduction = "sum"`, `replica_groups = [[0, 1, 2, 3]]` |
| `funcol.broadcast(x, 2, [0,1,2,3])` | `ccl.broadcast` | `replica_groups = [[2, 0, 1, 3]]` (reordered) |

**replica_groups**: A 2D array where each subarray specifies ranks in a collective group. Example: `[[0, 1], [2, 3]]` creates two groups.

**reduction**: Reduction operation type - `"sum"`, `"prod"`, `"min"`, `"max"`, or `"mean"`.

**axis**: Dimension along which to gather or scatter tensors (for all_gather and reduce_scatter).

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:52-101]()

## Testing Infrastructure

### Distributed Test Base

```mermaid
graph TB
    DistTestBase["DistributedTestBase<br/>MultiProcessTestCase"]
    WorldSize["world_size property<br/>NUM_DEVICES (4)"]
    Backend["backend property<br/>'nccl' or 'gloo'"]
    InitPG["init_pg()<br/>dist.init_process_group"]
    DestroyPG["destroy_pg()<br/>dist.destroy_process_group"]
    WithComms["@with_comms decorator"]
    TestMethod["test_all_reduce()<br/>test_all_gather(), etc."]
    
    DistTestBase --> WorldSize
    DistTestBase --> Backend
    DistTestBase --> InitPG
    DistTestBase --> DestroyPG
    WithComms --> InitPG
    InitPG --> TestMethod
    TestMethod --> DestroyPG
```

The `DistributedTestBase` class extends PyTorch's `MultiProcessTestCase` to spawn multiple processes for distributed testing. The `@with_comms` decorator wraps test methods to initialize and cleanup the process group.

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py:26-62](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py:69-84]()

### Unit Test Example

**Test Module Definition**:

```python
class AllReduceModule(torch.nn.Module):
    def __init__(self):
        super().__init__()

    def forward(self, x):
        return funcol.all_reduce(x, "sum", [0, 1, 2, 3])
```

**Test Method**:

```python
@with_comms
def test_all_reduce(self):
    module = AllReduceModule()
    inputs = [torch.tensor([1, 2, 3, 4], dtype=torch.float32)]
    prog = torch.export.export(module, tuple(inputs))
    if dist.get_rank() == 0:
        module = compile_dynamo_model(prog, "stablehlo")
        ir = module.operation.get_asm()
        FileCheck().check("@main").check("ccl.all_reduce").check(
            'reduction = "sum"'
        ).check("replica_groups = [[0, 1, 2, 3]]").check("-> tensor<4xf32>").run(ir)
```

The test verifies:
1. Successful export to ExportedProgram
2. Compilation to StableHLO MLIR
3. Presence of `ccl.all_reduce` operation
4. Correct attributes (`reduction`, `replica_groups`)
5. Correct output type

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:14-77]()

### E2E Test with MLP

The test suite includes a multi-layer perceptron with all_reduce:

```python
class MLP(torch.nn.Module):
    def __init__(self, hidden_dim, world_size):
        super().__init__()
        self.hidden_dim = hidden_dim
        self.world_size = world_size
        self.fc1 = torch.nn.Linear(self.hidden_dim, self.hidden_dim * 4)
        self.fc2 = torch.nn.Linear(self.hidden_dim * 4, self.hidden_dim)

    def forward(self, x):
        return funcol.all_reduce(
            self.fc2(self.fc1(x)), "sum", list(range(self.world_size))
        )
```

This tests the complete pipeline: linear layers, activations, and collective communication in a single forward pass.

Sources: [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:106-136]()

## Distributed Runtime Execution

### DistributedSession Workflow

```mermaid
graph TB
    SetupPG["setup(rank, world_size)<br/>dist.init_process_group"]
    GetPort["brt.get_free_port()<br/>Master allocates port"]
    CreateServer["brt.create_server<br/>(world_size, port)"]
    SpawnProc["mp.spawn<br/>(nprocs=world_size)"]
    CreateDSession["brt.DistributedSession<br/>(rank, nranks, host, port)"]
    LoadConfig["d_session.load_config<br/>(config)"]
    LoadModule["d_session.load<br/>(ccl_ir_name)"]
    NewReq["d_session.new_request_context<br/>(None)"]
    BindIO["req.bind_arg<br/>(inputs, outputs)"]
    FinishIO["req.finish_io_binding()"]
    Run["req.run()"]
    Sync["req.sync()"]
    
    GetPort --> CreateServer
    CreateServer --> SpawnProc
    SpawnProc --> SetupPG
    SetupPG --> CreateDSession
    CreateDSession --> LoadConfig
    LoadConfig --> LoadModule
    LoadModule --> NewReq
    NewReq --> BindIO
    BindIO --> FinishIO
    FinishIO --> Run
    Run --> Sync
```

Sources: [runtime/python/examples/distribute_mlp.py:41-109]()

### Master Process Compilation

The master process compiles the model once before spawning workers:

```python
# Compile model
module = MLP(hidden_dim, world_size)
x = torch.rand(10, hidden_dim)
prog = torch.export.export(module, (x,))

# Convert to StableHLO
module = compile_dynamo_model(prog, "stablehlo")
ir = module.operation.get_asm()

# Write MLIR
with open(stablehlo_ir_name, "w") as f:
    f.write(ir)

# Compile to Byre with CCL ops
byteir.compile(stablehlo_ir_name, ccl_ir_name, entry_func="main")
```

Sources: [runtime/python/examples/distribute_mlp.py:116-127]()

### Server Initialization

The master creates a server for rank coordination:

```python
port = brt.get_free_port()
brt.create_server(world_size, port)
```

This server coordinates the distributed session setup across ranks.

Sources: [runtime/python/examples/distribute_mlp.py:129-130]()

### Worker Process Execution

Each worker process executes the following:

**1. Initialize Process Group**:

```python
def setup(rank, world_size):
    os.environ["MASTER_ADDR"] = "127.0.0.1"
    os.environ["MASTER_PORT"] = "29500"
    dist.init_process_group(backend="nccl", rank=rank, world_size=world_size)
```

**2. Create DistributedSession**:

```python
d_session = brt.DistributedSession(rank, nranks, host, port)
```

**3. Load Configuration and Module**:

```python
config = [ccl_ir_name] * nranks
ir = d_session.load_config(config)
d_session.load(ccl_ir_name)
```

**4. Create Request Context and Bind I/O**:

```python
req = d_session.new_request_context(None)

# Bind input
for offset in d_session.get_input_arg_offsets():
    req.bind_arg(offset, data.data_ptr())

# Bind outputs
outputs = []
for offset in d_session.get_output_arg_offsets():
    outputs.append(
        torch.empty(
            d_session.get_static_shape(offset), 
            dtype=torch.float32, 
            device="cuda"
        )
    )
    req.bind_arg(offset, outputs[-1].data_ptr())
```

**5. Execute**:

```python
req.finish_io_binding()
req.run()
req.sync()
```

Sources: [runtime/python/examples/distribute_mlp.py:41-80]()

### Multi-Process Launch

Use `torch.multiprocessing.spawn` to launch workers:

```python
mp.spawn(
    infer, 
    args=(world_size, hidden_dim, host, port), 
    nprocs=world_size, 
    join=True
)
```

The `infer` function receives `rank` as its first argument, followed by the args tuple.

Sources: [runtime/python/examples/distribute_mlp.py:132-134]()

## Build and Test

### Building with Patches

Build the torch frontend with distributed support:

```bash
bash frontends/torch-frontend/scripts/build_and_test.sh
```

This script:
1. Sources `envsetup.sh` to apply patches
2. Builds torch-mlir with patched fx_importer
3. Builds torch frontend Python package
4. Runs tests (can skip with `--no-test`)

Sources: [frontends/torch-frontend/scripts/build_and_test.sh:33-58]()

### Running E2E Tests

Execute end-to-end tests including distributed models:

```bash
bash tests/build_and_test_e2e.sh
```

This builds compiler, runtime, and torch frontend, then runs:
- Numerical tests with distributed models
- Profiling tests
- Compatibility tests

Sources: [tests/build_and_test_e2e.sh:1-42]()

### Test Environment Setup

The test environment requires:

**CUDA Setup**:
```
torch==2.4.1+cu118
torchvision==0.19.1+cu118
```

**CPU Setup**:
```
torch==2.4.1+cpu
torchvision==0.19.1+cpu
```

**Distributed Environment Variables**:
- `MASTER_ADDR`: Hostname of rank 0 process
- `MASTER_PORT`: Port for process group communication
- `TORCH_DISABLE_NATIVE_FUNCOL`: Set to `1` to ensure custom collective implementation

Sources: [frontends/torch-frontend/torch-cuda-requirements.txt:1-5](), [frontends/torch-frontend/torch-cuda-requirements.txt:1-5](), [frontends/torch-frontend/scripts/build_and_test.sh:57]()

## Implementation Details

### FakeTensor Handling

The patch handles `FakeTensor` instances during export by generating random data:

```python
if isinstance(tensor, TorchFakeTensor):
    np_tensor = np.random.rand(*list(tensor.shape)).astype(npy_dtype)
else:
    np_tensor = np.array(tensor.tolist()).astype(npy_dtype)
```

This allows exporting models under fake mode, where parameters are `FakeTensor` instances rather than actual data.

Sources: [frontends/torch-frontend/third_party/patches/fx_importer.patch:154-157]()

### Operation Registration

For unregistered operations (including c10d_functional ops), the patch creates `torch.operator` operations:

```python
if not context.is_registered_operation(mlir_op_name):
    mlir_op_name_ = mlir_op_name[6:] if mlir_op_name.startswith("torch.") else mlir_op_name
    operation = Operation.create(
        "torch.operator",
        attributes={"name": StringAttr.get(mlir_op_name_)},
        results=result_types,
        operands=operands,
        loc=loc,
    )
```

The operation name is stored in a `name` attribute, stripping the `torch.` prefix if present.

Sources: [frontends/torch-frontend/third_party/patches/fx_importer.patch:169-177]()

### Operand Processing

The `_import_torch_c10d_functional_op_overload` method processes operands differently based on parameter name:

**group_name Parameter**:
- Resolves to tag, global_ranks, group_size
- Creates three MLIR operands

**group_size Parameter**:
- Extracted for validation
- Not passed as operand (derived from group_name)

**tag Parameter**:
- Extracted for validation
- Not passed as operand (derived from group_name)

**Other Parameters**:
- Imported normally using `_import_argument` or `_import_default_value`

Sources: [frontends/torch-frontend/third_party/patches/fx_importer.patch:46-84]()

## Limitations

### Current Limitations

1. **Send/Recv Operations**: While mentioned in test comments, send/recv operations are not fully implemented or tested. See [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:103]().

2. **Process Group Initialization**: The process group must be initialized via `dist.init_process_group` before exporting the model, so that `resolve_group_name` can query group information.

3. **Backend Support**: Distributed execution primarily targets NCCL backend for GPU. CPU distributed execution uses Gloo backend but has limited testing.

4. **Synchronous Execution**: The current implementation does not support asynchronous collective operations. All collectives block until completion.

### Future Work

Integration with `torch.compile` through the `byteir_compile_fx` backend is demonstrated in E2E tests (see [6.1.2](#6.1.2)), but production deployment patterns are still under development.

Sources: [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:142-177]()

## Related Pages

- [3.1.1](#3.1.1) - PyTorch compilation pipeline overview
- [3.1.2](#3.1.2) - FX graph preprocessing and pattern rewriting
- [4.2.4](#4.2.4) - CCL dialect operation specifications
- [5.2](#5.2) - Distributed runtime execution architecture
- [5.2.1](#5.2.1) - CCL operation compilation details
- [5.2.2](#5.2.2) - DistributedSession management and coordination
- [6.1.2](#6.1.2) - TorchDynamo E2E tests with distributed models

---

