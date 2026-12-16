<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · extra page Voice Assistant · fetched 2026-11-19 -->

# Voice Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Models/ChatNotificationNames.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Models/ChatNotificationNames.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Documents.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Documents.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Events.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Events.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+ModelManagement.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+ModelManagement.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Vision.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Vision.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatDetailsView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatDetailsView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelListViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelListViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionRows.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionRows.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelStatusComponents.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelStatusComponents.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/SimplifiedModelsView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/SimplifiedModelsView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/ToolSettingsView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/ToolSettingsView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/STTViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/STTViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/SpeechToTextView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/SpeechToTextView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/TTSViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/TTSViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/TextToSpeechView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/TextToSpeechView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VADViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VADViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceComponentViewModelBase.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceComponentViewModelBase.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/AdaptiveLayout.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/AdaptiveLayout.swift)
- [sdk/runanywhere-react-native/packages/core/ios/KeychainManager.swift](sdk/runanywhere-react-native/packages/core/ios/KeychainManager.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift)

</details>



## Purpose and Scope

This document describes the Voice Assistant feature in the iOS example application. The Voice Assistant provides an integrated conversational AI experience by orchestrating three models (Speech-to-Text, Language Model, and Text-to-Speech) through a hands-free voice interface.

The Voice Assistant differs from the standalone STT, TTS, and Chat features by automatically managing the complete turn-based conversation flow: capturing audio, transcribing speech, generating responses, synthesizing audio, and playing it back—all without manual intervention between steps. The feature includes visual feedback through an animated particle system and supports both iOS and macOS platforms.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:1-561]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "View Layer"
        VAV["VoiceAssistantView<br/>(SwiftUI)"]
        VPSV["VoiceAISetupCard<br/>(Setup UI)"]
        iOS["iOSContent<br/>(iPhone/iPad UI)"]
        macOS["macOSContent<br/>(macOS UI)"]
        PV["VoiceAssistantParticleView<br/>(Metal visualization)"]
        MSS["ModelSelectionSheet<br/>(Model Picker)"]
    end
    
    subgraph "ViewModel Layer"
        VAVM["VoiceAgentViewModel<br/>(@StateObject)"]
        SessionState["sessionState"]
        ModelStates["sttModel, llmModel, ttsModel<br/>sttModelState, llmModelState, ttsModelState"]
        Transcript["currentTranscript<br/>assistantResponse"]
        AudioLevel["audioLevel<br/>isSpeechDetected"]
    end
    
    subgraph "SDK Layer"
        StartConv["RunAnywhere.startVoiceConversation()"]
        StopConv["RunAnywhere.stopVoiceConversation()"]
        Events["RunAnywhere.events<br/>(EventBus)"]
        LoadSTT["RunAnywhere.loadModel() (STT)"]
        LoadLLM["RunAnywhere.loadModel() (LLM)"]
        LoadTTS["RunAnywhere.loadModel() (TTS)"]
    end
    
    subgraph "Pipeline Components"
        VAD["VAD<br/>(Voice Activity Detection)"]
        STT["STT Model<br/>(Whisper/ONNX)"]
        LLM["LLM Model<br/>(llama.cpp)"]
        TTS["TTS Model<br/>(Piper/System TTS)"]
    end
    
    VAV -->|"Conditional render"| VPSV
    VAV -->|"Conditional render"| iOS
    VAV -->|"Conditional render"| macOS
    iOS --> PV
    VAV --> MSS
    
    VAV -->|"@StateObject"| VAVM
    VAVM --> SessionState
    VAVM --> ModelStates
    VAVM --> Transcript
    VAVM --> AudioLevel
    
    VAVM -->|"Calls"| StartConv
    VAVM -->|"Calls"| StopConv
    VAVM -->|"Subscribes to"| Events
    VAVM -->|"Loads models"| LoadSTT
    VAVM -->|"Loads models"| LoadLLM
    VAVM -->|"Loads models"| LoadTTS
    
    StartConv --> VAD
    VAD --> STT
    STT --> LLM
    LLM --> TTS
    TTS -->|"Audio playback"| iOS
```

**Diagram: Voice Assistant Component Architecture**

The Voice Assistant is implemented as a SwiftUI MVVM architecture:

1.  **View Layer**: Conditionally renders setup view or main voice interface based on model availability, with platform-specific layouts for iOS and macOS
2.  **ViewModel Layer**: Manages state using `@Published` properties and coordinates SDK voice session lifecycle
3.  **SDK Layer**: Provides voice session APIs and event streaming for real-time updates

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:7-63](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:164-342]()

---

## View Component Structure

The `VoiceAssistantView` serves as the top-level entry point and conditionally renders different UI states based on model availability:

```mermaid
stateDiagram-v2
    [*] --> ModelsNotLoaded: allModelsLoaded == false
    [*] --> ModelsLoaded: allModelsLoaded == true
    
    state ModelsNotLoaded {
        [*] --> setupView
        setupView --> ModelSelectionSheet: Tap model card
        ModelSelectionSheet --> setupView: Model selected
        setupView --> [*]: All 3 models loaded
    }
    
    state ModelsLoaded {
        [*] --> mainVoiceUI
        mainVoiceUI --> VoiceSessionActive: startConversation()
        VoiceSessionActive --> mainVoiceUI: stopConversation()
        mainVoiceUI --> modelSelectionSheet: Tap cube icon
        modelSelectionSheet --> mainVoiceUI: Done
    }
```

**Diagram: Voice Assistant View State Machine**

### Key Components

| Component | File Location | Purpose |
|-----------|--------------|---------|
| `VoiceAssistantView` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:7-63]() | Top-level SwiftUI view, manages navigation and model selection sheets |
| `setupView` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:187-193]() | Setup UI shown when models not loaded, displays `VoiceAISetupCard` |
| `mainVoiceUI` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:195-219]() | Main voice interface with particle animation and conversation area |
| `iOSContent` / `macOSContent` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:27-32]() | Platform-specific layouts for iOS and macOS |
| `VoiceAssistantParticleView` | Referenced in [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:200-211]() | Metal-based animated particle visualization |

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:7-219]()

---

## Three-Model Pipeline Setup

The Voice Assistant requires three models to function:

1.  **STT Model** (Speech Recognition): Converts spoken audio to text
2.  **LLM Model** (Language Model): Processes transcription and generates response
3.  **TTS Model** (Text-to-Speech): Converts response text back to audio

```mermaid
graph LR
    subgraph "VoiceAISetupCard"
        MSC1["ModelSetupCard<br/>Step 1: Speech Recognition<br/>Icon: waveform<br/>Color: statusGreen"]
        MSC2["ModelSetupCard<br/>Step 2: Language Model<br/>Icon: brain<br/>Color: primaryAccent"]
        MSC3["ModelSetupCard<br/>Step 3: Text to Speech<br/>Icon: speaker.wave.2<br/>Color: primaryPurple"]
        BTN["Button: Start Voice Assistant<br/>Disabled: !allModelsLoaded"]
    end
    
    MSC1 -->|"onChangeSTT"| MSBS1["ModelSelectionSheet<br/>context: .stt"]
    MSC2 -->|"onChangeLLM"| MSBS2["ModelSelectionSheet<br/>context: .llm"]
    MSC3 -->|"onChangeTTS"| MSBS3["ModelSelectionSheet<br/>context: .tts"]
    
    MSBS1 -->|"viewModel.setSTTModel()"| VAVM["VoiceAgentViewModel"]
    MSBS2 -->|"viewModel.setLLMModel()"| VAVM
    MSBS3 -->|"viewModel.setTTSModel()"| VAVM
    
    VAVM -->|"@Published"| States["sttModel, llmModel, ttsModel<br/>sttModelState, llmModelState, ttsModelState"]
```

**Diagram: Model Selection Flow**

### Model State Management

Each model tracks both selection state and loading state:

| State | Type | Purpose |
|-------|------|---------|
| `sttModel` | `SelectedModelInfo?` | Selected STT model info (framework, name, modelId) |
| `llmModel` | `SelectedModelInfo?` | Selected LLM model info |
| `ttsModel` | `SelectedModelInfo?` | Selected TTS model info |
| `sttModelState` | `ModelLoadState` | STT loading status (.notLoaded, .loading, .loaded, .error) |
| `llmModelState` | `ModelLoadState` | LLM loading status |
| `ttsModelState` | `ModelLoadState` | TTS loading status |
| `allModelsLoaded` | `Bool` (computed) | true when all three models have state .loaded |

The `VoiceAISetupCard` (defined in `ModelStatusComponents.swift`) displays the model setup status with visual feedback:

-   **Not Configured**: Gray card with select button
-   **Configured but Not Loaded**: Border with modality color, loading indicator
-   **Loaded**: Green border with checkmark icon

The Start Voice Assistant button is only enabled when `allModelsLoaded` returns true.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:187-193](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:439-503](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelStatusComponents.swift:354-476]()

---

## Voice Pipeline Flow

Once all models are loaded, the Voice Assistant manages a continuous conversation loop:

```mermaid
sequenceDiagram
    participant User
    participant VAVM as VoiceAgentViewModel
    participant SDK as RunAnywhere SDK
    participant Events as EventBus
    participant Audio as AudioCaptureManager
    
    User->>VAVM: startConversation()
    VAVM->>VAVM: sessionState = .connecting
    VAVM->>SDK: RunAnywhere.startVoiceConversation()
    SDK-->>VAVM: Success
    VAVM->>VAVM: sessionState = .listening
    
    loop Voice Session Active
        Audio->>SDK: Audio buffer capture
        SDK->>SDK: VAD detects speech
        
        alt Speech detected
            SDK->>Events: voiceagent_listening event
            Events->>VAVM: Update isSpeechDetected = true
            VAVM->>VAVM: Update UI (pulsing mic)
        end
        
        alt Speech complete (silence detected)
            SDK->>SDK: STT → transcription
            SDK->>Events: voiceagent_transcription event
            Events->>VAVM: currentTranscript = text
            
            SDK->>SDK: LLM → response
            SDK->>Events: voiceagent_response_start event
            VAVM->>VAVM: sessionState = .processing
            
            loop Response streaming
                SDK->>Events: voiceagent_response_chunk event
                Events->>VAVM: Append to assistantResponse
            end
            
            SDK->>SDK: TTS → synthesized audio
            SDK->>Events: voiceagent_audio_playback_start event
            VAVM->>VAVM: sessionState = .speaking
            
            SDK->>Audio: Play synthesized audio
            
            Audio-->>SDK: Playback complete
            SDK->>Events: voiceagent_audio_playback_end event
            VAVM->>VAVM: sessionState = .listening
        end
    end
    
    User->>VAVM: stopConversation()
    VAVM->>SDK: RunAnywhere.stopVoiceConversation()
    VAVM->>VAVM: sessionState = .disconnected
```

**Diagram: Voice Pipeline Event-Driven Flow**

### Audio Specifications

The SDK handles audio capture internally with the following specifications (typical for iOS voice capture):

| Parameter | Value |
|-----------|-------|
| Sample Rate | 16,000 Hz |
| Format | PCM 16-bit |
| Channels | Mono |

The audio level visualization is updated via events from the SDK with RMS (Root Mean Square) values normalized to 0.0-1.0.

### Session State Transitions

The voice session progresses through these states:

| State | Description | Visual Feedback |
|-------|-------------|-----------------|
| `.disconnected` | No active session | Microphone button inactive |
| `.connecting` | Initializing session | Loading indicator |
| `.listening` | Waiting for speech | Pulsing microphone when speech detected |
| `.processing` | LLM generating response | Thinking animation |
| `.speaking` | Playing TTS audio | Speaking animation |

State transitions are managed by event subscriptions to the SDK's `RunAnywhere.events` EventBus.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:45-48](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:115-138]()

---

## State Management

The `VoiceAgentViewModel` exposes several `@Published` properties that represent the current state of the voice assistant:

```swift
@Published private(set) var sessionState: VoiceSessionState = .disconnected
@Published private(set) var isInitialized = false
@Published private(set) var audioLevel: Float = 0.0
@Published private(set) var currentStatus = "Initializing..."
@Published private(set) var errorMessage: String?
@Published private(set) var currentTranscript = ""
@Published private(set) var assistantResponse = ""
@Published private(set) var isSpeechDetected = false

// Model Selection State
@Published var sttModel: SelectedModelInfo?
@Published var llmModel: SelectedModelInfo?
@Published var ttsModel: SelectedModelInfo?
@Published var vadModel: SelectedModelInfo?

// Model Loading States
@Published private(set) var sttModelState: ModelLoadState = .notLoaded
@Published private(set) var llmModelState: ModelLoadState = .notLoaded
@Published private(set) var ttsModelState: ModelLoadState = .notLoaded
```

### Session State Enum

```swift
enum VoiceSessionState: String, CaseIterable, Identifiable {
    case disconnected
    case connecting
    case connected
    case listening
    case processing
    case speaking
    case error

    var id: String { rawValue }
    var displayName: String {
        switch self {
        case .disconnected: return "Disconnected"
        case .connecting: return "Connecting"
        case .connected: return "Connected"
        case .listening: return "Listening"
        case .processing: return "Processing"
        case .speaking: return "Speaking"
        case .error: return "Error"
        }
    }
}
```

### Model Load State Enum

```swift
enum ModelLoadState: String, CaseIterable, Identifiable {
    case notLoaded
    case loading
    case loaded
    case error

    var id: String { rawValue }
    var isLoaded: Bool { self == .loaded }
    var isLoading: Bool { self == .loading }
    var isError: Bool { self == .error }
}
```

The `allModelsLoaded` computed property determines whether the main UI should be shown:

```swift
var allModelsLoaded: Bool {
    sttModelState.isLoaded && llmModelState.isLoaded && ttsModelState.isLoaded
}
```

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:45-107](), [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift:10-29](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelStatusComponents.swift:10-24]()

---

## Audio Processing Implementation

The core audio processing logic handles capturing, buffering, and triggering pipeline execution. In the iOS example app, the `VoiceAgentViewModel` delegates the actual audio capture to `AudioCaptureManager` and the SDK's `RunAnywhere.startVoiceConversation()` API. The ViewModel primarily orchestrates the UI state based on events from the SDK.

```mermaid
flowchart TD
    Start["startConversation()"] --> VAVM_Connecting["VoiceAgentViewModel<br/>sessionState = .connecting"]
    VAVM_Connecting --> SDK_StartVoice["RunAnywhere.startVoiceConversation()"]
    SDK_StartVoice --> AudioCapture["AudioCaptureManager<br/>(Internal to SDK)"]
    AudioCapture --> VAD["VAD<br/>(Internal to SDK)"]
    VAD --> STT["STT Model<br/>(Internal to SDK)"]
    STT --> LLM["LLM Model<br/>(Internal to SDK)"]
    LLM --> TTS["TTS Model<br/>(Internal to SDK)"]
    
    SDK_StartVoice -- "Success" --> VAVM_Listening["VoiceAgentViewModel<br/>sessionState = .listening"]
    
    subgraph "SDK Event Stream"
        direction LR
        SDK_Events["RunAnywhere.events.voiceAgent"]
        SDK_Events --> Event_Listening["voiceagent_listening"]
        SDK_Events --> Event_Transcription["voiceagent_transcription"]
        SDK_Events --> Event_ResponseStart["voiceagent_response_start"]
        SDK_Events --> Event_ResponseChunk["voiceagent_response_chunk"]
        SDK_Events --> Event_AudioPlaybackStart["voiceagent_audio_playback_start"]
        SDK_Events --> Event_AudioPlaybackEnd["voiceagent_audio_playback_end"]
        SDK_Events --> Event_Error["voiceagent_error"]
    end
    
    Event_Listening --> VAVM_SpeechDetected["VAVM: isSpeechDetected = true"]
    Event_Transcription --> VAVM_UpdateTranscript["VAVM: currentTranscript = text"]
    Event_ResponseStart --> VAVM_Processing["VAVM: sessionState = .processing"]
    Event_ResponseChunk --> VAVM_AppendResponse["VAVM: assistantResponse += chunk"]
    Event_AudioPlaybackStart --> VAVM_Speaking["VAVM: sessionState = .speaking"]
    Event_AudioPlaybackEnd --> VAVM_Listening_Resume["VAVM: sessionState = .listening"]
    Event_Error --> VAVM_Error["VAVM: errorMessage = error"]
    
    VAVM_SpeechDetected --> UI_PulsingMic["UI: Pulsing Microphone"]
    VAVM_UpdateTranscript --> UI_Transcript["UI: Display Transcript"]
    VAVM_AppendResponse --> UI_Response["UI: Display Streaming Response"]
    VAVM_Processing --> UI_Thinking["UI: Thinking Animation"]
    VAVM_Speaking --> UI_Speaking["UI: Speaking Animation"]
    VAVM_Error --> UI_Error["UI: Display Error"]
    
    Stop["stopConversation()"] --> SDK_StopVoice["RunAnywhere.stopVoiceConversation()"]
    SDK_StopVoice --> VAVM_Disconnected["VoiceAgentViewModel<br/>sessionState = .disconnected"]
```

**Diagram: Voice Agent ViewModel Interaction with SDK**

### Key Methods in `VoiceAgentViewModel`

| Method | Location | Purpose |
|--------|----------|---------|
| `startConversation()` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:300-326]() | Initiates the voice conversation by calling `RunAnywhere.startVoiceConversation()` and sets up event subscriptions. |
| `stopConversation()` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:328-350]() | Stops the voice conversation by calling `RunAnywhere.stopVoiceConversation()` and cleans up resources. |
| `handleVoiceAgentEvent(_:)` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:352-438]() | Processes incoming `RAVoiceEvent`s from the SDK, updating UI state based on event type (e.g., `voiceagent_transcription`, `voiceagent_response_chunk`). |
| `setSTTModel(_:)`, `setLLMModel(_:)`, `setTTSModel(_:)` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:440-503]() | Loads the specified models using `RunAnywhere.loadModel()` and updates the ViewModel's model state. |

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:300-503]()

---

## SDK Integration and Event Handling

The Voice Assistant uses the RunAnywhere SDK's voice conversation APIs which handle audio capture, VAD, and pipeline orchestration internally:

### Core Voice APIs

| API | Description |
|-----|-------------|
| `RunAnywhere.startVoiceConversation()` | [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift:1000-1002]() | Starts continuous voice session with automatic audio capture and VAD |
| `RunAnywhere.stopVoiceConversation()` | [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift:1004-1006]() | Stops the voice session and releases audio resources |
| `RunAnywhere.events` | [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift:129-130]() | EventBus that emits real-time events during voice sessions |

### Event Subscription

The ViewModel subscribes to SDK events to receive pipeline updates:

```mermaid
flowchart LR
    SDK["RunAnywhere.events.voiceAgent"]
    Listen["voiceagent_listening"]
    Trans["voiceagent_transcription"]
    RespStart["voiceagent_response_start"]
    RespChunk["voiceagent_response_chunk"]
    RespEnd["voiceagent_response_end"]
    AudioStart["voiceagent_audio_playback_start"]
    AudioEnd["voiceagent_audio_playback_end"]
    Error["voiceagent_error"]
    
    SDK --> Listen
    SDK --> Trans
    SDK --> RespStart
    SDK --> RespChunk
    SDK --> RespEnd
    SDK --> AudioStart
    SDK --> AudioEnd
    SDK --> Error
    
    Listen -->|"Update isSpeechDetected"| VM["VoiceAgentViewModel"]
    Trans -->|"Update currentTranscript"| VM
    RespStart -->|"sessionState = .processing"| VM
    RespChunk -->|"Append to assistantResponse"| VM
    RespEnd -->|"Complete response"| VM
    AudioStart -->|"sessionState = .speaking"| VM
    AudioEnd -->|"sessionState = .listening"| VM
    Error -->|"Update errorMessage"| VM
```

**Diagram: Event-Driven Pipeline Updates**

### Key ViewModel Methods

| Method | Purpose |
|--------|---------|
| `initialize()` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:211-229]() | Initializes SDK and sets up event subscriptions |
| `startConversation()` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:300-326]() | Calls SDK to start voice session |
| `stopConversation()` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:328-350]() | Calls SDK to stop voice session |
| `setSTTModel()` / `setLLMModel()` / `setTTSModel()` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:440-503]() | Loads respective models via SDK APIs |
| `refreshComponentStatesFromSDK()` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:231-298]() | Syncs model load states with SDK |
| `cleanup()` | [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:505-514]() | Cancels event subscriptions |

The SDK handles all audio capture, VAD thresholding, silence detection, and pipeline orchestration internally. The ViewModel only manages UI state based on events.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:50-61](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:211-514]()

---

## Main Voice UI Components

### Platform-Specific Layouts

The Voice Assistant provides optimized UIs for iOS and macOS:

#### iOS Layout

The iOS layout features a centered particle visualization with an overlay for controls:

```mermaid
graph TB
    Main["ZStack (Full Screen)"]
    BG["VoiceAssistantParticleView<br/>(Centered background)"]
    Overlay["VStack Overlay"]
    Header["iOSHeader<br/>(Model selection + Info button)"]
    ConvArea["iOSConversationArea<br/>(Hidden - messages shown as toast)"]
    CtrlArea["iOSControlArea<br/>(Bottom controls)"]
    
    Main --> BG
    Main --> Overlay
    Overlay --> Header
    Overlay --> ConvArea
    Overlay --> CtrlArea
    
    CtrlArea --> ErrMsg["Error message (if any)"]
    CtrlArea --> RespScroll["Scrollable markdown response"]
    CtrlArea --> MicBtn["Mic button section"]
    CtrlArea --> InstrText["Instruction text"]
```

**Diagram: iOS Voice UI Hierarchy**

The iOS UI uses a toast-style display where the assistant's response appears as scrollable markdown text above the microphone button, rather than a traditional chat bubble layout.

#### macOS Layout

The macOS layout uses a traditional desktop application structure:

```mermaid
graph TB
    Main["VStack (Full Height)"]
    Toolbar["macOSToolbar<br/>(Models button + Status + Info button)"]
    Divider["Divider"]
    ModelInfo["modelInfoSection<br/>(Collapsible)"]
    ConvArea["macOSConversationArea<br/>(ScrollView with bubbles)"]
    CtrlArea["controlArea<br/>(Bottom controls)"]
    
    Main --> Toolbar
    Main --> Divider
    Main --> ModelInfo
    Main --> ConvArea
    Main --> CtrlArea
    
    ConvArea --> UserBubble["ConversationBubble (User)"]
    ConvArea --> AsstBubble["ConversationBubble (Assistant)"]
```

**Diagram: macOS Voice UI Hierarchy**

The macOS UI displays conversation history as traditional chat bubbles in a scrollable area, similar to desktop messaging applications.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:175-219](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:66-171]()

---

## Microphone Button and Controls

### Microphone Button Component

The microphone button is implemented using the `AdaptiveMicButton` component which adapts to different states:

| State | Appearance | Icon | Behavior |
|-------|------------|------|----------|
| Inactive (disconnected) | Orange, standard size | `mic` | Tap to start conversation |
| Active (listening) | Animated pulse, larger | `mic.fill` | Pulsing when speech detected |
| Loading (connecting/processing) | Orange, standard size | `waveform` | Disabled during processing |
| Active (speaking) | Green, standard size | `speaker.wave.2.fill` | Tap to stop conversation |

The button uses adaptive sizing based on device form factor:

```swift
AdaptiveMicButton(
    isActive: viewModel.isActive,
    isPulsing: viewModel.isSpeechDetected,
    isLoading: viewModel.isProcessing,
    activeColor: viewModel.micButtonColor.swiftUIColor,
    inactiveColor: viewModel.micButtonColor.swiftUIColor,
    icon: viewModel.micButtonIcon
) {
    Task {
        if viewModel.isActive {
            await viewModel.stopConversation()
        } else {
            await viewModel.startConversation()
        }
    }
}
```

### Control Section Layout

The control section at the bottom includes:

1.  **Error Message** (if present): Red text displaying any error
2.  **Scrollable Response** (iOS only): Real-time streaming assistant response with markdown rendering
3.  **Mic Button**: Primary interaction control
4.  **Instruction Text**: Context-appropriate guidance text

The instruction text changes based on state:
-   Idle: "Tap to start conversation"
-   Listening: "Tap to send · Hold to stop"
-   Processing: "Processing your message..."
-   Speaking: "Speaking..."

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:275-318](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:153-190]()

---

## Particle Visualization

The `VoiceAssistantParticleView` provides animated background visualization during voice sessions using Metal for high-performance rendering:

### Animation State Management

The particle animation is controlled by state variables that are updated based on session activity:

| State Variable | Range | Purpose |
|----------------|-------|---------|
| `amplitude` | 0.0 - 1.0 | Audio level, affects particle movement intensity |
| `morphProgress` | 0.0 - 1.0 | Morphs between sphere (0) and ring (1) shapes |
| `scatterAmount` | 0.0 - 1.0 | Random particle displacement for dynamic effect |
| `touchPoint` | SIMD2<Float> | Touch interaction point (unused in current implementation) |

### Animation Logic

The animation updates at 60fps via a timer:

```swift
private func updateAnimation() {
    let isListening = viewModel.sessionState == .listening
    let isSpeaking = viewModel.sessionState == .speaking
    let isActive = isListening || isSpeaking
    let targetMorph: Float = isActive ? 1.0 : 0.0
    
    // Smooth morph transition
    let morphDiff = targetMorph - morphProgress
    morphProgress += morphDiff * 0.04
    
    // Scatter decay
    if scatterAmount > 0.001 {
        scatterAmount *= 0.92
    }
    
    // Audio amplitude handling
    if isListening {
        // Use real audio level from microphone
        amplitude = amplitude * 0.7 + viewModel.audioLevel * 0.3
    } else if isSpeaking {
        // Simulate speech-like pulse
        let time = Float(Date().timeIntervalSinceReferenceDate)
        let basePulse: Float = 0.35
        let primaryWave = sin(time * 3.5) * 0.2
        let secondaryWave = sin(time * 7.0) * 0.1
        let randomNoise = Float.random(in: -0.05...0.15)
        amplitude = amplitude * 0.75 + (basePulse + abs(primaryWave) + abs(secondaryWave) * 0.5 + randomNoise) * 0.25
    }
}
```

### Visual States

| Session State | Morph Target | Amplitude Source | Visual Effect |
|---------------|--------------|------------------|---------------|
| Disconnected | 0.0 (sphere) | Decay to 0 | Static dim sphere |
| Listening | 1.0 (ring) | Real audio input | Reactive to speech |
| Speaking | 1.0 (ring) | Simulated pulse | Rhythmic pulsing |
| Processing | 0.0 (sphere) | Decay | Gentle idle motion |

The particle view is implemented as a Metal-based `UIViewRepresentable` (iOS) or `NSViewRepresentable` (macOS) for optimal performance.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:200-211](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:506-552]()

---

## Model Information Display

The Voice Assistant includes a collapsible model information section that displays which models are currently loaded:

### Toggle Mechanism

```swift
Button(action: {
    withAnimation(.spring(response: 0.3)) {
        showModelInfo.toggle()
    }
}, label: {
    Label(
        showModelInfo ? "Hide Info" : "Show Info",
        systemImage: "info.circle"
    )
})
```

### Model Badge Display

When expanded, the model info section displays three model badges:

```swift
private var modelInfoSection: some View {
    VStack(spacing: 8) {
        HStack(spacing: 15) {
            ModelBadge(
                icon: "brain",
                label: "LLM",
                value: viewModel.llmModel?.name ?? "Not Loaded",
                color: AppColors.primaryAccent
            )
            ModelBadge(
                icon: "waveform",
                label: "STT",
                value: viewModel.sttModel?.name ?? "Not Loaded",
                color: AppColors.statusGreen
            )
            ModelBadge(
                icon: "speaker.wave.2",
                label: "TTS",
                value: viewModel.ttsModel?.name ?? "Not Loaded",
                color: AppColors.primaryPurple
            )
        }
    }
}
```

Each `ModelBadge` displays:
-   **Icon**: SF Symbol representing the modality
-   **Label**: Short text (LLM, STT, TTS)
-   **Value**: Currently loaded model name
-   **Color**: Theme color for the modality

The info section appears below the header and above the conversation area, with a smooth slide-in animation.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:347-373](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:116-127]()

---

## Audio Level Indicator

On iOS, when actively listening, an audio level indicator is displayed showing real-time microphone input levels:

```swift
private var audioLevelIndicator: some View {
    VStack(spacing: 8) {
        HStack(spacing: 6) {
            Circle()
                .fill(AppColors.statusRed)
                .frame(width: 8, height: 8)
            Text("RECORDING")
                .font(.caption2)
                .fontWeight(.bold)
                .foregroundColor(AppColors.statusRed)
        }
        .padding(.horizontal, 8)
        .padding(.vertical, 4)
        .background(AppColors.statusRed.opacity(0.1))
        .cornerRadius(4)

        AdaptiveAudioLevelIndicator(level: viewModel.audioLevel)
    }
}
```

The `AdaptiveAudioLevelIndicator` component displays horizontal bars that animate based on the current audio level (0.0-1.0), providing visual feedback during speech input.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:320-340]()

---

## Navigation Integration

The Voice Assistant is integrated into the app's tab navigation as one of five primary tabs:

```swift
TabView(selection: $selectedTab) {
    // ... other tabs
    
    // Tab 2: Voice - Voice Assistant (hero feature)
    VoiceAssistantView()
        .tabItem {
            Label("Voice", systemImage: "mic.circle")
        }
        .tag(2)
    
    // ... other tabs
}
```

The Voice tab:
-   Uses the `mic.circle` SF Symbol icon
-   Is positioned as the middle tab (index 2) between Vision and More
-   Is designated as a "hero feature" in the tab organization
-   Provides access to the integrated voice conversation experience

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift:30-35]()

---

## Error Handling

The Voice Assistant handles errors through the ViewModel's `errorMessage` property which is displayed in the UI:

```swift
if let error = viewModel.errorMessage {
    Text(error)
        .font(.caption)
        .foregroundColor(AppColors.statusRed)
        .multilineTextAlignment(.center)
        .padding(.horizontal, 20)
}
```

### Error Sources

Errors can occur from:

1.  **SDK Initialization Failures**: Failed to start voice conversation
2.  **Model Loading Failures**: Model failed to load or became unavailable
3.  **Audio Errors**: SDK events with type `voiceagent_error`
4.  **Network Errors**: If using remote API fallback

Errors are displayed as red text above the microphone button and automatically cleared when a new conversation starts successfully.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:277-283](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:57-57]()

---

## Initialization and Lifecycle

### View Lifecycle

The `VoiceAssistantView` manages initialization and cleanup through SwiftUI lifecycle methods:

```swift
.onAppear {
    Task {
        if !viewModel.isInitialized {
            await viewModel.initialize()
        } else {
            viewModel.refreshComponentStatesFromSDK()
        }
    }
}
.onDisappear {
    viewModel.cleanup()
}
```

### ViewModel Initialization

The `initialize()` method sets up the ViewModel:

1.  Marks the ViewModel as initialized [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:211-229]()
2.  Subscribes to SDK events via `RunAnywhere.events` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:221-222]()
3.  Queries current model states from SDK [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:226-227]()
4.  Updates published properties based on SDK state [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:231-298]()

### Model State Synchronization

The `refreshComponentStatesFromSDK()` method syncs with models loaded elsewhere in the app:

-   Queries STT, LLM, and TTS component states from SDK [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:231-298]()
-   Updates `sttModelState`, `llmModelState`, `ttsModelState` accordingly [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:231-298]()
-   Ensures models loaded in Chat or standalone STT/TTS screens are reflected immediately

This prevents requiring users to reselect models if they were already loaded in another part of the app.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:50-61](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:211-298]()

---

## Conversation Management

### Clearing Conversation

Users can clear the conversation history via the clear button:

```swift
func clearConversation() {
    currentTranscript = ""
    assistantResponse = ""
    errorMessage = nil
}
```

The clear button is only visible when a conversation exists:

```swift
if !viewModel.currentTranscript.isEmpty || !viewModel.assistantResponse.isEmpty {
    Button("Clear") {
        viewModel.clearConversation()
    }
    .buttonStyle(.bordered)
    .tint(AppColors.statusRed)
}
```

Unlike the Chat feature, the Voice Assistant does not persist conversation history—it maintains only the current turn's transcript and response in memory.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:516-520](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:375-382]()

---

## Summary

The Voice Assistant feature demonstrates a complete integration of the RunAnywhere SDK's voice capabilities:

-   **Three-Model Architecture**: Requires STT, LLM, and TTS models working together
-   **Automatic Turn Detection**: Uses VAD and silence detection to trigger processing without button presses
-   **Real-Time Audio Processing**: Captures 16kHz audio, processes through pipeline, plays back 22kHz TTS
-   **State-Driven UI**: Conditionally renders setup or active interface based on model availability
-   **Spring-Based Animations**: Provides natural microphone button transitions and particle visualization
-   **Resource Management**: Properly handles audio device lifecycle and event subscription cleanup

The implementation follows SwiftUI best practices with ViewModel architecture and async/await-based operations.

**Sources:** [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:1-561](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:1-570]()

---

