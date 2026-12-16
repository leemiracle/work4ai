<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · page 3 ML Inference Systems · fetched 2026-11-19 -->

# ML Inference Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/tensor/BUILD](mediapipe/calculators/tensor/BUILD)
- [mediapipe/calculators/tensor/inference_calculator.cc](mediapipe/calculators/tensor/inference_calculator.cc)
- [mediapipe/calculators/tensor/inference_calculator.h](mediapipe/calculators/tensor/inference_calculator.h)
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc](mediapipe/calculators/tensor/inference_calculator_cpu.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl.cc](mediapipe/calculators/tensor/inference_calculator_gl.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc](mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc)
- [mediapipe/calculators/tensor/inference_calculator_metal.cc](mediapipe/calculators/tensor/inference_calculator_metal.cc)
- [mediapipe/calculators/tensor/inference_calculator_test.cc](mediapipe/calculators/tensor/inference_calculator_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.cc](mediapipe/calculators/tensor/inference_calculator_utils.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.h](mediapipe/calculators/tensor/inference_calculator_utils.h)
- [mediapipe/calculators/tensor/inference_calculator_utils_test.cc](mediapipe/calculators/tensor/inference_calculator_utils_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc](mediapipe/calculators/tensor/inference_calculator_xnnpack.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h)
- [mediapipe/calculators/tensor/inference_runner.h](mediapipe/calculators/tensor/inference_runner.h)
- [mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc](mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc)
- [mediapipe/calculators/tensor/tflite_delegate_ptr.h](mediapipe/calculators/tensor/tflite_delegate_ptr.h)
- [mediapipe/framework/formats/tensor_test.cc](mediapipe/framework/formats/tensor_test.cc)
- [mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc](mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc)

</details>



This document explains the machine learning inference systems within MediaPipe, describing how models are loaded, executed, and optimized across different platforms. It serves as a high-level overview of the underlying inference architecture that powers [MediaPipe Tasks](#5).

The ML inference systems in MediaPipe provide a flexible framework for executing machine learning models across various hardware (CPU, GPU, accelerators) and platforms (Android, iOS, web, desktop). The core focus is on TensorFlow Lite model execution with extensive support for hardware acceleration through delegates and platform-specific optimizations, including specialized support for LLM (Large Language Model) inference.

## Architecture Overview

MediaPipe's inference system is built around a modular, calculator-based architecture that selects the appropriate implementation at runtime based on platform capabilities and user configuration.

### System Components and Code Entities

The following diagram bridges high-level system concepts with their specific C++ class implementations and file locations.

```mermaid
graph TD
    subgraph Framework_Interface
        Selector["InferenceCalculatorSelector"]
        NodeIntf["InferenceCalculator"]
    end
    
    subgraph Platform_Implementations
        CPU["InferenceCalculatorCpuImpl"]
        GL["InferenceCalculatorGlImpl"]
        GLAdv["InferenceCalculatorGlAdvancedImpl"]
        XNN["InferenceCalculatorXnnpackImpl"]
    end
    
    subgraph Execution_Layer
        Runner["InferenceRunner"]
        InterpRunner["InferenceInterpreterDelegateRunner"]
        GPURunner["TFLiteGPURunner"]
    end
    
    NodeIntf --> Selector
    Selector --> CPU
    Selector --> GL
    Selector --> GLAdv
    Selector --> XNN
    
    CPU --> InterpRunner
    XNN --> InterpRunner
    GL --> InterpRunner
    GLAdv --> GPURunner
    
    InterpRunner -- "implements" --> Runner
```

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.h:156-177]()  
- [mediapipe/calculators/tensor/inference_calculator.cc:46-120]()  
- [mediapipe/calculators/tensor/inference_runner.h]()  
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:56-105]()

## Core Components

### InferenceCalculator

The `InferenceCalculator` acts as a polymorphic subgraph selector that resolves to a specific backend (CPU, GPU with OpenGL, advanced GPU APIs, XNNPACK, Metal) at graph expansion time [mediapipe/calculators/tensor/inference_calculator.cc:46-125](). This design allows flexible adaptation according to the target platform's capabilities and user delegate configurations.

Model loading is done using the `TfLiteModelLoader` utility, supporting loading from disk paths or side packets [mediapipe/calculators/tensor/inference_calculator.cc:135-153](). The `InferenceIoMapper` facilitates mapping between MediaPipe's `Tensor` format and TensorFlow Lite tensors, ensuring correct input/output data transformation.

This structure supports both vectorized tensor inputs/outputs (`TENSORS`) and multiple stream interfaces (`TENSOR`) [mediapipe/calculators/tensor/inference_calculator.h:158-166](). It also integrates with side packets for model and delegate resources [mediapipe/calculators/tensor/inference_calculator.h:171-177]().

For detailed implementation and configuration, see [Inference Calculator](#3.1).

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:46-125]()  
- [mediapipe/calculators/tensor/inference_calculator.h:156-177]()  
- [mediapipe/calculators/tensor/inference_io_mapper.h]()

### TensorFlow Lite Integration

MediaPipe tightly integrates TensorFlow Lite, leveraging its interpreter API and delegate system to enable optimized ML model inference [mediapipe/calculators/tensor/inference_calculator_cpu.cc:38-164]().

Key integration points include:

- **Model Loading:** Efficient and resource-aware loading of TFLite models via `TfLiteModelLoader`, which returns a managed `TfLiteModelPtr` [mediapipe/calculators/tensor/inference_calculator.cc:135-153](). Supports memory-mapped loading when applicable.

- **Delegate Support:** Platform-specific delegates are instantiated automatically based on calculator options or side packets [mediapipe/calculators/tensor/inference_calculator_cpu.cc:102-164](). For CPU inference, the system supports `TfLiteXNNPackDelegate` for CPU acceleration and, on Android, NNAPI delegates [mediapipe/calculators/tensor/inference_calculator_cpu.cc:127-161](). For GPU inference, MediaPipe supports both the regular GPU delegate with OpenGL [mediapipe/calculators/tensor/inference_calculator_gl.cc:48-120]() and an advanced GPU runner that interfaces more directly with TFLite's GPU API [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:56-105]().

- **Zero-Copy IO Optimization:** To minimize tensor data copying, MediaPipe uses TensorFlow Lite's `SetCustomAllocationForTensor()` to set the interpreter's input tensors to reference existing MediaPipe tensor memory directly, leveraging media memory alignment and lifecycle management [mediapipe/calculators/tensor/inference_calculator_utils.h:66-81]().

- **Interpreter Abstraction:** The `InferenceInterpreterDelegateRunner` class wraps the TensorFlow Lite interpreter along with an optional delegate, handling input/output tensor copying or zero-copy paths and managing feedback tensors for advanced LLM use cases [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]().

For more detailed explanations on TensorFlow Lite delegate mechanics, model loading, and optimizations, see [TensorFlow Lite Integration](#3.2).

Sources:  
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc:38-164]()  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]()  
- [mediapipe/calculators/tensor/inference_calculator_utils.h:34-95]()  
- [mediapipe/util/tflite/tflite_model_loader.cc]()  

### LLM Inference with XNNPACK

MediaPipe includes a specialized inference system for Large Language Models (LLMs) optimized for CPU environments using the XNNPACK delegate [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:37-124]().

This inference mode supports:

- **Feedback Tensor Management:** To enable autoregressive generation, the system manages feedback tensors that carry state across inference steps. The `InferenceFeedbackManager` and `FeedbackTensorsCalculator` support receiving, updating, and emitting these tensors efficiently [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:146-161]().

- **XNNPACK Backend:** The `InferenceCalculatorXnnpackImpl` implementation creates a runner leveraging the `TfLiteXNNPackDelegate` for efficient CPU execution, including threading optimizations configurable via flags [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:85-124]().

- **Zero-Copy Tensor IO:** Similar to other optimized paths, zero-copy tensor handling reduces memory overhead and latency [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:93-98]().

This subsystem is critical for generative AI tasks and is aligned closely with MediaPipe's GenAI offerings.

For full details on this implementation, see [LLM Inference with XNNPACK](#3.3).

Sources:  
- [mediapipe/calculators/tensor/inference_calculator_utils.cc:40-46]()  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]()  
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:37-124]()

## Inference Data Flow

The following diagram illustrates the typical data flow for ML inference within MediaPipe, mapping components to specific execution entities.

```mermaid
sequenceDiagram
    participant CalculatorGraph
    participant InferenceCalculator
    participant InferenceRunner
    participant Interpreter
    
    CalculatorGraph->>InferenceCalculator: "Process(CalculatorContext)"
    InferenceCalculator->>InferenceCalculator: "Map Input Tensors"
    InferenceCalculator->>InferenceRunner: "Run(cc, TensorSpan)"
    Note over InferenceRunner,Interpreter: "Zero-copy optimization if applicable"
    InferenceRunner->>Interpreter: "Invoke()"
    Interpreter-->>InferenceRunner: "Inference results"
    InferenceRunner-->>InferenceCalculator: "Output Tensor vector"
    InferenceCalculator->>InferenceCalculator: "Map Output Tensors"
    InferenceCalculator->>CalculatorGraph: "Pass outputs downstream"
```

Sources:  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:144-171]()  
- [mediapipe/calculators/tensor/inference_calculator_utils.cc:138-155]()  
- [mediapipe/calculators/tensor/inference_calculator_gl.cc:74-75]()

## Platform and Acceleration Matrix

At graph expansion time, the `InferenceCalculatorSelector` selects the appropriate inference calculator implementation based on the platform, user options, and delegate configuration [mediapipe/calculators/tensor/inference_calculator.cc:46-125]().

| Backend       | Platform Support   | Delegate / Runner                 | Key Code Entity                                   |
|-------------- |-------------------|---------------------------------|-------------------------------------------------|
| **CPU**       | All               | Default TFLite Interpreter      | `InferenceCalculatorCpuImpl` [mediapipe/calculators/tensor/inference_calculator_cpu.cc:41-43]()   |
| **XNNPACK**   | All               | `TfLiteXNNPackDelegate`         | `InferenceCalculatorXnnpackImpl` [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:37-39]() |
| **GPU (GL)**  | Android / Linux   | `TfLiteGpuDelegateV2`           | `InferenceCalculatorGlImpl` [mediapipe/calculators/tensor/inference_calculator_gl.cc:48-50]()     |
| **GPU (Adv)** | Android           | `TFLiteGPURunner` (advanced API)| `InferenceCalculatorGlAdvancedImpl` [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:56-58]() |
| **Metal**     | iOS / macOS       | `TfLiteMetalDelegate`           | `InferenceCalculatorMetal` [mediapipe/calculators/tensor/inference_calculator_metal.cc]() |

This layered approach allows MediaPipe to leverage platform-specific accelerations while maintaining a consistent interface to the upper graph and application layers.

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:57-88]()  
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc:102-164]()  
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:56-105]()  

---

This overview introduces the ML inference systems in MediaPipe at a conceptual and structural level. For more detailed information on each subcomponent and implementation, please consult the corresponding child pages:

- [Inference Calculator](#3.1) — Detailed design and behavior of the primary inference calculator and polymorphic selector.  
- [TensorFlow Lite Integration](#3.2) — Deep dive into MediaPipe’s integration with the TensorFlow Lite ecosystem and interpreter optimization.  
- [LLM Inference with XNNPACK](#3.3) — Specialized support and implementation details for large language models inference using XNNPACK delegate.

These child pages provide code-level explanations, configuration options, and usage examples for effective ML inference with MediaPipe.

---

