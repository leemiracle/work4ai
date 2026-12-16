<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page iOS Development · fetched 2026-11-26 -->

# iOS Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)
- [examples/telco-triage-ios/MODELS.md](examples/telco-triage-ios/MODELS.md)
- [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift](examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift)
- [examples/telco-triage-ios/README.md](examples/telco-triage-ios/README.md)
- [examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift](examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift)
- [examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift](examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift](examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift)
- [examples/telco-triage-ios/project.yml](examples/telco-triage-ios/project.yml)

</details>



## Purpose and Scope

This page provides a technical guide to building iOS applications with the LEAP Edge SDK using Swift and SwiftUI. It covers Swift Package Manager integration, model loading, the Conversation API, streaming generation patterns, and MVVM architecture for on-device AI inference.

For SDK architecture concepts and model bundle format, see [SDK Architecture and Concepts](#4.2.1). For Android implementation details, see [Android Development](#4.2.2). For deployment strategies across platforms, see [LEAP Edge SDK](#4.2).

**Sources:** [examples/leap-slogan-example-ios/README.md:1-81]()

---

## Swift Package Manager Integration

### Package Dependencies

The LEAP SDK is distributed as a Swift Package from the `leap-ios` repository. Starting with version 0.5.0, both `LeapSDK` and `LeapSDKTypes` packages must be added to the target for proper runtime linking.

**Integration Steps:**

1. Add package dependency: `https://github.com/Liquid4All/leap-ios.git` [examples/leap-slogan-example-ios/README.md:94-97]()
2. Select version 0.6.0 or newer [examples/leap-slogan-example-ios/README.md:98-98]()
3. Add both products to target: [examples/leap-slogan-example-ios/README.md:99-101]()
   - `LeapSDK` - Core inference engine
   - `LeapSDKTypes` - Type definitions and protocol contracts

```mermaid
graph TB
    subgraph "Xcode Project"
        Target["TelcoTriage App Target"]
    end
    
    subgraph "Swift Package Manager"
        Package["leap-ios Package<br/>v0.6.0+"]
        LeapSDK["LeapSDK<br/>Inference Runtime"]
        LeapSDKTypes["LeapSDKTypes<br/>Type System"]
    end
    
    subgraph "Model Resources"
        Bundle["Model .bundle Files<br/>Packaged with App"]
    end
    
    Target --> LeapSDK
    Target --> LeapSDKTypes
    Package --> LeapSDK
    Package --> LeapSDKTypes
    Target --> Bundle
```

**Diagram: Swift Package Dependencies and Model Resources**

**Minimum Requirements:**
- Xcode 15.0+ with Swift 5.9 [examples/leap-slogan-example-ios/README.md:76-76]()
- iOS 15.0+ deployment target [examples/leap-slogan-example-ios/README.md:77-77]()
- Physical device recommended (simulator significantly slower) [examples/leap-slogan-example-ios/README.md:78-79]()

**Sources:** [examples/leap-slogan-example-ios/README.md:89-103]()

---

## Model Bundle Management

### Bundle Structure and Loading

Model bundles are `.bundle` files containing the quantized model weights and configuration metadata. Bundles are added to the Xcode project and packaged with the application binary.

```mermaid
graph LR
    subgraph "Leap Model Library"
        Library["leap.liquid.ai/models"]
    end
    
    subgraph "Xcode Project"
        Bundle["LFM2-350M-8da4w.bundle"]
        Resources["App Bundle Resources"]
    end
    
    subgraph "Runtime"
        BundleMain["Bundle.main"]
        URL["Bundle URL"]
        Leap["Leap.load(url:)"]
        ModelRunner["ModelRunner"]
    end
    
    Library -->|Download| Bundle
    Bundle -->|Add to Target| Resources
    Resources --> BundleMain
    BundleMain -->|url(forResource:withExtension:)| URL
    URL --> Leap
    Leap -->|async load| ModelRunner
```

**Diagram: Model Bundle Loading Pipeline**

### Loading Pattern

The async loading pattern uses `Leap.load(url:)` to initialize a `ModelRunner`:

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:176-187
guard let modelURL = Bundle.main.url(
    forResource: "qwen-0.6b",  // Change to match your bundle name
    withExtension: "bundle"
) else {
    errorMessage = "Model bundle not found in app bundle"
    isModelLoading = false
    return
}

modelRunner = try await Leap.load(url: modelURL)
```

Model loading is I/O and compute intensive (1-5 seconds). Best practice is to load during app initialization with a loading screen, not on-demand during user interaction.

**Sources:** [examples/leap-slogan-example-ios/README.md:105-123](), [examples/leap-slogan-example-ios/README.md:166-214]()

---

## Core API Components

### ModelRunner

`ModelRunner` is the central inference engine. It manages model state, tokenization, and generation. A single `ModelRunner` instance can be reused across multiple `Conversation` objects.

**Lifecycle:**
1. Created via `Leap.load(url:)` - async initialization [examples/leap-slogan-example-ios/README.md:187-187]()
2. Passed to `Conversation` instances [examples/leap-slogan-example-ios/README.md:190-193]()
3. Retained for app lifetime (model loading is expensive) [examples/leap-slogan-example-ios/README.md:213-214]()

### Conversation API

`Conversation` encapsulates a stateful dialogue with the model. It tracks message history and provides the generation interface.

```mermaid
graph TB
    subgraph "ViewModel Layer"
        ViewModel["SloganViewModel<br/>@Observable"]
        State["UI State<br/>isGenerating, generatedSlogan"]
    end
    
    subgraph "LEAP SDK Layer"
        ModelRunner["ModelRunner<br/>Inference Engine"]
        Conversation["Conversation<br/>Stateful Dialogue"]
        ChatMessage["ChatMessage<br/>role + content"]
    end
    
    subgraph "Generation Stream"
        Stream["AsyncStream&lt;GenerationEvent&gt;"]
        Chunk[".chunk(text)"]
        Reasoning[".reasoningChunk(reasoning)"]
        Complete[".complete(usage, info)"]
    end
    
    ViewModel --> ModelRunner
    ViewModel --> Conversation
    Conversation --> ModelRunner
    ViewModel -->|"generateResponse(message:)"| ChatMessage
    ChatMessage --> Conversation
    Conversation -->|stream| Stream
    Stream --> Chunk
    Stream --> Reasoning
    Stream --> Complete
    Chunk -->|append| State
    Complete -->|finalize| State
```

**Diagram: Conversation API Architecture**

### Message Construction

`ChatMessage` represents a single turn in the conversation:

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:238-242
let userMessage = ChatMessage(
    role: .user,
    content: [.text(prompt)]
)
```

Roles: `.system`, `.user`, `.assistant`. Content types: `.text(String)`, image inputs (for vision models).

**Sources:** [examples/leap-slogan-example-ios/README.md:125-155](), [examples/leap-slogan-example-ios/README.md:220-271]()

---

## Streaming Generation

### AsyncStream Response Pattern

The `generateResponse(message:)` method returns an `AsyncStream<GenerationEvent>` that emits three event types:

| Event Type | Description | Frequency |
|------------|-------------|-----------|
| `.chunk(String)` | Text token fragments | Multiple per generation |
| `.reasoningChunk(String)` | Model reasoning output | Optional, model-dependent |
| `.complete(TokenUsage, CompleteInfo)` | Final statistics | Once at end |

```mermaid
sequenceDiagram
    participant UI as "ContentView"
    participant VM as "SloganViewModel"
    participant Conv as "Conversation"
    participant Model as "ModelRunner"
    
    UI->>VM: generateSlogan(businessType)
    VM->>VM: Set isGenerating = true
    VM->>Conv: generateResponse(message)
    Conv->>Model: Start inference
    
    loop Token Generation
        Model-->>Conv: .chunk("Wake")
        Conv-->>VM: .chunk("Wake")
        VM->>VM: generatedSlogan += "Wake"
        VM-->>UI: State update
        
        Model-->>Conv: .chunk(" up")
        Conv-->>VM: .chunk(" up")
        VM->>VM: generatedSlogan += " up"
        VM-->>UI: State update
    end
    
    Model-->>Conv: .complete(usage, stats)
    Conv-->>VM: .complete(usage, stats)
    VM->>VM: Set isGenerating = false
    VM-->>UI: Final state update
```

**Diagram: Streaming Generation Sequence**

### Implementation Pattern

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:244-270
let stream = conversation.generateResponse(message: userMessage)

do {
    for await response in stream {
        switch response {
        case .chunk(let text):
            generatedSlogan += text  // Real-time UI update
            
        case .reasoningChunk(let reasoning):
            print("Reasoning: \(reasoning)")
            
        case .complete(let usage, let completeInfo):
            print("Tokens: \(usage.totalTokens)")
            print("Speed: \(completeInfo.stats?.tokenPerSecond ?? 0) t/s")
            isGenerating = false
        }
    }
} catch {
    errorMessage = "Generation failed: \(error.localizedDescription)"
    isGenerating = false
}
```

The streaming pattern enables progressive rendering where text appears word-by-word, providing immediate user feedback.

**Sources:** [examples/leap-slogan-example-ios/README.md:220-271](), [examples/leap-slogan-example-ios/README.md:44-68]()

---

## Advanced Pattern: Classifier Heads

In complex applications like the Telco Triage reference app, multiple small linear "heads" are used on top of the LFM's hidden state to perform rapid classification tasks without full generative decoding.

### Architecture

The `ClassifierHead` struct [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:14-14]() uses `Accelerate.framework` (specifically `cblas_sgemv`) for sub-millisecond matrix-vector multiplication [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:9-10](). It loads weights from `.bin` files and metadata from `.json` files [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:51-55]().

```mermaid
graph TD
    subgraph "LFMEngine Space"
        Backbone["LFM2.5-350M Base"]
        Hidden["Hidden State Vector<br/>(float32, hiddenDim)"]
        
        subgraph "ClassifierHead Entities"
            W["Weights: classifier_weights.bin"]
            B["Bias: classifier_bias.bin"]
            Meta["Metadata: classifier_meta.json"]
            CH["ClassifierHead.classify(_:)"]
        end
    end
    
    Backbone -->|"Forward Pass"| Hidden
    Hidden --> CH
    W --> CH
    B --> CH
    Meta --> CH
    CH -->|"Result"| Prediction["ClassifierHead.Prediction<br/>(label, confidence)"]
```

**Diagram: Classifier Head Execution Flow**

### Multi-Head Decision Vector

The Telco Triage app uses nine ADR-015 classifier heads (e.g., `support_intent`, `routing_lane`, `required_tool`) in a single forward pass to produce a decision vector [examples/telco-triage-ios/MODELS.md:31-48]().

| Task | Head Output Example | Purpose |
|------|---------------------|---------|
| `chat_mode_routing` | `kb_question`, `tool_action` | Determines the UI branch [examples/telco-triage-ios/TelcoTriage/Resources/chat-mode_classifier_meta.json:8-13]() |
| `tool_selection` | `restart-router`, `run-speed-test` | Selects local agentic actions [examples/telco-triage-ios/TelcoTriage/Resources/tool-selector_classifier_meta.json:8-17]() |
| `kb_entry_selection` | `internet-slow-troubleshoot` | Identifies specific local KB articles [examples/telco-triage-ios/TelcoTriage/Resources/kb-extract_classifier_meta.json:8-43]() |

**Sources:** [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:1-165](), [examples/telco-triage-ios/MODELS.md:29-49]()

---

## MVVM Architecture Pattern

### ViewModel Structure

The recommended architecture uses SwiftUI's `@Observable` macro for reactive state management. ViewModels manage model lifecycle, generation state, and error handling.

```mermaid
graph TB
    subgraph "ContentView.swift"
        ContentView["ContentView: View"]
        StateVar["@State viewModel"]
        Body["body: View"]
    end
    
    subgraph "SloganViewModel.swift"
        ViewModel["@Observable<br/>SloganViewModel"]
        Properties["Published Properties<br/>isModelLoading<br/>isGenerating<br/>generatedSlogan<br/>errorMessage"]
        Methods["Methods<br/>setupModel()<br/>generateSlogan(for:)"]
        Private["Private Properties<br/>modelRunner: ModelRunner?<br/>conversation: Conversation?"]
    end
    
    subgraph "LEAP SDK"
        Leap["Leap.load(url:)"]
        Conv["Conversation"]
        MR["ModelRunner"]
    end
    
    ContentView --> StateVar
    StateVar --> ViewModel
    ViewModel --> Properties
    ViewModel --> Methods
    ViewModel --> Private
    Methods --> Leap
    Methods --> Conv
    Private --> MR
    Private --> Conv
```

**Diagram: MVVM Component Relationships**

### Observable State

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:139-155
@Observable
class SloganViewModel {
    var isModelLoading = true
    var isGenerating = false
    var generatedSlogan = ""
    var errorMessage: String?
    
    private var modelRunner: ModelRunner?
    private var conversation: Conversation?
}
```

`@Observable` provides automatic SwiftUI binding. Changes to properties trigger view re-rendering. The `@MainActor` annotation is used on methods to ensure state updates occur on the main thread [examples/leap-slogan-example-ios/README.md:169-170]().

**Sources:** [examples/leap-slogan-example-ios/README.md:126-212](), [examples/leap-slogan-example-ios/README.md:24-68]()

---

## SwiftUI Integration

### View Binding Pattern

SwiftUI views bind directly to ViewModel state using `@State` property wrapper. The `.task` modifier triggers async initialization when the view appears [examples/leap-slogan-example-ios/README.md:315-317]().

```swift
// Pattern from examples/leap-slogan-example-ios/README.md:298-327
struct ContentView: View {
    @State private var viewModel = SloganViewModel()
    @State private var businessType = ""
    
    var body: some View {
        VStack(spacing: 24) {
            if viewModel.isModelLoading {
                ProgressView("Loading AI Model...")
            } else {
                mainContentView
            }
        }
        .task {
            await viewModel.setupModel()
        }
    }
}
```

### Progressive UI States

```mermaid
stateDiagram-v2
    [*] --> ModelLoading
    ModelLoading --> Ready: Model loaded
    ModelLoading --> Error: Load failed
    
    Ready --> Generating: User taps Generate
    Generating --> StreamingChunks: First token
    StreamingChunks --> StreamingChunks: More tokens
    StreamingChunks --> Ready: Generation complete
    Generating --> Error: Generation failed
    
    Error --> Ready: User dismisses error
```

**Diagram: UI State Machine**

**Sources:** [examples/leap-slogan-example-ios/README.md:290-487]()

---

## Common Patterns and Best Practices

### Performance Considerations

| Optimization | Impact | Implementation |
|--------------|--------|----------------|
| Physical Device Testing | 10-100x speedup vs Simulator | Deploy to iPhone/iPad [examples/leap-slogan-example-ios/README.md:78-79]() |
| Model Size Selection | Memory and speed tradeoff | Choose 350M-1B for mobile [examples/leap-slogan-example-ios/README.md:110-110]() |
| Async Loading | Non-blocking UI | Use `await Leap.load()` [examples/leap-slogan-example-ios/README.md:187-187]() |
| Streaming Display | Perceived responsiveness | Append chunks immediately [examples/leap-slogan-example-ios/README.md:250-251]() |

### Troubleshooting

- **Model Bundle Not Found**: Verify `.bundle` file exists in Xcode project navigator and check "Target Membership" in File Inspector [examples/leap-slogan-example-ios/README.md:493-497]().
- **Failed to Load Model**: Test on physical device and ensure iOS version meets 15.0+ requirement [examples/leap-slogan-example-ios/README.md:499-503]().
- **Missing LeapSDKTypes**: Ensure both `LeapSDK` and `LeapSDKTypes` are added to the target for version 0.5.0+ [examples/leap-slogan-example-ios/README.md:103-103]().

**Sources:** [examples/leap-slogan-example-ios/README.md:489-544](), [examples/leap-slogan-example-ios/README.md:220-271](), [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:1-165]()

---

