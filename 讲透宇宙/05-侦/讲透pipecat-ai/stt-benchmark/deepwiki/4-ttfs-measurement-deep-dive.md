<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 4 TTFS Measurement Deep Dive · fetched 2026-11-25 -->

# TTFS Measurement Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/measuring-ttfs.md](docs/measuring-ttfs.md)
- [src/stt_benchmark/cli/benchmark.py](src/stt_benchmark/cli/benchmark.py)

</details>



This document provides a technical deep dive into how TTFS (Time To Final Segment) latency is measured in the STT Benchmark system. It covers the measurement methodology, the Pipecat integration architecture, and the implementation details.

For information about interpreting TTFS results and understanding latency percentiles, see [Interpreting TTFS Metrics](#4.2). For guidance on using TTFS measurements in production Pipecat voice agents, see [Pipecat Integration](#4.3).

## What is TTFS?

**TTFS (Time To Final Segment)** measures the time from when a user stops speaking to when the final transcription segment is received from the STT service. This is fundamentally different from typical request/response latency measurement.

### Why Traditional Latency Measurement Doesn't Apply

For discrete services like LLMs or TTS, latency is straightforward:
- **Request sent** → **Response received** = latency

For streaming STT services, there is no discrete request:
- Audio streams continuously to the STT service
- The service emits multiple partial `TranscriptionFrame` objects over time
- There is no clear "request" timestamp to measure from

The TTFS measurement solves this by anchoring to **when the user actually stopped speaking** as determined by VAD (Voice Activity Detection).

### Why TTFS Matters for Voice Agents

In a conversational voice agent pipeline, the agent cannot respond until it has the complete user utterance transcribed. TTFS directly determines how long the agent must wait before it can begin LLM inference and TTS generation. Lower TTFS means more natural, responsive conversations.

**Sources:** [README.md:98-128](), [docs/measuring-ttfs.md:42-53]()

## Measurement Architecture

The TTFS measurement system is built on the Pipecat framework and uses the observer pattern to capture timing data and transcription output.

### Component Overview

```mermaid
graph TB
    subgraph "BenchmarkRunner"
        Runner["BenchmarkRunner<br/>(vad_stop_secs)"]
    end
    
    subgraph "PipelineTask"
        Pipeline["PipelineTask<br/>Orchestrates execution"]
        Transport["SyntheticInput<br/>Transport"]
        VAD["Silero VAD<br/>Speech detection"]
        STT["STTService<br/>(Pipecat abstraction)"]
        
        MetricsObs["MetricsCollector<br/>Observer"]
        TranscriptObs["TranscriptionCollector<br/>Observer"]
    end
    
    subgraph "External Service"
        API["STT Provider API<br/>(Deepgram, OpenAI, etc.)"]
    end
    
    subgraph "Data Storage"
        DB["Database<br/>benchmark_results table"]
    end
    
    Runner -->|"Creates"| Pipeline
    Runner -->|"Attaches"| MetricsObs
    Runner -->|"Attaches"| TranscriptObs
    
    Pipeline -->|"Contains"| Transport
    Pipeline -->|"Contains"| VAD
    Pipeline -->|"Contains"| STT
    
    Transport -->|"PCM audio"| VAD
    Transport -->|"PCM audio"| STT
    
    VAD -->|"VADUserStoppedSpeakingFrame"| MetricsObs
    STT -->|"TranscriptionFrame(s)"| TranscriptObs
    STT -->|"Audio stream"| API
    API -->|"Transcription segments"| STT
    
    MetricsObs -->|"Computes TTFS"| DB
    TranscriptObs -->|"Stores transcription"| DB
```

**Key Components:**

| Component | Role | Implementation |
|-----------|------|----------------|
| `BenchmarkRunner` | Orchestrates benchmark execution for each sample | [src/stt_benchmark/pipeline/benchmark_runner.py]() |
| `SyntheticInput` | Plays audio files at real-time pace with VAD | Pipecat transport |
| `Silero VAD` | Detects speech start/stop events | Pipecat VAD processor |
| `STTService` | STT provider abstraction (20+ services) | [src/stt_benchmark/services.py]() |
| `MetricsCollector` | Captures timing data and computes TTFS | [src/stt_benchmark/pipeline/observers.py]() |
| `TranscriptionCollector` | Captures final transcription text | [src/stt_benchmark/pipeline/observers.py]() |

**Sources:** [README.md:222-241](), [src/stt_benchmark/cli/benchmark.py:132-179]()

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant Runner as BenchmarkRunner
    participant Pipeline as PipelineTask
    participant Transport as SyntheticInput
    participant VAD as Silero VAD
    participant STT as STTService
    participant API as External API
    participant MetricsObs as MetricsCollector
    participant TransObs as TranscriptionCollector
    
    Runner->>Pipeline: create with observers
    Runner->>Transport: load audio file
    Runner->>Pipeline: run()
    
    loop Audio streaming
        Transport->>VAD: PCM audio frames
        Transport->>STT: PCM audio frames
        VAD->>VAD: detect speech
        STT->>API: stream audio
        API->>STT: partial transcripts
        STT->>TransObs: TranscriptionFrame (partial)
    end
    
    VAD->>VAD: silence detected (stop_secs)
    VAD->>MetricsObs: VADUserStoppedSpeakingFrame
    MetricsObs->>MetricsObs: record stop_timestamp
    MetricsObs->>MetricsObs: compute speech_end_time
    
    API->>STT: final transcript segment
    STT->>TransObs: TranscriptionFrame (final)
    TransObs->>TransObs: record final_transcript
    TransObs->>TransObs: record final_timestamp
    
    MetricsObs->>MetricsObs: TTFS = final_timestamp - speech_end_time
    
    Pipeline->>Runner: execution complete
    Runner->>Runner: collect results from observers
    Runner->>Runner: create BenchmarkResult
```

**Sources:** [src/stt_benchmark/pipeline/benchmark_runner.py](), [README.md:222-241]()

## The TTFS Calculation

### Timing Reference Points

The TTFS calculation uses two critical timestamps:

1. **`speech_end_time`**: When the user actually stopped speaking
2. **`final_transcript_time`**: When the last transcription segment was received

```
TTFS = final_transcript_time - speech_end_time
```

### Detailed Timing Diagram

```mermaid
graph LR
    subgraph "Timeline"
        T0["t=0<br/>VADUserStarted<br/>SpeakingFrame"]
        T1["t=T1<br/>Actual speech<br/>ends"]
        T2["t=T2<br/>VAD detects<br/>silence"]
        T3["t=T3<br/>Final transcript<br/>received"]
    end
    
    subgraph "Audio Flow"
        Audio["Audio streaming to STT provider"]
    end
    
    subgraph "Transcript Segments"
        Partial1["Partial transcript 1"]
        Partial2["Partial transcript 2"]
        Final["Final transcript"]
    end
    
    subgraph "VAD Events"
        StopFrame["VADUserStopped<br/>SpeakingFrame"]
    end
    
    subgraph "Calculated Values"
        SpeechEnd["speech_end_time<br/>= T2 - stop_secs"]
        TTFS["TTFS<br/>= T3 - speech_end_time"]
    end
    
    T0 -->|"User speaks"| T1
    T1 -->|"VAD delay"| T2
    T2 -->|"Processing"| T3
    
    T0 -.-> Audio
    Audio -.-> T3
    
    Audio -.-> Partial1
    Audio -.-> Partial2
    Audio -.-> Final
    
    T2 -.-> StopFrame
    StopFrame --> SpeechEnd
    T3 -.-> Final
    Final --> TTFS
    SpeechEnd --> TTFS
```

### The `speech_end_time` Calculation

The critical insight is that the VAD doesn't signal "user stopped speaking" immediately. It waits for a configured silence duration (`stop_secs`, default 0.2s) before emitting a `VADUserStoppedSpeakingFrame`.

Therefore:
```python
speech_end_time = vad_stop_timestamp - stop_secs
```

Where:
- `vad_stop_timestamp` is the timestamp of the `VADUserStoppedSpeakingFrame`
- `stop_secs` is the VAD silence threshold (default 0.2 seconds)

This adjustment ensures we measure from when the user **actually** stopped speaking, not when the VAD detected it.

**Sources:** [README.md:98-128](), [docs/measuring-ttfs.md:42-53]()

### Why the Final Transcript?

Streaming STT services emit multiple `TranscriptionFrame` objects as audio is processed:

```
TranscriptionFrame 1: "Hello how"
TranscriptionFrame 2: "Hello how are"
TranscriptionFrame 3: "Hello how are you"  ← Final
```

We cannot know when the STT service finalized audio for intermediate transcripts, so we measure from the **final** transcript segment. The VAD signal tells us when the user stopped speaking, allowing us to calculate meaningful latency even though transcription happens continuously.

### VAD `stop_secs` Parameter

The `--vad-stop-secs` CLI parameter configures the VAD silence threshold:

```bash
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3
```

| Value | Effect |
|-------|--------|
| Lower (e.g., 0.1s) | VAD triggers faster, but may cut off slow speakers |
| Higher (e.g., 0.5s) | More conservative, but adds latency to measurement |
| Default (0.2s) | Balanced setting that works well in testing |

**Important:** The `stop_secs` value should match your production VAD configuration to get accurate TTFS measurements for your use case.

**Sources:** [src/stt_benchmark/cli/benchmark.py:55-60](), [docs/measuring-ttfs.md:66-72]()

## Implementation Details

### BenchmarkRunner Class

The `BenchmarkRunner` class orchestrates TTFS measurement for batches of audio samples:

```python
# Core responsibilities:
# 1. Load audio files
# 2. Create Pipecat pipeline with VAD and STT service
# 3. Attach observer instances
# 4. Execute pipeline and collect results
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `__init__(vad_stop_secs)` | Initialize with VAD configuration |
| `benchmark_batch()` | Run benchmarks for multiple samples |
| `_run_single_benchmark()` | Execute one sample measurement |
| `_create_pipeline()` | Build Pipecat pipeline with observers |

**Sources:** [src/stt_benchmark/pipeline/benchmark_runner.py]()

### Observer Pattern

The system uses Pipecat's observer pattern to capture data without modifying the core pipeline. Two observers run concurrently:

#### MetricsCollector Observer

Captures timing events and computes TTFS:

```python
# Pseudo-code representation of logic
class MetricsCollector:
    def on_vad_stopped_speaking(self, frame):
        # Record when VAD detected silence
        self.vad_stop_timestamp = frame.timestamp
        
        # Calculate when user actually stopped speaking
        self.speech_end_time = self.vad_stop_timestamp - vad_stop_secs
    
    def on_transcription_frame(self, frame):
        # Update final transcript timestamp on each segment
        self.final_transcript_time = frame.timestamp
    
    def compute_ttfs(self):
        # TTFS = time from speech end to final transcript
        return self.final_transcript_time - self.speech_end_time
```

#### TranscriptionCollector Observer

Captures the final transcription text:

```python
# Pseudo-code representation of logic
class TranscriptionCollector:
    def on_transcription_frame(self, frame):
        # Accumulate transcription segments
        self.transcription_text += frame.text
    
    def get_final_transcription(self):
        return self.transcription_text
```

**Sources:** [src/stt_benchmark/pipeline/observers.py](), [README.md:222-241]()

### Frame Flow Architecture

```mermaid
graph TB
    subgraph "Audio Input"
        AudioFile["Audio File<br/>16kHz PCM"]
    end
    
    subgraph "Frame Generation"
        SyntheticInput["SyntheticInput<br/>Transport"]
        AudioFrame["AudioRawFrame<br/>(PCM data)"]
    end
    
    subgraph "VAD Processing"
        VAD["Silero VAD"]
        VADStart["VADUserStarted<br/>SpeakingFrame"]
        VADStop["VADUserStopped<br/>SpeakingFrame"]
    end
    
    subgraph "STT Processing"
        STT["STTService"]
        TranscriptFrame["TranscriptionFrame<br/>(text, timestamp)"]
    end
    
    subgraph "Observation Layer"
        MetricsObs["MetricsCollector"]
        TransObs["TranscriptionCollector"]
    end
    
    subgraph "Results"
        TTFS["TTFS value"]
        Text["Transcription text"]
        Result["BenchmarkResult<br/>object"]
    end
    
    AudioFile --> SyntheticInput
    SyntheticInput --> AudioFrame
    
    AudioFrame --> VAD
    AudioFrame --> STT
    
    VAD --> VADStart
    VAD --> VADStop
    
    STT --> TranscriptFrame
    
    VADStop --> MetricsObs
    TranscriptFrame --> MetricsObs
    TranscriptFrame --> TransObs
    
    MetricsObs --> TTFS
    TransObs --> Text
    
    TTFS --> Result
    Text --> Result
```

**Sources:** [src/stt_benchmark/pipeline/benchmark_runner.py](), [src/stt_benchmark/pipeline/observers.py]()

## Storage and Statistical Analysis

### BenchmarkResult Data Model

Each benchmark run produces a `BenchmarkResult` object stored in the `benchmark_results` table:

| Field | Type | Description |
|-------|------|-------------|
| `sample_id` | str | Reference to audio sample |
| `service_name` | ServiceName | STT service that was tested |
| `model` | str (optional) | Service-specific model override |
| `ttfb_seconds` | float | TTFS value in seconds |
| `transcription` | str | Final transcription text |
| `error` | str (optional) | Error message if benchmark failed |
| `created_at` | datetime | Timestamp of benchmark execution |

**Sources:** [src/stt_benchmark/models.py](), [README.md:213-221]()

### Database Schema

```mermaid
erDiagram
    samples ||--o{ benchmark_results : "measured_for"
    
    samples {
        string sample_id PK
        string source_dataset
        string audio_path
        float duration_seconds
        datetime created_at
    }
    
    benchmark_results {
        string sample_id FK
        string service_name
        string model
        float ttfb_seconds
        string transcription
        string error
        datetime created_at
    }
```

**Sources:** [src/stt_benchmark/storage/database.py](), [README.md:213-221]()

### Statistics Computation

The `compute_statistics()` function aggregates TTFS measurements across all samples for a service:

**Computed Metrics:**

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| **Mean TTFS** | `sum(ttfs) / count(successful)` | Average latency |
| **Median TTFS** | `percentile(ttfs, 50)` | Typical user experience |
| **P95 TTFS** | `percentile(ttfs, 95)` | **Most important for production** |
| **P99 TTFS** | `percentile(ttfs, 99)` | Worst-case tail latency |
| **Success Rate** | `successful / total * 100%` | Reliability metric |

**Percentile Implementation:**

```python
# Pseudo-code showing percentile calculation
def compute_percentile(values: list[float], p: int) -> float:
    """Compute the p-th percentile of values."""
    sorted_values = sorted(values)
    index = (len(sorted_values) - 1) * (p / 100)
    
    # Linear interpolation between adjacent values
    lower = int(index)
    upper = lower + 1
    weight = index - lower
    
    if upper >= len(sorted_values):
        return sorted_values[lower]
    
    return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight
```

**Duration-Based Breakdown:**

Statistics are also computed by duration buckets to reveal patterns:

| Bucket | Range | Purpose |
|--------|-------|---------|
| `0-2s` | 0.0 - 2.0 seconds | Short utterances |
| `2-5s` | 2.0 - 5.0 seconds | Medium utterances |
| `5-10s` | 5.0 - 10.0 seconds | Long utterances |
| `10s+` | 10.0+ seconds | Very long utterances |

This breakdown can reveal if a service's latency scales with utterance length.

**Sources:** [src/stt_benchmark/analysis/statistics.py](), [README.md:36-50]()

### Batch Processing and Progress Tracking

The CLI provides real-time progress feedback during benchmark execution:

```python
# Progress tracking implementation (simplified)
with Progress() as progress:
    task = progress.add_task("Benchmarking deepgram...", total=num_samples)
    
    def callback(current, total, sample_id):
        progress.update(task, completed=current)
    
    results = await runner.benchmark_batch(
        samples,
        service_name,
        progress_callback=callback
    )
```

**Progress Display:**

```
Benchmarking deepgram... ━━━━━━━━━━━━━━━━━━━━━━━━ 87/100 0:02:15
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:159-182]()

## Error Handling and Reliability

### Failure Modes

The system handles several failure scenarios gracefully:

| Failure Type | Handling | Storage |
|--------------|----------|---------|
| API timeout | Catch exception, store error message | `error` field populated |
| Invalid audio | Skip sample, log warning | No result stored |
| Network error | Retry with exponential backoff | Error recorded after retries |
| VAD failure | Use fallback timing | Warning logged |

### Skip Existing Results

The `--skip-existing` flag (default: `True`) prevents re-benchmarking:

```bash
# Only benchmark samples without existing results
uv run stt-benchmark run --services deepgram

# Force re-benchmark all samples
uv run stt-benchmark run --services deepgram --no-skip-existing
```

**Implementation:**

```python
# Logic for determining pending samples
if skip_existing:
    pending = await db.get_samples_without_results(service_name, model)
else:
    pending = all_samples
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:50-54](), [src/stt_benchmark/cli/benchmark.py:140-155]()

## CLI Integration

### Running TTFS Benchmarks

```bash
# Benchmark a single service
uv run stt-benchmark run --services deepgram

# Benchmark multiple services
uv run stt-benchmark run --services deepgram,soniox,speechmatics

# Benchmark all configured services
uv run stt-benchmark run --services all

# Limit samples for testing
uv run stt-benchmark run --services deepgram --limit 50

# Adjust VAD threshold
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3

# Use test database
uv run stt-benchmark run --services deepgram --test
```

### Output Format

```
STT Benchmark - Run Benchmarks

Services: deepgram
Sample limit: None
Skip existing: True
VAD stop secs: 0.2

Samples: 1000

Benchmarking deepgram...
  Pending samples: 1000
Benchmarking deepgram... ━━━━━━━━━━━━━━━━━━━━━━ 1000/1000 0:08:23
  Completed: 998
  Errors: 2
  Mean TTFB: 0.259s
  P95 TTFB:  0.298s

┏━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Service     ┃ TTFS Median  ┃ TTFS P95     ┃ Success    ┃
┡━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ deepgram    │ 247ms        │ 298ms        │ 99.8%      │
└─────────────┴──────────────┴──────────────┴────────────┘
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:73-213](), [docs/measuring-ttfs.md:8-27]()

---

