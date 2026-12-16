<!-- source: DeepWiki mcp.deepwiki.com · repo alphafox02/iridium-sniffer · page 7 GPU Acceleration · fetched 2026-11-16 -->

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [burst_detect.c](burst_detect.c)
- [config.h.in](config.h.in)
- [opencl/burst_fft.c](opencl/burst_fft.c)
- [opencl/burst_fft.h](opencl/burst_fft.h)
- [simd_neon.c](simd_neon.c)
- [vkfft/fft.h](vkfft/fft.h)
- [vkfft/vkFFT.h](vkfft/vkFFT.h)
- [vulkan/burst_fft.c](vulkan/burst_fft.c)

</details>



The `iridium-sniffer` GPU acceleration architecture is designed to offload the computationally intensive sliding FFT operations required for burst detection. It utilizes a plugin-based system that dynamically loads a shared library (`libiridium-sniffer-gpu.so` or `.dylib`) to interface with either **OpenCL** or **Vulkan** backends [CMakeLists.txt:8-28](). The primary goal is to perform windowing, FFT, and magnitude calculation in parallel across multiple signal frames (batching) to maximize throughput on high-sample-rate streams.

## Plugin Architecture

The GPU acceleration is decoupled from the main binary. At runtime, the `burst_detector` attempts to load the GPU plugin using `dlopen` [burst_detect.c:186-225](). This allows the same `iridium-sniffer` binary to run on systems with or without GPU drivers.

### Dynamic Loading
The `gpu_plugin_load` function probes for the plugin in the executable's directory, the standard library path, and the current directory [burst_detect.c:215-220](). Once loaded, it resolves three mandatory symbols via `dlsym`:
*   `gpu_burst_fft_create`: Initializes the GPU context, allocates buffers, and compiles kernels [burst_detect.c:230]().
*   `gpu_burst_fft_destroy`: Tears down the GPU environment [burst_detect.c:231]().
*   `gpu_burst_fft_process`: Executes the batched processing pipeline [burst_detect.c:232]().

### Batching Logic
To minimize the overhead of CPU-GPU synchronization and PCIe/Bus transfers, the system batches multiple FFT frames.
*   **Batch Size**: Controlled by `gpu_batch_size` (defaulting to 16) [burst_detect.c:139]().
*   **Flow**: The `burst_detector_feed` function accumulates samples until a full FFT frame is ready. If the GPU plugin is active, it copies the complex samples into `gpu_batch_input` [burst_detect.c:543-550](). When `gpu_batch_count` reaches `gpu_batch_size`, `gpu_process` is invoked to transform the entire batch in one call [burst_detect.c:552-561]().

**Sources:** [burst_detect.c:136-147](), [burst_detect.c:186-235](), [burst_detect.c:543-565]()

---

## Data Flow and Execution Pipeline

The GPU pipeline follows a fixed sequence to transform raw time-domain IQ samples into frequency-domain magnitude squares used by the detection state machine.

### Pipeline Diagram: GPU FFT Processing
```mermaid
graph TD
    subgraph "Host (CPU)"
        A["Input Samples (complex)"] --> B["Batching Buffer (gpu_batch_input)"]
        B --> C{"gpu_process()"}
    end

    subgraph "GPU Execution"
        C --> D["Window Multiply Kernel"]
        D --> E["Forward FFT (VkFFT)"]
        E --> F["FFTShift + Magnitude Kernel"]
    end

    subgraph "Host (CPU)"
        F --> G["Magnitude Buffer (gpu_batch_output)"]
        G --> H["Burst State Machine"]
    end

    style C stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [opencl/burst_fft.c:4-10](), [vulkan/burst_fft.c:4-10](), [opencl/burst_fft.h:18-21]()

---

## OpenCL Backend

The OpenCL backend uses custom kernels for pre- and post-processing, with **VkFFT** (running in OpenCL mode) handling the core transform [opencl/burst_fft.c:43-46]().

### Implementation Details
*   **Kernels**: Defined in `burst_kernels_source` [opencl/burst_fft.c:50-78]().
    *   `window_multiply`: Applies a Blackman window to the complex input [opencl/burst_fft.c:51-62]().
    *   `fftshift_magnitude`: Performs a circular shift to move DC to the center and calculates $I^2 + Q^2$ [opencl/burst_fft.c:64-78]().
*   **Memory Management**: Allocates four distinct `cl_mem` buffers: `cl_input` (upload), `cl_window` (static), `cl_fft` (in-place transform), and `cl_magnitude` (download) [opencl/burst_fft.c:94-98]().
*   **Device Selection**: Prefers `CL_DEVICE_TYPE_GPU` and falls back to any available OpenCL device [opencl/burst_fft.c:118-141]().

**Sources:** [opencl/burst_fft.c:50-78](), [opencl/burst_fft.c:94-103](), [opencl/burst_fft.c:118-141]()

---

## Vulkan Backend

The Vulkan backend is optimized for low-overhead execution and is specifically tuned for shared-memory architectures like the **Raspberry Pi 5 (VideoCore VII)** [vulkan/burst_fft.c:4-10]().

### Host-Visible Coherent Memory
Unlike the OpenCL backend which uses explicit `clEnqueueWriteBuffer` calls, the Vulkan implementation uses **host-visible, coherent memory** [vulkan/burst_fft.c:57-60](). 
*   The GPU buffer is permanently mapped to a CPU pointer `g->mapped` [vulkan/burst_fft.c:60]().
*   The CPU writes windowed samples directly into this memory, and the GPU processes them in-place. This "zero-copy" approach is critical for performance on SoC-based SDR platforms [vulkan/burst_fft.c:24-26]().

### Key Entities and Functions
| Entity | Role | Location |
| :--- | :--- | :--- |
| `gpu_burst_fft_t` | Context holding `VkInstance`, `VkDevice`, and `VkFFTApplication`. | [vulkan/burst_fft.c:42-65]() |
| `find_compute_queue_family` | Probes for a dedicated compute queue to avoid graphics contention. | [vulkan/burst_fft.c:84-114]() |
| `VkFFTApplication` | The VkFFT plan configuration for batched 1D forward FFTs. | [vulkan/burst_fft.c:64]() |
| `gpu_burst_fft_process` | Orchestrates the CPU windowing and GPU FFT execution. | [opencl/burst_fft.h:41-47]() |

**Sources:** [vulkan/burst_fft.c:24-26](), [vulkan/burst_fft.c:42-65](), [vulkan/burst_fft.c:84-114]()

---

## Build Configuration

The GPU backends are mutually exclusive and are controlled via CMake options [CMakeLists.txt:122-127]().

### CMake Logic
*   `USE_OPENCL`: Enables the OpenCL backend. It is disabled by default on macOS due to deprecation and high dispatch overhead compared to the NEON SIMD path [CMakeLists.txt:114-122]().
*   `USE_VULKAN`: Enables the Vulkan backend. This requires the Vulkan SDK and `glslang` for shader compilation [CMakeLists.txt:123]().
*   **Plugin Compilation**: The selected backend is compiled into a separate shared library target named `iridium-sniffer-gpu` [CMakeLists.txt:8]().

### Cross-Platform SIMD Fallback
If no GPU is available or the plugin fails to load, the system falls back to SIMD-optimized CPU kernels:
*   **x86_64**: SSE4.2 and AVX2+FMA tiers [CMakeLists.txt:162-168]().
*   **AArch64**: NEON kernels (mandatory for ARMv8) [simd_neon.c:4-6](), [CMakeLists.txt:170-175]().

**Sources:** [CMakeLists.txt:104-127](), [CMakeLists.txt:158-178](), [simd_neon.c:4-6]()

---

