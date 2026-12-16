<!-- source: DeepWiki mcp.deepwiki.com · repo xiph/rnnoise · page 1 RNNoise Overview · fetched 2026-11-25 -->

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

