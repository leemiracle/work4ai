<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 6 Audio Processing · fetched 2026-11-25 -->

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio_zen/acoustics/feature.py](audio_zen/acoustics/feature.py)
- [audio_zen/acoustics/filtebank.py](audio_zen/acoustics/filtebank.py)
- [audio_zen/acoustics/utils.py](audio_zen/acoustics/utils.py)

</details>



This page documents the audio signal processing utilities and acoustic feature extraction functions used throughout the FullSubNet system. These utilities handle Short-Time Fourier Transform (STFT) operations, feature extraction, data augmentation, normalization, and audio file preprocessing.

For information about how these audio processing utilities are integrated into the training pipeline, see [Training Pipeline and Data Flow](#4.2). For details on specific normalization strategies used in model architectures, see [Normalization Techniques](#6.4) in this document.

## Overview

The audio processing layer provides the foundation for all acoustic operations in FullSubNet. The primary module [audio_zen/acoustics/feature.py]() contains implementations for:

- **Time-Frequency Transforms**: STFT and inverse STFT with support for single-channel and multi-channel audio
- **Feature Extraction**: Magnitude, phase, real, and imaginary component extraction from complex spectrograms
- **Data Augmentation**: Frequency shuffling, band dropping, and sub-sampling techniques
- **Normalization**: Amplitude normalization, dB FS tailoring, and channel-wise layer normalization
- **Audio Preprocessing**: Loading, clipping detection, and voice activity detection
- **Utility Operations**: Overlap concatenation and filterbank operations

All functions are designed to work with PyTorch tensors and support batch processing for efficient training and inference.

## STFT and ISTFT Operations

### Transform Functions

The system provides two core transform functions that serve as the interface between time-domain waveforms and frequency-domain spectrograms:

| Function | Input Shape | Output Shape | Purpose |
|----------|-------------|--------------|---------|
| `stft()` | `[B, T]` or `[B, C, T]` | `[B, F, T]` or `[B, C, F, T]` | Convert waveform to spectrogram |
| `istft()` | `[B, F, T]` (complex) | `[B, T]` | Reconstruct waveform from spectrogram |

**STFT Implementation**

The `stft()` function [audio_zen/acoustics/feature.py:9-50]() wraps PyTorch's `torch.stft` to handle both single-channel and multi-channel audio seamlessly:

```python
stft(y, n_fft=512, hop_length=256, win_length=512)
```

**Parameters:**
- `y`: Input waveform tensor with shape `[B, T]` (single-channel) or `[B, C, T]` (multi-channel)
- `n_fft`: FFT size, typically 512 for 16 kHz audio
- `hop_length`: Number of samples between successive frames, typically 256 (16 ms at 16 kHz)
- `win_length`: Window size for Hann window, typically matches `n_fft`

**Returns:**
- `mag`: Magnitude spectrogram
- `phase`: Phase spectrogram (in radians)
- `real`: Real component of complex STFT
- `imag`: Imaginary component of complex STFT

The function automatically handles multi-channel audio by reshaping to `[B*C, T]`, computing STFT, then reshaping back to `[B, C, F, T]`.

**ISTFT Implementation**

The `istft()` function [audio_zen/acoustics/feature.py:53-91]() supports three input types for flexible reconstruction:

```python
istft(features, n_fft, hop_length, win_length, length=None, input_type="complex")
```

**Input Types:**
- `"complex"`: Direct complex tensor `[B, F, T]`
- `"real_imag"`: Tuple of `(real, imag)` tensors
- `"mag_phase"`: Tuple of `(magnitude, phase)` tensors

For `"mag_phase"` input, the function reconstructs complex values using:
```
complex = mag * cos(phase) + j * mag * sin(phase)
```

**Sources:** [audio_zen/acoustics/feature.py:9-91]()

### STFT Data Flow Diagram

```mermaid
graph TB
    subgraph "Time Domain"
        Waveform["Waveform Audio<br/>[B, T] or [B, C, T]"]
    end
    
    subgraph "stft() Function"
        CheckDims["Check Dimensions<br/>assert 2D or 3D"]
        Reshape["Reshape Multi-channel<br/>[B, C, T] → [B*C, T]"]
        TorchSTFT["torch.stft()<br/>n_fft, hop_length, win_length<br/>return_complex=True"]
        ReshapeBack["Reshape Back<br/>[B*C, F, T] → [B, C, F, T]"]
        ExtractComponents["Extract Components<br/>mag = abs(complex)<br/>phase = angle(complex)<br/>real = complex.real<br/>imag = complex.imag"]
    end
    
    subgraph "Frequency Domain"
        Magnitude["Magnitude<br/>[B, F, T]"]
        Phase["Phase<br/>[B, F, T]"]
        Real["Real<br/>[B, F, T]"]
        Imag["Imaginary<br/>[B, F, T]"]
    end
    
    subgraph "istft() Function"
        InputType["Determine input_type<br/>complex/real_imag/mag_phase"]
        BuildComplex["Build Complex Tensor<br/>from components"]
        TorchISTFT["torch.istft()<br/>with Hann window"]
    end
    
    subgraph "Reconstruction"
        ReconWaveform["Reconstructed Waveform<br/>[B, T]"]
    end
    
    Waveform --> CheckDims
    CheckDims --> Reshape
    Reshape --> TorchSTFT
    TorchSTFT --> ReshapeBack
    ReshapeBack --> ExtractComponents
    ExtractComponents --> Magnitude
    ExtractComponents --> Phase
    ExtractComponents --> Real
    ExtractComponents --> Imag
    
    Magnitude --> InputType
    Phase --> InputType
    Real --> InputType
    Imag --> InputType
    InputType --> BuildComplex
    BuildComplex --> TorchISTFT
    TorchISTFT --> ReconWaveform
```

**Sources:** [audio_zen/acoustics/feature.py:9-91]()

## Feature Extraction

### Magnitude and Phase Extraction

The `mag_phase()` function [audio_zen/acoustics/feature.py:94-96]() provides a simple interface for extracting magnitude and phase from complex spectrograms:

```python
mag, phase = mag_phase(complex_tensor)
```

This is equivalent to:
- `mag = torch.abs(complex_tensor)`
- `phase = torch.angle(complex_tensor)`

However, in most cases, the `stft()` function already returns these components, so direct use of `mag_phase()` is rare in the codebase.

### Complex Mask Construction

During training, the system constructs complex Ideal Ratio Masks (cIRM) as targets for supervised learning. The process involves:

1. **Compute clean and noisy spectrograms** using `stft()`
2. **Extract real and imaginary components** from both spectrograms
3. **Compute cIRM** as: `cIRM = (clean_real + j*clean_imag) / (noisy_real + j*noisy_imag)`
4. **Compress cIRM** for numerical stability (optional)

The model predicts a complex Ratio Mask (cRM), which is applied during inference:
```
enhanced_complex = noisy_complex * predicted_cRM
```

**Sources:** [audio_zen/acoustics/feature.py:94-96]()

## Data Augmentation Techniques

### Frequency Shuffling

The `batch_shuffle_frequency()` function [audio_zen/acoustics/feature.py:258-306]() randomly shuffles frequency bins across the batch for data augmentation:

```python
shuffled_tensor, indices = batch_shuffle_frequency(tensor, indices=None)
```

**Input/Output Shapes:**
- `tensor`: `[B, C, F, T]` - batch of spectrograms
- `indices`: `[B, C, F, T]` - shuffle indices (optional, for consistency)
- Returns: shuffled tensor and indices

**Mechanism:**
1. Generate random permutation for each sample in batch: `torch.randperm(num_freqs)`
2. Replicate indices across channels and time frames
3. Apply shuffle using `torch.gather(tensor, dim=2, index=indices)`

This augmentation helps the model learn frequency-invariant representations.

**Sources:** [audio_zen/acoustics/feature.py:258-306]()

### Band Dropping

The `drop_band()` function [audio_zen/acoustics/feature.py:309-345]() reduces computational complexity during training by processing only a subset of frequency bands for each sample in the batch:

```python
dropped = drop_band(input, num_groups=2)
```

**Input/Output Shapes:**
- `input`: `[B, C, F, T]`
- Returns: `[B, C, F // num_groups, T]`

**Mechanism:**
1. Divide batch into `num_groups` groups
2. For each group `g`, select samples `g, g+num_groups, g+2*num_groups, ...`
3. For each selected sample, keep frequencies `g, g+num_groups, g+2*num_groups, ...`
4. Concatenate all groups along batch dimension

**Example with num_groups=2, batch_size=4:**
- Group 0: Samples [0, 2] with frequencies [0, 2, 4, 6, ...]
- Group 1: Samples [1, 3] with frequencies [1, 3, 5, 7, ...]

This technique is crucial for training efficiency, especially for the sub-band model which processes local frequency neighborhoods.

**Sources:** [audio_zen/acoustics/feature.py:309-345]()

### Sub-sampling

Two sub-sampling functions handle fixed-length segment extraction:

**aligned_subsample()**

[audio_zen/acoustics/feature.py:124-149]() extracts aligned segments from two paired arrays (e.g., noisy and clean):

```python
data_a_sub, data_b_sub = aligned_subsample(data_a, data_b, sub_sample_length)
```

**Behavior:**
- If longer than `sub_sample_length`: randomly select a starting point
- If shorter: pad with zeros
- Both arrays use the same starting point for alignment

**subsample()**

[audio_zen/acoustics/feature.py:152-181]() extracts segments from a single one-dimensional array:

```python
data_sub = subsample(data, sub_sample_length, start_position=-1, return_start_position=False)
```

If `return_start_position=True`, also returns the starting index for reproducibility.

**Sources:** [audio_zen/acoustics/feature.py:124-181]()

### Overlap Concatenation

The `overlap_cat()` function [audio_zen/acoustics/feature.py:184-204]() concatenates a list of audio chunks with 50% overlap:

```python
concatenated = overlap_cat(chunk_list, dim=-1)
```

**Mechanism:**
1. Split each chunk into first half and last half
2. For the first chunk, append both halves
3. For subsequent chunks, average the overlapping region: `(prev_last_half + curr_first_half) / 2`
4. Append the current last half

This is useful for processing long audio files in chunks during inference while maintaining smooth transitions.

**Sources:** [audio_zen/acoustics/feature.py:184-204]()

## Augmentation Data Flow Diagram

```mermaid
graph TB
    subgraph "Input Spectrogram"
        Input["Input Tensor<br/>[B=8, C=1, F=257, T=100]"]
    end
    
    subgraph "batch_shuffle_frequency()"
        GenPerm["Generate Permutations<br/>torch.randperm(F)<br/>for each batch"]
        RepIndices["Replicate Indices<br/>[B, 1, F, 1]<br/>→ [B, C, F, T]"]
        Gather["torch.gather()<br/>dim=2<br/>shuffle frequency axis"]
        ShuffledOut["Shuffled Output<br/>[B, C, F, T]"]
    end
    
    subgraph "drop_band() num_groups=2"
        CheckBatch["Check batch_size > num_groups"]
        DropRemainder["Drop remainder freqs<br/>if F % num_groups != 0"]
        Group0["Group 0<br/>Samples [0,2,4,6]<br/>Freqs [0,2,4,...,256]"]
        Group1["Group 1<br/>Samples [1,3,5,7]<br/>Freqs [1,3,5,...,255]"]
        CatGroups["Concatenate Groups<br/>dim=0"]
        DroppedOut["Dropped Output<br/>[B=8, C=1, F=128, T=100]"]
    end
    
    subgraph "subsample()"
        CheckLen["Check length"]
        RandStart["Random start if needed<br/>np.random.randint()"]
        Extract["Extract segment<br/>data[start:start+len]"]
        Pad["Pad if too short<br/>np.pad()"]
        SubsampleOut["Subsampled Output<br/>Fixed length"]
    end
    
    Input --> GenPerm
    GenPerm --> RepIndices
    RepIndices --> Gather
    Gather --> ShuffledOut
    
    Input --> CheckBatch
    CheckBatch --> DropRemainder
    DropRemainder --> Group0
    DropRemainder --> Group1
    Group0 --> CatGroups
    Group1 --> CatGroups
    CatGroups --> DroppedOut
    
    Input --> CheckLen
    CheckLen --> RandStart
    RandStart --> Extract
    CheckLen --> Pad
    Extract --> SubsampleOut
    Pad --> SubsampleOut
```

**Sources:** [audio_zen/acoustics/feature.py:124-345]()

## Normalization Techniques

### Amplitude Normalization

The `norm_amplitude()` function [audio_zen/acoustics/feature.py:99-103]() normalizes audio amplitude to a specified scalar:

```python
normalized_audio, scalar = norm_amplitude(y, scalar=None, eps=1e-6)
```

**Behavior:**
- If `scalar` is not provided: `scalar = max(abs(y)) + eps`
- Returns: `y / scalar` and the `scalar` used

This ensures audio is in a consistent range, typically [-1, 1].

### dB FS Tailoring

The `tailor_dB_FS()` function [audio_zen/acoustics/feature.py:106-110]() adjusts audio to a target level in dB Full Scale:

```python
adjusted_audio, rms, scalar = tailor_dB_FS(y, target_dB_FS=-25, eps=1e-6)
```

**Computation:**
1. Calculate RMS: `rms = sqrt(mean(y^2))`
2. Compute scalar: `scalar = 10^(target_dB_FS/20) / (rms + eps)`
3. Scale audio: `y = y * scalar`

Returns the adjusted audio, original RMS, and the scalar applied. This is commonly used to normalize loudness before training or evaluation.

**Sources:** [audio_zen/acoustics/feature.py:99-110]()

### Channel-Wise Layer Normalization

The `ChannelWiseLayerNorm` class [audio_zen/acoustics/feature.py:348-364]() extends PyTorch's `nn.LayerNorm` for channel-wise normalization:

```python
norm_layer = ChannelWiseLayerNorm(normalized_shape)
output = norm_layer(x)  # x shape: [BS, N, K]
```

**Mechanism:**
1. Transpose input: `[BS, N, K]` → `[BS, K, N]`
2. Apply layer normalization across the last dimension
3. Transpose back: `[BS, K, N]` → `[BS, N, K]`

This is useful for normalizing across channels in multi-channel audio processing.

**Sources:** [audio_zen/acoustics/feature.py:348-364]()

## Audio Loading and Preprocessing

### Audio File Loading

The `load_wav()` function [audio_zen/acoustics/feature.py:117-121]() provides a flexible interface for loading audio files:

```python
audio = load_wav(file, sr=16000)
```

**Parameters:**
- `file`: String path or tuple `(metadata, audio_data)`
- `sr`: Target sample rate (default: 16000 Hz)

**Behavior:**
- If `file` is a tuple of length 2, assumes it's already loaded and returns the second element
- Otherwise, uses `librosa.load()` to load from disk with absolute path expansion

This design allows datasets to pre-load audio or load on-the-fly efficiently.

**Sources:** [audio_zen/acoustics/feature.py:117-121]()

### Clipping Detection

The `is_clipped()` function [audio_zen/acoustics/feature.py:113-114]() detects if audio contains clipped samples:

```python
clipped = is_clipped(y, clipping_threshold=0.999)
```

Returns `True` if any sample has `abs(y) > clipping_threshold`. This is used in dataset preprocessing to filter out poor-quality recordings.

**Sources:** [audio_zen/acoustics/feature.py:113-114]()

### Voice Activity Detection

The `activity_detector()` function [audio_zen/acoustics/feature.py:207-255]() computes the percentage of time the audio signal contains active speech:

```python
activity_percentage = activity_detector(
    audio, 
    fs=16000, 
    activity_threshold=0.13, 
    target_level=-25, 
    eps=1e-6
)
```

**Algorithm:**
1. Normalize audio to target dB FS level (-25 dB)
2. Divide audio into 50ms windows
3. For each window:
   - Compute frame RMS energy
   - Convert to energy probability using sigmoid: `1 / (1 + exp(-(a + b * frame_rms)))`
   - Apply exponential smoothing (attack/release coefficients)
4. Count frames where smoothed probability exceeds threshold
5. Return percentage of active frames

**Parameters:**
- `activity_threshold`: 0.13 (probability threshold for voice activity)
- `alpha_att`: 0.8 (attack coefficient for increasing energy)
- `alpha_rel`: 0.05 (release coefficient for decreasing energy)

This is used during dataset preprocessing to filter out mostly-silent audio files.

**Sources:** [audio_zen/acoustics/feature.py:207-255]()

## Audio Preprocessing Pipeline

```mermaid
graph TB
    subgraph "Audio File"
        AudioPath["Audio File Path<br/>or preloaded tuple"]
    end
    
    subgraph "load_wav()"
        CheckType["Check input type"]
        LoadLibrosa["librosa.load()<br/>sr=16000, mono=False"]
        ReturnPreloaded["Return preloaded data"]
        AudioData["Audio Waveform<br/>numpy array"]
    end
    
    subgraph "Quality Checks"
        ClipCheck["is_clipped()<br/>threshold=0.999"]
        ActivityCheck["activity_detector()<br/>threshold=0.13"]
        QualityPass{"Pass<br/>Quality?"}
    end
    
    subgraph "Normalization"
        TailorDB["tailor_dB_FS()<br/>target_level=-25"]
        NormAmp["norm_amplitude()<br/>scale to max=1"]
        Normalized["Normalized Audio"]
    end
    
    subgraph "Augmentation"
        Subsample["subsample()<br/>fixed length"]
        AlignedSub["aligned_subsample()<br/>paired data"]
        Augmented["Augmented Audio"]
    end
    
    AudioPath --> CheckType
    CheckType -->|"Tuple"| ReturnPreloaded
    CheckType -->|"String"| LoadLibrosa
    LoadLibrosa --> AudioData
    ReturnPreloaded --> AudioData
    
    AudioData --> ClipCheck
    AudioData --> ActivityCheck
    ClipCheck --> QualityPass
    ActivityCheck --> QualityPass
    
    QualityPass -->|"Yes"| TailorDB
    QualityPass -->|"No"| Reject["Reject File"]
    
    TailorDB --> NormAmp
    NormAmp --> Normalized
    
    Normalized --> Subsample
    Normalized --> AlignedSub
    Subsample --> Augmented
    AlignedSub --> Augmented
```

**Sources:** [audio_zen/acoustics/feature.py:99-255]()

## Acoustic Utilities

### Filterbank Operations

The [audio_zen/acoustics/filtebank.py]() module provides filterbank application and inversion operations:

**apply_filterbank()**

[audio_zen/acoustics/filtebank.py:4-25]() applies a filterbank (e.g., mel-scale) to a spectrogram:

```python
filtered_specgram = apply_filterbank(specgram, filterbank)
```

**Parameters:**
- `specgram`: `[..., F, T]` - input spectrogram with F frequency bins
- `filterbank`: `[F, N]` - filterbank matrix with N filters

**Returns:**
- `[..., N, T]` - filtered spectrogram with N filter outputs

**Computation:**
```
filtered_specgram = (specgram^T @ filterbank)^T
```

The function handles arbitrary batch dimensions by packing/unpacking.

**inverse_filterbank()**

[audio_zen/acoustics/filtebank.py:28-53]() performs approximate inversion of a filterbank:

```python
specgram = inverse_filterbank(filtered_specgram, filterbank)
```

**Parameters:**
- `filtered_specgram`: `[..., N, T]` - filtered spectrogram
- `filterbank`: `[F, N]` - filterbank matrix

**Returns:**
- `[..., F, T]` - reconstructed spectrogram

**Computation:**
```
specgram = filterbank @ filtered_specgram
```

This is used in Fast FullSubNet for mel-scale transformation and reconstruction.

**Sources:** [audio_zen/acoustics/filtebank.py:4-53]()

### PESQ Range Transformation

The `transform_pesq_range()` function [audio_zen/acoustics/utils.py:1-3]() converts PESQ scores to a normalized range:

```python
normalized_pesq = transform_pesq_range(pesq_score)
```

**Transformation:**
- Input range: [-0.5, 4.5] (PESQ metric range)
- Output range: [0, 1] (normalized)
- Formula: `(pesq_score + 0.5) / 5`

This normalization is useful for combining PESQ with other metrics or for display purposes.

**Sources:** [audio_zen/acoustics/utils.py:1-3]()

## Summary Table: Audio Processing Functions

| Function | Input | Output | Primary Use Case |
|----------|-------|--------|------------------|
| `stft()` | Waveform `[B, T]` | Mag, phase, real, imag `[B, F, T]` | Time-to-frequency conversion |
| `istft()` | Complex spectrogram `[B, F, T]` | Waveform `[B, T]` | Frequency-to-time reconstruction |
| `mag_phase()` | Complex tensor | Magnitude, phase | Quick extraction |
| `batch_shuffle_frequency()` | Spectrogram `[B, C, F, T]` | Shuffled `[B, C, F, T]` | Frequency augmentation |
| `drop_band()` | Spectrogram `[B, C, F, T]` | Dropped `[B, C, F//G, T]` | Training efficiency |
| `subsample()` | Waveform (1D) | Fixed-length waveform | Data sampling |
| `aligned_subsample()` | Paired waveforms | Aligned fixed-length pair | Paired data sampling |
| `overlap_cat()` | List of chunks | Concatenated waveform | Chunk-based inference |
| `norm_amplitude()` | Waveform | Normalized waveform + scalar | Amplitude normalization |
| `tailor_dB_FS()` | Waveform | Adjusted waveform + RMS + scalar | Loudness normalization |
| `is_clipped()` | Waveform | Boolean | Quality filtering |
| `activity_detector()` | Waveform | Activity percentage | Voice activity detection |
| `load_wav()` | File path | Waveform array | Audio loading |
| `apply_filterbank()` | Spectrogram `[..., F, T]` | Filtered `[..., N, T]` | Mel-scale transform |
| `inverse_filterbank()` | Filtered `[..., N, T]` | Spectrogram `[..., F, T]` | Mel-scale inversion |
| `transform_pesq_range()` | PESQ score | Normalized score [0, 1] | Metric normalization |

**Sources:** [audio_zen/acoustics/feature.py](), [audio_zen/acoustics/filtebank.py](), [audio_zen/acoustics/utils.py]()

---

