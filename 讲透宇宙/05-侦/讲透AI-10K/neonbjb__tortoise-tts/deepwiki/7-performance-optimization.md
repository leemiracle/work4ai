<!-- source: DeepWiki mcp.deepwiki.com · repo neonbjb/tortoise-tts · page 7 Performance Optimization · fetched 2026-11-19 -->

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tortoise/api.py](tortoise/api.py)
- [tortoise/api_fast.py](tortoise/api_fast.py)
- [tortoise/models/hifigan_decoder.py](tortoise/models/hifigan_decoder.py)
- [tortoise/models/stream_generator.py](tortoise/models/stream_generator.py)
- [tortoise/read_fast.py](tortoise/read_fast.py)

</details>



This page documents the performance optimization techniques available in Tortoise TTS and how to use them effectively. While Tortoise was initially known for being computationally intensive, various optimizations have significantly improved its speed. For information about the system architecture, see [System Architecture](#6).

## Overview

Tortoise TTS combines autoregressive modeling and diffusion, both traditionally computationally intensive techniques. Without optimization, generation can be slow. However, several optimization methods have been implemented that enable:

- Real-time factors (RTF) of 0.25-0.3 on modest hardware (4GB VRAM)
- Latency under 500ms with streaming capabilities
- Flexible quality-vs-speed tradeoffs

```mermaid
graph TD
    Input["Text Input"] --> TextToSpeech["TextToSpeech Class"]
    Voice["Voice Samples"] --> TextToSpeech
    
    TextToSpeech --> OptimizationTechniques["Optimization Techniques"]
    TextToSpeech --> QualitySettings["Quality Settings"]
    
    OptimizationTechniques --> DeepSpeed["DeepSpeed"]
    OptimizationTechniques --> KVCache["KV Cache"]
    OptimizationTechniques --> HalfPrecision["Half Precision (float16)"]
    OptimizationTechniques --> BatchSize["Batch Size"]
    
    QualitySettings --> Presets["Generation Presets"]
    Presets --> UltraFast["ultra_fast"]
    Presets --> Fast["fast"]
    Presets --> Standard["standard"] 
    Presets --> HighQuality["high_quality"]
    
    TextToSpeech --> Audio["Generated Audio"]
```

Sources: [tortoise/api.py:172-388](). [README.md:30-35]()

## Core Optimization Techniques

Tortoise offers several optimization techniques that can be used independently or combined for maximum performance:

### DeepSpeed Integration

DeepSpeed is a deep learning optimization library that improves inference speed through model parallelism.

```python
# Enable DeepSpeed optimization
tts = TextToSpeech(use_deepspeed=True)
```

DeepSpeed accelerates the autoregressive model, which is one of the main bottlenecks in the generation pipeline.

### KV Cache

Key-Value (KV) caching stores previously computed key and value tensors in transformer models to avoid redundant computation during autoregressive generation.

```python
# Enable KV caching
tts = TextToSpeech(kv_cache=True)
```

This optimization significantly speeds up autoregressive generation by reusing computations from previous steps.

### Half-Precision Computation

Half-precision (float16) computation reduces memory usage and can speed up operations, especially on hardware with native float16 support.

```python
# Enable half-precision computation
tts = TextToSpeech(half=True)
```

This reduces memory usage and can provide performance benefits on modern GPUs.

### Combined Optimizations

These optimizations can be combined for maximum effect:

```python
# Enable all optimizations
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)
```

Sources: [tortoise/api.py:179-182](), [README.md:208-212]()

## Hardware-Aware Batch Size Selection

Tortoise automatically selects an appropriate batch size based on available GPU memory:

```mermaid
graph TD
    Start["Initialize TextToSpeech"] --> CheckHardware["Check Available Memory"]
    
    CheckHardware --> GPUCheck{"Is GPU Available?"}
    GPUCheck -->|Yes| CheckGPUMem["Check GPU Memory"]
    GPUCheck -->|No| CheckMPS{"Is MPS Available?"}
    
    CheckMPS -->|Yes| CheckRAM["Check System RAM"]
    CheckMPS -->|No| UseBatchSize1["Use Batch Size 1"]
    
    CheckGPUMem -->|>14GB| UseBatchSize16["Use Batch Size 16"]
    CheckGPUMem -->|>10GB| UseBatchSize8["Use Batch Size 8"]
    CheckGPUMem -->|>7GB| UseBatchSize4["Use Batch Size 4"]
    CheckGPUMem -->|≤7GB| UseBatchSize1
    
    CheckRAM -->|>14GB| UseBatchSize16
    CheckRAM -->|>10GB| UseBatchSize8
    CheckRAM -->|>7GB| UseBatchSize4
    CheckRAM -->|≤7GB| UseBatchSize1
```

The automatic selection is implemented in the `pick_best_batch_size_for_gpu()` function and used when initializing the `TextToSpeech` class without explicitly providing a batch size:

```python
# Automatic batch size selection
tts = TextToSpeech()  # Will select based on available memory

# Manual batch size override
tts = TextToSpeech(autoregressive_batch_size=4)
```

Sources: [tortoise/api.py:147-172](), [tortoise/api.py:195-196]()

## Quality-Speed Presets

Tortoise offers predefined presets that balance quality and speed:

| Preset | Autoregressive Samples | Diffusion Iterations | Conditioning Free | Quality | Speed |
|--------|------------------------|----------------------|-------------------|---------|-------|
| `ultra_fast` | 16 | 30 | False | Lowest | Fastest |
| `fast` | 96 | 80 | True | Medium | Fast |
| `standard` | 256 | 200 | True | High | Medium |
| `high_quality` | 256 | 400 | True | Highest | Slowest |

```mermaid
graph LR
    subgraph "Performance vs Quality"
        UltraFast["ultra_fast"] -->|"lowest quality<br>fastest speed"| Fast["fast"]
        Fast -->|"lower quality<br>faster speed"| Standard["standard"]
        Standard -->|"higher quality<br>slower speed"| HighQuality["high_quality"]
    end
```

These presets primarily adjust two parameters:
- `num_autoregressive_samples`: Controls how many candidate outputs are generated by the autoregressive model
- `diffusion_iterations`: Controls how many iterations the diffusion model performs

To use a preset:

```python
# Generate speech using the fast preset
audio = tts.tts_with_preset("Hello world", preset='fast')
```

Sources: [tortoise/api.py:311-332]()

## Optimization Impact on Model Pipeline

Each optimization technique affects different parts of the Tortoise TTS pipeline:

```mermaid
graph TD
    Text["Text Input"] --> Tokenizer["Tokenizer"]
    Tokenizer --> AutoregressiveModel["Autoregressive Model<br>(UnifiedVoice)"]
    Voice["Voice Samples"] --> Conditioning["Conditioning Encoder"]
    Conditioning --> AutoregressiveModel
    
    subgraph "Optimizations"
        DeepSpeed["DeepSpeed"] -->|"accelerates"| AutoregressiveModel
        KVCache["KV Cache"] -->|"accelerates"| AutoregressiveModel
        HalfPrecision["Half Precision"] -->|"reduces memory<br>for all models"| AllModels
    end
    
    AutoregressiveModel --> MelCodes["Mel Codes"]
    MelCodes --> DiffusionModel["Diffusion Model<br>(DiffusionTts)"]
    DiffusionModel --> MelSpec["Mel Spectrogram"]
    MelSpec --> Vocoder["Vocoder (HifiGAN)"]
    Vocoder --> Audio["Audio Output"]
    
    Presets["Generation Presets"] -->|"controls"| ARSamples["Autoregressive Samples"]
    Presets -->|"controls"| DiffusionIters["Diffusion Iterations"]
    
    ARSamples -->|"affects"| AutoregressiveModel
    DiffusionIters -->|"affects"| DiffusionModel
    
    AllModels["All Models"]
```

- **DeepSpeed** primarily accelerates the autoregressive model
- **KV Cache** speeds up the autoregressive model by caching previous computations
- **Half Precision** reduces memory usage across all models
- **Presets** control the number of samples and iterations for the autoregressive and diffusion models

Sources: [tortoise/api.py:215-223](), [tortoise/api.py:411-426]()

## Streaming for Low Latency

For applications requiring low latency, Tortoise provides a streaming API that can deliver initial audio with latencies under 500ms:

```python
# Generate streaming audio
for audio_chunk in tts.tts_stream("Hello world", voice_samples=voice_samples):
    # Process each chunk as it becomes available
    play_audio(audio_chunk)
```

The streaming implementation works by:
1. Processing text in chunks
2. Generating outputs progressively
3. Applying cross-fading between chunks to ensure smooth transitions

Sources: [tortoise/api_fast.py:311-420](), [tortoise/models/stream_generator.py:722-1001]()

## Platform-Specific Considerations

### Apple Silicon (M1/M2)

On Apple Silicon:
- DeepSpeed is not supported and will be disabled
- You need to install the nightly version of PyTorch
- You may need to set `PYTORCH_ENABLE_MPS_FALLBACK=1` for certain operations

```python
# Apple Silicon setup - DeepSpeed will be automatically disabled
tts = TextToSpeech(kv_cache=True, half=True)  # DeepSpeed flag ignored
```

### Windows

On Windows, using conda for installation is recommended to avoid dependency issues:

```bash
conda create --name tortoise python=3.9 numba inflect
conda activate tortoise
conda install pytorch torchvision torchaudio pytorch-cuda=11.7 -c pytorch -c nvidia
```

Sources: [README.md:112-135](), [README.md:48-50]()

## Advanced Usage Examples

### Combining All Optimizations

For maximum speed:

```python
# Initialize with all optimizations
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)

# Use the fastest preset
audio = tts.tts_with_preset("Hello world", preset='ultra_fast')
```

### Overriding Preset Parameters

You can override specific parameters of presets for fine-tuned control:

```python
# Use the fast preset but with fewer diffusion iterations
audio = tts.tts_with_preset("Hello world", preset='fast', diffusion_iterations=50)
```

### Measuring Performance

The Real-Time Factor (RTF) is the ratio of generation time to audio duration. An RTF of 1 means real-time generation, while an RTF of 0.5 means generation is twice as fast as real-time.

```python
import time

start_time = time()
audio = tts.tts_with_preset("Hello world", preset='fast')
end_time = time()

# Calculate RTF
duration = audio.shape[1] / 24000  # Audio duration in seconds
rtf = (end_time - start_time) / duration
print(f"RTF: {rtf}")
```

Sources: [tortoise/read_fast.py:68-74](), [README.md:34]()

## Optimization Implementation Details

The optimization techniques are integrated at different levels in the codebase:

1. **DeepSpeed Integration**: The autoregressive model (UnifiedVoice) is configured with DeepSpeed during initialization.

2. **KV Cache**: The autoregressive model is configured to use KV cache during forward passes, storing previous key-value projections.

3. **Half Precision**: PyTorch's automatic mixed precision (`torch.autocast`) is used to enable float16 operations where applicable:

```python
with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=self.half):
    # Model forward pass
```

4. **Batch Processing**: Operations are batched to minimize overhead, with the batch size automatically determined based on available memory.

Sources: [tortoise/api.py:413-414](), [tortoise/api.py:481-483]()

## Troubleshooting Performance Issues

If you encounter performance issues:

1. **Memory Errors**: 
   - Reduce batch size
   - Enable half-precision
   - Use a faster preset

2. **Slow Generation**:
   - Enable all optimizations (DeepSpeed, KV Cache, Half Precision)
   - Use the `ultra_fast` or `fast` preset
   - For long-form text, use `read_fast.py` instead of `read.py`

3. **Quality Issues with Optimizations**:
   - Increase the number of autoregressive samples
   - Increase diffusion iterations
   - Enable conditioning-free diffusion

Sources: [README.md:151-156](), [tortoise/api.py:324-332]()

## Conclusion

Tortoise TTS offers flexible optimization options that can significantly improve inference speed without severely compromising quality. By using DeepSpeed, KV caching, half-precision computation, and the appropriate presets, you can achieve real-time performance even on modest hardware.

For most use cases, the recommended starting point is:
```python
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)
audio = tts.tts_with_preset("Your text here", preset='fast')
```

This configuration provides a good balance between quality and performance for most applications.

---

