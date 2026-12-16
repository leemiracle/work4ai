<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/sparserefine · extra page TorchSparseUNet and Table Modules · fetched 2026-11-22 -->

# TorchSparseUNet and Table Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/models/backbones/ts_tables.py](sparserefine/models/backbones/ts_tables.py)
- [sparserefine/models/backbones/ts_unet.py](sparserefine/models/backbones/ts_unet.py)

</details>



This page details the construction of the U-Net backbone using `torchsparse` primitives, focusing on the `TorchSparseUNet` class and helper modules like `SparseSequential`, `ConcatTable`, `AddTable`, and `Identity`. It explains how residual blocks are formed and how the U-Net architecture is recursively built using these components.

## SparseSequential

The `SparseSequential` class [sparserefine/models/backbones/ts_unet.py:13-36]() extends `torch.nn.Sequential` to work with sparse tensors. It allows for sequential composition of sparse modules. A key feature is its integration with a `wrapper.Wrapper` [sparserefine/models/backbones/ts_unet.py:28]() instance, which provides an abstraction layer for sparse operations (e.g., convolutions, batch normalization, ReLU). This wrapper allows the `SparseSequential` to be backend-agnostic (though currently hardcoded to `torchsparse`).

Sources:
* [sparserefine/models/backbones/ts_unet.py:13-36]()

## Table Modules: ConcatTable, AddTable, Identity

The `ts_tables.py` module [sparserefine/models/backbones/ts_tables.py:1-52]() provides helper modules that mimic the behavior of Lua Torch's `nn.ConcatTable`, `nn.AddTable`, and `nn.Identity`. These are crucial for constructing complex network architectures like residual connections and U-Net skip connections.

### ConcatTable

The `ConcatTable` module [sparserefine/models/backbones/ts_tables.py:6-13]() takes a single input and passes it through all its sub-modules, returning a list of outputs. This is used to create parallel branches in the network, such as the identity mapping and the residual path in a residual block.

### AddTable

The `AddTable` module [sparserefine/models/backbones/ts_tables.py:16-28]() takes a list of `torchsparse.SparseTensor` as input and sums their feature tensors (`F`). It asserts that all input sparse tensors have the same feature dimension and coordinate count. The resulting `SparseTensor` inherits the coordinates, stride, and spatial range from the first input tensor. This is used to implement residual connections where the output of a block is added to its input.

### JoinTable

The `JoinTable` module [sparserefine/models/backbones/ts_tables.py:33-47]() takes a list of `torchsparse.SparseTensor` as input and concatenates their feature tensors (`F`) along the feature dimension. Similar to `AddTable`, it asserts consistent coordinate counts and feature dimensions. This is used for skip connections in the U-Net, where features from an encoder path are concatenated with features from a decoder path.

### Identity

The `Identity` module [sparserefine/models/backbones/ts_tables.py:50-52]() simply returns its input. It's often used within `ConcatTable` to provide a direct pass-through path, especially for residual connections where the input is added to the transformed features.

Sources:
* [sparserefine/models/backbones/ts_tables.py:6-13]()
* [sparserefine/models/backbones/ts_tables.py:16-28]()
* [sparserefine/models/backbones/ts_tables.py:33-47]()
* [sparserefine/models/backbones/ts_tables.py:50-52]()

## Residual Block Construction

The `res_block` function [sparserefine/models/backbones/ts_unet.py:38-54]() constructs a sparse residual block. It uses `ConcatTable` and `AddTable` to implement the skip connection.

```mermaid
graph TD
    A["Input SparseTensor (a channels)"] --> B["ConcatTable"]
    B --> C["Identity (if a==b) OR Conv3d (1x1x1, a->b)"]
    B --> D["SparseSequential"]
    D --> E["BN(a)"]
    E --> F["ReLU"]
    F --> G["Conv3d (3x3x1, a->b)"]
    G --> H["BN(b)"]
    H --> I["ReLU"]
    I --> J["Conv3d (3x3x1, b->b)"]
    C --> K["AddTable"]
    J --> K
    K --> L["Output SparseTensor (b channels)"]
```
**Diagram: Sparse Residual Block**

The `res_block` function takes a `SparseSequential` instance `m` and input/output channel counts `a` and `b`.
1. It adds a `ConcatTable` to `m`.
2. The `ConcatTable` has two branches:
    * An `Identity` module if input channels `a` equal output channels `b`, otherwise a `1x1x1` convolution to match dimensions [sparserefine/models/backbones/ts_unet.py:41-42](). This forms the skip connection.
    * A `SparseSequential` containing two `3x3x1` convolutions, each followed by batch normalization and ReLU activation [sparserefine/models/backbones/ts_unet.py:43-50](). This forms the main residual path.
3. Finally, an `AddTable` is added to `m` [sparserefine/models/backbones/ts_unet.py:53](), which sums the outputs of the two branches from the `ConcatTable`.

Sources:
* [sparserefine/models/backbones/ts_unet.py:38-54]()

## U-Net Construction (`U` function)

The `U` function [sparserefine/models/backbones/ts_unet.py:56-83]() recursively builds the U-Net architecture. It takes `reps` (a list specifying the number of residual blocks at each U-Net level) and `nPlanes` (a list specifying the number of channels at each U-Net level).

```mermaid
graph TD
    subgraph "U-Net Level (reps[0] blocks)"
        A["Input SparseTensor (in_channels)"] --> B{{"res_block(in_channels, nPlanes[0])"}}
        B --> C{{"..."}}
        C --> D{{"res_block(nPlanes[0], nPlanes[0])"}}
        D --> E["Output of initial residual blocks"]
    end

    subgraph "Downsampling Path"
        E --> F["ConcatTable"]
        F --> G["Identity"]
        F --> H["SparseSequential (Downsample)"]
        H --> I["BN(nPlanes[0])"]
        I --> J["ReLU"]
        J --> K["Conv3d (3x3x1, stride=2, nPlanes[0]->nPlanes[1])"]
        K --> L["Recursive Call: U(reps[1:], nPlanes[1:])"]
        L --> M["BN(nPlanes[1])"]
        M --> N["ReLU"]
        N --> O["Conv3d (3x3x1, stride=2, transpose, nPlanes[1]->nPlanes[0])"]
    end

    subgraph "Upsampling Path"
        G --> P["JoinTable"]
        O --> P
        P --> Q["Output of JoinTable (nPlanes[0]*2)"]
        Q --> R{{"res_block(nPlanes[0]*2, nPlanes[0])"}}
        R --> S{{"..."}}
        S --> T{{"res_block(nPlanes[0], nPlanes[0])"}}
        T --> U["Final Output SparseTensor"]
    end
```
**Diagram: Recursive U-Net Construction (`U` function)**

1. **Initial Residual Blocks**: It first adds `reps[0]` residual blocks [sparserefine/models/backbones/ts_unet.py:58-61]() at the current level, transforming the input features.
2. **Recursive Downsampling and Upsampling**: If there are more levels (`len(nPlanes) > 1`), it constructs the downsampling and upsampling path:
    * A `ConcatTable` is used to create two branches [sparserefine/models/backbones/ts_unet.py:64-65]():
        * An `Identity` branch for the skip connection.
        * A `SparseSequential` branch for the downsampling, recursive call, and upsampling [sparserefine/models/backbones/ts_unet.py:66-75](). This branch includes:
            * Batch normalization and ReLU.
            * A `conv3d` with `stride=(2,2,1)` for downsampling [sparserefine/models/backbones/ts_unet.py:70]().
            * A recursive call to `U` for the next level of the U-Net [sparserefine/models/backbones/ts_unet.py:71]().
            * Batch normalization and ReLU.
            * A `conv3d` with `stride=(2,2,1)` and `transpose=True` for upsampling [sparserefine/models/backbones/ts_unet.py:74]().
    * A `JoinTable` concatenates the output of the skip connection (`Identity` branch) with the output of the upsampling path [sparserefine/models/backbones/ts_unet.py:79]().
3. **Final Residual Blocks**: After the recursive call and concatenation, `reps[0]` more residual blocks are added [sparserefine/models/backbones/ts_unet.py:80-81]() to process the combined features.

Sources:
* [sparserefine/models/backbones/ts_unet.py:56-83]()

## TorchSparseUNet Class

The `TorchSparseUNet` class [sparserefine/models/backbones/ts_unet.py:86-108]() is the main entry point for constructing the sparse U-Net.

```mermaid
graph TD
    A["Input SparseTensor (x)"] --> B["Initial Conv3d (in_channels -> nPlanes[0])"]
    B --> C["Recursive U-Net (U(reps, nPlanes))"]
    C --> D["BN(nPlanes[0])"]
    D --> E["ReLU"]
    E --> F["Output SparseTensor"]
```
**Diagram: TorchSparseUNet Forward Pass**

1. **Initialization**:
    * It initializes a `wrapper.Wrapper` instance [sparserefine/models/backbones/ts_unet.py:94]() for sparse operations.
    * It defines the network `self.net` as an `nn.Sequential` [sparserefine/models/backbones/ts_unet.py:95-105]().
    * The first layer is a `conv3d` that maps `in_channels` to `nPlanes[0]` [sparserefine/models/backbones/ts_unet.py:96-101]().
    * This is followed by the recursive `U` function call [sparserefine/models/backbones/ts_unet.py:102](), which builds the core U-Net structure.
    * The network concludes with a batch normalization and ReLU activation [sparserefine/models/backbones/ts_unet.py:103-104]().
2. **Forward Pass**: The `forward` method [sparserefine/models/backbones/ts_unet.py:107-108]() simply passes the input `torchsparse.SparseTensor` through the `self.net` sequential module.

Sources:
* [sparserefine/models/backbones/ts_unet.py:86-108]()

---

