<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 12 Benchmarking and Evaluation · fetched 2026-11-19 -->

# Benchmarking Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/online-clusterer-test.cpp](core/online-clusterer-test.cpp)
- [core/online-clusterer.cpp](core/online-clusterer.cpp)
- [core/online-clusterer.h](core/online-clusterer.h)
- [python/README.md](python/README.md)
- [python/src/moonshine_voice/__init__.py](python/src/moonshine_voice/__init__.py)
- [python/src/moonshine_voice/download.py](python/src/moonshine_voice/download.py)
- [python/src/moonshine_voice/requirements.txt](python/src/moonshine_voice/requirements.txt)
- [scripts/eval-model-accuracy.py](scripts/eval-model-accuracy.py)
- [scripts/eval-speaker-id.py](scripts/eval-speaker-id.py)
- [scripts/run-benchmarks.py](scripts/run-benchmarks.py)

</details>



## Purpose and Scope

This document describes the benchmarking functionality provided by the `useful-moonshine` package for measuring transcription performance. The `benchmark()` function enables users to measure how quickly a Moonshine model can transcribe audio segments, which is essential for evaluating hardware suitability, comparing model variants, and optimizing deployment configurations.

For general transcription usage, see [Transcription API](#5.1). For loading and managing models, see [Model Loading and Management](#5.2). For audio preprocessing requirements, see [Audio Loading and Preprocessing](#5.3).

**Sources:** [moonshine/__init__.py:1-13](), [moonshine/transcribe.py:49-76]()

## Overview

The benchmarking functionality is exposed through the `benchmark()` function in the `moonshine` module. It provides standardized performance measurements by executing multiple transcription runs with warm-up phases to eliminate cold-start overhead and generate consistent, representative timing data.

```python
moonshine.benchmark(audio, model="moonshine/base")
```

The function accepts the same inputs as `transcribe()` but instead of returning the transcribed text, it prints performance metrics to the console, including the time required to transcribe the audio segment.

**Sources:** [moonshine/transcribe.py:49-56](), [moonshine/__init__.py:9]()

## Benchmark Function Signature

```mermaid
graph TB
    subgraph "benchmark() Parameters"
        AUDIO["audio<br/>Audio input (file path, numpy array,<br/>or Keras tensor)"]
        MODEL["model='moonshine/base'<br/>Model name string or<br/>Moonshine instance"]
    end
    
    subgraph "Internal Processing"
        LOAD_MODEL["load_model()<br/>if model is string"]
        LOAD_AUDIO["load_audio()<br/>Convert to Keras tensor"]
        ASSERT_SIZE["assert_audio_size()<br/>Validate 0.1s-64s range"]
    end
    
    subgraph "Benchmark Execution"
        WARMUP["Warm-up Phase<br/>4 iterations"]
        MEASURE["Measurement Phase<br/>8 iterations with timing"]
        CALC["Calculate average time<br/>Convert to milliseconds"]
    end
    
    subgraph "Output"
        PRINT["Print to console:<br/>'Time to transcribe Xs of speech is Yms'"]
    end
    
    AUDIO --> LOAD_AUDIO
    MODEL --> LOAD_MODEL
    
    LOAD_MODEL --> ASSERT_SIZE
    LOAD_AUDIO --> ASSERT_SIZE
    
    ASSERT_SIZE --> WARMUP
    WARMUP --> MEASURE
    MEASURE --> CALC
    CALC --> PRINT
```

**Sources:** [moonshine/transcribe.py:49-76]()

## Execution Flow

The benchmark execution follows a two-phase approach to ensure accurate and stable measurements:

### Input Validation and Loading

The function first validates and prepares the inputs identically to the `transcribe()` function:

1. **Model Loading**: If `model` is a string (e.g., `"moonshine/base"`), it is loaded using `load_model()` [moonshine/transcribe.py:52-53](). If already a `Moonshine` instance, it is used directly.

2. **Audio Loading**: The audio input is converted to a Keras tensor via `load_audio()` [moonshine/transcribe.py:58](), which handles file paths, numpy arrays, or pre-loaded tensors.

3. **Size Validation**: The `assert_audio_size()` function validates that the audio is between 0.1 and 64 seconds and returns the duration in seconds [moonshine/transcribe.py:59]().

**Sources:** [moonshine/transcribe.py:52-59]()

### Warm-up Phase

The warm-up phase executes 4 iterations of `model.generate()` without timing measurements:

```python
print("Warming up...")
for _ in range(4):
    _ = model.generate(audio)
```

This phase is critical for several reasons:

| Purpose | Description |
|---------|-------------|
| **JIT Compilation** | Keras/TensorFlow/JAX backends perform just-in-time compilation on first execution |
| **Memory Allocation** | Pre-allocates memory buffers and caches used during inference |
| **Cache Warming** | Populates CPU/GPU caches with model weights and intermediate activations |
| **Stable Measurements** | Eliminates cold-start overhead from timing measurements |

The warm-up ensures that subsequent timed iterations measure steady-state performance rather than initialization costs.

**Sources:** [moonshine/transcribe.py:61-63]()

### Measurement Phase

After warm-up, the function executes 8 timed iterations:

```python
print("Benchmarking...")
N = 8
start_time = time.time_ns()
for _ in range(N):
    _ = model.generate(audio)
end_time = time.time_ns()
```

The timing uses `time.time_ns()` for nanosecond precision. The total elapsed time is then averaged over the 8 iterations and converted to milliseconds:

```python
elapsed_time = (end_time - start_time) / N
elapsed_time /= 1e6  # Convert nanoseconds to milliseconds
```

The iteration count of 8 provides a balance between measurement stability (reducing variance from system noise) and execution time (completing quickly enough for interactive use).

**Sources:** [moonshine/transcribe.py:65-73]()

## Output and Metrics

The benchmark prints a single summary line to the console:

```
Time to transcribe {num_seconds:.2f}s of speech is {elapsed_time:.2f}ms
```

This output provides the **real-time factor** (RTF), which can be calculated as:

```
RTF = elapsed_time_ms / (audio_duration_s * 1000)
```

For example, if a 10-second audio segment takes 500ms to transcribe:
- RTF = 500 / (10 * 1000) = 0.05
- The model processes audio **20x faster** than real-time

Typical performance characteristics:

| Hardware | Model | RTF | Speed vs Real-time |
|----------|-------|-----|-------------------|
| Modern CPU | tiny | 0.05-0.10 | 10x-20x faster |
| Modern CPU | base | 0.10-0.15 | 6.5x-10x faster |
| Raspberry Pi 5 | tiny | 0.15-0.25 | 4x-6.5x faster |
| Raspberry Pi 5 | base | 0.30-0.50 | 2x-3.3x faster |

**Sources:** [moonshine/transcribe.py:75-76](), [model-card.md:43-44]()

## Code Entity Relationships

```mermaid
graph TB
    subgraph "moonshine/__init__.py"
        INIT_BENCHMARK["benchmark<br/>(exported function)"]
    end
    
    subgraph "moonshine/transcribe.py"
        BENCHMARK_FUNC["benchmark(audio, model)<br/>Lines 49-76"]
        LOAD_AUDIO_FUNC["load_audio(audio, return_numpy)<br/>Lines 9-17"]
        ASSERT_FUNC["assert_audio_size(audio)<br/>Lines 20-26"]
        LOAD_MODEL_IMPORT["load_model<br/>(imported from model.py)"]
        MOONSHINE_IMPORT["Moonshine<br/>(imported from model.py)"]
    end
    
    subgraph "moonshine/model.py"
        LOAD_MODEL_DEF["load_model(name)"]
        MOONSHINE_CLASS["Moonshine class"]
        GENERATE_METHOD["Moonshine.generate(audio)"]
    end
    
    subgraph "External Libraries"
        TIME_MODULE["time.time_ns()"]
        KERAS_OPS["keras.ops"]
    end
    
    INIT_BENCHMARK --> BENCHMARK_FUNC
    
    BENCHMARK_FUNC --> LOAD_MODEL_IMPORT
    BENCHMARK_FUNC --> MOONSHINE_IMPORT
    BENCHMARK_FUNC --> LOAD_AUDIO_FUNC
    BENCHMARK_FUNC --> ASSERT_FUNC
    BENCHMARK_FUNC --> TIME_MODULE
    
    LOAD_MODEL_IMPORT --> LOAD_MODEL_DEF
    MOONSHINE_IMPORT --> MOONSHINE_CLASS
    
    BENCHMARK_FUNC --> GENERATE_METHOD
    GENERATE_METHOD -.->|"called 12 times<br/>(4 warmup + 8 timed)"| BENCHMARK_FUNC
    
    LOAD_AUDIO_FUNC --> KERAS_OPS
    ASSERT_FUNC --> KERAS_OPS
```

**Sources:** [moonshine/__init__.py:6-12](), [moonshine/transcribe.py:1-6,49-76]()

## Usage Examples

### Basic Benchmarking

```python
import moonshine

# Benchmark with default base model
moonshine.benchmark("path/to/audio.wav")

# Benchmark with tiny model for comparison
moonshine.benchmark("path/to/audio.wav", model="moonshine/tiny")
```

### Pre-loaded Model Benchmarking

```python
import moonshine

# Load model once for multiple benchmarks
model = moonshine.load_model("moonshine/base")

# Benchmark multiple audio files with same model
moonshine.benchmark("audio1.wav", model=model)
moonshine.benchmark("audio2.wav", model=model)
moonshine.benchmark("audio3.wav", model=model)
```

### Using In-Memory Audio

```python
import moonshine
import numpy as np

# Generate or load audio as numpy array
audio = np.random.randn(16000 * 5)  # 5 seconds of random audio

# Benchmark with numpy array input
moonshine.benchmark(audio, model="moonshine/tiny")
```

**Sources:** [moonshine/transcribe.py:49-76]()

## Performance Considerations

### Audio Segment Duration

The benchmark is constrained by the same audio duration limits as `transcribe()`:

- **Minimum**: 0.1 seconds (1,600 samples at 16kHz)
- **Maximum**: 64 seconds (1,024,000 samples at 16kHz)

Shorter segments may show higher variance due to fixed overhead costs, while longer segments better represent steady-state performance.

### Model Selection Impact

The choice between `tiny` (27M parameters) and `base` (62M parameters) significantly affects performance:

```mermaid
graph LR
    subgraph "Model Size vs Speed Tradeoff"
        TINY["moonshine/tiny<br/>27M parameters<br/>Faster inference<br/>Lower accuracy (WER 12.66%)"]
        BASE["moonshine/base<br/>62M parameters<br/>Slower inference<br/>Higher accuracy (WER 10.07%)"]
    end
    
    subgraph "Use Cases"
        REALTIME["Real-time Applications<br/>Low-power devices<br/>High throughput"]
        ACCURACY["Accuracy-critical Applications<br/>Post-processing workflows<br/>Archival transcription"]
    end
    
    TINY --> REALTIME
    BASE --> ACCURACY
```

**Sources:** [moonshine/transcribe.py:59](), [model-card.md:9-14]()

### Hardware Variability

Benchmark results vary significantly across hardware:

| Factor | Impact on Performance |
|--------|----------------------|
| **CPU Architecture** | Modern x86-64 CPUs (AVX2/AVX-512) outperform older architectures |
| **Memory Bandwidth** | ONNX runtime benefits from faster RAM, especially for larger models |
| **Thermal Throttling** | Extended benchmarks on mobile devices may show degraded performance |
| **Background Load** | System load affects consistency; run benchmarks on idle systems |

### Iteration Count Rationale

The fixed iteration counts are chosen based on practical considerations:

- **Warm-up (4 iterations)**: Sufficient for most backends to complete JIT compilation and cache warming
- **Measurement (8 iterations)**: Provides stable averages while completing quickly enough for interactive use

For more rigorous performance analysis, users can modify the code to increase iteration counts or add statistical analysis (standard deviation, percentiles).

**Sources:** [moonshine/transcribe.py:62,66]()

## Benchmark Output Interpretation

```mermaid
sequenceDiagram
    participant User
    participant benchmark
    participant load_model
    participant load_audio
    participant Moonshine
    participant Console
    
    User->>benchmark: Call benchmark(audio, model)
    benchmark->>load_model: Load model if string
    load_model-->>benchmark: Moonshine instance
    benchmark->>load_audio: Convert audio to tensor
    load_audio-->>benchmark: Keras tensor [1, samples]
    
    Note over benchmark,Console: Warm-up Phase
    Console->>User: Print "Warming up..."
    loop 4 times
        benchmark->>Moonshine: generate(audio)
        Moonshine-->>benchmark: tokens (discarded)
    end
    
    Note over benchmark,Console: Measurement Phase
    Console->>User: Print "Benchmarking..."
    benchmark->>benchmark: start_time = time.time_ns()
    loop 8 times
        benchmark->>Moonshine: generate(audio)
        Moonshine-->>benchmark: tokens (discarded)
    end
    benchmark->>benchmark: end_time = time.time_ns()
    
    Note over benchmark: Calculate average time
    benchmark->>benchmark: elapsed = (end - start) / 8 / 1e6
    benchmark->>Console: Print results
    Console->>User: "Time to transcribe Xs of speech is Yms"
```

**Sources:** [moonshine/transcribe.py:49-76]()

## Integration with Other Components

The `benchmark()` function integrates with several other components of the `useful-moonshine` package:

| Component | Role in Benchmarking | Reference |
|-----------|---------------------|-----------|
| `load_model()` | Loads model instances from model names | [Model Loading and Management](#5.2) |
| `load_audio()` | Converts various audio inputs to Keras tensors | [Audio Loading and Preprocessing](#5.3) |
| `assert_audio_size()` | Validates audio duration constraints | [Audio Loading and Preprocessing](#5.3) |
| `Moonshine.generate()` | Performs actual transcription inference | [Encoder Architecture](#7.2), [Decoder Architecture](#7.3) |
| `time.time_ns()` | Provides nanosecond-precision timing | Python standard library |

The benchmark function does **not** use the tokenizer or decode the output tokens, as it only measures inference speed, not text decoding overhead.

**Sources:** [moonshine/transcribe.py:1-6,49-76]()

---

