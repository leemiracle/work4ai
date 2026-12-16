<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 6 Web SDK · fetched 2026-11-19 -->

# Web SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/runanywhere-commons/VERSION](sdk/runanywhere-commons/VERSION)
- [sdk/runanywhere-commons/VERSIONS](sdk/runanywhere-commons/VERSIONS)
- [sdk/runanywhere-commons/exports/RACommons.rag.exports](sdk/runanywhere-commons/exports/RACommons.rag.exports)
- [sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml)
- [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml)
- [sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml)
- [sdk/runanywhere-react-native/package.json](sdk/runanywhere-react-native/package.json)
- [sdk/runanywhere-react-native/packages/core/package.json](sdk/runanywhere-react-native/packages/core/package.json)
- [sdk/runanywhere-react-native/packages/core/src/Public/Extensions/RAG/RunAnywhere+RAG.ts](sdk/runanywhere-react-native/packages/core/src/Public/Extensions/RAG/RunAnywhere+RAG.ts)
- [sdk/runanywhere-react-native/packages/llamacpp/package.json](sdk/runanywhere-react-native/packages/llamacpp/package.json)
- [sdk/runanywhere-react-native/packages/onnx/package.json](sdk/runanywhere-react-native/packages/onnx/package.json)
- [sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_rag.h](sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_rag.h)
- [sdk/runanywhere-web/package.json](sdk/runanywhere-web/package.json)
- [sdk/runanywhere-web/packages/core/package.json](sdk/runanywhere-web/packages/core/package.json)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+Diffusion.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+Diffusion.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+Embeddings.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+Embeddings.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+FlatFacade.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+FlatFacade.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+PluginLoader.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+PluginLoader.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+RAG.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+RAG.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+Storage.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+Storage.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+StructuredOutput.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+StructuredOutput.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+VisionLanguage.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+VisionLanguage.ts)
- [sdk/runanywhere-web/packages/core/src/Public/RunAnywhere.ts](sdk/runanywhere-web/packages/core/src/Public/RunAnywhere.ts)
- [sdk/runanywhere-web/packages/core/src/browser.ts](sdk/runanywhere-web/packages/core/src/browser.ts)
- [sdk/runanywhere-web/packages/core/src/index.ts](sdk/runanywhere-web/packages/core/src/index.ts)
- [sdk/runanywhere-web/packages/core/src/internal.ts](sdk/runanywhere-web/packages/core/src/internal.ts)
- [sdk/runanywhere-web/packages/core/tests/types/types.test-d.ts](sdk/runanywhere-web/packages/core/tests/types/types.test-d.ts)
- [sdk/runanywhere-web/packages/core/tests/unit/Adapters/VoiceAgentStreamAdapter.fanout.test.ts](sdk/runanywhere-web/packages/core/tests/unit/Adapters/VoiceAgentStreamAdapter.fanout.test.ts)
- [sdk/runanywhere-web/packages/core/tests/unit/Public/Extensions/RunAnywhere+LoRA.test.ts](sdk/runanywhere-web/packages/core/tests/unit/Public/Extensions/RunAnywhere+LoRA.test.ts)
- [sdk/runanywhere-web/packages/core/tests/unit/Public/Extensions/RunAnywhere+StructuredOutput.test.ts](sdk/runanywhere-web/packages/core/tests/unit/Public/Extensions/RunAnywhere+StructuredOutput.test.ts)
- [sdk/runanywhere-web/packages/core/tests/unit/Public/Extensions/RunAnywhere+VoiceRAGUnavailable.test.ts](sdk/runanywhere-web/packages/core/tests/unit/Public/Extensions/RunAnywhere+VoiceRAGUnavailable.test.ts)
- [sdk/runanywhere-web/packages/llamacpp/package.json](sdk/runanywhere-web/packages/llamacpp/package.json)
- [sdk/runanywhere-web/packages/onnx/package.json](sdk/runanywhere-web/packages/onnx/package.json)

</details>



The Web SDK (`@runanywhere/web`) provides browser-based on-device AI inference by compiling the RACommons C++ core to WebAssembly. It exposes a TypeScript API for text generation (LLM), vision-language models (VLM), speech-to-text (STT), text-to-speech (TTS), and voice activity detection (VAD). All inference runs locally in the browser with no server dependencies.

For the underlying C++ implementation, see [Native Commons Layer](#3). For platform-specific SDKs, see [iOS/Swift SDK](#4), [Android/Kotlin SDK](#5), and [React Native SDK](#7).

---

## Architecture Overview

The Web SDK consists of three layers: a backend-neutral TypeScript facade, modular capability packages, and the RACommons WASM core.

```mermaid
graph TB
    subgraph "TypeScript Public API (@runanywhere/web)"
        RunAnywhere["RunAnywhere<br/>(RunAnywhere.ts)"]
        FlatFacade["FlatFacade<br/>(RunAnywhere+FlatFacade.ts)"]
        EventBus["EventBus<br/>(EventBus.ts)"]
        
        subgraph "Facades (Extensions)"
            TextGen["TextGeneration"]
            VLMExt["VisionLanguage"]
            STTExt["STT"]
            TTSExt["TTS"]
            VoicePipe["VoiceAgent"]
            RAGExt["RAG"]
        end
    end
    
    subgraph "Capability Backends"
        LlamaCPP["@runanywhere/web-llamacpp<br/>(LLM, VLM, Embeddings)"]
        ONNX["@runanywhere/web-onnx<br/>(STT, TTS, VAD)"]
    end
    
    subgraph "Infrastructure & Runtime"
        WASMBridge["ProtoWasmBridge<br/>(ProtoWasm.ts)"]
        Offscreen["OffscreenRuntimeBridge<br/>(Worker management)"]
        OPFS["OPFSBridge<br/>(OPFS storage)"]
        HTTP["HTTPAdapter<br/>(Browser fetch)"]
    end
    
    subgraph "WASM Modules"
        RACWasm["racommons.wasm<br/>(Core logic)"]
        BackendWasm["racommons-llamacpp.wasm<br/>racommons-onnx-sherpa.wasm"]
    end
    
    RunAnywhere --> FlatFacade
    FlatFacade --> TextGen
    FlatFacade --> STTExt
    
    LlamaCPP --> RunAnywhere
    ONNX --> RunAnywhere
    
    TextGen --> WASMBridge
    WASMBridge --> RACWasm
    WASMBridge --> BackendWasm
    
    WASMBridge --> HTTP
    WASMBridge --> OPFS
    WASMBridge --> Offscreen
```

**Sources:**
- [sdk/runanywhere-web/packages/core/src/Public/RunAnywhere.ts:1-122]()
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+FlatFacade.ts:1-50]()
- [sdk/runanywhere-web/packages/core/src/index.ts:1-150]()

---

## Package Structure

The SDK is organized into modular npm packages to allow developers to include only the necessary inference backends, reducing initial bundle size.

| Package | Purpose | Key Exports |
|---------|---------|-------------|
| `@runanywhere/web` | Core facade, WASM bridge, and platform adapters. | `RunAnywhere`, `EventBus`, `SDKException` |
| `@runanywhere/web-llamacpp` | Llama.cpp backend for LLM and VLM. | `LlamaCPP.register()` |
| `@runanywhere/web-onnx` | ONNX/Sherpa backend for Voice capabilities. | `ONNX.register()` |
| `@runanywhere/proto-ts` | TypeScript bindings for the shared Protobuf IDL. | `ModelInfo`, `TextGenerationOptions` |

**Sources:**
- [sdk/runanywhere-web/packages/core/package.json:1-85]()
- [sdk/runanywhere-web/packages/llamacpp/package.json:1-72]()
- [sdk/runanywhere-web/packages/onnx/package.json:1-66]()

---

## Initialization and Registration

The Web SDK follows a two-phase initialization pattern. Phase 1 loads the core `racommons.wasm`, while Phase 2 configures services and installs backend capabilities.

```typescript
import { RunAnywhere } from '@runanywhere/web';
import { LlamaCPP } from '@runanywhere/web-llamacpp';

// Phase 1: Initialize Core
await RunAnywhere.initialize({ environment: 'development' });

// Phase 2: Register Backends
await LlamaCPP.register(); 
```

### WASM Loading Logic
The SDK uses `ProtoWasmBridge` to manage the Emscripten module. It handles memory allocation on the WASM heap and provides a proto-byte ABI for communicating with the C++ core.

For details, see [WASM Bridge and Platform](#6.2).

**Sources:**
- [sdk/runanywhere-web/packages/core/src/Public/RunAnywhere.ts:13-18]()
- [sdk/runanywhere-web/packages/core/src/runtime/ProtoWasm.ts:1-100]()

---

## Model Management and Storage

The SDK utilizes the **Origin Private File System (OPFS)** for persistent model storage. This provides high-performance file I/O necessary for large LLM and VLM weights without requiring user-facing directory pickers.

### Key Components:
- **OPFSBridge**: Manages the browser's `FileSystemDirectoryHandle` for model persistence.
- **ModelRegistry**: Tracks model states (Registered, Downloading, Loaded) using the shared Protobuf schema.
- **Quota Management**: Implements LRU (Least Recently Used) eviction when browser storage limits are reached.

For details, see [Model Management with OPFS](#6.3).

**Sources:**
- [sdk/runanywhere-web/packages/core/src/Infrastructure/OPFSBridge.ts:1-50]()
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+Storage.ts:1-133]()

---

## Modality Extensions

Capabilities are exposed via a "Flat Facade" pattern, mirroring the Swift and Kotlin SDK APIs.

### Text and Vision
- **TextGeneration**: Supports streaming inference, structured output (JSON schema), and tool calling.
- **VisionLanguage**: Orchestrated via Web Workers to prevent main-thread UI jank during heavy VLM processing.

For details, see [VLM Worker Architecture](#6.4).

### Voice Pipeline
The voice system integrates Web Audio API for capture and playback, utilizing the ONNX backend for VAD (Voice Activity Detection), STT (Speech-to-Text), and TTS (Text-to-Speech).

For details, see [Voice Pipeline](#6.5).

**Sources:**
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+TextGeneration.ts:1-30]()
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+VoiceAgent.ts:1-67]()

---

## Build and Environment

The Web SDK requires a specific build toolchain and browser environment to function:
- **Emscripten**: Compiles RACommons C++ to WASM.
- **JSPI (JavaScript Promise Integration)**: Used in WebGPU builds to handle asynchronous GPU synchronization within the synchronous WASM execution flow.
- **Cross-Origin Isolation**: `SharedArrayBuffer` requires `COOP` and `COEP` headers to be set on the hosting server.

For details, see [Build System](#6.6).

**Sources:**
- [sdk/runanywhere-commons/VERSIONS:51-54]()
- [sdk/runanywhere-web/packages/core/package.json:36-49]()

---

