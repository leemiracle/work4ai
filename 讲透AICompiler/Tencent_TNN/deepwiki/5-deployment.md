<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/TNN · page 5 Deployment · fetched 2026-11-17 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cn/user/compile.md](doc/cn/user/compile.md)
- [doc/cn/user/demo.md](doc/cn/user/demo.md)
- [doc/en/user/compile_en.md](doc/en/user/compile_en.md)
- [doc/en/user/demo_en.md](doc/en/user/demo_en.md)
- [examples/android/demo/CMakeLists.txt](examples/android/demo/CMakeLists.txt)
- [examples/android/demo/build.gradle](examples/android/demo/build.gradle)
- [platforms/windows/CMakeLists.txt](platforms/windows/CMakeLists.txt)
- [scripts/build_cuda_msvc.bat](scripts/build_cuda_msvc.bat)
- [source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu](source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu)
- [source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc)

</details>



This document explains how to deploy TNN models on various platforms including iOS, Android, Linux, Windows, and macOS. It covers the deployment process, platform-specific configurations, and optimization options. For specific details about building TNN from source, see [Build System](#6).

## Deployment Process Overview

The general process for deploying TNN models involves these key steps:

```mermaid
graph TD
    A["Convert Model"] --> B["Compile TNN for Target Platform"]
    B --> C["Integrate TNN into Application"]
    C --> D["Load and Run Model"]
    
    subgraph "Model Preparation"
        A
    end
    
    subgraph "Platform Integration"
        B
        C
    end
    
    subgraph "Runtime Execution"
        D
    end
```

Sources: [doc/en/user/compile_en.md:1-37](), [doc/en/user/demo_en.md:1-22]()

## Platform-Specific Deployment

### iOS & macOS Deployment

#### Integration Steps

1. After compilation, integrate the generated `tnn.framework` and `tnn.bundle` into your iOS app:
   - Add both files to the root directory of your iOS app project
   - In Xcode project settings, find `Build Setting -> Linking-> Other Linker Flags`
   - Add `-force_load "$(SRCROOT)/tnn.framework"` to the flags

#### Limitations

Currently, the compiled `tnn.framework` supports running on both CPU and GPU of iOS devices, but only supports GPU acceleration on macOS. Support for macOS CPU will be added in future updates.

Sources: [doc/en/user/compile_en.md:5-32]()

### Android Deployment

#### Integration Steps

1. Add the compiled TNN libraries to your Android project
2. If using TNN as a static library, add `-Wl,--whole-archive tnn -Wl,--no-whole-archive` to the linker flags

#### CMake Configuration

For Android deployment, the CMake configuration controls which hardware features are enabled:

```cmake
set(TNN_OPENCL_ENABLE ON)     # Enable OpenCL GPU acceleration
set(TNN_ARM_ENABLE ON)        # Enable ARM CPU optimization
set(TNN_ARM82_ENABLE ON)      # Enable ARMv8.2 features (for arm64-v8a)
set(TNN_HUAWEI_NPU_ENABLE ON) # Enable Huawei NPU acceleration
```

These settings can be configured in your project's `CMakeLists.txt` file.

#### Huawei NPU Support

To enable Huawei NPU support:
1. Download the NPU DDK and place it in the specified directory
2. Set `TNN_HUAWEI_NPU_ENABLE` to `ON` in your `CMakeLists.txt` file
3. Only phones with ROM version ≥ 100.320.xxx.xxxx support the NPU features

Sources: [doc/en/user/compile_en.md:34-73](), [examples/android/demo/CMakeLists.txt:1-38](), [doc/en/user/demo_en.md:133-158]()

### Linux Deployment

TNN supports deployment on various Linux platforms with different hardware configurations:

#### x86 Linux

Two deployment options are available:
- Native CPU acceleration: `./build_linux_native.sh`
- Intel OpenVINO acceleration: `./build_x86_linux.sh`

#### ARM Linux

For embedded or ARM-based Linux systems:
- Use `build_aarch64_linux.sh` (64-bit) or `build_armhf_linux.sh` (32-bit)
- Configure cross-compilation toolchain appropriately

#### CUDA Linux

For NVIDIA GPU acceleration:
- Set environment variables: `TENSORRT_ROOT_DIR` and `CUDNN_ROOT_DIR`
- Use `build_cuda_linux.sh` to compile

Sources: [doc/en/user/compile_en.md:116-161]()

### Windows Deployment

Similar to Linux, Windows has multiple deployment options:

#### x86 Windows

Two deployment options:
- Native CPU acceleration: `.\build_msvc_native.bat`
- Intel OpenVINO acceleration: `.\build_msvc.bat`

#### CUDA Windows

For NVIDIA GPU acceleration:
- Set CUDA paths in `build_cuda_msvc.bat`:
  ```
  set TENSORRT_ROOT_DIR=<TensorRT_path>
  set CUDNN_ROOT_DIR=<CuDNN_path>
  ```
- Execute `.\build_cuda_msvc.bat`

Sources: [doc/en/user/compile_en.md:162-209](), [scripts/build_cuda_msvc.bat:1-88]()

## Deployment Architecture

The following diagram illustrates the architecture of a TNN deployment:

```mermaid
graph TD
    App["User Application"] --> TNN["TNN_NS::Instance"]
    TNN --> Network["TNN_NS::AbstractNetwork"]
    Network --> DefaultNet["TNN_NS::DefaultNetwork"]
    DefaultNet --> Layers["TNN_NS::Layer System"]
    
    Layers --> BackendA["CPU Backend<br>TNN_NS::CpuDevice"]
    Layers --> BackendB["ARM Backend<br>TNN_NS::ArmDevice"]
    Layers --> BackendC["GPU Backend<br>TNN_NS::OpenCLDevice/MetalDevice"]
    Layers --> BackendD["NPU Backend<br>TNN_NS::HuaweiNpuDevice"]
    Layers --> BackendE["TensorRT Backend<br>TNN_NS::TensorRTDevice"]
    
    subgraph "Hardware Acceleration"
        BackendA
        BackendB
        BackendC
        BackendD
        BackendE
    end
```

Sources: [source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc:1-110](), [platforms/windows/CMakeLists.txt:1-55]()

## Runtime Execution Flow

This sequence diagram shows how an application interacts with TNN during runtime:

```mermaid
sequenceDiagram
    participant App as Application
    participant Instance as TNN_NS::Instance
    participant Network as Network
    participant Layers as Layers
    participant Backend as Hardware Backend

    App->>Instance: CreateInstance()
    App->>Instance: Init(proto_path, model_path, options)
    Instance->>Network: CreateNetwork()
    App->>Instance: SetInputMat(input_mat)
    App->>Instance: Forward()
    Instance->>Network: Forward()
    Network->>Layers: Forward()
    Layers->>Backend: Execute on device
    Backend-->>Layers: Return results
    Layers-->>Network: Complete execution
    Network-->>Instance: Forward complete
    App->>Instance: GetOutputMat()
    Instance-->>App: Return output data
```

Sources: [doc/en/user/demo_en.md:558-587]()

## Configuration Options

TNN provides various options to configure deployment for specific requirements:

| Option | Default | Description |
|--------|:-------:|-------------|
| TNN_CPU_ENABLE | ON | C++ implementation for CPU execution |
| TNN_X86_ENABLE | OFF | x86 acceleration (OpenVINO integration) |
| TNN_ARM_ENABLE | OFF | ARM acceleration with NEON instructions |
| TNN_ARM82_ENABLE | OFF | ARMv8.2-A FP16 acceleration |
| TNN_METAL_ENABLE | OFF | Metal GPU acceleration (iOS/macOS) |
| TNN_OPENCL_ENABLE | OFF | OpenCL GPU acceleration |
| TNN_CUDA_ENABLE | OFF | CUDA acceleration |
| TNN_HUAWEI_NPU_ENABLE | OFF | Huawei NPU acceleration |
| TNN_RK_NPU_ENABLE | OFF | RKNPU acceleration |
| TNN_OPENMP_ENABLE | OFF | OpenMP multi-threading |
| TNN_BUILD_SHARED | ON | Build shared libraries (OFF for static) |
| TNN_QUANTIZATION_ENABLE | OFF | Enable quantization tools |
| TNN_BENCHMARK_MODE | OFF | Enable benchmark mode (auto-generated data) |

Sources: [doc/en/user/compile_en.md:264-288]()

## Demo Applications

TNN provides several demo applications that demonstrate deployment across different platforms:

### iOS Demo
- Face detection 
- Image classification
- OCR (with OpenCV dependency)

### Android Demo
- Face detection (image and video)
- Image classification
- OCR (with OpenCV dependency)
- Huawei NPU acceleration examples

### Linux/Mac/Windows/ARM Linux/CUDA Linux Demos
- Image classification
- Face detection
- Object detection
- Reading comprehension
- Pose detection
- Text recognition
- Webcam-based face alignment

Sources: [doc/en/user/demo_en.md:5-541]()

## Function Flow Example

Here's how the code flow typically works in a TNN deployment:

```mermaid
graph TD
    A["Create Predictor<br>ImageClassifier/UltraFaceDetector"] --> B["Initialize Predictor<br>predictor->Init(option)"]
    B --> C["Create Input Mat<br>std::make_shared<TNN_NS::Mat>()"]
    C --> D["Execute Model<br>predictor->Predict(input, output)"]
    D --> E["Process Results"]
    
    subgraph "Device Selection"
        B1["CPU: option->compute_units = TNN_NS::TNNComputeUnitsCPU"]
        B2["GPU: option->compute_units = TNN_NS::TNNComputeUnitsGPU"]
    end
    
    B --> B1
    B --> B2
```

Sources: [doc/en/user/demo_en.md:559-621]()

## Summary

Deploying TNN models involves compiling the framework for your target platform, integrating it into your application, and using the TNN API to load and execute models. TNN provides extensive support for various platforms (iOS, Android, Linux, Windows, macOS) and hardware acceleration options (CPU, GPU, NPU), allowing developers to optimize model performance across different devices.

---

