# Page: RNNoise Overview

# RNNoise Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [README](README)
- [include/rnnoise.h](include/rnnoise.h)
- [model_version](model_version)

</details>



## Purpose and Scope

This document provides an introduction to RNNoise, a noise suppression library based on a recurrent neural network (RNN). It covers the library's purpose, high-level architecture, capabilities, and key components. For detailed installation instructions, see [Installation and Quick Start](#1.1). For in-depth information about the core denoising algorithm, refer to [Core Denoising System](#2).

Sources: [README:1-7]()

## What is RNNoise?

RNNoise is an open-source library that provides high-quality noise suppression for speech signals. It combines traditional digital signal processing techniques with deep learning to achieve real-time noise reduction while preserving speech quality. The algorithm is described in the academic paper:

> J.-M. Valin, A Hybrid DSP/Deep Learning Approach to Real-Time Full-Band Speech Enhancement, Proceedings of IEEE Multimedia Signal Processing (MMSP) Workshop, 2018.

The library processes audio frame-by-frame, outputting denoised audio and also providing voice activity detection (VAD) probabilities to indicate the likelihood of speech presence in each frame.

Sources: [README:1-7](), [README:93-94]()

## High-Level Architecture

RNNoise employs a hybrid architecture that combines classical signal processing with neural networks. Below is a high-level architecture diagram of the system:

```mermaid
graph TD
    subgraph "User Applications"
        App["Client Applications"]
    end
    
    subgraph "Core Library"
        DenoiseLib["RNNoise Library"]
        DenoiseState["DenoiseState"]
        RNNModel["Neural Network Model"]
        DSP["Signal Processing<br>(FFT, Pitch, LPC)"]
    end
    
    App -->|"API Calls"| DenoiseLib
    DenoiseLib -->|"Creates"| DenoiseState
    DenoiseState -->|"Uses"| RNNModel
    DenoiseState -->|"Uses"| DSP
    
    subgraph "API Entry Points"
        API1["rnnoise_create()"]
        API2["rnnoise_process_frame()"]
        API3["rnnoise_destroy()"]
        API4["rnnoise_model_from_file()"]
    end
    
    API1 --> DenoiseLib
    API2 --> DenoiseLib
    API3 --> DenoiseLib
    API4 --> RNNModel
```

The architecture consists of:
- **Core Library**: The main processing components including the DenoiseState and neural network model
- **User Applications**: External programs that integrate RNNoise
- **API**: Public functions for creating states, processing frames, and loading models

Sources: [README:1-32](), [include/rnnoise.h:51-125]()

## Audio Processing Pipeline

RNNoise processes audio in frames of a fixed size (typically 480 samples at 48kHz sampling rate). The following diagram illustrates the data flow through the system:

```mermaid
flowchart LR
    A["Noisy Audio<br>Input Frame"] --> B["Frame<br>Analysis"]
    B --> C["Feature<br>Extraction"]
    C --> D["RNN<br>Processing"]
    D --> E["Gain<br>Application"]
    E --> F["Frame<br>Synthesis"]
    F --> G["Denoised Audio<br>Output Frame"]
    
    D --> VAD["Voice Activity<br>Detection"]
    VAD --> H["VAD Probability<br>(0.0-1.0)"]
```

Each stage of the pipeline serves a specific purpose:
1. **Frame Analysis**: Converts time-domain audio to frequency domain using FFT
2. **Feature Extraction**: Computes audio features for neural network processing
3. **RNN Processing**: Uses the neural network to estimate noise components
4. **Gain Application**: Applies calculated gains to suppress noise
5. **Frame Synthesis**: Converts back to time-domain using inverse FFT
6. **Voice Activity Detection**: Determines probability of speech presence

Sources: [README:93-94](), [include/rnnoise.h:89-94]()

## Core Components

The following class diagram shows the main components of RNNoise and their relationships:

```mermaid
classDiagram
    class DenoiseState {
        "Private implementation details"
        "Maintains processing state"
    }
    
    class RNNModel {
        "Neural network weights"
        "Model configuration"
    }
    
    class RNNoise_API {
        +rnnoise_create(RNNModel* model)
        +rnnoise_destroy(DenoiseState* st)
        +rnnoise_process_frame(DenoiseState* st, float* out, const float* in)
        +rnnoise_model_from_file(FILE* f)
        +rnnoise_model_from_filename(const char* filename)
        +rnnoise_model_free(RNNModel* model)
    }
    
    RNNoise_API --> DenoiseState : "creates/manages"
    RNNoise_API --> RNNModel : "loads/frees"
    DenoiseState --> RNNModel : "uses"
```

The core components are:
- **DenoiseState**: Maintains the state information for processing audio frames
- **RNNModel**: Represents the neural network weights and configuration
- **API Functions**: Public interface for applications to interact with RNNoise

Sources: [include/rnnoise.h:51-125]()

## Integration Workflow

The following sequence diagram illustrates how an application would typically integrate with RNNoise:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant RNNoise as "RNNoise Library"
    
    Note over App,RNNoise: Initialization
    App->>RNNoise: rnnoise_create(model)
    RNNoise-->>App: DenoiseState* st
    
    Note over App,RNNoise: Processing Loop
    loop For each audio frame
        App->>App: Fill input buffer
        App->>RNNoise: rnnoise_process_frame(st, out, in)
        RNNoise-->>App: VAD probability
        App->>App: Use denoised audio in out buffer
    end
    
    Note over App,RNNoise: Cleanup
    App->>RNNoise: rnnoise_destroy(st)
    
    opt If using custom model
        App->>RNNoise: rnnoise_model_free(model)
    end
```

The integration workflow consists of three main phases:
1. **Initialization**: Create a DenoiseState with an optional custom model
2. **Processing**: Process audio frames in a loop
3. **Cleanup**: Destroy the DenoiseState and free custom models if used

Sources: [include/rnnoise.h:70-125]()

## Key Features

### Frame-Based Processing
RNNoise processes audio in fixed-size frames (480 samples), making it suitable for real-time applications. The frame size can be queried using `rnnoise_get_frame_size()`.

### Voice Activity Detection
In addition to noise suppression, RNNoise provides voice activity detection capabilities, returning a probability value (0.0-1.0) that indicates the likelihood of speech presence in each frame.

### Model Loading Options
RNNoise supports both:
1. A built-in default model
2. Custom models loaded at runtime from files or memory buffers

### Optimized Implementation
The library includes optimizations for specific CPU architectures (AVX2/SSE4.1) for improved performance on supported platforms.

Sources: [README:19-21](), [README:107-125](), [include/rnnoise.h:59-62](), [include/rnnoise.h:95-125]()

## License

RNNoise is released under a BSD-style license, allowing for both open-source and commercial use with minimal restrictions.

Sources: [COPYING:1-32]()

## Related Pages

- [Installation and Quick Start](#1.1): Setting up RNNoise and basic usage examples
- [Core Denoising System](#2): Detailed information about the noise suppression algorithm
- [Neural Network Architecture](#3): Information about the RNN design and implementation
- [Training Pipeline](#4): Overview of the process for training custom models
- [Library API Reference](#5): Comprehensive API documentation

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [README](README)
- [autogen.sh](autogen.sh)
- [download_model.sh](download_model.sh)
- [examples/rnnoise_demo.c](examples/rnnoise_demo.c)

</details>



This page provides step-by-step instructions for installing RNNoise and getting started with basic usage. It covers compilation, library setup, and demonstrates how to quickly integrate noise suppression capabilities into your application. For a general overview of RNNoise, see [RNNoise Overview](#1).

## System Requirements

Before installing RNNoise, ensure your system meets the following requirements:

- C compiler (GCC or Clang recommended)
- Autoconf, automake, and libtool for building from source
- CPU with AVX2 or SSE4.1 support (recommended but not required)
- 48 kHz, 16-bit mono PCM audio for processing

Sources: [README:18-21]()

## Installation

### Getting the Source Code

You can obtain RNNoise from the official repository:

```bash
git clone https://github.com/xiph/rnnoise.git
cd rnnoise
```

### Compilation

RNNoise uses a standard autotools build system. To compile the library:

```bash
./autogen.sh
./configure
make
```

Optionally, install the library system-wide:

```bash
make install
```

Sources: [README:11-17](), [autogen.sh:1-13]()

### Optimization Options

For better performance, it's recommended to enable CPU-specific optimizations:

1. Set architecture-specific flags:
   ```bash
   ./configure CFLAGS="-march=native"
   ```

2. Or enable runtime CPU detection:
   ```bash
   ./configure --enable-x86-rtcd
   ```

The second option allows RNNoise to use AVX2 or SSE4.1 optimizations when available, while still maintaining compatibility with older CPUs.

Sources: [README:18-21]()

### Model Download

When you run `./autogen.sh`, it automatically downloads the pre-trained model files needed by RNNoise. This is handled by the `download_model.sh` script, which fetches the model from Xiph.Org servers and verifies its integrity.

```mermaid
flowchart TD
    A["Run ./autogen.sh"] --> B["download_model.sh"]
    B --> C["Download model from media.xiph.org"]
    C --> D["Verify checksum"]
    D --> E["Extract model files"]
    E --> F["Continue with build process"]
```

Sources: [README:21-23](), [download_model.sh:1-31](), [autogen.sh:8]()

## Basic API Usage

The RNNoise API is designed to be simple and straightforward. Here's the sequence of operations for using RNNoise in your application:

```mermaid
sequenceDiagram
    participant App as Application
    participant RNNoise as RNNoise Library
    
    App->>RNNoise: rnnoise_create(model)
    RNNoise-->>App: DenoiseState*
    
    loop For each audio frame
        App->>RNNoise: rnnoise_process_frame(st, out, in)
        RNNoise-->>App: VAD probability
    end
    
    App->>RNNoise: rnnoise_destroy(st)
```

### Key API Functions

| Function | Description |
|----------|-------------|
| `rnnoise_create(RNNModel *model)` | Creates a new denoising state with optional custom model |
| `rnnoise_process_frame(DenoiseState *st, float *out, const float *in)` | Processes one frame of audio (480 samples) |
| `rnnoise_destroy(DenoiseState *st)` | Frees resources associated with the denoising state |
| `rnnoise_model_from_file(FILE *f)` | Loads a model from a file |
| `rnnoise_model_free(RNNModel *model)` | Frees resources associated with the model |

Sources: [examples/rnnoise_demo.c:33-69]()

## Command-Line Demo Tool

RNNoise includes a simple command-line demo tool that demonstrates how to use the library. This tool processes raw 16-bit PCM audio files sampled at 48 kHz.

### Usage

```bash
./examples/rnnoise_demo <noisy_speech.pcm> <output_denoised.pcm>
```

**Note:** The input and output files are in raw PCM format (not WAV).

### Input Requirements

- 16-bit PCM format (machine endian)
- Mono channel
- 48 kHz sampling rate
- No headers (raw audio data)

Sources: [README:25-32](), [examples/rnnoise_demo.c:33-69]()

## Code Example: Basic Audio Processing

Here's a minimal example showing how to use RNNoise to process audio frames:

```c
#include "rnnoise.h"

#define FRAME_SIZE 480  // 10ms at 48kHz

int main() {
    // Create a new denoising state
    DenoiseState *st = rnnoise_create(NULL);
    
    // Process frames in a loop
    while (more_frames_available()) {
        float input[FRAME_SIZE];
        float output[FRAME_SIZE];
        
        // Fill input buffer with audio samples
        get_next_audio_frame(input);
        
        // Process the frame
        float vad_probability = rnnoise_process_frame(st, output, input);
        
        // Use output buffer and VAD probability as needed
        use_processed_audio(output, vad_probability);
    }
    
    // Clean up
    rnnoise_destroy(st);
    return 0;
}
```

Sources: [examples/rnnoise_demo.c:33-69]()

## Frame Processing Workflow

The following diagram illustrates how audio frames flow through the RNNoise processing pipeline:

```mermaid
flowchart LR
    A["Noisy Audio Input (480 samples)"] --> B["Convert to float"]
    B --> C["rnnoise_process_frame()"]
    C --> D["Frame Analysis"]
    D --> E["Feature Extraction"]
    E --> F["Neural Network Processing"]
    F --> G["Gain Application"]
    G --> H["Frame Synthesis"]
    H --> I["Convert to short"]
    I --> J["Denoised Audio Output"]
    F --> K["VAD Probability (return value)"]
```

The frame size used by RNNoise is 480 samples, which corresponds to 10ms of audio at 48kHz sampling rate. Each frame is processed independently, though the library maintains internal state between frames to ensure smooth transitions.

Sources: [examples/rnnoise_demo.c:33-69]()

## Using Custom Models

RNNoise supports loading custom models at runtime, which allows for specialized noise suppression in different environments or for different types of noise.

### Building with Model Loading Support

To build RNNoise with support for loading models at runtime (without embedding the default model):

```bash
./configure CFLAGS="-DUSE_WEIGHTS_FILE"
make
```

### Loading a Model at Runtime

```c
#include "rnnoise.h"

int main() {
    // Load model from file
    FILE *model_file = fopen("weights_blob.bin", "rb");
    RNNModel *model = rnnoise_model_from_file(model_file);
    
    // Create denoising state with the loaded model
    DenoiseState *st = rnnoise_create(model);
    
    // Process audio frames...
    
    // Clean up
    rnnoise_destroy(st);
    rnnoise_model_free(model);
    fclose(model_file);
    
    return 0;
}
```

### Creating Model Files

To export a model to a binary file:

1. Build RNNoise with your desired model
2. Run the `dump_weights_blob` executable to generate a weights_blob.bin file

Sources: [README:107-125](), [examples/rnnoise_demo.c:39-44](), [examples/rnnoise_demo.c:65-67]()

## Integration with Applications

The following diagram illustrates how RNNoise can be integrated into a real-time audio processing application:

```mermaid
flowchart TB
    subgraph "Audio Capture"
        A["Microphone Input"]
        B["Audio Driver"]
        C["Audio Buffer (10ms chunks)"]
    end
    
    subgraph "RNNoise Processing"
        D["DenoiseState"]
        E["rnnoise_process_frame()"]
        F["VAD Detection"]
    end
    
    subgraph "Audio Output"
        G["Processed Audio Buffer"]
        H["Audio Playback/Transmission"]
    end
    
    A --> B
    B --> C
    C --> E
    D --> E
    E --> F
    E --> G
    G --> H
```

### Integration Patterns

For streaming audio applications:

1. **Real-time processing**: Process audio in 10ms chunks (480 samples) as they arrive.
2. **Voice activity detection**: Use the returned VAD probability to determine if speech is present.
3. **Buffering**: If your system uses different buffer sizes, you'll need to adapt by processing multiple frames or splitting frames.

Sources: [examples/rnnoise_demo.c:33-69]()

## Troubleshooting

### Common Issues

1. **Compilation errors**: Ensure you have the required build tools installed (autoconf, automake, libtool).
2. **Performance issues**: Enable AVX2/SSE4.1 optimizations for better performance.
3. **Audio quality issues**: Ensure your audio is properly formatted (48kHz, 16-bit, mono PCM).
4. **Model download failures**: Check your internet connection or manually download the model file from the URL in download_model.sh.

### License Information

RNNoise is distributed under the BSD license, which allows for both open-source and commercial use with minimal restrictions.

Sources: [COPYING:1-32]()

## Additional Resources

For more detailed information on the RNNoise system:

- [Core Denoising System](#2) - Detailed explanation of the noise suppression algorithm
- [Frame Processing Pipeline](#2.1) - In-depth look at how audio frames are processed
- [Neural Network Architecture](#3) - Details about the neural network design
- [Library API Reference](#5) - Comprehensive API documentation

---

# Page: Core Denoising System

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

# Page: Frame Processing Pipeline

# Frame Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/rir_deconv.py](scripts/rir_deconv.py)
- [scripts/sweep.py](scripts/sweep.py)
- [src/celt_lpc.c](src/celt_lpc.c)
- [src/celt_lpc.h](src/celt_lpc.h)
- [src/denoise.c](src/denoise.c)
- [src/kiss_fft.c](src/kiss_fft.c)
- [src/kiss_fft.h](src/kiss_fft.h)
- [src/pitch.c](src/pitch.c)
- [src/pitch.h](src/pitch.h)

</details>



This document details the audio frame processing pipeline in RNNoise, which transforms noisy audio input into denoised output through a series of signal processing and machine learning operations. For information about Voice Activity Detection which is a byproduct of this pipeline, see [Voice Activity Detection](#2.2).

## Overview

The frame processing pipeline is the core algorithm of RNNoise. It processes audio in fixed-size frames (480 samples per frame, equivalent to 10ms at 48kHz sampling rate) and applies several transformations to suppress noise while preserving speech content.

```mermaid
flowchart LR
    Input["Noisy Audio Frame"]
    HPF["High-pass Filter"]
    FFT["FFT Analysis"]
    Feature["Feature Extraction"]
    RNN["RNN Processing"]
    Gain["Gain Application"]
    PitchFilter["Pitch-based Filtering"]
    IFFT["Inverse FFT"]
    Output["Denoised Audio Frame"]
    
    Input --> HPF --> FFT --> Feature --> RNN
    RNN --> Gain --> PitchFilter --> IFFT --> Output
    
    RNN --> VAD["Voice Activity Detection Score"]
```

Sources: [src/denoise.c:457-504]()

## Key Components

The pipeline consists of several key components that work together to analyze and process audio frames:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| High-pass Filter | Remove DC offset and very low frequencies | `rnn_biquad` |
| FFT Analysis | Transform audio to frequency domain | `rnn_frame_analysis`, `forward_transform` |
| Feature Extraction | Extract acoustic features for the neural network | `rnn_compute_frame_features` |
| RNN Processing | Estimate optimal gains for noise reduction | `compute_rnn` |
| Pitch Analysis | Detect and utilize pitch information | `rnn_pitch_search`, `rnn_remove_doubling` |
| Gain Application | Apply estimated gains to frequency bands | (In `rnnoise_process_frame`) |
| Synthesis | Transform processed audio back to time domain | `frame_synthesis`, `inverse_transform` |

Sources: [src/denoise.c:409-419](), [src/denoise.c:332-345](), [src/denoise.c:347-398](), [src/denoise.c:400-407]()

## Pipeline Flow in Detail

### 1. Frame Input and High-pass Filtering

Each audio frame undergoes initial preprocessing through a high-pass filter to remove DC offset and very low frequencies that are typically not relevant for speech but may contain unwanted noise.

```mermaid
flowchart LR
    Input["Input Frame (480 samples)"]
    HPF["High-pass Filter (rnn_biquad)"]
    State["DenoiseState::mem_hp_x"]
    
    Input --> HPF
    State -- "Filter State" --> HPF
    HPF -- "Update State" --> State
    HPF --> Filtered["Filtered Frame"]
```

The biquad filter has the following characteristics:
- Filter coefficients: a = [-1.99599, 0.99600], b = [-2, 1]
- This creates a high-pass filter with a cutoff around 50 Hz

Sources: [src/denoise.c:409-419](), [src/denoise.c:471]()

### 2. Frame Analysis

The filtered frame is transformed into the frequency domain using FFT (Fast Fourier Transform) for spectral analysis.

```mermaid
flowchart LR
    Filtered["Filtered Frame"]
    Window["Apply Window Function"]
    FFT["Forward FFT Transform"]
    BandEnergy["Compute Band Energy"]
    
    Filtered --> Window --> FFT --> BandEnergy
    BandEnergy --> SpecFrame["Spectral Representation"]
```

Key details:
- The frame is first windowed using a half-window function to reduce spectral leakage
- The FFT size is 960 (WINDOW_SIZE), with 480 complex frequency bins (FREQ_SIZE)
- Energy is computed for 22 critical bands (NB_BANDS) based on ERB (Equivalent Rectangular Bandwidth) scale

Sources: [src/denoise.c:332-345](), [src/denoise.c:186-198](), [src/denoise.c:90-113](), [src/denoise.c:63-65]()

### 3. Feature Extraction

The spectral representation is used to extract features for the neural network:

```mermaid
flowchart LR
    SpecFrame["Spectral Frame"]
    PitchAnalysis["Pitch Analysis"]
    BandCorr["Band Correlation"]
    DCT["Discrete Cosine Transform"]
    Features["Feature Vector"]
    
    SpecFrame --> PitchAnalysis
    SpecFrame --> BandCorr
    SpecFrame --> LogEnergy["Log Band Energy"]
    LogEnergy --> DCT
    BandCorr --> DCT
    PitchAnalysis --> Features
    DCT --> Features
```

Feature extraction includes:
- Pitch analysis to detect fundamental frequency
- Band energy correlation between current frame and pitched frame
- DCT of log band energies to decorrelate spectral features
- The final feature vector has 42 components (NB_FEATURES)

Sources: [src/denoise.c:347-398](), [src/pitch.c:281-385](), [src/pitch.c:423-528](), [src/denoise.c:160-170]()

### 4. RNN Processing

The extracted features are processed through the recurrent neural network to estimate optimal gains for each frequency band:

```mermaid
flowchart LR
    Features["Feature Vector (42 values)"]
    RNN["RNN (compute_rnn)"]
    subgraph "RNN Architecture"
        Conv["Convolutional Layers"]
        GRU["GRU Layers"]
        Dense["Dense Layer"]
    end
    
    Features --> RNN
    RNN --> GainValues["Band Gain Values"]
    RNN --> VADProb["VAD Probability"]
    
    Conv --> GRU --> Dense
```

The RNN:
- Takes the 42-dimensional feature vector as input
- Processes through convolutional and GRU (Gated Recurrent Unit) layers
- Outputs gain values for 22 frequency bands and a VAD probability
- State is maintained across frames in the `RNNState` structure

Sources: [src/denoise.c:476](), [src/denoise.c:82]()

### 5. Gain Application and Pitch Filtering

The estimated gain values are applied to the frequency bands, with additional pitch-based filtering to enhance speech components:

```mermaid
flowchart TD
    GainValues["Band Gain Values"]
    BandInterp["Band Gain Interpolation"]
    FreqGains["Frequency-domain Gains"]
    PitchFilter["Pitch Filter"]
    
    GainValues --> BandInterp --> FreqGains
    FreqGains -- "Apply to Delayed X" --> ProcessedSpec["Processed Spectral Frame"]
    
    DelayedX["Delayed X (Previous Frame)"]
    DelayedP["Delayed P (Pitch Frame)"]
    DelayedEx["Delayed Band Energy"]
    DelayedEp["Delayed Pitch Energy"]
    DelayedExp["Delayed Correlation"]
    
    DelayedX --> PitchFilter
    DelayedP --> PitchFilter
    DelayedEx --> PitchFilter
    DelayedEp --> PitchFilter
    DelayedExp --> PitchFilter
    GainValues --> PitchFilter
    
    PitchFilter --> ProcessedSpec
```

Key aspects:
- Band gains are interpolated to get per-frequency-bin gains
- A temporal smoothing is applied to gains to avoid artifacts
- Pitch filtering enhances harmonic components of speech

Sources: [src/denoise.c:478-494](), [src/denoise.c:140-154](), [src/denoise.c:422-455]()

### 6. Frame Synthesis

Finally, the processed spectral frame is transformed back to the time domain:

```mermaid
flowchart LR
    ProcessedSpec["Processed Spectral Frame"]
    IFFT["Inverse FFT"]
    Window["Apply Window"]
    OLA["Overlap-Add with Previous Frame"]
    
    ProcessedSpec --> IFFT --> Window --> OLA --> Output["Denoised Output Frame"]
    
    SynthMem["Synthesis Memory"] -- "Previous Frame Tail" --> OLA
    Window -- "Store Frame Tail" --> SynthMem
```

The synthesis process:
- Performs an inverse FFT to convert from frequency to time domain
- Applies the same window function used in analysis
- Uses overlap-add with the previous frame to ensure smooth transitions
- Stores the second half of the current frame for overlap with the next frame

Sources: [src/denoise.c:400-407](), [src/denoise.c:200-217](), [src/denoise.c:219-225]()

## Complete System Architecture

The following diagram shows how the components of the `DenoiseState` structure relate to the frame processing pipeline:

```mermaid
classDiagram
    class DenoiseState {
        +float analysis_mem[FRAME_SIZE]
        +float synthesis_mem[FRAME_SIZE]
        +float pitch_buf[PITCH_BUF_SIZE]
        +float mem_hp_x[2]
        +float lastg[NB_BANDS]
        +RNNState rnn
        +kiss_fft_cpx delayed_X[FREQ_SIZE]
        +kiss_fft_cpx delayed_P[FREQ_SIZE]
        +float delayed_Ex[NB_BANDS]
        +float delayed_Ep[NB_BANDS]
        +float delayed_Exp[NB_BANDS]
    }
    
    class RNNState {
        +float conv1_state[]
        +float conv2_state[]
        +float gru1_state[]
        +float gru2_state[]
        +float gru3_state[]
    }
    
    class FrameProcessingPipeline {
        +rnnoise_process_frame()
        +rnn_biquad()
        +rnn_compute_frame_features()
        +rnn_frame_analysis()
        +rnn_pitch_filter()
        +frame_synthesis()
    }
    
    FrameProcessingPipeline --> DenoiseState : "operates on"
    DenoiseState --> RNNState : "contains"
```

Sources: [src/denoise.c:68-87](), [src/denoise.c:457-504]()

## API Usage

The frame processing pipeline is accessed through the `rnnoise_process_frame` function:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "RNNoise API"
    participant Pipeline as "Frame Processing Pipeline"
    
    App->>API: rnnoise_create()
    API-->>App: DenoiseState*
    
    loop For each frame
        App->>API: rnnoise_process_frame(st, out, in)
        API->>Pipeline: Process frame through pipeline
        Pipeline-->>API: VAD probability
        API-->>App: VAD probability (0.0 to 1.0)
    end
    
    App->>API: rnnoise_destroy()
```

Usage example:
```c
DenoiseState *st = rnnoise_create(NULL);
float in_frame[FRAME_SIZE];  // 480 samples
float out_frame[FRAME_SIZE];
 
// Populate in_frame with audio samples
float vad_prob = rnnoise_process_frame(st, out_frame, in_frame);
 
// out_frame now contains the denoised audio
// vad_prob contains voice activity probability (0.0 to 1.0)
 
rnnoise_destroy(st);
```

Sources: [src/denoise.c:457-504](), [src/denoise.c:311-325]()

## Memory Management and State

The pipeline maintains several state buffers for cross-frame continuity:

1. **Analysis Memory**: Stores the previous frame for windowing overlap in analysis
2. **Synthesis Memory**: Stores the second half of the output frame for overlap-add in synthesis
3. **Pitch Buffer**: Maintains history for pitch analysis
4. **High-pass Filter State**: Maintains filter state between frames
5. **Delayed Spectral Data**: Stores the previous frame's spectral data for processing
6. **RNN State**: Maintains state for the recurrent neural network

This state management ensures smooth processing across frame boundaries and enables the neural network to leverage temporal context.

Sources: [src/denoise.c:68-87](), [src/denoise.c:498-502]()

## Performance Considerations

The frame processing pipeline is designed for efficient real-time processing:

- Fixed frame size (480 samples) provides consistent latency
- FFT operations are optimized using the KISS FFT library
- Processing operates directly on overlapping frames to minimize memory usage
- The pipeline introduces exactly one frame (10ms) of algorithmic latency

Sources: [src/denoise.c:457-504](), [src/kiss_fft.c:518-564]()

---

# Page: Voice Activity Detection

# Voice Activity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/denoise.c](src/denoise.c)
- [src/rnn.c](src/rnn.c)
- [src/rnn.h](src/rnn.h)

</details>



This document describes the Voice Activity Detection (VAD) component of the RNNoise library. VAD is a critical subsystem that determines whether speech is present in the current audio frame, which enables more effective noise suppression and can be used by applications for additional audio processing decisions.

## Overview

Voice Activity Detection in RNNoise serves as both an internal mechanism for guiding noise suppression and an externally accessible feature for client applications. The VAD subsystem provides a probability estimate (between 0 and 1) that indicates the likelihood of speech being present in the current audio frame.

```mermaid
flowchart TD
    subgraph "VAD in RNNoise System"
        AudioInput["Audio Input Frame"] --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> NeuralNetwork["Neural Network Processing"]
        NeuralNetwork --> VADOutput["VAD Probability (0-1)"]
        NeuralNetwork --> GainFactors["Gain Factors for Denoising"]
        
        VADOutput --> |"Used internally for\nnoise suppression"| GainApplication["Gain Application"]
        VADOutput --> |"Returned to\napplication"| ClientApp["Client Application"]
        
        GainFactors --> GainApplication
        GainApplication --> DenoisedOutput["Denoised Audio Output"]
    end
```

Sources: [src/denoise.c:457-504](), [src/rnn.c:44-60]()

## Implementation Details

The VAD system in RNNoise is implemented using the same recurrent neural network architecture that computes the gain factors for noise suppression. This unified approach allows the system to leverage shared audio features and neural network computations for both tasks.

### Feature Extraction

Before VAD computation can occur, the system extracts a set of audio features from the input frame:

```mermaid
flowchart LR
    subgraph "Feature Extraction Pipeline"
        AudioFrame["Raw Audio Frame"] --> HighPassFilter["High-pass Filter"]
        HighPassFilter --> FFT["Fast Fourier Transform"]
        FFT --> BandEnergy["Band Energy Calculation"]
        BandEnergy --> DCT["Discrete Cosine Transform"]
        FFT --> PitchAnalysis["Pitch Analysis"]
        
        BandEnergy --> LogTransform["Log Transform"]
        
        LogTransform --> FeatureVector["Feature Vector\n(42 dimensions)"]
        DCT --> FeatureVector
        PitchAnalysis --> FeatureVector
    end
```

Sources: [src/denoise.c:332-398]()

The feature extraction process creates a 42-dimensional feature vector that serves as input to the neural network. These features include spectral characteristics and pitch information that help discriminate between speech and non-speech frames.

### Neural Network Processing

The VAD probability is computed by a dedicated output layer in the neural network:

```mermaid
classDiagram
    class RNNStructure {
        +compute_rnn()
    }
    
    class ConvolutionalLayers {
        conv1: "Conv1D layer"
        conv2: "Conv1D layer"
    }
    
    class RecurrentLayers {
        gru1: "GRU layer"
        gru2: "GRU layer"
        gru3: "GRU layer"
    }
    
    class OutputLayers {
        dense_out: "For gain estimation"
        vad_dense: "For VAD probability"
    }
    
    RNNStructure --> ConvolutionalLayers
    RNNStructure --> RecurrentLayers
    RNNStructure --> OutputLayers
```

Sources: [src/rnn.c:44-60](), [src/rnn.h:40-47]()

The neural network architecture consists of:
1. Two convolutional layers (conv1, conv2)
2. Three gated recurrent unit (GRU) layers
3. Two output dense layers:
   - One for gain estimation (noise suppression)
   - One specifically for VAD with sigmoid activation

The VAD output layer produces a single value between 0 and 1, representing the probability of speech presence in the current frame.

## VAD in the Processing Pipeline

Voice activity detection is integrated into the main processing pipeline of RNNoise:

```mermaid
sequenceDiagram
    participant App as Application
    participant Process as rnnoise_process_frame
    participant Features as rnn_compute_frame_features
    participant NeuralNet as compute_rnn
    
    App->>Process: Input audio frame
    Process->>Process: High-pass filter
    Process->>Features: Extract features
    
    alt Frame is not silent
        Features->>NeuralNet: Process features
        NeuralNet-->>Process: VAD probability & gain factors
        Process->>Process: Apply noise suppression
    else Frame is silent
        Note over Process: VAD probability = 0
    end
    
    Process->>Process: Frame synthesis
    Process-->>App: Denoised frame & VAD probability
```

Sources: [src/denoise.c:457-504](), [src/denoise.c:347-398]()

The key steps in the pipeline are:
1. Audio frame is high-pass filtered
2. Features are extracted from the frame
3. If the frame is not classified as silent:
   - Neural network computes both VAD probability and gain factors
   - Noise suppression is applied based on these outputs
4. The denoised frame is synthesized and returned along with the VAD probability

The VAD probability is computed in `compute_rnn()` and returned as a float value from `rnnoise_process_frame()`.

## Using VAD in Applications

Accessing the VAD probability is straightforward for client applications using the RNNoise library:

```mermaid
flowchart TD
    subgraph "Application Integration"
        AppInitialize["App: Initialize RNNoise\nrnnoise_create()"] --> ProcessLoop
        
        subgraph ProcessLoop["Audio Processing Loop"]
            GetAudio["Get audio frame"]
            CallRNNoise["Call rnnoise_process_frame()"]
            GetVAD["Get VAD probability\n(return value)"]
            ProcessVAD["Process based on VAD\n(app-specific logic)"]
            
            GetAudio --> CallRNNoise
            CallRNNoise --> GetVAD
            GetVAD --> ProcessVAD
            ProcessVAD --> GetAudio
        end
        
        ProcessLoop --> AppCleanup["App: Cleanup\nrnnoise_destroy()"]
    end
```

Sources: [src/denoise.c:457-504](), [src/denoise.c:310-325]()

The VAD probability can be used by applications for various purposes:
- Deciding when to transmit audio (for bandwidth savings)
- Triggering speech recognition only when speech is detected
- Visualizing speech activity (e.g., in teleconferencing applications)
- Implementing additional context-aware audio processing

## Implementation Details in Code

The core of the VAD computation occurs in the following key functions:

1. Feature extraction in `rnn_compute_frame_features()` [src/denoise.c:347-398]()
2. Neural network processing in `compute_rnn()` [src/rnn.c:44-60]()
3. VAD probability retrieval in `rnnoise_process_frame()` [src/denoise.c:457-504]()

The VAD probability is computed as follows:
- Features are extracted from the audio frame
- These features are fed into the neural network
- The VAD-specific dense layer computes the probability using a sigmoid activation
- The resulting probability is returned to the calling application

## Performance Considerations

The VAD subsystem in RNNoise has several performance characteristics worth noting:

| Aspect | Description |
|--------|-------------|
| Computational Cost | Minimal additional cost since it shares computations with the noise suppression pipeline |
| Accuracy | High accuracy due to neural network approach with spectral and temporal context |
| Latency | Same as frame processing (10ms frames with 20ms window) |
| False Positives | Low rate of misclassifying noise as speech |
| False Negatives | Robust detection even in low SNR conditions |

Sources: [src/denoise.c:457-504](), [src/rnn.c:44-60]()

## Conclusion

The Voice Activity Detection component in RNNoise provides a reliable mechanism for detecting speech presence in audio frames. By leveraging the same neural network architecture used for noise suppression, it achieves high accuracy with minimal computational overhead. The VAD probability is available to client applications as a return value from the main processing function, enabling a wide range of speech-aware applications and optimizations.

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nnet.c](src/nnet.c)
- [src/nnet.h](src/nnet.h)
- [src/parse_lpcnet_weights.c](src/parse_lpcnet_weights.c)
- [src/rnn.c](src/rnn.c)
- [src/rnn.h](src/rnn.h)

</details>



This document describes the neural network architecture used in RNNoise for real-time noise suppression. It covers the network structure, including convolutional layers, recurrent layers, and how they process audio features to estimate noise and voice activity. For information about the complete audio processing pipeline, see [Frame Processing Pipeline](#2.1).

## Overview

The RNNoise neural network is a hybrid architecture combining convolutional and recurrent layers to process audio features and estimate optimal gains for noise suppression. The network simultaneously performs voice activity detection (VAD), providing a probability that the current frame contains speech.

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        Input["Input Features (42 dimensions)"] --> Conv1["Conv1D Layer (CONV1)"]
        Conv1 --> Conv2["Conv1D Layer (CONV2)"]
        Conv2 --> GRU1["GRU Layer (GRU1)"]
        GRU1 --> GRU2["GRU Layer (GRU2)"]
        GRU2 --> GRU3["GRU Layer (GRU3)"]
        
        Conv2 --> Cat["Feature Concatenation"]
        GRU1 --> Cat
        GRU2 --> Cat
        GRU3 --> Cat
        
        Cat --> Dense["Dense Layer (gains)"]
        Cat --> VAD["Dense Layer (VAD)"]
        
        Dense --> Output["Output Gains (22 bands)"]
        VAD --> VADOut["VAD Probability (0-1)"]
    end
```

Sources: [src/rnn.c:44-60](), [src/rnn.h:40-47]()

## Network Input and Output

### Input Features
The network processes 42-dimensional feature vectors that include:
- Pitch correlation
- Log pitch
- Normalized band energies
- Spectral features
- Previous frame's voice activity detection probability

### Outputs
The network produces two outputs:
1. **Gain values** (22 dimensions): Attenuation factors for each frequency band to suppress noise
2. **Voice Activity Detection (VAD) probability** (1 dimension): Likelihood that the current frame contains speech

Sources: [src/rnn.c:41-60]()

## Layer Architecture

### Convolutional Layers

The network begins with two 1D convolutional layers that process the input features:

```mermaid
flowchart LR
    subgraph "Convolutional Layers"
        Input["Input (42)"] --> |"compute_generic_conv1d()"| Conv1["Conv1 Layer + tanh"]
        Conv1 --> |"compute_generic_conv1d()"| Conv2["Conv2 Layer + tanh"]
    end
```

Each convolutional layer maintains a state buffer that preserves information between frames, providing temporal context:

| Layer | State Size | Activation |
|-------|------------|------------|
| Conv1 | CONV1_STATE_SIZE | tanh |
| Conv2 | CONV2_STATE_SIZE | tanh |

The convolutional operation is implemented in `compute_generic_conv1d()`, which:
1. Combines the previous state and new input
2. Applies the linear transformation
3. Applies the activation function
4. Updates the state for the next frame

Sources: [src/rnn.c:48-49](), [src/nnet.c:113-123]()

### GRU Layers (Recurrent)

The network employs three stacked Gated Recurrent Unit (GRU) layers for temporal modeling:

```mermaid
flowchart TD
    subgraph "GRU Cell Structure"
        x["Input x[t]"] --> Add1["+ (Add)"]
        h["Previous State h[t-1]"] --> |"Input Gate"| Wh1["Input Weights"]
        h --> |"Reset Gate"| Wh2["Reset Weights"]
        h --> |"Update Gate"| Wh3["Update Weights"]
        
        x --> |"Input Gate"| Wx1["Input Weights"]
        x --> |"Reset Gate"| Wx2["Reset Weights"]
        x --> |"Update Gate"| Wx3["Update Weights"]
        
        Wx1 --> Add1
        Wh1 --> Add1
        
        Wx2 --> Add2["+ (Add)"]
        Wh2 --> Add2
        
        Add1 --> Sigmoid1["sigmoid()"]
        Add2 --> Sigmoid2["sigmoid()"]
        
        Sigmoid2 --> Mult1["× (Multiply)"]
        h --> Mult1
        
        Mult1 --> Add3["+ (Add)"]
        Wx3 --> Add3
        
        Add3 --> Tanh["tanh()"]
        
        Sigmoid1 --> Mult2["× (Multiply)"]
        h --> Mult2B["1-z"]
        Mult2B --> Mult2
        
        Tanh --> Mult3["× (Multiply)"]
        Mult2B ---> Mult3
        
        Mult2 --> Add4["+ (Add)"]
        Mult3 --> Add4
        
        Add4 --> Out["New State h[t]"]
    end
```

The GRU implementation in RNNoise follows the standard formulation:

```
z = sigmoid(Wz·x + Uz·h + bz)  # Update gate
r = sigmoid(Wr·x + Ur·h + br)  # Reset gate
h̃ = tanh(Wh·x + Uh·(r ⊙ h) + bh)  # Candidate activation
h = z ⊙ h + (1-z) ⊙ h̃  # New hidden state
```

Where:
- `z` is the update gate vector
- `r` is the reset gate vector
- `h̃` is the candidate activation
- `h` is the hidden state
- `⊙` denotes element-wise multiplication

The GRU layers are arranged in a sequence, with each layer processing the output of the previous layer:

| Layer | Input | State Size | Output Size |
|-------|-------|------------|-------------|
| GRU1 | Conv2 output | GRU1_STATE_SIZE | GRU1_OUT_SIZE |
| GRU2 | GRU1 output | GRU2_STATE_SIZE | GRU2_OUT_SIZE |
| GRU3 | GRU2 output | GRU3_STATE_SIZE | GRU3_OUT_SIZE |

Sources: [src/rnn.c:50-52](), [src/nnet.c:65-94]()

### Feature Concatenation

After processing through the convolutional and GRU layers, features from multiple layers are concatenated:

```mermaid
flowchart LR
    subgraph "Feature Concatenation"
        Conv2Out["Conv2 Output"] --> Cat["Concatenation"]
        GRU1Out["GRU1 Output"] --> Cat
        GRU2Out["GRU2 Output"] --> Cat
        GRU3Out["GRU3 Output"] --> Cat
        Cat --> Combined["Combined Features"]
    end
```

This concatenation creates a rich representation that combines both short-term and long-term temporal patterns, useful for the final estimation tasks.

Sources: [src/rnn.c:53-55]()

### Output Layers

The concatenated features are processed by two separate dense layers:

1. **Gain estimation layer**: Produces gain values for each frequency band with sigmoid activation
2. **VAD estimation layer**: Produces a single voice activity detection probability with sigmoid activation

```mermaid
flowchart LR
    subgraph "Output Layers"
        Cat["Concatenated Features"] --> Dense1["Dense Layer + sigmoid()"]
        Cat --> Dense2["Dense Layer + sigmoid()"]
        Dense1 --> Gains["Gain Values (22)"]
        Dense2 --> VAD["VAD Probability (1)"]
    end
```

The sigmoid activation constrains outputs to the range [0,1], where:
- For gains: 0 means complete attenuation, 1 means no attenuation
- For VAD: 0 means no speech, 1 means speech is present

Sources: [src/rnn.c:56-57]()

## Network State Management

The RNN state is maintained across frames to provide temporal context, stored in the `RNNState` structure:

```c
typedef struct {
  float conv1_state[CONV1_STATE_SIZE];
  float conv2_state[CONV2_STATE_SIZE];
  float gru1_state[GRU1_STATE_SIZE];
  float gru2_state[GRU2_STATE_SIZE];
  float gru3_state[GRU3_STATE_SIZE];
} RNNState;
```

Each layer maintains its own state variables, which are updated after processing each frame. This allows the network to capture and utilize temporal patterns in the audio signal.

Sources: [src/rnn.h:40-46]()

## Neural Network Processing Flow

The complete processing flow through the neural network is orchestrated by the `compute_rnn()` function:

```mermaid
sequenceDiagram
    participant Input as "Input Features"
    participant Conv as "Convolutional Layers"
    participant GRU as "GRU Layers"
    participant Cat as "Feature Concatenation"
    participant Output as "Output Layers"
    
    Input->>Conv: 42-dimensional features
    Conv->>Conv: Process with Conv1 (tanh)
    Conv->>Conv: Process with Conv2 (tanh)
    Conv->>GRU: Conv2 output
    GRU->>GRU: Process with GRU1
    GRU->>GRU: Process with GRU2
    GRU->>GRU: Process with GRU3
    Conv-->>Cat: Conv2 output
    GRU-->>Cat: GRU1 output
    GRU-->>Cat: GRU2 output
    GRU-->>Cat: GRU3 output
    Cat->>Output: Concatenated features
    Output->>Output: Compute gains (sigmoid)
    Output->>Output: Compute VAD (sigmoid)
```

The function takes input features and the current RNN state, processes them through the network, and produces gain values and a VAD probability. The state is updated during this process for use with the next frame.

Sources: [src/rnn.c:44-60]()

## Activation Functions

The network uses two primary activation functions:

1. **Tanh**: Used in convolutional layers and GRU internal calculations
   - Range: [-1, 1]
   - Formula: tanh(x) = (e^x - e^-x) / (e^x + e^-x)

2. **Sigmoid**: Used in GRU gates and output layers
   - Range: [0, 1]
   - Formula: sigmoid(x) = 1 / (1 + e^-x)

These functions are applied element-wise to their inputs and help introduce non-linearity into the network, allowing it to model complex patterns.

Sources: [src/nnet.h:34-39](), [src/nnet.c:57-61]()

## Implementation Details

### Network Dimensions

The exact dimensions of each layer in the network:

| Layer | Input Size | Output Size | Activation |
|-------|------------|-------------|------------|
| Input | 42 | 42 | - |
| Conv1 | CONV1_IN_SIZE | CONV1_OUT_SIZE | tanh |
| Conv2 | CONV2_IN_SIZE | CONV2_OUT_SIZE | tanh |
| GRU1 | CONV2_OUT_SIZE | GRU1_OUT_SIZE | Internal: sigmoid/tanh |
| GRU2 | GRU1_OUT_SIZE | GRU2_OUT_SIZE | Internal: sigmoid/tanh |
| GRU3 | GRU2_OUT_SIZE | GRU3_OUT_SIZE | Internal: sigmoid/tanh |
| Dense (gains) | Concatenated features | 22 | sigmoid |
| Dense (VAD) | Concatenated features | 1 | sigmoid |

The concatenated features comprise the outputs from Conv2, GRU1, GRU2, and GRU3 layers, providing a multi-scale representation of the audio features.

Sources: [src/rnn.c:44-60](), [src/rnn.h:40-46]()

### Weight Handling

The network weights are stored in the `RNNoise` model structure and accessed during computation. The weights can be:

1. **Embedded in the library**: Compiled directly into the code
2. **Loaded at runtime**: From an external file

The `parse_lpcnet_weights.c` file provides functions for loading weights from binary files, allowing for model updating without recompilation.

Sources: [src/parse_lpcnet_weights.c:37-176]()

### Optimized Implementations

The neural network operations (linear transformations, activations) have multiple implementations optimized for different CPU architectures:

1. **Generic C implementation**: Works on all platforms
2. **SSE4.1 optimized**: For x86 processors with SSE4.1 support
3. **AVX2 optimized**: For x86 processors with AVX2 support

The appropriate implementation is selected at runtime based on the CPU capabilities, providing optimal performance across various platforms. For more details on the optimized implementations, see [Optimized Implementations](#3.2).

Sources: [src/nnet.h:98-157]()

## Summary

The RNNoise neural network architecture employs a hybrid approach combining convolutional and recurrent layers to effectively model and suppress noise in audio signals. The key features of this architecture are:

1. **Temporal modeling**: Using convolutional and GRU layers to capture patterns across time
2. **Multi-scale feature extraction**: Through layer stacking and feature concatenation
3. **Dual output**: Producing both gain estimations and voice activity detection
4. **Efficient implementation**: Optimized for real-time processing on various CPU architectures

This sophisticated yet computationally efficient architecture enables RNNoise to provide high-quality noise suppression with minimal latency, making it suitable for real-time audio applications.

---

# Page: Network Layers and Processing

# Network Layers and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nnet.c](src/nnet.c)
- [src/nnet.h](src/nnet.h)
- [src/nnet_arch.h](src/nnet_arch.h)
- [src/nnet_default.c](src/nnet_default.c)
- [src/parse_lpcnet_weights.c](src/parse_lpcnet_weights.c)
- [src/rnn.c](src/rnn.c)

</details>



This document describes the neural network architecture in RNNoise, detailing the various layer types and how data flows through them. It covers the implementation of convolutional, recurrent, and dense layers, along with their activation functions and processing mechanisms. For information about the frame processing pipeline, see [Frame Processing Pipeline](#2.1).

## 1. Network Architecture Overview

The RNNoise neural network uses a hybrid architecture combining convolutional and recurrent layers to process audio features and estimate noise suppression gains. The network takes extracted audio features as input and produces both per-band gain values and a voice activity detection probability.

### Neural Network Structure

```mermaid
flowchart LR
    subgraph "Input"
        Input["Features (42 values)"]
    end
    
    subgraph "Convolutional Layers"
        Conv1["conv1 (TANH)"]
        Conv2["conv2 (TANH)"]
    end
    
    subgraph "Recurrent Layers"
        GRU1["gru1"]
        GRU2["gru2"]
        GRU3["gru3"]
    end
    
    subgraph "Output Layers"
        Dense["dense_out (SIGMOID)"]
        VAD["vad_dense (SIGMOID)"]
    end
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> GRU1
    GRU1 --> GRU2
    GRU2 --> GRU3
    
    Conv2 --> |"Concatenated (cat)"| Dense
    GRU1 --> |"Concatenated (cat)"| Dense
    GRU2 --> |"Concatenated (cat)"| Dense
    GRU3 --> |"Concatenated (cat)"| Dense
    
    Conv2 --> |"Concatenated (cat)"| VAD
    GRU1 --> |"Concatenated (cat)"| VAD
    GRU2 --> |"Concatenated (cat)"| VAD
    GRU3 --> |"Concatenated (cat)"| VAD
    
    Dense --> Gains["Gains (22 values)"]
    VAD --> VADProb["VAD Probability"]
```

Sources: [src/rnn.c:44-60](), [src/nnet.h:108-109]()

## 2. Layer Types and Implementations

The RNNoise network is composed of several layer types, each with specific processing characteristics:

### 2.1 Linear Layers

Linear layers perform an affine transformation (matrix multiplication plus bias) on the input data. The `LinearLayer` structure is used for multiple layer types in RNNoise:

```mermaid
classDiagram
    class LinearLayer {
        +const float* bias
        +const float* subias
        +const opus_int8* weights
        +const float* float_weights
        +const int* weights_idx
        +const float* diag
        +const float* scale
        +int nb_inputs
        +int nb_outputs
        +compute_linear()
    }
```

Sources: [src/nnet.h:64-75](), [src/nnet_arch.h:130-162]()

The linear layer can be implemented in different ways:
- Dense matrices with integer or floating-point weights
- Sparse matrices with index lookups
- Diagonal weight matrices (used for GRU layers)

### 2.2 Convolutional Layers

The convolutional layers apply 1D convolution operations to the input features:

```mermaid
classDiagram
    class Conv2dLayer {
        +const float* bias
        +const float* float_weights
        +int in_channels
        +int out_channels
        +int ktime
        +int kheight
        +compute_conv2d()
    }
```

Sources: [src/nnet.h:77-85](), [src/nnet_arch.h:169-251]()

Despite the name `Conv2dLayer`, these are essentially 1D convolutions in the RNNoise context, and are used to process the input features before passing them to the recurrent layers.

### 2.3 GRU (Gated Recurrent Unit) Layers

GRU layers maintain state across frames and implement the standard GRU computations:

```mermaid
flowchart LR
    In["Input"] --> InputW["Input Weights"]
    State["Previous State"] --> RecurW["Recurrent Weights"]
    
    InputW --> |"Linear"| InputT["Input Transform"]
    RecurW --> |"Linear"| RecurT["Recurrent Transform"]
    
    InputT --> Add
    RecurT --> Add["Add"]
    
    Add --> Split["Split"]
    Split --> ZR["Z & R gates"]
    Split --> HT["H transform"]
    
    ZR --> |"Sigmoid"| ZRSigmoid["Activated Z & R"]
    
    ZRSigmoid --> |"R gate"| Mult["Multiply"]
    State --> Mult
    Mult --> |"+ input transform"| AddH["Add"]
    
    AddH --> |"tanh"| HTanh["Activated H"]
    
    ZRSigmoid --> |"Z gate"| OutMix["Output Mix"]
    HTanh --> OutMix
    State --> OutMix
    
    OutMix --> NewState["New State"]
```

Sources: [src/nnet.c:65-94]()

## 3. Network Processing Flow

The core neural network processing is implemented in the `compute_rnn` function, which coordinates the flow of data through all layers:

```mermaid
sequenceDiagram
    participant Input as Input Features
    participant Conv1 as Convolutional Layer 1
    participant Conv2 as Convolutional Layer 2
    participant GRU1 as GRU Layer 1
    participant GRU2 as GRU Layer 2
    participant GRU3 as GRU Layer 3
    participant Cat as Concatenation
    participant Dense as Dense Output
    participant VAD as VAD Output
    
    Input->>Conv1: input (42 values)
    Conv1->>Conv2: conv1 output
    Conv2->>GRU1: conv2 output
    GRU1->>GRU2: gru1 state
    GRU2->>GRU3: gru2 state
    
    Conv2-->>Cat: conv2 output
    GRU1-->>Cat: gru1 state
    GRU2-->>Cat: gru2 state
    GRU3-->>Cat: gru3 state
    
    Cat->>Dense: concatenated features
    Cat->>VAD: concatenated features
    Dense->>Dense: Sigmoid activation
    VAD->>VAD: Sigmoid activation
```

Sources: [src/rnn.c:44-60]()

The network processes data in the following steps:
1. Input features (42 values) are passed through two convolutional layers with tanh activation
2. The output from the second convolutional layer is processed through three GRU layers
3. Outputs from all layers (conv2, gru1, gru2, gru3) are concatenated
4. This concatenated vector is passed to two separate dense layers:
   - One for estimating gain values (22 bands) with sigmoid activation
   - One for voice activity detection with sigmoid activation

## 4. Layer-Specific Processing Details

### 4.1 Computing Activations

The network uses several activation functions:

| Activation Type | Function | Implementation |
|-----------------|----------|----------------|
| ACTIVATION_LINEAR | f(x) = x | Direct pass-through |
| ACTIVATION_SIGMOID | f(x) = 1/(1+e^(-x)) | `vec_sigmoid()` or direct computation |
| ACTIVATION_TANH | f(x) = tanh(x) | `vec_tanh()` or direct computation |
| ACTIVATION_RELU | f(x) = max(0,x) | Direct comparison and selection |
| ACTIVATION_SOFTMAX | exp(x_i)/sum(exp(x_j)) | Used with a hack for simplification |
| ACTIVATION_SWISH | f(x) = x*sigmoid(x) | `vec_swish()` |

Sources: [src/nnet.h:34-39](), [src/nnet_arch.h:62-127]()

### 4.2 Computing Convolutional Layers

Convolutional processing is implemented in these primary functions:

```mermaid
flowchart TD
    Input["Input Features"] --> ComputeConv1d["compute_generic_conv1d()"]
    ComputeConv1d --> |"Handles State"| Memory["Memory Buffer"]
    ComputeConv1d --> |"Inputs + Memory"| LinearLayer["compute_linear()"]
    LinearLayer --> |"Raw Output"| Activation["compute_activation()"]
    Activation --> Output["Layer Output"]
```

Sources: [src/nnet.c:113-123](), [src/nnet_arch.h:169-251]()

The convolutional process involves:
1. Maintaining memory of previous inputs to handle temporal convolution
2. Combining current input with memory buffer
3. Applying the linear transformation (weights and bias)
4. Applying the activation function

### 4.3 Computing GRU Layers

The GRU computation implements the standard GRU equations:

```mermaid
flowchart LR
    Input["Input"] --> InputCompute["compute_linear(input_weights)"]
    State["Previous State"] --> RecurCompute["compute_linear(recurrent_weights)"]
    
    InputCompute --> |"zrh[0:2N]"| Add["Add"]
    RecurCompute --> |"recur[0:2N]"| Add
    
    Add --> SigmoidZR["Sigmoid(zrh[0:2N])"]
    
    RecurCompute --> |"recur[2N:3N]"| MultR["Multiply by r"]
    SigmoidZR --> |"r gate"| MultR
    
    MultR --> |"recur[2N:3N] * r"| AddH["Add to h"]
    InputCompute --> |"zrh[2N:3N]"| AddH
    
    AddH --> TanhH["Tanh(h)"]
    
    SigmoidZR --> |"z gate"| MixOutput["Mix Output"]
    TanhH --> MixOutput
    State --> MixOutput
    
    MixOutput --> |"z*state + (1-z)*h"| NewState["New State"]
```

Sources: [src/nnet.c:65-94]()

The key steps are:
1. Compute linear transformations for both input and recurrent connections
2. Apply sigmoid activation to the update (z) and reset (r) gates
3. Compute the candidate hidden state (h) using the reset gate
4. Apply tanh activation to the candidate hidden state
5. Mix the previous state with the candidate state using the update gate

## 5. Optimized Implementations

RNNoise includes architecture-specific optimizations for better performance:

```mermaid
flowchart LR
    GenericFunc["Generic Function"] --> |"Runtime Selection"| Arch["Architecture Detection"]
    
    Arch --> C["C Implementation"]
    Arch --> SSE["SSE4.1 Implementation"]
    Arch --> AVX2["AVX2 Implementation"]
    
    C --> Output["Function Output"]
    SSE --> Output
    AVX2 --> Output
```

Sources: [src/nnet.h:142-157](), [src/nnet_arch.h:40-57]()

The implementation selection is done using:
1. Architecture detection at runtime
2. Preprocessor macros for compile-time selection
3. Function pointers for dynamic dispatch

Key optimized functions include:
- `compute_linear_c()`, `compute_linear_sse4_1()`, `compute_linear_avx2()`
- `compute_activation_c()`, `compute_activation_sse4_1()`, `compute_activation_avx2()`
- `compute_conv2d_c()`, `compute_conv2d_sse4_1()`, `compute_conv2d_avx2()`

## 6. Network State Management

The state of the neural network is maintained across frames using the `RNNState` structure:

```mermaid
classDiagram
    class RNNState {
        +float conv1_state[]
        +float conv2_state[]
        +float gru1_state[]
        +float gru2_state[]
        +float gru3_state[]
    }
```

This structure holds:
1. State for convolutional layers (memory of previous inputs)
2. State for each GRU layer (hidden state that persists between frames)

The state is updated during each frame's processing and allows the network to track temporal patterns in the audio.

Sources: [src/rnn.c:44-60]()

## 7. Network Initialization and Weight Management

The network weights are initialized from data structures or loaded from files:

```mermaid
flowchart TD
    WeightFile["Weight File"] --> |"parse_weights()"| WeightArrays["WeightArray List"]
    
    WeightArrays --> |"linear_init()"| LinearLayers["Linear Layers"]
    WeightArrays --> |"conv2d_init()"| ConvLayers["Convolutional Layers"]
    
    LinearLayers --> |"Used by"| Network["RNNoise Neural Network"]
    ConvLayers --> |"Used by"| Network
```

Sources: [src/parse_lpcnet_weights.c:37-201]()

Weight initialization involves:
1. Parsing weight data from binary files or embedded data
2. Initializing different layer types with appropriate weights and biases
3. Setting up optimized structures for faster computation

This allows the network to be flexible in terms of weight sources, enabling runtime loading of different models.

---

# Page: Optimized Implementations

# Optimized Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configure.ac](configure.ac)
- [src/cpu_support.h](src/cpu_support.h)
- [src/vec.h](src/vec.h)
- [src/vec_avx.h](src/vec_avx.h)
- [src/vec_neon.h](src/vec_neon.h)
- [src/x86/dnn_x86.h](src/x86/dnn_x86.h)
- [src/x86/nnet_avx2.c](src/x86/nnet_avx2.c)
- [src/x86/nnet_sse4_1.c](src/x86/nnet_sse4_1.c)
- [src/x86/x86cpu.h](src/x86/x86cpu.h)

</details>



This page documents the architecture-specific optimizations present in RNNoise to improve performance across different CPU platforms. RNNoise employs SIMD (Single Instruction, Multiple Data) instruction sets to accelerate the computationally intensive operations required by the neural network processing pipeline. For information about the general neural network architecture, see [Neural Network Architecture](#3).

## Overview of Optimization Strategy

RNNoise employs a multi-tiered optimization approach:

1. **Runtime CPU Feature Detection**: The system can detect the capabilities of the host CPU at runtime and select the most appropriate implementation.

2. **Architecture-Specific Implementations**: Separate implementations are provided for different instruction sets, including:
   - AVX2/FMA for modern x86 CPUs 
   - SSE4.1 for older x86 CPUs
   - NEON for ARM processors

3. **Vectorized Math Operations**: Key neural network operations are vectorized to process multiple data points simultaneously.

```mermaid
flowchart TD
    subgraph "Runtime Feature Detection"
        CPU["CPU Capability Check"] --> |"Determines best implementation"| Dispatch
    end
    
    subgraph "Architecture-Specific Implementations"
        Dispatch["Implementation Dispatch"] --> AVX2["AVX2/FMA\nImplementation"]
        Dispatch --> SSE4["SSE4.1\nImplementation"]
        Dispatch --> NEON["ARM NEON\nImplementation"]
        Dispatch --> Generic["Generic Fallback\nImplementation"]
    end
    
    subgraph "Vectorized Operations"
        AVX2 --> VecMath1["Matrix-Vector\nMultiplication"]
        AVX2 --> VecMath2["Neural Activation\nFunctions"]
        SSE4 --> VecMath1
        SSE4 --> VecMath2
        NEON --> VecMath1
        NEON --> VecMath2
        Generic --> VecMath1
        Generic --> VecMath2
    end

    Application["RNNoise Application"] --> CPU
    VecMath1 --> Result["Enhanced Performance"]
    VecMath2 --> Result
```

Sources: [configure.ac:89-102](), [src/x86/x86cpu.h:1-88](), [src/cpu_support.h:1-54]()

## CPU Feature Detection and Implementation Dispatch

RNNoise can be compiled with runtime CPU detection enabled, allowing the library to select the most efficient implementation based on the capabilities of the host CPU.

### Runtime CPU Detection

When compiled with the `RNN_ENABLE_X86_RTCD` flag, RNNoise determines the available CPU features at runtime and selects the appropriate implementation:

```mermaid
flowchart LR
    subgraph "Runtime CPU Detection"
        Start["Library Initialization"] --> RTCD["Run-Time CPU Detection"]
        RTCD --> Check["Check Available\nInstruction Sets"]
        Check --> |"Has AVX2"| UseAVX2["Select AVX2\nImplementation"]
        Check --> |"Has SSE4.1"| UseSSE4["Select SSE4.1\nImplementation"]
        Check --> |"Otherwise"| UseFallback["Select Generic\nImplementation"]
    end
    
    subgraph "Function Dispatch Table"
        UseAVX2 --> AVX2Funcs["AVX2 Function Table"]
        UseSSE4 --> SSE4Funcs["SSE4.1 Function Table"]
        UseFallback --> GenericFuncs["Generic Function Table"]
    end
    
    subgraph "Function Calls"
        API["API Calls"] --> |"Dynamic Dispatch"| Dispatch["Function Pointer Lookup"]
        Dispatch --> Execute["Execute Optimal\nImplementation"]
    end
```

Sources: [src/cpu_support.h:34-52](), [src/x86/x86cpu.h:35-37]()

### Implementation Selection Mechanism

CPU feature detection is implemented through function pointer tables that map to the appropriate implementation:

```c
// Function pointer table for implementation selection
extern void (*const RNN_COMPUTE_LINEAR_IMPL[OPUS_ARCHMASK + 1])(
                    const LinearLayer *linear, 
                    float *out, 
                    const float *in
                    );
```

The system currently supports up to three x86 variants:
- Default/Generic (no special instructions)
- SSE4.1
- AVX2

Sources: [src/x86/dnn_x86.h:43-81](), [src/cpu_support.h:35-43]()

## Vectorized Mathematical Operations

At the core of RNNoise's optimizations are vectorized implementations of key mathematical operations used throughout the neural network processing.

### Matrix-Vector Multiplications

Multiple implementations of matrix-vector multiplication are provided:

1. **Standard Matrix-Vector Multiplication** (`sgemv`): Optimized implementations for multiplying a dense matrix by a vector.
2. **Sparse Matrix-Vector Multiplication** (`sparse_sgemv8x4`): Optimized for sparse matrices where many elements are zero.
3. **Compressed Integer Matrix Operations** (`cgemv8x4`): Operates on 8-bit integer matrices for reduced memory footprint and faster computation.

```mermaid
flowchart LR
    subgraph "Matrix-Vector Multiplication Operations"
        Dense["Dense Matrix (sgemv)"] --> DenseOps["Process 16, 8 or 4\nelements at once"]
        Sparse["Sparse Matrix (sparse_sgemv8x4)"] --> SparseOps["Skip zero elements\nProcess in blocks"]
        Compressed["Compressed Integer Matrix\n(cgemv8x4)"] --> CompressedOps["Use 8-bit integers\ninstead of floats"]
    end
    
    subgraph "Implementation Strategy"
        DenseOps --> SIMD["SIMD\nParallelization"]
        SparseOps --> SIMD
        CompressedOps --> SIMD
        SIMD --> Perf["Performance\nImprovement"]
    end
```

Sources: [src/vec_avx.h:672-737](), [src/vec_avx.h:739-776](), [src/vec_avx.h:778-877](), [src/vec_neon.h:209-300]()

### Neural Network Activation Functions

Optimized implementations of common neural network activation functions:

1. **Tanh Approximation**: Fast approximation of hyperbolic tangent using rational functions.
2. **Sigmoid Approximation**: Fast approximation of sigmoid function (1/(1+e^-x)).
3. **Softmax**: Optimized implementation of the softmax function for multi-class classification.

These activation functions use Padé-like rational function approximations to balance accuracy and computational efficiency. The maximum error for these approximations is carefully controlled (around 3e-4 for tanh and 1.5e-4 for sigmoid).

```mermaid
flowchart TD
    subgraph "Activation Function Optimizations"
        Input["Input Vector"] --> |"Vectorized Processing"| Functions
        
        subgraph Functions["Activation Functions"]
            Tanh["Tanh Approximation"]
            Sigmoid["Sigmoid Approximation"]
            Softmax["Softmax Function"]
            ExpApprox["Exponential Approximation"]
        end
        
        Functions --> Output["Output Vector"]
    end
    
    subgraph "Implementation Details"
        RationalApprox["Rational Function\nApproximation"] --> Tanh
        RationalApprox --> Sigmoid
        ExpApprox --> Softmax
    end
```

Sources: [src/vec_avx.h:304-377](), [src/vec_avx.h:398-446](), [src/vec_avx.h:542-587](), [src/vec_neon.h:60-206]()

### Exponential Function Approximation

A critical optimization used by multiple components is a fast approximation of the exponential function:

```c
static inline __m256 exp8_approx(__m256 X)
{
   const __m256 K0 = _mm256_set1_ps(0.99992522f);
   const __m256 K1 = _mm256_set1_ps(0.69583354f);
   const __m256 K2 = _mm256_set1_ps(0.22606716f);
   const __m256 K3 = _mm256_set1_ps(0.078024523f);
   const __m256 log2_E = _mm256_set1_ps(1.44269504f);
   // ... implementation details ...
}
```

This function approximates e^x using polynomial approximation and bit manipulation of floating-point values for improved performance.

Sources: [src/vec_avx.h:304-324](), [src/vec_neon.h:60-85]()

## Architecture-Specific Implementations

### x86 Optimizations

The x86 optimizations are divided into two main categories:

#### AVX2/FMA Implementation

For modern x86 CPUs supporting Advanced Vector Extensions 2 (AVX2) and Fused Multiply-Add (FMA) instructions:

- Uses 256-bit wide SIMD registers to process 8 float values simultaneously
- Leverages FMA instructions for combined multiply-add operations
- Implemented in `nnet_avx2.c` and `vec_avx.h`

#### SSE4.1 Implementation

For older x86 CPUs with SSE4.1 support:

- Uses 128-bit wide SIMD registers to process 4 float values simultaneously
- Provides a significant speedup compared to the generic implementation
- Implemented in `nnet_sse4_1.c` and relevant sections of `vec_avx.h`

```mermaid
classDiagram
    class "AVX2 Implementation" {
        +256-bit SIMD registers
        +8 floats per operation
        +FMA instructions
        +compute_linear_avx2()
        +compute_activation_avx2()
        +compute_conv2d_avx2()
    }
    
    class "SSE4.1 Implementation" {
        +128-bit SIMD registers
        +4 floats per operation
        +compute_linear_sse4_1()
        +compute_activation_sse4_1()
        +compute_conv2d_sse4_1()
    }
    
    class "Neural Network Functions" {
        +compute_linear()
        +compute_activation()
        +compute_conv2d()
    }
    
    "Neural Network Functions" <|-- "AVX2 Implementation"
    "Neural Network Functions" <|-- "SSE4.1 Implementation"
```

The system provides a fallback mechanism to ensure compatibility with CPUs that don't support these instruction sets.

Sources: [src/x86/nnet_avx2.c:1-41](), [src/x86/nnet_sse4_1.c:1-41](), [src/x86/dnn_x86.h:34-40]()

### ARM NEON Optimizations

For ARM processors, RNNoise provides optimizations using the ARM NEON SIMD instruction set:

- Implements vectorized operations for 128-bit NEON registers
- Provides compatibility with both ARMv7 (32-bit) and ARMv8 (64-bit) architectures
- Includes special handling for ARM-specific features like FMA when available

```mermaid
flowchart LR
    subgraph "ARM NEON Optimizations"
        NEON["NEON SIMD\nInstructions"] --> Functions
        
        subgraph Functions["Vectorized Functions"]
            Approx["exp4/tanh4/sigmoid4\napproximation"]
            MatVec["sgemv/sparse_sgemv8x4\nMatrix Operations"]
            Dot["vdotprod\nDot Product"]
        end
    end
    
    subgraph "Architecture Compatibility"
        Functions --> ARMv7["ARMv7 (32-bit)\nCompatibility"]
        Functions --> ARMv8["ARMv8 (64-bit)\nCompatibility"]
        ARMv8 --> |"Optional"| FMA["ARM FMA\nInstructions"]
    end
```

The NEON implementation provides significant performance improvements on ARM devices, particularly important for mobile and embedded applications.

Sources: [src/vec_neon.h:29-473]()

## Fallback Generic Implementation

For systems without SIMD support, a generic C implementation is provided that works on all platforms:

```mermaid
flowchart LR
    subgraph "Generic C Implementation"
        Generic["Standard C Code\nNo SIMD"] --> Functions
        
        subgraph Functions["Non-Vectorized Functions"]
            sgemv["sgemv\nSerial Implementation"]
            sparse["sparse_sgemv8x4\nSerial Implementation"]
            cgemv["cgemv8x4\nSerial Implementation"]
            activation["Activation Functions\nSerial Implementation"]
        end
    end
    
    Functions --> Portability["Guaranteed\nPortability"]
```

This implementation ensures that RNNoise can run on any platform, albeit with reduced performance compared to the optimized versions.

Sources: [src/vec.h:49-387]()

## Configuration and Build Options

RNNoise provides build-time configuration options to control optimization features:

| Configuration Option | Description |
|---------------------|-------------|
| `--enable-x86-rtcd` | Enable runtime CPU detection for x86 platforms |
| `--enable-dnn-debug-float` | Use floating-point computation everywhere (disables optimized integer operations) |
| `-mavx -mfma -mavx2` | Compile with AVX2/FMA support |
| `-msse4.1` | Compile with SSE4.1 support |

These options can be specified during the configure stage or in the build system.

Sources: [configure.ac:81-101]()

## Performance Considerations

### Memory Access Patterns

The optimized implementations carefully manage memory access patterns to maximize cache efficiency:

- Processing data in blocks aligned to SIMD register sizes
- Minimizing scattered memory access to avoid cache misses
- Using loop unrolling to increase instruction-level parallelism

### Precision vs. Speed Tradeoffs

Several approximations trade a small amount of precision for significant speed improvements:

- Rational function approximations for activation functions
- Fast approximate exponential function
- Integer quantization for matrix operations (in `cgemv8x4`)

These approximations are designed to maintain sufficient accuracy for the noise suppression task while dramatically improving computational efficiency.

Sources: [src/vec_avx.h:398-446](), [src/vec_neon.h:60-85]()

## Integration with Core System

The optimized implementations seamlessly integrate with the rest of the RNNoise system:

```mermaid
flowchart TD
    subgraph "RNNoise System Integration"
        Audio["Audio Input"] --> Frames["Frame Division"]
        Frames --> Features["Feature Extraction"]
        Features --> NN["Neural Network Processing"]
        
        subgraph "Optimization Layer"
            NN --> |"CPU Detection"| Dispatch["Implementation\nDispatch"]
            Dispatch --> |"Best Available"| Impl["Optimized Implementation"]
        end
        
        Impl --> Gains["Gain Computation"]
        Gains --> Output["Denoised Output"]
    end
```

The optimizations focus primarily on the neural network processing components, which represent the most computationally intensive part of the RNNoise pipeline.

Sources: [src/x86/dnn_x86.h:43-81](), [src/cpu_support.h:34-52]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model_version](model_version)
- [torch/rnnoise/train_rnnoise.py](torch/rnnoise/train_rnnoise.py)
- [training/bin2hdf5.py](training/bin2hdf5.py)
- [training/rnn_train.py](training/rnn_train.py)

</details>



This document provides a technical overview of the RNNoise model training pipeline, detailing the process from data preparation through model deployment. The training pipeline converts speech and noise datasets into a deployable neural network model for real-time noise suppression.

For detailed information about specific components of the training pipeline:
- Feature extraction process: see [Feature Extraction](#4.1)
- PyTorch training implementation: see [Model Training with PyTorch](#4.2) 
- Model conversion to C: see [Model Conversion and Deployment](#4.3)

## Training Pipeline Overview

The RNNoise training pipeline follows a sequence of stages that transform raw audio data into an optimized noise suppression model:

```mermaid
flowchart TD
    A["Clean Speech Data"] --> C["Feature Extraction"]
    B["Noise Samples"] --> C
    C --> D["Feature Files (.f32)"]
    D --> E["PyTorch Training Script"]
    E --> F["Trained Model Checkpoints (.pth)"]
    F --> G["Model Conversion to C"]
    G --> H["model_version Hash Generation"]
    G --> I["RNNoise Library Integration"]
```

The training pipeline begins with the preparation of training data by combining clean speech samples with various noise types. These audio samples undergo feature extraction to create binary feature files. The PyTorch training script (`train_rnnoise.py`) processes these features to train a recurrent neural network model. The resulting model is then converted to C code for integration into the RNNoise library.

Sources: [torch/rnnoise/train_rnnoise.py:28-46](), [model_version:1-2]()

## Data Preparation and Feature Extraction

The training pipeline requires a dataset of processed features extracted from audio samples:

```mermaid
flowchart LR
    A["Audio Samples"] --> B["Signal Processing"]
    B --> C["Feature Extraction"]
    C --> D["Binary Feature Files (.f32)"]
    D --> E["RNNoiseDataset Class"]
    E --> F["Training Pipeline"]
```

The feature files created during extraction contain 98-dimensional vectors for each audio frame, structured as:
- First 65 dimensions: Input features derived from audio analysis
- Next 32 dimensions: Target gain values (ideal noise suppression)
- Final dimension: Voice Activity Detection (VAD) label

The `RNNoiseDataset` class loads these features from binary files and organizes them into sequences for training.

Sources: [torch/rnnoise/train_rnnoise.py:65-84](), [training/bin2hdf5.py:1-14]()

## Model Architecture

The RNNoise neural network model is designed to predict optimal gain values for noise suppression:

```mermaid
classDiagram
    class RNNoise {
        +forward(features, states)
        +predict_gain()
        +predict_vad()
        -cond_size: int
        -gru_size: int
    }
    
    class GRULayers {
        +states: list
        +process(input)
    }
    
    class OutputLayers {
        +gain_output: predict_gain()
        +vad_output: predict_vad()
    }
    
    RNNoise --> GRULayers : uses
    RNNoise --> OutputLayers : produces
```

The PyTorch model architecture is configured with two primary parameters:
- `cond_size`: Controls the conditioning size (default: 128)
- `gru_size`: Controls the GRU layer size (default: 384)

The model processes input features through recurrent layers to predict:
1. Gain values for frequency bands (noise suppression)
2. Voice activity detection probability

Sources: [torch/rnnoise/train_rnnoise.py:97-108]()

## Training Process

The training process uses PyTorch to optimize the RNNoise model parameters:

```mermaid
flowchart TD
    A["RNNoiseDataset.load_data()"] --> B["batch_processing"]
    B --> C["model.forward()"]
    C --> D["compute_loss()"]
    D --> E["loss.backward()"]
    E --> F["optimizer.step()"]
    F --> G["scheduler.step()"]
    G --> H["checkpoint_save()"]
```

Key components of the training implementation:

| Component | Description | Implementation |
|-----------|-------------|---------------|
| Dataset | Loads feature data from binary files | `RNNoiseDataset` class |
| Model | Neural network architecture | `rnnoise.RNNoise` model |
| Optimizer | Optimizes model parameters | `AdamW` with configurable learning rate |
| Loss Functions | Measures prediction errors | Gain loss and VAD loss functions |
| Learning Rate Scheduler | Adjusts learning rate | `LambdaLR` with decay factor |
| Checkpointing | Saves model state | Periodic `.pth` file saving |

The training process computes two types of losses:
1. **Gain Loss**: Measures the error in predicted gain values with perceptual weighting
2. **VAD Loss**: Measures the error in voice activity detection

Sources: [torch/rnnoise/train_rnnoise.py:120-178]()

## Training Configuration

The PyTorch training script provides a command-line interface with numerous parameters for customizing the training process:

```mermaid
classDiagram
    class TrainingArguments {
        +features: str
        +output: str
        +suffix: str
        +cuda_visible_devices: str
        +cond_size: int
        +gru_size: int
        +batch_size: int
        +lr: float
        +epochs: int
        +sequence_length: int
        +lr_decay: float
        +gamma: float
        +sparse: bool
    }
```

Important training parameters include:
- `batch_size`: Number of sequences processed in parallel (default: 128)
- `lr`: Learning rate (default: 1e-3)
- `epochs`: Number of training epochs (default: 200)
- `sequence_length`: Number of consecutive frames in a sequence (default: 2000)
- `gamma`: Perceptual exponent for loss calculation (default: 0.25)

Sources: [torch/rnnoise/train_rnnoise.py:38-61](), [torch/rnnoise/train_rnnoise.py:90-95]()

## Model Deployment

After training, the model is converted from PyTorch format to a C implementation for use in the RNNoise library:

```mermaid
flowchart LR
    A["Trained Model (.pth)"] --> B["Weight Extraction"]
    B --> C["C Weight Arrays"]
    C --> D["model_version SHA-256 Hash"]
    C --> E["Integration Methods"]
    E --> F["Static Embedding"]
    E --> G["Runtime Loading"]
    F --> H["librnnoise.so Library"]
    G --> H
```

The conversion process:
1. Extracts trained weights from PyTorch checkpoints
2. Converts them to C arrays compatible with the RNNoise runtime
3. Generates a SHA-256 hash stored in `model_version` to track model versions
4. Integrates the weights into the C library

The RNNoise library supports two deployment methods:
1. **Static Embedding**: Model weights compiled directly into the library
2. **Runtime Loading**: Model weights loaded from external files at runtime

Sources: [model_version:1-2]()

## Legacy Training System

For historical context, RNNoise also includes an older Keras-based training system that preceded the PyTorch implementation:

```mermaid
flowchart LR
    A["Feature Data"] --> B["bin2hdf5.py"]
    B --> C["HDF5 Dataset"]
    C --> D["Keras Model"]
    D --> E["trained_weights.hdf5"]
```

The Keras implementation uses a similar architecture but with different hyperparameters and training mechanisms. The feature data is first converted to HDF5 format using the `bin2hdf5.py` utility before being fed to the Keras training script.

Sources: [training/rnn_train.py:1-117](), [training/bin2hdf5.py:1-14]()

## Training Pipeline Command Line Interface

The PyTorch training script is invoked via command line:

```
python train_rnnoise.py features output [options]
```

Where:
- `features`: Path to feature file in .f32 format
- `output`: Directory where model checkpoints will be saved

The script creates an output directory structure with:
- `checkpoints/`: Directory containing model checkpoints saved during training
- `rnnoise_{suffix}_{epoch}.pth`: Checkpoint files with model weights and training state

Training progress is displayed with a progress bar showing:
- Current epoch
- Loss values (total loss, gain loss, VAD loss)

Sources: [torch/rnnoise/train_rnnoise.py:38-46](), [torch/rnnoise/train_rnnoise.py:174-178]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/dump_features_parallel.sh](scripts/dump_features_parallel.sh)
- [src/celt_lpc.c](src/celt_lpc.c)
- [src/celt_lpc.h](src/celt_lpc.h)
- [src/dump_features.c](src/dump_features.c)
- [src/dump_rnnoise_tables.c](src/dump_rnnoise_tables.c)
- [src/pitch.c](src/pitch.c)
- [src/pitch.h](src/pitch.h)
- [src/rnnoise_tables.c](src/rnnoise_tables.c)

</details>



This page documents the feature extraction component of the RNNoise training pipeline. Feature extraction is the process of converting raw audio signals into meaningful numerical representations (features) that can be used to train the neural network model for noise suppression. For information about using the trained model, see [Core Denoising System](#2), and for details on training the model with these features, see [Model Training with PyTorch](#4.2).

## Overview

The feature extraction process in RNNoise prepares training data by processing pairs of clean speech and noisy audio to generate input features and corresponding target gains. These features capture relevant characteristics of the audio signal in both time and frequency domains, enabling the neural network to learn the relationship between noisy audio features and the appropriate suppression gains.

```mermaid
flowchart LR
    subgraph "Feature Extraction Process"
        direction LR
        Speech["Clean Speech Files"] --> Mix["Audio Mixing & Processing"]
        Noise["Noise Files"] --> Mix
        FgNoise["Foreground Noise Files"] --> Mix
        RIR["Room Impulse Responses"] -.-> |"Optional"| Mix
        
        Mix --> Frame["Frame Analysis"]
        Frame --> Feature["Feature Computation"]
        Frame --> Target["Target Gain Calculation"]
        
        Feature --> Output["Output File"]
        Target --> Output
        VAD["Voice Activity Detection"] --> Output
    end
```

Sources: [src/dump_features.c]()

## Feature Extraction Tool

The feature extraction functionality is implemented in `dump_features.c`, with a parallel processing wrapper in `dump_features_parallel.sh`. The tool takes clean speech, background noise, and foreground noise as inputs and produces training data containing audio features and their corresponding ideal suppression gains.

### Command-line Usage

```
dump_features [-rir_list list] <speech> <noise> <fg_noise> <output> <count>
```

Parameters:
- `speech`: Path to clean speech audio file
- `noise`: Path to background noise audio file
- `fg_noise`: Path to foreground noise audio file
- `output`: Path to output feature file
- `count`: Number of training examples to generate
- `-rir_list list`: Optional list of room impulse response files for simulating reverberation

For faster processing on multi-core systems, the parallel wrapper can be used:

```
dump_features_parallel.sh <dump_features_path> <speech> <noise> <fg_noise> <output> <count> <rir_list>
```

Sources: [src/dump_features.c:295-499](), [scripts/dump_features_parallel.sh]()

## Feature Extraction Process

The feature extraction process contains several key stages:

```mermaid
flowchart TD
    subgraph "Feature Extraction Stages"
        A["Audio Data Loading"] --> B["Signal Conditioning"]
        B --> C["RIR Filtering (Optional)"]
        C --> D["Frame Processing"]
        D --> E1["Feature Extraction"]
        D --> E2["Target Gain Computation"]
        E1 --> F["Feature Output"]
        E2 --> F
    end
    
    subgraph "Signal Conditioning"
        SC1["Random Gain Adjustment"]
        SC2["Random Response Filters"]
        SC3["High-pass Filtering"]
        SC4["Voice Activity Detection"]
    end
    
    subgraph "Feature Extraction"
        FE1["FFT Analysis"]
        FE2["Band Energy Calculation"]
        FE3["Pitch Analysis"]
        FE4["Feature Vector Assembly"]
    end
```

Sources: [src/dump_features.c:366-490]()

### Audio Mixing and Conditioning

The tool performs the following steps to prepare the audio:

1. Load random segments from speech, noise, and foreground noise files
2. Apply random gains to each audio source
3. Apply random filter responses using biquad filters
4. Apply high-pass filtering to remove DC offset
5. Calculate RMS values and normalize signal levels
6. Optionally apply room impulse responses to simulate reverberation
7. Optionally apply 16-bit quantization and clipping effects for robustness

Sources: [src/dump_features.c:353-465]()

### Voice Activity Detection

A Viterbi algorithm is used to detect speech activity in the clean signal, which helps in two ways:
1. Creates realistic transitions between speech and silence
2. Provides voice activity detection (VAD) target labels for training

The VAD algorithm estimates the probability of speech presence in each frame based on energy levels and applies temporal smoothing through a hidden Markov model.

Sources: [src/dump_features.c:199-281]()

### Frame Analysis and Feature Computation

Each frame of audio undergoes the following processing:

1. **Frame Analysis**: The signal is divided into frames and processed using FFT to convert to the frequency domain
2. **Feature Computation**: A set of features is extracted from each frame, including:
   - Band energies (frequency-domain representation)
   - Pitch-related features
   - Spectral features and correlations

The `rnn_frame_analysis` and `rnn_compute_frame_features` functions handle this processing.

Sources: [src/dump_features.c:466-490]()

## Feature and Target Format

For each frame, the following data is written to the output file:

```
| Feature Vector (NB_FEATURES) | Gain Vector (NB_BANDS) | VAD Target (1) |
```

Where:
- `NB_FEATURES`: Number of input features for the neural network
- `NB_BANDS`: Number of frequency bands (for gain calculation)
- VAD Target: Binary value indicating speech presence

This creates a structured dataset that can be directly used for model training.

Sources: [src/dump_features.c:486-489]()

## Key Feature Components

### Frequency Analysis and Band Energy

The feature extraction uses FFT (Fast Fourier Transform) to analyze the frequency content of each frame. The energy in different frequency bands is calculated and used as a core component of the feature set.

```mermaid
flowchart LR
    subgraph "Frequency Analysis"
        Audio["Audio Frame"] --> FFT["Fast Fourier Transform (FFT)"]
        FFT --> SpectralAnalysis["Spectral Analysis"]
        SpectralAnalysis --> BandEnergy["Band Energy Computation"]
        BandEnergy --> Features["Feature Vector"]
    end
```

Sources: [src/dump_features.c:468-469]()

### Pitch Analysis

Pitch analysis is an important component of the feature extraction process, as it helps differentiate speech from noise:

```mermaid
flowchart TD
    subgraph "Pitch Analysis Pipeline"
        Audio["Audio Frame"] --> AutoCorr["Autocorrelation"]
        AutoCorr --> PitchSearch["Pitch Search"]
        PitchSearch --> PitchVerify["Pitch Verification"]
        PitchVerify --> PitchFeatures["Pitch Features"]
    end
```

The pitch analysis functions include:
- `rnn_autocorr`: Computes autocorrelation for LPC and pitch analysis
- `rnn_pitch_xcorr`: Efficient cross-correlation calculation
- `rnn_pitch_search`: Finds the pitch period using downsampled signal
- `rnn_remove_doubling`: Verifies pitch and removes pitch doubling errors

Sources: [src/pitch.c](), [src/pitch.h]()

### Linear Predictive Coding (LPC)

LPC analysis is used to model the spectral envelope of the signal, which is useful for characterizing the vocal tract response:

```mermaid
flowchart LR
    subgraph "LPC Analysis"
        Audio["Audio Frame"] --> WindowApply["Apply Window"]
        WindowApply --> AutoCorr["Autocorrelation"]
        AutoCorr --> LPC["LPC Coefficient Calculation"]
        LPC --> Features["Feature Vector"]
    end
```

The LPC-related functions include:
- `rnn_autocorr`: Computes autocorrelation coefficients
- `rnn_lpc`: Computes LPC coefficients from autocorrelation using the Levinson-Durbin algorithm

Sources: [src/celt_lpc.c](), [src/celt_lpc.h]()

## Data Preparation for Training

The feature extraction tool augments the training data in several ways to improve model robustness:

1. **Variable Signal Levels**: Random gain adjustments simulate different recording levels
2. **Random Filter Responses**: Biquad filters with random coefficients simulate different frequency responses from recording equipment
3. **Room Impulse Responses**: Optional RIR filtering simulates different acoustic environments
4. **Signal Degradation**: Optional clipping and quantization simulate digital recording artifacts
5. **Noise Mixing**: Different types and levels of noise are mixed with speech

This augmentation helps the model generalize to various real-world conditions.

Sources: [src/dump_features.c:385-465]()

## Implementation Details

### Room Impulse Response Handling

The feature extraction tool can optionally apply room impulse responses (RIRs) to simulate different acoustic environments:

```mermaid
flowchart LR
    subgraph "RIR Processing"
        RIRList["RIR List File"] --> LoadRIRs["Load RIR Files"]
        LoadRIRs --> FFTProcess["FFT Processing"]
        LoadRIRs --> EarlyReflection["Extract Early Reflections"]
        Audio["Audio Sequence"] --> ConvolveFull["Convolve with Full RIR"]
        Audio --> ConvolveEarly["Convolve with Early Reflections"]
    end
```

The RIR processing functions:
- `load_rir`: Loads a room impulse response file and transforms it to frequency domain
- `load_rir_list`: Loads multiple RIR files from a list
- `rir_filter_sequence`: Applies RIR filtering to an audio sequence

Sources: [src/dump_features.c:51-144]()

### Random Signal Processing

To create diverse training data, several random signal processing techniques are applied:

```mermaid
flowchart TD
    subgraph "Random Signal Processing"
        RandomGain["Random Gain"]
        RandomFilter["Random Filter Response"]
        RandomPosition["Random File Position"]
        RandomReverberation["Random Reverberation"]
        RandomQuantization["Random Quantization"]
        RandomClipping["Random Clipping"]
    end
```

Functions for randomization:
- `rand_lcg`, `uni_rand`, `randf`: Random number generation utilities
- `rand_resp`, `rand_filt`: Functions to generate random filter responses

Sources: [src/dump_features.c:146-183]()

## Integration with Training Pipeline

The feature extraction is a critical step in the RNNoise training pipeline:

```mermaid
flowchart LR
    subgraph "RNNoise Training Pipeline"
        direction LR
        Data["Audio Data Collection"] --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> Training["PyTorch Model Training"]
        Training --> ModelConversion["Model Conversion to C"]
        ModelConversion --> Deployment["Deployment in RNNoise Library"]
    end
```

The output of the feature extraction process is used directly by the PyTorch training scripts to train the neural network model. For details on model training, see [Model Training with PyTorch](#4.2).

Sources: [src/dump_features.c]()

---

# Page: Model Training with PyTorch

# Model Training with PyTorch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [torch/rnnoise/rnnoise.py](torch/rnnoise/rnnoise.py)
- [torch/rnnoise/train_rnnoise.py](torch/rnnoise/train_rnnoise.py)
- [torch/sparsification/__init__.py](torch/sparsification/__init__.py)
- [torch/sparsification/common.py](torch/sparsification/common.py)
- [torch/sparsification/gru_sparsifier.py](torch/sparsification/gru_sparsifier.py)

</details>



This document details the PyTorch-based training infrastructure used to train the neural network models employed by RNNoise for noise suppression. It covers the model architecture, training process, loss functions, and sparsification mechanisms used to create efficient models suitable for real-time audio processing. For information about the feature extraction process that prepares data for training, see [Feature Extraction](#4.1). For details on converting trained models to C implementations, see [Model Conversion and Deployment](#4.3).

## 1. PyTorch Training Overview

The RNNoise model training system uses PyTorch to train recurrent neural networks that predict optimal gain values for different frequency bands to suppress noise while preserving speech. The training pipeline processes pre-extracted features from audio data, trains a model using a specialized loss function, and supports model sparsification to reduce computational complexity.

```mermaid
flowchart LR
    subgraph "Training Input"
        F["Feature Files (.f32)"]
    end
    
    subgraph "Training Pipeline"
        D["RNNoiseDataset"] --> TR["Training Loop"]
        M["RNNoise Model"] --> TR
        O["Optimizer (AdamW)"] --> TR
        LR["Learning Rate Scheduler"] --> TR
        L["Loss Functions"] --> TR
    end
    
    subgraph "Training Output"
        CP["Model Checkpoints (.pth)"]
    end
    
    subgraph "Optional Components"
        S["Sparsification"]
    end
    
    F --> D
    TR --> CP
    TR --> S
    S --> M
```

Sources: [torch/rnnoise/train_rnnoise.py:28-178](). 

## 2. Neural Network Architecture

The RNNoise neural network is implemented as a PyTorch model that combines convolutional layers and GRU (Gated Recurrent Unit) layers to process audio features and predict gains for noise suppression.

### 2.1 Model Structure

```mermaid
classDiagram
    class RNNoise {
        +forward(features, states): gain, vad, new_states
        +sparsify(): None
        -conv1: Conv1d
        -conv2: Conv1d
        -gru1: GRU
        -gru2: GRU
        -gru3: GRU
        -dense_out: Linear
        -vad_dense: Linear
    }

    class GRUSparsifier {
        +step(): None
    }

    RNNoise --> GRUSparsifier: uses
```

The neural network consists of:

1. **Input Layer**: Accepts feature vectors with 65 dimensions by default
2. **Convolutional Layers**: Two 1D convolutional layers with tanh activation
3. **GRU Layers**: Three sequential GRU layers for temporal modeling
4. **Output Layers**:
   - A gain prediction layer with sigmoid activation
   - A Voice Activity Detection (VAD) layer with sigmoid activation

Default Architecture Parameters:
- Input dimension: 65 features
- Output dimension: 32 gain values
- Conditioning size (conv1): 128 units
- GRU hidden size: 384 units

Sources: [torch/rnnoise/rnnoise.py:58-109]()

### 2.2 Data Flow Through the Model

```mermaid
flowchart TB
    In["Input Features
    (batch_size, seq_len, 65)"] --> Conv1["Conv1D Layer
    (cond_size filters)"]
    Conv1 --> Conv2["Conv1D Layer
    (gru_size filters)"]
    Conv2 --> G1["GRU Layer 1
    (gru_size units)"]
    G1 --> G2["GRU Layer 2
    (gru_size units)"]
    G2 --> G3["GRU Layer 3
    (gru_size units)"]
    
    Conv2 --> Cat["Concatenation"]
    G1 --> Cat
    G2 --> Cat
    G3 --> Cat
    
    Cat --> DO["Dense Output Layer"]
    Cat --> VD["VAD Dense Layer"]
    
    DO --> Gain["Gain Output
    (batch_size, seq_len, 32)"]
    VD --> VAD["VAD Output
    (batch_size, seq_len, 1)"]
```

During the forward pass, each input sequence passes through the convolutional and GRU layers. The outputs from the convolutional layer and all three GRU layers are concatenated and fed to two separate output layers to predict gain values and voice activity detection probability.

Sources: [torch/rnnoise/rnnoise.py:86-109]()

## 3. Training Process

### 3.1 Dataset Preparation

The `RNNoiseDataset` class reads features from binary files (`.f32` format) and organizes them into batches for training:

```mermaid
classDiagram
    class RNNoiseDataset {
        +__init__(features_file, sequence_length)
        +__len__(): int
        +__getitem__(index): features, gain, vad
        -data: numpy.memmap
        -sequence_length: int
        -nb_sequences: int
    }
```

Key aspects of the dataset:
- Features are stored in a memory-mapped file for efficient access
- Each feature vector has 98 dimensions:
  - First 65 dimensions: Input features
  - Next 32 dimensions: Target gain values
  - Final dimension: VAD target
- Training data is organized into sequences of configurable length (default: 2000)

Sources: [torch/rnnoise/train_rnnoise.py:65-84]()

### 3.2 Training Loop and Loss Functions

The training process uses specialized loss functions that account for the perceptual importance of different errors:

1. **Gain Loss**: Measures the error in gain prediction with special handling for voiced segments
   ```python
   e = pred_gain**gamma - target_gain**gamma
   gain_loss = torch.mean((1+5.*vad)*mask(gain)*(e**2))
   ```

2. **VAD Loss**: Binary cross-entropy loss for voice activity detection
   ```python
   vad_loss = torch.mean(torch.abs(2*vad-1)*(-vad*torch.log(.01+pred_vad) - (1-vad)*torch.log(1.01-pred_vad)))
   ```

3. **Combined Loss**: Weighted combination of gain and VAD loss
   ```python
   loss = gain_loss + .001*vad_loss
   ```

Key training parameters (configurable via command-line arguments):
- Batch size: Default 128
- Learning rate: Default 1e-3
- Epochs: Default 200
- Sequence length: Default 2000
- Learning rate decay: Default 5e-5
- Perceptual exponent (gamma): Default 0.25

Sources: [torch/rnnoise/train_rnnoise.py:128-171]()

### 3.3 Training Execution Flow

```mermaid
sequenceDiagram
    participant DL as DataLoader
    participant M as RNNoise Model
    participant O as Optimizer
    participant S as Scheduler
    participant SP as Sparsifier
    
    loop For each epoch
        loop For each batch
            DL->>M: features, gain, vad
            M->>M: forward pass
            M->>M: compute loss
            M->>M: backward pass
            M->>O: optimizer.step()
            activate SP
            O->>SP: sparsify()
            deactivate SP
            O->>S: scheduler.step()
        end
        M->>M: save checkpoint
    end
```

Training proceeds through epochs, with each epoch processing the entire dataset in batches. After each batch, the model is updated through backpropagation, and the learning rate is adjusted by the scheduler. If enabled, sparsification is applied periodically to reduce model complexity.

Sources: [torch/rnnoise/train_rnnoise.py:128-178]()

## 4. Model Sparsification

RNNoise employs a sparsification technique to reduce the computational complexity of the trained model while maintaining performance quality.

### 4.1 Sparsification Mechanism

The `GRUSparsifier` class progressively sparsifies the GRU weight matrices during training by:

1. Dividing weight matrices into blocks of specified size
2. Calculating the energy (sum of squared values) in each block
3. Retaining only blocks with the highest energy values
4. Setting other blocks to zero

```mermaid
flowchart TB
    W["Weight Matrix"] --> B["Divide into Blocks"]
    B --> E["Calculate Block Energy"]
    E --> S["Sort Blocks by Energy"]
    S --> T["Retain Top-k Blocks"]
    T --> M["Create Mask"]
    M --> A["Apply Mask to Weights"]
    A --> SW["Sparsified Weights"]
```

The sparsification is applied separately to input weights (`W_ir`, `W_iz`, `W_in`) and recurrent weights (`W_hr`, `W_hz`, `W_hn`) of each GRU layer.

Sources: [torch/sparsification/gru_sparsifier.py:35-168](), [torch/sparsification/common.py:32-89]()

### 4.2 Sparsification Configuration

The RNNoise model's default sparsification parameters:

| Weight Matrix | Target Density | Block Size | Keep Diagonal |
|---------------|---------------|------------|---------------|
| W_hr (reset gate, recurrent) | 0.3 | [8, 4] | True |
| W_hz (update gate, recurrent) | 0.2 | [8, 4] | True |
| W_hn (new gate, recurrent) | 0.5 | [8, 4] | True |
| W_ir (reset gate, input) | 0.3 | [8, 4] | False |
| W_iz (update gate, input) | 0.2 | [8, 4] | False |
| W_in (new gate, input) | 0.5 | [8, 4] | False |

Sparsification timing parameters:
- `sparsify_start`: Training step to begin sparsification (6000)
- `sparsify_stop`: Training step to complete sparsification (20000)
- `sparsify_interval`: Steps between sparsification updates (100)
- `sparsify_exponent`: Controls the sparsification schedule (3)

Sources: [torch/rnnoise/rnnoise.py:38-50](), [torch/rnnoise/rnnoise.py:76-79]()

## 5. Checkpoint Management and Model Export

### 5.1 Checkpoint Saving

During training, model checkpoints are saved after each epoch:

```python
checkpoint_path = os.path.join(checkpoint_dir, f'rnnoise{args.suffix}_{epoch}.pth')
checkpoint['state_dict'] = model.state_dict()
checkpoint['loss'] = running_loss / len(dataloader)
checkpoint['epoch'] = epoch
torch.save(checkpoint, checkpoint_path)
```

Each checkpoint contains:
- Model state dictionary (weights and biases)
- Training loss
- Epoch number
- Model architecture parameters

Checkpoints can be used to:
- Resume training from a specific point
- Evaluate model performance
- Export the trained model for deployment

Sources: [torch/rnnoise/train_rnnoise.py:173-178]()

### 5.2 Model Loading

Training can be resumed from a previous checkpoint:

```python
if type(args.initial_checkpoint) != type(None):
    checkpoint = torch.load(args.initial_checkpoint, map_location='cpu')
    model.load_state_dict(checkpoint['state_dict'], strict=False)
```

This functionality allows for:
- Continuing training after interruption
- Fine-tuning pre-trained models
- Experimentation with different training configurations

Sources: [torch/rnnoise/train_rnnoise.py:110-112]()

## 6. Command-Line Interface

The training script provides a comprehensive command-line interface for configuring the training process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `features` | Path to feature file in .f32 format | (Required) |
| `output` | Path to output folder | (Required) |
| `--suffix` | Model name suffix | "" |
| `--cuda-visible-devices` | GPU selection | None |
| `--cond-size` | First conditioning size | 128 |
| `--gru-size` | GRU hidden size | 384 |
| `--batch-size` | Batch size | 128 |
| `--lr` | Learning rate | 1e-3 |
| `--epochs` | Number of training epochs | 200 |
| `--sequence-length` | Sequence length | 2000 |
| `--lr-decay` | Learning rate decay factor | 5e-5 |
| `--initial-checkpoint` | Initial checkpoint | None |
| `--gamma` | Perceptual exponent | 0.25 |
| `--sparse` | Enable sparsification | False |

Example command:
```
python train_rnnoise.py features.f32 ./output --gru-size 384 --epochs 300 --lr 0.001 --sparse
```

Sources: [torch/rnnoise/train_rnnoise.py:38-61]()

## 7. Integration with RNNoise Architecture

The PyTorch training system is designed to work seamlessly with the broader RNNoise framework:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        FE["Feature Extraction"]
    end
    
    subgraph "Model Training"
        PT["PyTorch Training"]
        SP["Sparsification"]
    end
    
    subgraph "Model Deployment"
        MC["Model Conversion"]
        RI["RNNoise Implementation"]
    end
    
    FE --> PT
    PT --> SP
    SP --> PT
    PT --> MC
    MC --> RI
```

The PyTorch training subsystem takes feature data from the feature extraction process, trains and sparsifies a model, and produces checkpoint files that can be converted to a format usable by the C implementation of RNNoise.

Sources: [torch/rnnoise/train_rnnoise.py:28-178](), [torch/rnnoise/rnnoise.py:58-109]()

---

# Page: Model Conversion and Deployment

# Model Conversion and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autogen.sh](autogen.sh)
- [download_model.sh](download_model.sh)
- [model_version](model_version)
- [training/dump_rnn.py](training/dump_rnn.py)

</details>



This page explains how trained neural network models are converted from PyTorch/Keras to C code for deployment in the RNNoise library. For information about training the models, see [Model Training with PyTorch](#4.2).

## Overview

The RNNoise system requires neural network models to be available in C format for efficient real-time processing. This conversion step bridges the gap between the training environment (using deep learning frameworks) and the deployment environment (C library).

```mermaid
flowchart LR
    A["Trained Model (.h5)"] --> B["dump_rnn.py Converter"]
    B --> C["C Model Implementation (.c)"]
    B --> D["Model Text Description (.txt)"]
    C --> E["Compilation into RNNoise Library"]
    F["Pre-trained Model File"] --> G["Runtime Model Loading"]
```

Sources: [training/dump_rnn.py:1-108](), [download_model.sh:1-31]()

## Model Conversion Process

The conversion from a trained Keras model to C implementation is handled by the `dump_rnn.py` script. This script extracts the model architecture, weights, and biases, and generates corresponding C structures.

```mermaid
flowchart TD
    A["Load Keras Model"] --> B["Process Each Layer"]
    B --> C["Extract Weights & Biases"]
    C --> D["Quantize Values"]
    D --> E["Generate C Structures"]
    E --> F["Write C Source File"]
    E --> G["Write Text Description"]
```

The script takes four command-line arguments:
1. Path to the Keras model file (.h5)
2. Output C source file path
3. Output text description file path
4. Model name identifier (used in the C struct naming)

Sources: [training/dump_rnn.py:78-107]()

## Weight Quantization

A key optimization during conversion is the quantization of model weights to improve runtime performance and reduce memory usage.

```mermaid
flowchart LR
    A["Float Weight Value"] --> B["Multiply by 256"]
    B --> C["Round to Integer"]
    C --> D["Clamp to Max 127"]
    D --> E["Store as 8-bit Value (rnn_weight)"]
```

This process converts floating-point weights to 8-bit fixed-point representation, significantly reducing memory requirements while maintaining acceptable accuracy.

Sources: [training/dump_rnn.py:15-34]()

## C Implementation Structure

The converted model in C consists of layer definitions organized in a structured format:

```mermaid
classDiagram
    class RNNModel {
        +layer_sizes[]
        +layer_pointers[]
    }
    
    class DenseLayer {
        +bias[]
        +weights[]
        +input_size
        +output_size
        +activation_type
    }
    
    class GRULayer {
        +bias[]
        +weights[]
        +recurrent_weights[]
        +input_size
        +units
        +activation_type
    }
    
    RNNModel "1" --> "*" DenseLayer : contains
    RNNModel "1" --> "*" GRULayer : contains
```

Each layer type has its own structure with appropriate fields for weights, biases, dimensions, and activation functions.

Sources: [training/dump_rnn.py:36-69](), [training/dump_rnn.py:95-100]()

## Layer-Specific Handling

The conversion process handles different layer types differently:

### Dense Layers
- Structure defined with weights, biases, input/output dimensions, and activation type
- Generated C code creates a `DenseLayer` struct

```c
static const DenseLayer layer_name = {
   layer_name_bias,
   layer_name_weights,
   input_size, output_size, ACTIVATION_TYPE
};
```

### GRU Layers
- Additional recurrent weights are included
- Units (state size) calculated from weight dimensions
- Generated C code creates a `GRULayer` struct

```c
static const GRULayer layer_name = {
   layer_name_bias,
   layer_name_weights,
   layer_name_recurrent_weights,
   input_size, units, ACTIVATION_TYPE
};
```

Sources: [training/dump_rnn.py:36-69]()

## Model Text Description Format

Along with the C source file, the conversion also produces a text description file with this format:

```
rnnoise-nu model file version 1
input_size output_size activation_type
weight1 weight2 weight3 ...
bias1 bias2 bias3 ...
...
```

This format enables easier inspection of model parameters and can be used for model verification.

Sources: [training/dump_rnn.py:82-89]()

## Deployment Options

RNNoise supports two primary deployment methods:

### 1. Embedded Model

```mermaid
flowchart LR
    A["Converted C Model"] --> B["Compile into RNNoise Library"]
    B --> C["Application with Embedded Model"]
```

The model is compiled directly into the library, creating a self-contained binary with no external dependencies.

### 2. Runtime Model Loading

```mermaid
flowchart LR
    A["Model File"] --> B["rnnoise_model_from_file()"]
    B --> C["DenoiseState with Custom Model"]
    D["RNNoise Library"] --> E["rnnoise_create(model)"]
    C --> E
```

Models can be loaded at runtime from external files, enabling model updates without recompilation.

Sources: [download_model.sh:1-31]()

## Pre-trained Model Management

RNNoise includes a system for downloading and verifying pre-trained models.

```mermaid
flowchart TD
    A["Read Hash from model_version"] --> B["Check if Model Exists Locally"]
    B -->|"Not Found"| C["Download from Remote Server"]
    C --> D["Verify SHA-256 Checksum"]
    D -->|"Valid"| E["Extract Model Data"]
    D -->|"Invalid"| F["Abort with Error"]
    B -->|"Found"| G["Use Local Copy"]
```

The `download_model.sh` script:
1. Reads the expected hash from the `model_version` file
2. Downloads the model if not found locally
3. Verifies the SHA-256 checksum
4. Extracts the model data if valid

This process ensures the correct model version is available for the library.

Sources: [download_model.sh:1-31](), [model_version:1-2]()

## Build System Integration

The model download process is integrated with the RNNoise build system:

```mermaid
flowchart LR
    A["./autogen.sh"] --> B["./download_model.sh"]
    B --> C["autoreconf -isf"]
    C --> D["Configure & Build"]
```

The `autogen.sh` script calls `download_model.sh` to ensure a valid model is available during the build process.

Sources: [autogen.sh:8-8]()

## Deploying Custom Models

To deploy a custom-trained model:

1. Export your trained Keras model as an .h5 file
2. Convert it using `dump_rnn.py`:
   ```
   python training/dump_rnn.py model.h5 rnn_data.c rnn_data.txt model_name
   ```
3. Either:
   - Compile the generated C file into the RNNoise library
   - Use the text description file for runtime loading

This workflow allows for customization to specific noise conditions or applications.

Sources: [training/dump_rnn.py:1-108]()

## Technical Implementation Details

The `dump_rnn.py` script performs several key operations:

1. **Model Loading**: Loads a saved Keras model with support for custom loss functions
2. **Layer Iteration**: Processes each layer that contains weights
3. **Weight Extraction**: Extracts and quantizes weights and biases
4. **C Code Generation**: Generates structured C code with appropriate type definitions
5. **RNN Model Construction**: Creates an `RNNModel` struct that contains all layers

The script also handles activation functions, mapping Keras activations to their C equivalents (SIGMOID, RELU, or TANH).

Sources: [training/dump_rnn.py:1-108]()

## Performance Considerations

The model conversion includes optimizations for efficient runtime performance:

1. **8-bit Quantization**: Reduces memory usage by approximately 75% compared to 32-bit floats
2. **Structured Memory Layout**: Organizes weights for efficient access patterns
3. **Activation Function Mapping**: Uses optimized C implementations of activation functions

These optimizations make RNNoise suitable for real-time applications on devices with limited computational resources.

Sources: [training/dump_rnn.py:15-34]()

---

# Page: Library API Reference

# Library API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rnnoise_demo.c](examples/rnnoise_demo.c)
- [include/rnnoise.h](include/rnnoise.h)
- [src/common.h](src/common.h)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the public API of the RNNoise library. It covers all functions and data types exposed by the library, their parameters, return values, and proper usage patterns. This reference is intended for developers integrating RNNoise's noise suppression capabilities into their applications.

For information about the core denoising system implementation, see [Core Denoising System](#2).

Sources: [include/rnnoise.h:1-132]()

## API Overview

The RNNoise API is designed to be simple and straightforward, focusing on three main operations:

1. Initialization (creating denoising state)
2. Frame processing (denoising audio frames)
3. Cleanup (releasing resources)

The API also provides optional functionality for loading custom neural network models.

### API Data Structures

```mermaid
classDiagram
    class "DenoiseState" {
        <<opaque struct>>
        Internal state for noise suppression
    }
    
    class "RNNModel" {
        <<opaque struct>>
        Neural network model data
    }
    
    "DenoiseState" --> "RNNModel" : references
```

Sources: [include/rnnoise.h:51-52]()

## Function Categories

The RNNoise API functions can be grouped into three main categories:

### API Function Categories

```mermaid
flowchart TB
    subgraph "RNNoise API"
        direction TB
        A["Memory Management"] --> A1["rnnoise_get_size()"]
        A --> A2["rnnoise_init()"]
        A --> A3["rnnoise_create()"]
        A --> A4["rnnoise_destroy()"]
        
        B["Audio Processing"] --> B1["rnnoise_get_frame_size()"]
        B --> B2["rnnoise_process_frame()"]
        
        C["Model Management"] --> C1["rnnoise_model_from_buffer()"]
        C --> C2["rnnoise_model_from_file()"]
        C --> C3["rnnoise_model_from_filename()"]
        C --> C4["rnnoise_model_free()"]
    end
```

Sources: [include/rnnoise.h:57-125]()

## Typical API Usage Pattern

Below is the typical sequence for using the RNNoise API:

### API Usage Flow

```mermaid
sequenceDiagram
    participant "App" as Application
    participant "API" as RNNoise API
    participant "DS" as DenoiseState
    participant "RM" as RNNModel
    
    Note over "App": Initialization Phase
    
    opt Load Custom Model
        "App"->>+"API": rnnoise_model_from_filename("model.bin")
        "API"->>+"RM": Create and load
        "RM"-->>-"API": Model loaded
        "API"-->>-"App": Return RNNModel pointer
    end
    
    "App"->>+"API": rnnoise_create(model)
    "API"->>+"DS": Allocate and initialize
    "DS"-->>-"API": Initialization complete
    "API"-->>-"App": Return DenoiseState pointer
    
    Note over "App": Processing Phase
    
    loop For each audio frame
        "App"->>+"API": rnnoise_process_frame(st, out, in)
        "API"->>+"DS": Process frame
        "DS"-->>-"API": Return processed data
        "API"-->>-"App": Return VAD probability
    end
    
    Note over "App": Cleanup Phase
    
    "App"->>+"API": rnnoise_destroy(st)
    "API"->>+"DS": Free resources
    "DS"-->>-"API": Resources freed
    "API"-->>-"App": Complete
    
    opt If custom model was used
        "App"->>+"API": rnnoise_model_free(model)
        "API"->>+"RM": Free resources
        "RM"-->>-"API": Resources freed
        "API"-->>-"App": Complete
    end
```

Sources: [include/rnnoise.h:80-125](), [examples/rnnoise_demo.c:33-68]()

## Memory Management Functions

### rnnoise_get_size

```c
int rnnoise_get_size(void);
```

Returns the size of the `DenoiseState` structure in bytes.

**Returns:**
- Size of `DenoiseState` in bytes.

**Usage:**
Useful when manually allocating memory for a `DenoiseState` object.

Sources: [include/rnnoise.h:57]()

### rnnoise_init

```c
int rnnoise_init(DenoiseState *st, RNNModel *model);
```

Initializes a pre-allocated `DenoiseState` structure.

**Parameters:**
- `st`: Pointer to a pre-allocated `DenoiseState` structure.
- `model`: Pointer to an `RNNModel` to use, or NULL to use the default model.

**Returns:**
- 0 on success.

**Usage:**
Use when you want to allocate the `DenoiseState` yourself rather than using `rnnoise_create()`.

Sources: [include/rnnoise.h:71]()

### rnnoise_create

```c
DenoiseState *rnnoise_create(RNNModel *model);
```

Allocates and initializes a new `DenoiseState`.

**Parameters:**
- `model`: Pointer to an `RNNModel` to use, or NULL to use the default model.

**Returns:**
- Pointer to the newly created `DenoiseState` on success.
- NULL on failure.

**Usage:**
The standard way to create a new denoising instance.

Sources: [include/rnnoise.h:80]()

### rnnoise_destroy

```c
void rnnoise_destroy(DenoiseState *st);
```

Frees a `DenoiseState` created by `rnnoise_create()`.

**Parameters:**
- `st`: Pointer to the `DenoiseState` to free.

**Usage:**
Must be called for any `DenoiseState` created with `rnnoise_create()` to avoid memory leaks.

Sources: [include/rnnoise.h:87]()

## Audio Processing Functions

### rnnoise_get_frame_size

```c
int rnnoise_get_frame_size(void);
```

Returns the number of samples processed by `rnnoise_process_frame()` at a time.

**Returns:**
- Number of samples per frame (typically 480 for 10ms at 48kHz).

**Usage:**
Used to allocate appropriate buffer sizes for processing.

Sources: [include/rnnoise.h:62]()

### rnnoise_process_frame

```c
float rnnoise_process_frame(DenoiseState *st, float *out, const float *in);
```

Processes a frame of audio, removing noise.

**Parameters:**
- `st`: Pointer to the `DenoiseState`.
- `out`: Output buffer for denoised samples (must be at least `rnnoise_get_frame_size()` large).
- `in`: Input buffer containing noisy samples (must be at least `rnnoise_get_frame_size()` large).

**Returns:**
- Voice activity detection (VAD) probability between 0 and 1.

**Usage:**
The core function for processing audio frames.

Sources: [include/rnnoise.h:94]()

## Model Management Functions

### rnnoise_model_from_buffer

```c
RNNModel *rnnoise_model_from_buffer(const void *ptr, int len);
```

Loads a model from a memory buffer.

**Parameters:**
- `ptr`: Pointer to the buffer containing the model data.
- `len`: Length of the buffer in bytes.

**Returns:**
- Pointer to the loaded `RNNModel` on success.
- NULL on failure.

**Usage:**
Useful for loading models from memory rather than files.

**Note:**
The buffer must remain valid until after the returned model is destroyed.

Sources: [include/rnnoise.h:102]()

### rnnoise_model_from_file

```c
RNNModel *rnnoise_model_from_file(FILE *f);
```

Loads a model from an opened file.

**Parameters:**
- `f`: Pointer to an opened FILE.

**Returns:**
- Pointer to the loaded `RNNModel` on success.
- NULL on failure.

**Usage:**
Use when you already have an open file handle.

**Note:**
The file must not be closed until after the returned model is destroyed.

Sources: [include/rnnoise.h:111]()

### rnnoise_model_from_filename

```c
RNNModel *rnnoise_model_from_filename(const char *filename);
```

Loads a model from a file specified by name.

**Parameters:**
- `filename`: Path to the model file.

**Returns:**
- Pointer to the loaded `RNNModel` on success.
- NULL on failure.

**Usage:**
The most straightforward way to load a custom model.

Sources: [include/rnnoise.h:118]()

### rnnoise_model_free

```c
void rnnoise_model_free(RNNModel *model);
```

Frees a custom model loaded with the model loading functions.

**Parameters:**
- `model`: Pointer to the model to free.

**Usage:**
Must be called for any custom model to avoid memory leaks. Ensure all `DenoiseState` instances using the model are freed first.

Sources: [include/rnnoise.h:125]()

## Audio Processing Pipeline

The following diagram illustrates how audio data flows through the RNNoise processing pipeline when calling `rnnoise_process_frame()`:

### Processing Pipeline

```mermaid
flowchart LR
    A["Input Buffer\n(noisy audio)"] --> B["rnnoise_process_frame()"]
    B --> C["Frame Analysis\nFFT/Features"]
    C --> D["RNN Model Processing"]
    D --> E["Gain Computation"]
    E --> F["Frame Synthesis"]
    F --> G["Output Buffer\n(denoised audio)"]
    D --> H["VAD Probability"]
    H --> I["Return Value"]
```

Sources: [include/rnnoise.h:94]()

## Memory Allocation Notes

The RNNoise library uses internal memory allocation functions that can be overridden if needed. By default, these functions use standard `malloc()` and `free()` from the C standard library:

```c
static RNN_INLINE void *rnnoise_alloc(size_t size)
{
   return malloc(size);
}

static RNN_INLINE void rnnoise_free(void *ptr)
{
   free(ptr);
}
```

If your application has special memory allocation requirements, you can override these functions by defining `OVERRIDE_RNNOISE_ALLOC` and `OVERRIDE_RNNOISE_FREE` before including the RNNoise headers.

Sources: [src/common.h:13-28]()

## Usage Example

Here's a complete example demonstrating how to use the RNNoise API to process an audio file:

```c
#include <stdio.h>
#include "rnnoise.h"

#define FRAME_SIZE 480

int main(int argc, char **argv) {
    int i;
    int first = 1;
    float x[FRAME_SIZE];
    FILE *f1, *fout;
    DenoiseState *st;
    
    // Create a denoiser instance with the default model
    st = rnnoise_create(NULL);
    
    // Alternative: Load a custom model
    // RNNModel *model = rnnoise_model_from_filename("weights.bin");
    // st = rnnoise_create(model);
    
    if (argc != 3) {
        fprintf(stderr, "usage: %s <noisy speech> <output denoised>\n", argv[0]);
        return 1;
    }
    
    f1 = fopen(argv[1], "rb");
    fout = fopen(argv[2], "wb");
    
    // Process the audio file frame by frame
    while (1) {
        short tmp[FRAME_SIZE];
        fread(tmp, sizeof(short), FRAME_SIZE, f1);
        if (feof(f1)) break;
        
        // Convert from short to float
        for (i = 0; i < FRAME_SIZE; i++) x[i] = tmp[i];
        
        // Process the frame
        rnnoise_process_frame(st, x, x);
        
        // Convert back to short
        for (i = 0; i < FRAME_SIZE; i++) tmp[i] = x[i];
        
        // Skip the first frame (contains initialization artifacts)
        if (!first) fwrite(tmp, sizeof(short), FRAME_SIZE, fout);
        first = 0;
    }
    
    // Clean up
    rnnoise_destroy(st);
    fclose(f1);
    fclose(fout);
    
    // If a custom model was used:
    // rnnoise_model_free(model);
    
    return 0;
}
```

Sources: [examples/rnnoise_demo.c:33-68]()

## Implementation Details and Thread Safety

- The RNNoise API is not explicitly thread-safe. Each `DenoiseState` should be used by only one thread at a time.
- Multiple instances of `DenoiseState` can be used concurrently in different threads.
- The audio frame size is fixed at 480 samples, which corresponds to 10ms of audio at 48kHz.
- The library uses a combination of FFT-based processing and neural networks to achieve noise suppression.
- The default model is embedded in the library and does not require loading external files.

## Memory Management Best Practices

- Always call `rnnoise_destroy()` for any `DenoiseState` created with `rnnoise_create()`.
- Always call `rnnoise_model_free()` for any custom model after all `DenoiseState` instances using it have been destroyed.
- When using `rnnoise_model_from_buffer()`, the buffer must remain valid until the model is freed.
- When using `rnnoise_model_from_file()`, the file must not be closed until the model is freed.

## Platform-Specific Considerations

The API includes support for platform-specific export declarations through the `RNNOISE_EXPORT` macro. This ensures proper symbol exporting on different platforms:

- On Windows with DLL_EXPORT defined: `__declspec(dllexport)`
- On GCC/compatible compilers: `__attribute__ ((visibility ("default")))`
- Default: empty macro (no special declaration)

Sources: [include/rnnoise.h:37-49]()

---

# Page: Build System and Compilation

# Build System and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [m4/attributes.m4](m4/attributes.m4)
- [rnnoise-uninstalled.pc.in](rnnoise-uninstalled.pc.in)
- [rnnoise.pc.in](rnnoise.pc.in)
- [src/compile.sh](src/compile.sh)
- [src/cpu_support.h](src/cpu_support.h)
- [src/x86/dnn_x86.h](src/x86/dnn_x86.h)
- [src/x86/nnet_avx2.c](src/x86/nnet_avx2.c)
- [src/x86/nnet_sse4_1.c](src/x86/nnet_sse4_1.c)

</details>



This page explains how to build and customize the RNNoise library from source code. It covers the build system organization, configuration options, compilation processes, and architecture-specific optimizations. For information about installing and using the prebuilt library, see [Installation and Quick Start](#1.1).

## Build System Overview

RNNoise uses the GNU Autotools build system (Autoconf, Automake, and Libtool) for configuration and compilation. This provides a flexible and portable build process across different platforms.

```mermaid
flowchart TD
    A["configure.ac"] --> B["configure script (generated)"]
    C["Makefile.am"] --> D["Makefile.in (generated)"]
    E["m4 macros"] --> B
    B --> F["config.h"]
    B --> G["Makefile"]
    D --> G
    G --> H["Build Targets"]
    H --> H1["librnnoise.la (shared library)"]
    H --> H2["rnnoise_demo (example program)"]
    H --> H3["docs (API documentation)"]
    H --> H4["dump_features & dump_weights_blob (training tools)"]
```

Sources: [Makefile.am](), [configure.ac](), [m4/attributes.m4]()

## Prerequisites

Before building RNNoise, you need to have the following tools installed:

| Requirement | Purpose |
|-------------|---------|
| C Compiler (gcc/clang) | Compiles the source code |
| GNU Autotools | Build system (autoconf, automake, libtool) |
| Make | Build automation tool |
| Doxygen (optional) | For generating API documentation |
| pkg-config | For managing library compilation flags |

## Basic Build Process

The standard build process follows the typical Autotools workflow:

```mermaid
sequenceDiagram
    participant User
    participant Autogen as "./autogen.sh (if from git)"
    participant Configure as "./configure"
    participant Make as "make"
    participant Install as "make install"
    
    User->>Autogen: Run autogen.sh
    Note over Autogen: Generates configure script<br>and other build files
    User->>Configure: Configure with options
    Note over Configure: Checks system requirements<br>and creates Makefile
    Configure-->>User: Configuration results
    User->>Make: Build library and tools
    Make-->>User: Compilation complete
    User->>Install: Install to system
    Install-->>User: Installation complete
```

Basic build commands:

```bash
# If building from git repository
./autogen.sh 

# Configure the build
./configure

# Build the library
make

# Install the library
sudo make install
```

Sources: [Makefile.am](), [configure.ac]()

## Configuration Options

The configure script offers several options to customize the build. Here are the key options:

| Option | Description | Default |
|--------|-------------|---------|
| `--prefix=PATH` | Set installation directory | `/usr/local` |
| `--enable-assertions` | Enable assertions in code | no |
| `--disable-examples` | Do not build example applications | enabled |
| `--enable-dnn-debug-float` | Use floating-point DNN computation everywhere | no |
| `--enable-x86-rtcd` | Enable runtime CPU detection for x86 optimizations | no |
| `--disable-doc` | Do not build API documentation | enabled |

Example usage:

```bash
./configure --prefix=/usr --enable-x86-rtcd --enable-assertions
```

Sources: [configure.ac:67-96]()

## Architecture-Specific Optimizations

RNNoise includes optimized implementations for different CPU architectures. These optimizations focus on the neural network computations, which are the most computationally intensive part of the library.

```mermaid
flowchart TD
    A["CPU Feature Detection"] -->|"If enabled (--enable-x86-rtcd)"| B["Runtime CPU Detection"]
    A -->|"If disabled"| C["Generic Implementation"]
    B -->|"AVX2 Available"| D["AVX2 Optimized Code"]
    B -->|"SSE4.1 Available"| E["SSE4.1 Optimized Code"]
    B -->|"No SIMD Extensions"| F["Generic Implementation"]
    
    D -->|"Used for"| G["Neural Network Computations"]
    E -->|"Used for"| G
    F -->|"Used for"| G
    C -->|"Used for"| G
```

The three main function groups that have optimized implementations:

1. Linear layer computation (`compute_linear`)
2. Activation functions (`compute_activation`)
3. Convolutional layer computation (`compute_conv2d`)

Sources: [src/x86/nnet_sse4_1.c](), [src/x86/nnet_avx2.c](), [src/x86/dnn_x86.h](), [src/cpu_support.h]()

## Source File Organization

The RNNoise library source files are organized as follows:

```mermaid
classDiagram
    class "Main Library Sources" {
        src/denoise.c
        src/rnn.c
        src/pitch.c
        src/kiss_fft.c
        src/celt_lpc.c
        src/nnet.c
        src/nnet_default.c
        src/parse_lpcnet_weights.c
        src/rnnoise_data.c
        src/rnnoise_tables.c
    }
    
    class "Architecture-Specific Sources" {
        src/x86/nnet_sse4_1.c
        src/x86/nnet_avx2.c
        src/x86/x86_dnn_map.c
        src/x86/x86cpu.c
    }
    
    class "Public Headers" {
        include/rnnoise.h
    }
    
    class "Internal Headers" {
        src/arch.h
        src/common.h
        src/denoise.h
        src/nnet.h
        src/nnet_arch.h
        ...
    }
    
    class "Tools" {
        examples/rnnoise_demo.c
        src/dump_features.c
        src/write_weights.c
    }
    
    "Main Library Sources" --> "Internal Headers" : includes
    "Architecture-Specific Sources" --> "Internal Headers" : includes
    "Main Library Sources" --> "Public Headers" : implements
    "Tools" --> "Public Headers" : uses
```

Sources: [Makefile.am:30-49]()

## Build Targets

RNNoise's build system provides several targets for different purposes:

| Target | Description | Command |
|--------|-------------|---------|
| Default (all) | Build the library and all tools | `make` |
| Library only | Build only the library | `make librnnoise` |
| Documentation | Build API documentation | `make docs` |
| Install library | Install only the library | `make install-librnnoise` |
| Install docs | Install only the documentation | `make install-docs` |
| Debug build | Build with debug symbols | `make debug` |
| Examples | Build example applications | Built by default unless disabled |

Sources: [Makefile.am:57-90](), [Makefile.am:76-78]()

## Custom Compilation

If you need to build RNNoise with custom settings outside the Autotools system, you can use a direct compilation approach similar to the `compile.sh` script:

```bash
gcc -DTRAINING=1 -Wall -W -O3 -g -I../include denoise.c kiss_fft.c pitch.c celt_lpc.c \
    rnn.c rnn_data.c -o denoise_training -lm
```

This approach is useful for specific purposes like building the training tools or integrating with a different build system.

Sources: [src/compile.sh]()

## Library Versioning

RNNoise uses libtool's versioning scheme to maintain binary compatibility between releases:

```
CURRENT:REVISION:AGE
```

- `CURRENT`: Incremented when interfaces are added, removed, or changed
- `REVISION`: Incremented when source code changes, reset to 0 when CURRENT changes
- `AGE`: Incremented when interfaces are added, reset to 0 when interfaces are removed

The current version information is defined in [configure.ac:41-43]().

Sources: [configure.ac:33-47]()

## Package Configuration

After installation, RNNoise provides pkg-config files to help with including and linking the library in other projects:

```bash
# Get compile flags
pkg-config --cflags rnnoise

# Get linker flags
pkg-config --libs rnnoise
```

The .pc file is installed in `${libdir}/pkgconfig/rnnoise.pc`.

Sources: [rnnoise.pc.in](), [Makefile.am:73-74]()

## Compiling with Optimizations

When the x86 runtime CPU detection is enabled (`--enable-x86-rtcd`), the build system will compile multiple versions of key functions optimized for different instruction sets:

1. Generic (portable) implementation
2. SSE4.1 optimized implementation
3. AVX2 optimized implementation

The appropriate implementation is selected at runtime based on CPU capabilities detected when the library is initialized.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Lib as "RNNoise Library"
    participant CPU as "CPU Detection"
    participant Impl as "Optimized Implementation"
    
    App->>Lib: rnnoise_create()
    Lib->>CPU: rnn_select_arch()
    CPU-->>Lib: Architecture mask
    Lib->>Impl: Select optimized functions
    Lib-->>App: DenoiseState* (optimized)
    
    App->>Lib: rnnoise_process_frame()
    Lib->>Impl: Use optimized implementation
    Impl-->>Lib: Process results
    Lib-->>App: Denoised audio
```

If `--enable-x86-rtcd` is not enabled, only the generic implementation is compiled and used, which will work on all platforms but may be slower.

Sources: [Makefile.am:148-170](), [src/cpu_support.h](), [src/x86/dnn_x86.h]()

## Debugging the Build

For debugging purposes, RNNoise provides a special debug target that enables debug symbols and assertions:

```bash
make debug
```

This target sets the following build flags:
- `-O0`: Disables compiler optimizations
- `-ggdb`: Adds debugging symbols
- `-DOP_ENABLE_ASSERTIONS`: Enables runtime assertions

Sources: [Makefile.am:76-77]()

## Cross Compilation

RNNoise can be cross-compiled for different platforms using standard Autotools cross-compilation flags:

```bash
./configure --host=arm-linux-gnueabihf
```

Note that architecture-specific optimizations are primarily targeted at x86 platforms. When cross-compiling for other architectures, you should not enable the x86-specific runtime CPU detection.

Sources: [configure.ac:52-66]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/_kiss_fft_guts.h](src/_kiss_fft_guts.h)
- [src/arch.h](src/arch.h)
- [src/common.h](src/common.h)
- [src/opus_types.h](src/opus_types.h)
- [torch/sparsification/__init__.py](torch/sparsification/__init__.py)
- [torch/sparsification/common.py](torch/sparsification/common.py)
- [torch/sparsification/gru_sparsifier.py](torch/sparsification/gru_sparsifier.py)

</details>



This page covers specialized and advanced capabilities of the RNNoise library for developers who need to customize, optimize, or extend its functionality beyond standard usage. For basic library usage and integration, see [RNNoise Overview](#1) and [Library API Reference](#5). For details on the training pipeline, see [Training Pipeline](#4).

## Custom Memory Management

RNNoise provides the ability to override its default memory allocation functions, enabling integration with custom memory management systems.

```mermaid
flowchart LR
    subgraph "Application Memory Management"
        CustomAlloc["Custom Allocator"]
        CustomFree["Custom Free"]
    end
    
    subgraph "RNNoise Default Memory Management"
        RNNoiseAlloc["rnnoise_alloc()"]
        RNNoiseFree["rnnoise_free()"]
    end
    
    CustomAlloc -->|"#define OVERRIDE_RNNOISE_ALLOC"| RNNoiseAlloc
    CustomFree -->|"#define OVERRIDE_RNNOISE_FREE"| RNNoiseFree
    
    RNNoiseAlloc -->|"Default Implementation"| malloc["malloc()"]
    RNNoiseFree -->|"Default Implementation"| free["free()"]
```

The library provides macros for overriding memory operations:

1. `OVERRIDE_RNNOISE_ALLOC` - Override memory allocation function
2. `OVERRIDE_RNNOISE_FREE` - Override memory deallocation function
3. `OVERRIDE_RNN_COPY` - Override memory copy operation
4. `OVERRIDE_RNN_MOVE` - Override memory move operation
5. `OVERRIDE_RNN_CLEAR` - Override memory clearing operation

### Implementation Example

To override the default memory management:

1. Define your custom allocation functions
2. Define the override macros before including RNNoise headers

```c
// Custom allocation function
void* my_custom_alloc(size_t size) {
    // Custom allocation logic
    return my_allocator_alloc(size);
}

// Custom free function
void my_custom_free(void* ptr) {
    // Custom deallocation logic
    my_allocator_free(ptr);
}

// Define overrides
#define OVERRIDE_RNNOISE_ALLOC
#define OVERRIDE_RNNOISE_FREE

// Define the implementation
static RNN_INLINE void *rnnoise_alloc(size_t size) {
    return my_custom_alloc(size);
}

static RNN_INLINE void rnnoise_free(void *ptr) {
    my_custom_free(ptr);
}

// Now include the RNNoise headers
#include "rnnoise.h"
```

This approach allows RNNoise to be integrated into systems with specialized memory requirements, such as real-time applications with pre-allocated memory pools.

Sources: [src/common.h:12-44]()

## Model Sparsification

RNNoise supports neural network sparsification to reduce computational requirements while maintaining noise suppression quality.

```mermaid
flowchart TB
    subgraph "Model Training"
        Train["Train Full Model"]
        Sparsify["Apply Sparsification"]
        Retrain["Fine-tune Sparse Model"]
    end
    
    subgraph "Deployment"
        DeployDense["Dense Model\n(Higher Quality)"]
        DeploySparse["Sparse Model\n(Lower Compute)"]
    end
    
    Train --> DeployDense
    Train --> Sparsify
    Sparsify --> Retrain
    Retrain --> DeploySparse
```

### GRU Sparsification Implementation

The repository includes a PyTorch-based sparsification tool for GRU (Gated Recurrent Unit) layers. This tool can be used to:

1. Systematically reduce the density of weight matrices
2. Apply different sparsity levels to different parts of the network
3. Control the sparsification process during training

The `GRUSparsifier` class provides a gradual sparsification approach that progressively increases sparsity during training, helping to maintain model performance.

```mermaid
sequenceDiagram
    participant Trainer as "Training Loop"
    participant Sparsifier as "GRUSparsifier"
    participant GRU as "GRU Layers"
    
    Note over Trainer,GRU: Training begins with dense model
    
    loop For each training step
        Trainer->>GRU: Forward pass
        Trainer->>GRU: Backward pass
        Trainer->>GRU: Optimizer step
        Trainer->>Sparsifier: sparsifier.step()
        alt If step >= start and (step < stop or step % interval == 0)
            Sparsifier->>GRU: Apply sparsification mask
            Note over Sparsifier,GRU: Gradually increases sparsity over time
        end
    end
    
    Note over Trainer,GRU: Training completes with sparse model
```

#### Sparsification Options

The sparsification can be configured for different weight matrices within GRU layers:

| Weight Matrix | Description | Common Sparsity Range |
|---------------|-------------|------------------------|
| W_ir | Input weights for reset gate | 0.3-0.7 |
| W_iz | Input weights for update gate | 0.3-0.7 |
| W_in | Input weights for new gate | 0.3-0.7 |
| W_hr | Recurrent weights for reset gate | 0.1-0.5 |
| W_hz | Recurrent weights for update gate | 0.1-0.5 |
| W_hn | Recurrent weights for new gate | 0.1-0.5 |

Sources: [torch/sparsification/gru_sparsifier.py:35-188](), [torch/sparsification/common.py:32-89](), [torch/sparsification/__init__.py:1-2]()

## Architecture-Specific Optimizations

RNNoise provides multiple implementation paths optimized for different hardware architectures.

```mermaid
flowchart TD
    subgraph "Architecture Detection"
        Detect["Detect CPU Capabilities"]
    end
    
    subgraph "Implementation Selection"
        Generic["Generic Implementation"]
        ARM64["ARM64/NEON Implementation"]
        ARMV5E["ARMv5E/EDSP Implementation"]
        ARMV4["ARMv4 Implementation"]
        AVX["x86 AVX Implementation"]
        SSE["x86 SSE Implementation"]
    end
    
    Detect -->|"ARM64"| ARM64
    Detect -->|"ARMv5E"| ARMV5E
    Detect -->|"ARMv4"| ARMV4
    Detect -->|"x86 with AVX"| AVX
    Detect -->|"x86 with SSE"| SSE
    Detect -->|"Other"| Generic
    
    ARM64 & ARMV5E & ARMV4 & AVX & SSE & Generic -->|"Compile-time selection"| Optimized["Optimized RNNoise Implementation"]
```

### Fixed-Point vs Floating-Point Arithmetic

RNNoise supports both fixed-point and floating-point arithmetic, selectable at compile time. Fixed-point arithmetic can be beneficial for platforms without floating-point units or where deterministic behavior is required.

The implementation is controlled by the `FIXED_POINT` compile-time definition:

```mermaid
flowchart LR
    subgraph "Arithmetic Implementation"
        direction TB
        FIXED["FIXED_POINT defined"]
        FLOAT["FIXED_POINT not defined"]
    end
    
    subgraph "Data Types"
        direction TB
        FIX_TYPES["opus_int16/32/64 types\ncelt_sig: opus_val32\ncelt_norm: opus_val16"]
        FLOAT_TYPES["float types\ncelt_sig: float\ncelt_norm: float"]
    end
    
    subgraph "Operations"
        direction TB
        FIX_OPS["Specialized fixed-point operations\nMULT16_16, ADD32, etc."]
        FLOAT_OPS["Direct floating-point operations"]
    end
    
    FIXED --> FIX_TYPES
    FLOAT --> FLOAT_TYPES
    
    FIX_TYPES --> FIX_OPS
    FLOAT_TYPES --> FLOAT_OPS
```

### Platform-Specific Math Operations

To maximize performance, RNNoise provides optimized math operations for various platforms:

| Architecture | File Path | Optimizations |
|--------------|-----------|---------------|
| ARM64/NEON | arm/fixed_arm64.h | NEON SIMD instructions |
| ARMv5E | arm/fixed_armv5e.h | EDSP instructions |
| ARMv4 | arm/fixed_armv4.h | ARM assembly |
| x86 with AVX/SSE | (various) | SIMD vectorization |
| Generic | fixed_generic.h | Portable C implementation |

These optimizations primarily target the computationally intensive parts of the codebase, such as neural network operations and signal processing.

Sources: [src/arch.h:93-147](), [src/arch.h:31-261](), [src/_kiss_fft_guts.h:93-102]()

## Custom Model Integration

For applications requiring specialized noise suppression models, RNNoise supports loading custom models at runtime.

```mermaid
flowchart TB
    subgraph "Custom Model Development"
        Train["Train Custom Model"]
        Convert["Convert to RNNoise Format"]
        Export["Export Model Weights"]
    end
    
    subgraph "Runtime Integration"
        Load["Load Custom Model\nrnnoise_model_from_file()"]
        Create["Create Denoiser\nrnnoise_create()"]
        Process["Process Audio\nrnnoise_process_frame()"]
    end
    
    Train --> Convert
    Convert --> Export
    Export --> Load
    Load --> Create
    Create --> Process
```

### Training Custom Models with Modified Parameters

You can create models with alternative configurations:

1. Different model sizes (adjusting GRU layer dimensions)
2. Trade-offs between quality and computational requirements
3. Domain-specific models trained on particular noise environments
4. Models with specific VAD (Voice Activity Detection) thresholds

### Sparsification for Performance Optimization

Custom models can be sparsified to reduce computational requirements while maintaining quality. The sparsification process described earlier can be adjusted to meet specific performance targets.

```mermaid
flowchart LR
    subgraph "Performance Metrics"
        FLOPS["FLOPS Calculation\ncalculate_gru_flops_per_step()"]
    end
    
    subgraph "Sparsification Parameters"
        DensityParams["Matrix Density\n(0.0-1.0)"]
        BlockSize["Block Size\n[m,n]"]
        DiagPreserve["Preserve Diagonal\n(true/false)"]
    end
    
    subgraph "Target Platforms"
        Mobile["Mobile Devices"]
        Desktop["Desktop Systems"]
        Embedded["Embedded Systems"]
    end
    
    DensityParams & BlockSize & DiagPreserve --> FLOPS
    FLOPS -->|"Optimize for"| Mobile & Desktop & Embedded
```

The `calculate_gru_flops_per_step()` function can be used to estimate the computational cost of different model configurations, helping to optimize for specific hardware targets.

Sources: [torch/sparsification/common.py:91-121]()

## Advanced Memory Optimization

Beyond the custom memory allocation discussed earlier, additional memory optimization techniques can be applied:

### Static Memory Allocation

For embedded systems or real-time applications with strict memory constraints, RNNoise can be modified to use static memory allocation:

1. Pre-allocate the necessary buffers
2. Override memory functions to use these pre-allocated buffers
3. Ensure buffer sizes meet the requirements of the specific model

### Memory Footprint Reduction

Techniques to reduce memory usage include:

1. Using smaller models (fewer GRU units)
2. Quantizing model weights
3. Using fixed-point arithmetic (`FIXED_POINT` definition)
4. Customizing frame size (requires source modification)

```mermaid
flowchart TD
    subgraph "Memory Reduction Techniques"
        FixedPoint["Use Fixed-Point\n(FIXED_POINT)"]
        SmallerModel["Reduce Model Size"]
        Quantize["Weight Quantization"]
        Static["Static Allocation"]
    end
    
    subgraph "Memory Requirements"
        StateMemory["DenoiseState Memory"]
        ModelMemory["Neural Network Model"]
        BufferMemory["Processing Buffers"]
    end
    
    FixedPoint -->|"Reduces"| StateMemory
    SmallerModel -->|"Reduces"| ModelMemory
    Quantize -->|"Reduces"| ModelMemory
    Static -->|"Controls"| BufferMemory
    
    StateMemory & ModelMemory & BufferMemory -->|"Determine"| TotalFootprint["Total Memory Footprint"]
```

Sources: [src/common.h:12-44](), [src/arch.h:152-259]()

## Thread Safety and Concurrent Processing

RNNoise is designed for per-stream processing, with each audio stream requiring its own `DenoiseState` instance. For applications processing multiple audio streams concurrently:

1. Create a separate `DenoiseState` for each stream using `rnnoise_create()`
2. Use these instances in separate threads without synchronization
3. Ensure custom memory allocators are thread-safe if using memory overrides

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Streams as "Audio Streams"
    participant Instances as "RNNoise Instances"
    
    App->>Streams: Receive multiple audio streams
    loop For each stream
        App->>Instances: rnnoise_create()
        Note right of Instances: One DenoiseState per stream
    end
    
    par Process Stream 1
        App->>Instances: rnnoise_process_frame(state1, ...)
    and Process Stream 2
        App->>Instances: rnnoise_process_frame(state2, ...)
    and Process Stream N
        App->>Instances: rnnoise_process_frame(stateN, ...)
    end
```

This approach allows efficient processing of multiple audio streams in parallel without requiring internal synchronization mechanisms.