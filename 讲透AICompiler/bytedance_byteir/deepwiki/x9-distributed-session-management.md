<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Distributed Session Management · fetched 2026-11-17 -->

# Distributed Session Management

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

This document describes the distributed session management system in ByteIR Runtime (BRT), which enables multi-GPU and multi-node execution of compiled models with collective communication operations. Distributed sessions coordinate execution across multiple ranks (processes) and manage inter-device communication through collective operations.

For information about single-device session management, see [Session and Request Context](#5.1.1). For details on collective operation compilation, see [Collective Operations](#5.2.1).

## System Architecture

The distributed session management system consists of three main components: the coordination server, per-rank distributed sessions, and the collective communication backend (NCCL).

### Distributed Session Architecture

```mermaid
graph TB
    subgraph "Coordination Layer"
        Server["brt.create_server()<br/>Coordination Server<br/>Port Management"]
    end
    
    subgraph "Rank 0 Process"
        DS0["brt.DistributedSession<br/>rank=0, nranks=4"]
        Req0["RequestContext<br/>I/O Binding"]
        NCCL0["NCCL Communicator<br/>GPU 0"]
    end
    
    subgraph "Rank 1 Process"
        DS1["brt.DistributedSession<br/>rank=1, nranks=4"]
        Req1["RequestContext<br/>I/O Binding"]
        NCCL1["NCCL Communicator<br/>GPU 1"]
    end
    
    subgraph "Rank 2 Process"
        DS2["brt.DistributedSession<br/>rank=2, nranks=4"]
        Req2["RequestContext<br/>I/O Binding"]
        NCCL2["NCCL Communicator<br/>GPU 2"]
    end
    
    subgraph "Rank 3 Process"
        DS3["brt.DistributedSession<br/>rank=3, nranks=4"]
        Req3["RequestContext<br/>I/O Binding"]
        NCCL3["NCCL Communicator<br/>GPU 3"]
    end
    
    Server --> DS0
    Server --> DS1
    Server --> DS2
    Server --> DS3
    
    DS0 --> Req0
    DS1 --> Req1
    DS2 --> Req2
    DS3 --> Req3
    
    Req0 --> NCCL0
    Req1 --> NCCL1
    Req2 --> NCCL2
    Req3 --> NCCL3
    
    NCCL0 -.->|"Collective Ops"| NCCL1
    NCCL1 -.->|"Collective Ops"| NCCL2
    NCCL2 -.->|"Collective Ops"| NCCL3
    NCCL3 -.->|"Collective Ops"| NCCL0
```

**Sources:** [runtime/python/examples/distribute_mlp.py:51-80]()

## DistributedSession Class

The `brt.DistributedSession` class extends the capabilities of `brt.Session` to support multi-rank execution. Each rank creates its own `DistributedSession` instance with identical configuration.

### Initialization

```python
# Create coordination server (typically on rank 0 or separate process)
port = brt.get_free_port()
brt.create_server(world_size, port)

# On each rank process
d_session = brt.DistributedSession(rank, nranks, host, port)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `rank` | int | The rank ID of this process (0 to nranks-1) |
| `nranks` | int | Total number of ranks in the distributed execution |
| `host` | str | Hostname or IP address of coordination server |
| `port` | int | Port number of coordination server |

### Configuration Loading

The `load_config()` method provides configuration information to all ranks:

```python
config = [model_path] * nranks  # Each rank uses same model
ir = d_session.load_config(config)
```

### Model Loading

```python
d_session.load(model_path)  # Load compiled ByRE model
```

The model must contain collective operations (CCL dialect ops) that have been properly compiled with rank group information.

**Sources:** [runtime/python/examples/distribute_mlp.py:52-56]()

## Request Context and Execution

Each rank creates its own request context and binds rank-specific input/output tensors.

### Execution Flow

```mermaid
graph LR
    subgraph "Per-Rank Execution Flow"
        Create["new_request_context()"]
        Bind["bind_arg()<br/>Input/Output Tensors"]
        Finish["finish_io_binding()"]
        Run["run()"]
        Sync["sync()"]
    end
    
    Create --> Bind
    Bind --> Finish
    Finish --> Run
    Run --> Sync
```

### Example Usage

```python
req = d_session.new_request_context(None)

# Bind input tensors (rank-specific data)
for offset in d_session.get_input_arg_offsets():
    req.bind_arg(offset, input_tensor.data_ptr())

# Bind output tensors
for offset in d_session.get_output_arg_offsets():
    output = torch.empty(
        d_session.get_static_shape(offset), 
        dtype=torch.float32, 
        device="cuda"
    )
    req.bind_arg(offset, output.data_ptr())

req.finish_io_binding()
req.run()  # Executes with collective communication
req.sync()
```

**Sources:** [runtime/python/examples/distribute_mlp.py:58-78]()

## Distributed Execution Model

### Multi-Process Setup

The system uses PyTorch's multiprocessing spawn to launch multiple rank processes:

```python
import torch.multiprocessing as mp

def worker_fn(rank, world_size, host, port):
    # Initialize process group
    setup(rank, world_size)
    
    # Create distributed session
    d_session = brt.DistributedSession(rank, world_size, host, port)
    # ... execution logic ...
    
    cleanup()

# Launch all ranks
mp.spawn(worker_fn, args=(world_size, host, port), nprocs=world_size, join=True)
```

### Process Group Initialization

Each rank initializes the PyTorch distributed process group with NCCL backend:

```python
def setup(rank, world_size):
    os.environ["MASTER_ADDR"] = "127.0.0.1"
    os.environ["MASTER_PORT"] = "29500"
    dist.init_process_group(backend="nccl", rank=rank, world_size=world_size)

def cleanup():
    dist.destroy_process_group()
```

**Sources:** [runtime/python/examples/distribute_mlp.py:41-48](), [runtime/python/examples/distribute_mlp.py:82-108](), [runtime/python/examples/distribute_mlp.py:131-134]()

## Collective Operations Support

The distributed session system supports collective communication operations through the CCL (Collective Communication Library) dialect.

### Supported Collective Operations

| Operation | Description | FX Graph Representation |
|-----------|-------------|-------------------------|
| `all_reduce` | Reduces values across all ranks | `funcol.all_reduce(tensor, "sum", ranks)` |
| `all_gather` | Gathers tensors from all ranks | `funcol.all_gather_tensor(tensor, dim, ranks)` |
| `reduce_scatter` | Reduces and scatters across ranks | `funcol.reduce_scatter_tensor(tensor, "sum", dim, ranks)` |
| `broadcast` | Broadcasts from source rank | `funcol.broadcast(tensor, src, ranks)` |

### Compilation Flow for Collective Operations

```mermaid
graph TD
    PyTorch["PyTorch Model<br/>torch.nn.Module<br/>funcol operations"]
    Export["torch.export.export()<br/>FX GraphModule"]
    StableHLO["compile_dynamo_model()<br/>StableHLO + CCL ops<br/>ccl.all_reduce, ccl.all_gather, etc."]
    ByteIR["byteir.compile()<br/>ByRE Runtime IR<br/>byre.compute with CCL"]
    Execution["brt.DistributedSession<br/>NCCL Execution"]
    
    PyTorch --> Export
    Export --> StableHLO
    StableHLO --> ByteIR
    ByteIR --> Execution
```

### Example: Distributed MLP with All-Reduce

```python
class MLP(nn.Module):
    def __init__(self, hidden_dim, world_size):
        super().__init__()
        self.fc1 = nn.Linear(hidden_dim, hidden_dim * 4)
        self.fc2 = nn.Linear(hidden_dim * 4, hidden_dim)
    
    def forward(self, x):
        return funcol.all_reduce(
            self.fc2(self.fc1(x)), 
            "sum", 
            list(range(self.world_size))
        )
```

The `funcol.all_reduce` operation is compiled into CCL dialect operations with replica group information, which BRT executes using NCCL.

**Sources:** [runtime/python/examples/distribute_mlp.py:18-38](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:14-44]()

## Replica Groups and Rank Mapping

Collective operations specify replica groups that define which ranks participate in the communication.

### Replica Group Configuration

When compiling collective operations, the FX graph importer extracts process group information:

```python
# From fx_importer.patch
def resolve_group_name(group_name: str) -> Tuple[str, List[int], int]:
    group = torch._C._distributed_c10d._resolve_process_group(group_name)
    group_rank = group.rank()
    group_size = group.size()
    global_group_ranks = c10d.get_process_group_ranks(group)
    return group_name, global_group_ranks, group_size
```

The importer converts PyTorch c10d_functional operations to CCL dialect operations with explicit replica group specifications:

```
# StableHLO/CCL representation
ccl.all_reduce {
  reduction = "sum",
  replica_groups = [[0, 1, 2, 3]]
} : tensor<4xf32> -> tensor<4xf32>
```

**Sources:** [frontends/torch-frontend/third_party/patches/fx_importer.patch:32-85](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:56-77]()

## Testing Infrastructure

The distributed session system includes comprehensive testing utilities for multi-rank scenarios.

### DistributedTestBase Class

```python
class DistributedTestBase(MultiProcessTestCase):
    @property
    def world_size(self) -> int:
        return NUM_DEVICES
    
    @property
    def backend(self) -> str:
        return PG_BACKEND  # "nccl" or "gloo"
    
    def init_pg(self) -> None:
        dist.init_process_group(
            backend=self.backend,
            world_size=self.world_size,
            rank=self.rank,
            init_method=f"file://{self.file_name}",
            timeout=datetime.timedelta(seconds=1200),
        )
```

### with_comms Decorator

The `@with_comms` decorator handles process group initialization and cleanup:

```python
@with_comms
def test_all_reduce(self):
    module = AllReduceModule()
    inputs = [torch.tensor([1, 2, 3, 4], dtype=torch.float32)]
    prog = torch.export.export(module, tuple(inputs))
    
    if dist.get_rank() == 0:
        module = compile_dynamo_model(prog, "stablehlo")
        # Verify CCL operations in IR
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py:26-84](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:46-102]()

## Complete End-to-End Example

### Step 1: Model Definition and Compilation

```python
# Define model with collective operations
module = MLP(hidden_dim=16, world_size=4)
x = torch.rand(10, 16)
prog = torch.export.export(module, (x,))

# Compile to StableHLO with CCL ops
module = compile_dynamo_model(prog, "stablehlo")
with open("stablehlo_ccl.mlir", "w") as f:
    f.write(module.operation.get_asm())

# Compile to ByRE runtime format
byteir.compile("stablehlo_ccl.mlir", "ccl.mlir", entry_func="main")
```

### Step 2: Server Creation

```python
port = brt.get_free_port()
brt.create_server(world_size=4, port=port)
```

### Step 3: Distributed Execution

```python
def infer(rank, world_size, host, port):
    # Initialize PyTorch distributed
    setup(rank, world_size)
    
    # Create distributed session
    d_session = brt.DistributedSession(rank, world_size, host, port)
    config = ["ccl.mlir"] * world_size
    d_session.load_config(config)
    d_session.load("ccl.mlir")
    
    # Prepare rank-specific input
    data = torch.ones(10, 16) * (rank + 1)
    data = data.to(f"cuda:{rank}")
    
    # Execute
    req = d_session.new_request_context(None)
    
    for offset in d_session.get_input_arg_offsets():
        req.bind_arg(offset, data.data_ptr())
    
    output = torch.empty(
        d_session.get_static_shape(d_session.get_output_arg_offsets()[0]),
        dtype=torch.float32,
        device="cuda"
    )
    req.bind_arg(d_session.get_output_arg_offsets()[0], output.data_ptr())
    
    req.finish_io_binding()
    req.run()
    req.sync()
    
    cleanup()
    return output

# Launch all ranks
mp.spawn(infer, args=(world_size, host, port), nprocs=world_size, join=True)
```

**Sources:** [runtime/python/examples/distribute_mlp.py:111-138]()

## Key API Methods

### brt.DistributedSession Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `load_config(config)` | str | Loads configuration list (one path per rank) |
| `load(model_path)` | None | Loads compiled ByRE model |
| `new_request_context(stream)` | RequestContext | Creates execution context |
| `get_input_arg_offsets()` | List[int] | Returns input tensor offsets |
| `get_output_arg_offsets()` | List[int] | Returns output tensor offsets |
| `get_static_shape(offset)` | List[int] | Returns tensor shape for given offset |

### Coordination Server Functions

| Function | Description |
|----------|-------------|
| `brt.get_free_port()` | Finds available port for coordination |
| `brt.create_server(world_size, port)` | Creates coordination server |

**Sources:** [runtime/python/examples/distribute_mlp.py:51-80]()

## Backend Requirements

The distributed session system requires:

1. **NCCL Backend**: For GPU collective communication operations
2. **PyTorch Distributed**: For process group management
3. **Multi-GPU System**: Sufficient GPUs for world_size ranks
4. **Compiled Model**: ByRE format with CCL dialect operations

### Environment Configuration

```python
# Set before distributed initialization
os.environ["MASTER_ADDR"] = "127.0.0.1"
os.environ["MASTER_PORT"] = "29500"

# Optional: NCCL debugging
os.environ["NCCL_DEBUG"] = "INFO"
```

**Sources:** [runtime/python/examples/distribute_mlp.py:41-44](), [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py:35-52]()

---

