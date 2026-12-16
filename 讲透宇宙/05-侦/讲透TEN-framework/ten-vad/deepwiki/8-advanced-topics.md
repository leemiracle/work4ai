<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · page 8 Advanced Topics · fetched 2026-11-25 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



This page covers advanced usage patterns, ecosystem integration, parameter tuning, and real-world deployment scenarios for TEN VAD. For basic API usage, see [Quick Start Examples](#3.2). For performance benchmarking methodology, see [Performance & Evaluation](#6).

---

## 8.1 TEN Framework Ecosystem

TEN VAD functions as a specialized voice processing component within the broader TEN Framework ecosystem for conversational AI agents. This section describes how TEN VAD integrates with other TEN components and has been adopted by external projects.

### Ecosystem Architecture

The following diagram shows TEN VAD's position within the TEN Framework and its external integrations:

```mermaid
graph TB
    subgraph "TEN Framework Core"
        Framework["TEN Framework<br/>ten-framework/ten_framework<br/>Conversational AI Platform"]
    end
    
    subgraph "Voice Processing Layer"
        VAD["TEN VAD<br/>THIS REPOSITORY<br/>Frame-level detection<br/>ten_vad_create()<br/>ten_vad_process()"]
        TurnDet["TEN Turn Detection<br/>ten-framework/ten-turn-detection<br/>Full-duplex dialogue<br/>Uses TEN VAD output"]
    end
    
    subgraph "Application Layer"
        Examples["TEN Agent Examples<br/>ai_agents/agents/examples<br/>Reference implementations"]
        Portal["TEN Portal<br/>ten-framework/portal<br/>Documentation & Blog"]
    end
    
    subgraph "External Adoptions"
        Sherpa["sherpa-onnx<br/>k2-fsa/sherpa-onnx<br/>ASR Enhancement<br/>More precise speech<br/>segment extraction"]
        HFDemo["Hugging Face Space<br/>ten-agent-demo<br/>Interactive Demo<br/>VAD + Turn Detection"]
    end
    
    Framework -->|"provides runtime"| VAD
    Framework -->|"provides runtime"| TurnDet
    Framework -->|"powers"| Examples
    
    VAD -->|"feeds into"| TurnDet
    VAD -->|"integrated into"| Sherpa
    VAD -->|"deployed in"| HFDemo
    
    TurnDet -->|"deployed in"| HFDemo
    
    Examples -->|"built on"| Framework
    Portal -.->|"documents"| Framework
    Portal -.->|"documents"| VAD
```

**Sources:** [README.md:66-100]()

### Integration with TEN Turn Detection

TEN Turn Detection consumes TEN VAD output to enable full-duplex dialogue systems. The integration pattern uses frame-level VAD probabilities as input features:

```mermaid
sequenceDiagram
    participant Audio as Audio Input<br/>16kHz PCM
    participant VAD as TEN VAD<br/>ten_vad_process()
    participant TurnDet as TEN Turn Detection<br/>Turn Detector
    participant Agent as Agent System<br/>Response Handler
    
    loop Every 16ms frame
        Audio->>VAD: 256 samples (16ms)
        VAD->>VAD: Neural inference
        VAD->>TurnDet: probability, flag
        TurnDet->>TurnDet: Accumulate temporal context
        
        alt Turn detected
            TurnDet->>Agent: Turn end event
            Agent->>Agent: Process utterance
            Agent->>Audio: Generate response
        end
    end
    
    Note over VAD,TurnDet: Agent-Friendly Design:<br/>Fast speech-to-non-speech<br/>transition detection
```

**Key Integration Points:**
- TEN Turn Detection uses raw VAD probabilities (not just binary flags) for temporal modeling
- Rapid speech-to-non-speech detection reduces end-to-end latency in turn detection
- Both components operate on the same 16ms frame alignment (256 samples at 16kHz)

**Sources:** [README.md:104-107](), [README.md:133-139]()

### sherpa-onnx Integration

The k2-fsa/sherpa-onnx project integrated TEN VAD to improve speech segment extraction for ASR pipelines. This external adoption demonstrates TEN VAD's utility beyond the TEN Framework ecosystem.

**Integration Architecture:**

```mermaid
graph LR
    subgraph "sherpa-onnx ASR Pipeline"
        AudioIn["Audio Stream<br/>16kHz"]
        
        VADModule["TEN VAD Module<br/>ten_vad_create()<br/>ten_vad_process()"]
        
        SegExtract["Speech Segment<br/>Extractor<br/>More precise<br/>boundaries"]
        
        ASREngine["ASR Engine<br/>Recognition<br/>Model"]
        
        TextOut["Text Output"]
    end
    
    AudioIn -->|"frame-by-frame"| VADModule
    VADModule -->|"probability, flag"| SegExtract
    SegExtract -->|"speech segments"| ASREngine
    ASREngine --> TextOut
    
    Note1["Benefit: More accurate<br/>speech segment boundaries<br/>vs WebRTC VAD"]
```

**Citation from README:**
> "TEN VAD is now integrated into k2-fsa/sherpa-onnx... You can now achieve more precise speech segment extraction and enjoy an enhanced ASR experience!"

The integration leverages TEN VAD's superior precision-recall performance (see [Performance Comparison Results](#6.3)) to reduce ASR errors caused by imprecise segment boundaries.

**Sources:** [README.md:27-27]()

### Hugging Face Demo Deployment

The `ten-agent-demo` Hugging Face Space demonstrates TEN VAD and TEN Turn Detection working together in an interactive conversational AI interface.

**Demo Architecture:**

| Component | Role | Technology |
|-----------|------|------------|
| TEN VAD | Frame-level voice detection | WASM module (277KB) |
| TEN Turn Detection | Turn-taking logic | Integrated with VAD output |
| Web Interface | Audio capture & visualization | Browser APIs |
| Backend | Agent orchestration | TEN Framework runtime |

**Deployment Configuration:**
- Uses WebAssembly build: `lib/Web/ten_vad.wasm` (277KB)
- JavaScript wrapper: `lib/Web/ten_vad.js` with `createVADModule()` factory
- Real-time processing in browser with low latency (RTF: 0.010 on macOS M1)

**Sources:** [README.md:96-100](), [README.md:189-193]()

---

## 8.2 Configuration and Tuning

TEN VAD exposes two primary configuration parameters that control detection behavior and computational load. This section describes tuning strategies for different deployment scenarios.

### Parameter Reference

```mermaid
graph TB
    subgraph "Configuration Parameters"
        HopSize["hop_size<br/>Frame length in samples<br/>Default: 256 (16ms)<br/>Supported: 160, 256"]
        
        Threshold["threshold<br/>Detection probability cutoff<br/>Default: 0.5<br/>Range: 0.0 - 1.0"]
    end
    
    subgraph "API Entry Points"
        CCreate["C API<br/>ten_vad_create(handle, hop_size, threshold)"]
        PyInit["Python<br/>TenVad(__init__(hop_size, threshold))"]
        JavaInit["Java<br/>TenVad(int hopSize, float threshold)"]
        GoInit["Go<br/>NewVad(hopSize, threshold)"]
        JSInit["JavaScript<br/>createVADModule().then(TenVAD(hopSize, threshold))"]
    end
    
    HopSize --> CCreate
    Threshold --> CCreate
    
    CCreate -.->|"wrapped by"| PyInit
    CCreate -.->|"wrapped by"| JavaInit
    CCreate -.->|"wrapped by"| GoInit
    CCreate -.->|"wrapped by"| JSInit
    
    subgraph "Impact on System"
        Latency["Processing Latency<br/>Lower hop_size = Lower latency<br/>160 samples = 10ms<br/>256 samples = 16ms"]
        
        Precision["Detection Precision<br/>Higher threshold = Fewer false positives<br/>Lower threshold = Fewer false negatives"]
        
        RTF["Computational Load<br/>Smaller hop_size = More frequent inference<br/>Higher RTF (Real-Time Factor)"]
    end
    
    HopSize -.-> Latency
    HopSize -.-> RTF
    Threshold -.-> Precision
```

**Sources:** [README.md:224-227](), [examples/TestTenVad.java:28-29](), [include/TenVad.java:28-35]()

### hop_size Configuration

The `hop_size` parameter determines the number of audio samples processed per frame. This directly impacts system latency and computational load.

**Supported Values:**
- `160` samples = 10ms at 16kHz (lower latency, higher computation)
- `256` samples = 16ms at 16kHz (balanced, default)

**Code Entry Points:**

| Language | File Path | Constructor/Function |
|----------|-----------|---------------------|
| C | `include/ten_vad.h` | `ten_vad_create(handle, hop_size, threshold)` |
| Python | `ten_vad.py` | `TenVad(hop_size=256, threshold=0.5)` |
| Java | `include/TenVad.java:28` | `new TenVad(int hopSize, float threshold)` |
| Go | `examples/go-tenvad/main.go` | `NewVad(hopSize, threshold)` |
| JavaScript | `lib/Web/ten_vad.js` | `new TenVAD(hopSize, threshold)` |

**Tuning Strategy:**

```mermaid
graph TD
    UseCase{{"Use Case"}}
    
    UseCase -->|"Conversational AI<br/>Low latency critical"| LowLatency["hop_size = 160<br/>10ms frames<br/>Faster agent response"]
    
    UseCase -->|"Batch Processing<br/>Efficiency priority"| Balanced["hop_size = 256<br/>16ms frames<br/>Lower RTF"]
    
    UseCase -->|"Real-time Streaming<br/>Balance needed"| Default["hop_size = 256<br/>Default configuration<br/>Best precision/recall"]
    
    LowLatency --> Tradeoff1["Tradeoff:<br/>+60% more inference calls<br/>Higher CPU usage"]
    
    Balanced --> Tradeoff2["Tradeoff:<br/>+6ms additional latency<br/>Lower CPU usage"]
```

**Performance Impact Example (Intel Xeon Gold 6348):**
- `hop_size=160`: Processes 100 frames/second, RTF ≈ 0.0129
- `hop_size=256`: Processes 62.5 frames/second, RTF = 0.0086

**Sources:** [README.md:224-227](), [README.md:168-174]()

### threshold Configuration

The `threshold` parameter controls the probability cutoff for binary voice/non-voice classification. The neural network outputs a probability in range [0.0, 1.0]; the threshold converts this to a binary flag.

**Default Value:** `0.5` (chosen for balanced precision-recall on test dataset)

**Tuning Guidelines:**

| Threshold Range | Behavior | Use Case |
|----------------|----------|----------|
| `0.3 - 0.4` | Low threshold, high sensitivity | Background noise tolerance needed; minimize missed speech |
| `0.5` | Balanced (default) | General purpose; optimal PR tradeoff on test set |
| `0.6 - 0.7` | High threshold, conservative | Low false positive rate critical; speech-heavy audio |

**Precision-Recall Trade-off:**

```mermaid
graph LR
    subgraph "Threshold Impact"
        Low["Low Threshold<br/>e.g., 0.3<br/>High Recall<br/>More false positives"]
        
        Default["Default Threshold<br/>0.5<br/>Balanced<br/>Best F1 score"]
        
        High["High Threshold<br/>e.g., 0.7<br/>High Precision<br/>More false negatives"]
    end
    
    Low -.->|"increasing threshold"| Default
    Default -.->|"increasing threshold"| High
    
    Note1["See PR curves:<br/>examples/plot_pr_curves.py<br/>Visualizes threshold impact"]
```

**Important Note from README:**
> "Note that the default threshold of 0.5 is used to generate binary speech indicators... This threshold needs to be tuned according to your domain-specific task."

**Domain-Specific Adaptation:**

1. **Noisy Environments:** Lower threshold (0.3-0.4) to maintain detection in presence of background noise
2. **Clean Studio Audio:** Higher threshold (0.6-0.7) to reduce false positives from breathing, clicks
3. **Multi-Speaker Scenarios:** May require dynamic threshold adjustment based on speaker energy levels

**Code Example (Java):**

[include/TenVad.java:28-35]() shows constructor accepting threshold parameter:
```java
public TenVad(int hopSize, float threshold) {
    this.hopSize = hopSize;
    this.threshold = threshold;
    PointerByReference ref = new PointerByReference();
    int res = CLib.INSTANCE.ten_vad_create(ref, hopSize, threshold);
    // ...
}
```

**Sources:** [README.md:118-121](), [include/TenVad.java:28-35]()

### Optimization for Different Platforms

TEN VAD performance characteristics vary across platforms due to CPU architecture and optimization levels. The following table guides platform-specific tuning:

| Platform | CPU Example | Default RTF | Recommended hop_size | Notes |
|----------|-------------|-------------|---------------------|-------|
| Linux Server | Intel Xeon Gold 6348 | 0.0086 | 160 or 256 | Use 160 for ultra-low latency |
| Linux Desktop | AMD Ryzen 9 5900X | 0.0150 | 256 | Balanced performance |
| Windows Desktop | Intel i7-10710U | 0.0150 | 256 | Standard configuration |
| macOS Desktop | Apple M1 | 0.0160 | 256 | Excellent efficiency |
| Web (WASM) | M1 Browser | 0.010 | 256 | Limited to WASM performance |
| Android | Snapdragon 450 | 0.0490 | 256 only | Avoid 160 on low-end devices |
| iOS | iPhone 8 (A11) | 0.0050 | 160 or 256 | Can use 160 for low latency |

**Mobile-Specific Considerations:**
- Android arm7 devices: Stick with default `hop_size=256` to avoid battery drain
- iOS devices: Modern devices (A11+) can handle `hop_size=160` efficiently
- Web deployments: WASM performance adequate for real-time with default settings

**Sources:** [README.md:144-214]()

---

## 8.3 Real-World Integrations

This section documents integration patterns and case studies from production deployments of TEN VAD.

### sherpa-onnx ASR Enhancement

The k2-fsa/sherpa-onnx project integrated TEN VAD to improve Automatic Speech Recognition (ASR) quality through more precise speech segment extraction.

**Integration Pattern:**

```mermaid
graph TB
    subgraph "Before Integration"
        AudioOld["Audio Stream"]
        WebRTCVAD["WebRTC VAD<br/>Pitch-based detection"]
        ImpreciseSeg["Imprecise Segments<br/>Includes silence/noise<br/>at boundaries"]
        ASROld["ASR Engine"]
        ErrorsOld["Recognition Errors<br/>Due to boundary noise"]
        
        AudioOld --> WebRTCVAD
        WebRTCVAD --> ImpreciseSeg
        ImpreciseSeg --> ASROld
        ASROld --> ErrorsOld
    end
    
    subgraph "After Integration"
        AudioNew["Audio Stream"]
        TenVAD["TEN VAD<br/>Neural network<br/>Superior precision"]
        PreciseSeg["Precise Segments<br/>Clean speech boundaries"]
        ASRNew["ASR Engine"]
        BetterResults["Improved Recognition<br/>Fewer boundary errors"]
        
        AudioNew --> TenVAD
        TenVAD --> PreciseSeg
        PreciseSeg --> ASRNew
        ASRNew --> BetterResults
    end
    
    Note1["Documented at:<br/>k2-fsa.github.io/sherpa/onnx/vad/ten-vad.html"]
```

**Technical Implementation Details:**

1. **API Integration:** sherpa-onnx calls TEN VAD C API directly
2. **Frame Processing:** Processes audio in 16ms frames (256 samples)
3. **Segment Extraction Logic:**
   - Accumulates consecutive frames with `flag=1` (voice detected)
   - Applies temporal smoothing to avoid fragmentation
   - Extracts segment when transition to `flag=0` occurs
4. **Performance Benefit:** More accurate segment boundaries reduce ASR word error rate (WER)

**Comparison with Previous Approach:**

| Metric | WebRTC VAD | TEN VAD | Improvement |
|--------|------------|---------|-------------|
| Precision @ 0.9 Recall | ~0.75 | ~0.90 | +20% |
| Library Size | Embedded in sherpa | 306KB | Comparable |
| Segment Boundary Accuracy | Moderate | High | Qualitative improvement |

**Developer Testimonial from README:**
> "TEN VAD's overall performance is better than Silero VAD. Its high accuracy and low resource consumption helped us improve efficiency and significantly reduce costs."

**Sources:** [README.md:27-27](), [README.md:112-121](), [README.md:230-233]()

### Conversational AI Agent Pattern

TEN VAD is optimized for conversational AI systems requiring low-latency turn detection. This pattern is used in TEN Agent Examples and production deployments.

**Agent-Friendly Architecture:**

```mermaid
sequenceDiagram
    participant User as User Speech
    participant Audio as Audio Capture<br/>16kHz PCM
    participant VAD as TEN VAD<br/>ten_vad_process()
    participant TurnLogic as Turn Detection Logic
    participant Agent as Agent LLM
    participant TTS as Text-to-Speech
    participant Speaker as Audio Output
    
    Note over User,Speaker: Conversational Turn Cycle
    
    User->>Audio: Start speaking
    
    loop Every 16ms frame
        Audio->>VAD: 256 samples
        VAD->>TurnLogic: probability, flag
        
        alt Voice activity (flag=1)
            TurnLogic->>TurnLogic: Accumulate speech context
        else Silence detected (flag=0)
            TurnLogic->>TurnLogic: Increment silence counter
        end
        
        alt Silence duration > threshold
            TurnLogic->>Agent: User turn complete
            Note over TurnLogic,Agent: Agent-Friendly:<br/>Rapid detection of<br/>speech-to-silence transition
        end
    end
    
    Agent->>Agent: Process user utterance
    Agent->>TTS: Generate response
    TTS->>Speaker: Play agent response
    
    Note over VAD,TurnLogic: Key Advantage:<br/>Fast speech-to-non-speech detection<br/>vs "several hundred milliseconds" delay in Silero
```

**Critical Performance Characteristic:**

From README [README.md:133-139]():
> "TEN VAD rapidly detects speech-to-non-speech transitions, whereas Silero VAD suffers from a delay of several hundred milliseconds, resulting in increased end-to-end latency in human-agent interaction systems."

**Implementation Pattern (Java Example):**

[examples/TestTenVad.java:140-183]() demonstrates microphone input processing:
```java
public static void processMicrophoneInput() {
    TenVad vad = new TenVad(HOP_SIZE, THRESHOLD);
    // Set up audio capture at 16kHz
    AudioFormat format = new AudioFormat(16000, 16, 1, true, false);
    TargetDataLine line = (TargetDataLine) AudioSystem.getLine(info);
    
    while (true) {
        // Capture frame
        int bytesRead = line.read(buffer, 0, buffer.length);
        // Convert to short array and process
        TenVad.VadResult result = vad.process(frame);
        // Check result.isVoiceDetected() for turn logic
    }
}
```

**Turn Detection Parameters:**

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| Voice threshold | 0.5 | Probability cutoff for voice detection |
| Silence frames | 30-50 frames | Number of consecutive silence frames to trigger turn end |
| Silence duration | 0.5-0.8 seconds | Real-time silence duration (30-50 × 16ms) |
| Voice frames | 10-15 frames | Minimum voice frames to start turn |

**Sources:** [README.md:133-139](), [examples/TestTenVad.java:140-183]()

### Hugging Face Interactive Demo

The `ten-agent-demo` Hugging Face Space deploys TEN VAD in a browser-based conversational AI interface.

**Web Deployment Architecture:**

```mermaid
graph TB
    subgraph "Browser Environment"
        UserMic["User Microphone<br/>getUserMedia() API"]
        
        AudioContext["Web Audio API<br/>AudioContext<br/>16kHz resampling"]
        
        WADModule["TEN VAD WASM Module<br/>ten_vad.wasm (277KB)<br/>Loaded via ten_vad.js"]
        
        UIViz["UI Visualization<br/>Real-time VAD display"]
    end
    
    subgraph "Backend Services"
        TurnService["Turn Detection Service<br/>Aggregates VAD output"]
        
        AgentOrch["Agent Orchestration<br/>TEN Framework runtime"]
        
        LLMService["LLM Service<br/>GPT/Claude/etc."]
        
        TTSService["TTS Service<br/>Audio synthesis"]
    end
    
    UserMic --> AudioContext
    AudioContext -->|"PCM frames"| WADModule
    WADModule -->|"probability, flag"| UIViz
    WADModule -->|"via WebSocket"| TurnService
    
    TurnService -->|"turn events"| AgentOrch
    AgentOrch --> LLMService
    AgentOrch --> TTSService
    TTSService -->|"audio response"| AudioContext
    
    Note1["WASM Performance:<br/>RTF: 0.010 (macOS M1)<br/>Real-time capable"]
```

**Key Implementation Details:**

1. **WASM Loading:** Uses `createVADModule()` factory from `lib/Web/ten_vad.js`
2. **Audio Processing:** Web Audio API resamples microphone input to 16kHz
3. **Frame Buffering:** JavaScript accumulates samples into 256-sample frames
4. **WebSocket Communication:** Sends VAD results to backend for turn detection
5. **Visualization:** Real-time display of VAD probability for user feedback

**Performance Characteristics:**
- **WASM Size:** 277KB (smallest deployment target)
- **Load Time:** ~100ms on modern browsers
- **RTF:** 0.010 on macOS M1 Chrome (real-time capable)
- **Memory Usage:** Minimal WASM heap allocation

**Code Entry Point:** `lib/Web/ten_vad.js` provides JavaScript interface:
- `createVADModule()`: Asynchronous WASM module factory
- `TenVAD` class: High-level wrapper for browser usage
- Example usage in `examples/test_browser.html`

**Sources:** [README.md:96-100](), [README.md:189-193](), [README.md:400-418]()

### Integration Best Practices

Based on production deployments, the following patterns are recommended:

**1. Resource Management:**
- Always call `ten_vad_destroy()` / `.destroy()` to free native resources
- Use try-finally blocks to ensure cleanup even on exceptions
- For long-running processes, consider VAD instance pooling

**2. Audio Format Validation:**
- Verify 16kHz sample rate before processing (see [examples/TestTenVad.java:72-80]())
- Ensure 16-bit PCM mono audio format
- Handle sample rate conversion at audio capture layer, not VAD layer

**3. Frame Alignment:**
- Buffer audio samples to exact `hop_size` (160 or 256 samples)
- Avoid partial frames; buffer incomplete frames until next audio chunk
- Maintain frame sequence for temporal consistency

**4. Error Handling:**
- Check return codes from C API (0 = success, non-zero = error)
- Handle library loading failures gracefully (see [include/TenVad.java:75-102]())
- Log VAD initialization parameters for debugging

**5. Performance Monitoring:**
- Track RTF (Real-Time Factor) in production
- Monitor frame processing time to detect performance degradation
- Alert if RTF exceeds 0.5 (50% of real-time, safety threshold)

**Sources:** [examples/TestTenVad.java:64-125](), [include/TenVad.java:28-54]()

---

