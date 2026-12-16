<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page DeviceMesh and Device Topology · fetched 2026-11-19 -->

# DeviceMesh and Device Topology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/distributed/elastic/rendezvous/etcd_server_test.py](test/distributed/elastic/rendezvous/etcd_server_test.py)
- [test/distributed/test_device_mesh.py](test/distributed/test_device_mesh.py)
- [torch/_dynamo/create_parameter_op.py](torch/_dynamo/create_parameter_op.py)
- [torch/_export/passes/replace_quantized_ops_with_standard_ops_pass.py](torch/_export/passes/replace_quantized_ops_with_standard_ops_pass.py)
- [torch/_functorch/vmap.py](torch/_functorch/vmap.py)
- [torch/ao/nn/intrinsic/quantized/dynamic/modules/linear_relu.py](torch/ao/nn/intrinsic/quantized/dynamic/modules/linear_relu.py)
- [torch/ao/nn/quantized/modules/utils.py](torch/ao/nn/quantized/modules/utils.py)
- [torch/distributed/_mesh_layout.py](torch/distributed/_mesh_layout.py)
- [torch/distributed/_shard/sharded_tensor/_ops/tensor_ops.py](torch/distributed/_shard/sharded_tensor/_ops/tensor_ops.py)
- [torch/distributed/checkpoint/_fsspec_filesystem.py](torch/distributed/checkpoint/_fsspec_filesystem.py)
- [torch/distributed/device_mesh.py](torch/distributed/device_mesh.py)
- [torch/distributed/elastic/rendezvous/etcd_server.py](torch/distributed/elastic/rendezvous/etcd_server.py)

</details>



## Purpose and Scope

This page documents the `DeviceMesh` class, its internal layout algebra via `_MeshLayout` and `_FlatLayout`, how `ProcessGroup`s are managed per mesh dimension, and local tensor simulation modes used for testing and compiler integration. These components form the core device topology layer enabling distributed tensor abstractions (`DTensor`) and collective communication within PyTorch distributed training.

For related topics, see:
- `DTensor` architecture and placement types: [4.2.1]()
- Collective communication and redistribution planning: [4.2.3]()
- ProcessGroup abstraction and backends: [4.1.1]()

Sources: [torch/distributed/device_mesh.py:1-40](), [torch/distributed/_mesh_layout.py:1-30]()

---

## Overview

At the heart of PyTorch’s distributed tensor system lies the concept of a **device mesh**: an N-dimensional grid that logically arranges all participating devices (process ranks) across multiple parallelism axes such as data parallelism, tensor model parallelism, or pipeline parallelism.

Each element in the mesh is a global process rank, and each mesh dimension is associated with a corresponding `ProcessGroup` that manages communication across that axis. All ranks must instantiate identical `DeviceMesh` objects with the same topology and mapping from mesh coordinates to global ranks.

Sources: [torch/distributed/device_mesh.py:43-95]()

---

## Key Classes and Layout Algebra

### `DeviceMesh`
`DeviceMesh` is a subclass of `CustomClassBase` representing the device topology for distributed training [torch/distributed/device_mesh.py:11-12](). It internally holds a device type string, a `_MeshLayout` instance, and a rank mapping [torch/distributed/device_mesh.py:44-54]().

- **Location:** [torch/distributed/device_mesh.py:19-20]()
- **Key Methods:**
  - `get_group(mesh_dim)`: Returns the `ProcessGroup` for the specified mesh dimension.
  - `_get_pg_from_name(mesh, name)`: Resolves process groups during tracing and compilation [torch/distributed/device_mesh.py:77-95]().

Sources: [torch/distributed/device_mesh.py:11-95]()

### `_MeshLayout` and `_FlatLayout`
`_MeshLayout` and `_FlatLayout` encode `(shape, stride)` layout metadata to represent multidimensional mesh coordinates using layout algebra inspired by NVIDIA CuTe [torch/distributed/_mesh_layout.py:28-83]().

- **Location:** [torch/distributed/_mesh_layout.py:28-155]()
- **Key Methods:**
  - `_FlatLayout.composition(layout)`: Applies one layout as a selector on another [torch/distributed/_mesh_layout.py:102-130]().
  - `_FlatLayout.complement(world_size)`: Computes a complementary layout to fill all ranks in the world [torch/distributed/_mesh_layout.py:132-155]().
  - `_FlatLayout.numel()`: Returns the total number of elements in the layout [torch/distributed/_mesh_layout.py:99-100]().

Sources: [torch/distributed/_mesh_layout.py:28-155]()

### `_MeshEnv`
`_MeshEnv` is a `threading.local` singleton storing a stack of active `DeviceMesh` instances in `mesh_stack` [torch/distributed/device_mesh.py:131-134]().

- **Location:** [torch/distributed/device_mesh.py:131-168]()
- **Key Methods:**
  - `get_current_mesh()`: Returns the currently active `DeviceMesh` from the thread-local stack [torch/distributed/device_mesh.py:135-138]().
  - `num_devices_per_host(device_type)`: Infers the hardware device count per host [torch/distributed/device_mesh.py:155-158]().

Sources: [torch/distributed/device_mesh.py:131-168]()

---

## Process Groups per Dimension and `torch.compile` Integration

`DeviceMesh` manages one `ProcessGroup` per mesh dimension, enabling collectives over selected device subsets. When compiling models with `torch.compile`, process groups must be properly tracked or lifted as graph inputs to avoid embedding unserializable C++ objects into FX graphs.

The helper `_maybe_traced_group` resolves process groups via in-graph operations when tracing under compilation modes like `compile_on_one_rank` [torch/distributed/device_mesh.py:97-129]().

Sources: [torch/distributed/device_mesh.py:77-129]()

---

## Local Tensor Simulation Modes

Local tensor simulation modes allow simulating distributed tensors and collective operations within a single process (e.g., using `FakeProcessGroup`) for testing and compiler integration without requiring multi-node hardware setups [torch/distributed/device_mesh.py:1-40](), [test/distributed/test_device_mesh.py:1-40]().

Sources: [torch/distributed/device_mesh.py:1-40](), [test/distributed/test_device_mesh.py:1-40]()

---

## Summary Diagrams: Natural Language Space to Code Entity Space

### Diagram 1: Topology and Layout Code Entities
```mermaid
graph TD
  M1[""DeviceMeshTopology""] --> DM[""DeviceMesh<br/>torch.distributed.device_mesh.DeviceMesh""]
  M2[""MeshLayoutAlgebra""] --> ML[""_FlatLayout<br/>torch.distributed._mesh_layout._FlatLayout""]
  M3[""MeshThreadEnvironment""] --> ME[""_MeshEnv<br/>torch.distributed.device_mesh._MeshEnv""]
  
  DM --> ML
  DM --> ME
```
Sources: [torch/distributed/device_mesh.py:43-168](), [torch/distributed/_mesh_layout.py:28-83]()

### Diagram 2: Compilation and Process Group Resolution Entities
```mermaid
graph TD
  C1[""ProcessGroupRegistry""] --> PGR[""DeviceMesh._pg_registry<br/>torch.distributed.device_mesh.DeviceMesh""]
  C2[""PGResolutionHelper""] --> GPF[""_get_pg_from_name<br/>torch.distributed.device_mesh._get_pg_from_name""]
  C3[""TracedGroupHelper""] --> MTG[""_maybe_traced_group<br/>torch.distributed.device_mesh._maybe_traced_group""]

  GPF --> PGR
  MTG --> GPF
```
Sources: [torch/distributed/device_mesh.py:77-129]()

---

