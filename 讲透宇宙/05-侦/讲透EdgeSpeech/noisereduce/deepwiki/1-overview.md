<!-- source: DeepWiki mcp.deepwiki.com · repo timsainb/noisereduce · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/noisereduce.png](assets/noisereduce.png)
- [noisereduce.png](noisereduce.png)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides an overview of the **noisereduce** library, a Python package for noise reduction in time-domain audio signals using spectral gating techniques. The library implements algorithms for reducing noise in speech, bioacoustics, and physiological signals through frequency-domain masking operations.

For detailed API usage patterns, see [Core API Reference](#3.1). For algorithm implementation details, see [Algorithm Reference](#4). For PyTorch-specific functionality, see [PyTorch Integration](#3.3).

Sources: [README.md:13-14](), [setup.py:10]()

## Core Concepts and Algorithms

Noisereduce employs **spectral gating**, a form of noise gate that operates in the frequency domain. The system computes a spectrogram of the input signal, estimates noise thresholds for each frequency band, and applies a mask to gate frequencies below the threshold.

The library provides three distinct algorithm implementations:

| Algorithm Type | Characteristics | Use Case |
|----------------|----------------|----------|
| **Stationary** | Fixed noise threshold across entire signal | Consistent background noise |
| **Non-stationary** | Adaptive threshold that updates over time | Time-varying noise characteristics |
| **PyTorch** | GPU-accelerated with neural network integration | High-performance processing |

**Stationary Algorithm Process**:
1. Calculate spectrogram over noise clip
2. Compute statistics over noise spectrogram  
3. Determine threshold based on noise statistics
4. Apply mask to signal spectrogram with smoothing

**Non-stationary Algorithm Process**:
1. Calculate signal spectrogram
2. Apply time-smoothed IIR filtering per frequency channel
3. Generate adaptive mask from smoothed spectrogram
4. Apply frequency and time smoothing to mask

Sources: [README.md:13-47](), [README.md:49-59]()

## System Architecture

### Main API Entry Points

The system provides dual API interfaces for different usage patterns:

```mermaid
graph TB
    subgraph "Primary APIs"
        reduce_noise["reduce_noise()"]
        TorchGate["TorchGate"]
    end
    
    subgraph "Algorithm Backends"
        stationary["SpectralGateStationary"]
        nonstationary["SpectralGateNonStationary"] 
        torch_impl["StreamedTorchGate"]
    end
    
    subgraph "Core Parameters"
        use_torch["use_torch"]
        stationary_param["stationary"]
        sr["sr"]
        y["y"]
    end
    
    reduce_noise --> stationary
    reduce_noise --> nonstationary
    reduce_noise --> torch_impl
    TorchGate --> torch_impl
    
    use_torch --> torch_impl
    stationary_param --> stationary
    stationary_param --> nonstationary
    sr --> reduce_noise
    y --> reduce_noise
```

Sources: [README.md:68-78](), [README.md:149-163]()

### Processing Pipeline Architecture

```mermaid
flowchart LR
    subgraph "Input"
        audio_signal["y (audio signal)"]
        sample_rate["sr (sample rate)"]
        noise_signal["y_noise (optional)"]
        params["Algorithm Parameters"]
    end
    
    subgraph "Algorithm Selection"
        api_entry["reduce_noise()"]
        backend_select{"Backend Selection"}
        torch_check{"use_torch=True?"}
        stationary_check{"stationary=True?"}
    end
    
    subgraph "Processing Engines"
        spectral_stationary["SpectralGateStationary"]
        spectral_nonstationary["SpectralGateNonStationary"]
        torch_gate["StreamedTorchGate"]
    end
    
    subgraph "Signal Processing Steps"
        stft["STFT Computation"]
        mask_gen["Mask Generation"]
        mask_smooth["Mask Smoothing"]
        istft["Inverse STFT"]
    end
    
    subgraph "Output"
        clean_audio["Denoised Audio"]
    end
    
    audio_signal --> api_entry
    sample_rate --> api_entry
    noise_signal --> api_entry
    params --> api_entry
    
    api_entry --> backend_select
    backend_select --> torch_check
    torch_check -->|Yes| torch_gate
    torch_check -->|No| stationary_check
    stationary_check -->|Yes| spectral_stationary
    stationary_check -->|No| spectral_nonstationary
    
    spectral_stationary --> stft
    spectral_nonstationary --> stft
    torch_gate --> stft
    
    stft --> mask_gen
    mask_gen --> mask_smooth
    mask_smooth --> istft
    istft --> clean_audio
```

Sources: [README.md:82-147](), [README.md:164-178]()

## Algorithm Implementation Types

The system implements three core processing approaches, each with distinct computational characteristics:

### Traditional Python Implementation

```mermaid
graph TB
    subgraph "Stationary Processing"
        stat_noise["Noise Profile Estimation"]
        stat_thresh["Static Threshold Calculation"]
        stat_mask["Statistical Masking"]
    end
    
    subgraph "Non-stationary Processing"  
        nonstat_smooth["Time-smoothed Spectrogram"]
        nonstat_adapt["Adaptive Threshold"]
        nonstat_sigmoid["Sigmoid Masking"]
    end
    
    subgraph "Common Operations"
        freq_smooth["freq_mask_smooth_hz"]
        time_smooth["time_mask_smooth_ms"]
        n_fft["n_fft"]
        hop_length["hop_length"]
    end
    
    stat_noise --> stat_thresh
    stat_thresh --> stat_mask
    nonstat_smooth --> nonstat_adapt
    nonstat_adapt --> nonstat_sigmoid
    
    stat_mask --> freq_smooth
    nonstat_sigmoid --> freq_smooth
    freq_smooth --> time_smooth
```

### PyTorch Implementation

```mermaid
graph TB
    subgraph "TorchGate Module"
        tg_init["TorchGate.__init__()"]
        tg_forward["TorchGate.forward()"]
        device_mgmt["Device Management"]
    end
    
    subgraph "GPU Operations"
        torch_stft["Torch STFT"]
        tensor_ops["Tensor Operations"]
        batch_process["Batch Processing"]
    end
    
    subgraph "Neural Network Integration"
        nn_module["nn.Module"]
        grad_support["Gradient Support"]
        backprop["Backpropagation"]
    end
    
    tg_init --> device_mgmt
    tg_forward --> torch_stft
    torch_stft --> tensor_ops
    tensor_ops --> batch_process
    
    nn_module --> tg_init
    grad_support --> tg_forward
    backprop --> grad_support
```

Sources: [README.md:20-23](), [README.md:149-178]()

## Key Configuration Parameters

The system exposes extensive configuration through the `reduce_noise` function parameters:

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| **Core** | `y`, `sr`, `y_noise` | Input signal and sample rate |
| **Algorithm** | `stationary`, `use_torch` | Algorithm selection |
| **Thresholding** | `n_std_thresh_stationary`, `prop_decrease` | Noise threshold control |
| **Processing** | `n_fft`, `hop_length`, `win_length` | STFT parameters |
| **Smoothing** | `freq_mask_smooth_hz`, `time_mask_smooth_ms` | Mask smoothing |
| **Performance** | `chunk_size`, `n_jobs`, `device` | Processing optimization |

The PyTorch `TorchGate` module provides equivalent parameters with PyTorch-native tensor handling and GPU acceleration support.

Sources: [README.md:82-147](), [README.md:164-178]()

## Package Structure and Dependencies

The system maintains a modular architecture with clear separation between core algorithms, utilities, and optional PyTorch functionality:

```mermaid
graph TB
    subgraph "Core Dependencies"
        scipy["scipy"]
        numpy["numpy"] 
        matplotlib["matplotlib"]
        tqdm["tqdm"]
        joblib["joblib"]
    end
    
    subgraph "Optional Dependencies"
        pytorch["torch>=1.9.0"]
    end
    
    subgraph "Main Package"
        noisereduce["noisereduce"]
    end
    
    subgraph "Entry Points"
        reduce_noise_func["reduce_noise()"]
        torchgate_mod["torchgate.TorchGate"]
    end
    
    scipy --> noisereduce
    numpy --> noisereduce
    matplotlib --> noisereduce
    tqdm --> noisereduce
    joblib --> noisereduce
    
    pytorch --> torchgate_mod
    noisereduce --> reduce_noise_func
    noisereduce --> torchgate_mod
```

Sources: [setup.py:24-28](), [README.md:61-62]()

---

