<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 3 Audio Processing Fundamentals · fetched 2026-11-24 -->

# Audio Processing Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/audio_utils.py](chirp/audio_utils.py)
- [chirp/models/frontend.py](chirp/models/frontend.py)
- [chirp/tests/audio_utils_test.py](chirp/tests/audio_utils_test.py)

</details>



This page covers the core audio processing utilities, signal processing functions, and frontend models that form the foundation of the Perch bioacoustics framework. These components handle audio loading, feature extraction, and transformation into representations suitable for machine learning models.

For model training workflows that use these audio processing components, see [Model Training](#5). For data pipeline integration, see [Data Processing and Datasets](#4).

## Audio Loading and File Handling

The Perch framework provides comprehensive audio loading capabilities through the `audio_utils` module, supporting multiple audio formats and data sources.

### Supported Audio Sources

```mermaid
graph TB
    subgraph "Audio Sources"
        A[local_files] --> B["load_audio_file()"]
        C[xeno_canto] --> D["load_xc_audio()"]
        E[url_sources] --> F["load_url_audio()"]
    end
    
    subgraph "Format Support"
        G[WAV] --> B
        H[FLAC] --> B
        I[MP3] --> B
        J[OGG] --> B
        K[OPUS] --> B
    end
    
    subgraph "Loading Strategy"
        B --> L["soundfile + librosa"]
        D --> M["requests + temp files"]
        F --> N["requests + temp files"]
    end
    
    subgraph "Output"
        L --> O["jnp.ndarray"]
        M --> O
        N --> O
    end
```

**Audio Loading Functions**

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `load_audio` | General audio loader with format detection | Path/URL/XC ID | Audio array |
| `load_audio_file` | Load from local file with resampling | File path | Audio array |
| `load_xc_audio` | Load from Xeno-Canto database | XC ID (e.g., "xc12345") | Audio array |
| `load_url_audio` | Load from web URL | HTTP URL | Audio array |

### Efficient Audio Window Loading

For processing large audio files or datasets, the framework provides windowed loading capabilities:

```mermaid
graph LR
    subgraph "Single Window Loading"
        A[audio_file] --> B["load_audio_window()"]
        B --> C["load_audio_window_soundfile()"]
        C --> D[audio_segment]
    end
    
    subgraph "Parallel Window Loading"
        E[file_paths] --> F["multi_load_audio_window()"]
        F --> G["ThreadPoolExecutor"]
        G --> H[audio_segments]
    end
    
    subgraph "Parameters"
        I[offset_s] --> B
        J[window_size_s] --> B
        K[sample_rate] --> B
        L[max_workers] --> F
    end
```

**Sources**: [chirp/audio_utils.py:113-175](), [chirp/audio_utils.py:178-243]()

## Core Signal Processing Functions

The audio processing pipeline relies on several fundamental signal processing operations implemented in JAX for efficient computation.

### STFT Implementation

```mermaid
graph TD
    subgraph "STFT Processing Chain"
        A[raw_audio] --> B["stft_tf()"]
        B --> C["window_fn (hann/hamming)"]
        C --> D["tf.signal.stft()"]
        D --> E["matrix_transpose()"]
        E --> F["scaling (* 2/nperseg)"]
        F --> G[complex_spectrogram]
    end
    
    subgraph "Configuration"
        H[nperseg] --> B
        I[noverlap] --> B
        J[nfft] --> B
        K[boundary] --> B
        L[padded] --> B
    end
    
    subgraph "Window Functions"
        M["_WINDOW_FNS"] --> N["hann: tf.signal.hann_window"]
        M --> O["hamming: tf.signal.hamming_window"]
    end
```

**Sources**: [chirp/audio_utils.py:292-368]()

### PCEN Normalization

Per-Channel Energy Normalization (PCEN) is a key preprocessing step for bioacoustic analysis:

```mermaid
graph TB
    subgraph "PCEN Processing"
        A[filterbank_energy] --> B["ema() or ema_conv1d()"]
        B --> C[smoothed_energy]
        A --> D["pcen()"]
        C --> D
        D --> E["(x / (eps + smoothed)**gain + bias)**(1/root) - bias**(1/root)"]
        E --> F[normalized_output]
    end
    
    subgraph "Parameters"
        G[smoothing_coef] --> B
        H[gain] --> D
        I[bias] --> D
        J[root] --> D
        K[eps] --> D
    end
    
    subgraph "EMA Options"
        L["conv_width = 0"] --> M["ema() - scan-based"]
        N["conv_width > 0"] --> O["ema_conv1d() - convolution-based"]
    end
```

**Sources**: [chirp/audio_utils.py:429-496](), [chirp/audio_utils.py:371-394](), [chirp/audio_utils.py:397-426]()

## Frontend Models Architecture

The frontend models transform raw audio into features suitable for downstream processing. All frontends inherit from a common base class and follow consistent interfaces.

### Frontend Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        A["Frontend"] --> B["features: int"]
        A --> C["stride: int"]
        A --> D["_magnitude_scale()"]
        
        E["InverseFrontend"] --> F["stride: int"]
    end
    
    subgraph "Concrete Frontends"
        A --> G["STFT"]
        A --> H["MelSpectrogram"]
        A --> I["MFCC"]
        A --> J["LearnedFrontend"]
        A --> K["MorletWaveletTransform"]
        A --> L["SimpleMelspec"]
    end
    
    subgraph "Inverse Frontends"
        E --> M["ISTFT"]
        E --> N["InverseLearnedFrontend"]
    end
    
    subgraph "Scaling Configurations"
        O["LogScalingConfig"] --> P["floor, offset, scalar"]
        Q["PCENScalingConfig"] --> R["smoothing_coef, gain, bias, root"]
        S["ScalingConfig"] --> O
        S --> Q
    end
```

### Frontend Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        A[raw_audio] --> B["shape: (..., time)"]
    end
    
    subgraph "Feature Extraction"
        B --> C["STFT/MelSpec/etc"]
        C --> D["magnitude_spectrogram"]
        D --> E["_magnitude_scale()"]
    end
    
    subgraph "Scaling Options"
        F["LogScalingConfig"] --> G["audio_utils.log_scale()"]
        H["PCENScalingConfig"] --> I["audio_utils.pcen()"]
        E --> G
        E --> I
    end
    
    subgraph "Output"
        G --> J["shape: (..., frames, features)"]
        I --> J
    end
```

**Sources**: [chirp/models/frontend.py:78-121]()

### MelSpectrogram Frontend Implementation

```mermaid
graph TD
    subgraph "MelSpectrogram Pipeline"
        A[audio_input] --> B["jsp.signal.stft()"]
        B --> C["jnp.abs(stfts) ** power"]
        C --> D["magnitude_spectrograms"]
        D --> E["linear_to_mel_weight_matrix()"]
        E --> F["@ mel_matrix"]
        F --> G["_magnitude_scale()"]
        G --> H[mel_spectrogram]
    end
    
    subgraph "Configuration"
        I[kernel_size] --> B
        J[sample_rate] --> E
        K[freq_range] --> E
        L[power] --> C
        M[scaling_config] --> G
        N[nfft] --> B
    end
    
    subgraph "Frame Management"
        O["inputs.shape[-1] % stride == 0"] --> P["stfts[..., :-1]"]
        Q["jnp.swapaxes(stfts, -1, -2)"] --> C
    end
```

**Sources**: [chirp/models/frontend.py:211-268]()

## Audio Analysis and Processing Pipelines

The framework provides specialized functions for audio analysis, including peak detection and noise reduction.

### Peak Detection Pipeline

```mermaid
graph TB
    subgraph "Peak Detection Workflow"
        A[audio] --> B["find_peaks_from_audio()"]
        B --> C["jsp.signal.stft()"]
        C --> D["magnitude_spectrogram"]
        D --> E["linear_to_mel_weight_matrix()"]
        E --> F["mel_spectrograms"]
        F --> G["log_scale()"]
        G --> H["apply_mixture_denoising()"]
        H --> I["find_peaks_from_melspec()"]
        I --> J["scipy_signal.find_peaks_cwt()"]
        J --> K[peak_indices]
    end
    
    subgraph "Parameters"
        L[sample_rate_hz] --> B
        M[max_peaks] --> B
        N[num_mel_bins] --> E
        O[melspec_rate_hz] --> I
    end
    
    subgraph "Peak Filtering"
        P["threshold = mean * 1.5"] --> Q["filter by threshold"]
        R["min_width = 0.5 * fps"] --> S["cwt parameters"]
        T["max_width = 2 * fps"] --> S
        Q --> K
        S --> J
    end
```

### Mixture Denoising Algorithm

```mermaid
graph LR
    subgraph "Noise Estimation"
        A[melspec] --> B["estimate mean + std"]
        B --> C["remove extreme values"]
        C --> D["re-estimate noise params"]
    end
    
    subgraph "Signal/Noise Classification"
        D --> E["classify as signal/noise"]
        E --> F["threshold * noise_std"]
        F --> G["is_signal mask"]
    end
    
    subgraph "Reconstruction"
        G --> H["signal_part = is_signal * x"]
        D --> I["noise_part = is_noise * noise_mean"]
        H --> J["reconstructed = signal_part + noise_part - noise_mean"]
        I --> J
    end
```

**Sources**: [chirp/audio_utils.py:626-721](), [chirp/audio_utils.py:564-604]()

## Integration with Model Training

The audio processing components integrate seamlessly with the model training pipeline through standardized interfaces.

### Frontend-to-Model Integration

```mermaid
graph TD
    subgraph "Data Flow"
        A[raw_audio] --> B["Frontend.__call__()"]
        B --> C["features: (..., frames, channels)"]
        C --> D["TaxonomyModel"]
        C --> E["HuBERTModel"]
        C --> F["SeparationModel"]
    end
    
    subgraph "Frontend Selection"
        G["config.frontend"] --> H["STFT"]
        G --> I["MelSpectrogram"]
        G --> J["LearnedFrontend"]
    end
    
    subgraph "Model Configuration"
        K["model_config"] --> L["frontend_config"]
        L --> M["features, stride, scaling"]
        M --> B
    end
    
    subgraph "Training Pipeline"
        N["train_state"] --> O["apply_fn"]
        C --> O
        O --> P["loss_computation"]
    end
```

### Configuration Integration

| Component | Configuration Class | Key Parameters |
|-----------|-------------------|----------------|
| `STFT` | `STFTConfig` | `features`, `stride`, `power`, `scaling_config` |
| `MelSpectrogram` | `MelSpectrogramConfig` | `kernel_size`, `sample_rate`, `freq_range` |
| `PCEN` | `PCENScalingConfig` | `smoothing_coef`, `gain`, `bias`, `root` |
| `LogScaling` | `LogScalingConfig` | `floor`, `offset`, `scalar` |

**Sources**: [chirp/models/frontend.py:35-58](), [chirp/models/frontend.py:140-189]()

## Performance Considerations

The audio processing pipeline is optimized for efficiency through several design choices:

- **JAX Implementation**: Core functions use JAX for JIT compilation and GPU acceleration
- **Vectorized Operations**: Batch processing support for multiple audio files
- **Streaming Support**: PCEN includes state management for streaming applications
- **Parallel Loading**: `multi_load_audio_window()` uses ThreadPoolExecutor for I/O-bound operations
- **Memory Efficiency**: Windowed loading reduces memory footprint for large files

**Sources**: [chirp/audio_utils.py:178-243](), [chirp/audio_utils.py:429-496]()

---

