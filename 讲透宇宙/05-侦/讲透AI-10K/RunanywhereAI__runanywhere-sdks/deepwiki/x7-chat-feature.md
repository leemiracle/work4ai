<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · extra page Chat Feature · fetched 2026-11-19 -->

# Chat Feature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/ui/screens/chat/ChatMessageList.kt](examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/ui/screens/chat/ChatMessageList.kt)
- [examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/ui/screens/chat/ThinkingSection.kt](examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/ui/screens/chat/ThinkingSection.kt)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Models/MarkdownDetector.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Models/MarkdownDetector.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Models/ChatNotificationNames.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Models/ChatNotificationNames.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Documents.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Documents.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Events.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Events.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+ModelManagement.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+ModelManagement.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Vision.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Vision.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatDetailsView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatDetailsView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatMessageComponents.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatMessageComponents.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatMessageListView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatMessageListView.swift)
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
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/CodeBlockMarkdownRenderer.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/CodeBlockMarkdownRenderer.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/InlineMarkdownRenderer.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/InlineMarkdownRenderer.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/SmartMarkdownRenderer.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/SmartMarkdownRenderer.swift)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeLLM.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeLLM.kt)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/RALLMTypes+CppBridge.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/RALLMTypes+CppBridge.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift)
- [sdk/runanywhere-web/packages/core/src/Adapters/StorageAdapter.ts](sdk/runanywhere-web/packages/core/src/Adapters/StorageAdapter.ts)

</details>



## Purpose and Scope

The Chat Feature provides a conversational text interface for interacting with Large Language Models (LLMs) on-device. It demonstrates real-time message rendering via streaming, persistent conversation history, tool-calling orchestration, and RAG (Retrieval-Augmented Generation) document integration. The implementation is optimized for cross-platform behavior while leveraging native iOS capabilities like Apple Foundation Models and hardware-aware recommendations.

---

## Architecture and Data Flow

The chat feature follows a strict MVVM pattern, bridging the SwiftUI view layer to the C++ core via the `RunAnywhere` Swift SDK.

### System Entity Mapping
The following diagram bridges the high-level UI components to the underlying SDK and persistence entities.

```mermaid
graph TB
    ChatView["ChatInterfaceView [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift]"]
    LLMVM["LLMViewModel [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift]"]
    ConvStore["ConversationStore [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift]"]
    SDK["RunAnywhere SDK [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift]"]
    CppBridge["CppBridge [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/CppBridge.swift]"]
    
    ChatView -- "Observes" --> LLMVM
    LLMVM -- "Manages" --> ConvStore
    LLMVM -- "Calls" --> SDK
    SDK -- "Wraps" --> CppBridge
    ConvStore -- "Persists" --> JSON["Documents/Conversations/*.json"]
    
    subgraph "Data Entities"
        Message["Message Struct [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:286]"]
        Conversation["Conversation Struct [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:320]"]
    end
    
    ConvStore --> Conversation
    Conversation --> Message
```

**Sources:**
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift:37-77]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:19-61]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:10-30]()

---

## Message Rendering and Generation

Generation is handled asynchronously using Swift concurrency. The `LLMViewModel` manages the lifecycle of a generation, ensuring that late-arriving tokens from a cancelled or superseded request do not corrupt the active conversation state.

### Streaming Implementation
The SDK provides an `AsyncStream` of token chunks. The UI updates reactively as `LLMViewModel.messages` is mutated.

1.  **Initiation**: `LLMViewModel` triggers `RunAnywhere.generate()` or `RunAnywhere.stream()`.
2.  **Tracking**: An `activeGenerationID` (UUID) is assigned to the request [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:78-79]().
3.  **Validation**: Every token update funnels through `updateMessage(at:with:)`, which checks `isActiveGenerationTarget` to prevent stale writes [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:174-183]().
4.  **Finalization**: Analytics (TTFT, tokens/sec) are merged into the message upon completion.

### Markdown and Rich Content
The chat interface utilizes specialized renderers for rich text:
- **SmartMarkdownRenderer**: Handles standard markdown formatting.
- **CodeBlockMarkdownRenderer**: Provides syntax highlighting and copy-to-clipboard functionality for code segments.
- **InlineMarkdownRenderer**: Optimized for streaming text where the markdown tree may be incomplete.

**Sources:**
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:65-95]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:174-183]()

---

## Tool Calling and Orchestration

The chat feature supports local tool calling, allowing the LLM to interact with system APIs or custom functions.

```mermaid
sequenceDiagram
    participant LLM as LLM Engine (C++)
    participant VM as LLMViewModel
    participant Tools as ToolSettingsViewModel
    
    VM->>LLM: Generate Request (tools_enabled: true)
    LLM->>VM: Yields ToolCall (name, args)
    VM->>Tools: Execute Local Tool
    Tools-->>VM: Return ToolResult
    VM->>LLM: Send ToolResult as new Message (.tool role)
    LLM->>VM: Final Assistant Response
```

**Implementation Details:**
- **Role Mapping**: Messages use `MessageRole.tool` to distinguish execution results from user/assistant text [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:286-318]().
- **Settings**: Tool calling can be toggled via `ToolSettingsViewModel.shared.toolCallingEnabled` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:53-56]().

**Sources:**
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:286-318]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:53-56]()

---

## RAG and Document Attachment

The Chat Feature supports Retrieval-Augmented Generation by allowing users to attach PDF or JSON documents to a conversation.

### RAG Pipeline Logic
1.  **Selection**: Users select an embedding model (e.g., MiniLM via ONNX) and an answer model [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift:158-167]().
2.  **Ingestion**: Documents are processed into embeddings and stored in a local vector index managed by the SDK.
3.  **Context Injection**: When a query is sent, the SDK retrieves relevant chunks and injects them into the LLM prompt.

**Sources:**
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift:47-57]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift:158-167]()

---

## Model Management and Recommendations

The chat interface is tightly integrated with the `ModelListViewModel` to provide hardware-aware model selection.

### Recommendation Logic
The `ModelRecommendationEngine` analyzes the `HardwareTier` (e.g., Pro, High, Medium, Low) based on device RAM and NPU capabilities to suggest the best default chat model [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:159-185]().

### Model Selection Contexts
The `ModelSelectionContext` enum filters the global model registry to show only relevant models for chat:
- **.llm**: Shows `llama.cpp` and `Apple Foundation` models [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:18-47]().
- **.ragEmbedding**: Shows models suitable for vectorization [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:24-59]().

**Sources:**
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:17-86]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelListViewModel.swift:14-34]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:159-185]()

---

## Conversation Persistence

`ConversationStore` handles the serialization of chat history to the local file system.

| Feature | Implementation |
| :--- | :--- |
| **Storage Path** | `Documents/Conversations/` |
| **Format** | JSON (Pretty Printed) [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:38-41]() |
| **Auto-Naming** | Uses LLM to generate titles for "New Chat" sessions [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:129-188]() |
| **Search** | Full-text search across titles and message content [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:210-226]() |

**Sources:**
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:38-41]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:129-188]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:210-226]()

---

