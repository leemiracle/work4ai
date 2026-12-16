<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 8 Tools and Utilities · fetched 2026-11-19 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [benchmark/CMakeLists.txt](benchmark/CMakeLists.txt)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/RankCards/CMakeLists.txt](benchmark/RankCards/CMakeLists.txt)
- [benchmark/RankCards/README.md](benchmark/RankCards/README.md)
- [benchmark/RankCards/Rcards.h](benchmark/RankCards/Rcards.h)
- [benchmark/RankCards/main.cpp](benchmark/RankCards/main.cpp)
- [benchmark/benchncnn.cpp](benchmark/benchncnn.cpp)
- [benchmark/benchncnn_param_data.h.in](benchmark/benchncnn_param_data.h.in)
- [cmake/ncnnConfig.cmake.in](cmake/ncnnConfig.cmake.in)
- [cmake/ncnn_add_param.cmake](cmake/ncnn_add_param.cmake)
- [cmake/ncnn_generate_param_header.cmake](cmake/ncnn_generate_param_header.cmake)
- [docs/how-to-use-and-FAQ/quantized-int8-inference.md](docs/how-to-use-and-FAQ/quantized-int8-inference.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/arcface.cpp](examples/arcface.cpp)
- [examples/piper.cpp](examples/piper.cpp)
- [examples/whisper.cpp](examples/whisper.cpp)
- [src/benchmark.cpp](src/benchmark.cpp)
- [src/benchmark.h](src/benchmark.h)
- [toolchains/mips32r2-linux-gnu.toolchain.cmake](toolchains/mips32r2-linux-gnu.toolchain.cmake)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/caffe/CMakeLists.txt](tools/caffe/CMakeLists.txt)
- [tools/darknet/CMakeLists.txt](tools/darknet/CMakeLists.txt)
- [tools/mxnet/CMakeLists.txt](tools/mxnet/CMakeLists.txt)
- [tools/onnx/CMakeLists.txt](tools/onnx/CMakeLists.txt)
- [tools/onnx/onnx.proto](tools/onnx/onnx.proto)
- [tools/quantize/CMakeLists.txt](tools/quantize/CMakeLists.txt)
- [tools/quantize/README.md](tools/quantize/README.md)
- [tools/quantize/ncnn2table.cpp](tools/quantize/ncnn2table.cpp)
- [tools/quantize/npy.hpp](tools/quantize/npy.hpp)

</details>



This page provides an overview of the standalone executable tools and example applications shipped alongside the ncnn library. These tools cover benchmarking, post-training quantization, model optimization, and real-world application patterns. They are separate binaries that consume or produce ncnn model files (`.param` / `.bin`).

For detailed coverage of specific tool groups, see:
- [Benchmarking System](#8.1) — Explain `benchncnn` tool for performance measurement, including embedded model parameters, Vulkan/CPU comparison, and power mode testing.
- [Post-Training Quantization Tools](#8.2) — Detail `ncnn2int8` for INT8 quantization calibration, `ncnn2table` for scale generation, and the quantization pipeline.
- [Example Applications](#8.3) — Showcase example applications demonstrating common use cases, C API usage (`squeezenet_c_api`), and integration patterns.
- [Model Conversion and Optimization](#6) — Overview of converting models from PyTorch (PNNX), ONNX, Caffe, and MXNet to ncnn format.

Sources: [tools/CMakeLists.txt:1-46](), [benchmark/CMakeLists.txt:1-69](), [examples/CMakeLists.txt:1-93]()

---

## Tool Inventory

The following table summarizes all tools and example applications built from the ncnn repository, their source locations, and primary functions.

| Tool | Source Location | Purpose | CMake Target |
|---|---|---|---|
| **Benchmarking Tools** | | | |
| `benchncnn` | [benchmark/benchncnn.cpp:246-467]() | Measure inference latency across CPU and Vulkan GPU | `benchncnn` |
| `RankCards` | [benchmark/RankCards/main.cpp:1-50]() | Parse benchmark results and rank hardware by speed | `RankCards` |
| **Quantization Tools** | | | |
| `ncnn2table` | [tools/quantize/ncnn2table.cpp:1-184]() | Generate INT8 calibration table using KL/ACIQ/EQ methods | `ncnn2table` |
| `ncnn2int8` | [tools/quantize/ncnn2int8.cpp:1-136]() | Apply calibration table to produce INT8 quantized model | `ncnn2int8` |
| **Optimization Tools** | | | |
| `ncnnoptimize` | [tools/ncnnoptimize.cpp:31-35]() | Layer fusion, FP16 weight conversion, graph pruning | `ncnnoptimize` |
| `ncnn2mem` | [tools/ncnn2mem.cpp:25-29]() | Convert `.param` / `.bin` files into C byte arrays | `ncnn2mem` |
| `ncnnmerge` | [tools/ncnnmerge.cpp:37-37]() | Merge multiple ncnn models into one | `ncnnmerge` |
| **Model Converters** | | | |
| `caffe2ncnn` | [tools/caffe/caffe2ncnn.cpp:24-32]() | Convert Caffe models (requires Protobuf) | `caffe2ncnn` |
| `onnx2ncnn` | [tools/onnx/onnx2ncnn.cpp:24-32]() | Convert ONNX models (requires Protobuf) | `onnx2ncnn` |
| **Example Applications** | | | |
| `yolov5`, `yolo11`, etc. | [examples/CMakeLists.txt:51-64]() | Object detection examples (OpenCV/SimpleOCV) | Multiple targets |
| `whisper` | [examples/whisper.cpp:78-78]() | Speech recognition using Transformer models | `whisper` |
| `arcface` | [examples/arcface.cpp:44-44]() | Face recognition example | `arcface` |
| `piper` | [examples/piper.cpp:77-77]() | Text-to-speech (TTS) implementation | `piper` |

Sources: [tools/CMakeLists.txt:1-46](), [benchmark/CMakeLists.txt:1-69](), [tools/quantize/CMakeLists.txt:1-43](), [examples/CMakeLists.txt:1-93]()

---

## Tool Relationships in the Deployment Pipeline

The diagram below maps the relationship between command-line utilities and the underlying code entities that facilitate model transformation.

**Diagram: Tools in the ncnn deployment workflow**

```mermaid
flowchart TD
    A["Training Framework\n(PyTorch / ONNX / Caffe)"]
    A --> B["caffe2ncnn / onnx2ncnn /\npnnx"]
    B --> C[".param + .bin\n(float32 model)"]
    C --> D["ncnnoptimize\n(ncnnoptimize.cpp)"]
    D --> E[".param + .bin\n(optimized float32)"]
    E --> F["ncnn2table\n(QuantNet class)"]
    F --> G[".table\n(calibration data)"]
    G --> H["ncnn2int8\n(ncnn2int8.cpp)"]
    E --> H
    H --> I[".param + .bin\n(INT8 model)"]
    E --> J["ncnn2mem\n(ncnn2mem.cpp)"]
    I --> J
    J --> K["C array header\n(.id.h)"]
    E --> L["benchncnn\n(benchncnn.cpp)"]
    I --> L
    K --> L
    L --> M["Latency report\nmin / max / avg ms"]
```

Sources: [tools/CMakeLists.txt:25-45](), [tools/quantize/ncnn2table.cpp:64-99](), [tools/quantize/CMakeLists.txt:37-43](), [benchmark/README.md:1-30]()

---

## benchncnn

`benchncnn` is the primary tool for performance profiling. It uses a specialized `DataReaderFromEmpty` class [benchmark/benchncnn.cpp:24-36]() which bypasses the need for large binary weight files by filling buffers with zeros during `net.load_model(dr)` [benchmark/benchncnn.cpp:92-93](). This allows for rapid testing of network architectures using only the `.param` file.

**Command-line signature:**
```shell
./benchncnn [loop count] [num threads] [powersave] [gpu device] [cooling down] [(key=value)...]
  param=model.param
  shape=[227,227,3],..
```

**Internal Execution Flow:**

```mermaid
flowchart TD
    M["main()"]
    M --> OPT["ncnn::Option opt\n(.use_vulkan_compute\n.lightmode\n.num_threads)"]
    M --> BM["benchmark(comment, Mat, opt,\nmodel_param_data)"]
    BM --> NET["ncnn::Net net"]
    NET --> NL["net.load_param()\nor load_param_mem()"]
    NET --> DR["DataReaderFromEmpty::read()\n-- fills weights with 0 --"]
    BM --> WU["Warm-up loop\n(g_warmup_loop_count=8)"]
    WU --> EX["ncnn::Extractor ex\nex.input()\nex.extract()"]
    BM --> TL["Timed loop\n(g_loop_count=4)"]
    TL --> TIME["ncnn::get_current_time()"]
    TIME --> OUT["fprintf(stderr,\nmin / max / avg ms)"]
```

Sources: [benchmark/benchncnn.cpp:51-168](), [benchmark/benchncnn.cpp:246-467](), [benchmark/README.md:23-64](), [src/benchmark.cpp:44-65]()

---

## Post-Training Quantization Tools

The INT8 quantization suite consists of `ncnn2table` for calibration and `ncnn2int8` for model generation.

### ncnn2table
This tool extends the core `ncnn::Net` via the `QuantNet` class [tools/quantize/ncnn2table.cpp:64-99]() to collect activation statistics. It parses image or `.npy` datasets [tools/quantize/ncnn2table.cpp:204-249]() and supports multiple calibration algorithms:
* **KL Divergence**: Entropy-based calibration via `QuantNet::quantize_KL()` [tools/quantize/ncnn2table.cpp:85]().
* **ACIQ**: Analytical Clipping for Integer Quantization via `QuantNet::quantize_ACIQ()` [tools/quantize/ncnn2table.cpp:86]().
* **Equalization**: Signal-to-noise ratio optimization via `QuantNet::quantize_EQ()` [tools/quantize/ncnn2table.cpp:87]().

### ncnn2int8
Once a `.table` file is generated, `ncnn2int8` applies these scales to the model weights and parameters. It targets layers like `Convolution` [tools/quantize/ncnn2table.cpp:123](), `ConvolutionDepthWise` [tools/quantize/ncnn2table.cpp:123](), and `InnerProduct` [tools/quantize/ncnn2table.cpp:123](). The tool generates an INT8 version of the model which the ncnn library uses automatically during inference [docs/how-to-use-and-FAQ/quantized-int8-inference.md:104-112]().

Sources: [tools/quantize/ncnn2table.cpp:1-184](), [tools/quantize/CMakeLists.txt:37-43](), [docs/how-to-use-and-FAQ/quantized-int8-inference.md:1-102]()

---

## Example Applications

The `examples/` directory contains reference implementations of popular computer vision and audio models.

* **Vision Examples**: Implementations for YOLO (v2 through v11), RetinaFace, and MobileNet-SSD. These utilize either `OpenCV` or the lightweight `NCNN_SIMPLEOCV` for image processing [examples/CMakeLists.txt:3-9]().
* **Audio Examples**: `whisper.cpp` demonstrates a complex Transformer-based speech recognition pipeline [examples/CMakeLists.txt:78]().
* **C API Reference**: `squeezenet_c_api.cpp` serves as a template for integrating ncnn into projects using the pure C wrapper [examples/CMakeLists.txt:46]().

Sources: [examples/CMakeLists.txt:42-86](), [examples/whisper.cpp:78-78]()

---

