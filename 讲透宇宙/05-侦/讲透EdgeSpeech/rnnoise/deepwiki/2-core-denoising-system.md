<!-- source: DeepWiki mcp.deepwiki.com · repo xiph/rnnoise · page 2 Core Denoising System · fetched 2026-11-25 -->

# Core Denoising System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rnnoise.h](include/rnnoise.h)
- [src/denoise.c](src/denoise.c)
- [src/denoise.h](src/denoise.h)

</details>



The Core Denoising System is the central component of RNNoise that performs the actual noise suppression. This document describes the internal architecture, processing pipeline, and key components that enable RNNoise to remove background noise from audio signals while preserving speech quality. For a high-level overview of the entire library, see [RNNoise Overview](#1).

## System Architecture

The Core Denoising System implements an audio processing pipeline that combines traditional digital signal processing techniques with neural network-based noise estimation. It processes audio in fixed-size frames to achieve real-time operation with consistent latency.

```mermaid
flowchart TB
    subgraph "Client Application"
        app["Application Code"]
    end
    
    subgraph "RNNoise Public API"
        create["rnnoise_create()"]
        process["rnnoise_process_frame()"]
        destroy["rnnoise_destroy()"]
    end
    
    subgraph "Core Denoising System"
        denoise["DenoiseState Structure"]
        analysis["rnn_frame_analysis()"]
        features["rnn_compute_frame_features()"]
        neural["compute_rnn()"]
        filter["rnn_pitch_filter()"]
        synthesis["frame_synthesis()"]
    end
    
    app -->|"1. Initialize"| create
    create -->|"Creates"| denoise
    app -->|"2. Process Audio"| process
    process -->|"Accesses"| denoise
    process -->|"3.1 Analyze"| analysis
    process -->|"3.2 Extract"| features
    process -->|"3.3 Estimate"| neural
    process -->|"3.4 Apply"| filter
    process -->|"3.5 Synthesize"| synthesis
    app -->|"4. Cleanup"| destroy
    destroy -->|"Frees"| denoise
```

Sources: [include/rnnoise.h:51-94](), [src/denoise.c:68-88](), [src/denoise.c:311-325](), [src/denoise.c:457-504]()

### Key Components

The Core Denoising System consists of several interconnected components that work together to process audio frames:

```mermaid
classDiagram
    class DenoiseState {
        +RNNoise model
        +float analysis_mem[FRAME_SIZE]
        +float synthesis_mem[FRAME_SIZE]
        +float pitch_buf[PITCH_BUF_SIZE]
        +float last_gain
        +int last_period
        +float mem_hp_x[2]
        +float lastg[NB_BANDS]
        +RNNState rnn
        +kiss_fft_cpx delayed_X[FREQ_SIZE]
        +float delayed_Ex[NB_BANDS]
    }
    
    class AudioProcessing {
        +rnn_biquad()
        +apply_window()
        +forward_transform()
        +inverse_transform()
        +compute_band_energy()
        +interp_band_gain()
    }
    
    class PitchAnalysis {
        +rnn_pitch_downsample()
        +rnn_pitch_search()
        +rnn_remove_doubling()
        +rnn_pitch_filter()
    }
    
    class FeatureExtraction {
        +rnn_compute_frame_features()
        +dct()
    }
    
    class NeuralNetwork {
        +compute_rnn()
    }
    
    class FrameProcessing {
        +rnn_frame_analysis()
        +frame_synthesis()
    }
    
    DenoiseState --> AudioProcessing: uses
    DenoiseState --> PitchAnalysis: uses
    DenoiseState --> FeatureExtraction: uses
    DenoiseState --> NeuralNetwork: uses
    DenoiseState --> FrameProcessing: uses
    AudioProcessing --> FrameProcessing: supports
    PitchAnalysis --> FeatureExtraction: informs
    FeatureExtraction --> NeuralNetwork: feeds
    NeuralNetwork --> AudioProcessing: controls gain
```

Sources: [src/denoise.c:68-88](), [src/denoise.h:43-56]()

## Processing Pipeline

The core processing pipeline takes noisy audio input and transforms it through multiple stages to produce denoised output. Each frame of audio undergoes the following processing steps:

```mermaid
flowchart LR
    input["Input Frame
    (480 samples)"] --> hp["High-pass Filter
    rnn_biquad()"]
    
    hp --> analysis["Frame Analysis
    rnn_frame_analysis()"]
    
    analysis --> features["Feature Extraction
    rnn_compute_frame_features()"]
    
    features --> rnn["Neural Network
    compute_rnn()"]
    
    rnn --> gains["Gain Values
    (per frequency band)"]
    
    features --> pfilter["Pitch Filter
    rnn_pitch_filter()"]
    
    gains --> pfilter
    
    pfilter --> synthesis["Frame Synthesis
    frame_synthesis()"]
    
    synthesis --> output["Output Frame
    (480 samples)"]
    
    features --> vad["Voice Activity Detection
    (VAD probability)"]
    
    vad --> output
```

Sources: [src/denoise.c:457-504](), [src/denoise.h:31-35]()

### Frame Analysis

The frame analysis phase begins by buffering input samples and applying a window function to reduce spectral leakage. The windowed frame is then transformed to the frequency domain using FFT (Fast Fourier Transform), and energy is computed across frequency bands.

```mermaid
flowchart LR
    input["Input Frame"] --> buffer["Buffer with
    Previous Frame"]
    
    buffer --> window["Apply Window
    apply_window()"]
    
    window --> fft["FFT
    forward_transform()"]
    
    fft --> energy["Band Energy
    compute_band_energy()"]
```

Sources: [src/denoise.c:332-345](), [src/denoise.c:186-198](), [src/denoise.c:219-225](), [src/denoise.c:90-113]()

### Feature Extraction

Feature extraction computes various characteristics of the audio frame that help the neural network distinguish between speech and noise:

1. Pitch analysis to identify periodic components (speech)
2. Band correlation between current frame and pitch-shifted frame
3. Log energy per frequency band
4. Discrete Cosine Transform (DCT) of band features

```mermaid
flowchart TD
    frame["Frame Data"] --> pitch["Pitch Analysis
    rnn_pitch_search()
    rnn_remove_doubling()"]
    
    frame --> fft["FFT Analysis
    (X coefficients)"]
    
    pitch --> pfft["Pitch-shifted FFT
    (P coefficients)"]
    
    fft --> energy["Band Energy (Ex)
    compute_band_energy()"]
    
    pfft --> penergy["Pitch Energy (Ep)
    compute_band_energy()"]
    
    fft --> corr["Band Correlation (Exp)
    compute_band_corr()"]
    
    pfft --> corr
    
    energy --> log["Log Energy"]
    
    log --> dct["DCT
    dct()"]
    
    corr --> dct2["DCT
    dct()"]
    
    pitch --> index["Pitch Index"]
    
    dct --> features["Feature Vector"]
    dct2 --> features
    index --> features
```

Sources: [src/denoise.c:347-398](), [src/denoise.c:161-170]()

### Neural Network Processing

The extracted features are fed into a recurrent neural network that estimates gain values for each frequency band. These gains determine how much each frequency component should be attenuated to remove noise while preserving speech. The network also outputs a voice activity detection (VAD) probability.

For details on the neural network architecture, see [Neural Network Architecture](#3).

### Gain Application and Pitch Filtering

The system applies the estimated gains to the frequency coefficients and performs additional pitch-based filtering to preserve speech harmonics that might otherwise be attenuated:

```mermaid
flowchart LR
    X["Frequency Coefficients (X)"] --> filter["Pitch Filter
    rnn_pitch_filter()"]
    
    P["Pitch Coefficients (P)"] --> filter
    
    gains["Neural Network Gains"] --> filter
    
    band_corr["Band Correlation (Exp)"] --> filter
    
    filter --> X2["Enhanced Coefficients"]
    
    X2 --> norm["Normalize Energy"]
    
    norm --> Xfinal["Final Coefficients"]
```

Sources: [src/denoise.c:422-455](), [src/denoise.c:489-494]()

### Frame Synthesis

The final step transforms the processed frequency coefficients back to the time domain, applies a window function, and performs overlap-add with the previous frame to produce the denoised output:

```mermaid
flowchart LR
    freq["Processed Frequency
    Coefficients"] --> ifft["IFFT
    inverse_transform()"]
    
    ifft --> window["Apply Window
    apply_window()"]
    
    window --> overlap["Overlap-Add with
    Previous Frame"]
    
    overlap --> output["Denoised Output"]
    
    window --> store["Store for
    Next Frame"]
```

Sources: [src/denoise.c:400-407](), [src/denoise.c:200-217]()

## Key Parameters

The Core Denoising System uses several important parameters that define its behavior:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `FRAME_SIZE` | 480 | Number of samples processed in each frame (10ms at 48kHz) |
| `WINDOW_SIZE` | 960 | Size of analysis window (2x frame size for 50% overlap) |
| `FREQ_SIZE` | 481 | Number of frequency bins from FFT (FRAME_SIZE + 1) |
| `NB_BANDS` | 32 | Number of frequency bands for processing |
| `NB_FEATURES` | 65 | Number of features fed to neural network (2*NB_BANDS+1) |
| `PITCH_MIN_PERIOD` | 60 | Minimum pitch period (samples) |
| `PITCH_MAX_PERIOD` | 768 | Maximum pitch period (samples) |

Sources: [src/denoise.h:31-41]()

## Frequency Band Representation

The system divides the spectrum into 32 non-linear bands that approximate the human ear's frequency sensitivity:

```mermaid
graph LR
    subgraph "Frequency Bands (Hz)"
        direction TB
        low["0-100"] --- band1["100-200"] --- band2["200-300"] --- mid["..."] --- band30["9.9k-11.2k"] --- band31["11.2k-12.6k"] --- high["12.6k-20k"]
    end
```

The exact band edges (in bins) are defined in the `eband20ms` array [src/denoise.c:63-65]().

## DenoiseState Structure

The `DenoiseState` structure is the central component that maintains all state information needed between frames:

```mermaid
classDiagram
    class DenoiseState {
        +RNNoise model              %% Neural network model
        +float analysis_mem[480]    %% Buffer for input frame analysis
        +float synthesis_mem[480]   %% Buffer for output synthesis
        +float pitch_buf[1728]      %% Buffer for pitch analysis
        +float last_gain            %% Previous frame's gain
        +int last_period            %% Previous frame's pitch period
        +float mem_hp_x[2]          %% High-pass filter memory
        +float lastg[32]            %% Previous gains per band
        +RNNState rnn               %% RNN state between frames
        +kiss_fft_cpx delayed_X[481] %% Previous frame frequency data
        +kiss_fft_cpx delayed_P[481] %% Previous pitch frequency data
        +float delayed_Ex[32]       %% Previous band energies
        +float delayed_Ep[32]       %% Previous pitch band energies
        +float delayed_Exp[32]      %% Previous band correlations
    }
```

Sources: [src/denoise.c:68-88]()

## Public API

The Core Denoising System exposes the following public API functions:

| Function | Description |
|----------|-------------|
| `rnnoise_create(RNNModel *model)` | Creates a new DenoiseState instance with optional custom model |
| `rnnoise_destroy(DenoiseState *st)` | Frees a DenoiseState instance |
| `rnnoise_process_frame(DenoiseState *st, float *out, const float *in)` | Processes one frame of audio (480 samples) |
| `rnnoise_get_size()` | Returns the size of DenoiseState structure |
| `rnnoise_get_frame_size()` | Returns the frame size (480) |
| `rnnoise_model_from_file/filename/buffer()` | Loads a custom model |

Sources: [include/rnnoise.h:51-125](), [src/denoise.c:311-325](), [src/denoise.c:457-504]()

## Internal Functions

The following table summarizes key internal functions used in the Core Denoising System:

| Function | Description |
|----------|-------------|
| `rnn_frame_analysis()` | Performs windowing and FFT analysis of input frames |
| `rnn_compute_frame_features()` | Extracts features from audio frames |
| `compute_band_energy()` | Calculates energy in each frequency band |
| `compute_band_corr()` | Calculates correlation between current and pitch-shifted frame |
| `rnn_pitch_filter()` | Applies pitch-based filtering to enhance speech harmonics |
| `frame_synthesis()` | Transforms processed data back to time domain |
| `dct()` | Performs Discrete Cosine Transform on band features |
| `rnn_biquad()` | Implements a biquad filter (used for high-pass filtering) |

Sources: [src/denoise.c:332-345](), [src/denoise.c:347-398](), [src/denoise.c:422-455](), [src/denoise.c:400-407](), [src/denoise.c:161-170](), [src/denoise.c:409-419]()

## Summary

The Core Denoising System of RNNoise combines traditional DSP techniques with neural network-based noise estimation to effectively remove background noise from speech signals. It processes audio in fixed-size frames, analyzes the spectral content, extracts features, uses a neural network to estimate optimal gains, and reconstructs denoised audio with additional speech enhancement through pitch filtering.

For more details on specific aspects of the system, see:
- [Frame Processing Pipeline](#2.1) for a detailed explanation of each processing step
- [Voice Activity Detection](#2.2) for information about speech detection capabilities
- [Neural Network Architecture](#3) for details on the RNN model used for noise estimation

---

