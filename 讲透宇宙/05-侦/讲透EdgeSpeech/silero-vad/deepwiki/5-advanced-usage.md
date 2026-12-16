<!-- source: DeepWiki mcp.deepwiki.com · repo snakers4/silero-vad · page 5 Advanced Usage · fetched 2026-11-25 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [silero-vad.ipynb](silero-vad.ipynb)
- [src/silero_vad/utils_vad.py](src/silero_vad/utils_vad.py)

</details>



This document covers advanced usage patterns and techniques for the Silero Voice Activity Detection (VAD) system. It explores features beyond basic usage to help you optimize VAD performance for specialized applications. For basic usage examples, see [Basic Usage](#4). For streaming-specific information or model tuning, refer to [VADIterator for Streaming](#5.1) and [Model Tuning](#5.4) respectively.

## Model Access Patterns

Silero VAD provides multiple ways to access the underlying model for different use cases, each with specific advantages for different application scenarios.

**Model Access Pattern Overview**
```mermaid
flowchart TD
    subgraph "Model Access Methods"
        model_call["model()"]
        audio_forward["model.audio_forward()"]
        get_speech_timestamps["get_speech_timestamps()"]
        vad_iterator["VADIterator()"]
    end
    
    subgraph "Use Cases"
        chunk_processing["Chunk-by-chunk<br>Processing"]
        batch_processing["Entire Audio<br>Batch Processing"]
        speech_detection["Speech Timestamp<br>Detection"]
        streaming["Real-time<br>Streaming"]
    end
    
    model_call --> chunk_processing
    audio_forward --> batch_processing
    get_speech_timestamps --> speech_detection
    vad_iterator --> streaming
```

Sources: [src/silero_vad/utils_vad.py:93-109](), [silero-vad.ipynb:125-186]()

## Working with Raw Probabilities

Advanced applications often require direct access to speech probabilities for custom decision logic or integration with other systems.

### Chunk-by-Chunk Probability Access

For granular control over individual audio chunks:

```python
# Process audio in fixed-size windows
speech_probs = []
window_size_samples = 512 if SAMPLING_RATE == 16000 else 256
for i in range(0, len(wav), window_size_samples):
    chunk = wav[i: i + window_size_samples]
    if len(chunk) < window_size_samples:
        chunk = torch.nn.functional.pad(chunk, (0, int(window_size_samples - len(chunk))))
    speech_prob = model(chunk, SAMPLING_RATE).item()
    speech_probs.append(speech_prob)
```

### Batch Probability Processing

For processing entire audio files efficiently:

```python
# Process entire audio file in one call
wav = read_audio('audio_file.wav', sampling_rate=SAMPLING_RATE)
# Returns probabilities for 31.25ms chunks (ceil(input_length * 31.25 / SAMPLING_RATE))
probabilities = model.audio_forward(wav, sr=SAMPLING_RATE)
```

The `audio_forward` method automatically handles:
- Audio padding for incomplete chunks
- State management across the entire audio
- Efficient batch processing of all chunks

Sources: [silero-vad.ipynb:125-130](), [silero-vad.ipynb:172-186](), [src/silero_vad/utils_vad.py:93-109]()

## Advanced Parameters in get_speech_timestamps

The `get_speech_timestamps` function offers extensive customization through various parameters.

```mermaid
flowchart TD
    subgraph "Speech Detection Parameters"
        threshold["threshold<br>Default: 0.5"]
        neg_threshold["neg_threshold<br>Default: threshold-0.15"]
        min_speech_duration_ms["min_speech_duration_ms<br>Default: 250ms"]
        max_speech_duration_s["max_speech_duration_s<br>Default: inf"]
        min_silence_duration_ms["min_silence_duration_ms<br>Default: 100ms"]
        speech_pad_ms["speech_pad_ms<br>Default: 30ms"]
    end
    
    subgraph "Function Implementation"
        detect["get_speech_timestamps()"]
    end
    
    subgraph "Results Configuration"
        return_seconds["return_seconds<br>Default: False"]
        time_resolution["time_resolution<br>Default: 1"]
        visualize_probs["visualize_probs<br>Default: False"]
    end
    
    threshold --> detect
    neg_threshold --> detect
    min_speech_duration_ms --> detect
    max_speech_duration_s --> detect
    min_silence_duration_ms --> detect
    speech_pad_ms --> detect
    
    detect --> return_seconds
    detect --> time_resolution
    detect --> visualize_probs
```

### Key Parameter Explanations:

- **threshold** (default: 0.5): Probabilities above this value are considered speech
- **neg_threshold** (default: threshold-0.15): Once in a speech segment, probabilities below this value are considered non-speech, creating hysteresis
- **min_speech_duration_ms** (default: 250ms): Speech segments shorter than this are discarded
- **max_speech_duration_s** (default: infinite): Splits speech segments longer than this threshold
- **min_silence_duration_ms** (default: 100ms): Duration of silence needed to end a speech segment
- **speech_pad_ms** (default: 30ms): Each speech segment is extended by this amount

Example with customized parameters:

```python
# For more sensitive speech detection with shorter segments
speech_timestamps = get_speech_timestamps(
    wav, 
    model, 
    sampling_rate=16000,
    threshold=0.3,                  # More sensitive detection
    neg_threshold=0.1,              # Customized negative threshold
    min_speech_duration_ms=150,     # Allow shorter speech segments
    min_silence_duration_ms=200,    # Require longer silence to split segments
    return_seconds=True             # Return timestamps in seconds
)
```

Sources: [src/silero_vad/utils_vad.py:190-395]()

## Advanced Audio Chunk Manipulation

Silero VAD provides utilities to manipulate audio based on detected speech segments.

```mermaid
flowchart TD
    subgraph "Input"
        wav["Audio Tensor"]
        timestamps["Speech Timestamps"]
    end
    
    subgraph "Manipulation Functions"
        collect["collect_chunks()"]
        drop["drop_chunks()"]
    end
    
    subgraph "Output"
        speech_only["Speech-Only Audio"]
        silence_only["Non-Speech Audio"]
    end
    
    wav --> collect
    timestamps --> collect
    collect --> speech_only
    
    wav --> drop
    timestamps --> drop
    drop --> silence_only
```

### collect_chunks

This function extracts and concatenates speech segments from the original audio:

```python
# Extract all speech segments and concatenate them
speech_audio = collect_chunks(speech_timestamps, wav)

# When timestamps are in seconds
speech_audio = collect_chunks(
    speech_timestamps, 
    wav, 
    seconds=True, 
    sampling_rate=16000
)
```

### drop_chunks

The inverse of `collect_chunks`, this function removes speech segments from the audio:

```python
# Remove all speech segments to keep only background/silence
background_audio = drop_chunks(speech_timestamps, wav)
```

Sources: [src/silero_vad/utils_vad.py:492-593]()

## Performance Optimization

For performance-critical applications, consider these advanced optimization techniques:

```mermaid
mindmap
    root("Performance Optimization")
        Batch Processing
            ("Full audio processing")
            ("Suitable for offline analysis")
        Streaming Processing
            ("Chunk-by-chunk processing")
            ("Lower memory footprint")
            ("Real-time applications")
        Model Selection
            ("JIT vs ONNX models")
            ("Hardware acceleration")
        Parameter Tuning
            ("Larger window_size_samples")
            ("Adjust processing granularity")
        Thread Control
            ("torch.set_num_threads()")
```

### Batch vs. Streaming Processing

- **Batch processing** (using `get_speech_timestamps` on full audio): 
  - Suitable for offline analysis
  - More accurate due to global context
  - Higher memory usage

- **Streaming processing** (using `VADIterator`): 
  - Lower memory footprint
  - Suitable for real-time applications
  - May have edge detection differences compared to batch processing

### Resource Management

```python
# Control PyTorch thread usage
torch.set_num_threads(1)  # Restrict to single thread for predictable performance

# Reset model states to avoid memory leaks in long-running applications
model.reset_states()
vad_iterator.reset_states()
```

Sources: [silero-vad.ipynb:29-30](), [src/silero_vad/utils_vad.py:437-444]()

## Visualization

For debugging and analysis, Silero VAD provides visualization capabilities:

```python
# Visualize speech probabilities over time
speech_timestamps = get_speech_timestamps(
    wav, 
    model, 
    sampling_rate=16000,
    visualize_probs=True  # This will generate a visualization
)
```

The visualization shows speech probability over time, which is useful for:
- Fine-tuning threshold parameters
- Analyzing model behavior on challenging audio
- Debugging speech detection issues

Sources: [src/silero_vad/utils_vad.py:180-187](), [src/silero_vad/utils_vad.py:392-393]()

## Code Entity to Functionality Mapping

```mermaid
graph TD
    subgraph "Advanced Audio Processing"
        A1["get_speech_timestamps()"] --- B1["Speech segment detection<br>with custom parameters"]
        A2["collect_chunks()"] --- B2["Extract & combine<br>speech segments"]
        A3["drop_chunks()"] --- B3["Remove speech segments<br>from audio"]
        A4["model()"] --- B4["Direct probability access"]
    end
    
    subgraph "Streaming Processing"
        C1["VADIterator"] --- D1["Stream-based speech detection"]
        C2["reset_states()"] --- D2["Reset internal model state"]
    end
    
    subgraph "Optimization"
        E1["torch.set_num_threads()"] --- F1["Control CPU resource usage"]
        E2["model.reset_states()"] --- F2["Prevent resource leaks"]
    end
```

This diagram maps the key code entities to their functional roles in advanced Silero VAD usage.

Sources: [src/silero_vad/utils_vad.py:190-395](), [src/silero_vad/utils_vad.py:398-489](), [src/silero_vad/utils_vad.py:492-593]()

---

