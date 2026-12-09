<!-- source: DeepWiki mcp.deepwiki.com · repo Plachtaa/seed-vc · page 3 User Interfaces · fetched 2026-12-09 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This page documents the various user interfaces available in the Seed-VC system. Seed-VC provides multiple ways to interact with its voice conversion capabilities, including command line interfaces, web-based user interfaces, and a real-time voice conversion application. Each interface is designed for different use cases and offers unique features while accessing the same underlying voice conversion technology.

For information about the voice conversion models themselves, see [Voice Conversion Models](#2). For details on performing specific voice conversion tasks, see [Voice Conversion Usage](#4).

## Interface Overview

Seed-VC provides three main types of interfaces:

1. **Command Line Interfaces (CLI)** - For batch processing and scripting
2. **Web User Interfaces (WebUI)** - For interactive use through a browser
3. **Real-Time Interface** - For low-latency voice conversion

The following diagram illustrates the relationship between these interfaces and the core voice conversion models:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        direction TB
        CLI["Command Line Interfaces"]
        CLI --> InferenceV1["inference.py (V1)"]
        CLI --> InferenceV2["inference_v2.py (V2)"]
        
        WebUI["Web User Interfaces"]
        WebUI --> AppVC["app_vc.py (VC)"]
        WebUI --> AppSVC["app_svc.py (SVC)"]
        WebUI --> AppVCV2["app_vc_v2.py (V2)"]
        WebUI --> AppIntegrated["app.py (Integrated)"]
        
        RT["Real-Time Interface"]
        RT --> RealTimeGUI["real-time-gui.py"]
    end
    
    subgraph "Voice Conversion Models"
        V1["V1 Model\nDiT-based"]
        V2["V2 Model\nCFM/AR-based"]
    end
    
    V1 --- InferenceV1
    V1 --- AppVC
    V1 --- AppSVC
    V1 --- RealTimeGUI
    V1 --- AppIntegrated
    
    V2 --- InferenceV2
    V2 --- AppVCV2
    V2 --- AppIntegrated
```

Sources: [README.md:38-47](), [README.md:98-136]()

## Command Line Interfaces

Seed-VC provides command line interfaces for both V1 and V2 models, designed for batch processing and scripting use cases.

### inference.py (V1 Model)

The inference.py script is used for V1 model voice conversion from the command line. It supports both regular voice conversion and singing voice conversion.

Key parameters:
- `--source`: Path to the source audio file (required)
- `--target`: Path to the reference audio file (required)
- `--output`: Output directory for the converted audio (required)
- `--diffusion-steps`: Number of diffusion steps (default: 25, range: 4-50)
- `--length-adjust`: Speed adjustment factor (default: 1.0)
- `--inference-cfg-rate`: Controls output quality (default: 0.7)
- `--f0-condition`: Enable F0 input for singing voice conversion (default: False)
- `--auto-f0-adjust`: Automatically adjust pitch to match target (default: False)
- `--semi-tone-shift`: Pitch shift in semitones (default: 0)
- `--checkpoint`: Custom model checkpoint path (optional)
- `--config`: Custom model config path (optional)
- `--fp16`: Use float16 inference for faster processing (default: True)

Example usage:
```
python inference.py --source source.wav --target reference.wav --output ./output --diffusion-steps 25 --f0-condition True
```

Sources: [README.md:50-77]()

### inference_v2.py (V2 Model)

The inference_v2.py script is used for V2 model voice conversion, which supports voice and accent conversion.

Key parameters:
- `--source`: Path to the source audio file (required)
- `--target`: Path to the reference audio file (required)
- `--output`: Output directory for the converted audio (required)
- `--diffusion-steps`: Number of diffusion steps (default: 25)
- `--length-adjust`: Speed adjustment factor (default: 1.0)
- `--intelligibility-cfg-rate`: Controls pronunciation clarity (default: 0.7)
- `--similarity-cfg-rate`: Controls similarity to reference voice (default: 0.7)
- `--convert-style`: Enable accent & emotion conversion using AR model (default: true)
- `--anonymization-only`: Anonymize source speech without reference (default: false)
- `--top-p`: Controls AR model output diversity (default: 0.9)
- `--temperature`: Controls AR model randomness (default: 1.0)
- `--repetition-penalty`: Penalizes AR model repetition (default: 1.0)
- `--cfm-checkpoint-path`: Custom CFM model checkpoint path (optional)
- `--ar-checkpoint-path`: Custom AR model checkpoint path (optional)

Example usage:
```
python inference_v2.py --source source.wav --target reference.wav --output ./output --diffusion-steps 30 --convert-style true
```

Sources: [README.md:79-95]()

## Web User Interfaces

Seed-VC provides several web-based user interfaces built with Gradio, offering an intuitive way to interact with the voice conversion models through a browser.

```mermaid
flowchart TB
    subgraph "Web User Interfaces"
        AppVC["app_vc.py\nRegular Voice Conversion (V1)"]
        AppSVC["app_svc.py\nSinging Voice Conversion (V1)"]
        AppVCV2["app_vc_v2.py\nVoice & Style Conversion (V2)"]
        
        Integrated["app.py\nIntegrated Interface"]
        
        Integrated --> AppVC
        Integrated --> AppVCV2
    end
    
    subgraph "Function Calls"
        ConvertV1["convert_voice_v1_wrapper()"]
        ConvertV2["convert_voice_v2_wrapper()"]
        
        LoadV1["SeedVCWrapper()"]
        LoadV2["load_v2_models()"]
    end
    
    AppVC --> LoadV1
    AppSVC --> LoadV1
    AppVCV2 --> LoadV2
    
    Integrated --> ConvertV1
    Integrated --> ConvertV2
    
    ConvertV1 --> LoadV1
    ConvertV2 --> LoadV2
```

Sources: [README.md:98-127](), [app.py:47-98](), [app.py:209-250]()

### Regular Voice Conversion (app_vc.py)

The app_vc.py script provides a web interface for regular voice conversion using the V1 model.

```
python app_vc.py --checkpoint <path-to-checkpoint> --config <path-to-config> --fp16 True
```

Parameters:
- `--checkpoint`: Optional path to a custom model checkpoint
- `--config`: Optional path to a custom model configuration
- `--fp16`: Enable float16 inference for faster processing (default: True)

The interface provides various controls similar to those available in the CLI version, including diffusion steps, length adjustment, and F0 conditioning options.

Sources: [README.md:98-105]()

### Singing Voice Conversion (app_svc.py)

The app_svc.py script provides a web interface specifically designed for singing voice conversion using the V1 model.

```
python app_svc.py --checkpoint <path-to-checkpoint> --config <path-to-config> --fp16 True
```

Parameters are the same as app_vc.py, but the default model is optimized for singing voice conversion.

Sources: [README.md:107-112]()

### V2 Voice & Style Conversion (app_vc_v2.py)

The app_vc_v2.py script provides a web interface for voice and style conversion using the V2 model.

```
python app_vc_v2.py --cfm-checkpoint-path <path-to-cfm-checkpoint> --ar-checkpoint-path <path-to-ar-checkpoint> --compile
```

Parameters:
- `--cfm-checkpoint-path`: Optional path to a custom CFM model checkpoint
- `--ar-checkpoint-path`: Optional path to a custom AR model checkpoint
- `--compile`: Optional flag to enable torch.compile for performance optimization

Sources: [README.md:114-121]()

### Integrated Interface (app.py)

The app.py script provides an integrated web interface that can load both V1 and V2 models, allowing users to switch between them through a tabbed interface.

```
python app.py --enable-v1 --enable-v2 --compile
```

Parameters:
- `--enable-v1`: Enable the V1 model interface (Voice & Singing Voice Conversion)
- `--enable-v2`: Enable the V2 model interface (Voice & Style Conversion)
- `--compile`: Enable torch.compile for V2 model performance optimization

The integrated interface presents a tabbed UI when both V1 and V2 are enabled, with each tab providing the full functionality of the respective model interface.

```mermaid
sequenceDiagram
    title "Integrated Interface Startup Flow"
    participant User as "User"
    participant App as "app.py"
    participant V1 as "V1 Interface"
    participant V2 as "V2 Interface"
    participant Models as "Models"
    
    User->>App: Launch with --enable-v1 --enable-v2
    
    alt enable-v2 is true
        App->>Models: Load V2 models
        Models-->>App: V2 models loaded
        App->>V2: Create V2 interface
        V2-->>App: V2 interface created
    end
    
    alt enable-v1 is true
        App->>V1: Create V1 interface
        V1-->>App: V1 interface created
    end
    
    App->>User: Display tabbed interface
    
    User->>App: Select tab (V1 or V2)
    
    alt User selects V1
        App->>V1: Activate V1 interface
        User->>V1: Set parameters & submit
        V1->>Models: Process with V1 model
        Models-->>V1: Return results
        V1-->>User: Display results
    else User selects V2
        App->>V2: Activate V2 interface
        User->>V2: Set parameters & submit
        V2->>Models: Process with V2 model
        Models-->>V2: Return results
        V2-->>User: Display results
    end
```

Sources: [app.py:101-207](), [app.py:209-261]()

## Real-Time Interface

Seed-VC includes a real-time voice conversion GUI optimized for low-latency operation, making it suitable for online meetings, gaming, and live streaming.

```
python real-time-gui.py --checkpoint-path <path-to-checkpoint> --config-path <path-to-config>
```

Parameters:
- `--checkpoint-path`: Optional path to a custom model checkpoint
- `--config-path`: Optional path to a custom model configuration

The real-time interface uses the V1 model with the `seed-uvit-tat-xlsr-tiny` checkpoint by default, which is specifically optimized for real-time voice conversion.

```mermaid
flowchart LR
    subgraph "Real-Time Voice Conversion Pipeline"
        InputDevice["Input Device\n(Microphone)"]
        VAD["Voice Activity\nDetection"]
        Buffer["Audio Buffer"]
        Process["Chunked\nProcessing"]
        Crossfade["Crossfade\nMechanism"]
        OutputDevice["Output Device\n(Speaker)"]
        
        InputDevice --> VAD
        VAD --> Buffer
        Buffer --> Process
        Process --> Crossfade
        Crossfade --> OutputDevice
    end
    
    subgraph "GUI Parameters"
        DiffusionSteps["Diffusion Steps\n(4-10)"]
        CFGRate["Inference CFG Rate\n(0.0-0.7)"]
        MaxPrompt["Max Prompt Length\n(1.0-3.0s)"]
        BlockTime["Block Time\n(0.1-0.5s)"]
        CrossfadeLength["Crossfade Length\n(0.02-0.1s)"]
        ContextLeft["Extra Context (left)\n(0.5-3.0s)"]
        ContextRight["Extra Context (right)\n(0.0-0.1s)"]
    end
    
    DiffusionSteps --> Process
    CFGRate --> Process
    MaxPrompt --> Process
    BlockTime --> Buffer
    BlockTime --> Process
    CrossfadeLength --> Crossfade
    ContextLeft --> Process
    ContextRight --> Process
```

Key real-time parameters:
- **Diffusion Steps**: Number of diffusion steps (4-10 recommended for real-time)
- **Inference CFG Rate**: Controls quality vs. speed (0.7 default, 0.0 for 1.5x speedup)
- **Max Prompt Length**: Maximum reference audio length (affects inference speed)
- **Block Time**: Time length of each audio chunk (must exceed inference time)
- **Crossfade Length**: Overlap time between chunks for smooth transitions
- **Extra Context**: Additional history/future context for stability

The real-time interface achieves an algorithm delay of approximately:
`Block Time * 2 + Extra context (right)`

With typical settings, this results in around 430ms of algorithmic latency plus ~100ms of device-side delay.

Sources: [README.md:129-156]()

## Interface Implementation Details

### Common Interface Components

All Seed-VC interfaces share several common components and patterns:

1. **Model Loading**: All interfaces load the appropriate voice conversion models
2. **Parameter Handling**: Interfaces expose relevant parameters for their specific use case
3. **Audio Processing**: Conversion of input audio to the appropriate format
4. **Streaming Output**: Most interfaces support chunked processing for long inputs

The integrated app.py interface demonstrates how these components are coordinated:

```mermaid
classDiagram
    class AppIntegrated {
        +load_v2_models()
        +convert_voice_v1_wrapper()
        +convert_voice_v2_wrapper()
        +create_v1_interface()
        +create_v2_interface()
        +main()
    }
    
    class SeedVCWrapper {
        +convert_voice()
        +load_models()
    }
    
    class V2VCWrapper {
        +convert_voice_with_streaming()
        +load_checkpoints()
        +setup_ar_caches()
        +compile_ar()
    }
    
    AppIntegrated --> SeedVCWrapper : creates if V1 enabled
    AppIntegrated --> V2VCWrapper : creates if V2 enabled
```

Sources: [app.py:18-45](), [app.py:209-250]()

### Interface Parameter Comparison

The following table compares key parameters across the different interfaces:

| Parameter | CLI (V1) | CLI (V2) | WebUI (V1) | WebUI (V2) | Real-Time |
|-----------|----------|----------|------------|------------|-----------|
| Diffusion Steps | 4-50 | 4-50 | 1-200 | 1-200 | 4-10 |
| Length Adjust | 0.5-2.0 | 0.5-2.0 | 0.5-2.0 | 0.5-2.0 | N/A |
| F0 Condition | True/False | N/A | True/False | N/A | N/A |
| CFG Rate | 0.0-1.0 | N/A | 0.0-1.0 | N/A | 0.0-0.7 |
| Intelligibility CFG | N/A | 0.0-1.0 | N/A | 0.0-1.0 | N/A |
| Similarity CFG | N/A | 0.0-1.0 | N/A | 0.0-1.0 | N/A |
| Block Time | N/A | N/A | N/A | N/A | 0.1-0.5s |
| Crossfade Length | N/A | N/A | N/A | N/A | 0.02-0.1s |

Sources: [README.md:50-95](), [README.md:98-127](), [README.md:129-156](), [app.py:110-125](), [app.py:167-186]()

### Web Interface Implementation

The web interfaces are implemented using Gradio, a Python library for creating web interfaces for machine learning models. The integrated app.py interface demonstrates how multiple interfaces can be combined into a single application:

1. When started, app.py parses command line arguments to determine which models to load
2. It then creates the appropriate interfaces based on enabled models
3. If both V1 and V2 are enabled, it creates a tabbed interface
4. Each tab provides the full functionality of its respective model

The interface creation process is modular, with separate functions for creating V1 and V2 interfaces:
- `create_v1_interface()` in [app.py:101-149]()
- `create_v2_interface()` in [app.py:152-207]()

Sources: [app.py:101-207](), [app.py:209-250]()

## Usage Recommendations

Based on the different interfaces available, here are recommendations for common use cases:

| Use Case | Recommended Interface | Recommended Model | Notes |
|----------|----------------------|------------------|-------|
| Regular Voice Conversion | app_vc.py or inference.py | V1 (seed-uvit-whisper-small-wavenet) | Best for general voice conversion |
| Singing Voice Conversion | app_svc.py or inference.py | V1 (seed-uvit-whisper-base) | Set F0 condition to True |
| Voice & Accent Conversion | app_vc_v2.py or inference_v2.py | V2 (hubert-bsqvae-small) | Set convert-style to True |
| Real-time Conversion | real-time-gui.py | V1 (seed-uvit-tat-xlsr-tiny) | Optimize settings based on hardware |
| Batch Processing | inference.py or inference_v2.py | Depends on task | Best for scripting or automation |

Sources: [README.md:38-47](), [README.md:50-95](), [README.md:98-127](), [README.md:129-156]()

---

