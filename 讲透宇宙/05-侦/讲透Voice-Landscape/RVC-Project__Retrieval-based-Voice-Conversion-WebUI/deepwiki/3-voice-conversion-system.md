<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Project/Retrieval-based-Voice-Conversion-WebUI · page 3 Voice Conversion System · fetched 2026-12-09 -->

# Voice Conversion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer-web.py](infer-web.py)
- [infer/modules/vc/__init__.py](infer/modules/vc/__init__.py)
- [infer/modules/vc/modules.py](infer/modules/vc/modules.py)
- [infer/modules/vc/pipeline.py](infer/modules/vc/pipeline.py)
- [infer/modules/vc/utils.py](infer/modules/vc/utils.py)

</details>



## Purpose and Scope

The Voice Conversion System is the core component of Retrieval-based Voice Conversion WebUI, responsible for transforming input audio to match the voice characteristics of a target speaker. It implements a retrieval-based approach that replaces input features with training set features to minimize tone leakage. This page explains the system architecture, components, and workflow, focusing on the inference process. For training models, see [Training Pipeline](#4). For using the web interface, see [Web UI](#2.1).

## System Architecture

The Voice Conversion System consists of several interconnected components that process audio data through various transformation stages.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Voice Conversion System"
        VC["VC Class"]
        Pipeline["Pipeline Class"]
        Utils["Utility Functions"]
        
        VC -->|"Uses"| Pipeline
        VC -->|"Uses"| Utils
        Pipeline -->|"Uses"| Utils
    end
    
    subgraph "External Models"
        Hubert["Hubert Model"]
        Synthesizer["Neural Vocoder Models"]
        F0Extractors["F0 Extraction Modules"]
        FAISSIndex["FAISS Index"]
    end
    
    VC -->|"Loads"| Hubert
    VC -->|"Loads"| Synthesizer
    Pipeline -->|"Uses"| F0Extractors
    Pipeline -->|"Uses"| FAISSIndex
    
    Audio["Input Audio"] -->|"Process"| VC
    VC -->|"Returns"| ConvertedAudio["Converted Audio"]
```

Sources: [infer/modules/vc/modules.py](infer/modules/vc/modules.py), [infer/modules/vc/pipeline.py](infer/modules/vc/pipeline.py), [infer/modules/vc/utils.py](infer/modules/vc/utils.py)

### Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant VC as "VC Class"
    participant Pipeline as "Pipeline Class"
    participant Hubert as "Hubert Model"
    participant F0 as "F0 Extractor"
    participant FAISS as "FAISS Index"
    participant Vocoder as "Neural Vocoder"
    
    User->>VC: vc_single(sid, input_audio_path, ...)
    VC->>VC: Load model if not loaded
    VC->>Hubert: Load Hubert if not loaded
    VC->>Pipeline: pipeline(hubert_model, net_g, sid, audio, ...)
    
    Pipeline->>FAISS: Read index if provided
    Pipeline->>Pipeline: Preprocess audio
    Pipeline->>F0: Extract F0/pitch data
    F0-->>Pipeline: Return pitch information
    
    Pipeline->>Hubert: Extract features
    Hubert-->>Pipeline: Return feature vector
    
    alt If index and index_rate > 0
        Pipeline->>FAISS: Search features in index
        FAISS-->>Pipeline: Return retrieved features
        Pipeline->>Pipeline: Mix original and retrieved features
    end
    
    Pipeline->>Pipeline: Apply voice protection if enabled
    Pipeline->>Vocoder: Convert audio
    Vocoder-->>Pipeline: Return converted audio
    
    Pipeline->>Pipeline: Post-process audio
    Pipeline-->>VC: Return processed audio
    VC-->>User: Return output audio and info
```

Sources: [infer/modules/vc/modules.py:146-225](infer/modules/vc/modules.py:146-225), [infer/modules/vc/pipeline.py:281-457](infer/modules/vc/pipeline.py:281-457)

## Core Components

### VC Class

The `VC` class in [infer/modules/vc/modules.py](infer/modules/vc/modules.py) serves as the main interface for voice conversion operations. It handles model loading, management, and provides methods for single and batch conversion.

Key methods:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `get_vc(sid, ...)` | Loads the voice model for a specified speaker ID | `sid`: Speaker ID |
| `vc_single(...)` | Converts a single audio file | `sid`, `input_audio_path`, `f0_up_key`, `f0_method`, etc. |
| `vc_multi(...)` | Batch converts multiple audio files | `sid`, `dir_path`, `paths`, `f0_method`, etc. |

When a model is loaded via `get_vc()`, the appropriate neural vocoder is selected based on the model version and F0 support:

```mermaid
flowchart TD
    LoadModel["Load Model Checkpoint"] --> CheckVersion{"Check Version"}
    CheckVersion -->|"v1"| CheckF0_v1{"Check if_f0"}
    CheckVersion -->|"v2"| CheckF0_v2{"Check if_f0"}
    
    CheckF0_v1 -->|"if_f0=1"| SynthV1F0["SynthesizerTrnMs256NSFsid"]
    CheckF0_v1 -->|"if_f0=0"| SynthV1NoF0["SynthesizerTrnMs256NSFsid_nono"]
    
    CheckF0_v2 -->|"if_f0=1"| SynthV2F0["SynthesizerTrnMs768NSFsid"]
    CheckF0_v2 -->|"if_f0=0"| SynthV2NoF0["SynthesizerTrnMs768NSFsid_nono"]
```

Sources: [infer/modules/vc/modules.py:36-144](infer/modules/vc/modules.py:36-144)

### Pipeline Class

The `Pipeline` class in [infer/modules/vc/pipeline.py](infer/modules/vc/pipeline.py) handles the actual audio processing pipeline, including feature extraction, F0 extraction, and voice conversion.

Key methods:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `get_f0(...)` | Extracts pitch information | `input_audio_path`, `x`, `f0_up_key`, `f0_method`, etc. |
| `vc(...)` | Performs the core voice conversion | `model`, `net_g`, `sid`, `audio0`, `pitch`, etc. |
| `pipeline(...)` | Orchestrates the full conversion process | `model`, `net_g`, `sid`, `audio`, `f0_method`, etc. |

Sources: [infer/modules/vc/pipeline.py:65-457](infer/modules/vc/pipeline.py:65-457)

### Utility Functions

The [infer/modules/vc/utils.py](infer/modules/vc/utils.py) file contains utility functions supporting the voice conversion process:

| Function | Purpose |
|----------|---------|
| `get_index_path_from_model(sid)` | Finds the corresponding index file for a model |
| `load_hubert(config)` | Loads and configures the Hubert model for feature extraction |

Sources: [infer/modules/vc/utils.py:6-33](infer/modules/vc/utils.py:6-33)

## Voice Conversion Process

### Audio Processing Pipeline

```mermaid
flowchart LR
    Input["Input Audio"] --> Preprocess["Preprocess Audio"]
    Preprocess --> FeatExtract["Feature Extraction\n(Hubert)"]
    Preprocess --> F0Extract["F0 Extraction"]
    
    F0Extract --> F0Method{"F0 Method"}
    F0Method -->|"pm"| PM["Parselmouth"]
    F0Method -->|"harvest"| Harvest["PyWorld Harvest"]
    F0Method -->|"crepe"| Crepe["TorchCrepe"]
    F0Method -->|"rmvpe"| RMVPE["RMVPE Model"]
    
    PM & Harvest & Crepe & RMVPE --> ProcessedF0["Processed F0"]
    
    FeatExtract --> Features["Audio Features"]
    
    Features --> IndexRetrieval{"Index Retrieval"}
    IndexRetrieval -->|"If index provided"| RetrieveFeatures["Retrieve Features\nfrom FAISS Index"]
    IndexRetrieval -->|"No index"| NoRetrieve["Use Original Features"]
    
    RetrieveFeatures --> MixFeatures["Mix Retrieved and\nOriginal Features"]
    NoRetrieve --> OrigFeatures["Original Features"]
    
    MixFeatures & OrigFeatures --> Protection{"Voice Protection"}
    Protection -->|"protect < 0.5"| ApplyProtect["Apply Voice Protection"]
    Protection -->|"protect >= 0.5"| NoProtect["No Protection"]
    
    ProcessedF0 --> VoiceConversion["Voice Conversion\n(Neural Vocoder)"]
    ApplyProtect & NoProtect --> VoiceConversion
    
    VoiceConversion --> PostProcess["Post-Processing"]
    PostProcess --> Output["Converted Audio"]
```

Sources: [infer/modules/vc/pipeline.py:281-457](infer/modules/vc/pipeline.py:281-457)

### F0 Extraction Methods

The system supports multiple methods for extracting F0 (pitch) information from audio, each with different characteristics:

| Method | Implementation | Characteristics | Best For |
|--------|---------------|-----------------|----------|
| PM (Parselmouth) | `parselmouth.Sound(...)` | Fast but less accurate for non-song inputs | Song inputs |
| Harvest | `pyworld.harvest(...)` | Good for low frequencies but very slow | Low voices |
| Crepe | `torchcrepe.predict(...)` | High accuracy but GPU-intensive | When quality is critical |
| RMVPE | `RMVPE.infer_from_audio(...)` | Best quality, moderate GPU usage | General purpose |

Sources: [infer/modules/vc/pipeline.py:84-154](infer/modules/vc/pipeline.py:84-154), [README.md:53-54](README.md:53-54)

### Feature Retrieval

A key aspect of Retrieval-based Voice Conversion is replacing input audio features with features from the training set using a FAISS index. This process helps minimize tone leakage:

```mermaid
flowchart TD
    HubertFeatures["Hubert Features"] --> FAISSSearch["FAISS Search"]
    FAISSIndex["FAISS Index\n(Training Set Features)"] --> FAISSSearch
    FAISSSearch --> TopMatches["Top Matches"]
    TopMatches --> WeightedAverage["Weighted Average of Matches"]
    HubertFeatures --> FeatureMix["Feature Mixing"]
    WeightedAverage --> FeatureMix
    FeatureMix --> MixedFeatures["Mixed Features\n(Based on index_rate)"]
    MixedFeatures --> VoiceConversion["Neural Vocoder"]
```

Sources: [infer/modules/vc/pipeline.py:222-245](infer/modules/vc/pipeline.py:222-245), [README.md:48](README.md:48)

## Advanced Features

### Voice Protection

The system includes a voice protection feature that helps preserve unvoiced sounds and breaths to prevent artifacts like electrical tearing sounds:

```python
if protect < 0.5 and pitch is not None and pitchf is not None:
    pitchff = pitchf.clone()
    pitchff[pitchf > 0] = 1
    pitchff[pitchf < 1] = protect
    pitchff = pitchff.unsqueeze(-1)
    feats = feats * pitchff + feats0 * (1 - pitchff)
```

The `protect` parameter (range 0-0.5) controls the strength of protection, with lower values providing stronger protection but potentially reducing the index effect.

Sources: [infer/modules/vc/pipeline.py:260-266](infer/modules/vc/pipeline.py:260-266), [README.md:53](README.md:53)

### Volume Envelope Mixing

The system can mix the output volume envelope with the input's, which helps maintain the original volume dynamics:

```python
if rms_mix_rate != 1:
    audio_opt = change_rms(audio, 16000, audio_opt, tgt_sr, rms_mix_rate)
```

The `rms_mix_rate` parameter controls this feature, with values closer to 1 favoring the output envelope.

Sources: [infer/modules/vc/pipeline.py:443-444](infer/modules/vc/pipeline.py:443-444)

## Neural Vocoder Models

The system supports several neural vocoder models depending on the version and F0 support:

| Model Class | Version | F0 Support | Description |
|-------------|---------|------------|-------------|
| `SynthesizerTrnMs256NSFsid` | v1 | Yes | Original model with F0 support |
| `SynthesizerTrnMs256NSFsid_nono` | v1 | No | Original model without F0 support |
| `SynthesizerTrnMs768NSFsid` | v2 | Yes | Enhanced model with F0 support (768-dim features) |
| `SynthesizerTrnMs768NSFsid_nono` | v2 | No | Enhanced model without F0 support |

Sources: [infer/modules/vc/modules.py:109-127](infer/modules/vc/modules.py:109-127)

## Usage Examples

### Single Audio Conversion

```python
vc = VC(config)
info, audio = vc.vc_single(
    sid=0,                      # Speaker ID
    input_audio_path="input.wav",  # Input audio path
    f0_up_key=0,                # Pitch shift (semitones)
    f0_file=None,               # F0 file (optional)
    f0_method="rmvpe",          # F0 extraction method
    file_index="model.index",   # Index file path
    file_index2="",             # Alternative index path
    index_rate=0.75,            # Index rate
    filter_radius=3,            # Filter radius
    resample_sr=0,              # Resample rate (0 for no resampling)
    rms_mix_rate=0.25,          # RMS mix rate
    protect=0.33                # Voice protection
)
```

### Batch Conversion

```python
vc = VC(config)
for info in vc.vc_multi(
    sid=0,                      # Speaker ID
    dir_path="input_dir",       # Input directory
    opt_root="output_dir",      # Output directory
    paths=[],                   # List of paths (if dir_path is empty)
    f0_up_key=0,                # Pitch shift (semitones)
    f0_method="rmvpe",          # F0 extraction method
    file_index="model.index",   # Index file path
    file_index2="",             # Alternative index path
    index_rate=0.75,            # Index rate
    filter_radius=3,            # Filter radius
    resample_sr=0,              # Resample rate (0 for no resampling)
    rms_mix_rate=0.25,          # RMS mix rate
    protect=0.33,               # Voice protection
    format1="wav"               # Output format
):
    print(info)
```

Sources: [infer/modules/vc/modules.py:146-225](infer/modules/vc/modules.py:146-225), [infer/modules/vc/modules.py:227-304](infer/modules/vc/modules.py:227-304)

## Integration in the Larger System

The Voice Conversion System is used by both the main WebUI and the Real-time GUI interfaces:

```mermaid
flowchart TD
    User[User] --> WebUI["WebUI Interface\n(infer-web.py)"]
    User --> RealTimeGUI["Real-time GUI\n(gui_v1.py)"]
    
    WebUI --> VC["Voice Conversion System\n(VC Class)"]
    RealTimeGUI --> VC
    
    VC --> HubertFeatures["Feature Extraction\n(Hubert)"]
    VC --> F0Extraction["F0/Pitch Extraction\n(PM/Harvest/Crepe/RMVPE)"]
    VC --> FeatureRetrieval["Feature Retrieval\n(FAISS Index)"]
    VC --> NeuralVocoder["Neural Synthesis\n(SynthesizerTrn Models)"]
    
    HubertFeatures & F0Extraction & FeatureRetrieval --> NeuralVocoder
    NeuralVocoder --> ConvertedAudio["Converted Audio"]
```

Sources: [infer-web.py:53-54](infer-web.py:53-54), [README.md:32-43](README.md:32-43)

## Summary

The Voice Conversion System is a sophisticated audio processing pipeline that transforms input audio to match the voice characteristics of a target speaker. It achieves this through multiple stages:

1. Feature extraction using the Hubert model
2. F0/pitch extraction using various methods (PM, Harvest, Crepe, RMVPE)
3. Feature retrieval and replacement using FAISS index
4. Voice conversion using neural vocoder models
5. Post-processing including voice protection and volume envelope mixing

The system's retrieval-based approach reduces tone leakage, resulting in more accurate voice conversions with minimal contamination from the source speaker's voice characteristics.

Sources: [infer/modules/vc/modules.py](infer/modules/vc/modules.py), [infer/modules/vc/pipeline.py](infer/modules/vc/pipeline.py), [README.md:46-54](README.md:46-54)

---

