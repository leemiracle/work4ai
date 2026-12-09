<!-- source: DeepWiki mcp.deepwiki.com · repo deezer/spleeter · page 2 Core Architecture · fetched 2026-12-09 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/audio/adapter.py](spleeter/audio/adapter.py)
- [spleeter/audio/spectrogram.py](spleeter/audio/spectrogram.py)
- [spleeter/model/__init__.py](spleeter/model/__init__.py)
- [spleeter/separator.py](spleeter/separator.py)

</details>



This document provides a comprehensive overview of Spleeter's core system architecture, explaining the main components and their interactions within the music source separation pipeline. For information about specific components, see [Separator Component](#2.1), [Audio Adaptation System](#2.2), and [Model Management](#2.3).

## System Overview

Spleeter is built around a modular architecture with clear separation of concerns. The core components work together to transform input audio files into separated instrument stems through a series of processing steps powered by TensorFlow-based neural networks.

```mermaid
graph TD
    subgraph "Core Components"
        S["Separator Class"] --> AA["AudioAdapter Interface"]
        S --> MP["ModelProvider Interface"]
        S --> TFE["TF Estimator"]
        
        TFE --> ESB["EstimatorSpecBuilder"]
        TFE --> IPF["InputProviderFactory"]
        
        MP --> GMP["GithubModelProvider"]
        AA --> FPA["FFMPEGProcessAudioAdapter"]
    end
    
    subgraph "Audio Processing"
        WF["Waveform"] --> STFT["Short-Time Fourier Transform"]
        STFT --> SPEC["Spectrogram"]
        SPEC --> NNM["Neural Network Model"]
        NNM --> MASK["Source Masks"]
        MASK --> ISTFT["Inverse STFT"]
        ISTFT --> SW["Separated Waveforms"]
    end
    
    S --> WF
    S --> SW
```

Sources: [spleeter/separator.py:73-108](), [spleeter/model/__init__.py:89-109](), [spleeter/audio/adapter.py:30-42]()

## Architectural Principles

Spleeter's architecture follows several key design principles:

1. **Modularity**: Components are designed with clear interfaces, enabling easy replacement or extension
2. **Separation of concerns**: Audio I/O, model management, and audio processing are handled by separate components
3. **Flexibility**: The system supports multiple audio formats, separation configurations, and deployment scenarios
4. **Performance**: Processing is optimized to achieve faster-than-real-time separation

## Key Components and Their Relationships

The following diagram illustrates the key classes and their relationships in Spleeter's core architecture:

```mermaid
classDiagram
    class Separator {
        +__init__(params_descriptor, MWF, multiprocess)
        +separate(waveform, audio_descriptor)
        +separate_to_file(audio_descriptor, destination)
        +save_to_file(sources, audio_descriptor, destination)
        -_separate_tensorflow(waveform, audio_descriptor)
        -_get_prediction_generator(data)
    }
    
    class AudioAdapter {
        <<abstract>>
        +load(audio_descriptor, offset, duration, sample_rate)
        +save(path, data, sample_rate, codec, bitrate)
        +default() static
        +get(descriptor) static
    }
    
    class ModelProvider {
        <<abstract>>
        +get(model_directory)
        +default() static
    }
    
    class EstimatorSpecBuilder {
        +__init__(features, params)
        +build_predict_model()
        +build_evaluation_model(labels)
        +build_train_model(labels)
        -_build_model_outputs()
        -_build_loss(labels)
        -_build_optimizer()
    }
    
    Separator --> AudioAdapter : uses
    Separator --> ModelProvider : uses
    Separator --> EstimatorSpecBuilder : creates via model_fn
```

Sources: [spleeter/separator.py:73-348](), [spleeter/model/__init__.py:89-584](), [spleeter/audio/adapter.py:30-200]()

## Separator: The Central Component

The `Separator` class is the central orchestrator of the source separation process. It loads audio data, processes it using TensorFlow models, and saves the separated results.

```mermaid
flowchart TB
    subgraph "Separator Class Initialization"
        Init["__init__(params_descriptor, MWF, multiprocess)"] --> LoadConf["Load configuration"]
        LoadConf --> SetupGraph["Setup TF graph"]
        SetupGraph --> MP["Setup multiprocessing (optional)"]
    end
    
    subgraph "Main Public Methods"
        Separate["separate(waveform, audio_descriptor)"]
        SeparateToFile["separate_to_file(audio_descriptor, destination, ...)"]
        SaveToFile["save_to_file(sources, audio_descriptor, destination, ...)"]
    end
    
    subgraph "Internal Processing"
        SeparateTF["_separate_tensorflow(waveform, audio_descriptor)"]
        GetPredGen["_get_prediction_generator(data)"]
        CreateEst["create_estimator(params, MWF)"]
    end
    
    Separate --> SeparateTF
    SeparateTF --> GetPredGen
    GetPredGen --> CreateEst
    SeparateToFile --> Separate
    SeparateToFile --> SaveToFile
```

Sources: [spleeter/separator.py:73-210](), [spleeter/separator.py:44-70]()

Key aspects of the Separator:

1. **Initialization**: The Separator is initialized with parameters describing the model to use, whether to apply Multi-channel Wiener Filtering (MWF), and whether to enable multiprocessing.

2. **Separation Methods**:
   - `separate(waveform, audio_descriptor)`: Separates audio from a numpy array
   - `separate_to_file(audio_descriptor, destination, ...)`: Loads audio, separates it, and saves results
   - `save_to_file(sources, audio_descriptor, destination, ...)`: Saves already separated sources

3. **TensorFlow Integration**: The Separator creates a TensorFlow estimator for performing the actual separation, using the `create_estimator` function.

## Audio Processing Pipeline

The audio processing pipeline transforms input audio through several stages, from loading to final separated outputs:

```mermaid
flowchart LR
    InputAudio["Input Audio"] --> Load["AudioAdapter.load()"]
    Load --> Waveform["Audio Waveform"]
    Waveform --> STFT["STFT via TensorFlow"]
    STFT --> Spec["Spectrogram"]
    Spec --> Model["Neural Network\n(U-Net/BLSTM)"]
    Model --> Masks["Source Masks"]
    
    Masks --> MWF{"Apply MWF?"}
    MWF -- "Yes" --> WienerFilter["Multi-channel\nWiener Filter"]
    MWF -- "No" --> DirectMask["Direct Masking"]
    
    WienerFilter --> ISTFT["Inverse STFT"]
    DirectMask --> ISTFT
    
    ISTFT --> OutputWaveforms["Separated Waveforms"]
    OutputWaveforms --> Save["AudioAdapter.save()"]
    Save --> OutputFiles["Output Audio Files"]
```

Sources: [spleeter/model/__init__.py:301-507](), [spleeter/audio/spectrogram.py:18-177](), [spleeter/separator.py:193-348]()

## Model Infrastructure

Spleeter uses a flexible model infrastructure to handle different separation configurations:

1. **Model Provider**: The `ModelProvider` class is responsible for fetching pre-trained models, with a default implementation that downloads models from GitHub.

2. **EstimatorSpecBuilder**: This class handles the creation of TensorFlow estimators for different modes (prediction, training, evaluation).

3. **Input Handling**: The `InputProviderFactory` creates input providers that handle different input types.

```mermaid
flowchart TD
    subgraph "Model Management"
        MP["ModelProvider.default()"] --> GMP["GithubModelProvider"]
        GMP --> Models["Pre-trained Models\n(2stems, 4stems, 5stems)"]
    end
    
    subgraph "Estimation Building"
        MF["model_fn(features, labels, mode, params)"] --> ESB["EstimatorSpecBuilder"]
        ESB --> P["build_predict_model()"]
        ESB --> E["build_evaluation_model()"]
        ESB --> T["build_train_model()"]
    end
    
    subgraph "Input Handling"
        IPF["InputProviderFactory.get()"] --> WIP["WaveformInputProvider"]
        WIP --> Features["Features Dictionary"]
    end
    
    MP --> MF
    IPF --> MF
```

Sources: [spleeter/model/__init__.py:51-87](), [spleeter/model/__init__.py:89-576](), [spleeter/separator.py:44-70]()

## Component Interaction Sequence

The following sequence diagram illustrates how components interact during a typical separation process:

```mermaid
sequenceDiagram
    participant Client
    participant Sep as Separator
    participant AA as AudioAdapter
    participant MP as ModelProvider
    participant TF as TensorFlow Estimator
    
    Client->>Sep: separate_to_file(audio_file, output_path)
    Sep->>AA: load(audio_file, offset, duration, sample_rate)
    AA-->>Sep: waveform, sample_rate
    
    Sep->>MP: get(model_directory)
    MP-->>Sep: model_path
    
    Sep->>Sep: _separate_tensorflow(waveform, audio_descriptor)
    Sep->>TF: create_estimator(params, MWF)
    Sep->>TF: predict(data) via _get_prediction_generator
    TF-->>Sep: prediction (separated sources)
    
    Sep->>AA: save(path, data, sample_rate, codec, bitrate)
    AA-->>Sep: success
    Sep-->>Client: completed separation
```

Sources: [spleeter/separator.py:193-276](), [spleeter/separator.py:44-70](), [spleeter/audio/adapter.py:135-158]()

## Technical Implementation Details

### Model Architecture Integration

The core architecture integrates different models through a flexible function retrieval system:

| Model Type | Description | Instrument Outputs |
|------------|-------------|-------------------|
| unet.unet | Default U-Net model | Depends on configuration (2/4/5 stems) |
| unet.softmax_unet | U-Net with softmax output | Depends on configuration (2/4/5 stems) |
| BLSTM | Bidirectional LSTM model | Depends on configuration (2/4/5 stems) |

The `get_model_function` method dynamically loads the specified model implementation:

Sources: [spleeter/model/__init__.py:27-48]()

### Audio Processing Implementation

The core spectrogram processing steps include:

1. **STFT Computation**: Converting waveforms to time-frequency representation
2. **Spectrogram Generation**: Computing magnitude/power spectrograms
3. **Model Application**: Applying neural network to generate separation masks
4. **Mask Application**: Applying masks to create source-specific spectrograms
5. **Inverse STFT**: Converting spectrograms back to waveforms

Sources: [spleeter/model/__init__.py:320-350](), [spleeter/audio/spectrogram.py:18-60]()

### Multiprocessing Support

The Separator class includes optional multiprocessing support to parallelize the saving of separated audio files:

Sources: [spleeter/separator.py:102-106](), [spleeter/separator.py:340-348]()

## Conclusion

Spleeter's core architecture provides a modular, extensible framework for music source separation. The separation of concerns between audio handling, model management, and separation logic allows for flexibility in how the system is used and extended. The TensorFlow-based processing pipeline enables efficient, GPU-accelerated separation for a variety of source separation configurations.

---

