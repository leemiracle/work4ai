<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page Metrics and Monitoring · fetched 2026-11-25 -->

# Metrics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/v2v-latency-testing.md](docs/v2v-latency-testing.md)
- [pipecat_bots/v2v_metrics.py](pipecat_bots/v2v_metrics.py)

</details>



**Purpose**: Document the metrics collection and monitoring capabilities available in the bot pipelines, including voice-to-voice latency measurement, audio recording for post-conversation analysis, and built-in Pipecat framework metrics.

For performance optimization strategies using these metrics, see [Performance and Optimization](#10). For detailed benchmarking procedures and interpretation, see [Metrics and Benchmarking](#10.4).

---

## V2VMetricsProcessor

The `V2VMetricsProcessor` measures end-to-end voice-to-voice (V2V) latency by tracking the time from when a user stops speaking until the bot begins responding with audio. This is the most critical latency metric for conversational AI systems, as it directly impacts perceived responsiveness.

### Measurement Methodology

The processor uses the same VAD silence threshold (`vad_stop_secs`) as the VAD analyzer to ensure consistent timing boundaries. When the user stops speaking (detected by `vad_stop_secs` seconds of silence), the V2V timer starts. When the first audio output frame from TTS reaches the processor, the timer stops and the latency is logged.

### V2V Timing Logic Diagram

```mermaid
sequenceDiagram
    participant "User" as User
    participant "VAD" as SileroVADAnalyzer
    participant "STT" as NVidiaWebSocketSTTService
    participant "LLM" as LlamaCppBufferedLLMService
    participant "TTS" as MagpieWebSocketTTSService
    participant "V2V" as V2VMetricsProcessor
    
    Note over User,V2V: User speaking
    User->>VAD: Audio stream
    VAD->>STT: Audio frames
    
    Note over User,V2V: Silence detected
    VAD->>VAD: Silence threshold reached
    VAD->>V2V: "VADUserStoppedSpeakingFrame"
    Note over V2V: Start V2V timer (capture time.time())
    
    STT->>LLM: Final transcript
    LLM->>TTS: Generated text
    TTS->>V2V: "BotStartedSpeakingFrame" (first audio chunk)
    
    Note over V2V: Stop V2V timer
    V2V->>V2V: Calculate: v2v_time = (now - start) + vad_stop_secs
    Note over V2V: Log "V2VMetrics: ServerVoiceToVoice TTFB"
    V2V->>User: Audio output begins
```

**Sources**: [pipecat_bots/v2v_metrics.py:18-77](), [pipecat_bots/bot_interleaved_streaming.py:164](), [docs/v2v-latency-testing.md:136-146]()

### Configuration

The processor is instantiated with the VAD silence threshold parameter to ensure timing consistency. It adds this value to the measured frame-to-frame time to account for the physical silence duration required for detection [pipecat_bots/v2v_metrics.py:51-52]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vad_stop_secs` | `float` | 0.2 | Silence duration that triggers user turn end (matches VAD config) |

**Implementation Example**:

The `V2VMetricsProcessor` is placed in the pipeline after TTS and before transport output [pipecat_bots/bot_interleaved_streaming.py:234]():

```python
# pipecat_bots/bot_interleaved_streaming.py:164
v2v_metrics = V2VMetricsProcessor(vad_stop_secs=VAD_STOP_SECS)

# Pipeline placement (lines 226-236)
pipeline_processors = [
    transport.input(),
    rtvi,
    stt,
    context_aggregator.user(),
    context_timing,
    llm,
    tts,
    v2v_metrics,  # Measures latency here
    transport.output(),
]
```

**Sources**: [pipecat_bots/v2v_metrics.py:29-38](), [pipecat_bots/bot_interleaved_streaming.py:164](), [pipecat_bots/bot_interleaved_streaming.py:226-236]()

### Typical Latency Ranges

Expected V2V latency varies by bot variant and LLM mode. Under optimized conditions (warm KV cache), the system achieves ~500ms average V2V latency [docs/v2v-latency-testing.md:157-162]().

| Metric | Min | P50 (Avg) | P90 | Max |
|--------|-----|-----------|-----|-----|
| ASR TTFB | 16ms | 18ms | 21ms | 24ms |
| LLM TTFB | 88ms | 162ms | 184ms | 205ms |
| TTS TTFB | 100ms | 107ms | 112ms | 113ms |
| **V2V TTFB** | **432ms** | **508ms** | **544ms** | **3463ms*** |

*\*Note: High max values are typically due to SmartTurn INCOMPLETE detection logic [docs/v2v-latency-testing.md:182]().*

**Sources**: [docs/v2v-latency-testing.md:157-162](), [docs/v2v-latency-testing.md:127-132]()

---

## Audio Recording with AudioBufferProcessor

The `AudioBufferProcessor` enables stereo recording of complete conversations for post-conversation analysis, debugging, and quality assessment. User audio is recorded on the left channel, bot audio on the right channel [pipecat_bots/bot_interleaved_streaming.py:168-184]().

### Recording Architecture

```mermaid
graph TB
    "transport.input()"["transport.input()"]
    "Pipeline"["Pipeline Processors<br/>(STT, LLM, TTS)"]
    "transport.output()"["transport.output()"]
    "AudioBufferProcessor"["AudioBufferProcessor<br/>(num_channels=2)"]
    "save_audio_file"["save_audio_file()"]
    "FileSystem"["recordings/*.wav"]
    
    "transport.input()" -->|"User audio (Left)"| "Pipeline"
    "Pipeline" --> "transport.output()"
    
    "transport.input()" -.parallel.-> "AudioBufferProcessor"
    "transport.output()" -.parallel.-> "AudioBufferProcessor"
    
    "AudioBufferProcessor" --"on_audio_data event"--> "save_audio_file"
    "save_audio_file" --> "FileSystem"
    
    Note1["Recording starts:<br/>on_client_ready event"]
    Note2["Recording stops:<br/>on_client_disconnected event"]
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:168-184](), [pipecat_bots/bot_interleaved_streaming.py:238-242](), [pipecat_bots/bot_interleaved_streaming.py:91-109]()

### Configuration

Audio recording is controlled via environment variable and requires explicit setup:

| Environment Variable | Type | Default | Description |
|---------------------|------|---------|-------------|
| `ENABLE_RECORDING` | `string` | `"false"` | Set to `"true"` to enable recording |

**Configuration Example**:

```python
# pipecat_bots/bot_interleaved_streaming.py:78
ENABLE_RECORDING = os.getenv("ENABLE_RECORDING", "false").lower() == "true"

# Conditional instantiation (line 168)
audiobuffer = AudioBufferProcessor(num_channels=2) if ENABLE_RECORDING else None
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:78](), [pipecat_bots/bot_interleaved_streaming.py:168]()

### Recording Lifecycle

The recording lifecycle is managed through event handlers:

1. **Start Recording**: Triggered when RTVI client is ready [pipecat_bots/bot_interleaved_streaming.py:256-263]().
2. **Accumulate Audio**: Both channels recorded in parallel with pipeline processing.
3. **Save Recording**: On client disconnect, audio saved to WAV file with timestamp [pipecat_bots/bot_interleaved_streaming.py:172-183]().

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:172-183](), [pipecat_bots/bot_interleaved_streaming.py:256-263]()

### Recording Format

All recordings are saved as WAV files with the following specifications:

| Property | Value | Description |
|----------|-------|-------------|
| Format | WAV (PCM) | Standard uncompressed audio |
| Sample Width | 16-bit | CD-quality audio depth [pipecat_bots/bot_interleaved_streaming.py:101]() |
| Channels | 2 (stereo) | Left: User, Right: Bot |
| Sample Rate | Variable | Matches transport sample rate |
| Filename | `YYYY-MM-DDTHH-MM-SS-ffffff.wav` | ISO 8601 with microseconds [pipecat_bots/bot_interleaved_streaming.py:174]() |
| Location | `recordings/` | Relative to project root [pipecat_bots/bot_interleaved_streaming.py:79]() |

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:79](), [pipecat_bots/bot_interleaved_streaming.py:91-109]()

---

## Built-in Pipecat Metrics

The Pipecat framework provides built-in metrics collection through `PipelineParams` configuration. These metrics track frame processing times, queue depths, and resource usage across all pipeline processors.

### Metrics Configuration

Metrics are enabled via `PipelineParams` when creating the `PipelineTask` [pipecat_bots/bot_interleaved_streaming.py:246-254]():

```python
# pipecat_bots/bot_interleaved_streaming.py:246-254
task = PipelineTask(
    pipeline,
    params=PipelineParams(
        enable_metrics=True,           # Frame processing metrics
        enable_usage_metrics=True,     # Resource usage metrics
    ),
    observers=[RTVIObserver(rtvi)],
)
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:246-254]()

---

## Custom Timing Instrumentation

Beyond built-in metrics, custom timing instrumentation can be added by creating processors that log timestamps at specific pipeline points. This is useful for debugging latency bottlenecks and understanding frame flow timing.

### ContextTimingWrapper Example

The `ContextTimingWrapper` demonstrates custom timing instrumentation by logging when `LLMMessagesFrame` passes through the pipeline [pipecat_bots/bot_interleaved_streaming.py:58-67]():

```python
# pipecat_bots/bot_interleaved_streaming.py:58-67
class ContextTimingWrapper(FrameProcessor):
    """Log when LLMMessagesFrame passes through for V2V timing investigation."""

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)

        if isinstance(frame, LLMMessagesFrame):
            logger.debug(f"ContextTiming: LLMMessagesFrame at {time.time():.3f}")

        await self.push_frame(frame, direction)
```

**Pipeline Integration**:

```python
# pipecat_bots/bot_interleaved_streaming.py:223-231
pipeline_processors = [
    transport.input(),
    rtvi,
    stt,
    context_aggregator.user(),
    context_timing,  # Custom timing instrumentation
    llm,
    tts,
    v2v_metrics,
]
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:58-67](), [pipecat_bots/bot_interleaved_streaming.py:223-231]()

---

## Metrics Data Flow

The complete metrics data flow through the pipeline architecture:

```mermaid
graph TB
    subgraph "Metrics Collection Points"
        "SileroVADAnalyzer"["SileroVADAnalyzer<br/>(VAD_STOP_SECS: 0.2)"]
        "NVidiaWebSocketSTTService"["NVidiaWebSocketSTTService"]
        "ContextTimingWrapper"["ContextTimingWrapper<br/>(custom logging)"]
        "LlamaCppBufferedLLMService"["LlamaCppBufferedLLMService"]
        "MagpieWebSocketTTSService"["MagpieWebSocketTTSService"]
        "V2VMetricsProcessor"["V2VMetricsProcessor<br/>(V2V latency)"]
        "AudioBufferProcessor"["AudioBufferProcessor<br/>(stereo recording)"]
    end
    
    subgraph "Metrics Output"
        "Logs"["Logger Output<br/>(structured logs)"]
        "Recordings"["WAV Files<br/>(recordings/*.wav)"]
        "PipecatMetrics"["Pipecat Metrics<br/>(TTFBMetricsData)"]
    end
    
    "SileroVADAnalyzer" -->|"VADUserStoppedSpeakingFrame"| "V2VMetricsProcessor"
    "NVidiaWebSocketSTTService" -->|"Log NemotronSTT TTFB"| "Logs"
    "ContextTimingWrapper" -->|"Log LLMMessagesFrame timing"| "Logs"
    "LlamaCppBufferedLLMService" -->|"Log LLM TTFB"| "Logs"
    "MagpieWebSocketTTSService" -->|"BotStartedSpeakingFrame"| "V2VMetricsProcessor"
    "MagpieWebSocketTTSService" -->|"Log Magpie TTS TTFB"| "Logs"
    
    "V2VMetricsProcessor" -->|"ServerVoiceToVoice TTFB"| "Logs"
    "V2VMetricsProcessor" -->|"MetricsFrame"| "PipecatMetrics"
    "AudioBufferProcessor" -->|"on_audio_data"| "Recordings"
```

**Sources**: [pipecat_bots/v2v_metrics.py:18-77](), [pipecat_bots/bot_interleaved_streaming.py:58-67](), [docs/v2v-latency-testing.md:59-64]()

---

## Summary

The metrics and monitoring capabilities in the Nemotron voice agent system provide comprehensive observability:

| Capability | Implementation | Purpose |
|------------|----------------|---------|
| **V2V Latency** | `V2VMetricsProcessor` | End-to-end response time measurement [pipecat_bots/v2v_metrics.py:18]() |
| **Audio Recording** | `AudioBufferProcessor` | Stereo conversation capture for analysis [pipecat_bots/bot_interleaved_streaming.py:168]() |
| **Processing Metrics** | `PipelineParams(enable_metrics=True)` | Frame processing and throughput tracking [pipecat_bots/bot_interleaved_streaming.py:248]() |
| **Usage Metrics** | `PipelineParams(enable_usage_metrics=True)` | Token counts and API usage [pipecat_bots/bot_interleaved_streaming.py:249]() |
| **Custom Timing** | `ContextTimingWrapper` | Targeted latency debugging [pipecat_bots/bot_interleaved_streaming.py:58]() |

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:58-272](), [pipecat_bots/v2v_metrics.py:1-77]()

---

