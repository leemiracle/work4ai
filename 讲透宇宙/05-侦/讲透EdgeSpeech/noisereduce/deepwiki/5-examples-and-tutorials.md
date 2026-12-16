<!-- source: DeepWiki mcp.deepwiki.com · repo timsainb/noisereduce · page 5 Examples and Tutorials · fetched 2026-11-25 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [noisereduce/plotting.py](noisereduce/plotting.py)
- [notebooks/1.0-test-noise-reduction.ipynb](notebooks/1.0-test-noise-reduction.ipynb)
- [test_reduction.py](test_reduction.py)

</details>



This page provides practical examples and step-by-step tutorials demonstrating real-world usage of the noisereduce library. The examples cover basic noise reduction workflows, algorithm selection, PyTorch integration, and visualization techniques using actual code from the repository.

For detailed API documentation, see [Core API Reference](#3.1). For algorithm implementation details, see [Algorithm Reference](#4). For PyTorch-specific technical details, see [PyTorch Integration](#3.3).

## Basic Noise Reduction Workflow

The fundamental workflow for noise reduction involves loading audio data, optionally providing a noise sample, and applying the `reduce_noise` function. The following diagram illustrates the typical execution flow:

**Basic Usage Flow with Code Entities**

```mermaid
flowchart TD
    User["User"] --> LoadAudio["Load Audio Data"]
    LoadAudio --> WavFile["wavfile.read()"]
    WavFile --> AudioData["rate, data"]
    
    AudioData --> AddNoise["Optional: Add/Generate Noise"]
    AddNoise --> BandNoise["band_limited_noise()"]
    BandNoise --> NoisyAudio["audio_clip_band_limited"]
    
    NoisyAudio --> ChooseAlgorithm{"Choose Algorithm"}
    ChooseAlgorithm -->|"stationary=True"| StatAlg["nr.reduce_noise(stationary=True)"]
    ChooseAlgorithm -->|"stationary=False"| NonStatAlg["nr.reduce_noise(stationary=False)"]
    ChooseAlgorithm -->|"use_torch=True"| TorchAlg["nr.reduce_noise(use_torch=True)"]
    
    StatAlg --> CleanAudio["Denoised Audio Output"]
    NonStatAlg --> CleanAudio
    TorchAlg --> CleanAudio
    
    CleanAudio --> OptionalViz["Optional: Visualization"]
    OptionalViz --> PlotSpec["plot_spectrogram()"]
    OptionalViz --> PlotSteps["plot_reduction_steps()"]
```

Sources: [notebooks/1.0-test-noise-reduction.ipynb:77-111](), [test_reduction.py:6-19](), [noisereduce/plotting.py:5-18]()

## Stationary Noise Reduction Examples

Stationary noise reduction is suitable for consistent background noise. Here are the key usage patterns:

### With Noise Reference Sample

This approach provides a reference noise sample to improve noise estimation:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `y` | `audio_clip_band_limited` | Main audio signal |
| `sr` | `rate` | Sample rate |
| `y_noise` | `noise_clip` | Reference noise sample |
| `stationary` | `True` | Use stationary algorithm |

The implementation can be found in the test function `test_reduce_generated_noise_stationary_with_noise_clip()` which demonstrates loading a WAV file, generating band-limited noise, and applying reduction.

Sources: [test_reduction.py:6-19]()

### Without Noise Reference Sample

When no reference noise is available, the algorithm estimates noise from the input signal:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `y` | `audio_clip_band_limited` | Main audio signal |
| `sr` | `rate` | Sample rate |
| `stationary` | `True` | Use stationary algorithm |

Sources: [test_reduction.py:22-33]()

## Non-Stationary Noise Reduction Examples

Non-stationary noise reduction adapts to time-varying noise characteristics. The key difference is setting `stationary=False`:

**Non-Stationary Processing Flow**

```mermaid
flowchart LR
    Input["Input Audio"] --> STFT["STFT Analysis"]
    STFT --> Adaptive["Adaptive Thresholding"]
    Adaptive --> TimSmooth["Time Smoothing"]
    TimSmooth --> SigMask["Sigmoid Masking"]
    SigMask --> ISTFT["ISTFT Reconstruction"]
    ISTFT --> Output["Clean Audio"]
    
    subgraph "Code Functions"
        ReduceNoise["nr.reduce_noise(stationary=False)"]
        SpectralGate["SpectralGateNonStationary"]
    end
```

The basic usage pattern remains the same but with `stationary=False` parameter:

```python
nr.reduce_noise(y=audio_clip_band_limited, sr=rate, stationary=False)
```

Sources: [test_reduction.py:36-47]()

## Chunked Processing Examples

For large audio files, chunked processing prevents memory issues and enables parallel processing:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `chunk_size` | `30000` | Samples per chunk |
| `stationary` | `False` | Algorithm type |

The chunking mechanism automatically splits the audio into manageable segments and processes them sequentially.

Sources: [test_reduction.py:50-61]()

## PyTorch Integration Examples

PyTorch backend provides GPU acceleration and neural network integration capabilities:

**PyTorch Processing Architecture**

```mermaid
flowchart TD
    AudioInput["Audio Input"] --> TorchGate["TorchGate Module"]
    TorchGate --> DeviceSelect{"Device Selection"}
    
    DeviceSelect -->|"device='cpu'"| CPUProc["CPU Processing"]
    DeviceSelect -->|"device='cuda'"| GPUProc["GPU Processing"]
    
    CPUProc --> TorchOps["PyTorch Operations"]
    GPUProc --> TorchOps
    
    TorchOps --> StreamProc["StreamedTorchGate"]
    StreamProc --> TensorOut["Tensor Output"]
    TensorOut --> AudioOut["Audio Output"]
    
    subgraph "Code Entities"
        ReduceFunc["nr.reduce_noise(use_torch=True)"]
        TorchGateClass["TorchGate"]
        StreamedClass["StreamedTorchGate"]
    end
```

### CPU PyTorch Processing

For CPU-based PyTorch processing with stationary algorithm:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `use_torch` | `True` | Enable PyTorch backend |
| `device` | `'cpu'` | Force CPU processing |
| `stationary` | `True` | Algorithm type |
| `chunk_size` | `30000` | Chunk size for processing |

Sources: [test_reduction.py:64-75]()

### Non-Stationary PyTorch Processing

The PyTorch backend also supports non-stationary algorithms:

```python
nr.reduce_noise(
    y=audio_clip_band_limited, 
    sr=rate, 
    stationary=False, 
    use_torch=True, 
    device='cpu'
)
```

Sources: [test_reduction.py:92-103]()

## Visualization Examples

The plotting module provides comprehensive visualization capabilities for analyzing noise reduction results:

**Visualization Pipeline**

```mermaid
flowchart LR
    AudioData["Audio Data"] --> STFT["STFT Analysis"]
    STFT --> Spectrograms["Spectrograms"]
    
    NoiseAnalysis["Noise Analysis"] --> Stats["Statistics"]
    Stats --> Threshold["Thresholds"]
    
    Spectrograms --> PlotSpec["plot_spectrogram()"]
    Stats --> PlotStats["plot_statistics_and_filter()"]
    
    AllSteps["All Processing Steps"] --> PlotReduce["plot_reduction_steps()"]
    
    PlotSpec --> Visualization["Final Visualization"]
    PlotStats --> Visualization
    PlotReduce --> Visualization
```

### Spectrogram Visualization

The `plot_spectrogram()` function displays time-frequency representations:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `signal` | array | Spectrogram data |
| `title` | string | Plot title |

Key features:
- 20x4 figure size for detailed analysis
- Custom colormap (`plt.cm.afmhot`)
- Automatic scaling based on signal amplitude

Sources: [noisereduce/plotting.py:5-18]()

### Noise Statistics Visualization

The `plot_statistics_and_filter()` function shows noise analysis results:

| Component | Description |
|-----------|-------------|
| Mean noise power | Average noise level per frequency |
| Standard deviation | Noise variability |
| Noise threshold | Computed threshold values |
| Smoothing filter | Mask smoothing kernel |

Sources: [noisereduce/plotting.py:21-41]()

### Complete Reduction Steps

The `plot_reduction_steps()` function provides comprehensive visualization of the entire noise reduction process:

```python
plot_reduction_steps(
    noise_stft_db,      # Original noise spectrogram
    mean_freq_noise,    # Noise statistics
    std_freq_noise,     # Noise variability
    noise_thresh,       # Computed thresholds
    smoothing_filter,   # Smoothing kernel
    sig_stft_db,        # Signal spectrogram
    sig_mask,           # Applied mask
    recovered_spec      # Final result
)
```

Sources: [noisereduce/plotting.py:44-61]()

## Noise Generation for Testing

The library includes utilities for generating test noise:

**Test Noise Generation Flow**

```mermaid
flowchart LR
    Params["Parameters"] --> BandNoise["band_limited_noise()"]
    BandNoise --> NoiseSignal["Generated Noise"]
    
    subgraph "Parameters"
        MinFreq["min_freq=2000"]
        MaxFreq["max_freq=12000"]
        Samples["samples=len(data)"]
        SampleRate["samplerate=rate"]
    end
    
    NoiseSignal --> AddToAudio["Add to Clean Audio"]
    AddToAudio --> NoisyAudio["Noisy Test Audio"]
```

The `band_limited_noise()` function creates controlled noise for testing different scenarios. All test functions use consistent parameters:
- Frequency range: 2000-12000 Hz
- Amplitude multiplier: 10x
- Duration: Full audio length

Sources: [test_reduction.py:13-14](), [test_reduction.py:28-29](), [test_reduction.py:56-57]()

## Jupyter Notebook Integration

The example notebook demonstrates interactive usage patterns:

| Section | Purpose |
|---------|---------|
| Environment setup | Auto-reload and package installation |
| Data loading | URL-based audio loading with `soundfile` |
| Noise addition | Synthetic noise generation |
| Processing | Multiple algorithm comparisons |
| Visualization | Interactive result analysis |

The notebook supports both local development and Google Colab environments through automatic package installation detection.

Sources: [notebooks/1.0-test-noise-reduction.ipynb:13-86]()

---

