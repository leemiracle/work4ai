<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page SDK Architecture and Concepts · fetched 2026-11-26 -->

# SDK Architecture and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)

</details>



## Purpose and Scope

This page documents the architecture and core concepts of the LEAP Edge SDK, which enables deployment of LFM models on mobile devices (Android and iOS). The SDK provides native Swift and Kotlin APIs for loading models, managing conversations, and generating streaming responses entirely on-device.

For platform-specific implementation details, see:
- Android development patterns and examples: [Android Development](#4.2.2)
- iOS development patterns and examples: [iOS Development](#4.2.3)

For alternative deployment frameworks, see:
- Local/server deployment with llama.cpp: [llama.cpp Local Inference](#4.1)
- Browser deployment with WebGPU: [WebGPU Browser Deployment](#4.3)

---

## Three-Layer Architecture

The LEAP SDK follows a clean separation of concerns, organizing mobile applications into three distinct layers. This structure ensures that the UI remains responsive while the heavy lifting of AI inference happens in dedicated components.

**Mobile Application Architecture**
```mermaid
graph TB
    subgraph "Layer 1: UI Layer"
        A["SwiftUI Views (iOS)<br/>Jetpack Compose (Android)"]
        B["User Input Handling"]
        C["Display State"]
    end
    
    subgraph "Layer 2: ViewModel Layer"
        D["@Observable SloganViewModel (iOS)<br/>StateFlow ViewModel (Android)"]
        E["Business Logic"]
        F["State Management"]
    end
    
    subgraph "Layer 3: SDK Layer"
        G["ModelRunner"]
        H["Conversation"]
        I["ChatMessage"]
        J["Response Stream"]
    end
    
    A --> D
    B --> D
    D --> C
    
    D --> G
    D --> H
    G --> H
    H --> I
    H --> J
    J --> D
    D --> A
```

**Sources:** [examples/leap-slogan-example-ios/README.md:26-43]()

### Layer 1: UI Layer
Platform-specific declarative UI frameworks render the interface and capture user input. On iOS, this is SwiftUI; on Android, Jetpack Compose. This layer observes state from the ViewModel and triggers actions.

### Layer 2: ViewModel Layer
Contains business logic and manages application state. Uses platform observation patterns (`@Observable` on iOS, `StateFlow` on Android) to provide reactive state updates to the UI. The ViewModel interacts with the SDK layer but shields the UI from SDK implementation details.

**Code Reference:** [examples/leap-slogan-example-ios/README.md:139-156]()

### Layer 3: SDK Layer
Core LEAP SDK components handle model lifecycle, conversation management, and inference. This layer is pure Swift (iOS) or Kotlin (Android) and provides a simple API surface for the ViewModel to consume.

---

## Model Bundle Format

LEAP SDK uses **model bundles** (`.bundle` files) as the distribution format for LFM models. These bundles are self-contained packages that include the model weights, configuration, and metadata required for edge inference.

**Model Bundle Composition**
```mermaid
graph LR
    A["Model Bundle (.bundle)"] --> B["Model Weights<br/>(quantized GGUF/Internal)"]
    A --> C["Configuration<br/>(context length, vocab)"]
    A --> D["Tokenizer"]
    A --> E["Runtime Metadata"]
```

**Sources:** [examples/leap-slogan-example-ios/README.md:107-123](), [examples/invoice-parser/README.md:109-114]()

### Bundle Distribution
Model bundles are distributed through the [Leap Model Library](https://leap.liquid.ai/models) and embedded directly into the application package at build time. Common bundle sizes and modalities:

| Model | Size | Typical Use Case |
|-------|------|------------------|
| LFM2-350M | ~500MB | Mobile chat, simple generation |
| LFM2.5-1.2B | ~1.2GB | Advanced reasoning, tool calling |
| LFM2.5-Audio-1.5B | ~1.5GB | Speech recognition and synthesis |
| LFM2.5-VL-1.6B | ~1.8GB | Vision-language tasks (OCR, etc) |

**Sources:** [examples/leap-slogan-example-ios/README.md:109-111](), [examples/invoice-parser/README.md:35-35](), [examples/audio-transcription-cli/README.md:1-9]()

### Loading Process

The SDK provides platform-specific APIs for loading bundles. On iOS, this is handled via the `Leap.load(url:)` static method.

**iOS Loading Flow**
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Bundle as "Bundle.main"
    participant Leap as "Leap.load()"
    participant Runner as "ModelRunner"
    
    App->>Bundle: url(forResource:withExtension:)
    Bundle-->>App: URL to .bundle
    App->>Leap: load(url: bundleURL)
    Note over Leap: Load model weights<br/>Initialize tokenizer<br/>Allocate memory
    Leap-->>Runner: ModelRunner instance
    App->>Runner: Ready for inference
```

**Code Reference:** [examples/leap-slogan-example-ios/README.md:175-203]()

The loading process is asynchronous (typically 1-5 seconds) and should be performed once during app initialization. The returned `ModelRunner` object is then reused for all subsequent generations.

**Sources:** [examples/leap-slogan-example-ios/README.md:165-212]()

---

## Core SDK Components

### ModelRunner

`ModelRunner` is the primary interface to the loaded model. It encapsulates model weights, tokenizer, and inference engine. Applications typically create one `ModelRunner` instance per loaded model and reuse it throughout the app lifecycle.

**Key Responsibilities:**
- Model weight management
- Tokenization and detokenization
- Inference execution
- Memory management

**iOS API:**
```swift
let modelRunner = try await Leap.load(url: bundleURL)
```

**Sources:** [examples/leap-slogan-example-ios/README.md:186-193]()

### Conversation

`Conversation` manages the dialogue context and generation state. Each conversation maintains its own message history, allowing multiple independent conversations with the same model.

**Key Responsibilities:**
- Message history tracking
- Context window management
- Streaming response generation
- Token usage accounting

**iOS API:**
```swift
let conversation = Conversation(
    modelRunner: modelRunner,
    history: []  // Can pre-populate with prior messages
)
```

**Code Reference:** [examples/leap-slogan-example-ios/README.md:189-193]()

### ChatMessage

`ChatMessage` represents a single message in the conversation. It follows the standard role-content pattern used by most LLM APIs, supporting both text and multi-modal content.

**ChatMessage Structure**
```mermaid
graph TD
    A["ChatMessage"] --> B["role: MessageRole"]
    A --> C["content: [ContentItem]"]
    
    B --> D["user"]
    B --> E["assistant"]
    B --> F["system"]
    
    C --> G["text(String)"]
    C --> H["image(Data)"]
```

**iOS API:**
```swift
let userMessage = ChatMessage(
    role: .user,
    content: [.text("Generate a slogan for a coffee shop")]
)
```

**Code Reference:** [examples/leap-slogan-example-ios/README.md:238-242]()

**Sources:** [examples/leap-slogan-example-ios/README.md:217-271]()

---

## Conversation API

### Message Roles

The SDK supports three message roles:

| Role | Purpose | Usage |
|------|---------|-------|
| `system` | Defines model behavior and constraints | Set once at conversation start |
| `user` | User input and queries | Each user turn in dialogue |
| `assistant` | Model-generated responses | Added automatically by SDK |

### Content Types

Messages can contain multiple content items, enabling multi-modal interactions. This is particularly relevant for Vision Language Models (VLM) like LFM2.5-VL-1.6B used in tasks such as invoice parsing.

**Content Item Types**
```mermaid
graph LR
    A["ContentItem"] --> B["text(String)<br/>Plain text content"]
    A --> C["image(Data)<br/>Image data for VLM"]
```

**iOS Example:**
```swift
// Multi-modal message (VLM)
ChatMessage(role: .user, content: [
    .text("Extract payment details from this invoice:"),
    .image(invoiceImageData)
])
```

**Sources:** [examples/leap-slogan-example-ios/README.md:238-242](), [examples/invoice-parser/README.md:35-35](), [examples/car-maker-identification/README.md:1-5]()

---

## Streaming Generation

The LEAP SDK provides real-time token streaming, enabling responsive UIs that display text as it's generated rather than waiting for completion.

### Stream Response Types

The generation stream emits events that allow the application to handle incremental text, reasoning processes, and final completion stats.

**Generation Event Flow**
```mermaid
graph TD
    A["generateResponse()"] --> B["AsyncStream/Flow<Response>"]
    
    B --> C["chunk(text: String)<br/>Incremental text token"]
    B --> D["reasoningChunk(reasoning: String)<br/>Model's thinking process"]
    B --> E["complete(usage, stats)<br/>Generation finished"]
    
    C --> F["Append to UI string"]
    D --> G["Display reasoning block"]
    E --> H["Finalize UI state"]
```

**Sources:** [examples/leap-slogan-example-ios/README.md:244-271]()

### Event Types

**1. `.chunk(text: String)`**
- Emitted for each generated text fragment.
- Append directly to display text for real-time feedback.

**2. `.reasoningChunk(reasoning: String)`**
- Emitted by "Thinking" models (e.g., LFM2.5-Thinking).
- Contains the model's internal chain-of-thought.

**3. `.complete(usage: TokenUsage, info: CompleteInfo)`**
- Final event signaling generation end.
- Contains token count statistics and performance metrics (tokens/second).

**Code Reference:** [examples/leap-slogan-example-ios/README.md:248-271]()

### iOS Streaming Pattern

```swift
@MainActor
func generateSlogan(for businessType: String) async {
    let stream = conversation.generateResponse(message: userMessage)
    
    for await response in stream {
        switch response {
        case .chunk(let text):
            generatedSlogan += text  // Update UI incrementally
            
        case .complete(let usage, let info):
            print("Speed: \(info.stats?.tokenPerSecond ?? 0) t/s")
            isGenerating = false
        default: break
        }
    }
}
```

**Code Reference:** [examples/leap-slogan-example-ios/README.md:217-271]()

---

## Generation Flow

The complete generation flow from user input to displayed output:

**End-to-End Inference Sequence**
```mermaid
sequenceDiagram
    participant UI as "SwiftUI View"
    participant VM as "SloganViewModel"
    participant Conv as "Conversation"
    participant Runner as "ModelRunner"
    
    UI->>VM: User taps Generate
    VM->>VM: Create ChatMessage
    VM->>Conv: generateResponse(message)
    
    Conv->>Runner: Start inference
    
    loop Token Generation
        Runner-->>Conv: Token generated
        Conv-->>VM: .chunk(text)
        VM-->>UI: Update display state
    end
    
    Runner-->>Conv: Generation complete
    Conv-->>VM: .complete(usage, stats)
    VM-->>UI: Re-enable inputs
```

**Sources:** [examples/leap-slogan-example-ios/README.md:45-68](), [examples/leap-slogan-example-ios/README.md:217-271]()

---

## Memory and Performance Considerations

### Model Loading Time
- **350M models**: 1-3 seconds on modern devices.
- **1.2B+ models**: 3-8 seconds.
Load models once during app initialization or show a loading screen. Never block the main thread.

### Inference Speed
- **Physical Devices**: 10-50 tokens/second (depending on model size and NPU/GPU capabilities).
- **Simulators**: Significantly slower (often <2 tokens/second).

### Memory Requirements
Models require 2-3x their bundle size in RAM during active inference.
- **350M models**: ~1.5GB RAM
- **1.2B models**: ~3.5GB RAM  

**Code Reference:** [examples/leap-slogan-example-ios/README.md:207-212](), [examples/leap-slogan-example-ios/README.md:78-79]()

**Sources:** [examples/leap-slogan-example-ios/README.md:489-520]()

---

## Key Design Principles

The LEAP SDK architecture embodies several core principles:

1. **Local-First Inference**: All processing happens on-device. No network calls, no API keys, no cloud dependencies.
2. **Native Platform Integration**: Swift-first APIs on iOS, Kotlin-first on Android. No cross-platform abstraction layers like React Native or Flutter are required for core functionality.
3. **Streaming by Default**: All generation is streaming, providing responsive UIs.
4. **Multi-modal Support**: Unified API for text, vision (VL), and audio models.

**Sources:** [examples/leap-slogan-example-ios/README.md:1-68](), [examples/invoice-parser/README.md:9-13](), [examples/audio-transcription-cli/README.md:60-64]()

---

