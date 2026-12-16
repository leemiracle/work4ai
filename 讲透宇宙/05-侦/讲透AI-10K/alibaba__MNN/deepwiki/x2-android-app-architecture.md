<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page Android App Architecture · fetched 2026-11-19 -->

# Android App Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/Android/MnnLlmChat/README.md](apps/Android/MnnLlmChat/README.md)
- [apps/Android/MnnLlmChat/README_CN.md](apps/Android/MnnLlmChat/README_CN.md)
- [apps/Android/MnnLlmChat/app/build.gradle](apps/Android/MnnLlmChat/app/build.gradle)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json](apps/Android/MnnLlmChat/app/src/main/assets/model_market.json)
- [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt](apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt)
- [apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_jni.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_jni.cpp)
- [apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_session.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_session.cpp)
- [apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_session.h](apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_session.h)
- [apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp)
- [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp)
- [apps/Android/MnnLlmChat/app/src/main/cpp/third_party/nlohmann/json.hpp](apps/Android/MnnLlmChat/app/src/main/cpp/third_party/nlohmann/json.hpp)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/GenerateResultProcessor.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/GenerateResultProcessor.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatViewHolders.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatViewHolders.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/model/ChatDataItem.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/model/ChatDataItem.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/AudioDataListener.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/AudioDataListener.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/ChatService.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/ChatService.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/DiffusionMemoryMode.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/DiffusionMemoryMode.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/DropDownLineView.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/DropDownLineView.kt)
- [apps/Android/MnnLlmChat/app/src/main/res/drawable/baseline_arrow_drop_up_24.xml](apps/Android/MnnLlmChat/app/src/main/res/drawable/baseline_arrow_drop_up_24.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/drawable/bg_filter_chip.xml](apps/Android/MnnLlmChat/app/src/main/res/drawable/bg_filter_chip.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/drawable/ic_arrow_drop_down.xml](apps/Android/MnnLlmChat/app/src/main/res/drawable/ic_arrow_drop_down.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/activity_main.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/activity_main.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/activity_select_text.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/activity_select_text.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_modellist.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_modellist.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/item_holder_assistant.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/item_holder_assistant.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/layout_toolbar_filters_content.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/layout_toolbar_filters_content.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/menu/chat_context_menu_user.xml](apps/Android/MnnLlmChat/app/src/main/res/menu/chat_context_menu_user.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/android/main/MainActivityClickBindingTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/android/main/MainActivityClickBindingTest.kt)
- [apps/Android/MnnLlmChat/scripts/release.sh](apps/Android/MnnLlmChat/scripts/release.sh)

</details>



## Purpose and Scope

This document describes the technical architecture of the MNN Chat Android application, including its Kotlin/Compose UI layer, JNI bridge, service architecture, and foreground download service. The application provides on-device LLM inference with multimodal support (text, image, audio, video) and hardware acceleration options (CPU, OpenCL, Qualcomm NPU via QNN).

## Application Architecture Overview

The Android application follows a layered architecture with clear separation between presentation, business logic, native execution, and background services:

```mermaid
graph TB
    subgraph "Presentation Layer (Kotlin/Compose)"
        MainActivity["MainActivity<br/>(Entry & Navigation)"]
        ChatActivity["ChatActivity<br/>(Chat UI)"]
        ChatListComponent["ChatListComponent<br/>(RecyclerView Management)"]
        VoiceChatFragment["VoiceChatFragment<br/>(Multimodal Interface)"]
    end
    
    subgraph "Business Logic Layer"
        ChatPresenter["ChatPresenter<br/>(LLM Orchestration)"]
        GenerateResultProcessor["GenerateResultProcessor<br/>(Stream Parsing)"]
        ModelListManager["ModelListManager<br/>(Local Inventory)"]
        ModelRepository["ModelRepository<br/>(Market Data)"]
    end
    
    subgraph "Service & Data Layer"
        DownloadForegroundService["DownloadForegroundService<br/>(Foreground Sync)"]
        ChatDataManager["ChatDataManager<br/>(SQLite/History)"]
        ChatService["ChatService<br/>(Session Provider)"]
    end
    
    subgraph "Native Integration Layer (JNI/C++)"
        JNILayer["llm_mnn_jni.cpp<br/>(JNI Bridge)"]
        LlmSessionNative["mls::LlmSession<br/>(C++ Wrapper)"]
        QnnModule["QnnModule<br/>(NPU Library Loader)"]
    end
    
    subgraph "MNN Core Engine"
        LlmEngine["MNN::Transformer::Llm"]
        Backends["Backends<br/>(CPU/OpenCL/QNN)"]
    end
    
    MainActivity --> ChatPresenter
    ChatActivity --> ChatPresenter
    ChatPresenter --> ChatService
    ChatPresenter --> JNILayer
    JNILayer --> LlmSessionNative
    LlmSessionNative --> LlmEngine
    LlmEngine --> Backends
```

**Sources:** [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:71-98](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt:34-45](), [apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp:78-141](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:67-85]()

## Presentation Layer: Activity and Navigation

The application utilizes a hybrid of traditional Activities and Fragments with a focus on component-based UI management.

### MainActivity and Navigation
`MainActivity` serves as the primary container using a `FullScreenDrawerLayout` and `BottomTabBar` ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:69-84]()). It coordinates several key fragments:
*   **ModelMarketFragment**: Displays models available for download from CDN/ModelScope/HuggingFace ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:40-41]()).
*   **ModelListFragment**: Manages locally downloaded models ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:39-39]()).
*   **ChatHistoryFragment**: Provides access to previous sessions stored in the local database ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:37-37]()).

### ChatActivity Lifecycle
`ChatActivity` is the dedicated interface for active inference. It initializes the UI and native sessions in a specific sequence:
1.  **onCreate**: Extracts `modelId` and `modelName` from intent ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:118-123]()).
2.  **setupView**: Configures `ChatInputComponent` and `ChatListComponent` ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:144-169]()).
3.  **setupSession**: Invokes `ChatPresenter.createSession()` to prepare the inference engine ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:140-140]()).

**Sources:** [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:67-122](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:111-142]()

## Business Logic and Service Architecture

### ChatPresenter and Session Management
The `ChatPresenter` acts as the controller for LLM orchestration. It handles the transition between different model types:
*   **Diffusion/Sana**: Uses `ChatService.provide().createSession()` for image generation models ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt:114-118]()).
*   **LLM**: Uses `ServiceLocator.getLlmRuntimeController().ensureSession()` to manage text/multimodal LLM sessions, supporting session reuse to prevent redundant reloads ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt:120-133]()).

### Model Market and Download Service
The application uses a `model_market.json` asset to define the remote model catalog, including metadata like `vendor`, `size_gb`, and download `sources` ([apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:46-65]()).
*   **ModelDownloadManager**: Orchestrates downloads from HuggingFace or ModelScope ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:32-33]()).
*   **Foreground Service**: A background service (declared as `dataSync` in the manifest) ensures large model files (multi-GB) continue downloading even if the UI is backgrounded.

**Sources:** [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt:88-139](), [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:1-65]()

## JNI Bridge and Native Layer

The bridge between Kotlin and the C++ MNN LLM engine is implemented in `llm_mnn_jni.cpp` and `llm_session.cpp`.

### Native Session Lifecycle
1.  **initNative**: Creates a `mls::LlmSession` on the heap. It takes the model directory, history, and configuration JSON ([apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp:91-141]()).
2.  **submitNative**: Forwards the user prompt to the native `Response()` method. It manages a `progressListener` to stream tokens back to the JVM ([apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp:144-162]()).

### Android Stepping Logic
Due to the use of a prebuilt `libMNN.so`, the native layer includes a specialized `restoreAndroidSteppingStatusIfNeeded` function. This manually resets the `LlmStatus` to `RUNNING` if the engine reports completion after a single token step, ensuring the generator can continue for multiple turns in the Android environment ([apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:28-43]()).

```mermaid
graph LR
    subgraph "Code Entity Space"
        K_LlmSession["LlmSession.kt"]
        J_Bridge["llm_mnn_jni.cpp"]
        C_Session["mls::LlmSession"]
        C_Llm["MNN::Transformer::Llm"]
    end
    
    K_LlmSession -- "initNative()" --> J_Bridge
    J_Bridge -- "new mls::LlmSession()" --> C_Session
    C_Session -- "Llm::create()" --> C_Llm
    K_LlmSession -- "submitNative()" --> J_Bridge
    J_Bridge -- "LlmSession::Response()" --> C_Session
```

**Sources:** [apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp:91-162](), [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:28-115]()

## Hardware Acceleration: QNN Integration

The application integrates Qualcomm's QNN (Qualcomm AI Stack) for NPU acceleration.
*   **QnnModule**: Detects the SoC model (e.g., SM8650) and maps it to the appropriate Hexagon architecture (e.g., V75) ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:58-58]()).
*   **Dynamic Loading**: QNN libraries are loaded dynamically at runtime.
*   **Build Configuration**: The app is built with `MNN_OPENCL=true` and `MNN_ARM82=true` to provide fallback and complementary acceleration paths ([apps/Android/MnnLlmChat/README.md:53-53]()).

## Build System and Page Size Support
The Android app supports the 16KB page size requirement for Android 15+ devices.
*   **CMake**: Configured with `-DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON` ([apps/Android/MnnLlmChat/app/build.gradle:79-81]()).
*   **Linker Flags**: Uses `-Wl,-z,max-page-size=16384` for native libraries ([apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt:43-43]()).

**Sources:** [apps/Android/MnnLlmChat/app/build.gradle:79-81](), [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt:42-44](), [apps/Android/MnnLlmChat/README.md:53-55]()

---

