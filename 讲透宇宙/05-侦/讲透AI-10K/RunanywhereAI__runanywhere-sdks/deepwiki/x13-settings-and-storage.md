<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · extra page Settings and Storage · fetched 2026-11-19 -->

# Settings and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Models/BenchmarkTypes.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Models/BenchmarkTypes.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/BenchmarkRunner.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/BenchmarkRunner.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/LLMBenchmarkProvider.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/LLMBenchmarkProvider.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/STTBenchmarkProvider.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/STTBenchmarkProvider.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/TTSBenchmarkProvider.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/TTSBenchmarkProvider.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/VLMBenchmarkProvider.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/VLMBenchmarkProvider.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Utilities/BenchmarkReportFormatter.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Utilities/BenchmarkReportFormatter.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/ViewModels/BenchmarkViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/ViewModels/BenchmarkViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Views/BenchmarkDashboardView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Views/BenchmarkDashboardView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Views/BenchmarkDetailView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Views/BenchmarkDetailView.swift)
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
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/SpeechToTextView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/SpeechToTextView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/TextToSpeechView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/TextToSpeechView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/AdaptiveLayout.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/AdaptiveLayout.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift)

</details>



This document describes the settings and storage management systems in the iOS example application. It covers user-configurable settings (generation parameters, API configuration, logging), model storage management, conversation persistence, and device information display. For model selection and download UI, see [Model Management](). For the overall app structure, see [Application Structure]().

## Purpose and Scope

The settings and storage system provides:
- User-configurable SDK parameters (temperature, max tokens, system prompts)
- API configuration for custom backends
- Storage management for downloaded models and conversations
- Device capability information
- Cache and temporary file cleanup utilities
- A benchmark dashboard for performance testing

The implementation follows MVVM architecture with separate ViewModels for business logic and SwiftUI views for presentation, adapting to both iOS and macOS platforms.

## Settings Architecture

### ViewModel Structure

```mermaid
graph TB
    subgraph "View Layer"
        CombinedSettingsView["CombinedSettingsView"]
        IOSContent["IOSSettingsContent"]
        MacOSContent["MacOSSettingsContent"]
        ApiSheet["ApiConfigurationSheet"]
        ToolSettingsView["ToolSettingsView"]
        BenchmarkDashboardView["BenchmarkDashboardView"]
    end
    
    subgraph "ViewModel Layer"
        SettingsVM["SettingsViewModel<br/>@Published properties<br/>UserDefaults persistence"]
        ToolSettingsVM["ToolSettingsViewModel.shared<br/>Tool registration state"]
        StorageVM["StorageViewModel<br/>Storage metrics<br/>Model operations"]
        BenchmarkVM["BenchmarkViewModel<br/>Benchmark execution & results"]
    end
    
    subgraph "Persistence"
        UserDefaults["UserDefaults.standard<br/>temperature<br/>maxTokens<br/>systemPrompt<br/>analyticsLogToLocal"]
        Keychain["KeychainManager<br/>apiKey<br/>baseURL"]
    end
    
    subgraph "SDK Integration"
        RunAnywhere["RunAnywhere SDK<br/>getStoredModels()<br/>deleteStoredModel()<br/>clearCache()"]
        BenchmarkRunner["BenchmarkRunner<br/>LLMBenchmarkProvider<br/>STTBenchmarkProvider<br/>TTSBenchmarkProvider<br/>VLMBenchmarkProvider"]
    end
    
    CombinedSettingsView --> SettingsVM
    CombinedSettingsView --> ToolSettingsVM
    CombinedSettingsView --> ApiSheet
    CombinedSettingsView --> IOSContent
    CombinedSettingsView --> MacOSContent
    CombinedSettingsView --> BenchmarkDashboardView
    
    IOSContent --> SettingsVM
    MacOSContent --> SettingsVM
    ApiSheet --> SettingsVM
    ToolSettingsView --> ToolSettingsVM
    BenchmarkDashboardView --> BenchmarkVM
    
    SettingsVM --> UserDefaults
    SettingsVM --> Keychain
    StorageVM --> RunAnywhere
    BenchmarkVM --> BenchmarkRunner
    
    SettingsVM -.observes.-> StorageVM
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:1-682](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/ToolSettingsView.swift:1-160](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Views/BenchmarkDashboardView.swift:1-260](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/ViewModels/BenchmarkViewModel.swift:1-260]()

### Settings Data Model

The `SettingsViewModel` manages application settings with the following properties:

| Setting | Type | Storage | Default | Description |
|---------|------|---------|---------|-------------|
| `temperature` | `Double` | UserDefaults | 0.7 | LLM generation temperature (0-2) |
| `maxTokens` | `Int` | UserDefaults | 2000 | Maximum tokens per generation |
| `systemPrompt` | `String` | UserDefaults | "" | Custom system prompt for LLM |
| `analyticsLogToLocal` | `Bool` | UserDefaults | false | Log analytics locally vs server |
| `apiKey` | `String` | Keychain | "" | Custom API key (testing) |
| `baseURL` | `String` | Keychain | "" | Custom base URL (testing) |

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:13-50]()

## Storage Architecture

### File System Organization

```mermaid
graph TB
    subgraph "Application Support Directory"
        AppSupport["Application Support/<br/>com.runanywhere/"]
        ModelsDir["models/<br/>Downloaded GGUF/ONNX models"]
        CacheDir["cache/<br/>Temporary processing files"]
    end
    
    subgraph "Documents Directory"
        Documents["Documents/"]
        ConversationsDir["Conversations/<br/>JSON conversation files"]
        ConvFile1["uuid1.json<br/>Conversation + messages"]
        ConvFile2["uuid2.json<br/>Conversation + messages"]
    end
    
    subgraph "Temporary Directory"
        TempDir["tmp/<br/>Temporary downloads<br/>Processing artifacts"]
    end
    
    AppSupport --> ModelsDir
    AppSupport --> CacheDir
    Documents --> ConversationsDir
    ConversationsDir --> ConvFile1
    ConversationsDir --> ConvFile2
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:21-36]()

### Storage View Model

```mermaid
graph LR
    subgraph "StorageViewModel"
        LoadData["loadData()<br/>Refresh storage metrics"]
        DeleteModel["deleteModel(StoredModel)<br/>Delete from disk"]
        ClearCache["clearCache()<br/>Clear cache directory"]
        CleanTemp["cleanTempFiles()<br/>Remove temp files"]
    end
    
    subgraph "Published State"
        TotalSize["totalStorageSize: Int64"]
        AvailableSpace["availableSpace: Int64"]
        ModelSize["modelStorageSize: Int64"]
        StoredModels["storedModels: [StoredModel]"]
    end
    
    subgraph "SDK Methods"
        GetStored["RunAnywhere.getStoredModels()"]
        DeleteStored["RunAnywhere.deleteModel()"]
        SDKClearCache["RunAnywhere.clearCache()"]
    end
    
    LoadData --> GetStored
    DeleteModel --> DeleteStored
    ClearCache --> SDKClearCache
    
    GetStored --> StoredModels
    GetStored --> ModelSize
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift:1-150](), [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift:183-201]()

## Settings UI Components

### Platform-Specific Layouts

The settings interface adapts to iOS and macOS with distinct layouts:

**iOS Layout** (Form-based):
- Sections with headers/footers
- Native iOS form controls (Slider, Stepper, Toggle)
- NavigationView with toolbar buttons

**macOS Layout** (Card-based):
- Custom card components (`SettingsCard`)
- ScrollView with VStack layout
- Larger spacing and content width constraints

```mermaid
graph TB
    subgraph "CombinedSettingsView"
        PlatformCheck{Platform?}
    end
    
    subgraph "iOS Implementation"
        IOSForm["Form<br/>- Generation Settings Section<br/>- System Prompt Section<br/>- Tool Settings Section<br/>- API Configuration Section<br/>- Logging Section<br/>- About Section<br/>- Benchmark Dashboard"]
    end
    
    subgraph "macOS Implementation"
        MacOSScroll["ScrollView + VStack<br/>Custom Card Layout"]
        GenCard["GenerationSettingsCard"]
        ToolCard["ToolSettingsCard"]
        APICard["APIConfigurationCard"]
        LogCard["LoggingConfigurationCard"]
        AboutCard["AboutCard"]
        BenchmarkCard["BenchmarkDashboardCard"]
    end
    
    PlatformCheck -->|iOS| IOSForm
    PlatformCheck -->|macOS| MacOSScroll
    MacOSScroll --> GenCard
    MacOSScroll --> ToolCard
    MacOSScroll --> APICard
    MacOSScroll --> LogCard
    MacOSScroll --> AboutCard
    MacOSScroll --> BenchmarkCard
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:54-205]()

### Generation Settings Section

Configures LLM generation parameters:

```swift
// Temperature control
Slider(value: $viewModel.temperature, in: 0...2, step: 0.1)

// Max tokens control
Stepper("Max Tokens: \(viewModel.maxTokens)", 
        value: $viewModel.maxTokens, 
        in: 500...20000, 
        step: 500)

// System prompt
TextField("Enter system prompt...", text: $viewModel.systemPrompt, axis: .vertical)
    .lineLimit(3...8)
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:61-86](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:209-258]()

### API Configuration Sheet

Modal sheet for configuring custom backend endpoints (testing/development):

| Field | Input Type | Validation | Storage |
|-------|-----------|------------|---------|
| API Key | `SecureField` | Non-empty | Keychain |
| Base URL | `TextField` (.URL) | Non-empty, valid URL | Keychain |

**Restart Requirement:** Changes require app restart to reinitialize SDK with new configuration.

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:595-682]()

## Model Storage Management

### StoredModel Data Structure

```mermaid
classDiagram
    class StoredModel {
        +String id
        +String name
        +String path
        +Int64 size
        +ModelFormat format
        +InferenceFramework? framework
        +String? description
        +String? checksum
        +Date createdDate
    }
    
    class ModelFormat {
        <<enumeration>>
        GGUF
        ONNX
        CoreML
    }
    
    class InferenceFramework {
        <<enumeration>>
        llamaCpp
        onnx
        foundationModels
        systemTTS
        mlx
        qhexrt
        neurt
    }
    
    StoredModel --> ModelFormat
    StoredModel --> InferenceFramework
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift:10-20]()

### Model Row UI Component

The `StoredModelRow` displays model information with expand/collapse details and delete functionality:

```mermaid
stateDiagram-v2
    [*] --> Collapsed
    Collapsed --> Expanded: Tap Details
    Expanded --> Collapsed: Tap Hide
    
    state Collapsed {
        [*] --> ShowBasicInfo
        ShowBasicInfo: Name, Size, Format, Framework
    }
    
    state Expanded {
        [*] --> ShowDetailedInfo
        ShowDetailedInfo: Description
        ShowDetailedInfo: File Path
        ShowDetailedInfo: Checksum
        ShowDetailedInfo: Created Date
    }
    
    Collapsed --> DeleteConfirm: Tap Delete
    Expanded --> DeleteConfirm: Tap Delete
    DeleteConfirm --> [*]: Confirm
    DeleteConfirm --> Collapsed: Cancel
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageView.swift:346-500]()

### Model Deletion Flow

```mermaid
sequenceDiagram
    participant User
    participant StoredModelRow
    participant Alert
    participant StorageViewModel
    participant SDK as RunAnywhere SDK
    participant FileSystem
    
    User->>StoredModelRow: Tap Delete Button
    StoredModelRow->>Alert: Show Confirmation
    Alert->>User: "Are you sure?"
    User->>Alert: Confirm Delete
    Alert->>StorageViewModel: deleteModel(model)
    StorageViewModel->>SDK: deleteModel(id)
    SDK->>FileSystem: Remove model file
    FileSystem-->>SDK: Success
    SDK-->>StorageViewModel: Deleted
    StorageViewModel->>StorageViewModel: refreshData()
    StorageViewModel-->>StoredModelRow: Update UI
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageView.swift:346-500](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift:100-110]()

## Conversation Persistence

### ConversationStore Architecture

```mermaid
graph TB
    subgraph "ConversationStore @MainActor"
        Conversations["conversations: [Conversation]<br/>@Published in-memory cache"]
        CurrentConv["currentConversation: Conversation?<br/>@Published active conversation"]
        
        CreateConv["createConversation()<br/>Returns new Conversation"]
        UpdateConv["updateConversation()<br/>Saves to disk + updates list"]
        DeleteConv["deleteConversation()<br/>Removes from disk"]
        AddMsg["addMessage(Message, Conversation)<br/>Appends + autosaves"]
        LoadConvs["loadConversations()<br/>Reads JSON files on init"]
    end
    
    subgraph "File System"
        ConvDir["Documents/Conversations/"]
        ConvFile["uuid.json<br/>Encoded Conversation struct"]
    end
    
    subgraph "Conversation Model"
        ConvStruct["Conversation: Codable<br/>id, title, createdAt<br/>updatedAt, messages[]<br/>analytics?, performanceSummary?"]
    end
    
    CreateConv --> CurrentConv
    UpdateConv --> Conversations
    UpdateConv --> ConvFile
    AddMsg --> UpdateConv
    LoadConvs --> ConvDir
    ConvDir --> ConvFile
    ConvFile -.decode.-> ConvStruct
    ConvStruct -.encode.-> ConvFile
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:1-350]()

### Conversation Title Generation

The store implements two-tier title generation:

1.  **Fallback (Immediate):** First 50 characters of user's first message
2.  **Smart Title (Async):** Foundation Models generates concise 2-5 word title after first AI response

```swift
// Fallback title generation
private func generateTitle(from content: String) -> String {
    let maxLength = 50
    let cleaned = content.trimmingCharacters(in: .whitespacesAndNewlines)
    if let newlineIndex = cleaned.firstIndex(of: "\n") {
        let firstLine = String(cleaned[..<newlineIndex])
        return String(firstLine.prefix(maxLength))
    }
    return String(cleaned.prefix(maxLength))
}

// Smart title with Foundation Models (iOS 26+)
private func generateSmartTitleIfNeeded(for conversationId: String) async {
    let titleSession = LanguageModelSession(
        instructions: Instructions("""
            You are an expert at creating descriptive, readable chat titles.
            Generate a clear title (2-5 words) that captures the main topic.
            Respond in the same language as the conversation.
            Only output the title, nothing else.
            """)
    )
    // ... prompt with conversation text
}
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:270-281](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:129-188]()

### Conversation JSON Schema

Each conversation is saved as a separate JSON file:

```json
{
  "id": "uuid-string",
  "title": "Conversation Title",
  "createdAt": "2024-01-15T10:30:00Z",
  "updatedAt": "2024-01-15T10:45:00Z",
  "messages": [
    {
      "id": "msg-uuid",
      "role": "user",
      "content": "Message text",
      "timestamp": "2024-01-15T10:30:00Z",
      "analytics": { /* MessageAnalytics */ }
    }
  ],
  "modelName": "Llama-3.2-1B",
  "frameworkName": "llama.cpp",
  "analytics": { /* ConversationAnalytics */ },
  "performanceSummary": { /* PerformanceSummary */ }
}
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:254-264](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:286-318]()

## Device Information Display

### DeviceInfoService

Singleton service that queries system information for display in model selection and settings:

```mermaid
graph TB
    subgraph "DeviceInfoService.shared"
        DeviceInfo["deviceInfo: SystemDeviceInfo?<br/>@Published"]
        RefreshInfo["refreshDeviceInfo() async"]
    end
    
    subgraph "System APIs"
        Uname["utsname()<br/>Device identifier"]
        Sysctl["sysctlbyname()<br/>Chip info"]
        ProcessInfo["ProcessInfo<br/>Memory, OS version"]
    end
    
    subgraph "SystemDeviceInfo"
        ModelName["modelName: String"]
        ChipName["chipName: String"]
        TotalMem["totalMemory: Int64"]
        AvailMem["availableMemory: Int64"]
        NeuralEngine["neuralEngineAvailable: Bool"]
        OSVer["osVersion: String"]
        AppVer["appVersion: String"]
    end
    
    RefreshInfo --> Uname
    RefreshInfo --> Sysctl
    RefreshInfo --> ProcessInfo
    
    Uname --> ModelName
    Sysctl --> ChipName
    ProcessInfo --> TotalMem
    ProcessInfo --> AvailMem
    ProcessInfo --> NeuralEngine
    ProcessInfo --> OSVer
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/DeviceInfoService.swift:1-174]()

### Device Info Display in UI

Device information appears in multiple contexts:

**ModelSelectionSheet - Device Status Section:**
```swift
Section("Device Status") {
    if let device = deviceInfo.deviceInfo {
        DeviceInfoRow(label: "Model", systemImage: "iphone", value: device.modelName)
        DeviceInfoRow(label: "Chip", systemImage: "cpu", value: device.chipName)
        DeviceInfoRow(
            label: "Memory",
            systemImage: "memorychip",
            value: ByteCountFormatter.string(fromByteCount: device.totalMemory, countStyle: .memory)
        )
        if device.neuralEngineAvailable {
            NeuralEngineRow()
        }
    }
}
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:141-162]()

### Platform-Specific Model Name Mapping (macOS)

On macOS, the service maps hardware identifiers to friendly names:

| Identifier | Friendly Name |
|------------|---------------|
| `Mac14,2` | MacBook Air (M2, 2022) |
| `Mac14,12` | Mac mini (M2, 2023) |
| `Mac15,3` | MacBook Pro 14" (M3, 2023) |
| `Mac16,1` | MacBook Pro 14" (M4, 2024) |
| `Mac16,5` | iMac 24" (M4, 2024) |
| `Mac16,8` | Mac mini (M4, 2024) |

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/DeviceInfoService.swift:80-121]()

## Cache Management

### Cache Clearing Operations

```mermaid
graph LR
    subgraph "User Actions"
        ClearCacheBtn["Clear Cache Button"]
        CleanTempBtn["Clean Temp Files Button"]
    end
    
    subgraph "StorageViewModel"
        ClearCache["clearCache() async"]
        CleanTemp["cleanTempFiles() async"]
    end
    
    subgraph "SDK Operations"
        SDKClearCache["RunAnywhere.clearCache()<br/>Removes cache directory"]
        SDKCleanTemp["FileManager operations<br/>Removes tmp files"]
    end
    
    subgraph "Results"
        RefreshData["refreshData()<br/>Update storage metrics"]
        UpdateUI["Update displayed sizes"]
    end
    
    ClearCacheBtn --> ClearCache
    CleanTempBtn --> CleanTemp
    
    ClearCache --> SDKClearCache
    CleanTemp --> SDKCleanTemp
    
    SDKClearCache --> RefreshData
    SDKCleanTemp --> RefreshData
    RefreshData --> UpdateUI
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageView.swift:244-302]()

### Storage Management Buttons

Platform-adaptive buttons for storage operations:

**iOS (List Section):**
```swift
Section("Storage Management") {
    Button(action: { Task { await viewModel.clearCache() } }) {
        HStack {
            Image(systemName: "trash").foregroundColor(AppColors.primaryRed)
            Text("Clear Cache").foregroundColor(AppColors.primaryRed)
        }
    }
}
```

**macOS (Card with Custom Styling):**
```swift
Button(action: { Task { await viewModel.clearCache() } }) {
    HStack {
        Image(systemName: "trash").foregroundColor(AppColors.primaryRed)
        Text("Clear Cache")
        Spacer()
        Text("Free up space by clearing cached data")
            .font(AppTypography.caption)
            .foregroundColor(AppColors.textSecondary)
    }
}
.buttonStyle(.plain)
.padding(AppSpacing.mediumLarge)
.background(AppColors.badgeRed)
.cornerRadius(AppSpacing.cornerRadiusRegular)
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageView.swift:305-342](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:390-416]()

## Benchmark Dashboard

The Benchmark Dashboard provides a UI to run and view performance benchmarks for different AI modalities.

### BenchmarkViewModel

The `BenchmarkViewModel` orchestrates the execution and display of benchmarks.

```mermaid
graph TD
    subgraph "BenchmarkViewModel"
        StartBenchmark["startBenchmark(type: BenchmarkType)"]
        CancelBenchmark["cancelBenchmark()"]
        RunBenchmark["runBenchmark(provider: BenchmarkProvider)"]
        UpdateProgress["updateProgress(progress: BenchmarkProgress)"]
        UpdateResults["updateResults(results: BenchmarkResults)"]
    end

    subgraph "Published State"
        IsRunning["isRunning: Bool"]
        CurrentProgress["currentProgress: BenchmarkProgress?"]
        LastResults["lastResults: BenchmarkResults?"]
        ErrorMessage["errorMessage: String?"]
    end

    subgraph "Benchmark Providers"
        LLMBenchmarkProvider["LLMBenchmarkProvider"]
        STTBenchmarkProvider["STTBenchmarkProvider"]
        TTSBenchmarkProvider["TTSBenchmarkProvider"]
        VLMBenchmarkProvider["VLMBenchmarkProvider"]
    end

    StartBenchmark --> RunBenchmark
    RunBenchmark --> LLMBenchmarkProvider
    RunBenchmark --> STTBenchmarkProvider
    RunBenchmark --> TTSBenchmarkProvider
    RunBenchmark --> VLMBenchmarkProvider
    LLMBenchmarkProvider --> UpdateProgress
    LLMBenchmarkProvider --> UpdateResults
    STTBenchmarkProvider --> UpdateProgress
    STTBenchmarkProvider --> UpdateResults
    TTSBenchmarkProvider --> UpdateProgress
    TTSBenchmarkProvider --> UpdateResults
    VLMBenchmarkProvider --> UpdateProgress
    VLMBenchmarkProvider --> UpdateResults
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/ViewModels/BenchmarkViewModel.swift:1-260](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/BenchmarkRunner.swift:1-100](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/LLMBenchmarkProvider.swift:1-100](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/STTBenchmarkProvider.swift:1-100](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/TTSBenchmarkProvider.swift:1-100](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Services/VLMBenchmarkProvider.swift:1-100]()

### Benchmark Dashboard UI

The `BenchmarkDashboardView` presents options to run benchmarks and displays their results.

```mermaid
graph TD
    subgraph "BenchmarkDashboardView"
        BenchmarkTypePicker["Picker: LLM, STT, TTS, VLM"]
        RunButton["Button: Run Benchmark"]
        CancelButton["Button: Cancel"]
        ProgressDisplay["Text: Current Progress"]
        ResultsDisplay["BenchmarkDetailView: Last Results"]
        ErrorDisplay["Text: Error Message"]
    end

    BenchmarkTypePicker --> RunButton
    RunButton --> BenchmarkVM[BenchmarkViewModel]
    CancelButton --> BenchmarkVM
    BenchmarkVM --> ProgressDisplay
    BenchmarkVM --> ResultsDisplay
    BenchmarkVM --> ErrorDisplay
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Views/BenchmarkDashboardView.swift:1-260](), [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Benchmarks/Views/BenchmarkDetailView.swift:1-100]()

## Integration Points

### Settings → SDK Configuration

Settings values are read by other ViewModels when calling SDK methods:

```mermaid
sequenceDiagram
    participant User
    participant ChatVM as ChatViewModel
    participant SettingsVM as SettingsViewModel
    participant SDK as RunAnywhere SDK
    
    User->>SettingsVM: Adjust temperature to 0.9
    User->>SettingsVM: Set maxTokens to 4000
    SettingsVM->>SettingsVM: Save to UserDefaults
    
    User->>ChatVM: Send message
    ChatVM->>SettingsVM: Read temperature
    ChatVM->>SettingsVM: Read maxTokens
    ChatVM->>SDK: generate(prompt, options:<br/>temperature: 0.9<br/>maxTokens: 4000)
    SDK-->>ChatVM: Stream response
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:51-56]()

### Storage → Model Registry

Storage view displays models registered with the SDK's model registry:

```swift
// Load stored models from SDK
let models = try await RunAnywhere.getStoredModels()

// Models include metadata:
// - localPath: URL of model file on disk
// - downloadSize: Size in bytes
// - framework: InferenceFramework enum
// - artifactType: .downloaded, .builtIn, etc.
```

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift:60-70]()

---

