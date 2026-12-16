<!-- source: DeepWiki mcp.deepwiki.com · repo timsainb/noisereduce · page 3 User Guide · fetched 2026-11-25 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [noisereduce/noisereduce.py](noisereduce/noisereduce.py)

</details>



This document provides a comprehensive guide to using the noisereduce library for audio noise reduction. It covers the main API entry points, basic usage patterns, parameter selection, and common workflows. For detailed API documentation, see [Core API Reference](#3.1). For algorithm-specific guidance, see [Algorithm Selection Guide](#3.2). For PyTorch-specific features, see [PyTorch Integration](#3.3).

## API Entry Points and Workflow

The noisereduce library provides two primary interfaces for noise reduction: the unified `reduce_noise` function and the PyTorch-native `TorchGate` module. The following diagram shows how these entry points map to the underlying processing engines:

**API Entry Points and Processing Flow**
```mermaid
flowchart TD
    USER["User Audio Input"] --> ENTRY{"`API Selection`"}
    
    ENTRY -->|"Standard Python"| REDUCE_NOISE["reduce_noise()"]
    ENTRY -->|"PyTorch Integration"| TORCH_GATE["TorchGate()"]
    
    REDUCE_NOISE --> BACKEND{"`use_torch Parameter`"}
    BACKEND -->|"use_torch=False"| CLASSIC{"`stationary Parameter`"}
    BACKEND -->|"use_torch=True"| STREAMED_TORCH["StreamedTorchGate"]
    
    CLASSIC -->|"stationary=True"| SPECTRAL_STAT["SpectralGateStationary"]
    CLASSIC -->|"stationary=False"| SPECTRAL_NON["SpectralGateNonStationary"]
    
    TORCH_GATE --> TORCH_CORE["TorchGate Core"]
    STREAMED_TORCH --> TORCH_CORE
    
    SPECTRAL_STAT --> OUTPUT["Enhanced Audio"]
    SPECTRAL_NON --> OUTPUT
    TORCH_CORE --> OUTPUT
```

Sources: [noisereduce/noisereduce.py:13-185](), [README.md:68-147]()

## Basic Usage Patterns

### Standard Noise Reduction

The simplest usage requires only the audio signal and sample rate. The library automatically selects appropriate parameters for most common scenarios:

```python
import noisereduce as nr
reduced_noise = nr.reduce_noise(y=audio_data, sr=sample_rate)
```

### Stationary vs Non-Stationary Selection

The algorithm selection depends on the nature of your noise characteristics:

| Algorithm Type | Parameter Setting | Use Case |
|----------------|-------------------|----------|
| Non-stationary (default) | `stationary=False` | Dynamic noise environments, varying background |
| Stationary | `stationary=True` | Constant noise sources, HVAC, electronic hum |

Sources: [noisereduce/noisereduce.py:48-49](), [README.md:16-18]()

### PyTorch Interface

For GPU acceleration or neural network integration:

```python
from noisereduce.torchgate import TorchGate as TG
tg = TG(sr=sample_rate, nonstationary=True).to(device)
enhanced_audio = tg(noisy_audio_tensor)
```

Sources: [README.md:152-162]()

## Core Parameters and Configuration

The following table summarizes the key parameters for controlling noise reduction behavior:

**Essential Parameters**

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `y` | np.ndarray | Required | Input audio signal |
| `sr` | int | Required | Sample rate |
| `stationary` | bool | False | Algorithm selection |
| `prop_decrease` | float | 1.0 | Noise reduction strength (0.0-1.0) |
| `y_noise` | np.ndarray | None | Dedicated noise sample (stationary only) |

**Algorithm-Specific Parameters**

| Parameter | Algorithm | Default | Purpose |
|-----------|-----------|---------|---------|
| `n_std_thresh_stationary` | Stationary | 1.5 | Threshold sensitivity |
| `time_constant_s` | Non-stationary | 2.0 | Noise floor estimation window |
| `thresh_n_mult_nonstationary` | Non-stationary | 2 | Threshold multiplier |
| `sigmoid_slope_nonstationary` | Non-stationary | 10 | Mask smoothness |

Sources: [noisereduce/noisereduce.py:40-108](), [README.md:81-147]()

## Processing Architecture and Data Flow

The following diagram illustrates how audio data flows through the noisereduce processing pipeline:

**Processing Pipeline Data Flow**
```mermaid
flowchart LR
    subgraph INPUT["Input Stage"]
        AUDIO_IN["y: Audio Signal"]
        SR["sr: Sample Rate"]
        NOISE_IN["y_noise: Noise Sample"]
        PARAMS["Processing Parameters"]
    end
    
    subgraph CHUNKING["Chunking Layer"]
        CHUNK_SIZE["chunk_size"]
        PADDING["padding"]
        N_JOBS["n_jobs: Parallel Processing"]
    end
    
    subgraph SPECTRAL["Spectral Analysis"]
        N_FFT["n_fft"]
        WIN_LENGTH["win_length"]
        HOP_LENGTH["hop_length"]
        STFT["STFT Computation"]
    end
    
    subgraph MASKING["Mask Generation"]
        FREQ_SMOOTH["freq_mask_smooth_hz"]
        TIME_SMOOTH["time_mask_smooth_ms"]
        MASK_CALC["Mask Calculation"]
    end
    
    subgraph OUTPUT_STAGE["Output Stage"]
        ISTFT["Inverse STFT"]
        AUDIO_OUT["Enhanced Audio"]
    end
    
    AUDIO_IN --> CHUNKING
    SR --> SPECTRAL
    NOISE_IN --> MASKING
    PARAMS --> MASKING
    
    CHUNKING --> SPECTRAL
    SPECTRAL --> STFT
    STFT --> MASKING
    
    MASKING --> MASK_CALC
    MASK_CALC --> ISTFT
    ISTFT --> AUDIO_OUT
```

Sources: [noisereduce/noisereduce.py:69-99](), [README.md:117-141]()

## Performance Configuration

### Memory and Compute Trade-offs

| Parameter | Impact | Recommendation |
|-----------|--------|----------------|
| `chunk_size` | Memory usage vs. processing time | 60000 (default) for balanced performance |
| `padding` | Artifact reduction vs. memory | 30000 (default), increase for longer time constants |
| `n_jobs` | CPU utilization | -1 for all cores, 1 for single-threaded |
| `use_torch` | GPU acceleration | True for large datasets or real-time processing |

### STFT Configuration

The Short-Time Fourier Transform parameters control the time-frequency trade-off:

| Parameter | Audio Type | Recommended Value |
|-----------|------------|-------------------|
| `n_fft` | Music | 2048 |
| `n_fft` | Speech | 512 |
| `n_fft` | General | 1024 (default) |

Sources: [noisereduce/noisereduce.py:76-84](), [README.md:117-125]()

## Device and Backend Selection

### PyTorch Backend Configuration

When using `use_torch=True` or the `TorchGate` interface directly:

| Configuration | Parameter | Usage |
|---------------|-----------|-------|
| GPU Processing | `device="cuda"` | Default for GPU acceleration |
| CPU Processing | `device="cpu"` | Fallback or explicit CPU usage |
| Auto Detection | `torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")` | Recommended pattern |

### Backend Compatibility

| Feature | Standard Backend | PyTorch Backend |
|---------|------------------|-----------------|
| Parallel Processing | ✓ (`n_jobs > 1`) | ✗ (single job only) |
| GPU Acceleration | ✗ | ✓ |
| Neural Network Integration | ✗ | ✓ |
| Memory Efficiency | Moderate | High |

Sources: [noisereduce/noisereduce.py:110-118](), [noisereduce/noisereduce.py:34-35](), [README.md:143-146]()

## Error Handling and Validation

### Common Error Scenarios

| Error Type | Cause | Solution |
|------------|-------|----------|
| `ImportError` | PyTorch not installed when `use_torch=True` | Install PyTorch or use standard backend |
| `ValueError` | `n_jobs != 1` with `use_torch=True` | Set `n_jobs=1` for PyTorch backend |
| Memory errors | Large `chunk_size` with limited RAM | Reduce `chunk_size` parameter |
| Shape mismatches | Incompatible audio dimensions | Ensure proper array shapes and dimensions |

### Input Validation

The library expects specific input formats:

- Audio signal `y`: 1D or 2D numpy array (channels × samples)
- Sample rate `sr`: Positive integer
- Noise signal `y_noise`: Same format as `y` (for stationary algorithm)

Sources: [noisereduce/noisereduce.py:110-118]()

## Common Usage Workflows

### Workflow 1: Quick Audio Enhancement
For immediate noise reduction with minimal configuration:
1. Load audio with appropriate library (scipy.io.wavfile, librosa, etc.)
2. Call `reduce_noise(y=audio, sr=sample_rate)`
3. Save or process the enhanced audio

### Workflow 2: Optimized Processing
For performance-critical applications:
1. Determine appropriate algorithm (`stationary` vs non-stationary)
2. Configure STFT parameters based on audio characteristics
3. Set parallel processing (`n_jobs`) or GPU acceleration (`use_torch`)
4. Process audio with optimized parameters

### Workflow 3: Custom Noise Profile
For stationary noise with known characteristics:
1. Extract noise-only sample from recording
2. Use `reduce_noise(y=audio, sr=sample_rate, y_noise=noise_sample, stationary=True)`
3. Adjust `prop_decrease` and `n_std_thresh_stationary` as needed

Sources: [README.md:70-79](), [README.md:32-47]()

---

