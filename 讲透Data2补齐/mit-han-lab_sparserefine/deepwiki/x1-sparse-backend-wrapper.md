<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/sparserefine · extra page Sparse Backend Wrapper · fetched 2026-11-22 -->

# Sparse Backend Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sparserefine/models/backbones/wrapper/__init__.py](sparserefine/models/backbones/wrapper/__init__.py)
- [sparserefine/models/backbones/wrapper/functional/__init__.py](sparserefine/models/backbones/wrapper/functional/__init__.py)
- [sparserefine/models/backbones/wrapper/functional/activation.py](sparserefine/models/backbones/wrapper/functional/activation.py)
- [sparserefine/models/backbones/wrapper/functional/cat.py](sparserefine/models/backbones/wrapper/functional/cat.py)
- [sparserefine/models/backbones/wrapper/functional/conv.py](sparserefine/models/backbones/wrapper/functional/conv.py)
- [sparserefine/models/backbones/wrapper/functional/minkowski.py](sparserefine/models/backbones/wrapper/functional/minkowski.py)
- [sparserefine/models/backbones/wrapper/functional/norm.py](sparserefine/models/backbones/wrapper/functional/norm.py)
- [sparserefine/models/backbones/wrapper/wrapper.py](sparserefine/models/backbones/wrapper/wrapper.py)

</details>



The `Sparse Backend Wrapper` provides an abstraction layer over different sparse convolutional neural network backends, specifically `torchsparse`, `MinkowskiEngine` (ME), and `spconv`. This wrapper allows the SparseRefine codebase to define sparse network architectures in a backend-agnostic manner, promoting flexibility and ease of switching between different sparse computation libraries. It encapsulates common operations like convolution, batch normalization, activation functions, and concatenation, delegating their implementation to the chosen backend.

## Wrapper Abstraction

The core of the wrapper is the `Wrapper` class [sparserefine/models/backbones/wrapper/wrapper.py:4-40](), which is initialized with a `backend` string (e.g., `'torchsparse'`, `'ME'`, `'spconv'`). This `backend` string determines which underlying sparse library's functions will be called for subsequent operations.

### Key Functional Modules

The `Wrapper` class provides methods that mirror common neural network layers and operations. These methods internally call corresponding functional implementations from the `sparserefine.models.backbones.wrapper.functional` module, passing the selected `backend` as an argument.

#### Convolution (`conv3d`)
The `conv3d` method [sparserefine/models/backbones/wrapper/wrapper.py:8-20]() creates a 3D sparse convolution layer. It supports standard convolutional parameters like `in_channels`, `out_channels`, `kernel_size`, `stride`, `dilation`, `padding`, `bias`, and `transpose` for transposed convolutions.

- **`torchsparse`**: Uses `torchsparse.nn.Conv3d` [sparserefine/models/backbones/wrapper/functional/conv.py:13-17]().
- **`MinkowskiEngine`**: Uses `ME.MinkowskiConvolution` or `ME.MinkowskiConvolutionTranspose` [sparserefine/models/backbones/wrapper/functional/conv.py:21-26](). A custom `MyMinkowskiConvolution` [sparserefine/models/backbones/wrapper/functional/minkowski.py:54-102]() is used to handle specific downsampling logic for MinkowskiEngine.
- **`spconv`**: Uses `spconv.SparseConv3d`, `spconv.SubMConv3d`, or `spconv.SparseInverseConv3d` depending on `stride` and `transpose` [sparserefine/models/backbones/wrapper/functional/conv.py:33-41]().

#### Batch Normalization (`bn`)
The `bn` method [sparserefine/models/backbones/wrapper/wrapper.py:22-27]() creates a sparse batch normalization layer.

- **`torchsparse`**: Uses `torchsparse.nn.BatchNorm` [sparserefine/models/backbones/wrapper/functional/norm.py:10-11]().
- **`MinkowskiEngine`**: Uses `ME.MinkowskiBatchNorm` [sparserefine/models/backbones/wrapper/functional/norm.py:13-14]().
- **`spconv`**: Uses `nn.BatchNorm1d` [sparserefine/models/backbones/wrapper/functional/norm.py:15-16]().

#### Activation (`relu`)
The `relu` method [sparserefine/models/backbones/wrapper/wrapper.py:29-31]() creates a ReLU activation function.

- **`torchsparse`**: Uses `torchsparse.nn.ReLU` [sparserefine/models/backbones/wrapper/functional/activation.py:6-7]().
- **`MinkowskiEngine`**: Uses `ME.MinkowskiReLU` [sparserefine/models/backbones/wrapper/functional/activation.py:9-10]().
- **`spconv`**: Uses `nn.ReLU` [sparserefine/models/backbones/wrapper/functional/activation.py:11-12]().

#### Concatenation (`cat`)
The `cat` method [sparserefine/models/backbones/wrapper/wrapper.py:33-34]() performs concatenation of sparse tensors.

- **`torchsparse`**: Uses `torchsparse.cat` [sparserefine/models/backbones/wrapper/functional/cat.py:6-7]().
- **`MinkowskiEngine`**: Uses `ME.cat` [sparserefine/models/backbones/wrapper/functional/cat.py:9-12]().
- **`spconv`**: Implements a custom `spconv_cat` function that concatenates features and reuses coordinate information [sparserefine/models/backbones/wrapper/functional/cat.py:14-24]().

#### Sequential (`sequential`)
The `sequential` method [sparserefine/models/backbones/wrapper/wrapper.py:36-40]() creates a sequential container for modules.

- **`torchsparse` / `MinkowskiEngine`**: Uses `nn.Sequential` [sparserefine/models/backbones/wrapper/wrapper.py:37-38]().
- **`spconv`**: Uses `spconv.SparseSequential` [sparserefine/models/backbones/wrapper/wrapper.py:39-40]().

### Implementation Details

The functional implementations for each operation are located in `sparserefine/models/backbones/wrapper/functional/` [sparserefine/models/backbones/wrapper/__init__.py:1](). Each function (e.g., `conv3d` [sparserefine/models/backbones/wrapper/functional/conv.py:1-43](), `batchnorm` [sparserefine/models/backbones/wrapper/functional/norm.py:4-18](), `relu` [sparserefine/models/backbones/wrapper/functional/activation.py:4-13](), `cat` [sparserefine/models/backbones/wrapper/functional/cat.py:4-26]()) takes a `backend` argument and dispatches to the appropriate library's function or class based on its value.

A notable customization is `MyMinkowskiConvolution` [sparserefine/models/backbones/wrapper/functional/minkowski.py:54-102](), which extends `ME.MinkowskiConvolution` to handle specific downsampling behavior when `stride` is not equal to `kernel_size` or `(1,1,1)`. This involves a custom `spdownsample` function [sparserefine/models/backbones/wrapper/functional/minkowski.py:10-50]() to manage coordinate transformations for MinkowskiEngine.

### Data Flow

When a sparse backbone module (e.g., a U-Net block) needs to perform a convolution, it instantiates the `Wrapper` with the desired backend. Then, it calls the wrapper's methods, such as `wrapper.conv3d(...)`. The wrapper, in turn, calls the corresponding functional module, which dynamically imports and uses the correct backend-specific operation.

```mermaid
graph TD
    subgraph "SparseRefine Codebase"
        A[Sparse Backbone Module] --> B{Wrapper Instance};
        B -- "backend='torchsparse'" --> C1[Wrapper(backend='torchsparse')];
        B -- "backend='ME'" --> C2[Wrapper(backend='ME')];
        B -- "backend='spconv'" --> C3[Wrapper(backend='spconv')];
    end

    subgraph "Wrapper Methods"
        C1 -- "conv3d(...)" --> D1[functional.conv.conv3d(..., backend='torchsparse')];
        C1 -- "bn(...)" --> E1[functional.norm.batchnorm(..., backend='torchsparse')];
        C1 -- "relu(...)" --> F1[functional.activation.relu(..., backend='torchsparse')];
        C1 -- "cat(...)" --> G1[functional.cat.cat(..., backend='torchsparse')];

        C2 -- "conv3d(...)" --> D2[functional.conv.conv3d(..., backend='ME')];
        C2 -- "bn(...)" --> E2[functional.norm.batchnorm(..., backend='ME')];
        C2 -- "relu(...)" --> F2[functional.activation.relu(..., backend='ME')];
        C2 -- "cat(...)" --> G2[functional.cat.cat(..., backend='ME')];

        C3 -- "conv3d(...)" --> D3[functional.conv.conv3d(..., backend='spconv')];
        C3 -- "bn(...)" --> E3[functional.norm.batchnorm(..., backend='spconv')];
        C3 -- "relu(...)" --> F3[functional.activation.relu(..., backend='spconv')];
        C3 -- "cat(...)" --> G3[functional.cat.cat(..., backend='spconv')];
    end

    subgraph "Sparse Backends"
        D1 --> H1["torchsparse.nn.Conv3d"];
        E1 --> I1["torchsparse.nn.BatchNorm"];
        F1 --> J1["torchsparse.nn.ReLU"];
        G1 --> K1["torchsparse.cat"];

        D2 --> H2["ME.MinkowskiConvolution / MyMinkowskiConvolution"];
        E2 --> I2["ME.MinkowskiBatchNorm"];
        F2 --> J2["ME.MinkowskiReLU"];
        G2 --> K2["ME.cat"];

        D3 --> H3["spconv.SparseConv3d / SubMConv3d / SparseInverseConv3d"];
        E3 --> I3["nn.BatchNorm1d"];
        F3 --> J3["nn.ReLU"];
        G3 --> K3["spconv_cat (custom)"];
    end
```
**Title**: Sparse Backend Wrapper Data Flow
Sources:
- [sparserefine/models/backbones/wrapper/wrapper.py:4-40]()
- [sparserefine/models/backbones/wrapper/functional/conv.py:1-43]()
- [sparserefine/models/backbones/wrapper/functional/norm.py:4-18]()
- [sparserefine/models/backbones/wrapper/functional/activation.py:4-13]()
- [sparserefine/models/backbones/wrapper/functional/cat.py:4-26]()
- [sparserefine/models/backbones/wrapper/functional/minkowski.py:54-102]()

This abstraction ensures that the high-level network definition remains clean and independent of the specific sparse library chosen, making the codebase more maintainable and adaptable to future changes or new sparse backends.

```mermaid
classDiagram
    direction LR
    class Wrapper {
        +backend: str
        +__init__(backend: str)
        +conv3d(...)
        +bn(...)
        +relu(...)
        +cat(...)
        +sequential(...)
    }

    class functional_conv {
        +conv3d(..., backend: str)
    }
    class functional_norm {
        +batchnorm(..., backend: str)
    }
    class functional_activation {
        +relu(..., backend: str)
    }
    class functional_cat {
        +cat(..., backend: str)
    }
    class functional_minkowski {
        +MyMinkowskiConvolution
        +spdownsample
    }

    Wrapper ..> functional_conv : uses
    Wrapper ..> functional_norm : uses
    Wrapper ..> functional_activation : uses
    Wrapper ..> functional_cat : uses
    functional_conv ..> functional_minkowski : uses (for ME backend)

    subgraph "torchsparse backend"
        class torchsparse_nn_Conv3d
        class torchsparse_nn_BatchNorm
        class torchsparse_nn_ReLU
        class torchsparse_cat
    end

    subgraph "MinkowskiEngine backend"
        class ME_MinkowskiConvolution
        class ME_MinkowskiBatchNorm
        class ME_MinkowskiReLU
        class ME_cat
    end

    subgraph "spconv backend"
        class spconv_SparseConv3d
        class spconv_SubMConv3d
        class spconv_SparseInverseConv3d
        class nn_BatchNorm1d
        class nn_ReLU
        class spconv_cat_custom
    end

    functional_conv --> torchsparse_nn_Conv3d
    functional_conv --> ME_MinkowskiConvolution
    functional_conv --> spconv_SparseConv3d
    functional_conv --> spconv_SubMConv3d
    functional_conv --> spconv_SparseInverseConv3d

    functional_norm --> torchsparse_nn_BatchNorm
    functional_norm --> ME_MinkowskiBatchNorm
    functional_norm --> nn_BatchNorm1d

    functional_activation --> torchsparse_nn_ReLU
    functional_activation --> ME_MinkowskiReLU
    functional_activation --> nn_ReLU

    functional_cat --> torchsparse_cat
    functional_cat --> ME_cat
    functional_cat --> spconv_cat_custom
```
**Title**: Wrapper Class Diagram
Sources:
- [sparserefine/models/backbones/wrapper/wrapper.py:4-40]()
- [sparserefine/models/backbones/wrapper/functional/conv.py:1-43]()
- [sparserefine/models/backbones/wrapper/functional/norm.py:4-18]()
- [sparserefine/models/backbones/wrapper/functional/activation.py:4-13]()
- [sparserefine/models/backbones/wrapper/functional/cat.py:4-26]()
- [sparserefine/models/backbones/wrapper/functional/minkowski.py:54-102]()

---

