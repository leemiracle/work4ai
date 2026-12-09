<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Project/Retrieval-based-Voice-Conversion-WebUI · page 2 User Interfaces · fetched 2026-12-09 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config.json](configs/config.json)
- [gui_v1.py](gui_v1.py)
- [infer-web.py](infer-web.py)
- [infer/lib/infer_pack/models.py](infer/lib/infer_pack/models.py)
- [tools/rvc_for_realtime.py](tools/rvc_for_realtime.py)

</details>



This document provides an overview of the different user interfaces available in the Retrieval-based Voice Conversion WebUI system. The project offers two primary user interfaces, each designed for different use cases:

1. Web UI (infer-web.py) - A comprehensive web-based interface for model training, inference, and management
2. Real-time GUI (gui_v1.py) - A lightweight desktop application focused on low-latency real-time voice conversion

For detailed information about specific functions within these interfaces, see [Web UI](#2.1) and [Real-time GUI](#2.2).

## Interface Architecture Overview

```mermaid
flowchart TD
    User["User"]
    
    subgraph "User Interfaces"
        WebUI["Web UI\n(infer-web.py)"]
        RealTimeGUI["Real-time GUI\n(gui_v1.py)"]
    end
    
    subgraph "Core Components"
        VC["Voice Conversion Module\n(infer/modules/vc/modules.py)"]
        UVR["UVR5 Module\n(infer/modules/uvr5/modules.py)"]
        TrainLib["Training Library\n(infer/lib/train/*)"]
    end
    
    User --> WebUI
    User --> RealTimeGUI
    
    WebUI --> VC
    WebUI --> UVR
    WebUI --> TrainLib
    
    RealTimeGUI --> RTEngine["Real-time VC Engine\n(infer/lib/rtrvc.py)"]
    RTEngine --> VC
```

Sources: [infer-web.py:1-10](), [gui_v1.py:1-20]()

## Web UI

The Web UI is implemented using Gradio, a Python library for creating customizable web interfaces for machine learning models. It provides a comprehensive interface for all system functions including voice conversion, model training, and audio processing.

### Key Features

- Single and batch voice conversion
- Model training and management
- Audio source separation (UVR5)
- Index creation for retrieval-based conversion
- Model information display and modification

### Interface Structure

```mermaid
flowchart TD
    subgraph "Web UI Components"
        MainBlocks["Main Blocks Container"]
        MainBlocks --> HeaderMD["Header\n(Title & License Info)"]
        
        MainBlocks --> TabContainer["Tab Container"]
        
        TabContainer --> InferenceTab["Model Inference Tab"]
        InferenceTab --> SingleInference["Single Inference Tab"]
        InferenceTab --> BatchInference["Batch Inference Tab"]
        
        TabContainer --> ProcessingTab["Process Tab"]
        ProcessingTab --> UVR5Interface["UVR5 Audio Separation"]
        
        TabContainer --> TrainingTab["Model Training Tab"]
        TrainingTab --> PreprocessInterface["Dataset Preprocessing"]
        TrainingTab --> FeatureExtractionInterface["Feature Extraction"]
        TrainingTab --> ModelTrainingInterface["Model Training"]
        TrainingTab --> IndexCreationInterface["Index Creation"]
        
        TabContainer --> ExtraTab["Extra Functions Tab"]
        ExtraTab --> ModelInfoInterface["Model Info Viewer"]
        ExtraTab --> ModelMergeInterface["Model Fusion"]
        ExtraTab --> ModelExtractionInterface["Small Model Extraction"]
        ExtraTab --> OnnxExportInterface["ONNX Export"]
    end
```

Sources: [infer-web.py:809-1067]()

### Implementation Details

The Web UI is implemented as a Gradio application in `infer-web.py`. The main interface is defined using Gradio's `Blocks` component and organized into tabs for different functionalities.

Key components include:

1. **Model Inference Tab**:
   - Dropdown for selecting voice models
   - Controls for pitch shifting, audio paths, and feature indices
   - Audio processing parameters like resample rate and filter settings
   - Convert button and output display area

2. **Processing Tab**:
   - UVR5 vocal separation tools
   - Audio format conversion

3. **Training Tab**:
   - Dataset preprocessing controls
   - Feature extraction settings
   - Model training parameters
   - Index training for retrieval

4. **Extra Functions Tab**:
   - Model information display
   - Model fusion tools
   - Small model extraction for deployment
   - ONNX export functionality

The interface connects directly to the core modules of the system:

- Voice conversion module (`VC` class)
- UVR5 audio separation (`uvr` module)
- Training functions for model and index creation

Sources: [infer-web.py:53-54](), [infer-web.py:809-1067]()

## Real-time GUI

The Real-time GUI is a PySimpleGUI-based desktop application focused on low-latency voice conversion for real-time applications. It prioritizes performance and simplicity over the comprehensive feature set of the Web UI.

### Key Features

- Real-time voice conversion with minimal latency
- Audio device selection and configuration
- Pitch and formant shifting
- Multiple F0 (pitch) extraction algorithms
- Noise reduction and audio processing options

### Interface Structure

```mermaid
flowchart TD
    subgraph "Real-time GUI Components"
        MainWindow["Main Window\n(GUI class)"]
        
        MainWindow --> ModelFrame["Model Loading Frame"]
        ModelFrame --> PthSelector["Model (.pth) File Selector"]
        ModelFrame --> IndexSelector["Index File Selector"]
        
        MainWindow --> AudioDeviceFrame["Audio Device Frame"]
        AudioDeviceFrame --> HostAPISelector["Host API Selector"]
        AudioDeviceFrame --> InputDeviceSelector["Input Device Selector"]
        AudioDeviceFrame --> OutputDeviceSelector["Output Device Selector"]
        AudioDeviceFrame --> SampleRateSettings["Sample Rate Settings"]
        
        MainWindow --> GeneralSettingsFrame["General Settings Frame"]
        GeneralSettingsFrame --> ThresholdSlider["Response Threshold"]
        GeneralSettingsFrame --> PitchSlider["Pitch Setting"]
        GeneralSettingsFrame --> FormantSlider["Gender Factor/Voice Thickness"]
        GeneralSettingsFrame --> IndexRateSlider["Index Rate"]
        GeneralSettingsFrame --> RMSMixRateSlider["Loudness Factor"]
        GeneralSettingsFrame --> F0MethodRadio["Pitch Algorithm Selection"]
        
        MainWindow --> PerformanceFrame["Performance Settings Frame"]
        PerformanceFrame --> BlockTimeSlider["Sampling Length"]
        PerformanceFrame --> CPUSlider["Harvest Process Count"]
        PerformanceFrame --> CrossfadeSlider["Fade In/Out Length"]
        PerformanceFrame --> ExtraTimeSlider["Extra Inference Time"]
        PerformanceFrame --> NoiseReduceCheckboxes["Noise Reduction Options"]
        PerformanceFrame --> PhaseVocoderCheckbox["Phase Vocoder Option"]
        
        MainWindow --> ControlButtons["Control Buttons"]
        ControlButtons --> StartButton["Start Conversion"]
        ControlButtons --> StopButton["Stop Conversion"]
        ControlButtons --> FunctionRadio["Function Selection\n(Input/Output)"]
        
        MainWindow --> PerformanceMetrics["Performance Metrics Display"]
        PerformanceMetrics --> DelayDisplay["Algorithm Delay Display"]
        PerformanceMetrics --> InferTimeDisplay["Inference Time Display"]
    end
```

Sources: [gui_v1.py:137-532]()

### Implementation Details

The Real-time GUI is implemented in `gui_v1.py` using PySimpleGUI (imported as FreeSimpleGUI). The main interface is managed by the `GUI` class, which handles the creation of the interface and event processing.

The interface is organized into several frames:

1. **Model Loading Frame**:
   - File browsers for selecting model (.pth) and index files

2. **Audio Device Frame**:
   - Selection of audio host API (e.g., WASAPI, MME)
   - Input and output device selection
   - Sample rate configuration options

3. **General Settings Frame**:
   - Controls for voice modification (pitch, formant)
   - Threshold for audio processing
   - Index rate for retrieval-based conversion
   - Selection of F0 (pitch) extraction algorithm

4. **Performance Settings Frame**:
   - Block time and crossfade settings
   - CPU utilization controls
   - Noise reduction and audio processing options

5. **Control Buttons**:
   - Start/stop buttons for voice conversion
   - Function selection (input monitoring or output conversion)
   - Performance metrics display (latency, inference time)

The real-time processing is handled by a streaming audio system built on `sounddevice`, which captures audio, processes it through the voice conversion pipeline, and plays it back with minimal latency.

Sources: [gui_v1.py:137-532](), [gui_v1.py:848-877]()

## Audio Processing Pipeline

```mermaid
flowchart LR
    subgraph "UI Input"
        WebUIInput["Web UI Input Parameters"]
        RTGUIInput["Real-time GUI Input Parameters"]
    end
    
    subgraph "Audio Processing"
        InputAudio["Input Audio"]
        Resampling["Resampling (16kHz)"]
        HuBERTFeatures["HuBERT Feature Extraction"]
        F0Extraction["F0/Pitch Extraction"]
        IndexRetrieval["Feature Retrieval via Index"]
        Synthesis["Neural Synthesis"]
        PostProcessing["Post-processing"]
    end
    
    subgraph "Output"
        OutputAudio["Converted Audio"]
    end
    
    WebUIInput --> |"Configuration"| AudioProcessing
    RTGUIInput --> |"Real-time Configuration"| AudioProcessing
    
    InputAudio --> Resampling
    Resampling --> HuBERTFeatures
    Resampling --> F0Extraction
    
    F0Extraction --> |"F0 Curve"| Synthesis
    HuBERTFeatures --> |"Content Features"| IndexRetrieval
    IndexRetrieval --> |"Retrieved Features"| Synthesis
    
    Synthesis --> PostProcessing
    PostProcessing --> OutputAudio
```

Sources: [infer-web.py:949-966](), [gui_v1.py:848-877](), [tools/rvc_for_realtime.py:347-446]()

## Interface Comparison

The following table compares the key characteristics of the two user interfaces:

| Feature | Web UI | Real-time GUI |
|---------|--------|---------------|
| **Primary Purpose** | Comprehensive model training and inference | Low-latency real-time voice conversion |
| **Technology** | Gradio (web-based) | PySimpleGUI (desktop application) |
| **Key Use Cases** | Model training, batch conversion, audio separation | Live streaming, real-time applications |
| **Latency** | Higher (optimized for quality) | Lower (optimized for speed) |
| **Feature Set** | Full system functionality | Focused on real-time conversion |
| **F0 Methods** | PM, Harvest, Crepe, RMVPE | PM, Harvest, Crepe, RMVPE, FCPE |
| **Audio Processing** | Comprehensive options | Performance-focused options |
| **Training Support** | Full training pipeline | No training functionality |

Sources: [infer-web.py:809-1067](), [gui_v1.py:137-532]()

## Voice Conversion Components Integration

Both interfaces ultimately utilize the same voice conversion core components, though the real-time GUI uses a specialized version optimized for streaming.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        WebUI["Web UI\n(infer-web.py)"]
        RealTimeGUI["Real-time GUI\n(gui_v1.py)"]
    end
    
    subgraph "Voice Conversion Components"
        VC["Voice Conversion Module\n(VC class)"]
        RTVC["Real-time Voice Conversion\n(RVC class)"]
        
        subgraph "Shared Components"
            HuBERT["HuBERT Model\n(Fairseq)"]
            F0Methods["F0 Extraction Methods\n(PM/Harvest/Crepe/RMVPE/FCPE)"]
            VocoderModels["Neural Vocoder Models\n(SynthesizerTrn classes)"]
            FeatureIndexing["Feature Indexing\n(FAISS)"]
        end
        
        VC --> HuBERT
        VC --> F0Methods
        VC --> VocoderModels
        VC --> FeatureIndexing
        
        RTVC --> HuBERT
        RTVC --> F0Methods
        RTVC --> VocoderModels
        RTVC --> FeatureIndexing
    end
    
    WebUI --> VC
    RealTimeGUI --> RTVC
```

Sources: [infer-web.py:53-54](), [gui_v1.py:709-720](), [tools/rvc_for_realtime.py:47-59](), [infer/lib/infer_pack/models.py:602-777]()

## Key Classes and Their Relationships

The interfaces interact with several key classes to provide voice conversion functionality:

```mermaid
classDiagram
    class VC {
        +vc_single()
        +vc_batch()
        +get_vc()
    }
    
    class RVC {
        +__init__()
        +infer()
        +get_f0()
        +get_f0_crepe()
        +get_f0_rmvpe()
        +get_f0_fcpe()
        +change_key()
        +change_index_rate()
    }
    
    class SynthesizerTrnMs256NSFsid {
        +forward()
        +infer()
    }
    
    class SynthesizerTrnMs768NSFsid {
        +forward()
        +infer()
    }
    
    class GUI {
        +__init__()
        +load()
        +launcher()
        +event_handler()
        +set_values()
        +start_vc()
        +start_stream()
        +stop_stream()
        +audio_callback()
    }
    
    class GUIConfig {
        +pth_path: str
        +index_path: str
        +pitch: int
        +formant: float
        +sr_type: str
        +block_time: float
        +...other properties
    }
    
    VC <-- "infer-web.py"
    RVC <-- "gui_v1.py"
    
    SynthesizerTrnMs256NSFsid <-- VC
    SynthesizerTrnMs768NSFsid <-- VC
    SynthesizerTrnMs256NSFsid <-- RVC
    SynthesizerTrnMs768NSFsid <-- RVC
    
    GUI --* GUIConfig
    GUI --> RVC
```

Sources: [infer-web.py:53-54](), [tools/rvc_for_realtime.py:47-59](), [infer/lib/infer_pack/models.py:602-777](), [gui_v1.py:114-136](), [gui_v1.py:137-532]()

The user interfaces provide different ways to interact with the same underlying voice conversion technology. The Web UI offers a comprehensive feature set for model training, voice conversion, and model management through a web browser. The Real-time GUI focuses specifically on low-latency voice conversion for real-time applications. Both interfaces connect to the same core voice conversion components, but the Real-time GUI uses optimized implementations for streaming audio processing.

---

