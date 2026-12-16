# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [GALLERY.md](GALLERY.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cloudbuild-release.yml](cloudbuild-release.yml)
- [cloudbuild.yml](cloudbuild.yml)
- [e2e/cloudbuild.yml](e2e/cloudbuild.yml)
- [package.json](package.json)
- [scripts/publish-npm.sh](scripts/publish-npm.sh)
- [scripts/run-build.sh](scripts/run-build.sh)
- [tfjs-backend-cpu/README.md](tfjs-backend-cpu/README.md)
- [tfjs-backend-webgl/README.md](tfjs-backend-webgl/README.md)
- [tfjs-core/README.md](tfjs-core/README.md)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This document provides a comprehensive technical overview of TensorFlow.js, an open-source hardware-accelerated JavaScript library for training and deploying machine learning models. It explains the core architecture, component relationships, and execution models of the codebase.

## Purpose and Scope

TensorFlow.js enables machine learning capabilities in JavaScript environments, including browsers, Node.js, and mobile platforms. The library supports:

1. Development of ML models from scratch using low-level or high-level APIs
2. Execution of pre-existing TensorFlow and Keras models
3. Transfer learning and model retraining using client-side data
4. Hardware acceleration across different platforms

For specific implementation details of backends, see [Core Architecture](#2), and for model conversion details, see [Model Conversion and Loading](#4).

Sources: [README.md:1-21]()

---

## Core Architecture

TensorFlow.js is structured as a modular system with a layered architecture centered around a core API and multiple backend implementations. The repository is a monorepo that hosts diverse packages, categorized broadly into core APIs, backends, high-level APIs, platform adapters, and specialized tools.

### TensorFlow.js Ecosystem Architecture

```mermaid
graph TB
    subgraph "Core Library"
        CORE["tfjs-core<br/>Fundamental APIs & Operations"]
    end
    
    subgraph "Backend Implementations"
        CPU["tfjs-backend-cpu<br/>Pure JavaScript"]
        WEBGL["tfjs-backend-webgl<br/>GPU via WebGL"]
        WEBGPU["tfjs-backend-webgpu<br/>Modern GPU via WebGPU"]
        WASM["tfjs-backend-wasm<br/>WebAssembly Performance"]
    end
    
    subgraph "High-Level APIs"
        LAYERS["tfjs-layers<br/>Keras-like Model Building"]
        DATA["tfjs-data<br/>Data Pipeline & Loading"]
        VIS["tfjs-vis<br/>Visualization Tools"]
    end
    
    subgraph "Platform Adapters"
        NODE["tfjs-node<br/>Node.js with Native TF"]
        NODEGPU["tfjs-node-gpu<br/>Node.js with GPU"]
        RN["tfjs-react-native<br/>React Native Support"]
    end
    
    subgraph "Specialized Tools"
        CONVERTER["tfjs-converter<br/>Model Import/Export"]
        AUTOML["tfjs-automl<br/>AutoML Integration"]
        TFDF["tfjs-tfdf<br/>Decision Forests"]
        TFLITE["tfjs-tflite<br/>TensorFlow Lite"]
    end
    
    subgraph "Union Package"
        TFJS["tfjs<br/>Complete Bundle"]
    end
    
    CORE --> CPU
    CORE --> WEBGL  
    CORE --> WEBGPU
    CORE --> WASM
    
    CORE --> LAYERS
    CORE --> DATA
    CORE --> VIS
    
    TFJS --> CORE
    TFJS --> CPU
    TFJS --> WEBGL
    TFJS --> LAYERS
    TFJS --> DATA
    
    NODE --> TFJS
    NODEGPU --> TFJS
    RN --> TFJS
    
    CONVERTER --> CORE
```

This modular architecture allows users to choose specific packages for their use cases, optimizing for bundle size and platform compatibility.

Sources: [README.md:23-56](), [DEVELOPMENT.md:3-29]()

---

## Package Structure

TensorFlow.js is organized as a monorepo containing specialized NPM packages for various components:

| Package               | Purpose                                        | Key Components & Notes                              |
|-----------------------|------------------------------------------------|----------------------------------------------------|
| `tfjs-core`           | Core tensor operations and base API            | Implements tensors, low-level ops, & engine        |
| `tfjs-layers`         | Keras-inspired layers API                       | Layers, models, training APIs                       |
| `tfjs-data`           | Data loading and preprocessing                   | Datasets and input pipelines                        |
| `tfjs-converter`      | Model import/export tools                         | Convert TF SavedModel and Keras to TFJS formats    |
| `tfjs-backend-cpu`    | Pure JavaScript backend                          | CPU execution of kernels                             |
| `tfjs-backend-webgl`  | WebGL GPU accelerated backend                    | GPU execution using WebGL shaders                   |
| `tfjs-backend-wasm`   | WebAssembly backend                              | WASM-compiled kernels for performance               |
| `tfjs-backend-webgpu` | WebGPU backend                                   | Modern GPU backend using WebGPU                      |
| `tfjs-node`           | Node.js platform with TensorFlow C++ binding    | Leverages native TensorFlow backend                  |
| `tfjs-node-gpu`       | Node.js GPU backend                              | GPU-enabled Node.js backend                           |
| `tfjs-react-native`   | React Native support                             | Adapts TFJS to mobile platforms via `expo-gl`       |
| `tfjs-tfdf`           | TensorFlow Decision Forests                      | Specialized ML forests in the browser                |
| `tfjs-tflite`         | TensorFlow Lite support                          | Running TFLite models on the web                      |
| `tfjs-automl`         | AutoML Edge model APIs                           | Load/run AutoML-generated models                      |
| `tfjs-vis`            | Visualization tools                              | In-browser model metrics and data visualizations     |
| `tfjs`                | Union package                                   | Bundled package exporting all core features          |

This design guides users to import only what is necessary for their application, improving modularity and minimizing bundle size.

Sources: [README.md:29-56](), [DEVELOPMENT.md:3-29](), [package.json:1-111]()

---

## Kernel Registration and Backend Operation Execution

TensorFlow.js uses a kernel registration system to execute operations on the appropriate backend. The system provides an abstraction that decouples operation definitions from backend implementations.

### Operation Execution Workflow

```mermaid
flowchart TD
    subgraph "Operation Execution Flow"
        client_code["Client Code (e.g., `tf.matMul(a, b)`)"]
        op_executor["OpExecutor"]
        kernel_registry["KernelRegistry"]
        dispatch["BackendDispatcher"]
        
        subgraph "Backend Implementations"
            cpu_kernels["CPU Kernels (`MathBackendCPU`)"]
            webgl_kernels["WebGL Kernels (`MathBackendWebGL`)"]
            wasm_kernels["WASM Kernels (`MathBackendWasm`)"]
            webgpu_kernels["WebGPU Kernels (`MathBackendWebGPU`)"]
            node_kernels["Node Kernels (`NodeJSKernelBackend`)"]
        end
        
        tensor_tracker["TensorTracker (Memory Management)"]
    end
    
    client_code --> op_executor
    op_executor --> kernel_registry
    kernel_registry --> dispatch
    dispatch --> cpu_kernels
    dispatch --> webgl_kernels
    dispatch --> wasm_kernels
    dispatch --> webgpu_kernels
    dispatch --> node_kernels
    
    op_executor --> tensor_tracker
```

When an operation is invoked by user code, it passes through the `OpExecutor` which consults the `KernelRegistry` to select and invoke the correct kernel for the active backend. This design ensures backend-agnostic APIs and permits flexible backend switching.

Sources: [README.md:170-172]()

---

## Model Loading and Conversion Process

TensorFlow.js supports loading pretrained models from TensorFlow and Keras formats using the `tfjs-converter` package. Models are typically converted into JSON-based format suitable for efficient loading and execution in JavaScript environments.

### Model Conversion and Loading Pipeline

```mermaid
flowchart LR
    subgraph "External Model Formats"
        tf_saved_model["TensorFlow SavedModel"]
        keras_model["Keras H5 Model"]
    end
    
    subgraph "Conversion Pipeline (Python)"
        py_converter["Python Conversion Tools"]
        graph_optimizer["GraphOptimizer"]
        weight_processor["WeightProcessor"]
    end
    
    subgraph "TensorFlow.js Model Formats"
        graph_model["GraphModel (model.json + .bin files)"]
        layers_model["LayersModel (Config + Weights)"]
    end
    
    subgraph "JavaScript Loading"
        tf_loadGraphModel["`tf.loadGraphModel()`"]
        tf_loadLayersModel["`tf.loadLayersModel()`"]
    end
    
    tf_saved_model --> py_converter
    keras_model --> py_converter
    py_converter --> graph_optimizer
    graph_optimizer --> weight_processor
    weight_processor --> graph_model
    weight_processor --> layers_model
    
    graph_model --> tf_loadGraphModel
    layers_model --> tf_loadLayersModel
```

This pipeline transforms TensorFlow SavedModels and Keras models into optimized formats that run efficiently in JS, enabling both inference and retraining in the browser or Node.js.

Sources: [README.md:164-168]()

---

## Usage Methods

TensorFlow.js can be integrated into projects primarily in two ways:

### Browser via Script Tag

Including TensorFlow.js as a script tag loads the library as a global `tf` object:

```html
<script src="https://cdn.jsdelivr.net/npm/@tensorflow/tfjs/dist/tf.min.js"></script>
```

This approach allows quick use of the library without build tooling.

### NPM Installation

For modern JavaScript projects with bundlers or Node.js runtimes, install via npm:

```bash
npm install @tensorflow/tfjs       # Core API and default backend
npm install @tensorflow/tfjs-node  # Node.js with native TensorFlow binding
```

Example usage:

```js
import * as tf from '@tensorflow/tfjs';

// Create a simple linear regression model
const model = tf.sequential();
model.add(tf.layers.dense({units: 1, inputShape: [1]}));
model.compile({loss: 'meanSquaredError', optimizer: 'sgd'});

const xs = tf.tensor2d([1,2,3,4], [4,1]);
const ys = tf.tensor2d([1,3,5,7], [4,1]);

model.fit(xs, ys).then(() => {
  model.predict(tf.tensor2d([5], [1,1])).print();
});
```

Sources: [README.md:80-158]()

---

## Build and Release System

The TensorFlow.js repository employs a robust build and release system integrating Bazel, Yarn, and custom scripts.

### Build and Release Workflow

```mermaid
flowchart TD
    development["Code Development"]
    bazel_build["Bazel Build System"]
    bundling["Bundler (Webpack/Rollup)"]
    tests["Unit & Integration Tests"]
    version_mgmt["Versioning & Changelog Scripts"]
    npm_publish["Package Publishing (NPM)"]
    
    development --> bazel_build
    bazel_build --> bundling
    bundling --> tests
    tests --> version_mgmt
    version_mgmt --> npm_publish
```

Key scripts and tasks are orchestrated via Yarn commands as defined in `package.json`, including building packages, running tests, generating release notes, and publishing to NPM.

The `scripts/publish-npm.sh` shell script handles the publishing of individual packages after verifying repository state and running builds.

Sources: [package.json:80-103](), [scripts/publish-npm.sh:17-72]()

---

## Performance Benchmarks

TensorFlow.js offers specialized benchmark tools to evaluate model and kernel execution performance:

1. **Local Benchmark Tool:** A browser-based utility to measure execution speed and memory on a local device across backends like CPU, WebGL, and WASM.
2. **Multi-Device Benchmark Tool:** Runs tests remotely on a variety of devices to collect performance data using BrowserStack.

These benchmarks inform developers about backend performance characteristics relevant to their deployment environments.

Sources: [README.md:73-76]()

---

This overview provides a foundational understanding of the TensorFlow.js codebase architecture, package organization, and core concepts. For detailed information about each topic introduced here, refer to corresponding child pages such as [Packages and Components](#1.1) and [Core Architecture](#2).

Sources summary:  
[README.md:1-172](), [DEVELOPMENT.md:3-29](), [package.json:1-111,80-103](), [scripts/publish-npm.sh:17-72]()

---

# Page: Packages and Components

# Packages and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-backend-cpu/package.json](tfjs-backend-cpu/package.json)
- [tfjs-backend-cpu/yarn.lock](tfjs-backend-cpu/yarn.lock)
- [tfjs-backend-wasm/package.json](tfjs-backend-wasm/package.json)
- [tfjs-backend-wasm/src/version.ts](tfjs-backend-wasm/src/version.ts)
- [tfjs-backend-wasm/yarn.lock](tfjs-backend-wasm/yarn.lock)
- [tfjs-backend-webgl/package.json](tfjs-backend-webgl/package.json)
- [tfjs-backend-webgl/src/BUILD.bazel](tfjs-backend-webgl/src/BUILD.bazel)
- [tfjs-backend-webgl/yarn.lock](tfjs-backend-webgl/yarn.lock)
- [tfjs-backend-webgpu/.npmignore](tfjs-backend-webgpu/.npmignore)
- [tfjs-backend-webgpu/.npmrc](tfjs-backend-webgpu/.npmrc)
- [tfjs-backend-webgpu/README.md](tfjs-backend-webgpu/README.md)
- [tfjs-backend-webgpu/benchmarks/config.js](tfjs-backend-webgpu/benchmarks/config.js)
- [tfjs-backend-webgpu/benchmarks/index.html](tfjs-backend-webgpu/benchmarks/index.html)
- [tfjs-backend-webgpu/benchmarks/main.css](tfjs-backend-webgpu/benchmarks/main.css)
- [tfjs-backend-webgpu/benchmarks/main.js](tfjs-backend-webgpu/benchmarks/main.js)
- [tfjs-backend-webgpu/benchmarks/util.js](tfjs-backend-webgpu/benchmarks/util.js)
- [tfjs-backend-webgpu/karma.conf.js](tfjs-backend-webgpu/karma.conf.js)
- [tfjs-backend-webgpu/package.json](tfjs-backend-webgpu/package.json)
- [tfjs-backend-webgpu/rollup.config.js](tfjs-backend-webgpu/rollup.config.js)
- [tfjs-backend-webgpu/scripts/build-npm.sh](tfjs-backend-webgpu/scripts/build-npm.sh)
- [tfjs-backend-webgpu/scripts/publish-npm.sh](tfjs-backend-webgpu/scripts/publish-npm.sh)
- [tfjs-backend-webgpu/src/index.ts](tfjs-backend-webgpu/src/index.ts)
- [tfjs-backend-webgpu/tsconfig.json](tfjs-backend-webgpu/tsconfig.json)
- [tfjs-backend-webgpu/tsconfig.test.json](tfjs-backend-webgpu/tsconfig.test.json)
- [tfjs-backend-webgpu/yarn.lock](tfjs-backend-webgpu/yarn.lock)
- [tfjs-converter/package.json](tfjs-converter/package.json)
- [tfjs-converter/python/tensorflowjs/version.py](tfjs-converter/python/tensorflowjs/version.py)
- [tfjs-converter/src/version.ts](tfjs-converter/src/version.ts)
- [tfjs-converter/yarn.lock](tfjs-converter/yarn.lock)
- [tfjs-core/package.json](tfjs-core/package.json)
- [tfjs-core/src/index.ts](tfjs-core/src/index.ts)
- [tfjs-core/src/model_types.ts](tfjs-core/src/model_types.ts)
- [tfjs-core/src/tensor_types.ts](tfjs-core/src/tensor_types.ts)
- [tfjs-core/src/version.ts](tfjs-core/src/version.ts)
- [tfjs-core/yarn.lock](tfjs-core/yarn.lock)
- [tfjs-data/package.json](tfjs-data/package.json)
- [tfjs-data/src/version.ts](tfjs-data/src/version.ts)
- [tfjs-data/yarn.lock](tfjs-data/yarn.lock)
- [tfjs-layers/package.json](tfjs-layers/package.json)
- [tfjs-layers/src/version.ts](tfjs-layers/src/version.ts)
- [tfjs-layers/yarn.lock](tfjs-layers/yarn.lock)
- [tfjs-node-gpu/test_objects/saved_model/uint8_multiply/saved_model.pb](tfjs-node-gpu/test_objects/saved_model/uint8_multiply/saved_model.pb)
- [tfjs-node-gpu/test_objects/saved_model/uint8_multiply/variables/variables.data-00000-of-00001](tfjs-node-gpu/test_objects/saved_model/uint8_multiply/variables/variables.data-00000-of-00001)
- [tfjs-node-gpu/test_objects/saved_model/uint8_multiply/variables/variables.index](tfjs-node-gpu/test_objects/saved_model/uint8_multiply/variables/variables.index)
- [tfjs-node/test_objects/saved_model/uint8_multiply/saved_model.pb](tfjs-node/test_objects/saved_model/uint8_multiply/saved_model.pb)
- [tfjs-node/test_objects/saved_model/uint8_multiply/variables/variables.data-00000-of-00001](tfjs-node/test_objects/saved_model/uint8_multiply/variables/variables.data-00000-of-00001)

</details>



This document provides a comprehensive overview of the TensorFlow.js package ecosystem, including core packages, backend implementations, high-level APIs, platform extensions, and model conversion tools. It explains the modular design that enables TensorFlow.js to operate efficiently on diverse platforms such as web browsers, Node.js, and mobile environments.

For detailed backend architecture and platform-specific implementations, see [Core Architecture](#2). For build system and release mechanics, see [Build and Release System](#6).

---

## Package Architecture Overview

The architecture of TensorFlow.js is modular and layered. At its foundation is the core package responsible for tensor operations and engine management. Various backends provide implementations for different hardware environments, enabling computation on CPUs, WebGL GPUs, WebGPU devices, and WebAssembly runtimes. High-level APIs build on top of the core and backends to provide model building, data handling, and visualization. Platform extensions and specialized tools extend functionality for Node.js, React Native, and model conversion.

```mermaid
graph TB
    subgraph "Foundation"
        CORE["@tensorflow/tfjs-core<br/>Core tensor ops & engine"]
    end
    
    subgraph "Backend Implementations"
        CPU["@tensorflow/tfjs-backend-cpu<br/>CPUBackend: JS kernels"]
        WEBGL["@tensorflow/tfjs-backend-webgl<br/>WebGLBackend: GLSL shaders"]
        WEBGPU["@tensorflow/tfjs-backend-webgpu<br/>WebGPUBackend: WGSL shaders"]
        WASM["@tensorflow/tfjs-backend-wasm<br/>WasmBackend: WebAssembly kernels"]
    end
    
    subgraph "High-Level APIs"
        LAYERS["@tensorflow/tfjs-layers<br/>Keras-compatible layers"]
        DATA["@tensorflow/tfjs-data<br/>Data pipeline utilities"]
        VIS["@tensorflow/tfjs-vis<br/>Visualization tools"]
    end
    
    subgraph "Platform Extensions"
        NODE["@tensorflow/tfjs-node<br/>Node.js native bindings"]
        NODEGPU["@tensorflow/tfjs-node-gpu<br/>Node.js GPU support"]
        RN["@tensorflow/tfjs-react-native<br/>React Native adapter"]
    end
    
    subgraph "Specialized Tools"
        CONVERTER["@tensorflow/tfjs-converter<br/>Model conversion & loading"]
        AUTOML["@tensorflow/tfjs-automl<br/>AutoML tools"]
        TFLITE["@tensorflow/tfjs-tflite<br/>TensorFlow Lite support"]
    end
    
    subgraph "Union Package"
        TFJS["@tensorflow/tfjs<br/>Browser bundle with defaults"]
    end
    
    CORE --> CPU
    CORE --> WEBGL
    CORE --> WEBGPU
    CORE --> WASM
    
    CORE --> LAYERS
    CORE --> DATA
    CORE --> VIS
    
    TFJS --> CORE
    TFJS --> CPU
    TFJS --> WEBGL
    TFJS --> LAYERS
    TFJS --> DATA
    
    NODE --> TFJS
    NODEGPU --> TFJS
    RN --> TFJS
    
    CONVERTER --> CORE
```

**Summary:** TensorFlow.js packages are organized into foundation (core), backends, high-level APIs, platform-specific extensions, and specialized tools. The union package aggregates core and common components for browser use.

Sources: [tfjs-core/package.json:1-77](), [tfjs-layers/package.json:1-43](), [tfjs-backend-webgl/package.json:1-48](), [tfjs-backend-wasm/package.json:1-50](), [tfjs-backend-webgpu/package.json:1-48](), [tfjs-converter/package.json:1-56](), [tfjs-data/package.json:1-49]()

---

## Core Foundation Packages

### @tensorflow/tfjs-core

The core package is the foundational layer for TensorFlow.js. It provides fundamental tensor data structures, mathematical and logical operations, and the execution engine that drives operation dispatch and memory management.

#### Key Components

- **Tensor class hierarchy:** Represents multidimensional arrays with dtype and shape metadata.
- **Engine:** Manages state, backend registration, kernel execution, and memory lifecycle.
- **Kernel registration system:** Kernels (operation implementations) are registered and dispatched via backend interfaces.
- **Memory management:** Tensor allocation, disposal, and tracking.
- **Graph execution support:** Facilitates deferred execution and model graphs.
- **Type definitions and core APIs**

#### Entry Points

- `dist/tf-core.node.js` - Node.js entry
- `dist/tf-core.min.js` - Minified browser bundle
- `dist/index.js` - ES module entry

```typescript
// Example of Engine singleton usage for kernel dispatch
import {Engine} from './engine';
Engine.runKernel('Relu', {inputs: {x: tensor}}, backend);
```

Sources: [tfjs-core/package.json:1-77](), [tfjs-core/src/index.ts:10-32]()

---

### @tensorflow/tfjs

The main union package for browser usage bundles the core, CPU and WebGL backends, high-level layers API, data utilities, and model converters into a single convenient package.

#### Included Packages

- `@tensorflow/tfjs-core`
- `@tensorflow/tfjs-backend-cpu`
- `@tensorflow/tfjs-backend-webgl`
- `@tensorflow/tfjs-layers`
- `@tensorflow/tfjs-data`
- `@tensorflow/tfjs-converter`

#### Distribution Formats

- `dist/tf.node.js` - Node.js bundle
- `dist/tf.min.js` - Minified browser bundle
- `dist/index.js` - ES module

Sources: [tfjs/package.json:77-89](), [tfjs/src/version.ts:1-6]()

---

## Backend Implementation Packages

TensorFlow.js supports multiple backends that implement computational kernels targeting different hardware and execution environments. Each backend adheres to a common kernel interface defined in the core, enabling pluggable hardware acceleration.

```mermaid
graph LR
    subgraph "Backend Interface"
        KERNEL_REGISTRY["KernelRegistry<br/>Registers kernels"]
        BACKEND_INTERFACE["Backend Interface<br/>executes kernels"]
    end
    
    subgraph "CPU Backends"
        CPU_BACKEND["@tensorflow/tfjs-backend-cpu<br/>CPUBackend<br/>JS kernels"]
        WASM_BACKEND["@tensorflow/tfjs-backend-wasm<br/>WasmBackend<br/>C++ kernels compiled to Wasm"]
    end
    
    subgraph "GPU Backends"
        WEBGL_BACKEND["@tensorflow/tfjs-backend-webgl<br/>WebGLBackend<br/>GLSL shaders"]
        WEBGPU_BACKEND["@tensorflow/tfjs-backend-webgpu<br/>WebGPUBackend<br/>WGSL compute shaders"]
    end
    
    subgraph "Native Backends"
        NODE_BACKEND["@tensorflow/tfjs-node<br/>NodeBackend<br/>TensorFlow C++ API bindings"]
        NODEGPU_BACKEND["@tensorflow/tfjs-node-gpu<br/>NodeGPUBackend<br/>CUDA/OpenCL bindings"]
    end
    
    KERNEL_REGISTRY --> CPU_BACKEND
    KERNEL_REGISTRY --> WASM_BACKEND
    KERNEL_REGISTRY --> WEBGL_BACKEND
    KERNEL_REGISTRY --> WEBGPU_BACKEND
    KERNEL_REGISTRY --> NODE_BACKEND
    KERNEL_REGISTRY --> NODEGPU_BACKEND
    
    BACKEND_INTERFACE --> CPU_BACKEND
    BACKEND_INTERFACE --> WEBGL_BACKEND
    BACKEND_INTERFACE --> NODE_BACKEND
```

This modular backend design allows TensorFlow.js to automatically select the best available backend and fall back gracefully.

Sources: [tfjs-backend-cpu/package.json:1-56](), [tfjs-backend-webgl/package.json:1-48](), [tfjs-backend-wasm/package.json:1-50](), [tfjs-backend-webgpu/package.json:1-48]()

---

### @tensorflow/tfjs-backend-cpu

The CPU backend provides pure JavaScript implementations of kernels, making TensorFlow.js compatible with all JavaScript environments including browsers and Node.js without GPU or Wasm support.

#### Features

- Implements kernel functions in JS for maximum compatibility.
- Uses the `seedrandom` library for deterministic random number generation.
- Serves as the fallback backend when GPU or WASM acceleration is unavailable.
- Uses Bazel build system with configuration for distribution.

Sources: [tfjs-backend-cpu/package.json:20-32](), [tfjs-backend-cpu/yarn.lock:15-28]()

---

### @tensorflow/tfjs-backend-webgl

Provides GPU acceleration in browsers with WebGL 1.0 and 2.0 APIs, using GLSL shaders to perform parallel tensor computations.

#### Features

- Kernels execute as GPU-accelerated shaders.
- Uses textures to store tensor data on GPU.
- Integrates with CPU backend for fallback.
- Uses WebGL extensions for enhanced capabilities.
- Depends on `seedrandom` and WebGL typings.

Sources: [tfjs-backend-webgl/package.json:25-42](), [tfjs-backend-webgl/yarn.lock:10-51]()

---

### @tensorflow/tfjs-backend-wasm

Implements kernels via WebAssembly compiled from optimized C++ code for near-native CPU execution speeds in a safe web environment.

#### Design

- WebAssembly module loads and initializes C++ kernel implementations.
- Works alongside CPU backend for fallbacks.
- Uses `@tensorflow/tfjs-backend-cpu` as dependency.
- Employs Bazel build scripts and tests with configurations for browser and Node.js.

Sources: [tfjs-backend-wasm/package.json:1-50](), [tfjs-backend-wasm/yarn.lock:10-60]()

---

### @tensorflow/tfjs-backend-webgpu

Experimental backend targeting modern WebGPU API providing high-performance GPU compute on supported platforms (e.g., recent browsers, native GPU chips).

#### Implementation Highlights

- Kernels leverage WGSL (WebGPU Shading Language) compute shaders.
- Backend class encapsulates GPU device/context setup and dispatch.
- Depends on `@tensorflow/tfjs-backend-cpu` for fallback and core.
- Uses Bazel and Yarn for build orchestration and testing.
- Still in alpha release status, under active development.

Sources: [tfjs-backend-webgpu/package.json:1-48](), [tfjs-backend-webgpu/yarn.lock:1-60]()

---

### @tensorflow/tfjs-node and @tensorflow/tfjs-node-gpu

Node.js native backends provide bindings to the TensorFlow C++ library delivering very high performance on CPU and GPU (CUDA/OpenCL) by leveraging native TensorFlow binaries.

#### Features

- Bind to TensorFlow C++ API via native Node.js addons.
- Provide nearly full API compatibility with browser packages.
- Precompiled binaries managed via `@mapbox/node-pre-gyp`.
- Separate packages for CPU and GPU variants.
- Include Google Cloud Build configuration scripts for continuous integration and binary generation.

Sources: [tfjs-node/package.json:1-96](), [tfjs-node-gpu/package.json:1-90](), [tfjs-node/cloudbuild.yml:1-70](), [tfjs-node-gpu/cloudbuild.yml:1-78]()

---

## High-Level API Packages

### @tensorflow/tfjs-layers

Provides a Keras-style, high-level model building API with layers, model compilation, training loops, and serialization.

#### Key Features

- Layer compositional API compatible with Python Keras.
- Support model training and evaluation.
- Model saving and loading.
- Training callbacks interface.
- Multiple test targets for WebGL variants.
- Consistent Bazel build pipeline.

Sources: [tfjs-layers/package.json:1-43]()

---

### @tensorflow/tfjs-data

Implements a flexible data pipeline API for asynchronous loading, transformation, and batching of datasets to feed TensorFlow.js models.

#### Capabilities

- Dataset creation from in-memory arrays, files, streams, HTTP sources.
- Dataset transformation functions like map, batch, shuffle.
- Integration with Node.js fetch and string decoding utilities.
- Designed for efficient streaming and processing.

Sources: [tfjs-data/package.json:1-49](), [tfjs-data/yarn.lock:10-65]()

---

### @tensorflow/tfjs-converter

Handles importing and converting models from TensorFlow SavedModel, Keras HDF5, and TensorFlow.js native formats (GraphModel, LayersModel).

#### Features

- Support for model loading and format conversion.
- Includes Python conversion tools and CLI utilities for model inspection.
- Use of Protocol Buffers parsing to handle SavedModel.
- Conversion pipeline exposes both synchronous and asynchronous APIs.

Sources: [tfjs-converter/package.json:1-56](), [tfjs-converter/yarn.lock:10-80]()

---

## Package Dependency Management

TensorFlow.js uses a monorepo with Yarn workspaces and local linking to handle dependencies between packages cleanly. The `link-package` folder hosts cross-package dependencies to ensure consistent resolution.

```mermaid
graph TB
    subgraph "Monorepo Structure"
        ROOT["tfjs/<br/>root workspace"]
        LINK_PKG["link-package/<br/>dependency coordination"]
    end
    
    subgraph "Package Link Targets"
        CORE_LINK["link-package/node_modules/<br/>@tensorflow/tfjs-core"]
        CPU_LINK["link-package/node_modules/<br/>@tensorflow/tfjs-backend-cpu"]
        WEBGL_LINK["link-package/node_modules/<br/>@tensorflow/tfjs-backend-webgl"]
        LAYERS_LINK["link-package/node_modules/<br/>@tensorflow/tfjs-layers"]
    end
    
    subgraph "Consumers"
        TFJS_MAIN["tfjs/package.json<br/>uses linked deps"]
        NODE_PKG["tfjs-node/package.json<br/>uses linked deps"]
        LAYERS_PKG["tfjs-layers/package.json<br/>peers on tfjs-core"]
    end
    
    ROOT --> LINK_PKG
    LINK_PKG --> CORE_LINK
    LINK_PKG --> CPU_LINK
    LINK_PKG --> WEBGL_LINK
    LINK_PKG --> LAYERS_LINK
    
    CORE_LINK --> TFJS_MAIN
    CORE_LINK --> NODE_PKG
    CORE_LINK --> LAYERS_PKG
    
    CPU_LINK --> TFJS_MAIN
    WEBGL_LINK --> TFJS_MAIN
    LAYERS_LINK --> TFJS_MAIN
```

This linking strategy ensures local development changes propagate correctly and that packages can be tested cohesively.

Sources: [tfjs/package.json:77-83](), [tfjs-layers/package.json:40-42](), [tfjs-converter/package.json:18-20]()

---

## Version Management and Release Coordination

All packages in the TensorFlow.js monorepo maintain synchronized versioning through automated scripts.

Each package includes a `version.ts` (or equivalent) file that gets updated during the release process to reflect the current version, ensuring consistency across releases.

| Package           | Version File Location                 |
|-------------------|-------------------------------------|
| tfjs-core         | [tfjs-core/src/version.ts:4]()      |
| tfjs              | [tfjs/src/version.ts:4]()           |
| tfjs-data         | [tfjs-data/src/version.ts:4]()      |
| tfjs-node         | [tfjs-node/src/version.ts:4]()      |
| tfjs-layers       | [tfjs-layers/src/version.ts:4]()    |
| tfjs-converter    | [tfjs-converter/src/version.ts:4]() |

Python-based conversion tools maintain their own version file:

- [tfjs-converter/python/tensorflowjs/version.py:4]()

Sources: [tfjs-core/src/version.ts:1-6](), [tfjs/src/version.ts:1-6](), [tfjs-converter/python/tensorflowjs/version.py:1-5]()

---

## Build System Integration

TensorFlow.js packages employ a hybrid build system:

- **Bazel:** Used for core packages and backends such as `tfjs-core`, `tfjs-backend-webgl`, `tfjs-backend-cpu`, `tfjs-layers`, `tfjs-data`, and `tfjs-converter`.
- **npm/Yarn scripts:** Used for bundling and publishing, particularly for platform-specific packages.
- **Cloud Build:** Google Cloud Build configurations exist for `tfjs-node` and `tfjs-node-gpu` native builds.

```mermaid
graph LR
    Bazel["Bazel Build System"]
    NPM["npm/Yarn Scripts"]
    CloudBuild["Google Cloud Build"]

    Bazel --> CoreTFJS["@tensorflow/tfjs-core"]
    Bazel --> BackendWebGL["@tensorflow/tfjs-backend-webgl"]
    Bazel --> BackendCPU["@tensorflow/tfjs-backend-cpu"]
    Bazel --> Layers["@tensorflow/tfjs-layers"]
    Bazel --> Data["@tensorflow/tfjs-data"]
    Bazel --> Converter["@tensorflow/tfjs-converter"]

    NPM --> TFJSUnion["@tensorflow/tfjs (bundling & packaging)"]
    NPM --> TFJSNode["@tensorflow/tfjs-node"]
    NPM --> TFJSNodeGPU["@tensorflow/tfjs-node-gpu"]

    CloudBuild --> TFJSNode
    CloudBuild --> TFJSNodeGPU
```

Sources: [tfjs-core/package.json:27-30](), [tfjs-backend-webgl/package.json:26-27](), [tfjs-backend-cpu/package.json:27-32](), [tfjs-layers/package.json:24-26](), [tfjs-data/package.json:24-25](), [tfjs-converter/package.json:38-39](), [tfjs-node/cloudbuild.yml:1-70](), [tfjs-node-gpu/cloudbuild.yml:1-78]()

---

# Summary

This page has detailed the full TensorFlow.js package ecosystem and its modular components. The core provides fundamental tensor and kernel infrastructure. Multiple optimized backends target different hardware: CPU, WebGL GPU, WebGPU GPU, Wasm, and native Node.js. High-level APIs like layers and data simplify model building and data management. Auxiliary packages enable model conversion and platform-specific adaptations. The dependency management uses linking and Yarn workspaces to coordinate development, with a hybrid Bazel and npm build system ensuring robust, consistent releases.

Understanding these packages and their interdependencies is critical for contributing to or extending TensorFlow.js, or for optimizing deployments targeting specific hardware or platforms.

# End of Document

Sources: [tfjs-core/package.json:1-77](), [tfjs-layers/package.json:1-43](), [tfjs-backend-webgl/package.json:1-48](), [tfjs-backend-wasm/package.json:1-50](), [tfjs-backend-webgpu/package.json:1-48](), [tfjs-converter/package.json:1-56](), [tfjs-data/package.json:1-49](), [tfjs/package.json:77-89](), [tfjs-core/src/index.ts:10-32](), [tfjs/src/version.ts:1-6](), [tfjs-core/src/version.ts:1-6](), [tfjs-converter/python/tensorflowjs/version.py:1-5](), [tfjs-node/cloudbuild.yml:1-70](), [tfjs-node-gpu/cloudbuild.yml:1-78]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-backend-cpu/src/backend_cpu.ts](tfjs-backend-cpu/src/backend_cpu.ts)
- [tfjs-backend-cpu/src/base.ts](tfjs-backend-cpu/src/base.ts)
- [tfjs-backend-cpu/src/index.ts](tfjs-backend-cpu/src/index.ts)
- [tfjs-backend-cpu/src/register_all_kernels.ts](tfjs-backend-cpu/src/register_all_kernels.ts)
- [tfjs-backend-cpu/src/shared.ts](tfjs-backend-cpu/src/shared.ts)
- [tfjs-backend-webgl/src/backend_webgl.ts](tfjs-backend-webgl/src/backend_webgl.ts)
- [tfjs-backend-webgl/src/index.ts](tfjs-backend-webgl/src/index.ts)
- [tfjs-backend-webgl/src/kernel_utils/shared.ts](tfjs-backend-webgl/src/kernel_utils/shared.ts)
- [tfjs-backend-webgl/src/register_all_kernels.ts](tfjs-backend-webgl/src/register_all_kernels.ts)
- [tfjs-core/src/backends/backend.ts](tfjs-core/src/backends/backend.ts)
- [tfjs-core/src/backends/kernel_impls.ts](tfjs-core/src/backends/kernel_impls.ts)
- [tfjs-core/src/base.ts](tfjs-core/src/base.ts)
- [tfjs-core/src/base_side_effects.ts](tfjs-core/src/base_side_effects.ts)
- [tfjs-core/src/debug_mode_test.ts](tfjs-core/src/debug_mode_test.ts)
- [tfjs-core/src/engine.ts](tfjs-core/src/engine.ts)
- [tfjs-core/src/engine_test.ts](tfjs-core/src/engine_test.ts)
- [tfjs-core/src/kernel_names.ts](tfjs-core/src/kernel_names.ts)
- [tfjs-core/src/kernel_registry.ts](tfjs-core/src/kernel_registry.ts)
- [tfjs-core/src/kernel_registry_test.ts](tfjs-core/src/kernel_registry_test.ts)
- [tfjs-core/src/ops/ops.ts](tfjs-core/src/ops/ops.ts)
- [tfjs-core/src/ops/square.ts](tfjs-core/src/ops/square.ts)
- [tfjs-core/src/ops/tensor.ts](tfjs-core/src/ops/tensor.ts)
- [tfjs-core/src/ops/tensor_ops_util.ts](tfjs-core/src/ops/tensor_ops_util.ts)
- [tfjs-core/src/profiler.ts](tfjs-core/src/profiler.ts)
- [tfjs-core/src/profiler_test.ts](tfjs-core/src/profiler_test.ts)
- [tfjs-core/src/public/chained_ops/register_all_chained_ops.ts](tfjs-core/src/public/chained_ops/register_all_chained_ops.ts)
- [tfjs-core/src/public/chained_ops/register_all_chained_ops_test.ts](tfjs-core/src/public/chained_ops/register_all_chained_ops_test.ts)
- [tfjs-core/src/register_all_gradients.ts](tfjs-core/src/register_all_gradients.ts)
- [tfjs-core/src/tape.ts](tfjs-core/src/tape.ts)
- [tfjs-core/src/tape_test.ts](tfjs-core/src/tape_test.ts)
- [tfjs-core/src/tensor.ts](tfjs-core/src/tensor.ts)
- [tfjs-core/src/tensor_util_env.ts](tfjs-core/src/tensor_util_env.ts)
- [tfjs-core/src/test_async_backends.ts](tfjs-core/src/test_async_backends.ts)
- [tfjs-core/src/types.ts](tfjs-core/src/types.ts)
- [tfjs-node/src/run_tests.ts](tfjs-node/src/run_tests.ts)

</details>



This document covers the fundamental architectural components of TensorFlow.js that enable tensor operations across different execution backends. It focuses on the core execution engine, backend abstraction layer, tensor management system, and operation dispatch mechanisms that form the foundation of the entire TensorFlow.js ecosystem.

For information about specific backend implementations, see [WebGL Backend](#2.1), [WebGPU Backend](#2.2), [WebAssembly Backend](#2.3), and [Node.js Backends](#2.4). For high-level APIs built on top of this core architecture, see [High-Level APIs](#3).

---

## Core Engine and Execution Model

TensorFlow.js uses a centralized engine (`engine()`) that manages tensor lifecycle, operation dispatch, and backend selection. The engine abstracts away the complexity of different execution environments while providing a unified interface for tensor operations.

At a high level:

- **User Code** calls TensorFlow.js operations such as `tf.add()`, `tf.matMul()`.
- These operations delegate execution to the **Core Engine**, which controls:
  - Tensor tracking and lifecycle via `TensorTracker`
  - Operation dispatch through an `OpHandler`
  - Kernel lookups from the registry and backend invocation
- Backends execute low-level computations via their backend classes (e.g. `MathBackendWebGL`, `MathBackendCPU`).

```mermaid
graph TD
    subgraph "User Space"
        UserCode["User Application"]
        OpsAPI["tf.* Operations"]
    end
    
    subgraph "Core Engine"
        Engine["engine()"]
        TensorTracker["TensorTracker"]
        OpHandler["OpHandler"]
    end
    
    subgraph "Kernel System"
        KernelRegistry["KernelRegistry"]
        KernelBackend["KernelBackend"]
    end
    
    subgraph "Backend Implementations"
        MathBackendWebGL["MathBackendWebGL"]
        MathBackendCPU["MathBackendCPU"] 
        NodeJSKernelBackend["NodeJSKernelBackend"]
    end
    
    UserCode --> OpsAPI
    OpsAPI --> Engine
    Engine --> TensorTracker
    Engine --> OpHandler
    OpHandler --> KernelRegistry
    KernelRegistry --> KernelBackend
    KernelBackend --> MathBackendWebGL
    KernelBackend --> MathBackendCPU
    KernelBackend --> NodeJSKernelBackend
```

The engine tracks all tensor instances, manages reference counting, monitors memory usage, and coordinates kernel execution request routing to the selected backend. The core engine acts as the central coordinator of TensorFlow.js runtime.

**Sources:**  
[tfjs-core/src/tensor.ts:205-222](),  
[tfjs-core/src/engine.ts](),  
[tfjs-backend-webgl/src/backend_webgl.ts:104-173]()

---

## Backend Abstraction Layer

TensorFlow.js supports a modular, pluggable backend system that allows seamless usage of different compute platforms (GPU, CPU, etc.) through a common interface.

- The abstract class `KernelBackend` defines the required methods for all backends such as:  
  `write()`, `read()`, `readSync()`, `disposeData()`, `time()`, and `memory()`.
- Multiple backends extend `KernelBackend` to implement platform-specific logic:
  - **WebGL Backend (`MathBackendWebGL`)**: Uses WebGL context to run GPU-accelerated kernels via GLSL programs, managing GPU resources with `GPGPUContext` and `TextureManager`.
  - **CPU Backend (`MathBackendCPU`)**: Executes kernels on the CPU using typed arrays and JavaScript implementations.
  - **Node.js Backend (`NodeJSKernelBackend`)**: Provides native TensorFlow bindings for improved performance on server-side Node.js.

```mermaid
graph TB
    subgraph "Backend Interface"
        KernelBackend["KernelBackend (abstract)"]
        BackendMethods["write()<br/>read()<br/>readSync()<br/>disposeData()<br/>time()<br/>memory()"]
    end
    
    subgraph "WebGL Backend"
        MathBackendWebGL["MathBackendWebGL"]
        GPGPUContext["GPGPUContext"]
        TextureManager["TextureManager"]
        WebGLPrograms["WebGL GPU Programs"]
    end
    
    subgraph "CPU Backend"
        MathBackendCPU["MathBackendCPU"]
        CPUKernels["CPU Kernel Implementations"]
        DataStorage_CPU["DataStorage<TensorData>"]
    end
    
    subgraph "Node Backend"
        NodeJSKernelBackend["NodeJSKernelBackend"]
        TensorFlowBinding["TensorFlow C++ Binding"]
    end
    
    KernelBackend --> BackendMethods
    MathBackendWebGL --> KernelBackend
    MathBackendCPU --> KernelBackend  
    NodeJSKernelBackend --> KernelBackend
    
    MathBackendWebGL --> GPGPUContext
    MathBackendWebGL --> TextureManager
    MathBackendWebGL --> WebGLPrograms
    
    MathBackendCPU --> CPUKernels
    MathBackendCPU --> DataStorage_CPU
    
    NodeJSKernelBackend --> TensorFlowBinding
```

Each backend exposes kernel implementations optimized for their platform, and the engine dynamically routes operations to the selected backend. Backends are lazily initialized and can be switched using `tf.setBackend()`.

**Sources:**  
[tfjs-backend-webgl/src/backend_webgl.ts:104-144](),  
[tfjs-backend-cpu/src/backend_cpu.ts:37-50](),  
[tfjs-node/src/run_tests.ts:30]()

---

## Tensor Data Management

In TensorFlow.js, tensors are lightweight handles referencing data stored remotely on backends keyed by `DataId`s. This design supports efficient backend switching and memory management without copying data unnecessarily.

Key components involved:

| Component       | Description                                 | Key Methods                    |
|-----------------|---------------------------------------------|-------------------------------|
| `Tensor`        | User-facing immutable tensor object         | `data()`, `dataSync()`, `dispose()` |
| `TensorInfo`    | Descriptor holding `dataId`, shape, dtype   | N/A                           |
| `DataStorage`   | Backend container mapping `DataId` → data   | `get()`, `set()`, `delete()`  |
| `TensorData`    | Actual stored data with dtype and ref count | Managed by backend             |

Tensors internally hold a `TensorInfo` object linking to a `DataId`. The `KernelBackend` stores actual data against `DataId` instances in `DataStorage` containers. Reference counting is used to track how many tensor objects share the data; memory is released when ref count reaches zero.

To ease mutation, `TensorBuffer` objects allow temporary mutable access before instantiating immutable `Tensor` objects.

```mermaid
graph LR
    subgraph "User Space"
        TensorHandle["Tensor<R>"]
        TensorBuffer["TensorBuffer<R,D>"]
    end
    
    subgraph "Core System"  
        TensorInfo["TensorInfo"]
        DataId["DataId"]
        TensorTracker["TensorTracker"]
    end
    
    subgraph "Backend Storage"
        DataStorage["DataStorage<TensorData>"]
        TensorData["TensorData<D>"]
        BackendValues["BackendValues"]
    end
    
    TensorHandle --> TensorInfo
    TensorInfo --> DataId
    DataId --> TensorData
    TensorTracker --> DataStorage
    DataStorage --> TensorData
    TensorData --> BackendValues
    TensorBuffer --> BackendValues
```

This layered indirection allows backend implementations to flexibly manage data in platform-native formats (e.g. GPU textures or CPU typed arrays) transparently to the user-facing API.

**Sources:**  
[tfjs-core/src/tensor.ts:257-296](),  
[tfjs-backend-cpu/src/backend_cpu.ts:25-35](),  
[tfjs-backend-webgl/src/backend_webgl.ts:229-236]()

---

## Operation Dispatch System

TensorFlow.js uses a kernel-based dispatch system to map high-level API calls to backend-specific implementations.

The layers include:

1. **Operations API Layer**: Functions like `tf.add()`, `tf.matMul()`, etc.
2. **Kernel Registry**: Maps operation names and backend names to registered kernel configurations.
3. **Kernel Implementations**: Backend-specific functions implementing the computation.
4. **Backend Execution**: The backend executes kernels, managing data movement and actual computation.

When an operation is called, the engine finds the kernel implementation for the active backend in the registry and then dispatches to it.

```mermaid
graph TD
    subgraph "Operations API"
        AddOp["add()"]
        MatMulOp["matMul()"]
        ConvOp["conv2d()"]
    end
    
    subgraph "Kernel Registry"
        KernelConfigs["KernelConfig[]"]
        RegisterKernel["registerKernel()"]
        KernelRegistry["kernel registry"]
    end
    
    subgraph "Backend Kernels"
        WebGLKernels["WebGL Kernels<br/>addConfig<br/>matMulConfig<br/>conv2DConfig"]
        CPUKernels["CPU Kernels<br/>addConfig<br/>matMulConfig<br/>conv2DConfig"]
    end
    
    AddOp --> KernelRegistry
    MatMulOp --> KernelRegistry  
    ConvOp --> KernelRegistry
    
    KernelConfigs --> RegisterKernel
    RegisterKernel --> KernelRegistry
    
    WebGLKernels --> KernelConfigs
    CPUKernels --> KernelConfigs
```

Each backend package registers its own set of kernels during initialization to cover all supported operations. For example, the WebGL backend alone registers over 200 kernels for operations ranging from element-wise arithmetic to complex convolution gradients.

**Sources:**  
[tfjs-core/src/ops/ops.ts:18-227](),  
[tfjs-core/src/kernel_names.ts:27-982](),  
[tfjs-backend-webgl/src/register_all_kernels.ts:17-372](),  
[tfjs-backend-cpu/src/register_all_kernels.ts:20-373]()

---

## Memory Management Architecture

TensorFlow.js implements an automatic and explicit memory management system that combines:

- **Reference Counting:** Tracks how many tensors share backing data and disposes when no longer used.
- **Explicit Disposal:** Users can call `.dispose()` or use scopes with automatic cleanup.
- **Backend Resource Management:** Each backend tracks memory and releases platform-specific resources such as GPU textures or CPU arrays.

The memory management operates on these layers:

```mermaid
graph TB
    subgraph "Memory Tracking"
        Engine["engine()"]
        TensorTracker["TensorTracker"]  
        RefCounting["Reference Counting"]
    end
    
    subgraph "Backend Memory"
        WebGLMemory["WebGL Memory<br/>TextureManager<br/>GPU Buffers"]
        CPUMemory["CPU Memory<br/>TypedArrays<br/>JavaScript Objects"] 
        NodeMemory["Node Memory<br/>Native TensorFlow<br/>C++ Memory"]
    end
    
    subgraph "Disposal System"
        AutoDisposal["Automatic Disposal"]
        ExplicitDisposal["tensor.dispose()"]
        ScopeDisposal["tf.dispose()"]
    end
    
    Engine --> TensorTracker
    TensorTracker --> RefCounting
    RefCounting --> AutoDisposal
    
    AutoDisposal --> WebGLMemory
    ExplicitDisposal --> WebGLMemory
    ScopeDisposal --> WebGLMemory
    
    AutoDisposal --> CPUMemory
    ExplicitDisposal --> CPUMemory
    ScopeDisposal --> CPUMemory
    
    AutoDisposal --> NodeMemory
    ExplicitDisposal --> NodeMemory
    ScopeDisposal --> NodeMemory
```

The WebGL backend in particular maintains detailed memory accounting with metrics such as:

- `numBytesInGPU`: Current GPU memory usage
- `numBytesInGPUAllocated`: Total allocated texture bytes
- `numBytesInGPUFree`: Bytes freed and ready for reuse

This tracking helps prevent GPU memory exhaustion by issuing warnings and managing texture reuse aggressively.

**Sources:**  
[tfjs-core/src/tensor.ts:439-452](),  
[tfjs-backend-webgl/src/backend_webgl.ts:607-614](),  
[tfjs-backend-webgl/src/backend_webgl.ts:175-177](),  
[tfjs-backend-cpu/src/backend_cpu.ts:206-214]()

---

## Gradient System Integration

The core architecture integrates automatic differentiation capabilities via a gradient registry system closely coupled with the kernel registry.

- Each operation can optionally register a gradient function that describes how to backpropagate gradients.
- The engine records forward operations and their saved data in a tape for backwards gradient computation.
- The kernel registry also maintains gradient kernel configs registered similarly to forward kernels.

This design allows automatic gradient calculation for complex models and custom operations seamlessly.

**Sources:**  
[tfjs-core/src/register_all_gradients.ts:17-119](),  
[tfjs-core/src/register_all_gradients.ts:122-220]()

---

# References to Child Pages for Detailed Backend Implementations:

- For an in-depth look at the **WebGL backend** architecture and GPU program execution, see [WebGL Backend](#2.1).
- To understand the next-generation **WebGPU backend** with shader programs and compute kernels, see [WebGPU Backend](#2.2).
- For the **WebAssembly backend** implementation for high-performance CPU compute, see [WebAssembly Backend](#2.3).
- To explore **Node.js backends** including native TensorFlow integration, see [Node.js Backends](#2.4).

---

This page provides the foundational overview of TensorFlow.js core architecture. For deeper technical insight into individual backends or kernel implementations, consult the linked child pages.

# End of Core Architecture

---

**Sources:**  
- [tfjs-backend-webgl/src/backend_webgl.ts:1-173,175-177,229-236,607-614]()  
- [tfjs-core/src/tensor.ts:205-222,257-296,439-452]()  
- [tfjs-core/src/engine.ts]()  
- [tfjs-core/src/ops/ops.ts:18-227]()  
- [tfjs-core/src/kernel_names.ts:27-982]()  
- [tfjs-backend-webgl/src/register_all_kernels.ts:17-372]()  
- [tfjs-backend-cpu/src/backend_cpu.ts:25-50,206-214]()  
- [tfjs-backend-cpu/src/register_all_kernels.ts:20-373]()  
- [tfjs-node/src/run_tests.ts:30]()  
- [tfjs-core/src/register_all_gradients.ts:17-119,122-220]()

---

# Page: WebGL Backend

# WebGL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-backend-cpu/src/backend_cpu.ts](tfjs-backend-cpu/src/backend_cpu.ts)
- [tfjs-backend-cpu/src/kernels/Conv2D.ts](tfjs-backend-cpu/src/kernels/Conv2D.ts)
- [tfjs-backend-cpu/src/kernels/FusedConv2D.ts](tfjs-backend-cpu/src/kernels/FusedConv2D.ts)
- [tfjs-backend-cpu/src/kernels/LeakyRelu.ts](tfjs-backend-cpu/src/kernels/LeakyRelu.ts)
- [tfjs-backend-cpu/src/register_all_kernels.ts](tfjs-backend-cpu/src/register_all_kernels.ts)
- [tfjs-backend-cpu/src/shared.ts](tfjs-backend-cpu/src/shared.ts)
- [tfjs-backend-webgl/src/backend_webgl.ts](tfjs-backend-webgl/src/backend_webgl.ts)
- [tfjs-backend-webgl/src/backend_webgl_test.ts](tfjs-backend-webgl/src/backend_webgl_test.ts)
- [tfjs-backend-webgl/src/base.ts](tfjs-backend-webgl/src/base.ts)
- [tfjs-backend-webgl/src/binaryop_gpu.ts](tfjs-backend-webgl/src/binaryop_gpu.ts)
- [tfjs-backend-webgl/src/binaryop_packed_gpu.ts](tfjs-backend-webgl/src/binaryop_packed_gpu.ts)
- [tfjs-backend-webgl/src/canvas_util.ts](tfjs-backend-webgl/src/canvas_util.ts)
- [tfjs-backend-webgl/src/canvas_util_test.ts](tfjs-backend-webgl/src/canvas_util_test.ts)
- [tfjs-backend-webgl/src/conv_packed_gpu.ts](tfjs-backend-webgl/src/conv_packed_gpu.ts)
- [tfjs-backend-webgl/src/encode_matrix_packed_gpu.ts](tfjs-backend-webgl/src/encode_matrix_packed_gpu.ts)
- [tfjs-backend-webgl/src/flags_webgl.ts](tfjs-backend-webgl/src/flags_webgl.ts)
- [tfjs-backend-webgl/src/flags_webgl_test.ts](tfjs-backend-webgl/src/flags_webgl_test.ts)
- [tfjs-backend-webgl/src/glsl_version.ts](tfjs-backend-webgl/src/glsl_version.ts)
- [tfjs-backend-webgl/src/gpgpu_context.ts](tfjs-backend-webgl/src/gpgpu_context.ts)
- [tfjs-backend-webgl/src/gpgpu_context_test.ts](tfjs-backend-webgl/src/gpgpu_context_test.ts)
- [tfjs-backend-webgl/src/gpgpu_math.ts](tfjs-backend-webgl/src/gpgpu_math.ts)
- [tfjs-backend-webgl/src/gpgpu_util.ts](tfjs-backend-webgl/src/gpgpu_util.ts)
- [tfjs-backend-webgl/src/gpgpu_util_test.ts](tfjs-backend-webgl/src/gpgpu_util_test.ts)
- [tfjs-backend-webgl/src/im2col_packed_gpu.ts](tfjs-backend-webgl/src/im2col_packed_gpu.ts)
- [tfjs-backend-webgl/src/kernel_utils/kernel_funcs_utils.ts](tfjs-backend-webgl/src/kernel_utils/kernel_funcs_utils.ts)
- [tfjs-backend-webgl/src/kernel_utils/shared.ts](tfjs-backend-webgl/src/kernel_utils/shared.ts)
- [tfjs-backend-webgl/src/kernels/Atan2.ts](tfjs-backend-webgl/src/kernels/Atan2.ts)
- [tfjs-backend-webgl/src/kernels/Conv2D.ts](tfjs-backend-webgl/src/kernels/Conv2D.ts)
- [tfjs-backend-webgl/src/kernels/Conv2D_impl.ts](tfjs-backend-webgl/src/kernels/Conv2D_impl.ts)
- [tfjs-backend-webgl/src/kernels/Conv2D_test.ts](tfjs-backend-webgl/src/kernels/Conv2D_test.ts)
- [tfjs-backend-webgl/src/kernels/Cos.ts](tfjs-backend-webgl/src/kernels/Cos.ts)
- [tfjs-backend-webgl/src/kernels/FusedConv2D.ts](tfjs-backend-webgl/src/kernels/FusedConv2D.ts)
- [tfjs-backend-webgl/src/kernels/Maximum.ts](tfjs-backend-webgl/src/kernels/Maximum.ts)
- [tfjs-backend-webgl/src/kernels/Minimum.ts](tfjs-backend-webgl/src/kernels/Minimum.ts)
- [tfjs-backend-webgl/src/kernels/Mod.ts](tfjs-backend-webgl/src/kernels/Mod.ts)
- [tfjs-backend-webgl/src/kernels/Pow.ts](tfjs-backend-webgl/src/kernels/Pow.ts)
- [tfjs-backend-webgl/src/kernels/Sin.ts](tfjs-backend-webgl/src/kernels/Sin.ts)
- [tfjs-backend-webgl/src/kernels/Square.ts](tfjs-backend-webgl/src/kernels/Square.ts)
- [tfjs-backend-webgl/src/kernels/SquaredDifference.ts](tfjs-backend-webgl/src/kernels/SquaredDifference.ts)
- [tfjs-backend-webgl/src/kernels/Tan.ts](tfjs-backend-webgl/src/kernels/Tan.ts)
- [tfjs-backend-webgl/src/register_all_kernels.ts](tfjs-backend-webgl/src/register_all_kernels.ts)
- [tfjs-backend-webgl/src/tex_util.ts](tfjs-backend-webgl/src/tex_util.ts)
- [tfjs-backend-webgl/src/texture_manager.ts](tfjs-backend-webgl/src/texture_manager.ts)
- [tfjs-backend-webgl/src/unaryop_gpu.ts](tfjs-backend-webgl/src/unaryop_gpu.ts)
- [tfjs-backend-webgl/src/unaryop_packed_gpu.ts](tfjs-backend-webgl/src/unaryop_packed_gpu.ts)
- [tfjs-backend-webgl/src/webgl.ts](tfjs-backend-webgl/src/webgl.ts)
- [tfjs-backend-webgl/src/webgl_types.ts](tfjs-backend-webgl/src/webgl_types.ts)
- [tfjs-backend-webgl/src/webgl_util.ts](tfjs-backend-webgl/src/webgl_util.ts)
- [tfjs-backend-webgl/src/webgl_util_test.ts](tfjs-backend-webgl/src/webgl_util_test.ts)
- [tfjs-core/src/backends/kernel_impls.ts](tfjs-core/src/backends/kernel_impls.ts)
- [tfjs-core/src/kernel_names.ts](tfjs-core/src/kernel_names.ts)
- [tfjs-core/src/ops/fused/conv2d.ts](tfjs-core/src/ops/fused/conv2d.ts)
- [tfjs-core/src/ops/fused/fused_conv2d_test.ts](tfjs-core/src/ops/fused/fused_conv2d_test.ts)
- [tfjs-core/src/ops/image/threshold.ts](tfjs-core/src/ops/image/threshold.ts)
- [tfjs-core/src/ops/image/threshold_test.ts](tfjs-core/src/ops/image/threshold_test.ts)
- [tfjs-core/src/ops/ops.ts](tfjs-core/src/ops/ops.ts)
- [tfjs-core/src/public/chained_ops/register_all_chained_ops.ts](tfjs-core/src/public/chained_ops/register_all_chained_ops.ts)
- [tfjs-core/src/public/chained_ops/register_all_chained_ops_test.ts](tfjs-core/src/public/chained_ops/register_all_chained_ops_test.ts)
- [tfjs-core/src/register_all_gradients.ts](tfjs-core/src/register_all_gradients.ts)
- [tfjs-core/src/tensor.ts](tfjs-core/src/tensor.ts)
- [tfjs-node/src/run_tests.ts](tfjs-node/src/run_tests.ts)

</details>





## Purpose and Scope

The WebGL Backend provides GPU-accelerated tensor operations for TensorFlow.js by leveraging WebGL's graphics pipeline for general-purpose computing (GPGPU). This backend translates mathematical operations into WebGL shaders and manages GPU memory as textures, enabling high-performance machine learning computations within web browsers.

This document details the WebGL backend's implementation, focusing on the `MathBackendWebGL` class, memory management, shader program execution, kernel registration, and performance optimizations.

For complementary backend architectures, see the sibling pages for [WebGPU Backend](#2.2) and [WebAssembly Backend](#2.3).

---

## Architecture Overview

The central class implementing the WebGL backend is `MathBackendWebGL`. It extends the core `KernelBackend` interface, bridging TensorFlow.js operations with WebGL APIs.

The architecture comprises several layers:

- **Core Backend**: `MathBackendWebGL` manages textures, compiles and runs shaders (GPGPU programs), and tracks GPU memory usage.
- **GPU Context Layer**: `GPGPUContext` abstracts WebGL context creation and shader program management, including compilation and execution.
- **Texture Management**: `TextureManager` orchestrates WebGL texture allocation, pooling, and lifecycle.
- **Kernel Implementation**: Modular kernel implementations compile GLSL programs for specific tensor operations, with caching for efficiency.
- **Binary Caching**: Compiled shader programs (`GPGPUBinary`) are cached per WebGL version and binary key to reduce compile overhead.

```mermaid
graph TB
    subgraph "WebGL Backend Core"
        MBWGL["MathBackendWebGL<br/>(main backend class)"]
        GPGPUCtx["GPGPUContext<br/>(WebGL context & program runner)"]
        TexMgr["TextureManager<br/>(texture lifecycle management)"]
    end
    
    subgraph "Memory Management"
        DataStore["DataStorage<TextureData><br/>(tensor-GPU mapping)"]
        TexData["TextureData<br/>(GPU texture metadata)"]
        BinCache["binaryCache<br/>(shader compilation cache)"]
    end
    
    subgraph "Execution Pipeline"
        GPGPUProg["GPGPUProgram<br/>(shader program interface)"]
        KernelReg["Kernel Registry<br/>(kernel operation config)"]
        WebGLBin["GPGPUBinary<br/>(compiled shader)"]
    end
    
    subgraph "WebGL Layer"
        GLContext["WebGL Context"]
        GLTex["WebGL Textures"]
        GLShader["WebGL Shaders"]
    end
    
    MBWGL --> GPGPUCtx
    MBWGL --> TexMgr
    MBWGL --> DataStore
    DataStore --> TexData
    TexMgr --> TexData
    GPGPUCtx --> GLContext
    TexMgr --> GLTex
    MBWGL --> BinCache
    BinCache --> WebGLBin
    WebGLBin --> GLShader
    KernelReg --> GPGPUProg
    GPGPUProg --> WebGLBin
```

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:104-173](), [tfjs-backend-webgl/src/gpgpu_context.ts](), [tfjs-backend-webgl/src/texture_manager.ts:138-170]()

---

## Core Components

### MathBackendWebGL Class

The `MathBackendWebGL` class encapsulates backend logic for WebGL execution. Extending `KernelBackend`, it manages texture data, GPU programs, memory tracking, and execution timing.

| Component         | Type                               | Purpose                                                       |
|-------------------|----------------------------------|---------------------------------------------------------------|
| `texData`         | `DataStorage<TextureData>`       | Maps Tensor data IDs to GPU textures and metadata             |
| `gpgpu`           | `GPGPUContext`                   | WebGL context wrapper for compiling and running shaders       |
| `textureManager`  | `TextureManager`                 | Manages texture allocation, reuse, and disposal               |
| `binaryCache`     | `{[key: string]: GPGPUBinary}`   | Caches compiled shader programs per WebGL version             |
| `dataRefCount`    | `WeakMap<DataId, number>`         | Tracks references to shared data for memory management        |
| `pendingRead`     | `WeakMap<DataId, Function[]>`    | Tracks pending async reads with subscriber callbacks          |
| `pendingDisposal` | `WeakSet<DataId>`                | Tracks tensors pending disposal blocked by pending reads      |
| `floatPrecisionValue` | `32 | 16`                    | Indicates bits of floating-point precision (float32 or float16) |

#### Tensor Data Flow in MathBackendWebGL

```mermaid
graph LR
    subgraph "Tensor Lifecycle in WebGL"
        TensorInfo["TensorInfo<br/>(shape, dtype, dataId)"]
        BackendWGL["MathBackendWebGL"]
        TextureData["TextureData<br/>(texture, shape, dtype, isPacked)"]
        GPUProgramExec["runWebGLProgram()"]
        CompiledShader["GPGPUBinary<br/>(compiled shader)"]
    end
    
    TensorInfo --> BackendWGL
    BackendWGL --> TextureData
    BackendWGL --> GPUProgramExec
    GPUProgramExec --> CompiledShader
    CompiledShader --> TextureData
```

The backend wraps tensors into `TextureData` objects that reference GPU textures with metadata about the texture shape and packing scheme. GPU program execution is mediated via `runWebGLProgram()`, which compiles or retrieves cached shader binaries.

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:104-143](), [tfjs-backend-webgl/src/backend_webgl.ts:105-121]()

---

### GPU Context and Texture Management

Two critical supporting components enable smooth WebGL execution:

- **GPGPUContext**: Manages WebGL context lifecycle, compiling GLSL shader source code, and orchestrates GPU draw calls. Abstracts the intricacies of shader program setup, uniform/attribute configuration, and error handling.

- **TextureManager**: Implements texture pooling and reuse strategies. Allocates textures of appropriate size, format, and usage, tracks their lifecycle, supports freeing or recycling textures upon disposal, optimizing GPU memory utilization.

Sources: [tfjs-backend-webgl/src/gpgpu_context.ts](), [tfjs-backend-webgl/src/texture_manager.ts:138-170]()

---

## Memory Management

The WebGL backend uses a layered memory management system optimized for GPU resource management, including reference counting and texture pooling.

### Reference Counting System

The backend tracks live tensor GPU resources with reference counting:

- `TextureData.refCount`: Tracks the number of active `tf.Tensor` instances linked to the GPU texture.
- `dataRefCount` (WeakMap): Tracks shallow reference copies (e.g., sliced tensors sharing data).
- `pendingRead` and `pendingDisposal`: Manage asynchronous read conflicts ensuring textures aren't released prematurely.

```mermaid
graph TB
    subgraph "Tensor Memory Lifecycle"
        Creation["Tensor Created<br/>refCount=1"]
        IncRef["incRef() called<br/>refCount++"]
        DecRef["decRef() called<br/>refCount--"]
        Dispose["disposeData()<br/>If refCount==0"]
    end
    
    subgraph "Texture Memory Management"
        TextureAlloc["Texture Allocated"]
        TextureReusePool["Texture Pool for Reuse"]
        TextureReleased["GPU Texture freed"]
        GPUFreeMem["GPU Memory freed"]
    end
    
    Creation --> TextureAlloc
    Creation --> IncRef
    IncRef --> DecRef
    DecRef --> Dispose
    Dispose -->|Keep for reuse| TextureReusePool
    Dispose -->|Delete| TextureReleased
    TextureReleased --> GPUFreeMem
```

This accounting prevents memory leaks and triggers texture recycling or disposal to maintain efficient GPU memory use.

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:229-250](), [tfjs-backend-webgl/src/backend_webgl.ts:652-691](), [tfjs-backend-webgl/src/backend_webgl.ts:693-714]()

---

### Memory Monitoring

The backend reports detailed GPU memory usage statistics through the `WebGLMemoryInfo` interface:

```typescript
interface WebGLMemoryInfo extends MemoryInfo {
  numBytesInGPU: number;            // Currently used GPU memory bytes
  numBytesInGPUAllocated: number;  // Total allocated GPU memory (including unused textures)
  numBytesInGPUFree: number;       // Bytes of reusable/free textures in pool
  unreliable: boolean;              // Memory info reliability flag
}
```

To detect potential performance degradation or memory pressure, the backend triggers warnings when GPU memory usage exceeds a threshold computed based on display size, DPI, and a constant factor (`BEFORE_PAGING_CONSTANT`).

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:60-69](), [tfjs-backend-webgl/src/backend_webgl.ts:94-102](), [tfjs-backend-webgl/src/backend_webgl.ts:607-614]()

---

## GPU Program Execution

### Shader Compilation and Caching

Each operation (kernel) is implemented as a `GPGPUProgram` which provides GLSL code for execution. When executing a program:

1. A unique shader key is generated from the program's source and input types using `makeShaderKey()`.
2. The backend checks the `binaryCache` for a compiled `GPGPUBinary` instance.
3. If cached, the compiled program is executed directly.
4. Otherwise, the backend compiles the GLSL program to a WebGL shader (`compileProgram()`), stores it in the cache, then runs it.

This caching avoids recompilation of shaders for repeated operations for performance.

```mermaid
graph TD
    ProgramStart["runWebGLProgram(program, inputs, dtype)"]
    ShaderKeyGen["makeShaderKey(program, inputs)"]
    CacheLookup{"Cache Hit?"}
    CompileShader["compileProgram(compile GLSL)"]
    CacheStore["Store compiled GPGPUBinary"]
    ExecuteProg["runProgram(GPU Execution)"]
    
    ProgramStart --> ShaderKeyGen
    ShaderKeyGen --> CacheLookup
    CacheLookup -->|Yes| ExecuteProg
    CacheLookup -->|No| CompileShader
    CompileShader --> CacheStore
    CacheStore --> ExecuteProg
```

`binaryCache` is maintained per WebGL version and shared globally (via `getBinaryCache()`), ensuring platform compatibility.

The cache is cleared upon WebGL context loss to prevent stale state.

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:874-1015](), [tfjs-backend-webgl/src/backend_webgl.ts:76-84](), [tfjs-backend-webgl/src/backend_webgl.ts:1028-1037]()

---

### Texture Data Flow and Packing

Tensors are represented on the GPU as WebGL textures (`TextureData`). The backend supports different packing strategies to optimize computation and memory:

| Packing Type       | Description                                  | Usage Example                      |
|--------------------|----------------------------------------------|----------------------------------|
| **Unpacked**       | One tensor value per texel                    | General purpose operations        |
| **Packed**         | Multiple tensor values packed into RGBA channels per texel | Operations using packed textures (memory efficient) |
| **Dense Packing**  | 4 floats packed per texel; used for download/upload operations | Efficient data transfer            |

Packing conversions are handled automatically using specialized pack/unpack programs (`PackProgram`, `UnpackProgram`).

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:807-818](), [tfjs-backend-webgl/src/backend_webgl.ts:934-966]()

---

## Kernel System

### Kernel Registration and Dispatch

TensorFlow.js uses a modular kernel registration system to register WebGL kernels.

- Each kernel implements a `KernelConfig` with a kernel name, associated backend name ("webgl"), and the kernel function.
- The system registers these configs globally via `registerKernel()`.
- Frontend operation calls (e.g., `tf.add()`) dispatch through the engine to the appropriate backend kernel implementation.
- WebGL kernels invoke GPU programs translated from GLSL shader code.

```mermaid
graph LR
    subgraph "Kernel Registration"
      KernelConf["KernelConfig (name, backend, kernelFunc)"]
      Register["registerKernel()"]
      Registry["Global Kernel Registry"]
    end
    
    subgraph "Kernel Execution"
      OpCall["tf.add(a, b)"]
      EngineRun["ENGINE.runKernel()"]
      BackendKernel["WebGL Add Kernel"]
      GPUProgram["AddProgram (GLSL shader)"]
    end
    
    KernelConf --> Register
    Register --> Registry
    
    OpCall --> EngineRun
    EngineRun --> Registry
    Registry --> BackendKernel
    BackendKernel --> GPUProgram
```

The WebGL backend implements 150+ mathematical and tensor operations registered centrally in `register_all_kernels.ts`.

Sources: [tfjs-backend-webgl/src/register_all_kernels.ts:17-366](), [tfjs-backend-webgl/src/kernels]()

---

### CPU Fallback Strategy

For small tensor data, to avoid overhead of GPU execution setup, the WebGL backend includes an automatic CPU fallback mechanism controlled by the environment flag `WEBGL_CPU_FORWARD`.

It selectively forwards small operations to the CPU backend when:

- All inputs have no assigned GPU textures (i.e., no data on GPU).
- The total size of inputs is below an empirically defined threshold (`CPU_HANDOFF_SIZE_THRESHOLD`).

This is implemented by the method `shouldExecuteOnCPU()` in `MathBackendWebGL`.

```typescript
shouldExecuteOnCPU(inputs: TensorInfo[], sizeThreshold = CPU_HANDOFF_SIZE_THRESHOLD): boolean {
  return env().getBool('WEBGL_CPU_FORWARD') &&
    inputs.every(input => 
      this.texData.get(input.dataId).texture == null &&
      util.sizeFromShape(input.shape) < sizeThreshold);
}
```

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:736-743](), [tfjs-backend-webgl/src/backend_webgl.ts:88-89]()

---

## Performance Optimizations

### Texture Uploading and Downloads

The backend optimizes CPU-GPU data transfer with multiple strategies:

- **Uniform Uploads:** Small tensors below `WEBGL_SIZE_UPLOAD_UNIFORM` bytes are uploaded as uniform arrays to shaders, bypassing texture upload overhead.
- **Lazy Unpacking:** When using packed textures, outputs are lazily unpacked only when needed, controlled by `WEBGL_LAZILY_UNPACK`.
- **Async Reads:** WebGL 2.0 buffer objects or fences are used (if supported by device flags like `WEBGL_BUFFER_SUPPORTED`) to asynchronously read data from GPU without CPU blocking.

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:917-931](), [tfjs-backend-webgl/src/backend_webgl.ts:1008-1013](), [tfjs-backend-webgl/src/backend_webgl.ts:364-397]()

---

### Manual GPU Flushing

To optimize command latency on platforms (e.g., some Android devices) where GL command flushing may be delayed, the backend implements manual flush logic based on elapsed time since the last flush.

Configurable via the flag `WEBGL_FLUSH_THRESHOLD`, the backend calls `gl.flush()` after the threshold delay has elapsed:

```typescript
if (glFlushThreshold > 0) {
  const time = util.now();
  if ((time - this.lastGlFlushTime) > glFlushThreshold) {
    this.gpgpu.gl.flush();
    this.lastGlFlushTime = time;
  }
}
```

This balances throughput with responsiveness, improving GPU command pipeline control.

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:998-1006](), [tfjs-backend-webgl/src/backend_webgl.ts:133]()

---

### Timing and Profiling

WebGL backend supports detailed profiling of kernel execution by leveraging WebGL timing extensions like `EXT_disjoint_timer_query` where available.

- When available and reliable (`WEBGL_DISJOINT_QUERY_TIMER_EXTENSION_RELIABLE` flag), GPU kernel timing queries produce high-accuracy timing info.
- If not available, the backend falls back to CPU timing via `performance.now()` capturing approximate kernel runtimes including JS overhead.
- The backend separately tracks:
  - `uploadWaitMs`: CPU blocking time waiting for data uploads.
  - `downloadWaitMs`: CPU blocking time waiting for data reads.
  - Kernel execution GPU time from WebGL queries.

This timing data is accessible as part of `WebGLTimingInfo` for performance debugging and benchmarks.

Sources: [tfjs-backend-webgl/src/backend_webgl.ts:549-606](), [tfjs-backend-webgl/src/backend_webgl.ts:616-638]()

---

# Summary

The WebGL backend is the foundational GPU backend for TensorFlow.js enabling major tensor operations through WebGL. It encompasses carefully designed systems for:

- GPU resource and memory management via texture pooling and reference counting.
- Efficient GPU program compilation, caching, and execution mapped from high-level kernels to GLSL shaders.
- A rich kernel ecosystem covering most tensor operations registered for web GPU execution.
- Performance strategies spanning intelligent CPU fallback, asynchronous GPU read/write, manual GL flushing, and detailed timing.

Together, these capabilities enable high throughput neural network and numerical computations within web browsers on a wide range of devices.

---

# References

- `tfjs-backend-webgl/src/backend_webgl.ts` [104-173](), [229-250](), [652-714](), [736-743](), [807-818](), [874-1015](), [998-1006](), [1014-1037]()
- `tfjs-backend-webgl/src/gpgpu_context.ts` ()
- `tfjs-backend-webgl/src/texture_manager.ts` [138-170]()
- `tfjs-backend-webgl/src/register_all_kernels.ts` [17-366]()
- `tfjs-backend-webgl/src/flags_webgl.ts` ()
- `tfjs-backend-webgl/src/backend_webgl.ts` [549-606](), [616-638]()
- `tfjs-core/src/kernel_names.ts` ()
- `tfjs-backend-webgl/src/kernels/` ()

---

# Page: WebGPU Backend

# WebGPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-backend-webgl/src/kernels/BitwiseAnd.ts](tfjs-backend-webgl/src/kernels/BitwiseAnd.ts)
- [tfjs-backend-webgl/src/setup_test.ts](tfjs-backend-webgl/src/setup_test.ts)
- [tfjs-backend-webgpu/src/activation_util.ts](tfjs-backend-webgpu/src/activation_util.ts)
- [tfjs-backend-webgpu/src/adapter_info.ts](tfjs-backend-webgpu/src/adapter_info.ts)
- [tfjs-backend-webgpu/src/argminmax_webgpu.ts](tfjs-backend-webgpu/src/argminmax_webgpu.ts)
- [tfjs-backend-webgpu/src/backend_webgpu.ts](tfjs-backend-webgpu/src/backend_webgpu.ts)
- [tfjs-backend-webgpu/src/backend_webgpu_test.ts](tfjs-backend-webgpu/src/backend_webgpu_test.ts)
- [tfjs-backend-webgpu/src/base.ts](tfjs-backend-webgpu/src/base.ts)
- [tfjs-backend-webgpu/src/binary_op_util.ts](tfjs-backend-webgpu/src/binary_op_util.ts)
- [tfjs-backend-webgpu/src/binary_op_webgpu.ts](tfjs-backend-webgpu/src/binary_op_webgpu.ts)
- [tfjs-backend-webgpu/src/buffer_manager.ts](tfjs-backend-webgpu/src/buffer_manager.ts)
- [tfjs-backend-webgpu/src/clip_vec4_webgpu.ts](tfjs-backend-webgpu/src/clip_vec4_webgpu.ts)
- [tfjs-backend-webgpu/src/conv2d_mm_webgpu.ts](tfjs-backend-webgpu/src/conv2d_mm_webgpu.ts)
- [tfjs-backend-webgpu/src/conv2d_naive_webgpu.ts](tfjs-backend-webgpu/src/conv2d_naive_webgpu.ts)
- [tfjs-backend-webgpu/src/conv_backprop_mm_webgpu.ts](tfjs-backend-webgpu/src/conv_backprop_mm_webgpu.ts)
- [tfjs-backend-webgpu/src/conv_backprop_webgpu.ts](tfjs-backend-webgpu/src/conv_backprop_webgpu.ts)
- [tfjs-backend-webgpu/src/depthwise_conv2d_nchw_shared_webgpu.ts](tfjs-backend-webgpu/src/depthwise_conv2d_nchw_shared_webgpu.ts)
- [tfjs-backend-webgpu/src/depthwise_conv2d_vec4_webgpu.ts](tfjs-backend-webgpu/src/depthwise_conv2d_vec4_webgpu.ts)
- [tfjs-backend-webgpu/src/depthwise_conv2d_webgpu.ts](tfjs-backend-webgpu/src/depthwise_conv2d_webgpu.ts)
- [tfjs-backend-webgpu/src/flags_webgpu.ts](tfjs-backend-webgpu/src/flags_webgpu.ts)
- [tfjs-backend-webgpu/src/im2col_webgpu.ts](tfjs-backend-webgpu/src/im2col_webgpu.ts)
- [tfjs-backend-webgpu/src/kernel_utils/reduce.ts](tfjs-backend-webgpu/src/kernel_utils/reduce.ts)
- [tfjs-backend-webgpu/src/kernel_utils/shared.ts](tfjs-backend-webgpu/src/kernel_utils/shared.ts)
- [tfjs-backend-webgpu/src/kernels/ArgMax.ts](tfjs-backend-webgpu/src/kernels/ArgMax.ts)
- [tfjs-backend-webgpu/src/kernels/ArgMin.ts](tfjs-backend-webgpu/src/kernels/ArgMin.ts)
- [tfjs-backend-webgpu/src/kernels/BatchMatMul_impl.ts](tfjs-backend-webgpu/src/kernels/BatchMatMul_impl.ts)
- [tfjs-backend-webgpu/src/kernels/Conv2D.ts](tfjs-backend-webgpu/src/kernels/Conv2D.ts)
- [tfjs-backend-webgpu/src/kernels/Conv2DBackpropInput.ts](tfjs-backend-webgpu/src/kernels/Conv2DBackpropInput.ts)
- [tfjs-backend-webgpu/src/kernels/Conv2D_impl.ts](tfjs-backend-webgpu/src/kernels/Conv2D_impl.ts)
- [tfjs-backend-webgpu/src/kernels/DepthwiseConv2dNative.ts](tfjs-backend-webgpu/src/kernels/DepthwiseConv2dNative.ts)
- [tfjs-backend-webgpu/src/kernels/EluGrad.ts](tfjs-backend-webgpu/src/kernels/EluGrad.ts)
- [tfjs-backend-webgpu/src/kernels/Erf.ts](tfjs-backend-webgpu/src/kernels/Erf.ts)
- [tfjs-backend-webgpu/src/kernels/Fill.ts](tfjs-backend-webgpu/src/kernels/Fill.ts)
- [tfjs-backend-webgpu/src/kernels/FloorDiv.ts](tfjs-backend-webgpu/src/kernels/FloorDiv.ts)
- [tfjs-backend-webgpu/src/kernels/FusedConv2D.ts](tfjs-backend-webgpu/src/kernels/FusedConv2D.ts)
- [tfjs-backend-webgpu/src/kernels/FusedDepthwiseConv2D.ts](tfjs-backend-webgpu/src/kernels/FusedDepthwiseConv2D.ts)
- [tfjs-backend-webgpu/src/kernels/Log1p.ts](tfjs-backend-webgpu/src/kernels/Log1p.ts)
- [tfjs-backend-webgpu/src/kernels/LogicalOr.ts](tfjs-backend-webgpu/src/kernels/LogicalOr.ts)
- [tfjs-backend-webgpu/src/kernels/Mod.ts](tfjs-backend-webgpu/src/kernels/Mod.ts)
- [tfjs-backend-webgpu/src/kernels/PadV2.ts](tfjs-backend-webgpu/src/kernels/PadV2.ts)
- [tfjs-backend-webgpu/src/kernels/Range.ts](tfjs-backend-webgpu/src/kernels/Range.ts)
- [tfjs-backend-webgpu/src/kernels/Round.ts](tfjs-backend-webgpu/src/kernels/Round.ts)
- [tfjs-backend-webgpu/src/kernels/ScatterNd.ts](tfjs-backend-webgpu/src/kernels/ScatterNd.ts)
- [tfjs-backend-webgpu/src/kernels/Selu.ts](tfjs-backend-webgpu/src/kernels/Selu.ts)
- [tfjs-backend-webgpu/src/kernels/Sign.ts](tfjs-backend-webgpu/src/kernels/Sign.ts)
- [tfjs-backend-webgpu/src/kernels/Softplus.ts](tfjs-backend-webgpu/src/kernels/Softplus.ts)
- [tfjs-backend-webgpu/src/kernels/SparseToDense.ts](tfjs-backend-webgpu/src/kernels/SparseToDense.ts)
- [tfjs-backend-webgpu/src/kernels/conv2d_webgpu_test.ts](tfjs-backend-webgpu/src/kernels/conv2d_webgpu_test.ts)
- [tfjs-backend-webgpu/src/matmul_packed_webgpu.ts](tfjs-backend-webgpu/src/matmul_packed_webgpu.ts)
- [tfjs-backend-webgpu/src/matmul_reduce_webgpu.ts](tfjs-backend-webgpu/src/matmul_reduce_webgpu.ts)
- [tfjs-backend-webgpu/src/matmul_small_output_size_webgpu.ts](tfjs-backend-webgpu/src/matmul_small_output_size_webgpu.ts)
- [tfjs-backend-webgpu/src/matmul_splitK_webgpu.ts](tfjs-backend-webgpu/src/matmul_splitK_webgpu.ts)
- [tfjs-backend-webgpu/src/matmul_test.ts](tfjs-backend-webgpu/src/matmul_test.ts)
- [tfjs-backend-webgpu/src/pool_filtersizeone_webgpu.ts](tfjs-backend-webgpu/src/pool_filtersizeone_webgpu.ts)
- [tfjs-backend-webgpu/src/reduce_webgpu.ts](tfjs-backend-webgpu/src/reduce_webgpu.ts)
- [tfjs-backend-webgpu/src/register_all_kernels.ts](tfjs-backend-webgpu/src/register_all_kernels.ts)
- [tfjs-backend-webgpu/src/scatter_webgpu.ts](tfjs-backend-webgpu/src/scatter_webgpu.ts)
- [tfjs-backend-webgpu/src/setup_test.ts](tfjs-backend-webgpu/src/setup_test.ts)
- [tfjs-backend-webgpu/src/transpose_shared_webgpu.ts](tfjs-backend-webgpu/src/transpose_shared_webgpu.ts)
- [tfjs-backend-webgpu/src/unary_op_util.ts](tfjs-backend-webgpu/src/unary_op_util.ts)
- [tfjs-backend-webgpu/src/webgpu_program.ts](tfjs-backend-webgpu/src/webgpu_program.ts)
- [tfjs-backend-webgpu/src/webgpu_util.ts](tfjs-backend-webgpu/src/webgpu_util.ts)
- [tfjs-core/src/ops/all_test.ts](tfjs-core/src/ops/all_test.ts)
- [tfjs-core/src/ops/any_test.ts](tfjs-core/src/ops/any_test.ts)
- [tfjs-core/src/ops/floordiv_test.ts](tfjs-core/src/ops/floordiv_test.ts)
- [tfjs-core/src/ops/log_sum_exp_test.ts](tfjs-core/src/ops/log_sum_exp_test.ts)
- [tfjs-core/src/ops/moments_test.ts](tfjs-core/src/ops/moments_test.ts)
- [tfjs/karma.conf.js](tfjs/karma.conf.js)

</details>



This document covers the WebGPU backend implementation for TensorFlow.js, providing GPU-accelerated computation using the modern WebGPU API. The WebGPU backend enables high-performance machine learning operations in web browsers by compiling TensorFlow.js operations into efficient compute shaders executed on the GPU.

For details on other TensorFlow.js backends, see the Core Architecture section. For legacy GPU backend implementation details, refer to the WebGL Backend documentation.

## Purpose and Architecture

The WebGPU backend is designed as a high-performance computation engine tailored to the capabilities of the WebGPU API. It translates TensorFlow.js kernels into native GPU compute shaders written in WGSL (WebGPU Shading Language) and manages GPU resources for efficient execution.

The architecture includes tightly coupled components: a `WebGPUBackend` class managing device resources and command encoding, a suite of specialized compute shader programs, and memory management subsystems for buffers and textures.

```mermaid
graph TB
    subgraph "TensorFlow.js Core"
        Engine["Engine"]
        KernelRegistry["Kernel Registry"]
    end

    subgraph "WebGPU Backend"
        WebGPUBackend["WebGPUBackend"]
        BufferManager["BufferManager"]
        TextureManager["TextureManager"]
        PipelineCache["Pipeline Cache"]
    end

    subgraph "Programs"
        MatMulPrograms["MatMul Programs"]
        Conv2DPrograms["Conv2D Programs"]
        BinaryOpProgram["BinaryOpProgram"]
        UnaryOpProgram["UnaryOpProgram"]
    end

    subgraph "WebGPU API"
        GPUDevice["GPUDevice"]
        GPUQueue["GPUQueue"]
        GPUBuffer["GPUBuffer"]
        GPUComputePipeline["GPUComputePipeline"]
    end

    Engine --> WebGPUBackend
    KernelRegistry --> WebGPUBackend
    WebGPUBackend --> BufferManager
    WebGPUBackend --> TextureManager
    WebGPUBackend --> PipelineCache

    WebGPUBackend --> MatMulPrograms
    WebGPUBackend --> Conv2DPrograms
    WebGPUBackend --> BinaryOpProgram
    WebGPUBackend --> UnaryOpProgram

    BufferManager --> GPUBuffer
    WebGPUBackend --> GPUDevice
    WebGPUBackend --> GPUQueue
    MatMulPrograms --> GPUComputePipeline
    Conv2DPrograms --> GPUComputePipeline
```

**WebGPU Backend System Architecture**

Sources: [tfjs-backend-webgpu/src/backend_webgpu.ts:99-170](), [tfjs-backend-webgpu/src/webgpu_program.ts:27-59]()

## Core Components

### WebGPUBackend Class

The `WebGPUBackend` class extends TensorFlow.js's `KernelBackend` and acts as the primary interface between the framework's operations and the WebGPU API. It manages command encoding, execution passes, GPU device and queue, tensors' GPU resources, memory lifecycle, and program pipeline caching.

Key internal members include:

- `device`: The WebGPU `GPUDevice` used for issuing commands.
- `queue`: The `GPUQueue` for submitting command buffers.
- `tensorMap`: A `DataStorage` instance mapping tensor data IDs to their GPU or CPU resources.
- `bufferManager`: Manages GPU buffer allocation, reuse, and lifecycle.
- `textureManager`: Handles GPU textures for tensor data.
- `pipelineCache`: Caches compiled `GPUComputePipeline` objects keyed by shader code for reuse.
- Command encoding state, timing measurements, and dispatch thresholds.

```mermaid
graph TB
    subgraph "WebGPUBackend Core"
        WebGPUBackend["WebGPUBackend"]
        device["GPUDevice device"]
        queue["GPUQueue queue"]
        tensorMap["DataStorage tensorMap"]
        commandEncoder["GPUCommandEncoder commandEncoder"]
        computePassEncoder["GPUComputePassEncoder computePassEncoder"]
    end

    subgraph "Memory Management"
        bufferManager["BufferManager bufferManager"]
        textureManager["TextureManager textureManager"]
        pipelineCache["pipelineCache: Map<string, GPUComputePipeline>"]
    end

    subgraph "Execution State"
        activeTimers["TimerNode[] activeTimers"]
        commandQueueOwnedIds["WeakSet<DataId> commandQueueOwnedIds"]
        querySet["GPUQuerySet querySet"]
    end

    WebGPUBackend --> device
    WebGPUBackend --> queue
    WebGPUBackend --> tensorMap
    WebGPUBackend --> commandEncoder
    WebGPUBackend --> computePassEncoder
    WebGPUBackend --> bufferManager
    WebGPUBackend --> textureManager
    WebGPUBackend --> pipelineCache
    WebGPUBackend --> activeTimers
    WebGPUBackend --> commandQueueOwnedIds
    WebGPUBackend --> querySet
```

**WebGPUBackend Internal Structure**

Important methods provided by `WebGPUBackend` include:

- `runWebGPUProgram()`: Compile and execute a WebGPU shader program with input tensors and uniforms.
- `uploadToGPU()`: Upload tensor data from CPU memory to GPU buffers.
- `read()` and `readSync()`: Download tensor data from GPU buffer to CPU synchronously or asynchronously.
- `disposeData()`: Manages releasing or delaying release of GPU buffers or textures associated with tensors.
- `startTimer()` and `endTimer()`: Profile kernel execution durations using GPU timestamp queries if supported.

Sources: [tfjs-backend-webgpu/src/backend_webgpu.ts:99-170](), [tfjs-backend-webgpu/src/backend_webgpu.ts:839-998]()

### WebGPUProgram Interface and Shader Compilation

The `WebGPUProgram` interface models a GPU compute shader program with properties defining workgroup sizes, dispatch layouts, output shapes, and shader code generation.

Programs must implement:

- `getUserCode()`: Returns WGSL code snippet to execute the kernel logic.
- Properties include `dispatchLayout` (mapping output tensor dimensions to dispatch x,y,z), `workgroupSize`, and optionally `pipeline` (compiled GPU pipeline).

Shaders are dynamically built by combining:

- Uniform and bind group declarations.
- Coordinate computation functions.
- User-provided WGSL compute shader logic.
- Compute entry point setup.

Shader compilation is handled by `compileProgram()` which creates a `GPUComputePipeline` from WGSL source.

```mermaid
graph LR
    subgraph "WebGPUProgram Components"
        outputShape["outputShape: number[]"]
        workgroupSize["workgroupSize: [number, number, number]"]
        dispatchLayout["dispatchLayout: {x: number[], y?: number[], z?: number[]}"]
        shaderKey["shaderKey: string"]
        getUserCode["getUserCode(): string"]
        pipeline["pipeline: GPUComputePipeline | Promise"]
    end

    WebGPUProgram --> outputShape
    WebGPUProgram --> workgroupSize
    WebGPUProgram --> dispatchLayout
    WebGPUProgram --> shaderKey
    WebGPUProgram --> getUserCode
    WebGPUProgram --> pipeline
```

**WebGPUProgram Interface Structure**

The `makeShader()` function synthesizes WGSL source by combining reusable snippets with the program's user code. The output produces a complete compute shader module used to create GPU pipelines.

Sources: [tfjs-backend-webgpu/src/webgpu_program.ts:27-59](), [tfjs-backend-webgpu/src/webgpu_program.ts:198-348]()

## Program Compilation and Execution Flow

### Shader Generation Pipeline

1. **Input and output infos** (tensor dtypes, shapes) and the `WebGPUProgram` are fed to shader creation.
2. `makeShader()` constructs the WGSL source with:
   - Uniforms for input tensors and configuration.
   - Coordinate computation logic.
   - User kernel computation code.
   - Compute entry point annotated with workgroup size.
3. The shader module is created using `device.createShaderModule()`.
4. A `GPUComputePipeline` is created (sync or async based on configuration).
5. The pipeline is cached to minimize recompilation.

```mermaid
flowchart TD
    InputInfo["InputInfo[] (dtype, shape)"] --> makeShader["makeShader()"]
    OutputData["OutputInfo (dtype, shape)"] --> makeShader
    WebGPUProgram["WebGPUProgram (getUserCode, uniforms)"] --> makeShader

    makeShader --> PrefixSnippets["Uniforms and Bindings"]
    makeShader --> CoordUtils["Coordinate Utilities"]
    makeShader --> ShaderUserCode["User Code"]
    makeShader --> EntryPoint["Compute Entry Point"]

    PrefixSnippets --> WGSLSrc["Combined WGSL Source"]
    CoordUtils --> WGSLSrc
    ShaderUserCode --> WGSLSrc
    EntryPoint --> WGSLSrc

    WGSLSrc --> ShaderModule["device.createShaderModule()"]
    ShaderModule --> ComputePipeline["device.createComputePipeline()"]
    ComputePipeline --> PipelineCache["Pipeline Cache for reuse"]
```

**Shader Compilation and Pipeline Creation**

Sources: [tfjs-backend-webgpu/src/webgpu_program.ts:198-348](), [tfjs-backend-webgpu/src/webgpu_program.ts:61-96]()

### Program Execution

The process of executing a compiled WebGPU program occurs as follows:

- **Tensor Upload:** Input tensors are ensured to have their data uploaded in GPU buffers via `uploadToGPU()`.
- **Bind Group Creation:** The pipeline's bind groups are created, linking GPU buffers and uniform data.
- **Command Encoder & Compute Pass Setup:** The backend ensures a `GPUCommandEncoder` and opens a `GPUComputePassEncoder` for the dispatch.
- **Dispatch:** Workgroups are dispatched based on shader configuration.
- **Compute Pass Closure:** The compute pass encoder finishes, and command buffers are submitted asynchronously via the GPU queue.

```mermaid
sequenceDiagram
    participant Backend as WebGPUBackend
    participant Program as WebGPUProgram
    participant Device as GPUDevice
    participant Queue as GPUQueue

    Backend->>Backend: uploadToGPU(input tensors)
    Backend->>Program: setup bind groups
    Backend->>Backend: ensureCommandEncoder()
    Backend->>Backend: computePassEncoder = beginComputePass()
    Backend->>Program: setPipeline(program.pipeline)
    Backend->>Program: setBindGroup()
    Backend->>Backend: dispatchWorkgroups()
    Backend->>Backend: endComputePassEncoder()
    Backend->>Queue: submit(commandEncoder)
```

**WebGPU Program Execution Sequence**

Sources: [tfjs-backend-webgpu/src/backend_webgpu.ts:836-998](), [tfjs-backend-webgpu/src/backend_webgpu.ts:904-997]()

## Memory Management

### Buffer Management

The `BufferManager` tracks GPU buffers to optimize memory reuse and reduce allocation overhead. It manages pools of free and used buffers keyed by a combination of buffer `size` and usage flags.

Core operations:

- `acquireBuffer(size, usage)` allocates a new or reuses an existing buffer matching criteria.
- `releaseBuffer(buffer)` marks a buffer as free for future reuse.
- Buffers flow through states: Created → Used → Released → Reused.

```mermaid
graph TB
    subgraph "BufferManager State"
        Create["Create GPUBuffer"]
        Used["Used Buffer Pool"]
        Released["Released Buffer"]
        Free["Free Buffer Pool"]
        Reuse["Reuse Buffer"]
    end

    Create --> Used
    Used --> Released
    Released --> Free
    Free --> Reuse
    Reuse --> Used

    acquireBuffer --> Free
    acquireBuffer --> Used
    releaseBuffer --> Free
    releaseBuffer --> Used
```

**Buffer Lifecycle Management**

The buffer key format is a string: `size_usage` where `usage` is combined WebGPU usage flags.

Sources: [tfjs-backend-webgpu/src/buffer_manager.ts:18-60](), [tfjs-backend-webgpu/src/buffer_manager.ts:62-120]()

### Tensor Data Lifecycle

Tensors in the backend transition through states managing their GPU representation and CPU copy:

- **CPU Only**: Holds CPU memory (`TensorData.values`) without a GPU resource.
- **GPU Uploaded**: Holds both CPU values and GPU resource.
- **GPU Only**: CPU values cleared, only GPU resource remains.
- **Disposed**: Resource released.

Methods like `uploadToGPU()`, `read()`, and `disposeData()` trigger transitions between these states to manage memory efficiently.

```mermaid
stateDiagram-v2
    [*] --> CPUOnly : write()
    CPUOnly --> GPUUploaded : uploadToGPU()
    GPUUploaded --> GPUOnly : clear CPU values
    GPUOnly --> GPUUploaded : read()/readSync() (download CPU)
    GPUUploaded --> Disposed : disposeData()
    GPUOnly --> Disposed : disposeData()
    Disposed --> [*]

    note right of CPUOnly : values != null\nresource == null
    note right of GPUUploaded : values != null\nresource != null
    note right of GPUOnly : values == null\nresource != null
```

**Tensor Data State Transitions**

Sources: [tfjs-backend-webgpu/src/backend_webgpu.ts:736-783](), [tfjs-backend-webgpu/src/backend_webgpu.ts:508-537]()

## Kernel System

### Kernel Registration and Implementations

The WebGPU backend registers kernel implementations to handle TensorFlow.js operations. These registrations link kernel names to WebGPU-specific implementations.

```mermaid
graph TB
    subgraph "Kernel Registration"
        registerAllKernels["register_all_kernels.ts"]
        kernelConfigs["KernelConfig[]"]
        registerKernel["registerKernel()"]
    end

    subgraph "Kernel Examples"
        BatchMatMul["BatchMatMul"]
        Conv2D["Conv2D"]
        Add["Add (BinaryOp)"]
        Relu["Relu (UnaryOp)"]
        MatMul["MatMul"]
    end

    subgraph "Programs"
        MatMulPackedProgram["MatMulPackedProgram"]
        Conv2DNaiveProgram["Conv2DNaiveProgram"]
        BinaryOpProgram["BinaryOpProgram"]
        UnaryOpProgram["UnaryOpProgram"]
    end

    registerAllKernels --> kernelConfigs
    kernelConfigs --> registerKernel

    BatchMatMul --> MatMulPackedProgram
    Conv2D --> Conv2DNaiveProgram
    Add --> BinaryOpProgram
    Relu --> UnaryOpProgram
```

**Kernel Registration and Binding**

Sources: [tfjs-backend-webgpu/src/register_all_kernels.ts:183-350](), [tfjs-backend-webgpu/src/kernels/BatchMatMul_impl.ts:43-53]()

### Specialized Compute Shader Programs

Specialized program classes implement different types of operations efficiently:

| Program Class             | Use Case                     | Characteristics                                |
|--------------------------|------------------------------|-----------------------------------------------|
| `MatMulPackedProgram`    | Matrix multiplication         | Uses tiled compute, shared memory optimization|
| `MatMulSplitKProgram`    | Large matrix inner dim split | Uses atomic adds and split-K parallelism      |
| `MatMulReduceProgram`    | Small output size matmul      | Reduce approach for small workloads            |
| `Conv2DNaiveProgram`     | Convolution operations        | Direct convolution compute shader              |
| `BinaryOpProgram`        | Element-wise binary ops       | Vectorized element operations with broadcasting|
| `UnaryOpProgram`         | Element-wise unary ops        | Simple element transformations                  |

Sources: [tfjs-backend-webgpu/src/matmul_packed_webgpu.ts:140-221](), [tfjs-backend-webgpu/src/conv2d_naive_webgpu.ts](), [tfjs-backend-webgpu/src/binary_op_webgpu.ts:24-82]()

## Configuration and Optimization

### Environment Flags

Several environment flags control WebGPU backend behavior, which can be modified via TensorFlow.js environment configuration.

```mermaid
graph TB
    subgraph "Performance Flags"
        DEFERRED_SUBMIT["WEBGPU_DEFERRED_SUBMIT_BATCH_SIZE\nDefault: 15"]
        CPU_FORWARD["WEBGPU_CPU_FORWARD\nDefault: true"]
        MATMUL_PROGRAM_TYPE["WEBGPU_MATMUL_PROGRAM_TYPE\nDefault: -1 (auto)"]
    end

    subgraph "Feature Flags"
        LOW_POWER_GPU["WEBGPU_USE_LOW_POWER_GPU\nDefault: false"]
        NAIVE_CONV2D_TRANSPOSE["WEBGPU_USE_NAIVE_CONV2D_TRANSPOSE\nDefault: true"]
        IMPORT_EXTERNAL_TEXTURE["WEBGPU_IMPORT_EXTERNAL_TEXTURE\nDefault: true"]
    end

    subgraph "Debug Flags"
        PRINT_SHADER["WEBGPU_PRINT_SHADER\nDefault: ''"]
        USE_PROFILE_TOOL["WEBGPU_USE_PROFILE_TOOL\nDefault: false"]
        ENGINE_COMPILE_ONLY["WEBGPU_ENGINE_COMPILE_ONLY\nDefault: false"]
    end

    subgraph "Threshold Flags"
        CPU_HANDOFF_SIZE["WEBGPU_CPU_HANDOFF_SIZE_THRESHOLD\nDefault: 1000"]
        WORKGROUPS_THRESHOLD["WEBGPU_THRESHOLD_TO_INCREASE_WORKGROUPS_FOR_MATMUL\nDefault: -1"]
    end
```

These flags control aspects like batching of GPU dispatch calls, CPU fallback for small tensor workloads, matmul program selection, GPU power preference, shader debugging, and profiling options.

Sources: [tfjs-backend-webgpu/src/flags_webgpu.ts:22-96]()

### Adapter and Device Selection

The backend selects a GPU device and adapter information using the browser's `navigator.gpu.requestAdapter()` API. It can request either a high performance or low power GPU based on flags.

Adapter info is wrapped in the `AdapterInfo` class which exposes:

- Device vendor (e.g., Intel GPU generation)
- Supported WebGPU features such as timestamp queries
- Limits like maximum workgroup size and buffer size

This information influences backend thresholds, workgroup sizing, and available profiling features.

```mermaid
graph LR
    requestAdapter["navigator.gpu.requestAdapter()"]
    AdapterInfo["AdapterInfo class"]
    lowPowerGPU["Low Power GPU Requested"]
    highPerfGPU["High Performance GPU Requested"]

    DeviceCapabilities["Capabilities (timestamp-query, max workgroups, buffer size)"]

    requestAdapter --> AdapterInfo
    AdapterInfo --> lowPowerGPU
    AdapterInfo --> highPerfGPU
    AdapterInfo --> DeviceCapabilities
```

Sources: [tfjs-backend-webgpu/src/backend_webgpu.ts:136-170](), [tfjs-backend-webgpu/src/adapter_info.ts]()

---

# Summary

The TensorFlow.js WebGPU backend modernizes GPU computation by leveraging WebGPU's flexible compute shaders and resource management. It integrates tightly with the core TensorFlow.js architecture via the `WebGPUBackend` class, manages GPU memory efficiently through `BufferManager` and `TextureManager`, and supports a rich set of optimized kernel implementations that compile to WGSL shaders.

This results in improved performance and enables advanced operations that exceed WebGL capabilities, while maintaining smooth interoperability and fallback paths through environment flags and CPU forwarding mechanisms.

Sources:  
- [tfjs-backend-webgpu/src/backend_webgpu.ts:1-170, 508-537, 736-783, 839-998]()  
- [tfjs-backend-webgpu/src/webgpu_program.ts:18-59, 198-348, 61-96]()  
- [tfjs-backend-webgpu/src/register_all_kernels.ts:183-350]()  
- [tfjs-backend-webgpu/src/kernels/BatchMatMul_impl.ts:43-53]()  
- [tfjs-backend-webgpu/src/buffer_manager.ts:18-60, 62-120]()  
- [tfjs-backend-webgpu/src/flags_webgpu.ts:22-96]()  
- [tfjs-backend-webgpu/src/adapter_info.ts]()  
- [tfjs-backend-webgpu/src/matmul_packed_webgpu.ts:140-221]()

---

# Page: WebAssembly Backend

# WebAssembly Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [tfjs-backend-wasm/README.md](tfjs-backend-wasm/README.md)
- [tfjs-backend-wasm/scripts/build-wasm.sh](tfjs-backend-wasm/scripts/build-wasm.sh)
- [tfjs-backend-wasm/src/backend_wasm.ts](tfjs-backend-wasm/src/backend_wasm.ts)
- [tfjs-backend-wasm/src/cc/BUILD.bazel](tfjs-backend-wasm/src/cc/BUILD.bazel)
- [tfjs-backend-wasm/src/cc/backend.cc](tfjs-backend-wasm/src/cc/backend.cc)
- [tfjs-backend-wasm/src/cc/backend.h](tfjs-backend-wasm/src/cc/backend.h)
- [tfjs-backend-wasm/src/cc/batch_mat_mul_impl.cc](tfjs-backend-wasm/src/cc/batch_mat_mul_impl.cc)
- [tfjs-backend-wasm/src/cc/binary.h](tfjs-backend-wasm/src/cc/binary.h)
- [tfjs-backend-wasm/src/cc/conv2d_impl.cc](tfjs-backend-wasm/src/cc/conv2d_impl.cc)
- [tfjs-backend-wasm/src/cc/kernels/Add.cc](tfjs-backend-wasm/src/cc/kernels/Add.cc)
- [tfjs-backend-wasm/src/cc/kernels/AvgPool3D.cc](tfjs-backend-wasm/src/cc/kernels/AvgPool3D.cc)
- [tfjs-backend-wasm/src/cc/kernels/BatchMatMul.cc](tfjs-backend-wasm/src/cc/kernels/BatchMatMul.cc)
- [tfjs-backend-wasm/src/cc/kernels/FusedBatchNorm.cc](tfjs-backend-wasm/src/cc/kernels/FusedBatchNorm.cc)
- [tfjs-backend-wasm/src/cc/kernels/Max.cc](tfjs-backend-wasm/src/cc/kernels/Max.cc)
- [tfjs-backend-wasm/src/cc/kernels/MaxPool3D.cc](tfjs-backend-wasm/src/cc/kernels/MaxPool3D.cc)
- [tfjs-backend-wasm/src/cc/kernels/MaxPool3DGrad.cc](tfjs-backend-wasm/src/cc/kernels/MaxPool3DGrad.cc)
- [tfjs-backend-wasm/src/cc/kernels/MaxPoolGrad.cc](tfjs-backend-wasm/src/cc/kernels/MaxPoolGrad.cc)
- [tfjs-backend-wasm/src/cc/kernels/MaxPoolWithArgmax.cc](tfjs-backend-wasm/src/cc/kernels/MaxPoolWithArgmax.cc)
- [tfjs-backend-wasm/src/cc/kernels/Min.cc](tfjs-backend-wasm/src/cc/kernels/Min.cc)
- [tfjs-backend-wasm/src/cc/kernels/Prelu.cc](tfjs-backend-wasm/src/cc/kernels/Prelu.cc)
- [tfjs-backend-wasm/src/cc/kernels/Reverse.cc](tfjs-backend-wasm/src/cc/kernels/Reverse.cc)
- [tfjs-backend-wasm/src/cc/kernels/Sub.cc](tfjs-backend-wasm/src/cc/kernels/Sub.cc)
- [tfjs-backend-wasm/src/cc/kernels/Transpose.cc](tfjs-backend-wasm/src/cc/kernels/Transpose.cc)
- [tfjs-backend-wasm/src/cc/pool3d_impl.h](tfjs-backend-wasm/src/cc/pool3d_impl.h)
- [tfjs-backend-wasm/src/cc/prelu_impl.cc](tfjs-backend-wasm/src/cc/prelu_impl.cc)
- [tfjs-backend-wasm/src/cc/unary.h](tfjs-backend-wasm/src/cc/unary.h)
- [tfjs-backend-wasm/src/cc/util.cc](tfjs-backend-wasm/src/cc/util.cc)
- [tfjs-backend-wasm/src/cc/util.h](tfjs-backend-wasm/src/cc/util.h)
- [tfjs-backend-wasm/src/index.ts](tfjs-backend-wasm/src/index.ts)
- [tfjs-backend-wasm/src/index_test.ts](tfjs-backend-wasm/src/index_test.ts)
- [tfjs-backend-wasm/src/kernels/Identity.ts](tfjs-backend-wasm/src/kernels/Identity.ts)
- [tfjs-backend-wasm/src/kernels/MaxPoolWithArgmax.ts](tfjs-backend-wasm/src/kernels/MaxPoolWithArgmax.ts)
- [tfjs-backend-wasm/src/kernels/Reverse.ts](tfjs-backend-wasm/src/kernels/Reverse.ts)
- [tfjs-backend-wasm/src/register_all_kernels.ts](tfjs-backend-wasm/src/register_all_kernels.ts)
- [tfjs-backend-wasm/src/setup_test.ts](tfjs-backend-wasm/src/setup_test.ts)
- [tfjs-backend-wasm/starter/parcel/README.md](tfjs-backend-wasm/starter/parcel/README.md)
- [tfjs-backend-wasm/starter/parcel/index.html](tfjs-backend-wasm/starter/parcel/index.html)
- [tfjs-backend-wasm/starter/parcel/index.js](tfjs-backend-wasm/starter/parcel/index.js)
- [tfjs-backend-wasm/starter/parcel/package.json](tfjs-backend-wasm/starter/parcel/package.json)
- [tfjs-backend-wasm/starter/parcel/yarn.lock](tfjs-backend-wasm/starter/parcel/yarn.lock)
- [tfjs-backend-wasm/starter/webpack/README.md](tfjs-backend-wasm/starter/webpack/README.md)
- [tfjs-backend-wasm/starter/webpack/package.json](tfjs-backend-wasm/starter/webpack/package.json)
- [tfjs-backend-wasm/starter/webpack/src/index.js](tfjs-backend-wasm/starter/webpack/src/index.js)
- [tfjs-backend-wasm/starter/webpack/webpack.config.js](tfjs-backend-wasm/starter/webpack/webpack.config.js)
- [tfjs-backend-wasm/starter/webpack/yarn.lock](tfjs-backend-wasm/starter/webpack/yarn.lock)
- [tfjs-backend-wasm/wasm-out/tfjs-backend-wasm-threaded-simd.d.ts](tfjs-backend-wasm/wasm-out/tfjs-backend-wasm-threaded-simd.d.ts)
- [tfjs-backend-wasm/wasm-out/tfjs-backend-wasm.d.ts](tfjs-backend-wasm/wasm-out/tfjs-backend-wasm.d.ts)
- [tfjs-core/src/backends/backend_util.ts](tfjs-core/src/backends/backend_util.ts)

</details>



The WebAssembly Backend (`tfjs-backend-wasm`) for TensorFlow.js provides a high-performance CPU execution environment by leveraging WebAssembly (WASM) technology. It compiles critical neural network operations from C++ to WASM, enabling nearly native speeds for CPU-bound tasks in the browser. The backend incorporates advanced optimizations such as SIMD vectorization and multi-threading support via XNNPACK to maximize throughput on modern CPU architectures.

This leaf page documents the design, implementation, data flow, and key code entities of the WASM backend, providing details suitable for developers maintaining or extending this component. For GPU-based computation, refer to the WebGL backend (2.1) or WebGPU backend (2.2).

---

## Architecture Overview

The WebAssembly Backend bridges the JavaScript TensorFlow.js core and highly optimized C++ kernel implementations compiled to WASM binaries. The system interfaces include WASM module loading, memory management, kernel registration, and runtime execution.

### High-Level Components

```mermaid
graph TB
    subgraph "JavaScript Layer"
        BackendWasm["BackendWasm (class)"]
        KernelRegistry["register_all_kernels.ts"]
        TensorOps["TensorFlow.js Core Operations"]
    end
    
    subgraph "WASM Interface Layer"
        WasmModule["BackendWasmModule Interface"]
        WasmFactory["wasmFactory / wasmFactoryThreadedSimd"]
        InitSystem["init() Initialization System"]
    end
    
    subgraph "C++ Kernel Layer"
        KernelImplementations["C++ Kernel Implementations (*.cc)"]
        XNNPACK["XNNPACK Library (Optimized CPU Kernels)"]
        BackendCode["backend.h / backend.cc"]
    end
    
    subgraph "WebAssembly Binaries"
        VanillaWasm["tfjs-backend-wasm.wasm (vanilla)"]
        SimdWasm["tfjs-backend-wasm-simd.wasm (SIMD)"] 
        ThreadedWasm["tfjs-backend-wasm-threaded-simd.wasm (SIMD + Threads)"]
    end
    
    TensorOps --> BackendWasm
    BackendWasm --> WasmModule
    KernelRegistry --> BackendWasm
    
    WasmFactory --> InitSystem
    InitSystem --> WasmModule
    WasmModule --> KernelImplementations
    KernelImplementations --> XNNPACK
    BackendCode --> KernelImplementations
    
    InitSystem -.-> VanillaWasm
    InitSystem -.-> SimdWasm
    InitSystem -.-> ThreadedWasm
```

- **`BackendWasm` class** (TypeScript): Implements the `KernelBackend` interface to manage WASM memory, tensor data, and kernel dispatch. It acts as the JavaScript gateway to the WASM runtime.
- **Kernel Registration (`register_all_kernels.ts`)**: Registers WASM backend kernel implementations to TensorFlow.js core for supported ops.
- **`init()` function**: Detects runtime capabilities to load the appropriate WASM binary variant.
- **C++ Kernels**: Implemented under `src/cc/kernels/*.cc`, compiled to WASM using Bazel and Emscripten.
- **XNNPACK library**: Provides highly optimized floating-point neural network operators with SIMD and threadpool support.

_Sources: [src/backend_wasm.ts:50-236](), [src/register_all_kernels.ts:17-343]()_

---

## Backend Initialization and Module Loading

### WASM Binary Variants and Environment Detection

The backend supports multiple WebAssembly binaries for broad compatibility and maximal optimization:

| Binary                         | SIMD Support | Threading Support | Typical Usage                               |
| ------------------------------ | ------------ | ----------------- | ------------------------------------------- |
| `tfjs-backend-wasm.wasm`       | None         | None              | Fallback for older or incompatible browsers |
| `tfjs-backend-wasm-simd.wasm`  | Yes          | No                | Modern browsers supporting SIMD             |
| `tfjs-backend-wasm-threaded-simd.wasm` | Yes    | Yes               | Browsers supporting SIMD + multi-threading  |

The `init()` function detects asynchronously whether the environment supports SIMD and multithreading via:

- `env().getAsync('WASM_HAS_SIMD_SUPPORT')`
- `env().getAsync('WASM_HAS_MULTITHREAD_SUPPORT')`

Based on these flags, it loads the correct WASM variant.

### Initialization Flow Diagram

```mermaid
graph TD
    InitCall["`init()` Called"]
    CapCheck["Detect SIMD & Threading Support"]
    SelectBinary["Select WASM Binary File"]
    WasmFactory["Instantiate wasmFactory or wasmFactoryThreadedSimd"]
    ModuleLoad["Load & Instantiate WASM Module"]
    BackendCreate["Create `BackendWasm` instance"]

    InitCall --> CapCheck
    CapCheck --> SelectBinary
    SelectBinary --> WasmFactory
    WasmFactory --> ModuleLoad
    ModuleLoad --> BackendCreate

    CapCheck -.-> EnvFlags["`env().getAsync('WASM_HAS_SIMD_SUPPORT')`<br>`env().getAsync('WASM_HAS_MULTITHREAD_SUPPORT')`"]
```

During initialization, a file locator function (`factoryConfig.locateFile`) resolves paths to the WASM binaries and worker scripts to support different serving scenarios.

_Sources: [src/backend_wasm.ts:295-402]()_

---

## Memory Management System

Efficient memory management is critical due to the separate WASM heap. The backend tracks tensor data allocations using unique `DataId` objects mapped to their WASM memory offsets and metadata.

### Tensor Data Structures and Memory Flow

```mermaid
graph LR
    subgraph "JavaScript Layer"
        DataId["`DataId` (opaque JS object)"]
        DataMap["`dataIdMap: DataStorage<TensorData>`"]
    end

    subgraph "WASM Heap Memory"
        Malloc["`wasm._malloc(numBytes)`"]
        MemoryOffset["Memory Offset (pointer)"]
        TensorData["Raw Tensor Buffer"]
        Free["`wasm._free(memoryOffset)`"]
    end

    subgraph "WASM Module API"
        RegisterTensor["`wasm.tfjs.registerTensor(id, size, memoryOffset)`"]
        DisposeData["`wasm.tfjs.disposeData(id)`"]
    end

    DataId --> DataMap
    DataMap --> MemoryOffset
    Malloc --> MemoryOffset
    MemoryOffset --> TensorData
    Free --> MemoryOffset
    RegisterTensor --> MemoryOffset
    DisposeData --> MemoryOffset
```

- **TensorData interface** tracks:

```typescript
interface TensorData {
  id: number;
  memoryOffset: number;
  shape: number[];
  dtype: DataType;
  refCount: number;
  stringBytes?: Uint8Array[]; // for string tensors
}
```

- On weight assignment (`write()`), memory is allocated via `wasm._malloc()` and registered with the WASM side.
- Reference counting is used for lifetime management; when refCount reaches zero, memory is freed.
- String tensors have their encoded bytes stored separately since WASM heap stores only raw buffers.

_Sources: [src/backend_wasm.ts:38-112](), [src/backend_wasm.ts:145-158]()_

---

## Kernel System Architecture

The WASM backend implements TensorFlow.js kernels by bridging TypeScript kernel registration and C++ kernel implementations compiled into the WASM module.

### Kernel Registration and Execution Flow

```mermaid
graph TB
    subgraph "TypeScript Kernel Layer"
        KernelConfigs["KernelConfig array"]
        RegisterKernel["`registerKernel()` calls"]
        KernelFunctions["Kernel functions (*.ts)"]
    end
    
    subgraph "C++ Kernel Layer"
        CppKernelFiles["C++ kernel source (*.cc)"]
        EmscriptenKeepAlive["`EMSCRIPTEN_KEEPALIVE` macros"]
        CwrapFunctions["`cwrap()` JS wrappers"]
    end
    
    subgraph "WASM Binary"
        CompiledKernels["Compiled C++ kernel functions"]
    end

    KernelConfigs --> RegisterKernel
    KernelFunctions --> KernelConfigs
    KernelFunctions --> CwrapFunctions
    CwrapFunctions --> CppKernelFiles
    CppKernelFiles --> EmscriptenKeepAlive
    EmscriptenKeepAlive --> CompiledKernels
```

- Kernel functions defined in TypeScript use `cwrap()` to call into WASM-exported C++ functions.
- Kernels are registered via `register_all_kernels.ts` to bind the WASM backend implementations with the TFJS core.
- Each kernel typically follows this pattern:
  1. Setup a `cwrap()` binding to a C++ function.
  2. Extract tensor data IDs to get WASM memory pointers.
  3. Call the WASM function with necessary pointers and parameters.
  4. Return a newly created output tensor.

For example, the `Add` kernel is implemented with C++ code in `src/cc/kernels/Add.cc`, exposed in `register_all_kernels.ts`.

_Sources: [src/register_all_kernels.ts:17-343](), [src/cc/BUILD.bazel:8-11]()_

---

## Build System and WebAssembly Compilation

### Bazel Build Configuration for WASM Backend

The WASM backend is built using Bazel, which invokes Emscripten to compile C++ kernel implementations into WebAssembly binaries. There are three main build targets producing distinct WASM binaries:

```mermaid
graph TB
    subgraph "C++ Sources"
        BackendCC["backend.cc"]
        KernelSources["KERNELS_WITH_KEEPALIVE (kernels/*.cc)"]
        PreJS["pre.js"]
        PostJS["post.js"]
    end
    
    subgraph "Build Targets"
        VanillaBinary["tfjs-backend-wasm.js (.wasm included)"]
        SimdBinary["tfjs-backend-wasm-simd.js"]
        ThreadedBinary["tfjs-backend-wasm-threaded-simd.js"]
    end
    
    subgraph "Dependencies"
        AllKernels[":all_kernels"]
        BackendLib[":backend"]
        XNNPACK["@xnnpack//:xnnpack_for_tfjs"]
    end
    
    subgraph "Emscripten Flags"
        BaseFlags["ALLOW_MEMORY_GROWTH=1, MAXIMUM_MEMORY=4GB, EXPORT_NAME, MODULARIZE,..."]
        SimdFlags["-msimd128 (SIMD enabled)"]
        ThreadFlags["-msimd128, -pthread, USE_PTHREADS=1 (multithreading enabled)"]
    end
    
    BackendCC --> VanillaBinary
    KernelSources --> VanillaBinary
    AllKernels --> VanillaBinary
    BackendLib --> VanillaBinary
    XNNPACK --> AllKernels
    BaseFlags --> VanillaBinary
    
    BackendCC --> SimdBinary
    KernelSources --> SimdBinary
    BaseFlags --> SimdBinary
    SimdFlags --> SimdBinary
    AllKernels --> SimdBinary
    BackendLib --> SimdBinary
    
    BackendCC --> ThreadedBinary
    KernelSources --> ThreadedBinary
    BaseFlags --> ThreadedBinary
    SimdFlags --> ThreadedBinary
    ThreadFlags --> ThreadedBinary
    AllKernels --> ThreadedBinary
    BackendLib --> ThreadedBinary
```

- The build outputs are `.js` loaders plus corresponding `.wasm` binaries.
- Flags like `ALLOW_MEMORY_GROWTH=1` permit dynamic memory allocation.
- Threaded build pre-creates 8 web worker threads (maxXNNPACK threadpool size).

_Sources: [src/cc/BUILD.bazel:13-95]()_

---

## Performance Optimizations

### XNNPACK Integration for High Efficiency

```mermaid
graph LR
    subgraph "High-Level Tensor ops"
        Conv2D["conv2d"]
        DepthwiseConv2D["depthwiseConv2dNative"]
        BatchMatMul["batchMatMul"]
        Pooling["maxPool / avgPool"]
    end
    
    subgraph "XNNPACK Library"
        XnnOps["Optimized Neural Network Ops"]
        SIMD["SIMD vectorization"]
        ThreadPool["ThreadPool (PThreads)"]
    end

    subgraph "Hardware"
        CPUCores["CPU Cores"]
        SIMDUnits["SIMD Units"]
    end
    
    Conv2D --> XnnOps
    DepthwiseConv2D --> XnnOps
    BatchMatMul --> XnnOps
    Pooling --> XnnOps
    
    XnnOps --> SIMD
    XnnOps --> ThreadPool
    
    SIMD --> SIMDUnits
    ThreadPool --> CPUCores
```

- Core convolutions and batch matrix multiplications leverage XNNPACK for hardware-optimized implementations.
- SIMD instructions boost vectorized floating-point math.
- Multi-threading with PThreads accelerates parallel workloads, configurable with user threads count.

_Sources: [README.md:144-146](), [src/cc/BUILD.bazel:130-180]()_

### Configurable Thread Count

The backend exposes APIs to control the XNNPACK thread pool size:

```mermaid
graph TD
    SetThreadsCall["setThreadsCount(numThreads)"]
    BackendInit["tf.setBackend('wasm')"]
    InitializeThreads["initWithThreadsCount(threadsCount)"]
    GetThreadsCountCall["getThreadsCount()"]

    SetThreadsCall --> BackendInit
    BackendInit --> InitializeThreads
    InitializeThreads --> GetThreadsCountCall

    DefaultThreads["Default: Number of logical CPU cores"]
    DefaultThreads -.-> InitializeThreads
```

- `setThreadsCount` must be called before `tf.setBackend('wasm')`.
- `getThreadsCount` returns the actual number of threads used after initialization.
- By default, the thread count is set to the number of logical cores, capped by a max of 8 workers.

_Sources: [src/backend_wasm.ts:518-538]()_

---

## Configuration and WASM Path Management

### Setting WASM Binary Paths

To locate WASM binary files and worker scripts, users can configure paths:

```mermaid
graph TD
    SetWasmPathsCall["setWasmPaths(pathPrefix | fileMap)"]
    PathTypeCheck{"pathPrefix or fileMap?"}
    StringPath["String prefix directory for WASM binaries"]
    FileMap["File map object with named binaries"]
    ResolvePaths["getPathToWasmBinary() resolves full paths"]
    FinalPaths["Final resolved WASM binary paths"]

    SetWasmPathsCall --> PathTypeCheck
    PathTypeCheck -->|string| StringPath
    PathTypeCheck -->|object| FileMap
    StringPath --> ResolvePaths
    FileMap --> ResolvePaths
    ResolvePaths --> FinalPaths
    
    WasmFiles["'tfjs-backend-wasm.wasm'<br>'tfjs-backend-wasm-simd.wasm'<br>'tfjs-backend-wasm-threaded-simd.wasm'"]
    WasmFiles --> ResolvePaths
```

- `setWasmPaths` accepts:
  - A string directory path prefix containing all WASM binaries.
  - A file map object specifying custom URLs for each binary.
- This mechanism supports different deployment scenarios including CDN hosting or local serving.
- The default path is relative to the main JavaScript file.
- For non-fetch environments, the `usePlatformFetch` flag can be set to utilize platform-specific fetch APIs.

_Sources: [src/backend_wasm.ts:478-507](), [src/backend_wasm.ts:263-286]()_

---

## Testing Infrastructure

The WASM backend includes extensive tests, with carefully curated test filters supporting operations implemented by the WASM backend. Unsupported features like complex numbers or gradients are excluded.

- Tests register a special WASM test environment.
- Coverage includes tensor write/read, large buffer allocations (2GB+), and kernel execution correctness.
- Backend initialization tests verify invalid path handling and platform-specific fetch behavior.
- The test setup imports core chained ops and gradients to maximize coverage of supported kernels.

_Sources: [src/setup_test.ts:34-140](), [src/index_test.ts:18-212]()_

---

# Summary

The WebAssembly backend of TensorFlow.js offers a modern and high-performance CPU execution path by compiling C++ kernels to WASM using Emscripten and Bazel, optimized with SIMD and threading through XNNPACK. It is implemented with a robust memory management layer on the WASM heap and provides a comprehensive kernel set registered in TypeScript. The backend supports dynamic configuration of WASM binary paths and thread counts, allowing flexible deployment to various environments while achieving near-native speed on CPUs.

# References

- `BackendWasm` class implementation: [tfjs-backend-wasm/src/backend_wasm.ts:38-236]()
- Kernel registration and cwrap bindings: [tfjs-backend-wasm/src/register_all_kernels.ts:17-343]()
- WASM build rules and flags: [tfjs-backend-wasm/src/cc/BUILD.bazel:13-95]()
- WASM backend README usage and configuration: [tfjs-backend-wasm/README.md:1-211]()
- Backend testing and initialization tests: [tfjs-backend-wasm/src/setup_test.ts:34-140](), [tfjs-backend-wasm/src/index_test.ts:18-212]()

---

*This page is a leaf in the Core Architecture section focused solely on the WebAssembly backend.*

---

# Page: Node.js Backends

# Node.js Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/tag-version.js](scripts/tag-version.js)
- [tfjs-backend-nodegl/README.md](tfjs-backend-nodegl/README.md)
- [tfjs-backend-nodegl/demo/README.md](tfjs-backend-nodegl/demo/README.md)
- [tfjs-backend-nodegl/demo/dog.jpg](tfjs-backend-nodegl/demo/dog.jpg)
- [tfjs-backend-nodegl/demo/package.json](tfjs-backend-nodegl/demo/package.json)
- [tfjs-backend-nodegl/demo/run_mobilenet_inference.js](tfjs-backend-nodegl/demo/run_mobilenet_inference.js)
- [tfjs-backend-nodegl/demo/yarn.lock](tfjs-backend-nodegl/demo/yarn.lock)
- [tfjs-backend-nodegl/package.json](tfjs-backend-nodegl/package.json)
- [tfjs-backend-nodegl/src/index.ts](tfjs-backend-nodegl/src/index.ts)
- [tfjs-backend-nodegl/src/run_tests.ts](tfjs-backend-nodegl/src/run_tests.ts)
- [tfjs-backend-nodegl/src/version.ts](tfjs-backend-nodegl/src/version.ts)
- [tfjs-backend-nodegl/tasks.json](tfjs-backend-nodegl/tasks.json)
- [tfjs-backend-nodegl/yarn.lock](tfjs-backend-nodegl/yarn.lock)
- [tfjs-data/.npmignore](tfjs-data/.npmignore)
- [tfjs-data/README.md](tfjs-data/README.md)
- [tfjs-data/ROADMAP.md](tfjs-data/ROADMAP.md)
- [tfjs-data/demo/boston-housing/README.md](tfjs-data/demo/boston-housing/README.md)
- [tfjs-data/demo/boston-housing/data.ts](tfjs-data/demo/boston-housing/data.ts)
- [tfjs-data/src/sources/file_data_source.ts](tfjs-data/src/sources/file_data_source.ts)
- [tfjs-data/src/util/source_util.ts](tfjs-data/src/util/source_util.ts)
- [tfjs-node-gpu/package.json](tfjs-node-gpu/package.json)
- [tfjs-node-gpu/yarn.lock](tfjs-node-gpu/yarn.lock)
- [tfjs-node/DEVELOPMENT.md](tfjs-node/DEVELOPMENT.md)
- [tfjs-node/README.md](tfjs-node/README.md)
- [tfjs-node/WINDOWS_TROUBLESHOOTING.md](tfjs-node/WINDOWS_TROUBLESHOOTING.md)
- [tfjs-node/binding.gyp](tfjs-node/binding.gyp)
- [tfjs-node/binding/tfjs_backend.cc](tfjs-node/binding/tfjs_backend.cc)
- [tfjs-node/binding/tfjs_backend.h](tfjs-node/binding/tfjs_backend.h)
- [tfjs-node/binding/tfjs_binding.cc](tfjs-node/binding/tfjs_binding.cc)
- [tfjs-node/binding/utils.h](tfjs-node/binding/utils.h)
- [tfjs-node/package.json](tfjs-node/package.json)
- [tfjs-node/scripts/custom-binary.sample.json](tfjs-node/scripts/custom-binary.sample.json)
- [tfjs-node/scripts/deps-constants.js](tfjs-node/scripts/deps-constants.js)
- [tfjs-node/scripts/deps-stage.js](tfjs-node/scripts/deps-stage.js)
- [tfjs-node/scripts/get-addon-name.js](tfjs-node/scripts/get-addon-name.js)
- [tfjs-node/scripts/install.js](tfjs-node/scripts/install.js)
- [tfjs-node/scripts/make-version](tfjs-node/scripts/make-version)
- [tfjs-node/src/callbacks.ts](tfjs-node/src/callbacks.ts)
- [tfjs-node/src/canvas_test.ts](tfjs-node/src/canvas_test.ts)
- [tfjs-node/src/image.ts](tfjs-node/src/image.ts)
- [tfjs-node/src/image_test.ts](tfjs-node/src/image_test.ts)
- [tfjs-node/src/io/file_system.ts](tfjs-node/src/io/file_system.ts)
- [tfjs-node/src/io/file_system_test.ts](tfjs-node/src/io/file_system_test.ts)
- [tfjs-node/src/io/io_utils.ts](tfjs-node/src/io/io_utils.ts)
- [tfjs-node/src/io/node_http.ts](tfjs-node/src/io/node_http.ts)
- [tfjs-node/src/io/node_http_test.ts](tfjs-node/src/io/node_http_test.ts)
- [tfjs-node/src/kernels/FlipLeftRight.ts](tfjs-node/src/kernels/FlipLeftRight.ts)
- [tfjs-node/src/node.ts](tfjs-node/src/node.ts)
- [tfjs-node/src/nodejs_kernel_backend.ts](tfjs-node/src/nodejs_kernel_backend.ts)
- [tfjs-node/src/nodejs_kernel_backend_test.ts](tfjs-node/src/nodejs_kernel_backend_test.ts)
- [tfjs-node/src/register_all_kernels.ts](tfjs-node/src/register_all_kernels.ts)
- [tfjs-node/src/saved_model.ts](tfjs-node/src/saved_model.ts)
- [tfjs-node/src/saved_model_test.ts](tfjs-node/src/saved_model_test.ts)
- [tfjs-node/src/tfjs_binding.ts](tfjs-node/src/tfjs_binding.ts)
- [tfjs-node/src/version.ts](tfjs-node/src/version.ts)
- [tfjs-node/yarn.lock](tfjs-node/yarn.lock)
- [tfjs/package.json](tfjs/package.json)
- [tfjs/src/version.ts](tfjs/src/version.ts)
- [tfjs/yarn.lock](tfjs/yarn.lock)

</details>



The Node.js backends for TensorFlow.js enable execution of machine learning models within Node.js environments by leveraging the native TensorFlow C++ library through a robust binding layer. Unlike browser-based backends that execute operations in JavaScript, WebAssembly, or WebGL, the Node.js backends delegate computation directly to TensorFlow's highly-optimized native implementation, significantly boosting performance for server-side applications.

For details on browser-focused backends, see the related pages on [WebGL Backend](#2.1), [WebGPU Backend](#2.2), and [WebAssembly Backend](#2.3).

## Overview

TensorFlow.js offers two primary Node.js backend packages designed for different hardware environments:

- **`@tensorflow/tfjs-node`**: CPU-only backend for Node.js applications.
- **`@tensorflow/tfjs-node-gpu`**: GPU-accelerated backend harnessing CUDA-capable NVIDIA GPUs.

Both packages implement the same TensorFlow.js core API, diverging in how hardware resources are utilized to execute tensor operations. They serve critical roles in server-side ML workflows requiring speed and scalability.

| Package                | Hardware Support       | Installation Complexity       |
|------------------------|-----------------------|-------------------------------|
| `@tensorflow/tfjs-node`      | CPU only              | Simple                       |
| `@tensorflow/tfjs-node-gpu`  | CPU + CUDA GPU        | Requires CUDA/cuDNN setup    |

Sources: [tfjs-node/package.json](), [tfjs-node-gpu/package.json]()

---

## Architecture

### TensorFlow.js Node.js Backend Architecture

```mermaid
flowchart TD
    subgraph TensorFlow_js_Ecosystem
        tfjs_core["tfjs-core: Tensor API & Ops"]
        kernel_registry["Kernel Registry"]
        dispatcher["Operation Dispatcher"]
    end

    subgraph NodeJS_Backend
        backend_cls["NodeJSKernelBackend Class"]
        napi_binding["N-API Native Binding Layer"]
        proto_interface["Protocol Buffer Interface"]
        tfjs_binding_cpp["tfjs_binding C++ Module"]
    end

    subgraph TensorFlow_Runtime
        tf_runtime["TensorFlow C++ Runtime"]
        tf_ops["TensorFlow Ops"]
        tf_session["TensorFlow Session/Context"]
        device_manager["Device Management"]
    end

    subgraph Hardware
        cpu["CPU"]
        gpu["NVIDIA GPU (tfjs-node-gpu only)"]
    end

    tfjs_core --> kernel_registry
    kernel_registry --> dispatcher
    dispatcher --> backend_cls

    backend_cls --> napi_binding
    backend_cls --> proto_interface

    napi_binding --> tfjs_binding_cpp
    proto_interface --> tfjs_binding_cpp

    tfjs_binding_cpp --> tf_runtime
    tf_runtime --> tf_ops
    tf_runtime --> tf_session
    tf_runtime --> device_manager

    tf_ops --> cpu
    tf_ops --> gpu
    device_manager --> cpu
    device_manager --> gpu
```

This architecture shows the layered bridging mechanism:

- The **JavaScript API Layer** in `tfjs-core` drives operation dispatch.
- The **NodeJSKernelBackend** class implements the backend logic in JavaScript with bindings to native code.
- Communication to native TensorFlow occurs over **N-API bindings** and protocol buffer interfaces (`proto/api_pb`).
- The **C++ binding module (`tfjs_binding`)** facilitates low-level tensor manipulation and op execution interfacing with TensorFlow runtime.
- TensorFlow runtime manages session context, optimized ops, and device scheduling (CPU or GPU).

Sources: [tfjs-node/package.json](), [tfjs-node-gpu/package.json]()

### Binding Architecture

```mermaid
flowchart TD
    subgraph JS_Side
        node_app["Node.js Application"]
        tfjs_api["TensorFlow.js API"]
        node_backend["NodeJSKernelBackend Instance"]
        js_tensors["JavaScript Tensor Objects"]
    end

    subgraph Native_Binding
        napi_layer["N-API Interface"]
        tfjs_binding_mod["tfjs_binding Module (Native)"]
        tensor_bridge["Tensor Data Bridge"]
        op_executor["TensorFlow Op Executor"]
    end

    subgraph TF_CPP_Runtime
        tf_tensors["TF C++ Tensor Objects"]
        tf_executor["TF Kernel Executor"]
        tf_context["TF Session/Context"]
    end

    node_app --> tfjs_api
    tfjs_api --> node_backend
    tfjs_api --> js_tensors

    node_backend --> napi_layer
    js_tensors --> tensor_bridge

    napi_layer --> tfjs_binding_mod
    tensor_bridge --> tfjs_binding_mod

    tfjs_binding_mod --> op_executor
    tfjs_binding_mod --> tensor_bridge

    tensor_bridge --> tf_tensors
    op_executor --> tf_executor

    tf_tensors --> tf_executor
    tf_executor --> tf_context
```

This binding structure provides:

- **Tensor conversion**: JavaScript tensors are mapped to native TensorFlow tensor handles.
- **Memory management**: Native tensors and JS tensor wrappers synchronize lifetimes and reference counts.
- **Operation dispatch**: Kernel calls are forwarded to TensorFlow C++ kernels, executed efficiently on appropriate devices.
- **Hardware resource control**: CPU and GPU devices are managed by the TensorFlow runtime.

Sources: [tfjs-node/package.json:74-88](), [tfjs-node-gpu/package.json:75-88]()

---

## CPU vs GPU Backend Comparison

The two Node.js packages share core implementation but differ significantly in device support and installation requirements:

| Feature                       | `@tensorflow/tfjs-node`                  | `@tensorflow/tfjs-node-gpu`                |
|-------------------------------|-----------------------------------------|--------------------------------------------|
| Package name                  | `@tensorflow/tfjs-node`                  | `@tensorflow/tfjs-node-gpu`                 |
| Hardware utilization           | CPU only                                | CPU plus CUDA NVIDIA GPU                    |
| Installation complexity        | Easier, no GPU dependencies             | Requires NVIDIA GPU, CUDA, cuDNN installation |
| Performance gain over CPU-only | N/A                                     | Typically 10x–50x speedup on compatible GPUs |
| Prebuilt binary availability   | Yes                                     | Yes                                         |
| GPU environment requirement    | None                                    | CUDA Toolkit and cuDNN                      |
| Installation script location   | [tfjs-node/package.json:32]()           | [tfjs-node-gpu/package.json:32]()           |
| Native binary module           | `tfjs_binding`                          | `tfjs_binding`                              |
| GPU environment setup check    | Not needed                             | Present in scripts to verify GPU support   |

Sources: [tfjs-node/package.json](), [tfjs-node-gpu/package.json]()

---

## Installation and Usage

### Installation

#### CPU Backend

```bash
npm install @tensorflow/tfjs-node
```

#### GPU Backend

```bash
npm install @tensorflow/tfjs-node-gpu
```

The installation mechanism attempts to:

1. Download platform-specific prebuilt TensorFlow binaries.
2. If unavailable, build TensorFlow binaries locally.
3. For GPU version, check CUDA and cuDNN compatibility.

Custom installation flags and rebuild options are supported via `node-pre-gyp` and build scripts.

Sources: [tfjs-node/package.json:17-42](), [tfjs-node-gpu/package.json:17-44]()

### Usage Example

```js
// Load Node.js backend (auto-registers with tfjs core)
const tf = require('@tensorflow/tfjs-node'); 
// For GPU backend:
// const tf = require('@tensorflow/tfjs-node-gpu');

const model = tf.sequential();
model.add(tf.layers.dense({units: 100, activation: 'relu', inputShape: [10]}));
model.add(tf.layers.dense({units: 1, activation: 'linear'}));
model.compile({optimizer: 'sgd', loss: 'meanSquaredError'});

const xs = tf.randomNormal([100, 10]);
const ys = tf.randomNormal([100, 1]);

model.fit(xs, ys, {epochs: 100}).then(() => {
  console.log('Training complete');
});
```

Sources: [tfjs-node/package.json:17-42](), [tfjs-node-gpu/package.json:17-44]()

---

## Internal Implementation Details: NodeJSKernelBackend

The core JavaScript backend class for Node.js is `NodeJSKernelBackend` ([tfjs-node/src/nodejs_kernel_backend.ts:35-250]()). It encapsulates TensorFlow Tensor management and operation dispatch via the native binding:

- **Class `NodeJSKernelBackend`**:
  - Holds the native binding interface (`TFJSBinding`).
  - Manages tensor ID mappings to native TensorFlow tensors.
  - Provides methods to convert DTypes between JS and native TensorFlow.
  - Implements operation execution methods (`executeSingleOutput`, `executeMultipleOutputs`).
  - Uses protocol buffers (`proto/api_pb`) for kernel communication.
  - Handles input preparation, attribute construction, and output tensor creation.

- Key functions:
  - `getInputTensorIds`: Converts input tensors to native IDs, binding delayed data as needed.
  - `createOutputTensor`: Creates JavaScript `Tensor` objects wrapping native output metadata.
  - `executeSingleOutput`: Runs an eager operation producing one output tensor.
  - `executeMultipleOutputs`: Runs eager ops producing multiple output tensors.

This backend transparently abstracts the native execution, making it seamless within TensorFlow.js.

Sources: [tfjs-node/src/nodejs_kernel_backend.ts:35-250]()

---

## Build System and Binary Distribution

Both Node.js backend packages rely on sophisticated binary distribution and build mechanisms:

- **Node-API (N-API)**: Uses Node's stable ABI interface to ensure native bindings work across Node versions ([tfjs-node/package.json:74-88]()).
- **Prebuilt Binaries**: Hosted on Google Cloud Storage with per-Node.js N-API version directories.
- **Platform Detection**: OS and architecture mappings used to select appropriate binaries or trigger builds.
- **Build Tools**: Uses `node-pre-gyp` and `node-gyp` to build and install native C++ addons.
- **Scripts**: Installation and build scripts (`scripts/install.js`) coordinate downloading and installing native TensorFlow (`libtensorflow`) binaries and compiling the Node binding.
- **GPU and CPU Packages**: Similar build processes but GPU package enforces CUDA/cuDNN presence.

```json
"binary": {
  "module_name": "tfjs_binding",
  "module_path": "./lib/napi-v{napi_build_version}",
  "host": "https://storage.googleapis.com/tf-builds/pre-built-binary",
  "remote_path": "./napi-v{napi_build_version}/{version}/",
  "napi_versions": [3,4,5,6,7,8,9]
}
```

Sources: [tfjs-node/package.json:73-88](), [tfjs-node-gpu/package.json:75-88](), [tfjs-node/scripts/install.js:1-220]()

---

## Integration with TensorFlow.js Ecosystem

### Model Saving and Loading

Node.js backend supports the standard TensorFlow.js model I/O with file system paths:

```js
const tf = require('@tensorflow/tfjs-node');

async function saveModel(model) {
  await model.save('file:///absolute/path/to/model');
}

async function loadModel() {
  const model = await tf.loadLayersModel('file:///absolute/path/to/model/model.json');
  return model;
}

// For TF SavedModel converted models:
async function loadSavedModel() {
  const model = await tf.loadGraphModel('file:///path/to/savedmodel/model.json');
  return model;
}
```

### Layers API Support

Node.js backend fully supports TensorFlow.js layers API, enabling model construction, training, and inference with the same JavaScript code used in browser environments.

```js
const tf = require('@tensorflow/tfjs-node');

const model = tf.sequential();
model.add(tf.layers.conv2d({
  inputShape: [28, 28, 1],
  filters: 32,
  kernelSize: 3,
  activation: 'relu'
}));
model.add(tf.layers.maxPooling2d({poolSize: 2, strides: 2}));
model.add(tf.layers.flatten());
model.add(tf.layers.dense({units: 10, activation: 'softmax'}));

model.compile({optimizer: 'adam', loss: 'categoricalCrossentropy', metrics: ['accuracy']});
```

Sources: [tfjs-node/package.json:65-67](), [tfjs-node-gpu/package.json:65-67]()

---

## Performance Considerations

The native Node.js backends deliver significant performance improvements over pure JavaScript backends:

- **Native TensorFlow Execution**: Operations execute in native C++ code optimized for CPU and GPU.
- **Hardware Acceleration**: Full utilization of multi-core CPUs and CUDA GPUs.
- **Memory Management**: More efficient usage and sharing of underlying buffers via native bindings.
- **Large Model Support**: Handles models and datasets beyond browser memory limits.
- **Parallelism**: TensorFlow runtime schedules operations over multiple CPU threads or GPU cores.

Typical speedups compared to browser CPU backend:

| Backend              | Speedup Estimate                         |
|----------------------|-----------------------------------------|
| Node.js CPU backend   | ~2x to 10x                              |
| Node.js GPU backend   | ~10x to 100x (model- and GPU-dependent)|

Optimal for:

- Medium to large model training
- Batch inference serving in server environments
- Complex preprocessing pipelines on large datasets

Sources: [tfjs-node/package.json](), [tfjs-node-gpu/package.json]()

---

## Summary

TensorFlow.js Node.js backends form a powerful bridge between JavaScript and native TensorFlow, providing:

- API parity with browser TensorFlow.js
- Efficient native execution on CPUs and CUDA GPUs
- Cross-platform support (Linux, Windows, Mac)
- Seamless integration with TensorFlow.js Layers, Models, and I/O APIs
- Robust installation and build system supporting prebuilt binaries and source builds

These backends enable scalable, high-performance machine learning workloads in server-side Node.js applications while preserving the developer-friendly TensorFlow.js ecosystem.

---

# References

| File                                                          | Description                          |
| ------------------------------------------------------------- | ---------------------------------- |
| [tfjs-node/package.json]()                                     | Node.js CPU backend package info   |
| [tfjs-node-gpu/package.json]()                                 | Node.js GPU backend package info   |
| [tfjs-node/src/nodejs_kernel_backend.ts:35-250]()             | NodeJSKernelBackend class & methods |
| [tfjs-node/scripts/install.js:1-220]()                        | Backend installation and build script|
| [tfjs-node-gpu/package.json:75-88]()                          | GPU backend binary distribution config|

Sources: All above files

---

# Page: High-Level APIs

# High-Level APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-data/BUILD.bazel](tfjs-data/BUILD.bazel)
- [tfjs-data/src/datasets/csv_dataset_test.ts](tfjs-data/src/datasets/csv_dataset_test.ts)
- [tfjs-data/src/iterators/lazy_iterator_test.ts](tfjs-data/src/iterators/lazy_iterator_test.ts)
- [tfjs-data/src/iterators/microphone_iterator_test.ts](tfjs-data/src/iterators/microphone_iterator_test.ts)
- [tfjs-data/src/iterators/url_chunk_iterator.ts](tfjs-data/src/iterators/url_chunk_iterator.ts)
- [tfjs-data/src/iterators/url_chunk_iterator_test.ts](tfjs-data/src/iterators/url_chunk_iterator_test.ts)
- [tfjs-data/src/iterators/webcam_iterator_test.ts](tfjs-data/src/iterators/webcam_iterator_test.ts)
- [tfjs-data/src/readers.ts](tfjs-data/src/readers.ts)
- [tfjs-data/src/readers_test.ts](tfjs-data/src/readers_test.ts)
- [tfjs-data/src/test_node.ts](tfjs-data/src/test_node.ts)
- [tfjs-data/src/util/deep_map.ts](tfjs-data/src/util/deep_map.ts)
- [tfjs-data/src/util/deep_map_test.ts](tfjs-data/src/util/deep_map_test.ts)
- [tfjs-data/src/util/test_utils.ts](tfjs-data/src/util/test_utils.ts)
- [tfjs-layers/.vscode/tasks.json](tfjs-layers/.vscode/tasks.json)
- [tfjs-layers/src/common.ts](tfjs-layers/src/common.ts)
- [tfjs-layers/src/common_test.ts](tfjs-layers/src/common_test.ts)
- [tfjs-layers/src/constraints_test.ts](tfjs-layers/src/constraints_test.ts)
- [tfjs-layers/src/engine/training_weighted_test.ts](tfjs-layers/src/engine/training_weighted_test.ts)
- [tfjs-layers/src/exports_layers.ts](tfjs-layers/src/exports_layers.ts)
- [tfjs-layers/src/initializers.ts](tfjs-layers/src/initializers.ts)
- [tfjs-layers/src/initializers_test.ts](tfjs-layers/src/initializers_test.ts)
- [tfjs-layers/src/keras_format/common.ts](tfjs-layers/src/keras_format/common.ts)
- [tfjs-layers/src/layers/advanced_activation_test.ts](tfjs-layers/src/layers/advanced_activation_test.ts)
- [tfjs-layers/src/layers/advanced_activations.ts](tfjs-layers/src/layers/advanced_activations.ts)
- [tfjs-layers/src/layers/convolutional.ts](tfjs-layers/src/layers/convolutional.ts)
- [tfjs-layers/src/layers/convolutional_test.ts](tfjs-layers/src/layers/convolutional_test.ts)
- [tfjs-layers/src/layers/core.ts](tfjs-layers/src/layers/core.ts)
- [tfjs-layers/src/layers/core_test.ts](tfjs-layers/src/layers/core_test.ts)
- [tfjs-layers/src/layers/embeddings.ts](tfjs-layers/src/layers/embeddings.ts)
- [tfjs-layers/src/layers/merge.ts](tfjs-layers/src/layers/merge.ts)
- [tfjs-layers/src/layers/merge_test.ts](tfjs-layers/src/layers/merge_test.ts)
- [tfjs-layers/src/layers/noise.ts](tfjs-layers/src/layers/noise.ts)
- [tfjs-layers/src/layers/preprocessing/center_crop.ts](tfjs-layers/src/layers/preprocessing/center_crop.ts)
- [tfjs-layers/src/layers/preprocessing/center_crop_test.ts](tfjs-layers/src/layers/preprocessing/center_crop_test.ts)
- [tfjs-layers/src/layers/preprocessing/image_preprocessing.ts](tfjs-layers/src/layers/preprocessing/image_preprocessing.ts)
- [tfjs-layers/src/layers/preprocessing/image_preprocessing_test.ts](tfjs-layers/src/layers/preprocessing/image_preprocessing_test.ts)
- [tfjs-layers/src/layers/preprocessing/image_resizing.ts](tfjs-layers/src/layers/preprocessing/image_resizing.ts)
- [tfjs-layers/src/layers/wrappers.ts](tfjs-layers/src/layers/wrappers.ts)
- [tfjs-layers/src/layers/wrappers_test.ts](tfjs-layers/src/layers/wrappers_test.ts)
- [tfjs-layers/src/losses_test.ts](tfjs-layers/src/losses_test.ts)
- [tfjs-layers/src/model_save_test.ts](tfjs-layers/src/model_save_test.ts)
- [tfjs-vis/karma.conf.js](tfjs-vis/karma.conf.js)
- [tfjs-vis/src/index.ts](tfjs-vis/src/index.ts)
- [tfjs-vis/src/render/barchart.ts](tfjs-vis/src/render/barchart.ts)
- [tfjs-vis/src/render/confusion_matrix.ts](tfjs-vis/src/render/confusion_matrix.ts)
- [tfjs-vis/src/render/heatmap.ts](tfjs-vis/src/render/heatmap.ts)
- [tfjs-vis/src/render/heatmap_test.ts](tfjs-vis/src/render/heatmap_test.ts)
- [tfjs-vis/src/render/histogram.ts](tfjs-vis/src/render/histogram.ts)
- [tfjs-vis/src/render/linechart.ts](tfjs-vis/src/render/linechart.ts)
- [tfjs-vis/src/render/scatterplot.ts](tfjs-vis/src/render/scatterplot.ts)
- [tfjs-vis/src/show/model.ts](tfjs-vis/src/show/model.ts)
- [tfjs-vis/src/show/model_test.ts](tfjs-vis/src/show/model_test.ts)
- [tfjs-vis/src/show/quality.ts](tfjs-vis/src/show/quality.ts)
- [tfjs-vis/src/show/quality_test.ts](tfjs-vis/src/show/quality_test.ts)
- [tfjs-vis/src/show/tensor.ts](tfjs-vis/src/show/tensor.ts)
- [tfjs-vis/src/show/tensor_test.ts](tfjs-vis/src/show/tensor_test.ts)
- [tfjs-vis/src/util/math.ts](tfjs-vis/src/util/math.ts)
- [tfjs-vis/src/util/math_test.ts](tfjs-vis/src/util/math_test.ts)

</details>



This document provides an overview of the high-level APIs in TensorFlow.js that are built on top of the core library. These APIs offer more convenient abstractions for common machine learning tasks, enabling users to build, train, and visualize models more easily without dealing directly with low-level tensor operations.

For information about the core architecture and tensor operations, see [Core Architecture](#2). For details on backend implementations powering these APIs, see [WebGL Backend](#2.1).

---

## Overview of High-Level APIs

The TensorFlow.js ecosystem includes several user-facing high-level APIs, each designed to serve a specific domain in the machine learning workflow:

| API             | Package               | Main Exports / Usage                                        | Purpose                                                          |
|-----------------|-----------------------|-------------------------------------------------------------|------------------------------------------------------------------|
| Layers API      | `@tensorflow/tfjs-layers` | Provides Keras-compatible layer classes and model classes    | Building, training, and running neural networks                  |
| Data API         | `@tensorflow/tfjs-data`   | Data pipeline and loading utilities                          | Efficient data ingestion and preprocessing                        |
| Visualization Tools | `@tensorflow/tfjs-vis`    | In-browser visualization utilities                           | Visualizing training progress, model outputs, and data           |
| Converter        | `@tensorflow/tfjs-converter` | Model import and loading tools                                | Loading TensorFlow SavedModels and other formats                  |
| AutoML Integration | `@tensorflow/tfjs-automl`| High-level API for AutoML Edge models                         | Running specialized AutoML models like image classification       |

These APIs are modular yet interoperable, letting users compose end-to-end ML workflows while importing only needed functionality.

Sources: [tfjs-layers/src/exports_layers.ts:1-74](), [tfjs-data/src/readers.ts:1-140](), [tfjs-vis/src/index.ts]()

---

## Architecture and Relationships

The high-level APIs rely on the core `tfjs-core` package for fundamental tensor operations and abstract away much of the complexity by providing domain-specific abstractions.

```mermaid
flowchart TD
    subgraph TensorFlow.js Ecosystem
        core["tfjs-core\n(Low-level tensor ops)"]
        subgraph High-Level APIs
            layers["tfjs-layers\n(Layers & Models)"]
            data["tfjs-data\n(Data pipelines)"]
            converter["tfjs-converter\n(Model import)"]
            vis["tfjs-vis\n(Visualization)"]
            automl["tfjs-automl\n(AutoML Integration)"]
        end
        backends["Backends\n(CPU, WebGL, WASM, WebGPU, Node.js)"]
        app["Applications\n(Web, Node.js, React Native)"]
    end
    core --> backends
    backends --> core

    core --> layers
    core --> data
    core --> converter
    core --> vis
    core --> automl

    layers --> app
    data --> layers
    data --> app
    converter --> app
    vis --> app
    automl --> app
```

This structural overview shows how the various high-level APIs depend on the core tensor operations and backend implementations, and how they fit into application contexts.

Sources: [tfjs-layers/src/exports_layers.ts:1-74](), [tfjs-data/src/readers.ts:1-140](), [tfjs-vis/src/index.ts]()

---

## Layers API

The Layers API is a high-level neural network library modeled closely on Keras, enabling easy composition of deep learning models using prebuilt layers and training abstractions.

### Key Concepts

- **Layer**: The fundamental building block representing operations like Dense, Convolution, Dropout, BatchNormalization, etc.
- **Model types**:
  - *Sequential Model*: A linear stack of layers.
  - *Functional Model*: More flexible graph of layers with multiple inputs/outputs.
- **Training**: Use `model.compile()` to configure the optimizer, loss, and metrics; use `model.fit()` or `model.fitDataset()` to train.
- **Preprocessing layers**: Build input data transformations right into the model with layers like `Rescaling`, `CenterCrop`, `CategoryEncoding`, etc.

### Architecture Diagram

```mermaid
flowchart LR
  subgraph Layers API
    inputLayer["InputLayer\n(entry point for models)"]
    layerTypes["Layer Types"]
    training["Training Pipeline"]
    modelLifecycle["Model Lifecycle"]

    layerTypes -->|Includes| dense["Dense Layer"]
    layerTypes --> conv["Convolutional Layers"]
    layerTypes --> rnn["Recurrent Layers (LSTM, GRU)"]
    layerTypes --> pooling["Pooling Layers"]
    layerTypes --> norm["Normalization Layers"]
    layerTypes --> preprocessing["Preprocessing Layers"]
    layerTypes --> noise["Noise Layers (Dropout, GaussianNoise)"]
    layerTypes --> wrappers["Wrapper Layers (Bidirectional, TimeDistributed)"]

    modelLifecycle --> compile["model.compile()"]
    modelLifecycle --> fit["model.fit() or model.fitDataset()"]
    modelLifecycle --> predict["model.predict()"]
    modelLifecycle --> save["model.save()"]
    modelLifecycle --> load["tf.loadLayersModel()"]

    inputLayer --> modelLifecycle
    layerTypes --> modelLifecycle
  end
```

### Usage Example

```javascript
// Create a simple sequential model
const model = tf.sequential();
model.add(tf.layers.dense({units: 3, inputShape: [4], activation: 'relu'}));
model.add(tf.layers.dense({units: 1, activation: 'sigmoid'}));

model.compile({
  optimizer: 'sgd',
  loss: 'binaryCrossentropy',
  metrics: ['accuracy']
});

const xs = tf.tensor2d([[1, 2, 3, 4], [4, 3, 2, 1]]);
const ys = tf.tensor2d([[1], [0]]);

model.fit(xs, ys, {epochs: 10}).then(() => {
  model.predict(tf.tensor2d([[2, 3, 4, 5]])).print();
});
```

More detailed guidance on model construction, layer APIs, training, and serialization is available on the [Layers API](#3.1) child page.

Sources: [tfjs-layers/src/exports_layers.ts:1-74](), [tfjs-layers/src/layers/core.ts:1-187](), [tfjs-layers/src/model_save_test.ts:10-114]()

---

## Data API

The Data API enables building flexible, composable input pipelines compatible with the Layers API training routines. It supports diverse data sources and transformations.

### Features and Workflow

- Multiple data sources:
  - Arrays, single elements, generators
  - CSV files, images, webcam streams, microphone input
- Transformations:
  - `map()`, `filter()`, `batch()`, `shuffle()`, `prefetch()`, `take()`, `skip()`
- Async iteration support for streaming data ingestion
- Integration with `model.fitDataset()` for training models on datasets

### Workflow Diagram

```mermaid
flowchart LR
  subgraph Data API
    sources["Data Sources"]
    dataset["tf.data.Dataset"]
    transforms["Transformations"]
    usage["Use with Layers API"]

    sources --> dataset
    dataset --> transforms
    transforms --> usage
  end

  sources -->|Examples| arrays["Arrays/Tensors"]
  sources --> generator["Generator Functions"]
  sources --> csv["CSV Files"]
  sources --> webcam["Webcam"]
  sources --> mic["Microphone"]

  usage --> model["tf.LayersModel.fitDataset()"]
```

### Example

```javascript
// Create dataset from arrays
const xs = [1, 2, 3, 4];
const ys = [2, 4, 6, 8];
const dataset = tf.data.array(xs.map((x, i) => ({ xs: x, ys: ys[i] })))
  .map(({xs, ys}) => ({ xs: tf.tensor1d([xs]), ys: tf.tensor1d([ys]) }))
  .batch(2);

const model = tf.sequential();
model.add(tf.layers.dense({units: 1, inputShape: [1]}));
model.compile({loss: 'meanSquaredError', optimizer: 'sgd'});

model.fitDataset(dataset, {epochs: 5}).then(() => {
  model.predict(tf.tensor2d([5], [1, 1])).print();
});
```

For in-depth usage of the Data API, see the [Data API](#3.2) child page.

Sources: [tfjs-data/src/readers.ts:1-140]()

---

## Visualization Tools (`tfjs-vis`)

`tfjs-vis` is a high-level library providing in-browser visualization utilities useful for monitoring model metrics, inspecting tensors, and visualizing datasets.

### Capabilities

- Render charts like line charts, histograms, scatterplots, confusion matrices, and heatmaps for training statistics and evaluation results.
- Visualize model architecture summaries and layer activations.
- Built on Vega and Vega-Lite for declarative chart specifications.
- Accessible surfaces (UI areas) in browser optionally with tabs for organizing visuals.

### Architecture Diagram

```mermaid
flowchart LR
  subgraph tfjs-vis Visualization
    surfaces["Surface Management"]
    charts["Chart Types"]
    modelViz["Model Visualization"]

    surfaces --> charts
    surfaces --> modelViz

    charts --> line["Line Chart"]
    charts --> hist["Histogram"]
    charts --> scatter["Scatter Plot"]
    charts --> cmatrix["Confusion Matrix"]
    charts --> heatmap["Heatmap"]

    modelViz --> summary["Model Summary"]
    modelViz --> activations["Layer Activations"]
  end
```

### Example Usage

```javascript
const surface = {name: 'Training Loss', tab: 'Training'};
const metrics = ['loss', 'accuracy'];

const callbacks = tfvis.show.fitCallbacks(surface, metrics);

model.fit(xs, ys, {
  epochs: 10,
  callbacks: callbacks
});
```

This realtime plotting assists in understanding model progression during training.

For detailed usage, see the [Visualization Tools](#3.3) child page.

Sources: [tfjs-vis/src/render/confusion_matrix.ts:1-240](), [tfjs-vis/src/render/heatmap.ts:1-230]()

---

## Integration of High-Level APIs

These high-level APIs collectively support an effective machine learning pipeline in TensorFlow.js:

```mermaid
flowchart TD
  dataPrep["Data Preparation\n(tfjs-data)"] --> modelDef["Model Definition\n(tfjs-layers or tfjs-converter)"]
  modelDef --> training["Model Training\n(tfjs-layers)"]
  training --> viz["Visualization\n(tfjs-vis)"]
  training --> inference["Model Inference"]
  inference --> deployment["Deployment\n(Browser/Node/React Native)"]
```

- Data loaded and preprocessed via the Data API.
- Model defined using Layers API or loaded via Converter.
- Training executed with Layers API, monitored with tfjs-vis.
- Inference done via trained or imported models.
- Deployed across supported environments with backend accelerations.

---

## Summary

TensorFlow.js provides a coherent set of high-level APIs—the Layers API for neural networks, the Data API for data management, and tfjs-vis for visualization. These APIs build upon the core tensor and backend system to simplify machine learning development workflows in JavaScript environments.

For detailed documentation, refer to child pages:
- [Layers API](#3.1) — Keras-compatible layer and model building
- [Data API](#3.2) — Data input pipelines and transformations
- [Visualization Tools](#3.3) — Visualization of training and model data

---

# References and Sources

- `tfjs-layers/src/exports_layers.ts:1-74`  
- `tfjs-data/src/readers.ts:1-140`  
- `tfjs-layers/src/layers/core.ts:1-187`  
- `tfjs-layers/src/model_save_test.ts:10-114`  
- `tfjs-vis/src/render/confusion_matrix.ts:1-240`  
- `tfjs-vis/src/render/heatmap.ts:1-230`

---

# Page: Layers API

# Layers API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tfjs-ci.yml](.github/workflows/tfjs-ci.yml)
- [BUILD.bazel](BUILD.bazel)
- [tfjs-backend-webgpu/BUILD.bazel](tfjs-backend-webgpu/BUILD.bazel)
- [tfjs-layers/.vscode/tasks.json](tfjs-layers/.vscode/tasks.json)
- [tfjs-layers/README.md](tfjs-layers/README.md)
- [tfjs-layers/demos/README.md](tfjs-layers/demos/README.md)
- [tfjs-layers/src/BUILD.bazel](tfjs-layers/src/BUILD.bazel)
- [tfjs-layers/src/activations.ts](tfjs-layers/src/activations.ts)
- [tfjs-layers/src/activations_test.ts](tfjs-layers/src/activations_test.ts)
- [tfjs-layers/src/backend/tfjs_backend.ts](tfjs-layers/src/backend/tfjs_backend.ts)
- [tfjs-layers/src/backend/tfjs_backend_test.ts](tfjs-layers/src/backend/tfjs_backend_test.ts)
- [tfjs-layers/src/base_callbacks.ts](tfjs-layers/src/base_callbacks.ts)
- [tfjs-layers/src/base_callbacks_test.ts](tfjs-layers/src/base_callbacks_test.ts)
- [tfjs-layers/src/common.ts](tfjs-layers/src/common.ts)
- [tfjs-layers/src/common_test.ts](tfjs-layers/src/common_test.ts)
- [tfjs-layers/src/constraints_test.ts](tfjs-layers/src/constraints_test.ts)
- [tfjs-layers/src/engine/container.ts](tfjs-layers/src/engine/container.ts)
- [tfjs-layers/src/engine/container_test.ts](tfjs-layers/src/engine/container_test.ts)
- [tfjs-layers/src/engine/input_layer_test.ts](tfjs-layers/src/engine/input_layer_test.ts)
- [tfjs-layers/src/engine/topology.ts](tfjs-layers/src/engine/topology.ts)
- [tfjs-layers/src/engine/topology_test.ts](tfjs-layers/src/engine/topology_test.ts)
- [tfjs-layers/src/engine/training.ts](tfjs-layers/src/engine/training.ts)
- [tfjs-layers/src/engine/training_dataset.ts](tfjs-layers/src/engine/training_dataset.ts)
- [tfjs-layers/src/engine/training_dataset_test.ts](tfjs-layers/src/engine/training_dataset_test.ts)
- [tfjs-layers/src/engine/training_tensors.ts](tfjs-layers/src/engine/training_tensors.ts)
- [tfjs-layers/src/engine/training_test.ts](tfjs-layers/src/engine/training_test.ts)
- [tfjs-layers/src/engine/training_utils.ts](tfjs-layers/src/engine/training_utils.ts)
- [tfjs-layers/src/engine/training_weighted_test.ts](tfjs-layers/src/engine/training_weighted_test.ts)
- [tfjs-layers/src/exports.ts](tfjs-layers/src/exports.ts)
- [tfjs-layers/src/exports_layers.ts](tfjs-layers/src/exports_layers.ts)
- [tfjs-layers/src/exports_metrics.ts](tfjs-layers/src/exports_metrics.ts)
- [tfjs-layers/src/initializers.ts](tfjs-layers/src/initializers.ts)
- [tfjs-layers/src/initializers_test.ts](tfjs-layers/src/initializers_test.ts)
- [tfjs-layers/src/keras_format/activation_config.ts](tfjs-layers/src/keras_format/activation_config.ts)
- [tfjs-layers/src/keras_format/common.ts](tfjs-layers/src/keras_format/common.ts)
- [tfjs-layers/src/layers/advanced_activation_test.ts](tfjs-layers/src/layers/advanced_activation_test.ts)
- [tfjs-layers/src/layers/advanced_activations.ts](tfjs-layers/src/layers/advanced_activations.ts)
- [tfjs-layers/src/layers/convolutional.ts](tfjs-layers/src/layers/convolutional.ts)
- [tfjs-layers/src/layers/convolutional_recurrent.ts](tfjs-layers/src/layers/convolutional_recurrent.ts)
- [tfjs-layers/src/layers/convolutional_recurrent_test.ts](tfjs-layers/src/layers/convolutional_recurrent_test.ts)
- [tfjs-layers/src/layers/convolutional_test.ts](tfjs-layers/src/layers/convolutional_test.ts)
- [tfjs-layers/src/layers/core.ts](tfjs-layers/src/layers/core.ts)
- [tfjs-layers/src/layers/core_test.ts](tfjs-layers/src/layers/core_test.ts)
- [tfjs-layers/src/layers/embeddings.ts](tfjs-layers/src/layers/embeddings.ts)
- [tfjs-layers/src/layers/embeddings_test.ts](tfjs-layers/src/layers/embeddings_test.ts)
- [tfjs-layers/src/layers/merge.ts](tfjs-layers/src/layers/merge.ts)
- [tfjs-layers/src/layers/merge_test.ts](tfjs-layers/src/layers/merge_test.ts)
- [tfjs-layers/src/layers/nlp/einsum_dense.ts](tfjs-layers/src/layers/nlp/einsum_dense.ts)
- [tfjs-layers/src/layers/nlp/einsum_dense_test.ts](tfjs-layers/src/layers/nlp/einsum_dense_test.ts)
- [tfjs-layers/src/layers/nlp/modeling/cached_multihead_attention.ts](tfjs-layers/src/layers/nlp/modeling/cached_multihead_attention.ts)
- [tfjs-layers/src/layers/nlp/modeling/cached_multihead_attention_test.ts](tfjs-layers/src/layers/nlp/modeling/cached_multihead_attention_test.ts)
- [tfjs-layers/src/layers/nlp/modeling/transformer_decoder.ts](tfjs-layers/src/layers/nlp/modeling/transformer_decoder.ts)
- [tfjs-layers/src/layers/nlp/modeling/transformer_decoder_test.ts](tfjs-layers/src/layers/nlp/modeling/transformer_decoder_test.ts)
- [tfjs-layers/src/layers/nlp/modeling/transformer_layer_utils.ts](tfjs-layers/src/layers/nlp/modeling/transformer_layer_utils.ts)
- [tfjs-layers/src/layers/nlp/modeling/transformer_layer_utils_test.ts](tfjs-layers/src/layers/nlp/modeling/transformer_layer_utils_test.ts)
- [tfjs-layers/src/layers/nlp/models/backbone.ts](tfjs-layers/src/layers/nlp/models/backbone.ts)
- [tfjs-layers/src/layers/nlp/models/generative_task.ts](tfjs-layers/src/layers/nlp/models/generative_task.ts)
- [tfjs-layers/src/layers/nlp/models/gpt2/gpt2_backbone.ts](tfjs-layers/src/layers/nlp/models/gpt2/gpt2_backbone.ts)
- [tfjs-layers/src/layers/nlp/models/gpt2/gpt2_backbone_test.ts](tfjs-layers/src/layers/nlp/models/gpt2/gpt2_backbone_test.ts)
- [tfjs-layers/src/layers/nlp/models/gpt2/gpt2_causal_lm.ts](tfjs-layers/src/layers/nlp/models/gpt2/gpt2_causal_lm.ts)
- [tfjs-layers/src/layers/nlp/models/gpt2/gpt2_causal_lm_preprocessor.ts](tfjs-layers/src/layers/nlp/models/gpt2/gpt2_causal_lm_preprocessor.ts)
- [tfjs-layers/src/layers/nlp/models/gpt2/gpt2_preprocessor.ts](tfjs-layers/src/layers/nlp/models/gpt2/gpt2_preprocessor.ts)
- [tfjs-layers/src/layers/nlp/models/gpt2/gpt2_preprocessor_test.ts](tfjs-layers/src/layers/nlp/models/gpt2/gpt2_preprocessor_test.ts)
- [tfjs-layers/src/layers/nlp/models/preprocessor.ts](tfjs-layers/src/layers/nlp/models/preprocessor.ts)
- [tfjs-layers/src/layers/nlp/models/preprocessor_test.ts](tfjs-layers/src/layers/nlp/models/preprocessor_test.ts)
- [tfjs-layers/src/layers/nlp/models/task.ts](tfjs-layers/src/layers/nlp/models/task.ts)
- [tfjs-layers/src/layers/nlp/multihead_attention.ts](tfjs-layers/src/layers/nlp/multihead_attention.ts)
- [tfjs-layers/src/layers/nlp/multihead_attention_test.ts](tfjs-layers/src/layers/nlp/multihead_attention_test.ts)
- [tfjs-layers/src/layers/nlp/tokenizers.ts](tfjs-layers/src/layers/nlp/tokenizers.ts)
- [tfjs-layers/src/layers/nlp/tokenizers_test.ts](tfjs-layers/src/layers/nlp/tokenizers_test.ts)
- [tfjs-layers/src/layers/nlp/tokenizers_utils.ts](tfjs-layers/src/layers/nlp/tokenizers_utils.ts)
- [tfjs-layers/src/layers/nlp/tokenizers_utils_test.ts](tfjs-layers/src/layers/nlp/tokenizers_utils_test.ts)
- [tfjs-layers/src/layers/nlp/utils.ts](tfjs-layers/src/layers/nlp/utils.ts)
- [tfjs-layers/src/layers/nlp/utils_test.ts](tfjs-layers/src/layers/nlp/utils_test.ts)
- [tfjs-layers/src/layers/noise.ts](tfjs-layers/src/layers/noise.ts)
- [tfjs-layers/src/layers/normalization.ts](tfjs-layers/src/layers/normalization.ts)
- [tfjs-layers/src/layers/normalization_test.ts](tfjs-layers/src/layers/normalization_test.ts)
- [tfjs-layers/src/layers/padding_test.ts](tfjs-layers/src/layers/padding_test.ts)
- [tfjs-layers/src/layers/preprocessing/center_crop.ts](tfjs-layers/src/layers/preprocessing/center_crop.ts)
- [tfjs-layers/src/layers/preprocessing/center_crop_test.ts](tfjs-layers/src/layers/preprocessing/center_crop_test.ts)
- [tfjs-layers/src/layers/preprocessing/image_preprocessing.ts](tfjs-layers/src/layers/preprocessing/image_preprocessing.ts)
- [tfjs-layers/src/layers/preprocessing/image_preprocessing_test.ts](tfjs-layers/src/layers/preprocessing/image_preprocessing_test.ts)
- [tfjs-layers/src/layers/preprocessing/image_resizing.ts](tfjs-layers/src/layers/preprocessing/image_resizing.ts)
- [tfjs-layers/src/layers/preprocessing/image_resizing_test.ts](tfjs-layers/src/layers/preprocessing/image_resizing_test.ts)
- [tfjs-layers/src/layers/preprocessing/random_height.ts](tfjs-layers/src/layers/preprocessing/random_height.ts)
- [tfjs-layers/src/layers/preprocessing/random_width.ts](tfjs-layers/src/layers/preprocessing/random_width.ts)
- [tfjs-layers/src/layers/recurrent.ts](tfjs-layers/src/layers/recurrent.ts)
- [tfjs-layers/src/layers/recurrent_test.ts](tfjs-layers/src/layers/recurrent_test.ts)
- [tfjs-layers/src/layers/wrappers.ts](tfjs-layers/src/layers/wrappers.ts)
- [tfjs-layers/src/layers/wrappers_test.ts](tfjs-layers/src/layers/wrappers_test.ts)
- [tfjs-layers/src/losses_test.ts](tfjs-layers/src/losses_test.ts)
- [tfjs-layers/src/metrics.ts](tfjs-layers/src/metrics.ts)
- [tfjs-layers/src/metrics_test.ts](tfjs-layers/src/metrics_test.ts)
- [tfjs-layers/src/model_save_test.ts](tfjs-layers/src/model_save_test.ts)
- [tfjs-layers/src/models.ts](tfjs-layers/src/models.ts)
- [tfjs-layers/src/models_test.ts](tfjs-layers/src/models_test.ts)
- [tfjs-layers/src/setup_tests.ts](tfjs-layers/src/setup_tests.ts)
- [tfjs-layers/src/utils/generic_utils.ts](tfjs-layers/src/utils/generic_utils.ts)
- [tfjs-layers/src/utils/generic_utils_test.ts](tfjs-layers/src/utils/generic_utils_test.ts)
- [tfjs-layers/src/utils/test_utils.ts](tfjs-layers/src/utils/test_utils.ts)

</details>



The Layers API provides a Keras-compatible high-level interface for building and training neural networks in TensorFlow.js. It abstracts the complexity of tensor operations and offers intuitive building blocks such as layers, models, and training utilities. It supports a wide range of layer types including core, convolutional, recurrent, normalization, advanced activations, and NLP-specific layers like multi-head attention and tokenizers. This page describes the architecture, implementation details, data flow, and key classes/functions of the Layers API, including its NLP components and model training capabilities.

This page covers the `tfjs-layers` package. For data pipeline operations, see [3.2 Data API]. For model conversion and loading, see [4.1 Model Formats and Loading].

---

## Architecture Overview

The Layers API is part of the high-level TensorFlow.js APIs and is built on top of the core tensor operations (`tfjs-core`) and multiple backend implementations.

```mermaid
graph TB
    subgraph "User Application"
        APP["JavaScript/TypeScript Application"]
        KERAS_API["model = tf.sequential()"]
        LAYER_API["model.add(tf.layers.dense(...))"]
    end
    
    subgraph "High-Level APIs"
        TFJS_LAYERS["@tensorflow/tfjs-layers"]
        SEQUENTIAL["Sequential class"]
        FUNCTIONAL["Functional (LayersModel) class"] 
        LAYER_CLASSES["Layer classes (Dense, Conv2D, LSTM, MultiHeadAttention, Tokenizer, etc.)"]
    end
    
    subgraph "Core TensorFlow.js"
        TFJS_CORE["@tensorflow/tfjs-core"]
        TENSORS["Tensor operations"]
        ENGINE["Engine & Backend Management"]
    end
    
    subgraph "Backend Implementations"
        WEBGL["WebGL Backend"]
        CPU["CPU Backend"] 
        WEBGPU["WebGPU Backend"]
    end
    
    APP --> KERAS_API
    APP --> LAYER_API
    
    KERAS_API --> SEQUENTIAL
    LAYER_API --> LAYER_CLASSES
    
    SEQUENTIAL --> TFJS_LAYERS
    FUNCTIONAL --> TFJS_LAYERS
    LAYER_CLASSES --> TFJS_LAYERS
    
    TFJS_LAYERS --> TFJS_CORE
    TFJS_CORE --> TENSORS
    TFJS_CORE --> ENGINE
    
    ENGINE --> WEBGL
    ENGINE --> CPU
    ENGINE --> WEBGPU
    
    style TFJS_LAYERS fill:#e1f5fe
    style SEQUENTIAL fill:#f3e5f5
    style LAYER_CLASSES fill:#f3e5f5
```

Sources: [tfjs-layers/package.json:1-43]()

---

## Package Structure and Dependencies

`tfjs-layers` is a modular package within the TensorFlow.js monorepo, relying on peer dependency `tfjs-core` for tensor operations and backend interface. It exposes layer classes, model constructors, advanced activations, recurrent and NLP layers, and preprocessing utilities.

```mermaid
graph LR
    subgraph "Package Dependencies"
        LAYERS_PKG["@tensorflow/tfjs-layers<br/>package.json"]
        CORE_PEER["@tensorflow/tfjs-core<br/>(peer dependency)"]
        
        LAYERS_PKG --> CORE_PEER
    end
    
    subgraph "Build Outputs"
        NODE_DIST["dist/tf-layers.node.js<br/>(Node.js main entry)"]
        BROWSER_DIST["dist/index.js<br/>(ES6 module)"]
        UMD_DIST["dist/tf-layers.min.js<br/>(UMD bundle)"]
        TYPES["dist/index.d.ts<br/>(TypeScript definitions)"]
    end
    
    subgraph "Development Tools"
        BAZEL["Bazel build system"]
        CLANG_FORMAT["clang-format (code formatting)"]
        TEST_SUITE["WebGL1/2 Test Suites"]
    end
    
    LAYERS_PKG --> NODE_DIST
    LAYERS_PKG --> BROWSER_DIST  
    LAYERS_PKG --> UMD_DIST
    LAYERS_PKG --> TYPES
    
    BAZEL --> NODE_DIST
    BAZEL --> BROWSER_DIST
    BAZEL --> UMD_DIST
```

Sources: [tfjs-layers/package.json:12-18](), [tfjs-layers/package.json:40-42]()

---

## Core Architecture Components

### Model Types and Layer Organization

The Layers API provides a structured hierarchy of layer types and model containers for building complex networks. The two primary model types are:

- **Sequential model** (`tf.sequential()`): A linear stack of layers.
- **Functional model** (`tf.model()` / `LayersModel`): A directed acyclic graph (DAG) of layers with arbitrary topology.

Layer types extend from a base `Layer` class and are categorized as follows:

- **Core layers**, e.g., `Dense`, `Dropout`, `Flatten`
- **Convolutional layers**, e.g., `Conv1D`, `Conv2D`, `DepthwiseConv2D`
- **Recurrent layers**, e.g., `LSTM`, `GRU`, `SimpleRNN`
- **Normalization layers**, e.g., `BatchNormalization`, `LayerNormalization`
- **Advanced layers**, including NLP-specific layers like `MultiHeadAttention`, `Tokenizer`
- **Preprocessing layers**, e.g., `Rescaling`, `CenterCrop`

Supporting classes include `InputSpec` for input shape/type validation, weight `Constraint`s, `Initializer`s for weight initialization, and `Regularizer`s for weight regularization.

```mermaid
graph TB
    subgraph "Model Construction"
        SEQUENTIAL["Sequential Model<br/>tf.sequential()"]
        FUNCTIONAL["Functional Model<br/>tf.model() (LayersModel)"]
        MODEL_BASE["LayersModel base class (Container)"]
    end
    
    subgraph "Layer Categories"  
        CORE_LAYERS["Core Layers<br/>(Dense, Dropout, Flatten, etc.)"]
        CONV_LAYERS["Convolutional Layers<br/>(Conv2D, SeparableConv2D, etc.)"]
        RECURRENT_LAYERS["Recurrent Layers<br/>(LSTM, GRU, SimpleRNN)"]
        NORMALIZATION["Normalization Layers<br/>(BatchNormalization, LayerNormalization)"]
        ADVANCED_LAYERS["Advanced Layers<br/>(Embedding, Attention, MultiHeadAttention, Tokenizers)"]
        PREPROCESSING["Preprocessing Layers<br/>(Rescaling, CenterCrop, RandomWidth)"]
    end
    
    subgraph "Layer Base Classes"
        LAYER_BASE["Layer base class"]
        INPUT_SPEC["InputSpec"]
        CONSTRAINT["Constraint classes"]
        INITIALIZER["Initializer classes"]
        REGULARIZER["Regularizer classes"]
    end
    
    subgraph "Training Components"
        OPTIMIZER["Optimizer classes"]
        LOSS_FUNCTIONS["Loss functions"] 
        METRICS["Metrics"]
        CALLBACKS["Callback system"]
    end
    
    SEQUENTIAL --> MODEL_BASE
    FUNCTIONAL --> MODEL_BASE
    
    CORE_LAYERS --> LAYER_BASE
    CONV_LAYERS --> LAYER_BASE  
    RECURRENT_LAYERS --> LAYER_BASE
    NORMALIZATION --> LAYER_BASE
    ADVANCED_LAYERS --> LAYER_BASE
    PREPROCESSING --> LAYER_BASE
    
    LAYER_BASE --> INPUT_SPEC
    LAYER_BASE --> CONSTRAINT
    LAYER_BASE --> INITIALIZER
    LAYER_BASE --> REGULARIZER
    
    MODEL_BASE --> OPTIMIZER
    MODEL_BASE --> LOSS_FUNCTIONS
    MODEL_BASE --> METRICS
    MODEL_BASE --> CALLBACKS
```

Sources: [tfjs-layers/src/version.ts:1-6](), [tfjs-layers/src/engine/container.ts:11-200](), [tfjs-layers/src/layers/recurrent.ts:1-150](), [tfjs-layers/src/exports_layers.ts:11-280]()

---

### Layer Implementation Details: NLP Tokenizers and Multi-Head Attention

The Layers API includes NLP-specific layers such as tokenizers and multi-head attention, compatible with Keras API patterns.

#### Tokenizer Base Class

`Tokenizer` is an abstract base layer for tokenizing string inputs. It defines the core interface:

- `tokenize(inputs: Tensor<string>): Tensor[]` — converts text inputs into tokens.
- Optionally, `detokenize(inputs: Tensor[]): Tensor<string>` — reverses tokenization.
- Vocabulary accessors: `vocabulary`, `vocabularySize`.
- Token-id conversion: `tokenToId(token: string)`, `idToToken(id: number)`.

When called, the layer dispatches to `tokenize` or `detokenize` based on the `mode` argument.

```typescript
export abstract class Tokenizer extends Layer {
  abstract tokenize(inputs: Tensor): Tensor[];
  detokenize(inputs: Tensor[]): Tensor { throw new NotImplementedError(); }
  get vocabulary(): string[] { throw new NotImplementedError(); }
  get vocabularySize(): number { throw new NotImplementedError(); }
  idToToken(id: number): string { throw new NotImplementedError(); }
  tokenToId(token: string): number { throw new NotImplementedError(); }
  override call(inputs: Tensor|Tensor[], {mode = 'tokenize'}: TokenizerOptions={}): Tensor|Tensor[] {
    if (mode === 'tokenize') return this.tokenize(inputs as Tensor);
    if (mode === 'detokenize') return this.detokenize(inputs as Tensor[]);
    throw new ValueError(`Unsupported mode: ${mode}`);
  }
}
```

Subclasses implement tokenization logic, e.g., whitespace splitting or byte-pair encoding tokenizers.

#### BytePairTokenizer

`BytePairTokenizer` is a concrete implementation providing GPT-2 style subword tokenization, using a vocabulary mapping tokens to IDs and merge rules defining BPE merges. It supports padding, prefix space handling, and special token exclusion from splitting.

The input is split into words considering unsplittable tokens, then recursively merged using BPE rules to generate subword tokens.

#### MultiHeadAttention Layer

`MultiHeadAttention` implements the attention mechanism used in Transformer architectures. It projects query, key, and value inputs into multiple attention heads, computes scaled dot-product attention, applies dropout and dense projection to produce an output.

Key implementation details:

- Input shapes: query, key, and value tensors typically have shape `[batch, seq_len, channels]`.
- Parameters: number of heads, key dimension, optional value dimension, dropout rate, use of bias.
- Uses `EinsumDense` layer internally for efficient projection.
- Supports applying attention over specified axes.
- Computes dot-product attention with optional masking.
- Supports output projection back to original or specified feature dimension.

```mermaid
graph LR
    Q["Query tensor"]
    K["Key tensor"]
    V["Value tensor"]
    Q_proj["Projected Q via EinsumDense"]
    K_proj["Projected K via EinsumDense"]
    V_proj["Projected V via EinsumDense"]
    AttentionScores["Scaled dot-product attention"]
    Dropout["Dropout (optional)"]
    OutputProj["Output Projection via EinsumDense"]
    Output["Attention output tensor"]

    Q --> Q_proj
    K --> K_proj
    V --> V_proj
    Q_proj --> AttentionScores
    K_proj --> AttentionScores
    AttentionScores --> Dropout
    Dropout --> V_proj
    V_proj --> OutputProj
    OutputProj --> Output
```

Sources: [tfjs-layers/src/layers/nlp/tokenizers.ts:20-160](), [tfjs-layers/src/layers/nlp/tokenizers_utils.ts:10-180](), [tfjs-layers/src/layers/nlp/multihead_attention.ts:1-1400]()

---

### Model Training Workflow

The Layers API supports model training via the familiar Keras-like interface:

- **Model construction:** Create a `Sequential` or `LayersModel` (functional). Use layer classes (`Dense`, `Conv2D`, `MultiHeadAttention`, etc.) to build architectures.
- **Compilation:** Configure training with `model.compile()`, specifying optimizer, loss functions, metrics.
- **Training:** Use `model.fit()` for training with datasets or tensors. Supports callbacks such as progress monitoring and early stopping.
- **Evaluation:** Use `model.evaluate()` for metrics on test/validation datasets.
- **Prediction:** Use `model.predict()` for inference on new inputs.
- **Saving/loading:** Models can be serialized and saved.

```mermaid
flowchart TD
    START["Start Model Building"]
    
    subgraph "Model Choose"
        CHOOSE_TYPE{"Model Type"}
        SEQ["tf.sequential()"]
        FUNC["tf.model({inputs, outputs})"]
        
        CHOOSE_TYPE --> SEQ
        CHOOSE_TYPE --> FUNC
    end
    
    subgraph "Add Layers"
        ADD_LAYERS["Add Layers using tf.layers API"]
        SET_PARAMS["Set parameters: units, activation, etc."]
        BUILD_ARCH["Define architecture"]
        
        ADD_LAYERS --> SET_PARAMS
        SET_PARAMS --> BUILD_ARCH
    end
    
    subgraph "Compile Model"
        COMPILE["model.compile()"]
        OPTIMIZER["Specify optimizer (adam, sgd, etc.)"]
        LOSS["Specify loss"]
        METRICS["Specify metrics"]
        
        COMPILE --> OPTIMIZER
        COMPILE --> LOSS
        COMPILE --> METRICS
    end
    
    subgraph "Training"
        FIT["model.fit()"]
        TRAIN_DATA["Train data input"]
        CALLBACKS["Callbacks configuration"]
        VALID["Validation data"]
        
        FIT --> TRAIN_DATA
        FIT --> CALLBACKS
        FIT --> VALID
    end
    
    subgraph "Usage"
        PREDICT["model.predict()"]
        EVAL["model.evaluate()"]
        SAVE["model.save()"]
    end
    
    START --> CHOOSE_TYPE
    SEQ --> ADD_LAYERS
    FUNC --> BUILD_ARCH
    BUILD_ARCH --> COMPILE
    METRICS --> FIT
    VALID --> PREDICT
    VALID --> EVAL
    VALID --> SAVE
```

Sources: [tfjs-layers/src/engine/training.ts:1-180](), [tfjs-layers/src/engine/container.ts:11-200]()

---

## Data Flow and Execution Model

### Layer Input and Output Tensors

Layers operate on `Tensor` or `SymbolicTensor` inputs and produce outputs of the same type. The symbolic tensors track computational graphs for model construction.

- Layers expect inputs to conform to `InputSpec`, validating shape and dtype.
- Execution proceeds by calling `layer.apply()` or `model.predict()`, which trigger forward tensor operations through the chain of layers.
- For training, the `fit()` method schedules forward and backward passes with the optimizer.

### Container and Model

Container classes such as `LayersModel` represent a DAG of layers and manage inputs, outputs, and weights.

- Track the topology of connected layers via `Node`s.
- Allow querying outputs for given inputs.
- Manage trainability and weight updates during training.

### NLP Tokenizers Data Flow

- Input: Batch of strings as tensor.
- Tokenizer layers convert strings into integer token sequences (`Tensor[]`).
- Detokenize reverses sequences back into string tensors.
- Token ID vocabularies map tokens and IDs bidirectionally.
- BytePairTokenizer uses a caching mechanism (`BytePairTokenizerCache`) to optimize repeated tokenization.

Sources: [tfjs-layers/src/engine/topology.ts:50-200](), [tfjs-layers/src/layers/nlp/tokenizers.ts:60-160]()

---

## Technical Details of Key Entities

| Component                | Description                                                                                                                | File / Lines                |
|-------------------------|----------------------------------------------------------------------------------------------------------------------------|-----------------------------|
| `Layer` base class      | Abstract interface for all layers defining input/output tensor handling, weight management, serialization, call method.     | `src/engine/topology.ts:30-400`   |
| `Container` (model base)| Represents directed acyclic graph of layers and manages model inputs/outputs, training, and execution.                     | `src/engine/container.ts:50-200`  |
| `Tokenizer`             | Abstract base class for text tokenizers; manages tokenization and detokenization, vocab accessors.                         | `src/layers/nlp/tokenizers.ts:70-160` |
| `BytePairTokenizer`     | Implements GPT-2 style Byte Pair Encoding tokenizer layer with vocabulary and merges rules.                                |  `src/layers/nlp/tokenizers.ts:160-380` |
| `MultiHeadAttention`    | Implements Transformer multi-head attention mechanism using tensor projections and dot-product attention.                   | `src/layers/nlp/multihead_attention.ts:1-1400` |
| `InputLayer`            | Special layer representing model input; auto-generated for Sequential or manually used in functional models.                | `src/exports_layers.ts:10-80`           |
| Convolutional Layers    | Implements `conv1d`, `conv2d` with preprocessing for different data formats and padding, supporting bias and dilation.      | `src/layers/convolutional.ts:30-400`    |
| Training module         | Provides model training routines including `fit()`, `evaluate()`, and `predict()` with batch handling and callbacks.       | `src/engine/training.ts:10-180`          |

---

## Code and Token Relationship: Bridging "Natural Language Space" to "Code Entity Space"

This diagram illustrates how the tokenizer pipeline maps natural language inputs to token sequences and back, bridging strings with model tensors.

```mermaid
flowchart LR
    UserInput["Batch of Sentences (strings tensor)"]
    TokenizerLayer["BytePairTokenizer Layer (`tokenize()` method)"]
    TokenCache["BytePairTokenizerCache (caches splits)"]
    TokenIDs["Token IDs (integer tensors)"]
    ModelInput["Model Input Tensor"]
    DetokenizerLayer["Tokenizer `detokenize()` method"]

    UserInput --> TokenizerLayer
    TokenizerLayer -.-> TokenCache
    TokenizerLayer --> TokenIDs
    TokenIDs --> ModelInput
    ModelInput --> DetokenizerLayer
    DetokenizerLayer --> UserInput
```

Sources: [tfjs-layers/src/layers/nlp/tokenizers.ts:30-160](), [tfjs-layers/src/layers/nlp/tokenizers_utils.ts:100-155]()

---

## Code and Attention Mechanism: MultiHeadAttention Code Entities Mapping

```mermaid
graph LR
    QInput["Query Tensor (query)"]
    KInput["Key Tensor (key)"]
    VInput["Value Tensor (value)"]
    QDense["EinsumDense (query projection)"]
    KDense["EinsumDense (key projection)"]
    VDense["EinsumDense (value projection)"]
    AttentionScores["Compute Attention scores (einsum dot product)"]
    DropoutLayer["Dropout Layer"]
    OutputProjection["EinsumDense (output projection)"]
    OutputTensor["Output Tensor"]

    QInput --> QDense
    KInput --> KDense
    VInput --> VDense
    QDense --> AttentionScores
    KDense --> AttentionScores
    AttentionScores --> DropoutLayer
    DropoutLayer --> OutputProjection
    VDense --> OutputProjection
    OutputProjection --> OutputTensor
```

This diagram links user inputs and detail of internal attention layer components, showing tensor projections, attention score computation, dropout, and final output generation in code.

Sources: [tfjs-layers/src/layers/nlp/multihead_attention.ts:20-500]()

---

## Testing and Development Infrastructure

### Testing Architecture

The Layers API undergoes rigorous testing using Bazel and various backend environments to ensure cross-platform compatibility.

```mermaid
graph TB
    subgraph "Test Execution"
        BAZEL_TEST["bazel test :tests & :tests_gpu"]
        IBAZEL_DEV["ibazel test :tests (watch mode)"]
    end
    
    subgraph "Browser Testing"
        WEBGL2_TEST["WebGL2 Test Suite (:tfjs-layers_webgl2_test)"]
        WEBGL1_TEST["WebGL1 Test Suite (:tfjs-layers_webgl1_test)"] 
        BROWSERSTACK["BrowserStack (cross-browser integration)"]
    end
    
    subgraph "Code Quality and Build Tools"
        CLANG_FORMAT["clang-format (./tools/clang_format_ts.sh)"]
        BAZEL_BUILD["Bazel Build & Release"]
    end
    
    BAZEL_TEST --> WEBGL2_TEST
    BAZEL_TEST --> WEBGL1_TEST
    IBAZEL_DEV --> WEBGL2_TEST
    
    WEBGL2_TEST --> BROWSERSTACK
    WEBGL1_TEST --> BROWSERSTACK
    
    CLANG_FORMAT --> BAZEL_BUILD
```

Sources: [tfjs-layers/package.json:19-38]()

---

## Versioning and Distribution

The Layers package follows the overall TensorFlow.js project version. It is distributed in different formats for ease of use:

| Format               | Description                      | Main File                    |
|----------------------|---------------------------------|-----------------------------|
| Node.js CommonJS     | Backend server environment       | `dist/tf-layers.node.js`     |
| ES6 Modules          | Modern ECMAScript bundlers       | `dist/index.js`              |
| UMD Bundle           | Global browser usage             | `dist/tf-layers.min.js`      |
| TypeScript Definition| For type checking and IDE support| `dist/index.d.ts`            |
| Miniprogram          | WeChat mini-programs             | `dist/miniprogram/*`         |

Sources: [tfjs-layers/package.json:12-18](), [tfjs-layers/src/version.ts:1-10]()

---

# Summary

The TensorFlow.js Layers API enables easy, declarative, and powerful construction of neural networks with a Keras-compatible interface in JavaScript/TypeScript. It comprises modular, extensible layer classes, including specialized NLP layers such as tokenizers and multi-head attention, integrated into a consistent model-building and training framework. The API leverages TensorFlow.js core operations and backends to provide efficient GPU-accelerated and CPU execution, and supports modern model training workflows. The well-designed abstractions and extensive testing ensure reliability across platforms.

---

# References

- Tokenizer base and BytePairTokenizer implementation: `tfjs-layers/src/layers/nlp/tokenizers.ts:20-160`  
- Tokenizer utilities and caching: `tfjs-layers/src/layers/nlp/tokenizers_utils.ts:10-180`  
- MultiHeadAttention implementation: `tfjs-layers/src/layers/nlp/multihead_attention.ts:20-500`  
- Container and LayersModel architecture: `tfjs-layers/src/engine/container.ts:11-200`  
- Layer base classes and export: `tfjs-layers/src/exports_layers.ts:11-280`  
- Training routines: `tfjs-layers/src/engine/training.ts:10-180`  
- Convolutional layers example: `tfjs-layers/src/layers/convolutional.ts:10-170`  
- Versioning and package config: `tfjs-layers/package.json:1-43`  

This completes the technical documentation for the Layers API (section 3.1).

---

# Page: Data API

# Data API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-converter/package.json](tfjs-converter/package.json)
- [tfjs-converter/python/tensorflowjs/version.py](tfjs-converter/python/tensorflowjs/version.py)
- [tfjs-converter/src/version.ts](tfjs-converter/src/version.ts)
- [tfjs-converter/yarn.lock](tfjs-converter/yarn.lock)
- [tfjs-data/BUILD.bazel](tfjs-data/BUILD.bazel)
- [tfjs-data/package.json](tfjs-data/package.json)
- [tfjs-data/src/datasets/csv_dataset_test.ts](tfjs-data/src/datasets/csv_dataset_test.ts)
- [tfjs-data/src/iterators/lazy_iterator_test.ts](tfjs-data/src/iterators/lazy_iterator_test.ts)
- [tfjs-data/src/iterators/microphone_iterator_test.ts](tfjs-data/src/iterators/microphone_iterator_test.ts)
- [tfjs-data/src/iterators/url_chunk_iterator.ts](tfjs-data/src/iterators/url_chunk_iterator.ts)
- [tfjs-data/src/iterators/url_chunk_iterator_test.ts](tfjs-data/src/iterators/url_chunk_iterator_test.ts)
- [tfjs-data/src/iterators/webcam_iterator_test.ts](tfjs-data/src/iterators/webcam_iterator_test.ts)
- [tfjs-data/src/readers.ts](tfjs-data/src/readers.ts)
- [tfjs-data/src/readers_test.ts](tfjs-data/src/readers_test.ts)
- [tfjs-data/src/test_node.ts](tfjs-data/src/test_node.ts)
- [tfjs-data/src/util/deep_map.ts](tfjs-data/src/util/deep_map.ts)
- [tfjs-data/src/util/deep_map_test.ts](tfjs-data/src/util/deep_map_test.ts)
- [tfjs-data/src/util/test_utils.ts](tfjs-data/src/util/test_utils.ts)
- [tfjs-data/src/version.ts](tfjs-data/src/version.ts)
- [tfjs-data/yarn.lock](tfjs-data/yarn.lock)
- [tfjs-layers/package.json](tfjs-layers/package.json)
- [tfjs-layers/src/version.ts](tfjs-layers/src/version.ts)
- [tfjs-layers/yarn.lock](tfjs-layers/yarn.lock)

</details>



## Purpose and Scope

The TensorFlow.js Data API (`@tensorflow/tfjs-data`) provides comprehensive utilities for loading, preprocessing, and efficiently feeding data into machine learning models in JavaScript environments, targeting both browsers and Node.js. It delivers a flexible, composable data pipeline abstraction analogous to TensorFlow Python's `tf.data` API, enabling streamlined dataset creation from multiple sources and complex transformations optimized for asynchronous JavaScript environments.

This section documents the detailed architecture, core classes, data flow, key functions, and usage patterns of the Data API, allowing developers to build efficient machine learning workflows incorporating streaming and batch data seamlessly. 

Sources: [tfjs-data/package.json:1-49]()

## Architecture

The Data API is implemented as a modular package that integrates tightly with `@tensorflow/tfjs-core` for tensor manipulations and memory management, while supporting a broad spectrum of data inputs and transformation utilities. It uses Bazel as the build system, and includes conditional polyfills for browser vs. Node environments.

### Package Architecture

```mermaid
flowchart TD
    subgraph "tfjs-data Package Structure"
        main["dist/tf-data.node.js (Node.js Main)"]
        module["dist/index.js (ES Modules)"]
        browser["dist/tf-data.min.js (Browser UMD)"]
        types["dist/index.d.ts (TypeScript Declarations)"]
        miniprogram["dist/miniprogram/ (WeChat Miniprogram)"]
    end
    
    subgraph "Core Dependencies"
        core["@tensorflow/tfjs-core"]
        seedrandom["seedrandom"]
        nodeFetch["node-fetch"]
        stringDecoder["string_decoder"]
    end
    
    subgraph "Build System"
        bazel["Bazel Build System"]
        tests["Build and Run Tests (Browser & Node)"]
    end
    
    core --> main
    core --> module
    core --> browser
    seedrandom --> main
    nodeFetch --> main
    stringDecoder --> main
    
    bazel --> main
    bazel --> module
    bazel --> browser
    bazel --> tests
```

Sources: [tfjs-data/package.json:1-49]()

### Data Processing Pipeline Architecture

The Data API manages data via `Dataset` abstractions and supports data sources ranging from in-memory arrays to streamed CSV files and hardware device inputs (webcam and microphone).

```mermaid
flowchart LR
    subgraph "Data Sources"
        arrays["JavaScript Arrays"]
        tensors["tf.Tensor Objects"]
        csv["CSV Files/URLs"]
        generators["Generator Functions"]
        files["File System (Node.js)"]
        webcam["Webcam Stream (Browser)"]
        microphone["Microphone Stream (Browser)"]
    end
    
    subgraph "Dataset Operations Layer"
        map["Dataset.map()"]
        filter["Dataset.filter()"]
        batch["Dataset.batch()"]
        shuffle["Dataset.shuffle()"]
        prefetch["Dataset.prefetch()"]
    end
    
    subgraph "Model Integration"
        fitDataset["model.fitDataset()"]
        datasetIteration["Iteration via async iterator"]
    end
    
    arrays --> map
    tensors --> map
    csv --> map
    generators --> map
    files --> map
    webcam --> map
    microphone --> map
    
    map --> filter
    filter --> batch
    batch --> shuffle
    shuffle --> prefetch
    
    prefetch --> fitDataset
    prefetch --> datasetIteration
```

Sources: [tfjs-data/package.json:1-49](), [tfjs-data/src/readers.ts:1-206]()

## Core Concepts

### Dataset Class

`Dataset` is the foundational class representing a potentially infinite sequence of data elements. Each element is typically a tensor or container of tensors and can represent features, labels, or other relevant inputs. Datasets support lazy evaluation and asynchronous iteration to support streaming large or remote data without blocking the main thread.

Key features include:
- Support for synchronous and asynchronous iteration with JavaScript iterators
- Ability to generate data from various sources (arrays, generators, hardware inputs)
- Transformation chaining via methods like `map()`, `filter()`, `batch()`, `shuffle()`, and `prefetch()`

### Data Creation Methods

The Data API exposes factory functions to instantiate datasets from diverse inputs:

```mermaid
flowchart TD
    subgraph "tf.data Dataset Factory Methods"
        array["tf.data.array()"]
        tensor["tf.data.tensor()"]
        csv["tf.data.csv()"]
        generator["tf.data.generator()"]
        webcam["tf.data.webcam()"]
        microphone["tf.data.microphone()"]
    end
    
    subgraph "Underlying Data Sources"
        jsArrays["JavaScript Arrays"]
        tfTensors["tf.Tensor Objects"]
        csvUrls["Remote CSV files (HTTP fetch)"]
        csvFiles["Local CSV files (Node.js)"]
        genFuncs["Generator functions"]
        webcamElement["HTMLVideoElement"]
        audioContext["AudioContext"]
    end
    
    subgraph "Environment Context"
        browserPolyfill["Browser Environment (Polyfills for no fs, node-fetch)"]
        nodeNative["Node.js Environment (Native fs, node-fetch)"]
    end
    
    jsArrays --> array
    tfTensors --> tensor
    csvUrls --> csv
    csvFiles --> csv
    genFuncs --> generator
    webcamElement --> webcam
    audioContext --> microphone
    
    csv --> browserPolyfill
    csv --> nodeNative
    
    array --> dataset["Dataset Instance"]
    tensor --> dataset
    csv --> dataset
    generator --> dataset
    webcam --> dataset
    microphone --> dataset
```

The CSV dataset creation handles decoding columns with optional labeling, including remote URL loading with `node-fetch` (Node.js) or browser fetch API based on environment detection.

Sources: [tfjs-data/src/readers.ts:27-109](), [tfjs-data/package.json:38-48]()

### Data Transformation Pipeline

Datasets support a rich chainable API to gradually transform data streams before feeding models.

```mermaid
flowchart LR
    dataset["Original Dataset"]
    
    mapped["Dataset.map(transformFn)"]
    filtered["Dataset.filter(predicateFn)"]
    batched["Dataset.batch(batchSize)"]
    shuffled["Dataset.shuffle(bufferSize)"]
    prefetched["Dataset.prefetch(bufferSize)"]
    
    dataset --> mapped
    mapped --> filtered
    filtered --> batched
    batched --> shuffled
    shuffled --> prefetched
    
    prefetched --> model["model.fitDataset()"]
```

These transformations enable pre-processing steps such as normalization, shuffling for stochastic gradient descent, batching for efficient GPU usage, and prefetching to overlap computation and loading.

Sources: [tfjs-data/src/readers.ts:27-140], README.md

## Package Structure and Build System

### Distribution Formats

The package produces several build outputs suitable for different environments:

| Format     | File                     | Purpose                                    |
|------------|--------------------------|--------------------------------------------|
| Node.js    | `dist/tf-data.node.js`   | Node.js entry point                        |
| ES Modules | `dist/index.js`          | For bundlers and modern JS environments   |
| Browser    | `dist/tf-data.min.js`    | UMD format for CDN or direct browser usage|
| TypeScript | `dist/index.d.ts`        | TypeScript definitions                     |
| WeChat     | `dist/miniprogram/`      | Compatibility with WeChat Mini Programs   |

### Dependencies and Environment Adaptations

| Dependency      | Version  | Role                                | Environment         |
|-----------------|----------|-----------------------------------|---------------------|
| `@tensorflow/tfjs-core` | peer | Core tensor ops and backend integration | Both                |
| `seedrandom`    | ^3.0.5   | PRNG for shuffling and randomness  | Both                |
| `node-fetch`    | ~2.6.1   | HTTP fetch for Node URL sources    | Node.js only        |
| `string_decoder`| ^1.3.0   | Efficient string decoding          | Node.js only        |

Browser builds provide polyfills or disable use of native Node modules such as `fs`, `node-fetch`, and `string_decoder`:

```json
{
  "fs": false,
  "node-fetch": false,
  "string_decoder": false,
  "crypto": false
}
```

### Build and Test Scripts

The Bazel build system orchestrates build and testing commands:

| Script            | Command                     | Purpose                      |
|-------------------|-----------------------------|------------------------------|
| `build`           | `bazel build :tfjs-data_pkg` | Build all package outputs    |
| `test`            | `bazel test :tests`          | Run all tests                |
| `test-browser`    | `bazel test :tfjs-data_browser_test` | Browser-specific tests    |
| `test-node`       | `bazel test :tfjs-data_test` | Node.js-specific tests       |

Sources: [tfjs-data/package.json:23-48]()

## Usage Patterns

### Creating Datasets

```javascript
// Create dataset from JavaScript array
const arrayDataset = tf.data.array([1, 2, 3, 4, 5]);

// Create dataset from Tensor
const tensorDataset = tf.data.tensor(tf.tensor2d([[1, 2], [3, 4]]));

// Create CSV dataset from URL or local file (Node.js)
const csvDataset = tf.data.csv('https://storage.googleapis.com/tfjs-examples/iris/data.csv');

// Create dataset from generator function
const genDataset = tf.data.generator(function* () {
  for (let i = 0; i < 100; i++) {
    yield i;
  }
});
```

### Transforming Data

```javascript
const transformedDataset = dataset
  .map(x => ({
    xs: x.slice([0], [4]), // Extract first 4 features
    ys: x.slice([4], [1])  // Extract label
  }))
  .batch(32)            // Create batches of 32 elements
  .shuffle(100);        // Shuffle with buffer size 100
```

### Training with Datasets

```javascript
const model = tf.sequential({
  layers: [
    tf.layers.dense({units: 10, activation: 'relu', inputShape: [4]}),
    tf.layers.dense({units: 3, activation: 'softmax'})
  ]
});

model.compile({
  optimizer: 'adam',
  loss: 'categoricalCrossentropy',
  metrics: ['accuracy']
});

await model.fitDataset(transformedDataset, {
  epochs: 10,
  callbacks: {
    onEpochEnd: (epoch, logs) => console.log(`Epoch ${epoch}: loss = ${logs.loss}`)
  }
});
```

Sources: [tfjs-data/src/readers.ts:39-87]()

## Common Use Cases

### Image Classification Pipeline

```mermaid
flowchart LR
    imgSource["Image Sources\n(files, DOM)"]
    imgTensors["Image Tensors\n(tf.browser.fromPixels())"]
    preprocess["Preprocessing\n(resize, normalize)"]
    batchedData["Batched Dataset"]
    model["Model Training\n(model.fitDataset())"]
    
    imgSource --> imgTensors
    imgTensors --> preprocess
    preprocess --> batchedData
    batchedData --> model
```

### Time Series Data Processing Pipeline

```mermaid
flowchart TD
    timeData["Time Series Data"]
    window["Windowing\n(create input/output pairs)"]
    normalize["Normalization"]
    batch["Batching"]
    model["Forecasting Model"]
    
    timeData --> window
    window --> normalize
    normalize --> batch
    batch --> model
```

Sources: README.md examples, conceptual pipelines

## Performance Considerations and Environment-Specific Optimizations

### Browser Environment

- Disables Node.js modules like `fs` and `node-fetch` using polyfills.
- Uses fetch API native to browsers for remote data access.
- Memory constraints and single-threaded nature impose limits on dataset size.
- Use `Dataset.prefetch()` to overlap computation and I/O for smoother training.
- Heavy preprocessing can be offloaded to Web Workers.

### Node.js Environment

- Native `fs` and `node-fetch` enable efficient file and HTTP access.
- Supports larger datasets and streaming from local files.
- Native modules like `string_decoder` optimize text processing.

### Cross-Platform Best Practices

- Use `tf.tidy()` in map functions to manage tensors lifecycle inside transformations.
- Leverage `shuffle()` and `prefetch()` for randomness and I/O overlap.
- Chain lazy transformations instead of eager data loading to minimize memory footprint.
- Use generator or iterator-based datasets for streaming unknown dataset sizes.

Sources: [tfjs-data/package.json:43-48](), [tfjs-data/src/readers.ts:1-140]()

## Integration with TensorFlow.js Ecosystem

The Data API integrates tightly with other TensorFlow.js packages, especially `@tensorflow/tfjs-core` and `@tensorflow/tfjs-layers`, facilitating end-to-end model training pipelines.

```mermaid
flowchart TD
    subgraph "Data Layer"
        dataAPI["@tensorflow/tfjs-data"]
        dataset["Dataset"]
        dataSources["Various Data Sources"]
    end
    
    subgraph "Core Tensor Layer"
        core["@tensorflow/tfjs-core"]
        tensorOps["Tensor Operations"]
        memory["Memory Management"]
    end
    
    subgraph "High-Level API"
        layers["@tensorflow/tfjs-layers"]
        models["Sequential/Functional Models"]
        training["model.fitDataset()"]
    end
    
    subgraph "Model Conversion/Loading"
        converter["@tensorflow/tfjs-converter"]
        savedModels["SavedModel, Keras Model etc."]
    end
    
    dataSources --> dataAPI
    dataAPI --> dataset
    dataset --> core
    core --> tensorOps
    tensorOps --> layers
    layers --> models
    models --> training
    dataset -.-> training
    
    converter --> core
    savedModels --> models
```

The peer dependency on `@tensorflow/tfjs-core` enables tight coupling for tensor lifecycle, backend compatibility, and seamless usage in layers and model workflows.

Sources: [tfjs-data/package.json:34-37](), [tfjs-layers/package.json:2-43]()

## Limitations and Considerations

- Large datasets may be limited by client memory in browser environments.
- File-format support is more limited compared to TensorFlow Python (primarily CSV).
- Operations are constrained by asynchronous JavaScript semantics and event loop considerations.
- The input pipeline requires careful design to avoid blocking or out-of-memory errors in long-running training.

## Example Applications

- Image classification pipelines with webcam or file image inputs
- Text data pipelines involving CSV import and tokenization
- Time series forecasting with windowed dataset transformations
- Recommender systems training on streamed user interaction data

# Summary

The TensorFlow.js Data API provides a powerful, environment-agnostic toolkit for constructing flexible and efficient data pipelines in JavaScript. With support for multiple input sources, composable transformations, and seamless integration into the TensorFlow.js ecosystem, it is fundamental for building scalable machine learning workflows for the web and Node.js.

---

Sources:  
- [tfjs-data/package.json:1-49]()  
- [tfjs-data/src/readers.ts:1-206]()  
- [tfjs-data/src/readers.ts:27-140]()  
- [tfjs-data/src/readers.ts:39-87]()  
- [tfjs-data/package.json:34-48]()  
- [tfjs-layers/package.json:2-43]()  
- README.md excerpts

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-vis/demos/api/index.html](tfjs-vis/demos/api/index.html)
- [tfjs-vis/demos/api/package.json](tfjs-vis/demos/api/package.json)
- [tfjs-vis/demos/api/yarn.lock](tfjs-vis/demos/api/yarn.lock)
- [tfjs-vis/demos/mnist/package.json](tfjs-vis/demos/mnist/package.json)
- [tfjs-vis/demos/mnist/yarn.lock](tfjs-vis/demos/mnist/yarn.lock)
- [tfjs-vis/demos/mnist_internals/package.json](tfjs-vis/demos/mnist_internals/package.json)
- [tfjs-vis/demos/mnist_internals/yarn.lock](tfjs-vis/demos/mnist_internals/yarn.lock)
- [tfjs-vis/karma.conf.js](tfjs-vis/karma.conf.js)
- [tfjs-vis/package.json](tfjs-vis/package.json)
- [tfjs-vis/src/index.ts](tfjs-vis/src/index.ts)
- [tfjs-vis/src/render/barchart.ts](tfjs-vis/src/render/barchart.ts)
- [tfjs-vis/src/render/confusion_matrix.ts](tfjs-vis/src/render/confusion_matrix.ts)
- [tfjs-vis/src/render/heatmap.ts](tfjs-vis/src/render/heatmap.ts)
- [tfjs-vis/src/render/heatmap_test.ts](tfjs-vis/src/render/heatmap_test.ts)
- [tfjs-vis/src/render/histogram.ts](tfjs-vis/src/render/histogram.ts)
- [tfjs-vis/src/render/histogram_test.ts](tfjs-vis/src/render/histogram_test.ts)
- [tfjs-vis/src/render/linechart.ts](tfjs-vis/src/render/linechart.ts)
- [tfjs-vis/src/render/scatterplot.ts](tfjs-vis/src/render/scatterplot.ts)
- [tfjs-vis/src/show/model.ts](tfjs-vis/src/show/model.ts)
- [tfjs-vis/src/show/model_test.ts](tfjs-vis/src/show/model_test.ts)
- [tfjs-vis/src/show/quality.ts](tfjs-vis/src/show/quality.ts)
- [tfjs-vis/src/show/quality_test.ts](tfjs-vis/src/show/quality_test.ts)
- [tfjs-vis/src/show/tensor.ts](tfjs-vis/src/show/tensor.ts)
- [tfjs-vis/src/show/tensor_test.ts](tfjs-vis/src/show/tensor_test.ts)
- [tfjs-vis/src/util/math.ts](tfjs-vis/src/util/math.ts)
- [tfjs-vis/src/util/math_test.ts](tfjs-vis/src/util/math_test.ts)
- [tfjs-vis/src/version.ts](tfjs-vis/src/version.ts)
- [tfjs-vis/yarn.lock](tfjs-vis/yarn.lock)

</details>



This document covers the `@tensorflow/tfjs-vis` package, which provides in-browser visualization utilities specifically designed for TensorFlow.js machine learning workflows. The package offers a comprehensive set of tools for visualizing model training metrics, data distributions, and model outputs directly in web browsers without requiring external visualization servers.

For information about the core TensorFlow.js APIs, see [Core Architecture](#2). For model conversion and loading workflows, see [Model Conversion and Loading](#4).

## Package Overview

The `tfjs-vis` package is a standalone visualization library that integrates seamlessly with TensorFlow.js applications. It provides both a flexible visor system for managing multiple visualizations and a collection of render functions for common machine learning visualization tasks.

```mermaid
graph TB
    subgraph "tfjs-vis Package Structure"
        VISOR["Visor System"]
        RENDER["Render Functions"]
        UTIL["Utility Functions"]
    end
    
    subgraph "Core Dependencies"
        VEGA["vega/vega-lite<br/>Advanced Charts"]
        D3["d3-selection/d3-format<br/>DOM & Data"]
        PREACT["preact<br/>UI Components"]
        GLAMOR["glamor<br/>CSS-in-JS"]
    end
    
    subgraph "TensorFlow.js Integration"
        TFJS["@tensorflow/tfjs-core<br/>Tensor Operations"]
    end
    
    VISOR --> PREACT
    RENDER --> VEGA
    RENDER --> D3
    VISOR --> GLAMOR
    RENDER --> TFJS
```

**Visor System Architecture**

Sources: [tfjs-vis/package.json:1-81](), [tfjs-vis/demos/api/index.html:21-27]()

## Visor System

The visor system provides a flexible interface for managing multiple visualization surfaces organized into tabs. This allows users to create persistent, organized visualization dashboards that can be updated throughout model training and evaluation.

```mermaid
graph TB
    subgraph "Visor Instance Management"
        VI["tfvis.visor()"]
        SURFACE["surface()"]
        TAB["Tab Management"]
    end
    
    subgraph "Surface Configuration"
        NAME["Surface Name"]
        TABNAME["Tab Name"] 
        OPTS["Surface Options"]
    end
    
    subgraph "DOM Integration"
        CONTAINER["Container Elements"]
        EMBED["Embedded Charts"]
        LAYOUT["Layout Management"]
    end
    
    VI --> SURFACE
    SURFACE --> NAME
    SURFACE --> TABNAME
    SURFACE --> OPTS
    SURFACE --> CONTAINER
    CONTAINER --> EMBED
    TAB --> LAYOUT
```

**Visor API Usage Pattern**

The visor creates surfaces that can be referenced by name and tab, providing persistent containers for visualizations:

```javascript
const visor = tfvis.visor();
const surface1 = visor.surface({ name: 'Training Metrics', tab: 'Training' });
const surface2 = visor.surface({ name: 'Model Architecture', tab: 'Analysis' });
```

Sources: [tfjs-vis/demos/api/index.html:70-81]()

## Render Functions

The package provides specialized render functions for common machine learning visualization tasks. Each render function can target either visor surfaces or standard DOM containers and supports re-rendering for dynamic updates.

```mermaid
graph TB
    subgraph "Render Function Categories"
        TABLE["render.table()"]
        CHARTS["Chart Functions"]
        STATS["Statistical Views"]
        MATRIX["Matrix Functions"]
    end
    
    subgraph "Chart Functions"
        BAR["render.barchart()"]
        HIST["render.histogram()"]
        LINE["render.linechart()"]
        SCATTER["render.scatterplot()"]
    end

    subgraph "Matrix Functions"
        HEAT["render.heatmap()"]
        CONF["render.confusionMatrix()"]
    end
    
    subgraph "Data Input Types"
        ARRAYS["Number Arrays"]
        OBJECTS["Object Arrays"] 
        TENSORS["TensorFlow.js Tensors"]
    end
    
    subgraph "Output Targets"
        VISOR_SURF["Visor Surfaces"]
        DOM_ELEM["DOM Elements"]
    end
    
    CHARTS --> BAR
    CHARTS --> HIST
    CHARTS --> LINE
    CHARTS --> SCATTER
    MATRIX --> HEAT
    MATRIX --> CONF
    
    TABLE --> VISOR_SURF
    TABLE --> DOM_ELEM
    BAR --> VISOR_SURF
    BAR --> DOM_ELEM
    HEAT --> VISOR_SURF
    CONF --> VISOR_SURF
```

**Render Function Architecture**

Sources: [tfjs-vis/demos/api/index.html:89-315](), [tfjs-vis/src/render/heatmap.ts:63-65](), [tfjs-vis/src/render/confusion_matrix.ts:69-71]()

### Table Rendering

The `render.table` function displays structured data with headers and values, supporting HTML content within cells:

```javascript
const headers = ['Epoch', 'Loss', 'Accuracy'];
const values = [[1, 0.4, 0.8], [2, 0.3, 0.85], [3, 0.2, 0.9]];
tfvis.render.table(surface, { headers, values });
```

Sources: [tfjs-vis/demos/api/index.html:91-112]()

### Chart Rendering

Chart functions support customization options including dimensions, colors, labels, and real-time updates:

```javascript
// Bar chart with custom styling
const data = [
  { index: 0, value: 50 },
  { index: 1, value: 100 }
];
tfvis.render.barchart(container, data, {
  xLabel: 'Epoch',
  yLabel: 'Loss',
  width: 500,
  height: 250,
  color: 'tomato'
});
```

Sources: [tfjs-vis/demos/api/index.html:116-165]()

### Matrix and Heatmap Rendering

The `heatmap` and `confusionMatrix` functions provide specialized views for 2D data. `heatmap` supports `tf.Tensor` inputs directly and handles row-major conversions [tfjs-vis/src/render/heatmap.ts:102-124]().

`confusionMatrix` includes specific logic for shading the diagonal, which can be toggled to focus on misclassifications [tfjs-vis/src/render/confusion_matrix.ts:95-117]().

Sources: [tfjs-vis/src/render/heatmap.ts:63-136](), [tfjs-vis/src/render/confusion_matrix.ts:69-131]()

### Histogram with Statistics

The histogram function automatically generates statistical summaries alongside the visualization, handling special values like NaN and Infinity:

```javascript
const data = [1, 2, 3, 4, 5, NaN, Infinity];
tfvis.render.histogram(container, data, {
  stats: true  // Shows count, min, max, zeros, NaN values
});
```

Sources: [tfjs-vis/src/render/histogram_test.ts:114-140]()

## Technical Implementation

The visualization system is built on a layered architecture that combines multiple specialized libraries for optimal performance and flexibility.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["TensorFlow.js Application"]
        TFVIS["tfjs-vis API"]
    end
    
    subgraph "Visualization Engine"
        VEGA_ENGINE["Vega-Lite Specs"]
        VEGA_EMBED["vega-embed"]
        D3_OPS["d3-selection Operations"]
    end
    
    subgraph "UI Framework"
        PREACT_COMP["Preact Components"] 
        GLAMOR_CSS["Glamor Styling"]
    end
    
    subgraph "Data Processing"
        STATS["Statistical Calculations"]
        FORMAT["d3-format"]
        TRANSFORM["Data Transformations"]
        TENSOR_PROC["Tensor.data() Operations"]
    end
    
    subgraph "DOM Output"
        CANVAS["Canvas Elements"]
        SVG["SVG Elements"]
        HTML["HTML Tables"]
    end
    
    APP --> TFVIS
    TFVIS --> VEGA_ENGINE
    TFVIS --> PREACT_COMP
    TFVIS --> STATS
    TFVIS --> TENSOR_PROC
    
    VEGA_ENGINE --> VEGA_EMBED
    VEGA_EMBED --> CANVAS
    VEGA_EMBED --> SVG
    
    PREACT_COMP --> GLAMOR_CSS
    PREACT_COMP --> HTML
    
    STATS --> FORMAT
    STATS --> TRANSFORM
    D3_OPS --> HTML
```

**Visualization Rendering Pipeline**

### Re-rendering and Updates

All render functions support efficient re-rendering by reusing existing DOM containers. This enables smooth updates during model training:

```javascript
// Efficient re-rendering pattern
for (let epoch = 0; epoch < numEpochs; epoch++) {
  const metrics = await model.fit(data);
  // Same container, updated data
  await tfvis.render.barchart(container, metrics, options);
}
```

Sources: [tfjs-vis/demos/api/index.html:208-238]()

### Data Type Support

The system handles multiple data input formats including native JavaScript arrays, typed arrays, and TensorFlow.js tensors. For heatmaps, the implementation explicitly checks for `tf.Tensor` and extracts data using `inputValues.data()` [tfjs-vis/src/render/heatmap.ts:102-110]().

Sources: [tfjs-vis/src/render/histogram_test.ts:48-74](), [tfjs-vis/src/render/heatmap.ts:102-112]()

### Statistical Analysis

The histogram function includes comprehensive statistical analysis with special handling for edge cases:

```javascript
// Automatic statistics generation
const stats = {
  numVals: 200,
  min: -30,
  max: 140, 
  numZeros: 2,    // Count and percentage
  numNans: 5      // Count and percentage  
};
```

Sources: [tfjs-vis/src/render/histogram_test.ts:156-183]()

## Integration Patterns

The package is designed to integrate seamlessly with TensorFlow.js training workflows, providing visualization capabilities that complement model development and evaluation processes.

### Model Training Integration

The `tfvis.show` namespace provides helper functions like `fitCallbacks` to automatically hook into the `LayersModel.fit` process.

```javascript
const model = tf.sequential({...});

// Create visualization surfaces
const lossContainer = tfvis.visor().surface({
  name: 'Loss', tab: 'Training'
});

// Training loop with live updates
await model.fit(trainData, {
  callbacks: tfvis.show.fitCallbacks(lossContainer, ['loss', 'acc'])
});
```

Sources: [tfjs-vis/package.json:70-71](), [tfjs-vis/demos/api/index.html:1-56](), [tfjs-vis/src/show/model.ts:1-20]()

---

# Page: Model Conversion and Loading

# Model Conversion and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [e2e/integration_tests/metadata.py](e2e/integration_tests/metadata.py)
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
- [tfjs-converter/src/executor/graph_model.ts](tfjs-converter/src/executor/graph_model.ts)
- [tfjs-converter/src/executor/graph_model_test.ts](tfjs-converter/src/executor/graph_model_test.ts)
- [tfjs-core/src/io/http.ts](tfjs-core/src/io/http.ts)
- [tfjs-core/src/io/io.ts](tfjs-core/src/io/io.ts)
- [tfjs-core/src/io/io_utils.ts](tfjs-core/src/io/io_utils.ts)
- [tfjs-core/src/io/io_utils_test.ts](tfjs-core/src/io/io_utils_test.ts)
- [tfjs-core/src/io/progress.ts](tfjs-core/src/io/progress.ts)
- [tfjs-core/src/io/router_registry_test.ts](tfjs-core/src/io/router_registry_test.ts)
- [tfjs-core/src/io/types.ts](tfjs-core/src/io/types.ts)
- [tfjs-core/src/io/weights_loader.ts](tfjs-core/src/io/weights_loader.ts)
- [tfjs-core/src/io/weights_loader_test.ts](tfjs-core/src/io/weights_loader_test.ts)
- [tfjs-node/python/int64_model.py](tfjs-node/python/int64_model.py)
- [tfjs-node/python/unint8_model.py](tfjs-node/python/unint8_model.py)

</details>



This document covers the TensorFlow.js model conversion system and model loading mechanisms. The conversion system transforms TensorFlow models from various formats (SavedModel, Keras H5, Keras v3, TensorFlow Hub modules) into web-compatible formats that can be loaded and executed in browsers or Node.js environments. For information about the runtime execution of these converted models, see [Core Architecture](#2).

The system consists of two main components: a Python-based conversion pipeline that performs the actual model transformation, and JavaScript APIs for loading the converted models in web environments.

## Conversion System Architecture

The TensorFlow.js conversion system follows a modular architecture where different input formats are processed through format-specific converters that ultimately produce standardized web-friendly outputs.

```mermaid
graph TB
    subgraph "Input Formats"
        SM["tf_saved_model"]
        H5["keras (HDF5)"]
        V3["keras_keras (.keras)"]
        HUB["tf_hub"]
        FROZEN["tf_frozen_model"]
        KERAS_SM["keras_saved_model"]
    end
    
    subgraph "Converter Dispatch"
        DISPATCHER["converter.py: dispatch functions"]
        CLI["tensorflowjs_converter CLI"]
        WIZARD["wizard.py"]
    end
    
    subgraph "Format Processors"
        TF_CONV["tf_saved_model_conversion_v2.py"]
        H5_CONV["keras_h5_conversion.py"]
        V3_CONV["dispatch_keras_keras_to_tfjs_layers_model_conversion"]
    end
    
    subgraph "Graph Optimization"
        GRAPPLER["_run_grappler()"]
        FUSE_OPS["fuse_prelu.py, fuse_depthwise_conv2d.py"]
        NORM_OPS["normalize_bias_add.py"]
    end
    
    subgraph "Output Formats"
        GRAPH_MODEL["tfjs_graph_model"]
        LAYERS_MODEL["tfjs_layers_model"]
    end
    
    SM --> TF_CONV
    H5 --> H5_CONV
    V3 --> V3_CONV
    HUB --> TF_CONV
    FROZEN --> TF_CONV
    KERAS_SM --> H5_CONV
    
    DISPATCHER --> TF_CONV
    DISPATCHER --> H5_CONV
    DISPATCHER --> V3_CONV
    CLI --> DISPATCHER
    WIZARD --> DISPATCHER
    
    TF_CONV --> GRAPPLER
    GRAPPLER --> FUSE_OPS
    FUSE_OPS --> NORM_OPS
    
    TF_CONV --> GRAPH_MODEL
    H5_CONV --> LAYERS_MODEL
    V3_CONV --> LAYERS_MODEL
    
    NORM_OPS --> GRAPH_MODEL
```

**Conversion System Component Flow**

Sources: [tfjs-converter/python/tensorflowjs/converters/converter.py:42-103](), [tfjs-converter/python/tensorflowjs/converters/converter.py:105-186](), [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:15-50](), [tfjs-converter/python/tensorflowjs/converters/common.py:41-49]()

## Supported Model Formats

The conversion system supports multiple input and output formats with specific conversion pathways:

| Input Format | Description | Primary Converter | Output Formats |
|-------------|-------------|------------------|----------------|
| `tf_saved_model` | TensorFlow SavedModel | `tf_saved_model_conversion_v2` | `tfjs_graph_model` |
| `keras` | Keras HDF5 files | `keras_h5_conversion` | `tfjs_layers_model`, `tfjs_graph_model` |
| `keras_keras` | Keras v3 (.keras) files | `converter.py` | `tfjs_layers_model` |
| `tf_hub` | TensorFlow Hub modules | `tf_saved_model_conversion_v2` | `tfjs_graph_model` |
| `tf_frozen_model` | Frozen TensorFlow graphs | `tf_saved_model_conversion_v2` | `tfjs_graph_model` |
| `keras_saved_model` | Keras SavedModel format | `keras_h5_conversion` | `tfjs_layers_model` |

Sources: [tfjs-converter/python/tensorflowjs/converters/common.py:41-49](), [tfjs-converter/python/tensorflowjs/converters/converter.py:105-133]()

## Core Conversion Pipeline

The conversion process follows a standardized pipeline regardless of input format, with format-specific preprocessing followed by common optimization and serialization steps. For detailed information on Python-specific tools, see [Python Conversion Tools](#4.2).

### Graph Optimization and Fusion

The conversion pipeline applies several optimization passes to improve model performance:

- **Grappler Integration**: The system integrates TensorFlow's Grappler optimizer through the `_run_grappler()` function [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:123-131](). It includes pruning, constant folding, and arithmetic optimization [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:157-169]().
- **PReLU Fusion**: `fuse_ops_for_prelu()` combines separate Relu, Mul, and Neg operations into single PReLU ops [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py:29-131]().
- **Batch Norm Folding**: `fold_batch_norms.fold_batch_norms()` folds batch normalization parameters into weights of preceding operations [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:172-172]().

Sources: [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:132-211](), [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py:141-191]()

## Model Loading System

The JavaScript side of the system provides APIs for loading the converted models. For details on loading strategies and GraphModel vs LayersModel, see [Model Formats and Loading](#4.1).

### GraphModel Loading Architecture

The `GraphModel` class in `tfjs-converter` is responsible for loading and executing converted `SavedModel` artifacts.

```mermaid
graph TB
    subgraph "GraphModel (graph_model.ts)"
        LOAD["load()"]
        SYNC["loadSync()"]
        STREAM["loadStreaming()"]
        WMAP["loadWithWeightMap()"]
    end
    
    subgraph "IO System (tfjs-core/io)"
        HTTP["HTTPRequest.load()"]
        DECODE["decodeWeights()"]
        STREAM_DECODE["decodeWeightsStream()"]
    end
    
    LOAD --> HTTP
    HTTP --> SYNC
    HTTP --> STREAM
    SYNC --> DECODE
    STREAM --> STREAM_DECODE
    DECODE --> WMAP
    STREAM_DECODE --> WMAP
```

**GraphModel Loading and Decoding Logic**

Sources: [tfjs-converter/src/executor/graph_model.ts:44-94](), [tfjs-converter/src/executor/graph_model.ts:144-168](), [tfjs-converter/src/executor/graph_model.ts:176-181](), [tfjs-core/src/io/http.ts:188-193]()

### IO Handlers and Protocols

The `tfjs-core` package defines the `IOHandler` interface and implementations for various environments:
- **HTTP**: `HTTPRequest` uses the `fetch` API to retrieve `model.json` and binary weight shards [tfjs-core/src/io/http.ts:35-87]().
- **Decoding**: `decodeWeights` transforms flat `ArrayBuffer` data into a `NamedTensorMap` based on `WeightsManifestEntry` specifications [tfjs-core/src/io/io_utils.ts:119-135]().

Sources: [tfjs-core/src/io/http.ts:138-178](), [tfjs-core/src/io/io_utils.ts:185-210](), [tfjs-core/src/io/types.ts:76-110]()

## Quantization Support

The conversion system supports weight quantization to reduce model size by converting 32-bit floats to smaller types:

| Quantization Type | Flag | DType Mapping |
|------------------|------|-------------|
| Float16 | `QUANTIZATION_TYPE_FLOAT16` | `float16` (2 bytes) |
| UInt16 | `QUANTIZATION_TYPE_UINT16` | `uint16` (2 bytes) |
| UInt8 | `QUANTIZATION_TYPE_UINT8` | `uint8` (1 byte) |

Sources: [tfjs-converter/python/tensorflowjs/converters/common.py:58-61](), [tfjs-core/src/io/types.ts:23-31](), [tfjs-core/src/io/io_utils.ts:142-144]()

---

# Page: Model Formats and Loading

# Model Formats and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [CONTRIBUTING_MISSING_OP.md](CONTRIBUTING_MISSING_OP.md)
- [tfjs-converter/.vscode/launch.json](tfjs-converter/.vscode/launch.json)
- [tfjs-converter/cloudbuild_nightly.yml](tfjs-converter/cloudbuild_nightly.yml)
- [tfjs-converter/docs/supported_ops.md](tfjs-converter/docs/supported_ops.md)
- [tfjs-converter/python/README.md](tfjs-converter/python/README.md)
- [tfjs-converter/python/build-pip-package.sh](tfjs-converter/python/build-pip-package.sh)
- [tfjs-converter/python/extra-requirements.txt](tfjs-converter/python/extra-requirements.txt)
- [tfjs-converter/python/requirements-dev.txt](tfjs-converter/python/requirements-dev.txt)
- [tfjs-converter/python/setup.py](tfjs-converter/python/setup.py)
- [tfjs-converter/python/tensorflowjs/converters/fold_batch_norms.py](tfjs-converter/python/tensorflowjs/converters/fold_batch_norms.py)
- [tfjs-converter/python/tensorflowjs/converters/fold_batch_norms_test.py](tfjs-converter/python/tensorflowjs/converters/fold_batch_norms_test.py)
- [tfjs-converter/python/tensorflowjs/converters/keras_h5_conversion.py](tfjs-converter/python/tensorflowjs/converters/keras_h5_conversion.py)
- [tfjs-converter/python/tensorflowjs/op_list/basic_math.json](tfjs-converter/python/tensorflowjs/op_list/basic_math.json)
- [tfjs-converter/python/tensorflowjs/op_list/control.json](tfjs-converter/python/tensorflowjs/op_list/control.json)
- [tfjs-converter/python/tensorflowjs/op_list/hash_table.json](tfjs-converter/python/tensorflowjs/op_list/hash_table.json)
- [tfjs-converter/python/tensorflowjs/op_list/normalization.json](tfjs-converter/python/tensorflowjs/op_list/normalization.json)
- [tfjs-converter/python/tensorflowjs/op_list/reduction.json](tfjs-converter/python/tensorflowjs/op_list/reduction.json)
- [tfjs-converter/python/tensorflowjs/op_list/sparse.json](tfjs-converter/python/tensorflowjs/op_list/sparse.json)
- [tfjs-converter/python/tensorflowjs/op_list/string.json](tfjs-converter/python/tensorflowjs/op_list/string.json)
- [tfjs-converter/python/tensorflowjs/quantization.py](tfjs-converter/python/tensorflowjs/quantization.py)
- [tfjs-converter/python/tensorflowjs/quantization_test.py](tfjs-converter/python/tensorflowjs/quantization_test.py)
- [tfjs-converter/python/tensorflowjs/read_weights.py](tfjs-converter/python/tensorflowjs/read_weights.py)
- [tfjs-converter/python/tensorflowjs/read_weights_test.py](tfjs-converter/python/tensorflowjs/read_weights_test.py)
- [tfjs-converter/python/tensorflowjs/write_weights.py](tfjs-converter/python/tensorflowjs/write_weights.py)
- [tfjs-converter/python/tensorflowjs/write_weights_test.py](tfjs-converter/python/tensorflowjs/write_weights_test.py)
- [tfjs-converter/scripts/cloud_funcs/README.md](tfjs-converter/scripts/cloud_funcs/README.md)
- [tfjs-converter/scripts/cloud_funcs/trigger_nightly/index.js](tfjs-converter/scripts/cloud_funcs/trigger_nightly/index.js)
- [tfjs-converter/scripts/cloud_funcs/trigger_nightly/package.json](tfjs-converter/scripts/cloud_funcs/trigger_nightly/package.json)
- [tfjs-converter/scripts/gen_doc.ts](tfjs-converter/scripts/gen_doc.ts)
- [tfjs-converter/src/executor/execution_context.ts](tfjs-converter/src/executor/execution_context.ts)
- [tfjs-converter/src/executor/graph_executor.ts](tfjs-converter/src/executor/graph_executor.ts)
- [tfjs-converter/src/executor/graph_executor_test.ts](tfjs-converter/src/executor/graph_executor_test.ts)
- [tfjs-converter/src/executor/graph_model.ts](tfjs-converter/src/executor/graph_model.ts)
- [tfjs-converter/src/executor/graph_model_test.ts](tfjs-converter/src/executor/graph_model_test.ts)
- [tfjs-converter/src/executor/hash_table.ts](tfjs-converter/src/executor/hash_table.ts)
- [tfjs-converter/src/executor/model_analysis.ts](tfjs-converter/src/executor/model_analysis.ts)
- [tfjs-converter/src/executor/tensor_array_test.ts](tfjs-converter/src/executor/tensor_array_test.ts)
- [tfjs-converter/src/executor/tensor_list.ts](tfjs-converter/src/executor/tensor_list.ts)
- [tfjs-converter/src/executor/tensor_list_test.ts](tfjs-converter/src/executor/tensor_list_test.ts)
- [tfjs-converter/src/executor/tensor_utils.ts](tfjs-converter/src/executor/tensor_utils.ts)
- [tfjs-converter/src/metadata_test.ts](tfjs-converter/src/metadata_test.ts)
- [tfjs-converter/src/operations/executors/basic_math_executor.ts](tfjs-converter/src/operations/executors/basic_math_executor.ts)
- [tfjs-converter/src/operations/executors/basic_math_executor_test.ts](tfjs-converter/src/operations/executors/basic_math_executor_test.ts)
- [tfjs-converter/src/operations/executors/control_executor.ts](tfjs-converter/src/operations/executors/control_executor.ts)
- [tfjs-converter/src/operations/executors/control_executor_test.ts](tfjs-converter/src/operations/executors/control_executor_test.ts)
- [tfjs-converter/src/operations/executors/hash_table_executor.ts](tfjs-converter/src/operations/executors/hash_table_executor.ts)
- [tfjs-converter/src/operations/executors/normalization_executor.ts](tfjs-converter/src/operations/executors/normalization_executor.ts)
- [tfjs-converter/src/operations/executors/normalization_executor_test.ts](tfjs-converter/src/operations/executors/normalization_executor_test.ts)
- [tfjs-converter/src/operations/executors/reduction_executor.ts](tfjs-converter/src/operations/executors/reduction_executor.ts)
- [tfjs-converter/src/operations/executors/reduction_executor_test.ts](tfjs-converter/src/operations/executors/reduction_executor_test.ts)
- [tfjs-converter/src/operations/executors/sparse_executor.ts](tfjs-converter/src/operations/executors/sparse_executor.ts)
- [tfjs-converter/src/operations/executors/sparse_executor_test.ts](tfjs-converter/src/operations/executors/sparse_executor_test.ts)
- [tfjs-converter/src/operations/executors/string_executor.ts](tfjs-converter/src/operations/executors/string_executor.ts)
- [tfjs-converter/src/operations/executors/string_executor_test.ts](tfjs-converter/src/operations/executors/string_executor_test.ts)
- [tfjs-converter/src/operations/executors/utils.ts](tfjs-converter/src/operations/executors/utils.ts)
- [tfjs-converter/src/operations/op_mapper_schema.ts](tfjs-converter/src/operations/op_mapper_schema.ts)
- [tfjs-converter/src/operations/operation_executor.ts](tfjs-converter/src/operations/operation_executor.ts)
- [tfjs-converter/src/operations/operation_executor_test.ts](tfjs-converter/src/operations/operation_executor_test.ts)
- [tfjs-converter/src/operations/operation_mapper.ts](tfjs-converter/src/operations/operation_mapper.ts)
- [tfjs-converter/src/operations/operation_mapper_test.ts](tfjs-converter/src/operations/operation_mapper_test.ts)
- [tfjs-converter/src/operations/types.ts](tfjs-converter/src/operations/types.ts)
- [tfjs-core/src/io/http.ts](tfjs-core/src/io/http.ts)
- [tfjs-core/src/io/io.ts](tfjs-core/src/io/io.ts)
- [tfjs-core/src/io/io_utils.ts](tfjs-core/src/io/io_utils.ts)
- [tfjs-core/src/io/io_utils_test.ts](tfjs-core/src/io/io_utils_test.ts)
- [tfjs-core/src/io/progress.ts](tfjs-core/src/io/progress.ts)
- [tfjs-core/src/io/router_registry_test.ts](tfjs-core/src/io/router_registry_test.ts)
- [tfjs-core/src/io/types.ts](tfjs-core/src/io/types.ts)
- [tfjs-core/src/io/weights_loader.ts](tfjs-core/src/io/weights_loader.ts)
- [tfjs-core/src/io/weights_loader_test.ts](tfjs-core/src/io/weights_loader_test.ts)
- [tfjs-core/src/ops/euclidean_norm.ts](tfjs-core/src/ops/euclidean_norm.ts)
- [tfjs-core/src/ops/euclidean_norm_test.ts](tfjs-core/src/ops/euclidean_norm_test.ts)
- [tfjs-core/src/public/chained_ops/euclidean_norm.ts](tfjs-core/src/public/chained_ops/euclidean_norm.ts)

</details>



This document covers the model format conversion system and loading mechanisms in TensorFlow.js. It details the supported input formats, the conversion pipeline architecture, output format specifications, and the loading process for running models in JavaScript environments.

For information about the higher-level Layers API used with loaded models, see [Layers API](#3.1). For details on the Data API for input processing, see [Data API](#3.2).

## Supported Input Model Formats

TensorFlow.js supports conversion from multiple Python-based machine learning frameworks and formats through the `tensorflowjs_converter` tool and Python API.

### Core Input Formats

| Format | Description | Converter Function |
|--------|-------------|-------------------|
| `tf_saved_model` | TensorFlow SavedModel format | `convert_tf_saved_model` |
| `keras` | Keras HDF5 model files (.h5) | `dispatch_keras_h5_to_tfjs_*_conversion` |
| `keras_saved_model` | tf.keras SavedModel format | `dispatch_keras_saved_model_to_tensorflowjs_conversion` |
| `tf_hub` | TensorFlow Hub modules | `convert_tf_saved_model` |
| `tf_frozen_model` | Frozen graph format (deprecated) | `convert_tf_frozen_model` |
| `tfjs_layers_model` | Existing TensorFlow.js layers format | `dispatch_tensorflowjs_to_*_conversion` |

**Input Format Architecture**
```mermaid
flowchart TD
    subgraph Python["Python Ecosystem"]
        TF["tf_saved_model<br/>SavedModel Directory"]
        KERAS["keras<br/>HDF5 Files (.h5)"]
        KERAS_SM["keras_saved_model<br/>SavedModel Format"]
        TFHUB["tf_hub<br/>Hub Module URL/Path"]
        FROZEN["tf_frozen_model<br/>Frozen Graph (.pb)"]
        JAX["JAX/Flax Models<br/>(via jax_conversion)"]
    end
    
    subgraph Converter["tensorflowjs_converter"]
        DISPATCH["converter.dispatch_*_conversion"]
        TF_CONV["tf_saved_model_conversion_v2"]
        H5_CONV["keras_h5_conversion"]
        JAX_CONV["jax_conversion"]
    end
    
    TF --> TF_CONV
    KERAS --> H5_CONV
    KERAS_SM --> TF_CONV
    TFHUB --> TF_CONV
    FROZEN --> TF_CONV
    JAX --> JAX_CONV
    
    TF_CONV --> DISPATCH
    H5_CONV --> DISPATCH
    JAX_CONV --> DISPATCH
```

Sources: [tfjs-converter/python/tensorflowjs/converters/converter.py:42-577](), [tfjs-converter/python/tensorflowjs/converters/common.py:41-48]()

## TensorFlow.js Output Formats

The conversion process produces two distinct TensorFlow.js model formats, each optimized for different use cases.

### Graph Model Format

The Graph Model format (`tfjs_graph_model`) is optimized for inference performance through graph optimization techniques. It is represented by the `GraphModel` class [tfjs-converter/src/executor/graph_model.ts:44-45]().

**Key Characteristics:**
- **Format identifier**: `TFJS_GRAPH_MODEL_FORMAT = 'graph-model'`
- **Primary file**: `model.json` containing topology and weights manifest
- **Weight storage**: Sharded binary files (`group1-shard1of1.bin`, etc.)
- **Optimization**: Includes Grappler optimizations, op fusion, and constant folding
- **Use case**: Production inference, faster execution
- **Limitation**: Inference-only, no training support

### Layers Model Format

The Layers Model format (`tfjs_layers_model`) maintains Keras compatibility and supports both training and inference.

**Key Characteristics:**
- **Format identifier**: `TFJS_LAYERS_MODEL_FORMAT = 'layers-model'`
- **Primary file**: `model.json` with complete model topology
- **Weight storage**: Sharded binary files with layer-wise organization
- **Keras compatibility**: Preserves layer structure and configuration
- **Use case**: Training, transfer learning, full model manipulation
- **JavaScript API**: Loaded via `tf.loadLayersModel()`

**Output Format Comparison**
```mermaid
flowchart LR
    subgraph GraphModel["Graph Model (tfjs_graph_model)"]
        GM_JSON["model.json<br/>- format: 'graph-model'<br/>- modelTopology (GraphDef)<br/>- signature<br/>- weightsManifest"]
        GM_WEIGHTS["Weight Shards<br/>group1-shard1of*.bin"]
        GM_JSON --> GM_WEIGHTS
    end
    
    subgraph LayersModel["Layers Model (tfjs_layers_model)"]
        LM_JSON["model.json<br/>- format: 'layers-model'<br/>- modelTopology (Keras config)<br/>- weightsManifest<br/>- keras_version"]
        LM_WEIGHTS["Weight Shards<br/>group1-shard1of*.bin<br/>(layer-organized)"]
        LM_JSON --> LM_WEIGHTS
    end
```

Sources: [tfjs-converter/python/tensorflowjs/converters/common.py:27-29](), [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:301-349]()

## Conversion Pipeline Architecture

The conversion system follows a multi-stage pipeline that processes models from various input formats into optimized TensorFlow.js representations.

### Core Conversion Functions

**Main Conversion Pipeline**
```mermaid
flowchart TD
    INPUT["Input Model<br/>(SavedModel/Keras/etc.)"]
    
    subgraph LoadingStage["Model Loading"]
        LOAD_MODEL["_load_model()"]
        FREEZE["_freeze_saved_model_v2()<br/>convert_variables_to_constants_v2"]
    end
    
    subgraph OptimizationStage["Graph Optimization"]
        OPTIMIZE["optimize_graph()"]
        GRAPPLER["_run_grappler()<br/>tf_optimizer.OptimizeGraph"]
        FUSE_BN["fold_batch_norms.fold_batch_norms()"]
        FUSE_PRELU["fuse_prelu.fuse_ops_for_prelu()"]
        VALIDATE["validate()<br/>Check supported ops"]
    end
    
    subgraph WeightExtraction["Weight Processing"]
        EXTRACT["extract_weights()"]
        EXTRACT_CONST["extract_const_nodes()"]
        QUANTIZE["quantization_dtype_map"]
    end
    
    subgraph ArtifactGeneration["Artifact Writing"]
        WRITE["write_artifacts()"]
        MODEL_JSON["model.json"]
        WEIGHT_SHARDS["Weight binary files"]
    end
    
    INPUT --> LOAD_MODEL
    LOAD_MODEL --> FREEZE
    FREEZE --> OPTIMIZE
    OPTIMIZE --> GRAPPLER
    GRAPPLER --> FUSE_BN
    FUSE_BN --> FUSE_PRELU
    FUSE_PRELU --> VALIDATE
    VALIDATE --> EXTRACT
    EXTRACT --> EXTRACT_CONST
    EXTRACT_CONST --> QUANTIZE
    QUANTIZE --> WRITE
    WRITE --> MODEL_JSON
    WRITE --> WEIGHT_SHARDS
```

### Graph Optimization Process

The conversion pipeline applies several optimization passes to improve inference performance:

1.  **Initial Grappler Pass**: Pruning, constant folding, arithmetic optimization
2.  **Batch Norm Folding**: `fold_batch_norms.fold_batch_norms()` [tfjs-converter/python/tensorflowjs/converters/fold_batch_norms.py:20-21]()
3.  **Bias Addition Normalization**: `normalize_bias_add.normalize_bias_add_op()`
4.  **Conv2D/MatMul Fusion**: Remap optimizer with CPU device placement
5.  **PReLU Fusion**: `fuse_prelu.fuse_ops_for_prelu()` and `fuse_prelu_with_fused_conv2d_or_matmul()`
6.  **DepthwiseConv2D Fusion**: `fuse_depthwise_conv2d.fuse_depthwise_conv2d()`

Sources: [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:132-211](), [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py:29-131]()

## Model Artifact Structure

Both output formats follow a consistent file structure with a JSON manifest and binary weight files.

### Artifact File Organization

**Standard Output Structure**
```mermaid
flowchart TD
    subgraph OutputDir["Output Directory"]
        subgraph Core["Core Files"]
            MANIFEST["model.json<br/>- Model topology<br/>- Weights manifest<br/>- Signature info<br/>- Metadata"]
        end
        
        subgraph Weights["Weight Files"]
            SHARD1["group1-shard1of3.bin"]
            SHARD2["group1-shard2of3.bin"] 
            SHARD3["group1-shard3of3.bin"]
        end
        
        subgraph Optional["Optional Files"]
            ASSETS["assets.zip<br/>(for TFDF models)"]
            INIT["modelInitializer<br/>(for stateful models)"]
        end
    end
    
    MANIFEST --> Weights
    MANIFEST --> Optional
```

### JSON Manifest Structure

The `model.json` file contains comprehensive model metadata, defined by the `ModelArtifacts` interface [tfjs-core/src/io/types.ts:230-244]():

```typescript
interface ModelArtifacts {
  format: 'graph-model' | 'layers-model';
  generatedBy: string;           // TensorFlow version
  convertedBy: string;           // TensorFlow.js Converter version
  modelTopology?: {}|ArrayBuffer; // Model topology (GraphDef or Keras config)
  signature?: SignatureDef;      // Input/output specifications
  weightsManifest: WeightsManifestConfig[]; // Manifest for weight files
  modelInitializer?: GraphDef;   // For stateful models
  userDefinedMetadata?: any;     // Custom metadata
  trainingConfig?: TrainingConfig; // Training configuration for LayersModel
  getWeightStream?: () => ReadableStream; // For streaming weight loading
}
```
The `modelTopology` can be either a JSON object (for Keras models) or an `ArrayBuffer` (for GraphDef protocol buffers) [tfjs-core/src/io/types.ts:238-239](). The `weightsManifest` is an array of `WeightsManifestGroupConfig` [tfjs-core/src/io/types.ts:41-42]().

### Weight Sharding Strategy

Weights are automatically sharded based on the `weight_shard_size_bytes` parameter (default: 4MB):

-   **Purpose**: Enable browser caching and parallel loading
-   **Default size**: `1024 * 1024 * 4` bytes (4MB)
-   **Naming pattern**: `group{N}-shard{M}of{T}.bin`
-   **Organization**: Can be split by layer (`split_weights_by_layer=True`) or by size

Sources: [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:267-349](), [tfjs-converter/python/tensorflowjs/converters/common.py:18-38]()

## Quantization and Optimization Options

The conversion pipeline supports multiple quantization strategies to reduce model size and improve loading performance.

### Supported Quantization Types

| Type | Flag | Description | Size Reduction |
|------|------|-------------|----------------|
| Float16 | `quantize_float16` | 16-bit floating point | ~50% |
| UInt16 | `quantize_uint16` | 16-bit affine quantization | ~50% |  
| UInt8 | `quantize_uint8` | 8-bit affine quantization | ~75% |

### Quantization Configuration

Quantization can be applied selectively using wildcard patterns:

```python
# Apply float16 quantization to all conv layer weights
quantization_dtype_map = {'float16': 'conv/*/weights'}

# Apply uint8 quantization to specific layers
quantization_dtype_map = {'uint8': ['dense_1/kernel', 'dense_2/kernel']}
```

The quantization is applied during the `write_weights.write_weights()` call in the `write_artifacts` function.

Sources: [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:289-344](), [tfjs-converter/README.md:454-481]()

## JavaScript Model Loading

Models are loaded in JavaScript using format-specific loading functions that handle the artifact parsing and weight reconstruction.

### Loading API Functions

**Graph Model Loading**
The `tf.loadGraphModel()` function loads a `GraphModel` instance [tfjs-converter/src/executor/graph_model.ts:44-45](). This model type is designed for efficient inference.

```javascript
// Load graph model for inference
const model = await tf.loadGraphModel('path/to/model.json');
const prediction = model.predict(inputTensor);
```

**Layers Model Loading**  
The `tf.loadLayersModel()` function loads a `LayersModel` instance, which is compatible with Keras and supports training.

```javascript
// Load layers model for training/inference
const model = await tf.loadLayersModel('path/to/model.json');
model.compile({optimizer: 'adam', loss: 'categoricalCrossentropy'});
await model.fit(x, y);
```

### Loading Process Flow

The loading process involves fetching the `model.json` manifest, parsing its content, and then loading the associated weight files. The `io.IOHandler` interface [tfjs-core/src/io/types.ts:300-301]() defines the contract for loading model artifacts. The `HTTPRequest` class [tfjs-core/src/io/http.ts:35-35]() is a common implementation for web-based loading.

**Model Loading Architecture**
```mermaid
sequenceDiagram
    participant JS as "JavaScript App"
    participant LF as "Loading Function<br/>(tf.loadGraphModel/tf.loadLayersModel)"
    participant IO_HANDLER as "io.IOHandler<br/>(e.g., HTTPRequest)"
    participant HTTP_FETCH as "Browser Fetch API"
    participant MODEL_ARTIFACTS as "ModelArtifacts"
    participant WEIGHT_DECODER as "io.decodeWeights / decodeWeightsStream"
    participant GRAPH_EXECUTOR as "GraphExecutor"
    
    JS->>LF: tf.loadGraphModel(modelUrl, loadOptions)
    LF->>IO_HANDLER: findIOHandler()
    IO_HANDLER->>HTTP_FETCH: fetch(modelUrl)
    HTTP_FETCH-->>IO_HANDLER: model.json (ModelJSON)
    IO_HANDLER->>MODEL_ARTIFACTS: parse ModelJSON to ModelArtifacts
    
    alt Streaming Weights
        IO_HANDLER->>WEIGHT_DECODER: decodeWeightsStream(getWeightStream(), weightSpecs)
        WEIGHT_DECODER->>HTTP_FETCH: stream weight shards
        HTTP_FETCH-->>WEIGHT_DECODER: Binary weight data (streamed)
    else Non-Streaming Weights
        IO_HANDLER->>HTTP_FETCH: fetch weight shards
        HTTP_FETCH-->>IO_HANDLER: Binary weight data (ArrayBuffer)
        IO_HANDLER->>WEIGHT_DECODER: decodeWeights(weightData, weightSpecs)
    end
    
    WEIGHT_DECODER-->>LF: NamedTensorMap (weightMap)
    LF->>GRAPH_EXECUTOR: new GraphExecutor(graph, weightMap)
    GRAPH_EXECUTOR-->>LF: GraphExecutor instance
    LF-->>JS: GraphModel instance
```
The `GraphExecutor` [tfjs-converter/src/executor/graph_executor.ts:36-36]() is responsible for compiling the inference graph and executing operations. It takes a `Graph` object (representing the model topology) and a `weightMap` (containing the model's weights) during its construction [tfjs-converter/src/executor/graph_executor.ts:134-147]().

### Model Execution

Once a `GraphModel` is loaded, inference is performed using the `predict()` or `execute()` methods. The `GraphExecutor` manages the execution flow, including handling control flow operations and dynamic shapes.

**Graph Execution Flow**
```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant GRAPH_MODEL as "GraphModel"
    participant GRAPH_EXECUTOR as "GraphExecutor"
    participant EXEC_CONTEXT as "ExecutionContext"
    participant OP_EXECUTOR as "OperationExecutor"
    participant TF_CORE as "tfjs-core Ops"

    USER->>GRAPH_MODEL: predict(inputTensors)
    GRAPH_MODEL->>GRAPH_EXECUTOR: execute(inputTensors, outputNodeNames)
    GRAPH_EXECUTOR->>GRAPH_EXECUTOR: compile(inputs, outputs)
    GRAPH_EXECUTOR->>GRAPH_EXECUTOR: getExecutionSubgraph(inputs, outputs, weightMap)
    GRAPH_EXECUTOR->>GRAPH_EXECUTOR: getNodesInTopologicalOrder(graph, executionInfo)
    GRAPH_EXECUTOR->>EXEC_CONTEXT: new ExecutionContext()
    loop For each node in topological order
        GRAPH_EXECUTOR->>OP_EXECUTOR: executeOp(node, tensorMap, context, resourceManager)
        OP_EXECUTOR->>TF_CORE: call tfjs-core operation
        TF_CORE-->>OP_EXECUTOR: Output Tensor(s)
        OP_EXECUTOR-->>GRAPH_EXECUTOR: Store output in tensorMap
        GRAPH_EXECUTOR->>GRAPH_EXECUTOR: Dispose intermediate tensors (if not kept)
    end
    GRAPH_EXECUTOR-->>GRAPH_MODEL: Output Tensor(s)
    GRAPH_MODEL-->>USER: Prediction Result
```
The `GraphExecutor.compile()` method [tfjs-converter/src/executor/graph_executor.ts:167-168]() analyzes the graph to determine the minimal set of nodes required for execution and their topological order. It uses `getExecutionSubgraph()` [tfjs-converter/src/executor/model_analysis.ts:41-44]() to identify relevant nodes and `getNodesInTopologicalOrder()` [tfjs-converter/src/executor/model_analysis.ts:103-104]() to order them. The `executeOp()` function [tfjs-converter/src/operations/operation_executor.ts:18-18]() dispatches to the appropriate TensorFlow.js core operation based on the node's `op` type.

### Manual Weight Loading

For custom model implementations, weights can be loaded directly using `tf.io.loadWeights()`:

```javascript
const modelUrl = "https://example.org/model/model.json";
const response = await fetch(modelUrl);
const modelArtifacts = await response.json();
const weightManifest = modelArtifacts['weightsManifest'];
const weightMap = await tf.io.loadWeights(weightManifest, "https://example.org/model");

// Use weightMap for manual forward pass
const input = tf.tensor(...);
const result = tf.matMul(weightMap['dense_1/kernel'], input)
                .add(weightMap['dense_1/bias']);
```

Sources: [tfjs-converter/README.md:340-428](), [tfjs-converter/README.md:406-428](), [tfjs-core/src/io/io.ts:100-100](), [tfjs-core/src/io/io_utils.ts:119-121]()

This comprehensive system enables seamless model conversion and deployment from Python training environments to JavaScript execution contexts while maintaining optimization and compatibility across different use cases.

---

# Page: Python Conversion Tools

# Python Conversion Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [e2e/integration_tests/metadata.py](e2e/integration_tests/metadata.py)
- [remote-execution/BUILD.bazel](remote-execution/BUILD.bazel)
- [tfjs-converter/README.md](tfjs-converter/README.md)
- [tfjs-converter/python/BUILD.bazel](tfjs-converter/python/BUILD.bazel)
- [tfjs-converter/python/requirements-dev_lock.txt](tfjs-converter/python/requirements-dev_lock.txt)
- [tfjs-converter/python/requirements.txt](tfjs-converter/python/requirements.txt)
- [tfjs-converter/python/requirements_lock.txt](tfjs-converter/python/requirements_lock.txt)
- [tfjs-converter/python/tensorflowjs/BUILD.bazel](tfjs-converter/python/tensorflowjs/BUILD.bazel)
- [tfjs-converter/python/tensorflowjs/converters/BUILD.bazel](tfjs-converter/python/tensorflowjs/converters/BUILD.bazel)
- [tfjs-converter/python/tensorflowjs/converters/__init__.py](tfjs-converter/python/tensorflowjs/converters/__init__.py)
- [tfjs-converter/python/tensorflowjs/converters/common.py](tfjs-converter/python/tensorflowjs/converters/common.py)
- [tfjs-converter/python/tensorflowjs/converters/converter.py](tfjs-converter/python/tensorflowjs/converters/converter.py)
- [tfjs-converter/python/tensorflowjs/converters/converter_test.py](tfjs-converter/python/tensorflowjs/converters/converter_test.py)
- [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py](tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py)
- [tfjs-converter/python/tensorflowjs/converters/fuse_prelu_test.py](tfjs-converter/python/tensorflowjs/converters/fuse_prelu_test.py)
- [tfjs-converter/python/tensorflowjs/converters/generate_test_model.py](tfjs-converter/python/tensorflowjs/converters/generate_test_model.py)
- [tfjs-converter/python/tensorflowjs/converters/graph_rewrite_util.py](tfjs-converter/python/tensorflowjs/converters/graph_rewrite_util.py)
- [tfjs-converter/python/tensorflowjs/converters/jax_conversion.py](tfjs-converter/python/tensorflowjs/converters/jax_conversion.py)
- [tfjs-converter/python/tensorflowjs/converters/jax_conversion_test.py](tfjs-converter/python/tensorflowjs/converters/jax_conversion_test.py)
- [tfjs-converter/python/tensorflowjs/converters/keras_h5_conversion_test.py](tfjs-converter/python/tensorflowjs/converters/keras_h5_conversion_test.py)
- [tfjs-converter/python/tensorflowjs/converters/keras_tfjs_loader.py](tfjs-converter/python/tensorflowjs/converters/keras_tfjs_loader.py)
- [tfjs-converter/python/tensorflowjs/converters/keras_tfjs_loader_test.py](tfjs-converter/python/tensorflowjs/converters/keras_tfjs_loader_test.py)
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
- [tfjs-node/python/int64_model.py](tfjs-node/python/int64_model.py)
- [tfjs-node/python/unint8_model.py](tfjs-node/python/unint8_model.py)

</details>



The TensorFlow.js converter provides a Python-based pipeline to transform pre-trained models from various ecosystems—including **TensorFlow SavedModel**, **Keras (HDF5 and .keras)**, **TensorFlow Hub**, and **Jax/Flax**—into a web-friendly format consisting of a `model.json` topology file and sharded binary weight files [tfjs-converter/README.md:3-20]().

## System Architecture and Data Flow

The conversion process is divided into a Python-side optimization/serialization pipeline and a JavaScript-side execution engine (`GraphModel` or `LayersModel`). The Python pipeline utilizes TensorFlow's Grappler for graph optimization and custom rewrite passes to ensure compatibility with the TensorFlow.js runtime [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:123-130]().

### Model Conversion Pipeline
The following diagram maps the logical flow of conversion to the internal Python entities responsible for processing.

**Diagram: Conversion Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Input Formats"
        A["SavedModel / Keras / Jax"] 
    end

    subgraph "tfjs-converter Python Entity Space"
        B["converter.py:dispatch_..."] 
        C["tf_saved_model_conversion_v2.py:optimize_graph"]
        D["tf_optimizer.OptimizeGraph (Grappler)"]
        E["Custom Rewriters (fuse_prelu, fold_batch_norms)"]
        F["write_weights.py / conversion.write_artifacts"]
    end

    subgraph "Output Artifacts"
        G["model.json (Topology)"]
        H["group1-shard1ofN.bin (Weights)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
```
**Sources:** [tfjs-converter/python/tensorflowjs/converters/converter.py:42-103](), [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:132-200](), [tfjs-converter/python/tensorflowjs/converters/common.py:19-25]().

## Graph Optimization and Rewriting

A critical phase of the conversion for `tfjs_graph_model` is the optimization pass. The converter uses `tf_optimizer.OptimizeGraph` (Grappler) to perform pruning and constant folding [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:129-130](). Following standard optimizations, custom passes adapt the graph for the JS executor.

### Key Optimization Passes
1.  **Validation**: Checks if all operations in the `GraphDef` are supported by the TensorFlow.js op registry [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:95-121]().
2.  **Batch Norm Folding**: Folds `BatchNorm` constants into preceding `Conv2D` or `MatMul` weights [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:172]().
3.  **PReLU Fusion**: Identifies Keras-generated PReLU patterns (e.g., `Relu(x) + (-alpha * Relu(-x))`) and collapses them into a single custom `Prelu` op [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py:29-55]().
4.  **Device Assignment**: Forces `Conv2D` and `MatMul` nodes to CPU during optimization to enable Grappler's `remap` optimizer to fuse them into `FusedConv2D` and `FusedMatMul` [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:178-185]().

**Diagram: Op Fusion Logic (PReLU Example)**
```mermaid
graph LR
    subgraph "Standard TF Graph (Input)"
        I["Input"] --> R1["Relu"]
        I --> N["Neg"]
        N --> R2["Relu"]
        R2 --> M["Mul (with -alpha)"]
        R1 --> Add["Add"]
        M --> Add
    end

    subgraph "fuse_prelu.py Entity Space"
        P["fuse_ops_for_prelu()"]
        U["_create_alpha_node()"]
    end

    subgraph "TFJS Optimized Graph (Output)"
        OutI["Input"] --> PR["Prelu (Custom Op)"]
        Alpha["Alpha Const"] --> PR
    end

    Add -.-> P
    P --> PR
    U --> Alpha
```
**Sources:** [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py:29-131](), [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:186-189]().

## Keras Model Conversion

The converter supports both Keras HDF5 (`.h5`) and the newer `.keras` (V3) formats. The entry point for these is `converter.py`.

| Function | Input Type | Description |
| :--- | :--- | :--- |
| `dispatch_keras_h5_to_tfjs_layers_model_conversion` | HDF5 (`.h5`) | Auto-detects between weights-only and full model HDF5 files [tfjs-converter/python/tensorflowjs/converters/converter.py:42-55](). |
| `dispatch_keras_keras_to_tfjs_layers_model_conversion` | Keras V3 (`.keras`) | Extracts zip contents and processes `config.json` and `model.weights.h5` [tfjs-converter/python/tensorflowjs/converters/converter.py:105-147](). |
| `h5_merged_saved_model_to_tfjs_format` | H5 File Object | Extracts topology and weight groups for Layers API [tfjs-converter/python/tensorflowjs/converters/converter.py:90-91](). |

**Sources:** [tfjs-converter/python/tensorflowjs/converters/converter.py:42-174]().

## Weight Management and Quantization

Weights are written using `write_weights.py` (referenced in `tf_saved_model_conversion_v2.py` [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:54]()). 

### Sharding and Serialization
*   **Sharding**: Weights are split into binary shards (default 4MB) to facilitate browser caching and parallel loading [tfjs-converter/python/tensorflowjs/converters/converter.py:45]().
*   **Quantization**: Supports post-training quantization to `uint8`, `uint16`, or `float16` to reduce model size [tfjs-converter/python/tensorflowjs/converters/common.py:59-61](). This is managed via the `quantization_dtype_map` [tfjs-converter/python/tensorflowjs/converters/converter.py:61-63]().

## User Interfaces

The converter is exposed through three primary interfaces [tfjs-converter/README.md:57-61]():
1.  **CLI**: `tensorflowjs_converter` command for automated pipelines [tfjs-converter/README.md:87-91]().
2.  **Wizard**: `tensorflowjs_wizard`, an interactive CLI tool that guides users through flags like `--strip_debug_ops` and `--metadata` [tfjs-converter/README.md:63-73]().
3.  **Python API**: Direct calls to functions like `tfjs.converters.save_keras_model` [tfjs-converter/python/test_pip_package.py:208]().

### Common Conversion Flags
| Flag | Default | Description |
| :--- | :--- | :--- |
| `--input_format` | N/A | `tf_saved_model`, `keras`, `tf_hub`, `tf_frozen_model`, `jax` [tfjs-converter/python/tensorflowjs/converters/common.py:41-48](). |
| `--strip_debug_ops` | `True` | Removes `Print`, `Assert`, `CheckNumerics` [tfjs-converter/python/tensorflowjs/converters/common.py:65](). |
| `--weight_shard_size_bytes` | 4194304 | Maximum size per binary weight shard [tfjs-converter/python/tensorflowjs/converters/converter.py:45](). |
| `--skip_op_check` | `False` | Bypasses validation against the supported op list [tfjs-converter/python/tensorflowjs/converters/common.py:64](). |

**Sources:** [tfjs-converter/README.md:147-163](), [tfjs-converter/python/tensorflowjs/converters/common.py:51-71]().

---

# Page: Platform Extensions

# Platform Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-automl/README.md](tfjs-automl/README.md)
- [tfjs-automl/demo/img_classification/index.js](tfjs-automl/demo/img_classification/index.js)
- [tfjs-automl/demo/img_classification/package.json](tfjs-automl/demo/img_classification/package.json)
- [tfjs-automl/demo/img_classification/yarn.lock](tfjs-automl/demo/img_classification/yarn.lock)
- [tfjs-automl/demo/object_detection/index.js](tfjs-automl/demo/object_detection/index.js)
- [tfjs-automl/demo/object_detection/package.json](tfjs-automl/demo/object_detection/package.json)
- [tfjs-automl/demo/object_detection/yarn.lock](tfjs-automl/demo/object_detection/yarn.lock)
- [tfjs-automl/karma.conf.js](tfjs-automl/karma.conf.js)
- [tfjs-automl/package.json](tfjs-automl/package.json)
- [tfjs-automl/rollup.config.mjs](tfjs-automl/rollup.config.mjs)
- [tfjs-automl/src/img_classification_test.ts](tfjs-automl/src/img_classification_test.ts)
- [tfjs-automl/src/object_detection.ts](tfjs-automl/src/object_detection.ts)
- [tfjs-automl/src/object_detection_test.ts](tfjs-automl/src/object_detection_test.ts)
- [tfjs-automl/src/test_browser.ts](tfjs-automl/src/test_browser.ts)
- [tfjs-automl/src/test_node.ts](tfjs-automl/src/test_node.ts)
- [tfjs-automl/src/util.ts](tfjs-automl/src/util.ts)
- [tfjs-automl/src/util_test.ts](tfjs-automl/src/util_test.ts)
- [tfjs-automl/src/version.ts](tfjs-automl/src/version.ts)
- [tfjs-automl/yarn.lock](tfjs-automl/yarn.lock)
- [tfjs-inference/README.md](tfjs-inference/README.md)
- [tfjs-inference/package.json](tfjs-inference/package.json)
- [tfjs-inference/python/__init__.py](tfjs-inference/python/__init__.py)
- [tfjs-inference/python/inference.py](tfjs-inference/python/inference.py)
- [tfjs-inference/python/inference_test.py](tfjs-inference/python/inference_test.py)
- [tfjs-inference/python/requirements.txt](tfjs-inference/python/requirements.txt)
- [tfjs-inference/scripts/run_python.sh](tfjs-inference/scripts/run_python.sh)
- [tfjs-inference/src/file_handler.ts](tfjs-inference/src/file_handler.ts)
- [tfjs-inference/src/file_handler_test.ts](tfjs-inference/src/file_handler_test.ts)
- [tfjs-inference/src/index.ts](tfjs-inference/src/index.ts)
- [tfjs-inference/src/test_node.ts](tfjs-inference/src/test_node.ts)
- [tfjs-inference/test_data/model_structured_outputs.json](tfjs-inference/test_data/model_structured_outputs.json)
- [tfjs-inference/test_data/tf_input_name.json](tfjs-inference/test_data/tf_input_name.json)
- [tfjs-inference/test_data/tf_output_name.json](tfjs-inference/test_data/tf_output_name.json)
- [tfjs-inference/yarn.lock](tfjs-inference/yarn.lock)
- [tfjs-react-native/DEVELOPMENT.md](tfjs-react-native/DEVELOPMENT.md)
- [tfjs-react-native/README.md](tfjs-react-native/README.md)
- [tfjs-react-native/integration_rn59/components/diagnostic.tsx](tfjs-react-native/integration_rn59/components/diagnostic.tsx)
- [tfjs-react-native/integration_rn59/components/ml.ts](tfjs-react-native/integration_rn59/components/ml.ts)
- [tfjs-react-native/integration_rn59/components/tfjs_unit_test_runner.tsx](tfjs-react-native/integration_rn59/components/tfjs_unit_test_runner.tsx)
- [tfjs-react-native/integration_rn59/package.json](tfjs-react-native/integration_rn59/package.json)
- [tfjs-react-native/integration_rn59/yarn.lock](tfjs-react-native/integration_rn59/yarn.lock)
- [tfjs-react-native/package.json](tfjs-react-native/package.json)
- [tfjs-react-native/src/bundle_resource_io.ts](tfjs-react-native/src/bundle_resource_io.ts)
- [tfjs-react-native/src/bundle_resource_io_test.ts](tfjs-react-native/src/bundle_resource_io_test.ts)
- [tfjs-react-native/src/camera/camera.ts](tfjs-react-native/src/camera/camera.ts)
- [tfjs-react-native/src/camera/camera_stream.tsx](tfjs-react-native/src/camera/camera_stream.tsx)
- [tfjs-react-native/src/camera/camera_test.ts](tfjs-react-native/src/camera/camera_test.ts)
- [tfjs-react-native/src/camera/camera_webgl_util.ts](tfjs-react-native/src/camera/camera_webgl_util.ts)
- [tfjs-react-native/src/camera/draw_texture_program_info.ts](tfjs-react-native/src/camera/draw_texture_program_info.ts)
- [tfjs-react-native/src/camera/types.ts](tfjs-react-native/src/camera/types.ts)
- [tfjs-react-native/src/decode_image.ts](tfjs-react-native/src/decode_image.ts)
- [tfjs-react-native/src/platform_react_native.ts](tfjs-react-native/src/platform_react_native.ts)
- [tfjs-react-native/yarn.lock](tfjs-react-native/yarn.lock)
- [tfjs-tflite/README.md](tfjs-tflite/README.md)
- [tfjs-tflite/demo/README.md](tfjs-tflite/demo/README.md)
- [tfjs-tflite/demo/src/script.ts](tfjs-tflite/demo/src/script.ts)
- [tfjs-tflite/package.json](tfjs-tflite/package.json)
- [tfjs-tflite/src/index.ts](tfjs-tflite/src/index.ts)
- [tfjs-tflite/src/tflite_model.ts](tfjs-tflite/src/tflite_model.ts)
- [tfjs-tflite/src/tflite_model_test.ts](tfjs-tflite/src/tflite_model_test.ts)
- [tfjs-tflite/src/tflite_web_api_client.js](tfjs-tflite/src/tflite_web_api_client.js)
- [tfjs-tflite/src/tflite_web_api_client_test.ts](tfjs-tflite/src/tflite_web_api_client_test.ts)
- [tfjs-tflite/src/types/tflite_web_api.ts](tfjs-tflite/src/types/tflite_web_api.ts)
- [tfjs-tflite/src/types/tflite_web_model_runner.ts](tfjs-tflite/src/types/tflite_web_model_runner.ts)
- [tfjs-tflite/yarn.lock](tfjs-tflite/yarn.lock)

</details>



## Purpose and Scope

This document provides an overview of TensorFlow.js extensions for specific platforms and use cases. Platform extensions expand the core functionality of TensorFlow.js to support various environments, including mobile applications, specialized WASM-based model execution, and CLI-based inference validation.

For information about the core TensorFlow.js system, see [Core Architecture](#2). For information about high-level APIs like Layers and Data, see [High-Level APIs](#3).

## Overview of Platform Extensions

TensorFlow.js platform extensions enable deployment and specialized functionality across different environments beyond standard web browsers. These include mobile adapters, specialized model runtimes, and inference tools.

```mermaid
flowchart TB
    subgraph "Core TensorFlow.js"
        core["tfjs-core"]
        webgl["tfjs-backend-webgl"]
        cpu["tfjs-backend-cpu"]
    end
    
    subgraph "Platform Extensions"
        rn["tfjs-react-native"]
        tflite["tfjs-tflite"]
        automl["tfjs-automl"]
        inference["tfjs-inference"]
    end
    
    subgraph "Specialized Functionality"
        rn_webgl["rn-webgl adapter"]
        tflite_wasm["TFLite WASM Runtime"]
        automl_api["AutoML Edge API"]
        cli_tool["tfjs-inference CLI"]
    end
    
    core --> rn
    core --> tflite
    core --> automl
    core --> inference
    
    rn --> rn_webgl
    tflite --> tflite_wasm
    automl --> automl_api
    inference --> cli_tool
```

**Platform Extensions System Architecture**

Sources: [tfjs-react-native/package.json:2-4](), [tfjs-tflite/package.json:2-3](), [tfjs-automl/package.json:2-3](), [tfjs-inference/package.json:2-4]()

The primary extensions include:

1.  **React Native Platform**: A complete mobile platform adapter providing GPU acceleration via `expo-gl` and specialized I/O handlers for mobile assets. For details, see [React Native Platform](#5.1).
2.  **TFLite and TFDF Integration**: WASM-based packages for running TensorFlow Lite and TensorFlow Decision Forests models directly in the browser with high performance. For details, see [TFLite and TFDF Integration](#5.2).
3.  **AutoML and Inference Tools**: High-level APIs for AutoML Edge models and a Node.js CLI tool for model validation and performance testing. For details, see [AutoML and Inference Tools](#5.3).

## React Native Platform Adapter

The `@tensorflow/tfjs-react-native` package provides a platform implementation that allows TensorFlow.js to run natively on mobile devices. It supports both model inference and training with GPU acceleration via WebGL [tfjs-react-native/README.md:1-10]().

### Key Features
*   **GPU Support**: Uses `expo-gl` to provide WebGL context bridging for the `tfjs-backend-webgl` [tfjs-react-native/README.md:7]().
*   **Camera Integration**: A Higher-Order Component (HOC) `cameraWithTensors` yields tensors from a live camera stream, supporting on-the-fly resizing to speed up data transfer between native and JavaScript threads [tfjs-react-native/src/camera/camera_stream.tsx:63-72]().
*   **Mobile I/O**: Specialized `bundleResourceIO` for loading models compiled into the app bundle and `asyncStorageIO` for persistent storage [tfjs-react-native/README.md:9-10]().

For details, see [React Native Platform](#5.1).

Sources: [tfjs-react-native/src/camera/camera_stream.tsx:173-176](), [tfjs-react-native/src/bundle_resource_io.ts:24-25]()

## TFLite and TFDF Integration

The `@tensorflow/tfjs-tflite` package enables the execution of `.tflite` models within the TensorFlow.js ecosystem using a WebAssembly (WASM) runtime. This allows developers to leverage highly optimized mobile models in web environments.

```mermaid
graph LR
    subgraph "Runtime Environment"
        TFLite_JS["TFLite Web Model Runner (JS)"]
        WASM_Binary["tflite_web_api.wasm"]
    end

    Model_File[".tflite model"] --> TFLite_JS
    TFLite_JS <--> WASM_Binary
    TFLite_JS --> Output_Tensors["tf.Tensor"]
```

**TFLite WASM Integration Flow**

Sources: [tfjs-tflite/src/tflite_model.ts:34-45](), [tfjs-tflite/src/types/tflite_web_model_runner.ts:18-45]()

### Key Components
*   **TFLiteModel**: A wrapper class that handles model loading and inference via the WASM runner [tfjs-tflite/src/tflite_model.ts:34-45]().
*   **WASM Runtimes**: Utilizes specialized WASM binaries for both standard TFLite and TensorFlow Decision Forests (TFDF).

For details, see [TFLite and TFDF Integration](#5.2).

## AutoML and Inference Tools

### AutoML Edge Integration
The `@tensorflow/tfjs-automl` package provides high-level APIs to load and run models trained via Google Cloud AutoML Edge. It simplifies common tasks such as image classification and object detection by handling pre-processing and post-processing automatically [tfjs-automl/README.md:1-10]().

### Inference CLI Tool
The `@tensorflow/tfjs-inference` package is a Node.js utility for validating `GraphModel` outputs. It allows developers to run inference from the command line, comparing results across different backends like `cpu` and `wasm` [tfjs-inference/src/index.ts:19-26]().

```mermaid
flowchart TD
    CLI["tfjs-inference CLI"]
    CLI --> Load["loadGraphModel()"]
    CLI --> Backend["setBackend('cpu' | 'wasm')"]
    Load --> Predict["model.predictAsync()"]
    Predict --> Save["Save outputs to data.json"]
```

**Inference CLI Operation**

Sources: [tfjs-inference/src/index.ts:60-120](), [tfjs-inference/src/index.ts:133-164]()

For details, see [AutoML and Inference Tools](#5.3).

## Integration Patterns

Platform extensions integrate with the core TensorFlow.js system through well-defined interfaces and registration mechanisms:

| Mechanism | Code Entity | Role |
| :--- | :--- | :--- |
| **Platform Registry** | `tf.setPlatform()` | Registers `PlatformReactNative` for mobile environments. |
| **Backend Registration** | `tf.registerBackend()` | Enables the `rn-webgl` backend in React Native. |
| **IO Handlers** | `IOHandler` | Interface used by `bundleResourceIO` to load local assets. |
| **WASM Loading** | `setWasmPaths()` | Configures the location of `.wasm` binaries for `tfjs-tflite`. |

Sources: [tfjs-react-native/src/platform_react_native.ts:278-287](), [tfjs-react-native/src/bundle_resource_io.ts:175-185](), [tfjs-inference/src/index.ts:123-131]()

## Conclusion

TensorFlow.js Platform Extensions expand the capabilities of the core library to support specialized environments and use cases. These extensions maintain compatibility with the core API while providing optimized implementations for specific platforms.

For more detailed information, see the child pages:
- [React Native Platform](#5.1)
- [TFLite and TFDF Integration](#5.2)
- [AutoML and Inference Tools](#5.3)

---

# Page: React Native Platform

# React Native Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-react-native/DEVELOPMENT.md](tfjs-react-native/DEVELOPMENT.md)
- [tfjs-react-native/README.md](tfjs-react-native/README.md)
- [tfjs-react-native/integration_rn59/components/diagnostic.tsx](tfjs-react-native/integration_rn59/components/diagnostic.tsx)
- [tfjs-react-native/integration_rn59/components/ml.ts](tfjs-react-native/integration_rn59/components/ml.ts)
- [tfjs-react-native/integration_rn59/components/tfjs_unit_test_runner.tsx](tfjs-react-native/integration_rn59/components/tfjs_unit_test_runner.tsx)
- [tfjs-react-native/integration_rn59/package.json](tfjs-react-native/integration_rn59/package.json)
- [tfjs-react-native/integration_rn59/yarn.lock](tfjs-react-native/integration_rn59/yarn.lock)
- [tfjs-react-native/package.json](tfjs-react-native/package.json)
- [tfjs-react-native/src/bundle_resource_io.ts](tfjs-react-native/src/bundle_resource_io.ts)
- [tfjs-react-native/src/bundle_resource_io_test.ts](tfjs-react-native/src/bundle_resource_io_test.ts)
- [tfjs-react-native/src/camera/camera.ts](tfjs-react-native/src/camera/camera.ts)
- [tfjs-react-native/src/camera/camera_stream.tsx](tfjs-react-native/src/camera/camera_stream.tsx)
- [tfjs-react-native/src/camera/camera_test.ts](tfjs-react-native/src/camera/camera_test.ts)
- [tfjs-react-native/src/camera/camera_webgl_util.ts](tfjs-react-native/src/camera/camera_webgl_util.ts)
- [tfjs-react-native/src/camera/draw_texture_program_info.ts](tfjs-react-native/src/camera/draw_texture_program_info.ts)
- [tfjs-react-native/src/camera/types.ts](tfjs-react-native/src/camera/types.ts)
- [tfjs-react-native/src/decode_image.ts](tfjs-react-native/src/decode_image.ts)
- [tfjs-react-native/src/platform_react_native.ts](tfjs-react-native/src/platform_react_native.ts)
- [tfjs-react-native/yarn.lock](tfjs-react-native/yarn.lock)

</details>



The `@tensorflow/tfjs-react-native` package provides a TensorFlow.js platform adapter for React Native, enabling GPU-accelerated machine learning (inference and training) on mobile devices [tfjs-react-native/package.json:2-4](). It bridges the gap between the standard TensorFlow.js core and the React Native environment by providing custom I/O handlers, specialized camera integration, and a WebGL backend implementation optimized for mobile hardware through `expo-gl` [tfjs-react-native/README.md:3-10]().

## Architecture and Platform Integration

The platform integration is centered around the `PlatformReactNative` class, which implements the TensorFlow.js `Platform` interface [tfjs-react-native/src/platform_react_native.ts:129-186](). This implementation handles mobile-specific requirements for binary data handling, timing, and network requests.

### Data Flow and Initialization

Before any TensorFlow.js operations can occur in a React Native application, the platform must be initialized using `tf.ready()` [tfjs-react-native/README.md:68-74](). During initialization, the package registers a specialized WebGL backend named `rn-webgl` [tfjs-react-native/src/platform_react_native.ts:195-198]().

### WebGL Backend Bridging

The `rn-webgl` backend utilizes `expo-gl` to interface with the device's GPU. Because React Native's environment differs from a standard browser, several adjustments are made:
*   **Extension Mocking**: The adapter mocks support for `EXT_color_buffer_float` and `EXT_color_buffer_half_float` on the `expo-gl` context to pass internal TensorFlow.js capability checks [tfjs-react-native/src/platform_react_native.ts:204-210]().
*   **Buffer Support**: `WEBGL_BUFFER_SUPPORTED` is explicitly set to `false` because `expo-gl`'s `getBufferSubData` is not implemented [tfjs-react-native/src/platform_react_native.ts:200-201]().
*   **Context Management**: The `setWebGLContext` function is used to bind the `expo-gl` rendering context to the TensorFlow.js WebGL backend [tfjs-react-native/src/platform_react_native.ts:216-217]().

### Custom Fetch Implementation

React Native's default `fetch` does not support `arrayBuffer()` correctly for all binary types [tfjs-react-native/src/platform_react_native.ts:49-56](). The adapter provides a custom `fetch` function using `XMLHttpRequest` to ensure binary data (like model weights) can be loaded as `ArrayBuffer` [tfjs-react-native/src/platform_react_native.ts:73-127]().

**Sources:** [tfjs-react-native/src/platform_react_native.ts:18-217](), [tfjs-react-native/README.md:3-74]()

## Camera Integration

The `cameraWithTensors` Higher-Order Component (HOC) is a critical utility that transforms an `expo-camera` into a high-performance stream of tensors [tfjs-react-native/src/camera/camera_stream.tsx:62-171]().

### Tensor Streaming Mechanism

The HOC provides an `onReady` callback that yields an `IterableIterator<tf.Tensor3D>` [tfjs-react-native/src/camera/camera_stream.tsx:107-115](). This allows developers to request the latest camera frame as a tensor on-demand, typically within a `requestAnimationFrame` loop [tfjs-react-native/src/camera/camera_stream.tsx:135-150]().

### Implementation Details: Entity Mapping

| System Name | Code Entity | File Reference |
| :--- | :--- | :--- |
| HOC Wrapper | `cameraWithTensors` | [tfjs-react-native/src/camera/camera_stream.tsx:173]() |
| Frame Processor | `fromTexture` | [tfjs-react-native/src/camera/camera.ts]() |
| Preview Renderer | `renderToGLView` | [tfjs-react-native/src/camera/camera.ts]() |
| Resize Program | `resize_bilinear_program_info.ts` | [tfjs-react-native/src/camera/camera_stream.tsx:86]() |

### Camera Data Flow

```mermaid
graph TD
    subgraph "Native Layer"
        NativeCam["Native Camera Hardware"]
        GLTexture["WebGL Texture (expo-gl)"]
    end

    subgraph "tfjs-react-native (HOC)"
        TensorCam["cameraWithTensors HOC"]
        FromTexture["fromTexture()"]
        Resize["GL.LINEAR / Custom Shaders"]
    end

    subgraph "Application Logic"
        Iter["IterableIterator<Tensor3D>"]
        Predict["model.predict(tensor)"]
    end

    NativeCam -->|Frame| GLTexture
    GLTexture -->|Input| TensorCam
    TensorCam --> FromTexture
    FromTexture -->|Resize/Format| Resize
    Resize -->|Yield| Iter
    Iter -->|next()| Predict
```

**Sources:** [tfjs-react-native/src/camera/camera_stream.tsx:37-176](), [tfjs-react-native/src/camera/camera.ts:28]()

## Model I/O Handlers

React Native requires specialized I/O handlers because standard browser storage (LocalStorage) and file system access (File API) are unavailable or behave differently.

### BundleResourceIO

The `bundleResourceIO` handler allows loading models that are packaged into the application bundle at compile time [tfjs-react-native/src/bundle_resource_io.ts:169-185](). 

*   **Loading Logic**: It distinguishes between "Debug/Dev" mode (serving assets over HTTP) and "Release" mode (loading from the local file system) [tfjs-react-native/src/bundle_resource_io.ts:54-62]().
*   **Platform Specifics**: On Android, it uses `RNFS.readFileRes` to access the `res/raw` folder [tfjs-react-native/src/bundle_resource_io.ts:103-108](). On iOS, it uses `RNFS.readFile` [tfjs-react-native/src/bundle_resource_io.ts:117]().
*   **Usage**: Requires wrapping assets in `require()` calls to generate the necessary resource IDs for Metro [tfjs-react-native/src/bundle_resource_io.ts:144-152]().

### AsyncStorageIO

The `asyncStorageIO` handler (referenced in [tfjs-react-native/integration_rn59/components/ml.ts:158]()) provides a mechanism to save and load models using `@react-native-async-storage/async-storage`. This is the recommended alternative to `browserLocalStorage` for mobile apps [tfjs-react-native/src/bundle_resource_io.ts:39-43]().

### Image Decoding

The platform includes a `decodeJpeg` utility to convert raw JPEG byte arrays (Uint8Array) into 3D Tensors [tfjs-react-native/src/decode_image.ts:34-55](). It uses the `jpeg-js` library to perform the decoding and then strips the alpha channel to return an RGB tensor [tfjs-react-native/src/decode_image.ts:41-54]().

**Sources:** [tfjs-react-native/src/bundle_resource_io.ts:24-185](), [tfjs-react-native/src/decode_image.ts:1-90](), [tfjs-react-native/integration_rn59/components/ml.ts:149-163]()

## Technical Entity Space

The following diagram maps high-level platform requirements to the specific classes and functions implemented in the `tfjs-react-native` package.

```mermaid
classDiagram
    class PlatformReactNative {
        +fetch(path, init, options)
        +encode(text, encoding)
        +decode(bytes, encoding)
        +now()
    }
    
    class BundleResourceHandler {
        +load() ModelArtifacts
        +save() Error
        -loadViaHttp(assets)
        -loadLocalAsset(assets)
    }
    
    class CameraWithTensorStream {
        +onReady(images, updatePreview, gl)
        -handleLayout(event)
    }

    PlatformReactNative ..> fetch : uses custom XHR
    BundleResourceHandler ..> PlatformReactNative : uses fetch for dev
    CameraWithTensorStream ..> fromTexture : converts GL to Tensor
    CameraWithTensorStream ..> renderToGLView : renders preview
```

**Sources:** [tfjs-react-native/src/platform_react_native.ts:129](), [tfjs-react-native/src/bundle_resource_io.ts:24](), [tfjs-react-native/src/camera/camera_stream.tsx:177]()

---

# Page: TFLite and TFDF Integration

# TFLite and TFDF Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [link-package/package.json](link-package/package.json)
- [link-package/yarn.lock](link-package/yarn.lock)
- [tfjs-converter/src/executor/tensor_array.ts](tfjs-converter/src/executor/tensor_array.ts)
- [tfjs-converter/src/operations/executors/hash_table_executor_test.ts](tfjs-converter/src/operations/executors/hash_table_executor_test.ts)
- [tfjs-tfdf/README.md](tfjs-tfdf/README.md)
- [tfjs-tflite/README.md](tfjs-tflite/README.md)
- [tfjs-tflite/demo/README.md](tfjs-tflite/demo/README.md)
- [tfjs-tflite/demo/package.json](tfjs-tflite/demo/package.json)
- [tfjs-tflite/demo/src/script.ts](tfjs-tflite/demo/src/script.ts)
- [tfjs-tflite/demo/yarn.lock](tfjs-tflite/demo/yarn.lock)
- [tfjs-tflite/package.json](tfjs-tflite/package.json)
- [tfjs-tflite/src/index.ts](tfjs-tflite/src/index.ts)
- [tfjs-tflite/src/tflite_model.ts](tfjs-tflite/src/tflite_model.ts)
- [tfjs-tflite/src/tflite_model_test.ts](tfjs-tflite/src/tflite_model_test.ts)
- [tfjs-tflite/src/tflite_web_api_client.js](tfjs-tflite/src/tflite_web_api_client.js)
- [tfjs-tflite/src/tflite_web_api_client_test.ts](tfjs-tflite/src/tflite_web_api_client_test.ts)
- [tfjs-tflite/src/types/tflite_web_api.ts](tfjs-tflite/src/types/tflite_web_api.ts)
- [tfjs-tflite/src/types/tflite_web_model_runner.ts](tfjs-tflite/src/types/tflite_web_model_runner.ts)
- [tfjs-tflite/yarn.lock](tfjs-tflite/yarn.lock)
- [tfjs-vis/demos/mnist/index.html](tfjs-vis/demos/mnist/index.html)
- [tfjs-vis/src/components/surface.tsx](tfjs-vis/src/components/surface.tsx)
- [tfjs-vis/src/components/visor.tsx](tfjs-vis/src/components/visor.tsx)
- [tfjs-vis/src/types.ts](tfjs-vis/src/types.ts)

</details>



The `@tensorflow/tfjs-tflite` and `@tensorflow/tfjs-tfdf` packages provide specialized WebAssembly (WASM) based runtimes for executing TensorFlow Lite and TensorFlow Decision Forests models directly in the browser. These integrations allow developers to leverage models optimized for mobile and edge devices within the TensorFlow.js ecosystem, using standard `tf.Tensor` objects for input and output.

## TensorFlow Lite (TFLite) Integration

The TFLite integration enables the execution of arbitrary `.tflite` models on the web. It wraps the TFLite C++ runtime into WASM modules, providing a bridge between TFJS tensors and the TFLite interpreter [tfjs-tflite/README.md:5-11]().

### Core Architecture and Data Flow

The integration relies on a `TFLiteWebModelRunner` which manages the underlying WASM execution. The `TFLiteModel` class implements the `InferenceModel` interface, making it compatible with standard TFJS patterns [tfjs-tflite/src/tflite_model.ts:53-54]().

**Data Flow: From TFJS to TFLite WASM**

1.  **Input Conversion**: TFJS Tensors are converted to the format expected by the TFLite WASM runtime. The `setModelInputFromTensor` helper handles writing data into the runner's input memory [tfjs-tflite/src/tflite_model.ts:105]().
2.  **Inference**: The `modelRunner.infer()` method is called to execute the TFLite interpreter [tfjs-tflite/src/tflite_model.ts:124]().
3.  **Output Conversion**: Results are read from the WASM memory space. Types like `int8`, `int16`, and `uint32` are cast to `Int32Array` for compatibility with TFJS `tensor()` creation [tfjs-tflite/src/tflite_model.ts:137-142]().

### Technical Entity Mapping

The following diagram maps high-level TFLite concepts to their specific implementations in the `tfjs-tflite` package.

**TFLite Integration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Model["TFLite Model (.tflite)"]
        Runtime["TFLite Runtime"]
        Backend["WASM Acceleration"]
    end

    subgraph "Code Entity Space"
        TFLiteModel["TFLiteModel Class [tfjs-tflite/src/tflite_model.ts]"]
        Runner["TFLiteWebModelRunner [tfjs-tflite/src/types/tflite_web_model_runner.ts]"]
        APIClient["tfliteWebAPIClient [tfjs-tflite/src/tflite_web_api_client.js]"]
        XNN["XNNPACK Delegate"]
    end

    Model --> TFLiteModel
    Runtime --> Runner
    Backend --> XNN
    TFLiteModel --> Runner
    Runner --> APIClient
```
*Sources: [tfjs-tflite/src/tflite_model.ts:53-54](), [tfjs-tflite/src/tflite_web_api_client.js](), [tfjs-tflite/README.md:80-82]()*

### Performance and Acceleration

The package utilizes **XNNPACK** to accelerate inference for both floating-point and quantized models [tfjs-tflite/README.md:80-82](). To achieve optimal performance, the runtime automatically selects between different WASM binaries based on the browser's capabilities:
*   **WASM SIMD**: Single Instruction, Multiple Data for parallelizing arithmetic.
*   **WASM Threads**: Multi-threading support (requires cross-origin isolation) [tfjs-tflite/README.md:84-94]().

The number of threads can be manually configured via `numThreads` during model loading [tfjs-tflite/README.md:101-103]().

## TensorFlow Decision Forests (TFDF) Integration

The TFDF integration provides WASM-based support for Decision Forest models (Random Forests, Gradient Boosted Trees). Similar to the TFLite package, it leverages a specialized C++ runtime compiled to WASM to handle the unique logic of tree-based models which differs significantly from the standard TFJS graph execution.

### Execution Sequence

The execution flow for these specialized WASM packages follows a strict lifecycle of memory management and bridge calls.

**Inference Execution Sequence**
```mermaid
sequenceDiagram
    participant User as User Code
    participant TF as @tensorflow/tfjs-core
    participant Model as TFLiteModel / TFDFModel
    participant WASM as WASM Runtime (C++)

    User->>TF: tf.browser.fromPixels(img)
    TF-->>User: Tensor
    User->>Model: predict(tensor)
    Model->>Model: setModelInputFromTensor()
    Model->>WASM: write data to heap
    Model->>WASM: infer()
    WASM-->>Model: success/failure
    Model->>WASM: read data from heap
    Model->>TF: tensor(data, shape)
    TF-->>Model: Output Tensor
    Model-->>User: Output Tensor
```
*Sources: [tfjs-tflite/src/tflite_model.ts:83-157](), [tfjs-tflite/README.md:68-76]()*

## Profiling and Debugging

The TFLite integration includes built-in profiling capabilities to identify bottlenecks in model execution. This is enabled via the `enableProfiling` flag in `TFLiteWebModelRunnerOptions` [tfjs-tflite/README.md:108-115]().

*   `getProfilingResults()`: Returns an array of `ProfileItem` containing `nodeType`, `nodeName`, and `execTimeInMs` [tfjs-tflite/src/tflite_model.ts:181-183]().
*   `getProfilingSummary()`: Generates a human-readable summary of operator execution times [tfjs-tflite/src/tflite_model.ts:185-187]().

## Comparison of Specialized Integrations

| Feature | TFLite Integration | TFDF Integration |
| :--- | :--- | :--- |
| **Primary File Format** | `.tflite` | SavedModel (Decision Forests) |
| **Acceleration** | XNNPACK (SIMD/Threads) | WASM Optimization |
| **Core Class** | `TFLiteModel` | `TFDFModel` |
| **TFJS Compatibility** | `InferenceModel` interface | Specialized API |
| **Primary Use Case** | Mobile-optimized Neural Nets | Tabular data / Tree models |

*Sources: [tfjs-tflite/src/tflite_model.ts:53-54](), [tfjs-tflite/README.md:5-11](), [tfjs-tfdf/README.md]()*

---

# Page: AutoML and Inference Tools

# AutoML and Inference Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-automl/README.md](tfjs-automl/README.md)
- [tfjs-automl/demo/img_classification/index.js](tfjs-automl/demo/img_classification/index.js)
- [tfjs-automl/demo/img_classification/package.json](tfjs-automl/demo/img_classification/package.json)
- [tfjs-automl/demo/img_classification/yarn.lock](tfjs-automl/demo/img_classification/yarn.lock)
- [tfjs-automl/demo/object_detection/index.js](tfjs-automl/demo/object_detection/index.js)
- [tfjs-automl/demo/object_detection/package.json](tfjs-automl/demo/object_detection/package.json)
- [tfjs-automl/demo/object_detection/yarn.lock](tfjs-automl/demo/object_detection/yarn.lock)
- [tfjs-automl/karma.conf.js](tfjs-automl/karma.conf.js)
- [tfjs-automl/package.json](tfjs-automl/package.json)
- [tfjs-automl/rollup.config.mjs](tfjs-automl/rollup.config.mjs)
- [tfjs-automl/src/img_classification_test.ts](tfjs-automl/src/img_classification_test.ts)
- [tfjs-automl/src/object_detection.ts](tfjs-automl/src/object_detection.ts)
- [tfjs-automl/src/object_detection_test.ts](tfjs-automl/src/object_detection_test.ts)
- [tfjs-automl/src/test_browser.ts](tfjs-automl/src/test_browser.ts)
- [tfjs-automl/src/test_node.ts](tfjs-automl/src/test_node.ts)
- [tfjs-automl/src/util.ts](tfjs-automl/src/util.ts)
- [tfjs-automl/src/util_test.ts](tfjs-automl/src/util_test.ts)
- [tfjs-automl/src/version.ts](tfjs-automl/src/version.ts)
- [tfjs-automl/yarn.lock](tfjs-automl/yarn.lock)
- [tfjs-inference/README.md](tfjs-inference/README.md)
- [tfjs-inference/package.json](tfjs-inference/package.json)
- [tfjs-inference/python/__init__.py](tfjs-inference/python/__init__.py)
- [tfjs-inference/python/inference.py](tfjs-inference/python/inference.py)
- [tfjs-inference/python/inference_test.py](tfjs-inference/python/inference_test.py)
- [tfjs-inference/python/requirements.txt](tfjs-inference/python/requirements.txt)
- [tfjs-inference/scripts/run_python.sh](tfjs-inference/scripts/run_python.sh)
- [tfjs-inference/src/file_handler.ts](tfjs-inference/src/file_handler.ts)
- [tfjs-inference/src/file_handler_test.ts](tfjs-inference/src/file_handler_test.ts)
- [tfjs-inference/src/index.ts](tfjs-inference/src/index.ts)
- [tfjs-inference/src/test_node.ts](tfjs-inference/src/test_node.ts)
- [tfjs-inference/test_data/model_structured_outputs.json](tfjs-inference/test_data/model_structured_outputs.json)
- [tfjs-inference/test_data/tf_input_name.json](tfjs-inference/test_data/tf_input_name.json)
- [tfjs-inference/test_data/tf_output_name.json](tfjs-inference/test_data/tf_output_name.json)
- [tfjs-inference/yarn.lock](tfjs-inference/yarn.lock)

</details>



This section covers the specialized APIs for Google Cloud AutoML Edge models and the command-line inference tools used for cross-platform model validation. These components bridge the gap between high-level automated model training and production-grade inference verification.

## 1. AutoML Edge API (`@tensorflow/tfjs-automl`)

The AutoML Edge package provides high-level abstractions for loading and running models exported from Google Cloud AutoML. It handles complex preprocessing tasks such as image normalization, resizing, and center-cropping, which are required for AutoML-specific architectures [tfjs-automl/README.md:68-74]().

### Supported Model Types
The package explicitly supports two primary AutoML tasks:
1.  **Image Classification**: Predicts the probability of labels for an entire image [tfjs-automl/README.md:22-26]().
2.  **Object Detection**: Identifies multiple objects, their bounding boxes, and associated scores [tfjs-automl/README.md:112-117]().

### Implementation Architecture
The AutoML API wraps the standard `GraphModel` from `@tensorflow/tfjs-converter` and pairs it with a dictionary of labels (`dict.txt`) [tfjs-automl/README.md:60-63]().

**Entity Mapping: Natural Language to Code**

| Natural Language Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| Image Classifier | `ImageClassificationModel` | [tfjs-automl/README.md:63-63]() |
| Object Detector | `ObjectDetectionModel` | [tfjs-automl/README.md:153-153]() |
| Model Loader (Image) | `loadImageClassification` | [tfjs-automl/README.md:48-48]() |
| Model Loader (Object) | `loadObjectDetection` | [tfjs-automl/README.md:138-138]() |
| Prediction Logic | `model.classify()` / `model.detect()` | [tfjs-automl/README.md:83-83]() |

### Data Flow for AutoML Inference

The following diagram illustrates how the AutoML wrapper processes raw inputs before passing them to the underlying TensorFlow.js `GraphModel`.

```mermaid
graph TD
    subgraph "Input Space"
        A["HTMLImageElement / Canvas / Tensor"] --> B["Preprocessing (AutoML Wrapper)"]
    end

    subgraph "Transformation Logic"
        B --> C{"options.centerCrop?"}
        C -- "Yes" --> D["Center Crop to Square"]
        C -- "No" --> E["Resize to Model Input"]
        D --> E
        E --> F["Normalization"]
    end

    subgraph "Execution"
        F --> G["tfconv.GraphModel.executeAsync()"]
        G --> H["Post-processing (Label Mapping)"]
    end

    subgraph "Output Space"
        H --> I["Array of {label, prob}"]
        H --> J["Array of {box, label, score}"]
    end
```
*Sources: [tfjs-automl/README.md:68-74](), [tfjs-automl/README.md:83-101](), [tfjs-automl/README.md:173-197]()*

---

## 2. Inference Validation Tool (`@tensorflow/tfjs-inference`)

The `tfjs-inference` package is a Node.js-based CLI utility designed to validate model outputs against expected results, often used for parity testing between Python TensorFlow and TensorFlow.js.

### Core Components
- **CLI Entry Point**: `src/index.ts` uses `yargs` to parse model paths, input directories, and backend selection [tfjs-inference/src/index.ts:60-119]().
- **File Handler**: A custom `FileHandler` implementation that facilitates loading models and binary weights from the local filesystem in a Node.js environment [tfjs-inference/src/file_handler.ts](), [tfjs-inference/src/index.ts:133-134]().
- **Multi-Backend Support**: Supports switching between `cpu` and `wasm` backends for validation [tfjs-inference/src/index.ts:123-131]().

### Inference Process Flow
The tool automates the lifecycle of loading a model, feeding it JSON-defined tensor data, and exporting the results back to disk.

```mermaid
sequenceDiagram
    participant CLI as "tfjs-inference CLI (index.ts)"
    participant FH as "FileHandler (file_handler.ts)"
    participant TF as "TFJS Core/Converter"
    participant FS as "Local Filesystem"

    CLI->>FH: new FileHandler(model_path)
    CLI->>TF: loadGraphModel(handler)
    TF->>FH: load()
    FH->>FS: Read model.json & .bin weights
    CLI->>FS: Read data.json, shape.json, dtype.json
    CLI->>TF: createInputTensors()
    CLI->>TF: model.executeAsync(namedInputs)
    TF-->>CLI: result (Tensor / Tensor[])
    CLI->>FS: Write data.json, shape.json, dtype.json (Outputs)
    CLI->>TF: dispose() all tensors
```
*Sources: [tfjs-inference/src/index.ts:133-205](), [tfjs-inference/src/file_handler_test.ts:78-146]()*

### Python Integration
The package includes a Python bridge (`python/inference.py`) that allows Python-based test suites to invoke the Node.js inference binary via `subprocess` [tfjs-inference/python/inference.py:24-72](). This is used to ensure that a model converted to TF.js produces the same numerical results as the original TensorFlow model [tfjs-inference/python/inference_test.py:33-66]().

**Key Python Bridge Functionality:**
- `predict()`: Spawns the Node.js process with `--model_path`, `--inputs_dir`, and `--outputs_dir` [tfjs-inference/python/inference.py:50-53]().
- Error Handling: Captures `stderr` and maps non-zero return codes to Python `ValueError` [tfjs-inference/python/inference.py:70-72]().

*Sources: [tfjs-inference/python/inference.py](), [tfjs-inference/python/inference_test.py]()*

---

## 3. Technical Specifications

### Package Metadata
| Package | Version | Primary Entry Point | Peer Dependencies |
| :--- | :--- | :--- | :--- |
| `@tensorflow/tfjs-automl` | 1.2.0 | `dist/tf-automl.node.js` | `tfjs-core`, `tfjs-converter`, `tfjs-backend-webgl` |
| `@tensorflow/tfjs-inference` | 0.0.0 | `dist/index.js` | `tfjs-core`, `tfjs-converter`, `tfjs-backend-wasm` |

*Sources: [tfjs-automl/package.json:2-8](), [tfjs-automl/package.json:60-64](), [tfjs-inference/package.json:2-8]()*

### CLI Options for `tfjs-inference`
| Option | Description | Default |
| :--- | :--- | :--- |
| `--model_path` | Path to the tfjs model JSON file | (Required) |
| `--inputs_dir` | Directory containing `data.json`, `shape.json`, `dtype.json` | (Required) |
| `--outputs_dir` | Directory where output tensors will be saved | (Required) |
| `--backend` | Backend to use (`cpu` or `wasm`) | `cpu` |
| `--tf_input_name_file` | JSON file containing input node names | `tf_input_name.json` |

*Sources: [tfjs-inference/src/index.ts:61-119]()*

---

# Page: Build and Release System

# Build and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cloudbuild-release.yml](cloudbuild-release.yml)
- [cloudbuild-verdaccio.yml](cloudbuild-verdaccio.yml)
- [cloudbuild.yml](cloudbuild.yml)
- [e2e/cloudbuild.yml](e2e/cloudbuild.yml)
- [e2e/scripts/local-registry.sh](e2e/scripts/local-registry.sh)
- [e2e/scripts/release-e2e.sh](e2e/scripts/release-e2e.sh)
- [e2e/scripts/verdaccio.yaml](e2e/scripts/verdaccio.yaml)
- [link-package/build_deps.ts](link-package/build_deps.ts)
- [package.json](package.json)
- [scripts/cloud_funcs/README.md](scripts/cloud_funcs/README.md)
- [scripts/cloudbuild_e2e_expected.yml](scripts/cloudbuild_e2e_expected.yml)
- [scripts/cloudbuild_general_config.yml](scripts/cloudbuild_general_config.yml)
- [scripts/cloudbuild_tfjs_node_expected.yml](scripts/cloudbuild_tfjs_node_expected.yml)
- [scripts/generate_cloudbuild.ts](scripts/generate_cloudbuild.ts)
- [scripts/generate_cloudbuild_for_packages.ts](scripts/generate_cloudbuild_for_packages.ts)
- [scripts/generate_cloudbuild_test.ts](scripts/generate_cloudbuild_test.ts)
- [scripts/make-version.js](scripts/make-version.js)
- [scripts/package_dependencies.json](scripts/package_dependencies.json)
- [scripts/publish-npm.sh](scripts/publish-npm.sh)
- [scripts/publish-npm.ts](scripts/publish-npm.ts)
- [scripts/release-tfjs.ts](scripts/release-tfjs.ts)
- [scripts/release-util.ts](scripts/release-util.ts)
- [scripts/release-website.ts](scripts/release-website.ts)
- [scripts/release.ts](scripts/release.ts)
- [scripts/run-build.sh](scripts/run-build.sh)
- [scripts/start_local_debugger_server.js](scripts/start_local_debugger_server.js)
- [tfjs-node-gpu/cloudbuild.yml](tfjs-node-gpu/cloudbuild.yml)
- [tfjs-node/cloudbuild.yml](tfjs-node/cloudbuild.yml)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

The TensorFlow.js Build and Release System manages the compilation, testing, versioning, and distribution of all TensorFlow.js packages in a monorepo architecture. This system coordinates the build and release of over 15 interdependent packages, each with different build requirements, using a hybrid approach that combines Bazel for high-performance packages and traditional npm tooling for others.

This document covers the build infrastructure, release automation, and CI/CD pipelines. For information about specific package dependencies and inter-package relationships, see [Package Management and Dependencies](#6.1). For details about the publishing workflow, see [Release and Publishing Process](#6.2).

## Monorepo Architecture

The TensorFlow.js monorepo contains multiple packages with complex interdependencies managed through a combination of Yarn workspaces and custom dependency resolution systems.

```mermaid
graph TB
    subgraph "Root Repository"
        ROOT["package.json"]
        YARN_LOCK["yarn.lock"]
        TSCONFIG["tsconfig.json"]
    end
    
    subgraph "Build Tools"
        BAZEL["Bazel Build System"]
        LINK_PKG["link-package"]
        SCRIPTS["scripts/"]
    end
    
    subgraph "Core Packages"
        CORE["tfjs-core"]
        CPU["tfjs-backend-cpu"]
        WEBGL["tfjs-backend-webgl"]
        WEBGPU["tfjs-backend-webgpu"]
        WASM["tfjs-backend-wasm"]
    end
    
    subgraph "High-Level Packages"
        LAYERS["tfjs-layers"]
        DATA["tfjs-data"]
        CONVERTER["tfjs-converter"]
        UNION["tfjs"]
    end
    
    subgraph "Platform Packages"
        NODE["tfjs-node"]
        NODE_GPU["tfjs-node-gpu"]
        REACT_NATIVE["tfjs-react-native"]
    end
    
    ROOT --> BAZEL
    ROOT --> LINK_PKG
    ROOT --> SCRIPTS
    
    BAZEL --> CORE
    BAZEL --> CPU
    BAZEL --> WEBGL
    BAZEL --> WEBGPU
    BAZEL --> WASM
    
    LINK_PKG --> LAYERS
    LINK_PKG --> DATA
    LINK_PKG --> CONVERTER
    LINK_PKG --> UNION
    LINK_PKG --> NODE
    LINK_PKG --> NODE_GPU
    LINK_PKG --> REACT_NATIVE
```

Sources: [package.json:1-115](), [tsconfig.json:1-53](), [yarn.lock:1-143]()

The repository uses TypeScript path mapping in the root `tsconfig.json` to enable cross-package imports during development [tsconfig.json:5-51](), while the `link-package` system bridges the gap between Bazel-built packages and traditional npm packages [package.json:85-86]().

## Build System Components

The build system operates as a hybrid architecture combining Bazel for performance-critical packages and traditional npm tooling for higher-level packages.

```mermaid
graph TB
    subgraph "Bazel Packages"
        BAZEL_CORE["tfjs-core"]
        BAZEL_CPU["tfjs-backend-cpu"]
        BAZEL_WEBGL["tfjs-backend-webgl"]
        BAZEL_WEBGPU["tfjs-backend-webgpu"]
        BAZEL_WASM["tfjs-backend-wasm"]
    end
    
    subgraph "Traditional npm Packages"
        NPM_LAYERS["tfjs-layers"]
        NPM_DATA["tfjs-data"]
        NPM_CONVERTER["tfjs-converter"]
        NPM_UNION["tfjs"]
        NPM_NODE["tfjs-node"]
    end
    
    subgraph "Build Tools"
        BAZEL_BIN["bazel build"]
        YARN_BUILD["yarn build"]
        ROLLUP["rollup bundler"]
        TYPESCRIPT["tsc compiler"]
        LINK_BRIDGE["link-package bridge"]
    end
    
    BAZEL_BIN --> BAZEL_CORE
    BAZEL_BIN --> BAZEL_CPU
    BAZEL_BIN --> BAZEL_WEBGL
    BAZEL_BIN --> BAZEL_WEBGPU
    BAZEL_BIN --> BAZEL_WASM
    
    BAZEL_CORE --> LINK_BRIDGE
    BAZEL_CPU --> LINK_BRIDGE
    BAZEL_WEBGL --> LINK_BRIDGE
    BAZEL_WEBGPU --> LINK_BRIDGE
    BAZEL_WASM --> LINK_BRIDGE
    
    LINK_BRIDGE --> NPM_LAYERS
    LINK_BRIDGE --> NPM_DATA
    LINK_BRIDGE --> NPM_CONVERTER
    LINK_BRIDGE --> NPM_UNION
    LINK_BRIDGE --> NPM_NODE
    
    YARN_BUILD --> NPM_LAYERS
    YARN_BUILD --> NPM_DATA
    YARN_BUILD --> NPM_CONVERTER
    YARN_BUILD --> NPM_UNION
    YARN_BUILD --> NPM_NODE
    
    ROLLUP --> YARN_BUILD
    TYPESCRIPT --> YARN_BUILD
```

Sources: [package.json:80-107](), [scripts/publish-npm.ts:32-34](), [scripts/publish-npm.sh:64-66]()

### Link Package System

The `link-package` system resolves the impedance mismatch between Bazel-built packages and traditional npm packages by copying built Bazel outputs to a `node_modules` directory structure. This is invoked via scripts like `yarn build-deps-for` in the `link-package` directory [package.json:85-86]().

## Release Process

The release system implements a multi-phase approach that coordinates version updates across interdependent packages while maintaining consistency.

```mermaid
graph TD
    subgraph "Release Phases"
        PHASE0["Phase 0: Core Package"]
        PHASE1["Phase 1: Backend Packages"]
        PHASE2["Phase 2: High-Level Packages"]
        PHASE3["Phase 3: Union Package"]
        PHASE4["Phase 4: Platform Packages"]
    end
    
    subgraph "Release Scripts"
        RELEASE_UTIL["release-util.ts"]
        RELEASE_MAIN["release.ts"]
        RELEASE_TFJS["release-tfjs.ts"]
        PUBLISH_NPM["publish-npm.ts"]
    end
    
    subgraph "Version Management"
        MAKE_VERSION["make-version.js"]
        UPDATE_DEPS["updateDependency()"]
    end
    
    subgraph "Release Automation"
        CREATE_BRANCH["Create Release Branch"]
        UPDATE_VERSIONS["Update Package Versions"]
        CREATE_PR["Create Pull Request"]
        PUBLISH["Publish to npm"]
    end
    
    PHASE0 --> PHASE1
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4
    
    RELEASE_UTIL --> RELEASE_MAIN
    RELEASE_UTIL --> RELEASE_TFJS
    RELEASE_UTIL --> PUBLISH_NPM
    
    MAKE_VERSION --> UPDATE_VERSIONS
    UPDATE_DEPS --> UPDATE_VERSIONS
    
    CREATE_BRANCH --> UPDATE_VERSIONS
    UPDATE_VERSIONS --> CREATE_PR
    CREATE_PR --> PUBLISH
```

Sources: [scripts/release-util.ts:57-213](), [scripts/release.ts:44-183](), [scripts/release-tfjs.ts:116-301]()

### Release Phases Configuration

The release process is defined through structured `Phase` objects in `scripts/release-util.ts` [scripts/release-util.ts:30-46]():

| Phase | Packages | Dependencies | Purpose |
|-------|----------|-------------|---------|
| `CORE_PHASE` | `tfjs-core` | none | Foundation package [scripts/release-util.ts:57-62]() |
| `CPU_PHASE` | `tfjs-backend-cpu` | `tfjs-core` | CPU backend [scripts/release-util.ts:64-67]() |
| `WEBGL_PHASE` | `tfjs-backend-webgl` | `tfjs-core`, `tfjs-backend-cpu` | WebGL backend [scripts/release-util.ts:69-72]() |
| `LAYERS_CONVERTER_PHASE` | `tfjs-layers`, `tfjs-converter` | core, cpu, webgl backends | High-level APIs [scripts/release-util.ts:74-77]() |
| `UNION_PHASE` | `tfjs` | all above | Complete bundle [scripts/release-util.ts:84-90]() |
| `NODE_PHASE` | `tfjs-node`, `tfjs-node-gpu` | `tfjs`, `tfjs-core` | Node.js support [scripts/release-util.ts:95-99]() |

### Release Automation

The primary entry points for releases are `scripts/release.ts` for individual phases [scripts/release.ts:92]() and `scripts/release-tfjs.ts` for monorepo-wide releases [scripts/release-tfjs.ts:93](). These scripts automate:
1.  **Branching**: Creating a release branch (e.g., `tfjs_3.0.0`) [scripts/release-tfjs.ts:183]().
2.  **Version Updates**: Updating `package.json` versions and dependency ranges [scripts/release.ts:149-154]().
3.  **Build Validation**: Running `prepareReleaseBuild` to ensure the package compiles [scripts/release.ts:156]().
4.  **PR Creation**: Using `hub` to create a Pull Request for the version bump [scripts/release.ts:170]().

## CI/CD Pipeline

The CI/CD system uses Google Cloud Build, with configurations dynamically generated to handle the monorepo's complexity.

```mermaid
graph TB
    subgraph "Trigger"
        GITHOOK["Git Push / PR"]
    end
    
    subgraph "Cloud Build Entry"
        CB_ROOT["cloudbuild.yml"]
        GEN_CB["generate-cloudbuild-for-packages"]
    end
    
    subgraph "Execution"
        RUN_BUILD["scripts/run-build.sh"]
        GEN_YML["cloudbuild_generated.yml"]
    end
    
    GITHOOK --> CB_ROOT
    CB_ROOT --> GEN_CB
    GEN_CB --> RUN_BUILD
    RUN_BUILD --> GEN_YML
```

Sources: [cloudbuild.yml:1-35](), [package.json:87-89](), [scripts/cloudbuild_tfjs_node_expected.yml:1-243]()

The root `cloudbuild.yml` first installs dependencies and then runs `generate-cloudbuild-for-packages` [cloudbuild.yml:2-14](). This script creates a `cloudbuild_generated.yml` file that defines a parallelized build and test graph based on which packages were modified in the commit [cloudbuild.yml:22-27]().

## Publishing and Distribution

Distribution to NPM is handled by `scripts/publish-npm.ts` [package.json:94]().

### Publishing Workflow

1.  **Validation**: The script checks if the package is publishable and compares local versions against the registry [scripts/publish-npm.ts:151-180]().
2.  **Staging (Verdaccio)**: For dry runs or CI, packages are published to a local Verdaccio registry [scripts/publish-npm.ts:35-36]().
3.  **Building**: Packages are built using `yarn build-npm for-publish` [scripts/publish-npm.ts:173]().
4.  **Special Handling**:
    *   **tfjs-node**: The script triggers `yarn build-and-upload-addon publish` to upload native binaries to Google Cloud Storage [scripts/publish-npm.ts:208-210]().
    *   **Bazel Packages**: Uses a specific `publish-npm` script defined in the package's own `package.json` [scripts/publish-npm.ts:196-205]().

Sources: [scripts/publish-npm.ts:130-220](), [scripts/publish-npm.sh:1-73]()

For more details on specific sub-topics, see:
*   [Package Management and Dependencies](#6.1)
*   [Release and Publishing Process](#6.2)

---

# Page: Package Management and Dependencies

# Package Management and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BAZEL_MIGRATION.md](BAZEL_MIGRATION.md)
- [tfjs-backend-cpu/BUILD.bazel](tfjs-backend-cpu/BUILD.bazel)
- [tfjs-backend-cpu/package.json](tfjs-backend-cpu/package.json)
- [tfjs-backend-cpu/scripts/build-npm.sh](tfjs-backend-cpu/scripts/build-npm.sh)
- [tfjs-backend-cpu/src/BUILD.bazel](tfjs-backend-cpu/src/BUILD.bazel)
- [tfjs-backend-cpu/src/kernels/Draw.ts](tfjs-backend-cpu/src/kernels/Draw.ts)
- [tfjs-backend-cpu/src/setup_test.ts](tfjs-backend-cpu/src/setup_test.ts)
- [tfjs-backend-cpu/yarn.lock](tfjs-backend-cpu/yarn.lock)
- [tfjs-backend-wasm/package.json](tfjs-backend-wasm/package.json)
- [tfjs-backend-wasm/rollup_wechat.config.mjs](tfjs-backend-wasm/rollup_wechat.config.mjs)
- [tfjs-backend-wasm/src/version.ts](tfjs-backend-wasm/src/version.ts)
- [tfjs-backend-wasm/yarn.lock](tfjs-backend-wasm/yarn.lock)
- [tfjs-backend-webgl/package.json](tfjs-backend-webgl/package.json)
- [tfjs-backend-webgl/src/BUILD.bazel](tfjs-backend-webgl/src/BUILD.bazel)
- [tfjs-backend-webgl/yarn.lock](tfjs-backend-webgl/yarn.lock)
- [tfjs-converter/package.json](tfjs-converter/package.json)
- [tfjs-converter/python/tensorflowjs/version.py](tfjs-converter/python/tensorflowjs/version.py)
- [tfjs-converter/scripts/gen_op.bzl](tfjs-converter/scripts/gen_op.bzl)
- [tfjs-converter/scripts/kernels_to_ops.bzl](tfjs-converter/scripts/kernels_to_ops.bzl)
- [tfjs-converter/scripts/kernels_to_ops.ts](tfjs-converter/scripts/kernels_to_ops.ts)
- [tfjs-converter/src/version.ts](tfjs-converter/src/version.ts)
- [tfjs-converter/yarn.lock](tfjs-converter/yarn.lock)
- [tfjs-core/package.json](tfjs-core/package.json)
- [tfjs-core/src/version.ts](tfjs-core/src/version.ts)
- [tfjs-core/tsconfig.json](tfjs-core/tsconfig.json)
- [tfjs-core/yarn.lock](tfjs-core/yarn.lock)
- [tfjs-data/package.json](tfjs-data/package.json)
- [tfjs-data/src/version.ts](tfjs-data/src/version.ts)
- [tfjs-data/yarn.lock](tfjs-data/yarn.lock)
- [tfjs-layers/package.json](tfjs-layers/package.json)
- [tfjs-layers/src/version.ts](tfjs-layers/src/version.ts)
- [tfjs-layers/yarn.lock](tfjs-layers/yarn.lock)
- [tools/BUILD.bazel](tools/BUILD.bazel)
- [tools/defaults.bzl](tools/defaults.bzl)
- [tools/enumerate-tests.ts](tools/enumerate-tests.ts)
- [tools/enumerate_tests.bzl](tools/enumerate_tests.bzl)
- [tools/make_version_test_file.bzl](tools/make_version_test_file.bzl)
- [tools/rollup_template.config.mjs](tools/rollup_template.config.mjs)
- [tools/tfjs_bundle.bzl](tools/tfjs_bundle.bzl)
- [tsconfig_ts_library.json](tsconfig_ts_library.json)

</details>



This document explains the dependency management system in the TensorFlow.js monorepo, covering yarn workspaces configuration, inter-package relationships, external dependency management, and the Bazel-integrated build system. For information about the release and publishing process, see [Release and Publishing Process](#6.2).

## Monorepo Structure and Workspace Configuration

TensorFlow.js uses a monorepo architecture managed by Yarn workspaces. Each sub-package maintains its own `package.json` while the root environment coordinates shared development tools and build infrastructure.

### Dependency Management Architecture

```mermaid
graph TD
    subgraph "Workspace Coordination"
        ROOT_YARN["Root yarn.lock<br/>Version lockfile"]
        ROOT_BAZEL["WORKSPACE<br/>Bazel workspace"]
    end
    
    subgraph "Core Packages"
        TFJS_CORE["@tensorflow/tfjs-core"]
        TFJS_LAYERS["@tensorflow/tfjs-layers"]
        TFJS_DATA["@tensorflow/tfjs-data"]
        TFJS_CONVERTER["@tensorflow/tfjs-converter"]
    end
    
    subgraph "Backend Packages"
        BACKEND_CPU["@tensorflow/tfjs-backend-cpu"]
        BACKEND_WEBGL["@tensorflow/tfjs-backend-webgl"]
        BACKEND_WASM["@tensorflow/tfjs-backend-wasm"]
    end
    
    subgraph "Dependency Flow"
        TFJS_CORE --> ROOT_YARN
        TFJS_LAYERS --> TFJS_CORE
        TFJS_DATA --> TFJS_CORE
        TFJS_CONVERTER --> TFJS_CORE
        BACKEND_CPU --> TFJS_CORE
        BACKEND_WEBGL --> TFJS_CORE
        BACKEND_WASM --> TFJS_CORE
        BACKEND_WASM --> BACKEND_CPU
    end

    subgraph "Code Entities"
        CORE_PKG["tfjs-core/package.json"]
        WASM_PKG["tfjs-backend-wasm/package.json"]
        CONV_PKG["tfjs-converter/package.json"]
    end

    TFJS_CORE --- CORE_PKG
    BACKEND_WASM --- WASM_PKG
    TFJS_CONVERTER --- CONV_PKG
```

**Sources:** [tfjs-core/package.json:1-3]() , [tfjs-backend-wasm/package.json:1-3]() , [tfjs-converter/package.json:1-3]()

## Inter-Package Dependency Resolution

Packages within the monorepo reference each other using `peerDependencies` and specialized `link:` resolutions to ensure that development versions are used during the build process rather than published npm versions.

### Internal Link Resolution

For packages like `@tensorflow/tfjs-backend-wasm`, dependencies on other internal packages are explicitly linked via a `link-package` directory structure:

*   **Peer Dependencies:** Ensures that the consuming application provides the required version of core. [tfjs-backend-wasm/package.json:37-39]()
*   **Direct Links:** Backend WASM links to Backend CPU for fallback mechanisms. [tfjs-backend-wasm/package.json:40-42]()

| Consuming Package | Dependency | Link Strategy |
| :--- | :--- | :--- |
| `tfjs-backend-wasm` | `@tensorflow/tfjs-core` | `peerDependency` link [tfjs-backend-wasm/package.json:38]() |
| `tfjs-backend-wasm` | `@tensorflow/tfjs-backend-cpu` | `dependency` link [tfjs-backend-wasm/package.json:41]() |
| `tfjs-converter` | `@tensorflow/tfjs-core` | `peerDependency` link [tfjs-converter/package.json:19]() |
| `tfjs-layers` | `@tensorflow/tfjs-core` | `peerDependency` link [tfjs-layers/package.json:41]() |

**Sources:** [tfjs-backend-wasm/package.json:37-43]() , [tfjs-converter/package.json:18-20]() , [tfjs-layers/package.json:40-42]()

## Bazel-Integrated Build System

The monorepo has migrated significantly toward Bazel for building and testing. Each package contains a `BUILD.bazel` file that defines targets, while `package.json` scripts act as wrappers for Bazel commands.

### Build Tool Dependency Chain

```mermaid
graph LR
    subgraph "Build Execution"
        YARN_BUILD["yarn build"]
        BAZEL_EXEC["bazel build :pkg_target"]
    end
    
    subgraph "Code Components"
        SRC_INDEX["src/index.ts"]
        DIST_NODE["dist/tf-core.node.js"]
        DIST_MIN["dist/tf-core.min.js"]
    end
    
    subgraph "Package Config"
        MAIN_FIELD["main: dist/tf-core.node.js"]
        MODULE_FIELD["module: dist/index.js"]
        UNPKG_FIELD["unpkg: dist/tf-core.min.js"]
    end

    YARN_BUILD --> BAZEL_EXEC
    BAZEL_EXEC --> SRC_INDEX
    SRC_INDEX --> DIST_NODE
    SRC_INDEX --> DIST_MIN
    DIST_NODE --- MAIN_FIELD
    DIST_MIN --- UNPKG_FIELD
```

*   **Build Scripts:** The `build` script typically invokes `bazel build`. [tfjs-core/package.json:27]() , [tfjs-backend-wasm/package.json:17]()
*   **Distribution Fields:** `package.json` defines various entry points for different environments (Node.js, ESM, Bundlers). [tfjs-core/package.json:6-12]()

**Sources:** [tfjs-core/package.json:26-38]() , [tfjs-backend-wasm/package.json:16-29]() , [tfjs-core/package.json:6-12]()

## External Dependencies and Lockfiles

Each package maintains a `yarn.lock` file to ensure deterministic builds. Key external dependencies are shared across the monorepo to maintain consistency.

### Key External Dependencies

| Category | Package | Purpose |
| :--- | :--- | :--- |
| **Types** | `@webgpu/types` | WebGPU API definitions [tfjs-core/package.json:43]() |
| **Math/Utils** | `long` | 64-bit integer support [tfjs-core/package.json:44]() |
| **Random** | `seedrandom` | Deterministic random number generation [tfjs-core/package.json:46]() |
| **Polyfills** | `@babel/polyfill` | Browser compatibility for backends [tfjs-backend-wasm/package.json:45]() |
| **Network** | `node-fetch` | HTTP requests in Node.js environments [tfjs-core/package.json:45]() |

### Resolution Overrides

The repository uses the `resolutions` field in `package.json` to force specific versions of sub-dependencies, often to address security vulnerabilities or version conflicts. For example, `minimist` is pinned to `1.2.6` across core and converter. [tfjs-core/package.json:74-76]() , [tfjs-converter/package.json:52-54]()

**Sources:** [tfjs-core/package.json:39-47]() , [tfjs-backend-wasm/package.json:40-48]() , [tfjs-core/package.json:74-76]()

## Side Effects and Tree Shaking

To support efficient tree shaking in modern bundlers, `tfjs-core` explicitly defines which files contain side effects. This is critical because TensorFlow.js relies on global registration for backends and kernels.

*   **Side Effects List:** Includes engine initialization, tensor prototypes, and op chaining. [tfjs-core/package.json:54-73]()
*   **Browser-Specific Overrides:** Certain Node.js-only modules like `fs` or `node-fetch` are disabled in browser builds via the `browser` field. [tfjs-core/package.json:48-53]() , [tfjs-backend-wasm/package.json:30-36]()

**Sources:** [tfjs-core/package.json:54-73]() , [tfjs-core/package.json:48-53]() , [tfjs-backend-wasm/package.json:30-36]()

---

# Page: Release and Publishing Process

# Release and Publishing Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloudbuild-verdaccio.yml](cloudbuild-verdaccio.yml)
- [e2e/scripts/local-registry.sh](e2e/scripts/local-registry.sh)
- [e2e/scripts/release-e2e.sh](e2e/scripts/release-e2e.sh)
- [e2e/scripts/verdaccio.yaml](e2e/scripts/verdaccio.yaml)
- [link-package/build_deps.ts](link-package/build_deps.ts)
- [scripts/cloud_funcs/README.md](scripts/cloud_funcs/README.md)
- [scripts/cloud_funcs/send_email/.gcloudignore](scripts/cloud_funcs/send_email/.gcloudignore)
- [scripts/cloud_funcs/send_email/index.js](scripts/cloud_funcs/send_email/index.js)
- [scripts/cloud_funcs/send_email/package.json](scripts/cloud_funcs/send_email/package.json)
- [scripts/cloud_funcs/send_email/yarn.lock](scripts/cloud_funcs/send_email/yarn.lock)
- [scripts/cloud_funcs/sync_reactnative/.gcloudignore](scripts/cloud_funcs/sync_reactnative/.gcloudignore)
- [scripts/cloud_funcs/sync_reactnative/index.js](scripts/cloud_funcs/sync_reactnative/index.js)
- [scripts/cloud_funcs/sync_reactnative/package.json](scripts/cloud_funcs/sync_reactnative/package.json)
- [scripts/cloud_funcs/trigger_nightly/.gcloudignore](scripts/cloud_funcs/trigger_nightly/.gcloudignore)
- [scripts/cloud_funcs/trigger_nightly/index.js](scripts/cloud_funcs/trigger_nightly/index.js)
- [scripts/cloud_funcs/trigger_nightly/package.json](scripts/cloud_funcs/trigger_nightly/package.json)
- [scripts/cloudbuild_e2e_expected.yml](scripts/cloudbuild_e2e_expected.yml)
- [scripts/cloudbuild_general_config.yml](scripts/cloudbuild_general_config.yml)
- [scripts/cloudbuild_tfjs_node_expected.yml](scripts/cloudbuild_tfjs_node_expected.yml)
- [scripts/generate_cloudbuild.ts](scripts/generate_cloudbuild.ts)
- [scripts/generate_cloudbuild_for_packages.ts](scripts/generate_cloudbuild_for_packages.ts)
- [scripts/generate_cloudbuild_test.ts](scripts/generate_cloudbuild_test.ts)
- [scripts/make-version.js](scripts/make-version.js)
- [scripts/package_dependencies.json](scripts/package_dependencies.json)
- [scripts/publish-npm.ts](scripts/publish-npm.ts)
- [scripts/release-tfjs.ts](scripts/release-tfjs.ts)
- [scripts/release-util.ts](scripts/release-util.ts)
- [scripts/release-website.ts](scripts/release-website.ts)
- [scripts/release.ts](scripts/release.ts)
- [scripts/release_notes/release_notes.ts](scripts/release_notes/release_notes.ts)
- [scripts/release_notes/release_notes_test.ts](scripts/release_notes/release_notes_test.ts)
- [scripts/release_notes/run_tests.ts](scripts/release_notes/run_tests.ts)
- [scripts/release_notes/util.ts](scripts/release_notes/util.ts)
- [scripts/start_local_debugger_server.js](scripts/start_local_debugger_server.js)
- [scripts/tag-tfjs-release.ts](scripts/tag-tfjs-release.ts)
- [scripts/update-tfjs-lockfiles.ts](scripts/update-tfjs-lockfiles.ts)
- [tfjs-node-gpu/cloudbuild.yml](tfjs-node-gpu/cloudbuild.yml)
- [tfjs-node/cloudbuild.yml](tfjs-node/cloudbuild.yml)

</details>



This document covers the automated and manual release and publishing processes for TensorFlow.js packages, including version management, dependency coordination, and npm publication workflows.

For information about the build system and package management, see [Package Management and Dependencies](#6.1).

## Overview

The TensorFlow.js release system manages the coordinated release of multiple interdependent packages in the monorepo. The process is organized into **release units** containing **phases** that group packages with similar dependencies. The system supports both manual releases for individual packages and automated monorepo-wide releases.

The release process consists of three main stages:
1. **Version Management**: Creating release branches and updating package versions.
2. **Build and Test**: Building packages and testing with a local Verdaccio registry.
3. **Publication**: Publishing validated packages to the npm registry.

## Release Architecture

The release system bridges the gap between the monorepo source code and the published npm packages through a series of specialized scripts and configurations.

### Natural Language to Code Entity Space: Release Orchestration
This diagram maps release concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Release Management [scripts/release-util.ts]"
        RU["ReleaseUnit Interface"]
        PHASE["Phase Interface"]
        UNITS["RELEASE_UNITS Array"]
    end
    
    subgraph "Execution Scripts"
        RS["release.ts (Manual Phase Release)"]
        RT["release-tfjs.ts (Monorepo Release)"]
        PN["publish-npm.ts (NPM Publication)"]
        RN["release_notes.ts (Notes Generation)"]
    end
    
    subgraph "Version & Deps [scripts/release-util.ts]"
        UP_DEP["updateDependency()"]
        UP_TFJS_DEP["updateTFJSDependencyVersions()"]
        GET_VER["getPatchUpdateVersion()"]
    end

    RU -- defines structure for --> UNITS
    UNITS -- used by --> RS
    UNITS -- used by --> RT
    RS -- calls --> UP_DEP
    RT -- calls --> UP_TFJS_DEP
    PN -- uses --> UNITS
```

Sources: [scripts/release-util.ts:30-55](), [scripts/release-util.ts:203-211](), [scripts/release.ts:19-27](), [scripts/release-tfjs.ts:19-24](), [scripts/publish-npm.ts:19-23]()

## Release Units and Phases

The release system organizes packages into hierarchical structures for coordinated releases. A `ReleaseUnit` represents a group of packages (like the main `tfjs` set or `tfjs-vis`), while a `Phase` defines the order within that unit.

```mermaid
graph TB
    subgraph "TFJS_RELEASE_UNIT [scripts/release-util.ts:157-163]"
        CORE_PHASE["CORE_PHASE<br/>['tfjs-core']"]
        CPU_PHASE["CPU_PHASE<br/>['tfjs-backend-cpu']"]
        WEBGL_PHASE["WEBGL_PHASE<br/>['tfjs-backend-webgl']"]
        LAYERS_CONVERTER_PHASE["LAYERS_CONVERTER_PHASE<br/>['tfjs-layers', 'tfjs-converter']"]
        DATA_PHASE["DATA_PHASE<br/>['tfjs-data']"]
        UNION_PHASE["UNION_PHASE<br/>['tfjs']"]
        NODE_PHASE["NODE_PHASE<br/>['tfjs-node', 'tfjs-node-gpu']"]
        WASM_PHASE["WASM_PHASE<br/>['tfjs-backend-wasm']"]
    end
    
    subgraph "ALPHA_RELEASE_UNIT [scripts/release-util.ts:172-175]"
        TFDF_PHASE["TFDF_PHASE<br/>['tfjs-tfdf']"]
    end
    
    CORE_PHASE --> CPU_PHASE
    CPU_PHASE --> WEBGL_PHASE
    CPU_PHASE --> WASM_PHASE
    WEBGL_PHASE --> LAYERS_CONVERTER_PHASE
    LAYERS_CONVERTER_PHASE --> DATA_PHASE
    DATA_PHASE --> UNION_PHASE
    UNION_PHASE --> NODE_PHASE
```

Sources: [scripts/release-util.ts:57-163](), [scripts/release-util.ts:172-175]()

### Phase Configuration

Each `Phase` object defines how packages are updated:
- **packages**: List of package directories.
- **deps**: Internal dependencies that must be updated to the new version released in previous phases.
- **scripts**: Custom hooks like `before-yarn` (e.g., `yarn prep-gpu` for `tfjs-node-gpu`) and `after-yarn`.
- **leaveVersion**: Boolean to skip version bumping (used for `tfjs-website`).

Sources: [scripts/release-util.ts:30-46](), [scripts/release-util.ts:95-99](), [scripts/release-util.ts:135-144]()

## Monorepo Release Workflow (`release-tfjs.ts`)

The `release-tfjs.ts` script automates the creation of a release PR for the entire monorepo. It coordinates versions across all packages defined in `TFJS_RELEASE_UNIT` and `ALPHA_RELEASE_UNIT`.

### Data Flow: Monorepo Release PR Creation

```mermaid
flowchart TD
    START["Main() [scripts/release-tfjs.ts:116]"] --> BLOCKERS["getReleaseBlockers() [scripts/release-util.ts:672]"]
    BLOCKERS --> GUESS["getNewVersion() (tfjs-core) [scripts/release-tfjs.ts:71]"]
    GUESS --> VERSION_MAP["Create versions Map<string, string> [scripts/release-tfjs.ts:148]"]
    VERSION_MAP --> CLONE["git clone & branch [scripts/release-tfjs.ts:181]"]
    CLONE --> ITERATE["Iterate Phases [scripts/release-tfjs.ts:210]"]
    ITERATE --> UPDATE_JSON["Update package.json version [scripts/release-tfjs.ts:212]"]
    UPDATE_JSON --> UPDATE_DEPS["updateTFJSDependencyVersions() [scripts/release-util.ts:352]"]
    UPDATE_DEPS --> MAKE_VER["make-version.js [scripts/release-tfjs.ts:222]"]
    MAKE_VER --> PR["createPR() [scripts/release-util.ts:446]"]
```

Sources: [scripts/release-tfjs.ts:116-226](), [scripts/release-util.ts:352-387](), [scripts/release-util.ts:672-702]()

### Key Logic in Monorepo Releases
1. **Blocker Check**: The script calls `getReleaseBlockers()` which fetches issues labeled "release blocker" from the GitHub API. [scripts/release-util.ts:672-702]()
2. **Version Synchronization**: Most packages in the monorepo share the same version number. The script calculates a `newVersion` (usually a minor update) and applies it to all core packages. [scripts/release-tfjs.ts:143-153]()
3. **Dependency Rewriting**: `updateTFJSDependencyVersions` ensures that internal dependencies in `package.json` point to the new version instead of `link:` or `file:` paths. [scripts/release-util.ts:352-387]()

## Publishing Workflow (`publish-npm.ts`)

Once release PRs are merged, `publish-npm.ts` is used to push packages to the registry. It supports a "Dry Run" mode using a local **Verdaccio** registry.

### Publication Process Detail

| Step | Function/Action | File Reference |
|:---|:---|:---|
| **Verdaccio Setup** | `runVerdaccio()` starts a local registry at `http://127.0.0.1:4873`. | [scripts/release-util.ts:620](), [scripts/publish-npm.ts:35]() |
| **Package Selection** | `selectPackages()` prompts the user to choose which packages to publish. | [scripts/publish-npm.ts:249](), [scripts/release-util.ts:276]() |
| **Build Preparation** | `yarn build-npm for-publish` is called for non-Bazel packages. | [scripts/publish-npm.ts:173]() |
| **Node Addon Upload** | For `tfjs-node`, it runs `yarn build-and-upload-addon publish`. | [scripts/publish-npm.ts:208-210]() |
| **Registry Push** | `npm publish --tag=${tag}` is executed with optional OTP. | [scripts/publish-npm.ts:213-214]() |

Sources: [scripts/publish-npm.ts:130-221](), [scripts/publish-npm.ts:223-270](), [scripts/release-util.ts:620-670]()

### Distribution Tags
The npm tag is automatically determined by `getTagFromVersion()`:
- **nightly**: Versions containing `dev`.
- **next**: Versions containing `rc`.
- **latest**: Standard stable versions.

Sources: [scripts/release-util.ts:601-608]()

## Automated CI/CD and Nightly Builds

The release process is integrated into Google Cloud Build. Nightly builds are triggered via Cloud Functions.

### Nightly Build Pipeline
1. **Trigger**: `scripts/cloud_funcs/trigger_nightly/index.js` starts a Cloud Build run. [scripts/cloud_funcs/trigger_nightly/index.js:1-30]()
2. **CI Config**: Uses `scripts/cloudbuild_general_config.yml` for baseline steps (install, lint, bazel tests). [scripts/cloudbuild_general_config.yml:1-54]()
3. **Verdaccio E2E**: Packages are staged in a temporary Verdaccio registry within Cloud Build to run end-to-end tests against the "to-be-published" artifacts. [e2e/scripts/local-registry.sh:1-20]()
4. **Notification**: `scripts/cloud_funcs/send_email/index.js` sends the build status to the team. [scripts/cloud_funcs/send_email/index.js:1-40]()

Sources: [scripts/cloudbuild_tfjs_node_expected.yml:1-243](), [scripts/cloudbuild_general_config.yml:1-87](), [scripts/cloud_funcs/README.md:1-55]()

## Release Notes Generation

The `release_notes.ts` script automates the creation of `release-notes.md`.

- **Source**: It fetches commits between two tags (e.g., `tfjs-v3.0.0` to `tfjs-v3.1.0`). [scripts/release_notes/release_notes.ts:135-154]()
- **Categorization**: Commits are grouped by tags found in commit bodies (e.g., `FEATURE`, `BUG`, `PERF`, `BREAKING`). [scripts/release_notes/util.ts:112-119]()
- **Attribution**: It uses the GitHub API (via `octokit`) to resolve usernames for external contributors to include "Thanks, @user" credits. [scripts/release_notes/util.ts:138-149]()

Sources: [scripts/release_notes/release_notes.ts:19-36](), [scripts/release_notes/util.ts:112-224]()

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/benchmarks/SpecRunner.html](e2e/benchmarks/SpecRunner.html)
- [e2e/benchmarks/benchmark_util.js](e2e/benchmarks/benchmark_util.js)
- [e2e/benchmarks/benchmark_util_test.js](e2e/benchmarks/benchmark_util_test.js)
- [e2e/benchmarks/browserstack-benchmark/app_test.js](e2e/benchmarks/browserstack-benchmark/app_test.js)
- [e2e/benchmarks/browserstack-benchmark/benchmark_models.js](e2e/benchmarks/browserstack-benchmark/benchmark_models.js)
- [e2e/benchmarks/local-benchmark/README.md](e2e/benchmarks/local-benchmark/README.md)
- [e2e/benchmarks/local-benchmark/SpecRunner.html](e2e/benchmarks/local-benchmark/SpecRunner.html)
- [e2e/benchmarks/local-benchmark/dump.js](e2e/benchmarks/local-benchmark/dump.js)
- [e2e/benchmarks/local-benchmark/index.html](e2e/benchmarks/local-benchmark/index.html)
- [e2e/benchmarks/local-benchmark/index.js](e2e/benchmarks/local-benchmark/index.js)
- [e2e/benchmarks/local-benchmark/index_test.js](e2e/benchmarks/local-benchmark/index_test.js)
- [e2e/benchmarks/local-benchmark/loader.js](e2e/benchmarks/local-benchmark/loader.js)
- [e2e/benchmarks/local-benchmark/main.css](e2e/benchmarks/local-benchmark/main.css)
- [e2e/benchmarks/local-benchmark/tflite_worker.js](e2e/benchmarks/local-benchmark/tflite_worker.js)
- [e2e/benchmarks/local-benchmark/util.js](e2e/benchmarks/local-benchmark/util.js)
- [e2e/benchmarks/model_config.js](e2e/benchmarks/model_config.js)
- [tfjs-automl/scripts/test-ci.sh](tfjs-automl/scripts/test-ci.sh)
- [tfjs-backend-wasm/BUILD.bazel](tfjs-backend-wasm/BUILD.bazel)
- [tfjs-backend-webgl/BUILD.bazel](tfjs-backend-webgl/BUILD.bazel)
- [tfjs-converter/src/flags.ts](tfjs-converter/src/flags.ts)
- [tfjs-converter/src/index.ts](tfjs-converter/src/index.ts)
- [tfjs-core/BUILD.bazel](tfjs-core/BUILD.bazel)
- [tfjs-core/src/BUILD.bazel](tfjs-core/src/BUILD.bazel)
- [tfjs-layers/BUILD.bazel](tfjs-layers/BUILD.bazel)
- [tfjs-tfdf/BUILD.bazel](tfjs-tfdf/BUILD.bazel)
- [tfjs-tflite/src/BUILD.bazel](tfjs-tflite/src/BUILD.bazel)
- [tfjs-vis/scripts/test-ci.sh](tfjs-vis/scripts/test-ci.sh)
- [tfjs/scripts/test-ci.sh](tfjs/scripts/test-ci.sh)
- [tools/karma_template.conf.js](tools/karma_template.conf.js)
- [tools/tfjs_web_test.bzl](tools/tfjs_web_test.bzl)

</details>



This document covers TensorFlow.js's comprehensive testing and benchmarking infrastructure, including unit tests, integration tests, cross-browser testing, performance benchmarking, and quality assurance processes. The system ensures reliability across multiple JavaScript execution environments (browsers, Node.js) and backend implementations (WebGL, WebGPU, WebAssembly, CPU).

For information about the build system that orchestrates these tests, see [Build and Release System](#6). For details on individual backend implementations being tested, see [Core Architecture](#2).

## Testing Infrastructure Overview

The TensorFlow.js testing system is built around several key components that work together to provide comprehensive coverage across platforms and use cases.

```mermaid
graph TB
    subgraph "Test Categories"
        UNIT["Unit Tests<br/>(per package)"]
        INTEGRATION["Integration Tests<br/>(e2e package)"] 
        PERFORMANCE["Performance Tests<br/>(benchmarks)"]
        GOLDEN["Golden Tests<br/>(regression)"]
    end
    
    subgraph "Test Infrastructure"
        KARMA["Karma Test Runner"]
        BAZEL["Bazel Test Rules"]
        BROWSERSTACK["BrowserStack Integration"]
        JASMINE["Jasmine Framework"]
    end
    
    subgraph "Execution Environments" 
        BROWSERS["Browser Matrix<br/>(Chrome, Firefox, Safari, iOS, Android)"]
        NODEJS["Node.js Tests"]
        WEBWORKERS["Web Workers"]
    end
    
    subgraph "Backend Coverage"
        CPU_BACKEND["CPU Backend"]
        WEBGL_BACKEND["WebGL Backend"] 
        WEBGPU_BACKEND["WebGPU Backend"]
        WASM_BACKEND["WASM Backend"]
    end
    
    UNIT --> KARMA
    INTEGRATION --> KARMA
    PERFORMANCE --> KARMA
    GOLDEN --> KARMA
    
    KARMA --> BROWSERSTACK
    KARMA --> JASMINE
    BAZEL --> KARMA
    
    BROWSERSTACK --> BROWSERS
    KARMA --> NODEJS
    KARMA --> WEBWORKERS
    
    BROWSERS --> CPU_BACKEND
    BROWSERS --> WEBGL_BACKEND
    BROWSERS --> WEBGPU_BACKEND
    BROWSERS --> WASM_BACKEND
```

**Testing Infrastructure Components**

The infrastructure utilizes `tfjs_web_test` Bazel rules [tools/tfjs_web_test.bzl:117-189]() to orchestrate tests across a variety of browsers defined in the `CUSTOM_LAUNCHERS` map [tools/karma_template.conf.js:30-153]().

Sources: [tools/karma_template.conf.js:1-232](), [tools/tfjs_web_test.bzl:1-189]()

## Browser Testing with Karma

The browser testing infrastructure uses Karma as the test runner with extensive BrowserStack integration for cross-browser compatibility testing.

```mermaid
graph TB
    subgraph "Karma Configuration System"
        TEMPLATE["karma_template.conf.js<br/>Base configuration"]
        BAZEL_RULE["tfjs_web_test<br/>Bazel rule"]
        CONFIG_GEN["_make_karma_config<br/>Dynamic generation"]
    end
    
    subgraph "Browser Matrix"
        MAC_CHROME["bs_chrome_mac<br/>Chrome on macOS"]
        MAC_FIREFOX["bs_firefox_mac<br/>Firefox on macOS"] 
        MAC_SAFARI["bs_safari_mac<br/>Safari on macOS"]
        IOS["bs_ios_12, bs_ios_17<br/>iPhone testing"]
        ANDROID["bs_android_10<br/>Pixel 4 XL"]
        WIN_CHROME["win_10_chrome<br/>Windows Chrome"]
        LOCAL["chrome_no_sandbox<br/>Local development"]
    end
    
    subgraph "Test Execution"
        BROWSERSTACK_SERVICE["BrowserStack Service"]
        LOCAL_CHROME["Local Chrome"]
        WEBGPU_FLAGS["WebGPU Feature Flags"]
    end
    
    TEMPLATE --> CONFIG_GEN
    BAZEL_RULE --> CONFIG_GEN
    CONFIG_GEN --> MAC_CHROME
    CONFIG_GEN --> MAC_FIREFOX
    CONFIG_GEN --> MAC_SAFARI
    CONFIG_GEN --> IOS
    CONFIG_GEN --> ANDROID
    CONFIG_GEN --> WIN_CHROME
    CONFIG_GEN --> LOCAL
    
    MAC_CHROME --> BROWSERSTACK_SERVICE
    MAC_FIREFOX --> BROWSERSTACK_SERVICE
    MAC_SAFARI --> BROWSERSTACK_SERVICE
    IOS --> BROWSERSTACK_SERVICE
    ANDROID --> BROWSERSTACK_SERVICE
    WIN_CHROME --> BROWSERSTACK_SERVICE
    LOCAL --> LOCAL_CHROME
    
    BROWSERSTACK_SERVICE --> WEBGPU_FLAGS
    LOCAL_CHROME --> WEBGPU_FLAGS
```

**Browser Configuration Details**

The system supports a wide range of launchers, including specialized ones for WebGPU:
- **WebGPU Testing**: Configured via `chrome_webgpu_linux` [tools/karma_template.conf.js:122-130]() and `bs_chrome_mac_webgpu` [tools/karma_template.conf.js:91-105](), utilizing flags like `--enable-unsafe-webgpu`.
- **Mobile Support**: Includes `bs_ios_17` (iPhone 15 Pro Max) [tools/karma_template.conf.js:66-72]() and `bs_android_10` (Google Pixel 4 XL) [tools/karma_template.conf.js:73-79]().
- **Bazel Integration**: The `tfjs_web_test` macro [tools/tfjs_web_test.bzl:117-160]() handles the creation of individual test targets for each browser in the matrix.

For details, see [Testing Infrastructure](#7.1).

Sources: [tools/karma_template.conf.js:30-153](), [tools/tfjs_web_test.bzl:117-189](), [tfjs-backend-webgl/BUILD.bazel:99-125]()

## Performance Benchmarking

The benchmarking system provides performance measurement and regression detection across different backends and platforms, using both local and remote (BrowserStack) environments.

**Benchmarking Utility Architecture**

```mermaid
graph TD
    subgraph "Code Entity Space"
        GEN_IN["generateInput()"]
        GEN_DEF["generateInputFromDef()"]
        TIME_INF["timeInference()"]
        PROF_INF["profileInference()"]
        PRED_FN["getPredictFnForModel()"]
    end

    subgraph "Natural Language Space"
        INPUT["Random Data Generation"]
        TIMING["Execution Latency Timing"]
        MEM["Memory Profiling"]
        WRAPPER["Model Inference Wrapper"]
    end

    GEN_IN -- "implements" --> INPUT
    GEN_DEF -- "implements" --> INPUT
    TIME_INF -- "implements" --> TIMING
    PROF_INF -- "implements" --> MEM
    PRED_FN -- "implements" --> WRAPPER
```

**Benchmarking Components**

The infrastructure provides tools to measure inference speed and memory consumption:
- **Local Benchmarking**: A web-based UI [e2e/benchmarks/local-benchmark/index.html:28-89]() allows manual performance and correctness testing with tunable environment flags [e2e/benchmarks/local-benchmark/index.js:18-60]().
- **Automated Benchmarking**: The `benchmark_util.js` file provides functions like `timeModelInference` [e2e/benchmarks/benchmark_util.js:176-200]() and `profileInference` [e2e/benchmarks/benchmark_util.js:254-280]() to programmatically capture metrics.
- **Model Coverage**: Standard models like `MobileNetV3` and `HandPoseDetector` are pre-configured for benchmarking [e2e/benchmarks/model_config.js:98-157]().
- **BrowserStack Benchmarks**: Automated suites like `benchmark_models.js` [e2e/benchmarks/browserstack-benchmark/benchmark_models.js:113-147]() report results via `console.log` for CI ingestion.

For details, see [Performance Benchmarking](#7.2).

Sources: [e2e/benchmarks/benchmark_util.js:40-300](), [e2e/benchmarks/local-benchmark/index.html:90-205](), [e2e/benchmarks/model_config.js:98-157](), [e2e/benchmarks/browserstack-benchmark/benchmark_models.js:61-111]()

## Operation and Unit Testing

Unit tests are distributed across packages, typically using Jasmine and executed via Karma or Node.js.

- **Core Tests**: `tfjs-core` tests are bundled and executed in both browser [tfjs-core/src/BUILD.bazel:107-124]() and Node.js [tfjs-core/src/BUILD.bazel:148-161]() environments.
- **Backend Tests**: Specific backends like `tfjs-backend-webgl` run extensive operation tests across different WebGL versions and flags (e.g., `WEBGL_PACK`, `WEBGL_CPU_FORWARD`) [tfjs-backend-webgl/BUILD.bazel:153-247]().
- **Layers Tests**: Validates neural network layers with specific seeds for reproducibility [tfjs-layers/BUILD.bazel:47-71]().

Sources: [tfjs-core/BUILD.bazel:107-184](), [tfjs-backend-webgl/BUILD.bazel:99-247](), [tfjs-layers/BUILD.bazel:47-96]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tfjs-nightly-release-and-publish-test.yml](.github/workflows/tfjs-nightly-release-and-publish-test.yml)
- [.github/workflows/tfjs-release-branch-publish-test.yml](.github/workflows/tfjs-release-branch-publish-test.yml)
- [e2e/README.md](e2e/README.md)
- [e2e/custom_module/blazeface/yarn.lock](e2e/custom_module/blazeface/yarn.lock)
- [e2e/custom_module/dense_model/package.json](e2e/custom_module/dense_model/package.json)
- [e2e/custom_module/dense_model/webpack.config.js](e2e/custom_module/dense_model/webpack.config.js)
- [e2e/custom_module/dense_model/yarn.lock](e2e/custom_module/dense_model/yarn.lock)
- [e2e/custom_module/universal_sentence_encoder/package.json](e2e/custom_module/universal_sentence_encoder/package.json)
- [e2e/custom_module/universal_sentence_encoder/webpack.config.js](e2e/custom_module/universal_sentence_encoder/webpack.config.js)
- [e2e/custom_module/universal_sentence_encoder/yarn.lock](e2e/custom_module/universal_sentence_encoder/yarn.lock)
- [e2e/integration_tests/backends_test.ts](e2e/integration_tests/backends_test.ts)
- [e2e/integration_tests/constants.ts](e2e/integration_tests/constants.ts)
- [e2e/integration_tests/convert_predict.py](e2e/integration_tests/convert_predict.py)
- [e2e/integration_tests/convert_predict.ts](e2e/integration_tests/convert_predict.ts)
- [e2e/integration_tests/cpu_forwarding_test.ts](e2e/integration_tests/cpu_forwarding_test.ts)
- [e2e/integration_tests/create_save_predict.py](e2e/integration_tests/create_save_predict.py)
- [e2e/integration_tests/create_save_predict.ts](e2e/integration_tests/create_save_predict.ts)
- [e2e/integration_tests/grad_layers_test.ts](e2e/integration_tests/grad_layers_test.ts)
- [e2e/integration_tests/graph_model_golden_tests.ts](e2e/integration_tests/graph_model_golden_tests.ts)
- [e2e/integration_tests/load_predict_data/graph_model/model_new.json](e2e/integration_tests/load_predict_data/graph_model/model_new.json)
- [e2e/integration_tests/load_predict_test.ts](e2e/integration_tests/load_predict_test.ts)
- [e2e/integration_tests/memory_leak_test.ts](e2e/integration_tests/memory_leak_test.ts)
- [e2e/integration_tests/metadata.ts](e2e/integration_tests/metadata.ts)
- [e2e/integration_tests/requirements-dev.txt](e2e/integration_tests/requirements-dev.txt)
- [e2e/integration_tests/requirements-stable.txt](e2e/integration_tests/requirements-stable.txt)
- [e2e/integration_tests/setup_test.ts](e2e/integration_tests/setup_test.ts)
- [e2e/karma.conf.js](e2e/karma.conf.js)
- [e2e/package.json](e2e/package.json)
- [e2e/script_tag_tests/tfjs-core-cpu/karma.conf.js](e2e/script_tag_tests/tfjs-core-cpu/karma.conf.js)
- [e2e/script_tag_tests/tfjs/karma.conf.js](e2e/script_tag_tests/tfjs/karma.conf.js)
- [e2e/scripts/create-python-models.sh](e2e/scripts/create-python-models.sh)
- [e2e/scripts/run-custom-builds.sh](e2e/scripts/run-custom-builds.sh)
- [e2e/scripts/setup-py-env.sh](e2e/scripts/setup-py-env.sh)
- [e2e/scripts/test-ci.sh](e2e/scripts/test-ci.sh)
- [e2e/scripts/test.sh](e2e/scripts/test.sh)
- [e2e/webpack_test/app.js](e2e/webpack_test/app.js)
- [e2e/webpack_test/package.json](e2e/webpack_test/package.json)
- [e2e/webpack_test/webpack.config.js](e2e/webpack_test/webpack.config.js)
- [e2e/webpack_test/yarn.lock](e2e/webpack_test/yarn.lock)
- [e2e/yarn.lock](e2e/yarn.lock)
- [tfjs-automl/scripts/test-ci.sh](tfjs-automl/scripts/test-ci.sh)
- [tfjs-backend-wasm/BUILD.bazel](tfjs-backend-wasm/BUILD.bazel)
- [tfjs-backend-webgl/BUILD.bazel](tfjs-backend-webgl/BUILD.bazel)
- [tfjs-core/BUILD.bazel](tfjs-core/BUILD.bazel)
- [tfjs-core/src/BUILD.bazel](tfjs-core/src/BUILD.bazel)
- [tfjs-layers/BUILD.bazel](tfjs-layers/BUILD.bazel)
- [tfjs-tfdf/BUILD.bazel](tfjs-tfdf/BUILD.bazel)
- [tfjs-tflite/src/BUILD.bazel](tfjs-tflite/src/BUILD.bazel)
- [tfjs-vis/scripts/test-ci.sh](tfjs-vis/scripts/test-ci.sh)
- [tfjs/scripts/test-ci.sh](tfjs/scripts/test-ci.sh)
- [tools/karma_template.conf.js](tools/karma_template.conf.js)
- [tools/tfjs_web_test.bzl](tools/tfjs_web_test.bzl)

</details>



## Purpose and Scope

This document covers the testing infrastructure used across the TensorFlow.js monorepo, including browser testing via Karma, cross-platform testing through BrowserStack, Node.js testing, and CI/CD integration through Bazel. The infrastructure supports unit tests, integration tests, and end-to-end tests across multiple backends and browser environments.

For information about performance benchmarking systems, see [Performance Benchmarking](#7.2). For build system details, see [Build and Release System](#6).

## Testing Architecture Overview

The TensorFlow.js testing infrastructure is built on several key components that work together to provide comprehensive test coverage across platforms and environments.

```mermaid
graph TB
    subgraph "Test Types"
        UT["Unit Tests"]
        IT["Integration Tests"] 
        E2E["E2E Tests"]
        PERF["Performance Tests"]
    end
    
    subgraph "Test Runners"
        KARMA["Karma Test Runner"]
        BAZEL["Bazel Test Rules"]
        NODEJS["Node.js Test Runner"]
        JASMINE["Jasmine Framework"]
    end
    
    subgraph "Execution Environments"
        LOCAL["Local Development"]
        BS["BrowserStack"]
        CI["CI/CD Pipeline"]
        CHROME["Chrome/Chromium"]
    end
    
    subgraph "Browser Matrix"
        CHROME_MAC["Chrome macOS"]
        FF_MAC["Firefox macOS"] 
        SAFARI["Safari macOS"]
        IOS["iOS Safari"]
        ANDROID["Android Chrome"]
        WIN_CHROME["Windows Chrome"]
    end
    
    UT --> KARMA
    IT --> KARMA
    E2E --> KARMA
    PERF --> KARMA
    
    KARMA --> BAZEL
    NODEJS --> BAZEL
    JASMINE --> KARMA
    
    BAZEL --> LOCAL
    BAZEL --> BS
    BAZEL --> CI
    
    BS --> CHROME_MAC
    BS --> FF_MAC
    BS --> SAFARI
    BS --> IOS
    BS --> ANDROID
    BS --> WIN_CHROME
    
    LOCAL --> CHROME
```

**TensorFlow.js Testing Architecture**

Sources: [tools/karma_template.conf.js:1-232](), [tools/tfjs_web_test.bzl:1-189](), [e2e/karma.conf.js:1-214]()

## Karma Test Runner Configuration

The testing infrastructure centers around Karma as the primary test runner for browser-based tests. The system uses a template-based configuration approach to support multiple test scenarios.

```mermaid
graph LR
    subgraph "Configuration Flow"
        TEMPLATE["karma_template.conf.js"]
        BAZEL_RULE["tfjs_web_test rule"]
        CONFIG_GEN["_make_karma_config"]
        FINAL_CONFIG["Generated karma config"]
    end
    
    subgraph "Template Variables"
        ARGS["TEMPLATE_args"]
        BROWSER["TEMPLATE_browser"] 
        HEADLESS["TEMPLATE_headless"]
        SEED["TEMPLATE_jasmine_seed"]
        RANDOM["TEMPLATE_jasmine_random"]
    end
    
    subgraph "Browser Launchers"
        CHROME_HL["ChromeHeadless"]
        CHROME_REG["Chrome"]
        BS_LAUNCHERS["BrowserStack Launchers"]
        CUSTOM["Custom Launchers"]
    end
    
    TEMPLATE --> CONFIG_GEN
    BAZEL_RULE --> CONFIG_GEN
    CONFIG_GEN --> FINAL_CONFIG
    
    ARGS --> CONFIG_GEN
    BROWSER --> CONFIG_GEN
    HEADLESS --> CONFIG_GEN
    SEED --> CONFIG_GEN
    RANDOM --> CONFIG_GEN
    
    FINAL_CONFIG --> CHROME_HL
    FINAL_CONFIG --> CHROME_REG
    FINAL_CONFIG --> BS_LAUNCHERS
    FINAL_CONFIG --> CUSTOM
```

**Karma Configuration Generation Flow**

The `tools/karma_template.conf.js` file defines a template configuration that supports both local development and BrowserStack execution [tools/karma_template.conf.js:155-232](). Key configuration elements include:

- **Browser Selection**: Automatic selection between `Chrome` and `ChromeHeadless` based on the `TEMPLATE_headless` flag [tools/karma_template.conf.js:28-28]().
- **BrowserStack Integration**: Conditional configuration for cloud testing requiring `BROWSERSTACK_USERNAME` and `BROWSERSTACK_KEY` environment variables [tools/karma_template.conf.js:169-186]().
- **Custom Launchers**: Pre-configured browser environments such as `bs_chrome_mac`, `bs_ios_17`, and `chrome_webgpu` [tools/karma_template.conf.js:30-153]().
- **Test Filtering**: Support for test filtering via grep patterns passed through `TEMPLATE_args` [tools/karma_template.conf.js:225-230]().

Sources: [tools/karma_template.conf.js:26-232](), [tools/tfjs_web_test.bzl:54-115]()

## Bazel Test Integration

The testing infrastructure is deeply integrated with Bazel through the `tfjs_web_test` macro, which generates multiple test targets for different browser configurations.

```mermaid
graph TB
    subgraph "Bazel Test Rules"
        TFJS_WEB_TEST["tfjs_web_test macro"]
        KARMA_WEB_TEST["karma_web_test rule"]
        MAKE_CONFIG["_make_karma_config rule"]
        NODEJS_TEST["nodejs_test rule"]
    end
    
    subgraph "Generated Targets"
        LOCAL_TARGET["Local test target"]
        BS_TARGETS["BrowserStack targets"]
        PRESUBMIT["Presubmit targets"]
        NIGHTLY["Nightly targets"]
    end
    
    subgraph "Configuration Options"
        BROWSERS["browsers list"]
        PRESUBMIT_BROWSERS["presubmit_browsers"]
        ARGS["test arguments"]
        SEED["test seed"]
        SIZE["test size"]
        TIMEOUT["test timeout"]
    end
    
    TFJS_WEB_TEST --> KARMA_WEB_TEST
    TFJS_WEB_TEST --> MAKE_CONFIG
    MAKE_CONFIG --> LOCAL_TARGET
    
    BROWSERS --> BS_TARGETS
    PRESUBMIT_BROWSERS --> PRESUBMIT
    
    BS_TARGETS --> NIGHTLY
    PRESUBMIT --> PRESUBMIT
    
    ARGS --> MAKE_CONFIG
    SEED --> MAKE_CONFIG
    SIZE --> KARMA_WEB_TEST
    TIMEOUT --> KARMA_WEB_TEST
```

**Bazel Test Rule Architecture**

The `tfjs_web_test` macro [tools/tfjs_web_test.bzl:117-189]() creates multiple test targets:
- A local test target using `karma_web_test` [tools/tfjs_web_test.bzl:151-160]().
- Individual BrowserStack targets for each browser in the `browsers` list [tools/tfjs_web_test.bzl:163-188]().
- Targets tagged with `ci` or `nightly` based on the `presubmit_browsers` configuration [tools/tfjs_web_test.bzl:173-178]().

Key features include:
- **Flag Support**: `grep_flag` [tools/tfjs_web_test.bzl:38-41]() and `headless_flag` [tools/tfjs_web_test.bzl:49-52]() allow dynamic configuration via command line.
- **Dependency Management**: `PEER_DEPS` ensures standard Karma plugins like `karma-jasmine` and `karma-sourcemap-loader` are available [tools/tfjs_web_test.bzl:18-30]().

Sources: [tools/tfjs_web_test.bzl:1-189](), [tfjs-core/BUILD.bazel:107-124]()

## BrowserStack Integration

The testing infrastructure provides comprehensive cross-browser and cross-platform testing through BrowserStack integration.

| Launcher Name | Browser | OS / Device | Version |
| :--- | :--- | :--- | :--- |
| `bs_chrome_mac` | Chrome | OS X High Sierra | latest |
| `bs_firefox_mac` | Firefox | OS X High Sierra | 90 |
| `bs_safari_mac` | Safari | OS X Mojave | latest |
| `bs_ios_17` | Safari | iPhone 15 Pro Max | iOS 17 |
| `bs_android_10` | Chrome | Google Pixel 4 XL | Android 10.0 |
| `win_10_chrome` | Chrome | Windows 10 | 104.0 |

**BrowserStack Launcher Matrix** [tools/karma_template.conf.js:30-90]()

Special configurations for backends:
- **WebGPU**: `bs_chrome_mac_webgpu` uses `--enable-unsafe-webgpu` and `--use-webgpu-adapter=swiftshader` [tools/karma_template.conf.js:91-105]().
- **WebGL**: Tests for `webgl2` and `webgl1` environments are partitioned using `args` in `tfjs_web_test` [tfjs-backend-webgl/BUILD.bazel:99-151]().
- **Safari Reliability**: For Safari/iOS, `extraConfig.hostname` is set to `bs-local.com` to prevent connection flakiness [tools/karma_template.conf.js:187-194]().

Sources: [tools/karma_template.conf.js:18-203](), [e2e/karma.conf.js:115-209](), [tfjs-backend-webgl/BUILD.bazel:99-151]()

## Integration and End-to-End Testing

The `e2e` directory contains comprehensive integration tests, including model conversion and cross-backend validation.

### Convert and Predict Suite
The `e2e/integration_tests/convert_predict.py` script facilitates the "Convert->Predict" suite by:
1. Creating SavedModels using TensorFlow [e2e/integration_tests/convert_predict.py:132-203]().
2. Converting them to TF.js GraphModel format via `tensorflowjs_converter` [e2e/integration_tests/convert_predict.py:120-130]().
3. Serializing inputs and expected outputs to JSON for validation in the browser [e2e/integration_tests/convert_predict.py:69-116]().

### CI Pipeline for E2E
The CI script `e2e/scripts/test-ci.sh` executes the full suite:
- Runs custom builds and creates Python models [e2e/scripts/test-ci.sh:20-21]().
- Starts Karma with specific tags: `#SMOKE`, `#REGRESSION`, and `#GOLDEN` [e2e/scripts/test-ci.sh:23-26]().
- Validates webpack bundling in `webpack_test` [e2e/scripts/test-ci.sh:34-35]().

Sources: [e2e/integration_tests/convert_predict.py:1-203](), [e2e/scripts/test-ci.sh:1-35](), [e2e/karma.conf.js:1-214]()

## Node.js Testing Infrastructure

In addition to browser tests, the system uses `nodejs_test` for environment-specific validation.

- **Snippet Testing**: `test_snippets_test` validates code examples in documentation for `tfjs-core` [tfjs-core/BUILD.bazel:128-146]() and `tfjs-layers` [tfjs-layers/BUILD.bazel:32-45]().
- **Core Node Tests**: `tfjs-core_node_test` runs core logic specifically in the Node.js environment [tfjs-core/BUILD.bazel:149-161]().
- **Async Backends**: `tfjs-core_async_backends_test` validates backend initialization logic [tfjs-core/BUILD.bazel:164-172]().

Sources: [tfjs-core/BUILD.bazel:128-185](), [tfjs-layers/BUILD.bazel:32-45]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/benchmarks/SpecRunner.html](e2e/benchmarks/SpecRunner.html)
- [e2e/benchmarks/benchmark_util.js](e2e/benchmarks/benchmark_util.js)
- [e2e/benchmarks/benchmark_util_test.js](e2e/benchmarks/benchmark_util_test.js)
- [e2e/benchmarks/browserstack-benchmark/README.md](e2e/benchmarks/browserstack-benchmark/README.md)
- [e2e/benchmarks/browserstack-benchmark/SpecRunner.html](e2e/benchmarks/browserstack-benchmark/SpecRunner.html)
- [e2e/benchmarks/browserstack-benchmark/app.js](e2e/benchmarks/browserstack-benchmark/app.js)
- [e2e/benchmarks/browserstack-benchmark/app_node_test.js](e2e/benchmarks/browserstack-benchmark/app_node_test.js)
- [e2e/benchmarks/browserstack-benchmark/app_test.js](e2e/benchmarks/browserstack-benchmark/app_test.js)
- [e2e/benchmarks/browserstack-benchmark/benchmark_models.js](e2e/benchmarks/browserstack-benchmark/benchmark_models.js)
- [e2e/benchmarks/browserstack-benchmark/benchmark_results.html](e2e/benchmarks/browserstack-benchmark/benchmark_results.html)
- [e2e/benchmarks/browserstack-benchmark/browser_list.json](e2e/benchmarks/browserstack-benchmark/browser_list.json)
- [e2e/benchmarks/browserstack-benchmark/cloudbuild.yml](e2e/benchmarks/browserstack-benchmark/cloudbuild.yml)
- [e2e/benchmarks/browserstack-benchmark/firestore.js](e2e/benchmarks/browserstack-benchmark/firestore.js)
- [e2e/benchmarks/browserstack-benchmark/firestore_test_value.json](e2e/benchmarks/browserstack-benchmark/firestore_test_value.json)
- [e2e/benchmarks/browserstack-benchmark/index.html](e2e/benchmarks/browserstack-benchmark/index.html)
- [e2e/benchmarks/browserstack-benchmark/index.js](e2e/benchmarks/browserstack-benchmark/index.js)
- [e2e/benchmarks/browserstack-benchmark/index_test.js](e2e/benchmarks/browserstack-benchmark/index_test.js)
- [e2e/benchmarks/browserstack-benchmark/karma.conf.js](e2e/benchmarks/browserstack-benchmark/karma.conf.js)
- [e2e/benchmarks/browserstack-benchmark/main.css](e2e/benchmarks/browserstack-benchmark/main.css)
- [e2e/benchmarks/browserstack-benchmark/package.json](e2e/benchmarks/browserstack-benchmark/package.json)
- [e2e/benchmarks/browserstack-benchmark/preconfigured_browser.json](e2e/benchmarks/browserstack-benchmark/preconfigured_browser.json)
- [e2e/benchmarks/browserstack-benchmark/promise_queue.js](e2e/benchmarks/browserstack-benchmark/promise_queue.js)
- [e2e/benchmarks/browserstack-benchmark/test_config.json](e2e/benchmarks/browserstack-benchmark/test_config.json)
- [e2e/benchmarks/browserstack-benchmark/yarn.lock](e2e/benchmarks/browserstack-benchmark/yarn.lock)
- [e2e/benchmarks/local-benchmark/README.md](e2e/benchmarks/local-benchmark/README.md)
- [e2e/benchmarks/local-benchmark/SpecRunner.html](e2e/benchmarks/local-benchmark/SpecRunner.html)
- [e2e/benchmarks/local-benchmark/dump.js](e2e/benchmarks/local-benchmark/dump.js)
- [e2e/benchmarks/local-benchmark/index.html](e2e/benchmarks/local-benchmark/index.html)
- [e2e/benchmarks/local-benchmark/index.js](e2e/benchmarks/local-benchmark/index.js)
- [e2e/benchmarks/local-benchmark/index_test.js](e2e/benchmarks/local-benchmark/index_test.js)
- [e2e/benchmarks/local-benchmark/loader.js](e2e/benchmarks/local-benchmark/loader.js)
- [e2e/benchmarks/local-benchmark/main.css](e2e/benchmarks/local-benchmark/main.css)
- [e2e/benchmarks/local-benchmark/tflite_worker.js](e2e/benchmarks/local-benchmark/tflite_worker.js)
- [e2e/benchmarks/local-benchmark/util.js](e2e/benchmarks/local-benchmark/util.js)
- [e2e/benchmarks/model_config.js](e2e/benchmarks/model_config.js)
- [scripts/graph_utils.ts](scripts/graph_utils.ts)
- [tfjs-converter/src/flags.ts](tfjs-converter/src/flags.ts)
- [tfjs-converter/src/index.ts](tfjs-converter/src/index.ts)

</details>



The TensorFlow.js performance benchmarking system provides comprehensive tools for measuring model inference performance across different platforms, backends, and devices. This system enables performance testing of TensorFlow.js models in local environments and across cloud-hosted browser instances.

For information about testing infrastructure and test execution, see [Testing Infrastructure](#7.1). For details about the build and release system that supports benchmarking, see [Build and Release System](#6).

## Overview

The benchmarking system consists of two primary components:

1.  **Local Benchmark Tool** - Interactive browser-based tool for local performance testing with detailed configuration options [e2e/benchmarks/local-benchmark/index.html:16-30]().
2.  **BrowserStack Benchmark System** - Automated multi-device testing infrastructure using cloud browsers [e2e/benchmarks/browserstack-benchmark/README.md:5-18]().

Both systems share common benchmarking utilities and model configurations, providing consistent measurement methodologies across different testing scenarios [e2e/benchmarks/benchmark_util.js:18-21]().

## Architecture

The benchmarking architecture follows a modular design with shared utilities and platform-specific execution environments.

### System Architecture Overview

```mermaid
graph TB
    subgraph "Benchmark Systems"
        LOCAL["Local Benchmark<br/>e2e/benchmarks/local-benchmark/"]
        BS["BrowserStack Benchmark<br/>e2e/benchmarks/browserstack-benchmark/"]
    end
    
    subgraph "Shared Components"
        UTIL["benchmark_util.js<br/>Core timing & profiling"]
        CONFIG["model_config.js<br/>Model definitions"]
        MODELS["benchmarks object<br/>Model configurations"]
    end
    
    subgraph "Execution Environment"
        BROWSER["Browser Runtime"]
        KARMA["Karma Test Runner"]
        NODEJS["Node.js Server"]
    end
    
    LOCAL --> UTIL
    LOCAL --> CONFIG
    BS --> UTIL
    BS --> CONFIG
    
    UTIL --> MODELS
    CONFIG --> MODELS
    
    LOCAL --> BROWSER
    BS --> KARMA
    BS --> NODEJS
    
    style UTIL fill:#f9f9f9
    style CONFIG fill:#f9f9f9
```

Sources: [e2e/benchmarks/local-benchmark/index.html:21-23](), [e2e/benchmarks/browserstack-benchmark/app.js:18-33](), [e2e/benchmarks/benchmark_util.js:1-21](), [e2e/benchmarks/model_config.js:98-114]()

### Benchmarking Workflow

```mermaid
graph TD
    START["Start Benchmark"]
    SETUP["Setup Environment<br/>setEnvFlags()"]
    LOAD["Load Model<br/>benchmark.load()"]
    INPUT["Generate Input<br/>generateInput()"]
    
    subgraph "Performance Measurement"
        TIME["Time Inference<br/>timeInference()"]
        PROFILE["Profile Memory<br/>profileInference()"]
        KERNELS["Kernel Analysis<br/>aggregateKernelTime()"]
    end
    
    COLLECT["Collect Results"]
    OUTPUT["Output Metrics"]
    
    START --> SETUP
    SETUP --> LOAD
    LOAD --> INPUT
    INPUT --> TIME
    TIME --> PROFILE
    PROFILE --> KERNELS
    KERNELS --> COLLECT
    COLLECT --> OUTPUT
    
    style TIME fill:#e1f5fe
    style PROFILE fill:#f3e5f5
    style KERNELS fill:#fff3e0
```

Sources: [e2e/benchmarks/benchmark_util.js:246-286](), [e2e/benchmarks/benchmark_util.js:465-510](), [e2e/benchmarks/benchmark_util.js:519-534](), [e2e/benchmarks/local-benchmark/index.js:181-182]()

## Core Benchmarking Utilities

The `benchmark_util.js` file provides the fundamental measurement functions used across both benchmarking systems.

### Timing Functions

| Function | Purpose | Returns |
| :--- | :--- | :--- |
| `timeInference(predict, numRuns)` | Measures inference execution time | `{times, averageTime, minTime, maxTime}` [e2e/benchmarks/benchmark_util.js:246-286]() |
| `timeModelInference(model, input, numRuns)` | Times specific model/input combinations | Time statistics object [e2e/benchmarks/benchmark_util.js:210-213]() |
| `timeFirstInference(predict, parallelCompile)` | Measures first inference with compilation | Single timing value [e2e/benchmarks/benchmark_util.js:310-343]() |

### Profiling Functions

| Function | Purpose | Returns |
| :--- | :--- | :--- |
| `profileInference(predict, isTflite, numProfiles)` | Profiles memory usage and kernels | `{newBytes, peakBytes, kernels}` [e2e/benchmarks/benchmark_util.js:465-510]() |
| `profileModelInference(model, input, numProfiles)` | Model-specific profiling wrapper | Profile information object [e2e/benchmarks/benchmark_util.js:429-432]() |
| `aggregateKernelTime(kernels)` | Aggregates kernel execution times by name | Sorted kernel time array [e2e/benchmarks/benchmark_util.js:519-534]() |

### Input Generation

The system provides flexible input generation for different model types:

*   `generateInput(model)`: Automatically generates random input based on `model.inputs` definitions [e2e/benchmarks/benchmark_util.js:40-65]().
*   `generateInputFromDef(inputDefs, isForGraphModel)`: Generates input from custom definitions, supporting `float32`, `int32`, and `string` dtypes [e2e/benchmarks/benchmark_util.js:80-142]().
*   `getPredictFnForModel(model, input)`: Wraps `model.predict` (Layers) or `model.execute`/`executeAsync` (Graph) into a consistent interface [e2e/benchmarks/benchmark_util.js:152-174]().

## Local Benchmark System

The local benchmark tool provides an interactive web interface for detailed performance analysis with extensive configuration options.

### Interface Components

```mermaid
graph TB
    subgraph "UI Components"
        GUI["lil-gui Interface"]
        MODELS["Model Selection"]
        BACKENDS["Backend Configuration"] 
        FLAGS["Environment Flags"]
        PARAMS["Benchmark Parameters"]
    end
    
    subgraph "Execution Flow"
        LOAD_MODEL["loadModelAndRecordTime()"]
        WARMUP["warmUp()"]
        MEASURE["measureAveragePredictTime()"]
        PROFILE_MEM["profileMemoryAndKernelTime()"]
    end
    
    subgraph "Results Display"
        TABLES["Performance Tables"]
        CHARTS["Trendline Charts<br/>populateTrendline()"]
        KERNELS["Kernel Analysis"]
    end
    
    GUI --> MODELS
    GUI --> BACKENDS
    GUI --> FLAGS
    GUI --> PARAMS
    
    PARAMS --> LOAD_MODEL
    LOAD_MODEL --> WARMUP
    WARMUP --> MEASURE
    MEASURE --> PROFILE_MEM
    
    MEASURE --> TABLES
    MEASURE --> CHARTS
    PROFILE_MEM --> KERNELS
    
    style LOAD_MODEL fill:#e8f5e8
    style MEASURE fill:#fff3e0
    style PROFILE_MEM fill:#f3e5f5
```

Sources: [e2e/benchmarks/local-benchmark/index.html:123-134](), [e2e/benchmarks/local-benchmark/index.html:193-204](), [e2e/benchmarks/local-benchmark/index.html:31-89]()

### Environment Flag Management

The local benchmark system provides sophisticated environment flag tuning through the `BACKEND_FLAGS_MAP` configuration [e2e/benchmarks/local-benchmark/index.js:18-40]():

```javascript
// e2e/benchmarks/local-benchmark/index.js:27-33
webgl: [
  'WEBGL_VERSION', 'WEBGL_CPU_FORWARD', 'WEBGL_PACK',
  'WEBGL_FORCE_F16_TEXTURES', 'WEBGL_RENDER_FLOAT32_CAPABLE',
  'WEBGL_FLUSH_THRESHOLD', 'WEBGL_PACK_DEPTHWISECONV',
  'CHECK_COMPUTATION_FOR_ERRORS', 'WEBGL_USE_SHAPES_UNIFORMS',
  'KEEP_INTERMEDIATE_TENSORS'
]
```

Tunable flags are dynamically added to the GUI based on the selected backend using `showBackendFlagSettingsAndReturnTunableFlagControllers` [e2e/benchmarks/local-benchmark/index.js:109-174]().

## BrowserStack Benchmark System

The BrowserStack system enables automated benchmarking across multiple devices and browsers using a distributed testing infrastructure [e2e/benchmarks/browserstack-benchmark/README.md:5-18]().

### Server Architecture

```mermaid
graph TB
    subgraph "Node.js Server (app.js)"
        HTTP["HTTP Server<br/>port 8001"]
        SOCKET["Socket.IO<br/>Real-time communication"]
        SCHEDULER["Promise Queue<br/>Benchmark scheduling"]
    end
    
    subgraph "Test Execution"
        KARMA["Karma Runner<br/>karma.conf.js"]
        JASMINE["Jasmine Specs<br/>benchmark_models.js"]
        BROWSERS["BrowserStack Browsers<br/>browsers.json"]
    end
    
    subgraph "Result Processing"
        FIRESTORE["Firestore Storage<br/>firestore.js"]
        JSON["JSON Output<br/>JSONStream"]
        HTML["HTML Results<br/>benchmark_results.html"]
    end
    
    HTTP --> SOCKET
    SOCKET --> SCHEDULER
    SCHEDULER --> KARMA
    
    KARMA --> JASMINE
    KARMA --> BROWSERS
    
    JASMINE --> FIRESTORE
    JASMINE --> JSON
    JASMINE --> HTML
    
    style SCHEDULER fill:#e1f5fe
    style KARMA fill:#f3e5f5
    style FIRESTORE fill:#fff3e0
```

Sources: [e2e/benchmarks/browserstack-benchmark/app.js:53-80](), [e2e/benchmarks/browserstack-benchmark/app.js:185-195](), [e2e/benchmarks/browserstack-benchmark/karma.conf.js:24-46]()

### Benchmark Execution Flow

The system manages parallel execution using a `PromiseQueue` to avoid overloading BrowserStack workers [e2e/benchmarks/browserstack-benchmark/app.js:185-221]().

```mermaid
graph TD
    CONFIG["Setup Configuration<br/>setupBenchmarkEnv()"]
    QUEUE["Promise Queue<br/>PromiseQueue(maxBenchmarks)"]
    
    subgraph "Per-Device Execution"
        EXEC["Execute Benchmark<br/>getOneBenchmarkResult()"]
        RETRY["Retry Logic<br/>maxTries"]
    end
    
    COLLECT["Collect Results<br/>Promise.all()"]
    STORE["Store Results<br/>addResultToFirestore()"]
    
    CONFIG --> QUEUE
    QUEUE --> EXEC
    EXEC --> RETRY
    RETRY --> COLLECT
    COLLECT --> STORE
    
    RETRY --> EXEC
    
    style RETRY fill:#f3e5f5
    style COLLECT fill:#e8f5e8
```

Sources: [e2e/benchmarks/browserstack-benchmark/app.js:88-106](), [e2e/benchmarks/browserstack-benchmark/app.js:185-221](), [e2e/benchmarks/browserstack-benchmark/firestore.js:26-31]()

## Model Configuration System

The `model_config.js` file defines the central registry of benchmarkable models with standardized interfaces [e2e/benchmarks/model_config.js:98-157]().

### Model Registry Structure

```mermaid
graph LR
    subgraph "benchmarks Object"
        MODEL1["MobileNetV3"]
        MODEL2["MobileNetV2"] 
        MODEL3["HandPoseDetector"]
        CUSTOM["custom"]
    end
    
    subgraph "Model Interface"
        LOAD["load(inputSize, architecture)"]
        PREDICT["predictFunc()"]
        TFLITE["loadTflite(enableProfiling)"]
        TYPE["type: 'GraphModel'|'LayersModel'"]
    end
    
    MODEL1 --> LOAD
    MODEL1 --> PREDICT
    MODEL1 --> TFLITE
    MODEL1 --> TYPE
    
    MODEL2 --> LOAD
    MODEL2 --> PREDICT
    MODEL2 --> TYPE
    
    CUSTOM --> LOAD
    CUSTOM --> PREDICT
    
    style LOAD fill:#e8f5e8
    style PREDICT fill:#f3e5f5
    style TFLITE fill:#fff3e0
```

Sources: [e2e/benchmarks/model_config.js:98-114](), [e2e/benchmarks/model_config.js:115-127](), [e2e/benchmarks/model_config.js:145-157]()

### Supported Models and Categories

| Category | Examples | Features |
| :--- | :--- | :--- |
| **Vision** | `MobileNetV3`, `MobileNetV2` | Multiple architectures (small/large/lite), TFLite support [e2e/benchmarks/model_config.js:99-144]() |
| **Detection** | `HandPoseDetector`, `FaceDetector` | Specific input resolutions, GraphModel type [e2e/benchmarks/model_config.js:145-198]() |
| **NLP** | `UniversalSentenceEncoder`, `MobileBert` | String inputs, dynamic ops [e2e/benchmarks/model_config.js:372-409]() |
| **Custom** | User-defined URL | Supports `tf.loadGraphModel` and `tf.loadLayersModel` [e2e/benchmarks/model_config.js:504-546]() |

## Performance Metrics

The benchmarking system captures a wide range of metrics to diagnose performance bottlenecks.

### Core Metrics

| Metric Type | Data Collected | Code Entity |
| :--- | :--- | :--- |
| **Timing** | Average, Min, Max, and First inference times | `timeInference` [e2e/benchmarks/benchmark_util.js:246-286]() |
| **Memory** | Peak bytes, New bytes, New tensors | `profileInference` [e2e/benchmarks/benchmark_util.js:465-510]() |
| **Kernel** | Execution time per op/kernel | `aggregateKernelTime` [e2e/benchmarks/benchmark_util.js:519-534]() |
| **System** | GPU Renderer, OS, Browser version | `getRendererInfo` [e2e/benchmarks/local-benchmark/util.js:18-35]() |

## Command Line Interface

The BrowserStack system provides a CLI for automated CI/CD integration [e2e/benchmarks/browserstack-benchmark/README.md:45-149]().

### Primary CLI Arguments

| Argument | Description | Example |
| :--- | :--- | :--- |
| `--benchmarks` | Path to a pre-configured JSON suite | `--benchmarks=suite.json` [e2e/benchmarks/browserstack-benchmark/app.js:365-370]() |
| `--cloud` | Blocks local server for GCP compatibility | `--cloud` [e2e/benchmarks/browserstack-benchmark/app.js:386-390]() |
| `--firestore` | Pushes results to Firestore | `--firestore` [e2e/benchmarks/browserstack-benchmark/app.js:391-395]() |
| `--localBuild` | Uses local packages instead of CDN | `--localBuild=core,webgl` [e2e/benchmarks/browserstack-benchmark/app.js:416-421]() |
| `--maxBenchmarks` | Parallel worker limit | `--maxBenchmarks=12` [e2e/benchmarks/browserstack-benchmark/app.js:406-410]() |

Sources: [e2e/benchmarks/browserstack-benchmark/app.js:359-432](), [e2e/benchmarks/browserstack-benchmark/README.md:45-149]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [LICENSE](LICENSE)
- [pull_request_template.md](pull_request_template.md)
- [tfjs-backend-cpu/README.md](tfjs-backend-cpu/README.md)
- [tfjs-backend-webgl/README.md](tfjs-backend-webgl/README.md)
- [tfjs-core/README.md](tfjs-core/README.md)
- [tslint.json](tslint.json)

</details>



This page provides comprehensive guidance for setting up a development environment to contribute to the TensorFlow.js codebase. It covers workspace configuration, build system integration, code formatting standards, and contributor guidelines for working within the monorepo.

## Workspace Overview

TensorFlow.js is managed as a monorepo containing multiple packages, including core APIs, backends, and platform adapters [DEVELOPMENT.md:3-30]().

### Monorepo Packages
The repository is divided into several functional areas:
*   **APIs**: `tfjs-core`, `tfjs-layers`, `tfjs-data`, `tfjs-converter`, `tfjs-vis`, and `tfjs-automl` [DEVELOPMENT.md:5-20]().
*   **Backends/Platforms**: `tfjs-backend-cpu`, `tfjs-backend-webgl`, `tfjs-backend-wasm`, `tfjs-backend-webgpu`, `tfjs-node`, and `tfjs-react-native` [DEVELOPMENT.md:23-29]().

## Setup and Tooling

### Required Tools
*   **Yarn**: Used for dependency management. If adding or removing dependencies, `yarn` must be used to keep `yarn.lock` consistent [DEVELOPMENT.md:31-34]().
*   **Visual Studio Code**: The recommended editor for development [DEVELOPMENT.md:35-37]().
*   **Clang-Format**: Required for auto-formatting code to maintain style consistency [DEVELOPMENT.md:39-42]().

### VS Code Configuration
The repository provides a `.vscode/settings.json` file to standardize the environment across contributors [.vscode/settings.json:1-149]().

| Setting | Value / Purpose |
| :--- | :--- |
| `editor.tabSize` | `2` [.vscode/settings.json:18-18]() |
| `editor.insertSpaces` | `true` [.vscode/settings.json:19-19]() |
| `clang-format.style` | `Google` [.vscode/settings.json:40-40]() |
| `editor.rulers` | `[80]` [.vscode/settings.json:39-39]() |
| `search.exclude` | Excludes `node_modules`, `dist`, `bazel-out`, and `coverage` [.vscode/settings.json:3-16]() |

### Code Formatting Mapping
The environment maps various file extensions to the C++ formatter for consistent Google-style formatting across the project [.vscode/settings.json:46-144]().

```mermaid
graph TD
    subgraph "Editor Actions"
        "OnSave"["editor.formatOnSave: true"]
    end

    subgraph "Language Formatters"
        "TS"["typescript"]
        "JS"["javascript"]
        "CPP"["cpp"]
        "JSON"["json"]
    end

    subgraph "Formatter Engines"
        "ClangF"["xaver.clang-format"]
        "VSJSON"["vscode.json-language-features"]
    end

    "OnSave" --> "TS"
    "OnSave" --> "JS"
    "OnSave" --> "CPP"
    "OnSave" --> "JSON"

    "TS" --> "ClangF"
    "JS" --> "ClangF"
    "CPP" --> "ClangF"
    "JSON" --> "VSJSON"

    style "ClangF" stroke-dasharray: 5 5
```
Sources: [.vscode/settings.json:20-29](), [.vscode/settings.json:38-45](), [.vscode/settings.json:146-148]()

## Development Workflow

### Building and Testing
Contributors should run linting and tests from the root or specific package directories.

1.  **Install & Build**: Run `yarn` in the package directory.
2.  **Linting**: Run `yarn lint` at the root or in the package directory [DEVELOPMENT.md:49-54]().
3.  **Testing**: Run `yarn test`. For faster iterations without rebuilding all dependencies, use `yarn test-dev` [DEVELOPMENT.md:51-57]().

### Browser Test Debugging
Many packages use Karma for browser-based testing. To keep the browser open for debugging:
*   Use `yarn test-debug` (browser only) or `yarn test-browser-debug` (browser + node) [DEVELOPMENT.md:70-77]().
*   Toggle headless mode using `--//:headless=false` [DEVELOPMENT.md:84-88]().

### Packaging
To build an NPM tarball for local testing:
```bash
# In a package directory, e.g., tfjs-core
yarn build-npm
```
The output is generated in `../dist/bin/[package-name]/[package-name]_pkg/` [DEVELOPMENT.md:92-97]().

## Windows Development (WSL2)
Development on Windows is officially supported via **WSL2** (Debian) [DEVELOPMENT.md:108-112]().

### WSL2 Environment Configuration
Key environment variables must be exported in `~/.bashrc` to allow Karma tests to communicate with the Windows Chrome executable [DEVELOPMENT.md:119-123]():
*   `CHROME_BIN`: Path to `chrome.exe` on the Windows host (e.g., `/mnt/c/Program Files/...`).
*   `DISPLAY=:0`: Required for launching the browser window from WSL.

### Build Entity Relationship
The following diagram illustrates how local development entities interact with the build system.

```mermaid
graph LR
    subgraph "Local Environment"
        "SourceCode"["Source Code (.ts, .js, .cpp)"]
        "YarnWS"["Yarn Workspaces"]
    end

    subgraph "Build System (Bazel/Yarn)"
        "LintTask"["yarn lint"]
        "BuildTask"["yarn build-npm"]
        "TestTask"["yarn test"]
    end

    subgraph "Output Entities"
        "Pkg"["tfjs-core_pkg.pack"]
        "Dist"["dist/bin/"]
        "Karma"["Karma Server (port 9876)"]
    end

    "SourceCode" --> "LintTask"
    "YarnWS" --> "BuildTask"
    "SourceCode" --> "TestTask"

    "BuildTask" --> "Pkg"
    "BuildTask" --> "Dist"
    "TestTask" --> "Karma"
```
Sources: [DEVELOPMENT.md:45-57](), [DEVELOPMENT.md:92-100](), [.vscode/tasks.json:3-27]()

## Contributor Guidelines

### Pull Request Process
1.  **CLA**: All contributors must sign the Google Contributor License Agreement [CONTRIBUTING.md:6-12]().
2.  **Reviews**: All submissions require a GitHub pull request review [CONTRIBUTING.md:18-23]().
3.  **CI**: Continuous Integration tests run on every push. Ensure Cloud Build CI passes before requesting review [CONTRIBUTING.md:25-27]().

### Coding Standards
*   **No Circular Imports**: Enforced by `tslint-no-circular-imports` [tslint.json:2]().
*   **Type Safety**: Avoid `any` where possible (`no-any: true`) [tslint.json:35]().
*   **Style**: Use single quotes, enforce semicolons, and maintain a max line length of 80 characters [tslint.json:30-32](), [tslint.json:53-56]().
*   **Banned Methods**: Methods like `fdescribe` or `fit` (used for isolating tests) must be removed before submission [tslint.json:7-16]().

### Adding Functionality
*   **New Ops**: When adding operations, the `backend.ts` interface should match the TensorFlow C API to ensure compatibility with the Node.js backend [CONTRIBUTING.md:68-77]().
*   **Use-case Driven**: Functionality should be driven by real-world use cases rather than strict parity with Python TensorFlow to minimize bundle size [CONTRIBUTING.md:63-66]().

Sources: [CONTRIBUTING.md:1-87](), [tslint.json:1-69](), [DEVELOPMENT.md:140-152]()

---

# Page: Glossary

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