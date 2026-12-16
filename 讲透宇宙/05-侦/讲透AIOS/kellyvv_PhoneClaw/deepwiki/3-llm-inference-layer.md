<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 3 LLM Inference Layer · fetched 2026-11-16 -->

# LLM Inference Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/Core/InferenceService.swift](LLM/Core/InferenceService.swift)
- [LLM/Core/LLMTypes.swift](LLM/Core/LLMTypes.swift)
- [LLM/Core/RuntimePolicy.swift](LLM/Core/RuntimePolicy.swift)
- [LLM/LLMEngine.swift](LLM/LLMEngine.swift)

</details>



The LLM Inference Layer is the foundational subsystem responsible for executing large language models on-device. It provides a backend-neutral abstraction that allows the higher-level [Agent Engine](#2) and [Live Mode (Real-Time Voice & Camera)](#5) to interact with different inference frameworks without coupled dependencies.

The layer supports text-only, multimodal (vision and audio), and real-time streaming inference. It currently supports two primary backends: **LiteRT** for production iOS performance and **MLX** for macOS development and research.

## Inference Abstraction

The architecture relies on a strict separation between the "Natural Language Space" (where prompts are built) and the "Inference Space" (where tokens are generated). This is achieved through the `InferenceService` protocol.

### InferenceService Protocol
The `InferenceService` protocol [LLM/Core/InferenceService.swift:31-159]() is the primary entry point for all model interactions. It abstracts away framework-specific details like KV cache management, session state, and hardware acceleration.

| Feature | Description |
| :--- | :--- |
| **Lifecycle** | `load(modelID:)`, `unload()`, and `cancel()` manage the model's memory footprint [LLM/Core/InferenceService.swift:36-42](). |
| **Generation** | Supports standard `generate`, `generateMultimodal`, and `generateLive` paths [LLM/Core/InferenceService.swift:58-94](). |
| **KV Cache** | Optional support for persistent sessions and KV cache reuse via `kvSessionActive` and `resetKVSession()` [LLM/Core/InferenceService.swift:120-140](). |
| **State** | Provides `@Observable` properties for `isLoaded`, `isGenerating`, and `statusMessage` [LLM/Core/InferenceService.swift:99-108](). |

### Core Data Types
To maintain backend neutrality, all parameters use value types defined in `LLMTypes.swift`.
- `AudioInput`: Encapsulates raw PCM samples or WAV data for multimodal processing [LLM/Core/LLMTypes.swift:17-30]().
- `InferenceStats`: Tracks performance metrics like Time to First Token (TTFT) and throughput [LLM/Core/LLMTypes.swift:101-110]().
- `PromptPlan`: Describes how a prompt should be handled (e.g., whether to reuse KV cache) [LLM/Core/LLMTypes.swift:187-207]().

**Sources:** [LLM/Core/InferenceService.swift:31-159](), [LLM/Core/LLMTypes.swift:1-110]()

## Inference Architecture

The following diagram illustrates how the abstract `InferenceService` bridges the high-level orchestration to the concrete hardware-accelerated backends.

### System-to-Code Mapping: Inference Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Engine)"
        A["AgentEngine"] -- "calls" --> B["InferenceService"]
        P["PromptBuilder"] -- "prepares" --> PL["PromptPlan"]
    end

    subgraph "Inference Abstraction (Core)"
        B["InferenceService (Protocol)"]
        LTB["LiteRTBackend"] -. "implements" .-> B
        MLX["MLXLocalLLMService"] -. "implements" .-> B
    end

    subgraph "Code Entity Space (Backends)"
        LTB -- "wraps" --> PLE["PhoneClawEngine (Swift Package)"]
        PLE -- "FFI" --> CLT["CLiteRTLM (C API)"]
        
        MLX -- "uses" --> IK["InferenceKit"]
        IK -- "executes" --> MXS["mlx-swift"]
    end

    subgraph "Hardware"
        CLT -- "Metal/CPU" --> GPU["iOS GPU/NPU"]
        MXS -- "Metal" --> MGPU["Apple Silicon GPU"]
    end
```
**Sources:** [LLM/Core/InferenceService.swift:31-159](), [LLM/LLMEngine.swift:8-21]()

## Concrete Backends

### LiteRT Backend (Primary iOS Path)
The `LiteRTBackend` is the production-grade implementation for iOS. It utilizes Google's LiteRT-LM (formerly TFLite) to provide highly optimized inference with support for GPU acceleration and advanced KV cache reuse. It handles switching between `textOnly` and `multimodal` modes to manage the ~800MB memory overhead of vision/audio encoders.

For details, see [LiteRT Backend (Primary iOS Path)](#3.1).

### MLX Backend (macOS / Development Path)
The `MLXLocalLLMService` provides a backend for Apple Silicon GPUs using the MLX framework. This is primarily used for macOS development and testing the Gemma 4 multimodal model. It includes a custom implementation of the language, vision, and audio towers.

For details, see [MLX Backend (macOS / Development Path)](#3.2).

**Sources:** [LLM/Core/InferenceService.swift:65-66](), [LLM/LLMEngine.swift:8-21]()

## Runtime Policy & Safety

Inference is governed by a `RuntimePolicy` that ensures the app does not exceed device memory limits (OOM).

- **Headroom Monitoring**: The system queries `safeHistoryDepth(headroomMB:)` to truncate conversation history based on available RAM [LLM/Core/RuntimePolicy.swift:27-33]().
- **Memory Floor**: If `headroomMB` falls below `headroomFloorMB`, inference is terminated to prevent system-level termination [LLM/Core/RuntimePolicy.swift:41-41]().
- **Capability Gating**: Higher-level features (like Live Mode or Structured Planning) are only enabled if the model reports the required `ModelCapabilities` [LLM/Core/RuntimePolicy.swift:44-54]().

### Model Capability Mapping
```mermaid
graph LR
    M["ModelDescriptor"] --> C["ModelCapabilities"]
    C -->|"supportsVision"| V["VLM Route"]
    C -->|"supportsLive"| L["Live Mode"]
    C -->|"supportsThinking"| T["Thinking UI"]
    
    subgraph "RuntimePolicy Logic"
        RP["RuntimePolicy"]
        RP -- "maxOutputTokens" --> S["Sampling Config"]
        RP -- "safeHistoryDepth" --> H["History Trimming"]
    end
```
**Sources:** [LLM/Core/RuntimePolicy.swift:11-54](), [LLM/Core/LLMTypes.swift:230-235]()

## Related Components

- **[Model Catalog & Installation](#3.3)**: Manages the downloading and tracking of model files (`.litertlm` or MLX directories).
- **[Prompt Builder & Locale](#3.4)**: Responsible for formatting the raw strings and turn markers (e.g., `<|turn>user\n...<turn|>`) that the `InferenceService` consumes.
- **[Gemma 4 Model Architecture (MLX)](#3.2.1)**: Deep dive into the transformer implementation for the MLX backend.

**Sources:** [LLM/Core/LLMTypes.swift:220-225](), [LLM/Core/InferenceService.swift:55-57]()

---

