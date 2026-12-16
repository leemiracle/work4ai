<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · extra page Android LLM Inference · fetched 2026-11-19 -->

# Android LLM Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/PromptTemplates.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/PromptTemplates.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/jni/proto/llm_options.proto](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/jni/proto/llm_options.proto)

</details>



This page documents the Android implementation of Large Language Model (LLM) inference in MediaPipe. It covers the Java API architecture, session management, native engine integration, and model configuration including LoRA (Low-Rank Adaptation) support.

> [!IMPORTANT]
> The `LlmInference` Java API is deprecated in favor of **LiteRT LM**. For new projects, refer to the [LiteRT LM repository](https://github.com/google-ai-edge/LiteRT-LM). [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:17-20]()

## Overview

The Android LLM inference system provides a high-level Java wrapper around MediaPipe's GenAI C++ engine. It supports synchronous and asynchronous text-to-text processing, multi-modal inputs (including images and audio), and LoRA model adaptation for GPU-based inference.

### System Architecture

The Android Java API consists of three primary layers:

- **Public API Layer:** Contains user-facing classes like `LlmInference` and `LlmInferenceSession` which provide easy-to-use methods for generating model responses.
- **Internal Task Management:** `LlmTaskRunner` handles sessions and JNI calls bridging Java and native code.
- **Native JNI Engine:** `llm_inference_engine_jni` is the native library implementing the actual inference.

**Diagram: Android LLM Java Entity Map**

```mermaid
graph TD
    subgraph "Public_API_Layer"
        LlmInf["LlmInference"]
        LlmSess["LlmInferenceSession"]
    end

    subgraph "Internal_Task_Management"
        LlmTR["LlmTaskRunner"]
        LlmS["LlmTaskRunner.LlmSession"]
        JNI["llm_inference_engine_jni"]
    end

    subgraph "Data_Flow"
        Prompt["InputText_MPImage_Audio"]
        Response["LlmResponseContext"]
    end

    LlmInf -- "owns" --> LlmTR
    LlmSess -- "wraps" --> LlmS
    LlmTR -- "calls" --> JNI
    LlmSess -- "addQueryChunk()" --> LlmTR
    LlmTR -- "nativePredict()" --> Response
    Prompt -- "fed to" --> LlmSess
```

Sources:  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:21-46](),  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:39-42](),  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:29-36]()

## Key Classes and Implementation

### LlmInference

`LlmInference` serves as the main entry point for LLM inference on Android. It manages the lifecycle of the underlying `LlmTaskRunner` and provides convenient methods for stateless, synchronous, and asynchronous text inference.

- **Initialization:** Use `LlmInference.createFromOptions(Context, LlmInferenceOptions)` to create an instance configuring model path, backend, and other options. This method builds protobuf model settings and initializes the internal JNI engine. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:49-96]()
- **Implicit Sessions:** It maintains an atomic reference to an implicit `LlmInferenceSession` used in single-inference calls such as `generateResponse(String)` which creates a new session on each call. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:39-43]()
- **JNI Integration:** Loads the native JNI library `llm_inference_engine_jni` on class loading. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:44-46]()

```java
public static LlmInference createFromOptions(Context context, LlmInferenceOptions options);
public String generateResponse(String inputText);
public ListenableFuture<String> generateResponseAsync(String inputText);
```

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:22-146]()

### LlmInferenceSession

`LlmInferenceSession` encapsulates a persistent conversational session supporting incremental input, context caching, and multi-modal data insertion (text, images, audio).

- **Stateful Session:** Multiple input chunks can be added via `addQueryChunk(String)` before generating a response. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:119-122]()
- **Multi-modal Support:** Supports adding `MPImage` inputs and raw audio bytes for vision or audio modalities if enabled. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:130-146]()
- **LoRA Adaptation:** Allows specifying a LoRA path in session options for model fine-tuning on GPU backends. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:76-80]()
- **Synchronous and Asynchronous Execution:** Methods exist for blocking and non-blocking response generation with support for partial result callbacks. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:158-163]()

```java
public void addQueryChunk(String inputText);
public void addImage(MPImage image);
public void addAudio(byte[] audioData);
public String generateResponse();
public ListenableFuture<String> generateResponseAsync();
```

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:29-163]()

### LlmTaskRunner

`LlmTaskRunner` is an internal class that bridges the Java API and native C++ inference engine via JNI.

- **Engine and Session Management:** Creates the native inference engine and sessions using serialized protobuf settings. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:163-171]()
- **Native Methods:** Defines JNI bindings to create sessions, add query chunks, images, and audio, and to perform synchronous/asynchronous predictions. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:39-146]()
- **Image Conversion:** Converts MediaPipe’s `MPImage` to native bitmap handles for input to the native engine. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:179-182]()
- **Thread Safety:** Uses an atomic lock to serialize access ensuring no concurrent inference calls corrupt state. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:41-41]()

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:39-146]()

## Data Flow and JNI Integration

The typical inference flow from application code down to native inference engine is:

**Diagram: JNI and Native Inference Data Flow**

```mermaid
sequenceDiagram
    participant App as "Android_Application"
    participant JavaAPI as "LlmInferenceSession"
    participant Runner as "LlmTaskRunner"
    participant JNI as "llm_inference_engine_jni"

    App->>JavaAPI: "addQueryChunk('Hello')"
    JavaAPI->>Runner: "addQueryChunk(session, 'Hello')"
    Runner->>JNI: "nativeAddQueryChunk(sessionHandle, 'Hello')"
    
    App->>JavaAPI: "generateResponseAsync()"
    JavaAPI->>Runner: "predictAsync(session)"
    Runner->>JNI: "nativePredictAsync(sessionHandle, callbackHandle)"
    
    Note over JNI: "Engine generates tokens asynchronously"
    
    JNI-->>Runner: "onProgress(responseBytes)"
    Runner->>JavaAPI: "parseResponse(responseBytes)"
    JavaAPI-->>App: "ProgressListener.onProgress(token)"
```

- The API user calls `addQueryChunk()` on the session which forwards to `LlmTaskRunner.nativeAddQueryChunk`.
- When response generation is requested asynchronously, `LlmTaskRunner.nativePredictAsync` is invoked passing a callback handle.
- The native engine streams tokens to the Java listener via JNI callbacks.
- The Java layer parses the protobuf bytes into `LlmResponseContext` objects and notifies application listeners of partial and final results.

Sources:  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:114-122](),  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:174-176](),  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:55-57]()

## Configuration and Backend Support

The Android LLM APIs expose configuration options controlling backend selection, sampling parameters, LoRA model ranks, and multi-modal support.

| Feature                  | Code Entity / Enum                                     | Description                                                                                         |
|--------------------------|-------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| **Backend**              | `LlmInference.Backend` enum                            | `CPU`, `GPU`, or `DEFAULT` backend selection. Controls hardware used for inference.                  |
| **Sampling Parameters**  | `LlmInferenceSessionOptions` fields                    | Parameters like `topK`, `topP`, `temperature`, and `randomSeed` that tune token sampling behavior.   |
| **LoRA Support**         | `LlmModelSettings.supportedLoraRanks`                  | The list of LoRA ranks supported by the model and `LlmSessionConfig.loraPath` to load LoRA at runtime. |
| **Vision & Audio Models** | VisionModelOptions & AudioModelOptions embedded in `LlmInferenceOptions` | Paths for additional vision encoder/adapter and audio model inputs for multi-modal inference. |

LoRA is currently supported only on GPU models and allows injecting adaptation weights at session creation time. These options are constructed via protobuf builders internally.

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:51-60](), [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:69-106](), [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/jni/proto/llm_options.proto:23-157]()

## Build System (AAR Packaging)

MediaPipe packages the entire Android LLM inference system as an AAR for easy integration.

- **JNI Library:** The native inference engine is compiled and packaged as `llm_inference_engine_jni` shared library. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD:22-26]()
- **Java Sources and Protos:** The `tasks_genai_aar_library` compiles Java sources and proto-generated Java classes for LLM options and response context. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD:28-53]()
- **AAR Build Macro:** Bazel macro `mediapipe_build_aar_with_jni` combines the JNI library and Java code into a single `.aar` artifact named `tasks_genai`. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD:55-58]()

Sources:  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD]()

---

