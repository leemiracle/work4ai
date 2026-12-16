<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tfjs · page 5 Platform Extensions · fetched 2026-11-17 -->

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

