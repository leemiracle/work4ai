<!-- source: DeepWiki mcp.deepwiki.com · repo timsainb/noisereduce · page 4 Algorithm Reference · fetched 2026-11-25 -->

# Algorithm Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [noisereduce/spectralgate/__init__.py](noisereduce/spectralgate/__init__.py)
- [noisereduce/spectralgate/base.py](noisereduce/spectralgate/base.py)

</details>



This document provides deep technical documentation of the spectral gating algorithms implemented in noisereduce, covering their mathematical foundations, implementation details, and architectural relationships. This reference focuses on the core algorithmic components and their interactions within the spectral processing pipeline.

For practical usage guidance and parameter selection, see [Core API Reference](#3.1) and [Algorithm Selection Guide](#3.2). For implementation-specific details of individual algorithms, see the sub-sections: [Spectral Gating Fundamentals](#4.1), [Stationary Noise Reduction](#4.2), [Non-Stationary Noise Reduction](#4.3), and [PyTorch Implementation Details](#4.4).

## Algorithm Overview

The noisereduce library implements three distinct spectral gating algorithms, each designed for different noise characteristics and computational requirements. All algorithms share a common foundation based on Short-Time Fourier Transform (STFT) analysis and spectral masking techniques.

### Algorithm Classification

| Algorithm Class | Noise Type | Computational Backend | Primary Use Case |
|-----------------|------------|----------------------|------------------|
| `SpectralGateStationary` | Constant characteristics | NumPy/SciPy | Consistent background noise |
| `SpectralGateNonStationary` | Time-varying characteristics | NumPy/SciPy | Dynamic/adaptive noise |
| `StreamedTorchGate` | Any type | PyTorch/GPU | High-performance processing |

## Class Architecture

The algorithm implementations follow a hierarchical class structure with shared base functionality and specialized processing engines.

```mermaid
classDiagram
    class SpectralGate {
        +__init__(y, sr, prop_decrease, ...)
        +get_traces(start_frame, end_frame)
        +filter_chunk(start_frame, end_frame)
        +_do_filter(chunk)*
        -_generate_mask_smoothing_filter()
        -_smoothing_filter
        -_read_chunk()
        -_iterate_chunk()
    }
    
    class SpectralGateStationary {
        +_do_filter(chunk)
        -_estimate_noise_profile()
        -_calculate_threshold_mask()
        -_apply_spectral_gating()
    }
    
    class SpectralGateNonStationary {
        +_do_filter(chunk) 
        -_adaptive_noise_estimation()
        -_dynamic_threshold_calculation()
        -_time_smoothed_masking()
    }
    
    class StreamedTorchGate {
        +forward(audio_tensor)
        +_torch_stft()
        +_torch_masking()
        +_torch_istft()
        -device
        -requires_grad
    }
    
    SpectralGate <|-- SpectralGateStationary
    SpectralGate <|-- SpectralGateNonStationary
    SpectralGate <|.. StreamedTorchGate
    
    note for SpectralGate "_do_filter() is abstract method implemented by subclasses"
    note for StreamedTorchGate "PyTorch-based implementation with optional GPU acceleration"
```

**Sources:** [noisereduce/spectralgate/__init__.py:1-9](), [noisereduce/spectralgate/base.py:32-227]()

## Algorithm Selection Flow

The system provides multiple entry points and automatic algorithm selection based on user parameters and available dependencies.

```mermaid
flowchart TD
    INPUT["Audio Signal + Parameters"] --> API_ENTRY{"Entry Point"}
    
    API_ENTRY -->|"reduce_noise()"| REDUCE_NOISE["reduce_noise Function"]
    API_ENTRY -->|"TorchGate Module"| TORCH_GATE["TorchGate Interface"]
    
    REDUCE_NOISE --> BACKEND_CHOICE{"use_torch Parameter"}
    BACKEND_CHOICE -->|"True"| TORCH_CHECK{"PyTorch Available?"}
    BACKEND_CHOICE -->|"False"| CLASSIC_CHOICE{"stationary Parameter"}
    
    TORCH_CHECK -->|"Yes"| STREAMED_TORCH["StreamedTorchGate"]
    TORCH_CHECK -->|"No"| FALLBACK["Fallback to Classic"]
    
    CLASSIC_CHOICE -->|"True"| STATIONARY["SpectralGateStationary"]
    CLASSIC_CHOICE -->|"False"| NONSTATIONARY["SpectralGateNonStationary"]
    FALLBACK --> CLASSIC_CHOICE
    
    TORCH_GATE --> TORCH_NATIVE["TorchGate Core Engine"]
    
    STATIONARY --> OUTPUT["Processed Audio"]
    NONSTATIONARY --> OUTPUT
    STREAMED_TORCH --> OUTPUT
    TORCH_NATIVE --> OUTPUT
    
    style REDUCE_NOISE fill:#f9f9f9
    style TORCH_GATE fill:#f9f9f9  
    style STATIONARY fill:#f0f0f0
    style NONSTATIONARY fill:#f0f0f0
    style STREAMED_TORCH fill:#f0f0f0
```

**Sources:** [noisereduce/spectralgate/__init__.py:3-9]()

## Core Processing Pipeline

All algorithms implement a common spectral processing pipeline with algorithm-specific variations in mask generation and noise estimation.

```mermaid
flowchart LR
    subgraph INPUT["Input Processing"]
        AUDIO["Raw Audio Signal"]
        PARAMS["Algorithm Parameters"]
        CHUNK_CONFIG["Chunking Configuration"]
    end
    
    subgraph SPECTRAL["Spectral Analysis"]
        STFT["STFT Computation<br/>(_n_fft, _hop_length)"]
        SPECTROGRAM["Complex Spectrogram"]
        MAGNITUDE["Magnitude Spectrum"]
    end
    
    subgraph NOISE_EST["Noise Estimation"]
        STAT_NOISE["Statistical Profile<br/>(Stationary)"]
        ADAPT_NOISE["Adaptive Estimation<br/>(Non-Stationary)"]
        TORCH_NOISE["PyTorch Estimation<br/>(GPU-based)"]
    end
    
    subgraph MASKING["Mask Generation"]
        THRESHOLD["Threshold Calculation"]
        MASK_GEN["Binary/Soft Mask"]
        SMOOTH["Mask Smoothing<br/>(_smoothing_filter)"]
    end
    
    subgraph RECONSTRUCTION["Signal Reconstruction"]
        MASK_APPLY["Spectral Masking"]
        ISTFT["Inverse STFT"]
        OUTPUT_AUDIO["Denoised Audio"]
    end
    
    AUDIO --> STFT
    PARAMS --> THRESHOLD
    CHUNK_CONFIG --> STFT
    
    STFT --> SPECTROGRAM
    SPECTROGRAM --> MAGNITUDE
    
    MAGNITUDE --> STAT_NOISE
    MAGNITUDE --> ADAPT_NOISE  
    MAGNITUDE --> TORCH_NOISE
    
    STAT_NOISE --> THRESHOLD
    ADAPT_NOISE --> THRESHOLD
    TORCH_NOISE --> THRESHOLD
    
    THRESHOLD --> MASK_GEN
    MASK_GEN --> SMOOTH
    SMOOTH --> MASK_APPLY
    
    SPECTROGRAM --> MASK_APPLY
    MASK_APPLY --> ISTFT
    ISTFT --> OUTPUT_AUDIO
```

**Sources:** [noisereduce/spectralgate/base.py:76-98](), [noisereduce/spectralgate/base.py:144-161]()

## Common Infrastructure Features

### Chunking and Memory Management

The `SpectralGate` base class implements sophisticated chunking mechanisms for processing large audio files without memory overflow.

```mermaid
graph TD
    AUDIO_INPUT["Audio Input<br/>(n_channels, n_frames)"] --> CHUNK_CALC["Chunk Size Calculation<br/>(_chunk_size)"]
    
    CHUNK_CALC --> PADDING["Chunk Padding<br/>(padding parameter)"]
    PADDING --> PARALLEL["Parallel Processing<br/>(n_jobs parameter)"]
    
    PARALLEL --> CHUNK1["Chunk 1<br/>filter_chunk()"]
    PARALLEL --> CHUNK2["Chunk 2<br/>filter_chunk()"]
    PARALLEL --> CHUNKN["Chunk N<br/>filter_chunk()"]
    
    CHUNK1 --> MEMMAP["Memory Mapping<br/>(tempfile)"]
    CHUNK2 --> MEMMAP
    CHUNKN --> MEMMAP
    
    MEMMAP --> CONCAT["Result Concatenation<br/>get_traces()"]
    CONCAT --> OUTPUT["Final Output"]
    
    style CHUNK_CALC fill:#f9f9f9
    style PARALLEL fill:#f9f9f9
    style MEMMAP fill:#f9f9f9
```

**Sources:** [noisereduce/spectralgate/base.py:167-227](), [noisereduce/spectralgate/base.py:144-161]()

### Mask Smoothing Infrastructure

The smoothing system applies 2D convolution filters to reduce artifacts in the spectral mask.

| Parameter | Purpose | Implementation |
|-----------|---------|----------------|
| `freq_mask_smooth_hz` | Frequency domain smoothing | Converted to FFT bins via `sr/(n_fft/2)` |
| `time_mask_smooth_ms` | Time domain smoothing | Converted to frames via `hop_length/sr` |
| `_smoothing_filter` | 2D convolution kernel | Generated by `_smoothing_filter()` function |

The smoothing filter is created as an outer product of linear ramps in both frequency and time dimensions:

```python
# From _smoothing_filter function
smoothing_filter = np.outer(freq_ramp, time_ramp)
smoothing_filter = smoothing_filter / np.sum(smoothing_filter)
```

**Sources:** [noisereduce/spectralgate/base.py:7-29](), [noisereduce/spectralgate/base.py:99-128]()

### STFT Configuration

All algorithms use consistent STFT parameters managed by the base class:

| Parameter | Default Behavior | Purpose |
|-----------|------------------|---------|
| `_n_fft` | User-specified | FFT window size |
| `_win_length` | `_n_fft` if None | Analysis window length |
| `_hop_length` | `_win_length // 4` if None | Frame advance |

**Sources:** [noisereduce/spectralgate/base.py:76-86]()

## Implementation Dependencies

The algorithm availability depends on runtime dependencies and system configuration:

```mermaid
graph LR
    NUMPY["NumPy/SciPy<br/>Base Dependencies"] --> STAT["SpectralGateStationary"]
    NUMPY --> NONSTAT["SpectralGateNonStationary"]
    
    TORCH_CHECK{"PyTorch Available?<br/>TORCH_AVAILABLE"} -->|"True"| TORCH_ALGO["StreamedTorchGate"]
    TORCH_CHECK -->|"False"| IMPORT_ERROR["ImportError<br/>Fallback to NumPy"]
    
    IMPORT_ERROR --> STAT
    IMPORT_ERROR --> NONSTAT
    
    JOBLIB["Joblib"] --> PARALLEL["Parallel Processing<br/>(n_jobs > 1)"]
    TQDM["tqdm"] --> PROGRESS["Progress Bars<br/>(use_tqdm=True)"]
    
    PARALLEL --> STAT
    PARALLEL --> NONSTAT
    PROGRESS --> STAT
    PROGRESS --> NONSTAT
```

**Sources:** [noisereduce/spectralgate/__init__.py:3-9](), [noisereduce/spectralgate/base.py:2-4]()

---

