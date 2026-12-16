<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 9 External Frameworks & Packages · fetched 2026-11-16 -->

# External Frameworks & Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h](Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h)
- [Frameworks/onnxruntime.xcframework/Info.plist](Frameworks/onnxruntime.xcframework/Info.plist)
- [Frameworks/onnxruntime.xcframework/ios-arm64/libonnxruntime.a](Frameworks/onnxruntime.xcframework/ios-arm64/libonnxruntime.a)
- [Frameworks/sherpa-onnx.xcframework/Info.plist](Frameworks/sherpa-onnx.xcframework/Info.plist)
- [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h](Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h)
- [Frameworks/sherpa-onnx.xcframework/ios-arm64/libsherpa-onnx.a](Frameworks/sherpa-onnx.xcframework/ios-arm64/libsherpa-onnx.a)

</details>



This page provides a high-level overview of the external frameworks and Swift packages that power PhoneClaw's on-device intelligence. PhoneClaw relies on a mix of vendored binary frameworks and Swift Package Manager (SPM) dependencies to handle multimodal LLM inference, real-time speech-to-text (ASR), and text-to-speech (TTS).

To ensure build reproducibility and avoid dependency drift, critical performance-heavy libraries are vendored within the repository and marked as such for repository statistics [ .gitattributes:1-3]().

## Dependency Overview

The following table summarizes the primary external components integrated into the PhoneClaw ecosystem:

| Component | Role | Distribution |
| :--- | :--- | :--- |
| **onnxruntime** | Core inference engine for ASR, TTS, and VAD models. | Vendored `.xcframework` |
| **sherpa-onnx** | High-level wrapper for speech processing (Whisper, VITS). | Vendored `.xcframework` |
| **mlx-swift** | Apple Silicon optimized framework for LLM/VLM inference. | Vendored SPM Package |
| **InferenceKit** | PhoneClaw's adapter layer for MLX-based models. | Local SPM Library |
| **PhoneClawEngine** | Wrapper for Google's LiteRT (formerly TFLite) LM API. | Local SPM Library |
| **FluidAudio** | Manages Silero VAD (Voice Activity Detection). | Local SPM Library |

### System Integration Diagram
The following diagram illustrates how external frameworks bridge the gap between high-level Swift code and low-level hardware acceleration.

**External Framework Bridge**
```mermaid
graph TD
    subgraph "Swift Application Space"
        A["LiveModeEngine"]
        B["InferenceService"]
        C["VADService"]
    end

    subgraph "External Package Space"
        D["SherpaOnnx.swift"]
        E["InferenceKit (MLXLLM)"]
        F["FluidAudio"]
    end

    subgraph "Native Binary Space"
        G["sherpa-onnx.xcframework"]
        H["onnxruntime.xcframework"]
        I["mlx-swift (Metal)"]
    end

    A --> D
    D --> G
    G --> H
    B --> E
    E --> I
    C --> F
    F --> H
```
Sources: [Frameworks/onnxruntime.xcframework/Info.plist:5-19](), [Frameworks/sherpa-onnx.xcframework/Info.plist:5-22]()

---

## ONNX Runtime & Sherpa-ONNX

PhoneClaw utilizes **ONNX Runtime** as the backbone for its real-time audio pipeline. This includes the execution of Whisper models for ASR and VITS models for TTS. The library is integrated via `onnxruntime.xcframework`, which provides a C API for high-performance cross-platform inference [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h:10-17]().

**Sherpa-ONNX** acts as the orchestration layer on top of ONNX Runtime, providing specific implementations for streaming ASR, keyword spotting, and voice activity detection [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h:12-32]().

For details on the C-API headers, static library structure, and Swift wrapping, see [ONNX Runtime & Sherpa-ONNX](#9.1).

---

## MLX Swift & InferenceKit

For multimodal LLM inference (specifically the Gemma 4 model family), PhoneClaw leverages **MLX**, a framework designed by Apple for machine learning on Apple Silicon. The `mlx-swift` package is vendored locally to maintain compatibility with specific model architectures.

**InferenceKit** serves as the internal adapter that translates PhoneClaw's `InferenceService` requirements into `MLXLLM` and `MLXVLM` calls. It handles the complexities of KV cache management and tokenization for on-device generation.

For details on the package structure, v3.x breaking changes, and the Gemma 4 implementation, see [MLX Swift & InferenceKit](#9.2).

---

## PhoneClawEngine (LiteRT)

The **PhoneClawEngine** is a specialized wrapper around Google's **LiteRT** (formerly TensorFlow Lite) Language Model API. It is the primary backend for iOS devices, optimized for the Apple Neural Engine (ANE) and GPU. It provides the low-level `LiteRTBackend` implementation used by the app's routing and planning subsystems.

---

## FluidAudio (Silero VAD)

**FluidAudio** is a dedicated utility library within the project that manages the **Silero VAD** (Voice Activity Detection) model. It utilizes the `onnxruntime.xcframework` to process raw PCM audio buffers and determine if speech is present, which is critical for the "Live Mode" state machine to detect the end of a user's turn.

### Framework Interaction Map
This diagram maps high-level system functions to the specific binary symbols and headers they utilize.

**Entity Space Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Voice["Voice Recognition"]
        Think["LLM Reasoning"]
        Speech["Text to Speech"]
    end

    subgraph "Code Entities"
        S_API["SherpaOnnxCreateOnlineRecognizer"]
        O_API["OrtApi::CreateSession"]
        M_API["MLXLLM.generate"]
    end

    subgraph "Binary Files"
        LibS["libsherpa-onnx.a"]
        LibO["libonnxruntime.a"]
        PkgM["mlx-swift package"]
    end

    Voice --> S_API
    Think --> M_API
    Speech --> S_API
    S_API --> LibS
    O_API --> LibO
    M_API --> PkgM
    LibS -.-> LibO
```
Sources: [Frameworks/onnxruntime.xcframework/ios-arm64/libonnxruntime.a:1-7](), [Frameworks/sherpa-onnx.xcframework/ios-arm64/libsherpa-onnx.a:1-7](), [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h:37-40]()

---

