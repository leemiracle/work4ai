<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/whisker · page 4 Usage Examples · fetched 2026-11-25 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pipecat/examples/basic-pipeline.py](pipecat/examples/basic-pipeline.py)
- [pipecat/examples/switch-languages.py](pipecat/examples/switch-languages.py)

</details>



This page demonstrates practical examples of integrating Whisker into Pipecat applications for live debugging and visualization. It covers common integration patterns, debugging workflows, and real-world scenarios using the example applications provided in the repository.

For detailed API documentation of the WhiskerObserver component, see [WhiskerObserver (Python Component)](#2). For UI setup and operation details, see [Getting Started with UI](#3.1).

## Integration Pattern Overview

Whisker follows a consistent integration pattern across all Pipecat applications. The core workflow involves adding a `WhiskerObserver` instance to monitor your pipeline and including it in the `PipelineTask` observers list.

```mermaid
graph TB
    subgraph "Standard Integration Flow"
        Pipeline["Pipeline([processors])"]
        Observer["WhiskerObserver(pipeline)"]
        Task["PipelineTask(pipeline, observers=[whisker])"]
        WSServer["WebSocket Server :9090"]
    end
    
    subgraph "UI Connection"
        Browser["npm run dev :5173"]
        Connect["ws://localhost:9090"]
    end
    
    Pipeline --> Observer
    Observer --> Task
    Observer --> WSServer
    WSServer --> Connect
    Connect --> Browser
    
    style Pipeline fill:#f9f9f9
    style Observer fill:#e3f2fd
    style Task fill:#e8f5e8
```

**Integration Steps in Code**

| Step | Code Entity | Purpose |
|------|-------------|---------|
| 1 | `WhiskerObserver(pipeline)` | Creates observer instance |
| 2 | `PipelineTask(..., observers=[whisker])` | Attaches observer to pipeline task |
| 3 | `npm run dev` in UI directory | Starts visualization interface |
| 4 | Connect to `ws://localhost:9090` | Establishes real-time data connection |

Sources: [README.md:25-55](), [pipecat/examples/basic-pipeline.py:85-95]()

## Basic Conversational AI Pipeline

The most common Whisker use case involves debugging standard conversational AI pipelines with speech-to-text, language model, and text-to-speech components.

### Pipeline Architecture Visualization

```mermaid
graph LR
    subgraph "Transport Layer"
        TransportInput["transport.input()"]
        TransportOutput["transport.output()"]
    end
    
    subgraph "Core Processing Chain"
        STT["DeepgramSTTService"]
        ContextUser["context_aggregator.user()"]
        LLM["OpenAILLMService"] 
        TTS["CartesiaTTSService"]
        ContextAssistant["context_aggregator.assistant()"]
    end
    
    subgraph "Whisker Integration"
        WhiskerObs["WhiskerObserver"]
        PipeTask["PipelineTask"]
    end
    
    TransportInput --> STT
    STT --> ContextUser
    ContextUser --> LLM
    LLM --> TTS
    TTS --> TransportOutput
    TransportOutput --> ContextAssistant
    
    WhiskerObs -.-> STT
    WhiskerObs -.-> ContextUser
    WhiskerObs -.-> LLM
    WhiskerObs -.-> TTS
    WhiskerObs -.-> ContextAssistant
    
    PipeTask --> WhiskerObs
```

**Key Code Entities and Their Roles**

| Component | Class/Function | Debug Purpose |
|-----------|----------------|---------------|
| Speech Recognition | `DeepgramSTTService` | Monitor audio → text conversion |
| Context Management | `OpenAILLMContext` | Track conversation state |
| Language Model | `OpenAILLMService` | Observe reasoning and responses |
| Speech Synthesis | `CartesiaTTSService` | Monitor text → audio conversion |
| Observer | `WhiskerObserver` | Capture all frame events |

Sources: [pipecat/examples/basic-pipeline.py:73-83](), [pipecat/examples/basic-pipeline.py:85-95]()

## Advanced Pipeline with Parallel Processing

More complex applications use parallel pipelines and function calling, which create branching frame paths that are particularly valuable to visualize with Whisker.

### Language Switching Pipeline Architecture  

```mermaid
graph TB
    subgraph "Main Pipeline Flow"
        TransIn["transport.input()"]
        STTMulti["DeepgramSTTService(multi-language)"]
        ContextAgg["context_aggregator.user()"]
        LLMFunc["OpenAILLMService + Functions"]
    end
    
    subgraph "SwitchLanguage (ParallelPipeline)"
        EnglishFilter["FunctionFilter(english_filter)"]
        SpanishFilter["FunctionFilter(spanish_filter)"]
        EnglishTTS["CartesiaTTSService(British)"]
        SpanishTTS["CartesiaTTSService(Spanish)"]
        SwitchFunc["switch_language() function"]
    end
    
    subgraph "Whisker Monitoring"
        WhiskerAdvanced["WhiskerObserver"]
        TaskAdvanced["PipelineTask"]
    end
    
    TransIn --> STTMulti
    STTMulti --> ContextAgg  
    ContextAgg --> LLMFunc
    LLMFunc --> EnglishFilter
    LLMFunc --> SpanishFilter
    LLMFunc --> SwitchFunc
    
    EnglishFilter --> EnglishTTS
    SpanishFilter --> SpanishTTS
    
    SwitchFunc -.-> EnglishFilter
    SwitchFunc -.-> SpanishFilter
    
    WhiskerAdvanced -.-> STTMulti
    WhiskerAdvanced -.-> LLMFunc
    WhiskerAdvanced -.-> EnglishFilter
    WhiskerAdvanced -.-> SpanishFilter
    WhiskerAdvanced -.-> EnglishTTS
    WhiskerAdvanced -.-> SpanishTTS
    
    TaskAdvanced --> WhiskerAdvanced
```

**Advanced Debugging Features Demonstrated**

| Feature | Implementation | Whisker Benefit |
|---------|----------------|-----------------|
| Function Calls | `llm.register_function("switch_language")` | Trace function invocation frames |
| Parallel Processing | `ParallelPipeline([english_branch, spanish_branch])` | Visualize frame routing decisions |
| Dynamic Filtering | `FunctionFilter(self.english_filter)` | Monitor conditional frame processing |
| State Management | `self._current_language` | Track processor internal state changes |

Sources: [pipecat/examples/switch-languages.py:37-56](), [pipecat/examples/switch-languages.py:104-107](), [pipecat/examples/switch-languages.py:150-160]()

## Common Debugging Workflows

### Frame Path Tracing Workflow

When debugging conversational AI applications, understanding how frames flow through processors is crucial for identifying bottlenecks and processing errors.

```mermaid
sequenceDiagram
    participant User as "User Interface"
    participant Whisker as "WhiskerObserver"
    participant Pipeline as "Pipecat Pipeline" 
    participant UI as "Whisker UI"
    
    Note over Pipeline: Audio input received
    Pipeline->>Whisker: Frame processed event
    Whisker->>UI: Stream frame data via WebSocket
    UI->>UI: Highlight active processor
    
    Note over Pipeline: STT conversion complete
    Pipeline->>Whisker: TextFrame processed
    Whisker->>UI: Update frame inspector
    UI->>User: Display frame content
    
    User->>UI: Select frame for tracing
    UI->>UI: Highlight frame path through pipeline
    UI->>User: Show end-to-end frame journey
```

### Performance Bottleneck Identification

| Debug Scenario | Visual Indicators | Code Investigation Points |
|----------------|-------------------|---------------------------|
| STT Delays | `DeepgramSTTService` flashing frequency | API key validity, network latency |
| LLM Timeouts | `OpenAILLMService` extended highlighting | Model parameters, context length |
| TTS Stuttering | `CartesiaTTSService` irregular patterns | Voice model selection, audio buffering |
| Context Issues | `OpenAILLMContext` frame accumulation | Message history management |

Sources: [pipecat/examples/basic-pipeline.py:54-61](), [pipecat/examples/switch-languages.py:100-107]()

## Frame Filtering and Inspection

Whisker's frame filtering capabilities allow focused debugging of specific frame types and processor interactions.

### Common Frame Types to Monitor

| Frame Type | Source Processor | Debug Use Case |
|------------|------------------|----------------|
| `AudioRawFrame` | Transport input | Audio quality issues |
| `TranscriptionFrame` | STT services | Speech recognition accuracy |
| `LLMMessagesFrame` | Context aggregators | Conversation context tracking |
| `TTSAudioRawFrame` | TTS services | Audio synthesis monitoring |
| `FunctionCallRequestFrame` | LLM services | Function call debugging |

### Processor-Specific Debugging

Each processor type provides different debugging insights when monitored with Whisker:

**STT Service Monitoring**
- Frame timing between audio input and text output
- Transcription accuracy validation
- Language detection performance (in multi-language setups)

**LLM Service Monitoring** 
- Context window usage and management
- Function call request and response cycles
- Response generation latency

**TTS Service Monitoring**
- Text-to-speech conversion timing
- Audio quality and voice consistency
- Multi-language voice switching behavior

Sources: [pipecat/examples/switch-languages.py:100-102](), [pipecat/examples/switch-languages.py:41-49]()

## Running the Examples

Both provided examples follow the same execution pattern and Whisker integration approach:

### Setup Steps

1. **Install Dependencies**
   ```bash
   uv pip install pipecat-ai-whisker
   ```

2. **Configure Environment Variables**
   - `DEEPGRAM_API_KEY` for speech-to-text
   - `CARTESIA_API_KEY` for text-to-speech  
   - `OPENAI_API_KEY` for language model

3. **Start Pipeline with Whisker**
   ```bash
   python pipecat/examples/basic-pipeline.py
   # or
   python pipecat/examples/switch-languages.py
   ```

4. **Launch Whisker UI**
   ```bash
   cd ui && npm install && npm run dev
   ```

### Expected Debugging Experience

When running either example with Whisker, you can observe:

- **Real-time processor activation**: Watch processors flash as frames pass through them
- **Frame path visualization**: See how audio becomes text, then LLM response, then audio output
- **Parallel processing observation**: In the language switching example, observe how frames route to different TTS services based on language state
- **Function call tracing**: Monitor when and how language switching function calls modify pipeline behavior

Sources: [pipecat/examples/basic-pipeline.py:120-123](), [pipecat/examples/switch-languages.py:190-193]()

---

