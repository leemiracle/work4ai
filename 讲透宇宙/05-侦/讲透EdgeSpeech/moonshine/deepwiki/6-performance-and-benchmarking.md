<!-- source: DeepWiki mcp.deepwiki.com · repo usefulsensors/moonshine · page 6 Performance and Benchmarking · fetched 2026-11-25 -->

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [moonshine-onnx/src/__init__.py](moonshine-onnx/src/__init__.py)
- [moonshine-onnx/src/transcribe.py](moonshine-onnx/src/transcribe.py)
- [moonshine/transcribe.py](moonshine/transcribe.py)

</details>



This document covers the performance characteristics of Moonshine speech-to-text models and how to benchmark them on your hardware. It focuses on the tools available for measuring Moonshine's performance, expected performance across different model variants, and how to interpret the results.

## Built-in Benchmarking Tools

Moonshine provides built-in benchmarking utilities for both the Keras and ONNX implementations, allowing users to easily measure performance on their specific hardware.

```mermaid
flowchart TD
    A["Audio Input"] --> B["Load Audio"]
    B --> C["Assert Audio Size"]
    C --> D["Warm-up Phase\n(4 iterations)"]
    D --> E["Benchmarking Phase\n(8 iterations)"]
    E --> F["Calculate & Report\nAverage Time"]
    
    subgraph "benchmark() Flow"
        B
        C
        D
        E
        F
    end
```

Sources: [moonshine/transcribe.py:49-76](), [moonshine-onnx/src/transcribe.py:44-70]()

### Using the Benchmark Function

The `benchmark` function provides a standardized way to measure Moonshine's performance on a given audio sample:

```python
# For Keras implementation
import moonshine
moonshine.benchmark('path/to/audio.wav', 'moonshine/tiny')

# For ONNX implementation
import moonshine_onnx
moonshine_onnx.benchmark('path/to/audio.wav', 'moonshine/tiny')
```

The function performs the following steps:
1. Loads the specified audio file
2. Verifies audio duration is within supported limits (0.1s to 64s)
3. Runs a warm-up phase (4 iterations) to eliminate initialization overhead
4. Performs 8 benchmark iterations
5. Reports the average processing time in milliseconds

Sources: [moonshine/transcribe.py:49-76](), [moonshine-onnx/src/transcribe.py:44-70]()

## Performance Characteristics

Moonshine was designed with a focus on performance, particularly for real-time applications. One of its key differentiators is that processing time scales linearly with audio length.

```mermaid
graph LR
    subgraph "Processing Time vs Audio Length"
        direction LR
        A["Audio Length (seconds)"] --> |"Scales with"| B["Processing Time (ms)"]
    end
    
    subgraph "Real-time Factor"
        direction LR
        C["Processing Time"] --> |"divided by"| D["Audio Length"]
        D --> E["RTF = Processing Time / Audio Length"]
    end
    
    B -.-> C
```

Sources: [README.md:43-45]()

### Comparison with Whisper

According to benchmark data, Moonshine processes 10-second audio segments approximately 5x faster than Whisper while maintaining similar or better Word Error Rates (WER). This performance advantage is particularly significant for real-time applications like live transcription.

```mermaid
gantt
    title "Processing 10s Audio: Moonshine vs Whisper (Illustrative)"
    dateFormat X
    axisFormat %d
    
    section Moonshine
    Processing Time      :a1, 0, 20
    
    section Whisper
    Processing Time      :a2, 0, 100
```

Sources: [README.md:43-45]()

### Real-time Factor (RTF)

The Real-time Factor is a critical metric for speech recognition systems:

RTF = Processing time / Audio duration

- RTF < 1: Faster than real-time (desirable for real-time applications)
- RTF = 1: Real-time processing
- RTF > 1: Slower than real-time

Moonshine's architecture enables very low RTF values, especially for shorter audio segments, making it ideal for live captioning and voice command applications.

## Model Sizes and Resource Utilization

Moonshine comes in two model sizes, each with different performance and resource characteristics:

| Model | Size | Relative Speed | Primary Use Cases |
|-------|------|----------------|-------------------|
| Moonshine Tiny | ~190MB | Faster | Resource-constrained devices, real-time applications |
| Moonshine Base | ~400MB | Slower but more accurate | Higher accuracy needs, more powerful hardware |

Sources: [README.md:45]()

## Implementation-Specific Performance

```mermaid
flowchart TD
    A["Moonshine Model"] --> B["Keras Implementation"]
    A --> C["ONNX Implementation"]
    
    B --> D["PyTorch Backend"]
    B --> E["TensorFlow Backend"]
    B --> F["JAX Backend"]
    
    C --> G["Standard Devices"]
    C --> H["Resource-constrained\nDevices (e.g., Raspberry Pi)"]
    
    subgraph "Performance Characteristics"
        B
        C
        D
        E
        F
        G
        H
    end
```

Sources: [README.md:62-70](), [README.md:113-120]()

### Keras vs ONNX Implementation

Moonshine offers two implementation options with different performance characteristics:

1. **Keras Implementation**: 
   - Multiple backend options (PyTorch, TensorFlow, JAX)
   - Generally better for systems with GPU acceleration
   - More suitable for development and integration with existing ML pipelines

2. **ONNX Implementation**:
   - Optimized for deployment on resource-constrained devices
   - Minimal dependencies
   - Better performance on CPUs and edge devices
   - Ideal for embedded systems and SBCs like Raspberry Pi

Sources: [README.md:62-70](), [README.md:113-120]()

## Benchmarking Methodology

The built-in benchmarking tool uses a standardized methodology to provide consistent measurements:

```mermaid
sequenceDiagram
    participant User
    participant Benchmark as "benchmark() function"
    participant Model as "Moonshine Model"
    
    User->>Benchmark: Call with audio and model
    Benchmark->>Benchmark: Load audio
    Benchmark->>Benchmark: Validate audio size
    
    Benchmark->>Model: Run 4 warm-up iterations
    loop 8 times
        Benchmark->>+Model: generate()
        Model-->>-Benchmark: tokens
    end
    
    Benchmark->>Benchmark: Calculate average time
    Benchmark->>User: Report results
```

Sources: [moonshine/transcribe.py:49-76](), [moonshine-onnx/src/transcribe.py:44-70]()

### Interpreting Benchmark Results

When running the benchmark, you'll receive output like:

```
Warming up...
Benchmarking...
Time to transcribe 5.34s of speech is 352.67ms
```

This can be interpreted as:
- The model took an average of 352.67ms to process 5.34 seconds of audio
- The real-time factor (RTF) is 352.67ms / 5340ms = 0.066, meaning the system is processing audio at about 15x real-time speed

Lower processing times and RTF values indicate better performance for real-time applications.

## Performance Optimization Tips

To get the best performance from Moonshine:

1. **Choose the appropriate model size**:
   - Use Tiny (~190MB) for speed-critical applications
   - Use Base (~400MB) when accuracy is more important than speed

2. **Select the right implementation**:
   - Use ONNX for deployment on resource-constrained devices
   - Use Keras with an appropriate backend for development and more powerful hardware

3. **Consider audio length**:
   - Keep audio segments short for faster processing
   - The system supports segments between 0.1s and 64s
   - For longer content, split into smaller segments

4. **Hardware considerations**:
   - GPU acceleration can significantly improve performance for the Keras implementation
   - For ONNX, CPU optimization is usually sufficient for real-time performance with smaller models

Sources: [moonshine/transcribe.py:22-26](), [moonshine-onnx/src/transcribe.py:16-22]()

## Conclusion

Moonshine's performance characteristics make it particularly well-suited for real-time speech recognition applications. The built-in benchmarking tools allow you to measure performance on your specific hardware, helping you choose the right model size and implementation for your needs.

For information about integrating Moonshine with external frameworks that might offer different performance profiles, see [Integration with External Frameworks](#7).

---

