<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 2 Data Preparation · fetched 2026-12-09 -->

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bins/tts/preprocess.py](bins/tts/preprocess.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/model.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/model.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/openai.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/openai.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/timm_model.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/timm_model.py)
- [models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/tokenizer.py](models/tta/picoaudio/picoaudio/audioldm/clap/open_clip/tokenizer.py)
- [models/tts/base/tts_dataset.py](models/tts/base/tts_dataset.py)
- [models/tts/debatts/utils/g2p/english.py](models/tts/debatts/utils/g2p/english.py)
- [models/vocoders/gan/generator/apnet.py](models/vocoders/gan/generator/apnet.py)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)
- [preprocessors/Emilia/main.py](preprocessors/Emilia/main.py)
- [processors/acoustic_extractor.py](processors/acoustic_extractor.py)
- [processors/audio_features_extractor.py](processors/audio_features_extractor.py)
- [processors/descriptive_text_features_extractor.py](processors/descriptive_text_features_extractor.py)
- [processors/text_features_extractor.py](processors/text_features_extractor.py)
- [text/__init__.py](text/__init__.py)
- [utils/io.py](utils/io.py)

</details>



## Purpose and Scope

This document describes Amphion's data preparation infrastructure, which transforms raw audio files into training-ready features for speech generation models. Data preparation encompasses two major components: (1) the **Emilia preprocessing pipeline** for processing in-the-wild speech data, and (2) **feature extraction** for computing acoustic and content features from processed audio.

For information about training models with prepared data, see [Training](#7). For evaluation metrics computed on processed data, see [Evaluation and Metrics](#9).

---

## Data Preparation Pipeline Overview

The following diagram illustrates the complete data preparation workflow in Amphion, from raw audio sources to training-ready features:

```mermaid
graph TB
    RawAudio["Raw Audio Sources<br/>In-the-wild / Public Datasets"]
    
    subgraph EmiliaPipe["Emilia-Pipe (preprocessors/Emilia/)"]
        S0["Step 0: Standardization<br/>standardization()"]
        S1["Step 1: Source Separation<br/>source_separation()"]
        S2["Step 2: Speaker Diarization<br/>speaker_diarization()"]
        S3["Step 3: VAD Segmentation<br/>vad.vad() + cut_by_speaker_label()"]
        S4["Step 4: ASR<br/>asr() - WhisperX"]
        S5["Step 5: Filtering<br/>mos_prediction() + filter()"]
    end
    
    ProcessedAudio["Processed Audio<br/>24kHz, mono, normalized<br/>.mp3 + .json metadata"]
    
    subgraph PreprocessScript["bins/tts/preprocess.py"]
        PrepDataset["preprocess_dataset()"]
        ExtractAcoustic["extract_acoustic_features()"]
        ExtractContent["extract_content_features()"]
        ExtractPhone["extract_phonme_sequences()"]
        CalcStats["Calculate Statistics<br/>pitch, energy, mel min/max"]
    end
    
    subgraph AcousticExtractor["processors/acoustic_extractor.py"]
        MelExt["extract_mel_features()"]
        F0Ext["get_f0()"]
        EnergyExt["energy()"]
        DurationExt["get_duration()"]
    end
    
    subgraph ContentExtractor["processors/audio_features_extractor.py"]
        WhisperExt["WhisperExtractor"]
        ContentVecExt["ContentvecExtractor"]
        WenetExt["WenetExtractor"]
        HubertExt["HubertExtractor"]
    end
    
    FeatureStorage["Feature Storage<br/>processed_dir/&lt;dataset&gt;/<br/>mel/, f0/, energy/, phone/<br/>whisper/, contentvec/, etc."]
    
    MetadataJSON["Metadata Files<br/>train.json, valid.json<br/>singers.json, utt2spk"]
    
    Statistics["Statistics Files<br/>pitch_statistics.json<br/>mel_min_max.npy<br/>energy_stat.npy"]
    
    RawAudio --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> ProcessedAudio
    
    RawAudio --> PrepDataset
    ProcessedAudio --> PrepDataset
    
    PrepDataset --> ExtractAcoustic
    PrepDataset --> ExtractContent
    PrepDataset --> ExtractPhone
    
    ExtractAcoustic --> MelExt
    ExtractAcoustic --> F0Ext
    ExtractAcoustic --> EnergyExt
    ExtractAcoustic --> DurationExt
    
    ExtractContent --> WhisperExt
    ExtractContent --> ContentVecExt
    ExtractContent --> WenetExt
    ExtractContent --> HubertExt
    
    MelExt --> FeatureStorage
    F0Ext --> FeatureStorage
    EnergyExt --> FeatureStorage
    DurationExt --> FeatureStorage
    WhisperExt --> FeatureStorage
    ContentVecExt --> FeatureStorage
    WenetExt --> FeatureStorage
    HubertExt --> FeatureStorage
    
    PrepDataset --> MetadataJSON
    ExtractAcoustic --> CalcStats
    CalcStats --> Statistics
    
    FeatureStorage --> TrainingDataset["TTSDataset / SVCDataset<br/>models/tts/base/tts_dataset.py"]
    MetadataJSON --> TrainingDataset
    Statistics --> TrainingDataset
```

**Sources:**
- [preprocessors/Emilia/main.py:391-451]()
- [bins/tts/preprocess.py:94-227]()
- [processors/acoustic_extractor.py:30-51]()
- [processors/audio_features_extractor.py:32-174]()
- [models/tts/base/tts_dataset.py:31-295]()

---

## Emilia Dataset and Preprocessing Pipeline

### Overview

**Emilia** is a large-scale multilingual speech dataset containing 215.6k hours across 6 languages (English, Chinese, German, French, Japanese, Korean). **Emilia-Pipe** is the preprocessing pipeline that transforms raw in-the-wild audio into high-quality annotated data suitable for training speech generation models.

| Dataset Component | Hours  | License         |
|-------------------|--------|-----------------|
| Emilia            | 101.7k | CC BY-NC 4.0    |
| Emilia-YODAS      | 113.9k | CC BY 4.0       |
| **Total**         | **215.6k** | Mixed       |

**Sources:**
- [preprocessors/Emilia/README.md:20-38]()

### Emilia-Pipe: Six-Stage Processing

Emilia-Pipe processes raw audio through six sequential stages implemented in [preprocessors/Emilia/main.py](). The following diagram shows the detailed workflow with key functions:

```mermaid
graph LR
    subgraph Stage0["Stage 0: Standardization"]
        Input0["Raw Audio File<br/>.mp3/.wav/.flac"]
        Func0["standardization()"]
        Output0["24kHz, mono, 16-bit<br/>Volume normalized<br/>numpy array"]
        Input0 --> Func0
        Func0 --> Output0
    end
    
    subgraph Stage1["Stage 1: Source Separation"]
        Input1["Audio waveform"]
        Func1["source_separation()<br/>UVR-MDX-NET-Inst_HQ_3"]
        Output1["Vocals only<br/>BGM removed"]
        Input1 --> Func1
        Func1 --> Output1
    end
    
    subgraph Stage2["Stage 2: Speaker Diarization"]
        Input2["Audio waveform"]
        Func2["speaker_diarization()<br/>pyannote/speaker-diarization-3.1"]
        Output2["Speaker-labeled segments<br/>pandas DataFrame"]
        Input2 --> Func2
        Func2 --> Output2
    end
    
    subgraph Stage3["Stage 3: VAD Segmentation"]
        Input3["Speaker segments"]
        Func3["vad.vad() + cut_by_speaker_label()<br/>Silero VAD"]
        Output3["3-30s segments<br/>single speaker per segment"]
        Input3 --> Func3
        Func3 --> Output3
    end
    
    subgraph Stage4["Stage 4: ASR"]
        Input4["Audio segments"]
        Func4["asr()<br/>WhisperX batched inference"]
        Output4["Transcriptions + language labels"]
        Input4 --> Func4
        Func4 --> Output4
    end
    
    subgraph Stage5["Stage 5: Filtering"]
        Input5["Transcribed segments"]
        Func5["mos_prediction() + filter()<br/>DNSMOS P.835"]
        Output5["High-quality segments<br/>.mp3 + .json"]
        Input5 --> Func5
        Func5 --> Output5
    end
    
    Output0 --> Input1
    Output1 --> Input2
    Output2 --> Input3
    Output3 --> Input4
    Output4 --> Input5
```

**Sources:**
- [preprocessors/Emilia/main.py:34-94]()
- [preprocessors/Emilia/main.py:96-127]()
- [preprocessors/Emilia/main.py:130-164]()
- [preprocessors/Emilia/main.py:168-234]()
- [preprocessors/Emilia/main.py:237-335]()
- [preprocessors/Emilia/main.py:337-369]()
- [preprocessors/Emilia/main.py:371-389]()

### Stage Details

#### Stage 0: Standardization

The `standardization()` function normalizes audio to consistent specifications:
- **Sample rate**: 24kHz
- **Bit depth**: 16-bit
- **Channels**: Mono
- **Volume normalization**: Target -20 dBFS with gain limited to [-3, +3] dB

**Implementation:** [preprocessors/Emilia/main.py:34-94]()

#### Stage 1: Source Separation

The `source_separation()` function uses the UVR-MDX-NET-Inst_HQ_3 model to separate vocals from background music. Audio is resampled to 44.1kHz for processing, then resampled back to the original rate.

**Configuration:** Model path specified in `config.json` at `separate.step1.model_path`

**Implementation:** [preprocessors/Emilia/main.py:96-127]()

#### Stage 2: Speaker Diarization

The `speaker_diarization()` function uses pyannote/speaker-diarization-3.1 to identify speaker boundaries and assign speaker labels to temporal segments. Returns a pandas DataFrame with columns: `segment`, `label`, `speaker`, `start`, `end`.

**Configuration:** Requires HuggingFace access token in `config.json` at `huggingface_token`

**Implementation:** [preprocessors/Emilia/main.py:130-164]()

#### Stage 3: VAD Segmentation

Voice Activity Detection (VAD) using Silero VAD creates fine-grained segments. The `cut_by_speaker_label()` function post-processes segments with the following constraints:

- **Minimum segment length**: 3 seconds
- **Maximum segment length**: 30 seconds
- **Merge gap threshold**: 2 seconds (segments from same speaker closer than this are merged)
- Segments exceeding 30s are force-split

**Implementation:** 
- [preprocessors/Emilia/main.py:168-234]() for `cut_by_speaker_label()`
- Silero VAD wrapper in pipeline

#### Stage 4: ASR (Automatic Speech Recognition)

The `asr()` function uses WhisperX for batched transcription with language detection:

- **Multilingual mode**: Detects language per segment with probability threshold (0.8)
- **Supported languages**: Configured in `config.json` at `language.supported` (en, zh, de, fr, ja, ko)
- **Batched inference**: Processes multiple segments simultaneously for efficiency
- **Timestamp alignment**: Segments are temporarily adjusted for batching, then restored

**Implementation:** [preprocessors/Emilia/main.py:237-335]()

#### Stage 5: Filtering

Quality filtering using DNSMOS P.835 (Deep Noise Suppression Mean Opinion Score):

1. `mos_prediction()`: Computes DNSMOS overall quality score for each segment
2. `filter()`: Removes segments based on:
   - MOS score thresholds
   - Character duration constraints
   - Total duration limits

**Implementation:** 
- [preprocessors/Emilia/main.py:337-369]() for `mos_prediction()`
- [preprocessors/Emilia/main.py:371-389]() for `filter()`

### Running Emilia-Pipe

#### Configuration

Edit `config.json` to specify paths and parameters:

```json
{
    "language": {
        "multilingual": true,
        "supported": ["zh", "en", "fr", "ja", "ko", "de"]
    },
    "entrypoint": {
        "input_folder_path": "path/to/raw/audio",
        "SAMPLE_RATE": 24000
    },
    "separate": {
        "step1": {
            "model_path": "/path/to/UVR-MDX-NET-Inst_HQ_3.onnx"
        }
    },
    "mos_model": {
        "primary_model_path": "/path/to/sig_bak_ovr.onnx"
    },
    "huggingface_token": "hf_..."
}
```

#### Execution

```bash
conda activate AudioPipeline
export CUDA_VISIBLE_DEVICES=0
python preprocessors/Emilia/main.py
```

#### Output Format

Processed files are saved to `input_folder_path_processed/` with structure:

```
audio_name/
├── audio_name.json          # Metadata array
├── audio_name_0.mp3         # First segment
├── audio_name_1.mp3         # Second segment
└── ...
```

JSON metadata schema:
```json
[
    {
        "text": "Transcription text",
        "start": 67.18,
        "end": 74.41,
        "language": "en",
        "dnsmos": 3.44
    }
]
```

**Sources:**
- [preprocessors/Emilia/main.py:454-575]()
- [preprocessors/Emilia/README.md:82-157]()

---

## Feature Extraction

After preprocessing raw audio (via Emilia-Pipe or directly from public datasets), Amphion extracts two categories of features: **acoustic features** and **content features**. These features are computed by running the preprocessing script [bins/tts/preprocess.py]().

### Preprocessing Script Workflow

The main preprocessing entry point is `preprocess()` function which orchestrates:

```mermaid
graph TB
    Config["Load Config<br/>load_config()"]
    
    subgraph DatasetPrep["For each dataset in cfg.dataset"]
        PrepAlign["prepare_align()<br/>MFA preparation"]
        PrepDataset["preprocess_dataset()<br/>Split train/test"]
    end
    
    CalMeta["cal_metadata()<br/>Generate singers.json, utt2spk"]
    
    subgraph FeatureLoop["For each dataset"]
        ExtractAcoustic["extract_acoustic_features()<br/>Mel, F0, Energy, Duration"]
        CalcMelMinMax["cal_mel_min_max()<br/>Normalization stats"]
        CalcPitchStats["cal_pitch_statistics()<br/>Per-speaker F0 stats"]
        CalcEnergyStats["cal_energy_statistics()<br/>Per-speaker energy stats"]
    end
    
    subgraph ContentLoop["For each dataset"]
        ExtractContent["extract_content_features()<br/>Whisper, ContentVec, etc."]
    end
    
    subgraph PhoneLoop["For each dataset"]
        ExtractPhone["extract_phonme_sequences()<br/>Text to phone conversion"]
    end
    
    Config --> PrepAlign
    PrepAlign --> PrepDataset
    PrepDataset --> CalMeta
    CalMeta --> ExtractAcoustic
    ExtractAcoustic --> CalcMelMinMax
    ExtractAcoustic --> CalcPitchStats
    ExtractAcoustic --> CalcEnergyStats
    CalcEnergyStats --> ExtractContent
    ExtractContent --> ExtractPhone
```

**Execution:**
```bash
python bins/tts/preprocess.py \
    --config config.json \
    --num_workers 8 \
    --prepare_alignment False
```

**Sources:**
- [bins/tts/preprocess.py:94-227]()
- [bins/tts/preprocess.py:28-92]()

### Acoustic Feature Extraction

Acoustic features capture low-level spectral and prosodic characteristics of audio. The `extract_utt_acoustic_features_serial()` function processes each utterance sequentially, calling task-specific extractors.

#### Feature Types

| Feature | Description | Extractor | Output Dir |
|---------|-------------|-----------|------------|
| **Mel Spectrogram** | Log-scale mel-frequency spectrogram | `extract_mel_features()` | `mel_dir/` |
| **F0 (Pitch)** | Fundamental frequency contour | `get_f0()` | `pitch_dir/` |
| **Energy** | Frame-level energy/RMS amplitude | `energy()` or derived from mel | `energy_dir/` |
| **Duration** | Phoneme-level duration alignment | `get_duration()` | `duration_dir/` |
| **UV (Unvoiced)** | Binary voiced/unvoiced flags | Derived from F0 | `uv_dir/` |
| **Linear Spectrogram** | Linear-scale STFT magnitude | `extract_linear_features()` | `linear_dir/` |

#### Implementation: Acoustic Extractor

The following diagram shows the acoustic feature extraction flow for TTS:

```mermaid
graph TB
    Metadata["Metadata<br/>train.json / valid.json"]
    
    ExtractSerial["extract_utt_acoustic_features_serial()"]
    
    subgraph PerUtterance["For each utterance"]
        LoadAudio["Load audio<br/>audio.load_audio_torch()"]
        
        ExtractDuration["extract_duration<br/>get_duration() via MFA"]
        
        ExtractMel["extract_mel<br/>extract_mel_features_tts()"]
        
        ExtractEnergy["extract_energy<br/>From mel or waveform"]
        
        ExtractPitch["extract_pitch<br/>f0.get_f0()"]
        
        ExtractUV["extract_uv<br/>uv = (pitch != 0)"]
        
        ExtractAudio["extract_audio<br/>Save waveform"]
        
        SaveFeatures["save_feature()<br/>Save .npy files"]
    end
    
    CalcStats["Calculate Statistics<br/>Per-speaker normalization"]
    
    Metadata --> ExtractSerial
    ExtractSerial --> LoadAudio
    LoadAudio --> ExtractDuration
    LoadAudio --> ExtractMel
    LoadAudio --> ExtractEnergy
    LoadAudio --> ExtractPitch
    ExtractPitch --> ExtractUV
    LoadAudio --> ExtractAudio
    
    ExtractDuration --> SaveFeatures
    ExtractMel --> SaveFeatures
    ExtractEnergy --> SaveFeatures
    ExtractPitch --> SaveFeatures
    ExtractUV --> SaveFeatures
    ExtractAudio --> SaveFeatures
    
    SaveFeatures --> CalcStats
```

**Key Functions:**

- **`extract_utt_acoustic_features_tts()`**: TTS-specific acoustic extraction
  - [processors/acoustic_extractor.py:225-366]()
- **`extract_mel_features_tts()`**: Mel spectrogram with Tacotron STFT
  - Referenced in [processors/acoustic_extractor.py:286-293]()
- **`get_f0()`**: F0 extraction using various algorithms (PyWorld, CREPE, etc.)
  - Referenced in [processors/acoustic_extractor.py:330]()
- **`save_feature()`**: Save numpy arrays to disk
  - [utils/io.py:12-31]()

**Configuration Options (in `cfg.preprocess`):**

- `extract_mel`: Enable mel spectrogram extraction
- `extract_pitch`: Enable F0 extraction
- `extract_energy`: Enable energy extraction
- `extract_duration`: Enable phoneme duration extraction via MFA
- `extract_uv`: Enable voiced/unvoiced flag extraction
- `mel_extract_mode`: "taco" (Tacotron STFT) or default
- `energy_extract_mode`: "from_mel", "from_waveform", or "from_tacotron_stft"

**Sources:**
- [processors/acoustic_extractor.py:77-95]()
- [processors/acoustic_extractor.py:225-366]()
- [processors/acoustic_extractor.py:368-450]()

#### Statistics Calculation

After feature extraction, per-speaker statistics are computed for normalization during training:

**Pitch Statistics** (`cal_pitch_statistics()`):
- Computes mean, std, min, max, median for each speaker
- Separate stats for voiced positions and total positions (including unvoiced)
- Saved to `pitch_dir/statistics.json` or `phone_pitch_dir/statistics.json`

**Energy Statistics** (`cal_energy_statistics()`):
- Similar to pitch statistics
- Saved to `energy_dir/statistics.json` or `phone_energy_dir/statistics.json`

**Mel Min/Max** (`cal_mel_min_max()`):
- Channel-wise minimum and maximum values for mel spectrograms
- Enables min-max normalization to [-1, 1] range
- Saved to `mel_min_max_stats_dir/mel_min.npy` and `mel_max.npy`

**Sources:**
- [processors/acoustic_extractor.py:669-756]() - `cal_pitch_statistics()`
- [processors/acoustic_extractor.py:758-839]() - `cal_energy_statistics()`
- [processors/acoustic_extractor.py:462-500]() - `cal_mel_min_max()`

### Content Feature Extraction

Content features capture high-level semantic and linguistic information using pretrained self-supervised learning (SSL) models. The `AudioFeaturesExtractor` class provides a unified interface for extracting features from multiple models.

#### Supported Content Features

| Feature | Model | Extractor Class | Output Dimension | Use Case |
|---------|-------|----------------|------------------|----------|
| **Whisper** | OpenAI Whisper (large-v2) | `WhisperExtractor` | Variable (1280 for large) | ASR-based content, multilingual |
| **ContentVec** | ContentVec SSL | `ContentvecExtractor` | 256 or 768 | Speaker-disentangled content |
| **WeNet** | WeNet ASR | `WenetExtractor` | 256 | Mandarin ASR content |
| **HuBERT** | HuBERT clusters | `HubertExtractor` | Clusters + features | Discrete units |

#### Implementation: Content Extractor

The `AudioFeaturesExtractor` class in [processors/audio_features_extractor.py]() provides lazy loading of pretrained models:

```mermaid
graph TB
    AudioInput["Audio Waveform<br/>Tensor [B, T]"]
    
    FeatureExtractor["AudioFeaturesExtractor(cfg)"]
    
    subgraph LazyLoading["Lazy Model Loading"]
        WhisperCheck{"Has whisper_extractor?"}
        WhisperLoad["Load WhisperExtractor<br/>whisper-large-v2"]
        
        ContentVecCheck{"Has contentvec_extractor?"}
        ContentVecLoad["Load ContentvecExtractor"]
        
        WenetCheck{"Has wenet_extractor?"}
        WenetLoad["Load WenetExtractor"]
        
        HubertCheck{"Has hubert_extractor?"}
        HubertLoad["Load HubertExtractor"]
    end
    
    Extract["Extract Features<br/>extract_content_features()"]
    ReTrans["Resample/Interpolate<br/>ReTrans() to target length"]
    
    OutputFeatures["Output Features<br/>Tensor [B, target_len, D]"]
    
    AudioInput --> FeatureExtractor
    FeatureExtractor --> WhisperCheck
    WhisperCheck -->|No| WhisperLoad
    WhisperCheck -->|Yes| Extract
    WhisperLoad --> Extract
    
    FeatureExtractor --> ContentVecCheck
    ContentVecCheck -->|No| ContentVecLoad
    ContentVecCheck -->|Yes| Extract
    ContentVecLoad --> Extract
    
    FeatureExtractor --> WenetCheck
    WenetCheck -->|No| WenetLoad
    WenetCheck -->|Yes| Extract
    WenetLoad --> Extract
    
    FeatureExtractor --> HubertCheck
    HubertCheck -->|No| HubertLoad
    HubertCheck -->|Yes| Extract
    HubertLoad --> Extract
    
    Extract --> ReTrans
    ReTrans --> OutputFeatures
```

**Key Methods:**

- **`get_whisper_features(wavs, target_frame_len)`**: Extract Whisper encoder features
  - [processors/audio_features_extractor.py:103-119]()
- **`get_contentvec_features(wavs, target_frame_len)`**: Extract ContentVec features
  - [processors/audio_features_extractor.py:121-139]()
- **`get_wenet_features(wavs, target_frame_len, wav_lens=None)`**: Extract WeNet features
  - [processors/audio_features_extractor.py:141-158]()
- **`get_hubert_features(wavs)`**: Extract HuBERT clusters and features
  - [processors/audio_features_extractor.py:160-174]()

**Configuration:**

Content feature extraction is enabled via `extract_content_features()` in preprocessing:

```bash
python bins/tts/preprocess.py --config config.json
```

Configuration in `config.json`:
```json
{
    "preprocess": {
        "extract_whisper": true,
        "extract_contentvec": true,
        "extract_wenet": false,
        "whisper_model": "large-v2",
        "contentvec_model": "contentvec_base"
    }
}
```

**Sources:**
- [processors/audio_features_extractor.py:32-174]()
- [bins/tts/preprocess.py:53-73]()

---

## Dataset Classes and Data Loading

After features are extracted and saved to disk, they are loaded during training by dataset classes. The primary dataset class for TTS is `TTSDataset`, which implements lazy loading and dynamic batching.

### TTSDataset Architecture

```mermaid
graph TB
    MetadataFile["Metadata JSON<br/>train.json / valid.json"]
    
    InitDataset["TTSDataset.__init__()"]
    
    subgraph Initialization["Dataset Initialization"]
        LoadMeta["Load metadata<br/>get_metadata()"]
        LoadSpk2ID["Load spk2id, utt2spk<br/>Speaker mappings"]
        BuildPaths["Build feature path maps<br/>utt2mel_path, utt2frame_pitch_path, etc."]
    end
    
    GetItem["__getitem__(index)"]
    
    subgraph FeatureLoading["Feature Loading per Item"]
        LoadMel["Load mel<br/>np.load(utt2mel_path[utt])"]
        NormMel["Normalize mel<br/>cal_normalized_mel()"]
        
        LoadPitch["Load pitch<br/>np.load(utt2frame_pitch_path[utt])"]
        AlignPitch["Align length<br/>align_length()"]
        
        LoadEnergy["Load energy<br/>np.load(utt2frame_energy_path[utt])"]
        AlignEnergy["Align length<br/>align_length()"]
        
        LoadAudio["Load audio<br/>torchaudio.load()"]
        
        LoadPhone["Load phone sequence<br/>self.utt2seq[utt]"]
    end
    
    ReturnFeature["Return single_feature dict"]
    
    Collator["TTSCollator.__call__()"]
    
    subgraph Batching["Batch Collation"]
        PadSequences["Pad sequences<br/>pad_sequence()"]
        CreateMasks["Create masks<br/>For target_len, phone_len"]
    end
    
    BatchOutput["Batched tensors<br/>mel, pitch, energy, phone_seq, masks"]
    
    MetadataFile --> InitDataset
    InitDataset --> LoadMeta
    LoadMeta --> LoadSpk2ID
    LoadSpk2ID --> BuildPaths
    
    BuildPaths --> GetItem
    GetItem --> LoadMel
    LoadMel --> NormMel
    GetItem --> LoadPitch
    LoadPitch --> AlignPitch
    GetItem --> LoadEnergy
    LoadEnergy --> AlignEnergy
    GetItem --> LoadAudio
    GetItem --> LoadPhone
    
    NormMel --> ReturnFeature
    AlignPitch --> ReturnFeature
    AlignEnergy --> ReturnFeature
    LoadAudio --> ReturnFeature
    LoadPhone --> ReturnFeature
    
    ReturnFeature --> Collator
    Collator --> PadSequences
    Collator --> CreateMasks
    PadSequences --> BatchOutput
    CreateMasks --> BatchOutput
```

**Key Components:**

**TTSDataset Class** ([models/tts/base/tts_dataset.py:31-295]()):
- Inherits from `BaseOfflineDataset`
- Constructs feature path mappings during `__init__()`
- Implements `__getitem__()` to load features on-demand
- Supports multiple feature types based on config flags

**Path Mapping Construction:**

The dataset builds dictionaries mapping utterance IDs to feature file paths:

- `utt2mel_path`: Mel spectrogram paths
- `utt2frame_pitch_path`: F0/pitch paths
- `utt2frame_energy_path`: Energy paths
- `utt2audio_path`: Audio waveform paths
- `utt2uv_path`: Voiced/unvoiced flag paths
- `utt2seq`: Phoneme/text sequences (loaded to memory)

Example from [models/tts/base/tts_dataset.py:109-121]():
```python
if cfg.preprocess.use_mel:
    self.utt2mel_path = {}
    for utt_info in self.metadata:
        dataset = utt_info["Dataset"]
        uid = utt_info["Uid"]
        utt = "{}_{}".format(dataset, uid)
        self.utt2mel_path[utt] = os.path.join(
            cfg.preprocess.processed_dir,
            dataset,
            cfg.preprocess.mel_dir,
            uid + ".npy",
        )
```

**Feature Loading in `__getitem__()`:**

Features are loaded from disk and aligned to consistent lengths:

1. Load mel spectrogram: [models/tts/base/tts_dataset.py:231-240]()
2. Apply min-max normalization using `cal_normalized_mel()`
3. Load and align pitch: [models/tts/base/tts_dataset.py:248-266]()
4. Load and align energy: [models/tts/base/tts_dataset.py:268-276]()
5. Load audio waveform: [models/tts/base/tts_dataset.py:278-282]()
6. Load phone sequence: [models/tts/base/tts_dataset.py:284-286]()

**TTSCollator Class** ([models/tts/base/tts_dataset.py:297-306]()):
- Pads variable-length sequences to batch maximum
- Creates attention masks for valid frames
- Returns batched tensors ready for model input

**Sources:**
- [models/tts/base/tts_dataset.py:31-295]()
- [processors/acoustic_extractor.py:452-460]() - `cal_normalized_mel()`

---

## File Organization and Directory Structure

Processed features are organized in a hierarchical directory structure under `cfg.preprocess.processed_dir` (typically `data/` or `processed/`):

```
processed_dir/
├── <dataset_name>/
│   ├── train.json                    # Training metadata
│   ├── valid.json                    # Validation metadata
│   ├── test.json                     # Test metadata (optional)
│   ├── singers.json                  # Speaker ID mapping
│   ├── utt2spk                       # Utterance to speaker mapping
│   ├── spk2id                        # Speaker to numeric ID mapping
│   │
│   ├── mel/                          # Mel spectrograms
│   │   ├── <uid_0>.npy
│   │   ├── <uid_1>.npy
│   │   └── ...
│   │
│   ├── pitch/                        # F0 contours
│   │   ├── <uid_0>.npy
│   │   ├── <uid_1>.npy
│   │   └── ...
│   │
│   ├── energy/                       # Energy contours
│   │   ├── <uid_0>.npy
│   │   └── ...
│   │
│   ├── duration/                     # Phoneme durations
│   │   ├── <uid_0>.npy
│   │   └── ...
│   │
│   ├── uv/                          # Voiced/unvoiced flags
│   │   └── ...
│   │
│   ├── phone/                       # Phone sequences
│   │   ├── <uid_0>.phone
│   │   └── ...
│   │
│   ├── whisper/                     # Whisper features
│   │   └── ...
│   │
│   ├── contentvec/                  # ContentVec features
│   │   └── ...
│   │
│   ├── wenet/                       # WeNet features
│   │   └── ...
│   │
│   ├── mel_min_max_stats_dir/       # Normalization statistics
│   │   ├── mel_min.npy
│   │   └── mel_max.npy
│   │
│   ├── pitch_dir/                   # Pitch statistics
│   │   └── statistics.json
│   │
│   └── energy_dir/                  # Energy statistics
│       └── statistics.json
```

**Metadata JSON Format:**

The `train.json` and `valid.json` files contain utterance-level metadata:

```json
[
    {
        "Dataset": "dataset_name",
        "Singer": "speaker_001",
        "Uid": "speaker_001_utterance_0001",
        "Path": "/path/to/audio.wav",
        "Duration": 5.23,
        "Text": "Transcription text (optional)"
    },
    ...
]
```

**Statistics JSON Format:**

The `statistics.json` files contain per-speaker normalization parameters:

```json
{
    "dataset_speaker_001": {
        "voiced_positions": {
            "mean": 200.5,
            "std": 45.2,
            "median": 198.3,
            "min": 80.0,
            "max": 450.0
        },
        "total_positions": {
            "mean": 150.3,
            "std": 85.6,
            "median": 140.2,
            "min": 0.0,
            "max": 450.0
        }
    }
}
```

**Configuration Paths:**

Directory names are configurable in the preprocessing config:

```json
{
    "preprocess": {
        "processed_dir": "data/processed",
        "mel_dir": "mel",
        "pitch_dir": "pitch",
        "energy_dir": "energy",
        "duration_dir": "duration",
        "uv_dir": "uv",
        "phone_dir": "phone",
        "whisper_dir": "whisper",
        "contentvec_dir": "contentvec",
        "mel_min_max_stats_dir": "mel_min_max",
        "train_file": "train.json",
        "valid_file": "valid.json"
    }
}
```

**Sources:**
- [models/tts/base/tts_dataset.py:44-215]()
- [processors/acoustic_extractor.py:462-500]()
- [processors/acoustic_extractor.py:669-756]()

---

## Common Preprocessing Workflows

### TTS Preprocessing

Standard TTS preprocessing workflow:

```bash
# 1. Configure paths in config
vim egs/tts/<model>/exp_config.json

# 2. Run preprocessing
python bins/tts/preprocess.py \
    --config egs/tts/<model>/exp_config.json \
    --num_workers 8

# Output:
# - train.json, valid.json
# - mel/, pitch/, energy/, duration/
# - Statistics files
```

### SVC Preprocessing

SVC (Singing Voice Conversion) uses similar workflow with different configurations:

```bash
python bins/svc/preprocess.py \
    --config egs/svc/<model>/exp_config.json \
    --num_workers 8

# Additional features for SVC:
# - Multiple content features (Whisper, ContentVec, WeNet)
# - Speaker-specific pitch statistics
```

### Custom Dataset Integration

To integrate a custom dataset:

1. **Prepare raw audio files** in a directory structure
2. **Create metadata** in JSON format (or use Emilia-Pipe for in-the-wild data)
3. **Configure dataset path** in `exp_config.json`:
   ```json
   {
       "dataset": ["my_custom_dataset"],
       "dataset_path": {
           "my_custom_dataset": "/path/to/dataset"
       },
       "use_custom_dataset": ["my_custom_dataset"]
   }
   ```
4. **Run preprocessing** script as usual

**Sources:**
- [bins/tts/preprocess.py:94-227]()
- [README.md:115-119]()

---

## Summary

Amphion's data preparation pipeline provides a comprehensive framework for transforming raw audio into training-ready features:

1. **Emilia-Pipe** processes in-the-wild audio through six stages, producing clean annotated segments
2. **Acoustic feature extraction** computes mel spectrograms, F0, energy, and duration with per-speaker normalization
3. **Content feature extraction** leverages pretrained SSL models (Whisper, ContentVec, WeNet, HuBERT) for high-level representations
4. **Dataset classes** implement efficient lazy loading and dynamic batching for training
5. **Organized file structure** ensures reproducibility and easy integration with various models

This infrastructure supports diverse tasks including TTS, VC, SVC, and TTA, making Amphion a versatile toolkit for audio generation research.

**Key References:**
- [preprocessors/Emilia/README.md:1-206]()
- [bins/tts/preprocess.py:1-245]()
- [processors/acoustic_extractor.py:1-850]()
- [processors/audio_features_extractor.py:1-175]()
- [models/tts/base/tts_dataset.py:1-393]()

---

