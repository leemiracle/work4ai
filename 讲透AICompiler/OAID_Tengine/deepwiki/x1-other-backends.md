<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · extra page Other Backends · fetched 2026-11-17 -->

# Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/CMakeLists.txt](benchmark/CMakeLists.txt)
- [examples/tm_classification_acl.c](examples/tm_classification_acl.c)
- [examples/tm_classification_cuda.cpp](examples/tm_classification_cuda.cpp)
- [examples/tm_classification_trt.cpp](examples/tm_classification_trt.cpp)
- [examples/tm_mobilenet_ssd_acl.c](examples/tm_mobilenet_ssd_acl.c)
- [examples/tm_nanodet_m_timvx.cpp](examples/tm_nanodet_m_timvx.cpp)
- [examples/tm_scrfd_trt_fp16.cpp](examples/tm_scrfd_trt_fp16.cpp)
- [source/device/vulkan/CMakeLists.txt](source/device/vulkan/CMakeLists.txt)

</details>



This page documents the additional hardware acceleration backends supported by Tengine beyond the primary TIM-VX and TensorRT backends. These backends enable Tengine to leverage different hardware acceleration platforms for optimal performance across various devices and use cases.

For detailed information about TIM-VX backend, see [TIM-VX Backend](#2.1.1).
For detailed information about TensorRT backend, see [TensorRT Backend](#2.1.2).

## Backend Architecture Overview

Tengine's device abstraction layer enables inference execution across multiple hardware platforms through a unified API. The following diagram illustrates how the various backends fit into the Tengine architecture:

```mermaid
flowchart TD
    A["Application"] --> B["Tengine API"]
    B --> C["Scheduler"]
    C --> D["Graph Management"]
    C --> E["Device Interface"]
    
    E --> F1["ACL Backend"]
    E --> F2["CUDA Backend"]
    E --> F3["Vulkan Backend"]
    E --> F4["OpenCL Backend"]
    E --> F5["OpenDLA Backend"]
    E --> F6["NNIE Backend"]
    E --> F7["LibTorch Backend"]
    
    G["Model File (.tmfile)"] --> H["Serializer"]
    H --> D
```

Sources: [CMakeLists.txt:75-83]()

## Supported Backends

The following table provides an overview of the additional backend options available in Tengine:

| Backend | Hardware Target | Provider | Build Option | Application |
|---------|-----------------|----------|--------------|-------------|
| ACL | ARM CPUs and Mali GPUs | ARM | TENGINE_ENABLE_ACL | Mobile/embedded ARM devices |
| CUDA | NVIDIA GPUs | NVIDIA | TENGINE_ENABLE_CUDA | Workstations/servers with NVIDIA GPUs |
| Vulkan | Cross-platform GPUs | Khronos Group | TENGINE_ENABLE_VULKAN | Devices with Vulkan-capable GPUs |
| OpenCL | Cross-platform accelerators | Khronos Group | TENGINE_ENABLE_OPENCL | Various GPU platforms |
| OpenDLA | OpenDLA hardware | NVIDIA | TENGINE_ENABLE_OPENDLA | Devices with OpenDLA IP |
| NNIE | HiSilicon SoCs | HiSilicon | TENGINE_ENABLE_NNIE | HiSilicon surveillance hardware |
| LibTorch | Various (CPU, CUDA) | PyTorch | TENGINE_ENABLE_TORCH | Research, PyTorch integration |

Sources: [CMakeLists.txt:75-83]()

## ARM Compute Library (ACL) Backend

The ARM Compute Library is an open-source library optimized for ARM CPUs and GPUs (Mali) that provides highly optimized implementations of common computer vision and machine learning algorithms.

### Enabling ACL Backend

To enable the ACL backend, set the following CMake option during build configuration:

```
cmake -DTENGINE_ENABLE_ACL=ON ..
```

Sources: [CMakeLists.txt:75]()

### Using ACL Backend

The following code demonstrates how to use the ACL backend:

```c
/* Initialize Tengine */
init_tengine();

/* Create ARM ACL backend */
context_t acl_context = create_context("acl", 1);
int rtt = add_context_device(acl_context, "ACL");
if (0 > rtt) {
    fprintf(stderr, "add_context_device ACL DEVICE failed.\n");
    return -1;
}

/* Create graph using ACL backend */
graph_t graph = create_graph(acl_context, "tengine", model_file);
```

Sources: [examples/tm_classification_acl.c:62-72](), [examples/tm_mobilenet_ssd_acl.c:171-181]()

## NVIDIA CUDA Backend

CUDA is NVIDIA's parallel computing platform and API for general-purpose processing on NVIDIA GPUs.

### Enabling CUDA Backend

To enable the CUDA backend, use the following CMake option:

```
cmake -DTENGINE_ENABLE_CUDA=ON ..
```

Sources: [CMakeLists.txt:76]()

### Using CUDA Backend

The following code shows how to use the CUDA backend:

```cpp
/* Initialize Tengine */
init_tengine();

/* Create NVIDIA CUDA backend */
context_t cuda_context = create_context("cuda", 1);
int rtt = add_context_device(cuda_context, "CUDA");
if (0 > rtt) {
    fprintf(stderr, "add_context_device NV CUDA DEVICE failed.\n");
    return -1;
}

/* Create graph using CUDA backend */
graph_t graph = create_graph(cuda_context, "tengine", model_file);
```

Sources: [examples/tm_classification_cuda.cpp:62-72]()

## Vulkan Backend

Vulkan is a cross-platform, low-overhead graphics and compute API developed by the Khronos Group. Tengine leverages Vulkan's compute capabilities for neural network acceleration on a wide range of GPU hardware.

### Enabling Vulkan Backend

To enable the Vulkan backend, use the following CMake option:

```
cmake -DTENGINE_ENABLE_VULKAN=ON ..
```

Sources: [CMakeLists.txt:83]()

### Vulkan Implementation Details

The Vulkan backend in Tengine implements various neural network operations as compute shaders, including:

- Convolution and Depthwise Convolution
- Pooling
- Inner Product (fully connected)
- Basic math operations (Eltwise)
- Activations (ReLU)
- Softmax
- Shape operations (Flatten, Reshape, Permute)
- Concat

```mermaid
flowchart TD
    A["Vulkan Backend"] --> B["Shader Compilation"]
    B --> C["Layer Registry"]
    C --> D["Vulkan Pipeline Creation"]
    
    E["Operation Definition"] --> F1["Convolution"]
    E --> F2["Pooling"]
    E --> F3["ReLU"]
    E --> F4["Softmax"]
    E --> F5["...Other Ops"]
    
    F1 & F2 & F3 & F4 & F5 --> G["Shader Templates"]
    G --> B
```

Sources: [source/device/vulkan/CMakeLists.txt:86-102]()

## Other Hardware Backends

### OpenCL

OpenCL (Open Computing Language) is an open standard for cross-platform, parallel programming of diverse processors found in personal computers, servers, mobile devices, and embedded platforms.

To enable OpenCL support:

```
cmake -DTENGINE_ENABLE_OPENCL=ON ..
```

Sources: [CMakeLists.txt:77]()

### OpenDLA

OpenDLA (Deep Learning Accelerator) is an open-source project providing hardware and software to accelerate deep learning inference. It's particularly relevant for embedded and edge computing applications.

To enable OpenDLA support:

```
cmake -DTENGINE_ENABLE_OPENDLA=ON ..
```

Sources: [CMakeLists.txt:78]()

### HiSilicon NNIE

NNIE (Neural Network Inference Engine) is HiSilicon's dedicated neural processor used in various surveillance and edge AI solutions.

To enable NNIE support:

```
cmake -DTENGINE_ENABLE_NNIE=ON ..
```

Sources: [CMakeLists.txt:82]()

### LibTorch

LibTorch is the C++ frontend of PyTorch. This backend allows integration with the PyTorch ecosystem.

To enable LibTorch support:

```
cmake -DTENGINE_ENABLE_TORCH=ON ..
```

Sources: [CMakeLists.txt:81]()

## Backend Usage Workflow

The following sequence diagram illustrates the typical workflow for using any of the hardware backends in Tengine:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as Tengine API
    participant Backend as Hardware Backend
    
    App->>API: init_tengine()
    App->>API: create_context(backend_name, 1)
    App->>API: add_context_device(context, device_name)
    App->>API: create_graph(context, "tengine", model_file)
    App->>API: get_graph_input_tensor(graph, 0, 0)
    App->>API: set_tensor_shape(input_tensor, dims, 4)
    App->>API: set_tensor_buffer(input_tensor, input_data, size)
    App->>API: prerun_graph_multithread(graph, options)
    
    loop Inference
        App->>API: run_graph(graph, 1)
        API->>Backend: Execute computation
        Backend->>API: Return results
    end
    
    App->>API: get_graph_output_tensor(graph, 0, 0)
    App->>API: postrun_graph(graph)
    App->>API: destroy_graph(graph)
    App->>API: release_tengine()
```

Sources: [examples/tm_classification_acl.c:104-153](), [examples/tm_classification_trt.cpp:104-153]()

## Example: TensorRT Backend with FP16 Precision

The TensorRT backend can be configured with specific options, as demonstrated in this example for FP16 precision:

```cpp
/* create NVIDIA TensorRT backend */
trt_option trt_opt = {0};
trt_opt.dev_name = "TensorRT";
trt_opt.dla_index = 0;
trt_opt.gpu_index = 0;
trt_opt.precision = TENGINE_DT_FP16;
context_t trt_context = create_context("trt", 1);
int rtt = set_context_device(trt_context, "TensorRT", &trt_opt, sizeof(trt_opt));
```

Sources: [examples/tm_scrfd_trt_fp16.cpp:419-430]()

## Example: TIM-VX Backend

The TIM-VX backend is specifically designed for VeriSilicon NPUs and can be used as follows:

```cpp
/* create VeriSilicon TIM-VX backend */
context_t timvx_context = create_context("timvx", 1);
int rtt = set_context_device(timvx_context, "TIMVX", nullptr, 0);
if (0 > rtt) {
    fprintf(stderr, "add_context_device VSI DEVICE failed.\n");
    return -1;
}

/* create graph using TIM-VX backend */
graph_t graph = create_graph(timvx_context, "tengine", model_file);
```

Sources: [examples/tm_nanodet_m_timvx.cpp:487-496]()

## Summary

Tengine provides extensive hardware acceleration support through various backends, enabling efficient inference across a wide range of devices and platforms. By abstracting the hardware-specific details behind a unified API, Tengine allows applications to target different acceleration hardware with minimal code changes.

Each backend is designed to leverage the specific strengths of its target hardware, allowing applications to achieve optimal performance for their deployment scenarios. The modular design enables easy addition of new backends as hardware capabilities evolve.

---

