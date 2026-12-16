<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-examples · page 5 Advanced Examples · fetched 2026-11-25 -->

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-helper/.gitignore](code-helper/.gitignore)
- [code-helper/README.md](code-helper/README.md)
- [code-helper/client/index.html](code-helper/client/index.html)
- [code-helper/client/package-lock.json](code-helper/client/package-lock.json)
- [code-helper/client/package.json](code-helper/client/package.json)
- [code-helper/client/src/app.js](code-helper/client/src/app.js)
- [code-helper/client/src/config.js](code-helper/client/src/config.js)
- [code-helper/client/src/style.css](code-helper/client/src/style.css)
- [code-helper/server/.env.example](code-helper/server/.env.example)
- [code-helper/server/bot.py](code-helper/server/bot.py)
- [code-helper/server/pyproject.toml](code-helper/server/pyproject.toml)
- [p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml](p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts](p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt](p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt](p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/Preferences.kt)
- [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt](p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt)

</details>



This page covers examples that demonstrate advanced Pipecat features beyond basic STT-LLM-TTS pipelines. These examples showcase custom processors, specialized text handling, and video transformation capabilities that enable sophisticated conversational AI applications.

For basic multi-platform chatbot implementations, see [Simple Chatbot Example](#2). For production deployment patterns, see [Cloud Deployment Examples](#4).

## Purpose and Scope

The advanced examples demonstrate:

- **Custom text processing** with `LLMTextProcessor` for categorizing and transforming LLM output
- **Pattern-based aggregation** using `PatternPairAggregator` to identify special text segments
- **Differential handling** where the same content is processed differently for TTS versus client display
- **Video transformation** capabilities using SmallWebRTC transport on Android
- **Sensitive data management** through custom transformers and obfuscation

These examples are production-ready patterns for applications requiring special handling of code snippets, URLs, credit card numbers, or other structured content within conversational flows.

## Architecture Overview

The advanced examples extend the standard Pipecat pipeline with specialized processors that intercept and transform data at specific points in the processing chain.

### Advanced Pipeline Architecture

```mermaid
graph TB
    subgraph "Standard Pipeline"
        STT["DeepgramSTTService"]
        LLM["OpenAILLMService"]
        TTS["CartesiaTTSService"]
        Transport["Transport<br/>(WebRTC/SmallWebRTC)"]
    end
    
    subgraph "Advanced Components"
        LLMTextProc["LLMTextProcessor<br/>Categorizes text segments"]
        PatternAgg["PatternPairAggregator<br/>Identifies patterns"]
        TextTransform["Text Transformers<br/>Modify text per type"]
        RTVIObserver["RTVIObserver<br/>Modifies client output"]
    end
    
    subgraph "Processing Flow"
        STT --> LLM
        LLM --> LLMTextProc
        LLMTextProc --> PatternAgg
        PatternAgg --> TextTransform
        TextTransform --> TTS
        LLMTextProc --> RTVIObserver
        TTS --> Transport
        RTVIObserver --> Transport
    end
    
    style LLMTextProc fill:#f9f9f9
    style PatternAgg fill:#f9f9f9
    style TextTransform fill:#f9f9f9
    style RTVIObserver fill:#f9f9f9
```

**Sources:** [code-helper/server/bot.py:1-251]()

### Data Transformation Flow

```mermaid
sequenceDiagram
    participant LLM as OpenAILLMService
    participant Processor as LLMTextProcessor
    participant Aggregator as PatternPairAggregator
    participant TTS as CartesiaTTSService
    participant RTVI as RTVIObserver
    participant Client as Client Application
    
    Note over LLM,Client: Text Generation Phase
    LLM->>Processor: LLMTextFrame with raw text
    Processor->>Aggregator: Analyze for patterns
    Aggregator->>Aggregator: Match start/end tags
    Aggregator-->>Processor: Type identified (code/link/card)
    
    Note over Processor,Client: Parallel Processing
    par TTS Path
        Processor->>TTS: Text with type metadata
        TTS->>TTS: Apply text transformers
        Note over TTS: Skip code blocks<br/>Spell out credit cards<br/>Strip URL protocols
        TTS->>Client: Audio output
    and RTVI Path
        Processor->>RTVI: BotOutput with type
        RTVI->>RTVI: Apply bot output transformers
        Note over RTVI: Obfuscate credit cards<br/>Preserve code/links
        RTVI->>Client: Structured bot-output message
    end
```

**Sources:** [code-helper/server/bot.py:77-186](), [code-helper/client/src/app.js:149-159]()

## Custom Text Processing Components

The code-helper example demonstrates a complete custom text processing system for handling different types of content.

### LLMTextProcessor and Pattern Aggregation

The `LLMTextProcessor` uses a `PatternPairAggregator` to identify and categorize text segments based on start/end patterns.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `LLMTextProcessor` | Intercepts LLM output frames for categorization | Created with custom `PatternPairAggregator` |
| `PatternPairAggregator` | Identifies text patterns using start/end tags | Supports code, credit_card, link types |
| Text Transformers | Modify text for TTS based on type | Registered with `tts.add_text_transformer()` |
| Bot Output Transformers | Modify text for client display | Registered with `rtvi_observer.add_bot_output_transformer()` |

**Sources:** [code-helper/server/bot.py:77-100]()

### Pattern Configuration

```mermaid
graph LR
    subgraph "PatternPairAggregator Configuration"
        Config["PatternPairAggregator()"]
        
        CodePattern["Pattern: code<br/>start: &lt;code&gt;<br/>end: &lt;/code&gt;<br/>action: AGGREGATE"]
        CardPattern["Pattern: credit_card<br/>start: &lt;card&gt;<br/>end: &lt;/card&gt;<br/>action: AGGREGATE"]
        LinkPattern["Pattern: link<br/>start: &lt;link&gt;<br/>end: &lt;/link&gt;<br/>action: AGGREGATE"]
        
        Config --> CodePattern
        Config --> CardPattern
        Config --> LinkPattern
    end
    
    subgraph "System Prompt Instruction"
        Prompt["System Prompt:<br/>Wrap code in &lt;code&gt;&lt;/code&gt;<br/>Wrap credit cards in &lt;card&gt;&lt;/card&gt;<br/>Wrap URLs in &lt;link&gt;&lt;/link&gt;"]
    end
    
    Prompt -.instructs.-> LLMOutput["LLM Output"]
    LLMOutput --> Config
```

**Sources:** [code-helper/server/bot.py:71-99]()

### Text Transformation Pipeline

The system applies different transformations depending on the destination (TTS or client).

#### TTS Transformers

[code-helper/server/bot.py:106-134]() defines transformers that modify text before speech synthesis:

```python
# Skip code blocks entirely - they're not spoken
tts = CartesiaTTSService(
    skip_aggregator_types=["code"]
)

# Spell out credit card numbers digit by digit
async def spell_out_text(text: str, type: str) -> str:
    return CartesiaTTSService.SPELL(text)
tts.add_text_transformer(spell_out_text, "credit_card")

# Strip protocols from URLs for cleaner speech
async def strip_url_protocol(text: str, type: str) -> str:
    # Removes http://, https://, www. prefixes
    ...
tts.add_text_transformer(strip_url_protocol, "link")
```

**Sources:** [code-helper/server/bot.py:106-134]()

#### RTVI Transformers

[code-helper/server/bot.py:162-169]() defines transformers that modify text sent to clients:

```python
# Obfuscate credit card numbers for display
async def obfuscate_credit_card(text: str, type: str) -> str:
    return "XXXX-XXXX-XXXX-" + text[-4:]

rtvi_observer = RTVIObserver(rtvi)
rtvi_observer.add_bot_output_transformer(obfuscate_credit_card, "credit_card")
```

**Sources:** [code-helper/server/bot.py:162-169]()

### Transformation Matrix

| Content Type | TTS Behavior | Client Display Behavior |
|--------------|--------------|------------------------|
| `code` | **Skipped** - Not spoken | Rendered with syntax highlighting |
| `credit_card` | **Spelled out** - Each digit spoken separately | **Obfuscated** - Shows XXXX-XXXX-XXXX-1234 |
| `link` | **Protocol stripped** - "google.com" instead of "https://www.google.com" | Full URL rendered as clickable link |
| `sentence` (default) | Spoken normally | Displayed as text with word-by-word bolding |

**Sources:** [code-helper/server/bot.py:106-169](), [code-helper/client/src/app.js:286-327]()

## Client-Side Rendering

The code-helper client implements sophisticated rendering that responds to the categorized text types.

### Aggregation Type Handling

```mermaid
graph TB
    subgraph "Client Rendering Logic"
        BotOutput["onBotOutput callback<br/>receives BotOutputData"]
        
        CheckType{"data.aggregated_by"}
        
        Word["AggregationType.WORD<br/>emboldenBotWord()"]
        Code["type: code<br/>createBotBubbleElement()"]
        Link["type: link<br/>createBotBubbleElement()"]
        Sentence["type: sentence<br/>createBotBubbleElement()"]
        
        BotOutput --> CheckType
        CheckType -->|WORD| Word
        CheckType -->|Other| Code
        CheckType -->|Other| Link
        CheckType -->|Other| Sentence
        
        WordRendering["Find word in transcript<br/>Embolden up to word<br/>Track position"]
        CodeRendering["Create &lt;pre&gt;&lt;code&gt;<br/>Apply syntax highlighting<br/>hljs.highlightElement()"]
        LinkRendering["Create &lt;a&gt; element<br/>Set href and target<br/>Display as link"]
        TextRendering["Create &lt;span&gt;<br/>Handle line breaks<br/>Track for emboldening"]
        
        Word --> WordRendering
        Code --> CodeRendering
        Link --> LinkRendering
        Sentence --> TextRendering
    end
```

**Sources:** [code-helper/client/src/app.js:149-327]()

### Rendering Components

[code-helper/client/src/app.js:286-327]() implements the `createBotBubbleElement()` method that creates different DOM elements based on type:

| Element Type | DOM Structure | Special Handling |
|--------------|---------------|------------------|
| `code` | `<pre><code>` with highlight.js | Syntax highlighted using highlight.js library |
| `link` | `<a target="_blank">` | Clickable link that opens in new tab |
| Default text | `<span>` with `<br>` tags | Tracked in `botSpans` array for word emboldening |

**Sources:** [code-helper/client/src/app.js:286-327]()

### Word-by-Word Emboldening

The client implements real-time word emboldening as the bot speaks, using the `WORD` aggregation type.

```mermaid
stateDiagram-v2
    [*] --> WaitingForWord
    
    WaitingForWord --> SearchWord: Receive WORD aggregation
    SearchWord --> MatchFound: Word found in current span
    SearchWord --> NextSpan: Word not found
    
    MatchFound --> UpdateHTML: Wrap text up to word in <strong>
    UpdateHTML --> UpdateIndex: Track new position
    UpdateIndex --> WaitingForWord
    
    NextSpan --> MarkComplete: Mark current span as "spoken"
    MarkComplete --> IncrementSpan: Move to next span
    IncrementSpan --> SearchWord
```

**Sources:** [code-helper/client/src/app.js:233-283]()

The `emboldenBotWord()` method [code-helper/client/src/app.js:233-283]() maintains state across invocations:

- `this.botSpans[]` - Array of text span elements
- `this.curBotSpan` - Current span index being processed
- `this.lastBotWordIndex` - Character position within current span

## Video Transformation Example

The video-transform example demonstrates using SmallWebRTC transport with camera/video capabilities on Android.

### Android Video Client Architecture

```mermaid
graph TB
    subgraph "Android Application"
        MainActivity["MainActivity<br/>Activity lifecycle"]
        VCManager["VoiceClientManager<br/>State management"]
        ConnectSettings["ConnectSettings composable<br/>Backend URL + API key input"]
        InCallLayout["InCallLayout composable<br/>Video rendering + controls"]
    end
    
    subgraph "Pipecat Client SDK"
        PCClient["PipecatClientSmallWebRTC<br/>Main client instance"]
        Transport["SmallWebRTCTransport<br/>WebRTC transport layer"]
        Callbacks["PipecatEventCallbacks<br/>Event handlers"]
    end
    
    subgraph "Client State"
        State["TransportState<br/>Disconnected/Connecting/Connected"]
        Tracks["Tracks<br/>Audio + Video MediaStreamTrack"]
        CamState["camera: Boolean"]
        MicState["mic: Boolean"]
        AudioLevels["botAudioLevel<br/>userAudioLevel"]
    end
    
    MainActivity --> VCManager
    VCManager --> PCClient
    PCClient --> Transport
    PCClient --> Callbacks
    
    Callbacks --> State
    Callbacks --> Tracks
    Callbacks --> CamState
    Callbacks --> MicState
    Callbacks --> AudioLevels
    
    State --> ConnectSettings
    State --> InCallLayout
    Tracks --> InCallLayout
```

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:1-285](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:1-187]()

### VoiceClientManager Implementation

The `VoiceClientManager` class [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:32-187]() encapsulates all client logic:

#### Key Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `start()` | Initialize and connect client | `baseUrl: String, apiKey: String` |
| `enableCamera()` | Enable/disable camera | `enabled: Boolean` |
| `enableMic()` | Enable/disable microphone | `enabled: Boolean` |
| `toggleCamera()` | Toggle camera state | None |
| `toggleMic()` | Toggle microphone state | None |
| `stop()` | Disconnect and cleanup | None |

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:62-187]()

#### Client Configuration

[p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:149-171]() shows client initialization:

```kotlin
val options = PipecatClientOptions(
    enableMic = true,
    enableCam = true,  // Camera enabled for video
    callbacks = callbacks
)

val client = PipecatClient(
    transport = SmallWebRTCTransport(context),
    options = options
)

client.startBotAndConnect(APIRequest(
    endpoint = baseUrl,
    requestData = Value.Object(),
    headers = mapOf("Authorization" to "Bearer $apiKey")
))
```

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:149-171]()

### Event Callbacks

The `PipecatEventCallbacks` implementation [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:70-147]() handles real-time events:

| Callback | Triggered When | State Updated |
|----------|----------------|---------------|
| `onTransportStateChanged()` | Connection state changes | `state.value` |
| `onBotReady()` | Bot initialization complete | `botReady.value = true` |
| `onBotStartedSpeaking()` | Bot begins speaking | `botIsTalking.value = true` |
| `onBotStoppedSpeaking()` | Bot finishes speaking | `botIsTalking.value = false` |
| `onUserStartedSpeaking()` | User begins speaking | `userIsTalking.value = true` |
| `onUserStoppedSpeaking()` | User finishes speaking | `userIsTalking.value = false` |
| `onTracksUpdated()` | Media tracks change | `tracks.value` |
| `onInputsUpdated()` | Camera/mic state changes | `camera.value, mic.value` |
| `onUserAudioLevel()` | User audio level update | `userAudioLevel.floatValue` |
| `onRemoteAudioLevel()` | Bot audio level update | `botAudioLevel.floatValue` |

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:70-147]()

### Dependencies

The Android example uses the following Pipecat SDK:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `ai.pipecat:small-webrtc-transport` | 1.1.0 | SmallWebRTC transport implementation |
| `androidx.compose.*` | 2024.12.01 | UI framework |
| `com.google.accompanist:accompanist-permissions` | 0.34.0 | Runtime permissions handling |

**Sources:** [p2p-webrtc/video-transform/client/android/gradle/libs.versions.toml:1-35](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/build.gradle.kts:59-76]()

## Key Implementation Patterns

### Pattern 1: Dual Transformation Paths

Advanced examples use parallel processing paths where the same content is transformed differently for different outputs:

```mermaid
graph LR
    subgraph "Single Source"
        LLMOutput["LLM generates:<br/>&lt;card&gt;1234-5678-9012-3456&lt;/card&gt;"]
    end
    
    subgraph "TTS Path"
        TTSTransform["Text Transformer<br/>spell_out_text()"]
        TTSResult["Spoken: '1 2 3 4 5 6 7 8...'"]
    end
    
    subgraph "RTVI Path"
        RTVITransform["Bot Output Transformer<br/>obfuscate_credit_card()"]
        RTVIResult["Sent to client:<br/>XXXX-XXXX-XXXX-3456"]
    end
    
    LLMOutput --> TTSTransform
    LLMOutput --> RTVITransform
    TTSTransform --> TTSResult
    RTVITransform --> RTVIResult
```

This pattern ensures sensitive information is handled appropriately for each context while maintaining a single source of truth.

**Sources:** [code-helper/server/bot.py:106-186]()

### Pattern 2: Type-Based Aggregation

The `PatternPairAggregator` enables type-based processing by identifying text segments during LLM streaming:

1. LLM outputs text with XML-like tags: `<code>function example() { }</code>`
2. `PatternPairAggregator` detects start tag `<code>` and buffers subsequent text
3. When end tag `</code>` is detected, emits aggregated text with type `"code"`
4. Downstream processors handle the text based on its type

**Sources:** [code-helper/server/bot.py:81-100]()

### Pattern 3: Real-Time Media Control

The video-transform example demonstrates toggling media inputs during an active session:

```kotlin
// User toggles camera
voiceClientManager.toggleCamera()
  ↓
VoiceClientManager.enableCamera(!camera.value)
  ↓
client.enableCam(enabled)
  ↓
SmallWebRTCTransport updates local media stream
  ↓
onInputsUpdated callback fired
  ↓
UI reflects new camera state
```

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:173-182]()

## Configuration Requirements

### Code Helper Configuration

The code-helper example requires:

| Service | Environment Variable | Purpose |
|---------|---------------------|---------|
| Deepgram | `DEEPGRAM_API_KEY` | Speech-to-text |
| OpenAI | `OPENAI_API_KEY` | Language model |
| Cartesia | `CARTESIA_API_KEY` | Text-to-speech |

**Sources:** [code-helper/server/.env.example:1-15]()

### Video Transform Configuration

The Android video example requires:

- Backend URL (configured in app UI)
- Optional API key for authentication
- Camera and microphone permissions (requested at runtime)

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:126-242]()

## Integration Points

### Code Helper Integration

The code-helper demonstrates integration between:

1. **Server-side processing** - [code-helper/server/bot.py:1-251]()
2. **Client-side rendering** - [code-helper/client/src/app.js:1-421]()
3. **Syntax highlighting** - [code-helper/client/src/app.js:13-18]() using highlight.js
4. **RTVI protocol** - For structured bot-output messages with type metadata

**Sources:** [code-helper/server/bot.py:1-251](), [code-helper/client/src/app.js:1-421]()

### Video Transform Integration

The video-transform demonstrates integration between:

1. **Android SDK** - SmallWebRTC transport with camera support
2. **Jetpack Compose UI** - Reactive state management for media controls
3. **Runtime permissions** - Camera and microphone access
4. **WebRTC signaling** - Through SmallWebRTC protocol

**Sources:** [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/VoiceClientManager.kt:1-187](), [p2p-webrtc/video-transform/client/android/small-webrtc-client/src/main/java/ai/pipecat/small_webrtc_client/MainActivity.kt:1-285]()

---

