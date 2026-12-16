<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · page 6 Building and Deployment · fetched 2026-11-17 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/CMakeLists.txt](benchmark/CMakeLists.txt)
- [doc/docs_en/source_compile/compile_visual_studio.md](doc/docs_en/source_compile/compile_visual_studio.md)
- [doc/docs_en/user_guides/visual_tool.md](doc/docs_en/user_guides/visual_tool.md)
- [doc/docs_zh/source_compile/compile_timvx.md](doc/docs_zh/source_compile/compile_timvx.md)
- [source/device/cpu/op/depthtospace/depthtospace_ref.c](source/device/cpu/op/depthtospace/depthtospace_ref.c)
- [source/device/vulkan/CMakeLists.txt](source/device/vulkan/CMakeLists.txt)
- [source/device/vulkan/layer/innerproduct_vulkan.hpp](source/device/vulkan/layer/innerproduct_vulkan.hpp)
- [tools/align_tool/align_with_onnx.py](tools/align_tool/align_with_onnx.py)
- [tools/align_tool/mnist.onnx](tools/align_tool/mnist.onnx)
- [tools/align_tool/mnist.tmfile](tools/align_tool/mnist.tmfile)
- [tools/align_tool/readme.md](tools/align_tool/readme.md)
- [tools/align_tool/requirements.txt](tools/align_tool/requirements.txt)
- [tools/convert_tool/ncnn/ncnn2tengine.cpp](tools/convert_tool/ncnn/ncnn2tengine.cpp)

</details>



This document provides comprehensive instructions for building Tengine from source and deploying it across various platforms and hardware backends. It covers the build system configuration, platform-specific compilation procedures, and deployment methods for both desktop and embedded environments.

For information about model conversion from other frameworks, see [Model Conversion](#3), and for quantization tools to optimize model performance, see [Quantization](#4).

## 1. Build System Overview

Tengine uses CMake as its build system. The project structure and build process can be represented as follows:

```mermaid
flowchart TD
    A["CMakeLists.txt"] --> B["Configure Build Options"]
    B --> C["Generate Makefiles/Project Files"]
    C --> D["Compile Source Code"]
    D --> E["Install Libraries and Headers"]
    
    B --> B1["Module Options"]
    B --> B2["Backend Options"]
    B --> B3["Architecture Options"]
    B --> B4["Debug Options"]
    
    B1 --> B1a["TENGINE_BUILD_BENCHMARK"]
    B1 --> B1b["TENGINE_BUILD_EXAMPLES"]
    B1 --> B1c["TENGINE_BUILD_TESTS"]
    B1 --> B1d["TENGINE_BUILD_CPP_API"]
    
    B2 --> B2a["TENGINE_ENABLE_TIM_VX"]
    B2 --> B2b["TENGINE_ENABLE_CUDA"]
    B2 --> B2c["TENGINE_ENABLE_TENSORRT"]
    B2 --> B2d["TENGINE_ENABLE_VULKAN"]
    B2 --> B2e["...Other Backends"]
    
    B3 --> B3a["TENGINE_ARCH_X86_AVX"]
    B3 --> B3b["TENGINE_ARCH_ARM_82"]
    
    B4 --> B4a["TENGINE_DEBUG_DATA"]
    B4 --> B4b["TENGINE_DEBUG_TIME"]
```

Sources: [CMakeLists.txt:52-95]()

### 1.1 Main CMake Options

| Option Category | Description | Examples |
|-----------------|-------------|----------|
| Module Options | Controls which components to build | `TENGINE_BUILD_BENCHMARK`, `TENGINE_BUILD_EXAMPLES` |
| Backend Options | Enables hardware acceleration backends | `TENGINE_ENABLE_TIM_VX`, `TENGINE_ENABLE_CUDA` |
| Architecture Options | Optimizations for specific CPU architectures | `TENGINE_ARCH_X86_AVX`, `TENGINE_ARCH_ARM_82` |
| Debug Options | Controls debug information | `TENGINE_DEBUG_DATA`, `TENGINE_DEBUG_TIME` |

Sources: [CMakeLists.txt:52-95]()

## 2. Basic Build Instructions

### 2.1 Linux Build

```bash
git clone https://github.com/OAID/Tengine.git
cd Tengine
mkdir build && cd build
cmake ..
make -j$(nproc)
make install
```

The build process creates `libtengine-lite.so` which can be linked to your applications.

### 2.2 Windows Build (Visual Studio)

Prerequisites:
- CMake >= 3.13
- Visual Studio 2017 or 2019
- For CUDA or TensorRT backend, CMake >= 3.18

```bash
set PATH=X:/your/cmake/bin;%PATH%

cd /d X:/your/downloaded/Tengine
md build
cd build
cmake.exe -G "Visual Studio 15 2017 Win64" -DTENGINE_OPENMP=OFF -DTENGINE_BUILD_EXAMPLES=OFF ..
cmake.exe --build . --parallel %NUMBER_OF_PROCESSORS%
cmake.exe --build . --target install
```

Sources: [doc/docs_en/source_compile/compile_visual_studio.md:1-37]()

### 2.3 Android Build

```bash
export ANDROID_NDK=<your-ndk-root-dir>
cd Tengine
mkdir build && cd build
cmake -DCMAKE_TOOLCHAIN_FILE=$ANDROID_NDK/build/cmake/android.toolchain.cmake -DANDROID_ABI="armeabi-v7a" -DANDROID_ARM_NEON=ON -DANDROID_PLATFORM=android-25 ..
make -j$(nproc)
make install
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:373-381]()

## 3. Building with Hardware Backends

```mermaid
flowchart TD
    A["Tengine Core"] --> B["Device Abstraction Layer"]
    B --> C1["CPU Backend"]
    B --> C2["TIM-VX Backend"]
    B --> C3["TensorRT Backend"]
    B --> C4["Vulkan Backend"]
    B --> C5["Other Backends"]
    
    C1 --> D1a["x86"]
    C1 --> D1b["ARM"]
    
    C2 --> D2a["VeriSilicon NPU"]
    C2 --> D2b["Amlogic A311D/S905D3"]
    C2 --> D2c["Rockchip RV1109/RV1126"]
    C2 --> D2d["NXP i.MX 8M Plus"]
    
    C3 --> D3a["NVIDIA GPU"]
    
    C4 --> D4a["Cross-platform GPU"]
```

### 3.1 TIM-VX Backend (for VeriSilicon NPU)

TIM-VX is VeriSilicon's Tensor Interface Module for OpenVX. Tengine-Lite supports TIM-VX integration for utilizing NPU acceleration on platforms with VeriSilicon Vivante NPU hardware.

**Supported platforms:**
- Amlogic A311D / S905D3, C305X / C308X
- Rockchip RV1109 / RV1126
- NXP i.MX 8M Plus
- JLQ JA308 / JA310 / JA312

**Build steps:**

1. Download TIM-VX repository:
```bash
git clone https://github.com/VeriSilicon/TIM-VX.git
cd TIM-VX
git checkout 68b5acb
```

2. Download Tengine-Lite:
```bash
git clone https://github.com/OAID/Tengine.git tengine-lite
cd tengine-lite
```

3. Copy TIM-VX source files:
```bash
cp -rf ../TIM-VX/include ./source/device/tim-vx/
cp -rf ../TIM-VX/src ./source/device/tim-vx/
```

4. Prepare 3rdparty dependencies:
```bash
mkdir -p ./3rdparty/tim-vx/include
mkdir -p ./3rdparty/tim-vx/lib/x86_64
cp -rf ../TIM-VX/prebuilt-sdk/x86_64_linux/include/* ./3rdparty/tim-vx/include/
cp -rf ../TIM-VX/prebuilt-sdk/x86_64_linux/lib/* ./3rdparty/tim-vx/lib/x86_64/
```

5. Build Tengine with TIM-VX:
```bash
mkdir build && cd build
cmake -DTENGINE_ENABLE_TIM_VX=ON ..
make -j$(nproc) && make install
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:13-85](), [doc/docs_zh/source_compile/compile_timvx.md:260-289]()

### 3.2 Vulkan Backend

Tengine supports the Vulkan backend for GPU acceleration, which requires:
- Vulkan SDK
- glslangValidator

1. Configure and build:
```bash
mkdir build && cd build
cmake -DTENGINE_ENABLE_VULKAN=ON ..
make -j$(nproc)
make install
```

Sources: [source/device/vulkan/CMakeLists.txt:1-175]()

### 3.3 TensorRT Backend

For NVIDIA GPU acceleration with TensorRT:

```bash
mkdir build && cd build
cmake -DTENGINE_ENABLE_TENSORRT=ON ..
make -j$(nproc)
make install
```

Sources: [CMakeLists.txt:79-80]()

## 4. Building Tools and Examples

### 4.1 Benchmark Tool

The benchmark tool measures the performance of Tengine on specific hardware.

```bash
mkdir build && cd build
cmake -DTENGINE_BUILD_BENCHMARK=ON ..
make -j$(nproc)
```

After building, the benchmark tool can be found at `build/benchmark/tm_benchmark`.

Sources: [benchmark/CMakeLists.txt:1-53]()

### 4.2 Examples

```bash
mkdir build && cd build
cmake -DTENGINE_BUILD_EXAMPLES=ON ..
make -j$(nproc)
```

Examples demonstrate how to use Tengine for various computer vision tasks (classification, detection, etc.).

Sources: [CMakeLists.txt:127-129]()

### 4.3 Model Conversion Tool

To build the model conversion tool:

```bash
mkdir build && cd build
cmake -DTENGINE_BUILD_CONVERT_TOOL=ON ..
make -j$(nproc)
```

This tool can convert models from other frameworks (ONNX, TensorFlow, Caffe, etc.) to Tengine format.

Sources: [CMakeLists.txt:143-145](), [tools/convert_tool/ncnn/ncnn2tengine.cpp:1-612]()

### 4.4 Quantization Tool

The quantization tool converts FP32 models to INT8/UINT8 for better performance on edge devices.

```bash
mkdir build && cd build
cmake -DTENGINE_BUILD_QUANT_TOOL=ON ..
make -j$(nproc)
```

Sources: [CMakeLists.txt:139-141]()

## 5. Cross-Compilation

### 5.1 ARM Linux (Khadas VIM3/VIM3L)

For cross-compiling to ARM devices like Khadas VIM3:

```bash
wget -c http://releases.linaro.org/components/toolchain/binaries/7.3-2018.05/aarch64-linux-gnu/gcc-linaro-7.3.1-2018.05-x86_64_aarch64-linux-gnu.tar.xz
tar xf gcc-linaro-7.3.1-2018.05-x86_64_aarch64-linux-gnu.tar.xz

cd tengine-lite
mkdir build && cd build
cmake -DTENGINE_ENABLE_TIM_VX=ON -DCMAKE_SYSTEM_NAME=Linux -DCMAKE_SYSTEM_PROCESSOR=aarch64 -DCMAKE_C_COMPILER=`pwd`/../../gcc-linaro-7.3.1-2018.05-x86_64_aarch64-linux-gnu/bin/aarch64-linux-gnu-gcc -DCMAKE_CXX_COMPILER=`pwd`/../../gcc-linaro-7.3.1-2018.05-x86_64_aarch64-linux-gnu/bin/aarch64-linux-gnu-g++ ..
make -j$(nproc) && make install
```

Alternatively, if your system has aarch64-linux-gnu compilers:

```bash
cmake -DTENGINE_ENABLE_TIM_VX=ON -DCMAKE_TOOLCHAIN_FILE=../toolchains/aarch64-linux-gnu.toolchain.cmake ..
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:154-172]()

### 5.2 Rockchip RV1109/RV1126

For Rockchip RV1109/RV1126 platforms:

```bash
# Set cross-compiler path
export PATH=<cross_tool_chain>/bin:$PATH

cd tengine-lite
mkdir build && cd build
cmake -DCMAKE_TOOLCHAIN_FILE=../toolchains/arm-linux-gnueabihf.toolchain.cmake -DTENGINE_ENABLE_TIM_VX=ON -DTENGINE_OPENMP=OFF ..
make -j$(nproc) && make install
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:327-341]()

## 6. Deployment

### 6.1 C/C++ Application Integration

After building Tengine, you can integrate it into your C/C++ applications:

```cpp
#include "tengine/c_api.h"

int main()
{
    // Initialize tengine
    init_tengine();

    // Load model
    graph_t graph = create_graph(NULL, "tengine", "your_model.tmfile");

    // Set input data
    tensor_t input_tensor = get_graph_input_tensor(graph, 0, 0);
    set_tensor_shape(input_tensor, dims, 4);
    set_tensor_buffer(input_tensor, input_data, input_size);

    // Run inference
    prerun_graph(graph);
    run_graph(graph, 1);

    // Get output
    tensor_t output_tensor = get_graph_output_tensor(graph, 0, 0);
    float* output_data = (float*)get_tensor_buffer(output_tensor);

    // Process results
    // ...

    // Release resources
    postrun_graph(graph);
    destroy_graph(graph);
    release_tengine();

    return 0;
}
```

Compile your application with:

```bash
gcc -o app app.c -I/path/to/tengine/include -L/path/to/tengine/lib -ltengine-lite
```

### 6.2 Using Quantized Models

TIM-VX NPU backend requires uint8 quantized models. To set uint8 inference mode:

```cpp
struct options opt;
opt.num_thread = num_thread;
opt.cluster = TENGINE_CLUSTER_ALL;
opt.precision = TENGINE_MODE_UINT8;
opt.affinity = 0;
```

The quantization tool converts FP32 models to uint8:

```bash
./quant_tool_uint8 -m original_fp32.tmfile -o quantized_uint8.tmfile
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:396-429]()

### 6.3 Model Alignment and Validation

Tengine provides the `align_tool` for validating model outputs against other frameworks like ONNX:

1. Install dependencies:
```bash
cd Tengine/tools/align_tool
pip install -r requirements.txt
```

2. Install pytengine (Python binding for Tengine):
```bash
cd Tengine/pytengine
python3 setup.py install
```

3. Run the alignment tool:
```bash
python align_with_onnx.py --m model.onnx --tm model.tmfile --a --s
```

This tool compares layer-by-layer outputs between Tengine and ONNX, helping diagnose precision issues.

Sources: [tools/align_tool/readme.md:1-81](), [tools/align_tool/align_with_onnx.py:1-339]()

## 7. Common Issues and Troubleshooting

### 7.1 NPU Driver Issues

For TIM-VX backend, you may encounter issues with the NPU driver (galcore.ko). To check if the driver is loaded:

```bash
lsmod | grep galcore
```

To check the driver version:

```bash
dmesg | grep Galcore
```

If you need to replace the driver:

```bash
sudo rmmod galcore
sudo insmod galcore.ko
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:438-496]()

### 7.2 Library Dependencies

For TIM-VX backend, when running examples, you may need to set the LD_LIBRARY_PATH:

```bash
export LD_LIBRARY_PATH=/path/to/tengine/3rdparty/tim-vx/lib/platform${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:148-151]()

### 7.3 Android APK Integration Issues

When integrating Tengine into Android APKs, you may need to add the NPU driver libraries to the permitted list in `/vendor/etc/public.libraries.txt`.

Sources: [doc/docs_zh/source_compile/compile_timvx.md:541-566]()

## 8. Summary

This document covered the building and deployment processes for Tengine across various platforms and with different hardware acceleration backends. The key steps include:

1. Setting up the build environment
2. Configuring CMake with appropriate options
3. Building the library and tools
4. Cross-compiling for target platforms
5. Integrating Tengine into applications
6. Troubleshooting common issues

For model conversion tools, see [Model Conversion](#3), and for quantization tools, see [Quantization](#4).

---

