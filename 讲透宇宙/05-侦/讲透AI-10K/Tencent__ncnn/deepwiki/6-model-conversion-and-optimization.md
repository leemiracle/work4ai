<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 6 Model Conversion and Optimization · fetched 2026-11-19 -->

# Model Conversion and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-guide/operators.md](docs/developer-guide/operators.md)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tools/caffe/caffe.proto](tools/caffe/caffe.proto)
- [tools/caffe/caffe2ncnn.cpp](tools/caffe/caffe2ncnn.cpp)
- [tools/modelwriter.h](tools/modelwriter.h)
- [tools/mxnet/mxnet2ncnn.cpp](tools/mxnet/mxnet2ncnn.cpp)
- [tools/ncnnoptimize.cpp](tools/ncnnoptimize.cpp)
- [tools/onnx/onnx2ncnn.cpp](tools/onnx/onnx2ncnn.cpp)
- [tools/pnnx/README.md](tools/pnnx/README.md)
- [tools/pnnx/src/CMakeLists.txt](tools/pnnx/src/CMakeLists.txt)
- [tools/pnnx/src/ir.cpp](tools/pnnx/src/ir.cpp)
- [tools/pnnx/src/pass_level3.cpp](tools/pnnx/src/pass_level3.cpp)
- [tools/pnnx/src/pass_level3.h](tools/pnnx/src/pass_level3.h)
- [tools/pnnx/src/pass_level3/fuse_expression.cpp](tools/pnnx/src/pass_level3/fuse_expression.cpp)
- [tools/pnnx/src/pass_level3/fuse_expression.h](tools/pnnx/src/pass_level3/fuse_expression.h)
- [tools/pnnx/src/pass_level5.cpp](tools/pnnx/src/pass_level5.cpp)
- [tools/pnnx/src/pass_level5/eliminate_reshape_shape_expression.cpp](tools/pnnx/src/pass_level5/eliminate_reshape_shape_expression.cpp)
- [tools/pnnx/src/pass_level5/eval_expression.cpp](tools/pnnx/src/pass_level5/eval_expression.cpp)
- [tools/pnnx/src/pass_level5/fold_constants.cpp](tools/pnnx/src/pass_level5/fold_constants.cpp)
- [tools/pnnx/src/pass_ncnn.cpp](tools/pnnx/src/pass_ncnn.cpp)
- [tools/pnnx/src/pass_ncnn/expand_expression.cpp](tools/pnnx/src/pass_ncnn/expand_expression.cpp)
- [tools/pnnx/tests/CMakeLists.txt](tools/pnnx/tests/CMakeLists.txt)
- [tools/pnnx/tests/ncnn/CMakeLists.txt](tools/pnnx/tests/ncnn/CMakeLists.txt)
- [tools/pnnx/tests/test_Tensor_index_put.py](tools/pnnx/tests/test_Tensor_index_put.py)
- [tools/quantize/ncnn2int8.cpp](tools/quantize/ncnn2int8.cpp)

</details>



This page describes the toolchain for converting trained models from external frameworks into ncnn's native format and for subsequently optimizing those models before deployment. It covers the available converter tools, the ncnn model file format, optimization passes in `ncnnoptimize`, INT8 quantization via `ncnn2int8`, and binary embedding via `ncnn2mem`.

For runtime details on how the resulting `.param` and `.bin` files are loaded and executed, see [Core Runtime Architecture](#2) and [Network Loading and Inference Pipeline](#2.1). For the internal PNNX IR and its detailed pass pipeline, see [PNNX PyTorch Converter Architecture](#6.2) and [PNNX Intermediate Representation](#6.3). For the post-training quantization tools in depth, see [Post-Training Quantization Tools](#8.2).

---

## Overview

ncnn models consist of two files:

| File | Content |
|------|---------|
| `.param` | Text file describing the layer graph — layer types, names, input/output blob names, and per-layer parameters |
| `.bin` | Binary file containing all weight data in row-major order |

Every `.param` file begins with the magic number `7767517` [tools/caffe/caffe2ncnn.cpp:100](). The header is followed by a line containing the total layer count and blob count [tools/caffe/caffe2ncnn.cpp:167](). Each subsequent line describes one layer:

```
7767517
<layer_count> <blob_count>
<LayerType> <LayerName> <bottom_count> <top_count> <bottoms...> <tops...> [param_id=value ...]
```

This format is written by all converters and consumed by `ncnn::Net::load_param` at runtime. The parameters are stored in a `ParamDict` [src/paramdict.h:17-62](), which supports up to 32 parameters per layer [src/paramdict.h:10-10]().

Sources: [tools/caffe/caffe2ncnn.cpp:99-167](), [tools/mxnet/mxnet2ncnn.cpp:959-984](), [tools/onnx/onnx2ncnn.cpp:1-42](), [tools/modelwriter.h:208-244](), [src/paramdict.h:10-62]()

---

## Conversion Tool Landscape

**Conversion pipeline diagram**

```mermaid
flowchart TD
    PT["PyTorch / TorchScript (.pt)"]
    ONNX["ONNX (.onnx)"]
    CF["Caffe (.prototxt + .caffemodel)"]
    MX["MXNet (.json + .params)"]

    PNNX["pnnx\n(tools/pnnx/src/main.cpp)"]
    O2N["onnx2ncnn\n(tools/onnx/onnx2ncnn.cpp)"]
    C2N["caffe2ncnn\n(tools/caffe/caffe2ncnn.cpp)"]
    M2N["mxnet2ncnn\n(tools/mxnet/mxnet2ncnn.cpp)"]

    PARAM[".param (graph)"]
    BIN[".bin (weights)"]

    OPT["ncnnoptimize\n(tools/ncnnoptimize.cpp)"]
    INT8["ncnn2int8\n(tools/quantize/ncnn2int8.cpp)"]
    MEM["ncnn2mem\n(tools/ncnn2mem.cpp)"]

    RUNTIME["ncnn::Net\n(runtime)"]

    PT --> PNNX
    ONNX --> PNNX
    ONNX --> O2N
    CF --> C2N
    MX --> M2N

    PNNX --> PARAM
    PNNX --> BIN
    O2N --> PARAM
    O2N --> BIN
    C2N --> PARAM
    C2N --> BIN
    M2N --> PARAM
    M2N --> BIN

    PARAM --> OPT --> PARAM2[".param (optimized)"]
    BIN --> OPT --> BIN2[".bin (optimized)"]
    PARAM2 --> INT8 --> PARAM3[".param (INT8)"]
    BIN2 --> INT8 --> BIN3[".bin (INT8)"]
    PARAM2 --> MEM --> PARAMBINC[".param.bin + id.h (C array)"]

    PARAM3 --> RUNTIME
    BIN3 --> RUNTIME
    PARAM2 --> RUNTIME
```

Sources: [tools/onnx/onnx2ncnn.cpp:1-43](), [tools/caffe/caffe2ncnn.cpp:65-100](), [tools/mxnet/mxnet2ncnn.cpp:959-984](), [tools/ncnnoptimize.cpp:36-78](), [tools/quantize/ncnn2int8.cpp:108-131](), [tools/ncnn2mem.cpp:1-100]()

---

## PNNX (Recommended Converter)

PNNX (PyTorch Neural Network Exchange) is the modern, recommended tool for converting PyTorch models. It accepts a TorchScript `.pt` file or an ONNX file and emits both PNNX-format intermediate files and ncnn-format output files.

### PNNX Multi-Pass Optimization Pipeline

PNNX applies transformations in six distinct levels (0-5). Each level performs specific graph rewriting tasks before proceeding to the next.

**PNNX multi-level pass architecture**

```mermaid
flowchart TD
    INPUT["TorchScript/ONNX\nload_torchscript()\nload_onnx()"]
    L0["Level 0: Preparation\n(pass_level0/*.cpp)\n- shape_inference\n- flatten_input\n- convert_half_to_float\n- inline_block\n- reset_device"]
    L1["Level 1: Module Fusion\n(pass_level1/*.cpp)\n- nn_Conv2d, nn_BatchNorm2d\n- nn_Linear, nn_ReLU, etc."]
    L2["Level 2: Functionize\n(pass_level2/*.cpp)\n- F_conv2d, F_relu\n- torch_cat, torch_add\n- Tensor_reshape, Tensor_view"]
    L3["Level 3: Expression Fusion\n(pass_level3/*.cpp)\n- fuse_expression\n- eliminate_noop_math"]
    L4["Level 4: Canonicalize\n(pass_level4/*.cpp)\n- dead_code_elimination\n- attribute_pooling"]
    L5["Level 5: Final Optimization\n(pass_level5/*.cpp)\n- fold_constants\n- fuse_conv2d_batchnorm2d"]
    NCNN["NCNN Backend Pass\n(pass_ncnn.cpp)\n- solve_batch_index\n- convert_torch_cat\n- insert_split"]
    SAVE["save_ncnn()\nWrite .param/.bin"]
    OUTPUT["model.ncnn.param\nmodel.ncnn.bin"]

    INPUT --> L0 --> L1 --> L2 --> L3 --> L4 --> L5 --> NCNN --> SAVE --> OUTPUT
```

**Level 0 passes** (`pass_level0/`):
- `shape_inference.cpp` — Propagate tensor shapes through the graph [tools/pnnx/src/CMakeLists.txt:10]().
- `flatten_input.cpp` — Convert input tuple to individual tensors [tools/pnnx/src/CMakeLists.txt:9]().
- `convert_half_to_float.cpp` — Convert FP16 constants to FP32 [tools/pnnx/src/CMakeLists.txt:6]().

**Level 1 passes** (`pass_level1/`):
Module-level operator recognition. Patterns match PyTorch `nn.Module` calls. Examples:
- `nn_Conv2d.cpp` [tools/pnnx/src/CMakeLists.txt:35]().
- `nn_BatchNorm2d.cpp` [tools/pnnx/src/CMakeLists.txt:27]().
- `nn_Linear.cpp` [tools/pnnx/src/CMakeLists.txt:59]().

**Level 2 passes** (`pass_level2/`):
Functional API and tensor method recognition. Examples:
- `F_conv2d.cpp` [tools/pnnx/src/CMakeLists.txt:132]().
- `torch_cat.cpp` [tools/pnnx/src/CMakeLists.txt:214]().
- `Tensor_reshape.cpp` [tools/pnnx/src/CMakeLists.txt:203]().

**Level 5 passes** (`pass_level5/`):
Final optimization and layer fusion, such as `fold_constants.cpp` [tools/pnnx/src/pass_level5/fold_constants.cpp:1-50]() and expression evaluation [tools/pnnx/src/pass_level5/eval_expression.cpp:1-50]().

**NCNN backend passes**:
Handled in `pass_ncnn.cpp` [tools/pnnx/src/pass_ncnn.cpp:1-50]() to convert PNNX IR to ncnn-compatible format, including resolving batch indices and inserting split layers.

For details, see [PNNX PyTorch Converter Architecture](#6.2) and [PNNX Intermediate Representation](#6.3).

Sources: [tools/pnnx/src/CMakeLists.txt:4-245](), [tools/pnnx/src/pass_level5/fold_constants.cpp:1-50](), [tools/pnnx/src/pass_ncnn.cpp:1-50]()

---

## Legacy Converters

### onnx2ncnn

Located at `tools/onnx/onnx2ncnn.cpp`. Parses an ONNX binary protobuf via `read_proto_from_binary` [tools/onnx/onnx2ncnn.cpp:19-42](). It extracts operator parameters using helper functions:
- `get_node_attr_i` for integer attributes [tools/onnx/onnx2ncnn.cpp:101-113]().
- `get_node_attr_f` for float attributes [tools/onnx/onnx2ncnn.cpp:115-127]().
- `get_node_attr_from_input_ai` for array attributes from inputs [tools/onnx/onnx2ncnn.cpp:226-251]().

Sources: [tools/onnx/onnx2ncnn.cpp:1-251]()

### caffe2ncnn

Located at `tools/caffe/caffe2ncnn.cpp`. Reads Caffe `.prototxt` and `.caffemodel`. Maps Caffe layer types to ncnn:
- `Convolution` (with group != 1) → `ConvolutionDepthWise` [tools/caffe/caffe2ncnn.cpp:184-188]().
- `MemoryData` → `Input` [tools/caffe/caffe2ncnn.cpp:202-205]().
- `ReLU6` → `Clip` [tools/caffe/caffe2ncnn.cpp:215-218]().

Sources: [tools/caffe/caffe2ncnn.cpp:65-227]()

### mxnet2ncnn

Located at `tools/mxnet/mxnet2ncnn.cpp`. Uses `MXNetNode` [tools/mxnet/mxnet2ncnn.cpp:14-79]() and `MXNetParam` [tools/mxnet/mxnet2ncnn.cpp:81-87]() classes to parse the MXNet model structure. It converts attributes via `attr_i`, `attr_f`, and `attr_ai` [tools/mxnet/mxnet2ncnn.cpp:107-200]().

Sources: [tools/mxnet/mxnet2ncnn.cpp:1-200]()

For more details on legacy tools, see [ONNX, MXNet, Caffe, Darknet, and MLIR Converters](#6.4).

---

## ncnnoptimize

`ncnnoptimize` (implemented in `tools/ncnnoptimize.cpp`) applies structural fusion and elimination passes. The `NetOptimize` class inherits from `ModelWriter` [tools/ncnnoptimize.cpp:36-78]().

**Fusion passes**:
- `fuse_batchnorm_scale` — `BatchNorm – Scale` → `BatchNorm` [tools/ncnnoptimize.cpp:85-144]().
- `fuse_convolution_batchnorm` — `Convolution – BatchNorm` → `Convolution` [tools/ncnnoptimize.cpp:146-227]().
- `fuse_convolution_activation` — Appends activation into convolution [tools/ncnnoptimize.cpp:56]().
- `fuse_binaryop_eltwise` — Merges binary operations with elementwise layers [tools/ncnnoptimize.cpp:62]().

**Elimination passes**:
- `eliminate_dropout` — Removes `Dropout` layers [tools/ncnnoptimize.cpp:64]().
- `eliminate_noop` — Removes `Noop` layers [tools/ncnnoptimize.cpp:66]().
- `eliminate_flatten_after_global_pooling` — Optimizes output shapes [tools/ncnnoptimize.cpp:69]().

Sources: [tools/ncnnoptimize.cpp:36-227]()

---

## INT8 Post-Training Quantization

### ncnn2table and ncnn2int8

The quantization workflow involves generating a calibration table and then applying it to the model.

**Quantization logic association**

```mermaid
classDiagram
    class QuantNet {
        +vector input_blobs
        +vector conv_layers
        +quantize_KL()
        +quantize_ACIQ()
        +save_table(tablepath)
    }
    class NetQuantize {
        +map blob_int8scale_table
        +map weight_int8scale_table
        +quantize_convolution()
        +fuse_requantize()
    }
    class ModelWriter {
        +save(parampath, binpath)
        +fwrite_weight_data()
    }
    QuantNet --|> Net
    NetQuantize --|> ModelWriter
    ModelWriter --|> Net
```

- **`ncnn2table`**: Computes quantization scales using methods like KL divergence (`quantize_KL`) or ACIQ (`quantize_ACIQ`) and saves them to a `.table` file [tools/quantize/ncnn2table.cpp:85-87]().
- **`ncnn2int8`**: Loads the scale table via `read_int8scale_table` [tools/quantize/ncnn2int8.cpp:37-106]() and converts weights to INT8 using `quantize_convolution` [tools/quantize/ncnn2int8.cpp:138-194](). It also handles specialized layers like `quantize_multiheadattention` [tools/quantize/ncnn2int8.cpp:127]() and `quantize_sdpa` [tools/quantize/ncnn2int8.cpp:128]().

For details, see [Model Optimization Tools](#6.5) and [Post-Training Quantization Tools](#8.2).

Sources: [tools/quantize/ncnn2table.cpp:64-184](), [tools/quantize/ncnn2int8.cpp:37-220](), [tools/modelwriter.h:208-244]()

---

## Recommended Workflow

1. **PyTorch model** → `pnnx` → `ncnnoptimize`
2. **ONNX model** → `pnnx` (ONNX input) or `onnx2ncnn` → `ncnnoptimize`
3. **Caffe model** → `caffe2ncnn` → `ncnnoptimize`
4. **MXNet model** → `mxnet2ncnn` → `ncnnoptimize`

For details, see [Model Conversion Overview](#6.1). For quantization, see [Model Optimization Tools](#6.5).

Sources: [tools/ncnnoptimize.cpp:36-78](), [tools/quantize/ncnn2int8.cpp:108-131]()

---

