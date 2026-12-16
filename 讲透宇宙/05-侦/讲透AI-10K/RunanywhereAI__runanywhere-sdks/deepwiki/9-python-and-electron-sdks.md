<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 9 Python and Electron SDKs · fetched 2026-11-19 -->

# Python and Electron SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/electron-sdk-ci.yml](.github/workflows/electron-sdk-ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [engines/llamacpp/jni/rac_backend_llamacpp_jni.cpp](engines/llamacpp/jni/rac_backend_llamacpp_jni.cpp)
- [engines/llamacpp/llamacpp_backend.cpp](engines/llamacpp/llamacpp_backend.cpp)
- [engines/llamacpp/llamacpp_backend.h](engines/llamacpp/llamacpp_backend.h)
- [engines/llamacpp/rac_llamacpp_vlm_ops.cpp](engines/llamacpp/rac_llamacpp_vlm_ops.cpp)
- [engines/llamacpp/rac_plugin_entry_llamacpp.cpp](engines/llamacpp/rac_plugin_entry_llamacpp.cpp)
- [engines/llamacpp/rac_vlm_llamacpp.cpp](engines/llamacpp/rac_vlm_llamacpp.cpp)
- [examples/electron/RunAnywhereAI/README.md](examples/electron/RunAnywhereAI/README.md)
- [examples/electron/RunAnywhereAI/main.js](examples/electron/RunAnywhereAI/main.js)
- [examples/electron/RunAnywhereAI/package.json](examples/electron/RunAnywhereAI/package.json)
- [examples/electron/RunAnywhereAI/preload.js](examples/electron/RunAnywhereAI/preload.js)
- [sdk/runanywhere-cli/src/commands/cmd_image.cpp](sdk/runanywhere-cli/src/commands/cmd_image.cpp)
- [sdk/runanywhere-commons/docs/architecture.html](sdk/runanywhere-commons/docs/architecture.html)
- [sdk/runanywhere-commons/include/rac/features/llm/rac_llm_types.h](sdk/runanywhere-commons/include/rac/features/llm/rac_llm_types.h)
- [sdk/runanywhere-commons/include/rac/plugin/rac_plugin_entry_llamacpp.h](sdk/runanywhere-commons/include/rac/plugin/rac_plugin_entry_llamacpp.h)
- [sdk/runanywhere-electron/src/audio.ts](sdk/runanywhere-electron/src/audio.ts)
- [sdk/runanywhere-python/native/module.cpp](sdk/runanywhere-python/native/module.cpp)
- [sdk/runanywhere-python/runanywhere/client.py](sdk/runanywhere-python/runanywhere/client.py)

</details>



The RunAnywhere Python and Electron SDKs extend the core on-device AI capabilities to desktop and server environments. Both SDKs are built as thin wrappers around the shared C++ `rac_commons` library, utilizing native bindings to expose high-performance inference for LLMs, VLMs, STT, TTS, and RAG.

## Python SDK

The Python SDK provides a native C extension (`_core`) that binds the `rac_*` C ABI using `pybind11` [sdk/runanywhere-python/native/module.cpp:1-15](). It is designed for data science workflows, server-side local inference, and automation scripts.

### Core Architecture
The SDK uses a lazy-loading pattern where the native core is brought up only when the `RunAnywhere` client is initialized [sdk/runanywhere-python/runanywhere/client.py:1-9](). It manages a process-wide native lifecycle using reference counting to ensure the shared C++ runtime is correctly initialized and torn down [sdk/runanywhere-python/runanywhere/client.py:40-46]().

*   **Native Bindings**: The `module.cpp` file implements the bridge, releasing the Python Global Interpreter Lock (GIL) during blocking inference calls to allow multi-threaded execution [sdk/runanywhere-python/native/module.cpp:9-13]().
*   **Handle Management**: Component instances (LLM, VLM, etc.) are exposed to Python as integer IDs, mapped internally to native `rac_handle_t` pointers [sdk/runanywhere-python/native/module.cpp:123-145]().
*   **Safety**: Includes in-flight operation tracking to prevent use-after-free errors if a model is unloaded while an inference request is still processing [sdk/runanywhere-python/native/module.cpp:157-163]().

### Capabilities
*   **Text & Vision**: Supports `llama.cpp` for GGUF-based LLM and VLM inference [engines/llamacpp/llamacpp_backend.h:5-10]().
*   **Audio**: Integrates `sherpa-onnx` for STT/TTS and built-in VAD [sdk/runanywhere-python/native/module.cpp:15-16]().
*   **RAG**: Provides a `RagSession` for local knowledge base management [sdk/runanywhere-python/native/module.cpp:63-65]().

For detailed API references and usage, see [Python SDK](#9.1).

---

## Electron SDK

The Electron SDK is tailored for Windows desktop applications, providing a robust pattern for integrating heavy AI workloads into the Chromium environment without blocking the UI thread.

### Architecture and Isolation
The SDK follows a "Utility Process" isolation pattern. The native N-API addon is loaded within a dedicated Node.js utility process rather than the main Electron process to ensure application stability during high memory usage [examples/electron/RunAnywhereAI/README.md:35-40]().

*   **N-API Addon**: A native `.node` addon (conceptually identical to the Python `_core` module) wraps the C++ core [sdk/runanywhere-python/native/module.cpp:5-7]().
*   **Secure Storage**: Implements a Windows-specific platform adapter using DPAPI for secure credential storage [sdk/runanywhere-python/native/module.cpp:3-7]().
*   **Streaming APIs**: Supports asynchronous streaming of tokens and audio buffers directly to the Electron renderer process.

### Desktop Example: RunAnywhere AI
The repository includes a full-featured desktop application (`examples/electron/RunAnywhereAI`) demonstrating:
*   On-device Chat and Reasoning.
*   Local RAG (Knowledge Base).
*   Vision-Language model interaction.
*   GPU acceleration via CUDA (optional) [examples/electron/RunAnywhereAI/README.md:14-25]().

For implementation details and Windows setup, see [Electron SDK](#9.2).

---

## Shared Native Foundation

Both SDKs rely on the `llamacpp` engine for primary text and vision modalities.

### Logic Mapping: Python/Electron to C++ Core

The following diagram illustrates how the high-level SDK calls translate into the C++ Backend entities.

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Python / Electron Space"
        PY_CLIENT["RunAnywhere Client"]
        PY_LLM["LLMModel / load_llm"]
        PY_VLM["VLMModel / load_vlm"]
    end

    subgraph "C++ Entity Space (RACommons)"
        RAC_CORE["rac_core.h"]
        LLAMACPP_BE["LlamaCppBackend"]
        LLAMACPP_TEXT["LlamaCppTextGeneration"]
        VLM_BACKEND["LlamaCppVLMBackend"]
    end

    PY_CLIENT -->|"initialize()"| RAC_CORE
    PY_LLM -->|"generate()"| LLAMACPP_TEXT
    PY_LLM -->|"load_model()"| LLAMACPP_BE
    PY_VLM -->|"prepare_vlm_context()"| VLM_BACKEND

    style LLAMACPP_BE stroke-dasharray: 5 5
    style VLM_BACKEND stroke-dasharray: 5 5
```
Sources: [sdk/runanywhere-python/runanywhere/client.py:82-91](), [engines/llamacpp/llamacpp_backend.h:81-108](), [engines/llamacpp/rac_vlm_llamacpp.cpp:115-179]()

### Native Build System
The SDKs are powered by a unified CMake build system that handles backend selection (e.g., `llamacpp`, `onnx`, `sherpa`) and platform-specific optimizations [CMakeLists.txt:1-29]().

**Build Flow Diagram**
```mermaid
graph TD
    ROOT["Root CMakeLists.txt"]
    PRESETS["CMakePresets.json"]
    
    subgraph "Output Targets"
        PY_MOD["runanywhere-python (_core)"]
        EL_ADDON["runanywhere-electron (N-API)"]
        CLI["rcli (Desktop CLI)"]
    end

    PRESETS -->|"RAC_BUILD_PYTHON_MODULE"| PY_MOD
    PRESETS -->|"RAC_BUILD_ELECTRON_ADDON"| EL_ADDON
    PRESETS -->|"RAC_BUILD_CLI"| CLI
    ROOT --> PRESETS
```
Sources: [CMakeLists.txt:75-85](), [CMakePresets.json:89-167]()

### Summary Table: SDK Capabilities

| Feature | Python SDK | Electron SDK |
| :--- | :--- | :--- |
| **Binding Tech** | `pybind11` | `N-API (Node-API)` |
| **Target OS** | Windows, Linux, macOS | Windows (Primary) |
| **Primary Backend** | `llamacpp` (GGUF) | `llamacpp` (GGUF) |
| **Audio Support** | STT, TTS, VAD | STT, TTS, VAD |
| **GPU Support** | CUDA, Metal | CUDA |
| **Secure Store** | File-based / DPAPI | Windows DPAPI |

Sources: [sdk/runanywhere-python/native/module.cpp:1-16](), [examples/electron/RunAnywhereAI/README.md:45-50](), [CMakeLists.txt:75-85]()

---

