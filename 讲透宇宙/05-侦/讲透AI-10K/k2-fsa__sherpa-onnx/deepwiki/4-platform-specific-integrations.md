<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/sherpa-onnx · page 4 Platform-Specific Integrations · fetched 2026-11-19 -->

# Platform-Specific Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/wasm-simd-hf-space-vad-asr.yaml](.github/workflows/wasm-simd-hf-space-vad-asr.yaml)
- [README.md](README.md)
- [nodejs-examples/test-offline-dolphin-ctc.js](nodejs-examples/test-offline-dolphin-ctc.js)
- [scripts/wasm/generate-vad-asr.py](scripts/wasm/generate-vad-asr.py)
- [scripts/wasm/run-vad-asr.sh.in](scripts/wasm/run-vad-asr.sh.in)
- [wasm/asr/app-asr.js](wasm/asr/app-asr.js)
- [wasm/vad-asr/app-vad-asr.js](wasm/vad-asr/app-vad-asr.js)
- [wasm/vad/app-vad.js](wasm/vad/app-vad.js)

</details>



This page provides an overview of how `sherpa-onnx` integrates with specific operating systems, GUI frameworks, and multimedia toolkits [README.md:1-120](). While the core C++ library provides the underlying speech processing capabilities, these integrations bridge the gap between raw algorithms and platform-specific application environments.

### System Overview

The following diagrams illustrate how platform-specific wrappers and build systems interact with the core `sherpa-onnx` components to deliver functional applications, associating high-level system names with concrete code entities.

**Platform Integration Architecture**
```mermaid
graph TD
    subgraph "Application_Space"
        A["BrowserNodeJS_app-vad-asr.js"]
        B["HarmonyOS_App_Index.ets"]
        C["Windows_MFC_Tauri_v2"]
        D["FFmpeg_Pipeline"]
        F_APP["Flutter_App_pubspec.yaml"]
    end

    subgraph "Integration_Layer"
        E["WebAssembly_Emscripten"]
        F["NAPI_ArkTS_Bridge_libsherpa_onnx.so"]
        G["Native_Win32_Rust_FFI_sherpa-onnx-sys"]
        H["C_API_c-api.h"]
        FL["dart_ffi_sherpa_onnx_bindings.dart"]
    end

    subgraph "Core_Entity_Space"
        I["sherpa-onnx-core"]
        J["ONNX_Runtime_Session"]
        K["CircularBuffer_circular-buffer.cc"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    F_APP --> FL

    E --> I
    F --> I
    G --> I
    H --> I
    FL --> I
    
    I --> J
    I --> K
```
Sources: [README.md:66-110](), [wasm/vad-asr/app-vad-asr.js:185-192]()

---

### 4.1. WebAssembly (Browser and Node.js)

`sherpa-onnx` supports WebAssembly (WASM) to enable high-performance speech recognition and synthesis directly in the browser or within Node.js environments [README.md:51-51](). This integration leverages Emscripten to compile the C++ core and provides a JavaScript-friendly interface for handling audio streams via `AudioContext` and a `CircularBuffer` for real-time processing [wasm/vad-asr/app-vad-asr.js:188-189]().

Key features include SIMD optimization [.github/workflows/wasm-simd-hf-space-vad-asr.yaml:17-102](), integrated VAD+ASR pipelines [wasm/vad-asr/app-vad-asr.js:72-135](), automated deployment workflows using Jinja2 [scripts/wasm/generate-vad-asr.py:6-7](), and Node.js addon modules [README.md:89-90]().

**WASM Component Interaction**
```mermaid
graph LR
    subgraph "JS_Runtime"
        M["Module_Emscripten"]
        W["Web_Worker_sherpa-onnx-tts.worker.js"]
        AC["AudioContext_app-asr.js"]
    end

    subgraph "WASM_Exports"
        C["createOnlineRecognizer"]
        V["createVad"]
        T["createOfflineTts"]
    end

    AC -- "downsampleBuffer" --> M
    M -- "SherpaOnnxCreateOnlineRecognizer" --> C
    M -- "createVad" --> V
    W -- "createOfflineTts" --> T
```
Sources: [wasm/asr/app-asr.js:89-89](), [wasm/vad-asr/app-vad-asr.js:185-185]()

For details, see [WebAssembly (Browser and Node.js)](#4.1).

Sources: [README.md:51-51](), [wasm/asr/app-asr.js:138-160](), [wasm/vad-asr/app-vad-asr.js:72-135](), [scripts/wasm/generate-vad-asr.py:6-7](), [.github/workflows/wasm-simd-hf-space-vad-asr.yaml:17-102]()

---

### 4.2. HarmonyOS Integration

Support for HarmonyOS is provided through a dedicated architecture supporting `x64`, `arm64`, and `arm32` [README.md:28-33](). The integration uses a HAR package (`SherpaOnnxHar`) and a C++ NAPI bridge (`libsherpa_onnx.so`) to expose core functionality to ArkTS/ETS [README.md:1-120]().

The integration covers streaming ASR (`OnlineRecognizer`), text-to-speech (`OfflineTts`), and speaker identification and diarization [README.md:1-120]().

For details, see [HarmonyOS Integration](#4.2).

Sources: [README.md:28-35]()

---

### 4.3. Windows MFC and Tauri Desktop Applications

For desktop environments, `sherpa-onnx` provides support for traditional Windows GUI frameworks and modern cross-platform toolkits [README.md:28-32](). 

*   **Windows MFC:** Support for `x64` and `x86` Windows architectures [README.md:30-31](). Developers can link against the core C++ library to build streaming ASR and TTS applications.
*   **Tauri:** Leverages Rust bindings to build cross-platform desktop applications supporting file-based and microphone-based ASR [README.md:68-75]().

For details, see [Windows MFC and Tauri Desktop Applications](#4.3).

Sources: [README.md:28-32](), [README.md:68-75]()

---

### 4.4. FFmpeg Integration

`sherpa-onnx` can be integrated into FFmpeg pipelines to process a wide variety of audio formats [README.md:7-25](). By using the `sherpa-onnx` C API, users can decode streams from diverse sources and pass the decoded PCM data directly into the recognizers.

For details, see [FFmpeg Integration](#4.4).

Sources: [README.md:7-25]()

---

### Hardware and OS Matrix

The following table summarizes the primary platform-specific support across architectures as defined in the project core:

| Platform | x64 | x86 | arm64 | arm32 | riscv64 | NPU Support |
| :--- | :---: | :---: | :---: | :---: | :---: | :---|
| **Android** | ✔️ | ✔️ | ✔️ | ✔️ | - | Qualcomm (QNN), Ascend, RKNN, Axera [README.md:28-35](), [README.md:84-90]() |
| **iOS** | - | - | ✔️ | - | - | CoreML [README.md:28-35]() |
| **HarmonyOS** | ✔️ | - | ✔️ | ✔️ | - | - [README.md:28-35]() |
| **Linux** | ✔️ | - | ✔️ | ✔️ | ✔️ | Rockchip, Ascend, Axera, SpacemiT [README.md:28-35](), [README.md:84-90]() |
| **Windows** | ✔️ | ✔️ | ✔️ | - | - | DirectML [README.md:28-35]() |
| **Web (WASM)** | ✔️ | - | ✔️ | - | - | - [README.md:28-35](), [README.md:51-51]() |

Sources: [README.md:28-35](), [README.md:51-62](), [README.md:84-90]()

---

