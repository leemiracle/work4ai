<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tfjs · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cloudbuild-release.yml](cloudbuild-release.yml)
- [cloudbuild.yml](cloudbuild.yml)
- [e2e/cloudbuild.yml](e2e/cloudbuild.yml)
- [e2e/integration_tests/metadata.py](e2e/integration_tests/metadata.py)
- [package.json](package.json)
- [scripts/publish-npm.sh](scripts/publish-npm.sh)
- [scripts/run-build.sh](scripts/run-build.sh)
- [tfjs-backend-cpu/src/backend_cpu.ts](tfjs-backend-cpu/src/backend_cpu.ts)
- [tfjs-backend-cpu/src/register_all_kernels.ts](tfjs-backend-cpu/src/register_all_kernels.ts)
- [tfjs-backend-cpu/src/shared.ts](tfjs-backend-cpu/src/shared.ts)
- [tfjs-backend-wasm/src/cc/BUILD.bazel](tfjs-backend-wasm/src/cc/BUILD.bazel)
- [tfjs-backend-wasm/src/cc/kernels/AvgPool3D.cc](tfjs-backend-wasm/src/cc/kernels/AvgPool3D.cc)
- [tfjs-backend-wasm/src/cc/kernels/MaxPool3D.cc](tfjs-backend-wasm/src/cc/kernels/MaxPool3D.cc)
- [tfjs-backend-wasm/src/cc/kernels/MaxPool3DGrad.cc](tfjs-backend-wasm/src/cc/kernels/MaxPool3DGrad.cc)
- [tfjs-backend-wasm/src/cc/kernels/MaxPoolGrad.cc](tfjs-backend-wasm/src/cc/kernels/MaxPoolGrad.cc)
- [tfjs-backend-wasm/src/cc/kernels/MaxPoolWithArgmax.cc](tfjs-backend-wasm/src/cc/kernels/MaxPoolWithArgmax.cc)
- [tfjs-backend-wasm/src/cc/pool3d_impl.h](tfjs-backend-wasm/src/cc/pool3d_impl.h)
- [tfjs-backend-wasm/src/kernels/MaxPoolWithArgmax.ts](tfjs-backend-wasm/src/kernels/MaxPoolWithArgmax.ts)
- [tfjs-backend-wasm/src/register_all_kernels.ts](tfjs-backend-wasm/src/register_all_kernels.ts)
- [tfjs-backend-wasm/src/setup_test.ts](tfjs-backend-wasm/src/setup_test.ts)
- [tfjs-backend-webgl/src/backend_webgl.ts](tfjs-backend-webgl/src/backend_webgl.ts)
- [tfjs-backend-webgl/src/kernel_utils/shared.ts](tfjs-backend-webgl/src/kernel_utils/shared.ts)
- [tfjs-backend-webgl/src/register_all_kernels.ts](tfjs-backend-webgl/src/register_all_kernels.ts)
- [tfjs-backend-webgpu/src/backend_webgpu.ts](tfjs-backend-webgpu/src/backend_webgpu.ts)
- [tfjs-backend-webgpu/src/backend_webgpu_test.ts](tfjs-backend-webgpu/src/backend_webgpu_test.ts)
- [tfjs-backend-webgpu/src/buffer_manager.ts](tfjs-backend-webgpu/src/buffer_manager.ts)
- [tfjs-backend-webgpu/src/conv2d_mm_webgpu.ts](tfjs-backend-webgpu/src/conv2d_mm_webgpu.ts)
- [tfjs-backend-webgpu/src/conv_backprop_mm_webgpu.ts](tfjs-backend-webgpu/src/conv_backprop_mm_webgpu.ts)
- [tfjs-backend-webgpu/src/flags_webgpu.ts](tfjs-backend-webgpu/src/flags_webgpu.ts)
- [tfjs-backend-webgpu/src/kernels/BatchMatMul_impl.ts](tfjs-backend-webgpu/src/kernels/BatchMatMul_impl.ts)
- [tfjs-backend-webgpu/src/kernels/Conv2D.ts](tfjs-backend-webgpu/src/kernels/Conv2D.ts)
- [tfjs-backend-webgpu/src/kernels/Conv2D_impl.ts](tfjs-backend-webgpu/src/kernels/Conv2D_impl.ts)
- [tfjs-backend-webgpu/src/kernels/FusedConv2D.ts](tfjs-backend-webgpu/src/kernels/FusedConv2D.ts)
- [tfjs-backend-webgpu/src/kernels/conv2d_webgpu_test.ts](tfjs-backend-webgpu/src/kernels/conv2d_webgpu_test.ts)
- [tfjs-backend-webgpu/src/matmul_packed_webgpu.ts](tfjs-backend-webgpu/src/matmul_packed_webgpu.ts)
- [tfjs-backend-webgpu/src/matmul_reduce_webgpu.ts](tfjs-backend-webgpu/src/matmul_reduce_webgpu.ts)
- [tfjs-backend-webgpu/src/matmul_small_output_size_webgpu.ts](tfjs-backend-webgpu/src/matmul_small_output_size_webgpu.ts)
- [tfjs-backend-webgpu/src/matmul_splitK_webgpu.ts](tfjs-backend-webgpu/src/matmul_splitK_webgpu.ts)
- [tfjs-backend-webgpu/src/matmul_test.ts](tfjs-backend-webgpu/src/matmul_test.ts)
- [tfjs-backend-webgpu/src/webgpu_program.ts](tfjs-backend-webgpu/src/webgpu_program.ts)
- [tfjs-backend-webgpu/src/webgpu_util.ts](tfjs-backend-webgpu/src/webgpu_util.ts)
- [tfjs-converter/python/tensorflowjs/converters/BUILD.bazel](tfjs-converter/python/tensorflowjs/converters/BUILD.bazel)
- [tfjs-converter/python/tensorflowjs/converters/common.py](tfjs-converter/python/tensorflowjs/converters/common.py)
- [tfjs-converter/python/tensorflowjs/converters/converter.py](tfjs-converter/python/tensorflowjs/converters/converter.py)
- [tfjs-converter/python/tensorflowjs/converters/converter_test.py](tfjs-converter/python/tensorflowjs/converters/converter_test.py)
- [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py](tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py)
- [tfjs-converter/python/tensorflowjs/converters/fuse_prelu_test.py](tfjs-converter/python/tensorflowjs/converters/fuse_prelu_test.py)
- [tfjs-converter/python/tensorflowjs/converters/generate_test_model.py](tfjs-converter/python/tensorflowjs/converters/generate_test_model.py)
- [tfjs-converter/python/tensorflowjs/converters/graph_rewrite_util.py](tfjs-converter/python/tensorflowjs/converters/graph_rewrite_util.py)
- [tfjs-converter/python/tensorflowjs/converters/keras_tfjs_loader.py](tfjs-converter/python/tensorflowjs/converters/keras_tfjs_loader.py)
- [tfjs-converter/python/tensorflowjs/converters/normalize_bias_add.py](tfjs-converter/python/tensorflowjs/converters/normalize_bias_add.py)
- [tfjs-converter/python/tensorflowjs/converters/normalize_bias_add_test.py](tfjs-converter/python/tensorflowjs/converters/normalize_bias_add_test.py)
- [tfjs-converter/python/tensorflowjs/converters/tf_module_mapper.py](tfjs-converter/python/tensorflowjs/converters/tf_module_mapper.py)
- [tfjs-converter/python/tensorflowjs/converters/tf_module_mapper_test.py](tfjs-converter/python/tensorflowjs/converters/tf_module_mapper_test.py)
- [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py](tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py)
- [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2_test.py](tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2_test.py)
- [tfjs-converter/python/tensorflowjs/converters/wizard.py](tfjs-converter/python/tensorflowjs/converters/wizard.py)
- [tfjs-converter/python/tensorflowjs/converters/wizard_test.py](tfjs-converter/python/tensorflowjs/converters/wizard_test.py)
- [tfjs-converter/python/test_nightly_pip_package.py](tfjs-converter/python/test_nightly_pip_package.py)
- [tfjs-converter/python/test_pip_package.py](tfjs-converter/python/test_pip_package.py)
- [tfjs-core/src/backends/backend_util.ts](tfjs-core/src/backends/backend_util.ts)
- [tfjs-core/src/backends/kernel_impls.ts](tfjs-core/src/backends/kernel_impls.ts)
- [tfjs-core/src/debug_mode_test.ts](tfjs-core/src/debug_mode_test.ts)
- [tfjs-core/src/engine.ts](tfjs-core/src/engine.ts)
- [tfjs-core/src/engine_test.ts](tfjs-core/src/engine_test.ts)
- [tfjs-core/src/kernel_names.ts](tfjs-core/src/kernel_names.ts)
- [tfjs-core/src/kernel_registry.ts](tfjs-core/src/kernel_registry.ts)
- [tfjs-core/src/kernel_registry_test.ts](tfjs-core/src/kernel_registry_test.ts)
- [tfjs-core/src/ops/ops.ts](tfjs-core/src/ops/ops.ts)
- [tfjs-core/src/ops/square.ts](tfjs-core/src/ops/square.ts)
- [tfjs-core/src/profiler.ts](tfjs-core/src/profiler.ts)
- [tfjs-core/src/profiler_test.ts](tfjs-core/src/profiler_test.ts)
- [tfjs-core/src/public/chained_ops/register_all_chained_ops.ts](tfjs-core/src/public/chained_ops/register_all_chained_ops.ts)
- [tfjs-core/src/public/chained_ops/register_all_chained_ops_test.ts](tfjs-core/src/public/chained_ops/register_all_chained_ops_test.ts)
- [tfjs-core/src/register_all_gradients.ts](tfjs-core/src/register_all_gradients.ts)
- [tfjs-core/src/tape.ts](tfjs-core/src/tape.ts)
- [tfjs-core/src/tape_test.ts](tfjs-core/src/tape_test.ts)
- [tfjs-core/src/tensor.ts](tfjs-core/src/tensor.ts)
- [tfjs-core/src/test_async_backends.ts](tfjs-core/src/test_async_backends.ts)
- [tfjs-node/python/int64_model.py](tfjs-node/python/int64_model.py)
- [tfjs-node/python/unint8_model.py](tfjs-node/python/unint8_model.py)
- [tfjs-node/src/run_tests.ts](tfjs-node/src/run_tests.ts)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used across the TensorFlow.js monorepo. It serves as a reference for onboarding engineers to navigate the relationship between high-level machine learning concepts and their specific implementations in the codebase.

## Backend Terminology

Backends are responsible for executing the actual math for kernels. Each backend implements the `KernelBackend` interface [tfjs-backend-webgpu/src/backend_webgpu.ts:99-100]().

| Term | Definition |
| :--- | :--- |
| **CPU Backend** | A pure JavaScript implementation of ops, used as a fallback or for environments without GPU/WASM support [README.md:47-47](). |
| **WebGL Backend** | A browser-based backend that uses GPGPU techniques to execute kernels via GLSL shaders [tfjs-backend-webgl/src/backend_webgl.ts:144-173](). |
| **WASM Backend** | A WebAssembly-based backend that uses XNNPACK for optimized CPU execution [tfjs-backend-wasm/src/setup_test.ts:49-50](). |
| **WebGPU Backend** | The modern browser GPU backend utilizing the WebGPU API for compute shaders [tfjs-backend-webgpu/src/backend_webgpu.ts:136-170](). |
| **tfjs-node** | A backend for Node.js that binds to the TensorFlow C++ library for native performance [README.md:51-51](). |

### Backend Logic Flow
The following diagram illustrates how the `Engine` interacts with specific `KernelBackend` implementations.

**Backend Dispatch Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserOp["User calls tf.add(a, b)"]
    end

    subgraph "Code Entity Space"
        Engine["engine.ts: runKernel()"]
        Registry["kernel_registry.ts: getKernel()"]
        WGPU["backend_webgpu.ts: WebGPUBackend"]
        WGL["backend_webgl.ts: MathBackendWebGL"]
        CPU["backend_cpu.ts: MathBackendCPU"]
    end

    UserOp --> Engine
    Engine --> Registry
    Registry -- "Backend-specific implementation" --> WGPU
    Registry -- "Backend-specific implementation" --> WGL
    Registry -- "Backend-specific implementation" --> CPU
```
Sources: [tfjs-core/src/engine.ts:1-50](), [tfjs-core/src/kernel_registry.ts:1-30](), [tfjs-backend-webgpu/src/backend_webgpu.ts:99-105]()

---

## Kernel and Op Concepts

TensorFlow.js separates the public API (`Op`) from the platform-specific implementation (`Kernel`).

*   **Op (Operation):** A user-facing function (e.g., `tf.add`, `tf.matMul`) defined in `@tensorflow/tfjs-core` [tfjs-core/src/ops/ops.ts:19-30]().
*   **Kernel:** The backend-specific implementation of an Op. Kernels are registered in a global registry using `registerKernel` [tfjs-backend-wasm/src/register_all_kernels.ts:20-20]().
*   **KernelConfig:** An object defining the kernel name, backend name, and the implementation function [tfjs-backend-wasm/src/register_all_kernels.ts:22-40]().
*   **Fused Ops:** Specialized kernels that combine multiple operations (e.g., `_FusedMatMul` combines MatMul, BiasAdd, and Activation) into a single execution step to reduce memory bandwidth [tfjs-backend-wasm/src/register_all_kernels.ts:22-22]().
*   **GPGPUContext:** A wrapper around the WebGL context used to manage textures and shader programs [tfjs-backend-webgl/src/backend_webgl.ts:30-32]().

**Op to Kernel Mapping**
```mermaid
graph LR
    subgraph "Public API"
        AddOp["ops/add.ts: add()"]
    end

    subgraph "Kernel Registry"
        KernelName["kernel_names.ts: Add"]
    end

    subgraph "Implementations"
        WasmAdd["kernels/Add.ts (WASM)"]
        WebGPUAdd["kernels/Add.ts (WebGPU)"]
        WebGLAdd["kernels/Add.ts (WebGL)"]
    end

    AddOp --> KernelName
    KernelName --> WasmAdd
    KernelName --> WebGPUAdd
    KernelName --> WebGLAdd
```
Sources: [tfjs-core/src/kernel_names.ts:36-37](), [tfjs-backend-wasm/src/register_all_kernels.ts:26-26](), [tfjs-backend-webgl/src/register_all_kernels.ts:1-20]()

---

## Data Management

*   **DataId:** A unique, opaque identifier for a piece of data stored in a backend [tfjs-backend-webgpu/src/backend_webgpu.ts:49-49]().
*   **DataStorage:** A class used by backends to map `DataId` to physical storage (like `GPUBuffer` or `TypedArray`) [tfjs-backend-webgpu/src/backend_webgpu.ts:104-104]().
*   **TensorInfo:** A lightweight object containing a tensor's `dataId`, `shape`, and `dtype`. This is passed between kernels instead of the full `Tensor` object [tfjs-core/src/kernel_names.ts:24-24]().
*   **Ref Count:** A mechanism to track how many `Tensor` objects point to the same `DataId` to manage memory disposal [tfjs-backend-webgpu/src/backend_webgpu.ts:38-38]().

---

## Model Formats and Conversion

*   **SavedModel:** The standard TensorFlow serialization format. The `tfjs-converter` translates this into a web-friendly format [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:15-15]().
*   **GraphModel:** A model format that represents a fixed computation graph, optimized for inference [README.md:37-38]().
*   **LayersModel:** A Keras-compatible model format that allows for building, training, and fine-tuning [README.md:31-33]().
*   **Grappler:** TensorFlow's graph optimization tool used during conversion to perform constant folding and op remapping [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:86-93]().
*   **Weight Manifest:** A JSON file describing the weights of a model, including their shapes, dtypes, and the binary files where the data is stored [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:54-54]().

---

## Build System Jargon

*   **Bazel:** The primary build system used for testing and large-scale compilation [package.json:82-84]().
*   **Buildifier:** A tool for formatting and linting Bazel `BUILD` and `.bzl` files [package.json:101-101]().
*   **Karma:** The test runner used for executing browser-based tests across different backends [package.json:48-56]().
*   **Yarn Workspaces:** The mechanism used to manage multiple packages (core, layers, backends) within the single `tfjs` repository [package.json:85-86]().
*   **Clang-format:** Used for maintaining a consistent code style in C++ files (primarily in WASM and Node backends) [package.json:36-36]().

Sources: [package.json:1-115](), [tfjs-backend-webgpu/src/backend_webgpu.ts:20-61](), [tfjs-backend-webgl/src/backend_webgl.ts:22-69](), [tfjs-core/src/kernel_names.ts:1-200]().